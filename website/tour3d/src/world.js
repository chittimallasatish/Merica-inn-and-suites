// Low-poly, stylised model of the hotel. Shapes, colours and furniture follow the hotel's own photos.
// Walls, doors, windows and ceiling heights follow the architectural drawings; furniture follows the photos.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const C = {
  wall: '#efeae1', wallRoom: '#ebe5da', olive: '#97938a', navy: '#012A4D', trim: '#2b2a29', white: '#fbfaf7', stone: '#d8d2c6',
  walnut: '#84644f', oak: '#b39a7d', greyWood: '#8d857a', frame: '#6f675d', gold: '#b2935a', linen: '#f7f6f3', base: '#66666a',
  sofa: '#b3a894', blue: '#24406e', chairBlue: '#5a728f', black: '#1d1e20', metal: '#3c3d40', shade: '#fff3dc', green: '#4d7a46', bath: '#c4c1bd'
};
const rnd = (s => () => (s = (s * 16807) % 2147483647) / 2147483647)(77);

function canvas(w, h, draw, repeat) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
}
const tileTex = () => canvas(512, 512, (g, w) => {
  g.fillStyle = '#a8a197'; g.fillRect(0, 0, w, w);
  for (let r = 0; r < 4; r++) for (let c = -1; c < 2; c++) {
    const x = c * 256 + (r % 2) * 128, v = 200 + rnd() * 14 | 0;
    g.fillStyle = `rgb(${v},${v - 7},${v - 17})`; g.fillRect(x + 2, r * 128 + 2, 252, 124);
    g.globalAlpha = .13;
    for (let k = 0; k < 9; k++) { g.fillStyle = rnd() > .5 ? '#fff' : '#8b8274'; g.fillRect(x + 2, r * 128 + 2 + rnd() * 120, 252, 1 + rnd() * 5); }
    g.globalAlpha = 1;
  }
}, true);
const webCarpet = () => canvas(512, 512, (g, w) => {
  g.fillStyle = '#b4a283'; g.fillRect(0, 0, w, w);
  g.globalAlpha = .3; for (let i = 0; i < 1500; i++) { g.fillStyle = rnd() > .5 ? '#8f8065' : '#d2c3a6'; g.fillRect(rnd() * w, rnd() * w, 7, 2); } g.globalAlpha = 1;
  g.strokeStyle = '#37322e'; g.lineCap = 'round';
  for (let i = 0; i < 30; i++) {
    const x = rnd() * w, y = rnd() * w, a = rnd() * 6.3, l = 180 + rnd() * 170, b = (rnd() - .5) * 170; g.lineWidth = 7 + rnd() * 9;
    for (const ox of [-w, 0, w]) for (const oy of [-w, 0, w]) {
      g.beginPath(); g.moveTo(x + ox, y + oy);
      g.quadraticCurveTo(x + ox + Math.cos(a) * l / 2 - Math.sin(a) * b, y + oy + Math.sin(a) * l / 2 + Math.cos(a) * b, x + ox + Math.cos(a) * l, y + oy + Math.sin(a) * l); g.stroke();
    }
  }
}, true);
const lineCarpet = () => canvas(256, 256, (g, w) => {
  g.fillStyle = '#6b6662'; g.fillRect(0, 0, w, w);
  for (let y = 0; y < w; y += 8) for (let x = 0; x < w; x += 16) {
    const v = rnd(); g.fillStyle = v < .4 ? '#45423f' : v < .7 ? '#8d867c' : '#575350'; g.fillRect(x, y, 14 + rnd() * 16, 4 + rnd() * 2);
  }
}, true);
const plankTex = () => canvas(256, 256, (g, w) => {
  for (let i = 0; i < 4; i++) { const v = 118 + rnd() * 22 | 0; g.fillStyle = `rgb(${v},${v - 6},${v - 12})`; g.fillRect(0, i * 64, w, 62); g.fillStyle = '#5d5751'; g.fillRect(0, i * 64 + 62, w, 2); }
}, true);
const woodTex = () => canvas(256, 256, (g, w) => {
  g.fillStyle = '#b09b83'; g.fillRect(0, 0, w, w);
  for (let i = 0; i < 80; i++) { g.globalAlpha = .1 + rnd() * .2; g.fillStyle = rnd() > .5 ? '#826c56' : '#cfbca4'; g.fillRect(0, rnd() * w, w, 1 + rnd() * 4); }
  g.globalAlpha = 1; g.fillStyle = 'rgba(60,45,32,.45)'; for (let i = 1; i < 5; i++) g.fillRect(0, i * 51, w, 2);
});
const floralTex = () => canvas(256, 256, (g, w) => {
  g.fillStyle = '#5c5145'; g.fillRect(0, 0, w, w);
  for (const [x, y] of [[64, 64], [192, 192], [192, 40], [60, 200]]) for (let k = 0; k < 7; k++) { g.fillStyle = k % 2 ? '#b5a98f' : '#cbbfa6'; const a = k * .9; g.beginPath(); g.arc(x + Math.cos(a) * 25, y + Math.sin(a) * 25, 17, 0, 7); g.fill(); }
}, true);
const curtainTex = pattern => canvas(256, 256, (g, w) => {
  for (let x = 0; x < w; x++) { const v = 196 + Math.sin(x / 256 * 12 * Math.PI) * 24 | 0; g.fillStyle = `rgb(${v},${v - 6},${v - 14})`; g.fillRect(x, 0, 1, w); }
  if (pattern) { g.strokeStyle = 'rgba(105,105,112,.65)'; g.lineWidth = 5; for (let y = 0; y < 5; y++) for (let x = 0; x < 5; x++) { g.beginPath(); g.ellipse(x * 64, y * 64 + (x % 2) * 32, 22, 28, 0, 0, 7); g.stroke(); } }
});
const skyTex = () => canvas(256, 256, (g, w) => {
  const s = g.createLinearGradient(0, 0, 0, w); s.addColorStop(0, '#8fbfe8'); s.addColorStop(.58, '#e3f0f8'); s.addColorStop(.6, '#7f9a6b'); s.addColorStop(.72, '#a8b47f'); s.addColorStop(1, '#c6c7a3');
  g.fillStyle = s; g.fillRect(0, 0, w, w); g.fillStyle = '#5f7f55'; for (let i = 0; i < 40; i++) { g.beginPath(); g.arc(rnd() * w, 154, 3 + rnd() * 7, 0, 7); g.fill(); }
});
const artTex = () => canvas(384, 480, (g, w, h) => {
  const s = g.createLinearGradient(0, 0, w, h); s.addColorStop(0, '#dfe6ef'); s.addColorStop(1, '#8fa8c9'); g.fillStyle = s; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 60; i++) { g.globalAlpha = .22; g.fillStyle = ['#2f558c', '#123763', '#f3f1ea', '#d9b48a'][i % 4]; const x = w * (.25 + rnd() * .7), y = h * (.3 + rnd() * .75), r = 20 + rnd() * 70; g.beginPath(); g.moveTo(x, y - r); g.lineTo(x + r, y + r * .5); g.lineTo(x - r * .8, y + r); g.fill(); }
  g.globalAlpha = 1; g.strokeStyle = '#fff'; g.lineWidth = 34; g.strokeRect(0, 0, w, h);
});
const fireTex = () => canvas(128, 128, (g, w) => {
  g.fillStyle = '#120c0a'; g.fillRect(0, 0, w, w);
  for (let i = 0; i < 46; i++) { const x = 14 + rnd() * 100, h = 18 + rnd() * 54 * (1 - Math.abs(x - 64) / 80); const s = g.createLinearGradient(0, w - h, 0, w); s.addColorStop(0, 'rgba(255,120,20,0)'); s.addColorStop(1, 'rgba(255,190,80,.6)'); g.fillStyle = s; g.beginPath(); g.moveTo(x - 9, w); g.quadraticCurveTo(x - 7, w - h * .5, x, w - h); g.quadraticCurveTo(x + 7, w - h * .5, x + 9, w); g.fill(); }
});
const glowTex = () => canvas(128, 128, (g, w) => { const s = g.createRadialGradient(64, 64, 0, 64, 64, 64); s.addColorStop(0, 'rgba(255,222,170,.55)'); s.addColorStop(1, 'rgba(255,222,170,0)'); g.fillStyle = s; g.fillRect(0, 0, w, w); });
const signTex = (a, b) => canvas(512, 160, (g, w, h) => {
  g.fillStyle = C.navy; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle';
  let s = 62; do { g.font = `700 ${s}px Merriweather,Georgia,serif`; s -= 2; } while (g.measureText(a).width > w - 40);
  g.fillText(a, w / 2, b ? 62 : h / 2); if (b) { g.font = '400 34px Rubik,system-ui,sans-serif'; g.fillText(b, w / 2, 122); }
});

export function buildWorld({ shadows = true, logo } = {}) {
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#dfe8f0');
  const colliders = [], doors = {}, bags = new Map(), mats = {};
  let ox = 0, oz = 0, sx = 1, qt = false;                   // where the current part sits; sx = -1 mirrors it, qt gives it a quarter turn
  const put = (g, mat) => { if (!bags.has(mat)) bags.set(mat, []); bags.get(mat).push(g.index ? g.toNonIndexed() : g); return g; };
  const mat = (name, make) => mats[name] || (mats[name] = make());
  const solid = mat('solid', () => new THREE.MeshLambertMaterial({ vertexColors: true }));
  const shell = mat('shell', () => new THREE.MeshLambertMaterial({ vertexColors: true }));
  const glow = mat('glow', () => new THREE.MeshBasicMaterial({ vertexColors: true }));
  const T = (name, tex, extra) => mat(name, () => new THREE.MeshLambertMaterial({ map: tex(), ...extra }));
  const B = (name, tex, extra) => mat(name, () => new THREE.MeshBasicMaterial({ map: tex(), ...extra }));
  const tint = (g, color, shade) => {
    const c = new THREE.Color(color), n = g.attributes.position.count, a = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { const f = shade ? shade(g.attributes.position.getY(i)) : 1; a[i * 3] = c.r * f; a[i * 3 + 1] = c.g * f; a[i * 3 + 2] = c.b * f; }
    g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g;
  };
  const pos = (x, z) => qt ? [ox + z, oz - x] : [ox + sx * x, oz + z];
  const place = (g, x, y, z, flat) => {
    if (qt) g.rotateY(Math.PI / 2);
    if (sx < 0 && !flat) { g.scale(-1, 1, 1); const i = g.index, n = i ? i.count : g.attributes.position.count;   // mirrored: turn the triangles the right way out again
      if (i) for (let k = 0; k < n; k += 3) { const t = i.getX(k); i.setX(k, i.getX(k + 1)); i.setX(k + 1, t); }
      else for (const q of Object.values(g.attributes)) for (let k = 0; k < n; k += 3) for (let c = 0; c < q.itemSize; c++) { const a = k * q.itemSize + c, b = a + q.itemSize, t = q.array[a]; q.array[a] = q.array[b]; q.array[b] = t; } }
    const [a, b] = pos(x, z); return g.translate(a, y, b);
  };
  const block = (x0, x1, z0, z1) => { const [a, b] = pos(x0, z0), [d, e] = pos(x1, z1), c = { x0: Math.min(a, d), x1: Math.max(a, d), z0: Math.min(b, e), z1: Math.max(b, e) }; colliders.push(c); return c; };
  // box from corner to corner; r = rounded edge
  function box(x0, x1, y0, y1, z0, z1, color, o = {}) {
    const w = x1 - x0, h = y1 - y0, d = z1 - z0;
    let g = o.r ? new RoundedBoxGeometry(w, h, d, o.r < .045 ? 1 : 2, Math.min(o.r, w / 2, h / 2, d / 2)) : new THREE.BoxGeometry(w, h, d);
    if (o.map && o.rep) { const u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * o.rep[0], u.getY(i) * o.rep[1]); }
    place(g, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); if (!o.map) tint(g, color);
    put(g, o.map || (o.glow ? glow : solid)); if (o.hit) block(x0, x1, z0, z1);
  }
  function cyl(x, y0, y1, z, r0, r1, color, o = {}) {
    const g = new THREE.CylinderGeometry(r1, r0, y1 - y0, o.seg || 20, 1, o.open); place(g, x, (y0 + y1) / 2, z); tint(g, color); put(g, o.glow ? glow : solid);
    if (o.hit) block(x - r0 * .85, x + r0 * .85, z - r0 * .85, z + r0 * .85);
  }
  function ball(x, y, z, r, color, o = {}) { const g = new THREE.IcosahedronGeometry(r, o.d ?? 1); place(g, x, y, z); tint(g, color); put(g, o.glow ? glow : solid); }
  // flat picture. face: 'n','s','e','w' = the world direction it faces
  function panel(x, y, z, w, h, face, m, rep) {
    const g = new THREE.PlaneGeometry(w, h); if (rep) { const u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * rep[0], u.getY(i) * rep[1]); }
    if (sx < 0) face = { e: 'w', w: 'e' }[face] || face;
    g.rotateY({ s: 0, e: Math.PI / 2, n: Math.PI, w: -Math.PI / 2 }[face]); place(g, x, y, z, true); put(g, m);
  }
  function floor(x0, x1, z0, z1, m, size, y = 0) {
    const g = new THREE.PlaneGeometry(x1 - x0, z1 - z0); g.rotateX(-Math.PI / 2); place(g, (x0 + x1) / 2, y, (z0 + z1) / 2);
    const p = g.attributes.position, u = g.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, p.getX(i) / size, p.getZ(i) / size); put(g, m);
  }
  function ceiling(x0, x1, z0, z1, H, lights = []) {
    const g = new THREE.PlaneGeometry(x1 - x0, z1 - z0); g.rotateX(Math.PI / 2); place(g, (x0 + x1) / 2, H, (z0 + z1) / 2); tint(g, '#efebe4'); put(g, glow);
    for (const [x, z] of lights) { const d = new THREE.CircleGeometry(.085, 16); d.rotateX(Math.PI / 2); place(d, x, H - .012, z); tint(d, '#fffdf4'); put(d, glow); const r = new THREE.RingGeometry(.085, .115, 20); r.rotateX(Math.PI / 2); place(r, x, H - .011, z); tint(r, '#ffffff'); put(r, glow); }
  }
  // wall along x or z with openings [{a,b,y0,y1}]; softly darker near floor and ceiling
  function wall(axis, at, a, b, H, holes = [], color = C.wall, base = C.trim) {
    const t = .06, seg = (p, q, y0, y1, solidWall) => {
      if (q - p < .01 || y1 - y0 < .01) return;
      const g = new THREE.BoxGeometry(axis === 'x' ? q - p : t * 2, y1 - y0, axis === 'x' ? t * 2 : q - p, 1, Math.max(1, Math.round((y1 - y0) / .14)), 1);
      place(g, axis === 'x' ? (p + q) / 2 : at, (y0 + y1) / 2, axis === 'x' ? at : (p + q) / 2);
      put(tint(g, color, y => 1 - .2 * Math.exp(-y / .16) - .1 * Math.exp(-(H - y) / .22)), shell);
      if (solidWall) axis === 'x' ? block(p, q, at - t, at + t) : block(at - t, at + t, p, q);
      if (y0 === 0 && base) axis === 'x' ? box(p, q, 0, .1, at - t - .012, at + t + .012, base) : box(at - t - .012, at + t + .012, 0, .1, p, q, base);
    };
    let c = a;
    for (const h of [...holes].sort((m, n) => m.a - n.a)) { seg(c, h.a, 0, H, true); if (h.y0) seg(h.a, h.b, 0, h.y0, true); seg(h.a, h.b, h.y1, H, false); c = h.b; }
    seg(c, b, 0, H, true);
  }
  function shade(x, y, z, face, w = 1.5) { panel(x, y, z, w, w, face, mat('halo', () => new THREE.MeshBasicMaterial({ map: glowTex(), transparent: true, depthWrite: false }))); }
  function lamp(x, y, z, o = {}) {                         // tripod table lamp with a drum shade, as in the rooms
    cyl(x, y, y + .025, z, .1, .1, C.metal); for (const s of [-1, 1]) { const g = new THREE.CylinderGeometry(.011, .011, .34, 6); g.rotateZ(s * .16); place(g, x + s * .035, y + .18, z); tint(g, C.metal); put(g, solid); }
    if (o.ceramic) cyl(x, y + .02, y + .34, z, .1, .07, '#77736f');
    cyl(x, y + .35, y + .58, z, .17, .16, C.shade, { glow: true, seg: 24 });
  }
  function curtains(x, z, w, y0, y1, face, pattern) {      // window with frame, view, curtains and valance. (x,z) = centre on the wall face
    const along = face === 'e' || face === 'w', dir = { n: -1, s: 1, e: 1, w: -1 }[face], m = T(pattern ? 'curtA' : 'curtB', () => curtainTex(pattern), { side: THREE.DoubleSide });
    const v = B('sky', skyTex), y = (y0 + y1) / 2, h = y1 - y0;
    const bx = (a, b, c, d, n0, n1, col, o) => along ? box(Math.min(x + dir * n0, x + dir * n1), Math.max(x + dir * n0, x + dir * n1), c, d, z + a, z + b, col, o) : box(x + a, x + b, c, d, Math.min(z + dir * n0, z + dir * n1), Math.max(z + dir * n0, z + dir * n1), col, o);
    const pn = (o, n, yy, ww, hh, mm) => along ? panel(x + dir * n, yy, z + o, ww, hh, face, mm) : panel(x + o, yy, z + dir * n, ww, hh, face, mm);
    pn(0, .015, y, w, h, v);
    for (const o of [-w / 2, 0, w / 2]) bx(o - .025, o + .025, y0, y1, 0, .04, '#f3f1ec'); for (const yy of [y0, y1, y0 + h * .68]) bx(-w / 2, w / 2, yy - .025, yy + .025, 0, .04, '#f3f1ec');
    for (const s of [-1, 1]) pn(s * (w / 2 + .12), .09, (y1 + .1) / 2 + .03, .62, y1 + .05, m);
    bx(-w / 2 - .5, w / 2 + .5, y1 - .02, y1 + .26, 0, .17, pattern ? '#7b6a50' : '#8f867f', { r: .02 });
  }
  function door(id, x, z, w, color, sign, open) {          // door in a wall along x; hinge at the low-x side
    const g = new THREE.Group(), leaf = [], add = (geo, col) => leaf.push(tint(geo.index ? geo.toNonIndexed() : geo, col));
    add(new THREE.BoxGeometry(w, 2.1, .05).translate(w / 2, 1.05, 0), color);
    for (const s of [-1, 1]) { add(new THREE.BoxGeometry(.13, .02, .03).translate(w - .13, 1.02, s * .06), C.metal); add(new THREE.BoxGeometry(.07, .2, .02).translate(w - .09, 1.06, s * .035), C.metal); }
    const m = new THREE.Mesh(mergeGeometries(leaf), solid); m.castShadow = false; g.add(m); g.position.set(ox + x, 0, oz + z); scene.add(g);
    doors[id] = { group: g, open: 0, target: 0, max: open, hit: open ? block(x, x + w, z - .05, z + .05) : null };
    for (const [a, b, c, d] of [[x - .07, x + .012, 0, 2.17], [x + w - .012, x + w + .07, 0, 2.17], [x - .07, x + w + .07, 2.088, 2.17]]) box(a, b, c, d, z - .085, z + .085, C.frame);
    if (sign) { const k = z < -1 ? 1 : -1; panel(x + w / 2, 2.3, z + k * .075, .8, .25, k > 0 ? 's' : 'n', new THREE.MeshBasicMaterial({ map: signTex(sign) })); }
  }

  const tile = T('tile', tileTex), carpetA = T('web', webCarpet), carpetB = T('lines', lineCarpet), wood = T('wood', woodTex), plank = T('plank', plankTex);

  // The layout follows the hotel's architectural drawings, checked against its photos.
  // x = 0 is the middle of the lobby, z = 0 the lobby side of the hallway, -z = away from the entrance. Metres.
  const HH = 3.05, HN = -1.95, hx = 23.3, hw = -12.7, RHT = 2.74, leafC = '#7a5e4a';
  const at = (x, z, turn, draw) => { ox = x; oz = z; qt = turn; draw(); ox = oz = 0; qt = false; };   // draw something turned a quarter to the left

  // ===== LOBBY =====
  const H = 3.35, S = 7.17;
  floor(-5.34, 3.86, 0, S, tile, 1.9); floor(3.86, 7.72, 0, 3.4, tile, 1.9);
  ceiling(-2.67, 3.86, 0, S, H, [[-1.4, 1.2], [.6, 1.2], [2.6, 1.2], [-1.4, 3.6], [.6, 3.6], [2.6, 3.6], [-1.4, 6], [.6, 6], [2.6, 6]]);
  wall('x', S, -5.34, 3.86, H, [{ a: -1.8, b: 1.8, y0: 0, y1: 2.45 }]);
  wall('z', -3.86, 0, 2, H); ceiling(-3.86, -2.67, 0, 2, H);
  wall('x', 0, -3.86, 3.86, H, [{ a: -3.8, b: 3.86, y0: 0, y1: HH }]);
  wall('z', 3.86, 0, S, H, [{ a: .3, b: 1.5, y0: 0, y1: 2.59 }, { a: 1.8, b: S - .06, y0: 0, y1: 2.59 }]);
  // front desk alcove on the left wall
  box(-3.86, -2.67, 0, H, 2, 2.5, C.wall, { hit: true }); box(-3.86, -2.67, 2.44, H, 2.5, S - .06, C.wall);
  wall('z', -5.34, 2, S, RHT, [], C.olive); wall('x', 2, -5.34, -3.86, RHT); ceiling(-5.34, -3.86, 2, S, RHT, [[-4.5, 3.4], [-4.5, 4.8], [-4.5, 6.2]]);
  box(-5.28, -3.4, 0, 2.44, S - .1, S - .06, C.navy); box(-5.28, -5.24, 0, RHT, 6.45, S - .06, C.navy);
  for (let i = 0; i < 16; i++) box(-4.9, -4, 1.0 + i * .075, 1.05 + i * .075, S - .13, S - .1, '#dfe6ec');
  // entrance: two sets of glass doors with the vestibule between them
  const V = 10.35, outside = B('sky', skyTex), glassDoors = z => {
    for (const x of [-1.8, -.92, -.025, .87, 1.75]) box(x, x + .05, 0, 2.45, z - .04, z + .04, C.black);
    for (const [a, b] of [[0, .12], [2.1, 2.16], [2.4, 2.45]]) box(-1.8, 1.8, a, b, z - .04, z + .04, C.black); block(-1.8, 1.8, z - .1, z + .1);
  };
  floor(-2.28, 3.86, S, V, tile, 1.9); ceiling(-2.28, 3.86, S, V, HH, [[0, 8.7]]); wall('z', -2.28, S, V, HH); wall('z', 3.86, S, V, HH); wall('x', V, -2.28, 3.86, HH, [{ a: -1.8, b: 1.8, y0: 0, y1: 2.45 }]);
  glassDoors(S); glassDoors(V); box(-1.3, 1.3, 0, .015, 7.9, 9.7, '#3a3c42'); box(-1.3, 1.3, 0, .015, 5.5, 6.9, '#3a3c42');
  panel(0, 2.6, 17, 22, 9, 'n', outside); floor(-9, 9, V, 17, mat('pave', () => new THREE.MeshLambertMaterial({ color: '#b9b2a6' })), 1);
  for (const x of [-3.9, 3.9]) box(x - .65, x + .65, 0, 4, 12.6, 13.5, '#d9cbb0'); box(-4.6, 4.6, 3.2, 3.8, 11, 16, '#c3b193');
  // front desk: two units with a walkway between, white tops, walnut fronts, art on the wall behind
  at(1.13, 4.8, true, () => {
    if (logo) { const m = new THREE.MeshBasicMaterial({ map: logo, transparent: true }); mats.logo = m; panel(0, 2.9, -3.79, 1.75, .42, 's', m); }
    const walnut = T('walnut', woodTex, { color: '#a07a64' });
    for (const s of [-1, 1]) {
      const L = (a, b) => [Math.min(s * a, s * b), Math.max(s * a, s * b)];
      let [a, b] = L(.47, 2.05); box(a, b, 0, .84, -4.62, -4.05, 0, { map: walnut }); box(a - .04, b + .04, .84, .89, -4.66, -3.98, C.white, { r: .015 }); block(a, b, -4.66, -3.98);
      [a, b] = L(1.0, 2.05); box(a, b, 0, 1.1, -5.1, -4.63, 0, { map: walnut }); box(a - .04, b + .04, 1.1, 1.15, -5.14, -4.57, C.white, { r: .015 }); block(a, b, -5.14, -4.57);
      [a, b] = L(1.4, 1.93); box(a, b, 1.3, 1.65, -5.02, -4.99, C.black); const m = (a + b) / 2; box(m - .03, m + .03, 1.15, 1.34, -5.04, -5, C.black); box(m - .13, m + .13, 1.15, 1.165, -5.1, -4.9, C.black);
      box(s * .78 - .06, s * .78 + .06, .89, 1.03, -4.42, -4.32, C.black); box(s * .78 - .09, s * .78 + .09, 1.02, 1.05, -4.44, -4.26, C.metal);
      for (let i = 0; i < 9; i++) { const g = new THREE.TetrahedronGeometry(.15 - i * .004); g.scale(1, 1, .25); g.rotateZ(i * 1.7); place(g, s * (.95 + i * .12), 2.3 - Math.pow(i / 8, 1.6) * .6, -6.36); tint(g, i % 2 ? '#26272a' : '#3a3b3e'); put(g, solid); }
    }
    for (const [x, y, r, c] of [[-.5, 2.05, .16, '#c9c3b2'], [-.22, 2.23, .2, '#8fb0aa'], [0, 1.93, .27, C.gold], [.3, 2.21, .19, '#c9c3b2'], [.52, 2.01, .16, '#7f9f9b'], [.1, 2.37, .12, C.gold], [-.62, 2.27, .1, '#7f9f9b'], [.68, 2.25, .11, C.gold]]) { const g = new THREE.CylinderGeometry(r, r * .7, .05, 22); g.rotateX(Math.PI / 2); place(g, x, y, -6.35); tint(g, c); put(g, solid); }
  });
  function plant(x, z, h = 1.5) { cyl(x, 0, .4, z, .17, .23, '#e9e6e0', { hit: true }); cyl(x, .4, h * .7, z, .02, .015, '#6e5b45'); for (let i = 0; i < 17; i++) { const a = i * 2.4, r = .1 + (i % 5) * .06, g = new THREE.SphereGeometry(.14, 6, 4); g.scale(1, .22, .55); g.rotateZ(.6 - (i % 3) * .35); g.rotateY(a); place(g, x + Math.cos(a) * r, h * (.52 + (i / 17) * .5), z + Math.sin(a) * r); tint(g, i % 3 ? C.green : '#6a9660'); put(g, solid); } }
  plant(-2.35, 6.75, 1.5); plant(-3.4, 1.6, 1.6);
  // the lobby tree, in December only
  if (new Date().getMonth() === 11) {
    const x = 2.95, z = 6.3; cyl(x, 0, .3, z, .3, .3, '#8a2b2f', { hit: true });
    for (let i = 0; i < 6; i++) { cyl(x, .28 + i * .33, .95 + i * .33, z, .78 - i * .12, .1, i % 2 ? '#7f9585' : '#5f7d69', { seg: 14 }); }
    for (let i = 0; i < 46; i++) { const f = i / 46, r = .74 * (1 - f) + .05, a = i * 2.4; ball(x + Math.cos(a) * r, .42 + f * 2.05, z + Math.sin(a) * r, i % 3 ? .028 : .06, i % 3 ? '#ffdf9a' : ['#b3262c', '#c79a3f', '#2c5a3d'][i % 9 / 3 | 0], { glow: i % 3 > 0 }); }
    ball(x, 2.65, z, .1, '#cfd3d6', { d: 0 });
  }
  // counter space between the lounge and the hallway
  ceiling(3.86, 7.72, 0, 3.4, RHT, [[5.6, 1.7]]);
  box(3.92, 4.62, 0, .3, .3, 1.5, C.walnut); box(3.92, 4.6, .1, .88, .3, 1.5, 0, { map: mats.walnut }); box(3.9, 4.64, .88, .92, .28, 1.52, C.white, { r: .01 }); block(3.86, 4.62, .3, 1.5); box(3.86, 4.65, 0, RHT, 1.5, 1.8, C.wall, { hit: true });
  box(6.95, 7.66, .7, .75, .1, 3.2, C.white, { r: .01 }); for (const z of [.12, 1.6, 3.12]) box(7, 7.64, 0, .7, z, z + .05, C.walnut); block(6.95, 7.66, .1, 3.2);

  // ===== LOUNGE ===== (drawn facing its window, then turned to face the front of the building)
  floor(3.86, 7.72, 3.4, 8.49, carpetA, 2.1); ceiling(3.86, 7.72, 3.4, 8.49, RHT, [[4.7, 4.3], [6.8, 4.3], [4.7, 7.6], [6.8, 7.6]]);
  wall('z', 7.72, 0, 8.49, RHT); wall('x', 8.49, 3.86, 7.72, RHT); wall('z', 3.86, S, 8.49, RHT); wall('x', 3.4, 3.86, 7.72, RHT, [{ a: 3.92, b: 7.66, y0: 0, y1: 2.59 }]);
  at(3.22, -3.11, true, () => {
    curtains(-11.54, 2.57, 1.6, .8, 2.25, 'e', true);
    box(-11.35, -10.45, .24, .46, 1.52, 3.62, C.sofa, { r: .07, hit: true }); box(-11.4, -11.15, .3, 1.08, 1.47, 3.67, C.sofa, { r: .06 }); for (const z of [1.47, 3.55]) box(-11.35, -10.75, .3, .98, z, z + .12, C.sofa, { r: .05 });
    for (const x of [-11.2, -10.6]) for (const z of [1.67, 3.47]) cyl(x, 0, .25, z, .02, .03, C.oak, { seg: 8 });
    for (const z of [2.02, 3.12]) { const g = new RoundedBoxGeometry(.42, .42, .14, 3, .06); g.rotateZ(Math.PI / 4); g.rotateY(Math.PI / 2 - .25); g.rotateZ(.2); place(g, -11, .75, z); tint(g, C.blue); put(g, solid); }
    const tx = -9.3, tz = 2.75; cyl(tx, 0, .4, tz, .56, .56, C.gold, { seg: 40, hit: true }); for (const y of [.1, .2, .3]) cyl(tx, y, y + .012, tz, .565, .565, '#7d653b', { seg: 40 }); cyl(tx, .4, .45, tz, .59, .59, C.white, { seg: 40 });
    for (const [dx, dz, c] of [[-.12, .05, '#e5e0d4'], [.12, -.02, '#c9d2dc'], [.3, .1, '#efece6']]) box(tx + dx - .11, tx + dx + .11, .45, .462, tz + dz - .15, tz + dz + .15, c);
    const flo = T('floral', floralTex), k = 1.98;                 // armchairs, with their backs to the lobby
    for (const x of [-9.75, -8.6]) { box(x - .42, x + .42, .16, .46, k - .95, k - .2, 0, { map: flo, r: .07 }); box(x - .42, x + .42, .3, .98, k - 1.15, k - .92, 0, { map: flo, r: .07 }); for (const s of [-.46, .36]) box(x + s, x + s + .12, .16, .66, k - 1.1, k - .22, 0, { map: flo, r: .05 }); block(x - .48, x + .48, k - 1.2, k - .2); for (const s of [-.36, .36]) cyl(x + s, 0, .17, k - .3, .02, .03, C.oak, { seg: 8 }); box(x - .2, x + .2, .5, .88, k - .93, k - .8, C.blue, { r: .06 }); }
    cyl(-10.95, .52, .55, 1.12, .27, .27, C.white, { seg: 28, hit: true }); cyl(-10.95, 0, .52, 1.12, .02, .02, C.metal, { seg: 8 }); cyl(-10.95, 0, .02, 1.12, .2, .2, C.metal); lamp(-10.95, .55, 1.12, { ceramic: true });
    box(-9.95, -8.45, 0, .1, 4, 4.44, C.white); box(-9.85, -8.55, .1, 1.12, 4.12, 4.44, C.white); box(-9.98, -8.42, 1.12, 1.2, 3.98, 4.44, C.white, { r: .015 }); for (const x of [-9.85, -8.75]) box(x, x + .2, .1, 1.1, 4.06, 4.14, '#efece5');
    block(-9.98, -8.42, 3.98, 4.44); box(-9.6, -8.8, .16, .92, 4.09, 4.13, C.black);
    mats.fire = new THREE.MeshBasicMaterial({ map: fireTex() }); panel(-9.2, .5, 4.085, .7, .56, 'n', mats.fire);
    box(-9.95, -8.45, 1.5, 2.36, 4.36, 4.42, C.black);
    mats.tv = new THREE.MeshBasicMaterial({ color: '#ffffff' });
    mats.tv.map = canvas(512, 288, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.fillStyle = C.navy; g.textAlign = 'center'; g.font = '700 38px Merriweather,Georgia,serif'; g.fillText('Welcome', w / 2, 84); g.font = '400 22px Rubik,system-ui,sans-serif'; g.fillText('Wills Point, Texas', w / 2, 236); });
    panel(-9.2, 1.93, 4.355, 1.44, .8, 'n', mats.tv); if (logo) panel(-9.2, 1.9, 4.35, .92, .22, 'n', mats.logo);
    cyl(-9.7, 1.2, 1.36, 4.22, .09, .12, '#4b4640'); for (let i = 0; i < 12; i++) { const g = new THREE.SphereGeometry(.07, 5, 4); g.scale(1, .3, .7); place(g, -9.7 + (rnd() - .6) * .34, 1.42 - i * .03, 4.14 + (rnd() - .5) * .14); tint(g, i % 2 ? C.green : '#6fa05f'); put(g, solid); }
  });
  const tv = mats.tv, fire = mats.fire;

  // ===== BREAKFAST ROOM =====
  const bz = -10.47, bh = 3.05, trays = [[-2.1, -.12], [.12, 2.1]], t0 = -7.4, t1 = -3.2, th = 3.6;
  floor(-6.95, 3.86, bz, HN, tile, 1.9);
  ceiling(-3.86, 3.86, bz, t0, bh, [[-1.8, -8.6], [0, -8.6], [1.8, -8.6], [-1.8, -9.8], [1.8, -9.8]]); ceiling(-3.86, 3.86, t1, HN, bh, [[-1.8, -2.6], [0, -2.6], [1.8, -2.6]]);
  ceiling(-3.86, trays[0][0], t0, t1, bh, [[-2.9, -4.3], [-2.9, -6.3]]); ceiling(trays[0][1], trays[1][0], t0, t1, bh); ceiling(trays[1][1], 3.86, t0, t1, bh);
  for (const [a, b] of trays) {
    ceiling(a, b, t0, t1, th); for (const x of [a, b]) box(x - .02, x + .02, bh, th, t0, t1, '#e3ddd2', { glow: true }); for (const z of [t0, t1]) box(a, b, bh, th, z - .02, z + .02, '#d9d3c7', { glow: true });
    const x = (a + b) / 2, z = -5.3; cyl(x, 2.75, th, z, .012, .012, C.black, { seg: 6, glow: true });            // branch chandelier with glass balls
    for (let i = 0; i < 8; i++) { const an = i / 8 * Math.PI * 2, up = i % 2 ? .16 : -.1, r = i % 2 ? .3 : .48, g = new THREE.CylinderGeometry(.01, .01, r, 5); g.rotateZ(Math.PI / 2); g.translate(r / 2, 0, 0); g.rotateZ(Math.atan2(up, r) * .8); g.rotateY(-an); place(g, x, 2.72, z); tint(g, C.black); put(g, glow); ball(x + Math.cos(an) * r, 2.72 + up * .8, z + Math.sin(an) * r, .065, '#fff4da', { glow: true }); }
  }
  wall('x', HN, -3.86, 3.86, bh, [{ a: -2.87, b: 2.87, y0: 0, y1: 2.59 }]);
  wall('z', 3.86, bz, HN, bh); wall('x', bz, -3.86, 3.86, bh);
  wall('z', -3.86, bz, HN, bh, [{ a: -7.36, b: -6.2, y0: 0, y1: 2.44 }, { a: -4.15, b: -2.95, y0: 0, y1: 2.44 }]);
  for (const x of [-1.77, 1.78]) curtains(x, bz + .06, 1.6, .15, 2.2, 's', true);
  box(-.55, .55, 1.6, 2.2, bz + .06, bz + .11, C.black);
  box(2.9, 3.8, 2.59, bh - .005, bz + .06, HN - .06, '#ddd6ca', { glow: true });                                        // lower ceiling above the bench seats
  // serving area with its counters
  wall('z', -6.95, -7.6, HN, bh, [], '#e9e6df'); wall('x', -7.6, -6.95, -3.86, bh); ceiling(-6.95, -3.86, -7.6, HN, bh, [[-5, -3.6], [-5, -6.6]]);
  const cab = (x0, x1, z0, z1, top = .92) => { box(x0, x1, .08, top - .04, z0, z1, 0, { map: mats.walnut }); box(x0 - .03, x1 + .03, top - .04, top, z0 - .03, z1 + .03, C.white, { r: .01 }); block(x0, x1, z0, z1); };
  cab(-6.88, -6.2, -7.4, -2.6); cab(-3.8, -3.16, -6.05, -4.3); box(-3.8, -3.79, .92, bh, -6.18, -4.17, '#f4f2ee');
  for (const [z, h, c] of [[-4.6, .36, C.black], [-4.95, .42, C.metal], [-5.3, .36, C.black], [-5.75, .16, '#b3262c']]) box(-3.68, -3.42, .92, .92 + h, z - .11, z + .11, c, { r: .02 });
  for (const z of [-3.3, -4.6, -5.9, -6.9]) box(-6.75, -6.4, .92, 1.2, z - .2, z + .2, z < -5 ? C.metal : C.black, { r: .03 });
  // tables and chairs
  const seat = (x, z, a, leather) => {                             // a = quarter turns; the back is on the -z side at 0
    const r = [[1, 0], [0, 1], [-1, 0], [0, -1]][a], bx = (u0, u1, y0, y1, w0, w1, c, o) => { const f = (u, w) => [x + u * r[0] + w * r[1], z - u * r[1] + w * r[0]], [p, q] = f(u0, w0), [s, t] = f(u1, w1); box(Math.min(p, s), Math.max(p, s), y0, y1, Math.min(q, t), Math.max(q, t), c, o); };
    if (leather) { bx(-.27, .27, .36, .48, -.25, .27, '#4a3c36', { r: .04 }); bx(-.29, .29, .44, .82, -.32, -.23, '#4a3c36', { r: .04 }); for (const s of [-1, 1]) bx(s > 0 ? .22 : -.29, s > 0 ? .29 : -.22, .4, .66, -.28, .16, '#43362f', { r: .03 }); }
    else { bx(-.22, .22, .42, .48, -.22, .22, '#c08a4a', { r: .02 }); bx(-.22, .22, .62, .86, -.25, -.21, '#b0813f'); for (const u of [-.21, .17]) bx(u, u + .04, .4, .86, -.25, -.21, C.oak); }
    for (const u of [-.22, .18]) for (const w of [-.24, .18]) bx(u, u + .04, 0, .4, w, w + .04, leather ? '#5e4a3b' : C.oak);
    block(x - .27, x + .27, z - .27, z + .27);
  };
  for (const x of [-1.3, 1.05]) for (const z of [-4.2, -6.2, -8]) {
    box(x - .4, x + .4, .72, .76, z - .4, z + .4, C.white, { r: .012 }); cyl(x, .02, .72, z, .035, .035, C.black, { seg: 8 }); box(x - .28, x + .28, 0, .03, z - .28, z + .28, C.black); block(x - .4, x + .4, z - .4, z + .4);
    seat(x, z - .62, 0, true); seat(x, z + .62, 2, true); if (z !== -8) { seat(x - .62, z, 1, true); }
  }
  box(3.25, 3.75, .1, .46, -9.9, -2.7, '#6e6660'); box(3.22, 3.78, .4, .5, -9.9, -2.7, '#8b837b', { r: .03 }); for (let i = 0; i < 6; i++) box(3.62, 3.8, .5, 1.1, -9.9 + i * 1.2 + .01, -8.7 + i * 1.2 - .01, '#8b837b', { r: .04 }); block(3.22, 3.8, -9.9, -2.7);
  for (let i = 0; i < 6; i++) { const z = -9.3 + i * 1.2; box(2.6, 3.2, .72, .76, z - .34, z + .34, C.white, { r: .012 }); cyl(2.95, .02, .72, z, .035, .035, C.black, { seg: 8 }); box(2.75, 3.15, 0, .03, z - .2, z + .2, C.black); block(2.6, 3.2, z - .34, z + .34); seat(2.42, z, 1, false); }
  const canvasArt = T('art', artTex); for (const z of [-4.4, -6, -7.6]) { box(3.77, 3.8, 1.4, 2.1, z - .3, z + .3, C.black); panel(3.765, 1.75, z, .58, .68, 'w', canvasArt); }
  box(-3.3, -1.1, 1.0, 1.06, -9.75, -9.1, 0, { map: wood }); for (const x of [-3.25, -1.2]) box(x, x + .06, 0, 1, -9.7, -9.15, C.frame); block(-3.3, -1.1, -9.75, -9.1);
  for (const x of [-2.9, -2.2, -1.5]) { box(x - .2, x + .2, .66, .73, -8.98, -8.6, C.blue, { r: .02 }); box(x - .2, x + .2, .8, 1.05, -8.62, -8.58, C.oak); for (const u of [-.18, .14]) for (const w of [-8.96, -8.64]) box(x + u, x + u + .04, 0, .66, w, w + .04, C.oak); block(x - .22, x + .22, -9, -8.58); }
  box(-2.7, -1.7, 2.35, 2.5, -9.52, -9.32, C.metal); box(-2.62, -1.78, 2.33, 2.36, -9.48, -9.36, '#fff4da', { glow: true }); for (const x of [-2.5, -1.9]) cyl(x, 2.5, bh, -9.42, .008, .008, C.black, { seg: 5 });

  // ===== HALLWAY =====
  floor(hw, 7.72, HN, 0, tile, 1.9); floor(7.72, hx, HN, 0, carpetB, .75);
  ceiling(hw, hx, HN, 0, HH, [-11.6, -9, -6.4, -2.6, 0, 2.6, 5.8, 11.8, 18.1, 22.2].map(x => [x, -.975]));
  for (const [a, b] of [[7.72, 9.65], [13.95, 16.9], [19.3, 21.25]]) { box(a, b, RHT, HH - .004, HN + .06, -.06, '#dfd9ce', { glow: true }); for (const x of [(a + b) / 2]) { const d = new THREE.CircleGeometry(.085, 16); d.rotateX(Math.PI / 2); place(d, x, RHT - .01, -.975); tint(d, '#fffdf4'); put(d, glow); } }
  const hole = (a, w = .92) => ({ a, b: a + w, y0: 0, y1: 2.1 }), far = [7.87, 14.25, 15.7, 19.45], near = [7.87, 14.25, 15.7, 19.45];
  wall('x', HN, hw, -3.86, HH, [{ a: -10.05, b: -7.95, y0: 0, y1: 2.44 }]); wall('x', HN, 3.86, hx, HH, [hole(5.2), ...far.map(a => hole(a))]);
  wall('x', 0, hw, -3.86, HH, [hole(-6), hole(-9)]); wall('x', 0, 3.86, 7.72, HH, [{ a: 4.65, b: 6.75, y0: 0, y1: 2.59 }]); wall('x', 0, 7.72, hx, HH, near.map(a => hole(a)));
  wall('z', hw, HN, 0, HH); wall('z', hx, HN, 0, HH);
  door('queens', near[0], 0, .92, leafC, 'Double Queen', -1.5); door('suite', near[1], 0, .92, leafC, 'King Suite'); door('n3', near[2], 0, .92, leafC); door('king', near[3], 0, .92, leafC, 'Standard King', -1.5);
  far.forEach((a, i) => door('f' + i, a, HN, .92, leafC)); door('f9', 5.2, HN, .92, leafC); door('w1', -6, 0, .92, leafC); door('w2', -9, 0, .92, leafC);
  for (const a of [...far, 5.2]) block(a, a + .92, HN - .1, HN + .1); for (const a of [near[1], near[2], -6, -9]) block(a, a + .92, -.1, .1);
  const art = canvasArt, sconce = (x, z, f) => { box(x - .06, x + .06, 1.62, 1.92, z - .05, z + .05, C.shade, { glow: true, r: .02 }); shade(x, 1.8, z + (f === 's' ? .008 : -.008), f, 1.6); };
  for (const x of [11.7, 18.1, -7.4]) { sconce(x, HN + .07, 's'); sconce(x, -.07, 'n'); }
  box(hx - .1, hx - .06, 1.02, 1.98, -1.35, -.6, C.black); panel(hx - .105, 1.5, -.975, .68, .88, 'w', art);
  const sign = (x, y, z, w, f, a, b) => panel(x, y, z, w, w * .3125, f, new THREE.MeshBasicMaterial({ map: signTex(a, b) }));
  sign(hw + .07, 1.75, -.975, 1.3, 'e', 'Conference hall'); sign(4.25, 2.3, -.07, .7, 'n', 'Lobby'); sign(3.35, 2.1, HN + .07, .8, 's', 'Rooms'); sign(-3.37, 1.75, HN + .07, .8, 's', 'Elevator'); sign(0, 2.8, HN + .07, 1.15, 's', 'Breakfast', '6 AM to 9 AM');
  // elevator lobby
  const ez = -7.5; floor(-10.2, -6.95, ez, HN, tile, 1.9); ceiling(-10.2, -7, ez, HN, H, [[-8.6, -3.4], [-8.6, -5.6]]); wall('z', -10.2, ez, HN, H, [{ a: -3.95, b: -2.85, y0: 0, y1: 2.15 }]); wall('z', -7.08, ez, HN, H); wall('x', ez, -10.2, -7, H);
  box(-10.26, -10.22, 0, 2.15, -3.95, -2.85, '#b9bcc0'); block(-10.3, -10.18, -3.95, -2.85); box(-10.22, -10.21, 0, 2.15, -3.41, -3.39, '#6d7074'); for (const [a, b, c, d] of [[-4.05, -3.95, 0, 2.25], [-2.85, -2.75, 0, 2.25], [-4.05, -2.75, 2.15, 2.25]]) box(-10.24, -10.1, c, d, a, b, '#8f9296');
  box(-10.13, -10.11, 1.02, 1.22, -2.6, -2.5, '#c9ccd0');

  // ===== GUEST ROOMS ===== (local x: 0 = headboard wall, z: 0 = hallway wall, going towards the window)
  function guestRoom({ x: rx, L, beds, stands, chair: az, desk: dz, tv: tz, window: wx }) {
  ox = rx; oz = 0; sx = -1;                                  // headboard on the right as you walk in, as in the rooms on the front of the building
  const W = 3.8, RH = RHT, BZ = 2.79, back = 'n';
  floor(2.25, W, .06, BZ, carpetB, .75); floor(0, W, BZ, L, carpetB, .75); ceiling(0, W, 0, L, RH, [[3.1, 1.2], [3.1, 4.4]]);
  wall('z', 0, 0, L, RH, [], C.wallRoom); wall('z', W, 0, L, RH, [], C.wallRoom); wall('x', L, 0, W, RH, [], C.wallRoom);
  // bathroom: vanity on the hallway side, toilet, bathtub at the far end; closet next to the bathtub
  floor(0, 2.2, .06, BZ, plank, 1.2, .004); wall('z', 2.25, 0, BZ, RH, [{ a: .95, b: 1.85, y0: 0, y1: 2.1 }], C.bath, '#77736e'); wall('x', BZ, 0, 2.5, RH, [], C.wallRoom); ceiling(.06, 2.2, .06, BZ - .06, 2.44, [[1.1, 1.3]]);
  for (const [a, b, c] of [[.88, .962, 2.17], [1.838, 1.92, 2.17]]) box(2.17, 2.33, 0, c, a, b, C.frame); box(2.17, 2.33, 2.088, 2.17, .88, 1.92, C.frame);
  box(.06, .1, 0, 2.44, .06, BZ - .06, C.bath); box(.1, 2.19, 0, 2.44, .06, .08, C.bath); box(.3, 2, .8, .85, .08, .64, C.white, { r: .015 }); box(.34, 1.96, .62, .8, .08, .58, '#ece9e4'); block(.3, 2, 0, .64); box(.3, 2, .85, .95, .08, .1, C.white);
  box(.9, 1.4, .845, .856, .22, .5, '#dcdad6'); box(1.135, 1.165, .85, 1.06, .14, .17, '#b9bcc0'); box(1.14, 1.16, 1.04, 1.06, .14, .32, '#b9bcc0');
  box(.45, 1.85, 1.08, 2.02, .08, .11, '#ffffff', { glow: true }); box(.52, 1.78, 1.15, 1.95, .108, .114, '#aebac2');   // lighted mirror
  box(.1, .62, 0, .4, 1.12, 1.52, C.white, { r: .09, hit: true }); box(.3, .78, .36, .44, 1.11, 1.53, C.white, { r: .04 }); box(.09, .29, .4, .84, 1.09, 1.55, C.white, { r: .04 }); // toilet
  for (const z of [1.18, 1.46]) box(.11, .17, 1.42, 1.86, z - .11, z + .11, '#fdfdfc', { r: .02 }); box(.1, .14, 1.86, 1.88, 1.02, 1.62, C.metal);
  box(.1, 1.95, 0, 2.44, BZ - .08, BZ - .06, '#e9e6e0'); box(.1, 1.95, 0, .42, 2.02, 2.1, C.white); box(.1, 1.95, .38, .44, 2, 2.72, C.white, { r: .02 }); box(.2, 1.85, .43, .445, 2.12, 2.64, '#dfdcd6'); block(.06, 2.2, 2, BZ); box(1.95, 2.19, 0, 2.44, 2, BZ - .06, C.bath);
  box(.1, 1.95, 2.0, 2.02, 2, 2.02, '#c2c5c8'); { const g = new THREE.PlaneGeometry(.95, 1.8); place(g, 1.45, 1.08, 2.0); put(g, T('curtB', () => curtainTex(false), { side: THREE.DoubleSide })); }
  box(2.31, 2.5, 0, RH - .004, 2, BZ + .055, C.wallRoom, { hit: true }); box(2.5, 2.52, .02, 2.1, 2.08, 2.72, leafC); box(2.52, 2.56, 1, 1.03, 2.14, 2.24, C.metal);
  // bed wall: beds = [centre, half width]
  for (const [hb, hw] of beds) {
    box(.06, .13, .45, 1.62, hb - hw - .02, hb + hw + .02, C.frame); panel(.135, 1.03, hb, hw * 2 - .08, 1.06, 'e', wood);
    box(.3, 2.0, 0, .14, hb - hw + .25, hb + hw - .25, C.black); box(.14, 2.12, .12, .36, hb - hw + .06, hb + hw - .06, C.base, { r: .02 });
    box(.14, 2.2, .34, .6, hb - hw + .03, hb + hw - .03, C.linen, { r: .09 }); box(.62, 2.23, .32, .63, hb - hw + .01, hb + hw - .01, C.white, { r: .1 }); box(.66, .98, .6, .655, hb - hw + .04, hb + hw - .04, '#ffffff', { r: .025 }); block(.1, 2.24, hb - hw, hb + hw);
    const pw = hw * .8; for (const [z, x] of [[-hw / 2, .3], [hw / 2, .3], [0, .5]]) { const g = new RoundedBoxGeometry(.17, .44, z ? pw : pw * .82, 3, .08); g.rotateZ(.42); place(g, x + .06, .8, hb + z); tint(g, z ? '#f4f3f0' : '#ffffff'); put(g, solid); }
  }
  for (const z of stands) { box(.08, .5, .08, .62, z - .25, z + .25, 0, { map: wood }); box(.49, .505, .34, .56, z - .2, z + .2, C.black); box(.06, .52, .62, .65, z - .27, z + .27, C.oak); block(.06, .52, z - .27, z + .27); lamp(.27, .65, z); shade(.075, 1.15, z, 'e', 1.7); }
  box(.34, .46, .65, .7, stands[0] + .06, stands[0] + .22, C.black, { r: .015 });
  // armchair corner
  const ax = .62; box(ax - .36, ax + .36, .18, .44, az - .36, az + .34, C.chairBlue, { r: .07 }); box(ax - .4, ax - .22, .22, .94, az - .36, az + .34, C.chairBlue, { r: .07 }); for (const s of [-.42, .32]) box(ax - .34, ax + .32, .2, .62, az + s, az + s + .11, C.chairBlue, { r: .05 }); block(ax - .42, ax + .4, az - .44, az + .46);
  for (const x of [-.28, .28]) for (const z of [-.28, .28]) cyl(ax + x, 0, .19, az + z, .015, .022, C.oak, { seg: 8 });
  // window, valance, heating unit
  curtains(wx, L - .06, 1.7, .85, 2.2, back, false); box(wx - .75, wx + .75, .1, .56, L - .34, L - .07, '#d7d2c6', { r: .02, hit: true }); for (let i = 0; i < 6; i++) box(wx - .69, wx + .69, .2 + i * .04, .215 + i * .04, L - .355, L - .335, '#a9a498');
  oz += tz - 3.85;                                           // TV wall, drawn around z = 3.85
  box(W - .13, W - .07, .92, 1.98, 2.95, 4.75, C.frame); panel(W - .135, 1.45, 3.85, 1.7, .96, 'w', wood);
  box(W - .19, W - .14, 1.12, 1.8, 3.25, 4.45, C.black); panel(W - .195, 1.46, 3.85, 1.14, .62, 'w', tv); if (logo) panel(W - .2, 1.45, 3.85, .74, .18, 'w', mats.logo);
  box(W - .58, W - .07, .06, .86, 2.95, 4.75, C.greyWood); box(W - .61, W - .06, .86, .9, 2.92, 4.78, C.oak); block(W - .61, W, 2.92, 4.78);
  box(W - .595, W - .575, .12, .8, 4.24, 4.7, '#7f776d'); for (const y of [.12, .36, .6]) { box(W - .595, W - .575, y, y + .2, 3.62, 4.18, '#7f776d'); box(W - .62, W - .6, y + .09, y + .11, 3.75, 4.05, C.black); } box(W - .62, W - .6, .4, .62, 4.29, 4.31, C.black);
  box(W - .59, W - .57, .1, .82, 3, 3.56, '#24221f'); box(W - .62, W - .3, .5, .76, 3.05, 3.5, C.black, { r: .02 }); box(W - .626, W - .62, .54, .72, 3.18, 3.46, '#34373b'); box(W - .628, W - .62, .66, .69, 3.08, 3.15, '#6fe08a', { glow: true });
  cyl(W - .34, .9, 1.12, 3.14, .08, .08, C.black); for (const z of [2.98, 3.28]) cyl(W - .3, .9, 1.01, z, .03, .037, C.white);
  oz = 0;
  // desk
  box(W - .66, W - .07, .72, .76, dz - .65, dz + .65, C.oak); for (const x of [W - .63, W - .13]) for (const z of [dz - .62, dz + .57]) box(x, x + .05, 0, .72, z, z + .05, C.frame); block(W - .66, W, dz - .65, dz + .65);
  box(W - .1, W - .065, 1.12, 1.86, dz - .3, dz + .3, C.black); panel(W - .105, 1.49, dz, .52, .66, 'w', art);
  box(W - .3, W - .2, .76, .78, dz + .32, dz + .52, C.metal); box(W - .26, W - .24, .76, 1.2, dz + .41, dz + .43, C.metal); cyl(W - .3, 1.02, 1.2, dz + .3, .1, .09, C.shade, { glow: true }); shade(W - .075, 1.3, dz + .35, 'w', 1.2);
  box(W - .32, W - .14, .76, 1.02, dz - .56, dz - .38, C.black, { r: .02 });
  const cx = W - .8; box(cx - .24, cx + .24, .44, .52, dz - .25, dz + .25, C.blue, { r: .04 }); box(cx - .28, cx - .2, .56, 1.06, dz - .22, dz + .22, C.blue, { r: .04 }); cyl(cx, .1, .44, dz, .025, .025, C.metal, { seg: 8 }); for (let i = 0; i < 5; i++) { const a = i * 1.257, g = new THREE.BoxGeometry(.27, .03, .04); g.translate(.13, 0, 0); g.rotateY(a); place(g, cx, .08, dz); tint(g, C.metal); put(g, solid); } block(cx - .28, cx + .26, dz - .26, dz + .26);
  }
  guestRoom({ x: 23.16, L: 8.45, beds: [[4.9, 1.02]], stands: [3.55, 6.25], chair: 7.45, desk: 6.8, tv: 4.9, window: 1.95 });   // Standard King
  guestRoom({ x: 11.58, L: 8.55, beds: [[3.82, .8], [6.02, .8]], stands: [4.92], chair: 7.65, desk: 6.85, tv: 5.05, window: 2.35 }); // Double Queen
  ox = oz = 0; sx = 1;

  // merge everything that shares a material: about 25 draw calls for the whole scene
  for (const [m, list] of bags) {
    const geo = mergeGeometries(list.map(g => { for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv', ...(m.vertexColors ? ['color'] : [])].includes(k)) g.deleteAttribute(k); if (m.vertexColors) g.deleteAttribute('uv'); return g; }));
    const mesh = new THREE.Mesh(geo, m); mesh.matrixAutoUpdate = false;
    mesh.castShadow = m !== shell && !m.isMeshBasicMaterial && ![tile, carpetA, carpetB, plank, mats.pave].includes(m); mesh.receiveShadow = !m.isMeshBasicMaterial;
    if (m === mats.halo) mesh.renderOrder = 2; scene.add(mesh); list.length = 0;
  }
  // light: soft fill, one overhead light for furniture shadows, warm lamps
  scene.add(new THREE.HemisphereLight('#ffffff', '#d8cdbd', 2.15));
  const sun = new THREE.DirectionalLight('#fff4e4', 1.25); sun.position.set(7.3, 16, 3); sun.target.position.set(5.3, 0, -1); scene.add(sun, sun.target);
  if (shadows) { sun.castShadow = true; Object.assign(sun.shadow.camera, { left: -19, right: 19, top: 12, bottom: -12, near: 1, far: 30 }); sun.shadow.mapSize.set(4096, 2048); sun.shadow.radius = 5; sun.shadow.bias = -.0006; sun.shadow.normalBias = .07; }
  const hearth = new THREE.PointLight('#ffa75e', 2.4, 4, 1.7); hearth.position.set(6.6, .7, 6.09);
  const lampA = new THREE.PointLight('#ffd9a3', 1.7, 4, 1.7); lampA.position.set(22.2, 1.5, 4.9);
  const lampB = lampA.clone(); lampB.position.set(10.6, 1.5, 4.92);
  scene.add(hearth, lampA, lampB);
  return { scene, colliders, doors, tick(t) { const f = .84 + .1 * Math.sin(t * 9) + .06 * Math.sin(t * 23); fire.color.setScalar(f); hearth.intensity = 2.4 * f; } };
}
