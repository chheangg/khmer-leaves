"""python reader/check_sharp.py see a.pt b.pt a.pt*b.pt      what they see, kept in models/see/name.out
python reader/check_sharp.py mark a b a+b ...             normal and sharp readers on all checking lines, picture alone and with word sense
a+b: what they see is averaged, step by step. a*b: their weights are averaged (same start and size only), saved as models/cloud/a_x_b.pt, and then marked as a_x_b.
A reader with a second, sharper look gets pictures twice as big. White writing on black is turned round for readers made after that was taught (names in TURN).
The kept exam leaves are not touched here."""
import os, pickle, sys, time
from multiprocessing import get_context
import numpy as np
import torch
from compare_two import begin, mark
from detail import strips
from lines import fit, open_lines
from words import Words
TURN = ('r5', 'r7')


def soup(files):
    out = 'models/cloud/' + '_x_'.join(os.path.basename(f)[:-3] for f in files) + '.pt'; Z = [torch.load(f, map_location='cpu', weights_only=True) for f in files]; assert all(z['vocab'] == Z[0]['vocab'] for z in Z)
    torch.save(dict(net={k: sum(z['net'][k] for z in Z) / len(Z) if v.is_floating_point() else v for k, v in Z[0]['net'].items()}, vocab=Z[0]['vocab']), out); return out


@torch.no_grad()
def see(f, small, big, dev):
    """[probabilities of every line], the vocabulary"""
    N, z = open_lines(f); N.to(dev); turn = os.path.basename(f).startswith(TURN); return [N(torch.from_numpy(fit(g, turn))[None, None].to(dev))[0].float().softmax(-1).cpu().numpy() for g in (big if 'fine.0.weight' in z['net'] else small)], N.vocab


def spikes(p, v):
    """[(cluster, step)] where a reader marks its clusters"""
    k = p.argmax(1); return [(v[c - 1], i) for i, c in enumerate(k) if c and (i == 0 or c != k[i - 1])]


def beside(p, v, q, w):
    """q moved along so that its clusters stand at the same steps as those of p: separately trained readers mark a letter up to 4 steps apart"""
    A, B = spikes(p, v), spikes(q, w); D = np.zeros((len(A) + 1, len(B) + 1)); D[:, 0] = np.arange(len(A) + 1); D[0] = np.arange(len(B) + 1)
    for i, x in enumerate(A, 1):
        for j, y in enumerate(B, 1): D[i, j] = min(D[i - 1, j] + 1, D[i, j - 1] + 1, D[i - 1, j - 1] + (0 if x[0] == y[0] else 1) + .02 * abs(x[1] - y[1]))
    i, j, at = len(A), len(B), []
    while i and j:
        d = D[i - 1, j - 1] + (0 if A[i - 1][0] == B[j - 1][0] else 1) + .02 * abs(A[i - 1][1] - B[j - 1][1])
        if abs(D[i, j] - d) < 1e-9: at.append((A[i - 1][1], B[j - 1][1])); i -= 1; j -= 1
        elif D[i, j] == D[i - 1, j] + 1: i -= 1
        else: j -= 1
    at = [(-1, -1)] + at[::-1] + [(len(p), len(q))]; return q[np.interp(np.arange(len(p)), *zip(*at)).round().astype(int).clip(0, len(q) - 1)]


def together(R):
    """average over readers, each cluster found by name; the first reader's steps count"""
    V = sorted(set().union(*(v for _, v in R))); at = {c: i + 1 for i, c in enumerate(V)}; O = []
    for ps in zip(*(p for p, _ in R)):
        y = np.zeros((len(ps[0]), len(V) + 1), np.float32)
        for n, (p, (_, v)) in enumerate(zip(ps, R)): y[:, [0] + [at[c] for c in v]] += (beside(ps[0], R[0][1], p, v) if n else p) / len(R)
        O.append(np.log(y.clip(1e-9)))
    return O, V


def lines():
    """checking lines, normal and twice as big, and the text word sense learns from; kept in one small file, for speed"""
    f = 'models/see/checking.pkl'
    if not os.path.exists(f):
        L, val = pickle.load(open('models/lines.cache', 'rb')); M = pickle.load(open('models/more.pkl', 'rb')); at, I = pickle.load(open('models/big/hand.pkl', 'rb')); G = strips('models/big/hand.bin', at)
        B = [i for i, x in enumerate(I) if x[0] == 'val']; assert len(B) == len(val) and all(list(I[i][1]) == list(v[1]) and G[i].shape[1] == 2 * v[0].shape[1] for i, v in zip(B, val))
        pickle.dump(([np.asarray(v[0]).clip(0, 255).round().astype(np.uint8) for v in val], [np.array(G[i]) for i in B], [list(v[1]) for v in val], [list(l[1]) for l in L] + [list(o[4]) for o in M if o[0] == 'learn']), open(f, 'wb'))
    return pickle.load(open(f, 'rb'))


if __name__ == '__main__':
    small, big, T, text = lines(); how = sys.argv[1]; t0 = time.time()
    if how == 'see':
        for a in sys.argv[2:]:
            f = soup(a.split('*')) if '*' in a else a; R = see(f, small, big, 'mps' if torch.backends.mps.is_available() else 'cpu'); pickle.dump(([p.astype(np.float16) for p in R[0]], R[1]), open(f'models/see/{os.path.basename(f)[:-3]}.out', 'wb')); print('seen', f, f'{time.time() - t0:.0f}s', flush=True)
    else:
        for a in sys.argv[2:]:
            O, V = together([(lambda r: ([p.astype(np.float32) for p in r[0]], r[1]))(pickle.load(open(f'models/see/{n}.out', 'rb'))) for n in a.split('+')])
            with get_context('spawn').Pool(4, begin, (Words(text, V),)) as P: Q = np.array(list(P.imap(mark, zip(O, [V] * len(O), T))), float)
            print(a, *(f'| {k} {Q[:, i, 0].sum() / Q[:, i, 1].sum():.2%}' for i, k in enumerate(('picture alone', 'with word sense'))), f'{time.time() - t0:.0f}s', flush=True)
