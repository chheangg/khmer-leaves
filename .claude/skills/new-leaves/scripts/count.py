"""What is really on the site, counted from the files, not from notes.   python count.py [live]   live: also asks the public site"""
import json, os, re, subprocess, sys
os.chdir(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *['..'] * 4)))
load = lambda s: json.loads(s.split('globalThis.LEAVES=')[1].rstrip().rstrip(';'))
def count(L, name):
    of = lambda r: sum(r[i + 1] - r[i] + 1 for i in range(0, len(r), 2))
    inside = lambda r, p: any(r[i] <= p <= r[i + 1] for i in range(0, len(r), 2))
    text = lambda l: of(l.get('r', [])) + (not inside(l.get('r', []), l.get('p', 0)))
    eng = lambda l: of(l.get('t', [])) + ('e' in l and not inside(l.get('t', []), l.get('p', 0)))
    whole = [l for l in L if 'r' in l]; pages = sum(l.get('of', 1) for l in L)
    print(f"{name}: {len(L)} manuscripts, {pages} photographed pages\n  pages with Khmer text  {sum(map(text, L))}\n  pages with English     {sum(map(eng, L))}\n  AI compared with photo {sum('c' in l for l in L)} (the first leaf of each)\n  no first-leaf English  {sum('e' not in l for l in L)}\n  read to the end        {len(whole)} manuscripts, {sum(l['of'] for l in whole)} pages\n  only one page read     {len(L) - len(whole)} manuscripts, {sum(l.get('of', 1) for l in L if 'r' not in l)} pages")
    print('  front page:'); [print(f"    {l['no']} {l['en'][:34]:34} pages {l['of']:4}  Khmer {text(l):4}  English {eng(l):4}") for l in L[:11]]
L = load(open('site/leaves.js').read()); count(L, 'on this computer')
lost = [l['no'] for l in L if not os.path.exists(f"site/text/{l['no']}.json") or ('e' in l and not os.path.exists(f"site/text/en/{l['no']}.json")) or not os.path.exists(f"site/leaves/{l['no']}.webp")]
print('  promised files missing:', lost or 'none')
if 'live' in sys.argv: count(load(subprocess.run(['curl', '-s', 'https://chheangg.github.io/khmer-leaves/leaves.js?x=' + str(os.getpid())], capture_output=True, text=True).stdout), 'live')
