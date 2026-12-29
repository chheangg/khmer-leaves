"""python reader/exam_sharp.py old.pt new.pt rehearse|exam   two readers, normal or sharp, on hand-typed leaves cut afresh
rehearse: the checking leaves, whose scores are known. exam: the kept leaves. The exam counts only once, for a reader already chosen on the checking leaves; the result is kept in models/exam_<new>.pkl"""
import glob, os, pickle, sys, time
from multiprocessing import get_context
import numpy as np
import torch
from check_sharp import TURN, lines as typed
from compare_two import begin, mark
from data import page, part, resize
from lines import fit, open_lines, page_lines
from more_scribes import bundle, split
from read import RULES
from words import Words, open_words
ROOT = 'data/sleukrith_full.copy'


def leaf(f):
    p = page(f, ROOT); p['big'] = resize(p['raw'], p['k'] * 2); u8 = lambda g: np.asarray(g).clip(0, 255).round().astype(np.uint8)
    return [(bundle(f), u8(a[0]), u8(b[0]), list(a[1])) for a, b in zip(page_lines(p, RULES), page_lines(p, RULES, 2))]


if __name__ == '__main__':
    old, new, how = sys.argv[1:4]; keep = f'models/exam_{os.path.basename(new)[:-3]}.pkl'; assert how == 'rehearse' or not os.path.exists(keep), 'this reader has already sat the exam'; t0 = time.time(); F = sorted(glob.glob(ROOT + '/anno/*.xml')); fam = {bundle(f) for f in F if part(f) == 'train'}
    if how == 'exam': S = split({bundle(f) for f in F if part(f) == 'test'}); F = [f for f in F if part(f) == 'test' and S[bundle(f)] == 'kept']; want = [list(o[4]) for o in pickle.load(open('models/more.pkl', 'rb')) if o[0] == 'kept']
    else: F = [f for f in F if part(f) == 'val']; want = typed()[2]
    text = typed()[3]; dev = 'mps' if torch.backends.mps.is_available() else 'cpu'; R = {}
    with get_context('spawn').Pool(4) as P: X = [l for x in P.imap(leaf, F) for l in x]
    assert sorted(x[3] for x in X) == sorted(want), 'not the same lines as always'; print(len(F), 'leaves', len(X), 'lines', sum(len(x[3]) for x in X), 'clusters', f'{time.time() - t0:.0f}s', flush=True)
    for name, f in (('old', old), ('new', new)):
        N, z = open_lines(f); N.to(dev); big = 'fine.0.weight' in z['net']; turn = os.path.basename(f).startswith(TURN)
        def see():
            with torch.no_grad():
                for _, a, b, t in X: yield N(torch.from_numpy(fit(b if big else a, turn))[None, None].to(dev))[0].float().cpu().numpy(), N.vocab, t
        with get_context('spawn').Pool(4, begin, (open_words() if name == 'old' else Words(text, N.vocab),)) as P: Q = np.array(list(P.imap(mark, see())), float)
        R[name] = Q; print(name, f, f'{time.time() - t0:.0f}s', flush=True)
    b = np.array([x[0] for x in X])
    if how == 'exam': pickle.dump((b, R), open(keep, 'wb'))
    r = np.random.default_rng(0); f = lambda x: x[:, 0].sum() / x[:, 1].sum()
    for g, m in (('all', np.ones(len(X), bool)), ('bundles it knows', np.isin(b, list(fam))), ('new bundles', ~np.isin(b, list(fam)))):
        if not m.any(): continue
        U = sorted(set(b[m]))
        for i, k in enumerate(('picture alone', 'with word sense')):
            a, z = R['old'][m, i], R['new'][m, i]; c = b[m]; S = np.array([[*a[c == u].sum(0), *z[c == u].sum(0)] for u in U]); T = np.array([S[r.integers(len(S), size=len(S))].sum(0) for _ in range(3000)]); n = T[:, 2] / T[:, 3]; d = n - T[:, 0] / T[:, 1]
            print(f'{g:18} {int(a[:, 1].sum())} clusters, {len(U)} bundles | {k:15} old {f(a):.2%} new {f(z):.2%} ({np.percentile(n, 2.5):.1%} to {np.percentile(n, 97.5):.1%}) | change {np.percentile(d, 2.5):+.2%} to {np.percentile(d, 97.5):+.2%} | better in {sum(f(z[c == u]) < f(a[c == u]) for u in U)}', flush=True)
