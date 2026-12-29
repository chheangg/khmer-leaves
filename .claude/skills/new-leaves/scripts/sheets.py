"""Proofreading pages for leaves on the site that corrections.json does not have yet: photo strip, reading under each letter.
.venv/bin/python sheets.py, then node shoot.mjs"""
import os; ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *['..'] * 4)); S = ROOT + '/data/work/'; os.makedirs(S, exist_ok=True); os.chdir(ROOT)
# html proofreading pages: photo strip, reader's text under each letter; red = unsure with second guess (blue) and its number
import json,os,sys,html
from PIL import Image
S+='proof/'; os.makedirs(S,exist_ok=True); out=[]
def leaf(name,photo,lines):
    im=Image.open(photo).convert('RGB'); rows=[]
    for j,l in enumerate(lines):
        n=max(1,round(len(l)/21)); step=-(-len(l)//n); rows+=[(j,a,l[a:a+step]) for a in range(0,len(l),step)]
    for pg in range(0,len(rows),7):
        h=''
        for k,(j,a,s) in enumerate(rows[pg:pg+7]):
            x0=min(c['box'][0] for c in s)-15; x1=max(c['box'][2] for c in s)+15; q=1480/(x1-x0); q=min(q,130/(max(c['box'][3]-c['box'][1] for c in s))*1.0); ys=sorted(c['box'][1] for c in s); y0=ys[0]; y1=max(c['box'][3] for c in s); H=min(150,int((y1-y0)*q)); fn=f'{name}_{j}_{a}.jpg'
            im.crop((x0,y0,x1,y1)).resize((int((x1-x0)*q),max(20,int((y1-y0)*q)))).save(S+'img/'+fn,quality=88)
            h+=f'<div class=r><i>line {j+1}</i><img src="img/{fn}"><div class=t style="top:{int((y1-y0)*q)+2}px">'+''.join(f'<span class="{"u" if c["sure"]<.85 else ""}" style="left:{(c["box"][0]-x0)*q:.0f}px"><b>{c["t"]}</b>'+(f'<em>{c.get("or") or "–"}</em>' if c['sure']<.85 else '')+f'<s>{a+i}</s></span>' for i,c in enumerate(s))+f'</div><div style="height:{int((y1-y0)*q)+100}px"></div></div>'
        n=f'{name}_p{pg//7+1}'; open(S+n+'.html','w').write('<meta charset=utf-8><style>body{margin:10px;font:15px sans-serif;width:1520px}.r{position:relative;border-bottom:1px solid #999}.r>i{position:absolute;right:0;top:0;background:#fff}.r>img{position:absolute;left:0;top:0}.t{position:absolute;left:0}.t span{position:absolute;white-space:nowrap}b{font:500 26px "Khmer MN"}.u b{color:#c00}em{display:block;font:22px "Khmer MN";color:#05b}s{display:block;text-decoration:none;color:#777;font-size:12px}</style>'+h); out.append(n)
os.makedirs(S+'img',exist_ok=True)
L=[l['no'] for l in json.loads(open('site/leaves.js').read().split('globalThis.LEAVES=')[1].rstrip().rstrip(';'))]
C=json.load(open('library/corrections.json')); L=[n for n in L if n not in C]; R={r['photo'].split('-')[0]:r for r in map(json.loads,open('data/femc_photos/site_read.jsonl'))}
for no in L: r=R[no]; leaf(no,next(p for p in(f"data/femc_photos/{d}/{r['photo']}" for d in('new','many','more')) if os.path.exists(p)),r['lines'])
json.dump(out,open(S+'pages.json','w')); json.dump(L,open(S+'todo.json','w')); print(len(L),'leaves',len(out),'pages')
