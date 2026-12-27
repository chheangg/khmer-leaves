"""Load SleukRith pages (Valy et al. 2017), bring them to one letter size, split by manuscript."""
import glob, hashlib, os, re
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter

Image.MAX_IMAGE_PIXELS = 60_000_000
SIZE = 28  # every page is scaled so that a normal letter is this many pixels high


def shape(label):
    """Parts that look the same get the same class: the left part of ោ ើ ៅ ៀ ឿ is written like េ."""
    if label is None:
        return None
    label = re.sub('[ោើៅៀឿ]១$', 'េ', label)
    return label.replace('ោ២', 'ា')


def is_base(c):
    return 'ក' <= c[0] <= 'ឳ' and not (len(c) == 2 and c[1] == '២') or c[0] in '។៕៖ៗ៘៙៚' or '០' <= c[0] <= '៩'


def flatten(g, z=1):
    """Remove uneven light and stains: compare each pixel with its surroundings."""
    g = g.astype(np.float32)
    w = 61 * z; m = uniform_filter(g, w)
    s = np.sqrt(np.maximum(uniform_filter(g * g, w) - m * m, 0)) + 8
    return np.clip((g - m) / s, -4, 4)


def resize(g, k):
    im = Image.fromarray(g)
    return np.asarray(im.resize((max(8, round(im.width * k)), max(8, round(im.height * k))), Image.BILINEAR))


def manuscript(path):
    return '_'.join(os.path.basename(path).split('_')[1:4])


def part(path):
    h = int(hashlib.md5(manuscript(path).encode()).hexdigest(), 16) % 100
    return 'test' if h < 18 else 'val' if h < 28 else 'train'


def page(xml, root, keep=True):
    raw = open(xml, 'rb').read()
    assert b'<!ENTITY' not in raw
    r = ET.fromstring(raw)
    boxes, labels, lines, ids = [], [], [], []
    for c in r.iter('Char'):
        p = np.array([(float(q.get('x')), float(q.get('y'))) for q in c.findall('Poly')])
        if len(p) < 3:
            continue
        boxes.append([*p.min(0), *p.max(0)])
        labels.append(shape(c.get('label')))
        lines.append(int(c.get('lineid') or -1))
        ids.append(c.get('id'))
    at = {k: i for i, k in enumerate(ids)}
    words = [(w.get('label'), [at[k.get('id')] for k in w if k.get('id') in at]) for w in r.iter('Word') if w.get('label')]
    boxes = np.array(boxes, np.float32)
    big = [b[3] - b[1] for b, l in zip(boxes, labels) if l and 'ក' <= l[0] <= 'អ' and len(l) == 1]
    k = SIZE / float(np.median(big))
    img = np.asarray(Image.open(os.path.join(root, 'img', os.path.basename(xml).replace('_anno.xml', '.jpg'))).convert('L'))
    return dict(name=os.path.basename(xml)[:-9], img=resize(img, k), boxes=boxes * k, labels=labels, lines=lines, words=words, k=k, raw=img if keep else None)


def load(root, which, keep=True):
    return [page(f, root, keep) for f in sorted(glob.glob(os.path.join(root, 'anno', '*.xml'))) if part(f) in which]
