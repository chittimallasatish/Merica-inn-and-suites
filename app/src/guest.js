import qrcode from 'qrcode-generator';
import { guest, live, BASE } from './api.js';
import { ROOMS, GUIDE, EAT, SEE, PHONE, EMAIL, ADDRESS, SITE, maps, bookingUrl } from './data.js';
import { today, addDays, nights, isDate, nice, niceYear, pickOffer, canton, niceLong, breakfast, reminders } from './dates.js';
import { esc, num, icon, sheet, closeSheet, toast, row, loading, failed, submit, $ } from './ui.js';
import { openUrl, store, share, setReminders, secret, tap } from './native.js';
import { codeForm, sendCode, checkCode } from './signin.js';

const S = { trip: {}, stay: null, offers: [], live: null, me: null, step: null, program: null };
export const state = S;
const niceShort = s => nice(s, { month: 'short', day: 'numeric' });
let draw = () => {};
const img = (n, alt, cls = '') => `<img class="${cls}" src="./img/${n}.webp" alt="${esc(alt)}">`;

export async function start(redraw) {
  draw = redraw;
  const day = today();
  S.trip = { checkin: day, checkout: addDays(day, 1), adults: 2, kids: 0 };
  [S.stay, S.offers, S.me] = [await store.get('stay'), await store.get('offers') || [], await store.get('me')];
  if (S.stay && S.stay.checkout < day) { S.stay = null; store.del('stay'); }
  if (!await secret.get('member')) S.me = null;
  guest.get('offers').then(j => { if (j.ok) { S.offers = j.offers; store.set('offers', j.offers); draw('home'); } });
  live().then(j => { if (j) { S.live = j; draw('home'); draw('guide'); } });
}

/* ---------------- home ---------------- */
function stayCard() {
  const s = S.stay, day = today();
  if (!s) return `<button class="card line-card" data-act="stay-edit"><span><b>Already booked?</b><small>Add your dates to see your stay here and get reminders.</small></span>${icon('chev')}</button>`;
  const d = nights(day, s.checkin), n = nights(s.checkin, s.checkout);
  const head = d > 1 ? `Your stay starts in <em>${d}</em> days` : d === 1 ? 'Your stay starts tomorrow' : s.checkout === day ? 'Check-out is today' : d === 0 ? 'Your stay starts today' : 'Enjoy your stay';
  return `<section class="card"><h2>${head}</h2>
    ${row('Check-in', nice(s.checkin) + ', from 3 PM')}${row('Check-out', nice(s.checkout) + ', by 12 PM')}${row('Nights', n)}${s.code ? row('Confirmation', s.code) : ''}
    <div class="two"><button class="btn line" data-act="directions">Directions</button><button class="btn line" data-act="stay-edit">Change</button></div></section>`;
}
function nowCard() {
  const L = S.live, w = L?.weather?.now, c = L?.canton?.end >= today() ? { from: L.canton.start, to: L.canton.end } : canton(today());
  return `<section class="card"><h2>Around Wills Point</h2>
    ${w ? row('Weather now', `${w.temp}°F, ${w.text.toLowerCase()}`) : ''}
    ${(L?.alerts?.items || []).slice(0, 2).map(a => `<p class="alert">${esc(a.event)}: ${esc(a.headline)}</p>`).join('')}
    ${L?.lake?.percent_full ? row('Lake Tawakoni', Math.round(L.lake.percent_full) + '% full') : ''}
    ${row('Next Canton First Monday', niceShort(c.from) + ' to ' + niceShort(c.to))}</section>`;
}
export function home() {
  const o = pickOffer(S.offers, today()), t = S.trip, day = today();
  return `<div class="hero">${img('entrance', 'The front entrance of Merica Inn & Suites at sunset')}</div>
  <div class="page lift">
    <form class="card" data-form="book" novalidate><h1>Book your stay</h1>
      <div class="two"><label>Check-in<input type="date" name="checkin" min="${day}" value="${t.checkin}" required></label>
      <label>Check-out<input type="date" name="checkout" min="${addDays(day, 1)}" value="${t.checkout}" required></label></div>
      <div class="two"><label>Adults<select name="adults">${[1, 2, 3, 4].map(n => `<option${n === +t.adults ? ' selected' : ''}>${n}</option>`).join('')}</select></label>
      <label>Children<select name="kids">${[0, 1, 2, 3, 4].map(n => `<option${n === +t.kids ? ' selected' : ''}>${n}</option>`).join('')}</select></label></div>
      <button class="btn" type="submit">See rooms and prices</button><p class="msg" role="alert"></p></form>
    <section class="card offer"><h2>${esc(o.title)}</h2><p>${esc(o.text)}</p></section>
    ${stayCard()}
    <section class="card"><h2>Good to know</h2>
      ${row('Hot breakfast', breakfast(day))}${row('Front desk', 'Open 24 hours')}
      <div class="two"><a class="btn line" href="${PHONE.href}">Call us</a><button class="btn line" data-act="directions">Directions</button></div></section>
    ${nowCard()}
  </div>`;
}

/* ---------------- rooms ---------------- */
const roomCard = r => `<article class="card room">${img(r.photo, r.name)}<div><h2>${esc(r.name)}</h2><p>${esc(r.beds)}, sleeps ${r.sleeps}</p>
  <div class="two"><button class="btn line" data-act="room" data-id="${r.id}">Details</button><button class="btn" data-act="book-room" data-id="${r.id}">Book</button></div></div></article>`;
export function rooms() {
  const t = S.trip;
  return `<div class="page"><h1>Rooms</h1><p class="muted">${nice(t.checkin)} to ${nice(t.checkout)}, ${t.adults} adult${+t.adults === 1 ? '' : 's'}${+t.kids ? ` and ${t.kids} child${+t.kids === 1 ? '' : 'ren'}` : ''}. <button class="link inline" data-tab="home">Change dates</button></p>
    ${ROOMS.filter(r => !r.access).map(roomCard).join('')}
    <h2 class="group">Accessible rooms</h2>${ROOMS.filter(r => r.access).map(roomCard).join('')}
    <p class="fine">Prices, availability and payment are on our secure booking page.</p></div>`;
}
const room = id => ROOMS.find(r => r.id === id);

/* ---------------- rewards ---------------- */
function memberQr(no) { const q = qrcode(0, 'M'); q.addData('MERICA:' + no); q.make(); return q.createSvgTag({ cellSize: 4, margin: 0, scalable: true }); }
async function loadMe() {
  const j = await guest.get('me');
  if (j.ok) { S.me = { member: j.member, tier: j.tier, next_tier: j.next_tier, nights_this_year: j.nights_this_year, rewards: j.rewards, redemptions: j.redemptions, stays: j.stays, late_checkout: j.late_checkout, member_rate: j.member_rate, saved: Date.now() }; await store.set('me', S.me); }
  else if (j.signedOut || j.signed_in === false) { S.me = null; store.del('me'); }
  return j;
}
export async function openRewards() {
  S.err = null;
  if (await secret.get('member')) { const j = await loadMe(); if (!j.ok && !j.signedOut) S.err = j; }
  else { S.me = null; if (!S.program) { const p = await guest.get('program'); if (p.ok) S.program = p; } }
  S.checked = true; draw('rewards');
}
export function rewards() {
  if (S.me) return memberPage();
  if (!S.checked) return `<div class="page"><h1>Merica Rewards</h1>${loading}</div>`;
  if (S.err) return `<div class="page"><h1>Merica Rewards</h1>${failed(S.err, 'rewards-retry')}</div>`;
  const p = S.program;
  if (p?.enabled === false) return `<div class="page"><h1>Merica Rewards</h1><section class="card"><p>Rewards are paused right now. Points can't be earned or used. Your balance is safe.</p></section></div>`;
  return `<div class="page"><h1>Merica Rewards</h1><p class="muted">Earn points when you book direct, and use them for free nights.</p>${codeForm('member', S.step)}
    ${p ? `<section class="card"><h2>What you get</h2>${row('Points for every $1', num(p.points_per_dollar))}${p.late_checkout ? row('Free late check-out, when available', p.late_checkout) : ''}
    ${p.rewards.map(r => row(r.name, num(r.points) + ' points')).join('')}</section>` : ''}
    <p class="fine">Points are earned on direct bookings at a standard rate. By joining you agree to the <button class="link inline" data-act="site" data-path="/rewards#terms">program terms</button> and <button class="link inline" data-act="site" data-path="/privacy-and-cookie-statement">privacy statement</button>.</p></div>`;
}
function memberPage() {
  const { member: m, tier: t, next_tier: nt, rewards: rw, redemptions, stays } = S.me;
  const codes = redemptions.filter(r => r.status === 'issued'), name = `${m.first_name || ''} ${m.last_name || ''}`.trim();
  return `<div class="page"><h1>Merica Rewards</h1>
    ${S.err ? `<p class="alert">${esc(S.err.error)} Showing your card from the last time it loaded.</p>` : ''}
    <section class="card member"><div><h2>${esc(name || m.email)}</h2><p>${esc(t.name)} member<br>${esc(m.member_no)}</p><p class="points"><em>${num(m.points)}</em> points</p></div>
      <div class="qr" role="img" aria-label="Member code ${esc(m.member_no)}">${memberQr(m.member_no)}</div></section>
    <p class="fine center">Show this code at the front desk.</p>
    ${codes.length ? `<section class="card"><h2>Ready to use</h2>${codes.map(r => row(r.reward_name, r.code, `data-act="code" data-code="${esc(r.code)}" data-name="${esc(r.reward_name)}"`)).join('')}</section>` : ''}
    <section class="card"><h2>Your status</h2>${row('Nights this year', S.me.nights_this_year)}${nt ? row(`Nights to reach ${nt.name}`, nt.to_go) : ''}<ul>${(t.perks || []).map(x => `<li>${esc(x)}</li>`).join('')}${S.me.late_checkout ? `<li>Free late check-out until ${esc(S.me.late_checkout)} on direct bookings, when available</li>` : ''}</ul></section>
    <section class="card"><h2>Use your points</h2>${rw.map(r => m.points >= r.points ? row(r.name, num(r.points) + ' points', `data-act="redeem" data-id="${esc(r.id)}"`) : row(r.name, num(r.points) + ' points')).join('')}</section>
    <section class="card"><h2>Stays</h2>${stays.length ? stays.slice(0, 10).map(s => row(s.check_in ? `${niceYear(s.check_in)}` : `Booking ${s.res_id}`, s.status === 'posted' ? '+' + num(s.points) : s.status === 'pending' ? 'Being checked' : 'No points')).join('') : '<p class="muted">Points appear here after you check out of a stay booked direct.</p>'}
      <button class="btn line" data-act="claim">Missing a stay?</button></section>
    <section class="card">${m.referral_code ? row('Invite a friend', '', 'data-act="refer"') : ''}${row('Your details', '', 'data-act="profile"')}${row('Sign out', '', 'data-act="member-out"')}${row('Delete my account', '', 'data-act="delete"')}</section></div>`;
}

/* ---------------- guide and more ---------------- */
export function guide() {
  const place = ([n, t, q, tel]) => `<div class="place"><h3>${esc(n)}</h3><p>${esc(t)}</p><div>${tel ? `<a class="link" href="tel:+1${tel.replace(/\D/g, '')}">${tel}</a>` : ''}<button class="link" data-act="map" data-q="${esc(n + ', ' + q)}">Directions</button></div></div>`;
  const ev = (S.live?.events?.items || []).slice(0, 5);
  return `<div class="page"><h1>Your guide</h1>
    <section class="card">${GUIDE.map(([t, f], i) => `<details${i ? '' : ' open'}><summary>${esc(t)}</summary><p>${esc(f({ breakfast: breakfast(today()) }))}</p></details>`).join('')}</section>
    <section class="card"><h2>Where to eat</h2>${EAT.map(place).join('')}</section>
    <section class="card"><h2>What to see</h2>${SEE.map(place).join('')}</section>
    ${ev.length ? `<section class="card"><h2>Coming up in Wills Point</h2>${ev.map(e => row(e.title, nice(e.date))).join('')}<p class="fine">From the Wills Point Chamber of Commerce.</p></section>` : ''}
    <p class="fine">Other businesses set their own hours and prices. Please check with them before you go.</p></div>`;
}
export function more() {
  return `<div class="page"><h1>More</h1><div class="photo">${img('desk', 'The front desk')}</div>
    <section class="card"><h2>Merica Inn & Suites</h2><p>${esc(ADDRESS)}</p><p>The front desk is open 24 hours.</p>
      <a class="row" href="${PHONE.href}"><span>Call</span><b>${PHONE.text}</b>${icon('chev')}</a><a class="row" href="mailto:${EMAIL}"><span>Email</span><b class="wrap">${EMAIL}</b>${icon('chev')}</a>${row('Directions', '', 'data-act="directions"')}</section>
    <section class="card">${row('Website', '', 'data-act="site" data-path=""')}${row('Privacy', '', 'data-act="site" data-path="/privacy-and-cookie-statement"')}${row('Staff sign-in', '', 'data-act="staff"')}</section></div>`;
}

/* ---------------- actions ---------------- */
export const actions = {
  directions: () => openUrl(maps('Merica Inn & Suites, ' + ADDRESS)),
  map: d => openUrl(maps(d.q)),
  site: d => openUrl((d.path && BASE || SITE) + d.path),
  room: d => { const r = room(d.id); sheet(r.name, `${img(r.photo, r.name)}${r.like ? `<p class="fine">Photo shows our ${esc(r.like)}. Call us to ask about this room's layout.</p>` : ''}<p>${esc(r.text)}</p>${row('Beds', r.beds)}${row('Sleeps', r.sleeps)}<ul>${r.has.map(x => `<li>${esc(x)}</li>`).join('')}</ul><button class="btn" data-act="book-room" data-id="${r.id}">See price and book</button>`); },
  'book-room': d => { tap(); openUrl(bookingUrl(room(d.id), S.trip)); },
  'stay-edit': () => {
    const s = S.stay || S.trip;
    sheet('Your stay', `<form data-form="stay" novalidate><div class="two"><label>Check-in<input type="date" name="checkin" value="${s.checkin}" required></label><label>Check-out<input type="date" name="checkout" value="${s.checkout}" required></label></div>
      <label>Confirmation number (optional)<input name="code" value="${esc(s.code || '')}" autocapitalize="characters" autocomplete="off"></label>
      <label class="check"><input type="checkbox" name="remind"${S.stay?.remind ? ' checked' : ''}> Remind me the day before check-in and on check-out morning</label>
      <button class="btn" type="submit">Save</button><p class="msg" role="alert"></p></form>${S.stay ? '<button class="link" data-act="stay-remove">Remove this stay</button>' : ''}<p class="fine">This is saved on your phone only. It does not change your booking.</p>`);
  },
  'stay-remove': async () => { S.stay = null; await store.del('stay'); setReminders([]); closeSheet(); draw('home'); },
  'rewards-retry': () => { S.checked = false; draw('rewards'); openRewards(); },
  'member-restart': () => { S.step = null; draw('rewards'); },
  code: d => { const q = qrcode(0, 'M'); q.addData(d.code); q.make(); sheet(d.name, `<div class="qr big">${q.createSvgTag({ cellSize: 6, margin: 0, scalable: true })}</div><p class="code">${esc(d.code)}</p><p class="muted center">Show this at the front desk, or call ${PHONE.text} to book it. It works once.</p>`); },
  redeem: d => { const r = S.me.rewards.find(x => x.id === d.id); sheet(r.name, `<p>${esc(r.desc)}</p>${row('Costs', num(r.points) + ' points')}${row('Points left after', num(S.me.member.points - r.points))}<form data-form="redeem"><input type="hidden" name="id" value="${esc(r.id)}"><button class="btn" type="submit">Use ${num(r.points)} points</button><p class="msg" role="alert"></p></form>`); },
  claim: () => sheet('Missing a stay?', `<form data-form="claim"><p class="muted">Enter the confirmation number from your booking email. The front desk checks it and adds your points, usually within 2 days.</p><label>Confirmation number<input name="res" autocapitalize="characters" autocomplete="off" required></label><button class="btn" type="submit">Request points</button><p class="msg" role="alert"></p></form>`),
  refer: async () => { const u = SITE + '/rewards?ref=' + encodeURIComponent(S.me.member.referral_code); if (await share('Join Merica Rewards and we both get bonus points after your first stay.', u) === 'copied') toast('Link copied.'); },
  profile: () => { const m = S.me.member; sheet('Your details', `<form data-form="profile" novalidate><div class="two"><label>First name<input name="first_name" value="${esc(m.first_name)}"></label><label>Last name<input name="last_name" value="${esc(m.last_name)}"></label></div><label>Phone<input name="phone" type="tel" value="${esc(m.phone)}"></label><label>ZIP code<input name="zip" inputmode="numeric" value="${esc(m.zip)}"></label>
      <label class="check"><input type="checkbox" name="marketing"${+m.marketing ? ' checked' : ''}> Email me member offers</label><button class="btn" type="submit">Save</button><p class="msg" role="alert"></p></form><p class="fine">Email: ${esc(m.email)}. Call the front desk to change it.</p>`); },
  'member-out': async () => { await guest.post('logout'); await forget(); toast('You are signed out.'); },
  delete: () => sheet('Delete my account', `<p>This removes your name, email, phone and birthday, and ends your ${num(S.me.member.points)} points and any unused reward codes. It can't be undone.</p><p class="fine">We keep the dates and room charges of past stays without your name, for the hotel's tax records.</p><form data-form="delete"><button class="btn danger" type="submit">Delete my account</button><p class="msg" role="alert"></p></form><button class="btn line" data-act="close-sheet">Keep my account</button>`)
};
async function forget() { await secret.del('member'); await store.del('me'); S.me = S.step = S.err = null; S.checked = false; draw('rewards'); openRewards(); }

export const forms = {
  book: (f, form) => {
    if (!isDate(f.checkin) || !isDate(f.checkout) || f.checkin < today()) return 'Choose your check-in and check-out dates.';
    if (f.checkout <= f.checkin) return 'Check-out has to be after check-in.';
    S.trip = f; form.closest('body').querySelector('[data-tab=rooms]').click();
  },
  stay: async f => {
    if (!isDate(f.checkin) || !isDate(f.checkout) || f.checkout <= f.checkin) return 'Check-out has to be after check-in.';
    if (f.checkout < today()) return 'Those dates have passed.';
    S.stay = { checkin: f.checkin, checkout: f.checkout, code: (f.code || '').trim().slice(0, 30), remind: !!f.remind };
    const ok = await setReminders(f.remind ? reminders(S.stay) : []);
    if (f.remind && !ok) S.stay.remind = false;
    await store.set('stay', S.stay); closeSheet(); draw('home');
    toast(f.remind && !ok ? 'Saved. To get reminders, allow notifications for this app in your phone settings.' : 'Saved.');
  },
  'member-email': async f => { const r = await sendCode(guest, 'member', f.email); if (r.error) return r.error; S.step = r; draw('rewards'); $('[name=code]')?.focus(); },
  'member-code': async f => { const e = await checkCode(guest, 'member', S.step.email, f); if (e) return e; S.step = null; tap(); await openRewards(); },
  redeem: async f => { const j = await guest.post('redeem', { reward_id: f.id }); if (!j.ok) return j.error; await loadMe(); draw('rewards'); actions.code({ code: j.code, name: 'Your reward' }); },
  claim: async f => { const res = (f.res || '').replace(/[^A-Za-z0-9-]/g, ''); if (res.length < 6) return 'Enter the full confirmation number.'; const j = await guest.post('claim_stay', { res_id: res }); if (!j.ok) return j.error; closeSheet(); toast(j.message); await loadMe(); draw('rewards'); },
  profile: async f => {
    if (f.phone && !/^[0-9+().\s-]{7,20}$/.test(f.phone.trim())) return 'Check the phone number.';
    if (f.zip && !/^\d{5}(-\d{4})?$/.test(f.zip.trim())) return 'Enter a 5-digit ZIP code.';
    const j = await guest.post('profile', { ...f, marketing: !!f.marketing }); if (!j.ok) return j.error; closeSheet(); toast('Saved.'); await loadMe(); draw('rewards');
  },
  delete: async () => { const j = await guest.post('delete_account', { confirm: 'DELETE' }); if (!j.ok) return j.error; closeSheet(); await forget(); toast('Your account is deleted.'); }
};
