"""python reader/train_lines.py data/sleukrith_full models/eyes.pt models/lines.pt [steps] [start from this reader] [harvest.pkl] [hands] [big]   the best version is chosen by clusters and words"""
import copy, os, pickle, sys, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import torch
from scipy.ndimage import gaussian_filter, grey_dilation, grey_erosion, map_coordinates
from data import load
from khmer_score import pairs
from lines import READ, TALL, LineReader, best, fit, page_lines, ready
from order import distance
from read import RULES

WIDE = 640
CONSONANT = .5  # extra weight of the main consonant
HANDS = 'hands' in sys.argv[7:]  # round four: letters bent like another scribe's, thicker and thinner strokes, hidden strips
BIG = 'big' in sys.argv[7:]; Z = 2 if BIG else 1  # round five: every line cut from a picture twice as big (reader/detail.py)
BOXES = not BIG
GENTLE = 'gentle' in sys.argv[7:]; MANY = 2 if GENTLE else 1  # round six: a tenth of the speed, two batches a step, and a running average of the reader
root, eyes, out = sys.argv[1:4]; steps = int(sys.argv[4]) if len(sys.argv) > 4 else 4000
torch.manual_seed(1); dev = 'mps' if torch.backends.mps.is_available() else 'cpu'


def bend(rng, shape):
    """a smooth random push, so that every letter gets a slightly different shape"""
    h, w = shape; s = rng.uniform(16, 40) * Z; f = []
    for _ in range(2):  # random on a coarse grid, smooth in between
        c = rng.normal(0, 1, (int(h / s) + 4, int(w / s) + 4)); q = map_coordinates(c, np.meshgrid(np.arange(h) / s + 1, np.arange(w) / s + 1, indexing='ij'), order=1); f.append(q / (np.abs(q).max() + 1e-6) * rng.uniform(1.5, 6))
    return f


def hide(x, rng):
    """noise over whole strips of the line: the words around must help (Kiss and others, ICDAR 2021)"""
    for _ in range(rng.binomial(270, .005)): w = int(rng.integers(4, 14) if BIG else rng.integers(8, 56)) * Z; a = int(rng.integers(0, x.shape[1] - w)); x[:, a:a + w] = rng.uniform(x.min(), x.max(), (x.shape[0], w))
    return x


def damage(g, rng):
    h, w = g.shape
    if HANDS and rng.random() < .4: g = g + rng.uniform(.3, .9) * ((grey_erosion(g, (2 * Z + 1,) * 2) if rng.random() < .6 else grey_dilation(g, (2 * Z - 1 if BIG else 2,) * 2)) - g)
    if rng.random() < .4: g = gaussian_filter(g, rng.uniform(.3, 1.2) * Z)
    if rng.random() < .3: g = 255 * (np.clip(g, 0, 255) / 255) ** rng.uniform(.5, 2)
    if rng.random() < .35:
        if rng.random() < .6: g = gaussian_filter(grey_erosion(g, 2 * Z + 1) if rng.random() < .7 else g, rng.uniform(.4, 1) * Z)
        g = np.clip((g - np.median(g)) * rng.uniform(1.3, 4) + 170, 0, 255) + gaussian_filter(rng.normal(0, 1, g.shape), (.6 * Z, rng.uniform(8, 40) * Z)) * rng.uniform(50, 350) * Z
    g = g + rng.normal(0, rng.uniform(0, 10), g.shape)
    if BOXES and rng.random() < .3:  # from round five no boxes: one can cover a letter, and then the reader learns to guess
        for _ in range(rng.integers(1, 3)): y, x = rng.integers(h), rng.integers(w); g[y:y + rng.integers(4, 20) * Z, x:x + rng.integers(6, 40) * Z] = rng.uniform(40, 240)
    return g


class Rare:
    """Where every cluster can be found, so the rare ones can be practised more. The idea of building new practice words
    out of labelled pieces is from Valy, Verleysen and Chhun, ICFHR 2020."""
    def __init__(self, L):
        self.all, self.clean = {}, {}
        for i, (g, text, e) in enumerate(L):
            for j, c in enumerate(text):
                self.all.setdefault(c, []).append((i, j))
                if e[j, 1] - e[j, 0] > 8 and (j == 0 or e[j, 0] >= e[j - 1, 1] - 1) and (j == len(text) - 1 or e[j, 1] <= e[j + 1, 0] + 1): self.clean.setdefault(c, []).append((i, j))
        much = lambda c, v: len(v) ** .25 * (2 if HANDS and ('ឹ' in c or '្' in c or BIG and (c[0] in 'គឆ' or '់' in c) or GENTLE and (c[0] == 'ដ' or 'ុ' in c)) else 1)  # real mistakes: the small circle, the feet, look-alikes, the small stroke
        odds = lambda D: (list(D), np.cumsum([much(c, v) for c, v in D.items()]) / sum(much(c, v) for c, v in D.items()))
        self.A, self.C = odds(self.all), odds(self.clean); self.ok = {q for v in self.clean.values() for q in v}

    def pick(self, rng, clean):
        D, (K, P) = (self.clean, self.C) if clean else (self.all, self.A); v = D[K[min(len(K) - 1, int(np.searchsorted(P, rng.random())))]]
        return v[rng.integers(len(v))]


def swap(L, rare, i, a, b, rng):
    """The same stretch of line, with some clusters replaced by rarer ones cut from other lines."""
    g, text, e = L[i]; W = g.shape[1] // Z; few = g[::4, ::4]; mid, dev = np.median(few), few.std() + 1; out, words, edge = [], [], []; x = 0; at = int(max(0, e[a:b, 0].min() - 12))
    def put(q):
        nonlocal x
        out.append(q.astype(np.float32)); x += q.shape[1] / Z
    for j in range(a, b):
        l, r = int(max(0, e[j, 0] - 1)), int(min(W, e[j, 1] + 2))
        if (i, j) in rare.ok and rng.random() < .3 and l >= at:
            put(g[:, at * Z:l * Z]); m, n = rare.pick(rng, True); G, T, E = L[m]; few = G[::4, ::4]; q = G[:, int(max(0, E[n, 0] - 1)) * Z:int(E[n, 1] + 2) * Z].astype(np.float32); q = (q - np.median(few)) / (few.std() + 1) * dev + mid
            f = min(4 * Z, q.shape[1] // 3); z = np.ones(q.shape[1]); z[:f] = np.linspace(.2, 1, f); z[-f:] = z[:f][::-1]; q = q * z + mid * (1 - z)
            words.append(T[n]); edge.append((x, x + q.shape[1] / Z)); put(q); at = r
        else: words.append(text[j]); edge.append((x + e[j, 0] - at, x + e[j, 1] - at))
    put(g[:, at * Z:int(min(W, e[a:b, 1].max() + 12)) * Z])
    return np.concatenate(out, 1), words, np.array(edge)


def runs(D, sure=.9, least=4):
    """Stretches of new leaves that both readers read the same and were sure of: (strip, clusters, edges)"""
    O = []
    for rows in D.values():
        for g, text, x, p in rows:
            if len(text) < least: continue
            m = (x[1:] + x[:-1]) / 2; l = np.maximum(np.append(x[0] - 26, m), x - 34); r = np.minimum(np.append(m, x[-1] + 26), x + 34); a = 0
            while a < len(text):
                b = a
                while b < len(text) and p[b] >= sure: b += 1
                if b - a >= least: O.append((g, text[a:b], np.stack([l[a:b], r[a:b]], 1)))
                a = b + 1
    return O


def sample(L, at, rng, rare=None):
    """A random stretch of a line with random size and slant, cut between clusters."""
    while True:
        i = int(rng.integers(len(L))); j = None
        if rare and rng.random() < .5: i, j = rare.pick(rng, False)
        g, text, e = L[i]
        k = np.exp(rng.uniform(-.22, .22)); room = (WIDE - 24) / k; a = int(rng.integers(len(text))) if j is None else max(0, j - int(rng.integers(12)))
        if rare and rng.random() < .5:
            g, text, e = swap(L, rare, i, a, min(len(text), a + 40), rng); a = 0
        b = a
        while b < len(text) and e[a:b + 1, 1].max() - e[a:b + 1, 0].min() < room: b += 1
        if b - a < 3 or any(c not in at for c in text[a:b]): continue
        x0 = e[a:b, 0].min(); ky = k * np.exp(rng.uniform(-.1, .1)); sh = rng.normal(0, .08); dy = rng.normal(0, 3)
        x1 = e[a:b, 1].max(); yy, xx = (np.mgrid[0:TALL * Z, 0:WIDE * Z].astype(np.float32) + .5) / Z - .5
        u = (yy - 60) / ky + 60 + dy; v = (xx - 12) / k + x0 + sh * (yy - 60)
        if HANDS and rng.random() < .6: du, dv = bend(rng, u.shape); u = u + du; v = v + dv
        c0 = max(0, int(v.min()) - 2); c1 = max(c0 + 2, int(v.max()) + 3); g = np.asarray(g[:, c0 * Z:c1 * Z], np.float32) if c0 * Z < g.shape[1] else np.asarray(g[:, -8:], np.float32)
        o = map_coordinates(g, [(u + .5) * Z - .5, (v - c0 + .5) * Z - .5], order=1, mode='nearest'); end = int((x1 - x0) * k + 12) * Z
        side = 9 * Z; bg = float(np.median(o[::4, ::4]))
        n = rng.normal(0, 4, o.shape); o[:, :side] = bg + n[:, :side]; o[:, end + 4 * Z:] = bg + n[:, end + 4 * Z:]  # hide the clusters next door
        x = ready(damage(o, rng)).astype(np.float32)
        return hide(x, rng) if HANDS and rng.random() < .5 else x, [at[c] for c in text[a:b]]


@torch.no_grad()
def check(net, V):
    net.eval(); bad = tot = pb = pt = cb = 0
    for g, text, _ in V:
        got = [c for c, *_ in best(net(torch.from_numpy(fit(g))[None, None].to(dev))[0].float().cpu(), net.vocab)]
        cb += distance([c[0] for c in text], [c[0] for c in got]); bad += distance(text, got); tot += len(text); a, b = pairs(text), pairs(got); pb += distance(a, b); pt += len(a)
    net.train(); return bad / tot, pb / pt, cb / tot


if __name__ == '__main__':
    kept = os.path.join(os.path.dirname(out), 'lines.cache')  # made here, safe to delete
    if BIG:
        from detail import strips
        D = os.path.join(os.path.dirname(out), 'big'); at, I = pickle.load(open(D + '/hand.pkl', 'rb')); G = strips(D + '/hand.bin', at)
        L, V = ([(g, t, e) for g, (w, t, e) in zip(G, I) if w == q] for q in ('train', 'val'))
    elif os.path.exists(kept): L, V = pickle.load(open(kept, 'rb'))
    else:
        L, V = ([(g.astype(np.uint8), x, e) for p in load(root, [w], False) for g, x, e in page_lines(p, RULES)] for w in ('train', 'val'))
        pickle.dump((L, V), open(kept, 'wb'))
    n = Counter(c for l in L for c in l[1]); vocab = sorted(n); at = {c: i + 1 for i, c in enumerate(vocab)}; vc = [c for l in V for c in l[1]]
    print(len(L), 'lines', sum(n.values()), 'clusters', len(vocab), 'kinds; checking lines', len(V), 'with', len(vc), 'clusters, never seen kinds', round(sum(c not in at for c in vc) / len(vc), 4), flush=True)
    V = V[::max(1, len(V) // 60)]
    net = LineReader(vocab, fine=BIG); z = torch.load(eyes, map_location='cpu', weights_only=True)['net']
    net.eyes.load_state_dict({k: v for k, v in z.items() if not k.startswith(('heat', 'box'))}); net.to(dev)
    print(round(sum(p.numel() for p in net.parameters()) / 1e6, 2), 'M parameters', flush=True)
    old = list(net.eyes.parameters()); fine = list(net.fine.parameters()) if BIG and GENTLE else []; ids = {id(p) for p in old + fine}; new = [p for p in net.parameters() if id(p) not in ids]
    speed = [3e-5, 1e-4, 6e-4] if GENTLE else [3e-4, 1e-3]; opt = torch.optim.AdamW([dict(params=q, lr=v) for q, v in zip([old, new, fine], speed) if q], weight_decay=.02)
    lr = torch.optim.lr_scheduler.OneCycleLR(opt, speed[:len(opt.param_groups)], total_steps=steps, pct_start=.1)
    bases = sorted({c[0] for c in vocab}); to_base = torch.tensor([0] + [bases.index(c[0]) + 1 for c in vocab])
    if BIG: at_, I = pickle.load(open(D + '/new.pkl', 'rb')); N = {i: [(g, t, x, p)] for i, (g, (f, t, x, p)) in enumerate(zip(strips(D + '/new.bin', at_), I))}; H = runs(N)
    else: H = runs(pickle.load(open(sys.argv[6], 'rb'))) if len(sys.argv) > 6 else None
    if H: print(len(H), 'stretches from new leaves,', sum(len(h[1]) for h in H), 'clusters', flush=True)
    rare = Rare(L) if len(sys.argv) > 5 else None; pool = ThreadPoolExecutor(4); seeds = iter(range(10 ** 9))
    def make(s): rng = np.random.default_rng(s); return [sample(H, at, rng) if H and rng.random() < .35 else sample(L, at, rng, rare) for _ in range(16)]
    ahead = [pool.submit(make, next(seeds)) for _ in range(8)]; low = 9; t0 = time.time(); start = 0; keep = out + '.run'
    if os.path.exists(keep) or os.path.exists(out):  # go on after a stop
        z = torch.load(keep if os.path.exists(keep) else out, map_location='cpu', weights_only=True); net.load_state_dict(z['net']); start = z['step']; low = z.get('low', z.get('wrong', 9))
        if 'opt' in z: opt.load_state_dict(z['opt']); lr.load_state_dict(z['lr'])
        else:
            for _ in range(start): lr.step()
        seeds = iter(range(start * 7919, 10 ** 9)); ahead = [pool.submit(make, next(seeds)) for _ in range(8)]
        print('going on from', start, flush=True)
    elif rare: q = torch.load(sys.argv[5], map_location='cpu', weights_only=True); assert q['vocab'] == vocab; gone = net.load_state_dict(q['net'], strict=False); assert not gone.unexpected_keys and all(k.startswith('fine') for k in gone.missing_keys); print('starting from', sys.argv[5], flush=True)
    avg = copy.deepcopy(net) if GENTLE else net
    if GENTLE and start: avg.load_state_dict(z['avg'])
    for s in range(start + 1, steps + 1):
        opt.zero_grad()
        for _ in range(MANY):
            B = ahead.pop(0).result(); ahead.append(pool.submit(make, next(seeds)))
            lp = net(torch.from_numpy(np.stack([b[0] for b in B]))[:, None].to(dev)).float().log_softmax(-1).transpose(0, 1).cpu()
            loss = torch.nn.functional.ctc_loss(lp, torch.tensor([c for b in B for c in b[1]]), torch.full((16,), lp.shape[0]), torch.tensor([len(b[1]) for b in B]), zero_infinity=True)
            # a wrong consonant is worse than a wrong vowel or sign: the consonants alone are scored once more
            own = torch.log(torch.zeros(*lp.shape[:2], len(bases) + 1).index_add(2, to_base, lp.exp()) + 1e-8)
            loss = loss + CONSONANT * torch.nn.functional.ctc_loss(own, to_base[torch.tensor([c for b in B for c in b[1]])], torch.full((16,), lp.shape[0]), torch.tensor([len(b[1]) for b in B]), zero_infinity=True)
            (loss / MANY).backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 2); opt.step(); lr.step()
        if GENTLE:
            with torch.no_grad():
                k = min(.998, s / (s + 10)); A, Q = avg.state_dict(), net.state_dict()
                for q in A: A[q].copy_(A[q] * k + Q[q] * (1 - k) if A[q].is_floating_point() else Q[q])
        if s in (20, 100): print(s, f'{time.time() - t0:.0f}s loss {float(loss):.2f}', flush=True)
        if s % 250 == 0 or s == steps:
            c, p, k = check(avg, V); print(f'{s} {time.time() - t0:.0f}s loss {float(loss):.2f} | clusters wrong {c:.3f} pairs wrong {p:.3f} consonants wrong {k:.3f}' + (f' | without averaging {check(net, V)[0]:.3f}' if GENTLE else ''), flush=True)
            if c < low: low = c; torch.save(dict(net=avg.state_dict(), vocab=vocab, step=s, wrong=c), out)
            torch.save(dict(net=net.state_dict(), opt=opt.state_dict(), lr=lr.state_dict(), step=s, low=low, **(dict(avg=avg.state_dict()) if GENTLE else {})), keep)
