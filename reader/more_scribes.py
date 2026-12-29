"""python reader/more_scribes.py data/sleukrith_full models/more   the 179 leaves of the last exam (done and published) in two parts, by whole bundle:
'learn' for training, 'kept' stays a test. Fixed before any training: the bundles in order of name, every second one is kept; of the two big ones, pp_ttp_02 is for learning and kandal_tekvil_01 is kept."""
import glob, os, pickle, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from data import manuscript, page, part

bundle = lambda f: '_'.join(manuscript(f).split('_')[:2 if manuscript(f).startswith('nl_') else 3])


def split(B):
    big = {'pp_ttp_02': 'learn', 'kandal_tekvil_01': 'kept'}; r = [b for b in sorted(B) if b not in big]; return {**big, **{b: ('learn', 'kept')[i % 2] for i, b in enumerate(r)}}


def lines(f):
    from lines import page_lines
    from read import RULES
    return [(np.asarray(g).clip(0, 255).round().astype(np.uint8), list(t), e) for g, t, e in page_lines(page(f, root), RULES)]


root = sys.argv[1] if len(sys.argv) > 1 else ''
if __name__ == '__main__':
    F = [f for f in sorted(glob.glob(root + '/anno/*.xml')) if part(f) == 'test']; S = split({bundle(f) for f in F})
    with ProcessPoolExecutor(3) as P: X = list(P.map(lines, F, chunksize=4))
    O = [(S[bundle(f)], bundle(f), os.path.basename(f), *l) for f, L in zip(F, X) for l in L]; pickle.dump(O, open(sys.argv[2] + '.pkl', 'wb'))
    for w in ('learn', 'kept'): print(w, len({o[2] for o in O if o[0] == w}), 'leaves', sum(o[0] == w for o in O), 'lines', sum(len(o[4]) for o in O if o[0] == w), 'clusters', sorted(b for b in S if S[b] == w))
