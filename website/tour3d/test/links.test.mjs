import assert from 'node:assert';
import { ROOMS, HALL, SPOTS, STOPS, PLACES, bookingUrl, roomById } from '../src/data.js';
import { problem, today, addDays } from '../src/stay.js';
const t = today(), stay = { checkin: addDays(t, 5), checkout: addDays(t, 7), adults: 2, children: 1 };
// the owner's nine room links, exactly
const rids = { king: '173363917291722', 'king-shower': '173638737842402', suite: '173659767664769', 'queens-access': '173659916816605',
  'suite-access': '173669060075668', 'queens-shower': '173669109579960', 'suite-wheelchair': '173670731128980', queens: '173671383400659' };
assert.equal(ROOMS.length, 8);
for (const [id, rid] of Object.entries(rids)) assert.equal(bookingUrl(roomById(id)), `https://us2.cloudbeds.com/reservation/iDyq65?rid=${rid}`);
assert.equal(bookingUrl(HALL), 'https://us2.cloudbeds.com/reservation/iDyq65?rid=173668289118428');
assert.equal(bookingUrl(null), 'https://us2.cloudbeds.com/reservation/iDyq65');
assert.equal(bookingUrl(roomById('queens'), stay), `https://us2.cloudbeds.com/reservation/iDyq65?rid=173671383400659&checkin=${stay.checkin}&checkout=${stay.checkout}&adults=2&kids=1`);
const king = roomById('king'), ok = { ...stay, children: 0 };
assert.equal(problem(ok, king), null);
assert.equal(problem({ checkin: '', checkout: '', adults: 2, children: 0 }, king), null);
assert.equal(problem({ ...ok, checkout: '' }, king)[0], 'checkout');
assert.equal(problem({ ...ok, checkout: ok.checkin }, king)[0], 'checkout');
assert.equal(problem({ ...ok, checkin: addDays(t, -1) }, king)[0], 'checkin');
assert.equal(problem(stay, king)[0], 'adults');
const places = PLACES.map(p => p.id);
for (const s of SPOTS) assert.ok(s.label && (s.go ? places.includes(s.go) : s.title && s.text), s.id);
for (const s of STOPS) assert.ok(places.includes(s.place));
// no prices or room sizes anywhere in the tour, except the published late check-out fee
assert.deepEqual(JSON.stringify([ROOMS, HALL, SPOTS, STOPS]).match(/\$\d+|sq\.? ?f\w*/g), ['$25']);
console.log('links: all checks passed');
