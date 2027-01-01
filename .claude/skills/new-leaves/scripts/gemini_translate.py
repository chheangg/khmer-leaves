"""English for pages of a book by one of Google's models, ten pages to a request. Key: ~/.gemini_key. Rules and examples: data/work/gemini/.
python gemini_translate.py <model> <out folder> <no>:<first>-<last> [...]
Writes <out>/<no>/<page>.json only for pages that pass the check (number of lines, Khmer only in braces and from the same line); log.jsonl has every request."""
import json, os, re, sys, time, urllib.request, urllib.error
os.chdir(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *['..'] * 4)))
model, out, *jobs = sys.argv[1:]; KEY = open(os.path.expanduser('~/.gemini_key')).read().strip(); os.makedirs(out, exist_ok=True); STEP = int(os.environ.get('STEP', 10))  # pages to a request
RULES = open('data/work/gemini/rules.txt').read() + ('\nEXAMPLES\n' + open('data/work/gemini/examples.txt').read() if os.path.exists('data/work/gemini/examples.txt') else '')
log = open(out + '/log.jsonl', 'a'); good = bad = 0
def khmer(no, p): return [x[0].replace('|', '') for x in json.load(open(f'site/text/{no}/{p}.json'))['s']]
def wrong(E, T):
    if not isinstance(E, list) or len(E) != len(T) or not all(isinstance(x, str) and x.strip() for x in E): return f'lines {len(E) if isinstance(E, list) else 0} of {len(T)}'
    for i, x in enumerate(E):
        if x.count('{') != x.count('}') or re.search('[\u1780-\u17ff]', re.sub(r'\{[^}]*\}', '', x)): return f'line {i + 1}: Khmer outside braces'
        for k in re.findall(r'\{([^}]*)\}', x):
            if k not in T[i]: return f'line {i + 1}: not on this line: {k}'
def clean(x): return ''.join(q if q.startswith('{') else re.sub('[។៕ៗ៚]+', '', q) for q in re.split(r'(\{[^}]*\})', x)).strip() if isinstance(x, str) else x  # full stops of the leaf left outside braces
def brace(x, line):  # Khmer that stands on this line but was left outside braces gets its braces
    return ''.join(q if q.startswith('{') else re.sub('[\u1780-\u17ff]+', lambda m: '{' + m[0] + '}' if m[0] in line else m[0], q) for q in re.split(r'(\{[^}]*\})', x)) if isinstance(x, str) else x
def ask(text):
    body = {'systemInstruction': {'parts': [{'text': RULES}]}, 'contents': [{'role': 'user', 'parts': [{'text': text}]}], 'generationConfig': {'responseMimeType': 'application/json', 'temperature': 0.2}}
    for t in range(5):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent', json.dumps(body).encode(), {'x-goog-api-key': KEY, 'Content-Type': 'application/json'}), timeout=900)); break
        except urllib.error.HTTPError as e:
            m = e.read().decode().replace(KEY, '***'); print(time.strftime('%H:%M:%S'), e.code, re.sub(r'\s+', ' ', m)[:300], flush=True)
            if 'PerDay' in m: print(re.findall(r'"quotaValue": *"(\d+)"', m), 'requests a day;', model, 'free limit of today reached', good, 'pages'); sys.exit(0)
            if e.code not in (429, 500, 502, 503, 504): return None, None, f'HTTP {e.code}'
        except Exception as e: print(type(e).__name__, str(e)[:100], flush=True)
        time.sleep(240 * (t + 1))  # a busy answer seems to count against the day's limit, so wait long
    else: return None, None, 'no answer'
    c = (r.get('candidates') or [{}])[0]; x = ''.join(p.get('text', '') for p in c.get('content', {}).get('parts', []) if not p.get('thought'))
    return x, r.get('usageMetadata'), c.get('finishReason') or str(r.get('promptFeedback'))
for job in jobs:
    no, a, b = re.fullmatch(r'(\w+):(\d+)-(\d+)', job).groups(); os.makedirs(f'{out}/{no}', exist_ok=True)
    P = [p for p in range(int(a), int(b) + 1) if os.path.exists(f'site/text/{no}/{p}.json') and not os.path.exists(f'{out}/{no}/{p}.json')]
    for i in range(0, len(P), STEP):
        Q = P[i:i + STEP]; T = {p: khmer(no, p) for p in Q}; t0 = time.time()
        x, use, end = ask('\n\n'.join(f'PAGE {p} ({len(T[p])} lines)\n' + '\n'.join(f'{n + 1}. {l}' for n, l in enumerate(T[p])) for p in Q))
        log.write(json.dumps({'model': model, 'no': no, 'pages': Q, 'end': end, 'use': use, 'seconds': round(time.time() - t0), 'text': x}, ensure_ascii=False) + '\n'); log.flush()
        try: got = {int(d['page']): [clean(x) for x in d['lines']] for d in json.loads(re.sub(r'^```(json)?|```$', '', (x or '').strip()).strip())['pages']}
        except Exception: got = {}
        for p in Q:
            if isinstance(got.get(p), list) and len(got[p]) == len(T[p]): got[p] = [brace(x, l) for x, l in zip(got[p], T[p])]
            w = wrong(got.get(p), T[p])
            if w: bad += 1; print(no, p, w, flush=True)
            else: good += 1; json.dump(got[p], open(f'{out}/{no}/{p}.json', 'w'), ensure_ascii=False)
        print(model, no, Q[0], Q[-1], end, round(time.time() - t0), 's', {k: v for k, v in (use or {}).items() if isinstance(v, int)}, flush=True)
print(model, 'passed', good, 'refused', bad)
