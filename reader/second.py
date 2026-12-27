"""The second look: where the reader hesitates between clusters, a close-up of the place helps to choose.
python reader/second.py models/big reader.pt close.pt [weights.json]   sets the five weights on a third of the checking lines, marks them on the rest"""
import json, os, pickle, sys
import numpy as np
import torch
from closeup import Close, ask, crop, cut
from data import flatten
from lines import fit
from words import logp

FLOOR = np.log(1e-3)  # one close-up may not shout louder than this


class Second:
    def __init__(self, path, weights=None, device='cpu'):
        z = torch.load(path, map_location='cpu', weights_only=True); self.net = Close(z['answers']); self.net.load_state_dict(z['net']); self.net.eval().to(device); self.dev, self.weights = device, weights

    @torch.no_grad()
    def look(self, f, X):
        """for each place: log probabilities for the four questions, the middle of three looks; f = flattened strip, twice as big"""
        B = [cut(*crop(f, x + d)) for x in X for d in (-3, 1, 5)]; Q = [self.net(torch.from_numpy(np.stack(B[i:i + 192]).astype(np.float32))[:, None].to(self.dev)) for i in range(0, len(B), 192)]
        return [torch.cat(q).cpu().reshape(len(X), 3, -1).mean(1).numpy() for q in zip(*Q)]


def open_second(path='models/close.pt', weights='models/second.json', device='cpu'):
    """the second look, or None if it was not trained or did not help"""
    return Second(path, np.array(json.load(open(weights))), device) if os.path.exists(path) and os.path.exists(weights) else None


def gather(reader, words, second, g):
    """what was read, the places in doubt, and there every candidate as (cluster, numbers): eyes, words, letter, above, feet, rest"""
    y = reader(torch.from_numpy(fit(g))[None, None].to(reader.part.device))[0].float().detach().cpu(); vocab = reader.vocab; q = words.read(y, vocab); ids = {c: i + 1 for i, c in enumerate(vocab)}; s = [ids[x[0]] for x in q]; p = y.log_softmax(-1); D = []
    lm = lambda s: sum(logp(words.models, ((0,) + tuple(s[:i]))[-3:], s[i]) for i in range(len(s)))
    for j, x in enumerate(q):
        v, k = p[x[1], 1:].topk(8); C = {int(c) + 1: float(e) for c, e in zip(k, v) if e > -7}; C.setdefault(s[j], float(p[x[1], s[j]]))
        if len(C) > 1: D.append((j, [(vocab[c - 1], e, lm(s[max(0, j - 3):j] + [c] + s[j + 1:j + 4])) for c, e in C.items()]))
    if not D: return q, []
    L = second.look(flatten(np.asarray(g, np.float32), 2), [q[j][1] * 4 + 2 for j, _ in D]); say = lambda n, c: [max(FLOOR, float(l[n][m[a]])) if a in m else FLOOR for l, m, a in zip(L, second.net.at, ask(c))]
    return q, [(j, [(c, np.array([e, w, *say(n, c)])) for c, e, w in C]) for n, (j, C) in enumerate(D)]


def choose(q, D, weights):
    out = list(q)
    for j, C in D:
        if not 'ក' <= q[j][0][0] <= 'ឳ': continue
        z = np.array([x @ weights for _, x in C]); b = int(z.argmax()); p = np.exp(z - z.max()); p /= p.sum()
        if C[b][0] != q[j][0]: out[j] = (C[b][0], q[j][1], min(.8, float(p[b])), q[j][0], q[j][4] if q[j][4] is not None else q[j][0])
    return out


def learn(D, start, pull=.02):
    """D: [(numbers of every candidate, which is right)]. Weights that make the right ones likely, held near the starting ones."""
    from scipy.optimize import minimize
    def f(w):
        l, g = 0., np.zeros(len(w))
        for X, r in D: z = X @ w; p = np.exp(z - z.max()); p /= p.sum(); l -= np.log(p[r] + 1e-300); g += p @ X - X[r]
        n = max(1, len(D)); return l / n + pull * ((w - start) ** 2).sum(), g / n + 2 * pull * (w - start)
    return minimize(f, start, jac=True, method='L-BFGS-B', bounds=[(0, 5)] * len(start)).x


if __name__ == '__main__':
    from difflib import SequenceMatcher
    from detail import strips
    from lines import open_lines
    from order import distance
    from words import open_words
    D, r, c = sys.argv[1:4]; dev = 'mps' if torch.backends.mps.is_available() else 'cpu'; N, _ = open_lines(r); N.to(dev); W = open_words(); S = Second(c, device=dev); at, I = pickle.load(open(D + '/hand.pkl', 'rb'))
    V = [(list(t), *gather(N, W, S, g)) for g, (w, t, _) in zip(strips(D + '/hand.bin', at), I) if w == 'val']; pickle.dump(V, open(c + '.val.pkl', 'wb')); fold = np.arange(len(V)) % 3

    def examples(K):
        E = []
        for t, q, P in K:
            true = {}
            for o, i, j, u, w in SequenceMatcher(None, [x[0] for x in q], t, autojunk=False).get_opcodes():
                if o == 'equal' or (o == 'replace' and j - i == w - u): true.update(zip(range(i, j), t[u:w]))
            for j, C in P:
                n = [i for i, (c, _) in enumerate(C) if c == true.get(j)]
                if n: E.append((np.array([x for _, x in C]), n[0]))
        return E
    start = np.array([1., .3, .3, .3, .3, .3]); pick = lambda k: [v for v, f in zip(V, fold) if f in k]; run = lambda K, w: np.array([(distance(t, o), len(t), distance([x[0] for x in t], [x[0] for x in o])) for t, q, P in K for o in [[x[0] for x in (q if w is None else choose(q, P, w))]]], float); f = lambda x, k=0: x[:, k].sum() / x[:, 1].sum()
    w = learn(examples(pick([0])), start); a, b = run(pick([1, 2]), None), run(pick([1, 2]), w); print('weights (eyes, words, letter, above, feet, rest)', w.round(2)); g = np.random.default_rng(0)
    print(f'check: {f(a):.2%} -> {f(b):.2%}, consonants {f(a, 2):.2%} -> {f(b, 2):.2%}; lines better {(b[:, 0] < a[:, 0]).sum()} worse {(b[:, 0] > a[:, 0]).sum()}; change', np.percentile([(lambda i: (b[i, 0].sum() - a[i, 0].sum()) / a[i, 1].sum())(g.integers(len(a), size=len(a))) for _ in range(4000)], [2.5, 97.5]).round(4))
    A = run(V, None); R = np.concatenate([run(pick([k]), learn(examples(pick([m for m in range(3) if m != k])), start)) for k in range(3)]); print(f'every line, each third marked with weights from the other two: {f(A):.2%} -> {f(R):.2%}, consonants {f(A, 2):.2%} -> {f(R, 2):.2%}')
    if len(sys.argv) > 4: json.dump(learn(examples(V), start).round(3).tolist(), open(sys.argv[4], 'w'))
