"""Finds photos that are black and white, cut off, or hold little text. Writes data/work/photo_check.json"""
import os; ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *['..'] * 4)); S = ROOT + '/data/work/'; os.makedirs(S, exist_ok=True); os.chdir(ROOT)
import glob,json,os,time
import numpy as np
from PIL import Image,ImageFilter
D=ROOT+'/data/femc_photos/more/'
out={}
for f in sorted(glob.glob(D+'1*.jpg')):
    im=Image.open(f); size=im.size; im.draft('RGB',(1550,200)); im=im.convert('RGB'); im=im.resize((1550,max(1,round(1550*size[1]/size[0]))))
    a=np.asarray(im).astype(float); sat=(a.max(2)-a.min(2)); g=a.mean(2); h,w=g.shape
    leaf=g>60; sat_leaf=float(sat[leaf].mean()) if leaf.any() else 0
    rows=leaf.mean(1); cols=leaf.mean(0); R=np.where(rows>.5)[0]; C=np.where(cols>.3)[0]
    why=[]
    if sat_leaf<15: why.append('black and white')
    if len(R)<20 or len(C)<200: why.append('no clear leaf'); box=None; ink=0; cov=0; runs=0
    else:
        box=[int(C[0]),int(R[0]),int(C[-1]),int(R[-1])]
        if box[0]<4 or box[2]>w-5: why.append('cut at the side')
        if leaf[:2].mean()>.10 or leaf[-2:].mean()>.10: why.append('cut at top or bottom')
        if (box[2]-box[0])<.8*w: why.append('short leaf')
        runs=int(((rows[1:]>.5)&(rows[:-1]<=.5)).sum())
        if runs>1: why.append('more than one leaf')
        G=Image.fromarray(g.astype('uint8')); bl=np.asarray(G.filter(ImageFilter.GaussianBlur(8))).astype(float)
        m=(bl-g)>14; x0,y0,x1,y1=box; p=max(4,(y1-y0)//14); q=30
        m=m[y0+p:y1-p,x0+q:x1-q]; ink=float(m.mean()); k=m.shape[1]//40
        cov=float(np.mean([m[:,i*k:(i+1)*k].mean()>.03 for i in range(40)]))
        if cov<.6: why.append('little text')
        if (y1-y0)/(x1-x0)>.2: why.append('odd shape')
    out[f]=dict(why=why,sat=round(sat_leaf),ink=round(ink,3),cov=round(cov,2),box=box,runs=runs,size=size); time.sleep(.02)
json.dump(out,open(S+'photo_check.json','w'))
import collections; print(len(out),'clean',sum(not v['why'] for v in out.values()),collections.Counter(x for v in out.values() for x in v['why']))
