"""python library/make_english.py [site]   the English words of every translated page, for the search page: site/text/find/<first three letters>.json
{word: [[place of the book in leaves.js, page, page, ...], ...]}. Made at each publish, not kept in git. Khmer left in {...} is skipped."""
import json, os, re, shutil, sys, unicodedata
from collections import defaultdict
site = sys.argv[1] if len(sys.argv) > 1 else 'site'
# the same list as in site/search.js
STOP = set(re.search(r"const STOP = new Set\('([^']+)'", open(f'{site}/search.js', encoding='utf-8').read())[1].split())
plain = lambda s: ''.join(c for c in unicodedata.normalize('NFD', s) if not unicodedata.combining(c)).lower().replace('ø', 'o').replace('œ', 'o')
leaves = [json.JSONDecoder().raw_decode(l)[0] for l in open(f'{site}/leaves.js', encoding='utf-8') if l.startswith('{"no"')]
assert len(leaves) > 600, len(leaves)
places, pages = defaultdict(lambda: defaultdict(list)), 0
for at, l in enumerate(leaves):
    t = l.get('t') or []; own = {p for a, b in zip(t[::2], t[1::2]) for p in range(a, b + 1)}
    files = {p: f'{site}/text/en/{l["no"]}/{p}.json' for p in own if p != l.get('p')}
    if l.get('e'): files[l.get('p', 0)] = f'{site}/text/en/{l["no"]}.json'
    for p, f in sorted(files.items()):
        if not os.path.exists(f): continue
        pages += 1
        for w in set(re.findall('[a-z]{2,}', re.sub(r'\{[^}]*\}', ' ', plain(' '.join(x or '' for x in json.load(open(f, encoding='utf-8'))))))) - STOP: places[w][at].append(p)
out = f'{site}/text/find'; shutil.rmtree(out, ignore_errors=True); os.makedirs(out); parts = defaultdict(dict)
for w in sorted(places): parts[w[:3]][w] = [[at, *p] for at, p in places[w].items()]
for k, d in parts.items(): json.dump(d, open(f'{out}/{k}.json', 'w'), separators=(',', ':'))
size = [os.path.getsize(f'{out}/{k}.json') for k in parts]
print(f'{pages} English pages of {len({a for p in places.values() for a in p})} manuscripts, {len(places)} words in {len(parts)} files, {sum(size) / 1e6:.1f} MB, the largest {max(size) / 1e3:.0f} KB')
