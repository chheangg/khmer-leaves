"""python reader/khmer_canon.py data/tipitaka_km harvest.pkl out.pkl   which lines of the new leaves are in the Khmer Tipitaka (Pali or Khmer pages)?
Text: the Buddhist Institute edition, Phnom Penh 1927-69, typed by Se Mong Ly (CC0, huggingface.co/datasets/siliconwat/khmer-tipitaka-transcription)"""
import glob, json, os, pickle, re, sys, time
from collections import Counter
from multiprocessing import get_context
import numpy as np
from khmer_score import cut
from passage import Canon, bones, grams

KH = re.compile('[ក-ឳ]')


def clean(t):
    """a page without its number, running title and footnotes"""
    L = [l.strip() for l in re.sub('[\u200b-\u200d\ufeff\u00ad]', '', t).split('\n')]; L = [l for l in L if l]
    while L and (len(L[0]) < 70 and not L[0].endswith('។') and len(L) > 2 and (not KH.search(L[0]) or L.index(L[0]) < 2)) and len(L[0]) < 70 and sum(map(len, L[1:])) > 100: L.pop(0)
    L = [l for l in L if not re.match('^[(\\[]?[០-៩0-9][)\\]]? ', l) or len(l) > 120]
    return ' '.join(L)


class KhmerCanon(Canon):
    def __init__(self, root, leaves=('pali', 'khmer')):
        self.text = []; self.name = []; at = [0]; B = []; P = []
        for f in sorted(glob.glob(root + '/vol-*.jsonl')):
            R = [json.loads(l) for l in open(f, encoding='utf8')]
            for w in leaves:
                t = ' '.join(clean(r['text']) for r in sorted((r for r in R if r['leaf'] == w), key=lambda r: r['page']))
                a = np.frombuffer(t.encode('utf-32-le'), np.uint32); p = np.nonzero((a >= 0x1780) & (a <= 0x17b3))[0]
                if len(p) < 30: continue
                self.text.append(t); self.name.append(f'{w} {f[-9:-6]}'); B.append(bones(t)); assert len(B[-1]) == len(p); P.append(p.astype(np.int32)); at.append(at[-1] + len(p))
        self.at = np.array(at); self.place = P; self.bones = ''.join(B); g = grams(self.bones); self.order = np.argsort(g, kind='stable').astype(np.int32); self.sorted = g[self.order]

    def book(self, o, n, before=8, after=90):
        """the text around a place, cut into clusters"""
        i = int(np.searchsorted(self.at, o, 'right')) - 1; p = self.place[i]; a = max(0, o - self.at[i] - before); b = min(len(p) - 1, o - self.at[i] + n + after); t = self.text[i]; s = p[a]
        while s and t[s - 1] == '្': s = p[a := a - 1]
        return [c for c in cut(t[s:p[b]]) if KH.match(c)]


C = None
def one(a): leaf, k, text = a; p, far, o, near = C.find(''.join(text)); return leaf, k, near, o, C.where(o), p, far


if __name__ == '__main__':
    t = time.time(); C = KhmerCanon(sys.argv[1]); print(len(C.text), 'books', len(C.bones), 'consonants', f'{time.time() - t:.0f}s', flush=True)
    D = pickle.load(open(sys.argv[2], 'rb')); J = [(f, k, r[1]) for f, R in D.items() for k, r in enumerate(R) if len(r[1]) > 15]; del D
    if len(sys.argv) > 4: np.random.default_rng(1).shuffle(J); J = J[:int(sys.argv[4])]
    with get_context('fork').Pool(3) as P: F = P.map(one, J, 10)
    pickle.dump(F, open(sys.argv[3], 'wb'))
    for w in ('pali', 'khmer'): v = [x for x in F if x[4].startswith(w)]; print(w, len(v), 'lines;', {q: (sum(x[2] >= q for x in v), len({x[0] for x in v if x[2] >= q})) for q in (.5, .55, .6, .65, .7, .8)}, '(lines, leaves) at each closeness')
    print(f'{time.time() - t:.0f}s')
