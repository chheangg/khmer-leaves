"""python reader/detail.py sleukrith_folder eyes.pt new4.pkl photos_folder exam.pkl out_folder how_many_new part   every line again, cut from pictures twice as big
part: hand (the labelled leaves) | new (new leaves, text already read) | exam"""
import glob, os, pickle, sys
import numpy as np
from PIL import Image
from data import page, part, resize
from leaf import cut_lines
from lines import page_lines
from read import RULES, open_reader


class Store:
    """strips one after another in one file, so they need not all fit in memory"""
    def __init__(self, path): self.f = open(path, 'wb'); self.n = 0; self.at = []
    def add(self, g): g = np.asarray(g).clip(0, 255).round().astype(np.uint8); self.f.write(g.tobytes()); self.at.append((self.n, *g.shape)); self.n += g.size; return len(self.at) - 1
    def close(self): self.f.close(); return self.at


def strips(path, at):
    m = np.memmap(path, np.uint8, 'r'); return [m[o:o + h * w].reshape(h, w) for o, h, w in at]


if __name__ == '__main__':
    root, eyes, new, photos, exam, out, many, which = sys.argv[1:9]; os.makedirs(out, exist_ok=True); S = Store(f'{out}/{which}.bin'); I = []
    if which == 'hand':
        for f in sorted(glob.glob(root + '/anno/*.xml')):
            w = part(f)
            if w == 'test': continue
            p = page(f, root); p['big'] = resize(p['raw'], p['k'] * 2)
            for g, t, e in page_lines(p, RULES, 2): S.add(g); I.append((w, t, e))
    else:
        E = open_reader(eyes); read = lambda f: list(cut_lines(E, np.asarray(Image.open(os.path.join(photos, f)).convert('L')), 2))
        if which == 'exam':
            X = pickle.load(open(exam, 'rb')); C = {f: read(f) for f in sorted({x[0] for x in X})}
            for f, k, g, B in X: s = C[f][k][0]; assert s.shape[1] == 2 * g.shape[1], (f, k); S.add(s); I.append((f, k, B))
        else:
            D = pickle.load(open(new, 'rb')); names = sorted(D); np.random.default_rng(5).shuffle(names)
            for n, f in enumerate(names[:int(many)]):
                C = read(f)
                if [2 * r[0].shape[1] for r in D[f]] != [c[0].shape[1] for c in C]: print('differs', f, flush=True); continue
                for (g, t, x, p), c in zip(D[f], C):
                    if len(t) >= 4: S.add(c[0]); I.append((f, t, x, p))
                if n % 50 == 0: print(n, flush=True)
    pickle.dump((S.close(), I), open(f'{out}/{which}.pkl', 'wb')); print(which, len(I), 'lines', round(S.n / 1e9, 2), 'GB')
