"""python reader/anchor.py pali_folder harvest.pkl train.pkl exam.pkl [first_exam.pkl]   use published Pali: half of the leaves found in it become an exam,
on the other half the book confirms what was read. Leaves in the exam, or in the first exam, never go into training."""
import hashlib, pickle, sys
from difflib import SequenceMatcher
from multiprocessing import get_context
import audit
from audit import KH, book, one
from khmer_score import cut
from passage import Canon, bones

std = lambda c: c.replace('្ព', '្វ').replace('្ដ', '្ត').replace('ឌ', 'ដ').replace('ិំ', 'ឹ')  # the hand-made labels call ិ with a circle ឹ

if __name__ == '__main__':
    audit.C = C = Canon(sys.argv[1]); D = pickle.load(open(sys.argv[2], 'rb'))
    J = [(f, k, r[1]) for f, R in D.items() for k, r in enumerate(R) if len(r[1]) > 15]
    with get_context('fork').Pool(4) as P: F = [x for x in P.map(one, J, 20) if x[2] >= .6]
    exam = {f for f, *_ in F if int(hashlib.md5(f.encode()).hexdigest(), 16) % 2}; old = {x[0] for x in pickle.load(open(sys.argv[5], 'rb'))} if len(sys.argv) > 5 else set(); exam |= old; X = []; fixed = agreed = 0
    for f, k, near, o in F:
        g, text, x, p = D[f][k]; B = [c for c in book(o, len(bones(''.join(text)))) if KH.match(c)]
        if f in exam: X.append((f, k, g, B)); continue
        text = list(text); p = p.copy(); at = [i for i, c in enumerate(text) if KH.match(c)]
        O = SequenceMatcher(None, [std(text[i]) for i in at], [std(c) for c in B], autojunk=False).get_opcodes()
        for n, (t, i, j, u, v) in enumerate(O):
            if t == 'equal' and j - i >= 2:
                for q in at[i:j]: agreed += p[q] < .9; p[q] = 1
            # where scribe and book differ nothing is corrected: a Khmer reader sided with the scribe's letter 19 times out of 21. It is left out instead
            if t == 'replace':
                for q in at[i:j]: fixed += p[q] >= .9; p[q] = 0
        D[f][k] = (g, text, x, p)
    pickle.dump({f: R for f, R in D.items() if f not in exam}, open(sys.argv[3], 'wb')); pickle.dump(X, open(sys.argv[4], 'wb'))
    print(len(D), 'leaves;', len(F), 'lines found in the books on', len({f for f, *_ in F}), 'leaves; exam:', len(X), 'lines on', len(exam), 'leaves; sure ones left out because the book differs', fixed, 'unsure ones confirmed', agreed)
