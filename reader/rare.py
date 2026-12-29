"""python reader/rare.py models/big reader.pt data/tipitaka_km models/mix.pkl   what reader/train_cloud.py needs for mix=: where the parts of every training cluster are (reader/glyphs.py must have run),
and clusters from the typed Tipitaka that the reader could not write yet, though it knows all their parts"""
import glob, json, pickle, sys
from collections import Counter
import torch
from khmer_canon import clean
from khmer_score import cut
from lines import parts

if __name__ == '__main__':
    D, reader, canon, out = sys.argv[1:5]; _, I = pickle.load(open(D + '/hand.pkl', 'rb')); P = [w for w, x in zip(pickle.load(open(D + '/glyphs.pkl', 'rb')), I) if x[0] == 'train']; T = Counter()
    for f in sorted(glob.glob(canon + '/vol-*.jsonl'))[::3]:
        for i, l in enumerate(open(f, encoding='utf8')):
            r = json.loads(l)
            if i % 3 == 0 and r['leaf'] in ('khmer', 'pali'): T.update(cut(clean(r['text']).replace(' ', '')))
    V = set(torch.load(reader, map_location='cpu', weights_only=True)['vocab']); Q = {q for c in V for q in parts(c)}
    new = sorted(c for c, k in T.items() if k >= 3 and c not in V and cut(c) == [c] and all(q in Q for q in parts(c)))
    pickle.dump(dict(places=P, new=new), open(out, 'wb')); print(len(P), 'lines', len(new), 'new clusters')
