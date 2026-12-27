// node test/old_spelling.mjs   today's spelling finds the scribe's spelling, and the other way round
import fs from 'fs'; import vm from 'vm'; import assert from 'assert';
for (const f of ['engine', 'search']) vm.runInThisContext(fs.readFileSync(new URL(`../docs/${f}.js`, import.meta.url), 'utf8'));
const leaf = (...c) => ({title: '', lines: [c.map(t => ({t, box: [0, 0, 1, 1]}))]});
const S = new Leaves([leaf('ព្រះ', 'ស្ដេ', 'ច', 'ហ្យើ', 'នឹ', 'ង'), leaf('អំ', 'ព្យី', 'ព្រះ', 'ន', 'គ', 'រ'), leaf('ម្យួ', 'យ', 'ថ្ងៃ'), leaf('រួ', 'ច', 'ហើ', 'យ')]);
const first = q => S.search(q).filter(h => !h.mistakes).map(h => h.leaf).sort();
assert.deepEqual(first('ហើយ'), [0, 3]); assert.deepEqual(first('ហ្យើ'), [0, 3]);
assert.deepEqual(first('អំពី'), [1]); assert.deepEqual(first('មួយ'), [2]);
assert.deepEqual(S.search('ហើយ').find(h => h.leaf === 0).at, [[0, 3]]); console.log('ok');
