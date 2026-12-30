"""python3 khwiki.py "ពាក្យ" ["ពាក្យ" ...]   how Khmer Wikipedia writes something: number of articles with exactly these words, and sentences that use them.
python3 khwiki.py --find "ពាក្យ"   which articles are about it;   --read "title" [letters]   the article itself, to learn how it explains the subject.
Look before writing any Khmer that is not in writing-khmer.md. 0 or 1 article: people do not write it that way, so say it another way.
The first run takes the whole Khmer Wikipedia from Wikimedia (34 MB, CC BY-SA, made for this kind of use) and keeps its text in data/work/kmwiki.txt; after that nothing is asked of Wikipedia."""
import bz2, re, sys, unicodedata, urllib.request
from pathlib import Path
src, txt = Path('data/work/kmwiki_dump/kmwiki.xml.bz2'), Path('data/work/kmwiki.txt')
tidy = lambda s: unicodedata.normalize('NFC', re.sub('[\u200b-\u200d\u2060\ufeff]', '', s)).replace('ឲ្យ', 'ឱ្យ').replace('ឲ', 'ឱ')
if not txt.exists():
    if not src.exists(): src.parent.mkdir(parents=True, exist_ok=True); r = urllib.request.Request('https://dumps.wikimedia.org/kmwiki/latest/kmwiki-latest-pages-articles.xml.bz2', headers={'User-Agent': 'khmer-text-check/1.0'}); src.write_bytes(urllib.request.urlopen(r).read())
    out = []
    for m in re.finditer(r'<title>([^<]*)</title>\s*<ns>0</ns>.*?<text[^>]*>(.*?)</text>', bz2.decompress(src.read_bytes()).decode(), re.S):
        t = m[2].replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"').replace('&amp;', '&')
        if t.lstrip().upper().startswith('#REDIRECT') or t.lstrip().startswith('#បញ្ជូន'): continue
        t = re.sub(r'<ref[^>]*/>|<ref.*?</ref>|<!--.*?-->|<[^>]+>', '', t, flags=re.S)
        for _ in range(4): t = re.sub(r'\{\{[^{}]*\}\}|\{\|[^{}]*\|\}', '', t)
        t = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]|]*)\]\]|\[https?:\S+ ?([^\]]*)\]', lambda x: x[1] or x[2] or '', t); out.append(m[1] + '\t' + re.sub(r"\s+", ' ', t.replace("'''", '').replace("''", '')))
    txt.write_text(tidy('\n'.join(out)))
A = [l.split('\t', 1) for l in txt.read_text().split('\n')]
about = lambda s: len(re.findall('ព្រះ|កម្ពុជា|ខ្មែរ|រឿងព្រេង', s[:3000]))  # articles on Cambodia, Buddhism and tales first: some others are machine translations
if sys.argv[1:2] == ['--find']:  # which articles are about it: those with the word in the title, then those that use it most
    for w in map(tidy, sys.argv[2:]): print(w, '| title:', [t for t, _ in A if w in t][:12], '| most used in:', [t for _, t in sorted(((x.count(w), t) for t, x in A if x.count(w) > 1), reverse=True)[:12]])
    sys.exit()
if sys.argv[1:2] == ['--read']:  # python3 khwiki.py --read "title" [letters]
    for t, x in A:
        if t == tidy(sys.argv[2]): print(x[:int((sys.argv[3:] or [5000])[0])])
    sys.exit()
for w in map(tidy, sys.argv[1:]):
    hits = sorted((a for a in A if w in a[1]), key=lambda a: -about(a[1])); print(f'{len(hits):>5}  «{w}»')
    for t, s in hits[:3]: i = s.index(w); print(f'         {t}: … {s[max(0, i - 70):i + len(w) + 70]} …')
