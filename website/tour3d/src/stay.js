// Dates and guests the visitor picked. They only travel to Cloudbeds inside the booking link.
const DAY = 864e5;
export const toDate = s => new Date(s + 'T12:00:00Z');
export const addDays = (s, n) => new Date(+toDate(s) + n * DAY).toISOString().slice(0, 10);
// today at the hotel (Central time), wherever the guest is
export const today = () => new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Chicago' }).format(new Date());

// Returns [field, message], or null when the stay is fine. No dates at all is fine: Cloudbeds asks for them.
export function problem({ checkin, checkout, adults, children }, room) {
  const ok = s => /^\d{4}-\d\d-\d\d$/.test(s) && !isNaN(toDate(s));
  if (checkin || checkout) {
    if (!ok(checkin || '')) return ['checkin', 'Choose a check-in date, or clear both dates.'];
    if (checkin < today()) return ['checkin', 'Choose a check-in date from today onward.'];
    if (!ok(checkout || '')) return ['checkout', 'Choose a check-out date.'];
    if (checkout <= checkin) return ['checkout', 'Check-out needs to be after check-in.'];
  }
  if (room && adults + children > room.sleeps) return ['adults', `This room sleeps ${room.sleeps}. Choose fewer guests or another room.`];
  return null;
}
