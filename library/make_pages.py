"""python library/make_pages.py <readings .jsonl> <folder of books> site
The other pages of manuscripts on the site, read by our reader and not checked. The photo itself stays at BDRC and is shown from there, 3000 wide;
only the text and where each letter stands is written, to site/text/<no>/<page>.json: {w, h, s: [[letters joined by |, left edges, right edges, tops, height, where it is cut, letters with a space before], ...]}
A page with little writing, or that the reader is too unsure of, is left out and shows only its photo."""
import json, statistics, sys
from pathlib import Path
from PIL import Image
from make_leaves import lay_out, pages
read, books, site = map(Path, sys.argv[1:]); WIDE = 3000; kept = out = 0
rows = {r['photo']: r for f in sorted(read.parent.glob('read*.jsonl')) for l in f.open() if l.endswith('\n') for r in [json.loads(l)]}  # every read*.jsonl beside it; a line still being written is left for next time
whole = {d.name for d in books.iterdir() if d.is_dir() and (n := pages('data/bdmeta', d.name, f'{d.name}-0001.jpg').get('of')) and all(f'{d.name}-{p:04d}.jpg' in rows for p in range(1, n + 1))}
for r in rows.values():
    if r['photo'].split('-')[0] not in whole: continue
    no, p = r['photo'][:-4].split('-'); to = site / 'text' / no / f'{int(p)}.json'
    if not (books / no / r['photo']).exists(): kept += to.exists(); continue  # photo deleted to save room; its text was written before
    im = Image.open(books / no / r['photo']); k = WIDE / im.width
    r['lines'] = [l for l in r['lines'] if len(l) > 2]; all_ = [c for l in r['lines'] for c in l]
    if len(r['lines']) < 2 or len(all_) < 40 or statistics.mean(c['sure'] for c in all_) < .75: to.unlink(missing_ok=True); out += 1; continue
    t = lay_out(r, dict(k=k, x0=0, y0=0, w=WIDE)); col = lambda l, i: [c['box'][i] for c in l]
    s = [['|'.join(c['t'] for c in l), col(l, 0), col(l, 2), col(l, 1), round(statistics.median(c['box'][3] - c['box'][1] for c in l)), cut, [i for i, c in enumerate(l) if c.get('gap')]] for l, cut in zip(t['lines'], t['cut'])]
    to.parent.mkdir(parents=True, exist_ok=True); to.write_text(json.dumps(dict(w=WIDE, h=round(im.height * k), s=s), ensure_ascii=False, separators=(',', ':'))); kept += 1
print(len(whole), 'whole books,', kept, 'pages with text,', out, 'left as photos')
