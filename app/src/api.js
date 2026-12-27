// All server calls. Every call resolves to an object with ok and, when it failed, a sentence to show.
import { secret } from './native.js';
export const BASE = import.meta.env.VITE_API_BASE || '';
const OFFLINE = 'No internet connection. Check your signal and try again.';
const SLOW = 'This is taking longer than usual. Please try again.';
const BROKE = 'Something went wrong on our side. Please try again, or call (903) 873-7500.';

async function call(path, { body, headers = {}, tokenKey } = {}) {
  const token = tokenKey && await secret.get(tokenKey);
  const ctl = new AbortController(); const timer = setTimeout(() => ctl.abort(), 20000);
  try {
    const r = await fetch(BASE + path, {
      method: body ? 'POST' : 'GET', signal: ctl.signal, credentials: 'omit',
      headers: { ...headers, ...(body && { 'Content-Type': 'application/json' }), ...(token && { 'X-Merica-Token': token }) },
      body: body && JSON.stringify(body)
    });
    const j = await r.json().catch(() => null);
    if (!j || typeof j !== 'object') return { ok: false, error: BROKE, status: r.status };
    if (!j.ok && !j.error) j.error = BROKE;
    if (tokenKey && r.ok && j.token) await secret.set(tokenKey, j.token);
    if (tokenKey && token && (r.status === 401 || j.signed_in === false)) { await secret.del(tokenKey); j.signedOut = true; }
    return Object.assign(j, { status: r.status });
  } catch (e) {
    return { ok: false, error: e.name === 'AbortError' ? SLOW : OFFLINE, status: 0 };
  } finally { clearTimeout(timer); }
}
const q = o => Object.entries(o || {}).map(([k, v]) => '&' + k + '=' + encodeURIComponent(v)).join('');
const rewards = tokenKey => ({
  get: (a, params) => call('/api/app.php?action=' + a + q(params), { tokenKey }),
  post: (a, body) => call('/api/app.php?action=' + a, { body: body || {}, headers: { 'X-Merica': '1' }, tokenKey })
});
export const guest = rewards('member');
export const desk = rewards('desk');
export const pms = {
  get: (a, params) => call('/pms/api/app.php?a=' + a + q(params), { tokenKey: 'pms' }),
  post: (a, body = {}) => call('/pms/api/app.php?a=' + a, { body, tokenKey: 'pms', headers: { 'X-PMS': '1', 'X-Idem': crypto.randomUUID() } })
};
export const live = () => call('/api/live.php').then(j => j.generated ? j : null);
