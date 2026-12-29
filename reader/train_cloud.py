"""python reader/train_cloud.py folder out.pt [steps=2500] [batch=16] [lr=1] [hide=0] [seed=3] [new=.33] [teach=0] [parts=0] [big=0] [d=0 layers=6] [mid=0] [turn=0] [soft=0] [own=0] [start=average] [mix=0] [workers=0]
The same training as reader/train_more.py, for a machine with a big GPU (reader/cloud.py). folder holds lines.cache, more.pkl, average.pt and stretches.pkl.
hide: how often the reader's memory of a whole cluster is switched off, so that letter, foot and vowel must be enough.
parts: how much the feet alone and the vowels alone count, beside the clusters. big: pictures twice as sharp (lines2.cache, teach2.pkl).
d, layers: a new reader of that size, only its eyes taken from the old one. mid: how much a layer half way must already read right.
turn: white writing on black is turned round first. soft: how often a practice line is left undamaged, so that tiny strokes survive.
own: share of practice from BDRC lines nobody typed, where five readers agreed (bdrc2.pkl, reader/bdrc_labels.py). start: the reader to go on from.
site: share of practice from the site's leaves after an AI corrected the reader's text (site2.pkl, reader/site_practice.py); site2.test.pkl, kept apart, is marked too.
dev=mps ahead=8 workers=4 keep=100: on a Mac; ahead: batches made in advance, keep: saves everything every so many steps, and the same command goes on from there.
stop: ends after that step, to measure. mix: share of practice where parts of real clusters are swapped to make rare ones, also some the reader never saw (mix.pkl, reader/glyphs.py)."""
import copy, multiprocessing as mp, os, pickle, sys, threading, time
import numpy as np
import torch
from torch import nn
D, out = sys.argv[1:3]; A = dict(steps=2500, batch=16, lr=1., hide=0., seed=3, new=.33, teach=0., parts=0., big=0, d=0, layers=6, mid=0., turn=0, soft=0., workers=0, own=0., start='average', mix=0., site=0., dev='cuda', ahead=200, keep=0, stop=0); A.update({k: type(A[k])(v) for k, v in (a.split('=') for a in sys.argv[3:])}); sys.argv = ['', 'x', 'x', 'x', '1', '1', 'x', 'hands'] + ['big'] * A['big']
import train_lines as T
from lines import LineReader, dark, open_lines, parts
from train_more import grow
T.BOXES = False; hurt = T.damage
T.damage = lambda g, r: g + r.normal(0, r.uniform(0, 6), g.shape) if A['soft'] and r.random() < A['soft'] else hurt(g, r)


def make(s):
    r = np.random.default_rng([A['seed'], s]); O = []
    for _ in range(A['batch']):
        if r.random() < A['mix']: O.append(T.sample([X.mix(RL.pick(r, False)[0] if r.random() < .5 else int(r.integers(len(L))), r)[:3]], ids, r)); continue
        if r.random() < A['own']: O.append(T.sample(B, ids, r, RB if r.random() < .5 else None)); continue
        if r.random() < A['teach']: O.append(T.sample(C, ids, r, RC)); continue
        if r.random() < A['site']: O.append(T.sample(E, ids, r, RE if r.random() < .5 else None)); continue
        u = r.random(); O.append(T.sample(M, ids, r, RM) if u < A['new'] else T.sample(H, ids, r) if u < A['new'] + .1 else T.sample(L, ids, r, RL))
    return np.stack([o[0] for o in O]), [o[1] for o in O]


if __name__ == '__main__':
    torch.manual_seed(A['seed']); two = '2' if A['big'] else ''
    if two: L, val, M = pickle.load(open(D + '/lines2.cache', 'rb')); H = L  # the unlabelled stretches exist only in the small size
    else: L, val = pickle.load(open(D + '/lines.cache', 'rb')); M = [o[3:] for o in pickle.load(open(D + '/more.pkl', 'rb')) if o[0] == 'learn']; H = pickle.load(open(D + '/stretches.pkl', 'rb'))
   
    C = pickle.load(open(D + f'/teach{two}.pkl', 'rb')) if A['teach'] else []  # a Khmer reader's corrections (reader/teach.py)
    B = pickle.load(open(D + '/bdrc2.pkl', 'rb')) if A['own'] else []
    E, apart = (pickle.load(open(D + f, 'rb')) for f in ('/site2.pkl', '/site2.test.pkl')) if A['site'] else ([], [])
    from collections import Counter; often = {c for c, k in Counter(c for l in E for c in l[1]).items() if k > 1}  # seen once may be a slip
    Y = pickle.load(open(D + '/mix.pkl', 'rb')) if A['mix'] else dict(places=[], new=[])
    net = grow(open_lines(D + f"/{A['start']}.pt")[0], {c for l in M + C for c in l[1]} | often | set(Y['new']), bool(two)).train()
    if A['d']: old = net; net = LineReader(old.vocab, d=A['d'], layers=A['layers'], fine=bool(two)).train(); net.eyes.load_state_dict(old.eyes.state_dict())
    half = []; net.see[len(net.see) // 2 - 1].register_forward_hook(lambda m, i, o: half.append(o)); V = net.vocab
    if A['turn']: L, M, H, C, val = ([(dark(l[0]), *l[1:]) for l in X] for X in (L, M, H, C, val)); B, E, apart = ([(dark(l[0]), *l[1:]) for l in X] for X in (B, E, apart))
    if A['mix']:
        from collections import Counter
        from glyphs import Glyphs
        assert len(Y['places']) == len(L) and all([c for c, _ in w] == list(l[1]) for w, l in zip(Y['places'], L)); n = Counter(c for l in L + M for c in l[1]); X = Glyphs(L, Y['places'], {c for c, k in n.items() if k <= 10} | set(Y['new']))
    ids = {c: i + 1 for i, c in enumerate(V)}; RL, RM, RC, RB, RE = T.Rare(L), T.Rare(M), T.Rare(C) if C else None, T.Rare(B) if B else None, T.Rare(E) if E else None; steps = A['steps']
    P = mp.get_context('fork').Pool(A['workers'] or os.cpu_count()); run = out + '.run'; done = torch.load(run, map_location='cpu', weights_only=True) if A['keep'] and os.path.exists(run) else None; first = done['step'] if done else 0; room = threading.Semaphore(A['ahead']); work = P.imap(make, (s for s in range(first + 1, steps + 1) if room.acquire()))  # started before the GPU is touched; only a few batches ahead
    dev = T.dev = A['dev']; torch.set_float32_matmul_precision('high'); net.to(dev); bases = sorted({c[0] for c in V}); base = torch.tensor([0] + [bases.index(c[0]) + 1 for c in V], device=dev)
    kind = lambda k: [''.join(sorted(p for p in parts(c) if p[0] == k)) for c in V]; groups = [(T.CONSONANT, base, len(bases) + 1)]
    for k in 'fv' if A['parts'] else '': n = kind(k); u = sorted(set(n)); groups.append((A['parts'], torch.tensor([0] + [u.index(x) + 1 for x in n], device=dev), len(u) + 1))
    e = {id(p) for p in net.eyes.parameters()}; opt = torch.optim.AdamW([dict(params=[p for p in net.parameters() if id(p) in e]), dict(params=[p for p in net.parameters() if id(p) not in e])], lr=1e-4, weight_decay=.03); lr = torch.optim.lr_scheduler.OneCycleLR(opt, [1e-4 * A['lr'], 3e-4 * A['lr']], total_steps=steps, pct_start=.08); avg = copy.deepcopy(net); [m._forward_hooks.clear() for m in avg.see]
    if done:
        assert done['vocab'] == V and done['steps'] == steps; net.load_state_dict(done['net']); avg.load_state_dict(done['avg']); opt.load_state_dict(done['opt']); lr.load_state_dict(done['lr']); print('going on from', first, flush=True)
    print(A, len(L), 'old lines', len(M), 'new lines', len(H), 'stretches', len(B), 'BDRC pieces', len(E), 'corrected stretches', len(V), 'clusters on the list', flush=True); print('   before: clusters %.4f pairs %.4f consonants %.4f' % T.check(avg, val), '| site leaves kept apart %.4f' % T.check(avg, apart)[0] if apart else '', flush=True) if not (first or A['stop']) else None; t0 = time.time()
    if dev == 'mps': torch.mps.empty_cache()  # scoring lines of every length leaves a Mac's memory full
    for s, (x, y) in enumerate(work, first + 1):
        room.release(); n = torch.tensor([len(q) for q in y], device=dev); y = torch.tensor([c for q in y for c in q], device=dev); net.hide = A['hide']; half.clear(); both = [(1., net(torch.from_numpy(x)[:, None].to(dev)))] + ([(A['mid'], net.say(half[0]))] if A['mid'] else []); both = [(w, z.float().log_softmax(-1).transpose(0, 1)) for w, z in both]; lp = both[0][1]; size = torch.full((lp.shape[1],), lp.shape[0], device=dev)
        loss = sum(w * nn.functional.ctc_loss(z, y, size, n, zero_infinity=True) for w, z in both) + sum(w * nn.functional.ctc_loss(torch.log(torch.zeros(*lp.shape[:2], m, device=dev).index_add(2, to, lp.exp()) + 1e-8), to[y], size, n, zero_infinity=True) for w, to, m in groups); opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(net.parameters(), 2); opt.step(); lr.step()
        with torch.no_grad():
            k = min(.998, s / (s + 10))
            for p, q in zip(avg.state_dict().values(), net.state_dict().values()): p.lerp_(q, 1 - k) if p.is_floating_point() else p.copy_(q)
        if A['keep'] and s % A['keep'] == 0: torch.save(dict(net=net.state_dict(), avg=avg.state_dict(), opt=opt.state_dict(), lr=lr.state_dict(), step=s, steps=steps, vocab=V), run + '.new'); os.replace(run + '.new', run)
        if s in (20, 100) or A['keep'] and s % A['keep'] == 0 or A['stop'] and s % 5 == 0: print(s, f'{time.time() - t0:.0f}s loss {loss.item():.2f}', flush=True)
        if s % (steps // 5) == 0 or s == steps: torch.save(dict(net=avg.state_dict(), vocab=V, step=s), out); print(f'{s} {time.time() - t0:.0f}s loss {loss.item():.2f} | all checking lines, picture alone: clusters %.4f pairs %.4f consonants %.4f' % T.check(avg, val), '| site leaves kept apart %.4f' % T.check(avg, apart)[0] if apart else '', flush=True)
        if dev == 'mps' and s % (steps // 5) == 0: torch.mps.empty_cache()
        if s == A['stop']: [c.kill() for c in mp.active_children()]; os._exit(0)
