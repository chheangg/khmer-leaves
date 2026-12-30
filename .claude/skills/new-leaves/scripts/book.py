"""Every page of one manuscript that is already on the site: fetch the photos slowly, for reading with our own reader.
python book.py <no>   photos go to data/femc_photos/books/<no>/<no>-<page>.jpg; can be stopped and started again"""
import json, os, re, subprocess, sys, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *['..'] * 4)); os.chdir(ROOT); no = sys.argv[1]
assert re.fullmatch(r'\dFEMC\d{6}', no); L = {l['no']: l for l in json.loads(open('site/leaves.js').read().split('globalThis.LEAVES=')[1].rstrip().rstrip(';'))}
if no not in L: print('not on the site any more, skipped'); sys.exit(0)
assert 'AccessOpen' in open(f'data/bdmeta/W{no}.ttl').read(), 'only manuscripts on the site, open at BDRC'
O = f'data/femc_photos/books/{no}/'; os.makedirs(O, exist_ok=True); busy = got = 0
for p in range(1, L[no]['of'] + 1):
    f = f'{O}{no}-{p:04d}.jpg'
    if os.path.exists(f): continue
    while 1:
        time.sleep(.9); c = subprocess.run(['curl', '-sL', '--max-time', '60', '-A', 'Mozilla/5.0', f'https://iiif.bdrc.io/bdr:I{no}::I{no}_{p:04d}.jpg/full/max/0/default.jpg', '-o', O + '.part', '-w', '%{http_code}'], capture_output=True, text=True).stdout.strip()
        if c not in ('429', '503'): break
        busy += 1
        if busy >= 3: sys.exit('server busy three times, stopped')
        time.sleep(60)
    b = open(O + '.part', 'rb').read() if os.path.exists(O + '.part') else b''
    if c == '200' and b[:3] == b'\xff\xd8\xff' and b'\xff\xd9' in b[-64:]: os.rename(O + '.part', f); got += 1
    else: print('no photo', p, c)
print('photos', got)
