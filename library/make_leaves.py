"""Real leaves for the site: cut out of BDRC's photo, with the reader's text and where each letter stands.
python library/make_leaves.py <reader's output .jsonl> <folder of BDRC records .ttl> site <folder of photos> [...]
Can be run again: a leaf already cut out is not cut again. Only whole leaves in colour, open to all in BDRC's record, are used.
Photos: Buddhist Digital Resource Center with FEMC and Cambodia's Ministry of Culture and Fine Arts. Their policy puts
scanned manuscripts in the public domain (https://www.bdrc.io/access-policies/)."""
import difflib, json, re, shutil, statistics, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd

READER = '2026-12-29'  # which reader wrote the text: corrections people make belong to one reading
WIDE, SURE = 3000, .85
OUT = {'1FEMC039072': 'too faded', '1FEMC035738': 'smudged, notes between the lines'}  # left out after looking at the photo
# why a leaf is shown with a warning, and the word for it in site/words.js
WEAK = {'torn': 'torn', 'photo cuts the leaf': 'cut', 'too little text': 'little', 'reader too unsure': 'unsure', 'a line not read': 'line', 'too faded': 'faded', 'smudged, notes between the lines': 'smudged'}
EMPTY = {'1FEMC034021'}  # blank leaves: the reader took marks on them for letters (seen on the photo)
MISSED = {'1FEMC036897'}  # the reader did not see a whole line of these
# shown first, with an English title (ours, unchecked)
FIRST = {'1FEMC031159': 'The first awakening, a life of the Buddha', '1FEMC030209': 'Sutra on Nirvana', '1FEMC033688': 'Sutra on Blessings', '1FEMC034320': 'Lady Subhadra',
         '1FEMC031791': 'Monks’ rules: the time of probation', '1FEMC030525': 'Chbab Trineti, a code of conduct', '1FEMC034004': 'King Milinda', '1FEMC033371': 'Mongkol Vivat, on the Buddhas still to come',
         '1FEMC030841': 'Phuong Malai', '1FEMC032739': 'Prince Temiya', '1FEMC032107': 'Kassapa, Moggallana and Cunda'}
LATER = {'1FEMC035693'}  # more recent than most
NAMED = {'1FEMC033202': 'Care for a dying person'}  # an English title for others, given after reading the whole book


def cut_out(photo, site, no):
    """The leaf without its black background; says where it was on the photo, and how much of its outline is there."""
    im = Image.open(photo).convert('RGB'); k = WIDE / im.width; im = im.resize((WIDE, round(im.height * k)), Image.LANCZOS)
    a = np.asarray(im); lit = nd.gaussian_filter(a.max(2).astype(float), 1.5) > 62
    lab, n = nd.label(nd.binary_opening(lit, iterations=4)); leaf = lab == 1 + np.argmax(np.bincount(lab.ravel())[1:])
    # only real holes stay open: dark letters must not become see-through
    gaps, n = nd.label(~leaf); many, ids = np.bincount(gaps.ravel(), minlength=n + 1), np.arange(n + 1); light = nd.mean(a.max(2), gaps, ids)
    edge = np.unique(np.concatenate([gaps[0], gaps[-1], gaps[:, 0], gaps[:, -1]])); leaf |= ((ids > 0) & ((many < 130) | (light > 45)) & ~np.isin(ids, edge))[gaps]
    y, x = np.where(leaf); x0, y0, x1, y1 = (int(v) for v in (x.min(), y.min(), x.max() + 1, y.max() + 1))
    # whole: no end torn off, no bite out of an edge. Compared with a smooth outline of the same leaf
    own = leaf[y0:y1, x0:x1]; cols = own.any(0); top = np.where(cols, own.argmax(0), 0); low = np.where(cols, own.shape[0] - own[::-1].argmax(0), 0); xs = np.arange(own.shape[1])
    line = lambda v: np.polyval(np.polyfit(xs[::20], nd.median_filter(v, 401)[::20], 3), xs)
    bite = max(float(np.percentile(top - line(top), 98.5)), float(np.percentile(line(low) - low, 98.5))) / own.shape[0]
    end = max(own[:, 25].size - own[:, 25:60].any(1).sum(), own[:, -25].size - own[:, -60:-25].any(1).sum()) / own.shape[0]
    im.putalpha(Image.fromarray((nd.binary_erosion(leaf) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1))); im = im.crop((x0, y0, x1, y1))
    im.save(site / 'leaves' / f'{no}.webp', quality=80, method=4); im.resize((1300, round(im.height * 1300 / im.width)), Image.LANCZOS).save(site / 'leaves' / f'{no}-s.webp', quality=78, method=4)
    return dict(k=k, x0=x0, y0=y0, w=im.width, h=im.height, bite=round(bite, 3), end=round(float(end), 3), touches=x0 == 0 or x1 == WIDE)


def lay_out(row, at):
    """Letters placed on the cut-out leaf; pieces short enough to be shown large, cut at the widest gaps."""
    k, x0, y0, W = at['k'], at['x0'], at['y0'], at['w']; lines, cuts, guess = [], [], []
    for line in row['lines']:
        s = [{'t': c['t'], 'box': [round(c['box'][0] * k - x0), round(c['box'][1] * k - y0), round(c['box'][2] * k - x0), round(c['box'][3] * k - y0)], 'g': [round(c['sure'] * 100), c.get('or', '')]} for c in line]
        wide = statistics.median(c['box'][2] - c['box'][0] for c in s); gap = [0] + [b['box'][0] - a['box'][2] for a, b in zip(s, s[1:])]
        for n in (1, 2):  # one or two letters alone in the left margin are the leaf's own number
            if len(s) > n + 5 and gap[n] > wide and s[n - 1]['box'][2] < W * .075: s, gap = s[n:], [0] + gap[n + 1:]; break
        for c, g in zip(s, gap):
            if g > wide * .8: c['gap'] = 1

        def cut(a, b):
            long = s[b - 1]['box'][2] - s[a]['box'][0]
            if long <= W * .37 or b - a < 8: return [a]
            i = max(range(a + 3, b - 3), key=lambda i: gap[i] - wide * 3 * abs((s[i]['box'][0] - s[a]['box'][0]) / long - .5)); return cut(a, i) + cut(i, b)
        cuts.append(cut(0, len(s))); guess.append([c.pop('g') for c in s]); lines.append(s)
    return dict(lines=lines, cut=cuts, guess=guess)


def corrected(row, fixes, no):
    """Mistakes found by comparing the text with the photo, from corrections.json: [line, letter, read as, should be, why], both counted from 0. Read as "": the reader skipped a letter before this place."""
    gone, new = [], []
    for j, i, was, now, *_ in fixes:
        line = row['lines'][j] if j < len(row['lines']) else []
        if not was and 0 < i < len(line): a, b = line[i - 1]['box'], line[i]['box']; new.append((j, i, {'t': now, 'sure': 1, 'or': '', 'box': [a[2], min(a[1], b[1]), max(a[2] + 1, b[0]), max(a[3], b[3])]})); continue
        if i >= len(line) or line[i]['t'] != was: print(f'{no}: line {j} letter {i} is not {was}, left alone'); continue
        if now: line[i].update(t=now, sure=1, **{'or': ''})
        else: gone.append((j, i))
    for j, i in {x[:2] for x in new}:  # several skipped at one place share its width, in the order given
        same = [x[2] for x in new if x[:2] == (j, i)]; x0, y0, x1, y1 = same[0]['box']; w = (x1 - x0) / len(same)
        for n, c in enumerate(same): c['box'] = [round(x0 + n * w), y0, round(x0 + (n + 1) * w), y1]
    for j, i, c in reversed(sorted([*new, *((j, i, None) for j, i in gone)], key=lambda x: x[:2])): row['lines'][j].insert(i, c) if c else row['lines'][j].pop(i)
    row['lines'] = [l for l in row['lines'] if l]  # a line with nothing left was never writing
    return row


def reread(lines, no, p):
    """A book our reader read badly, its lines corrected from the photo by AI: library/reread/<no>.json, {page: [line, ...]}, "" where there is no writing.
    Letters that were right keep their place; the others share the room between their neighbours. Gives the lines and how many letters were changed."""
    f = Path(__file__).parent / 'reread' / f'{no}.json'; new = json.loads(f.read_text()).get(str(p)) if f.exists() else None
    if not new: return lines, 0
    if len(new) != len(lines): raise SystemExit(f'{no} page {p}: {len(new)} corrected lines for {len(lines)}')
    out, n = [], 0
    for old, t in zip(lines, new):
        if not t: continue
        c = re.findall(r'[ក-ឳ](?:[៉៊]?្[ក-ឳ])*[ា-៑៓]*|\S', t); s = []
        for op, a, b, i, j in difflib.SequenceMatcher(None, [x['t'] for x in old], c, autojunk=False).get_opcodes():
            if op == 'equal': s += [{**x, 'sure': 1, 'or': ''} for x in old[a:b]]; continue
            n += max(b - a, j - i)
            if i == j: continue
            x0 = old[a]['box'][0] if a < b else old[a - 1]['box'][2] if a else old[0]['box'][0]; x1 = old[b - 1]['box'][2] if a < b else old[a]['box'][0] if a < len(old) else old[-1]['box'][2]
            x1 = max(x1, x0 + j - i); near = old[a:b] or old[max(0, a - 1):a + 1]; y0, y1 = min(x['box'][1] for x in near), max(x['box'][3] for x in near); w = (x1 - x0) / (j - i)
            s += [{'t': c[k], 'sure': 1, 'or': '', 'box': [round(x0 + (k - i) * w), y0, round(x0 + (k - i + 1) * w), y1]} for k in range(i, j)]
        out.append(s)
    return out, n


COUNT = {'1FEMC030294': 55}  # no page count in BDRC's record; counted in its list of images
def pages(folder, no, photo):
    """Which page of the manuscript this is, and how many there are."""
    n = [int(m[1]) for f in Path(folder).glob(f'*{no}.ttl') if (m := re.search(r'volumePagesTotal\s+(\d+)', f.read_text()))] or [COUNT[x] for x in [no] if x in COUNT]; p = re.fullmatch(no + r'-(\d{4})\.jpg', photo)
    return {'p': int(p[1]), 'of': n[0]} if n and p and int(p[1]) <= n[0] else {}


def others(site, no, main):
    """r: the other pages that have text, from make_pages.py, as [first, last, first, last, ...]. t: those with English, the same way,
    once every page with text has it: a half-translated book is not shown in English"""
    out = {}; have = lambda at: {int(f.stem) for f in (site / 'text' / at).glob('*.json')}; khmer, english = have(no), have('en/' + no)
    if (site / 'text/en' / f'{no}.json').exists(): english |= khmer & {main}  # the main page has its English in its own file
    for key, pages in (('r', khmer), ('t', english if khmer <= english else set())):
        r = []
        for p in sorted(pages): r[-1:] = [p] if r and r[-1] == p - 1 else [*r[-1:], p, p]
        if r: out[key] = r
    return out


def record(folder, no):
    """Title from BDRC's record, without the page range some of them end with."""
    text = lambda r: (folder / f'{r}.ttl').read_text(errors='ignore') if (folder / f'{r}.ttl').exists() else ''
    t, a = text('MW' + no), text('W' + no)
    m = re.search(r'skos:prefLabel\s+([^;]*?)\s*[;.]\s*\n', t); names = dict((l, n) for n, l in re.findall(r'"([^"]*)"@([\w-]+)', m[1])) if m else {}
    tidy = lambda n: re.sub(r'\s*\([^)]*(?:-|–)[^)]*\)\s*$', '', n).strip()
    return tidy(names.get('km') or names.get('pi-Khmr') or names.get('pi-khmr') or ''), names.get('km-x-twktt', '').strip(), 'AccessOpen' in a


def one(job):
    no, photo, site, old = job
    try: return no, old or cut_out(photo, site, no)
    except Exception as e: return no, dict(error=str(e))


if __name__ == '__main__':
    read, meta, site, *folders = map(Path, sys.argv[1:]); done = read.parent / 'cut.json'; old = json.loads(done.read_text()) if done.exists() else {}
    rows = {}
    for r in map(json.loads, read.open()): rows[r['photo'].split('-')[0]] = r
    for no in json.loads((Path(__file__).parent / 'not_leaves.json').read_text()):  # paper books (ក្រាំង): the site is only for palm leaves
        rows.pop(no, 0)
        for f in (site / 'leaves' / f'{no}.webp', site / 'leaves' / f'{no}-s.webp', site / 'text' / f'{no}.json', site / 'text/en' / f'{no}.json'): f.unlink(missing_ok=True)
        for d in (site / 'text' / no, site / 'text/en' / no): shutil.rmtree(d, ignore_errors=True)
    fixes = json.loads((Path(__file__).parent / 'corrections.json').read_text()); rows = {no: corrected(r, fixes.get(no, []), no) for no, r in rows.items()}
    again = {}
    for no in rows:  # books corrected from the photo by AI start from the reading of the whole book, as make_pages.py does
        if not (Path(__file__).parent / 'reread' / f'{no}.json').exists(): continue
        r = next(r for f in sorted((read.parent / 'books').glob('read*.jsonl')) for l in f.open() if rows[no]['photo'] in l and l.endswith('\n') for r in [json.loads(l)]); lines, again[no] = reread([l for l in r['lines'] if len(l) > 2], no, int(r['photo'][-8:-4])); rows[no] = {**r, 'lines': lines}
    for no in EMPTY & rows.keys(): rows[no] = {**rows[no], 'lines': []}
    where = {no: next(f / r['photo'] for f in folders if (f / r['photo']).exists()) for no, r in rows.items()}
    for d in ('leaves', 'text'): (site / d).mkdir(exist_ok=True)
    with ProcessPoolExecutor(2) as pool:
        for no, at in pool.map(one, [(no, where[no], site, old.get(no)) for no in rows]): old[no] = at
    done.write_text(json.dumps(old)); shelf, left = ([], [], []), {}
    for no in [*(n for n in FIRST if n in rows), *sorted(n for n in rows if n not in FIRST)]:
        at = old[no]; km, la, is_open = record(meta, no); all_ = [c for l in rows[no]['lines'] for c in l]
        why = ('cut failed' if 'error' in at else 'paper, not palm leaf' if at['h'] > at['w'] * .3 else 'not open' if not is_open else 'no Khmer title' if not km else 'a line not read' if no in MISSED else OUT[no] if no in OUT else None if no in FIRST else 'photo cuts the leaf' if at['touches'] else 'torn' if at['bite'] > .07 or at['end'] > .3
               else 'too little text' if len(rows[no]['lines']) < 3 or len(all_) < 90 else 'reader too unsure' if sum(c['sure'] for c in all_) / len(all_) < .8 else None)
        sure = sum(c['sure'] for c in all_) / max(1, len(all_)); bad = WEAK.get(why); bad = bad and ('blank' if not all_ else bad); poor = bool(bad) and (bad not in ('torn', 'cut') or sure < .8 or len(all_) < 90)
        if why: left.setdefault(why, []).append(no)
        if why and not bad:  # nothing to show, or not ours to show
            for f in (site / 'leaves' / f'{no}.webp', site / 'leaves' / f'{no}-s.webp', site / 'text' / f'{no}.json'): f.unlink(missing_ok=True)
            old.pop(no); continue
        rows[no]['lines'] = [l for l in rows[no]['lines'] if l]
        t = lay_out(rows[no], at); (site / 'text' / f'{no}.json').write_text(json.dumps(t, ensure_ascii=False, separators=(',', ':')))
        # c: letters changed when it was compared with the photo. e: there is an English translation, site/text/en/<no>.json. x: what is wrong with this leaf. z: the reading is poor, so the page shows it only when asked
        o = {'no': no, 'title': km, 'la': la, 'en': FIRST.get(no) or NAMED.get(no, ''), 'w': at['w'], 'h': at['h'], 'n': sum(map(len, t['lines'])), 'u': sum(g[0] < SURE * 100 for l in t['guess'] for g in l), **pages(meta, no, rows[no]['photo']), **({'a': 1} if (site / 'about' / f'{no}.json').exists() else {}), **({'c': len(fixes[no])} if no in fixes else {'c': again[no]} if again.get(no) else {}), **({'e': 1} if Path(site, 'text/en', no + '.json').exists() else {}), **others(site, no, pages(meta, no, rows[no]['photo']).get('p')), **({'late': 1} if no in LATER else {}), **({'x': bad} if bad else {}), **({'z': 1} if poor else {})}
        shelf[2 if poor else 1 if bad else 0].append((o, ['|'.join(c['t'] for c in l) for l in t['lines']]))
    out, inside = [o for s in shelf for o, _ in s], [t for s in shelf[:2] for _, t in s]  # good leaves, then torn ones, then the poorly read, which the search inside leaves does not use
    done.write_text(json.dumps(old))
    (site / 'leaves.js').write_text('// Whole leaves with their photo. Text read by machine, not checked by a person. Photos and titles: BDRC, public domain and CC0. Made by library/make_leaves.py\n'
                                    f"globalThis.READER='{READER}';globalThis.LEAVES=[\n" + ',\n'.join(json.dumps(o, ensure_ascii=False, separators=(',', ':')) for o in out) + '];\n')
    (site / 'text' / 'all.json').write_text(json.dumps(inside, ensure_ascii=False, separators=(',', ':')))
    print(len(out), 'leaves,', sum(o['n'] for o in out), 'letters,', sum(o['u'] for o in out), 'unsure; left out:', {k: len(v) for k, v in left.items()}); (read.parent / 'left_out.json').write_text(json.dumps(left))
