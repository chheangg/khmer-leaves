"""python reader/overfit.py data/sleukrith_full models/reader.pt   is it learning, or remembering? Never opens the locked test photos.
'bundle' = library and bundle number (nl_a143). Manuscripts in one bundle may share a scribe."""
import glob, os, sys
from collections import Counter
import torch
from data import manuscript, page, part
from read import open_reader
from train import score

root = sys.argv[1]
bundle = lambda f: '_'.join(os.path.basename(f).split('_')[1:3])
F = sorted(glob.glob(root + '/anno/*.xml')); G = {w: [f for f in F if part(f) == w] for w in ('train', 'val', 'test')}
seen = {bundle(f) for f in G['train']}
for w in ('val', 'test'):
    new = [f for f in G[w] if bundle(f) not in seen]
    print(w, len(G[w]), 'leaves; same manuscript as training:', sum(manuscript(f) in {manuscript(g) for g in G['train']} for f in G[w]), '; from a bundle also in training:', len(G[w]) - len(new), '; entirely new:', len(new), Counter(map(bundle, new)).most_common(8), flush=True)
if len(sys.argv) > 2:
    net, classes, dev = open_reader(sys.argv[2])
    some = lambda x, n=14: x[::max(1, len(x) // n)][:n]
    for name, fs in (('practised on', some(G['train'])), ('new manuscript, bundle seen', some([f for f in G['val'] if bundle(f) in seen])), ('new manuscript, new bundle', some([f for f in G['val'] if bundle(f) not in seen]))):
        if fs: print(f'{name}: {len(fs)} leaves, P {(s := score(net, [page(f, root, False) for f in fs], classes))[0]:.3f} R {s[1]:.3f} F {s[2]:.3f}', flush=True)
