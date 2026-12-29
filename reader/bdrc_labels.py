"""labels for BDRC lines nobody has typed: only where every reader agrees and is sure (reader/bdrc_read.py must have run)
python reader/bdrc_labels.py check          how right such labels are, on text a person typed or corrected
python reader/bdrc_labels.py make out.pkl   the practice stretches [(strip twice as big, clusters, edges)]"""
import pickle, sys
from difflib import SequenceMatcher
import numpy as np
from all_mistakes import pairs
from bdrc_read import lines
ALL = ('r5a_x_r5b', 'big384', 'soup1', 'sharp', 'average'); UNTAUGHT = ('sharp', 'soup1', 'average')  # these three never saw the corrected pictures
SURE, LEAST = .9, 5


def trusted(R, sure):
    """the first reader's clusters, and for each: do all others see it there, and how sure is the least sure"""
    a = [x[0] for x in R[0]]; low = np.array([x[2] for x in R[0]] or [0.])
    for r in R[1:]:
        s = np.zeros(len(low))
        for m in SequenceMatcher(None, a, [x[0] for x in r], autojunk=False).get_matching_blocks(): s[m.a:m.a + m.size] = [x[2] for x in r[m.b:m.b + m.size]]
        low = np.minimum(low, s)
    return a, low >= sure


def runs(ok, least):
    i = 0
    while i < len(ok):
        j = i
        while j < len(ok) and ok[j]: j += 1
        if j - i >= least: yield i, j
        i = max(j, i + 1)


def wrong(a, ok, t, least):
    """(labels kept, wrong ones, clusters skipped without notice inside a stretch)"""
    P = pairs(t, a); right = []; gap = []; miss = 0
    for x, y in P:
        if y is None: miss += 1; continue
        right.append(x == y); gap.append(miss); miss = 0
    n = bad = skip = 0
    for i, j in runs(ok, least): n += j - i; bad += (j - i) - sum(right[i:j]); skip += sum(gap[i + 1:j])
    return n, bad, skip


def pieces(job):
    from edges import cuts
    D, a, ok, at, g = job; O = []
    if not any(True for _ in runs(ok, LEAST)): return O, len(a)
    m = cuts(D, a, at, g.reshape(g.shape[0] // 2, 2, -1, 2).mean((1, 3)))
    for p, q in runs(ok, LEAST):
        l, r = int(m[p]), int(np.ceil(m[q])); e = np.stack([m[p:q], m[p + 1:q + 1]], 1) - l
        if (e[:, 1] - e[:, 0]).min() >= 6: O.append((g[:, 2 * l:2 * r].copy(), a[p:q], e))  # else a cut went wrong
    return O, len(a)


if __name__ == '__main__':
    X = lines()[0]
    if sys.argv[1] == 'check':
        from check_sharp import lines as typed
        from lines import best
        import torch
        T = typed()[2]; S = {n: (lambda r: [[(c, s, float(h)) for c, s, h, _ in best(torch.from_numpy(np.log(p.astype(np.float32).clip(1e-9))), r[1])] for p in r[0]])(pickle.load(open(f'models/see/{n}.out', 'rb'))) for n in ALL[:3]}
        B = {n: pickle.load(open(f'models/see/bdrc_{n}.pkl', 'rb')) for n in ALL}
        for what, names, get, truth in (('SleukRith checking leaves, 3 readers', ALL[:3], lambda n: S[n], T), ('BDRC pictures a person corrected, the 3 readers not taught with them', UNTAUGHT, lambda n: B[n]['taught'], [x[2] for x in X['taught']]), ('BDRC test pictures, all 5 readers', ALL, lambda n: B[n]['test'], [x[2] for x in X['test']])):
            print(what, '|', sum(map(len, truth)), 'clusters')
            for least in (1, LEAST):
                for sure in (0, .5, .9, .95, .99):
                    Q = np.array([wrong(*trusted([get(n)[i] for n in names], sure if sure else 1e-9), t, least) for i, t in enumerate(truth)]).sum(0); print(f'   stretches of {least}+, sure {sure:4}: kept {Q[0] / sum(map(len, truth)):.0%}, right {1 - (Q[1] + Q[2]) / max(1, Q[0]):.1%} ({Q[1]} wrong, {Q[2]} skipped, of {Q[0]})')
    else:
        N = ('big384',) + tuple(n for n in ALL if n != 'big384'); D = pickle.load(open('models/edges.pkl', 'rb'))  # letter sides were learned for big384 (reader/edges.py)
        B = [pickle.load(open(f'models/see/bdrc_{n}.pkl', 'rb'))['new'] for n in N]; O = []; tot = 0
        from multiprocessing import get_context
        def jobs():
            for i, (f, g, _) in enumerate(X['new']):
                a, ok = trusted([b[i] for b in B], SURE)
                yield D, a, ok, [x[1] * 4 + 2 for x in B[0][i]], np.array(g[:, :g.shape[1] // 2 * 2])
        with get_context('spawn').Pool(4) as P:
            for o, n in P.imap(pieces, jobs(), chunksize=8): O += o; tot += n
        pickle.dump(O, open(sys.argv[2], 'wb')); print(len(O), 'stretches', sum(len(o[1]) for o in O), 'clusters of', tot, 'read;', len({c for o in O for c in o[1]}), 'different')
