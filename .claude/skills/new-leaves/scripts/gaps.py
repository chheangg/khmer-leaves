"""Letters the reader skipped: finds gaps between letters that have ink in them and puts them on sheets, 27 to a page.
.venv/bin/python gaps.py [all]   leaves on the site without corrections yet, or all of them. Writes data/work/gaps/: sheets, list.json, context.txt"""
import json, os, statistics as st, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *['..'] * 4)); os.chdir(ROOT); W = 'data/work/gaps/'; os.makedirs(W, exist_ok=True)
done = {} if 'all' in sys.argv else json.load(open('library/corrections.json'))
site = {l['no'] for l in json.loads(open('site/leaves.js').read().split('globalThis.LEAVES=')[1].rstrip().rstrip(';'))} - set(done)
G, T = [], {}
for r in map(json.loads, open('data/femc_photos/site_read.jsonl')):
    no = r['photo'].split('-')[0]
    if no not in site: continue
    photo = next(p for p in (f"data/femc_photos/{d}/{r['photo']}" for d in ('new', 'many', 'more')) if os.path.exists(p)); T[no] = r['lines']
    im = Image.open(photo).convert('L'); d = np.asarray(im.filter(ImageFilter.BoxBlur(25)), np.float32) - np.asarray(im, np.float32)
    for j, l in enumerate(r['lines']):
        if len(l) < 4: continue
        w = st.median(c['box'][2] - c['box'][0] for c in l); usual = st.median(float((d[max(0, c['box'][1]):c['box'][3], c['box'][0]:c['box'][2]] > 18).mean() if c['box'][2] > c['box'][0] else 0) for c in l)
        for i in range(1, len(l)):
            a, b = l[i - 1]['box'], l[i]['box']; x0, x1, y0, y1 = a[2], b[0], min(a[1], b[1]), max(a[3], b[3]); h = (y1 - y0) // 6
            if not .6 * w < x1 - x0 < 6 * w: continue
            q = d[y0 + h:y1 - h, x0:x1] > 18
            # as much ink as a letter has, over at least half a letter's width
            if q.mean() / max(usual, .01) > .6 and (q.mean(0) > .06).sum() / w > .45: G.append(dict(no=no, photo=photo, line=j, place=i, x0=int(x0), x1=int(x1), y0=int(y0), y1=int(y1)))
json.dump(G, open(W + 'list.json', 'w'))
with open(W + 'context.txt', 'w') as f:
    for n, g in enumerate(G): l = [c['t'] for c in T[g['no']][g['line']]]; i = g['place']; f.write(f"#{n} {g['no']} line {g['line']} place {i}: {''.join(l[max(0, i - 10):i])} [?] {''.join(l[i:i + 10])}\n")
A = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 16); w, h, N = 490, 150, 27
for pg in range(0, len(G), N):
    sheet = Image.new('RGB', (w * 3, h * 9), 'white'); D = ImageDraw.Draw(sheet)
    for n, g in enumerate(G[pg:pg + N]):
        l = T[g['no']][g['line']]; i = g['place']; x0, x1 = l[max(0, i - 3)]['box'][0] - 10, l[min(len(l), i + 3) - 1]['box'][2] + 10; k = min((w - 14) / (x1 - x0), 118 / (g['y1'] - g['y0'] + 16))
        c = Image.open(g['photo']).convert('RGB').crop((x0, g['y0'] - 8, x1, g['y1'] + 8)); c = c.resize((int(c.width * k), int(c.height * k))); X, Y = n % 3 * w + 5, n // 3 * h + 22
        sheet.paste(c, (X, Y)); D.text((X, Y - 20), f'#{pg + n}', fill='black', font=A); D.rectangle((X + (g['x0'] - x0) * k, Y - 2, X + (g['x1'] - x0) * k, Y + c.height + 1), outline='red', width=2)
    sheet.save(f'{W}g{pg // N:02d}.png')
print(len(G), 'gaps on', -(-len(G) // N), 'sheets')
