"""python reader/final.py data/sleukrith_full eyes.pt reader.pt out.pkl part [0/1]   the last exam, on leaves kept away from everything until the reader was finished
part: val (to try this script), test, or kept (the test leaves that later readers did not train on). With 0/3, 1/3, 2/3 it does a third of the leaves. python reader/final.py score out*.pkl adds them up.
Two marks: 'lines' = each hand-outlined line, cut out for the reader; 'whole leaf' = the photo alone, the reader finds the lines itself."""
import glob, pickle, sys
import numpy as np


def heights(p):
    """how low each hand-outlined line sits, in the order page_lines gives them: the set does not always store lines from top to bottom"""
    from collections import defaultdict
    from order import is_base, middle
    r = defaultdict(list)
    for i, l in enumerate(p['lines']):
        if l >= 0 and p['labels'][i]: r[l].append(i)
    return [np.mean([middle(p['boxes'][i])[1] for i in q]) for q in r.values() if sum(is_base(p['labels'][i]) for i in q) >= 4]


def score(files):
    from khmer_score import pairs
    from order import distance
    R = [r for f in files for r in pickle.load(open(f, 'rb'))]; rng = np.random.default_rng(0); print(len(R), 'leaves of', len({r['book'] for r in R}), 'bundles;', sum(r['seen'] for r in R), 'from bundles also used in training')
    base = lambda q: [c[0] for c in q]; letters = lambda q: ''.join(q)
    for name, key in (('lines, picture alone', 'eyes'), ('lines, word sense', 'words'), ('whole leaf, word sense', 'leaf')):
        E = {}
        for r in R:
            for t, q in zip(r['truth'], r[key]) if key != 'leaf' else [(sum((r['truth'][i] for i in r['order']), []), r['leaf'])]:
                v = E.setdefault((r['sheet'], r['seen'], r['name']), np.zeros(8)); v += [distance(t, q), len(t), distance(pairs(t), pairs(q)), max(0, len(t) - 1), distance(base(t), base(q)), len(t), distance(letters(t), letters(q)), len(letters(t))]
        A = np.array(list(E.values())); s = A.sum(0); K = {}
        for (sheet, _, _), v in E.items(): K[sheet] = K.get(sheet, 0) + v
        K = np.array(list(K.values())); b = [(lambda x: x[0] / x[1])(K[rng.integers(len(K), size=len(K))].sum(0)) for _ in range(4000)]
        print(f'{name:24} clusters {s[0] / s[1]:.1%} (95% range {np.percentile(b, 2.5):.1%} to {np.percentile(b, 97.5):.1%}), pairs {s[2] / s[3]:.1%}, consonants {s[4] / s[5]:.1%}, letters {s[6] / s[7]:.1%}, of {int(s[1])} clusters; middle leaf {np.median(A[:, 0] / A[:, 1]):.1%}; under 5%: {(A[:, 0] / A[:, 1] < .05).mean():.0%} of leaves')
        n = np.array([v for (_, seen, _), v in E.items() if not seen])
        if len(n): print(f'{"":24} bundles never seen: clusters {n[:, 0].sum() / n[:, 1].sum():.1%} of {int(n[:, 1].sum())}')
    P = np.array([(s, w) for r in R for s, w in r['sure']]); u = P[:, 0] < .85
    if len(P): print(f'unsure (red) {u.mean():.1%} of clusters; wrong among red {P[u, 1].mean():.1%}, among black {P[~u, 1].mean():.1%}')


if __name__ == '__main__' and sys.argv[1] == 'score': score(sys.argv[2:])
elif __name__ == '__main__':
    from difflib import SequenceMatcher
    from data import manuscript, page, part, resize
    from khmer_score import cut
    from leaf import open_both, read_leaf, read_line
    from lines import page_lines
    from read import RULES
    from second import open_second
    from words import open_words
    root, eyes, reader, out, which = sys.argv[1:6]; k, n = map(int, sys.argv[6].split('/')) if len(sys.argv) > 6 else (0, 1); both = open_both(eyes, reader); W = open_words(both[1]); S = open_second(); O = []
    from more_scribes import bundle, split
    F = sorted(glob.glob(root + '/anno/*.xml')); keep = split({bundle(f) for f in F if part(f) == 'test'}); coll = lambda f: '_'.join(manuscript(f).split('_')[:2 if manuscript(f).startswith('nl_') else 3]); train = {coll(f) for f in F if part(f) == 'train'}
    for f in [f for f in F if (part(f) == which if which != 'kept' else part(f) == 'test' and keep[bundle(f)] == 'kept')][k::n]:
        p = page(f, root); p['big'] = resize(p['raw'], p['k'] * 2); L = list(page_lines(p, RULES, 2)); tr = [list(t) for _, t, _ in L]; e = [[c[0] for c in read_line(both[1], g)] for g, _, _ in L]; w = [read_line(both[1], g, W, S) for g, _, _ in L]; sure = []
        for t, q in zip(tr, w):
            c = [x[0] for x in q]; bad = np.ones(len(c), bool)
            for i, j, m in SequenceMatcher(None, c, t, autojunk=False).get_matching_blocks(): bad[i:i + m] = False
            sure += [(min(x[2], 0 if x[4] is not None else 1), bool(y)) for x, y in zip(q, bad)]
        O.append(dict(name=f.split('/')[-1], book=coll(f), sheet=manuscript(f), seen=coll(f) in train, truth=tr, order=[int(i) for i in np.argsort(heights(p))], eyes=e, words=[[x[0] for x in q] for q in w], leaf=[c['t'] for r in read_leaf(both, p['raw'], W, S) for c in r], sure=sure)); print(len(O), flush=True)
    pickle.dump(O, open(out, 'wb'))
