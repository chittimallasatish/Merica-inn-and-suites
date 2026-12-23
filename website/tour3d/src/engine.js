// First-person controls, doors, information points and the guided flight. Loaded only when a guest starts the 3D tour.
import * as THREE from 'three';
import { buildWorld } from './world.js';
import { PLACES, SPOTS, STOPS } from './data.js';

const EYE = 1.58, R = .24, WALK = 2.3, TURN = 1.7, rad = d => d * Math.PI / 180;
const place = id => PLACES.find(p => p.id === id);
const HALL_Z = -.98;
export const zoneAt = (x, z) => z > 0 ? (x < 7.72 ? 'lobby' : x < 11.6 ? 'queens' : 'king') : z < -1.95 && x > -7 ? 'breakfast' : x > -3.86 && x < 3.86 ? 'lobby' : 'hall';
const turnTo = (a, b) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a));

export async function createTour({ canvas, labels, logoUrl, phone, reduced, on }) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
  renderer.shadowMap.enabled = !phone; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.shadowMap.autoUpdate = false; renderer.shadowMap.needsUpdate = true;
  const logo = await new THREE.TextureLoader().loadAsync(logoUrl).catch(() => null);
  if (logo) { logo.colorSpace = THREE.SRGBColorSpace; logo.anisotropy = 4; }
  if (document.fonts) await Promise.race([Promise.all([document.fonts.load('700 40px Merriweather'), document.fonts.load('400 30px Rubik')]).catch(() => {}), new Promise(r => setTimeout(r, 1500))]);
  const world = buildWorld({ shadows: !phone, logo });
  const camera = new THREE.PerspectiveCamera(68, 1, .05, 40); camera.rotation.order = 'YXZ';
  const me = { x: place('lobby').pos[0], z: place('lobby').pos[1], yaw: rad(place('lobby').look), pitch: 0 };
  const keys = new Set(), stick = { x: 0, y: 0 };
  let zone = '', dirty = true, running = false, raf = 0, last = 0, flight = null, guided = null, frames = 0, slow = 0, ratio = Math.min(devicePixelRatio || 1, phone ? 1.6 : 2);

  // ---- information points: real buttons, placed over the scene ----
  const spots = SPOTS.map(s => {
    const b = document.createElement('button'); b.type = 'button'; b.className = 't3-spot' + (s.go ? ' go' : ''); b.dataset.spot = s.id;
    b.innerHTML = '<i aria-hidden="true"></i><span></span>'; b.lastChild.textContent = s.label; b.hidden = true;
    b.addEventListener('click', () => on.spot(s)); labels.append(b);
    return { s, b, v: new THREE.Vector3(...s.at) };
  });
  const v = new THREE.Vector3();
  function layoutSpots(w, h) {
    const taken = [], near = [...spots].sort((a, b) => a.v.distanceToSquared(camera.position) - b.v.distanceToSquared(camera.position));
    for (const p of near) {
      let show = p.s.zone === zone && !guided;
      if (show) { v.copy(p.v).project(camera); show = v.z < 1 && Math.abs(v.x) < .97 && Math.abs(v.y) < .9; }
      if (p.b.hidden === show) p.b.hidden = !show;
      if (!show) continue;
      const x = (v.x + 1) / 2 * w, y = (1 - v.y) / 2 * h, half = p.s.label.length * 4 + 26;
      p.b.style.transform = `translate(-50%,-50%) translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`;
      // when two labels would overlap, the farther one shrinks to a dot (screen readers still hear its name)
      const dot = taken.some(t => Math.abs(t.x - x) < t.half + half && Math.abs(t.y - y) < 42) || x < half * .6 || x > w - half * .6;
      p.b.classList.toggle('dot', dot); if (!dot) taken.push({ x, y, half });
    }
  }

  // ---- walking ----
  const boxes = world.colliders;
  function free(x, z) {
    for (const c of boxes) { if (c.off) continue; const dx = x - Math.max(c.x0, Math.min(x, c.x1)), dz = z - Math.max(c.z0, Math.min(z, c.z1)); if (dx * dx + dz * dz < R * R) return false; }
    return true;
  }
  function step(dx, dz) {
    const n = Math.max(1, Math.ceil(Math.hypot(dx, dz) / .1)); let moved = false;
    for (let i = 0; i < n; i++) { if (free(me.x + dx / n, me.z)) { me.x += dx / n; moved = true; } if (free(me.x, me.z + dz / n)) { me.z += dz / n; moved = true; } }
    return moved;
  }
  function doors(dt) {
    for (const d of Object.values(world.doors)) {
      if (!d.max) continue;
      const near = Math.hypot(d.group.position.x + .46 - me.x, d.group.position.z - me.z);
      d.target = near < 1.7 ? 1 : near > 2.6 ? 0 : d.target; d.hit.off = d.target === 1;
      if (d.open !== d.target) { d.open = Math.max(0, Math.min(1, d.open + Math.sign(d.target - d.open) * dt * 2.2)); d.group.rotation.y = d.max * (d.open * d.open * (3 - 2 * d.open)); dirty = true; }
    }
  }

  // ---- flights: used by the guided tour, "go there" points and taps on the floor ----
  function fly(points, yaw, pitch, done, speed = 1.7) {
    const pts = [[me.x, me.z], ...points].filter((p, i, a) => !i || Math.hypot(p[0] - a[i - 1][0], p[1] - a[i - 1][1]) > .05);
    if (reduced || pts.length < 2) { const e = pts[pts.length - 1]; me.x = e[0]; me.z = e[1]; if (yaw != null) me.yaw = yaw; if (pitch != null) me.pitch = pitch; flight = null; dirty = true; settle(); done?.(); return; }
    const curve = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(p[0], 0, p[1])), false, 'centripetal', .5), len = curve.getLength();
    flight = { curve, len, t: 0, time: Math.max(.8, len / speed), yaw, pitch, y0: me.yaw, p0: me.pitch, done };
  }
  function flyStep(dt) {
    const f = flight; f.t = Math.min(1, f.t + dt / f.time);
    const e = f.t * f.t * (3 - 2 * f.t), p = f.curve.getPointAt(e); me.x = p.x; me.z = p.z;
    if (f.yaw != null) {                                   // look along the path on long moves, then turn to the view
      const left = (1 - e) * f.len, tan = f.curve.getTangentAt(Math.min(.999, e + .02)), along = Math.atan2(-tan.x, -tan.z);
      const want = f.len > 3 && left > 1.6 ? along : f.yaw, k = 1 - Math.exp(-dt * (want === f.yaw ? 3.2 : 2.4));
      me.yaw += (turnTo(me.yaw, want) - me.yaw) * k; me.pitch += ((f.pitch ?? 0) - me.pitch) * k;
      if (f.t === 1 && Math.abs(turnTo(me.yaw, f.yaw) - me.yaw) > .01) { me.yaw += (turnTo(me.yaw, f.yaw) - me.yaw) * .06; dirty = true; return; }
    }
    dirty = true;
    if (f.t === 1) { flight = null; f.done?.(); }
  }
  const settle = () => { for (const d of Object.values(world.doors)) if (d.max) { const near = Math.hypot(d.group.position.x + .46 - me.x, d.group.position.z - me.z) < 1.7; d.open = d.target = near ? 1 : 0; d.hit.off = near; d.group.rotation.y = near ? d.max : 0; } };
  // walk through the door when it is next to us, otherwise jump there
  function go(id) {
    stopGuided(); const p = place(id), yaw = rad(p.look); keys.clear();
    const from = place(zone), out = from.room ? [[from.pos[0], Math.min(me.z, from.pos[1])], ...from.gate] : from.gate, exit = out.at(-1) || [me.x, me.z], enter = p.gate.at(-1) || p.pos;
    // out to the hallway, along it, and in at the other side; far places and the elevator corner are a jump instead
    const path = from === p ? [p.pos] : [...out, [exit[0], HALL_Z], [enter[0], HALL_Z], ...[...p.gate].reverse(), p.pos];
    const far = path.reduce((n, q, i) => n + (i ? Math.hypot(q[0] - path[i - 1][0], q[1] - path[i - 1][1]) : Math.hypot(q[0] - me.x, q[1] - me.z)), 0);
    if (far < 17 && !(zone === 'hall' && me.x < -3.8)) fly(path, yaw, rad(p.room ? -8 : 0), null, 2.4);
    else on.fade(() => { me.x = p.pos[0]; me.z = p.pos[1]; me.yaw = yaw; me.pitch = rad(p.room ? -8 : 0); flight = null; settle(); dirty = true; draw(0); });
  }

  // ---- guided tour ----
  function stop(i) {
    if (!guided) return; const s = STOPS[i]; guided.i = i; guided.wait = Infinity; on.stop(i, guided.paused);
    const jump = Math.abs(me.x - s.path[0][0]) + Math.abs(me.z - s.path[0][1]) > 4 || zone !== zoneAt(...s.path[0]);
    const arrive = () => { if (guided) guided.wait = 1.6 + s.text.length * .05; };
    if (jump && !reduced) on.fade(() => { [me.x, me.z] = s.path[0]; me.yaw = rad(s.look); settle(); fly(s.path.slice(1), rad(s.look), rad(s.tilt), arrive, 1.35); });
    else fly(s.path, rad(s.look), rad(s.tilt), arrive, 1.35);
  }
  function startGuided() { keys.clear(); guided = { i: 0, wait: Infinity, paused: false }; dirty = true; stop(0); }
  function stopGuided() { if (guided) { guided = null; flight = null; dirty = true; on.guidedEnd(false); } }
  const guide = {
    start: startGuided, stop: stopGuided, get active() { return !!guided; },
    pause(p) { if (guided) { guided.paused = p ?? !guided.paused; on.stop(guided.i, guided.paused); } },
    move(d) { if (guided) { const n = guided.i + d; if (n >= 0 && n < STOPS.length) stop(n); } }
  };

  // ---- the loop: only draws when something changed ----
  function draw(t) {
    const w = canvas.clientWidth, h = canvas.clientHeight; if (!w || !h) return;
    if (canvas.width !== Math.floor(w * ratio) || canvas.height !== Math.floor(h * ratio)) { renderer.setPixelRatio(ratio); renderer.setSize(w, h, false); camera.aspect = w / h; camera.fov = w < h ? 78 : 66; camera.updateProjectionMatrix(); }
    camera.position.set(me.x, EYE, me.z); camera.rotation.set(me.pitch, me.yaw, 0); camera.updateMatrixWorld();
    const z = zoneAt(me.x, me.z); if (z !== zone) { zone = z; on.zone(z); }
    renderer.render(world.scene, camera); layoutSpots(w, h); on.move(me); dirty = false;
  }
  function frame(now) {
    if (!running) return; raf = requestAnimationFrame(frame);
    const ms = now - last, dt = Math.min(.05, ms / 1000); last = now; frames++;
    const held = k => keys.has(k) ? 1 : 0;
    const f = held('KeyW') + held('ArrowUp') - held('KeyS') - held('ArrowDown') - stick.y, s = held('KeyD') - held('KeyA') + stick.x, r = held('ArrowLeft') + held('KeyQ') - held('ArrowRight') - held('KeyE');
    if (f || s || r) {
      stopGuided(); flight = null; me.yaw += r * TURN * dt;
      const l = Math.max(1, Math.hypot(f, s)), sp = WALK * dt / l, c = Math.cos(me.yaw), n = Math.sin(me.yaw);
      step((s * c - f * n) * sp, (-s * n - f * c) * sp); dirty = true;
    }
    if (flight && !guided?.paused) flyStep(dt);
    if (guided && !guided.paused && !flight && (guided.wait -= dt) < 0) { if (guided.i + 1 < STOPS.length) stop(guided.i + 1); else { guided = null; dirty = true; on.guidedEnd(true); } }
    doors(dt);
    if (zone === 'lobby' && me.x > 0 && me.z > 0 && !reduced && frames % 6 === 0) { world.tick(now / 1000); dirty = true; }
    if (dirty) {
      draw(now);
      // too slow for this device: lower the resolution first, then offer the picture version
      if (f || s || r || flight) { slow = slow * .95 + ms * .05; if (frames > 40 && slow > 36) { if (ratio > .8) { ratio = Math.max(.75, ratio * .75); slow = 20; frames = 0; dirty = true; } else if (slow > 75) { slow = 0; frames = -1e9; on.tooSlow(); } } }
    }
  }

  // ---- mouse, touch and keyboard ----
  let drag = null; const floorPlane = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0), ray = new THREE.Raycaster();
  let swiped = false;
  const down = e => { if (drag) return; const onLabel = e.currentTarget === labels; if (!onLabel) canvas.focus({ preventScroll: true }); try { e.target.setPointerCapture(e.pointerId); } catch (x) {} swiped = false; drag = { onLabel, id: e.pointerId, x: e.clientX, y: e.clientY, far: 0, at: performance.now() }; };
  const moved = e => {
    if (!drag || e.pointerId !== drag.id) return;
    const dx = e.clientX - drag.x, dy = e.clientY - drag.y, k = (e.pointerType === 'touch' ? 2.6 : 2.1) / Math.max(500, canvas.clientHeight); drag.x = e.clientX; drag.y = e.clientY; drag.far += Math.abs(dx) + Math.abs(dy);
    if (drag.far < 6) return; swiped = true; if (guided) stopGuided(); if (flight) flight.yaw = null;
    me.yaw += dx * k; me.pitch = Math.max(-1.1, Math.min(.9, me.pitch + dy * k)); dirty = true;
  };
  const up = e => {
    if (!drag || e.pointerId !== drag.id) return; const tap = !drag.onLabel && drag.far < 6 && performance.now() - drag.at < 400; drag = null;
    if (!tap || e.type !== 'pointerup' || guided) return;
    const b = canvas.getBoundingClientRect(); ray.setFromCamera(new THREE.Vector2((e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2), camera);
    const hit = ray.ray.intersectPlane(floorPlane, v); if (!hit) return;
    // walk in a straight line towards the tapped spot, as far as nothing is in the way
    let dx = hit.x - me.x, dz = hit.z - me.z; const d = Math.hypot(dx, dz), max = Math.min(d, 6); dx /= d; dz /= d; let ok = 0;
    for (let q = .1; q <= max; q += .1) { if (!free(me.x + dx * q, me.z + dz * q)) break; ok = q; }
    if (ok > .25) fly([[me.x + dx * ok, me.z + dz * ok]], null, null, null, 2.4);
  };
  // a swipe may start on a label: it looks around, and only a clean tap opens the label
  for (const n of [canvas, labels]) { n.addEventListener('pointerdown', down); n.addEventListener('pointermove', moved); n.addEventListener('pointerup', up); n.addEventListener('pointercancel', up); }
  labels.addEventListener('click', e => { if (swiped && e.detail) { e.stopPropagation(); e.preventDefault(); } swiped = false; }, true);
  const CODES = ['KeyW', 'KeyA', 'KeyS', 'KeyD', 'KeyQ', 'KeyE', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'];
  const key = {
    down(e) { if (e.ctrlKey || e.metaKey || e.altKey || !CODES.includes(e.code)) return false; keys.add(e.code); return true; },
    up(e) { keys.delete(e.code); }, clear() { keys.clear(); stick.x = stick.y = 0; }
  };
  addEventListener('blur', key.clear);
  new ResizeObserver(() => { dirty = true; }).observe(canvas);
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); on.tooSlow(); });

  return {
    key, stick, go, guide, me,
    start() { if (!running) { running = true; dirty = true; frames = 0; last = performance.now(); raf = requestAnimationFrame(frame); } },
    pause() { running = false; cancelAnimationFrame(raf); key.clear(); },
    // used by the tests and to make the still pictures
    look(x, z, yaw, pitch) { flight = null; me.x = x; me.z = z; me.yaw = rad(yaw); me.pitch = rad(pitch); settle(); draw(0); },
    draw, free, info: renderer.info, setRatio(r) { ratio = r; }, get zone() { return zone; }, get flying() { return !!flight; }
  };
}
