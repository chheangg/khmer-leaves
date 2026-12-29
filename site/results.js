// Results: a plain list, best first. Copies of one title stand together, and leaves we have a photo of show it.
const same = new Map(); TITLES.forEach(e => { const t = short(e), k = e.kind[0] + '|' + t; same.has(k) ? same.get(k).copies.push(e) : same.set(k, {...e, copies: [e]}) });
const BOOKS = [...same.values()], names = new Titles(BOOKS), leafNames = new Titles(LEAVES.map(l => ({km: [l.title], la: l.la ? [l.la] : [], en: l.en || ''}))), photo = 'photo'; let find = null;
let kind = kinds.has(params.get('kind')) || ['photo', 'bdrc'].includes(params.get('kind')) ? params.get('kind') : '*', shown = 20; $('q').value = params.get('q') || '';
function short(e) { return (e.km[0] || e.la[0]).trim() }
const around = bs => [Math.min(...bs.map(b => b[0])), Math.min(...bs.map(b => b[1])), Math.max(...bs.map(b => b[2])), Math.max(...bs.map(b => b[3]))];
const own = new Set(LEAVES.map(l => l.no)), OTHERS = MORE.map(([t, ...no]) => ({km: [t], la: [], en: '', no: no.filter(n => !own.has(n))})).filter(e => e.no.length), otherNames = new Titles(OTHERS), bdrc = 'bdrc', latinly = q => /[a-z]/i.test(q);
// every row reads the same way: the title, one line about it, and a quiet line saying where it is
const about2 = (d, x, la, small) => { if (x) d.append(el(la ? 'i' : 'p', 'line', x)); if (small) d.append(small) };
function book(h, q) { const e = BOOKS[h.at], li = el('li'), d = el('div'), a = el('a', 'name'), p = el('p', 'path', kindName(e.kind[0])), to = c => link('read.html', {m: key(c)}), en = lang === 'en' && e.en, la = e.km[0] && e.la[0]; a.href = to(e.copies[0]);
  if (e.km[0]) { a.lang = 'km'; a.append(marked(e.km[0], q)) } else a.append(e.la[0]); d.append(a);
  const no = e.copies.filter(c => c.no); if (no.length) { p.append(', ' + W.no + ' '); no.forEach((c, i) => { const n = el('a', '', num(c.no)); n.href = to(c); p.append(i ? ', ' : '', n) }) }
  const useLa = la && (!en || latinly(q)) && (lang === 'en' || latinly(q)); about2(d, useLa ? la : en, useLa, p); li.append(d, bundle(size(e.copies[0]) / 18)); return li }
function other(h, q) { const e = OTHERS[h.at], li = el('li'), d = el('div'), a = el('a', 'name'), go = el('a', 'out', W.atbdrc); a.lang = 'km'; a.append(marked(e.km[0], q)); a.href = go.href = `https://library.bdrc.io/show/bdr:W${e.no[0]}`; a.rel = go.rel = 'noopener'; d.append(a, el('p', 'path', W.copies(num(e.no.length), e.no.length))); li.append(d, go); return li }
function leafRow(l, q, h) { const li = el('li'), d = el('div'), a = el('a', 'name'), pic = el('a', 'pic'), to = {b: l.no}; let line = h && h.at[0][0], mine = h && h.at.filter(x => x[0] === line).map(x => x[1]);
  a.href = pic.href = link('read.html', to); a.lang = 'km'; a.append(marked(l.title, h ? '' : q)); d.append(a);
  if (h) { const r = l.lines[line], from = Math.max(0, mine[0] - 7), t = el('p', 'found'); t.lang = 'km'; r.slice(from, mine.at(-1) + 8).forEach((s, i) => t.append(mine.includes(from + i) ? el('mark', '', s.t) : s.t)); d.append(t, el('p', 'path', `${W.inleaf}, ${W.line(num(line + 1))}${h.times > 1 ? ', ' + W.times(num(h.times)) : ''}`));
    full(l).then(() => { const r = l.lines[line], p = l.cut[line].findLastIndex(x => x <= mine[0]); a.href = pic.href = link('read.html', {...to, at: line + ':' + p}); const b = around(mine.map(k => r[k].box)), w = 344, k = w / Math.max(b[2] - b[0] + 160, 620), x = Math.max(0, (b[0] + b[2]) / 2 - w / k / 2), cy = (b[1] + b[3]) / 2, high = (b[3] - b[1] + 24) * k, m = el('i', 'box');
    pic.classList.add('crop'); pic.style.cssText = `height:${high}px;background:url(${l.img}) ${-x * k}px ${-(cy * k - high / 2)}px/${l.w * k}px`; m.style.cssText = `left:${(b[0] - x) * k - 3}px;top:3px;width:${(b[2] - b[0]) * k + 6}px;height:${high - 6}px`; pic.append(m) }) }
  else { const en = lang === 'en' && l.en; about2(d, en || (lang === 'en' ? l.la : ''), !en); const im = el('img'); im.src = l.small; im.alt = ''; im.loading = 'lazy'; im.width = l.w; im.height = l.h; pic.append(im) }
  li.append(d, pic); return li }
// one row for a leaf, at its best place
const byLeaf = (hits, q) => { const m = new Map(); hits.forEach(h => { if (!m.has(h.leaf)) m.set(h.leaf, {...h, times: find.times(h.leaf, q)}) }); return [...m.values()] };
const name = k => k === photo ? W.photo : k === bdrc ? W.more_titles : kindName(k);
function list() {
  const q = $('q').value.trim(), all = q ? names.search(q) : BOOKS.map((_, at) => ({at, off: 0, same: true})), hits = all.filter(h => kind === '*' || BOOKS[h.at].kind[0] === kind), any = kind === '*', pics = any || kind === photo;
  const ln = !pics ? [] : q ? leafNames.search(q) : LEAVES.map((_, at) => ({at, off: 0, same: true})), inside = q && pics && find ? byLeaf(find.search(q), q) : [], far = q ? otherNames.search(q) : OTHERS.map((_, at) => ({at, off: 0, same: true})), others = any && q || kind === bdrc ? far : [];
  const rows = [...ln.map(h => [h, () => leafRow(LEAVES[h.at], q)]), ...hits.map(h => [h, () => book(h, q)]), ...inside.map(h => [h, () => leafRow(LEAVES[h.leaf], q, h)]), ...others.map(h => [h, () => other(h, q)])], closest = (a, b) => a[0].off - b[0].off, good = rows.filter(r => r[0].same).sort(closest), near = rows.filter(r => !r[0].same).sort(closest), sorted = [...good, ...near];
  const count = new Map(); all.forEach(h => { const k = BOOKS[h.at].kind[0]; count.set(k, (count.get(k) || 0) + 1) });
  $('tabs').replaceChildren(...['*', photo, ...order, bdrc].filter(k => k === '*' || k === photo || k === bdrc && far.length || count.get(k) || k === kind).map(k => { const b = el('button', '', name(k)); b.type = 'button'; if (k !== '*' && k !== photo) b.append(' ' + num(k === bdrc ? far.length : count.get(k) || 0)); b.ariaPressed = k === kind; b.onclick = () => { kind = k; shown = 20; list(); scrollTo(0, 0) }; return b }));
  $('count').textContent = sorted.length ? W.found(num(1), num(Math.min(shown, sorted.length)), num(sorted.length)) : W.nothing; $('about').textContent = q ? '' : kind === photo || kind === bdrc ? '' : about(kind);
  const li = sorted.slice(0, shown).map(r => r[1]()); if (near.length && good.length < shown) li.splice(good.length, 0, el('li', 'split', W.near));
  $('list').replaceChildren(...li); $('more').hidden = sorted.length <= shown; document.title = (q || name(kind)) + ' · Khmer leaves'; history.replaceState(null, '', link('search.html', {q, kind: any ? '' : kind})) }
let wait; $('q').oninput = () => { clearTimeout(wait); wait = setTimeout(() => { shown = 20; list() }, 160) }; $('find').onsubmit = e => { e.preventDefault(); $('q').blur(); list() }; $('more').onclick = () => { shown += 40; list() }; start(list);
fetch('text/all.json').then(r => r.json()).then(t => { t.forEach((lines, i) => LEAVES[i].lines ??= lines.map(x => x.split('|').map(t => ({t})))); find = new Leaves(LEAVES); if ($('q').value.trim()) list() }).catch(() => { });
