// Film reel.html. Stills:  node film.js still <outDir> <scale> 0 2.6 5 ...
// Frames for the encode:   node film.js frames <outDir> <part> <parts> [firstFrame endFrame]
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const FPS = 30, DUR = 20;
const TYPES = { '.html': 'text/html', '.jpg': 'image/jpeg', '.png': 'image/png', '.woff2': 'font/woff2' };
(async () => {
  const [mode, out, a, ...rest] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const srv = http.createServer((q, r) => {
    const f = path.join(__dirname, path.normalize(q.url.split('?')[0]));
    fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); }
      r.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' }); r.end(d); });
  }).listen(0, '127.0.0.1');
  await new Promise(r => srv.on('listening', r));
  const browser = await chromium.launch();
  const scale = mode === 'still' ? +a : 2;
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: scale });
  page.on('pageerror', e => { console.error(e); process.exit(1); });
  await page.goto(`http://127.0.0.1:${srv.address().port}/reel.html`);
  await page.evaluate(() => window.ready);
  const shot = async (t, file) => {
    await page.evaluate(t => window.render(t), t);
    await page.screenshot({ path: file, type: 'jpeg', quality: mode === 'still' ? 90 : 95 });
  };
  if (mode === 'still') for (const t of rest) await shot(+t, `${out}/s${(+t).toFixed(3).padStart(6, '0')}.jpg`);
  else {
    const parts = +rest[0], from = +(rest[1] || 0), n = +(rest[2] || FPS * DUR) - from;
    for (let i = from + Math.floor(n * a / parts); i < from + Math.floor(n * (+a + 1) / parts); i++)
      await shot(i / FPS, `${out}/f${String(i).padStart(4, '0')}.jpg`);
  }
  await browser.close(); srv.close();
})();
