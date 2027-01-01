// node test/english.mjs   after library/make_english.py: are the translated pages found by their English words, on the right page?
import fs from 'fs'; import vm from 'vm'; import assert from 'assert';
const at = p => new URL('../site/' + p, import.meta.url), text = p => fs.readFileSync(at(p), 'utf8');
for (const f of ['engine', 'search', 'leaves']) vm.runInThisContext(text(f + '.js'));
const P = new Pages(async k => fs.existsSync(at(`text/find/${k}.json`)) ? JSON.parse(text(`text/find/${k}.json`)) : {});
const read = (l, p) => JSON.parse(text(`text/en/${l.no}${p === l.p ? '' : '/' + p}.json`)).join(' ').replace(/\{[^}]*\}/g, ' ');
// three words that stand on a page have to find that manuscript, and every page shown has to hold all the words
let n = 0, found = 0, right = 0, shown = 0;
for (let i = 0; i < LEAVES.length; i += 9) { const l = LEAVES[i]; if (!l.e) continue; const w = [...new Set(english(read(l, l.p)))].filter(x => x.length > 3); if (w.length < 9) continue; const q = [w[2], w[w.length >> 1], w.at(-2)].join(' '), H = await P.search(q); n++; found += H.some(h => h.leaf === i);
  for (const h of H.slice(0, 5)) { const own = english(read(LEAVES[h.leaf], h.page)); shown++; right += english(q).every(x => own.some(y => y.startsWith(x))) } }
console.log(`three words of a page: its manuscript found ${found} of ${n}; pages shown that hold every word: ${right} of ${shown}`); assert(n > 40 && found === n && right === shown);
assert.equal((await P.search('the of and')).length, 0); assert.equal((await P.search('zzzqx')).length, 0);
const T = new Titles([{km: ['ក'], la: [], en: 'The great king'}, {km: ['ខ'], la: [], en: 'Making merit'}]); assert.deepEqual(T.search('king').filter(h => h.same).map(h => h.at), [0]);
assert.deepEqual(T.search('the of'), []); assert.equal(T.search('king').length, 1); assert(T.search('making merrit').some(h => h.at === 1)); console.log('names ok');
