"""python reader/train_parts.py models/big start_reader.pt out.pt [steps] [hide]   teaches the reader to build clusters from their parts
Half of the lines hold clusters nobody wrote (reader/glyphs.py). Part of the time the reader's own memory of a whole cluster is hidden, so letter, foot and vowel must be enough,
and at every step it is shown the made-up clusters it finds most tempting, to learn when not to choose them."""
import copy, pickle, re, sys, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from difflib import SequenceMatcher
import numpy as np
import torch
from torch import nn
D, begin, out = sys.argv[1:4]; steps = int(sys.argv[4]) if len(sys.argv) > 4 else 1200; hide = float(sys.argv[5]) if len(sys.argv) > 5 else .3; sys.argv = ['', 'x', 'x', 'x', '1', 'x', 'x', 'hands', 'big']
from detail import strips
from glyphs import Glyphs
from lines import fit, open_lines, parts
from order import distance
from train_lines import CONSONANT, Rare, runs, sample


def could_be(n):
    """clusters never seen, built from pieces that were: a letter and foot met before (or a common foot), with a vowel met before"""
    foot = lambda c: ''.join(re.findall('្[ក-ឳ]', c)); rest = lambda c: re.sub('្[ក-ឳ]', '', c)[1:]; f, v, stem = Counter(), Counter(), Counter()
    for c, m in n.items():
        if 'ក' <= c[0] <= 'អ': f[foot(c)] += m; v[rest(c)] += m; stem[c[0] + foot(c)] += m
    for x in {c[0] for c in stem}:
        for y in f:
            if y.count('្') == 1 and f[y] >= 100: stem[x + y] += 0
    return [c for s in stem for z in v if v[z] >= (1 if stem[s] >= 30 else 20) for c in [s + z] if c not in n]


if __name__ == '__main__':
    torch.manual_seed(2); dev = 'mps' if torch.backends.mps.is_available() else 'cpu'; net, _ = open_lines(begin); net.to(dev).train(); V = net.vocab
    at, I = pickle.load(open(D + '/hand.pkl', 'rb')); G = strips(D + '/hand.bin', at); W = pickle.load(open(D + '/glyphs.pkl', 'rb')); K = [i for i, x in enumerate(I) if x[0] == 'train']; L = [(G[i], I[i][1], I[i][2]) for i in K]; n = Counter(c for l in L for c in l[1]); new = could_be(n); A = V + new; ids = {c: i + 1 for i, c in enumerate(A)}
    X = Glyphs(L, [W[i] for i in K], ids); rare = Rare(L); a_, J = pickle.load(open(D + '/new.pkl', 'rb')); H = runs({i: [(g, t, x, p)] for i, (g, (f, t, x, p)) in enumerate(zip(strips(D + '/new.bin', a_), J))}); T = [(G[i], list(I[i][1])) for i, x in enumerate(I) if x[0] == 'val']
    names = sorted({q for c in V for q in parts(c)}); ix = {q: i for i, q in enumerate(names)}; M = torch.zeros(len(new), len(names))
    for i, c in enumerate(new):
        for q in parts(c): M[i, ix[q]] += 1
    M = M.to(dev); net.off = nn.Parameter(torch.tensor(-4., device=dev)); print(len(new), 'clusters more than the', len(V), 'it knows;', len(H), 'stretches of new leaves', flush=True)
    bases = sorted({c[0] for c in A}); base = torch.tensor([0] + [bases.index(c[0]) + 1 for c in A]); eyes = list(net.eyes.parameters()); e = {id(p) for p in eyes}; opt = torch.optim.AdamW([dict(params=eyes, lr=1e-4), dict(params=[p for p in net.parameters() if id(p) not in e], lr=3e-4)], weight_decay=.02); lr = torch.optim.lr_scheduler.OneCycleLR(opt, [1e-4, 3e-4], total_steps=steps, pct_start=.1); avg = copy.deepcopy(net); seen = []; net.last.register_forward_hook(lambda m, i, o: seen.append(o)); avg.last.register_forward_hook(lambda m, i, o: seen.append(o))

    def make(s):
        r = np.random.default_rng(10 ** 7 + s); B = []
        for _ in range(16):
            u = r.random()
            if u < .5: B.append(sample([X.mix(rare.pick(r, False)[0] if r.random() < .5 else int(r.integers(len(L))), r)[:3]], ids, r))
            else: B.append(sample(H, ids, r) if u < .65 else sample(L, ids, r, rare))
        return B

    @torch.no_grad()
    def test(N):
        N.eval(); R = {o: [] for o in (0., -2., -4., -1e9)}; miss = {o: np.zeros(4, int) for o in R}; E = N.made @ N.part + N.own; Q = M @ N.part
        for g, t in T:
            N(torch.from_numpy(fit(g))[None, None].to(dev)); h = seen.pop()[0]; z = (h @ N.none.T)[:, 0] + N.bias[0]; v, c = (h @ E.T + N.bias[1:]).max(1); a, k = (h @ Q.T).max(1); c, k = c.cpu().numpy(), k.cpu().numpy()
            for o in R:
                q = torch.stack([z, v, a + N.off + o], 1).argmax(1).cpu().numpy(); r = np.where(q == 0, -1, np.where(q == 1, c, len(V) + k)); O = [A[x] for x, y in zip(r, np.append(-1, r[:-1])) if x >= 0 and x != y]; R[o].append((distance(t, O), len(t))); ok = np.zeros(len(t), bool)
                for i, _, m in SequenceMatcher(None, t, O, autojunk=False).get_matching_blocks(): ok[i:i + m] = True
                for y, g_ in zip(t, ok):
                    if n[y] < 10: j = 0 if n[y] == 0 else 2; miss[o][j] += not g_; miss[o][j + 1] += 1
        N.train(); th = np.arange(len(T)) % 3 == 0
        for o in R: x = np.array(R[o], float); f = lambda m: x[m, 0].sum() / x[m, 1].sum(); print(f'   new clusters {"off" if o < -9 else o}: choose {f(th):.2%} check {f(~th):.2%} all {f(th | ~th):.2%} | missed: never seen {miss[o][0]}/{miss[o][1]}, 1-9 times {miss[o][2]}/{miss[o][3]}', flush=True)

    pool = ThreadPoolExecutor(4); ahead = [pool.submit(make, i) for i in range(6)]; t0 = time.time()
    for s in range(1, steps + 1):
        B = ahead.pop(0).result(); ahead.append(pool.submit(make, s + 5)); net(torch.from_numpy(np.stack([b[0] for b in B]))[:, None].to(dev)); h = seen.pop(); y = [c - 1 for b in B for c in b[1]]
        with torch.no_grad(): hard = (h[::4, ::2].reshape(-1, h.shape[-1]) @ (M @ net.part).T).max(0).values.topk(500).indices.cpu()
        more = torch.cat([hard, torch.randint(len(new), (300,)), torch.tensor([c - len(V) for c in y if c >= len(V)], dtype=torch.long)]).unique(); where = {int(c) + len(V): i + len(V) + 1 for i, c in enumerate(more)}; goal = torch.tensor([where[c] if c >= len(V) else c + 1 for c in y])
        m = (torch.rand(len(V), 1, device=dev) >= hide).float(); E = torch.cat([net.none, net.made @ net.part + net.own * m, M[more.to(dev)] @ net.part]); lp = (h @ E.T + torch.cat([net.bias, net.off.expand(len(more))])).float().log_softmax(-1).transpose(0, 1).cpu()
        tb = torch.cat([base[:len(V) + 1], base[more + len(V) + 1]]); size = torch.full((16,), lp.shape[0]); long = torch.tensor([len(b[1]) for b in B]); loss = nn.functional.ctc_loss(lp, goal, size, long, zero_infinity=True); own = torch.log(torch.zeros(*lp.shape[:2], len(bases) + 1).index_add(2, tb, lp.exp()) + 1e-8); loss = loss + CONSONANT * nn.functional.ctc_loss(own, tb[goal], size, long, zero_infinity=True)
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(net.parameters(), 2); opt.step(); lr.step()
        with torch.no_grad():
            k = min(.995, s / (s + 10)); P, Q = avg.state_dict(), net.state_dict()
            for q in P: P[q].copy_(P[q] * k + Q[q] * (1 - k) if P[q].is_floating_point() else Q[q])
        if s in (10, 50) or s % 100 == 0: print(s, f'{time.time() - t0:.0f}s loss {float(loss):.2f} off {float(net.off):.2f}', flush=True)
        if s % 300 == 0 or s == steps: test(avg); torch.save(dict(net={k: v for k, v in avg.state_dict().items() if k != 'off'}, off=float(avg.off), vocab=V, more=new, step=s), out)
