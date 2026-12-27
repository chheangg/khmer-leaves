"""python reader/train.py data/sleukrith models/reader.pt [steps]"""
import os, sys, time
import numpy as np
import torch
import torch.nn.functional as F
from collections import Counter
from PIL import Image
from scipy.ndimage import gaussian_filter, grey_erosion, map_coordinates
from data import flatten, load
from model import STRIDE, Reader, detect

H, W = 256, 512
root, out = sys.argv[1:3]
steps = int(sys.argv[3]) if len(sys.argv) > 3 else 6000
rng = np.random.default_rng(1)
torch.manual_seed(1)
dev = 'mps' if torch.backends.mps.is_available() else 'cuda' if torch.cuda.is_available() else 'cpu'


def crop(p, at):
    """A random piece of a page, with random size, tilt, slant, contrast, blur and noise."""
    kx = np.exp(rng.uniform(-.3, .3)); ky = kx * np.exp(rng.uniform(-.15, .15))
    a, sh = rng.normal(0, .025), rng.normal(0, .08)
    M = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]) @ np.array([[1, sh], [0, 1]]) @ np.diag([kx, ky])
    inv = np.linalg.inv(M)
    b = p['boxes']; c = np.stack([(b[:, 0] + b[:, 2]) / 2, (b[:, 1] + b[:, 3]) / 2], 1)
    mid = c[rng.integers(len(c))] + rng.uniform(-1, 1, 2) * [W * .3, H * .3]
    yy, xx = np.mgrid[0:H, 0:W]
    q = inv @ np.stack([xx.ravel() - W / 2, yy.ravel() - H / 2]) + mid[:, None]
    g = map_coordinates(p['img'].astype(np.float32), [q[1], q[0]], order=1, mode='nearest').reshape(H, W)
    if rng.random() < .4: g = gaussian_filter(g, rng.uniform(.3, 1.3))
    if rng.random() < .3: g = 255 * (np.clip(g, 0, 255) / 255) ** rng.uniform(.5, 2)
    if rng.random() < .3:  # like an old film copy: thick soft strokes, hard contrast, streaks along the leaf
        if rng.random() < .6: g = gaussian_filter(grey_erosion(g, 3) if rng.random() < .7 else g, rng.uniform(.4, 1))
        g = np.clip((g - np.median(g)) * rng.uniform(1.3, 4) + 170, 0, 255)
        g = g + gaussian_filter(rng.normal(0, 1, g.shape), (.6, rng.uniform(8, 40))) * rng.uniform(50, 400)
    g = flatten(g + rng.normal(0, rng.uniform(0, 10), g.shape))
    if rng.random() < .3:  # stains and holes
        for _ in range(rng.integers(1, 4)):
            y, x, h, w = rng.integers(H), rng.integers(W), rng.integers(4, 26), rng.integers(8, 60); g[y:y + h, x:x + w] = rng.uniform(-2, 2)
    c = (c - mid) @ M.T + [W / 2, H / 2]
    wh = (b[:, 2:] - b[:, :2]) * [kx, ky]
    heat = np.zeros((len(at), H // STRIDE, W // STRIDE), np.float32)
    care = np.ones((1, H // STRIDE, W // STRIDE), np.float32)
    pos = []
    for (cx, cy), (w, h), l in zip(c, wh, p['labels']):
        if not (0 <= cx < W and 0 <= cy < H): continue
        x, y = int(cx / STRIDE), int(cy / STRIDE)
        if l not in at: care[:, max(0, y - 3):y + 4, max(0, x - 3):x + 4] = 0; continue
        sx, sy = max(.6, w / STRIDE / 7), max(.6, h / STRIDE / 7)
        y0, y1, x0, x1 = max(0, y - 3), min(H // STRIDE, y + 4), max(0, x - 3), min(W // STRIDE, x + 4)
        gy, gx = np.mgrid[y0:y1, x0:x1]
        blob = np.exp(-((gx - x) ** 2 / (2 * sx * sx) + (gy - y) ** 2 / (2 * sy * sy)))
        t = heat[at[l], y0:y1, x0:x1]; np.maximum(t, blob, out=t)
        pos.append((x, y, cx / STRIDE - x, cy / STRIDE - y, np.log(max(w, 3) / 16), np.log(max(h, 3) / 16)))
    return g.astype(np.float32), heat, care, pos


def loss_of(net, batch):
    x = torch.from_numpy(np.stack([b[0] for b in batch]))[:, None].to(dev)
    t = torch.from_numpy(np.stack([b[1] for b in batch])).to(dev); care = torch.from_numpy(np.stack([b[2] for b in batch])).to(dev)
    heat, box = net(x)
    p = heat.sigmoid().clamp(1e-4, 1 - 1e-4); hit = (t == 1).float()
    f = -(hit * (1 - p) ** 2 * p.log() + (1 - hit) * (1 - t) ** 4 * p ** 2 * (1 - p).log() * care)
    pos = np.array([(i, *q) for i, b in enumerate(batch) for q in b[3]], np.float32)
    n = max(1, len(pos))
    ix = torch.from_numpy(pos[:, [0, 2, 1]].astype(np.int64)).to(dev)
    got = box.permute(0, 2, 3, 1)[ix[:, 0], ix[:, 1], ix[:, 2]]
    return f.sum() / n + .5 * F.l1_loss(got, torch.from_numpy(pos[:, 3:]).to(dev)), f.sum().detach() / n


def score(net, pages, classes, thr=.3):
    """Share of letters found and named right (R), and of findings that are right (P)."""
    net.eval(); good = found = real = 0
    for p in pages:
        d = [o for o in detect(net, flatten(p['img']), classes, dev) if o[0] >= thr]
        g = [(l, (b[0] + b[2]) / 2, (b[1] + b[3]) / 2) for l, b in zip(p['labels'], p['boxes']) if l]
        real += len(g); found += len(d); used = set()
        for s, l, x0, y0, x1, y1, _ in d:
            for i, (m, x, y) in enumerate(g):
                if i not in used and m == l and abs(x - (x0 + x1) / 2) < 10 and abs(y - (y0 + y1) / 2) < 10: used.add(i); good += 1; break
    net.train(); P, R = good / max(1, found), good / real
    return P, R, 2 * P * R / max(1e-9, P + R)


if __name__ == '__main__':
    tr, va = load(root, ['train'], False), load(root, ['val'], False)
    va = va[::max(1, len(va) // 16)]
    n = Counter(l for p in tr for l in p['labels'] if l)
    classes = sorted(l for l, c in n.items() if c >= 5); at = {l: i for i, l in enumerate(classes)}
    print(len(tr), 'pages', len(classes), 'classes', dev, flush=True)
    net = Reader(len(classes)).to(dev)
    print(sum(p.numel() for p in net.parameters()) / 1e6, 'M parameters', flush=True)
    opt = torch.optim.AdamW(net.parameters(), 2e-3, weight_decay=1e-2)
    lr = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-3, total_steps=steps, pct_start=.1)
    from concurrent.futures import ThreadPoolExecutor
    pool = ThreadPoolExecutor(4); weight = np.array([len(p['labels']) for p in tr], float); weight /= weight.sum()
    make = lambda: [crop(tr[i], at) for i in rng.choice(len(tr), 12, p=weight)]
    ahead = [pool.submit(make) for _ in range(8)]
    best = 0; t0 = time.time(); run = 0; start = 0; keep = out + '.run'
    if os.path.exists(keep):  # go on after a stop
        z = torch.load(keep, map_location='cpu', weights_only=True); net.load_state_dict(z['net']); opt.load_state_dict(z['opt']); lr.load_state_dict(z['lr']); start, best = z['step'], z['best']; rng = np.random.default_rng(start)
        print('going on from', start, flush=True)
    for s in range(start + 1, steps + 1):
        batch = ahead.pop(0).result(); ahead.append(pool.submit(make))
        L, h = loss_of(net, batch); opt.zero_grad(); L.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 5); opt.step(); lr.step()
        if s % 50 == 0: run = float(h)
        if s % 500 == 0 or s == steps:
            P, R, f = score(net, va, classes)
            print(f'{s} {time.time() - t0:.0f}s loss {run:.2f} val P {P:.3f} R {R:.3f} F {f:.3f}', flush=True)
            if f > best: best = f; torch.save(dict(net=net.state_dict(), classes=classes, step=s, f=f), out)
            torch.save(dict(net=net.state_dict(), opt=opt.state_dict(), lr=lr.state_dict(), step=s, best=best), keep)
