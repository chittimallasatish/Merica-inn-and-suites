// Hotel dates. Everything is in hotel time (Texas), whatever time zone the phone is in.
export const TZ = 'America/Chicago';
const pad = n => String(n).padStart(2, '0');
const parts = (d, opt) => Object.fromEntries(new Intl.DateTimeFormat('en-US', { timeZone: TZ, hourCycle: 'h23', ...opt }).formatToParts(d).map(p => [p.type, p.value]));

export function today(now = new Date()) {
  const p = parts(now, { year: 'numeric', month: '2-digit', day: '2-digit' });
  return `${p.year}-${p.month}-${p.day}`;
}
export function addDays(s, n) {
  const d = new Date(s + 'T00:00:00Z'); d.setUTCDate(d.getUTCDate() + n);
  return d.toISOString().slice(0, 10);
}
export const nights = (a, b) => Math.round((Date.parse(b + 'T00:00:00Z') - Date.parse(a + 'T00:00:00Z')) / 864e5);
export const isDate = s => /^\d{4}-\d{2}-\d{2}$/.test(s || '') && !isNaN(Date.parse(s + 'T00:00:00Z'));

// The moment it is hh:mm at the hotel on that date (right on both sides of a clock change).
export function hotelTime(date, hh, mm = 0) {
  const want = Date.parse(`${date}T${pad(hh)}:${pad(mm)}:00Z`);
  let t = want;
  for (let i = 0; i < 2; i++) {
    const p = parts(new Date(t), { year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' });
    t += want - Date.parse(`${p.year}-${p.month}-${p.day}T${p.hour}:${p.minute}:00Z`);
  }
  return new Date(t);
}
export function nice(s, opt = { weekday: 'short', month: 'short', day: 'numeric' }) {
  if (!s) return '';
  const d = new Date(s.length <= 10 ? s + 'T12:00:00Z' : s);
  return isNaN(d) ? '' : new Intl.DateTimeFormat('en-US', { timeZone: s.length <= 10 ? 'UTC' : TZ, ...opt }).format(d);
}
export const niceLong = s => nice(s, { month: 'long', day: 'numeric' });
export const niceYear = s => nice(s, { month: 'short', day: 'numeric', year: 'numeric' });

// Canton First Monday: Thursday to Sunday before the first Monday of the month.
export function canton(day) {
  const y = +day.slice(0, 4), m = +day.slice(5, 7) - 1;
  for (let i = 0; i < 3; i++) {
    const d = new Date(Date.UTC(y, m + i, 1)); d.setUTCDate(1 + (8 - d.getUTCDay()) % 7);
    const mon = d.toISOString().slice(0, 10), sun = addDays(mon, -1);
    if (sun >= day) return { from: addDays(mon, -4), to: sun };
  }
}
// Same order as the website banner: a dated offer, then a Canton weekend within 14 days, then the everyday offer.
export function pickOffer(offers, day) {
  const o = (offers || []).find(x => day >= x.from && day <= x.to);
  if (o) return o;
  const c = canton(day);
  if (c && day >= addDays(c.from, -14)) return { title: `Canton First Monday: ${niceLong(c.from)} to ${niceLong(c.to)}`, text: 'Rooms fill up early. Book direct and get 10% off.' };
  return { title: 'Book direct and get 10% off', text: 'In this app or by phone at (903) 873-7500.' };
}
export const breakfast = day => day === '2027-01-01' ? '6 AM to 10 AM' : '6 AM to 9 AM';

// Phone reminders for a saved stay. Times already past are left out.
export function reminders(stay, now = new Date()) {
  return [
    { id: 1, at: hotelTime(addDays(stay.checkin, -1), 17), title: 'Your stay starts tomorrow', body: 'Check-in is from 3 PM at 3135 Goodnight Blvd, Wills Point. The front desk is open 24 hours.' },
    { id: 2, at: hotelTime(stay.checkout, 8), title: 'Check-out is at 12 PM today', body: 'Merica Rewards members who booked direct can ask the front desk for free late check-out until 1 PM, when available.' }
  ].filter(r => r.at > now);
}
