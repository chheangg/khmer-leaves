"""Saves room on the disk: photos that are read already are kept 4000 wide instead of about 6000. BDRC has the originals.
The width each had when it was read goes to data/work/widths.jsonl first, because the boxes in read.jsonl are in that width (library/make_pages.py uses it).
python shrink.py [book ...]   without a book: every photo that is read"""
import io, json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *['..'] * 4)); os.chdir(ROOT); B = 'data/femc_photos/books'; W = 'data/work/widths.jsonl'; TO = 4000
read = set(re.findall(r'"photo": "([^"]+)"', open(B + '/read.jsonl').read())); known = {json.loads(l)[0] for l in open(W)} if os.path.exists(W) else set(); log = open(W, 'a')
def one(f):
    try:
        im = Image.open(f); w, h = im.size; name = os.path.basename(f)
        if w <= TO * 1.1 or name not in read or name in known: return 0
        b = io.BytesIO(); im.convert('RGB').resize((TO, round(h * TO / w)), Image.LANCZOS).save(b, 'JPEG', quality=84); was = os.path.getsize(f)
        if b.tell() >= was: return 0
        log.write(json.dumps([name, w, h]) + '\n'); log.flush(); open(f + '.small', 'wb').write(b.getvalue()); os.replace(f + '.small', f); return was - b.tell()
    except FileNotFoundError: return 0
F = [os.path.join(B, n, p) for n in (sys.argv[1:] or sorted(os.listdir(B))) if os.path.isdir(os.path.join(B, n)) for p in os.listdir(os.path.join(B, n)) if p.endswith('.jpg')]
with ThreadPoolExecutor(3) as pool: S = list(pool.map(one, F))
print(sum(map(bool, S)), 'of', len(F), 'photos made smaller,', round(sum(S) / 1e9, 2), 'GB saved')
