// node test/search.mjs exam.json [most]   types words that are on the unseen leaves; are they found, at the right place?
import fs from 'fs'; import vm from 'vm';
for (const f of ['engine', 'search']) vm.runInThisContext(fs.readFileSync(new URL(`../site/${f}.js`, import.meta.url), 'utf8'));
const D = JSON.parse(fs.readFileSync(process.argv[2])), most = +(process.argv[3] ?? .3);
const over = (a, b) => Math.min(a[2], b[2]) - Math.max(a[0], b[0]) > .4 * Math.min(a[2] - a[0], b[2] - b[0]) && Math.min(a[3], b[3]) - Math.max(a[1], b[1]) > .3 * Math.min(a[3] - a[1], b[3] - b[1]);
const say = s => Abugida.fold(s, 'km');
const all = new Map(); // word -> its places
D.forEach((d, leaf) => d.words.forEach(w => { const k = say(w.t); if (k.length >= 4) (all.get(k) ?? all.set(k, {t: w.t, at: []}).get(k)).at.push({leaf, box: w.box}); }));
const Q = [...all.values()].filter((_, i, a) => i % Math.ceil(a.length / 400) === 0);
for (const kind of ['truth', 'read']) {
  const S = new Leaves(D.map(d => ({lines: d[kind]})), most); let found = 0, places = 0, shown = 0, right = 0, first = 0, any = 0;
  for (const q of Q) {
    const H = S.search(q.t).map(h => h.at.map(([l, s]) => ({leaf: h.leaf, box: D[h.leaf][kind][l][s].box})));
    const ok = H.map(h => q.at.some(p => h.some(x => x.leaf === p.leaf && over(x.box, p.box)))); shown += H.length; right += ok.filter(Boolean).length; first += !!ok[0]; any += ok.some(Boolean);
    places += q.at.length; found += q.at.filter(p => H.some(h => h.some(x => x.leaf === p.leaf && over(x.box, p.box)))).length;
  }
  console.log(kind.padEnd(5), `words ${Q.length}: found ${(100 * any / Q.length).toFixed(0)}, right at #1 ${(100 * first / Q.length).toFixed(0)}; places found ${(100 * found / places).toFixed(0)}, results that are the word ${(100 * right / shown).toFixed(0)}`);
}
