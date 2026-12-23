// The full-screen tour around the 3D scene: menus, map, guided tour, picture version and the booking panel.
import { ROOMS, PLACES, COMING, STOPS, PHONE, bookingUrl, roomById } from './data.js';
import { problem, today, addDays } from './stay.js';
import { track } from './track.js';

const $ = (s, r = document) => r.querySelector(s);
const el = html => { const t = document.createElement('template'); t.innerHTML = html.trim(); return t.content.firstChild; };
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const phone = matchMedia('(pointer: coarse)').matches;
const still = i => `/img/tour-stop-${i}.webp?v=${STILLS_V}`;
const placeName = z => PLACES.find(p => p.id === z).name;

// ---------- booking panel ----------
const stay = { checkin: '', checkout: '', adults: 2, children: 0 };
const num = (a, b) => Array.from({ length: b - a + 1 }, (_, i) => `<option>${a + i}</option>`).join('');
const book = el(`<dialog class="t3-book" aria-labelledby="t3-book-h"><form novalidate>
<button type="button" class="t3-x" data-close aria-label="Close booking panel">&times;</button>
<h2 id="t3-book-h">Book This Room</h2>
<label>Room<select name="room"><option value="">Show me all rooms</option>${ROOMS.map(r => `<option value="${r.id}">${r.name}</option>`).join('')}</select></label>
<p class="t3-facts"></p>
<div class="t3-two"><label>Check-in<input type="date" name="checkin"></label><label>Check-out<input type="date" name="checkout"></label></div>
<div class="t3-two"><label>Adults<select name="adults">${num(1, 4)}</select></label><label>Children<select name="children">${num(0, 3)}</select></label></div>
<p class="t3-err" role="alert"></p>
<a class="btn-red" target="_blank" rel="noopener">See live price and book</a>
<p class="t3-note">Final price and availability are confirmed on the booking page, where you also pay. On that page, tap Add next to your room.</p>
<p class="t3-note"><strong>Book Direct &amp; Save.</strong> Prefer to call? <a href="${PHONE.href}" data-call="panel">${PHONE.text}</a></p>
</form></dialog>`);
document.body.append(book);
$('[name=adults]', book).value = '2';
const f = $('form', book), next = $('a.btn-red', book), err = $('.t3-err', book); let source = '';
function readStay() {
  stay.checkin = f.checkin.value; stay.checkout = f.checkout.value; stay.adults = +f.adults.value; stay.children = +f.children.value;
  const room = roomById(f.room.value);
  $('#t3-book-h').textContent = room ? 'Book This Room' : 'Book Now';
  $('.t3-facts', book).textContent = room ? `${room.beds}, sleeps ${room.sleeps}` : 'You will see every room type on the booking page.';
  next.href = bookingUrl(room, problem(stay, room) ? {} : stay);
  return room;
}
const clearErr = () => { err.textContent = ''; for (const i of f.elements) i.removeAttribute('aria-invalid'); };
f.addEventListener('input', e => {
  if (e.target === f.checkin && f.checkin.value) { f.checkout.min = addDays(f.checkin.value, 1); if (!f.checkout.value || f.checkout.value <= f.checkin.value) f.checkout.value = addDays(f.checkin.value, 1); }
  clearErr(); readStay();
});
f.addEventListener('submit', e => { e.preventDefault(); next.click(); });
next.addEventListener('click', e => {
  const room = readStay(), bad = problem(stay, room);
  if (bad) { e.preventDefault(); clearErr(); err.textContent = bad[1]; f[bad[0]].setAttribute('aria-invalid', 'true'); f[bad[0]].focus(); return; }
  track('tour_book_click', { room: room ? room.id : 'any', source, has_dates: !!stay.checkin });
});
export function openBooking(id, from) {
  source = from; f.room.value = id || ''; f.checkin.min = today(); clearErr(); readStay();
  tour?.key.clear(); book.showModal(); track('tour_book_open', { room: id || 'any', source });
}
for (const d of [book]) d.addEventListener('click', e => { if (e.target === d || e.target.closest('[data-close]')) d.close(); });

// ---------- full-screen shell ----------
let ui, tour, pics, mode = '', zone = 'lobby', opened = 0, before = null, seen = new Set(), inert = [];
const MAP = `<svg viewBox="-13.2 -11 37 20.1" aria-hidden="true"><g class="r"><rect data-z="breakfast" x="-3.86" y="-10.47" width="7.72" height="8.52"/><rect data-z="hall" x="-10.2" y="-7.5" width="3.2" height="5.55"/><rect data-z="hall" x="-12.7" y="-1.95" width="36" height="1.95"/><rect data-z="lobby" x="-5.34" y="0" width="9.2" height="7.17"/><rect data-z="lobby" x="3.86" y="0" width="3.86" height="8.49"/><rect data-z="queens" x="7.72" y="0" width="3.86" height="8.55"/><rect data-z="king" x="19.3" y="0" width="3.86" height="8.45"/></g><path class="me" d="M0-1.1.75.8 0 .35-.75.8Z"/></svg>`;
const icon = d => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`;
function build() {
  ui = el(`<div id="t3" class="t3" role="dialog" aria-modal="true" aria-label="3D tour of Merica Inn &amp; Suites">
<header class="t3-bar"><img src="/img/logo-424.png" width="150" height="36" alt="Merica Inn &amp; Suites"><p class="t3-where"></p><button type="button" class="t3-btn" data-do="exit">Exit tour</button></header>
<div class="t3-stage">
<canvas tabindex="0" role="img" aria-label="3D view of the hotel. Use W, A, S, D or the arrow keys to walk and turn. Press Tab for the points you can open."></canvas>
<div class="t3-pics" hidden><img alt=""></div>
<div class="t3-labels"></div>
<nav class="t3-tools" aria-label="Tour"><button type="button" class="t3-btn" data-do="guided">Guided tour</button><button type="button" class="t3-btn" data-do="list">Room list</button><button type="button" class="t3-btn t3-only3d" data-do="full">Full screen</button><button type="button" class="t3-btn t3-onlypics" data-do="walk">Walk in 3D</button></nav>
<button type="button" class="t3-mini" data-do="map" aria-label="Open the map">${MAP}<span>Map</span></button>
<div class="t3-stick" aria-hidden="true"><i></i></div>
<p class="t3-hint" hidden></p>
<section class="t3-guide" aria-label="Guided tour" hidden><p aria-live="polite"></p><div><button type="button" class="t3-btn" data-do="prev">Back</button><button type="button" class="t3-btn" data-do="pause">Pause</button><button type="button" class="t3-btn" data-do="next">Next</button><span class="t3-count"></span></div></section>
<section class="t3-card" aria-live="polite" hidden></section>
<div class="t3-fade" aria-hidden="true"></div>
<div class="t3-load" role="status"><img src="${still(0)}" alt=""><p>Opening the lobby</p></div>
</div>
<footer class="t3-foot"><div class="t3-room"><strong></strong><span></span></div><p class="t3-save">Book Direct &amp; Save</p><a class="t3-call" href="${PHONE.href}" data-call="tour" aria-label="Call ${PHONE.text}">${icon('M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z')}<span>Call</span></a><button type="button" class="btn-red" data-do="book"></button></footer>
<dialog class="t3-map" aria-labelledby="t3-map-h"><button type="button" class="t3-x" data-close aria-label="Close map">&times;</button><h2 id="t3-map-h">Where would you like to go?</h2>
<div class="t3-floors" role="group" aria-label="Floor"><button type="button" class="on" aria-pressed="true">Floor 1</button><button type="button" disabled>Floor 2</button><button type="button" disabled>Floor 3</button></div>
${MAP}<div class="t3-places">${PLACES.map(p => `<button type="button" data-go="${p.id}">${p.name}</button>`).join('')}</div><p class="t3-note">Coming to the tour next: ${COMING.join(', ')}.</p></dialog>
</div>`);
  document.body.append(ui);
  ui.addEventListener('click', onClick); addEventListener('keydown', onKey); addEventListener('keyup', e => tour?.key.up(e));
  $('.t3-map', ui).addEventListener('click', e => { if (e.target.matches('dialog') || e.target.closest('[data-close]')) $('.t3-map', ui).close(); });
  joystick($('.t3-stick', ui));
}
const show = (s, on) => { $(s, ui).hidden = !on; };
const fade = go => { const d = $('.t3-fade', ui); d.classList.add('on'); setTimeout(() => { go(); setTimeout(() => d.classList.remove('on'), 60); }, reduced ? 0 : 220); };
let hintTimer; const hint = (t, ms = 7000) => { const h = $('.t3-hint', ui); h.textContent = t; h.hidden = !t; clearTimeout(hintTimer); if (t) hintTimer = setTimeout(() => { h.hidden = true; }, ms); };

function setZone(z) {
  zone = z; const p = PLACES.find(q => q.id === z), room = roomById(p.room);
  $('.t3-where', ui).textContent = p.name; closeCard();
  $('.t3-room strong', ui).textContent = room ? room.name : 'Book Direct & Save';
  $('.t3-room span', ui).textContent = room ? `${room.beds}, sleeps ${room.sleeps}` : `Or call ${PHONE.text}`;
  $('.t3-save', ui).hidden = !room;
  $('[data-do=book]', ui).textContent = room ? 'Book This Room' : 'Book Now';
  ui.querySelectorAll('[data-z]').forEach(r => r.classList.toggle('on', r.dataset.z === z));
  ui.querySelectorAll('[data-go]').forEach(b => b.toggleAttribute('aria-current', b.dataset.go === z));
  if (room && !seen.has(room.id)) { seen.add(room.id); track('tour_room_view', { room: room.id }); }
}
function closeCard() { const c = $('.t3-card', ui); if (!c.hidden) { const had = c.contains(document.activeElement); c.hidden = true; if (had) (cardFrom?.isConnected && !cardFrom.hidden ? cardFrom : $('canvas', ui)).focus(); } }
let cardFrom = null;
function card(html, from) {
  const c = $('.t3-card', ui); c.innerHTML = `<button type="button" class="t3-x" data-do="card-close" aria-label="Close">&times;</button>${html}`; c.hidden = false; cardFrom = from; hint(''); $('.t3-x', c).focus({ preventScroll: true });
}
function openSpot(s) {
  if (s.go) { tour.go(s.go); $('canvas', ui).focus(); return; }
  track('tour_spot_open', { spot: s.id }); const room = s.room || PLACES.find(p => p.id === s.zone).room;
  if (s.room && !seen.has(s.room)) { seen.add(s.room); track('tour_room_view', { room: s.room }); }
  card(`${s.photo ? `<img src="${s.photo}" alt="Photo: ${s.title}" width="800" height="513">` : ''}<h2>${s.title}</h2><p>${s.text}</p>${room ? `<button type="button" class="btn-red" data-room="${room}">Book This Room</button>` : s.call ? `<a class="t3-btn" href="${PHONE.href}" data-call="desk">Call ${PHONE.text}</a>` : ''}`, document.activeElement);
}
function moveMe(me) { const t = `translate(${me.x.toFixed(2)} ${me.z.toFixed(2)}) rotate(${(-me.yaw * 57.2958).toFixed(0)}) scale(1.25)`; ui.querySelectorAll('.me').forEach(p => p.setAttribute('transform', t)); }

// guided tour captions, shared by the 3D flight and the picture version
function caption(i, paused) {
  show('.t3-guide', true); ui.classList.add('guiding'); closeCard(); hint('');
  const p = $('.t3-guide p', ui); if (p.textContent !== STOPS[i].text) p.textContent = STOPS[i].text;
  $('.t3-count', ui).textContent = `${i + 1} of ${STOPS.length}`; $('[data-do=pause]', ui).textContent = paused ? 'Play' : 'Pause';
  $('[data-do=prev]', ui).disabled = i === 0; $('[data-do=next]', ui).disabled = i === STOPS.length - 1;
}
function guidedEnd(done) {
  show('.t3-guide', false); ui.classList.remove('guiding');
  if (done) { track('tour_guided_done'); if (mode === '3d') hint(phone ? 'Your turn. Walk with the circle, swipe to look around.' : 'Your turn. Walk with W, A, S, D and drag to look around.'); }
}

// ---------- picture version: the same guided path as still pictures, for slow phones and slow connections ----------
function pictures() {
  let i = 0, paused = reduced, timer; const box = $('.t3-pics', ui), img = $('img', box);
  const showStop = n => {
    i = n; img.src = still(i); img.alt = `Picture from the 3D tour: ${placeName(STOPS[i].place)}`; img.classList.remove('move'); void img.offsetWidth; if (!paused) img.classList.add('move');
    if (i + 1 < STOPS.length) new Image().src = still(i + 1);
    setZone(STOPS[i].place); const [x, z] = STOPS[i].path.at(-1); moveMe({ x, z, yaw: STOPS[i].look / 57.2958 }); caption(i, paused); plan();
  };
  const plan = () => { clearTimeout(timer); if (!paused) timer = setTimeout(() => { if (i + 1 < STOPS.length) showStop(i + 1); else { paused = true; caption(i, true); track('tour_guided_done'); } }, 2600 + STOPS[i].text.length * 55); };
  return { start: () => showStop(0), stop() { clearTimeout(timer); }, pause() { paused = !paused; if (!paused && i === STOPS.length - 1) showStop(0); else { caption(i, paused); img.classList.toggle('move', !paused); plan(); } },
    move(d) { if (STOPS[i + d]) showStop(i + d); }, go(id) { showStop(STOPS.findIndex(s => s.place === id)); } };
}
const gl = () => { try { const c = document.createElement('canvas').getContext('webgl2'); if (!c) return false; c.getExtension('WEBGL_lose_context')?.loseContext(); return true; } catch (e) { return false; } };
const weak = () => window.__slow || (navigator.deviceMemory && navigator.deviceMemory <= 2) || (navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 2);
function usePictures(can3d) {
  mode = 'pics'; ui.className = 't3 pics' + (can3d ? '' : ' no3d'); tour?.pause(); tour?.guide.stop(); show('.t3-pics', true); show('.t3-load', false); show('canvas', false); $('.t3-labels', ui).hidden = true;
  pics = pics || pictures(); pics.start();
}
let loading;
async function use3d(what) {
  mode = '3d'; ui.className = 't3 three'; pics?.stop(); show('.t3-pics', false); show('.t3-guide', false); show('canvas', true); $('.t3-labels', ui).hidden = false;
  if (!tour) {
    show('.t3-load', true);
    try {
      loading = loading || import(ENGINE_URL).then(m => m.createTour({ canvas: $('canvas', ui), labels: $('.t3-labels', ui), logoUrl: '/img/logo-424.png', phone, reduced,
        on: { spot: openSpot, zone: setZone, move: moveMe, stop: caption, guidedEnd, fade, tooSlow } }));
      tour = await loading; window.mericaTour = tour;
    } catch (e) { loading = null; if (opened && mode === '3d') usePictures(false); return; }
  }
  if (!opened || mode !== '3d') return;
  show('.t3-load', false); tour.start();
  if (what === 'guided') tour.guide.start();
  else { if (what && what !== 'walk') { const p = PLACES.find(q => q.id === what); tour.look(p.pos[0], p.pos[1], p.look, -8); } hint(phone ? 'Walk with the circle, swipe to look around, tap a label to open it.' : 'Walk with W, A, S, D or the arrow keys. Drag to look around. Click a label to open it.', 9000); }
  $('canvas', ui).focus({ preventScroll: true });
}
function tooSlow() {
  if (mode !== '3d') return;
  card('<h2>Is the tour slow on this device?</h2><p>The picture version shows the same places and loads faster.</p><button type="button" class="btn-red" data-do="pics">Switch to pictures</button>', null);
}

// ---------- open and close ----------
export function open(what = 'walk') {
  if (opened) return; if (!ui) build();
  before = document.activeElement; opened = Date.now(); seen = new Set(); ui.hidden = false; document.documentElement.classList.add('t3-open');
  inert = [...document.body.children].filter(n => n !== ui && n !== book && !n.inert && n.tagName !== 'SCRIPT'); inert.forEach(n => { n.inert = true; });
  if (history.state?.tour !== 1) history.pushState({ tour: 1 }, '', '#tour');
  setZone('lobby'); const can = gl(), pic = !can || weak();
  track('tour_start', { mode: pic ? 'pictures' : what === 'guided' ? 'guided' : 'walk' });
  if (pic) { usePictures(can); if (PLACES.some(p => p.id === what)) pics.go(what); $('[data-do=next]', ui).focus({ preventScroll: true }); } else use3d(what);
}
function close(fromBack) {
  if (!opened) return; track('tour_exit', { seconds: Math.round((Date.now() - opened) / 1000), rooms_seen: seen.size }); opened = 0;
  tour?.guide.stop(); tour?.pause(); pics?.stop(); show('.t3-guide', false); closeCard(); $('.t3-map', ui).close(); if (document.fullscreenElement) document.exitFullscreen();
  ui.hidden = true; document.documentElement.classList.remove('t3-open'); inert.forEach(n => { n.inert = false; });
  if (!fromBack && history.state?.tour === 1) history.back(); before?.focus?.({ preventScroll: true });
}
addEventListener('popstate', () => { if (opened && location.hash !== '#tour') { if (book.open) book.close(); close(true); } });

function onClick(e) {
  const t = e.target.closest('[data-do],[data-go],[data-room]'); if (!t) return;
  if (t.dataset.room) return openBooking(t.dataset.room, 'spot');
  if (t.dataset.go) { $('.t3-map', ui).close(); if (mode === 'pics') pics.go(t.dataset.go); else { tour?.go(t.dataset.go); $('canvas', ui).focus(); } return; }
  const g = mode === 'pics' ? pics : tour?.guide;
  switch (t.dataset.do) {
    case 'exit': close(); break;
    case 'list': close(); setTimeout(() => { $('#rooms').scrollIntoView(); $('#rooms').focus({ preventScroll: true }); }, 60); break;
    case 'guided': if (mode === 'pics') pics.start(); else tour?.guide.active ? tour.guide.stop() : tour?.guide.start(); break;
    case 'walk': use3d('walk'); break;
    case 'pics': closeCard(); usePictures(true); break;
    case 'map': tour?.key.clear(); $('.t3-map', ui).showModal(); break;
    case 'full': document.fullscreenElement ? document.exitFullscreen() : ui.requestFullscreen?.().catch(() => {}); break;
    case 'prev': g?.move(-1); break;
    case 'next': g?.move(1); break;
    case 'pause': g?.pause(); break;
    case 'card-close': closeCard(); break;
    case 'book': openBooking(PLACES.find(p => p.id === zone).room, 'tour'); break;
  }
}
function onKey(e) {
  if (!opened || book.open || $('.t3-map', ui).open) return;
  if (e.key === 'Escape') { if (!$('.t3-card', ui).hidden) closeCard(); else if (!document.fullscreenElement) close(); return; }
  if (mode === '3d' && tour?.key.down(e)) e.preventDefault();
  if (mode === 'pics' && !e.target.closest('input,select')) { if (e.key === 'ArrowRight') pics.move(1); if (e.key === 'ArrowLeft') pics.move(-1); }
}
function joystick(box) {
  const knob = $('i', box); let id = null;
  const set = e => { const b = box.getBoundingClientRect(), r = b.width / 2; let x = (e.clientX - b.left - r) / r, y = (e.clientY - b.top - r) / r; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } knob.style.transform = `translate(${x * r * .55}px,${y * r * .55}px)`; if (tour) { tour.stick.x = Math.abs(x) < .15 ? 0 : x; tour.stick.y = Math.abs(y) < .15 ? 0 : y; } };
  const end = e => { if (e.pointerId !== id) return; id = null; knob.style.transform = ''; if (tour) tour.stick.x = tour.stick.y = 0; };
  box.addEventListener('pointerdown', e => { if (id !== null) return; id = e.pointerId; box.setPointerCapture(id); set(e); hint(''); });
  box.addEventListener('pointermove', e => { if (e.pointerId === id) set(e); }); box.addEventListener('pointerup', end); box.addEventListener('pointercancel', end);
}

// ---------- page links ----------
document.addEventListener('click', e => {
  const t = e.target.closest('[data-tour],[data-book],[data-call],[data-hall]'); if (!t) return;
  if (t.dataset.tour) open(t.dataset.tour);
  else if (t.dataset.book) { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); openBooking(t.dataset.book, 'list'); }
  else if (t.dataset.call) track('tour_call_click', { source: t.dataset.call });
  else track('tour_hall_click', { action: t.dataset.hall });
});
if (location.hash === '#tour') { history.replaceState(null, '', location.pathname); open('walk'); }
