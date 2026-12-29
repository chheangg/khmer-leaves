"""python reader/teach.py ask.pkl raw_answers.txt out.pkl   a person's corrections -> practice lines [(strip, clusters, edges)]; whatever they doubted is left out, and the line is cut there"""
import pickle, re, sys
from collections import Counter
import numpy as np
from detail import strips
from khmer_score import cut
from order import tidy

DOUBT = re.compile(r'not sure|\?|idk|but they')
same = lambda c: tidy(re.sub('([ា-៑]+)((?:្[ក-ឳ])+)', r'\2\1', c))  # vowel typed before the foot


def answers(ask, raw):
    """for every finished piece: (number, piece, [(cluster or None when in doubt, what the reader said)])"""
    O = pickle.load(open(ask, 'rb')); R = []
    for l in open(raw, encoding='utf8').read().split('\n')[1:]:
        m = re.match(r'(\d+) ok ?(.*)', l)
        if not m: continue
        o = O[int(m[1]) - 1]; t = [[x[0], x[0]] for x in o['read']]
        for e in re.split(r' (?=\d+:)', m[2].strip()):
            if not e: continue
            j, v = e.split(':', 1); j = int(j) - 1; old, new = v.split('>', 1); assert old == t[j][0], (l, old, t[j]); w = new.strip()
            t[j][0] = None if DOUBT.search(w) else '' if w == '-' else same(w)
            assert not t[j][0] or cut(t[j][0]) == [t[j][0]], (l, t[j][0])
        R.append((int(m[1]), o, [tuple(x) for x in t]))
    return R


if __name__ == '__main__':
    R = answers(*sys.argv[1:3]); at, _ = pickle.load(open('models/big/new.pkl', 'rb')); G = strips('models/big/new.bin', at); L = []; bad = tot = doubt = 0; red = Counter(); pairs = []
    for n, o, t in R:
        g = G[o['line']]; g = np.asarray(g[:, :g.shape[1] // 2 * 2]); X = np.array([o['x0'] + r[1] * (o['x1'] - o['x0']) for r in o['read']])
        m = (X[1:] + X[:-1]) / 2; l = np.maximum(np.append(X[0] - 26, m), X - 34); r = np.minimum(np.append(m, X[-1] + 26), X + 34); run = []
        for j, (c, old) in enumerate(t + [(None, '')]):
            if j < len(t):
                doubt += c is None
                if c is not None:
                    q = o['read'][j]; u = q[2] < .85 or q[4] is not None; tot += 1; w = c != same(old); bad += w; red[u, w] += 1
                    if w: pairs.append((n, old, c or '-'))
            if c is None or c == '':  # nothing there, or a doubt: the stretch ends here
                if len(run) >= 3: L.append((g, [t[i][0] for i in run], np.stack([l[run], r[run]], 1)))
                run = []
            else: run.append(j)
    K = [(max(0, int(e[:, 0].min()) - 60), int(e[:, 1].max()) + 60) for _, _, e in L]; two = [(g[:, 2 * a:2 * b].copy(), t, e - a) for (g, t, e), (a, b) in zip(L, K)]; half = lambda g: g.astype(np.float32).reshape(g.shape[0] // 2, 2, -1, 2).mean((1, 3)).astype(np.uint8)
    pickle.dump([(half(g), t, e) for g, t, e in two], open(sys.argv[3], 'wb')); pickle.dump(two, open(sys.argv[3].replace('.pkl', '2.pkl'), 'wb')); print(len(R), 'pieces', tot, 'clusters', bad, f'wrong {bad / tot:.1%};', doubt, 'in doubt; red', red[True, True], 'wrong of', red[True, True] + red[True, False], '| black', red[False, True], 'wrong of', red[False, True] + red[False, False]); print(len(L), 'practice stretches', sum(len(x[1]) for x in L), 'clusters'); print(pairs)
