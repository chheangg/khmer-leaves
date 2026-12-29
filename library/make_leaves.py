"""Real leaves for the site: cut out of BDRC's photo, with the reader's text and where each letter stands.
python library/make_leaves.py data/femc_photos/new data/femc_photos/read2.jsonl site
Photos: Buddhist Digital Resource Center with FEMC and Cambodia's Ministry of Culture and Fine Arts. Their policy puts
scanned manuscripts in the public domain (https://www.bdrc.io/access-policies/). Only whole leaves are used."""
import json, statistics, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd

# record number: title in the catalogue (its page range left out), Latin title, English (ours, unchecked)
WHOLE = {
    '1FEMC031159': ('បឋមសម្ពោធិ', '', 'The first awakening, a life of the Buddha'),
    '1FEMC030209': ('និព្វានសូត្រ', '', 'Sutra on Nirvana'),
    '1FEMC033688': ('មង្គុល្លសូត', 'maṅgull Sūt', 'Sutra on Blessings'),
    '1FEMC034320': ('នាងសុភទ្រា បេត្តវនី', 'nāṅsubhadrā', 'Lady Subhadra'),
    '1FEMC031791': ('វិន័្យបរិវាស្សខន្ទ', '', 'Monks’ rules: the time of probation'),
    '1FEMC030525': ('ច្បាប់ត្រីនេតិ', '', 'Chbab Trineti, a code of conduct'),
    '1FEMC034004': ('ក្រុងមលិន', '', 'Krong Malin'),
    '1FEMC033371': ('មុង្គលវិវាត', '', 'The wedding blessing'),
    '1FEMC030841': ('ភួងមាល័យ', '', 'Phuong Malai'),
    '1FEMC032739': ('តិមេរ', '', 'Timer (a name)'),
    '1FEMC032107': ('កាសព្វ មោគ្គល្លាន ចុន', '', 'Kassapa, Moggallana and Cunda')}
photos, read, site = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
WIDE = 3000
(site / 'leaves').mkdir(exist_ok=True)
rows = {r['photo'].split('-')[0]: r for r in map(json.loads, read.open())}
out = []
for no, (km, la, en) in WHOLE.items():
    im = Image.open(photos / rows[no]['photo']).convert('RGB')
    k = WIDE / im.width
    im = im.resize((WIDE, round(im.height * k)), Image.LANCZOS)
    lit = nd.gaussian_filter(np.asarray(im).max(2).astype(float), 1.5) > 62
    lab, n = nd.label(nd.binary_opening(lit, iterations=4))
    leaf = lab == 1 + np.argmax(nd.sum(lit, lab, range(1, n + 1)))
    # only real holes stay open: dark letters must not become see-through
    gaps, n = nd.label(~leaf)
    many, ids = np.bincount(gaps.ravel(), minlength=n + 1), np.arange(n + 1)
    light = nd.mean(np.asarray(im).max(2), gaps, ids)
    edge = np.unique(np.concatenate([gaps[0], gaps[-1], gaps[:, 0], gaps[:, -1]]))
    fill = (ids > 0) & ((many < 130) | (light > 45)) & ~np.isin(ids, edge)
    leaf |= fill[gaps]
    y, x = np.where(leaf)
    x0, y0, x1, y1 = x.min(), y.min(), x.max() + 1, y.max() + 1
    alpha = Image.fromarray((nd.binary_erosion(leaf) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1))
    im.putalpha(alpha)
    im = im.crop((x0, y0, x1, y1))
    im.save(site / 'leaves' / f'{no}.webp', quality=80, method=6)
    im.resize((1300, round(im.height * 1300 / im.width)), Image.LANCZOS).save(site / 'leaves' / f'{no}-s.webp', quality=78, method=6)
    lines, folio = [], ''
    for line in rows[no]['lines']:
        s = [{'t': c['t'], 'box': [round(c['box'][0] * k - x0), round(c['box'][1] * k - y0), round(c['box'][2] * k - x0), round(c['box'][3] * k - y0)]} for c in line]
        wide = statistics.median(c['box'][2] - c['box'][0] for c in s)
        gap = [0] + [b['box'][0] - a['box'][2] for a, b in zip(s, s[1:])]
        # one or two letters alone in the left margin are the leaf's own number
        for n in (1, 2):
            if len(s) > n + 5 and gap[n] > wide and s[n - 1]['box'][2] < im.width * .075:
                folio, s, gap = ''.join(c['t'] for c in s[:n]), s[n:], [0] + gap[n + 1:]
                break
        for c, g in zip(s, gap):
            if g > wide * .8:
                c['gap'] = 1
        # pieces short enough to be shown large: cut at the widest gap until none is over 37% of the leaf
        def cut(a, b):
            if s[b - 1]['box'][2] - s[a]['box'][0] <= im.width * .37:
                return [a]
            mid = lambda i: abs((s[i]['box'][0] - s[a]['box'][0]) / (s[b - 1]['box'][2] - s[a]['box'][0]) - .5)
            i = max(range(a + 3, b - 3), key=lambda i: gap[i] - wide * 3 * mid(i))
            return cut(a, i) + cut(i, b)
        lines.append({'s': s, 'cut': cut(0, len(s))})
    out.append({'no': no, 'title': km, 'la': la, 'en': en, 'folio': folio, 'img': f'leaves/{no}.webp', 'small': f'leaves/{no}-s.webp', 'w': im.width, 'h': im.height,
                'url': f'https://library.bdrc.io/show/bdr:W{no}', 'lines': [l['s'] for l in lines], 'cut': [l['cut'] for l in lines]})
    print(no, im.size, 'folio', folio, 'pieces', [len(l['cut']) for l in lines])
head = '// Whole leaves with their photo. Text read by machine, not checked by a person. Photos: BDRC, public domain. Made by library/make_leaves.py\n'
(site / 'leaves.js').write_text(head + 'globalThis.LEAVES=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')).replace('},{"no"', '},\n{"no"') + ';\n')
