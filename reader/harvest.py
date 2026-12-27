"""python reader/harvest.py eyes.pt reader1.pt reader2.pt photos_folder out.pkl how_many   practice from leaves nobody has typed
Keeps, for every line, what the second reader saw and how sure it was; 0 where the first reader disagrees. Goes on where it stopped."""
import glob, os, pickle, sys, time
from difflib import SequenceMatcher
import numpy as np
from PIL import Image
from leaf import cut_lines, open_both, read_line

e, a, b, folder, out, many = sys.argv[1:7]
eyes, one = open_both(e, a); two = open_both(e, b)[1]
D = pickle.load(open(out, 'rb')) if os.path.exists(out) else {}; quiet = 0
while len(D) < int(many) and quiet < 40:
    new = [f for f in sorted(glob.glob(folder + '/*.jpg')) if os.path.basename(f) not in D]
    if not new: quiet += 1; time.sleep(15); continue
    quiet = 0
    for f in new:
        rows = []
        try:
            for s, *_ in cut_lines(eyes, np.asarray(Image.open(f).convert('L'))):
                p, q = read_line(one, s), read_line(two, s); same = np.zeros(len(q), bool)
                for m in SequenceMatcher(None, [x[0] for x in p], [x[0] for x in q], autojunk=False).get_matching_blocks(): same[m.b:m.b + m.size] = True
                rows.append((s.clip(0, 255).astype(np.uint8), [x[0] for x in q], np.array([x[1] * 4 + 2 for x in q]), np.array([x[2] for x in q]) * same))
        except Exception as x: print(f, repr(x), flush=True)
        D[os.path.basename(f)] = rows
        if len(D) % 20 == 0:
            pickle.dump(D, open(out + '.new', 'wb')); os.replace(out + '.new', out); v = np.concatenate([r[3] for w in D.values() for r in w] or [np.zeros(1)]); print(len(D), 'leaves', len(v), 'clusters, sure and agreed', round(float((v > .9).mean()), 3), flush=True)
pickle.dump(D, open(out, 'wb')); print('done', len(D))
