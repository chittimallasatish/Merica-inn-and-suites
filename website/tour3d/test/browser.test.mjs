// Runs the built page in Chromium: desktop, phone, keyboard only, slow connection and no-3D devices.
import pw from 'playwright'; import assert from 'node:assert'; import { mkdirSync } from 'node:fs'; import { serve } from './server.mjs'; import { PLACES, STOPS } from '../src/data.js';
const only = process.argv[2]; mkdirSync('test/shots', { recursive: true });
const server = await serve(8125), U = 'http://localhost:8125/tour';
const browser = await pw.chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const day = n => new Date(Date.now() + n * 864e5).toISOString().slice(0, 10);
let failed = 0;
async function test(name, opts, run) {
  if (only && !name.includes(only)) return;
  const { hw = 8, slow, nogl, ...ctx } = opts, c = await browser.newContext({ viewport: { width: 1280, height: 760 }, ...ctx }), p = await c.newPage(), errors = [];
  p.on('pageerror', e => errors.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/404/.test(m.text())) errors.push(m.text()); });
  await c.route('https://us2.cloudbeds.com/**', r => r.fulfill({ contentType: 'text/html', body: 'cloudbeds' }));
  await p.addInitScript(([hw, slow, nogl]) => {
    Object.defineProperty(navigator, 'hardwareConcurrency', { value: hw }); if (slow) Object.defineProperty(navigator, 'connection', { value: { effectiveType: '3g', saveData: false } });
    if (nogl) HTMLCanvasElement.prototype.getContext = () => null; window.seen = []; addEventListener('merica-tour', e => window.seen.push(e.detail));
  }, [hw, slow, nogl]);
  const requests = []; p.on('request', r => requests.push(r.url()));
  try { await p.goto(U); await run(p, c, requests); assert.deepEqual(errors, []); console.log('PASS', name); }
  catch (e) { failed++; console.log('FAIL', name, '\n  ', e.message.split('\n').slice(0, 6).join('\n   ')); await p.screenshot({ path: `test/shots/fail-${name.replace(/\W+/g, '-')}.png` }); }
  await c.close();
}
const shot = (p, n) => p.screenshot({ path: `test/shots/${n}.png` });
const ready = p => p.waitForFunction(() => window.mericaTour && document.querySelector('.t3-load').hidden, null, { timeout: 30000 });
const events = (p, n) => p.evaluate(n => window.seen.filter(e => e.event === n), n);
const overflow = p => p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
const phone = { ...pw.devices['iPhone 13'], defaultBrowserType: undefined };

await test('list: every room books, page stays light', {}, async (p, c, req) => {
  assert.equal(await p.locator('[data-book]').count(), 8); assert.equal(await p.locator('h1').count(), 1);
  assert.ok(!req.some(u => /tour-3d/.test(u)), '3D code must not load before the tour starts');
  for (const a of await p.locator('[data-book]').all()) assert.match(await a.getAttribute('href'), /iDyq65\?rid=\d{15}$/);
  await p.locator('[data-book=suite-wheelchair]').click(); await p.fill('[name=checkin]', day(20)); await p.fill('[name=checkout]', day(22)); await p.selectOption('[name=adults]', '3');
  const [pop] = await Promise.all([c.waitForEvent('page'), p.click('.t3-book a.btn-red')]);
  assert.equal(pop.url(), `https://us2.cloudbeds.com/reservation/iDyq65?rid=173670731128980&checkin=${day(20)}&checkout=${day(22)}&adults=3&kids=0`);
  assert.deepEqual((await events(p, 'tour_book_click'))[0], { event: 'tour_book_click', room: 'suite-wheelchair', source: 'list', has_dates: true });
  assert.ok(await p.locator('[data-hall=book]').getAttribute('href').then(h => h.endsWith('rid=173668289118428'))); await p.keyboard.press('Escape'); await p.screenshot({ path: 'test/shots/page.png', fullPage: true });
});
await test('booking: mistakes are explained', {}, async p => {
  await p.locator('[data-book=king]').click(); await p.selectOption('[name=adults]', '3'); await p.click('.t3-book a.btn-red');
  assert.match(await p.textContent('.t3-err'), /sleeps 2/); assert.equal((await events(p, 'tour_book_click')).length, 0);
  await p.selectOption('[name=adults]', '2'); assert.equal(await p.textContent('.t3-err'), ''); assert.ok((await p.getAttribute('.t3-book a.btn-red', 'href')).endsWith('rid=173363917291722'));
});
await test('desktop: lobby to king room to Cloudbeds', {}, async (p, c) => {
  await p.click('[data-tour=walk]'); await ready(p); await p.waitForTimeout(400); await shot(p, 'desk-lobby');
  await p.keyboard.down('w'); await p.waitForTimeout(900); await p.keyboard.up('w'); assert.ok(await p.evaluate(() => mericaTour.me.z < 6), 'W walks forward');
  const yaw = await p.evaluate(() => mericaTour.me.yaw); await p.mouse.move(640, 500); await p.mouse.down(); await p.mouse.move(800, 500, { steps: 4 }); await p.mouse.up(); assert.ok(await p.evaluate(() => mericaTour.me.yaw) > yaw, 'drag looks around');
  await p.click('.t3-mini'); await shot(p, 'desk-map'); await p.click('.t3-places [data-go=hall]'); await p.waitForFunction(() => mericaTour.zone === 'hall' && !mericaTour.flying, null, { timeout: 20000 }); await shot(p, 'desk-hall');
  await p.evaluate(() => document.querySelector('[data-spot=door-king]').click()); await p.waitForFunction(() => mericaTour.zone === 'king' && !mericaTour.flying, null, { timeout: 20000 }); await p.waitForTimeout(500); await shot(p, 'desk-king');
  await p.click('[data-spot=k-bed]'); await shot(p, 'desk-spot'); assert.match(await p.textContent('.t3-card'), /sleeps 2/); await p.keyboard.press('Escape');
  await p.click('.t3-foot .btn-red'); assert.equal(await p.inputValue('[name=room]'), 'king'); await p.fill('[name=checkin]', day(10)); assert.equal(await p.inputValue('[name=checkout]'), day(11)); await shot(p, 'desk-book');
  const [pop] = await Promise.all([c.waitForEvent('page'), p.click('.t3-book a.btn-red')]); assert.match(pop.url(), /rid=173363917291722&checkin=.*&adults=2&kids=0$/);
  assert.equal((await events(p, 'tour_room_view'))[0].room, 'king'); assert.equal((await events(p, 'tour_start')).length, 1);
});
await test('walls: nobody walks through them', {}, async p => {
  await p.click('[data-tour=walk]'); await ready(p);
  const bad = await p.evaluate(() => { const t = mericaTour; t.pause(); const out = []; for (const [x, z, a] of [[1.5, 6.2, 180], [0, 1, 90], [1, 3, 90], [5, 1, -90], [6, 4.5, 180], [6, -1, 20], [0, -9.9, 0], [-5, -5, 90], [-8.5, -4, 0], [-10, -1, 90], [8.4, 1.4, 90], [8.85, 5, -90], [9.4, 7.6, 180], [9.2, 1.4, -90], [20.45, 5, 90], [21.2, 7.4, 180], [18, -1, -90], [15, -1, 0], [15, -1, 180]]) { let q = { x, z }; const r = a * Math.PI / 180; for (let i = 0; i < 300; i++) { const n = { x: q.x - Math.sin(r) * .05, z: q.z - Math.cos(r) * .05 }; if (!t.free(n.x, n.z)) break; q = n; if (i === 299) out.push([x, z, a]); } } return out; });
  assert.deepEqual(bad, []);
  // every place and guided stop is standing room
  assert.deepEqual(await p.evaluate(a => a.filter(q => !mericaTour.free(...q)), [...PLACES.flatMap(a => [a.pos, ...a.gate]), ...STOPS.flatMap(s => s.path.slice(1))]), []);
});
await test('places: every one can be reached from every other', { reducedMotion: 'reduce' }, async p => {
  await p.click('[data-tour=walk]'); await ready(p);
  for (const a of PLACES) for (const b of PLACES) if (a !== b) for (const id of [a.id, b.id]) { await p.evaluate(id => mericaTour.go(id), id); await p.waitForFunction(id => mericaTour.zone === id && !mericaTour.flying, id, { timeout: 5000 }); }
});
await test('phone: touch walk, room, booking', phone, async (p, c) => {
  assert.ok(await overflow(p) <= 0); await shot(p, 'phone-page'); await p.tap('[data-tour=walk]'); await ready(p); await p.waitForTimeout(500); await shot(p, 'phone-lobby');
  const b = await p.locator('.t3-stick').boundingBox(), cdp = await c.newCDPSession(p), at = (x, y) => [{ x, y, id: 1 }], cx = b.x + b.width / 2, cy = b.y + b.height / 2;
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: at(cx, cy) }); await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: at(cx, cy - 45) }); await p.waitForTimeout(900); await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  assert.ok(await p.evaluate(() => mericaTour.me.z < 6), 'the circle walks'); assert.equal(await p.evaluate(() => mericaTour.stick.y), 0);
  const yaw = await p.evaluate(() => mericaTour.me.yaw); await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: at(250, 330) }); for (const x of [230, 200, 160]) await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: at(x, 330) }); await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); assert.ok(await p.evaluate(() => mericaTour.me.yaw) < yaw, 'swipe looks around');
  await p.tap('.t3-mini'); await p.waitForTimeout(200); await shot(p, 'phone-map'); await p.tap('.t3-places [data-go=queens]'); await p.waitForFunction(() => mericaTour.zone === 'queens' && !mericaTour.flying, null, { timeout: 20000 }); await p.waitForTimeout(600); await shot(p, 'phone-queens');
  for (const s of ['.t3-call', '.t3-foot .btn-red', '.t3-bar [data-do=exit]']) { const q = await p.locator(s).boundingBox(); assert.ok(q && q.height >= 44 && q.y >= 0 && q.y + q.height <= p.viewportSize().height && q.x + q.width <= p.viewportSize().width, s + ' visible'); }
  await p.tap('.t3-foot .btn-red'); await p.waitForTimeout(200); await shot(p, 'phone-book'); assert.equal(await p.inputValue('[name=room]'), 'queens');
  const [pop] = await Promise.all([c.waitForEvent('page'), p.tap('.t3-book a.btn-red')]); assert.ok(pop.url().endsWith('rid=173671383400659'));
});
await test('guided tour plays, pauses and ends', {}, async p => {
  await p.click('[data-tour=guided]'); await ready(p); await p.waitForTimeout(600); assert.match(await p.textContent('.t3-guide p'), /Welcome/); await shot(p, 'desk-guided');
  await p.click('[data-do=pause]'); assert.equal(await p.textContent('[data-do=pause]'), 'Play'); await p.click('[data-do=pause]');
  for (let i = 0; i < 7; i++) await p.click('[data-do=next]'); await p.waitForFunction(() => mericaTour.zone === 'king'); assert.match(await p.textContent('.t3-count'), /8 of 8/);
  await p.waitForFunction(() => document.querySelector('.t3-guide').hidden, null, { timeout: 25000 }); assert.equal((await events(p, 'tour_guided_done')).length, 1);
});
await test('keyboard only', { reducedMotion: 'reduce' }, async (p, c) => {
  await p.focus('[data-tour=walk]'); await p.keyboard.press('Enter'); await ready(p); assert.equal(await p.evaluate(() => document.activeElement.tagName), 'CANVAS');
  const reach = async sel => { for (let i = 0; i < 40; i++) { if (await p.evaluate(s => document.activeElement.matches(s), sel)) return; await p.keyboard.press('Tab'); } throw Error('cannot Tab to ' + sel); };
  await reach('[data-spot=desk]'); await p.keyboard.press('Enter'); assert.ok(await p.isVisible('.t3-card')); await p.keyboard.press('Escape'); assert.ok(await p.isHidden('.t3-card'));
  assert.equal(await p.evaluate(() => document.activeElement.dataset.spot), 'desk', 'focus returns');
  await reach('.t3-mini'); await p.keyboard.press('Enter'); await reach('[data-go=king]'); await p.keyboard.press('Enter'); await p.waitForFunction(() => mericaTour.zone === 'king');
  await reach('.t3-foot .btn-red'); await p.keyboard.press('Enter'); assert.equal(await p.inputValue('[name=room]'), 'king'); await reach('.t3-book a.btn-red');
  const [pop] = await Promise.all([c.waitForEvent('page'), p.keyboard.press('Enter')]); assert.ok(pop.url().endsWith('rid=173363917291722')); await p.bringToFront();
  await p.keyboard.press('Escape'); await p.keyboard.press('Escape'); assert.ok(await p.isHidden('#t3')); assert.equal(await p.evaluate(() => document.activeElement.dataset.tour), 'walk');
  assert.equal(await p.evaluate(() => [...document.querySelectorAll('button,a')].filter(n => !n.textContent.trim() && !n.getAttribute('aria-label') && !n.querySelector('img[alt]')).length), 0);
});
await test('slow connection: pictures, no 3D download', { ...phone, slow: true }, async (p, c, req) => {
  await p.tap('[data-tour=walk]'); await p.waitForTimeout(700); assert.ok(!req.some(u => /tour-3d/.test(u))); assert.equal((await events(p, 'tour_start'))[0].mode, 'pictures'); await shot(p, 'phone-pictures');
  for (let i = 0; i < 6; i++) await p.tap('[data-do=next]'); assert.match(await p.textContent('.t3-guide p'), /Standard King/); await p.tap('.t3-foot .btn-red'); assert.equal(await p.inputValue('[name=room]'), 'king'); await p.tap('.t3-book [data-close]');
  await p.tap('[data-do=walk]'); await ready(p); assert.ok(await p.isVisible('#t3 canvas'));
});
await test('no 3D support: pictures only', { nogl: true }, async p => { await p.click('[data-tour=queens]'); await p.waitForTimeout(300); assert.ok(await p.isHidden('[data-do=walk]')); assert.equal((await p.textContent('.t3-where')), 'Double Queen'); await shot(p, 'desk-pictures'); });
await test('back button closes the tour, room list opens', {}, async p => {
  await p.click('[data-tour=walk]'); await ready(p); await p.goBack(); await p.waitForTimeout(200); assert.ok(await p.isHidden('#t3')); await p.click('[data-tour=walk]'); await p.waitForTimeout(300); await p.click('[data-do=list]'); await p.waitForTimeout(900);
  assert.ok(await p.isHidden('#t3')); assert.ok(await p.evaluate(() => Math.abs(document.querySelector('#rooms').getBoundingClientRect().top) < 200), 'scrolled to rooms'); await p.goto(U + '#tour'); await p.reload(); await ready(p);
});
await browser.close(); server.close(); console.log(failed ? failed + ' failed' : 'browser: all passed'); process.exit(failed ? 1 : 0);
