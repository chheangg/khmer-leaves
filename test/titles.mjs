// node test/titles.mjs   can every manuscript be found by its own titles, and by the same title spelled a little differently?
import fs from 'fs'; import vm from 'vm'; import assert from 'assert';
for (const f of ['engine', 'search']) vm.runInThisContext(fs.readFileSync(new URL(`../site/${f}.js`, import.meta.url), 'utf8'));
vm.runInThisContext(fs.readFileSync(new URL('../library/efeo_titles.js', import.meta.url), 'utf8').replace('const TITLES', 'globalThis.TITLES'));
const T = new Titles(TITLES); let n = 0, ok = 0, ten = 0, soft = 0, softOk = 0; const lost = [];
TITLES.forEach((e, i) => { for (const t of [...e.km, ...e.la]) { const at = T.search(t).findIndex(h => h.at === i); n++; ok += at >= 0; ten += at >= 0 && at < 10; if (at < 0) lost.push(t); }
  if (e.km[0]) { const L = [...e.km[0]], k = L.findIndex((c, j) => j > 2 && /[ា-ៅ]/.test(c)); if (k > 0) { const t = L.filter((_, j) => j !== k).join(''); soft++; softOk += T.search(t).some(h => h.at === i); } } });
console.log(`own title: found ${ok} of ${n}, in the first ten ${ten}; one vowel missing: found ${softOk} of ${soft}`, lost.slice(0, 5)); assert(ok / n > .99);
for (const q of ['ទុំទាវ', 'រាមកេរ្តិ៍', 'ច្បាប់ស្រី', 'វេស្សន្តរ', 'រឿងព្រេង', 'jatak', 'cpap srei', 'អានិសង្ស']) { const h = T.search(q); console.log(q, h.filter(x => !x.mistakes).length, h.length, h.slice(0, 3).map(x => TITLES[x.at].km[0] || TITLES[x.at].la[0]).join(' | ')); }
