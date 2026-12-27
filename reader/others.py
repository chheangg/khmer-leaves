"""python reader/others.py reader.pt chakkhu_folder folder_with_khm folder_with_khm-pali [every]
Other open Khmer readers and ours on the same hand-typed pieces (the first 20 clusters of checking lines).
None of the others was made for palm leaves. Each gets every piece prepared in three ways, and its best way counts."""
import pickle, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageOps
from data import flatten
from detail import strips
from khmer_score import cut
from leaf import read_line
from lines import open_lines
from order import distance
from words import open_words

ours, chak, khm, pali = sys.argv[1:5]; every = int(sys.argv[5]) if len(sys.argv) > 5 else 2; at, I = pickle.load(open('models/big/hand.pkl', 'rb')); V = []
for g, (w, t, e) in [x for x in zip(strips('models/big/hand.bin', at), I) if x[1][0] == 'val'][::every]:
    n = 20
    if len(t) < n: continue
    a, b = e[:n, 0].min(), e[:n, 1].max()
    if len(t) == n or e[n, 0] > b - 4: V.append((np.asarray(g[:, int(max(0, a - 6)) * 2:int(b + 6) * 2]), t[:n]))
plain = lambda s: cut(''.join(c for c in s if '\u1780' <= c <= '\u17ff')); T = [plain(''.join(t)) for _, t in V]


def ways(g):
    a = np.asarray(g[44:204], np.float32); c = np.clip(170 + 60 * flatten(a, 2), 0, 255); return [ImageOps.expand(ImageOps.autocontrast(Image.fromarray(q.astype(np.uint8)), cutoff=1), 12, 255) for q in (a, c, c[20:144])]


def tess(a):
    p, folder, lang = a; return plain(subprocess.run(['tesseract', p, '-', '--tessdata-dir', folder, '-l', lang, '--psm', '13'], capture_output=True, text=True, env={'OMP_THREAD_LIMIT': '1', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}).stdout)


def rate(Q): return sum(distance(t, q) for t, q in zip(T, Q)) / sum(map(len, T)), sum(distance(''.join(t), ''.join(q)) for t, q in zip(T, Q)) / sum(len(''.join(t)) for t in T)


P = [ways(g) for g, _ in V]; R = {}; print(len(V), 'pieces', sum(map(len, T)), 'clusters', flush=True); net, _ = open_lines(ours); net.to('mps'); W = open_words()
R['ours, picture alone'] = [rate([plain(''.join(c[0] for c in read_line(net, g))) for g, _ in V])]; R['ours'] = [rate([plain(''.join(c[0] for c in read_line(net, g, W))) for g, _ in V])]
D = tempfile.mkdtemp(); [q.save(f'{D}/{i}-{k}.png') for i, p in enumerate(P) for k, q in enumerate(p)]
with ThreadPoolExecutor(4) as X:
    for name, folder, lang in (('Tesseract khm', khm, 'khm'), ('khmer-pali-ocr', pali, 'khm-pali')): R[name] = [rate(list(X.map(tess, [(f'{D}/{i}-{k}.png', folder, lang) for i in range(len(P))]))) for k in range(3)]
sys.path.insert(0, chak); from chakkhu import load, read
m, tok = load(chak); R['Chakkhu'] = [rate([plain(s) for s in read(m, tok, [p[k] for p in P])]) for k in range(3)]
for n, r in sorted(R.items(), key=lambda x: min(x[1])): print(f'{n:22} clusters wrong {min(r)[0]:.1%}  letters wrong {min(r)[1]:.1%}')
