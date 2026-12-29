// Searches leaves with the abugida engine, set up as in its paper for long text: windows of 32 letters that
// overlap by half, scored by BM25 / best + 2 x closeness in edit distance.
// leaf: {lines: [[{t: 'ថ្នាំ', box: [x0, y0, x1, y1]}, ...], ...]}, one entry per syllable, in reading order.
(() => {
const LEN = 32, BASE = /[ក-ឳ]/;
// scribes put the យ of some words under the letter (ហ្យើ for ហើយ, ព្យី for ពី, ម្យួយ for មួយ): read those like today's spelling
const now = s => s.replace(/([ហឡ])្យើ/g, '$1ើយ').replace(/្យ(?=[ីឹឺួ])/g, '');
const fold = s => [...Abugida.fold(now(s), 'km')].filter(c => /[ក-៓០-៩]/.test(c)).join('');
// cheapest way to find q somewhere inside t: [mistakes, first letter, last letter]
function inside(q, t) {
  let d = Array.from({length: q.length + 1}, (_, i) => [i, 0]), best = [q.length, 0, 0];
  for (let j = 1; j <= t.length; j++) {
    const e = [[0, j]];
    for (let i = 1; i <= q.length; i++) {
      const a = d[i - 1][0] + (q[i - 1] !== t[j - 1]), b = d[i][0] + 1, c = e[i - 1][0] + 1;
      e.push(a <= b && a <= c ? [a, d[i - 1][1]] : b <= c ? [b, d[i][1]] : [c, e[i - 1][1]]);
    }
    d = e; if (d[q.length][0] < best[0]) best = [d[q.length][0], d[q.length][1], j];
  }
  return best;
}
class Leaves {
  constructor(leaves, most = .3) {
    this.most = most; this.wins = []; this.titles = leaves.map(l => fold(l.title || ''));
    leaves.forEach((l, leaf) => {
      if (!l.lines) return; // not checked yet: only its title can be found
      const s = l.lines.flatMap((r, line) => r.map((x, at) => ({t: x.t, f: fold(x.t), line, at})));
      for (let a = 0; a < s.length;) {
        let b = a, n = 0, half = 0;
        while (b < s.length && n < LEN) { n += s[b].t.length; b++; if (!half && n >= LEN / 2) half = b; }
        this.wins.push({leaf, s: s.slice(a, b)});
        if (b >= s.length) break; a = half || b;
      }
    });
    this.index = new Abugida.Index(this.wins.map(w => w.s.map(x => now(x.t)).join('')), 'km', 'ours');
  }
  // leaves whose title holds the search, best first
  named(text) {
    const q = fold(text); if (!q) return [];
    return this.titles.map((t, leaf) => [inside(q, t)[0], leaf]).filter(x => x[0] <= Math.floor(q.length * this.most)).sort((a, b) => a[0] - b[0]).map(x => x[1]);
  }
  // [{leaf, score, mistakes, at: [[line, syllable], ...]}], best first
  search(text) {
    const q = fold(text); if (!q || !this.wins.length) return [];
    const ids = this.index.search(now(text), 1000), top = Math.max(...ids.map(i => this.index.scores.get(i))), hits = [];
    for (const i of ids) {
      const w = this.wins[i], t = w.s.map(x => x.f).join(''), own = w.s.flatMap((x, k) => [...x.f].map(() => k));
      const [d, a, b] = inside(q, t); if (d > Math.floor(q.length * this.most) || b <= a) continue;
      const at = w.s.slice(own[a], own[b - 1] + 1).map(x => [x.line, x.at]);
      hits.push({leaf: w.leaf, mistakes: d, score: this.index.scores.get(i) / top + 2 * (1 - d / q.length), at});
    }
    hits.sort((x, y) => !!x.mistakes - !!y.mistakes || y.score - x.score); // exact ones first
    const seen = new Set();
    return hits.filter(h => { const k = h.at.map(a => h.leaf + ':' + a); if (k.some(x => seen.has(x))) return false; k.forEach(x => seen.add(x)); return true; });
  }
}
// The catalogue: titles in Khmer, in Latin letters or in English, with a few mistakes allowed
const latin = s => s.normalize('NFD').toLowerCase().replace(/ø|œ/g, 'o').replace(/[^a-z]/g, '');
class Titles {
  constructor(list, most = .25) { this.most = most; this.km = list.map(e => e.km.map(fold)); this.la = list.map(e => [...e.la, ...(e.en ? [e.en] : [])].map(latin)); }
  search(text) {
    const k = /[ក-៿]/.test(text), q = k ? fold(text) : latin(text), T = k ? this.km : this.la; if (q.length < 2) return [];
    return T.map((names, i) => [Math.min(99, ...names.map(t => inside(q, t)[0])), Math.min(99, ...names.map(t => Math.abs(t.length - q.length))), i])
      .filter(x => x[0] <= Math.floor(q.length * this.most)).sort((a, b) => a[0] - b[0] || a[1] - b[1]).map(x => ({at: x[2], mistakes: x[0]}));
  }
}
globalThis.Leaves = Leaves; globalThis.Titles = Titles;
})();
