"""python library/make_pages.py <readings .jsonl> <folder of books> site
The other pages of manuscripts on the site, read by our reader and not checked. The photo itself stays at BDRC and is shown from there, 3000 wide;
only the text and where each letter stands is written, to site/text/<no>/<page>.json: {w, h, s: [[letters joined by |, left edges, right edges, tops, height, where it is cut, letters with a space before], ...]}
Photo 2 of a leaf book is its cover board. The modern sticker on it is typed in library/labels.json, not read by our reader, and is marked label: 1.
A paper book is read by AI (library/paper/<no>.json) and marked ai: 1. Wrong letters found on these pages are in library/page_corrections.json, as in corrections.json, counted in the text on the site.
A page with little writing, or that the reader is too unsure of, is left out and shows only its photo."""
import json, re, statistics, sys
from pathlib import Path
from PIL import Image
from make_leaves import corrected, lay_out, pages, typed
read, books, site = map(Path, sys.argv[1:]); WIDE = 3000; kept = out = 0
rows = {r['photo']: r for f in sorted(read.parent.glob('read*.jsonl')) for l in f.open() if l.endswith('\n') for r in [json.loads(l)]}  # every read*.jsonl beside it; a line still being written is left for next time
whole = {d.name for d in books.iterdir() if d.is_dir() and (n := pages('data/bdmeta', d.name, f'{d.name}-0001.jpg').get('of')) and all(f'{d.name}-{p:04d}.jpg' in rows for p in range(1, n + 1))}
LABELS = json.loads(Path('library/labels.json').read_text()); PAPER = {'1FEMC034114', '1FEMC034518', '1FEMC034651', '1FEMC037394', '1FEMC037399', '1FEMC039096', '1FEMC039114', '1FEMC039121', '1FEMC039133'}  # a paper book has no cover board
for no, a in LABELS.items():
    s = []
    for t, x0, y0, x1, y1 in a['lines']:
        c = re.findall(r'[ក-ឳ](?:្[ក-ឳ])*[ា-៑៓]*|\S', t); gap, n = [], 0
        for w in t.split()[:-1]: n += len(re.findall(r'[ក-ឳ](?:្[ក-ឳ])*[ា-៑៓]*|\S', w)); gap.append(n)
        k = (x1 - x0) / len(c); s.append(['|'.join(c), [round(x0 + i * k) for i in range(len(c))], [round(x0 + (i + 1) * k) for i in range(len(c))], [y0] * len(c), y1 - y0, [0, *gap], gap])
    to = site / 'text' / no / '2.json'; to.parent.mkdir(parents=True, exist_ok=True); to.write_text(json.dumps(dict(w=WIDE, h=a['h'], label=1, s=s), ensure_ascii=False, separators=(',', ':')))
def write(to, t, h, **more):
    col = lambda l, i: [c['box'][i] for c in l]
    s = [['|'.join(c['t'] for c in l), col(l, 0), col(l, 2), col(l, 1), round(statistics.median(c['box'][3] - c['box'][1] for c in l)), cut, [i for i, c in enumerate(l) if c.get('gap')]] for l, cut in zip(t['lines'], t['cut'])]
    to.parent.mkdir(parents=True, exist_ok=True); to.write_text(json.dumps(dict(w=WIDE, h=h, **more, s=s), ensure_ascii=False, separators=(',', ':')))
FIXES = json.loads(Path('library/page_corrections.json').read_text()); AI = {f.stem: typed(f.stem) for f in Path('library/paper').glob('*.json')}
for no, a in AI.items():
    for p, r in a['rows'].items(): k = WIDE / r['w']; write(site / 'text' / no / f'{p}.json', lay_out(r, dict(k=k, x0=0, y0=0, w=WIDE), False), round(r['h'] * k), ai=1); kept += 1
for r in rows.values():
    if r['photo'].split('-')[0] not in whole - set(AI): continue
    no, p = r['photo'][:-4].split('-'); to = site / 'text' / no / f'{int(p)}.json'
    if int(p) < 3 and pages('data/bdmeta', no, r['photo']).get('of') and no not in PAPER:  # the tied bundle and its cover board
        if p == '0002' and no in LABELS: kept += 1
        else: to.unlink(missing_ok=True); out += 1
        continue
    if not (books / no / r['photo']).exists(): kept += to.exists(); continue  # photo deleted to save room; its text was written before
    im = Image.open(books / no / r['photo']); k = WIDE / im.width
    r['lines'] = [l for l in r['lines'] if len(l) > 2]; all_ = [c for l in r['lines'] for c in l]
    if len(r['lines']) < 2 or len(all_) < 40 or statistics.mean(c['sure'] for c in all_) < .75: to.unlink(missing_ok=True); out += 1; continue
    t = lay_out(r, dict(k=k, x0=0, y0=0, w=WIDE)); fix = FIXES.get(f'{no}-{int(p)}', [])
    if fix: t['lines'] = corrected(t, fix, r['photo'])['lines']; t['cut'] = [[c + sum(not was and j == n and i <= c for j, i, was, *_ in fix) for c in cut] for n, cut in enumerate(t['cut'])]
    write(to, t, round(im.height * k)); kept += 1
print(len(whole), 'whole books,', kept, 'pages with text,', out, 'left as photos')
