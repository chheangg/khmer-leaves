"""python reader/bdrc_read.py reader.pt [...]   what each reader sees on the BDRC lines nobody has typed, and on the pictures a Khmer reader corrected
kept in models/see/bdrc_<name>.pkl: {'new': [...], 'taught': [...], 'test': [...]}, for every line [(cluster, step, how sure)]
new = models/big/new.*, without every manuscript that is in a test, was corrected, or is set aside"""
import glob, os, pickle, re, sys, time
import numpy as np
import torch
from detail import strips
from lines import best, fit, open_lines
book = lambda f: re.match(r'\w*?1FEMC\d+', os.path.basename(f)).group(0)[-11:]


def lines():
    """{part: [(leaf, strip twice as big, the right text or None)]}"""
    A = {n: pickle.load(open(f'data/typed/{n}.pkl', 'rb')) for n in ('ask2', 'teach1', 'blind1')}; out = {book(a['leaf']) for v in A.values() for a in v} | {book(f) for f in glob.glob('data/femc_photos/new/*.jpg')}
    at, I = pickle.load(open('models/big/new.pkl', 'rb')); G = strips('models/big/new.bin', at); new = [(x[0], g, None) for x, g in zip(I, G) if book(x[0]) not in out]
    taught = [('teach', g, list(t)) for g, t, _ in pickle.load(open('models/teach2.pkl', 'rb'))]; done = {}
    for l in open('data/typed/check2_answers.txt').read().split('\n')[1:]:
        if l.strip():
            k, s, *e = l.split(); o = A['ask2'][int(k) - 1]; t = [x[0] for x in o['read']]
            for x in e: t[int(x.split(':')[0]) - 1] = x.split('>')[1]
            q = done.setdefault(o['line'], [[], 0]); q[0] += t; q[1] += 1
    B = A['blind1']; return dict(new=new, taught=taught, test=[(B[n]['leaf'], B[n]['strip'][:, :int(B[n]['cuts'][k] * 2)], t) for n, (t, k) in done.items()]), len(I), len({x[0] for x in I}), len({book(x[0]) for x in I} & out)


if __name__ == '__main__':
    X, n, f, o = lines(); print(f'{n} lines on {f} leaves; {o} manuscripts taken out; left: {len(X["new"])} lines, {len({x[0] for x in X["new"]})} leaves, {len({book(x[0]) for x in X["new"]})} manuscripts', flush=True); dev = 'mps' if torch.backends.mps.is_available() else 'cpu'
    for p in sys.argv[1:]:
        t0 = time.time(); N, z = open_lines(p); N.to(dev); name = os.path.basename(p)[:-3]; big = 'fine.0.weight' in z['net']; O = {}
        with torch.no_grad():
            for k in ('test', 'taught', 'new'):
                O[k] = []
                for _, g, _ in X[k]:
                    g = np.asarray(g); g = g if big else g.reshape(g.shape[0] // 2, 2, -1, 2).mean((1, 3)) if g.shape[1] % 2 == 0 else g[:, :-1].reshape(g.shape[0] // 2, 2, -1, 2).mean((1, 3))
                    O[k].append([(c, s, float(h)) for c, s, h, _ in best(N(torch.from_numpy(fit(g, name.startswith(('r5', 'r7'))))[None, None].to(dev))[0].float().cpu(), N.vocab)])
        pickle.dump(O, open(f'models/see/bdrc_{name}.pkl', 'wb')); print(name, f'{time.time() - t0:.0f}s', flush=True)
