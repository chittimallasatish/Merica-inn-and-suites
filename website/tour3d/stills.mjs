// Makes the picture version: one still for each guided-tour stop, in stills/. Run after changing the scene, then build again.
import pw from 'playwright'; import { mkdirSync, writeFileSync } from 'node:fs';
import { serve } from './test/server.mjs'; import { STOPS } from './src/data.js';
const s = await serve(8124), b = await pw.chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const g = await b.newPage({ viewport: { width: 1200, height: 675 } });
await g.addInitScript(() => { Object.defineProperty(navigator, 'hardwareConcurrency', { value: 8 }); });
await g.goto('http://localhost:8124/tour'); await g.evaluate(() => document.querySelector('[data-tour=walk]').click());
await g.waitForFunction('window.mericaTour'); mkdirSync('stills', { recursive: true });
for (const [i, st] of STOPS.entries()) {
  const url = await g.evaluate(st => { const t = window.mericaTour, c = document.querySelector('#t3 canvas'); t.pause(); c.style.cssText = 'width:960px;height:540px'; t.setRatio(2); const [x, z] = st.path.at(-1); t.look(x, z, st.look, st.tilt);
    const o = document.createElement('canvas'); o.width = 960; o.height = 540; const k = o.getContext('2d'); k.imageSmoothingQuality = 'high'; k.drawImage(c, 0, 0, 960, 540); return o.toDataURL('image/webp', .8); }, st);
  const d = Buffer.from(url.split(',')[1], 'base64'); writeFileSync(`stills/stop-${i}.webp`, d); console.log(`stop-${i}`, (d.length / 1024).toFixed(0) + ' KB');
}
await b.close(); s.close();
