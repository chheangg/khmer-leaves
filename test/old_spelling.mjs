// node test/old_spelling.mjs   today's spelling finds the scribe's spelling, and the other way round
import fs from 'fs'; import vm from 'vm'; import assert from 'assert';
for (const f of ['engine', 'search']) vm.runInThisContext(fs.readFileSync(new URL(`../site/${f}.js`, import.meta.url), 'utf8'));
const leaf = (...c) => ({title: '', lines: [c.map(t => ({t, box: [0, 0, 1, 1]}))]});
const S = new Leaves([leaf('ព្រះ', 'ស្ដេ', 'ច', 'ហ្យើ', 'នឹ', 'ង'), leaf('អំ', 'ព្យី', 'ព្រះ', 'ន', 'គ', 'រ'), leaf('ម្យួ', 'យ', 'ថ្ងៃ'), leaf('រួ', 'ច', 'ហើ', 'យ')]);
const first = q => S.search(q).filter(h => !h.mistakes).map(h => h.leaf).sort();
assert.deepEqual(first('ហើយ'), [0, 3]); assert.deepEqual(first('ហ្យើ'), [0, 3]);
assert.deepEqual(first('អំពី'), [1]); assert.deepEqual(first('មួយ'), [2]);
assert.deepEqual(S.search('ហើយ').find(h => h.leaf === 0).at, [[0, 3]]); 
// a vowel typed before its foot is the same word; ស្យ្រី and ថ្ង្យៃ are ស្រី and ថ្ងៃ
assert.equal(tidy('ត្រៃ្យភូម'), 'ត្រ្យៃភូម'); assert.equal(tidy('ម៉្យៃ'), 'ម៉្យៃ'); assert.deepEqual(first('ហើ្យ'), [0, 3]);
const T = names => new Titles(names.map(k => ({km: [k], la: []}))), found = (names, q) => T(names).search(q).filter(h => h.same).map(h => names[h.at]);
assert.deepEqual(found(['ត្រៃ្យភូម', 'ច្បាប់ស្យ្រី'], 'ត្រៃភូម'), ['ត្រៃ្យភូម']); assert.deepEqual(found(['ត្រៃ្យភូម', 'ច្បាប់ស្យ្រី'], 'ស្រី'), ['ច្បាប់ស្យ្រី']);
// a foot is found only when the search has one, and titles that begin with the search come first, plain letters before letters with a foot
assert.deepEqual(found(['ព្រះ', 'រាម', 'តិមេរ'], 'រ'), ['រាម', 'តិមេរ']); assert.deepEqual(found(['ព្រះ', 'រាម'], 'ព្រ'), ['ព្រះ']);
assert.deepEqual(found(['ទសជាតក', 'ក្អែក', 'កថាវត្ថុ'], 'ក'), ['កថាវត្ថុ', 'ក្អែក', 'ទសជាតក']); console.log('ok');
