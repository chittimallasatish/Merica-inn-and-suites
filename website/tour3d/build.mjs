// Builds dist/: tour.html, assets/tour.js, assets/tour-3d.js, assets/tour.css. File names carry a content hash in the query, like the rest of the site.
import { build } from 'esbuild';
import { createHash } from 'node:crypto';
import { mkdirSync, readdirSync, readFileSync, writeFileSync, cpSync, existsSync } from 'node:fs';
import { page } from './src/page.mjs';
mkdirSync('dist/assets', { recursive: true });
const h = f => createHash('sha256').update(readFileSync(f)).digest('hex').slice(0, 8);
const stills = existsSync('stills') ? createHash('sha256').update(Buffer.concat(readdirSync('stills').sort().map(f => readFileSync('stills/' + f)))).digest('hex').slice(0, 8) : '0';
const opt = { bundle: true, minify: true, format: 'esm', target: ['es2020', 'safari15'], legalComments: 'none' };
await build({ ...opt, entryPoints: ['src/engine.js'], outfile: 'dist/assets/tour-3d.js' });
await build({ ...opt, entryPoints: ['src/tour.js'], external: ['/assets/*'], outfile: 'dist/assets/tour.js', define: { STILLS_V: JSON.stringify(stills), ENGINE_URL: JSON.stringify('/assets/tour-3d.js?v=' + h('dist/assets/tour-3d.js')) } });
await build({ entryPoints: ['src/tour.css'], minify: true, outfile: 'dist/assets/tour.css' });
writeFileSync('dist/tour.html', page({ stills, js: h('dist/assets/tour.js'), css: h('dist/assets/tour.css'), dev: process.argv.includes('--dev') }));
mkdirSync('dist/img', { recursive: true });
if (existsSync('stills')) for (const f of readdirSync('stills')) cpSync('stills/' + f, 'dist/img/tour-' + f);
for (const f of ['tour.html', 'assets/tour.js', 'assets/tour-3d.js', 'assets/tour.css']) console.log(f, (readFileSync('dist/' + f).length / 1024).toFixed(0) + ' KB');
