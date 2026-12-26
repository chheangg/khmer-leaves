// If a reader (AI or person) gets some letters wrong, can search still find the word?
// node test/noise.mjs path/to/docs.tsv   (id <tab> Khmer text; the text is not stored in this repository)
import fs from 'node:fs'; import '../docs/engine.js';
const {Index, METHODS} = Abugida, LEAVES = 1000, SIZE = 300, WIN = 32, QUERIES = 300;
let seed = 7; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648, pick = a => a[Math.floor(rnd() * a.length)];
const khmer = s => (s.match(/[\u1780-\u17d3\u17dd]+/g) || []).join(' ');
const leaves = []; for (const l of fs.readFileSync(process.argv[2], 'utf8').split('\n')) { const t = khmer(l); if (t.length >= SIZE + 100) leaves.push(t.slice(50, 50 + SIZE)); if (leaves.length === LEAVES) break; }
const abc = [...new Set(leaves.join('').replaceAll(' ', ''))];
// three equal kinds of mistake: wrong letter, missing letter, extra letter
const spoil = (t, p) => [...t].map(c => c === ' ' || rnd() >= p ? c : [pick(abc), '', c + pick(abc)][Math.floor(rnd() * 3)]).join('');
const segm = new Intl.Segmenter('km', {granularity: 'word'}), qs = []; let tries = 0;
while (qs.length < QUERIES && tries++ < 50000) { const i = Math.floor(rnd() * leaves.length), w = [...segm.segment(leaves[i])].slice(1, -1).filter(x => x.isWordLike && x.segment.length >= 5 && x.segment.length <= 14).map(x => x.segment);
  if (!w.length) continue; const q = pick(w); if (leaves.filter(t => t.includes(q)).length === 1 && !qs.some(x => x[0] === q)) qs.push([q, i]); }
const windows = t => { const o = []; for (let i = 0; i < t.length; i += WIN / 2) o.push(t.slice(i, i + WIN)); return o; };
console.log(`${leaves.length} passages of ${SIZE} letters, ${qs.length} words that occur in exactly one passage\nletters wrong | exact match | word splitter | 2-letter pieces | this engine   (found in first 10 / first)`);
for (const p of [0, .04, .1, .2, .3]) { const noisy = leaves.map(t => spoil(t, p)), docs = [], own = []; noisy.forEach((t, i) => windows(t).forEach(w => { docs.push(w); own.push(i); }));
  const row = [], exact = qs.filter(([q, i]) => noisy[i].includes(q)).length; row.push(`${(100 * exact / qs.length).toFixed(0)}`);
  for (const m of ['words', 'letters', 'ours']) { const x = new Index(docs, 'km', m); let f = 0, one = 0; for (const [q, i] of qs) { const r = [...new Set(x.search(q, 60).map(d => own[d]))].slice(0, 10); f += r.includes(i); one += r[0] === i; } row.push(`${(100 * f / qs.length).toFixed(0)} / ${(100 * one / qs.length).toFixed(0)}`); }
  console.log(`${(p * 100).toFixed(0).padStart(3)}% | ${row.join(' | ')}`); }
