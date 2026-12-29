"""python reader/ask.py models/big reader.pt out.pkl how_many folder_of_test_leaves [earlier.pkl ...]   which pieces of new leaves are most worth a person's time? one per manuscript, readable, with a few letters the reader is unsure of"""
import os, pickle, re, sys
import numpy as np
from detail import strips
from leaf import read_line
from lines import open_lines
from words import open_words

D, reader, out = sys.argv[1:4]; many = int(sys.argv[4]); net, _ = open_lines(reader); net.to('mps'); W = open_words()
at, I = pickle.load(open(D + '/new.pkl', 'rb')); G = strips(D + '/new.bin', at); exam = {r[0] for r in pickle.load(open(D + '/exam.pkl', 'rb'))[1]}; saved = set(os.listdir(sys.argv[5]))
book = lambda f: re.split('[-_]', f)[0]; asked = {o['leaf'] for f in sys.argv[6:] for o in pickle.load(open(f, 'rb'))}; no = {book(f) for f in exam | saved | asked}; rng = np.random.default_rng(7); M = {}
for i, r in enumerate(I):
    if book(r[0]) not in no: M.setdefault(book(r[0]), []).append(i)
print(len(I), 'lines;', len({book(r[0]) for r in I}), 'manuscripts,', len(M), 'left after leaving out the exam ones', flush=True); C = []
for b in rng.permutation(sorted(M))[:2 * many]:
    best = None
    for i in rng.permutation(M[b])[:2]:
        q = read_line(net, G[i], W); g = G[i]
        if len(q) < 16: continue
        s = np.array([min(x[2], .5 if x[4] is not None else 1) for x in q]); n = 18
        for a in range(0, len(q) - n + 1, 3):
            u = int((s[a:a + n] < .85).sum()); v = -abs(u - 5) - 4 * int((s[a:a + n] < .35).sum() > 3)
            if u and (best is None or v > best[0]): best = (v, int(i), a, u, q[a:a + n], (q[a - 1][1] if a else None, q[a + n][1] if a + n < len(q) else None))
    if best: C.append((b, *best))
C.sort(key=lambda c: -c[1]); C = C[:many]; O = []
for b, v, i, a, u, q, (l, r) in C:
    x0 = max(0, (q[0][1] * 4 + 2 - 34) if l is None else (l + q[0][1]) * 2 + 2); x1 = min(G[i].shape[1] / 2, (q[-1][1] * 4 + 40) if r is None else (r + q[-1][1]) * 2 + 2)
    x0 = max(0, x0 - 16); x1 = min(G[i].shape[1] / 2, x1 + 16)  # a little of the neighbours, so no letter is cut
    O.append(dict(leaf=I[i][0], line=i, start=a, x0=float(x0), x1=float(x1), img=np.asarray(G[i][24:232, int(x0 * 2):int(x1 * 2)]).copy(), read=[(c, (t * 4 + 2 - x0) / (x1 - x0), round(s, 2), alt, was) for c, t, s, alt, was in q], unsure=u))
pickle.dump(O, open(out, 'wb')); print(len(O), 'pieces,', sum(len(o['read']) for o in O), 'clusters,', sum(o['unsure'] for o in O), 'unsure')
