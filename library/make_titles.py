"""python library/make_titles.py data/efeo/records.json library/efeo_titles.js   the catalogue of EFEO's Khmer manuscripts, one entry per manuscript
Records: Ecole francaise d'Extreme-Orient on NAKALA (CC BY 4.0), read through api.datacite.org (prefix 10.34847, "manuscrit khmer")"""
import html, json, os, re, sys
from collections import Counter

R = json.load(open(sys.argv[1], encoding='utf8')); M = {}; odd = []; PHOTOS = {}
for r in R:
    a = r['attributes']; t = html.unescape(html.unescape(a['titles'][0]['title'])); t = re.sub('[\u200b\ufeff]', '', t).strip()
    assert any(x.get('rightsIdentifier') == 'cc-by-4.0' for x in a['rightsList']), r['id']
    m = re.match(r'(.*?)\s*-\s*(\d+)-(\d+)$', t); name, no, part = (m[1], m[2], int(m[3])) if m else (t, '', 0)
    if not m: odd.append(t)
    k = re.match(r'(.*?)\s*\(([^()]*[ក-៿].*)\)\s*$', name); la, km = (k[1], k[2]) if k else (name, '')
    both = lambda s: [x.strip() for x in re.split(r'\s*<\s*', s) if x.strip()]
    s = [x['subject'] for x in a['subjects']]; kind = ''
    if len(s) >= 2:  # 'Romans classiques (Classic novels' and 'ប្រលោមលោកបុរាណ)', in either order
        k2 = next(x for x in s if re.search('[ក-៿]', x)); e2 = next(x for x in s if not re.search('[ក-៿]', x)); e2 = 'Vinaya (Discipline)' if e2.startswith('Vinaya') else e2.split('(')[-1]; kind = [e2 if e2 == 'Vinaya (Discipline)' else e2.strip(' )'), k2.strip(' )')]
    n = sum(x['relationType'] == 'HasPart' for x in a['relatedIdentifiers']); y = next((d['date'] for d in a['dates'] if d['dateType'] == 'Created'), '')
    e = M.setdefault(no or r['id'], dict(no=no, km=[], la=[], kind=kind, year=y, parts=[]))
    for q, v in (('km', both(km)), ('la', both(la))): e[q] += [x for x in v if x not in e[q]]
    e['parts'].append([part, r['id'], n]); PHOTOS[r['id']] = [x['relatedIdentifier'].rsplit('/', 1)[1] for x in a['relatedIdentifiers'] if x['relationType'] == 'HasPart']
for e in M.values(): e['parts'].sort()
# English names: our own translation, one per title. 'number|name' covers every record with that title; '~latin|name' is for titles with no Khmer
P = [l.rstrip('\n').split('|') for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'english.txt'), encoding='utf8')]; one = lambda t: ' '.join(t.split())
title = lambda e: one(e['km'][0] if e['km'] else '~' + e['la'][0]); E = {k if k[0] == '~' else title(M[k]): v for k, v in P}
for e in M.values():
    if title(e) in E: e['en'] = E[title(e)]
for e in M.values():  # the photos of one manuscript, part by part: library/efeo_photos/0001.json
    d = os.path.join(os.path.dirname(sys.argv[2]), 'efeo_photos'); os.makedirs(d, exist_ok=True); json.dump([PHOTOS[p[1]] for p in e['parts']], open(os.path.join(d, (e['no'] or e['parts'][0][1].split('.')[-1]) + '.json'), 'w'), separators=(',', ':'))
L = sorted(M.values(), key=lambda e: (e['no'] == '', e['no']))
open(sys.argv[2], 'w', encoding='utf8').write("// Titles: Ecole francaise d'Extreme-Orient (EFEO), Khmer manuscripts on NAKALA, CC BY 4.0. Made by library/make_titles.py\nconst TITLES = [\n" + ',\n'.join(json.dumps(e, ensure_ascii=False, separators=(',', ':')) for e in L) + '\n];\n')
print(len(R), 'records,', len(L), 'manuscripts,', sum(p[2] for e in L for p in e['parts']), 'files; no Khmer title:', sum(not e['km'] for e in L), '; no number:', len(odd), odd[:4]); print(Counter(str(e['kind']) for e in L)); print(Counter(e['year'] for e in L).most_common(12)); print(Counter(len(e['km']) for e in L)); print([e for e in L if len(e['km']) > 3][:2]); print('with an English name:', sum('en' in e for e in L))
