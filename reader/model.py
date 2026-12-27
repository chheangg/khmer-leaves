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
    heat, box = net(x)
    heat = heat.sigmoid()[0].float().cpu(); box = box[0].float().cpu()
    two, name = heat.topk(2, 0)
    top, cls = two[0], name[0]
    peak = (top == F.max_pool2d(top[None], 3, 1, 1)[0]) & (top > floor)
    ys, xs = torch.nonzero(peak, as_tuple=True)
    out = []
    for y, x in zip(ys.tolist(), xs.tolist()):
        dx, dy, lw, lh = box[:, y, x].tolist()
        cx, cy, w, h = (x + dx) * STRIDE, (y + dy) * STRIDE, np.exp(min(lw, 3)) * 16, np.exp(min(lh, 3)) * 16
        if cx < W and cy < H:
            out.append((float(top[y, x]), classes[int(cls[y, x])], cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2,
                        classes[int(name[1, y, x])] if two[1, y, x] > .1 else ''))
    out.sort(key=lambda o: -o[0])
    keep = []
    for o in out:  # the same letter found twice
        c = ((o[2] + o[4]) / 2, (o[3] + o[5]) / 2)
        if all(abs(c[0] - (k[2] + k[4]) / 2) > 6 or abs(c[1] - (k[3] + k[5]) / 2) > 6 for k in keep):
            keep.append(o)
    return keep
