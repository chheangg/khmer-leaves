"""python reader/inspect_errors.py exam.pkl reader.pt out.html   the most common differences from the book, with pictures, for a person to judge"""
import base64, html, io, pickle, re, sys
from collections import Counter, defaultdict
from difflib import SequenceMatcher
import torch
from PIL import Image, ImageDraw, ImageOps
from anchor import KH, std
from leaf import read_line
from lines import LineReader

foot = lambda c: re.findall('្[ក-ឳ]', c[1:]); rest = lambda c: re.sub('្[ក-ឳ]', '', c[1:])
show = lambda s: s if re.match('[ក-ឳ]', s) else '◌' + s


def what(a, b):
    if a[0] != b[0]: return f'{a[0]} / {b[0]}'
    if foot(a) != foot(b): return f"{show(''.join(foot(a))) if foot(a) else 'no foot'} / {show(''.join(foot(b))) if foot(b) else 'no foot'}"
    return f"{show(rest(a)) if rest(a) else 'no sign'} / {show(rest(b)) if rest(b) else 'no sign'}"


if __name__ == '__main__':
    X = pickle.load(open(sys.argv[1], 'rb')); z = torch.load(sys.argv[2], map_location='cpu', weights_only=True); net = LineReader(z['vocab'], fine='fine.0.weight' in z['net']); net.load_state_dict(z['net']); net.to('mps' if torch.backends.mps.is_available() else 'cpu').eval(); G = defaultdict(list)
    for f, k, g, B in X:
        r = [c for c in read_line(net, g) if KH.match(c[0])]; q = [std(c[0]) for c in r]; B = [std(c) for c in B]; O = SequenceMatcher(None, q, B, autojunk=False).get_opcodes()
        for n in range(1, len(O) - 1):
            t, i, j, u, v = O[n]
            if t != 'replace' or j - i != v - u or j - i > 2 or O[n - 1][2] - O[n - 1][1] < 2 or O[n + 1][2] - O[n + 1][1] < 2: continue
            for m in range(j - i): G[what(q[i + m], B[u + m])].append((f, k, g, r[i + m][1] * 4 + 2, r[i + m][2], ''.join(q[max(0, i + m - 3):i + m]), q[i + m], B[u + m], ''.join(q[i + m + 1:i + m + 4])))
    top = sorted(G.items(), key=lambda x: -len(x[1]))[:16]; print(sum(map(len, G.values())), 'differences,', len(G), 'kinds;', [(a, len(b)) for a, b in top]); H = []
    for a, E in top:
        H.append(f'<h2>{html.escape(a)} <small>{len(E)} times</small></h2><div class=g>'); seen = Counter(); n = 0
        for f, k, g, x, s, l, p, b, e in E:
            if seen[f] >= 2 or n >= 6: continue
            seen[f] += 1; n += 1; x0 = max(0, x - 120); im = ImageOps.autocontrast(Image.fromarray(g).crop((x0, 8, x + 120, 124)), cutoff=1).convert('RGB').resize(((x + 120 - x0) * 3, 348), Image.LANCZOS); d = ImageDraw.Draw(im); c = (x - x0) * 3; d.rectangle((c - 66, 3, c + 66, 344), outline=(220, 0, 0), width=3); o = io.BytesIO(); im.save(o, 'JPEG', quality=80); i = f'{f[5:11]}-{k}-{x}'
            H.append(f"<div class=c data-id='{i} {p} {b}'><img src='data:image/jpeg;base64,{base64.b64encode(o.getvalue()).decode()}'><p>Reader: {l}<b>{p}</b>{e} <small>{s:.0%} sure</small></p><p>Book: {l}<i>{b}</i>{e}</p><button>Reader {p}</button><button>Book {b}</button><button>Something else</button></div>")
        H.append('</div>')
    open(sys.argv[3], 'w').write('''<!DOCTYPE html><html lang=en><meta charset=utf-8><title>Common differences</title><style>body{font:18px/1.6 sans-serif;margin:20px;max-width:1400px}.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(400px,1fr));gap:20px}.c{border:1px solid #ccc;padding:10px}img{width:100%}p{margin:4px 0;font:26px/2 "Khmer MN",serif}b{color:#d00}i{color:#06c;font-style:normal}small{font:14px sans-serif;color:#666}button{font:18px "Khmer MN",sans-serif;padding:6px 12px;margin-right:6px}.on{background:#06c;color:#fff}h2{margin-top:40px}</style><p style="font:18px sans-serif">Look at the red box. What did the scribe write? It saves by itself. <button id=copy>Copy my answers</button></p>''' + ''.join(H) + '''<script>const A=JSON.parse(localStorage.look||'{}');for(const c of document.querySelectorAll('.c')){const B=[...c.querySelectorAll('button')],k=c.dataset.id,s=()=>B.forEach((b,i)=>b.classList.toggle('on',A[k]===i));B.forEach((b,i)=>b.onclick=()=>{A[k]=i;localStorage.look=JSON.stringify(A);s()});s()}copy.onclick=()=>{navigator.clipboard.writeText(Object.entries(A).map(([k,v])=>k+' '+['reader','book','other'][v]).join('\\n'));copy.textContent='Copied'}</script></html>''')
