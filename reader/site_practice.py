"""python reader/site_practice.py models/eyes.pt out.pkl [how many leaves]   the site's corrected leaves -> practice lines [(strip twice as big, clusters, edges)]
Labels are the reader's own text after the corrections in library/corrections.json. A letter that stayed doubtful ends the stretch. Every seventh leaf is kept apart in out.test.pkl, to see
whether practice helps on this kind of photo; those labels favour the reader that wrote them."""
import json, os, pickle, sys
import numpy as np
from PIL import Image
from leaf import cut_lines
from read import open_reader
DOUBT, LEAST = .6, 4


def fixed(line, j, fixes):
    """[(cluster or None when in doubt, left, right)] in photo pixels"""
    at = {i: now for a, i, was, now, *_ in fixes if a == j and was}; new = {}
    for a, i, was, now, *_ in fixes:
        if a == j and not was: new.setdefault(i, []).append(now)
    out = []
    for i, c in enumerate(line):
        if i in new:
            l, r = line[i - 1]['box'][2], c['box'][0]; w = (r - l) / len(new[i])
            out += [(t, l + n * w, l + (n + 1) * w) for n, t in enumerate(new[i])] if w > 10 else [(None, l, r)]
        t = at.get(i, c['t'] if c['sure'] >= DOUBT else None); out.append((t or None, c['box'][0], c['box'][2]))
    return out


if __name__ == '__main__':
    eyes = open_reader(sys.argv[1]); C = json.load(open('library/corrections.json')); R = {r['photo'].split('-')[0]: r for r in map(json.loads, open('data/femc_photos/site_read.jsonl'))}
    site = [x['no'] for x in json.loads(open('site/leaves.js').read().split('globalThis.LEAVES=')[1].rstrip().rstrip(';'))]; todo = sorted(n for n in site if n in C); todo = todo[:int(sys.argv[3])] if len(sys.argv) > 3 else todo; P, Q, odd = [], [], 0
    for n, no in enumerate(todo):
        r = R[no]; f = next(p for p in (f'data/femc_photos/{d}/{r["photo"]}' for d in ('new', 'many', 'more')) if os.path.exists(p)); rows = list(cut_lines(eyes, np.asarray(Image.open(f).convert('L')), 2))
        for j, line in enumerate(r['lines']):
            mid = lambda q: abs(np.median([(c['box'][1] + 24 / q[4]) * q[4] - np.interp((c['box'][0] + c['box'][2]) / 2 * q[4], q[1], q[2]) for c in line]))
            s, x, y, x0, k = min(rows, key=mid)
            if mid((s, x, y, x0, k)) > 4: odd += 1; continue  # not the strip this text was read from
            t = fixed(line, j, C[no]); run = []
            for c, l, e in t + [(None, 0, 0)]:
                if c: run.append((c, l * k - x0, e * k - x0)); continue
                if len(run) >= LEAST:
                    a = max(0, int(run[0][1]) - 60); b = min(s.shape[1] // 2, int(run[-1][2]) + 60); (Q if n % 7 == 3 else P).append((np.asarray(s[:, 2 * a:2 * b]).clip(0, 255).astype(np.uint8), [q[0] for q in run], np.array([q[1:] for q in run]) - a))
                run = []
    pickle.dump(P, open(sys.argv[2], 'wb')); pickle.dump(Q, open(sys.argv[2].replace('.pkl', '.test.pkl'), 'wb')); print(len(todo), 'leaves', len(P), 'stretches', sum(len(p[1]) for p in P), 'clusters to learn;', len(Q), 'stretches', sum(len(p[1]) for p in Q), 'kept apart;', odd, 'lines without a strip')
