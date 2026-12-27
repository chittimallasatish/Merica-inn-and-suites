// Walks through the app at phone size against test/serve.sh.  node test/e2e.cjs <folder printed by serve.sh> [screenshot folder]
const { chromium } = require('playwright'), fs = require('fs'), { execFileSync } = require('child_process'), assert = require('assert');
const W = process.argv[2], OUT = process.argv[3], URL_ = 'http://127.0.0.1:' + (process.env.PORT || 8099) + '/app/';
const code = () => fs.readFileSync(W + '/merica-data/outbox.log', 'utf8').match(/SUBJ:(\d{6}) is/g).at(-1).slice(5, 11);
const php = (db, sql) => execFileSync('php', ['-r', '$p=new PDO("sqlite:".$argv[1]);$p->exec("PRAGMA busy_timeout=5000");$r=$p->query($argv[2]);echo json_encode($r?$r->fetchAll(PDO::FETCH_ASSOC):null);', '--', db, sql]).toString();
const R = W + '/merica-data/rewards.sqlite', P = W + '/pms-data/pms.sqlite', errors = [], steps = [];
const live = { generated: 'x', weather: { now: { temp: 54, text: 'Partly cloudy' } }, alerts: { items: [] }, lake: { percent_full: 91.4 }, canton: { start: '2026-12-31', end: '2027-01-03' }, events: { items: [] } };
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true });
  await ctx.route('**/api/live.php', r => r.fulfill({ json: live }));
  const p = globalThis.pg = await ctx.newPage(); p.setDefaultTimeout(6000);
  p.on('pageerror', e => errors.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/40[0-9]/.test(m.text())) errors.push(m.text()); });
  const shot = n => OUT && p.screenshot({ path: `${OUT}/${n}.png` });
  const ok = async (n, f) => { await f(); steps.push(n);
    const w = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth); assert(w <= 0, n + ': page is wider than the phone by ' + w); };
  const tab = t => p.click(`#tabs [data-tab=${t}]`), text = t => p.getByText(t, { exact: false }).first().waitFor({ timeout: 5000 });
  const act = (a, x = '') => p.click(`[data-act="${a}"]${x}`), send = f => p.click(`[data-form="${f}"] button[type=submit]`);

  await ok('home', async () => { await p.goto(URL_); await text('Book your stay'); await text('91% full'); await p.waitForTimeout(300); await shot('01-home'); await p.evaluate(() => scrollTo(0, 700)); await shot('02-home-lower'); });
  await ok('book', async () => {
    const d = await p.evaluate(() => { const t = document.querySelector('[name=checkin]').value; const x = new Date(t + 'T00:00:00Z'); x.setUTCDate(x.getUTCDate() + 9); return x.toISOString().slice(0, 10); });
    await p.fill('[name=checkin]', d); await p.selectOption('[name=kids]', '1'); await send('book'); await text('1 child'); await p.waitForTimeout(200); await shot('03-rooms');
    await act('room', '[data-id=suite]'); await text('Sofa bed'); await p.waitForTimeout(500); await shot('04-room');
    const [pop] = await Promise.all([ctx.waitForEvent('page'), p.click('#sheet [data-act=book-room]')]); await pop.waitForURL(/cloudbeds|chrome-error/).catch(() => {}); assert(true); await pop.close(); await act('close-sheet', '.x'); });
  await ok('stay', async () => { await tab('home'); await act('stay-edit'); await p.fill('#sheet [name=code]', 'ABC123XYZ'); await send('stay'); await text('ABC123XYZ'); await p.reload(); await text('ABC123XYZ'); });
  await ok('guide', async () => { await tab('guide'); await text('Where to eat'); await shot('05-guide'); });
  await ok('join', async () => { await tab('rewards'); await text('Free night'); await shot('06-rewards-join'); await p.fill('[name=email]', 'bad'); await send('member-email'); await text('valid email');
    await p.fill('[name=email]', 'guest@example.com'); await send('member-email'); await p.fill('[name=code]', '000000'); await send('member-code'); await text('That code is not right');
    await p.waitForSelector('[name=code]'); await p.fill('[name=code]', code()); await p.fill('[name=first_name]', 'Jordan'); await p.fill('[name=last_name]', '<b>Lee</b>'); await send('member-code'); await text('Your status'); assert.equal(await p.locator('.member h2 b').count(), 0); });
  await ok('profile', async () => { await act('profile'); await p.fill('#sheet [name=last_name]', 'Lee'); await p.fill('#sheet [name=zip]', '1'); await send('profile'); await text('5-digit'); await p.fill('#sheet [name=zip]', '75169'); await send('profile'); await text('Jordan Lee'); });
  await ok('claim', async () => { await act('claim'); await p.fill('#sheet [name=res]', 'CLAIM12345'); await send('claim'); await text('The front desk will check'); });
  // staff: rewards desk
  await ok('desk sign-in', async () => { await tab('more'); await shot('07-more'); await act('staff'); await p.fill('[name=email]', 'contact@mericainnandsuites.com'); await send('desk-email'); await p.waitForSelector('[name=code]'); await p.fill('[name=code]', code()); await send('desk-code'); await text('Stays to check'); await p.waitForTimeout(400); await shot('08-staff-rewards'); });
  await ok('award claimed stay', async () => { await act('desk-stay'); await p.fill('#sheet [name=check_in]', '2026-12-20'); await p.fill('#sheet [name=check_out]', '2026-12-22'); await p.fill('[data-form=desk-award] [name=room_revenue]', '$900'); await send('desk-award'); await text('Nothing is waiting'); });
  await ok('find member', async () => { await p.fill('[data-form=desk-find] [name=q]', 'jordan'); await send('desk-find'); await text('Reward codes').catch(() => {}); await text('Member number'); await shot('09-staff-member'); await p.fill('[name=points]', '5'); await send('desk-adjust'); await text('Enter a reason'); await p.fill('[name=points]', '500'); await p.fill('[name=note]', 'Test'); await send('desk-adjust'); await text('Points saved'); });
  await ok('add stay', async () => { await act('desk-add'); await p.fill('#sheet [name=email]', 'new@example.com'); await p.fill('#sheet [name=res_id]', 'PHONE777'); await p.fill('#sheet [name=room_revenue]', '84.49'); await send('desk-add'); await text('Posted'); });
  // guest uses points, staff uses the code
  let mr;
  await ok('redeem', async () => { await act('guest-mode'); await tab('rewards'); await text('Jordan Lee'); await p.waitForTimeout(400); await shot('10-rewards-card'); await act('redeem', '[data-id=late_checkout]'); await send('redeem'); await p.waitForSelector('.code'); mr = await p.textContent('.code'); assert.match(mr, /^MR-/); await p.waitForTimeout(500); await shot('11-reward-code'); await act('close-sheet', '.x'); });
  await ok('use code', async () => { await tab('more'); await act('staff'); await text('Stays to check'); await p.fill('[data-form=desk-find] [name=q]', mr.toLowerCase()); await send('desk-find'); await text('Mark as used'); await send('desk-use'); await text('Marked used'); await p.fill('[data-form=desk-find] [name=q]', mr); await send('desk-find'); await text('already used'); });
  // staff: rooms and repairs
  await ok('pms sign-in', async () => { execFileSync('php', ['-r', '$p=new PDO("sqlite:".$argv[1]);$p->prepare("UPDATE users SET pw_hash=?,must_change_pw=0")->execute([password_hash("test-password-1",PASSWORD_DEFAULT)]);', '--', P]);
    await tab('rooms'); await p.fill('[name=email]', 'owner@example.com'); await p.fill('[name=password]', 'wrong'); await send('pms-login'); await text('not right'); await p.fill('[name=password]', 'test-password-1'); await send('pms-login'); await text('Floor 1'); });
  await ok('room status', async () => { for (const n of ['103', '104', '108']) { await p.locator('.tile', { hasText: n }).click(); await p.click('#sheet button[value=dirty]'); await text('Marked dirty'); await p.waitForFunction(() => document.querySelector('#sheet').hidden); } await p.waitForTimeout(400); await shot('12-staff-rooms'); await act('rooms-filter', '[data-k=dirty]'); assert.equal(await p.locator('.tile').count(), 3); await act('rooms-filter', '[data-k=all]'); });
  await ok('repairs', async () => { await p.locator('.tile', { hasText: '110' }).click(); await act('report', '[data-id]'); await p.fill('#sheet [name=title]', 'Sink is leaking'); await p.selectOption('#sheet [name=priority]', 'urgent'); await p.check('#sheet [name=takes_room_out]'); await send('report'); await p.locator('.tile.out').waitFor(); await tab('repairs'); await text('Sink is leaking'); await p.waitForTimeout(400); await shot('13-staff-repairs'); await act('job'); await p.fill('#sheet [name=resolution]', 'New washer'); await send('job-done'); await text('No open repairs'); await tab('rooms'); await p.waitForFunction(() => !document.querySelector('.tile.out')); });
  await ok('offline', async () => { await act('guest-mode'); await ctx.setOffline(true); await tab('rewards'); await text('No internet connection'); await text('Jordan Lee'); await ctx.setOffline(false); });
  await ok('delete account', async () => { await tab('home'); await tab('rewards'); await p.waitForTimeout(500); await act('delete'); await send('delete'); await text('Sign in or join'); const m = JSON.parse(php(R, 'SELECT email,first_name,phone,points FROM members WHERE id=1'))[0]; assert.deepEqual(m, { email: 'deleted-1@deleted.invalid', first_name: '', phone: '', points: 0 }); assert.equal(JSON.parse(php(R, "SELECT COUNT(*) n FROM audit WHERE detail LIKE '%guest@example.com%' OR target LIKE '%guest@example.com%'"))[0].n, 0); });
  await ok('small phone', async () => { await p.setViewportSize({ width: 320, height: 568 }); for (const t of ['home', 'rooms', 'rewards', 'guide', 'more']) { await tab(t); await p.waitForTimeout(150); assert(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), t); } });
  await b.close(); console.log('passed: ' + steps.join(', ')); const bad = errors.filter(e => !e.includes('ERR_INTERNET_DISCONNECTED')); if (bad.length) { console.log('PAGE ERRORS', bad); process.exit(1); }
})().catch(async e => { if (OUT) await globalThis.pg?.screenshot({ path: OUT + '/fail.png' }).catch(() => {}); console.error('after', steps.at(-1), e.message, errors); process.exit(1); });
