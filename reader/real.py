"""python reader/real.py exam.pkl reader.pt [...]   lines from new BDRC leaves against the published Pali text: clusters that differ"""
import pickle, sys
import numpy as np
import torch
from anchor import KH, std
from leaf import read_line
from lines import LineReader


def inside(q, t):
    """fewest changes that turn q into some stretch of t"""
    d = np.zeros(len(t) + 1, int)
    for i, c in enumerate(q, 1):
        e = np.minimum(d[:-1] + np.array([c != x for x in t]), d[1:] + 1); e = np.append(i, e); n = np.arange(len(e)); d = np.minimum.accumulate(e - n) + n
    return int(d.min())


if __name__ == '__main__':
    X = pickle.load(open(sys.argv[1], 'rb')); dev = 'mps' if torch.backends.mps.is_available() else 'cpu'
    for f in sys.argv[2:]:
        z = torch.load(f, map_location='cpu', weights_only=True); net = LineReader(z['vocab'], fine='fine.0.weight' in z['net']); net.load_state_dict(z['net']); net.to(dev).eval(); b = t = cb = 0
        for _, _, g, B in X:
            q = [std(r[0]) for r in read_line(net, g) if KH.match(r[0])]; B = [std(c) for c in B]; b += inside(q, B); cb += inside([c[0] for c in q], [c[0] for c in B]); t += len(q)
        print(f, 'step', z['step'], len(X), 'lines', t, 'clusters; differ from the book', f'{b / t:.1%}', 'main letters', f'{cb / t:.1%}')
