"""python reader/line_score.py models/lines.pt [how many lines]   checking lines, already found: letters, clusters, pairs, consonants wrong"""
import os, pickle, sys
import numpy as np
import torch
from khmer_score import pairs
from lines import LineReader, best, ready
from order import distance
z = torch.load(sys.argv[1], map_location='cpu', weights_only=True); dev = 'mps' if torch.backends.mps.is_available() else 'cpu'
net = LineReader(z['vocab'], fine='fine.0.weight' in z['net']); net.load_state_dict(z['net']); net.to(dev).eval()
V = pickle.load(open(os.path.join(os.path.dirname(sys.argv[1]), 'lines.cache'), 'rb'))[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else len(V)
B = dict.fromkeys(('letters', 'clusters', 'pairs', 'consonants'), 0); T = dict(B)
with torch.no_grad():
    for g, a, _ in V[::max(1, len(V) // n)]:
        x = ready(g.astype(np.float32)); x = np.pad(x, ((0, 0), (0, -x.shape[1] % 16))).astype(np.float32)
        b = [c for c, *_ in best(net(torch.from_numpy(x)[None, None].to(dev))[0].float().cpu(), net.vocab)]
        for k, f in (('letters', ''.join), ('clusters', list), ('pairs', pairs), ('consonants', lambda s: [c[0] for c in s])): B[k] += distance(f(a), f(b)); T[k] += len(f(a))
print('step', z['step'], {k: round(B[k] / T[k], 4) for k in B}, T)
