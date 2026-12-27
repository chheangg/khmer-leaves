"""python reader/relaxed.py exam.pkl reader.pt   the same mistakes counted strictly, and with letters that scribes mix up counted as one"""
import json, os, pickle, sys
import numpy as np
import torch
from anchor import KH, std
from leaf import read_line
from lines import LineReader
from order import distance
from real import inside

GROUPS = {'short and long vowels': ['ិីឹឺ', 'ុូ'], 'look-alikes': ['តគ', 'នឆ']}
def fold(names):
    t = {ord(c): g[0] for n in names for g in GROUPS[n] for c in g}
    return lambda c: c.translate(t).replace('្ច', '្វ') if 'look-alikes' in names else c.translate(t)

if __name__ == '__main__':
    z = torch.load(sys.argv[2], map_location='cpu', weights_only=True); net = LineReader(z['vocab'], fine='fine.0.weight' in z['net']); net.load_state_dict(z['net']); net.to('mps' if torch.backends.mps.is_available() else 'cpu').eval()
    A = [([std(r[0]) for r in read_line(net, g) if KH.match(r[0])], [std(c) for c in B]) for _, _, g, B in pickle.load(open(sys.argv[1], 'rb'))]
    V = pickle.load(open(os.path.join(os.path.dirname(sys.argv[1]), 'lines.cache'), 'rb'))[1][::3]; S = [([r[0] for r in read_line(net, g.astype(np.float32))], list(t)) for g, t, _ in V]
    E = [e for v in json.load(open('data/typed/edits.json')).values() for e in v]; n = sum(len(p['clusters']) for p in json.load(open('data/typed/pieces.json')))
    for k in ([], ['short and long vowels'], ['look-alikes'], list(GROUPS)):
        f = fold(k); m = lambda q: [f(c) for c in q]
        print(' + '.join(k) or 'strict', '| book', f"{sum(inside(m(q), m(b)) for q, b in A) / sum(len(q) for q, _ in A):.1%}", '| SleukRith', f"{sum(distance(m(t), m(q)) for q, t in S) / sum(len(t) for _, t in S):.1%}", '| changes on the 20 lines', sum(f(e[1]) != f(e[2]) for e in E), 'of', n, flush=True)
