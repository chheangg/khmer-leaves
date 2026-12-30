"""The line reader: a photo of one whole line in, Khmer clusters out.
The loss is on clusters, never on letters: ព្រះ is one step, and a missing ្រ makes all of it wrong.
A cluster's score is the sum of its parts (ព + ្រ + ះ) plus its own, so rare clusters can be learned from common ones."""
import re
from collections import Counter, defaultdict
import numpy as np
import torch
import torch.nn as nn
from scipy.ndimage import map_coordinates
from data import flatten, is_base
from khmer_score import CLUSTER, cut
from model import Reader
from order import middle, write

TALL, MID = 128, 60  # strips are cut a bit taller than what is read (96), so they can be shifted in training
READ = 96


def parts(c):
    """ព្រះ -> letter ព, foot ្រ, sign ះ"""
    return ['b' + c[0]] + ['f' + f for f in re.findall('្[ក-ឳ]', c[1:])] + ['v' + v for v in re.sub('្[ក-ឳ]', '', c[1:])]


def middle_line(letters, row, up):
    """The height of the middle of the line at every x."""
    b = sorted((middle(letters[i][1])[0], middle(letters[i][1])[1] - up.get(letters[i][0], [0, 0])[0]) for i in row if is_base(letters[i][0]))
    x, y = np.array(b).T
    k = np.ones(7) / 7
    s = np.convolve(np.pad(y, 3, mode='edge'), k, 'valid')
    return x, s


def strip(img, x, y, x0, x1, z=1):
    """Cuts a line out of the page and straightens it. z=2: from a page twice as big, so small circles and crossing lines survive."""
    fine = lambda n: (np.arange(n * z) + .5) / z - .5
    xs = fine(int(x1) - int(x0)) + int(x0); ys = np.interp(xs, x, y)
    yy = fine(TALL)[:, None] - MID + ys[None]
    if z > 1: xs, yy = (xs + .5) * z - .5, (yy + .5) * z - .5
    if np.array_equal(xs, np.round(xs)):  # whole columns: only the height has to be blended, which is much quicker
        yy = np.clip(yy, 0, img.shape[0] - 1); i = np.floor(yy).astype(np.int64); j = np.minimum(i + 1, img.shape[0] - 1); c = np.clip(xs, 0, img.shape[1] - 1).astype(np.int64)
        up, low = img[i, c].astype(np.float64), img[j, c]; return (up + (low - up) * (yy - i)).astype(np.float32)
    return map_coordinates(img.astype(np.float32), [yy, np.broadcast_to(xs, yy.shape)], order=1, mode='nearest')


def page_lines(p, rules, z=1):
    """Training lines: (strip, clusters, left and right edge of every cluster)."""
    L = list(zip(p['labels'], p['boxes'])); rows = defaultdict(list)
    for i, l in enumerate(p['lines']):
        if l >= 0 and L[i][0]: rows[l].append(i)
    for r in rows.values():
        if sum(is_base(L[i][0]) for i in r) < 4: continue
        x, y = middle_line(L, r, rules); s = write(L, r, rules); b = np.array([q[1] for q in s])
        x0 = b[:, 0].min() - 20; g = strip(p['img'] if z == 1 else p['big'], x, y, x0, b[:, 2].max() + 20, z)
        text, edge = [], []
        for t, q, _ in s:
            for c in cut(t): text.append(c); edge.append((q[0] - x0, q[2] - x0))
        yield g, text, np.array(edge)


class LineReader(nn.Module):
    hide = 0.  # in training: how often the memory of a whole cluster is switched off

    def __init__(self, vocab, w=40, d=256, layers=4, fine=False):
        super().__init__()
        # a second look at a picture twice as big, added to the first look; it starts at zero, so nothing already learned is lost
        self.fine = nn.Sequential(nn.Conv2d(1, 24, 3, 2, 1, bias=False), nn.BatchNorm2d(24), nn.ReLU(True), nn.Conv2d(24, w, 3, 1, 1, bias=False), nn.BatchNorm2d(w), nn.ReLU(True), nn.Conv2d(w, w, 3, 2, 1, bias=False), nn.BatchNorm2d(w), nn.ReLU(True), nn.Conv2d(w, w, 1)) if fine else None
        if fine: nn.init.zeros_(self.fine[-1].weight); nn.init.zeros_(self.fine[-1].bias)
        self.vocab = vocab
        self.eyes = Reader(1, w); del self.eyes.heat, self.eyes.box
        self.fold = nn.Sequential(nn.Conv2d(4 * w, 128, 3, (2, 1), 1), nn.BatchNorm2d(128), nn.ReLU(True), nn.Conv2d(128, 96, 3, (2, 1), 1), nn.BatchNorm2d(96), nn.ReLU(True))
        self.join = nn.Sequential(nn.Linear(96 * READ // 16, d), nn.LayerNorm(d), nn.Dropout(.2))
        self.near = nn.ModuleList(nn.Conv1d(d, d, 9, 1, 4, groups=d) for _ in range(layers))  # where things are, from their neighbours
        self.see = nn.ModuleList(nn.TransformerEncoderLayer(d, 4, 3 * d, .2, 'gelu', batch_first=True, norm_first=True) for _ in range(layers))
        self.last = nn.LayerNorm(d)
        P = sorted({q for c in vocab for q in parts(c)}); at = {q: i for i, q in enumerate(P)}
        M = torch.zeros(len(vocab), len(P))
        for i, c in enumerate(vocab):
            for q in parts(c): M[i, at[q]] += 1
        self.register_buffer('made', M, persistent=False)
        self.part = nn.Parameter(torch.randn(len(P), d) * .02); self.own = nn.Parameter(torch.zeros(len(vocab), d)); self.bias = nn.Parameter(torch.zeros(len(vocab) + 1)); self.none = nn.Parameter(torch.randn(1, d) * .02)

    def look(self, x):
        e = self.eyes; up = lambda t, like: nn.functional.interpolate(t, size=like.shape[2:], mode='nearest')
        big = x if x.shape[2] == 2 * READ else None
        if big is not None: x = nn.functional.avg_pool2d(x, 2)
        a = e.a(x)
        if self.fine is not None and big is not None: a = a + self.fine(big)
        b = e.b(a); c = e.c(b); d = e.d(c)
        return e.ub(torch.cat([up(e.uc(torch.cat([up(d, c), c], 1)), b), b], 1))

    def forward(self, x):
        y = self.fold(self.look(x)); y = self.join(y.permute(0, 3, 1, 2).flatten(2))
        for n, s in zip(self.near, self.see): y = s(y + n(y.transpose(1, 2)).transpose(1, 2))
        return self.say(y)

    def say(self, y):
        y = self.last(y)
        own = self.own * (torch.rand(len(self.own), 1, device=y.device) >= self.hide) if self.training and self.hide else self.own
        return y @ torch.cat([self.none, self.made @ self.part + own]).T + self.bias  # step 0 = nothing new here


def ready(g, dy=0):
    z = g.shape[0] // TALL; a = (MID - READ // 2 + 2 + dy) * z
    return flatten(g, z)[a:a + READ * z]


def dark(g):
    """ink dark on a light leaf: a strip with white writing on black is turned round"""
    z = g.shape[0] // TALL; x = ready(np.asarray(g, np.float32))[20 * z:76 * z]; return g if ((x - x.mean()) ** 3).mean() <= .3 * x.std() ** 3 else 255 - np.asarray(g)


def fit(g, turn=False):
    """a strip, made ready and padded for the reader"""
    x = ready(np.asarray(g, np.float32)); z = g.shape[0] // TALL; q = x[20 * z:76 * z]
    if turn and ((q - q.mean()) ** 3).mean() > .3 * q.std() ** 3: x = ready(np.asarray(255 - np.asarray(g), np.float32))  # as in dark()
    return np.pad(x, ((0, 0), (0, -x.shape[1] % (16 * x.shape[0] // READ)))).astype(np.float32)


def open_lines(path):
    z = torch.load(path, map_location='cpu', weights_only=True); net = LineReader(z['vocab'], d=z['net']['part'].shape[1], layers=sum(k.startswith('near.') and k.endswith('.weight') for k in z['net']), fine='fine.0.weight' in z['net']); net.load_state_dict(z['net'])
    net.turn = bool(z.get('turn')); net.text = z.get('text')  # turn: white writing on black is turned round first. text: the lines its word sense learns from
    return net.eval(), z


def best(logits, vocab):
    """[(cluster, step, how sure, second guess)]"""
    p = logits.softmax(-1); top, k = p.max(-1); out = []; last = 0
    for t, (s, c) in enumerate(zip(top.tolist(), k.tolist())):
        if c and c != last: out.append([vocab[c - 1], t, s, t])
        elif c and s > out[-1][2]: out[-1][1:3] = [t, s]
        last = c
    res = []
    for c, t, s, _ in out:
        two = p[t].topk(3).indices.tolist(); alt = [vocab[i - 1] for i in two if i and vocab[i - 1] != c]
        res.append((c, t, s, alt[0] if alt else ''))
    return res
