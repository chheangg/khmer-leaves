"""python reader/check_words.py out.pt a.pt [b.pt ...]   (several: their average, saved as out.pt) on all checking lines, picture alone and with word sense
The kept exam leaves are not touched here: they are only for the reader chosen in the end (reader/compare_two.py)."""
import pickle, sys
from multiprocessing import get_context
import numpy as np
import torch
from compare_two import begin, mark, scores
from lines import LineReader, open_lines
from words import Words

if __name__ == '__main__':
    out, *F = sys.argv[1:]; Z = [torch.load(f, map_location='cpu', weights_only=True) for f in F]; N, _ = open_lines(F[0]); assert all(z['vocab'] == N.vocab for z in Z); dev = 'mps' if torch.backends.mps.is_available() else 'cpu'
    if len(F) > 1: net = {k: sum(z['net'][k] for z in Z) / len(Z) if v.is_floating_point() else v for k, v in Z[0]['net'].items()}; N.load_state_dict(net); torch.save(dict(net=net, vocab=N.vocab), out)
    N.eval().to(dev); L, val = pickle.load(open('models/lines.cache', 'rb')); M = pickle.load(open('models/more.pkl', 'rb')); X = [(0, 0, g, list(t)) for g, t, _ in val]; W = Words([l[1] for l in L] + [o[4] for o in M if o[0] == 'learn'], N.vocab)
    with get_context('spawn').Pool(4, begin, (W,)) as P: Q = np.array([q for i in range(0, len(X), 16) for q in P.map(mark, list(scores(N, X[i:i + 16], dev)), chunksize=1)], float)
    print(' + '.join(f.split('/')[-1] for f in F), *(f'{k} {Q[:, i, 0].sum() / Q[:, i, 1].sum():.2%}' for i, k in enumerate(('picture alone', 'with word sense'))), flush=True)
