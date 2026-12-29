"""python reader/compare_two.py old.pt new.pt   two readers on the same lines: checking lines, the kept exam leaves (new bundles apart), and BDRC lines a Khmer reader corrected
The new reader's word sense also learns from its new training lines. The BDRC answers were typed over the old reader's text, which favours the old one a little."""
import glob, pickle, sys
import numpy as np
import torch
from multiprocessing import get_context
from data import part
from lines import best, fit, open_lines
from more_scribes import bundle
from order import distance
from words import Words, open_words

WORDS = None


def begin(w): global WORDS; torch.set_num_threads(1); WORDS = w


def mark(a):
    """one line's scores (as leaf.read_line gives them) -> mistakes of the eyes alone, and with word sense"""
    y, V, t = a; y = torch.from_numpy(y); return [(distance(t, [c[0] for c in r]), len(t)) for r in (best(y, V), WORDS.read(y, V))]


@torch.no_grad()
def scores(N, X, dev):
    for _, _, g, t in X: yield N(torch.from_numpy(fit(g))[None, None].to(dev))[0].float().cpu().numpy(), N.vocab, t


if __name__ == '__main__':
    old, new = sys.argv[1:3]; dev = 'mps' if torch.backends.mps.is_available() else 'cpu'; L, val = pickle.load(open('models/lines.cache', 'rb')); M = pickle.load(open('models/more.pkl', 'rb')); fam = {bundle(f) for f in glob.glob('data/sleukrith_full/anno/*.xml') if part(f) == 'train'}
    X = [('checking', f'c{i}', g, list(t)) for i, (g, t, _) in enumerate(val)] + [('kept, new bundles' if o[1] not in fam else 'kept, familiar', o[1], o[3], o[4]) for o in M if o[0] == 'kept']
    O = pickle.load(open('data/typed/ask2.pkl', 'rb')); B = pickle.load(open('data/typed/blind1.pkl', 'rb')); done = {}
    for l in open('data/typed/check2_answers.txt').read().split('\n')[1:]:
        if l.strip():
            k, s, *e = l.split(); o = O[int(k) - 1]; t = [x[0] for x in o['read']]
            for x in e: t[int(x.split(':')[0]) - 1] = x.split('>')[1]
            q = done.setdefault(o['line'], [[], 0]); q[0] += t; q[1] += 1
    for n, (t, k) in done.items(): X.append(('BDRC', B[n]['leaf'], B[n]['strip'][:, :int(B[n]['cuts'][k] * 2)], t))
    R = {}; W = open_words()
    for name, f in (('old', old), ('new', new)):
        N, _ = open_lines(f); N.to(dev); w = W if name == 'old' else Words([l[1] for l in L] + [o[4] for o in M if o[0] == 'learn'], N.vocab)
        with get_context('spawn').Pool(4, begin, (w,)) as P: Q = np.array([q for i in range(0, len(X), 16) for q in P.map(mark, list(scores(N, X[i:i + 16], dev)), chunksize=1)], float)  # a few at a time: the scores are big
        R[name, 'eyes'], R[name, 'words'] = Q[:, 0], Q[:, 1]
    G = np.array([x[0] for x in X]); b = np.array([x[1] for x in X]); f = lambda x: x[:, 0].sum() / x[:, 1].sum(); r = np.random.default_rng(0)
    for g in dict.fromkeys(G):
        m = G == g; print(f'{g} ({int(R["old", "eyes"][m, 1].sum())} clusters)')
        for k in ('eyes', 'words'):
            a, z = R['old', k][m], R['new', k][m]; c = b[m]; U = sorted(set(c)); by = lambda x: np.mean([f(x[c == u]) for u in U]); S = np.array([[*a[c == u].sum(0), *z[c == u].sum(0)] for u in U]) if g[0] != 'c' else np.hstack([a, z]); T = [(lambda s: s[2] / s[3] - s[0] / s[1])(S[r.integers(len(S), size=len(S))].sum(0)) for _ in range(3000)]
            print(f'   {k:6} old {f(a):.2%} new {f(z):.2%}' + (f' | every bundle counted alike: {by(a):.2%} -> {by(z):.2%}, better in {sum(f(z[c == u]) < f(a[c == u]) for u in U)} of {len(U)}' if g[0] != 'c' else '') + f' | change {np.percentile(T, 2.5):+.2%} to {np.percentile(T, 97.5):+.2%}', flush=True)
