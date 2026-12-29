"""python reader/mistakes_page.py ask.pkl answers.txt out.html   where the reader went wrong on pieces a person checked; nothing leaves the computer"""
import base64, html, io, sys
from PIL import Image, ImageOps
from answers import load

R = load(*sys.argv[1:3]); S = []; bad = tot = caught = red = 0
for i, o, _, E in R:
    f = io.BytesIO(); ImageOps.autocontrast(Image.fromarray(o['img']), cutoff=1).save(f, 'JPEG', quality=88); T = []; M = []
    for j, (c, x, s, alt, was) in enumerate(o['read']):
        u = s < .85 or was is not None; w = j in E; tot += 1; bad += w; red += u; caught += u and w; e = html.escape
        T.append(f'<span class="{"w" if w else "u" if u else ""}" data-x="{x:.4f}">{e(c)}' + (f'<b>{e(E[j][1] or "nothing")}</b>' if w else '') + '</span>')
        if w: M.append(f'<i style="left:{x:.2%}"></i>')
    S.append(f'<section class="{"" if E else "ok"}"><h2>Picture {i} <small>{len(E) or "no"} mistake{"s" * (len(E) != 1)} in {len(o["read"])}</small></h2><div class=pic><img alt="Picture {i}" src="data:image/jpeg;base64,{base64.b64encode(f.getvalue()).decode()}">{"".join(M)}<u></u></div><div class=t>{"".join(T)}</div></section>')
open(sys.argv[3], 'w', encoding='utf8').write('''<!DOCTYPE html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Where the reader went wrong</title><style>
body{font:16px/1.5 system-ui,sans-serif;margin:24px auto;max-width:1100px;padding:0 16px;color:#222;background:#fff}h1{font-size:24px;margin:0}h2{font-size:16px;margin:0 0 8px}small{font-weight:400;color:#666;font-size:14px}section{padding:22px 0;border-bottom:1px solid #ddd}
.pic{position:relative}img{width:100%;display:block}.pic i,.pic u{position:absolute;top:0;bottom:0;width:3px;margin-left:-1px}.pic i{background:#d00a}.pic u{background:#06c;display:none}
.t{font:30px/1.5 "Khmer MN","Khmer OS",serif;margin:10px 0;display:flex;flex-wrap:wrap;gap:4px;align-items:flex-start}.t span{padding:0 3px;border-radius:4px;border:1px solid transparent}.t .u{color:#d00}.t .w{background:#d00;color:#fff;text-align:center}.t .w b{display:block;font-weight:400;background:#e3f4e3;color:#064;margin:2px -3px 0;padding:0 6px;border-radius:0 0 4px 4px}.t .k{border-color:#06c}
.key span{margin-right:18px}.only .ok{display:none}</style>
<h1>Where the reader went wrong</h1><p>'''+f'{bad} of {tot} clusters wrong ({bad / tot:.1%}) in the {len(R)} BDRC pictures you checked. The reader had marked {red} as unsure, and {caught} of the {bad} mistakes were among them.'+'''</p>
<p class=key><span><span style="background:#d00;color:#fff;padding:2px 6px;border-radius:4px">white on red</span> wrong, your answer in green below it</span><span style="color:#d00">red text: unsure, but right</span><span>black: sure, and right</span></p>
<p><label><input type=checkbox id=f> Only show pictures with mistakes</label>. Point at a letter to see where it is on the photo.</p>'''+''.join(S)+'''
<script>document.getElementById('f').onchange=e=>document.body.classList.toggle('only',e.target.checked);document.querySelectorAll('.t span').forEach(s=>{const u=s.closest('section').querySelector('u');s.onmouseenter=()=>{u.style.display='block';u.style.left=s.dataset.x*100+'%';s.classList.add('k')};s.onmouseleave=()=>{u.style.display='none';s.classList.remove('k')}})</script>''')
print(len(R), 'pictures', bad, 'wrong of', tot, '| red', red, 'red and wrong', caught)
