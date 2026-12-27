"""python reader/passage.py pali_folder readings.jsonl   which published Pali passage is on each leaf? found from the consonants alone
Text: SuttaCentral, root/pli/ms. Readings: made by reader/leaf.py"""
import glob, json, os, re, sys, unicodedata
import numpy as np
from rapidfuzz.distance import Levenshtein
TWO = dict(kh='ខ', gh='ឃ', ch='ឆ', jh='ឈ', th='ថ', dh='ធ', ph='ផ', bh='ភ'); TWO.update({'ṭh': 'ឋ', 'ḍh': 'ឍ'})
ONE = dict(zip('kgṅcjñṭḍṇtdnpbmyrlvshḷ', 'កគងចជញដឌណតទនបពមយរលវសហឡ')); VOWEL = dict(a='', ā='ា', i='ិ', ī='ី', u='ុ', ū='ូ', e='េ', o='ោ'); FREE = dict(a='អ', ā='អា', i='ឥ', ī='ឦ', u='ឧ', ū='ឩ', e='ឯ', o='ឱ')


def khmer(s):
    s = re.sub('[^a-zāīūṅñṭḍṇḷṃ]', '', unicodedata.normalize('NFC', s.lower()).replace('ṁ', 'ṃ')); o = []; i = 0; stop = False
    while i < len(s):
        c = TWO.get(s[i:i + 2])
        if c or s[i] in ONE: o.append(('្' if stop else '') + (c or ONE[s[i]])); i += 2 if c else 1; stop = True
        elif s[i] == 'ṃ': o.append('ំ'); i += 1; stop = False
        else: o.append(VOWEL.get(s[i], '') if stop else FREE.get(s[i], '')); i += 1; stop = False
    return ''.join(o)


bones = lambda s: re.sub('[^ក-ឳ]', '', s)
K = 5


def grams(b):
    a = np.frombuffer(b.encode('utf-32-le'), np.uint32).astype(np.int64) - 0x1780; return sum(a[i:len(a) - K + 1 + i] * 64 ** i for i in range(K)) if len(a) >= K else np.zeros(0, np.int64)


class Canon:
    def __init__(self, root):
        self.text = []; self.name = []; at = [0]
        for f in sorted(glob.glob(root + '/**/*.json', recursive=True)):
            t = khmer(''.join(json.load(open(f)).values()))
            if len(t) > 30: self.text.append(t); self.name.append(os.path.basename(f).split('_')[0]); at.append(at[-1] + len(bones(t)))
        self.at = np.array(at); self.bones = ''.join(map(bones, self.text)); g = grams(self.bones); self.order = np.argsort(g, kind='stable'); self.sorted = g[self.order]

    def find(self, text, wide=40):
        """(points, points of the best place elsewhere, start in bones, closeness of the consonants there)"""
        b = bones(text); g = grams(b); D, W = [], []
        for i, x in enumerate(g):
            l, r = np.searchsorted(self.sorted, x), np.searchsorted(self.sorted, x, 'right')
            if 0 < r - l < 3000: D.append(self.order[l:r] - i); W.append(np.full(r - l, 1 / np.log2(2 + r - l)))
        if not D: return 0, 0, 0, 0
        d = np.concatenate(D) // wide; w = np.concatenate(W); u, k = np.unique(d, return_inverse=True); p = np.bincount(k, w); two = p + np.where(np.append(np.diff(u) == 1, False), np.append(p[1:], 0), 0)
        s = int(two.argmax()); o = max(0, int(u[s]) * wide); far = two[np.abs(u - u[s]) > 3]
        near = max((Levenshtein.normalized_similarity(b, self.bones[a:a + len(b)]) for a in range(o, o + 2 * wide, 2)), default=0)
        return float(two[s]), float(far.max()) if len(far) else 0, o, near

    def where(self, o): return self.name[int(np.searchsorted(self.at, o, 'right')) - 1]


if __name__ == '__main__':
    import time; t = time.time(); C = Canon(sys.argv[1]); print(len(C.text), 'texts', len(C.bones), 'consonants', f'{time.time() - t:.0f}s')
    for l in open(sys.argv[2]):
        d = json.loads(l); print(d['photo'][:16], end=' | ')
        for r in d['lines']:
            p, q, o, n = C.find(''.join(x['t'] for x in r)); print(f'{p:.1f}/{q:.1f} {n:.0%} {C.where(o)}', end=' | ')
        print()
