import * as guest from './guest.js';
import * as staff from './staff.js';
import { $, icon, closeSheet, submit } from './ui.js';
import { ready, store } from './native.js';

const GUEST = { home: ['Home', 'home', guest.home], rooms: ['Rooms', 'bed', guest.rooms], rewards: ['Rewards', 'card', guest.rewards, guest.openRewards], guide: ['Guide', 'map', guest.guide], more: ['More', 'more', guest.more] };
const STAFF = { desk: ['Rewards', 'scan', staff.deskView, staff.openDesk], rooms: ['Rooms', 'bed', staff.roomsView, staff.openRooms], repairs: ['Repairs', 'tool', staff.repairsView, staff.openRepairs] };
let mode = 'guest', tab = 'home';
const tabs = () => mode === 'staff' ? STAFF : GUEST;

function render() { $('#view').innerHTML = tabs()[tab][2](); }
// A page redraws only while it is on screen, and keeps what someone is part-way through typing.
const redraw = m => t => {
  if (mode !== m || tab !== t) return;
  const key = i => `[data-form="${i.form?.dataset.form}"] [name="${i.name}"]`, view = $('#view');
  const typed = [...view.querySelectorAll('[data-typed]')].map(i => [key(i), i.value]);
  const at = view.contains(document.activeElement) && document.activeElement.name ? key(document.activeElement) : '';
  render();
  for (const [k, v] of typed) { const i = view.querySelector(k); if (i) { i.value = v; i.dataset.typed = ''; } }
  if (at) view.querySelector(at)?.focus();
};
function go(t) {
  if (t !== tab) document.querySelector('#toast').classList.remove('on');
  tab = t; closeSheet(); render(); scrollTo(0, 0);
  document.body.dataset.tab = mode + '-' + t;
  $('#top').innerHTML = `<img src="./img/logo.png" alt="Merica Inn & Suites">${mode === 'staff' ? '<button class="link" data-act="guest-mode">Leave staff</button>' : ''}`;
  $('#tabs').innerHTML = Object.entries(tabs()).map(([k, [n, i]]) => `<button data-tab="${k}"${k === t ? ' aria-current="page"' : ''}>${icon(i)}<span>${n}</span></button>`).join('');
  tabs()[t][3]?.();
}
function setMode(m) { mode = m; store.set('mode', m); go(m === 'staff' ? 'desk' : 'more'); }
const actions = { ...guest.actions, ...staff.actions, 'close-sheet': closeSheet, staff: () => setMode('staff'), 'guest-mode': () => { mode = 'guest'; store.set('mode', mode); go('home'); } };

document.addEventListener('click', e => {
  const t = e.target.closest('[data-tab]'); if (t && t !== document.body) return go(t.dataset.tab);
  const a = e.target.closest('[data-act]'); if (a) actions[a.dataset.act]?.(a.dataset);
});
document.addEventListener('input', e => { if (e.target.name && e.target.type !== 'checkbox') e.target.dataset.typed = ''; });
document.addEventListener('submit', e => {
  const f = e.target.closest('[data-form]'); if (!f) return;
  f.querySelectorAll('[data-typed]').forEach(i => delete i.dataset.typed);
  e.preventDefault(); submit(f, v => (guest.forms[f.dataset.form] || staff.forms[f.dataset.form])(v, f, e));
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') closeSheet();
  const s = $('#sheet'); if (e.key !== 'Tab' || s.hidden) return;                 // keep the keyboard inside an open sheet
  const all = [...s.querySelectorAll('button,a,input:not([type=hidden]),select,textarea')], i = all.indexOf(document.activeElement);
  if (e.shiftKey ? i <= 0 : i === all.length - 1) { e.preventDefault(); all.at(e.shiftKey ? -1 : 0).focus(); }
});
// The check-out date follows the check-in date
document.addEventListener('change', e => {
  if (e.target.name !== 'checkin') return;
  const out = e.target.form.checkout; if (out.value <= e.target.value && e.target.value) { const d = new Date(e.target.value + 'T00:00:00Z'); d.setUTCDate(d.getUTCDate() + 1); out.value = d.toISOString().slice(0, 10); }
});

await guest.start(redraw('guest')); staff.start(redraw('staff'));
mode = await store.get('mode') === 'staff' ? 'staff' : 'guest';
go(mode === 'staff' ? 'desk' : 'home');
ready(() => closeSheet() || (tab !== Object.keys(tabs())[0] ? (go(Object.keys(tabs())[0]), true) : false));
