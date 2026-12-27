"""Puts loose letters into lines and into Khmer writing order. Learned from the train pages: how far
each mark sits from the middle of its line, and from the letter it belongs to."""
import json, os, re
from collections import defaultdict
import numpy as np
from data import is_base

LEFT = {'េ', 'ែ', 'ែ១', 'ៃ', 'ៃ១', '្រ'}  # written before the letter they belong to


def middle(b):
    return (b[0] + b[2]) / 2, (b[1] + b[3]) / 2


def learn(pages, path):
    up, side = defaultdict(list), defaultdict(list)
    for p in pages:
        c = [middle(b) for b in p['boxes']]
        rows = defaultdict(list)
        for i, l in enumerate(p['lines']):
            if l >= 0 and p['labels'][i]: rows[l].append(i)
        for r in rows.values():
            base = [i for i in r if is_base(p['labels'][i])]
            if len(base) < 5: continue
            f = np.poly1d(np.polyfit([c[i][0] for i in base], [c[i][1] for i in base], 1))
            for i in r: up[p['labels'][i]].append(c[i][1] - f(c[i][0]))
        for _, w in p['words']:
            last = None
            for i in w:
                l = p['labels'][i]
                if not l: continue
                if is_base(l): last = i
                elif last is not None: side[l].append(c[i][0] - c[last][0])
    t = {l: [float(np.median(up[l])) if len(up[l]) > 2 else 0., float(np.median(side[l])) if len(side[l]) > 2 else 0.] for l in set(up) | set(side)}
    json.dump(t, open(path, 'w'), ensure_ascii=False, indent=0, sort_keys=True)
    return t


def rows(letters, t):
    """letters: [(label, box)]. Follows each line from left to right, so tilted leaves are fine."""
    c = [middle(b) for _, b in letters]
    base = sorted((i for i, (l, _) in enumerate(letters) if is_base(l)), key=lambda i: c[i][0])
    lines = []
    for i in base:
        x, y = c[i][0], c[i][1] - t.get(letters[i][0], [0, 0])[0]
        best = min(((abs(y - np.mean([q[1] for q in r[-6:]])) + .02 * (x - r[-1][0]), k) for k, r in enumerate(lines)), default=(99, 0))
        if best[0] < 20: lines[best[1]].append((x, y, i))
        else: lines.append([(x, y, i)])
    joined = []  # pieces of one line, broken by a hole
    for r in sorted(lines, key=lambda r: r[0][0]):
        for q in joined:
            if q[-1][0] < r[0][0] and abs(np.mean([a[1] for a in q[-6:]]) - np.mean([a[1] for a in r[:6]])) < 16: q += r; break
        else: joined.append(r)
    lines = [r for r in joined if len(r) >= 3]
    if not lines: return []
    out = [[a[2] for a in r] for r in lines]
    for i, (l, _) in enumerate(letters):
        if is_base(l): continue
        x, y = c[i][0], c[i][1] - t.get(l, [0, 0])[0]
        d = [abs(y - np.mean([a[1] for a in sorted(r, key=lambda a: abs(a[0] - x))[:4]])) + max(0, min(abs(a[0] - x) for a in r) - 60) for r in lines]
        if min(d) < 24: out[int(np.argmin(d))].append(i)
    return [r for _, r in sorted(zip([np.mean([a[1] for a in r]) for r in lines], out), key=lambda z: z[0])]


def syllable(base, marks):
    """One letter with its marks, in Unicode order."""
    head = re.sub('[១២]$', '', base) if 'ក' <= base[0] <= 'ឳ' else base
    parts = set(marks); tail = head[1:]; head = head[0]
    feet = [re.sub('[១២]$', '', m) for m in marks if m[0] == '្' and m != '្រ']
    feet = list(dict.fromkeys(feet)) + (['្រ'] if '្រ' in parts else [])
    if head == 'ញ': feet = [f for f in feet if f != '្ញ']  # the foot is part of the letter
    v = {re.sub('[១២]$', '', m) for m in marks if 'ា' <= m[0] <= 'ៅ'} | {q for q in tail if 'ា' <= q <= 'ៅ'}
    vowel = ''
    for whole in 'ៅៀឿើៃែ':
        if whole in v: vowel = whole; break
    if not vowel:
        if 'ោ' in v or {'េ', 'ា'} <= v: vowel = 'ោ'
        elif 'េ' in v: vowel = 'ើ' if v & {'ី', 'ិ'} else 'េ'
        else: vowel = ''.join(q for q in 'ួឹឺិីុូា' if q in v)[:2]
    top = [q for q in '៉៊' if q in parts]; sign = [q for q in '់៍៌័៏ំះៈ' if q in parts]
    return head + ''.join(top) + ''.join(feet) + vowel + ''.join(sign)


def write(letters, row, t):
    """[(text, box, its letters)] for one line, left to right."""
    base = sorted((i for i in row if is_base(letters[i][0])), key=lambda i: middle(letters[i][1])[0])
    if not base: return []
    own = {i: [] for i in base}; bx = {i: middle(letters[i][1])[0] for i in base}
    for i in row:
        l, b = letters[i]
        if is_base(l): continue
        x = middle(b)[0] - t.get(l, [0, 0])[1]
        real = [k for k in base if 'ក' <= letters[k][0][0] <= 'ឳ'] or base
        own[min(real, key=lambda k: abs(bx[k] - x))].append(i)
    out = []
    for k in base:
        bs = np.array([letters[i][1] for i in [k] + own[k]])
        l = letters[k][0]
        out.append((syllable(l, [letters[i][0] for i in own[k]]), [*map(float, bs[:, :2].min(0)), *map(float, bs[:, 2:].max(0))], [k] + own[k]))
    return out


def tidy(s):
    """The same writing order for the hand-made labels, so that only real differences count."""
    s = re.sub('[^ក-៿]', '', s)
    out = []
    for m in re.finditer('([ក-ឳ])((?:្[ក-ឳ]|[ា-៑])*)|(.)', s):
        if m.group(3): out.append(m.group(3)); continue
        out.append(syllable(m.group(1), re.findall('្[ក-ឳ]|[ា-៑]', m.group(2))))
    return ''.join(out)


def distance(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1]


if __name__ == '__main__':  # how good are the rules when every letter is known?
    import sys
    from data import load
    here = os.path.join(os.path.dirname(__file__), 'order.json')
    t = learn(load(sys.argv[1], ['train']), here)
    for which in sys.argv[2:] or ['val']:
        bad = tot = exact = n = 0; miss = defaultdict(int); same = pairs = nl = gl = 0
        for p in load(sys.argv[1], [which]):
            L = [(l, b) for l, b in zip(p['labels'], p['boxes'])]
            for text, w in p['words']:
                if any(L[i][0] is None for i in w): continue
                got, want = ''.join(s[0] for s in write(L, w, t)), tidy(text)
                e = distance(got, want); bad += e; tot += len(want); n += 1; exact += e == 0
                if e: miss[(want, got)] += 1
            ok = [i for i in range(len(L)) if L[i][0]]; R = rows([L[i] for i in ok], t); gl += len({l for l in p['lines'] if l >= 0}); nl += len(R)
            for r in R:
                g = [p['lines'][ok[i]] for i in r]; same += max(g.count(q) for q in set(g)); pairs += len(g)
        print(which, f'words {n}, exactly right {exact / n:.3f}, letters wrong {bad / tot:.3f}; lines {nl} (labelled {gl}), letters in the right line {same / pairs:.3f}')
        print(sorted(miss.items(), key=lambda z: -z[1])[:30])
