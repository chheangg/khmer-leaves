"""python reader/ask_page.py ask.pkl out.html name   a page for checking pieces of leaves by hand; nothing leaves the computer"""
import base64, io, json, pickle, sys
import numpy as np
from PIL import Image, ImageOps

O = pickle.load(open(sys.argv[1], 'rb')); D = []
for o in O:
    f = io.BytesIO(); ImageOps.autocontrast(Image.fromarray(o['img']), cutoff=1).save(f, 'JPEG', quality=88)
    D.append(dict(img=base64.b64encode(f.getvalue()).decode(), read=[[c, round(x, 4), int(s < .85 or was is not None), list(dict.fromkeys(q for q in (was, alt) if q and q != c))] for c, x, s, alt, was in o['read']]))
open(sys.argv[2], 'w').write('''<!DOCTYPE html><html lang=en><meta charset=utf-8><title>Check the leaves</title><style>
body{font:16px system-ui,sans-serif;margin:24px auto;max-width:1100px;padding:0 16px;color:#222}header{position:sticky;top:0;background:#fff;padding:10px 0;border-bottom:1px solid #ccc;z-index:2;display:flex;gap:14px;align-items:center;flex-wrap:wrap}
section{padding:22px 0;border-bottom:1px solid #ddd}.done{opacity:.45}.pic{position:relative}img{width:100%;display:block}.pic i{position:absolute;top:0;bottom:0;width:3px;background:#d00;display:none}
.t{font:30px/1.9 "Khmer MN","Khmer OS",serif;margin:8px 0}.t span{cursor:pointer;padding:0 2px;border-radius:3px}.t .u{color:#d00}.t .c{color:#06c}.t .now{background:#ffe08a}.o button,.o input{font:24px "Khmer MN",serif;padding:4px 12px;margin:0 6px 6px 0}.o input{width:130px}
button{font:16px system-ui;padding:6px 14px;cursor:pointer}</style>
<header><b id=n></b><button id=copy>Copy my answers</button><span id=msg></span></header>
<p>Fix what the scribe wrote, even if the spelling is old. <span style="color:#d00">Red</span> means the reader is unsure. Click a letter to change it; the line on the photo shows where it is.</p><main></main>
<script>const D='''+json.dumps(D, ensure_ascii=False).replace('<', '\\u003c')+''',K='''+json.dumps('leaves-' + sys.argv[3])+''';
let A={};try{A=JSON.parse(localStorage[K]||'{}')}catch(e){}
addEventListener('storage',e=>{if(e.key===K)location.reload()});  // changed in another tab: show the newest answers here too
const $=(t,p,x)=>{const e=document.createElement(t);if(x!=null)e.textContent=x;p&&p.append(e);return e},main=document.querySelector('main'),n=document.getElementById('n');
const save=()=>{try{localStorage[K]=JSON.stringify(A)}catch(e){}n.textContent=Object.values(A).filter(a=>a.s).length+' of '+D.length+' done'};
D.forEach((d,i)=>{const a=A[i]=A[i]||{e:{},s:''},s=$('section',main);$('b',s,i+1);const p=$('div',s);p.className='pic';const m=$('img',p);m.src='data:image/jpeg;base64,'+d.img;m.alt='Piece '+(i+1);const bar=$('i',p),t=$('div',s);t.className='t';const o=$('div',s);o.className='o';const b=$('div',s);
const draw=()=>{t.textContent='';d.read.forEach((r,j)=>{const x=$('span',t,j in a.e?(a.e[j]||'∅'):r[0]);x.className=j in a.e?'c':r[2]?'u':'';const show=()=>{bar.style.display='block';bar.style.left=r[1]*100+'%'};x.onmouseenter=show;x.onclick=()=>{show();[...t.children].forEach(q=>q.classList.remove('now'));x.classList.add('now');pick(j,r)}});s.className=a.s?'done':''};
const set=(j,v)=>{if(v===d.read[j][0])delete a.e[j];else a.e[j]=v;o.textContent='';save();draw()};
const pick=(j,r)=>{o.textContent='';[r[0],...r[3]].forEach(v=>$('button',o,v).onclick=()=>set(j,v));const f=$('input',o);f.placeholder='type';f.value=j in a.e?a.e[j]:r[0];f.onkeydown=e=>{if(e.key==='Enter'&&!e.isComposing)set(j,f.value.trim())};$('button',o,'Save').onclick=()=>set(j,f.value.trim());$('button',o,'Nothing here').onclick=()=>set(j,'');f.focus();f.select()};
[['Done, all correct now','ok'],['Not sure','unsure'],["Can't read it",'no']].forEach(([w,v])=>{const q=$('button',b,w);q.style.marginRight='8px';const mark=()=>q.style.fontWeight=a.s===v?'bold':'';q.onclick=()=>{a.s=a.s===v?'':v;save();draw();[...b.children].forEach(z=>z.m())};q.m=mark;mark()});draw()});save();
document.getElementById('copy').onclick=async()=>{const x=K+'\\n'+D.map((d,i)=>A[i].s||Object.keys(A[i].e).length?(i+1)+' '+(A[i].s||'open')+' '+Object.entries(A[i].e).map(([j,v])=>(+j+1)+':'+d.read[j][0]+'>'+(v||'-')).join(' '):'').filter(Boolean).join('\\n');const g=document.getElementById('msg');try{await navigator.clipboard.writeText(x);g.textContent='Copied. Paste it in the chat.'}catch(e){let q=document.getElementById('out')||$('textarea',document.body);q.id='out';q.style='width:100%;height:200px';q.value=x;q.select();g.textContent='Copy the text at the bottom.'}};
</script>''')
print(len(D), 'pieces')
