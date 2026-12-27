export const $ = (s, r = document) => r.querySelector(s);
export const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
export const num = n => Number(n || 0).toLocaleString('en-US');
const P = {
  home: 'M4 11l8-7 8 7v9h-5v-6H9v6H4z', bed: 'M3 19v-8h18v8M3 16h18M5 11V6h14v5M8 11V9h8v2', card: 'M3 6h18v12H3zM3 10h18M7 15h4',
  map: 'M12 21s7-6.2 7-11a7 7 0 10-14 0c0 4.8 7 11 7 11zM12 12.5a2.5 2.5 0 100-5 2.5 2.5 0 000 5z', more: 'M4 7h16M4 12h16M4 17h16',
  scan: 'M4 8V4h4M16 4h4v4M20 16v4h-4M8 20H4v-4M7 12h10', tool: 'M14 6a4 4 0 015-1l-3 3 1 2 2 1 3-3a4 4 0 01-6 5l-8 8-3-3 8-8a4 4 0 011-4z', chev: 'M9 5l7 7-7 7', close: 'M6 6l12 12M18 6L6 18'
};
export const icon = n => `<svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="${P[n]}"/></svg>`;

let timer;
export function toast(text) { const t = $('#toast'); t.textContent = text; t.classList.add('on'); clearTimeout(timer); timer = setTimeout(() => t.classList.remove('on'), 3800); }

let back;
export function sheet(title, html) {
  const s = $('#sheet'); if (s.hidden) back = document.activeElement;
  s.innerHTML = `<div class="shade" data-act="close-sheet"></div><section role="dialog" aria-modal="true" aria-label="${esc(title)}"><div class="sheet-head"><h2>${esc(title)}</h2><button class="x" data-act="close-sheet" aria-label="Close">${icon('close')}</button></div>${html}</section>`;
  s.hidden = false; document.body.classList.add('locked'); $('.x', s).focus();
}
export function closeSheet() {
  const s = $('#sheet'); if (s.hidden) return false;
  s.hidden = true; s.innerHTML = ''; document.body.classList.remove('locked'); back?.isConnected && back.focus(); return true;
}
export const row = (label, value, attrs = '') => attrs
  ? `<button class="row" ${attrs}><span>${esc(label)}</span>${value ? `<b>${esc(value)}</b>` : ''}${icon('chev')}</button>`
  : `<div class="row"><span>${esc(label)}</span><b>${esc(value)}</b></div>`;
export const loading = '<p class="muted pad" role="status">Loading…</p>';
export const failed = (j, act) => `<div class="card" role="alert"><p>${esc(j.error)}</p><button class="btn line" data-act="${act}">Try again</button></div>`;
// Runs a form's action with the button locked, and shows the error under the form.
export async function submit(form, fn) {
  const b = $('button[type=submit]', form), m = $('.msg', form), label = b.textContent;
  m.textContent = ''; b.disabled = true; b.textContent = 'Please wait…';
  try { const err = await fn(Object.fromEntries(new FormData(form))); if (err) m.textContent = err; }
  finally { b.disabled = false; b.textContent = label; }
}
