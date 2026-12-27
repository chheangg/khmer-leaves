"""python reader/mistakes.py models/lines.pt [lines]   which part of the cluster goes wrong, and how sure was it?"""
import os, pickle, re, sys
from collections import Counter
from difflib import SequenceMatcher
import numpy as np
import torch
from lines import LineReader, best, ready
z = torch.load(sys.argv[1], map_location='cpu', weights_only=True); dev = 'mps' if torch.backends.mps.is_available() else 'cpu'
net = LineReader(z['vocab'], fine='fine.0.weight' in z['net']); net.load_state_dict(z['net']); net.to(dev).eval()
L, V = pickle.load(open(os.path.join(os.path.dirname(sys.argv[1]), 'lines.cache'), 'rb')); n = int(sys.argv[2]) if len(sys.argv) > 2 else 90
seen = Counter(c for l in L for c in l[1]); kind = Counter(); what = Counter(); rare = Counter(); tot = Counter(); sure = []
foot = lambda c: re.findall('្[ក-ឳ]', c[1:]); rest = lambda c: re.sub('្[ក-ឳ]', '', c[1:]); vowel = lambda c: re.sub('[ំះៈ់៌៍៏័៉៊៎]', '', rest(c)); sign = lambda c: re.sub('[ា-ៅ]', '', rest(c))
band = lambda c: '1 seen under 5 times' if seen[c] < 5 else '2 seen 5-49' if seen[c] < 50 else '3 seen 50+'
with torch.no_grad():
    for g, a, _ in V[::max(1, len(V) // n)]:
        x = ready(g.astype(np.float32)); x = np.pad(x, ((0, 0), (0, -x.shape[1] % 16))).astype(np.float32)
        r = best(net(torch.from_numpy(x)[None, None].to(dev))[0].float().cpu(), net.vocab); b = [q[0] for q in r]
        for c in a: tot[band(c)] += 1
        for t, i, j, k, l in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if t == 'equal': sure += [(q[2], True) for q in r[k:l]]; continue
            sure += [(q[2], False) for q in r[k:l]]
            for c in a[i:j]: rare[band(c)] += 1
            if j - i != l - k: kind['missed or added clusters'] += max(j - i, l - k); continue
            for p, q in zip(a[i:j], b[k:l]):
                d = [m for m, same in (('consonant', p[0] == q[0]), ('foot', foot(p) == foot(q)), ('vowel', vowel(p) == vowel(q)), ('sign', sign(p) == sign(q))) if not same]
                kind['only the ' + d[0] if len(d) == 1 else 'several parts'] += 1; what[f'{p}→{q}'] += 1
s = sum(kind.values()); print('step', z['step'], 'mistakes', s); [print(f'  {k}: {v / s:.0%}') for k, v in kind.most_common()]
print('wrong by how often it was practised:', {k: f'{rare[k] / tot[k]:.0%} of {tot[k]}' for k in sorted(tot)})
w = sum(not o for _, o in sure)
for t in (.5, .7, .9, .97): lo = [o for q, o in sure if q < t]; hi = [o for q, o in sure if q >= t]; print(f'unsure below {t}: marks {len(lo) / len(sure):.0%}, catches {sum(not o for o in lo) / w:.0%} of the wrong ones; the rest is right {sum(hi) / len(hi):.1%}')
print(what.most_common(28))
