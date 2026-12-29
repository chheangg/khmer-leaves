"""python library/make_kinds.py [library/kinds.json] [site]   the shelves on the home page: which subject each manuscript belongs to
library/kinds.json gives every title its subject (sorted by title by an AI; BDRC's records seldom name one). Run it last, after make_leaves.py and make_more_titles.py."""
import json, sys, collections
KINDS = [('sutta', 'Suttas and teaching', 'ព្រះសូត្រ'), ('vinaya', 'Monks’ rules', 'ព្រះវិន័យ'), ('abhidhamma', 'Abhidhamma', 'ព្រះអភិធម្ម'), ('anisang', 'Rewards of merit', 'អានិសង្ស'), ('kammatthan', 'Meditation', 'កម្មដ្ឋាន'),
         ('jataka', 'Past lives of the Buddha', 'ជាតក'), ('vessantara', 'Prince Vessantara', 'មហាវេស្សន្តរជាតក'), ('buddha-life', 'Life of the Buddha', 'ពុទ្ធប្រវត្តិ'), ('chant', 'Chants', 'ធម៌សូត្រ'),
         ('tale', 'Stories', 'រឿងនិទាន'), ('chbab', 'Codes of conduct and law', 'ច្បាប់'), ('lboek', 'Poems', 'ល្បើក'), ('reamker', 'Reamker', 'រាមកេរ្តិ៍'),
         ('grammar', 'Pali and grammar', 'វេយ្យាករណ៍'), ('cosmology', 'The three worlds', 'ត្រៃភូមិ'), ('chronicle', 'Chronicles', 'ពង្សាវតារ'),
         ('magic', 'Fortune-telling and spells', 'ទំនាយ និងមន្តអាគម'), ('manual', 'Manuals', 'ក្បួន'), ('medicine', 'Medicine', 'តម្រាថ្នាំ'), ('other', 'Not sorted yet', 'មិនទាន់បែងចែក')]
load = lambda p, a: (lambda s: json.loads(s[s.index(a) + len(a) - 1:].rstrip().rstrip(';')))(open(p).read())
of = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'library/kinds.json')); site = sys.argv[2] if len(sys.argv) > 2 else 'site'
leaves, more = load(f'{site}/leaves.js', 'LEAVES=['), load(f'{site}/more_titles.js', 'MORE=['); at = {k[0]: i for i, k in enumerate(KINDS)}; letter = lambda t: chr(97 + at[of.get(t, 'other')])
own = {l['no'] for l in leaves}; a, b = ''.join(letter(l['title']) for l in leaves), ''.join(letter(r[0]) for r in more)
n = collections.Counter(a) + collections.Counter(x for x, r in zip(b, more) if set(r[1:]) - own)  # as many as the list on the search page has rows
open(f'{site}/kinds.js', 'w').write('// The subject of every manuscript, one letter each, in the order of leaves.js and more_titles.js. Made by library/make_kinds.py\n'
    f"const SHELF={json.dumps([[*k, n[chr(97 + i)]] for i, k in enumerate(KINDS)], ensure_ascii=False, separators=(',', ':'))},LEAFKIND='{a}',MOREKIND='{b}';\n")
print({k[0]: n[chr(97 + i)] for i, k in enumerate(KINDS)}, 'not in the list:', sum(t not in of for t in [l['title'] for l in leaves] + [r[0] for r in more]))
