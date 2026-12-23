// Low-poly, stylised model of the hotel. Shapes, colours and furniture follow the hotel's own photos.
// The floor plan is a placeholder until the real measurements arrive (Stage 2).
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
  let ox = 0, oz = 0, sz = 1;                               // where the current room sits; sz = -1 turns it to face away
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
  const place = (g, x, y, z) => g.translate(ox + x, y, oz + sz * z);
  const block = (x0, x1, z0, z1) => { const a = oz + sz * z0, b = oz + sz * z1; const c = { x0: ox + x0, x1: ox + x1, z0: Math.min(a, b), z1: Math.max(a, b) }; colliders.push(c); return c; };
  // box from corner to corner; r = rounded edge
  function box(x0, x1, y0, y1, z0, z1, color, o = {}) {
    const w = x1 - x0, h = y1 - y0, d = z1 - z0;
    let g = o.r ? new RoundedBoxGeometry(w, h, d, 3, Math.min(o.r, w / 2, h / 2, d / 2)) : new THREE.BoxGeometry(w, h, d);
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
    g.rotateY({ s: 0, e: Math.PI / 2, n: Math.PI, w: -Math.PI / 2 }[face]); place(g, x, y, z); put(g, m);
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
    const bx = (a, b, c, d, n0, n1, col, o) => along ? box(Math.min(x + dir * n0, x + dir * n1), Math.max(x + dir * n0, x + dir * n1), c, d, z + a, z + b, col, o) : box(x + a, x + b, c, d, Math.min(z + sz * dir * n0, z + sz * dir * n1), Math.max(z + sz * dir * n0, z + sz * dir * n1), col, o);
    const pn = (o, n, yy, ww, hh, mm) => along ? panel(x + dir * n, yy, z + o, ww, hh, face, mm) : panel(x + o, yy, z + sz * dir * n, ww, hh, face, mm);
    pn(0, .015, y, w, h, v);
    for (const o of [-w / 2, 0, w / 2]) bx(o - .025, o + .025, y0, y1, 0, .04, '#f3f1ec'); for (const yy of [y0, y1, y0 + h * .68]) bx(-w / 2, w / 2, yy - .025, yy + .025, 0, .04, '#f3f1ec');
    for (const s of [-1, 1]) pn(s * (w / 2 + .12), .09, (y1 + .1) / 2 + .03, .62, y1 + .05, m);
    bx(-w / 2 - .5, w / 2 + .5, y1 - .02, y1 + .26, 0, .17, pattern ? '#7b6a50' : '#8f867f', { r: .02 });
  }
  function door(id, x, z, w, color, sign, open) {          // door in a wall along x; hinge at the low-x side
    const g = new THREE.Group(), leaf = [], add = (geo, col) => leaf.push(tint(geo.index ? geo.toNonIndexed() : geo, col));
    add(new THREE.BoxGeometry(w, 2.1, .05).translate(w / 2, 1.05, 0), color);
    for (const s of [-1, 1]) { add(new THREE.BoxGeometry(.13, .02, .03).translate(w - .13, 1.02, s * .06), C.metal); add(new THREE.BoxGeometry(.07, .2, .02).translate(w - .09, 1.06, s * .035), C.metal); }
    const m = new THREE.Mesh(mergeGeometries(leaf), solid); m.castShadow = false; g.add(m); g.position.set(ox + x, 0, oz + sz * z); scene.add(g);
    doors[id] = { group: g, open: 0, target: 0, max: open, hit: open ? block(x, x + w, z - .05, z + .05) : null };
    for (const [a, b, c, d] of [[x - .07, x, 0, 2.17], [x + w, x + w + .07, 0, 2.17], [x - .07, x + w + .07, 2.1, 2.17]]) box(a, b, c, d, z - .085, z + .085, C.frame);
    if (sign) { const k = z < -3.5 ? 1 : -1; panel(x - .32, 1.62, z + k * .075, .42, .13, k > 0 ? 's' : 'n', new THREE.MeshBasicMaterial({ map: signTex(sign) })); }
  }

  const tile = T('tile', tileTex), carpetA = T('web', webCarpet), carpetB = T('lines', lineCarpet), wood = T('wood', woodTex), plank = T('plank', plankTex);

  // ===== LOBBY =====
  const H = 3.2;
  floor(-6, 6, -7, 6, tile, 1.9);
  ceiling(-6, 6, -7, 6, H, [[-3.5, 3.8], [0, 3.8], [3.5, 3.8], [-3.5, .8], [0, .8], [3.5, .8], [-3.5, -2], [0, -2], [3.5, -2]]);
  wall('x', 6, -6, 6, H, [{ a: -1.35, b: 1.35, y0: 0, y1: 2.45 }]);
  wall('z', -6, -7, 6, H, [{ a: -.9, b: 4.1, y0: 0, y1: 2.75 }]);
  wall('z', 6, -7, 6, H, [{ a: -4.4, b: -2.6, y0: 0, y1: 2.5 }, { a: .9, b: 3.1, y0: 0, y1: 2.35 }]);
  wall('x', -7, -6, 6, H, [], C.olive);
  box(-6, 6, 2.62, H, -4.3, -3.95, C.wall);                // dropped beam in front of the desk
  box(-5.94, -5.9, 0, 2.62, -6.94, -4.3, C.navy); box(-5.94, -4.15, 0, H, -6.94, -6.9, C.navy);   // navy corner
  for (let i = 0; i < 16; i++) box(-5.6, -4.5, 1.15 + i * .075, 1.2 + i * .075, -6.9, -6.87, '#dfe6ec');
  // entrance doors and the view outside
  const outside = B('sky', skyTex); panel(0, 2.6, 10.5, 16, 7, 'n', outside);
  floor(-8, 8, 6.06, 10.5, mat('pave', () => new THREE.MeshLambertMaterial({ color: '#b9b2a6' })), 1);
  for (const x of [-2.9, 2.9]) box(x - .45, x + .45, 0, 3.6, 8.2, 9.1, '#d9cbb0');
  box(-4, 4, 2.95, 3.5, 7.6, 9.6, '#c3b193');
  for (const x of [-1.35, -.02, 1.31]) box(x, x + .05, 0, 2.45, 5.96, 6.04, C.black); box(-1.35, 1.35, 2.1, 2.16, 5.96, 6.04, C.black); box(-1.35, 1.35, 2.4, 2.45, 5.96, 6.04, C.black);
  box(-1.35, 1.35, 0, .12, 5.96, 6.04, C.black); block(-1.35, 1.35, 5.9, 6.1);
  box(-1.3, 1.3, 0, .015, 3.9, 5.7, '#3a3c42');
  if (logo) { const m = new THREE.MeshBasicMaterial({ map: logo, transparent: true }); panel(0, 2.92, -3.94, 1.75, .42, 's', m); mats.logo = m; }
  // front desk: two units with a walkway between, white tops, walnut fronts
  for (const s of [-1, 1]) {
    const L = (a, b) => [Math.min(s * a, s * b), Math.max(s * a, s * b)];
    let [a, b] = L(.95, 3.7); box(a, b, 0, .84, -4.75, -4.05, 0, { map: T('walnut', woodTex, { color: '#a07a64' }) }); box(a - .05, b + .05, .84, .89, -4.8, -3.98, C.white, { r: .015 }); block(a, b, -4.8, -3.98);
    [a, b] = L(1.9, 3.7); box(a, b, 0, 1.1, -5.4, -4.76, 0, { map: mats.walnut }); box(a - .05, b + .05, 1.1, 1.15, -5.45, -4.7, C.white, { r: .015 }); block(a, b, -5.45, -4.7);
    [a, b] = L(2.7, 3.25); box(a, b, 1.3, 1.65, -5.22, -5.19, C.black); box(s * 2.97 - .03, s * 2.97 + .03, 1.15, 1.34, -5.24, -5.2, C.black); box(s * 2.97 - .13, s * 2.97 + .13, 1.15, 1.165, -5.3, -5.1, C.black);
    box(s * 1.5 - .06, s * 1.5 + .06, .89, 1.03, -4.5, -4.4, C.black); box(s * 1.5 - .09, s * 1.5 + .09, 1.02, 1.05, -4.52, -4.34, C.metal);
    // angular wire art either side
    for (let i = 0; i < 9; i++) { const g = new THREE.TetrahedronGeometry(.17 - i * .004); g.scale(1, 1, .25); g.rotateZ(i * 1.7); place(g, s * (1.35 + i * .17), 2.35 - Math.pow(i / 8, 1.6) * .75, -6.88); tint(g, i % 2 ? '#26272a' : '#3a3b3e'); put(g, solid); }
  }
  for (const [x, y, r, c] of [[-.5, 2.1, .16, '#c9c3b2'], [-.22, 2.28, .2, '#8fb0aa'], [0, 1.98, .27, C.gold], [.3, 2.26, .19, '#c9c3b2'], [.52, 2.06, .16, '#7f9f9b'], [.1, 2.42, .12, C.gold], [-.62, 2.32, .1, '#7f9f9b'], [.68, 2.3, .11, C.gold]]) { const g = new THREE.CylinderGeometry(r, r * .7, .05, 22); g.rotateX(Math.PI / 2); place(g, x, y, -6.87); tint(g, c); put(g, solid); }
  function plant(x, z, h = 1.5) { cyl(x, 0, .4, z, .17, .23, '#e9e6e0', { hit: true }); cyl(x, .4, h * .7, z, .02, .015, '#6e5b45'); for (let i = 0; i < 17; i++) { const a = i * 2.4, r = .1 + (i % 5) * .06, g = new THREE.SphereGeometry(.14, 6, 4); g.scale(1, .22, .55); g.rotateZ(.6 - (i % 3) * .35); g.rotateY(a); place(g, x + Math.cos(a) * r, h * (.52 + (i / 17) * .5), z + Math.sin(a) * r); tint(g, i % 3 ? C.green : '#6a9660'); put(g, solid); } }
  plant(-5.2, -3.3, 1.6); plant(2.2, 5.45, 1.5);
  // breakfast room doors (the room itself opens in a later stage)
  box(5.97, 6.03, 0, 2.35, .9, 3.1, 0, { map: B('frost', () => canvas(64, 64, (g, w) => { const s = g.createLinearGradient(0, 0, 0, w); s.addColorStop(0, '#fff6e2'); s.addColorStop(1, '#d9d4c8'); g.fillStyle = s; g.fillRect(0, 0, w, w); })) }); block(5.9, 6.1, .9, 3.1);
  for (const z of [.9, 1.97, 3.04]) box(5.93, 6.07, 0, 2.35, z, z + .06, C.frame); for (const y of [0, 2.29]) box(5.93, 6.07, y, y + .08, .9, 3.1, C.frame);
  for (const z of [1.86, 2.14]) box(5.88, 5.92, .85, 1.35, z - .015, z + .015, C.metal);
  panel(5.925, 2.62, 2, 1.25, .39, 'w', new THREE.MeshBasicMaterial({ map: signTex('Breakfast', '6 AM to 9 AM') }));
  panel(5.925, 2.72, -3.5, .95, .3, 'w', new THREE.MeshBasicMaterial({ map: signTex('Rooms') }));
  // the lobby tree, in December only
  if (new Date().getMonth() === 11) {
    const x = 4.75, z = 4.7; cyl(x, 0, .3, z, .3, .3, '#8a2b2f', { hit: true });
    for (let i = 0; i < 6; i++) { cyl(x, .28 + i * .33, .95 + i * .33, z, .78 - i * .12, .1, i % 2 ? '#7f9585' : '#5f7d69', { seg: 14 }); }
    for (let i = 0; i < 46; i++) { const f = i / 46, r = .74 * (1 - f) + .05, a = i * 2.4; ball(x + Math.cos(a) * r, .42 + f * 2.05, z + Math.sin(a) * r, i % 3 ? .028 : .06, i % 3 ? '#ffdf9a' : ['#b3262c', '#c79a3f', '#2c5a3d'][i % 9 / 3 | 0], { glow: i % 3 > 0 }); }
    ball(x, 2.65, z, .1, '#cfd3d6', { d: 0 });
  }

  // ===== LOUNGE =====
  const LH = 2.9, x0 = -11.6, z0 = -1.3, z1 = 4.5;
  floor(x0, -6, z0, z1, carpetA, 2.1); ceiling(x0, -5.94, z0, z1, LH, [[-7.4, 0], [-7.4, 3.2], [-10.6, 0], [-10.6, 3.2]]);
  wall('z', x0, z0, z1, LH); wall('x', z0, x0, -6, LH); wall('x', z1, x0, -6, LH, [], '#c9c2b4');
  curtains(x0 + .06, 1.6, 1.7, .95, 2.35, 'e', true);
  // sofa
  box(-11.35, -10.45, .24, .46, .55, 2.65, C.sofa, { r: .07, hit: true }); box(-11.4, -11.15, .3, 1.08, .5, 2.7, C.sofa, { r: .06 }); for (const z of [.5, 2.58]) box(-11.35, -10.75, .3, .98, z, z + .12, C.sofa, { r: .05 });
  for (const x of [-11.2, -10.6]) for (const z of [.7, 2.5]) cyl(x, 0, .25, z, .02, .03, C.oak, { seg: 8 });
  for (const z of [1.02, 2.12]) { const g = new RoundedBoxGeometry(.42, .42, .14, 3, .06); g.rotateZ(Math.PI / 4); g.rotateY(Math.PI / 2 - .25); g.rotateZ(.2); place(g, -11, .75, z); tint(g, C.blue); put(g, solid); }
  // round table
  cyl(-9.3, 0, .4, 1.6, .72, .72, C.gold, { seg: 40, hit: true }); for (const y of [.1, .2, .3]) cyl(-9.3, y, y + .012, 1.6, .725, .725, '#7d653b', { seg: 40 }); cyl(-9.3, .4, .45, 1.6, .75, .75, C.white, { seg: 40 });
  for (const [dx, dz, c] of [[-.12, .05, '#e5e0d4'], [.12, -.02, '#c9d2dc'], [.3, .1, '#efece6']]) box(-9.3 + dx - .11, -9.3 + dx + .11, .45, .462, 1.6 + dz - .15, 1.6 + dz + .15, c);
  // armchairs
  const flo = T('floral', floralTex);
  for (const x of [-9.6, -8.3]) { box(x - .42, x + .42, .16, .46, -.95, -.2, 0, { map: flo, r: .07 }); box(x - .42, x + .42, .3, .98, -1.15, -.92, 0, { map: flo, r: .07 }); for (const s of [-.46, .36]) box(x + s, x + s + .12, .16, .66, -1.1, -.22, 0, { map: flo, r: .05 }); block(x - .48, x + .48, -1.2, -.2); for (const s of [-.36, .36]) cyl(x + s, 0, .17, -.3, .02, .03, C.oak, { seg: 8 }); box(x - .2, x + .2, .5, .88, -.93, -.8, C.blue, { r: .06 }); }
  cyl(-10.75, .52, .55, -.65, .3, .3, C.white, { seg: 28, hit: true }); cyl(-10.75, 0, .52, -.65, .02, .02, C.metal, { seg: 8 }); cyl(-10.75, 0, .02, -.65, .2, .2, C.metal); lamp(-10.75, .55, -.65, { ceramic: true }); shade(-10.75, 1.25, z0 + .075, 's', 1.7);
  // fireplace and TV
  box(-9.95, -8.45, 0, .1, 4, 4.44, C.white); box(-9.85, -8.55, .1, 1.12, 4.12, 4.44, C.white); box(-9.98, -8.42, 1.12, 1.2, 3.98, 4.44, C.white, { r: .015 }); for (const x of [-9.85, -8.75]) box(x, x + .2, .1, 1.1, 4.06, 4.14, '#efece5');
  block(-9.98, -8.42, 3.98, 4.44); box(-9.6, -8.8, .16, .92, 4.09, 4.13, C.black);
  const fire = new THREE.MeshBasicMaterial({ map: fireTex() }); mats.fire = fire; panel(-9.2, .5, 4.085, .7, .56, 'n', fire);
  box(-9.95, -8.45, 1.5, 2.36, 4.36, 4.42, C.black);
  const tv = new THREE.MeshBasicMaterial({ color: '#ffffff' });
  tv.map = canvas(512, 288, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.fillStyle = C.navy; g.textAlign = 'center'; g.font = '700 38px Merriweather,Georgia,serif'; g.fillText('Welcome', w / 2, 84); g.font = '400 22px Rubik,system-ui,sans-serif'; g.fillText('Wills Point, Texas', w / 2, 236); });
  panel(-9.2, 1.93, 4.355, 1.44, .8, 'n', tv); if (logo) panel(-9.2, 1.9, 4.35, .92, .22, 'n', mats.logo);
  cyl(-8.7, 1.2, 1.36, 4.22, .09, .12, '#4b4640'); for (let i = 0; i < 12; i++) { const g = new THREE.SphereGeometry(.07, 5, 4); g.scale(1, .3, .7); place(g, -8.7 + (rnd() - .4) * .34, 1.42 - i * .03, 4.14 + (rnd() - .5) * .14); tint(g, i % 2 ? C.green : '#6fa05f'); put(g, solid); }
  // wire pendant
  cyl(-9.3, 2.6, LH, 1.6, .012, .012, C.black, { seg: 6 }); for (let i = 0; i < 26; i++) { const a = i / 26 * Math.PI * 2, g = new THREE.CylinderGeometry(.007, .007, .36, 4); g.rotateZ(.95); g.rotateY(-a); place(g, -9.3 + Math.cos(a) * .27, 2.5, 1.6 + Math.sin(a) * .27); tint(g, C.black); put(g, solid); } ball(-9.3, 2.45, 1.6, .1, '#fff6dd', { glow: true, d: 2 });

  // ===== HALLWAY =====
  const HH = 2.5, hx = 20;
  floor(6, hx, -4.4, -2.6, carpetB, .75); ceiling(6, hx, -4.4, -2.6, HH, [[8, -3.5], [10.6, -3.5], [13.2, -3.5], [15.8, -3.5], [18.4, -3.5]]);
  const hole = (a, w = .92) => ({ a, b: a + w, y0: 0, y1: 2.1 });
  wall('x', -4.4, 6, hx, HH, [{ a: 7.6, b: 8.8, y0: 0, y1: 2.15 }, hole(14.65), hole(18.2)]);
  wall('x', -2.6, 6, hx, HH, [hole(10.55), hole(16.75)]);
  wall('z', hx, -4.4, -2.6, HH);
  box(7.6, 8.8, 0, 2.15, -4.46, -4.42, '#b9bcc0'); block(7.6, 8.8, -4.5, -4.38); box(8.19, 8.21, 0, 2.15, -4.42, -4.41, '#6d7074'); for (const [a, b, c, d] of [[7.5, 7.6, 0, 2.25], [8.8, 8.9, 0, 2.25], [7.5, 8.9, 2.15, 2.25]]) box(a, b, c, d, -4.46, -4.32, '#8f9296');
  box(9.05, 9.15, 1.02, 1.22, -4.34, -4.32, '#c9ccd0'); cyl(9.1, 1.1, 1.13, -4.32, .02, .02, '#fff1c9', { glow: true, seg: 10 });
  const leafC = '#7a5e4a';
  door('king', 14.65, -4.4, .92, leafC, 'Standard King', 1.45);
  door('k2', 18.2, -4.4, .92, leafC); door('suite', 10.55, -2.6, .92, leafC, 'King Suite'); door('queens', 16.75, -2.6, .92, leafC, 'Double Queen', -1.45);
  block(10.55, 11.47, -2.7, -2.5); block(18.2, 19.12, -4.5, -4.3);
  for (const [x, z, f] of [[12.2, -4.33, 's'], [17, -4.33, 's'], [13.7, -2.67, 'n'], [8.8, -2.67, 'n']]) { box(x - .06, x + .06, 1.62, 1.92, z - .05, z + .05, C.shade, { glow: true, r: .02 }); shade(x, 1.8, z + (f === 's' ? .008 : -.008), f, 1.6); }
  const art = T('art', artTex); box(hx - .1, hx - .06, 1.02, 1.98, -3.88, -3.12, C.black); panel(hx - .105, 1.5, -3.5, .68, .88, 'w', art);

  // ===== GUEST ROOMS ===== (local x: 0 = headboard wall, z: 0 = hallway wall, going towards the window)
  // side -1: the room is on the far side of the hallway, 1: on the near side
  function guestRoom({ x: rx, z: rz, side, L, beds, stands, chair: az, desk: dz }) {
  ox = rx; oz = rz; sz = side;
  const W = 3.95, RH = 2.65, back = side < 0 ? 's' : 'n';
  floor(2.25, W, .06, 2.6, carpetB, .75); floor(0, W, 2.6, L, carpetB, .75); ceiling(0, W, 0, L, RH, [[3.15, 1.2], [3.2, 4.4]]);
  wall('z', 0, 0, L, RH, [], C.wallRoom); wall('z', W, 0, L, RH, [], C.wallRoom); wall('x', L, 0, W, RH, [], C.wallRoom);
  box(.03, W - .03, 2.44, RH + .03, -.05, .07, C.wallRoom); // above the hallway wall, which is lower
  // bathroom
  floor(0, 2.2, .06, 2.55, plank, 1.2, .004); wall('z', 2.25, 0, 2.6, RH, [{ a: 1.35, b: 2.25, y0: 0, y1: 2.1 }], C.bath, '#77736e'); wall('x', 2.6, 0, 2.31, RH, [], C.bath, '#77736e');
  for (const [a, b, c] of [[1.28, 1.35, 2.17], [2.25, 2.32, 2.17]]) box(2.17, 2.33, 0, c, a, b, C.frame); box(2.17, 2.33, 2.1, 2.17, 1.28, 2.32, C.frame);
  box(.06, .1, 0, RH, .06, 2.54, C.bath); box(.08, .62, .72, .8, 1.05, 2.5, C.white, { r: .015 }); box(.08, .56, .56, .72, 1.1, 2.45, '#ece9e4'); block(0, .62, 1.05, 2.54); box(.1, .13, .8, .92, 1.05, 2.5, C.white);
  box(.2, .5, .795, .806, 1.55, 2.0, '#dcdad6'); box(.16, .19, .8, 1.02, 1.76, 1.79, '#b9bcc0'); box(.16, .32, 1, 1.02, 1.765, 1.785, '#b9bcc0');
  box(.1, .13, 1.08, 2.08, 1.15, 2.4, '#ffffff', { glow: true }); box(.128, .134, 1.15, 2.01, 1.22, 2.33, '#aebac2');   // lighted mirror
  box(.1, .62, 0, .4, .34, .74, C.white, { r: .09, hit: true }); box(.3, .78, .36, .44, .33, .75, C.white, { r: .04 }); box(.09, .29, .4, .84, .31, .77, C.white, { r: .04 }); // toilet
  for (const z of [.36, .66]) box(.11, .17, 1.42, 1.86, z - .11, z + .11, '#fdfdfc', { r: .02 }); box(.1, .14, 1.86, 1.88, .2, .82, C.metal);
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
  curtains(2.25, L - .06, 1.7, .95, 2.2, back, false); box(1.5, 3, .1, .56, L - .34, L - .07, '#d7d2c6', { r: .02, hit: true }); for (let i = 0; i < 6; i++) box(1.56, 2.94, .2 + i * .04, .215 + i * .04, L - .355, L - .335, '#a9a498');
  // TV wall
  box(W - .13, W - .07, .92, 1.98, 2.95, 4.75, C.frame); panel(W - .135, 1.45, 3.85, 1.7, .96, 'w', wood);
  box(W - .19, W - .14, 1.12, 1.8, 3.25, 4.45, C.black); panel(W - .195, 1.46, 3.85, 1.14, .62, 'w', tv); if (logo) panel(W - .2, 1.45, 3.85, .74, .18, 'w', mats.logo);
  box(W - .58, W - .07, .06, .86, 2.95, 4.75, C.greyWood); box(W - .61, W - .06, .86, .9, 2.92, 4.78, C.oak); block(W - .61, W, 2.92, 4.78);
  box(W - .595, W - .575, .12, .8, 4.24, 4.7, '#7f776d'); for (const y of [.12, .36, .6]) { box(W - .595, W - .575, y, y + .2, 3.62, 4.18, '#7f776d'); box(W - .62, W - .6, y + .09, y + .11, 3.75, 4.05, C.black); } box(W - .62, W - .6, .4, .62, 4.29, 4.31, C.black);
  box(W - .59, W - .57, .1, .82, 3, 3.56, '#24221f'); box(W - .62, W - .3, .5, .76, 3.05, 3.5, C.black, { r: .02 }); box(W - .626, W - .62, .54, .72, 3.18, 3.46, '#34373b'); box(W - .628, W - .62, .66, .69, 3.08, 3.15, '#6fe08a', { glow: true });
  cyl(W - .34, .9, 1.12, 3.14, .08, .08, C.black); for (const z of [2.98, 3.28]) cyl(W - .3, .9, 1.01, z, .03, .037, C.white);
  // desk
  box(W - .66, W - .07, .72, .76, dz - .65, dz + .65, C.oak); for (const x of [W - .63, W - .13]) for (const z of [dz - .62, dz + .57]) box(x, x + .05, 0, .72, z, z + .05, C.frame); block(W - .66, W, dz - .65, dz + .65);
  box(W - .1, W - .065, 1.12, 1.86, dz - .3, dz + .3, C.black); panel(W - .105, 1.49, dz, .52, .66, 'w', art);
  box(W - .3, W - .2, .76, .78, dz + .32, dz + .52, C.metal); box(W - .26, W - .24, .76, 1.2, dz + .41, dz + .43, C.metal); cyl(W - .3, 1.02, 1.2, dz + .3, .1, .09, C.shade, { glow: true }); shade(W - .075, 1.3, dz + .35, 'w', 1.2);
  box(W - .32, W - .14, .76, 1.02, dz - .56, dz - .38, C.black, { r: .02 });
  const cx = W - .92; box(cx - .24, cx + .24, .44, .52, dz - .25, dz + .25, C.blue, { r: .04 }); box(cx - .28, cx - .2, .56, 1.06, dz - .22, dz + .22, C.blue, { r: .04 }); cyl(cx, .1, .44, dz, .025, .025, C.metal, { seg: 8 }); for (let i = 0; i < 5; i++) { const a = i * 1.257, g = new THREE.BoxGeometry(.27, .03, .04); g.translate(.13, 0, 0); g.rotateY(a); place(g, cx, .08, dz); tint(g, C.metal); put(g, solid); } block(cx - .28, cx + .26, dz - .26, dz + .26);
  }
  guestRoom({ x: 12, z: -4.4, side: -1, L: 7.9, beds: [[4.35, 1.02]], stands: [2.97, 5.73], chair: 7.05, desk: 5.95 });
  guestRoom({ x: 14.1, z: -2.6, side: 1, L: 8.6, beds: [[3.62, .8], [5.82, .8]], stands: [4.72], chair: 7.7, desk: 6.4 });
  ox = oz = 0; sz = 1;

  // merge everything that shares a material: about 25 draw calls for the whole scene
  for (const [m, list] of bags) {
    const geo = mergeGeometries(list.map(g => { for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv', ...(m.vertexColors ? ['color'] : [])].includes(k)) g.deleteAttribute(k); if (m.vertexColors) g.deleteAttribute('uv'); return g; }));
    const mesh = new THREE.Mesh(geo, m); mesh.matrixAutoUpdate = false;
    mesh.castShadow = m !== shell && !m.isMeshBasicMaterial && ![tile, carpetA, carpetB, plank, mats.pave].includes(m); mesh.receiveShadow = !m.isMeshBasicMaterial;
    if (m === mats.halo) mesh.renderOrder = 2; scene.add(mesh); list.length = 0;
  }
  // light: soft fill, one overhead light for furniture shadows, warm lamps
  scene.add(new THREE.HemisphereLight('#ffffff', '#d8cdbd', 2.15));
  const sun = new THREE.DirectionalLight('#fff4e4', 1.25); sun.position.set(6, 16, 1); sun.target.position.set(4, 0, -3); scene.add(sun, sun.target);
  if (shadows) { sun.castShadow = true; Object.assign(sun.shadow.camera, { left: -18, right: 18, top: 12, bottom: -12, near: 1, far: 30 }); sun.shadow.mapSize.set(4096, 2048); sun.shadow.radius = 5; sun.shadow.bias = -.0006; sun.shadow.normalBias = .07; }
  const hearth = new THREE.PointLight('#ff9d4d', 5, 4.5, 1.6); hearth.position.set(-9.2, .7, 3.4);
  const lampA = new THREE.PointLight('#ffd9a3', 1.7, 4, 1.7); lampA.position.set(12.9, 1.5, -7.4);
  const lampB = lampA.clone(); lampB.position.set(15, 1.5, 2.1);
  scene.add(hearth, lampA, lampB);
  return { scene, colliders, doors, tick(t) { const f = .84 + .1 * Math.sin(t * 9) + .06 * Math.sin(t * 23); fire.color.setScalar(f); hearth.intensity = 5 * f; } };
}
