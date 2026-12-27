"""python reader/audit.py pali_folder harvest.pkl [closeness]   how often is the harvested text wrong? checked against published Pali"""
import pickle, re, sys
from collections import Counter
from difflib import SequenceMatcher
from multiprocessing import get_context
import numpy as np
from khmer_score import cut
from passage import Canon, bones

C = None
KH = re.compile('[ក-ឳ]')


def one(a):
    leaf, k, text = a; p, far, o, near = C.find(''.join(text)); return leaf, k, near, o


def book(o, n):
    i = int(np.searchsorted(C.at, o, 'right')) - 1; w = cut(C.text[i]); s = np.cumsum([0] + [len(bones(c)) for c in w]); a = o - C.at[i]
    return w[max(0, int(np.searchsorted(s, a)) - 6):int(np.searchsorted(s, a + n + 90))]


if __name__ == '__main__':
    C = Canon(sys.argv[1]); D = pickle.load(open(sys.argv[2], 'rb')); lim = float(sys.argv[3]) if len(sys.argv) > 3 else .6
    J = [(f, k, r[1]) for f, R in D.items() for k, r in enumerate(R) if len(r[1]) > 15]
    with get_context('fork').Pool(4) as P: F = [x for x in P.map(one, J, 20) if x[2] >= lim]
    print(len(J), 'lines,', len(F), 'found in the books, on', len({f[0] for f in F}), 'leaves'); same = Counter(); tot = Counter(); bad = Counter(); keep = []
    std = lambda c: c.replace('្ព', '្វ').replace('្ដ', '្ត').replace('ឌ', 'ដ')  # spellings that differ between scribes and print
    for f, k, near, o in F:
        g, text, x, p = D[f][k]; at = [i for i, c in enumerate(text) if KH.match(c)]; a = [std(text[i]) for i in at]; b = [std(c) for c in book(o, len(bones(''.join(text)))) if KH.match(c)]
        M = SequenceMatcher(None, a, b, autojunk=False); B = [m for m in M.get_matching_blocks() if m.size >= 2]
        if not B: continue
        for t, i, j, u, v in M.get_opcodes():
            if i < B[0].a or j > B[-1].a + B[-1].size: continue
            for n in range(i, j):
                s = 'sure and agreed' if p[at[n]] >= .9 else 'the rest'; tot[s] += 1; same[s] += t == 'equal'
                if t == 'replace' and j - i == v - u and s[0] == 's': bad[f'{a[n]} for {b[u + n - i]}'] += 1
        keep.append((f, k, round(near, 2)))
    for s in tot: print(s, tot[s], f'differs from the book: {1 - same[s] / tot[s]:.1%}')
    print(bad.most_common(30)); print(Counter(f for f, *_ in keep).most_common(12))
