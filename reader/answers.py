"""python reader/answers.py ask.pkl answers.txt   how right was the reader, by how sure it was?"""
import pickle, sys
from collections import Counter
import numpy as np
from order import tidy


def load(ask, answers):
    """[(piece, clusters after correcting, {place: (before, after)})] for the pieces marked done"""
    O = pickle.load(open(ask, 'rb')); R = []
    for l in open(answers, encoding='utf8').read().split('\n')[1:]:
        p = l.split()
        if len(p) < 2 or p[1] != 'ok': continue
        o = O[int(p[0]) - 1]; t = [x[0] for x in o['read']]; E = {}
        for a in p[2:]:
            j, v = a.split(':', 1); j = int(j) - 1; w = v[len(t[j]) + 1:]; assert v.startswith(t[j] + '>'), v; E[j] = (t[j], '' if w == '-' else w if '\u1780' > w[:1] else tidy(w).replace('ុុ', 'ុ'))
        R.append((int(p[0]), o, [E[j][1] if j in E else c for j, c in enumerate(t)], E))
    return R


if __name__ == '__main__':
    R = load(*sys.argv[1:3]); a = Counter(); m = Counter(); two = 0; per = []; k = Counter()
    for i, o, t, E in R:
        for j, (c, _, s, alt, was) in enumerate(o['read']):
            u = s < .85 or was is not None; a[u] += 1; m[u] += j in E; two += j in E and E[j][1] in (alt, was)
            if c[0] in 'តគ': k[c[0], j in E and E[j][1][:1] != c[0]] += 1
        per.append((len(E), len(t)))
    p = np.array(per); r = np.random.default_rng(0); b = [(lambda q: q[0] / q[1])(p[r.integers(len(p), size=len(p))].sum(0)) for _ in range(4000)]
    print(len(R), 'pieces', p[:, 1].sum(), 'clusters', p[:, 0].sum(), f'wrong {p[:, 0].sum() / p[:, 1].sum():.1%}', np.percentile(b, [2.5, 97.5]).round(3), '| red', m[True], 'of', a[True], '| black', m[False], 'of', a[False], '| the second guess was right in', two)
    u = .235; g = [u * r.beta(m[True] + .5, a[True] - m[True] + .5) + (1 - u) * r.beta(m[False] + .5, a[False] - m[False] + .5) for _ in range(9000)]; print('over whole lines, about', round(u * m[True] / a[True] + (1 - u) * m[False] / a[False], 3), np.percentile(g, [2.5, 97.5]).round(3)); print(dict(k)); print([f'{x}>{y or "nothing"}' for *_, E in R for x, y in E.values()])
    print('black ones that were wrong:', [(i, E[j]) for i, o, t, E in R for j in E if o['read'][j][2] >= .85 and o['read'][j][4] is None])
