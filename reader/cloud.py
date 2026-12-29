"""modal run reader/cloud.py::main --runs "a:steps=2500;b:steps=10000,batch=32"   trains on Modal, every run on its own GPU; the readers come back to models/cloud/
Once before: modal volume create khmer-leaves; modal volume put khmer-leaves models/average.pt /   (and stretches.pkl); modal run reader/cloud.py::ready"""
import os, subprocess, sys
import modal
here = os.path.dirname(os.path.abspath(__file__)); app = modal.App('khmer-leaves'); vol = modal.Volume.from_name('khmer-leaves')
image = modal.Image.debian_slim('3.13').pip_install('torch==2.16.0', 'numpy==2.5.5', 'scipy==1.18.1', 'pillow==13.0.0', 'rapidfuzz==4.0.1').add_local_dir(here, '/reader', ignore=['__pycache__'])


@app.function(image=image, gpu='A10G', cpu=40, memory=49152, volumes={'/data': vol}, timeout=7200)
def train(name, args):
    os.makedirs('/data/runs', exist_ok=True); o = f'/data/runs/{name}.pt'  # kept in the cloud as it goes: modal volume get khmer-leaves runs/name.pt
    env = {**os.environ, 'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1'}; p = subprocess.Popen([sys.executable, '-u', '/reader/train_cloud.py', '/data', o, 'workers=72', *args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd='/tmp', env=env); log = ''
    for l in p.stdout: print(f'[{name}]', l, end='', flush=True); log += l; 'all checking lines' in l and vol.commit()
    if p.wait(): raise RuntimeError(log[-2000:])
    return name, log, open(o, 'rb').read()


def cut(f, z=1):
    from lines import page_lines
    from data import page
    from read import RULES
    import numpy as np
    p = page(f, '/tmp/s', z > 1)
    if z > 1: from data import resize; p['big'] = resize(p['raw'], p['k'] * z)
    return [(np.asarray(g).clip(0, 255).astype(np.uint8), x, e) for g, x, e in page_lines(p, RULES, z)]


def cut2(f): return cut(f, 2)


@app.function(image=image, cpu=16, memory=32768, volumes={'/data': vol}, timeout=1800)
def prepare(two=False):
    """SleukRith Set straight from its authors' links, cut into lines as on the laptop: lines.cache and more.pkl, or twice as sharp: lines2.cache"""
    import glob, pickle, urllib.request, zipfile
    from concurrent.futures import ProcessPoolExecutor
    sys.path.insert(0, '/reader'); from data import part
    for d, i in (('anno', '1Xi5ucRUb1e9TUU-nv2rCUYv2ANVsXYDk'), ('img', '19JIxAjjXWuJ7mEyUl5-xRr2B8uOb-GKk')):
        os.makedirs(f'/tmp/s/{d}', exist_ok=True); urllib.request.urlretrieve(f'https://drive.usercontent.google.com/download?id={i}&export=download&confirm=t', f'/tmp/{d}.zip')
        with zipfile.ZipFile(f'/tmp/{d}.zip') as z:
            for n in z.namelist():
                b = os.path.basename(n)
                if b.endswith(('.xml', '.jpg')) and not b.startswith('.'): open(f'/tmp/s/{d}/{b}', 'wb').write(z.read(n))
        print(d, len(os.listdir(f'/tmp/s/{d}')), flush=True)
    F = sorted(glob.glob('/tmp/s/anno/*.xml'))
    if two:
        from more_scribes import bundle, split
        S = split({bundle(f) for f in F if part(f) == 'test'}); G = [[f for f in F if part(f) == 'train'], [f for f in F if part(f) == 'val'], [f for f in F if part(f) == 'test' and S[bundle(f)] == 'learn']]
        with ProcessPoolExecutor(16) as P: O = [[l for x in P.map(cut2, g, chunksize=4) for l in x] for g in G]
        pickle.dump(tuple(O), open('/data/lines2.cache', 'wb')); vol.commit(); return [(len(x), sum(len(l[1]) for l in x)) for x in O]
    with ProcessPoolExecutor(16) as P: L, V = ([l for x in P.map(cut, [f for f in F if part(f) == w], chunksize=4) for l in x] for w in ('train', 'val'))
    pickle.dump((L, V), open('/data/lines.cache', 'wb')); print(len(L), 'lines to learn', len(V), 'checking lines', flush=True)
    subprocess.run([sys.executable, '/reader/more_scribes.py', '/tmp/s', '/data/more'], check=True); vol.commit(); return finger('/data')


def finger(D):
    """the same on both machines?"""
    import hashlib, pickle
    L, V = pickle.load(open(D + '/lines.cache', 'rb')); M = pickle.load(open(D + '/more.pkl', 'rb')); h = lambda x: hashlib.md5(repr(x).encode()).hexdigest()[:10]
    return [(len(X), h([list(l[i + 1]) for l in X]), h([l[i].shape for l in X]), round(sum(float(l[i].mean()) for l in X) / len(X), 4)) for X, i in ((L, 0), (V, 0), (M, 3))]


@app.local_entrypoint()
def ready(): print('cloud ', prepare.remote()); print('laptop', finger(os.path.join(os.path.dirname(here), 'models')))


@app.local_entrypoint()
def sharp(): print('sharp', prepare.remote(True))


@app.local_entrypoint()
def main(runs: str):
    out = os.path.join(os.path.dirname(here), 'models', 'cloud'); os.makedirs(out, exist_ok=True)
    for r in train.starmap([(n, a.split(',')) for n, a in (x.split(':') for x in runs.split(';'))], order_outputs=False, return_exceptions=True):
        if isinstance(r, Exception): print('failed', str(r)[-1500:]); continue
        n, log, b = r; open(f'{out}/{n}.pt', 'wb').write(b); open(f'{out}/{n}.log', 'w').write(log); print('saved', n)
