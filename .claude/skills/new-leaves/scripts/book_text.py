"""Text of the pages of a book, for translating, and a check of the translations.
python book_text.py show <no> <first> <last>    python book_text.py check <no> <first> <last>
English goes to site/text/en/<no>/<page>.json, a list with one string per written line."""
import json, os, re, sys
os.chdir(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *['..'] * 4)))
what, no, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); bad = done = 0
main = next(l['p'] for l in json.loads(open('site/leaves.js').read().split('globalThis.LEAVES=')[1].rstrip().rstrip(';')) if l['no'] == no)
for p in range(a, b + 1):
    f = f'site/text/{no}/{p}.json'; own = f'site/text/{no}.json'
    if p == main: T = [''.join(c['t'] for c in l) for l in json.load(open(own))['lines']]
    elif os.path.exists(f): T = [x[0].replace('|', '') for x in json.load(open(f))['s']]
    else: continue
    if what == 'show': print(f'## page {p}' + (' (already translated, for the thread of the story only)' if p == main else '')); print('\n'.join(T)); continue
    if p == main: continue
    e = f'site/text/en/{no}/{p}.json'
    if not os.path.exists(e): print(p, 'missing'); bad += 1; continue
    E = json.load(open(e)); done += 1
    if len(E) != len(T) or not all(isinstance(x, str) and x.strip() for x in E): print(p, 'lines', len(E), 'should be', len(T)); bad += 1; continue
    for i, x in enumerate(E):
        if x.count('{') != x.count('}') or re.search('[\u1780-\u17ff]', re.sub(r'\{[^}]*\}', '', x)): print(p, i, 'Khmer outside braces, or a brace left open'); bad += 1
        for k in re.findall(r'\{([^}]*)\}', x):
            if k not in T[i]: print(p, i, 'not on this line:', k); bad += 1
if what == 'check': print(done, 'pages,', bad, 'problems')
