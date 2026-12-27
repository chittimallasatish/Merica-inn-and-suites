// Staff side. Two separate sign-ins, because the hotel has two systems:
//   Rewards desk: emailed code, roles manager / front desk.   Rooms and repairs: PMS email and password.
import { desk, pms, BASE } from './api.js';
import { today, addDays, niceYear, isDate } from './dates.js';
import { esc, num, icon, sheet, closeSheet, toast, row, loading, failed, $ } from './ui.js';
import { secret, scan, openUrl, tap } from './native.js';
import { codeForm, sendCode, checkCode } from './signin.js';

const S = { step: null, desk: null, deskErr: null, me: null, prop: null, board: null, jobs: null, pmsErr: null, filter: 'all', q: '', found: null };
export const state = S;
let draw = () => {};
export const start = redraw => { draw = redraw; };

/* ---------------- rewards desk ---------------- */
export async function openDesk() {
  if (!await secret.get('desk')) { S.desk = false; return draw('desk'); }
  const j = await desk.get('admin_overview');
  S.deskErr = j.ok || j.status === 401 ? null : j; S.desk = j.ok ? j : j.status === 401 ? false : S.desk;
  draw('desk');
}
export function deskView() {
  if (S.deskErr && !S.desk) return `<div class="page"><h1>Rewards desk</h1>${failed(S.deskErr, 'desk-reload')}</div>`;
  if (S.desk === null) return `<div class="page"><h1>Rewards desk</h1>${loading}</div>`;
  if (!S.desk) return `<div class="page"><h1>Rewards desk</h1>${codeForm('desk', S.step)}</div>`;
  const d = S.desk, mgr = d.role === 'manager';
  return `<div class="page"><h1>Rewards desk</h1>
    ${d.program_enabled ? '' : '<p class="alert">Rewards are turned off in Settings. Points can\'t be changed right now.</p>'}
    <section class="card"><button class="btn first" data-act="desk-scan">${icon('scan')} Scan a guest's code</button>
      <form data-form="desk-find" novalidate><label>Or type a name, email, member number or reward code<input name="q" value="${esc(S.q)}" autocapitalize="none" autocomplete="off" enterkeyhint="search"></label><button class="btn line" type="submit">Find</button><p class="msg" role="alert"></p></form>
      ${S.found ? (S.found.length ? S.found.map(m => row(`${m.first_name} ${m.last_name}`.trim() || m.email, num(m.points) + ' points', `data-act="desk-member" data-id="${m.id}"`)).join('') : '<p class="muted">No member found.</p>') : ''}</section>
    <button class="card line-card" data-act="desk-add"><span><b>Add points for a stay</b><small>For a guest who booked by phone or at the desk.</small></span>${icon('chev')}</button>
    <section class="card"><h2>Stays to check</h2>${d.pending.length ? d.pending.map(s => row(`${s.first_name || ''} ${s.last_name || ''}`.trim() || s.m_email || s.guest_email || s.res_id, s.check_out ? niceYear(s.check_out) : s.res_id, `data-act="desk-stay" data-id="${s.id}"`)).join('') : '<p class="muted">Nothing is waiting.</p>'}</section>
    ${mgr ? `<section class="card"><h2>Approvals</h2>${d.approvals.length ? d.approvals.map(a => row(a.summary, '', `data-act="desk-approval" data-id="${a.id}"`)).join('') : '<p class="muted">Nothing is waiting.</p>'}</section>` : ''}
    <section class="card">${row('Signed in as', d.me)}${row('Role', d.role_name)}${row('Sign out of the rewards desk', '', 'data-act="desk-out"')}</section></div>`;
}
// A scanned or typed value: reward code, member card, or a search
async function lookup(text) {
  const v = text.trim(); if (!v) return 'Type something to look for.';
  if (/^MR-[0-9A-F]{4}-[0-9A-F]{4}$/i.test(v)) return useCode(v.toUpperCase());
  const q = v.replace(/^MERICA:/i, '');
  const j = await desk.get('admin_members', { q }); if (!j.ok) return j.error;
  S.q = q; S.found = j.members; draw('desk');
  if (j.members.length === 1) await member(j.members[0].id);
}
async function useCode(code) {
  const j = await desk.post('admin_use_code', { code }); if (!j.ok) return j.error;
  const r = j.preview;
  sheet(r.reward_name, `${row('Guest', `${r.first_name} ${r.last_name}`.trim() || r.email)}${row('Code', r.code)}${row('Made on', niceYear(r.created_at))}
    <form data-form="desk-use" novalidate><input type="hidden" name="code" value="${esc(r.code)}">${j.needs_date ? `<label>Night of the stay<input type="date" name="stay_date" value="${today()}" required></label>` : ''}<label>Note (optional)<input name="note"></label><button class="btn" type="submit">Mark as used</button><p class="msg" role="alert"></p></form><p class="fine">This does not change the booking. Add the free night or late check-out in Cloudbeds too.</p>`);
}
async function member(id) {
  const j = await desk.get('admin_member', { id }); if (!j.ok) return toast(j.error);
  const m = j.member, codes = j.redemptions.filter(r => r.status === 'issued');
  sheet(`${m.first_name} ${m.last_name}`.trim() || m.email, `${row('Points', num(m.points))}${row('Status', j.tier.name)}${row('Member number', m.member_no)}${row('Email', m.email)}${m.phone ? row('Phone', m.phone) : ''}
    ${codes.length ? `<h3>Reward codes ready to use</h3>${codes.map(r => row(r.reward_name, r.code, `data-act="desk-code" data-code="${esc(r.code)}"`)).join('')}` : ''}
    <h3>Last stays</h3>${j.stays.slice(0, 5).map(s => row(s.check_out ? niceYear(s.check_out) : s.res_id, s.status === 'posted' ? '+' + num(s.points) : s.status === 'pending' ? 'To check' : 'No points')).join('') || '<p class="muted">No stays yet.</p>'}
    <form data-form="desk-adjust" novalidate><h3>Add or take away points</h3><input type="hidden" name="member_id" value="${m.id}"><div class="two"><label>Points<input name="points" inputmode="text" placeholder="500 or -500"></label><label>Reason<input name="note"></label></div><button class="btn line" type="submit">Save points</button><p class="msg" role="alert"></p></form>`);
}

/* ---------------- rooms and repairs (PMS) ---------------- */
async function pmsReady() {
  if (!await secret.get('pms')) { S.me = false; return false; }
  if (S.me && S.prop) return true;
  const j = await pms.get('me');
  if (!j.ok) { S.pmsErr = j.status === 401 ? null : j; S.me = j.status === 401 ? false : null; return false; }
  S.pmsErr = null; S.me = j.user; S.prop = j.properties[0] || null; return !!S.prop;
}
export async function openRooms() {
  if (await pmsReady()) { const j = await pms.get('hk_board', { p: S.prop.id }); after(j, () => { S.board = j; }); }
  draw('rooms');
}
export async function openRepairs() {
  if (await pmsReady()) { const j = await pms.get('wo_list', { p: S.prop.id }); after(j, () => { S.jobs = j.work_orders; }); if (!S.board) { const b = await pms.get('hk_board', { p: S.prop.id }); if (b.ok) S.board = b; } }
  draw('repairs');
}
function after(j, good) { if (j.ok) { S.pmsErr = null; good(); } else if (j.status === 401) { S.me = false; S.board = S.jobs = null; } else S.pmsErr = j; }
const pmsLogin = title => `<div class="page"><h1>${title}</h1><form class="card" data-form="pms-login" novalidate><h2>Staff sign-in</h2><p class="muted">Use your Merica PMS email and password.</p>
  <label>Email<input name="email" type="email" autocomplete="username" autocapitalize="none" required></label><label>Password<input name="password" type="password" autocomplete="current-password" required></label>
  <button class="btn" type="submit">Sign in</button><p class="msg" role="alert"></p><button class="link" type="button" data-act="pms-forgot">Forgot your password?</button></form></div>`;
function gate(title, data, retry) {
  if (S.me === false) return pmsLogin(title);
  if (S.pmsErr && !data) return `<div class="page"><h1>${title}</h1>${failed(S.pmsErr, retry)}</div>`;
  if (S.me && !S.prop) return `<div class="page"><h1>${title}</h1><section class="card"><p>Your account has no hotel yet. Ask a manager to add you in the PMS.</p></section></div>`;
  if (!data) return `<div class="page"><h1>${title}</h1>${loading}</div>`;
}
const LABEL = { clean: 'Clean', dirty: 'Dirty', inspected: 'Inspected' };
const role = () => S.prop?.role;
const canHk = () => ['owner', 'manager', 'housekeeping'].includes(role());
const canFix = () => ['owner', 'manager', 'maintenance'].includes(role());
const canReport = () => role() !== 'maintenance';
export function roomsView() {
  const g = gate('Rooms', S.board, 'rooms-reload'); if (g) return g;
  const all = S.board.rooms, count = k => all.filter(r => is(r, k)).length;
  const is = (r, k) => k === 'all' || (k === 'out' ? r.out_of_order : r.hk_status === k);
  const list = all.filter(r => is(r, S.filter)), floors = [...new Set(list.map(r => r.floor))];
  const taskOf = Object.fromEntries((S.board.tasks || []).filter(t => t.status !== 'done').map(t => [t.room_id, t]));
  return `<div class="page"><h1>Rooms</h1>${S.pmsErr ? `<p class="alert">${esc(S.pmsErr.error)}</p>` : ''}
    <div class="chips" role="group" aria-label="Show">${[['all', 'All'], ['dirty', 'Dirty'], ['clean', 'Clean'], ['inspected', 'Inspected'], ['out', 'Out of order']].map(([k, t]) => `<button data-act="rooms-filter" data-k="${k}" aria-pressed="${S.filter === k}">${t} ${count(k)}</button>`).join('')}</div>
    ${floors.map(f => `<h2 class="group">Floor ${esc(f)}</h2><div class="grid">${list.filter(r => r.floor === f).map(r => `<button class="tile ${r.out_of_order ? 'out' : esc(r.hk_status)}" data-act="hk-room" data-id="${r.id}"><b>${esc(r.number)}</b><span>${r.out_of_order ? 'Out of order' : LABEL[r.hk_status] || esc(r.hk_status)}</span>${taskOf[r.id]?.assignee ? `<small>${esc(taskOf[r.id].assignee)}</small>` : ''}</button>`).join('')}</div>`).join('') || '<p class="muted">No rooms here.</p>'}
    <section class="card">${row('Signed in as', S.me.name || S.me.email)}${row('Sign out of rooms and repairs', '', 'data-act="pms-out"')}</section></div>`;
}
export function repairsView() {
  const g = gate('Repairs', S.jobs, 'repairs-reload'); if (g) return g;
  return `<div class="page"><h1>Repairs</h1>${S.pmsErr ? `<p class="alert">${esc(S.pmsErr.error)}</p>` : ''}
    ${canReport() ? `<button class="btn" data-act="report">Report a problem</button>` : ''}
    <section class="card"><h2>Open</h2>${S.jobs.length ? S.jobs.map(w => row(`${w.room ? 'Room ' + w.room + ': ' : ''}${w.title}`, w.status === 'in_progress' ? 'In progress' : w.priority === 'urgent' ? 'Urgent' : w.priority === 'high' ? 'High' : '', `data-act="job" data-id="${w.id}"`)).join('') : '<p class="muted">No open repairs.</p>'}</section></div>`;
}
function reportSheet(roomId) {
  sheet('Report a problem', `<form data-form="report" novalidate><label>Room<select name="room_id"><option value="">Not a guest room</option>${(S.board?.rooms || []).map(r => `<option value="${r.id}"${+roomId === r.id ? ' selected' : ''}>${esc(r.number)}</option>`).join('')}</select></label>
    <label>What is wrong?<input name="title" maxlength="120" placeholder="Sink is leaking" required></label><label>More details (optional)<textarea name="description" rows="3"></textarea></label>
    <label>How soon?<select name="priority"><option value="normal">Normal</option><option value="high">High</option><option value="urgent">Urgent</option><option value="low">Low</option></select></label>
    <label class="check"><input type="checkbox" name="takes_room_out"> Take this room out of order until it is fixed</label><button class="btn" type="submit">Send</button><p class="msg" role="alert"></p></form>`);
}
async function jobSave(w, change) {
  const j = await pms.post('wo_save', { p: S.prop.id, id: w.id, title: w.title, description: w.description, priority: w.priority, assigned_to: w.assigned_to, resolution: w.resolution, status: w.status, ...change });
  if (!j.ok) return j.error; closeSheet(); S.board = null; await openRepairs();
}

export const actions = {
  'desk-reload': () => { S.desk = null; S.deskErr = null; draw('desk'); openDesk(); },
  'desk-restart': () => { S.step = null; draw('desk'); },
  'desk-scan': async () => { const t = await scan("Point the camera at the guest's code"); if (t === null) return toast('The camera scanner is not available here. Type the code instead.'); if (t) { tap(); const e = await lookup(t); if (e) toast(e); } },
  'desk-member': d => member(d.id),
  'desk-code': async d => { const e = await useCode(d.code); if (e) toast(e); },
  'desk-add': () => sheet('Add points for a stay', `<form data-form="desk-add" novalidate><label>Guest's email<input name="email" type="email" autocapitalize="none" required></label><div class="two"><label>First name<input name="first_name"></label><label>Last name<input name="last_name"></label></div>
    <label>Reservation number<input name="res_id" autocapitalize="characters" autocomplete="off" required></label><div class="two"><label>Check-in<input type="date" name="check_in" value="${addDays(today(), -1)}"></label><label>Check-out<input type="date" name="check_out" value="${today()}"></label></div>
    <label>Room charges before tax<input name="room_revenue" inputmode="decimal" placeholder="0.00" required></label>
    <label>How they booked<select name="source_type"><option value="direct">Direct: phone, desk or our website</option><option value="ota">Expedia, Booking.com or another site</option></select></label>
    <label>Rate<select name="rate_type"><option value="standard">Standard rate</option><option value="discounted">Discounted or long-stay rate</option></select></label>
    <button class="btn" type="submit">Save stay</button><p class="msg" role="alert"></p></form>`),
  'desk-stay': d => { const s = S.desk.pending.find(x => x.id == d.id); sheet('Check this stay', `<p>${esc(s.reason)}</p>${row('Guest', `${s.first_name || ''} ${s.last_name || ''}`.trim() || s.m_email || s.guest_email || 'Unknown')}${row('Reservation', s.res_id)}${s.rate_plan ? row('Rate', s.rate_plan) : ''}
    <form data-form="desk-award" novalidate><input type="hidden" name="stay_id" value="${s.id}"><div class="two"><label>Check-in<input type="date" name="check_in" value="${esc(s.check_in || '')}"></label><label>Check-out<input type="date" name="check_out" value="${esc(s.check_out || '')}"></label></div><label>Room charges before tax<input name="room_revenue" inputmode="decimal" value="${+s.room_revenue || ''}"></label><button class="btn" type="submit">Give points</button><p class="msg" role="alert"></p></form>
    <form data-form="desk-nopoints"><input type="hidden" name="stay_id" value="${s.id}"><button class="btn line" type="submit">No points</button><p class="msg" role="alert"></p></form>`); },
  'desk-approval': d => { const a = S.desk.approvals.find(x => x.id == d.id); sheet('Approve this change?', `<p>${esc(a.summary)}</p>${row('Asked by', a.requested_by)}<form data-form="desk-approve"><input type="hidden" name="id" value="${a.id}"><button class="btn" type="submit">Approve</button><p class="msg" role="alert"></p></form><form data-form="desk-decline"><input type="hidden" name="id" value="${a.id}"><button class="btn line" type="submit">Decline</button><p class="msg" role="alert"></p></form>`); },
  'desk-out': async () => { await desk.post('logout'); await secret.del('desk'); Object.assign(S, { desk: false, step: null, found: null, q: '' }); draw('desk'); },
  'rooms-reload': () => { S.pmsErr = null; draw('rooms'); openRooms(); },
  'repairs-reload': () => { S.pmsErr = null; draw('repairs'); openRepairs(); },
  'rooms-filter': d => { S.filter = d.k; draw('rooms'); },
  'hk-room': d => { const r = S.board.rooms.find(x => x.id == d.id); sheet('Room ' + r.number, `${row('Type', r.room_type)}${row('Now', r.out_of_order ? 'Out of order' : LABEL[r.hk_status] || r.hk_status)}${r.oo_reason ? row('Reason', r.oo_reason) : ''}
    ${canHk() ? `<form data-form="hk-set"><input type="hidden" name="room_id" value="${r.id}">${['clean', 'inspected', 'dirty'].filter(k => k !== r.hk_status).map((k, i) => `<button class="btn ${i ? 'line' : ''}" type="submit" name="status" value="${k}">Mark ${LABEL[k].toLowerCase()}</button>`).join('')}<p class="msg" role="alert"></p></form>` : ''}
    ${canReport() ? `<button class="btn line" data-act="report" data-id="${r.id}">Report a problem</button>` : ''}`); },
  report: d => reportSheet(d.id),
  job: d => { const w = S.jobs.find(x => x.id == d.id); sheet(w.room ? 'Room ' + w.room : 'Repair', `<p><b>${esc(w.title)}</b></p>${w.description ? `<p>${esc(w.description)}</p>` : ''}${row('Reported', niceYear(w.created_at))}${w.assignee ? row('Assigned to', w.assignee) : ''}
    ${canFix() ? `<form data-form="job-done"><input type="hidden" name="id" value="${w.id}"><label>What was done (optional)<input name="resolution" value="${esc(w.resolution || '')}"></label><button class="btn" type="submit">Mark fixed</button><p class="msg" role="alert"></p></form>${w.status === 'open' ? `<form data-form="job-start"><input type="hidden" name="id" value="${w.id}"><button class="btn line" type="submit">Start work</button><p class="msg" role="alert"></p></form>` : ''}` : ''}`); },
  'pms-forgot': async () => { const e = $('[data-form=pms-login] [name=email]').value.trim(); if (!/^\S+@\S+\.\S+$/.test(e)) return toast('Type your email first.'); const j = await pms.post('forgot', { email: e }); toast(j.ok ? 'If that email has an account, a link to choose a new password is on its way.' : j.error); },
  'pms-out': async () => { await pms.post('logout'); await secret.del('pms'); Object.assign(S, { me: false, prop: null, board: null, jobs: null }); draw('rooms'); },
  'pms-site': () => openUrl(BASE + '/pms/')
};
const amount = v => { const n = Number(String(v || '').replace(/[$,\s]/g, '')); return Number.isFinite(n) ? n : NaN; };
const done = async (j, msg) => { if (!j.ok) return j.error; closeSheet(); toast(j.message || msg); await openDesk(); };
export const forms = {
  'desk-email': async f => { const r = await sendCode(desk, 'admin', f.email); if (r.error) return r.error; S.step = r; draw('desk'); $('[name=code]')?.focus(); },
  'desk-code': async f => { const e = await checkCode(desk, 'admin', S.step.email, f); if (e) return e; S.step = null; S.desk = null; await openDesk(); },
  'desk-find': f => lookup(f.q),
  'desk-use': async f => { const j = await desk.post('admin_use_code', { ...f, confirm: true }); return done(j, 'Marked as used.'); },
  'desk-add': async f => {
    const room_revenue = amount(f.room_revenue);
    if (!isDate(f.check_in) || !isDate(f.check_out) || f.check_out <= f.check_in) return 'Check the dates.';
    if (!(room_revenue > 0)) return 'Enter the room charges before tax.';
    return done(await desk.post('admin_add_stay', { ...f, room_revenue }), 'Saved.');
  },
  'desk-award': async f => { const room_revenue = amount(f.room_revenue); if (!(room_revenue > 0)) return 'Enter the room charges before tax.'; return done(await desk.post('admin_decide', { ...f, room_revenue, decision: 'award' }), 'Points added.'); },
  'desk-nopoints': async f => done(await desk.post('admin_decide', { ...f, decision: 'no_points' }), 'Marked as no points.'),
  'desk-approve': async f => done(await desk.post('admin_approval_decide', { ...f, decision: 'approve' }), 'Approved.'),
  'desk-decline': async f => done(await desk.post('admin_approval_decide', { ...f, decision: 'decline' }), 'Declined.'),
  'desk-adjust': async f => { const points = amount(f.points); if (!Number.isInteger(points) || !points) return 'Enter a whole number of points.'; if (!f.note.trim()) return 'Enter a reason.'; return done(await desk.post('admin_adjust', { ...f, points }), 'Points saved.'); },
  'pms-login': async f => {
    if (!f.email || !f.password) return 'Enter your email and password.';
    const j = await pms.post('login', f); if (!j.ok) return j.error;
    if (j.must_change_pw) { await pms.post('logout'); await secret.del('pms'); setTimeout(() => sheet('Choose your own password first', '<p>This is a one-time password. Sign in to the PMS website once, choose your own password, then come back here.</p><button class="btn" data-act="pms-site">Open the PMS</button>')); return; }
    S.me = null; S.prop = null; await openRooms(); draw('repairs'); openRepairs();
  },
  'hk-set': async (f, form, ev) => { const status = ev.submitter?.value; const j = await pms.post('hk_set', { p: S.prop.id, room_id: +f.room_id, status }); if (!j.ok) return j.error; tap(); closeSheet(); toast('Marked ' + status + '.'); await openRooms(); },
  report: async f => {
    if (!f.title.trim()) return 'Say what is wrong.';
    if (f.takes_room_out && !f.room_id) return 'Choose the room first.';
    const j = await pms.post('wo_save', { p: S.prop.id, ...f, room_id: +f.room_id || 0, takes_room_out: !!f.takes_room_out }); if (!j.ok) return j.error;
    closeSheet(); toast('Reported.'); S.board = null; await Promise.all([openRooms(), openRepairs()]);
  },
  'job-done': f => jobSave(S.jobs.find(x => x.id == f.id), { status: 'done', resolution: f.resolution }),
  'job-start': f => jobSave(S.jobs.find(x => x.id == f.id), { status: 'in_progress' })
};
