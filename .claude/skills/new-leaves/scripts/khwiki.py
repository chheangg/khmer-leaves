"""python3 khwiki.py "ពាក្យ" ["ពាក្យ" ...]   how Khmer Wikipedia writes something: number of articles with exactly these words, and two sentences that use them.
Look before writing any Khmer that is not in writing-khmer.md. 0 or 1 article: people do not write it that way, so say it another way. Answers are kept in data/work/khwiki.json, so nothing is asked twice."""
import fcntl, json, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
keep = Path('data/work/khwiki.json'); keep.parent.mkdir(parents=True, exist_ok=True); lock = open('data/work/khwiki.lock', 'w'); clean = lambda s: re.sub(r'<[^>]+>|\u200b|&\w+;', '', s)
for w in sys.argv[1:]:
    fcntl.flock(lock, fcntl.LOCK_EX); seen = json.loads(keep.read_text()) if keep.exists() else {}
    if w not in seen:
        q = urllib.parse.urlencode(dict(action='query', format='json', formatversion=2, list='search', srsearch=f'"{w}"', srlimit=2, srinfo='totalhits', srprop='snippet', maxlag=5))
        for n in range(3):
            try: d = json.load(urllib.request.urlopen(urllib.request.Request('https://km.wikipedia.org/w/api.php?' + q, headers={'User-Agent': 'khmer-text-check/1.0'}), timeout=25))
            except urllib.error.HTTPError as e:
                if e.code not in (429, 503): raise
                d = {}
            if 'query' in d: break
            time.sleep(30)
        else: raise SystemExit('Wikipedia is busy. Try again in ten minutes.')
        d = d['query']; seen[w] = [d['searchinfo']['totalhits'], [[x['title'], clean(x['snippet'])] for x in d['search']]]; keep.write_text(json.dumps(seen, ensure_ascii=False)); time.sleep(2.5)
    fcntl.flock(lock, fcntl.LOCK_UN); print(f'{seen[w][0]:>5}  «{w}»'); [print(f'         {t}: … {s} …') for t, s in seen[w][1]]
