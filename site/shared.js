// Used by all three pages: language, small helpers, and links
const $ = i => document.getElementById(i), el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x) e.textContent = x; return e };
const params = new URLSearchParams(location.search), still = matchMedia('(prefers-reduced-motion: reduce)').matches;
// a link may ask for a language (?lang=en); it is then kept, like a press on the button
if (['km', 'en'].includes(params.get('lang'))) try { localStorage.lang = params.get('lang') } catch { }
let lang = (params.get('lang') || (() => { try { return localStorage.lang } catch { } })()) === 'en' ? 'en' : 'km', W = WORDS[lang];
// what search engines and link previews see: title, words, and the address of this page in each language
const SITE = 'https://chheangg.github.io/khmer-leaves/', NAME = {km: 'សាស្ត្រាស្លឹករឹត', en: 'Khmer leaves'};
function head(title, words, page = '', o = {}, hidden = false) { const at = lang => SITE + link(page, lang === 'en' ? {...o, lang} : o), put = (sel, tag, set) => { const e = document.head.querySelector(sel) || document.head.appendChild(document.createElement(tag)); Object.entries(set).forEach(([k, v]) => e.setAttribute(k, v)) };
  document.title = title; const t = (words || '').trim(), end = t.length > 300 ? t.lastIndexOf(' ', 300) : t.length, d = t.slice(0, end) + (end < t.length ? ' …' : '');
  if (d) { put('meta[name=description]', 'meta', {name: 'description', content: d}); put('meta[property="og:description"]', 'meta', {property: 'og:description', content: d}) } put('meta[property="og:title"]', 'meta', {property: 'og:title', content: title}); put('meta[property="og:url"]', 'meta', {property: 'og:url', content: at(lang)});
  put('link[rel=canonical]', 'link', {rel: 'canonical', href: at(lang)}); for (const [h, l] of [['km', 'km'], ['en', 'en'], ['x-default', 'km']]) put(`link[hreflang="${h}"]`, 'link', {rel: 'alternate', hreflang: h, href: at(l)}); put('meta[name=robots]', 'meta', {name: 'robots', content: hidden ? 'noindex,follow' : 'index,follow,max-image-preview:large'}) }
const num = n => lang === 'km' ? String(n).replace(/\d/g, d => '០១២៣៤៥៦៧៨៩'[d]) : String(n);
const size = e => e.parts.reduce((a, p) => a + p[2], 0), key = e => e.no || e.parts[0][1].split('.').pop();
const kinds = new Map(SHELF.filter(k => k[3]).map(([k, en, km, n]) => [k, {en, km, n}])), kindAt = c => SHELF[c.charCodeAt() - 97][0], order = [...kinds.keys()];
// each publish gives its files a new address (see pages.yml), so a browser never mixes an old file with a new one
const V = new URL(document.currentScript.src).search;
// how many pages of a manuscript have text
const pagesRead = l => (l.r || []).reduce((n, x, i) => n + (i % 2 ? x + 1 : -x), 0) + (l.r?.some((a, i) => i % 2 === 0 && l.p >= a && l.p <= l.r[i + 1]) || l.z ? 0 : 1);
const pagesEnglish = l => l.t ? l.t.reduce((n, x, i) => n + (i % 2 ? x + 1 : -x), 0) : l.e ? 1 : 0;
// what a manuscript is: its own overview where we know the work, else what its subject is. [name, words, page to read more]
const whatIs = (work, kind) => { const w = work && works.all[work - 1]; return [w ? w[0] : '', w && (lang === 'en' ? w[1] : w[2]) || about(kind), w ? lang === 'en' ? w[3] && 'https://en.wikipedia.org/wiki/' + encodeURIComponent(w[3].replaceAll(' ', '_')) : w[4] && 'https://km.wikipedia.org/wiki/' + encodeURIComponent(w[4].replaceAll(' ', '_')) : ''] };
const kindName = k => k === '*' ? W.all : kinds.get(k)[lang], about = k => ABOUT[k]?.[lang] || '';
const link = (page, o) => { const p = new URLSearchParams(Object.entries(o).filter(x => x[1] != null && x[1] !== '')); return page + (p.size ? '?' + p : '') };
// a title with every place the search matches marked; whole letters with their feet and vowels, never half of one
function marked(t, q) { const out = el('span'), on = []; q = q && tidy(q); if (q) for (let i = t.indexOf(q); i >= 0; i = t.indexOf(q, i + q.length)) if (t[i - 1] !== '្') on.push([i, i + q.length]);
  let i = 0, last = null; for (const [g] of t.matchAll(/[ក-ឳ](?:្[ក-ឳ]|[ា-៑៓៝])*|[^]/gu)) { const z = i + g.length, hit = on.some(([a, b]) => i < b && z > a); if (!last || last.hit !== hit) { last = {hit, e: el(hit ? 'mark' : 'span')}; out.append(last.e) } last.e.textContent += g; i = z }
  return out }
// a leaf's text comes only when it is needed
LEAVES.forEach((l, i) => { l.title = tidy(l.title); l.kind = kindAt(LEAFKIND[i]); l.work = globalThis.works?.leaf[i]; l.img = `leaves/${l.no}.webp`; l.small = `leaves/${l.no}-s.webp`; l.url = `https://library.bdrc.io/show/bdr:MW${l.no}` });
const full = async l => l && (l.cut ? l : Object.assign(l, await (await fetch(`text/${l.no}.json${V}`)).json()));
// the box around some letters
const spot = (s, a = 0, b = s.length) => { const x = s.slice(a, b).map(c => c.box); return [Math.min(...x.map(b => b[0])), Math.min(...x.map(b => b[1])), Math.max(...x.map(b => b[2])), Math.max(...x.map(b => b[3]))] };
// a tied bundle seen from its long side, as thick as asked
function bundle(high) { const s = el('span', 'side'), l = el('span', 'lv'); l.style.height = Math.max(3, Math.round(high)) + 'px'; s.ariaHidden = true; s.append(el('span', 'cv'), l, el('span', 'cv'), el('span', 'cd a'), el('span', 'cd b')); return s }
// things that arrive when they are first seen
const seen = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); seen.unobserve(e.target) } }), {rootMargin: '0px 0px -6% 0px'});
const arrive = (e, i = 0) => { e.classList.add('come'); e.style.setProperty('--i', i); seen.observe(e); return e };
// visits, counted by GoatCounter without cookies; nothing is loaded or shown while COUNTER is empty
const COUNTER = 'chheangg';
if (COUNTER && location.hostname.endsWith('github.io')) { const s = document.createElement('script'); s.async = true; s.dataset.goatcounter = `https://${COUNTER}.goatcounter.com/count`; s.src = 'https://gc.zgo.at/count.js'; document.head.append(s) }
// the Khmer letters come before the Khmer page does: text laid out in a stand-in font is laid out wrong. Nobody waits longer than a second and a half
const letters = Promise.all(['20px Moulpali', '16px "Kantumruy Pro"', '500 16px "Kantumruy Pro"', '20px "Noto Serif Khmer"'].map(f => document.fonts.load(f, 'ក').catch(() => { }))), soon = Promise.race([letters, new Promise(r => setTimeout(r, 1500))]);
function start(draw) {
  const say = () => { W = WORDS[lang]; document.documentElement.lang = lang; document.documentElement.translate = false; document.querySelectorAll('[data-t]').forEach(e => e.textContent = W[e.dataset.t]); document.querySelectorAll('[data-a]').forEach(e => e.ariaLabel = W[e.dataset.a]);
    if ($('q')) $('q').ariaLabel = $('q').placeholder = W.search; const b = $('lang'); b.textContent = lang === 'km' ? 'English' : 'ខ្មែរ'; b.lang = lang === 'km' ? 'en' : 'km'; draw() };
  // on a phone the search box waits behind its button
  const bar = document.querySelector('.bar'); if (bar) { bar.querySelector('#find button').addEventListener('click', e => { if (!$('q').offsetWidth) { e.preventDefault(); bar.classList.add('open'); $('q').focus() } }); $('q').addEventListener('keydown', e => { if (e.key === 'Escape') bar.classList.remove('open') }) }
  document.querySelectorAll('.go a').forEach(a => { if (a.pathname === location.pathname) a.setAttribute('aria-current', 'page') });
  $('lang').onclick = async () => { await soon; lang = lang === 'km' ? 'en' : 'km'; try { localStorage.lang = lang } catch { } if (new URLSearchParams(location.search).has('lang')) { const u = new URL(location.href); u.searchParams.delete('lang'); history.replaceState(null, '', u) } document.startViewTransition && !still ? document.startViewTransition(say) : say() }; say() }
