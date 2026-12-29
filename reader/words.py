"""Which clusters tend to follow each other? Learned from the training leaves (the scribes' own spelling) and the typed Khmer Tipitaka
(Buddhist Institute edition, typed by Se Mong Ly, CC0). Used only to choose between things the reader already sees in the picture."""
import glob, json, math, pickle, re
import numpy as np


class Counts:
    """how often each run of up to four clusters occurs; rare histories lean on shorter ones (Witten-Bell)"""
    def __init__(self, ids, V, order=4):
        self.B = V + 1; self.order = order; self.k = []; self.c = []; self.h = []; ids = np.asarray(ids, np.int64)  # 0 = a break
        for n in range(1, order + 1):
            key = np.zeros(len(ids) - n + 1, np.int64)
            for j in range(n): key = key * self.B + ids[j:len(ids) - n + 1 + j]
            ok = ids[n - 1:] > 0
            for j in range(1, n - 1): ok &= ids[j:len(ids) - n + 1 + j] > 0  # a break only at the very start
            k, c = np.unique(key[ok], return_counts=True); hk, i = np.unique(k // self.B, return_index=True)
            self.k.append(k); self.c.append(c); self.h.append((hk, np.add.reduceat(c, i), np.diff(np.append(i, len(k)))))
        self.memo = {}

    def p(self, hist, w):
        hist = hist[-(self.order - 1):]; key = (hist, w); r = self.memo.get(key)
        if r is not None: return r
        q = self.p(hist[1:], w) if hist else 1 / self.B; n = len(hist); a = 0
        for x in hist: a = a * self.B + x
        hk, tot, kinds = self.h[n]; i = int(np.searchsorted(hk, a))
        if i < len(hk) and hk[i] == a:
            b = a * self.B + w; K = self.k[n]; j = int(np.searchsorted(K, b)); c = int(self.c[n][j]) if j < len(K) and K[j] == b else 0
            q = (c + int(kinds[i]) * q) / (int(tot[i]) + int(kinds[i]))
        self.memo[key] = q; return q


def logp(models, hist, w): return math.log(sum(a * m.p(hist, w) for a, m in models))


def beam(none, ids, probs, models, strength, bonus, width=8):
    """none: how likely each step is empty; ids, probs: the few best clusters at each step. Returns the best list of cluster numbers."""
    B = {(): (1., 0., 0.)}
    for e0, k, v in zip(none.tolist(), ids.tolist(), probs.tolist()):
        if e0 > .9995: B = {h: (b + n, 0., s) for h, (b, n, s) in B.items()}; continue
        N = {}; C = [(c, q) for c, q in zip(k, v) if q > 1e-3]; Q = dict(C)
        for h, (b, n, s) in B.items():
            e = N.setdefault(h, [0., 0., s]); e[0] += (b + n) * e0
            if h: e[1] += n * Q.get(h[-1], 1e-6)
            for c, q in C:
                m = b if h and c == h[-1] else b + n
                if m <= 0: continue
                g = h + (c,); e = N.get(g)
                if e is None: e = N[g] = [0., 0., s + strength * (logp(models, ((0,) + h)[-3:], c) if strength else 0) + bonus]
                e[1] += m * q
        score = lambda h: math.log(N[h][0] + N[h][1] + 1e-300) + N[h][2]
        K = sorted(N, key=score, reverse=True)[:width]; z = max(N[h][0] + N[h][1] for h in K) or 1.
        B = {h: (N[h][0] / z, N[h][1] / z, N[h][2]) for h in K}
    return list(max(B, key=lambda h: math.log(B[h][0] + B[h][1] + 1e-300) + B[h][2]))


def tipitaka(root, vocab, every=1, leaves=('khmer', 'pali')):
    from khmer_canon import clean
    from khmer_score import cut
    at = {c: i + 1 for i, c in enumerate(vocab)}; out = [0]
    for f in sorted(glob.glob(root + '/vol-*.jsonl')):
        for i, l in enumerate(open(f, encoding='utf8')):
            if i % every: continue
            r = json.loads(l)
            if r['leaf'] in leaves:
                for c in cut(clean(r['text']).replace(' ', '')): out.append(at.get(c, 0))
                out.append(0)
    a = np.array(out, np.int32); return a[(a > 0) | (np.append(1, a[:-1]) > 0)]


def settle(p, ids):
    """p: steps x (nothing + clusters), log probabilities. Where on the line does each chosen cluster sit? (the best path through exactly these clusters)"""
    n = len(ids); L = np.array([0] + [x for i in ids for x in (i, 0)]); e = p[:, L]; T = len(p); s = np.full(2 * n + 1, -np.inf); s[:2] = e[0, :2]; back = np.zeros((T, 2 * n + 1), np.int8)
    skip = np.zeros(2 * n + 1, bool); skip[3::2] = L[3::2] != L[1:-2:2]
    for t in range(1, T):
        a = np.stack([s, np.append(-np.inf, s[:-1]), np.where(skip, np.append([-np.inf] * 2, s[:-2])[:2 * n + 1], -np.inf)]); back[t] = a.argmax(0); s = a.max(0) + e[t]
    j = 2 * n if s[2 * n] >= s[2 * n - 1] else 2 * n - 1; at = [[] for _ in ids]
    for t in range(T - 1, -1, -1):
        if j % 2: at[j // 2].append(t)
        j -= int(back[t, j])
    return [max(a, key=lambda t: p[t, i]) if a else 0 for a, i in zip(at, ids)]


class Words:
    """python: Words(training lines, vocab). Chooses between readings the picture allows; strength and bonus were set on a third of the checking lines"""
    def __init__(self, lines, vocab, strength=.3, bonus=1.35):
        at = {c: i + 1 for i, c in enumerate(vocab)}; ids = [0]
        for l in lines: ids += [at.get(c, 0) for c in l] + [0]
        self.models = [(1., Counts(ids, len(vocab)))]; self.strength, self.bonus = strength, bonus

    def read(self, logits, vocab):
        """like lines.best, with a fifth thing: what the eyes alone read there, if that was something else ('' = nothing)"""
        from difflib import SequenceMatcher
        from lines import best
        eyes = best(logits, vocab); q = logits.softmax(-1); v, k = q[:, 1:].topk(6); p = logits.log_softmax(-1).numpy()
        r = beam(q[:, 0].numpy(), (k + 1).numpy(), v.numpy(), self.models, self.strength, self.bonus)
        if not r: return [(*x, None) for x in eyes]
        a = [x[0] for x in eyes]; b = [vocab[i - 1] for i in r]; was = [None] * len(b); old = {}
        for o, i, j, u, w in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if o == 'equal': old.update(zip(range(u, w), range(i, j)))
            else:
                for n in range(u, w): was[n] = a[i + n - u] if n - u < j - i and n < w - 1 else ''.join(a[min(j, i + n - u):j])
        out = []
        for n, (t, i) in enumerate(zip(settle(p, r), r)):
            if n in old: out.append((*eyes[old[n]], None)); continue
            alt = [vocab[m] for m in k[t].tolist() if vocab[m] != b[n]]; out.append((b[n], t, float(q[t, i]), was[n] or alt[0], was[n]))
        return out


def open_words(reader=None, path='models/words.pkl'):
    """a reader that carries its own lines gets its own word sense: the clusters are numbered by its list"""
    if reader is not None and reader.text: return Words(reader.text, reader.vocab)
    z = pickle.load(open(path, 'rb')); return Words(z['lines'], z['vocab'])
