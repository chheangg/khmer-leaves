"""python reader/glyphs.py sleukrith_folder models/big   where every hand-outlined letter, foot and sign sits on the straightened strips; writes glyphs.pkl
Glyphs.mix makes clusters nobody wrote: a real letter, foot or sign is lifted out of a real line and another real one is put in its place.
Building new practice words from labelled pieces is an idea from Valy, Verleysen and Chhun, ICFHR 2020."""
import glob, os, pickle, sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.ndimage import binary_dilation, gaussian_filter, grey_closing, label
from khmer_score import cut
from lines import MID, middle_line
from order import is_base, syllable, write

SIGN = 'ិីឹឺ់ំ៌៍'  # drawn above the letter
kind = lambda l: 'letter' if len(l) == 1 and 'ក' <= l <= 'អ' else 'foot' if len(l.rstrip('១២')) == 2 and l[0] == '្' and l != '្រ' else 'sign' if len(l) == 1 and l in SIGN else None


def places(f):
    """for every line of a leaf, in the order of page_lines: for every cluster its [(label, box on the strip)], or None"""
    import json
    from data import page
    from read import RULES
    p = page(f, os.path.dirname(os.path.dirname(f))); L = list(zip(p['labels'], p['boxes'])); rows = defaultdict(list); O = []
    for i, l in enumerate(p['lines']):
        if l >= 0 and L[i][0]: rows[l].append(i)
    for r in rows.values():
        if sum(is_base(L[i][0]) for i in r) < 4: continue
        x, y = middle_line(L, r, RULES); s = write(L, r, RULES); x0 = min(q[1][0] for q in s) - 20; o = []
        for t, _, who in s:
            c = cut(t); g = []
            for i in who: b = L[i][1]; m = np.interp((b[0] + b[2]) / 2, x, y); g.append((L[i][0], [float(v) for v in (b[0] - x0, b[1] - m + MID, b[2] - x0, b[3] - m + MID)]))
            o += [(c[0], g)] if len(c) == 1 else [(q, None) for q in c]
        O.append(o)
    return O


def empty(g):
    """the leaf without its ink"""
    return gaussian_filter(grey_closing(g[::2, ::2], (11, 11)), 3).repeat(2, 0).repeat(2, 1)[:g.shape[0], :g.shape[1]]


def alone(b, others):
    """does nothing else stand in this box?"""
    return all(min(b[2], o[2]) - max(b[0], o[0]) < 3 or min(b[3], o[3]) - max(b[1], o[1]) < 3 for o in others)


class Glyphs:
    def __init__(self, L, W, allowed):
        """L: (strip, clusters, edges), W: the places on the same lines, allowed: clusters that may be made"""
        self.L, self.W, self.ok = L, W, allowed; self.by = {k: defaultdict(list) for k in ('letter', 'foot', 'sign')}
        for i, w in enumerate(W):
            every = [b for _, g in w for _, b in g or []]
            for j, (c, g) in enumerate(w):
                for l, b in g or []:
                    k = kind(l)
                    if k and 6 < b[2] - b[0] < 70 and b[1] > 2 and b[3] < 126 and alone(b, [o for o in every if o is not b and abs(o[0] - b[0]) < 90]): self.by[k][l].append((i, b))
        self.odds = {k: (list(d), np.cumsum([len(v) ** .3 for v in d.values()]) / sum(len(v) ** .3 for v in d.values())) for k, d in self.by.items()}

    def mix(self, i, rng, share=.35):
        g, text, e = self.L[i]; g = np.array(g, np.float32); text = list(text); back = empty(g); ink = np.percentile(back[80:176] - g[80:176], 97) + 1; made = 0
        for j, (c, G) in enumerate(self.W[i]):
            if not G or rng.random() > share: continue
            U = [n for n, (l, b) in enumerate(G) if kind(l) and b[1] > 2 and b[3] < 126]
            if not U: continue
            n = U[rng.integers(len(U))]; l, b = G[n]; k = kind(l); size = (b[2] - b[0]) * (b[3] - b[1]); over = [max(0, min(b[2], z[2]) - max(b[0], z[0])) * max(0, min(b[3], z[3]) - max(b[1], z[1])) / size for _, z in G]
            if any(o != n and .2 < v < .85 for o, v in enumerate(over)): continue  # the old one could not be wiped out cleanly
            K, P = self.odds[k]; new = K[min(len(K) - 1, int(np.searchsorted(P, rng.random())))]; q = [x[0] for x in G]; q[n] = new; t = syllable(q[0], q[1:])
            if new == l or t not in self.ok or cut(t) != [t]: continue
            D = self.by[k][new]; w0, h0 = b[2] - b[0], b[3] - b[1]
            for _ in range(12):  # a piece of about the same size, so that it fits the hand
                m, d = D[rng.integers(len(D))]; w1, h1 = d[2] - d[0], d[3] - d[1]
                if .75 < h1 / h0 < 1.33 and (k != 'letter' or .6 < w1 / w0 < 1.5): break
            else: continue
            H = self.L[m][0]; r = lambda v: [int(round(2 * z)) for z in (v[0] - 1, v[1] - 1, v[2] + 1, v[3] + 1)]; X, Y = r(d), r(b)
            l0, l1 = max(0, X[0] - 40), X[2] + 40; q = np.asarray(H[:, l0:l1], np.float32); q = np.clip(empty(q) - q, 0, None); q = q[max(0, X[1]):X[3], X[0] - l0 if X[0] > 40 else max(0, X[0]):][:, :X[2] - max(0, X[0])]
            if q.size == 0: continue
            top = np.percentile(q, 92) + 1
            if top < 30 or not .08 < (q > .4 * top).mean() < .45: continue  # too faint, or a stain
            size_ = np.sort(np.bincount(label(q > .3 * top, np.ones((3, 3)))[0].ravel())[1:])[::-1]
            if size_[:2 if k == 'letter' else 3].sum() < .85 * size_.sum() or (k == 'letter' and size_[0] < .5 * size_.sum()): continue  # broken into crumbs
            q = np.clip(q / top - .15, 0, 1.3) * ink  # only the ink, as dark as on this line
            hide = np.zeros(g.shape, bool); hide[max(0, Y[1]):Y[3], max(0, Y[0]):Y[2]] = True
            for o, (_, z) in enumerate(G):  # the other parts of this cluster stay
                if o != n and over[o] < .85: z = r(z); hide[max(0, z[1]):z[3], max(0, z[0]):z[2]] = False
            hide &= binary_dilation(back - g > .22 * ink, iterations=4)  # only the ink goes, not the leaf around it
            a = slice(max(0, Y[0]), Y[2]); g[:, a] = np.where(hide[:, a], back[:, a] + rng.normal(0, 3, g[:, a].shape), g[:, a])
            cx = (Y[0] + Y[2]) // 2; foot = Y[3] if k == 'letter' else (Y[1] + Y[3] + q.shape[0]) // 2; y0 = max(0, foot - q.shape[0]); x0 = max(0, cx - q.shape[1] // 2); h = min(q.shape[0], g.shape[0] - y0); w = min(q.shape[1], g.shape[1] - x0)
            if h < 6 or w < 6: continue
            z = g[y0:y0 + h, x0:x0 + w]; z[:] = np.minimum(z, back[y0:y0 + h, x0:x0 + w] - q[:h, :w]); text[j] = t; made += 1  # ink on ink: the darker one wins
        return g.clip(0, 255), text, e, made


if __name__ == '__main__':
    from data import part
    root, D = sys.argv[1:3]; F = [f for f in sorted(glob.glob(root + '/anno/*.xml')) if part(f) != 'test']  # the same order as reader/detail.py
    with ProcessPoolExecutor(4) as P: W = [w for x in P.map(places, F, chunksize=4) for w in x]
    _, I = pickle.load(open(D + '/hand.pkl', 'rb')); assert len(W) == len(I) and all([c for c, _ in w] == list(x[1]) for w, x in zip(W, I)); pickle.dump(W, open(D + '/glyphs.pkl', 'wb')); print(len(W), 'lines,', sum(g is not None for w in W for _, g in w), 'clusters with known parts')
