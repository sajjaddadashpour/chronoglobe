// The walk: light shapes whose pictures already hold the film's light. Metres; x out of the gate, y up, z = minus plan north.
import * as THREE from 'three';
import { GLTFLoader } from './three/loaders/GLTFLoader.js';

const $ = id => document.getElementById(id);
const phone = matchMedia('(pointer: coarse)').matches || innerWidth < 800;
const PARTS = ['bullL', 'bullR', 'door', 'walls'];
let started = false, light = 'sunset', G = null;
const sets = {};

export async function open(which) {
  $('walk').hidden = false;
  document.documentElement.style.overflow = 'hidden';
  if (started) { if (G) { await setLight(which); G.wake(); } return; }
  started = true; light = which;
  try { await start(); } catch (e) { $('say').textContent = 'The walk could not start on this device. The pictures below still show both versions.'; console.error(e); }
}
export function close() { $('walk').hidden = true; document.documentElement.style.overflow = ''; if (G) G.sleep(); }

const loader = new THREE.TextureLoader();
const load = url => loader.loadAsync(url);

async function lightSet(name) {
  if (sets[name]) return sets[name];
  let n = 0;
  const step = p => p.then(v => { n++; $('say').textContent = `Loading the ${name} light: ${n} of 5 pictures`; return v; });
  const dir = phone ? 'phone' : 'full';
  const [sky, ...pics] = await Promise.all([step(load(`light/${name}-sky.webp`)), ...PARTS.map(p => step(load(`light/${dir}/${name}-${p}.webp`)))]);
  sky.mapping = THREE.EquirectangularReflectionMapping; sky.colorSpace = THREE.SRGBColorSpace;
  for (const t of pics) { t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; }
  return sets[name] = { sky, pics };
}

async function setLight(name) {
  const s = await lightSet(name);
  light = name;
  // keep only one set on the graphics card, phones have little room
  for (const k in sets) if (k !== name) { for (const t of [sets[k].sky, ...sets[k].pics]) t.dispose(); delete sets[k]; }
  G.scene.background = s.sky;
  PARTS.forEach((p, i) => { G.mats[p].map = s.pics[i]; G.mats[p].needsUpdate = true; });
  $('say').textContent = '';
  for (const b of document.querySelectorAll('[data-light]')) b.setAttribute('aria-pressed', b.dataset.light === name);
  G.wake();
}

async function start() {
  const canvas = $('view');
  const R = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
  let ratio = Math.min(devicePixelRatio, phone ? 2 : 2);
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(58, 1, .08, 400);
  $('say').textContent = 'Loading the shapes';
  const [gltf, grain] = await Promise.all([new GLTFLoader().loadAsync('gate.glb'), load('light/grain.webp')]);
  grain.wrapS = grain.wrapT = THREE.RepeatWrapping; grain.anisotropy = 8;
  const mats = {};
  for (const p of PARTS) {
    const m = mats[p] = new THREE.MeshBasicMaterial({ toneMapped: false, side: p !== 'walls' ? THREE.DoubleSide : THREE.FrontSide });
    // up close, a fine grain of real stone is laid over the picture from three sides
    m.onBeforeCompile = s => {
      s.uniforms.grain = { value: grain };
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP; varying vec3 vN;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP = (modelMatrix * vec4(position, 1.)).xyz; vN = mat3(modelMatrix) * normal;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D grain; varying vec3 vP; varying vec3 vN;').replace('#include <map_fragment>', `#include <map_fragment>
        vec3 w = pow(abs(normalize(vN)), vec3(4.)); w /= w.x + w.y + w.z;
        float g = 0.;
        for (int i = 0; i < 2; i++) { float k = i == 0 ? 1.3 : 4.7; g += (texture2D(grain, vP.zy * k).r * w.x + texture2D(grain, vP.xz * k).r * w.y + texture2D(grain, vP.xy * k).r * w.z - .5) * (i == 0 ? .55 : .75); }
        diffuseColor.rgb *= 1. + g * smoothstep(14., 1.5, distance(vP, cameraPosition));`);
    };
  }
  gltf.scene.traverse(o => { if (o.isMesh) { o.material = mats[o.material.name.replace(/\.\d+$/, '')]; o.frustumCulled = true; } });
  scene.add(gltf.scene);
  // the hall behind the door: a plain dark ceiling and side walls, so no sky shows through
  const hall = new THREE.Mesh(new THREE.BoxGeometry(24.7, 16.2, 24.6), new THREE.MeshBasicMaterial({ color: 0x140d08, side: THREE.BackSide }));
  hall.geometry.clearGroups(); for (const i of [2, 4, 5]) hall.geometry.addGroup(i * 6, 6, 0);
  hall.material = [hall.material]; hall.position.set(-19.95, 8.15, 0); scene.add(hall);

  const pos = new THREE.Vector3(13.6, 1.66, 9.2); let yaw = 0, pitch = .12, go = null;
  const face = (x, y, z) => { const d = new THREE.Vector3(x, y, z).sub(pos); yaw = Math.atan2(-d.x, -d.z); pitch = Math.atan2(d.y, Math.hypot(d.x, d.z)); };
  face(0, 3.6, -.3);
  const free = (x, z) => (x > 1.75 && x < 21 && Math.abs(z) < 11) || (x > -7.3 && x <= 1.8 && Math.abs(z) < 1.25);
  const keys = new Set(), stick = { x: 0, y: 0 };
  let running = true, last = 0, slow = 0;

  const size = () => { const w = canvas.clientWidth, h = canvas.clientHeight; if (!w) return; R.setPixelRatio(ratio); R.setSize(w, h, false); cam.aspect = w / h; cam.fov = w < h ? 66 : 54; cam.updateProjectionMatrix(); };
  new ResizeObserver(size).observe(canvas);

  addEventListener('keydown', e => { if ($('walk').hidden) return; if (e.key === 'Escape') return $('leave').click(); keys.add(e.code); if (/^Arrow|Space/.test(e.code)) e.preventDefault(); go = null; });
  addEventListener('keyup', e => keys.delete(e.code)); addEventListener('blur', () => keys.clear());
  let drag = null;
  canvas.addEventListener('pointerdown', e => { drag = { id: e.pointerId, x: e.clientX, y: e.clientY }; canvas.setPointerCapture(e.pointerId); go = null; });
  canvas.addEventListener('pointermove', e => { if (!drag || drag.id !== e.pointerId) return; const k = .0042 * (cam.fov / 60); yaw += (e.clientX - drag.x) * k; pitch = Math.max(-1.2, Math.min(1.35, pitch + (e.clientY - drag.y) * k)); drag.x = e.clientX; drag.y = e.clientY; });
  for (const t of ['pointerup', 'pointercancel']) canvas.addEventListener(t, () => { drag = null; });
  const pad = $('pad'), nub = $('nub'); let hold = null;
  const put = e => { const r = pad.getBoundingClientRect(), k = r.width / 2; let x = (e.clientX - r.left - k) / k, y = (e.clientY - r.top - k) / k; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } stick.x = x; stick.y = y; nub.style.transform = `translate(${x * 34}px, ${y * 34}px)`; };
  pad.addEventListener('pointerdown', e => { hold = e.pointerId; pad.setPointerCapture(hold); go = null; put(e); });
  pad.addEventListener('pointermove', e => { if (hold === e.pointerId) put(e); });
  for (const t of ['pointerup', 'pointercancel']) pad.addEventListener(t, () => { hold = null; stick.x = stick.y = 0; nub.style.transform = ''; });

  const VIEWS = { photo: [[13.6, 14.6 - 4.2], [0, 4.2, -.6]], face: [[5.4, 1.7], [.5, 5.1, -2.3]], wing: [[2.6, 2.6], [-.9, 4.0, -1.9]] };
  for (const b of document.querySelectorAll('[data-go]')) b.onclick = () => { const [p, t] = VIEWS[b.dataset.go]; go = { p, t, f: pos.clone(), y: yaw, q: pitch, k: 0 }; };
  for (const b of document.querySelectorAll('[data-light]')) b.onclick = () => setLight(b.dataset.light).catch(() => { $('say').textContent = 'That light did not load. Check the connection and tap again.'; });

  function frame(now) {
    if (!running) return;
    requestAnimationFrame(frame);
    const dt = Math.min(.05, (now - last) / 1000 || .016); last = now;
    if (go) {
      go.k = Math.min(1, go.k + dt / (matchMedia('(prefers-reduced-motion: reduce)').matches ? .01 : 2.6));
      const e = go.k * go.k * (3 - 2 * go.k); pos.x = go.f.x + (go.p[0] - go.f.x) * e; pos.z = go.f.z + (go.p[1] - go.f.z) * e;
      const y0 = go.y, p0 = go.q; face(...go.t); let d = yaw - y0; d = Math.atan2(Math.sin(d), Math.cos(d)); yaw = y0 + d * e; pitch = p0 + (pitch - p0) * e;
      if (go.k === 1) go = null;
    } else {
      const f = (keys.has('KeyW') || keys.has('ArrowUp')) - (keys.has('KeyS') || keys.has('ArrowDown')) - stick.y, s = (keys.has('KeyD') || keys.has('ArrowRight')) - (keys.has('KeyA') || keys.has('ArrowLeft')) + stick.x;
      const v = 2.3 * dt * (keys.has('ShiftLeft') ? 2 : 1), x = pos.x + (-Math.sin(yaw) * f + Math.cos(yaw) * s) * v, z = pos.z + (-Math.cos(yaw) * f - Math.sin(yaw) * s) * v;
      if (free(x, z)) { pos.x = x; pos.z = z; } else if (free(x, pos.z)) pos.x = x; else if (free(pos.x, z)) pos.z = z;
    }
    cam.position.copy(pos); cam.rotation.set(pitch, yaw, 0, 'YXZ');
    R.render(scene, cam);
    // if frames come slowly, draw fewer points
    slow = dt > .03 ? slow + 1 : Math.max(0, slow - 1); if (slow > 45 && ratio > 1) { ratio = Math.max(1, ratio - .25); slow = 0; size(); }
  }
  G = { scene, mats, wake() { if (!running || !last) { running = true; last = 0; size(); requestAnimationFrame(frame); } }, sleep() { running = false; }, cam, pos, renderer: R, look(p, t) { pos.set(...p); face(...t); } };
  globalThis.WALK = G;
  await setLight(light);
}
