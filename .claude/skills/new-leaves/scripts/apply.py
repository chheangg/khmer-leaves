"""Adds proofreaders' files to library/corrections.json. Refuses anything that does not fit the reading; never overwrites what is there.
python3 apply.py a.json b.json ... [--write]   without --write it only reports"""
import json, os, sys, unicodedata
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *['..'] * 4)); C = ROOT + '/library/corrections.json'
have = json.load(open(C)); T = {r['photo'].split('-')[0]: r['lines'] for r in map(json.loads, open(ROOT + '/data/femc_photos/site_read.jsonl'))}; new = same = 0; bad = []
for f in [a for a in sys.argv[1:] if a != '--write']:
    d = json.load(open(f)); parts = [d.get('add', {}), d.get('fix', {})] if 'add' in d or 'fix' in d else [d]
    for part in parts:
        for no, rows in part.items():
            old = have.setdefault(no, [])  # an empty list means: looked at, nothing to change
            for row in rows:
                j, i, was, now, why = [*row, ''][:5]; l = T.get(no, []); l = l[j] if 0 <= j < len(l) else []
                ok = bool(now) and 0 < i < len(l) if not was else 0 <= i < len(l) and l[i]['t'] == was and was != now
                if not ok or any(not '\u1780' <= c <= '\u17ff' for c in now): bad.append((os.path.basename(f), no, row)); continue
                if any(o[:2] == [j, i] and (o[3] == now if not was else bool(o[2])) and (not o[2]) == (not was) for o in old): same += 1; continue
                old.append([j, i, was, now, why]); new += 1
print(new, 'new,', same, 'already there,', len(bad), 'refused'); [print('  refused', *b) for b in bad[:30]]
if '--write' in sys.argv:
    q = lambda x: json.dumps(x, ensure_ascii=False)
    open(C, 'w').write('{\n' + ',\n'.join(q(no) + ': [' + (('\n  ' + ',\n  '.join(q(r) for r in sorted(rows, key=lambda r: r[:2])) + '\n') if rows else '') + ']' for no, rows in have.items()) + '\n}\n')
