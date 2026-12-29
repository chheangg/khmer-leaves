"""where a cluster begins and ends, from the place where the reader notices it
python reader/edges.py reader.pt   learns it on hand-marked practice lines (models/edges.pkl), then measures it on the checking lines"""
import pickle, sys
from collections import defaultdict
from difflib import SequenceMatcher
import numpy as np
from scipy.ndimage import gaussian_filter1d, median_filter


def ink(g):
    """how much writing stands in each column of a small strip, around the middle line only"""
    b = np.asarray(g, np.float32)[34:100]; b = np.abs(b - median_filter(b, (1, 41))); return gaussian_filter1d(b.clip(0, np.percentile(b, 99)).mean(0), 1.)


def place(D, c, x):
    """expected left and right side of cluster c noticed at x"""
    l, r = D.get(c) or D.get((c[0], 'េ' in c or 'ែ' in c or 'ោ' in c or '្រ' in c, 'ា' in c or 'ោ' in c)) or D[None]; return x + l, x + r


def cuts(D, C, X, g):
    """the cut before every cluster and after the last: where the two sides meet, moved to the emptiest column close by"""
    S = [place(D, c, x) for c, x in zip(C, X)]; W = g.shape[1]; k = ink(g); m = [S[0][0] - 2] + [(a[1] + b[0]) / 2 for a, b in zip(S, S[1:])] + [S[-1][1] + 2]; o = []
    for i, x in enumerate(m):
        lo, hi = int(max(0, x - 7)), int(min(W, x + 8))
        if hi - lo > 3: q = np.arange(lo, hi); x = float(q[np.argmin(k[lo:hi] / (k.mean() + 1e-6) + .004 * (q - x) ** 2)])
        o.append(min(max(x, 0), W))
    return np.maximum.accumulate(np.array(o))


if __name__ == '__main__':
    import torch
    from lines import best, fit, open_lines
    L, val = pickle.load(open('models/lines.cache', 'rb')); N, _ = open_lines(sys.argv[1]); dev = 'mps' if torch.backends.mps.is_available() else 'cpu'; N.to(dev); P = defaultdict(list); E = {'halfway': [], 'learned': []}
    def look(l):
        g, t, e = l
        with torch.no_grad(): r = [(c, s * 4 + 2) for c, s, *_ in best(N(torch.from_numpy(fit(g))[None, None].to(dev))[0].float().cpu(), N.vocab)]
        return r, [(m.a + i, m.b + i) for m in SequenceMatcher(None, [x[0] for x in r], list(t), autojunk=False).get_matching_blocks() for i in range(m.size)]
    for l in L[::12]:
        r, M = look(l)
        for i, j in M:
            c, x = r[i]; d = (l[2][j, 0] - x, l[2][j, 1] - x)
            for k in (c, (c[0], 'េ' in c or 'ែ' in c or 'ោ' in c or '្រ' in c, 'ា' in c or 'ោ' in c), None): P[k].append(d)
    D = {k: tuple(np.median(v, 0)) for k, v in P.items() if k is None or len(v) >= 5}; pickle.dump(D, open('models/edges.pkl', 'wb'))
    for l in val[::5]:
        r, M = look(l); C = [x[0] for x in r]; X = [x[1] for x in r]; Q = cuts(D, C, X, l[0]); at = dict(M)
        for i in range(1, len(r)):
            if i - 1 in at and at.get(i) == at[i - 1] + 1:
                a, b = l[2][at[i - 1], 1], l[2][at[i], 0]; lo, hi = min(a, b), max(a, b)
                for n, x in (('halfway', (X[i - 1] + X[i]) / 2), ('learned', Q[i])): E[n].append(max(lo - x, x - hi, 0))
    for n, v in E.items(): v = np.array(v); print(f'{n}: {len(v)} cuts; into a letter by more than 3 px {np.mean(v > 3):.1%}, more than 6 px {np.mean(v > 6):.1%}, more than 10 px {np.mean(v > 10):.1%}')
