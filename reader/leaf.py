"""python reader/leaf.py models/eyes.pt models/lines.pt photo.jpg [...]   a whole leaf: the eyes find the lines, the line reader reads them"""
import json, os, sys
import numpy as np
import torch
from PIL import Image
from data import SIZE, flatten, is_base, resize
from lines import best, fit, middle_line, open_lines, strip
from model import detect
from order import rows
from read import RULES, open_reader
from words import open_words


def open_both(eyes, lines):
    import neural
    if neural.ready():
        net, classes, _ = open_reader(eyes, 'cpu'); L = open_lines(lines)[0]
        if L.fine is not None: return (neural.Eyes(net), classes, 'cpu'), neural.lines_on_engine(L)
    e = open_reader(eyes); return e, open_lines(lines)[0].to(e[2])


def whole(L, R):
    """A line broken by a hole or a scratch can come back as two that lie on top of each other: join them."""
    R = [list(r) for r in R if sum(is_base(L[i][0]) for i in r) >= 3]; i = 0
    while i < len(R):
        for j in range(i + 1, len(R)):
            (x, y), (u, v) = middle_line(L, R[i], RULES), middle_line(L, R[j], RULES); a, b = max(x[0], u[0]), min(x[-1], u[-1])
            at = np.linspace(a, b, 9) if b > a else np.array([(a + b) / 2])  # the line that ends goes on level
            if np.median(np.abs(np.interp(at, x, y) - np.interp(at, u, v))) < 14: R[i] = sorted(set(R[i] + R.pop(j))); break
        else: i += 1
    return R


@torch.no_grad()
def cut_lines(eyes, g, z=1):
    """Every line of a photo, cut out and straightened: (strip, middle line x and y, where the strip starts, scale)"""
    net, classes, dev = eyes
    seen = {}; at = lambda k: seen[k] if k in seen else seen.setdefault(k, detect(net, flatten(resize(g, k)), classes, dev))
    k = max((s / g.shape[0] for s in (140, 190, 250, 330, 430) if g.shape[1] * s / g.shape[0] < 9000), key=lambda k: sum(o[0] for o in at(k) if o[0] > .4))
    for _ in range(2):
        big = [o[5] - o[3] for o in at(k) if o[0] > .4 and len(o[1]) == 1 and 'ក' <= o[1] <= 'អ']
        if len(big) > 10: k *= float(np.clip(SIZE / np.median(big), .6, 1.6))
    page = resize(g, k); big = page if z == 1 else resize(g, k * z); L = [(o[1], o[2:6]) for o in at(k) if o[0] >= .3]
    for r in whole(L, rows(L, RULES)):
        x, y = middle_line(L, r, RULES); b = np.array([L[i][1] for i in r]); x0 = int(max(0, b[:, 0].min() - 20))
        yield strip(big, x, y, x0, min(page.shape[1], b[:, 2].max() + 20), z), x, y, x0, k


@torch.no_grad()
def read_line(lines, s, words=None, second=None):
    if words and second:
        from second import choose, gather
        return choose(*gather(lines, words, second, s), second.weights)
    y = lines(torch.from_numpy(fit(s, lines.turn))[None, None].to(lines.part.device))[0].float().cpu(); return words.read(y, lines.vocab) if words else best(y, lines.vocab)


def read_leaf(both, g, words=None, second=None):
    out = []
    for s, x, y, x0, k in cut_lines(both[0], g, 2 if both[1].fine is not None else 1):
        found = read_line(both[1], s, words, second); row = []
        for i, (c, t, sure, alt, *was) in enumerate(found):
            m = x0 + t * 4 + 2; a = max(m - 26, (m + x0 + found[i - 1][1] * 4 + 2) / 2 if i else m - 26); z = min(m + 26, (m + x0 + found[i + 1][1] * 4 + 2) / 2 if i + 1 < len(found) else m + 26); h = float(np.interp(m, x, y))
            q = dict(t=c, box=[round(v / k) for v in (a, h - 24, z, h + 30)], sure=round(sure, 2))
            if alt: q['or'] = alt
            if was and was[0] is not None: q['eyes'] = was[0]  # a later step changed this one: what the picture alone said
            row.append(q)
        if row: out.append(row)
    return out


if __name__ == '__main__':
    both = open_both(*sys.argv[1:3]); words = open_words(both[1]) if both[1].text or os.path.exists('models/words.pkl') else None
    from second import open_second
    second = open_second(device='mps' if torch.backends.mps.is_available() else 'cpu')  # the same text as on the processor, and several times faster when the computer is busy
    for f in sys.argv[3:]: print(json.dumps(dict(photo=os.path.basename(f), lines=read_leaf(both, np.asarray(Image.open(f).convert('L')), words, second)), ensure_ascii=False))
