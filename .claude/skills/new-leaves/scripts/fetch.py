"""One photo from each chosen manuscript, only if BDRC marks it open and released. Slow on purpose; can be stopped and started again.
python fetch.py [how many] [only this group, such as craft]   photos go to data/femc_photos/more, notes to data/work/fetch_log.jsonl"""
import os; ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *['..'] * 4)); S = ROOT + '/data/work/'; os.makedirs(S, exist_ok=True); os.chdir(ROOT)
import json,os,re,subprocess,sys,time,collections,shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pick import n,s,CAP,have,P
O=P+'more/'; B=ROOT+'/data/bdmeta/'; os.makedirs(O,exist_ok=True); os.makedirs(B,exist_ok=True)
MAX=int(sys.argv[1]) if len(sys.argv)>1 else 400
LOG=S+'fetch_log.jsonl'
done={}
if os.path.exists(LOG):
    for l in open(LOG): x=json.loads(l); done[x['id']]=x
last=0; busy=0
class Stop(Exception): pass
def get(url,out):
    global last,busy
    while 1:
        time.sleep(max(0,0.9-(time.time()-last)))
        r=subprocess.run(['curl','-sL','--max-time','60','-A','Mozilla/5.0',url,'-o',out,'-w','%{http_code}'],capture_output=True,text=True); last=time.time()
        c=r.stdout.strip()
        if c in('429','503'):
            busy+=1; print('busy',c,busy,flush=True)
            if busy>=3: raise Stop('server busy three times')
            time.sleep(60); continue
        return c
def meta(name):
    f=B+name+'.ttl'
    if not(os.path.exists(f) and os.path.getsize(f)>200):
        c=get('https://purl.bdrc.io/graph/'+name+'.ttl',f+'.part')
        if c!='200':
            if os.path.exists(f+'.part'): os.remove(f+'.part')
            return None
        os.rename(f+'.part',f)
    return open(f,encoding='utf8').read()
def one(i):
    w=meta('W'+i)
    if w is None: return 'no record',{}
    if 'AccessOpen' not in w: return 'not open access',{}
    if 'StatusWithdrawn' in w: return 'withdrawn',{}
    m=meta('MW'+i)
    if m is None: return 'no title record',{}
    if 'StatusWithdrawn' in m:  # BDRC merged this catalogue card into a newer one; the scans (W) are still open and released
        new=re.search(r'adm:replaceWith\s+bdr:(MW\w+)',m); m=meta(new[1]) if new else None
        if not m or 'StatusWithdrawn' in m or 'StatusReleased' not in m: return 'withdrawn',{}
    T=re.findall(r'"([^"]*)"@km(?![-\w])',m); mat=re.findall(r'bdo:material\s+bdr:(\w+)',m)
    if mat and 'PalmLeaf' not in mat[0]: return 'not palm leaf ('+mat[0]+')',{}
    pg=re.findall(r'volumePagesTotal\s+(\d+)',w); why='no photo'
    for p in('0012','0009'):
        c=get(f'https://iiif.bdrc.io/bdr:I{i}::I{i}_{p}.jpg/full/max/0/default.jpg',O+'.part')
        b=open(O+'.part','rb').read() if os.path.exists(O+'.part') else b''
        if os.path.exists(O+'.part'):
            if c=='200' and b[:3]==b'\xff\xd8\xff' and b'\xff\xd9' in b[-64:]:
                f=f'{O}{i}-{p}.jpg'; os.rename(O+'.part',f); return 'ok',{'file':f,'bytes':len(b),'pages':pg,'titles':T,'material':mat}
            os.remove(O+'.part')
        if c in('401','403') or b'nsufficient' in b[:2000]: return 'no rights',{}
        why='no photo ('+c+')'
    return why,{}
G=[(a,b,list(map(tuple,v)),CAP.get(a,3)) for a,b,v in json.load(open(S+'groups.json'))['groups'] if len(sys.argv)<3 or a==sys.argv[2]]
got=collections.Counter(x['work'] for x in done.values() if x['r']=='ok'); tit=collections.Counter(s(n(x['title'])) for x in done.values() if x['r']=='ok')
N=sum(got.values()); size=sum(x.get('bytes',0) for x in done.values()); why='ran out of candidates'
row=0
try:
    active=True
    while active:
        active=False; row+=1
        for a,b,v,cap in G:
            if got[a]>=min(row,cap): 
                if got[a]<cap and v: active=True
                continue
            while v:
                i,t=v.pop(0)
                if i in done or i in have or tit[s(n(t))]>=3: continue
                if N>=MAX: raise Stop(f'{MAX} photos')
                if size>1.2e9: raise Stop('1.2 GB')
                if shutil.disk_usage(O).free<2.8e9: raise Stop("disk under 2.8 GB")
                r,x=one(i); x=dict(id=i,work=a,kind=b,title=t,r=r,**x); done[i]=x
                open(LOG,'a').write(json.dumps(x,ensure_ascii=False)+'\n')
                if r=='ok': N+=1; size+=x['bytes']; got[a]+=1; tit[s(n(t))]+=1; active=True; break
except Stop as e: why=str(e)
print('STOPPED',why,'photos',N,'MB',size//10**6,flush=True)
