import { esc } from './ui.js';
// Sign in with a 6-digit code sent by email. One form for guests and one for the rewards desk; only the wording differs.
export function codeForm(kind, step) {
  if (step?.email) return `<form class="card" data-form="${kind}-code" novalidate>
    <h2>Enter your code</h2><p class="muted">We sent a 6-digit code to ${esc(step.email)}. It works for 10 minutes. Check your spam folder too.</p>
    <label>6-digit code<input name="code" inputmode="numeric" autocomplete="one-time-code" maxlength="6" required></label>
    ${kind === 'member' ? `<div class="two"><label>First name<input name="first_name" autocomplete="given-name"></label><label>Last name<input name="last_name" autocomplete="family-name"></label></div>
    <p class="fine">Names are only needed if you are new.</p>
    <label class="check"><input type="checkbox" name="marketing"> Email me member offers, about once a month</label>` : ''}
    <button class="btn" type="submit">Sign in</button><p class="msg" role="alert"></p>
    <button class="link" type="button" data-act="${kind}-restart">Use a different email</button></form>`;
  return `<form class="card" data-form="${kind}-email" novalidate>
    <h2>${kind === 'member' ? 'Sign in or join' : 'Rewards desk sign-in'}</h2>
    <p class="muted">${kind === 'member' ? 'No password needed. We email you a 6-digit code. If you are new, the same steps make your free account.' : 'Use the email a manager added to the staff list. We send a 6-digit code to it.'}</p>
    <label>Email<input name="email" type="email" inputmode="email" autocomplete="email" autocapitalize="none" required></label>
    <button class="btn" type="submit">Email me a code</button><p class="msg" role="alert"></p></form>`;
}
export async function sendCode(api, purpose, email) {
  email = email.trim().toLowerCase();
  if (!/^\S+@\S+\.\S+$/.test(email)) return { error: 'Enter a valid email address.' };
  const j = await api.post('request_code', { email, purpose });
  return j.ok ? { email } : { error: j.error };
}
export async function checkCode(api, purpose, email, f) {
  const code = (f.code || '').replace(/\D/g, '');
  if (code.length !== 6) return 'Enter the 6-digit code from the email.';
  const j = await api.post('verify_code', { email, code, purpose, first_name: f.first_name || '', last_name: f.last_name || '', ...(f.marketing && { marketing: true }) });
  return j.ok ? '' : j.error;
}
