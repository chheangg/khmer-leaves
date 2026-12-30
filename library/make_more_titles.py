"""python library/make_more_titles.py <list from the Internet Archive .json> site/more_titles.js <checked .jsonl>
Only manuscripts whose own BDRC record was opened and is open to all, released and scanned: {"no": ..., "ok": true}.
Titles of BDRC's Khmer manuscripts (CC0), same titles together. The list: archive.org/advancedsearch.php?q=collection:bdrc-khmermanuscripts&fl[]=identifier&fl[]=title&rows=6000&output=json"""
import json, re, sys, unicodedata
ok = {r['no'] for r in map(json.loads, open(sys.argv[3])) if r['ok']} - set(json.load(open('library/not_leaves.json'))); same = {}  # paper books (ក្រាំង) stay out: the site is only for palm leaves
for d in json.load(open(sys.argv[1]))['response']['docs']:
    t = unicodedata.normalize('NFC', re.sub('[\u200b-\u200d\ufeff]', '', str(d['title'])))
    t = re.sub(r'\s+', ' ', re.sub(r'\s*\([^)]*\)', '', t)).strip(' >-')  # (ក-គែ) is only which leaves
    no = d['identifier'].removeprefix('bdrc-W')
    if re.search('[ក-ឳ]', t) and no in ok: same.setdefault(t.replace(' ', ''), [t, []])[1].append(no)
rows = sorted(same.values(), key=lambda r: (-len(r[1]), r[0]))
open(sys.argv[2], 'w').write('// Titles: Buddhist Digital Resource Center, Khmer manuscripts, CC0. Made by library/make_more_titles.py\nconst MORE=' + json.dumps([[t, *sorted(set(n))] for t, n in rows], ensure_ascii=False, separators=(',', ':')) + ';\n')
print(len(rows), 'titles,', sum(len(set(n)) for _, n in rows), 'manuscripts')
