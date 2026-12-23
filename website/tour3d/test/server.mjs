// Small static server for the tests: dist/ first, then test/fixtures for the site's own images and logo.
import http from 'node:http'; import { readFileSync, existsSync } from 'node:fs';
const type = { js: 'text/javascript', css: 'text/css', html: 'text/html; charset=utf-8', webp: 'image/webp', png: 'image/png', woff2: 'font/woff2' };
export const serve = port => new Promise(done => { const s = http.createServer((q, r) => {
  let p = new URL(q.url, 'http://x').pathname; if (p === '/tour') p = '/tour.html';
  const f = ['dist', 'test/fixtures'].map(d => d + p).find(x => existsSync(x));
  if (!f) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': type[f.split('.').pop()] || 'text/plain' }); r.end(readFileSync(f));
}).listen(port, () => done(s)); });
