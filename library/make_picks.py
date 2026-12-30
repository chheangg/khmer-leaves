"""python library/make_picks.py <folder of photos> site   the leaves of the four books shown large on the home page (site/picks): cut out like the others, the front one 3000 wide
Photos are named <no>_<page>.jpg or <no>-<page>.jpg, in full size, from BDRC. The words are in site/words.js (picks)."""
import sys, tempfile
from pathlib import Path
from PIL import Image
from make_leaves import cut_out
PICKS = {'1FEMC037360': (21, 10, 36), '1FEMC035693': (26, 30, 39), '1FEMC030841': (436, 12, 822), '1FEMC033202': (9, 14, 18)}  # the page in front first
photos, out = Path(sys.argv[1]), Path(sys.argv[2]) / 'picks'; out.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as t:
    (Path(t) / 'leaves').mkdir()
    for no, ps in PICKS.items():
        for i, p in enumerate(ps):
            f = next(f for f in (photos / f'{no}_{p:04d}.jpg', photos / f'{no}-{p:04d}.jpg') if f.exists()); at = cut_out(f, Path(t), 'x'); im = Image.open(Path(t) / 'leaves' / 'x.webp')
            if i: im = im.resize((1800, round(im.height * 1800 / im.width)), Image.LANCZOS)
            im.save(out / f'{no}-{i}.webp', quality=74, method=6); print(no, p, im.size, round((out / f'{no}-{i}.webp').stat().st_size / 1024), 'KB')
