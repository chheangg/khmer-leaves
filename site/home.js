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
// four books to begin with: each is three of its own leaves, which slide past as the row is turned
// who stands behind the leaves on the home page: [where the picture is from, who took it, what it shows]. All from Wikimedia Commons; cut out or cropped
const WHO = {
 "1FEMC037360": [
  "https://commons.wikimedia.org/wiki/File:Angkor_Wat_-_071_Heaven_and_Hell_(8580575871).jpg",
  "Photo Dharma, CC BY 2.0",
  {
   "en": "The underworld, carved at Angkor Wat",
   "km": "ឋាននរក រូបចម្លាក់នៅប្រាសាទអង្គរវត្ត"
  }
 ],
 "1FEMC035693": [
  "https://commons.wikimedia.org/wiki/File:Garuda_(Koh_Ker_style).jpg",
  "AKS.9955, CC BY-SA 4.0",
  {
   "en": "A garuda carved in the 10th century, National Museum of Cambodia",
   "km": "រូបចម្លាក់គ្រុឌ សតវត្សទី ១០ នៅសារមន្ទីរជាតិកម្ពុជា"
  }
 ],
 "1FEMC030841": [
  "https://commons.wikimedia.org/wiki/File:Un_groupe_de_danseuses_-_A36050.jpg",
  "Léon Busy, CC0",
  {
   "en": "Dancers at Angkor Wat in 1921, one of them as a giant",
   "km": "អ្នករាំនៅប្រាសាទអង្គរវត្ត ឆ្នាំ ១៩២១ ម្នាក់ដើរតួជាយក្ស"
  }
 ],
 "1FEMC033202": [
  "https://commons.wikimedia.org/wiki/File:Angkor_Wat-Sued-Galerie-Weltgericht-18-2007-gje.jpg",
  "Gerd Eichmann, CC BY-SA 4.0",
  {
   "en": "Yama, judge of the dead, carved at Angkor Wat",
   "km": "យមរាជ រូបចម្លាក់នៅប្រាសាទអង្គរវត្ត"
  }
 ]
};
const reel = $('reel'), PICKED = Object.keys(WORDS.km.picks); let at = 0;
reel.append(...PICKED.map((no, i) => { const li = el('li'), who = el('img', {'1FEMC035693': 'who', '1FEMC030841': 'who scene far'}[no] || 'who scene'), pile = el('a', 'pile'), t = el('div', 'tell'); pile.tabIndex = -1; pile.ariaHidden = true; pile.append(...[2, 1, 0].map(n => { const im = el('img'); im.src = `picks/${no}-${n}.webp`; im.alt = ''; im.loading = i ? 'lazy' : 'eager'; im.style.setProperty('--n', n); return im }));
  const acts = el('div', 'acts'); acts.append(el('a', 'open'), el('a', 'more')); t.append(el('h3'), el('p'), acts, el('a', 'from')); who.src = `picks/${no}-who.webp`; who.alt = ''; who.loading = i ? 'lazy' : 'eager'; li.append(who, pile, t); return li }));
const wide = () => reel.children[1].offsetLeft - reel.children[0].offsetLeft, turnPick = n => reel.scrollTo({left: Math.max(0, Math.min(PICKED.length - 1, n)) * wide(), behavior: still ? 'auto' : 'smooth'});
const mark = () => { const x = reel.scrollLeft / wide(); at = Math.round(x); if (!still) [...reel.children].forEach((li, i) => { li.style.setProperty('--off', (i - x).toFixed(3)); li.style.setProperty('--see', Math.max(0, Math.min(1, (1 + i - x) * 4)).toFixed(2)) }); [...$('index').children].forEach((li, i) => li.firstChild.setAttribute('aria-current', i === at)); [...reel.children].forEach((li, i) => li.inert = i !== at); $('back1').disabled = !at; $('next1').disabled = at === PICKED.length - 1 };
reel.addEventListener('scroll', () => requestAnimationFrame(mark), {passive: true}); addEventListener('resize', mark); $('back1').onclick = () => { play(false); turnPick(at - 1) }; $('next1').onclick = () => { play(false); turnPick(at + 1) };
// the row turns by itself every 7 seconds while it is in sight and nobody is pointing at it, reading in it or holding it; taking hold of it stops it
let playing = !still, insight = false, held = false, clock = 0; const row = document.querySelector('.picks'), STAY = 7000;
const run = () => { clearTimeout(clock); const on = playing && insight && !held && !document.hidden; row.classList.toggle('playing', on); if (on) clock = setTimeout(() => { turnPick(at === PICKED.length - 1 ? 0 : at + 1); run() }, STAY) };
const play = on => { playing = on; $('play').ariaLabel = $('play').title = WORDS[lang][on ? 'pick_pause' : 'pick_play']; $('play').querySelector('path').setAttribute('d', on ? 'M9 6v12M15 6v12' : 'M8 5.5v13l10-6.5z'); run() };
$('play').onclick = () => { held = false; play(!playing) }; reel.addEventListener('touchstart', () => play(false), {passive: true}); reel.addEventListener('wheel', x => { if (Math.abs(x.deltaX) > Math.abs(x.deltaY)) play(false) }, {passive: true});
reel.onpointerenter = x => { if (x.pointerType === 'mouse') { held = true; run() } }; reel.onpointerleave = () => { held = false; run() }; reel.onfocusin = x => { if (x.target.matches(':focus-visible')) play(false) }; document.addEventListener('visibilitychange', run);
new IntersectionObserver(([x]) => { insight = x.isIntersecting; run() }, {threshold: .5}).observe(row);
reel.onkeydown = e => { const d = {ArrowRight: 1, ArrowLeft: -1}[e.key]; if (d) { e.preventDefault(); play(false); turnPick(at + d) } };
let visits = 0;
start(() => {
  PICKED.forEach((no, i) => { const [name, more, words] = W.picks[no], li = reel.children[i], [, pile, t] = li.children, to = link('read.html', {b: no}); pile.href = to; const h = t.children[0]; h.replaceChildren(name); h.lang = lang; if (more) h.append(el('span', '', more)); t.children[1].textContent = words.replaceAll(' ។', '\u00a0។');  const l = LEAVES.find(l => l.no === no); const [begin, about] = t.children[2].children; begin.textContent = W.begin; begin.href = link('read.html', {b: no, p: Math.min(l.p, l.r?.[0] ?? l.p)}); about.href = to; about.textContent = W.aboutbook; const [src, by, shows] = WHO[no], f = t.children[3]; f.href = src; f.textContent = `${shows[lang]}${lang === 'km' ? '\u00a0។' : '.'} ${W.cropped} ${by}` });
  $('index').replaceChildren(...PICKED.map((no, i) => { const li = el('li'), b = el('button', '', W.picks[no][0]); b.type = 'button'; b.onclick = () => { play(false); turnPick(i) }; li.append(b); return li })); mark(); play(playing);
  $('wall').replaceChildren(...LEAVES.slice(0, 11).map((l, i) => { const li = el('li'), a = el('a'), im = el('img'), b = el('b', '', l.title); a.href = link('read.html', {b: l.no}); im.src = i ? l.small : l.img; im.alt = ''; im.width = l.w; im.height = l.h; im.loading = i < 3 ? 'eager' : 'lazy'; b.lang = 'km';
    a.append(im, b, el('span', '', lang === 'en' ? l.en || l.la : l.la)); a.onclick = () => { im.style.viewTransitionName = 'leaf' }; li.append(a); return arrive(li, i % 2) }));
  const long = LEAVES.filter(l => l.of), sum = String(long.reduce((a, l) => a + l.of, 0)).replace(/\B(?=(\d{3})+$)/, lang === 'km' ? '\u00a0' : ','); const read = long.reduce((a, l) => a + pagesRead(l), 0); $('why2').textContent = W.why2(num(read), num(sum));
  if (visits) { $('visits').textContent = W.visits(num(visits)); $('visits').hidden = false }
  $('all').textContent = W.allleaves(num(LEAVES.length)); $('all').hidden = LEAVES.length < 12; $('all').href = link('search.html', {kind: 'photo'});
  $('groups').replaceChildren(...GROUPS.map(([g, ks], i) => { const s = el('section'), t = el('div', 'stack'), ul = el('ul'); t.append(arrive(bundle(all([g, ks]) / most * (innerWidth > 900 ? 190 : 70)), i));
    ul.append(...ks.map(k => { const li = el('li'), a = el('a', '', kindName(k)); a.href = link('search.html', {kind: k}); a.append(el('small', '', num(kinds.get(k).n))); if (about(k)) a.title = about(k); li.append(a); return li })); s.append(t, el('h3', '', W.groups[g]), ul); return s })) });
if (COUNTER) fetch(`https://${COUNTER}.goatcounter.com/counter/TOTAL.json`).then(r => r.json()).then(r => { visits = String(r.count).replace(/\D/g, ''); $('visits').textContent = W.visits(num(visits)); $('visits').hidden = false }).catch(() => { });
