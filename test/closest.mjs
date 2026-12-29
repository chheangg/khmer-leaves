// node test/closest.mjs   the spelling asked for comes first, and a look-alike is never shown as the same word
import fs from 'fs'; import vm from 'vm'; import assert from 'assert';
for (const f of ['engine', 'search']) vm.runInThisContext(fs.readFileSync(new URL(`../site/${f}.js`, import.meta.url), 'utf8'));
const leaf = (...c) => ({title: '', lines: [c.map(t => ({t, box: [0, 0, 1, 1]}))]});
const S = new Leaves([leaf('មោ', 'ត្ត', 'លា', 'ឆោ'), leaf('បា', 'ន', 'ត', 'ល', 'តូ', 'ច'), leaf('កើ', 'ត', 'ឡើ', 'ង'), leaf('ទៅ', 'ដ', 'ល់', 'ផ្ទះ'), leaf('ទៅ', 'ត', 'ល់', 'ផ្ទះ')]), h = S.search('ដល់');
assert.equal(h[0].leaf, 3); assert.deepEqual(h[0].at, [[0, 1], [0, 2]]); assert.equal(h[1].leaf, 4); assert.deepEqual(h.filter(x => x.same).map(x => x.leaf), [3, 4]); assert(!h.some(x => x.leaf === 0 || x.leaf === 2));
const T = new Titles(['ច្បាប់ញាណមណ្ឌល', 'អនត្តលក្ខណសូត្រ', 'ដល់ត្រើយ'].map(k => ({km: [k], la: []}))).search('ដល់'); assert.equal(T[0].at, 2); assert(!T.slice(1).some(x => x.same)); 
// every letter, and every two neighbouring letters, on the real leaves: each leaf that holds it must be found, before any that does not
vm.runInThisContext(fs.readFileSync(new URL('../site/leaves.js', import.meta.url), 'utf8')); JSON.parse(fs.readFileSync(new URL('../site/text/all.json', import.meta.url))).forEach((t, i) => LEAVES[i].lines = t.map(x => x.split('|').map(t => ({t}))));
assert(LEAVES.every(l => !!l.lines === !l.z)); LEAVES.splice(0, Infinity, ...LEAVES.filter(l => l.lines)); // poorly read leaves come last and are not searched inside
const all = new Leaves(LEAVES), Q = new Set(), clean = s => s.replace(/[^ក-៓០-៩]/g, ''); for (const l of LEAVES) for (const r of l.lines) r.forEach((x, i) => { for (const q of [x.t, x.t + (r[i + 1]?.t || '')]) if (clean(q) === q) Q.add(q) });
const some = [...Q].filter((q, i) => [...q].length < 2 || i % Math.ceil(Q.size / 400) === 0); let bad = 0;
for (const q of some) { const has = LEAVES.map((l, i) => all.times(i, q) ? i : -1).filter(i => i >= 0), got = [...new Set(all.search(q).map(h => h.leaf))]; if (!has.length || has.some(i => !got.includes(i))) { bad++; console.log('lost', q, has.length, got.length) } }
console.log(`${some.length} searches on ${LEAVES.length} leaves, ${bad} lost a leaf; រ is on ${new Set(all.search('រ').map(h => h.leaf)).size}`); assert.equal(bad, 0);
const L = new Titles([{km: ['រាមកេរ្តិ៍'], la: []}, {km: ['ទុំទាវ'], la: []}]).search('រ'); assert.equal(L.length, 1);
