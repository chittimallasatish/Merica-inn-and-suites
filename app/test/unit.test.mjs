import test from 'node:test';
import assert from 'node:assert/strict';
import { today, hotelTime, canton, pickOffer, reminders, nights, breakfast } from '../src/dates.js';
import { ROOMS, bookingUrl } from '../src/data.js';

test('today is the hotel date, not the phone date', () => assert.equal(today(new Date('2027-01-01T03:00:00Z')), '2026-12-31'));
test('hotel times are right in winter, summer and on clock-change days', () => {
  assert.equal(hotelTime('2027-01-05', 17).toISOString(), '2027-01-05T23:00:00.000Z');
  assert.equal(hotelTime('2027-07-05', 8).toISOString(), '2027-07-05T13:00:00.000Z');
  assert.equal(hotelTime('2027-03-14', 8).toISOString(), '2027-03-14T13:00:00.000Z');
  assert.equal(hotelTime('2027-11-07', 8).toISOString(), '2027-11-07T14:00:00.000Z');
});
test('Canton is Thursday to Sunday before the first Monday', () => {
  assert.deepEqual(canton('2026-12-27'), { from: '2026-12-31', to: '2027-01-03' });
  assert.deepEqual(canton('2027-01-04'), { from: '2027-01-28', to: '2027-01-31' });
});
test('offer order: dated, then Canton, then everyday', () => {
  const o = [{ from: '2026-12-28', to: '2027-01-01', title: 'NY', text: '' }];
  assert.equal(pickOffer(o, '2026-12-28').title, 'NY');
  assert.match(pickOffer(o, '2026-12-27').title, /^Canton First Monday: December 31 to January 3/);
  assert.equal(pickOffer(o, '2027-01-05').title, 'Book direct and get 10% off');
});
test('reminders skip times that have passed', () => {
  const s = { checkin: '2027-01-05', checkout: '2027-01-07' };
  assert.equal(reminders(s, new Date('2027-01-01T00:00:00Z')).length, 2);
  assert.deepEqual(reminders(s, new Date('2027-01-06T00:00:00Z')).map(r => r.id), [2]);
});
test('booking link carries the room and dates', () => {
  const u = new URL(bookingUrl(ROOMS[0], { checkin: '2027-01-05', checkout: '2027-01-07', adults: 2, kids: 1 }));
  assert.equal(u.searchParams.get('rid'), ROOMS[0].rid); assert.equal(u.searchParams.get('checkout'), '2027-01-07'); assert.equal(u.searchParams.get('kids'), '1');
  assert.equal(new Set(ROOMS.map(r => r.rid)).size, 8);
});
test('nights and New Year breakfast', () => { assert.equal(nights('2026-12-31', '2027-01-02'), 2); assert.match(breakfast('2027-01-01'), /10 AM/); assert.match(breakfast('2027-01-02'), /9 AM/); });
