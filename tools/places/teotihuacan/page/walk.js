// Test walk of the painted house of Tepantitla in stored light. Plan metres: x east, y north, z up; three.js: x, z, -y.
import * as THREE from 'three';
import { GLTFLoader } from './three/loaders/GLTFLoader.js';
import { MeshoptDecoder } from './three/libs/meshopt_decoder.mjs';
import { applyLight } from './viewer-light.js';
import { Walk } from './walk.mjs';
import { Sound } from './sound.mjs';

const $ = id => document.getElementById(id), Q = new URLSearchParams(location.search);
const phone = Q.has('phone') || matchMedia('(pointer: coarse)').matches || innerWidth < 800, size = phone ? 'phone' : 'full', LIGHT = 'afternoon';
const EYE = 1.55, OUT = -.55, IN = 3.5, PAINT = 1.7;   // eye height; exposure in the open and in the painted rooms, as in film_house.py, and so is the lighter paint
const json = async u => { const r = await fetch(u); if (!r.ok) throw new Error(u + ' ' + r.status); return r.json(); };
const pictures = new THREE.TextureLoader(), at3 = (x, y, z) => new THREE.Vector3(x, z, -y);
const KEEP = /^(neighbours|sun-pyramid|ground)\||\|(maizeleaf|agaveleaf|nopalpad|flame)\|/;
const LAYER = { plaster: 'plaster', redplaster: 'plaster', plainred: 'plaster', courtfloor: 'plaster', curb: 'limestone', timber: 'cedar', roof: 'earth', ground: 'earth', clay: 'earth', basalt: 'rock', reed: 'cloth' };
const NAMES = { confirmed: 'Confirmed', debated: 'Debated', unchecked: 'Not checked', 'unconfirmed-lead': 'Unconfirmed lead' };

const say = t => { $('load').textContent = t; $('load').hidden = !t; };
const el = (tag, text, cls) => { const e = document.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; return e; };

function clearSky(im) { // the photographed sky has fields of its own along the horizon: haze goes over them, and the land of the model stands in front
  const c = new OffscreenCanvas(im.width, im.height), g = c.getContext('2d'), y = Math.round(im.height * .474); g.drawImage(im, 0, 0);
  g.drawImage(im, 0, y, im.width, 1, 0, y, im.width, im.height - y); const t = new THREE.CanvasTexture(c); t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; return t;
}

async function layers() { // the project's own surface sheet, cut into repeating squares and evened to a mean of one
  const [info, im] = await Promise.all([json('data/surfaces.json'), new THREE.ImageLoader().loadAsync('data/surfaces.webp')]), n = info.layers.length, s = im.width, out = {};
  const c = new OffscreenCanvas(s, s), g = c.getContext('2d', { willReadFrequently: true });
  info.layers.forEach((l, i) => {
    if (!Object.values(LAYER).includes(l.name)) return;
    g.drawImage(im, 0, i * im.height / n, s, s, 0, 0, s, s); const d = g.getImageData(0, 0, s, s), m = [0, 0, 0];
    for (let k = 0; k < d.data.length; k += 4) for (let q = 0; q < 3; q++) m[q] += d.data[k + q];
    for (let q = 0; q < 3; q++) m[q] /= d.data.length / 4;
    for (let k = 0; k < d.data.length; k += 4) for (let q = 0; q < 3; q++) d.data[k + q] = Math.min(255, 128 * d.data[k + q] / m[q]);
    const t = new THREE.DataTexture(d.data, s, s); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 4; t.needsUpdate = true;
    out[l.name] = { t, size: l.size };
  });
  return out;
}

function grain(m, layer, strength = .9, poles = false) { // lay a repeating surface on from three sides; poles: thin round poles on the underside of a roof
  if (!layer) return m;
  m.onBeforeCompile = s => {
    s.uniforms.grain = { value: layer.t };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP; varying vec3 vN;').replace('#include <begin_vertex>', `#include <begin_vertex>
      vec4 gp = vec4(position, 1.); vec3 gn = normal;
      #ifdef USE_INSTANCING
        gp = instanceMatrix * gp; gn = mat3(instanceMatrix) * gn;
      #endif
      vP = (modelMatrix * gp).xyz; vN = mat3(modelMatrix) * gn;`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D grain; varying vec3 vP; varying vec3 vN;').replace('#include <map_fragment>', `#include <map_fragment>
      vec3 w = pow(abs(normalize(vN)), vec3(6.)); w /= w.x + w.y + w.z;
      vec3 q = vP / ${layer.size.toFixed(2)};
      vec3 g = texture2D(grain, q.zy).rgb * w.x + texture2D(grain, q.xz).rgb * w.y + texture2D(grain, q.xy).rgb * w.z;
      g *= mix(vec3(1.), 2. * texture2D(grain, q.xy * .23 + q.z * .31).rgb, .5);
      diffuseColor.rgb *= mix(vec3(1.), 2. * g, ${strength.toFixed(2)});${poles ? `
      if (vN.y < -.5) { float n = vP.x / .115, e = fract(n) * 2. - 1., one = fract(sin(floor(n) * 41.3) * 917.); diffuseColor.rgb = vec3(.30, .20, .12) * (.75 + .5 * one) * mix(.12, 1., sqrt(max(0., 1. - e * e))) * (.8 + .4 * texture2D(grain, vec2(vP.z * .4, n * .11)).r * 2.); }` : ''}`);
  };
  m.customProgramCacheKey = () => 'grain' + layer.size + strength + poles;
  return m;
}

async function start() {
  say('Loading the house');
  const L = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), base = 'light/', wall = 'mountain/';
  const [place, nav, guide, film, filmWall, house, painted, far, relief, skin, sky, folk] = await Promise.all([
    json('data/place.json'), json('data/walk.json'), json('data/guide/guide.json'), json(base + 'film.json'), json(wall + 'film.json'),
    L.loadAsync(base + 'model.glb'), L.loadAsync(wall + 'model.glb'), L.loadAsync('data/model.glb'), pictures.loadAsync('data/relief-colour.webp'), layers(), new THREE.ImageLoader().loadAsync(base + LIGHT + '-sky.webp').then(clearSky), pictures.loadAsync(`data/people-${size}.webp`).catch(() => new THREE.Texture())]);
  folk.flipY = false; folk.colorSpace = THREE.SRGBColorSpace; folk.anisotropy = 4;
  relief.flipY = false; relief.colorSpace = THREE.SRGBColorSpace; relief.anisotropy = 8;
  sky.mapping = THREE.EquirectangularReflectionMapping; sky.colorSpace = THREE.SRGBColorSpace;

  const R = new THREE.WebGLRenderer({ canvas: $('view'), antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: Q.has('shot') });
  R.toneMapping = THREE.AgXToneMapping; R.toneMappingExposure = 2 ** OUT;
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(58, 1, .08, 24000); scene.background = sky; scene.fog = new THREE.FogExp2(0xb9c3cc, .00011);
  const load = dir => u => pictures.loadAsync(dir + u);
  const surface = (name, old) => name === 'person' ? new THREE.MeshBasicMaterial({ map: folk, side: THREE.DoubleSide }) : name === 'painted' ? new THREE.MeshBasicMaterial({ map: relief, color: new THREE.Color(PAINT, PAINT, PAINT) }) : grain(new THREE.MeshBasicMaterial({ color: old.color }), skin[LAYER[name]], name === 'courtfloor' ? .6 : .9, name === 'roof');
  say('Loading the light');
  await Promise.all([applyLight(THREE, house.scene, film, LIGHT, load(base), { size, surface }), applyLight(THREE, painted.scene, filmWall, LIGHT, load(wall), { size })]);
  scene.add(house.scene, painted.scene);

  // the city, the land and the plants have no stored light: lamps from the same job
  const q = film.lights[LIGHT], sun = new THREE.DirectionalLight(new THREE.Color(...q.colour), q.sun); sun.position.set(...q.toSun).multiplyScalar(100);
  const drop = []; far.scene.traverse(o => { if (!o.isMesh) return; let n = o; while (n && !n.name.includes('|')) n = n.parent; const name = n?.name || ''; if (!KEEP.test(name + '|')) return drop.push(o); const m = name.split('|')[1]; o.material = m === 'flame' ? new THREE.MeshBasicMaterial({ color: new THREE.Color(9, 4.2, 1.3) }) : grain(new THREE.MeshLambertMaterial({ color: o.material.color, side: /leaf|pad/.test(m) ? THREE.DoubleSide : THREE.FrontSide }), skin[LAYER[m]], .7); if (name.startsWith('ground|')) { // scrub and trees on the hills, by height: a guess
    o.position.y -= .06; const P = o.geometry.attributes.position, c = new Float32Array(P.count * 3), v = new THREE.Vector3(); o.updateWorldMatrix(true, false);
    for (let i = 0; i < P.count; i++) { const k = Math.min(1, Math.max(0, (v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld).y - 6) / 120)); c.set([.74 - .34 * k, .84 - .28 * k, 1.02 - .52 * k], i * 3); }
    o.geometry.setAttribute('color', new THREE.BufferAttribute(c, 3)); o.material.vertexColors = true;
  } });
  for (const o of drop) o.removeFromParent();
  scene.add(far.scene, sun, new THREE.HemisphereLight(0xa9bcd8, 0xa59680, q.sky * 2));

  const walk = new Walk(nav), stops = place.path.complete, first = place.phases[0].start, byId = Object.fromEntries(place.elements.map(e => [e.id, e])), src = Object.fromEntries(place.sources.map(s => [s.id, s]));
  let p = walk.start(...first.at), eye = p.z + EYE, yaw = 0, pitch = 0, expo = OUT, run = null, near = null;
  const aim = (x, y, z, from = p) => { const dx = x - from.x, dy = y - from.y; return [Math.atan2(-dx, dy), Math.atan2(z - from.z - EYE, Math.hypot(dx, dy))]; };
  [yaw, pitch] = aim(...first.look);

  // a line on the ground along what stands in its real place
  const lines = new THREE.Group(); for (const m of place.marks) { const v = [...m.outline, m.outline[0]].map(([x, y]) => at3(x, y, -.26)); lines.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(v), new THREE.LineBasicMaterial({ color: 0xf3c14b, toneMapped: false }))); } scene.add(lines);

  // cards
  const card = (id, open = true) => {
    const e = byId[id], c = $('card'); c.replaceChildren(); const x = el('button', '×', 'shut'); x.setAttribute('aria-label', 'Close'); x.onclick = () => { c.hidden = true; }; c.append(x, el('h2', e.name));
    const l = el('p'); l.append(el('span', NAMES[e.label], 'chip k-' + e.label), place.evidence_kinds[e.evidence]); c.append(l, el('p', e.what));
    for (const r of e.readings || []) c.append(el('h3', r.name), el('p', r.text));
    if (e.assumed?.length) { c.append(el('h3', 'What we assumed')); const u = el('ul'); for (const a of e.assumed) u.append(el('li', a)); c.append(u); }
    c.append(el('h3', 'Sources')); const u = el('ul'); for (const s of e.sources) { const li = el('li'), a = el('a', src[s.id].cite); a.href = src[s.id].url; a.target = '_blank'; a.rel = 'noopener'; li.append(a, ' ' + s.says); u.append(li); } c.append(u); c.hidden = !open;
  };

  // real objects: marks in the scene, seen from near and from their open side, open the museum's picture (kept beside this page)
  const showFind = f => {
    const m = f.museum, c = $('card'); c.replaceChildren(); const x = el('button', '×', 'shut'); x.setAttribute('aria-label', 'Close'); x.onclick = () => { c.hidden = true; }; c.append(x, el('h2', f.name));
    const im = el('img'); im.src = `data/finds/${f.id}.webp`; im.alt = m.alt; im.style.cssText = 'width:100%;border-radius:4px'; c.append(im, el('p', `${m.what}, ${m.date}`)); for (const t of f.text) c.append(el('p', t));
    const a = el('a', 'See it at the museum'), q = el('p'); a.href = m.url; a.target = '_blank'; a.rel = 'noopener'; q.append(a); c.append(el('p', `${m.holder}, ${m.number}. ${m.credit}. ${m.rights}`, 'soft'), q); c.hidden = false; c.scrollTop = 0;
  };
  const spots = (place.finds || []).map(f => { const b = el('button', '', 'find'); b.hidden = true; b.append(el('i'), el('span', f.name)); b.setAttribute('aria-label', f.name); b.onclick = () => showFind(f); $('finds').append(b); const l = el('button', f.name); l.onclick = () => { $('menu').hidden = true; showFind(f); }; $('objects').append(l); return { f, b, at: at3(...f.at) }; }), seen = new THREE.Vector3();
  const mark = () => { for (const { f, b, at } of spots) { const dx = p.x - f.at[0], dy = p.y - f.at[1]; seen.copy(at).project(cam); b.hidden = Math.hypot(dx, dy) > f.reach || dx * f.face[0] + dy * f.face[1] <= 0 || Math.abs(p.z + EYE - f.at[2]) > 1.6 || seen.z > 1 || Math.abs(seen.x) > .92 || Math.abs(seen.y) > .92; if (!b.hidden) { b.style.left = (seen.x + 1) * 50 + '%'; b.style.top = (1 - seen.y) * 50 + '%'; } } };

  // the guide: walks the path, speaks, shows the words
  const voice = new Audio(); let loud = true;
  const show = i => {
    const s = stops[i], g = guide['complete-' + i]; $('stop').hidden = false; $('where').textContent = `${i + 1} of ${stops.length}: ${s.title}`; $('line').textContent = s.text; $('know').textContent = s.know;
    const b = $('links'); b.replaceChildren(); for (const id of s.elements) { const a = el('button', byId[id].name, 'plain'); a.onclick = () => card(id); b.append(a); }
    for (const id of s.finds || []) { const f = place.finds.find(f => f.id === id), a = el('button', 'Museum: ' + f.name, 'plain'); a.onclick = () => showFind(f); b.append(a); }
    $('back').disabled = i === 0; $('next').textContent = i === stops.length - 1 ? 'Finish' : 'Next';
    voice.pause(); if (loud) { voice.src = `data/guide/complete-${i}.mp3`; voice.ontimeupdate = () => { const said = g.at.filter(a => a[0] <= voice.currentTime + .1).pop(); if (said) $('line').textContent = said[1]; }; voice.onended = () => { $('line').textContent = s.text; }; voice.play().catch(() => {}); }
  };
  const go = (i, jump = false) => {
    if (i < 0 || i >= stops.length) return stop(); const s = stops[i], back = near !== null && i !== near + 1; near = i; voice.pause(); $('card').hidden = true;
    if (jump || back) { p = walk.start(...s.at); eye = p.z + EYE;[yaw, pitch] = aim(...s.look); run = null; return show(i); }
    run = { i, way: [...s.via, s.at], look: s.look }; $('stop').hidden = false; $('where').textContent = 'Walking to: ' + s.title; $('line').textContent = $('know').textContent = ''; $('links').replaceChildren();
  };
  const stop = () => { run = null; near = null; voice.pause(); $('stop').hidden = true; };
  $('next').onclick = () => go((near ?? -1) + 1); $('back').onclick = () => go(near - 1, true); $('end').onclick = stop;
  $('voice').onclick = e => { loud = !loud; e.target.setAttribute('aria-pressed', loud); if (!loud) voice.pause(); };
  $('guided').onclick = () => { $('intro').hidden = true; go(0, true); }; $('free').onclick = () => { $('intro').hidden = true; };
  $('more').onclick = () => { $('menu').hidden = !$('menu').hidden; $('more').setAttribute('aria-expanded', !$('menu').hidden); };
  $('path').onclick = () => { $('menu').hidden = true; go(0, true); }; $('marks').onclick = e => { lines.visible = !lines.visible; e.target.setAttribute('aria-pressed', lines.visible); };
  stops.forEach((s, i) => { const b = el('button', s.title); b.onclick = () => { $('menu').hidden = true; go(i, true); }; $('goto').append(b); });
  place.elements.forEach(e => { const b = el('button', e.name); b.append(el('small', NAMES[e.label])); b.onclick = () => { $('menu').hidden = true; card(e.id); }; $('parts').append(b); });
  for (const n of place.not_shown) $('missing').append(el('p', n.name + '. ' + n.why));

  // background sound, made in the page: wind, birds, fire, a grinding stone and steps. No speech: the language is debated
  let ear = null, clock = 0, since = 0, was = p; const FIRES = [[22.6, 11.4], [21.2, .65]], STONE = [-10.2, 2.4], TREES = [42, 0];
  const to = ([x, y]) => [Math.hypot(x - p.x, y - p.y), Math.atan2(x - p.x, y - p.y)];
  $('sound').onclick = e => { try { ear ||= new Sound(); } catch { e.target.textContent = 'No sound here'; e.target.disabled = true; return; } ear.set(!ear.on); e.target.setAttribute('aria-pressed', ear.on); };
  addEventListener('pointerdown', () => ear?.wake());
  const hear = dt => {
    clock += dt; since += dt; if (since < .1) return; const walked = Math.hypot(p.x - was.x, p.y - was.y); was = p; dt = since; since = 0; if (!ear?.on) return;
    ear.guide = voice.paused || voice.ended ? null : { ended: false };     // everything else is softer while the guide speaks
    const inside = p.x > 16 && p.y < 13 && p.y > 6.7 || p.x > 10.4 && Math.abs(p.y) < 5, [d, bearing] = to(STONE), fire = FIRES.map(to).sort((a, b) => a[0] - b[0])[0], far = [999, 0];
    ear.update({ dt, time: clock, open: inside ? .25 : p.z > .2 ? .8 : 1, yaw: -yaw, x: p.x, y: p.y, walked: walked < 1 ? walked : 0, stone: true, ash: 0, water: far, trees: to(TREES), flame: fire, beasts: [], walkers: [{ id: 'grinder', d, bearing, beat: clock * 1.1, work: true }], voices: [], music: [] });
  };

  // hands
  const keys = new Set(), stick = { x: 0, y: 0 }, cv = $('view'); let drag = null, hold = null;
  addEventListener('keydown', e => { if (e.key === 'Escape') { $('card').hidden = $('menu').hidden = true; return; } if (e.target.closest?.('button,a') && /Enter|Space/.test(e.code)) return; keys.add(e.code); if (/^(Arrow|Key[WASD])/.test(e.code)) { run = null; e.preventDefault(); } });
  addEventListener('keyup', e => keys.delete(e.code)); addEventListener('blur', () => keys.clear());
  cv.addEventListener('pointerdown', e => { drag = { id: e.pointerId, x: e.clientX, y: e.clientY }; cv.setPointerCapture(e.pointerId); });
  cv.addEventListener('pointermove', e => { if (drag?.id !== e.pointerId) return; yaw += (e.clientX - drag.x) * .004; pitch = Math.max(-1.3, Math.min(1.3, pitch + (e.clientY - drag.y) * .004)); drag.x = e.clientX; drag.y = e.clientY; });
  for (const t of ['pointerup', 'pointercancel']) cv.addEventListener(t, () => { drag = null; });
  const pad = $('pad'), nub = $('nub'), put = e => { const r = pad.getBoundingClientRect(), k = r.width / 2; let x = (e.clientX - r.left - k) / k, y = (e.clientY - r.top - k) / k; const l = Math.max(1, Math.hypot(x, y)); stick.x = x / l; stick.y = y / l; nub.style.transform = `translate(${stick.x * 30}px,${stick.y * 30}px)`; run = null; };
  pad.addEventListener('pointerdown', e => { hold = e.pointerId; pad.setPointerCapture(hold); put(e); }); pad.addEventListener('pointermove', e => { if (hold === e.pointerId) put(e); });
  for (const t of ['pointerup', 'pointercancel']) pad.addEventListener(t, () => { hold = null; stick.x = stick.y = 0; nub.style.transform = ''; });

  let lift = 0, ratio = Math.min(devicePixelRatio, 2), last = 0, slow = 0, fps = 0;
  const fit = () => { const w = cv.clientWidth, h = cv.clientHeight; R.setPixelRatio(ratio); R.setSize(w, h, false); cam.aspect = w / h; cam.fov = w < h ? 68 : 58; cam.updateProjectionMatrix(); }; new ResizeObserver(fit).observe(cv); fit();
  const turn = (a, b, k) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) * k;
  const dark = () => p.x > 9.3 && p.y > 6.7 ? (p.x > 16 && p.y < 13 ? 2 : IN) : p.x > 10.4 && Math.abs(p.y) < 5 ? 1 : p.z > .3 && p.z < 1 ? .3 : OUT;   // how far the eye opens; by place, not measured
  const draw = () => { const w = cv.clientWidth, h = cv.clientHeight, up = w < h && !$('stop').hidden ? $('stop').offsetHeight * .42 : 0; lift += (up - lift) * .08; if (lift > .5) cam.setViewOffset(w, h, 0, lift, w, h); else if (cam.view) cam.clearViewOffset(); cam.position.copy(at3(p.x, p.y, eye)); cam.rotation.set(pitch, yaw, 0, 'YXZ'); R.toneMappingExposure = 2 ** expo; scene.backgroundIntensity = 1; R.render(scene, cam); mark(); };
  function frame(now) {
    requestAnimationFrame(frame); const dt = Math.min(.05, (now - last) / 1000 || .016); last = now; fps += (1 / dt - fps) * .05;
    if (run) {
      const [x, y] = run.way[0], d = Math.hypot(x - p.x, y - p.y), k = Math.min(d, 1.5 * dt);
      if (d > .06) { const o = p; p = walk.move(p, (x - p.x) / d * k, (y - p.y) / d * k); const [a] = aim(x, y, p.z + EYE); if (d > .5) { yaw = turn(yaw, a, 1 - Math.exp(-2.2 * dt)); pitch += (0 - pitch) * dt; } if (o === p) run.way.shift(); } else run.way.shift();
      if (!run.way.length) { const { i, look } = run; run = { turn: look, i, k: 0, way: [[p.x, p.y]] }; }
      if (run.turn) { const [a, b] = aim(...run.turn); yaw = turn(yaw, a, 1 - Math.exp(-2.5 * dt)); pitch += (b - pitch) * (1 - Math.exp(-2.5 * dt)); run.k += dt; run.way = [[p.x, p.y], [p.x, p.y]]; if (run.k > 1.8) { const i = run.i; run = null; show(i); } }
    } else {
      const f = (keys.has('KeyW') || keys.has('ArrowUp')) - (keys.has('KeyS') || keys.has('ArrowDown')) - stick.y, s = (keys.has('KeyD') || keys.has('ArrowRight')) - (keys.has('KeyA') || keys.has('ArrowLeft')) + stick.x, v = 2.2 * dt * (keys.has('ShiftLeft') ? 2 : 1);
      if (f || s) p = walk.move(p, (-Math.sin(yaw) * f + Math.cos(yaw) * s) * v, (Math.cos(yaw) * f + Math.sin(yaw) * s) * v);
    }
    eye += (p.z + EYE - eye) * (1 - Math.exp(-9 * dt)); expo += (dark() - expo) * (1 - Math.exp(-1.6 * dt)); hear(dt); draw();
    slow = dt > .03 ? slow + 1 : Math.max(0, slow - 1); if (slow > 60 && ratio > 1) { ratio = Math.max(1, ratio - .25); slow = 0; fit(); }
  }
  // for the test tool: stand somewhere and draw once
  globalThis.WALK = { ready: true, stand(x, y, look, e) { run = null; p = walk.start(x, y); eye = p.z + EYE;[yaw, pitch] = aim(...look); expo = e ?? dark(); draw(); return [p.x, p.y, p.z]; }, stops, go, info: () => ({ fps: Math.round(fps), at: p, near, walking: !!run, sound: ear ? [ear.c.state, ear.on] : null, voice: [voice.src.split('/').pop(), voice.paused, +voice.currentTime.toFixed(1)], line: $('line').textContent.slice(0, 60), calls: R.info.render.calls, triangles: R.info.render.triangles, textures: R.info.memory.textures }) };
  say(''); $('intro').hidden = Q.has('shot') || Q.has('tour'); if (!Q.has('shot')) requestAnimationFrame(frame);
}
start().catch(e => { console.error(e); globalThis.WALK = { error: String(e?.stack || e) }; say('The walk could not start on this device.'); });
