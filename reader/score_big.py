"""python reader/score_big.py models/big reader.pt [...]   hand-typed checking lines and new leaves, cut from pictures twice as big"""
import pickle, sys
import numpy as np
import torch
from anchor import KH, std
from detail import strips
from khmer_score import pairs
from leaf import read_line
from lines import open_lines
from order import distance
from real import inside
from relaxed import fold, GROUPS

D = sys.argv[1]; at, I = pickle.load(open(D + '/hand.pkl', 'rb')); V = [(g, t) for g, (w, t, e) in zip(strips(D + '/hand.bin', at), I) if w == 'val']
at, X = pickle.load(open(D + '/exam.pkl', 'rb')); X = [(f, g, [std(c) for c in B]) for g, (f, k, B) in zip(strips(D + '/exam.bin', at), X)]; f = fold(list(GROUPS)); same = lambda c: f(c.replace('្ដ', '្ត')); old = None
for r in sys.argv[2:]:
    net, z = open_lines(r); net.to('mps' if torch.backends.mps.is_available() else 'cpu')
    Q = [([q[0] for q in read_line(net, g)], list(t)) for g, t in V]; n = sum(len(t) for _, t in Q); d = lambda h: sum(distance(h(t), h(q)) for q, t in Q) / sum(len(h(t)) for _, t in Q)
    print(r, 'step', z['step'], '| SleukRith clusters', f"{d(list):.2%} pairs {d(pairs):.2%} consonants {d(lambda s: [c[0] for c in s]):.2%} relaxed {d(lambda s: [same(c) for c in s]):.2%}", flush=True)
    L = {}
    for k, g, B in X: q = [std(c[0]) for c in read_line(net, g) if KH.match(c[0])]; a = L.setdefault(k, [0, 0, 0]); a[0] += inside(q, B); a[1] += len(q); a[2] += inside([same(c) for c in q], [same(c) for c in B])
    a = np.array([L[k] for k in sorted(L)]); print('   new leaves, differ from the book', f'{a[:, 0].sum() / a[:, 1].sum():.2%} relaxed {a[:, 2].sum() / a[:, 1].sum():.2%}', flush=True)
    if old is not None:
        r = np.random.default_rng(0); T = [(lambda i: a[i, 0].sum() / a[i, 1].sum() - old[i, 0].sum() / old[i, 1].sum())(r.integers(len(a), size=len(a))) for _ in range(4000)]; e = a[:, 0] / a[:, 1] - old[:, 0] / old[:, 1]
        print('   against the reader before: better on', (e < -.005).sum(), 'worse on', (e > .005).sum(), 'leaves; 95% range', np.percentile(T, [2.5, 97.5]).round(3), flush=True)
    old = a
