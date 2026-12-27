"""python reader/read.py models/reader.pt photo.jpg [...]   reads leaves, prints JSON with a place for every syllable"""
import json, os, sys
import numpy as np
import torch
from PIL import Image
from data import SIZE, flatten, resize
from model import Reader, detect
from order import rows, write

RULES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'order.json')))


def open_reader(path, device=None):
    device = device or ('mps' if torch.backends.mps.is_available() else 'cpu')
    s = torch.load(path, map_location='cpu', weights_only=True)
    net = Reader(len(s['classes'])); net.load_state_dict(s['net'])
    return net.to(device).eval(), s['classes'], device


def read(reader, g, thr=.3):
    """g: grey photo of any size. The letter size is not known, so a few sizes are tried first."""
    net, classes, dev = reader
    def at(k): return detect(net, flatten(resize(g, k)), classes, dev)
    ks = [k for k in (s / g.shape[0] for s in (140, 190, 250, 330, 430)) if g.shape[1] * k < 9000]
    k = max(ks, key=lambda k: sum(o[0] for o in at(k) if o[0] > .4))
    for _ in range(2):
        big = [o[5] - o[3] for o in at(k) if o[0] > .4 and len(o[1]) == 1 and 'ក' <= o[1] <= 'អ']
        if len(big) > 10: k *= float(np.clip(SIZE / np.median(big), .6, 1.6))
    found = [o for o in at(k) if o[0] >= thr]
    L = [(o[1], o[2:6]) for o in found]
    out = []
    for r in rows(L, RULES):
        line = []
        for t, b, ids in write(L, r, RULES):
            weak = min(ids, key=lambda i: found[i][0])  # a syllable is as sure as its weakest letter
            s = dict(t=t, box=[round(v / k) for v in b], sure=round(found[weak][0], 2))
            if found[weak][6]: s['or'] = [found[weak][1], found[weak][6]]
            line.append(s)
        out.append(line)
    return out


if __name__ == '__main__':
    reader = open_reader(sys.argv[1])
    for f in sys.argv[2:]:
        print(json.dumps(dict(photo=os.path.basename(f), lines=read(reader, np.asarray(Image.open(f).convert('L')))), ensure_ascii=False))
