"""python reader/closeup.py models/big out.pt [steps]   a close look at one cluster at a time: which main letter, which signs above, which feet, which vowels?
Four questions, so that a small stroke counts as much as a big letter. Trained on hand-labelled clusters only, cut from the bigger pictures."""
import pickle, re, sys, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import torch
from torch import nn
from scipy.ndimage import map_coordinates
from data import flatten
from detail import strips
from lines import MID

H, W = 128, 96  # on the picture twice as big
TOP, TALL2, WIDE2, SMALL = 28, 184, 168, 20.  # kept around each letter, as small whole numbers so that all of them fit in memory
ABOVE = 'ិីឹឺ់ំ៌៍៏័៉៊'


def ask(c):
    """the four answers for a cluster: main letter, signs above, feet, the rest"""
    feet = ''.join(re.findall('្[ក-ឳ]', c)); r = re.sub('្[ក-ឳ]', '', c); return r[:1], ''.join(sorted(x for x in r[1:] if x in ABOVE)), feet, ''.join(sorted(x for x in r[1:] if x not in ABOVE))


class Close(nn.Module):
    def __init__(self, answers):
        super().__init__(); c = lambda a, b, s: nn.Sequential(nn.Conv2d(a, b, 3, s, 1, bias=False), nn.BatchNorm2d(b), nn.ReLU(True)); self.answers = answers; self.at = [{a: i for i, a in enumerate(A)} for A in answers]
        self.eyes = nn.Sequential(c(1, 24, 1), c(24, 40, 2), c(40, 56, 1), c(56, 80, 2), c(80, 112, 1), c(112, 144, 2), c(144, 144, 1), nn.Dropout2d(.1), nn.AdaptiveAvgPool2d((6, 4)), nn.Flatten(), nn.Dropout(.4), nn.Linear(144 * 24, 384), nn.ReLU(True), nn.Dropout(.2)); self.say = nn.ModuleList(nn.Linear(384, len(A)) for A in answers)

    def forward(self, x): y = self.eyes(x); return [s(y).log_softmax(-1) for s in self.say]


def crop(f, x):
    """a flattened strip, a place in it -> the kept piece and the place inside it"""
    a = int(max(0, x * 2 - WIDE2 // 2)); return (f[TOP:TOP + TALL2, a:a + WIDE2] * SMALL).clip(-127, 127).round().astype(np.int8), x - a / 2


def cut(g, x, k=1., sh=0., dx=0., dy=0., r=0.):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); u, v = yy - H / 2, xx - W / 2; c, s = np.cos(r), np.sin(r); return map_coordinates(g.astype(np.float32) / SMALL, [MID * 2 - TOP + dy + (u * c - v * s) / k, x * 2 + dx + (v * c + u * s) / k + sh * u], order=1, mode='nearest')


if __name__ == '__main__':
    D, out = sys.argv[1:3]; steps = int(sys.argv[3]) if len(sys.argv) > 3 else 5000; rng = np.random.default_rng(0); torch.manual_seed(0); dev = 'mps' if torch.backends.mps.is_available() else 'cpu'
    at, I = pickle.load(open(D + '/hand.pkl', 'rb')); G = strips(D + '/hand.bin', at); n = Counter(c for w, t, _ in I if w == 'train' for c in t if 'ក' <= c[0] <= 'ឳ'); A = [Counter() for _ in range(4)]
    for c, m in n.items():
        for q, a in zip(A, ask(c)): q[a] += m
    N = Close([sorted(a for a in q if q[a] >= 8) for q in A]).to(dev); known = lambda c: 'ក' <= c[0] <= 'ឳ' and all(a in m for a, m in zip(ask(c), N.at)); X = {'train': [], 'val': []}
    for g, (w, t, e) in zip(G, I):
        J = [j for j, c in enumerate(t) if known(c) and (rng.random() < 500 / n[c] if w == 'train' else rng.random() < .35)]
        if J:
            f = flatten(np.asarray(g, np.float32), 2)
            for j in J: X[w].append((*crop(f, float(e[j].mean())), [m[a] for a, m in zip(ask(t[j]), N.at)], t[j]))
    kept = Counter(x[3] for x in X['train']); p = np.array([n[x[3]] ** .6 / kept[x[3]] for x in X['train']]); p = np.cumsum(p / p.sum()); print(len(X['train']), 'clusters to practise,', len(X['val']), 'to check; answers', [len(a) for a in N.answers], f'{sum(q.numel() for q in N.parameters()) / 1e6:.1f} M parameters', flush=True)
    opt = torch.optim.AdamW(N.parameters(), 2e-3, weight_decay=.05); lr = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-3, total_steps=steps); t0 = time.time(); V = torch.from_numpy(np.stack([cut(x[0], x[1]) for x in X['val']]).astype(np.float32))[:, None]; y = np.array([x[2] for x in X['val']])

    def make(s):
        r = np.random.default_rng(s); B, Y = [], []
        for _ in range(96):
            g, x, a, _ = X['train'][min(len(p) - 1, int(np.searchsorted(p, r.random())))]; q = cut(g, x, np.exp(r.normal(0, .12)), r.normal(0, .1), r.normal(0, 7), r.normal(0, 4), r.normal(0, .05)); B.append(q * r.uniform(.6, 1.4) + r.normal(0, r.uniform(0, .3), q.shape) * q.std()); Y.append(a)
        return np.stack(B).astype(np.float32), np.array(Y)
    pool = ThreadPoolExecutor(4); ahead = [pool.submit(make, i) for i in range(10)]
    for s in range(1, steps + 1):
        B, Y = ahead.pop(0).result(); ahead.append(pool.submit(make, s + 10)); L = N(torch.from_numpy(B)[:, None].to(dev)); loss = sum(nn.functional.cross_entropy(l, torch.from_numpy(Y[:, i]).to(dev), label_smoothing=.03) for i, l in enumerate(L)); opt.zero_grad(); loss.backward(); opt.step(); lr.step()
        if s % 500 == 0 or s == steps:
            N.eval()
            with torch.no_grad(): P = [torch.cat(q).argmax(1).cpu().numpy() for q in zip(*(N(v.to(dev)) for v in V.split(256)))]
            N.train(); bad = np.stack([a != y[:, i] for i, a in enumerate(P)]); print(s, f'{time.time() - t0:.0f}s wrong: letter {bad[0].mean():.1%} above {bad[1].mean():.1%} feet {bad[2].mean():.1%} rest {bad[3].mean():.1%} any {bad.any(0).mean():.1%}', flush=True)
            torch.save(dict(net=N.state_dict(), answers=N.answers), out)
