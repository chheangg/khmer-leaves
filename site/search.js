// Searches leaves with the abugida engine, set up as in its paper for long text: windows of 32 letters that
// overlap by half, scored by BM25 / best + 2 x closeness in edit distance.
// leaf: {lines: [[{t: 'ថ្នាំ', box: [x0, y0, x1, y1]}, ...], ...]}, one entry per syllable, in reading order.
(() => {
const LEN = 32, BASE = /[ក-ឳ]/;
// scribes put the យ of some words under the letter (ហ្យើ for ហើយ, ព្យី for ពី, ម្យួយ for មួយ, ស្យ្រី for ស្រី, ថ្ង្យៃ for ថ្ងៃ): read those like today's spelling
// some titles were typed with the vowel before the foot (ត្រៃ្យភូម), which no font can join: put the foot first, as Unicode asks
const tidy = s => s.replace(/([ា-ៈ័់៍]+)((?:្[ក-ឳ])+)/g, '$2$1').replace(/េ[ិី]/g, 'ើ');
const now = s => tidy(s).replace(/([ហឡ])្យើ/g, '$1ើយ').replace(/្យ(?=(?:្រ)?[ៃីឹឺួ])/g, '');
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
// how far the spelling found is from the spelling asked for, letter by letter: [0 = the same, first letter, last letter].
// A letter of the same sound (ដ ត) or a small sign (់) that scribes often leave out counts less than half; starting or stopping inside a written letter counts too
const SIGN = /[ំ-៑៓]/, MARK = /[ា-៓]/, plain = new Map(), sound = c => { if (!plain.has(c)) plain.set(c, Abugida.fold(c, 'km')); return plain.get(c) };
function apart(q, t) {
  const start = j => j < t.length && MARK.test(t[j]) || t[j - 1] === '្' ? 1 : 0, cost = c => SIGN.test(c) ? .4 : 1;
  let d = [[start(0), 0]], best = [Infinity, 0, 0]; for (let i = 1; i <= q.length; i++) d.push([d[i - 1][0] + cost(q[i - 1]), 0]);
  for (let j = 1; j <= t.length; j++) {
    const e = [[start(j), j]];
    for (let i = 1; i <= q.length; i++) {
      const x = q[i - 1], y = t[j - 1], a = d[i - 1][0] + (x === y ? 0 : sound(x) === sound(y) ? .5 : 1), b = d[i][0] + cost(y), c = e[i - 1][0] + cost(x);
      e.push(a <= b && a <= c ? [a, d[i - 1][1]] : b <= c ? [b, d[i][1]] : [c, e[i - 1][1]]);
    }
    d = e; const all = d[q.length][0] + (j < t.length && MARK.test(t[j]) ? .5 : 0); if (all < best[0]) best = [all, d[q.length][1], j];
  }
  return best;
}
// where a text holds the search letter for letter: whole letters are best, then a letter that goes on with a vowel, then one that goes on with a foot.
// A foot is not its consonant: រ is not found in ព្រះ, unless the search itself asks for a foot
const held = (r, t) => { let best = null; for (let i = r ? t.indexOf(r) : -1; i >= 0; i = t.indexOf(r, i + 1)) { if (t[i - 1] === '្') continue; const c = t[i + r.length] || '', far = c === '្' ? .1 : MARK.test(c) ? .05 : 0; if (!best || far < best[0]) best = [far, i, i + r.length]; if (!far) break } return best };
const near = (r, t) => { const x = held(r, t); return x ? [x[0] * r.length, x[1], x[2]] : apart(r, t) };
const raw = s => now(s.normalize('NFC')).replace(/[^ក-៓០-៩]/g, ''), FAR = .5, NEAR = .2;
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
    this.raw = this.wins.map(w => w.s.map(x => raw(x.t)).join('')); this.whole = leaves.map(l => (l.lines || []).map(r => r.map(x => raw(x.t)).join('')));
    this.index = new Abugida.Index(this.wins.map(w => w.s.map(x => now(x.t)).join('')), 'km', 'ours');
  }
  // leaves whose title holds the search, best first
  named(text) {
    const q = fold(text); if (!q) return [];
    return this.titles.map((t, leaf) => [inside(q, t)[0], leaf]).filter(x => x[0] <= Math.floor(q.length * this.most)).sort((a, b) => a[0] - b[0]).map(x => x[1]);
  }
  // how many times a leaf holds the exact spelling
  times(leaf, text) { const r = raw(text); let n = 0; if (r) for (const t of this.whole[leaf]) for (let i = t.indexOf(r); i >= 0; i = t.indexOf(r, i + r.length)) n += t[i - 1] !== '្'; return n; }
  // [{leaf, score, mistakes, at: [[line, syllable], ...]}], best first
  search(text) {
    const q = fold(text), r = raw(text); if (!q || !r || !this.wins.length) return [];
    // the engine finds the likely places; places that hold the exact spelling are always looked at too, however short the search is
    const ids = new Set(this.index.search(now(text), 1000)), top = Math.max(1e-9, ...this.index.scores.values()), hits = []; this.raw.forEach((t, i) => { if (held(r, t)) ids.add(i) });
    for (const i of ids) {
      const w = this.wins[i], t = w.s.map(x => x.f).join(''), own = w.s.flatMap((x, k) => [...raw(x.t)].map(() => k));
      const d = this.raw[i].includes(r) ? 0 : inside(q, t)[0]; if (d > Math.floor(q.length * this.most)) continue;
      const [far, a, b] = near(r, this.raw[i]), off = far / r.length; if (off >= FAR || b <= a) continue;
      const at = w.s.slice(own[a], own[b - 1] + 1).map(x => [x.line, x.at]);
      hits.push({leaf: w.leaf, mistakes: d, off, same: !d && off <= NEAR, score: (this.index.scores.get(i) || 0) / top + 2 * (1 - d / q.length), at});
    }
    hits.sort((x, y) => y.same - x.same || x.off - y.off || y.score - x.score); // the same spelling first
    const seen = new Set();
    return hits.filter(h => { const k = h.at.map(a => h.leaf + ':' + a); if (k.some(x => seen.has(x))) return false; k.forEach(x => seen.add(x)); return true; });
  }
}
// The catalogue: titles in Khmer, in Latin letters or in English, with a few mistakes allowed
const latin = s => s.normalize('NFD').toLowerCase().replace(/ø|œ/g, 'o').replace(/[^a-z]/g, '');
// English words worth looking for, without accents; a plural also finds the word itself
const STOP = new Set('a an and are as at be been but by did do for from had has have he her hers him his if in into is it its me my no not of off on or our out she so than that the their them then there these they this those to too up us was we were what when which who will with would you your'.split(' '));
const bare = s => s.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase().replace(/ø|œ/g, 'o'), english = s => (bare(s).match(/[a-z]{2,}/g) || []).filter(w => !STOP.has(w)).map(w => w.length > 4 && w.endsWith('s') && !w.endsWith('ss') ? w.slice(0, -1) : w);
// The translated pages, by word. get(three letters) gives one small part of the list made by library/make_english.py, or null
class Pages {
  constructor(get) { this.get = get; this.parts = new Map() }
  part(k) { if (!this.parts.has(k)) this.parts.set(k, this.get(k).catch(() => { this.parts.delete(k); return null })); return this.parts.get(k) }
  // [{leaf, page, pages}]: manuscripts with a page that holds every word, those with the most such pages first
  async search(text) {
    const words = [...new Set(english(text))]; if (!words.length) return []; let all = null;
    for (const d of await Promise.all(words.map(w => this.part(w.slice(0, 3)).then(p => [w, p || {}])))) {
      const [w, part] = d, mine = new Map(); for (const x in part) if (x === w || w.length > 2 && x.startsWith(w)) for (const [leaf, ...ps] of part[x]) { const at = mine.get(leaf) || mine.set(leaf, new Map()).get(leaf), whole = x === w || x === w + 's' ? 1 : 0; ps.forEach(p => at.set(p, Math.max(at.get(p) || 0, whole))) }
      if (!all) all = mine; else for (const [leaf, ps] of all) { const own = mine.get(leaf); for (const [p, n] of ps) own?.has(p) ? ps.set(p, n + own.get(p)) : ps.delete(p); if (!ps.size) all.delete(leaf) }
    }
    return [...all].map(([leaf, ps]) => { const top = Math.max(...ps.values()), good = [...ps].filter(x => x[1] === top).map(x => x[0]).sort((a, b) => a - b); return {leaf, page: good[0], pages: ps.size, top, same: true, off: 0} }).sort((a, b) => b.top - a.top || b.pages - a.pages);
  }
}
class Titles {
  constructor(list, most = .25) { this.most = most; this.km = list.map(e => e.km.map(raw)); this.sound = list.map(e => e.km.map(fold)); this.la = list.map(e => e.la.map(latin)); this.en = list.map(e => e.en ? latin(e.en) : ''); this.words = list.map(e => english(e.en || ''));
    this.own = []; const names = []; this.km.forEach((ns, at) => ns.forEach(n => { names.push(n); this.own.push(at) })); this.index = new Abugida.Index(names, 'km', 'ours'); }
  // [{at, off, mistakes, same, lead}], best first, and titles that begin with the search before titles that hold it further on: the engine finds titles spelled much like the search, then the closest spelling goes first
  search(text) {
    const byExtra = (names, n) => Math.min(99, ...names.map(t => Math.abs(t.length - n))), best = hits => hits.sort((a, b) => b.same - a.same || a.lead - b.lead || a.off - b.off || a.extra - b.extra);
    if (!/[ក-៿]/.test(text)) { const q = latin(text), hits = [], asked = english(text); if (q.length < 2) return hits;
      // an English name holds the search when every word of it begins a word of the name; misspelled, only a longer search finds it: one letter off, "king" is in far too many names
      this.la.forEach((names, at) => { const own = asked.length && asked.every(w => this.words[at].some(x => x.startsWith(w))), mistakes = Math.min(99, ...names.map(t => inside(q, t)[0]), asked.length && q.length > 5 && this.en[at] ? Math.max(1, inside(q, this.en[at])[0]) : 99);
        if (own || mistakes <= Math.floor(q.length * this.most)) hits.push({at, mistakes: own ? 0 : mistakes, off: own ? 0 : mistakes / q.length, same: own || !mistakes, lead: [...names, this.en[at]].some(t => t.startsWith(q)) ? 0 : 1, extra: byExtra([...names, this.en[at]], q.length)}) }); return best(hits) }
    const r = raw(text), q = fold(text), found = new Set(); if (!r) return [];
    this.km.forEach((ns, at) => { if (ns.some(t => t.includes(r)) || q && this.sound[at].some(t => t.includes(q))) found.add(at) });
    // the exact spelling comes first. After that a short search goes by the letters, a longer one by the engine, which knows misspelled words better
    const rank = new Map(); this.index.search(r, 40).forEach((i, n) => { const at = this.own[i]; found.add(at); if (!rank.has(at)) rank.set(at, n) }); const hits = [], short = r.length < 5;
    for (const at of found) { const off = Math.min(99, ...this.km[at].map(t => near(r, t)[0])) / r.length, n = rank.get(at) ?? 99, same = off <= NEAR;
      if (off < FAR || !short && n < 10 && off < .75) hits.push({at, mistakes: +!same, off: same || short ? off : 1 + n / 100, same, lead: Math.min(1, ...this.km[at].filter(t => t.startsWith(r)).map(t => held(r, t.slice(0, r.length + 1))[0])), extra: byExtra(this.km[at], r.length)}) }
    return best(hits);
  }
}
globalThis.Leaves = Leaves; globalThis.Titles = Titles; globalThis.Pages = Pages; globalThis.english = english; globalThis.bare = bare; globalThis.tidy = tidy;
})();
