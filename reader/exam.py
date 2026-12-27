"""python reader/exam.py data/sleukrith models/reader.pt test [out.json]   whole leaves, from manuscripts not used in training.
Only the photo is given. Wrong = letters to add, remove or change, divided by the letters on the leaf."""
import json, sys
from collections import defaultdict
from data import load
from order import distance, tidy, write
from read import RULES, open_reader, read


def truth(p):
    L = list(zip(p['labels'], p['boxes'] / p['k'])); r = defaultdict(list)
    rules = {k: [v[0] / p['k'], v[1] / p['k']] for k, v in RULES.items()}
    for i, l in enumerate(p['lines']):
        if l >= 0 and L[i][0]: r[l].append(i)
    r = sorted(r.values(), key=lambda q: sum(p['boxes'][i][1] for i in q) / len(q))
    return [[dict(t=t, box=[round(v) for v in b]) for t, b, _ in write(L, q, rules)] for q in r]


if __name__ == '__main__':
    reader = open_reader(sys.argv[2]); bad = tot = 0; every = []; dump = []
    for p in load(sys.argv[1], [sys.argv[3]]):
        want, got = truth(p), read(reader, p['raw'])
        a, b = (tidy(''.join(s['t'] for l in x for s in l)) for x in (want, got)); e = distance(a, b); bad += e; tot += len(a); every.append(e / len(a))
        print(f"{p['name']} wrong {e / len(a):.3f} lines {len(got)}/{len(want)}", flush=True)
        words = [dict(t=tidy(t), box=[*map(float, (p['boxes'][w] / p['k'])[:, :2].min(0)), *map(float, (p['boxes'][w] / p['k'])[:, 2:].max(0))]) for t, w in p['words'] if w]
        dump.append(dict(name=p['name'], truth=want, read=got, words=words))
    every.sort(); print(f'{len(every)} leaves, {tot} letters: wrong {bad / tot:.3f}; middle leaf {every[len(every) // 2]:.3f}, best {every[0]:.3f}, worst {every[-1]:.3f}')
    if len(sys.argv) > 4: json.dump(dump, open(sys.argv[4], 'w'), ensure_ascii=False)
