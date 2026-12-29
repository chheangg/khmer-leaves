"""python reader/all_mistakes.py reader.pt [out.json]   every mistake on the checking lines, split into letter, foot and vowel, and counted by pair of shapes"""
import json, pickle, sys
from collections import Counter
from difflib import SequenceMatcher
import numpy as np
import torch
from lines import best, fit, open_lines, parts


def pairs(t, q):
    """the cheapest way from what was read (q) to what is right (t): [(right or None, read or None)]"""
    n, m = len(t), len(q); D = np.zeros((n + 1, m + 1)); D[:, 0] = np.arange(n + 1); D[0] = np.arange(m + 1); near = lambda a, b: 0 if a == b else 1 - .4 * SequenceMatcher(None, a, b).ratio()
    C = np.array([[near(a, b) for b in q] for a in t]).reshape(n, m)
    for i in range(1, n + 1):
        for j in range(1, m + 1): D[i, j] = min(D[i - 1, j] + 1, D[i, j - 1] + 1, D[i - 1, j - 1] + C[i - 1, j - 1])
    O = []; i, j = n, m
    while i or j:
        if i and j and D[i, j] == D[i - 1, j - 1] + C[i - 1, j - 1]: i -= 1; j -= 1; O.append((t[i], q[j]))
        elif i and D[i, j] == D[i - 1, j] + 1: i -= 1; O.append((t[i], None))
        else: j -= 1; O.append((None, q[j]))
    return O[::-1]


def split(c): P = parts(c); return c[0], ''.join(sorted(p[1:] for p in P if p[0] == 'f')), ''.join(sorted(p[1:] for p in P if p[0] == 'v'))


if __name__ == '__main__':
    N, _ = open_lines(sys.argv[1]); dev = 'mps' if torch.backends.mps.is_available() else 'cpu'; N.to(dev); L, val = pickle.load(open('models/lines.cache', 'rb')); seen = Counter(c for l in L for c in l[1]); tot = 0; K = Counter(); P = {k: Counter() for k in ('letter', 'foot', 'vowel')}; many = {k: Counter() for k in P}; rare = Counter(); E = []
    with torch.no_grad():
        for n, (g, t, _) in enumerate(val):
            q = [x[0] for x in best(N(torch.from_numpy(fit(g))[None, None].to(dev))[0].float().cpu(), N.vocab)]; tot += len(t)
            for c in t:
                for k, v in zip(P, split(c)): many[k][v or '-'] += 1
            for a, b in pairs(list(t), q):
                if a == b: continue
                E.append((n, a, b)); rare['never' if not seen[a] else '1-9' if seen[a] < 10 else '10+'] += a is not None
                if a is None or b is None: K['extra' if a is None else 'missed'] += 1; continue
                d = [k for k, u, v in zip(P, split(a), split(b)) if u != v]; K[' + '.join(d) or 'order'] += 1
                for k, u, v in zip(P, split(a), split(b)):
                    if u != v: P[k][u or '-', v or '-'] += 1
    print(tot, 'clusters', len(E), 'mistakes', f'{len(E) / tot:.2%}'); print('what was wrong:', K.most_common()); print('how often the right one was practised:', dict(rare))
    for k in P:
        two = Counter()
        for (u, v), n in P[k].items(): two[tuple(sorted((u, v)))] += n
        print(f'\n{k}: {sum(P[k].values())} wrong,', len(two), 'different pairs;', ' '.join(f'{u}/{v}:{n}' for (u, v), n in two.most_common(34)))
    if len(sys.argv) > 2: json.dump(dict(pairs={k: [[u, v, n] for (u, v), n in P[k].items()] for k in P}, all=E), open(sys.argv[2], 'w'), ensure_ascii=False)
