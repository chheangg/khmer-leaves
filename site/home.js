// Home: the opened bundle, the leaves on the wall, and the shelf of kinds
const GROUPS = [['buddhism', ['Philosophy', 'Anisang', 'Jātaka', 'Pali', 'Sūtra', 'Religious stories', 'Vinaya (Discipline)', 'Texts for meditation', 'Abhidharma', 'Biographies']], ['literature', ['Classic novels', 'Traditional accounts', 'Moral stories']], ['law', ['Codes of conduct', 'Ancient codes', 'Proverbs']], ['other', []]];
GROUPS[3][1] = order.filter(k => !GROUPS.some(g => g[1].includes(k))); GROUPS.forEach(g => g[1] = g[1].filter(k => kinds.has(k)).sort((a, b) => kinds.get(b).n - kinds.get(a).n));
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
  const long = LEAVES.filter(l => l.of), sum = String(long.reduce((a, l) => a + l.of, 0)).replace(/\B(?=(\d{3})+$)/, lang === 'km' ? '\u00a0' : ','); $('why2').textContent = W.why2(num(long.length), num(sum));
  if (visits) { $('visits').textContent = W.visits(num(visits)); $('visits').hidden = false }
  $('all').textContent = W.allleaves(num(LEAVES.length)); $('all').hidden = LEAVES.length < 12; $('all').href = link('search.html', {kind: 'photo'});
  $('shelf').hidden = !kinds.size; $('groups').replaceChildren(...GROUPS.map(([g, ks], i) => { const s = el('section'), t = el('div', 'stack'), ul = el('ul'); t.append(arrive(bundle(ks.reduce((a, k) => a + kinds.get(k).n, 0) / (innerWidth > 900 ? 2 : 5)), i));
    ul.append(...ks.map(k => { const li = el('li'), a = el('a', '', kindName(k)); a.href = link('search.html', {kind: k}); a.append(el('small', '', num(kinds.get(k).n))); if (about(k)) a.title = about(k); li.append(a); return li })); s.append(t, el('h3', '', W.groups[g]), ul); return s })) });
if (COUNTER) fetch(`https://${COUNTER}.goatcounter.com/counter/TOTAL.json`).then(r => r.json()).then(r => { visits = String(r.count).replace(/\D/g, ''); $('visits').textContent = W.visits(num(visits)); $('visits').hidden = false }).catch(() => { });
