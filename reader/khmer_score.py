"""python reader/khmer_score.py exam.json   scores the reading the way a Khmer reader sees it:
shapes < letters < clusters (ស្លើ is one, any wrong part makes it wrong) < pairs of clusters < whole words."""
import json, re, sys
from order import distance, tidy

CLUSTER = re.compile('[ក-ឳ](?:្[ក-ឳ]|[ា-៑])*|.')


def cut(s): return CLUSTER.findall(tidy(s))


def pairs(c): return [a + b for a, b in zip(c, c[1:])]


def over(a, b):
    w, h = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    return w > .5 * min(a[2] - a[0], b[2] - b[0]) and h > .4 * min(a[3] - a[1], b[3] - b[1])


def score(D):
    n = dict.fromkeys(('letters', 'clusters', 'pairs', 'words'), 0); bad = dict(n)
    for d in D:
        a, b = (''.join(s['t'] for l in d[k] for s in l) for k in ('truth', 'read'))
        for k, f in (('letters', tidy), ('clusters', cut), ('pairs', lambda s: pairs(cut(s)))):
            x, y = f(a), f(b); n[k] += len(x); bad[k] += distance(x, y)
        S = [s for l in d['read'] for s in l]
        for w in d['words']:
            n['words'] += 1; bad['words'] += tidy(''.join(s['t'] for s in S if over(s['box'], w['box']))) != tidy(w['t'])
    return {k: round(bad[k] / n[k], 3) for k in n}


if __name__ == '__main__':
    print({k + ' wrong': v for k, v in score(json.load(open(sys.argv[1]))).items()})
