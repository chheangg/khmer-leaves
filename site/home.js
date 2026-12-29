// Home: the opened bundle, the leaves on the wall, and the shelf of kinds
const GROUPS = [['buddhism', ['sutta', 'vinaya', 'abhidhamma', 'anisang', 'jataka', 'kammatthan', 'vessantara', 'buddha-life', 'chant']], ['literature', ['tale', 'chbab', 'lboek', 'reamker']], ['learning', ['grammar', 'cosmology', 'chronicle']], ['manuals', ['magic', 'manual', 'medicine', 'other']]];
GROUPS.forEach(g => g[1] = g[1].filter(k => kinds.has(k)).sort((a, b) => (a === 'other') - (b === 'other') || kinds.get(b).n - kinds.get(a).n)); const all = g => g[1].reduce((a, k) => a + (k === 'other' ? 0 : kinds.get(k).n), 0), most = Math.max(...GROUPS.map(all));
const fan = $('fan'), turn = [9, 7, 5, 8, 1, 6, 2, 4, 0];
fan.append(...turn.map((n, i) => { const im = el('img'); im.src = i === turn.length - 1 ? LEAVES[n].img : LEAVES[n].small; im.alt = ''; im.style.setProperty('--n', turn.length - 1 - i); return im }));
const open = x => fan.style.setProperty('--open', x);
if (still) open(1); else { Promise.all([...fan.children].map(i => i.decode().catch(() => { }))).then(() => requestAnimationFrame(() => open(1)));
  // the bundle follows the hand a little, and closes again as you walk past it
  document.querySelector('.hero').onpointermove = e => { if (e.pointerType === 'mouse') open(.8 + .4 * e.clientX / innerWidth) };
  if (matchMedia('(hover: hover)').matches) addEventListener('scroll', () => { if (scrollY < innerHeight) open(Math.max(.15, 1 - scrollY / 700)) }, {passive: true}) }
let visits = 0;
start(() => {
  $('wall').replaceChildren(...LEAVES.slice(0, 11).map((l, i) => { const li = el('li'), a = el('a'), im = el('img'), b = el('b', '', l.title); a.href = link('read.html', {b: l.no}); im.src = i ? l.small : l.img; im.alt = ''; im.width = l.w; im.height = l.h; im.loading = i < 3 ? 'eager' : 'lazy'; b.lang = 'km';
    a.append(im, b, el('span', '', lang === 'en' ? l.en || l.la : l.la)); a.onclick = () => { im.style.viewTransitionName = 'leaf' }; li.append(a); return arrive(li, i % 2) }));
  const long = LEAVES.filter(l => l.of), sum = String(long.reduce((a, l) => a + l.of, 0)).replace(/\B(?=(\d{3})+$)/, lang === 'km' ? '\u00a0' : ','); const read = long.reduce((a, l) => a + (l.z ? 0 : l.r ? l.r.reduce((n, x, i) => n + (i % 2 ? x + 1 : -x), 0) : 1), 0); $('why2').textContent = W.why2(num(read), num(sum));
  if (visits) { $('visits').textContent = W.visits(num(visits)); $('visits').hidden = false }
  $('all').textContent = W.allleaves(num(LEAVES.length)); $('all').hidden = LEAVES.length < 12; $('all').href = link('search.html', {kind: 'photo'});
  $('groups').replaceChildren(...GROUPS.map(([g, ks], i) => { const s = el('section'), t = el('div', 'stack'), ul = el('ul'); t.append(arrive(bundle(all([g, ks]) / most * (innerWidth > 900 ? 190 : 70)), i));
    ul.append(...ks.map(k => { const li = el('li'), a = el('a', '', kindName(k)); a.href = link('search.html', {kind: k}); a.append(el('small', '', num(kinds.get(k).n))); if (about(k)) a.title = about(k); li.append(a); return li })); s.append(t, el('h3', '', W.groups[g]), ul); return s })) });
if (COUNTER) fetch(`https://${COUNTER}.goatcounter.com/counter/TOTAL.json`).then(r => r.json()).then(r => { visits = String(r.count).replace(/\D/g, ''); $('visits').textContent = W.visits(num(visits)); $('visits').hidden = false }).catch(() => { });
