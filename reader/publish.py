"""python reader/publish.py eyes.pt lines.pt library/<manuscript>.json   reads every leaf of a manuscript, writes docs/leaves.js
The text is published only if the manuscript has "checked": {"wrong": 0.05 or less, "by": who, "clusters": sample size}; wrong = share of wrong Khmer clusters, not letters.
If not, only its title and photos are. The unchecked text goes to docs/draft.js, which git ignores.
Syllables corrected by a person ("ok") are kept; the computer only fills in the rest."""
import glob, json, os, sys
import numpy as np
from PIL import Image
from leaf import open_both, read_leaf
from second import open_second
from words import open_words

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')

if __name__ == '__main__':
    both = open_both(*sys.argv[1:3]); words, second = open_words(both[1]), open_second(); f = sys.argv[3]; M = json.load(open(f))
    for l in M['leaves']:
        g = np.asarray(Image.open(os.path.join(ROOT, l['file'])).convert('L')); l['h'], l['w'] = g.shape
        old = [s for r in l.get('lines', []) for s in r if s.get('ok')]
        l['lines'] = read_leaf(both, g, words, second)
        for o in old:  # put a person's reading back in its place
            for r in l['lines']:
                hit = [i for i, s in enumerate(r) if min(s['box'][2], o['box'][2]) - max(s['box'][0], o['box'][0]) > .5 * (s['box'][2] - s['box'][0]) and min(s['box'][3], o['box'][3]) > max(s['box'][1], o['box'][1]) + 10]
                if hit: r[hit[0]:hit[-1] + 1] = [o]; break
        b = np.array([s['box'] for r in l['lines'] for s in r]); m = 60
        l['crop'] = [int(max(0, b[:, 0].min() - m)), int(max(0, b[:, 1].min() - m)), int(min(l['w'], b[:, 2].max() + m)), int(min(l['h'], b[:, 3].max() + m))]
    json.dump(M, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
    out, draft = [], []
    for f in sorted(glob.glob(os.path.join(os.path.dirname(f), '*.json'))):
        M = json.load(open(f))
        ok = M.get('checked') and M['checked']['wrong'] <= .05
        for l in M['leaves']:
            x = {'title': f"{M['title']}, {l['leaf']}", 'url': M['url'], 'by': M['by'], **{k: l[k] for k in ('img', 'w', 'h', 'crop', 'lines')}}
            draft.append(x if ok else {**x, 'draft': True}); out.append(x if ok else {k: v for k, v in x.items() if k != 'lines'})
    for name, x in (('leaves', out), ('draft', draft)):
        open(os.path.join(ROOT, 'docs', name + '.js'), 'w').write('globalThis.LEAVES=' + json.dumps(x, ensure_ascii=False, separators=(',', ':')) + ';\n')
