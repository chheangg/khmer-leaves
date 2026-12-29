"""python reader/blind.py eyes.pt reader.pt folder_of_untouched_leaves out.pkl out.html name [lines]
A page for typing whole lines without seeing what the reader read. One line per leaf, leaf and line drawn by lot; the reader's own text goes only into out.pkl."""
import base64, glob, io, json, os, pickle, sys
import numpy as np
import torch
from PIL import Image, ImageOps
from leaf import cut_lines, open_both, read_line
from second import open_second
from words import open_words

eyes, reader, folder, out, page, name = sys.argv[1:7]; many = int(sys.argv[7]) if len(sys.argv) > 7 else 10; both = open_both(eyes, reader); W, S = open_words(), open_second(); rng = np.random.default_rng(2026); O, D = [], []
for f in rng.permutation(sorted(glob.glob(folder + '/*.jpg'))):
    if len(O) == many: break
    L = [x[0] for x in cut_lines(both[0], np.asarray(Image.open(f).convert('L')), 2)]
    L = [g for g in L if g.shape[1] > .7 * max(x.shape[1] for x in L)]  # whole lines, not scraps; nothing else is chosen
    if not L: print('no line on', f); continue
    g = L[rng.integers(len(L))]; q = read_line(both[1], g, W, S); X = [x[1] * 4 + 2 for x in q]; w = g.shape[1] / 2; n = max(1, round(w / 560)); cuts = [0]
    for i in range(1, n):  # cut between two letters, near an even share
        m = [(a + b) / 2 for a, b in zip(X, X[1:])]; cuts.append(min(m, key=lambda x: abs(x - w * i / n)))
    cuts.append(w); O.append(dict(leaf=os.path.basename(f), read=[(c, x, s, alt, was) for (c, _, s, alt, was), x in zip(q, X)], cuts=cuts, strip=g.astype(np.uint8))); P = []
    im = ImageOps.autocontrast(Image.fromarray(g.astype(np.uint8)[24:232]), cutoff=1)
    for a, b in zip(cuts, cuts[1:]):
        l, r = max(0, a - 24), min(w, b + 24); z = io.BytesIO(); im.crop((int(l * 2), 0, int(r * 2), 208)).save(z, 'JPEG', quality=90); P.append([base64.b64encode(z.getvalue()).decode(), round((a - l) / (r - l), 4), round((r - b) / (r - l), 4)])
    D.append(P)
pickle.dump(O, open(out, 'wb')); print(len(O), 'lines', sum(map(len, D)), 'pieces', sum(len(o['read']) for o in O), 'clusters read')
open(page, 'w').write('''<!DOCTYPE html><html lang=en><meta charset=utf-8><title>Type the leaves</title><style>
body{font:16px system-ui,sans-serif;margin:24px auto;max-width:1100px;padding:0 16px;color:#222;background:#fff}header{position:sticky;top:0;background:#fff;padding:10px 0;border-bottom:1px solid #ccc;z-index:2;display:flex;gap:14px;align-items:center}
section{padding:20px 0;border-bottom:1px solid #ddd}.pic{position:relative;margin-top:14px}img{width:100%;display:block}.pic i{position:absolute;top:0;bottom:0;background:#fffc}
input{font:28px/1.8 "Khmer MN","Khmer OS",serif;width:100%;box-sizing:border-box;padding:4px 10px;border:1px solid #999;border-radius:4px}button{font:16px system-ui;padding:6px 14px;cursor:pointer}</style>
<header><b id=n></b><button id=copy>Copy my answers</button><span id=msg></span></header>
<p><b>Type the middle line only.</b> Write what the scribe wrote, even if the spelling is old. Put <b>?</b> for each letter you can't read. Skip the faded edges: they belong to the next picture.</p><main></main>
<script>const D='''+json.dumps(D)+''',K='''+json.dumps('blind-' + name)+''';let A={};try{A=JSON.parse(localStorage[K]||'{}')}catch(e){}
const $=(t,p,x)=>{const e=document.createElement(t);if(x!=null)e.textContent=x;p.append(e);return e},all=D.flat().length,n=document.getElementById('n');
const save=()=>{try{localStorage[K]=JSON.stringify(A)}catch(e){}n.textContent=Object.values(A).filter(x=>x.trim()).length+' of '+all+' pictures typed'};
addEventListener('storage',e=>{if(e.key===K)location.reload()});
D.forEach((P,i)=>{const s=$('section',document.querySelector('main'));$('b',s,'Line '+(i+1));P.forEach(([src,l,r],j)=>{const k=(i+1)+'.'+(j+1),p=$('div',s);p.className='pic';const m=$('img',p);m.src='data:image/jpeg;base64,'+src;m.alt='Line '+k;const a=$('i',p),b=$('i',p);a.style.cssText='left:0;width:'+l*100+'%';b.style.cssText='right:0;width:'+r*100+'%';const f=$('input',s);f.lang='km';f.spellcheck=false;f.autocomplete='off';f.setAttribute('aria-label','Line '+k);f.value=A[k]||'';f.oninput=()=>{A[k]=f.value;save()}})});save();
document.getElementById('copy').onclick=async()=>{const x=K+'\\n'+Object.keys(A).filter(k=>A[k].trim()).sort((a,b)=>a-b).map(k=>k+' '+A[k].trim()).join('\\n'),g=document.getElementById('msg');try{await navigator.clipboard.writeText(x);g.textContent='Copied. Paste it in the chat.'}catch(e){let q=document.getElementById('out')||$('textarea',document.body);q.id='out';q.style='width:100%;height:200px';q.value=x;q.select();g.textContent='Copy the text at the bottom.'}};
</script>''')
