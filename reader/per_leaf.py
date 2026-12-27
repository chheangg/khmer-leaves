"""python reader/per_leaf.py exam.pkl a.pt b.pt   the same exam leaf by leaf, and what a wrong match with the book does to it"""
import pickle, sys
from collections import defaultdict
import numpy as np
import torch
from anchor import KH, std
from leaf import read_line
from lines import LineReader
from real import inside
X = pickle.load(open(sys.argv[1], 'rb')); S = []
for f in sys.argv[2:4]:
    z = torch.load(f, map_location='cpu', weights_only=True); net = LineReader(z['vocab'], fine='fine.0.weight' in z['net']); net.load_state_dict(z['net']); net.to('mps').eval(); L = defaultdict(lambda: [0, 0])
    for a, _, g, B in X: q = [std(r[0]) for r in read_line(net, g) if KH.match(r[0])]; L[a][0] += inside(q, [std(c) for c in B]); L[a][1] += len(q)
    S.append(L)
K = sorted(S[0], key=lambda k: S[0][k][0] / S[0][k][1]); D = np.array([[s[k][0] / s[k][1] for s in S] for k in K])
for k, d in zip(K, D): print(k[5:11], *(f'{x:.0%}' for x in d), end=' | ')
print('\nbetter', (D[:, 1] < D[:, 0] - .005).sum(), 'worse', (D[:, 1] > D[:, 0] + .005).sum(), 'middle leaf', np.median(D, 0).round(3)); r = np.random.default_rng(0)
n = np.array([[s[k] for s in S] for k in K]); T = [(lambda m: m[1, 0] / m[1, 1] - m[0, 0] / m[0, 1])(n[r.integers(len(K), size=len(K))].sum(0)) for _ in range(4000)]; print('change, 95% range over leaves', np.percentile(T, [2.5, 97.5]).round(3))
