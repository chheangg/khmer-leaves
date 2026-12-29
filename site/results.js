// Results: a plain list, best first. Copies of one title stand together, and leaves we have a photo of show it.
const same = new Map(); TITLES.forEach(e => { const t = short(e), k = e.kind[0] + '|' + t; same.has(k) ? same.get(k).copies.push(e) : same.set(k, {...e, copies: [e]}) });
const BOOKS = [...same.values()], names = new Titles(BOOKS), leafNames = new Titles(LEAVES.map(l => ({km: [l.title], la: l.la ? [l.la] : [], en: l.en}))), find = new Leaves(LEAVES);
let kind = kinds.has(params.get('kind')) ? params.get('kind') : '*', shown = 20; $('q').value = params.get('q') || '';
function short(e) { return (e.km[0] || e.la[0]).trim() }
const around = bs => [Math.min(...bs.map(b => b[0])), Math.min(...bs.map(b => b[1])), Math.max(...bs.map(b => b[2])), Math.max(...bs.map(b => b[3]))];
function book(h, q) { const e = BOOKS[h.at], li = el('li'), d = el('div'), a = el('a', 'name'), p = el('p', 'more'), to = c => link('read.html', {m: key(c)}); a.href = to(e.copies[0]);
  if (e.km[0]) { a.lang = 'km'; a.append(marked(e.km[0], q)) } else a.append(e.la[0]); d.append(el('p', 'path', kindName(e.kind[0])), a);
  if (lang === 'en' && e.en) p.append(el('span', '', e.en)); if (e.km[0] && e.la[0]) p.append(el('i', '', e.la[0]));
  const no = e.copies.filter(c => c.no); if (no.length) { const s = el('span', '', W.no + ' '); no.forEach((c, i) => { const n = el('a', '', num(c.no)); n.href = to(c); s.append(i ? ', ' : '', n) }); p.append(s) }
  d.append(p); li.append(d, bundle(size(e.copies[0]) / 18)); return li }
function leafRow(l, q, h) { const li = el('li'), d = el('div'), a = el('a', 'name'), pic = el('a', 'pic'), to = {b: l.no}; let line = h && h.at[0][0], mine = h && h.at.filter(x => x[0] === line).map(x => x[1]);
  if (h) { const c = l.cut[line], p = c.findLastIndex(x => x <= mine[0]); to.at = line + ':' + p }
  a.href = pic.href = link('read.html', to); a.lang = 'km'; a.append(marked(l.title, h ? '' : q)); d.append(el('p', 'path', h ? `${W.inleaf}, ${W.line(num(line + 1))}` : W.photo), a);
  if (h) { const r = l.lines[line], from = Math.max(0, mine[0] - 7), t = el('p', 'found'); t.lang = 'km'; r.slice(from, mine.at(-1) + 8).forEach((s, i) => t.append(mine.includes(from + i) ? el('mark', '', s.t) : s.t)); d.append(t);
    const b = around(mine.map(k => r[k].box)), w = 344, k = w / Math.max(b[2] - b[0] + 160, 620), x = Math.max(0, (b[0] + b[2]) / 2 - w / k / 2), cy = (b[1] + b[3]) / 2, high = (b[3] - b[1] + 24) * k, m = el('i', 'box');
    pic.classList.add('crop'); pic.style.cssText = `height:${high}px;background:url(${l.img}) ${-x * k}px ${-(cy * k - high / 2)}px/${l.w * k}px`; m.style.cssText = `left:${(b[0] - x) * k - 3}px;top:3px;width:${(b[2] - b[0]) * k + 6}px;height:${high - 6}px`; pic.append(m) }
  else { const p = el('p', 'more'); if (lang === 'en') p.append(el('span', '', l.en)); if (l.la) p.append(el('i', '', l.la)); d.append(p); const im = el('img'); im.src = l.small; im.alt = ''; pic.append(im) }
  li.append(d, pic); return li }
function list() {
  const q = $('q').value.trim(), all = q ? names.search(q) : BOOKS.map((_, at) => ({at, mistakes: 0})), hits = all.filter(h => kind === '*' || BOOKS[h.at].kind[0] === kind), any = kind === '*';
  const ln = !any ? [] : q ? leafNames.search(q) : LEAVES.map((_, at) => ({at, mistakes: 0})), inside = q && any ? find.search(q).slice(0, 10) : [];
  const rows = [...ln.map(h => [h.mistakes, () => leafRow(LEAVES[h.at], q)]), ...hits.map(h => [h.mistakes, () => book(h, q)]), ...inside.map(h => [h.mistakes, () => leafRow(LEAVES[h.leaf], q, h)])], good = rows.filter(r => !r[0]), near = rows.filter(r => r[0]), sorted = [...good, ...near];
  const count = new Map(); all.forEach(h => { const k = BOOKS[h.at].kind[0]; count.set(k, (count.get(k) || 0) + 1) });
  $('tabs').replaceChildren(...['*', ...order].filter(k => k === '*' || count.get(k) || k === kind).map(k => { const b = el('button', '', kindName(k)); b.type = 'button'; if (k !== '*') b.append(' ' + num(count.get(k) || 0)); b.ariaPressed = k === kind; b.onclick = () => { kind = k; shown = 20; list(); scrollTo(0, 0) }; return b }));
  $('count').textContent = sorted.length ? W.found(num(1), num(Math.min(shown, sorted.length)), num(sorted.length)) : W.nothing; $('about').textContent = q ? '' : about(kind);
  const li = sorted.slice(0, shown).map(r => r[1]()); if (near.length && good.length < shown) li.splice(good.length, 0, el('li', 'split', W.near));
  $('list').replaceChildren(...li); $('more').hidden = sorted.length <= shown; document.title = (q || kindName(kind)) + ' · Khmer leaves'; history.replaceState(null, '', link('search.html', {q, kind: any ? '' : kind})) }
$('q').oninput = () => { shown = 20; list() }; $('find').onsubmit = e => { e.preventDefault(); $('q').blur(); list() }; $('more').onclick = () => { shown += 40; list() }; start(list);
