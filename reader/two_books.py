"""python reader/two_books.py models/big reader.pt data/tipitaka_km   the new-leaf exam marked twice: against SuttaCentral's Pali and against the Cambodian edition's"""
import pickle, sys
import numpy as np
from anchor import KH, std
from detail import strips
from khmer_canon import KhmerCanon
from leaf import read_line
from lines import open_lines
from real import inside

D = sys.argv[1]; net, _ = open_lines(sys.argv[2]); net.to('cpu'); C = KhmerCanon(sys.argv[3], ('pali',)); print(len(C.bones), 'consonants of Pali', flush=True)
at, X = pickle.load(open(D + '/exam.pkl', 'rb')); R = []
for g, (f, k, B) in zip(strips(D + '/exam.bin', at), X):
    q = [c[0] for c in read_line(net, g) if KH.match(c[0])]
    if len(q) < 8: continue
    p, far, o, near = C.find(''.join(q)); a = [std(c) for c in q]; K = [std(c) for c in C.book(o, len(q) + 10, 12)] if near else []
    R.append((f, near, len(q), inside(a, [std(c) for c in B]), inside(a, K) if K else len(q), C.where(o)))
n = np.array([r[1:5] for r in R], float); ok = n[:, 0] >= .6; print(len(R), 'lines, found in the Cambodian Pali:', ok.sum(), 'on', len({r[0] for r, y in zip(R, ok) if y}), 'leaves of', len({r[0] for r in R}))
for name, m in (('all lines', ok | True), ('lines found in both', ok)): print(name, f'SuttaCentral {n[m, 2].sum() / n[m, 1].sum():.1%}', f'Cambodian {n[m, 3].sum() / n[m, 1].sum():.1%}')
d = n[ok, 3] - n[ok, 2]; print('closer to the Cambodian text:', (d < 0).sum(), 'closer to SuttaCentral:', (d > 0).sum(), 'the same:', (d == 0).sum())
