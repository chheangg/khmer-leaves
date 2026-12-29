"""A reader that may write clusters it never saw, built from their parts (trained by reader/train_parts.py).
python reader/build.py models/big models/average.pt models/parts.pt   the old reader against the new one on the checking lines"""
import pickle, sys
import numpy as np
import torch
from lines import LineReader, best, fit, open_lines, parts
from words import open_words


class Safe:
    """word counts that also take clusters they have never heard of"""
    def __init__(self, counts, V): self.c, self.V = counts, V
    def p(self, hist, w):
        for i in range(len(hist) - 1, -1, -1):
            if hist[i] > self.V: hist = hist[i + 1:]; break
        return .1 / self.V if w > self.V else self.c.p(tuple(hist), w)


class Builder:
    """reads a strip into scores for the known clusters and the few new ones that fit this line best"""
    def __init__(self, path, shift=0., few=150, device='cpu'):
        z = torch.load(path, map_location='cpu', weights_only=True); self.V, self.more = z['vocab'], z['more']; n = LineReader(self.V, fine='fine.0.weight' in z['net']); n.load_state_dict(z['net']); self.net = n.eval().to(device); self.dev, self.few, self.shift = device, few, shift
        ix = {q: i for i, q in enumerate(sorted({q for c in self.V for q in parts(c)}))}; M = torch.zeros(len(self.more), len(ix))
        for i, c in enumerate(self.more):
            for q in parts(c): M[i, ix[q]] += 1
        self.new = (M @ n.part.detach().cpu()).to(device); self.off = z['off']; self.see = []; n.last.register_forward_hook(lambda m, i, o: self.see.append(o[0]))

    @torch.no_grad()
    def __call__(self, g):
        y = self.net(torch.from_numpy(fit(g))[None, None].to(self.dev))[0]; h = self.see.pop(); a = h @ self.new.T + self.off + self.shift; k = (a - y.max(1, keepdim=True).values).max(0).values.topk(self.few).indices
        return torch.cat([y, a[:, k]], 1).float().cpu(), self.V + [self.more[i] for i in k.tolist()]


def open_build(path, shift, words='models/words.pkl', **kw):
    b = Builder(path, shift, **kw); W = open_words(path=words); W.models = [(a, Safe(m, len(b.V))) for a, m in W.models]; return lambda g, use=True: (lambda y, v: W.read(y, v) if use else best(y, v))(*b(g)), b


if __name__ == '__main__':
    from detail import strips
    from leaf import read_line
    from order import distance
    D, old, new = sys.argv[1:4]; dev = 'mps' if torch.backends.mps.is_available() else 'cpu'; N, _ = open_lines(old); N.to(dev); W = open_words(); at, I = pickle.load(open(D + '/hand.pkl', 'rb')); T = [(g, list(t)) for g, (w, t, _) in zip(strips(D + '/hand.bin', at), I) if w == 'val']; th = np.arange(len(T)) % 3 == 0; t0 = lambda f: np.array([(distance(t, q), len(t), distance([c[0] for c in t], [c[0] for c in q])) for g, t in T for q in [[x[0] for x in f(g)]]], float); f = lambda x, k=0: x[:, k].sum() / x[:, 1].sum()
    show = lambda n, x: print(f'{n:34} choose {f(x[th]):.2%} check {f(x[~th]):.2%} all {f(x):.2%} consonants {f(x, 2):.2%}', flush=True)
    a = t0(lambda g: read_line(N, g, W)); show('now, word sense', a); R = {}
    for s in (0., -2., -1e3):
        r, b = open_build(new, s, device=dev); 
        if s == 0.: show('new, picture alone', t0(lambda g: r(g, False)))
        R[s] = t0(r); show(f'new, word sense, shift {s}', R[s])
    s = min(R, key=lambda k: f(R[k][th])); x, y = a[~th], R[s][~th]; g = np.random.default_rng(0); print('chosen shift', s, '| lines better', int((y[:, 0] < x[:, 0]).sum()), 'worse', int((y[:, 0] > x[:, 0]).sum()), '| change on check', np.percentile([(lambda i: (y[i, 0].sum() - x[i, 0].sum()) / x[i, 1].sum())(g.integers(len(x), size=len(x))) for _ in range(4000)], [2.5, 97.5]).round(4))
