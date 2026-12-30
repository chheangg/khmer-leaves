"""Finds every letter on a leaf: one heat map per letter shape, plus the letter's exact centre and size."""
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

STRIDE = 4


def block(i, o, s=1):
    return nn.Sequential(nn.Conv2d(i, o, 3, s, 1, bias=False), nn.BatchNorm2d(o), nn.ReLU(True),
                         nn.Conv2d(o, o, 3, 1, 1, bias=False), nn.BatchNorm2d(o), nn.ReLU(True))


class Reader(nn.Module):
    def __init__(self, n, w=40):
        super().__init__()
        self.a, self.b = block(1, w, 2), block(w, 2 * w, 2)
        self.c, self.d = block(2 * w, 4 * w, 2), block(4 * w, 6 * w, 2)
        self.uc, self.ub = block(10 * w, 4 * w), block(6 * w, 4 * w)
        self.drop = nn.Dropout2d(.15)
        self.heat, self.box = nn.Conv2d(4 * w, n, 1), nn.Conv2d(4 * w, 4, 1)
        nn.init.constant_(self.heat.bias, -4.6)

    def forward(self, x):
        b = self.b(self.a(x)); c = self.c(b); d = self.d(c)
        up = lambda t, like: F.interpolate(t, size=like.shape[2:], mode='nearest')
        y = self.uc(torch.cat([up(d, c), c], 1))
        y = self.drop(self.ub(torch.cat([up(y, b), b], 1)))
        return self.heat(y), self.box(y)


@torch.no_grad()
def detect(net, g, classes, device, floor=.1):
    """g: flattened grey page. Returns [score, class, x0, y0, x1, y1, second guess], one per letter."""
    H, W = g.shape
    x = torch.from_numpy(np.pad(g, ((0, -H % 16), (0, -W % 16)))).float()[None, None].to(device)
    heat, box = net(x); heat = heat[0].float()
    # the best two shapes at every spot are picked on the graphics chip: copying the whole map out took most of the time
    top, cls = heat.max(0); two, cls2 = heat.scatter(0, cls[None], float('-inf')).max(0)
    top, two, cls, cls2, box = (v.cpu() for v in (top.sigmoid(), two.sigmoid(), cls, cls2, box[0].float()))
    peak = (top == F.max_pool2d(top[None], 3, 1, 1)[0]) & (top > floor)
    ys, xs = torch.nonzero(peak, as_tuple=True); at = lambda v: v[ys, xs].tolist()
    out = []
    for y, x, (dx, dy, lw, lh), p, c, p2, c2 in zip(ys.tolist(), xs.tolist(), box[:, ys, xs].T.tolist(), at(top), at(cls), at(two), at(cls2)):
        cx, cy, w, h = (x + dx) * STRIDE, (y + dy) * STRIDE, np.exp(min(lw, 3)) * 16, np.exp(min(lh, 3)) * 16
        if cx < W and cy < H: out.append((p, classes[c], cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, classes[c2] if p2 > .1 else ''))
    out.sort(key=lambda o: -o[0])
    keep = []; C = np.empty((len(out), 2))
    for o in out:  # the same letter found twice
        c = ((o[2] + o[4]) / 2, (o[3] + o[5]) / 2)
        if not (np.abs(C[:len(keep)] - c) <= 6).all(1).any(): C[len(keep)] = c; keep.append(o)
    return keep
