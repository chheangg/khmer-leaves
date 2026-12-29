"""python reader/together.py see out a.pt [b.pt ...] [dy=-3,0,3]   what several readers, looking a little higher and lower, see on the checking lines, averaged step by step (they must come from the same reader, or their steps do not line up)
python reader/together.py tune out [out2 ...]   word sense for it: strength and bonus chosen on every third line, marked on the rest"""
import pickle, sys
from multiprocessing import Pool
import numpy as np
import torch
from khmer_score import cut
from lines import READ, TALL, best, open_lines, ready
from order import distance
from words import Words


def look(nets, g, dys, dev):
    """the average of what all of them see, as log probabilities"""
    w = None; X = []
    for dy in dys: x = ready(np.asarray(g, np.float32), dy); X.append(np.pad(x, ((0, 0), (0, -x.shape[1] % (16 * x.shape[0] // READ)))))
    x = torch.from_numpy(np.stack(X).astype(np.float32))[:, None].to(dev)
    return torch.stack([n(x).softmax(-1).mean(0) for n in nets]).mean(0).clamp_min(1e-9).log().float().cpu()


def see(out, files, dys, X, dev):
    nets = [open_lines(f)[0].to(dev) for f in files]; V = nets[0].vocab; assert all(n.vocab == V for n in nets); f = open(out + '.bin', 'wb'); I = []; n = 0; bad = tot = 0
    with torch.no_grad():
        for g, t in X: p = look(nets, g, dys, dev); a = p.numpy().astype(np.float16); f.write(a.tobytes()); I.append((n, len(a), list(t))); n += a.size; bad += distance(list(t), [q[0] for q in best(p, V)]); tot += len(t)
    f.close(); pickle.dump((V, I), open(out + '.pkl', 'wb')); return bad / tot


W = None
def begin(out):
    global W, V, I, B
    torch.set_num_threads(1); V, I = pickle.load(open(out + '.pkl', 'rb')); B = np.memmap(out + '.bin', np.float16, 'r'); L, _ = pickle.load(open('models/lines.cache', 'rb')); M = pickle.load(open('models/more.pkl', 'rb')); W = Words([l[1] for l in L] + [o[4] for o in M if o[0] == 'learn'], V)


def one(a):
    i, s, b = a; n, h, t = I[i]; W.strength, W.bonus = s, b; q = W.read(torch.from_numpy(np.array(B[n:n + h * (len(V) + 1)].reshape(h, -1), np.float32)), V); return distance(t, [x[0] for x in q]), len(t)


if __name__ == '__main__':
    if sys.argv[1] == 'see':
        out = sys.argv[2]; F = [f for f in sys.argv[3:] if '=' not in f]; dys = next(([int(v) for v in a[3:].split(',')] for a in sys.argv if a.startswith('dy=')), [0]); X = [(g, t) for g, t, _ in pickle.load(open('models/lines.cache', 'rb'))[1]]
        print(len(F), 'readers', dys, f"picture alone {see(out, F, dys, X, 'mps' if torch.backends.mps.is_available() else 'cpu'):.2%}", flush=True)
    else:
        for out in sys.argv[2:]:
            n = len(pickle.load(open(out + '.pkl', 'rb'))[1]); A = range(0, n, 3); B_ = [i for i in range(n) if i % 3]; f = lambda r: sum(x[0] for x in r) / sum(x[1] for x in r)
            with Pool(5, begin, (out,)) as P:
                G = [(s, b) for s in (.3, .45, .6) for b in (.7, 1.35, 2.)]; R = P.map(one, [(i, *g) for g in G for i in A], chunksize=8); k = len(A); T = {g: f(R[j * k:j * k + k]) for j, g in enumerate(G)}; g = min(T, key=T.get); z = P.map(one, [(i, *g) for i in range(n)], chunksize=4); o = P.map(one, [(i, .3, 1.35) for i in range(n)], chunksize=4)
            print(out.split('/')[-1], f'usual word sense: check {f([o[i] for i in B_]):.2%} all {f(o):.2%} | tuned {g}: choose {T[g]:.2%} check {f([z[i] for i in B_]):.2%} all {f(z):.2%}', {k: round(v, 4) for k, v in T.items()}, flush=True)
