"""python reader/train_more.py models/lines.cache models/more.pkl start_reader.pt out.pt [steps]   goes on training with more scribes (reader/more_scribes.py)
A third of the practice comes from the new leaves, a tenth from unlabelled leaves two readers agreed on. A running average of the reader is kept."""
import copy, os, pickle, sys, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import torch
from torch import nn
old, more, begin, out = sys.argv[1:5]; steps = int(sys.argv[5]) if len(sys.argv) > 5 else 2000; sys.argv = ['', 'x', 'x', 'x', '1', 'x', 'x', 'hands']
import train_lines as T
from detail import strips
from lines import LineReader, open_lines
T.BOXES = False  # a box over a letter teaches the reader to guess


def grow(net, extra, fine=False):
    """the same reader with more clusters on its list; what is known of their parts is their start"""
    V = sorted(set(net.vocab) | set(extra)); N = LineReader(V, fine=fine); a = net.state_dict(); b = N.state_dict(); at = [V.index(c) for c in net.vocab]
    from lines import parts
    P = [sorted({q for c in v for q in parts(c)}) for v in (net.vocab, V)]
    for k in b:
        if k == 'own': b[k][at] = a[k]
        elif k == 'bias': b[k][:] = a[k][1:].min() - 4; b[k][[0] + [i + 1 for i in at]] = a[k]  # the new ones must first earn their place
        elif k == 'part': b[k][[P[1].index(q) for q in P[0]]] = a[k]
        elif k in a: b[k] = a[k]
    N.load_state_dict(b); return N


if __name__ == '__main__':
    torch.manual_seed(3); dev = 'mps' if torch.backends.mps.is_available() else 'cpu'; L, val = pickle.load(open(old, 'rb')); M = [o[3:] for o in pickle.load(open(more, 'rb')) if o[0] == 'learn']; net = grow(open_lines(begin)[0], {c for l in M for c in l[1]}).to(dev).train(); V = net.vocab; ids = {c: i + 1 for i, c in enumerate(V)}
    at, I = pickle.load(open('models/big/new.pkl', 'rb')); G = strips('models/big/new.bin', at); half = lambda g: np.asarray(g, np.float32).reshape(g.shape[0] // 2, 2, g.shape[1] // 2, 2).mean((1, 3)).astype(np.uint8); H = T.runs({i: [(half(G[i]), *I[i][1:])] for i in range(0, len(I), 3)}); A, B_ = T.Rare(L), T.Rare(M)
    bases = sorted({c[0] for c in V}); base = torch.tensor([0] + [bases.index(c[0]) + 1 for c in V]); e = {id(p) for p in net.eyes.parameters()}; opt = torch.optim.AdamW([dict(params=[p for p in net.parameters() if id(p) in e]), dict(params=[p for p in net.parameters() if id(p) not in e])], lr=1e-4, weight_decay=.03); lr = torch.optim.lr_scheduler.OneCycleLR(opt, [1e-4, 3e-4], total_steps=steps, pct_start=.08); avg = copy.deepcopy(net); print(len(L), 'old lines', len(M), 'new lines', len(H), 'unlabelled stretches,', len(V), 'clusters on the list', flush=True)

    def make(s):
        r = np.random.default_rng(3 * 10 ** 7 + s); O = []
        for _ in range(16): u = r.random(); O.append(T.sample(M, ids, r, B_) if u < .33 else T.sample(H, ids, r) if u < .43 else T.sample(L, ids, r, A))
        return O
    keep = out + '.run'; start = 0
    if os.path.exists(keep):  # go on after a stop
        z = torch.load(keep, map_location='cpu', weights_only=True); assert z['steps'] == steps and z['vocab'] == V; net.load_state_dict(z['net']); avg.load_state_dict(z['avg']); opt.load_state_dict(z['opt']); lr.load_state_dict(z['lr']); start = z['step']; del z; print('going on from', start, flush=True)
    pool = ThreadPoolExecutor(4); ahead = [pool.submit(make, start + i) for i in range(6)]; t0 = time.time(); quick = val[::5]
    for s in range(start + 1, steps + 1):
        B = ahead.pop(0).result(); ahead.append(pool.submit(make, s + 5)); lp = net(torch.from_numpy(np.stack([b[0] for b in B]))[:, None].to(dev)).float().log_softmax(-1).transpose(0, 1).cpu(); y = torch.tensor([c for b in B for c in b[1]]); n = torch.tensor([len(b[1]) for b in B]); size = torch.full((16,), lp.shape[0])
        own = torch.log(torch.zeros(*lp.shape[:2], len(bases) + 1).index_add(2, base, lp.exp()) + 1e-8); loss = nn.functional.ctc_loss(lp, y, size, n, zero_infinity=True) + T.CONSONANT * nn.functional.ctc_loss(own, base[y], size, n, zero_infinity=True); opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(net.parameters(), 2); opt.step(); lr.step()
        with torch.no_grad():
            k = min(.997, s / (s + 10)); P, Q = avg.state_dict(), net.state_dict()
            for q in P: P[q].copy_(P[q] * k + Q[q] * (1 - k) if P[q].is_floating_point() else Q[q])
        if s in (20, 100) or s % 250 == 0: print(s, f'{time.time() - t0:.0f}s loss {loss.item():.2f}', flush=True)
        if s % 500 == 0 or s == steps: print('   checking lines, every fifth: clusters %.3f pairs %.3f consonants %.3f' % T.check(avg, quick), flush=True); torch.save(dict(net=avg.state_dict(), vocab=V, step=s), out)
        if s % 250 == 0 or s == steps: torch.save(dict(net=net.state_dict(), avg=avg.state_dict(), opt=opt.state_dict(), lr=lr.state_dict(), step=s, steps=steps, vocab=V), keep + '.new'); os.replace(keep + '.new', keep)
