// The 3D place viewer: walk freely or follow the path, tap anything for its source and label. See docs/places.md.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Walk } from './walk.mjs';

const $ = id => document.getElementById(id), esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const slug = document.body.dataset.place, base = `/places/${slug}/`, Q = new URLSearchParams(location.search);
const touch = matchMedia('(pointer:coarse)').matches, still = matchMedia('(prefers-reduced-motion:reduce)').matches;
const json = async u => { const r = await fetch(u); if (!r.ok) throw new Error(`${u}: ${r.status}`); return r.json(); };
const EYE = 1.65, V = (x, y, z) => new THREE.Vector3(x, z, -y); // plan metres to three.js
const LABEL = { confirmed: 0xb8861f, debated: 0xc25a35, 'unconfirmed-lead': 0x7a68bd, unchecked: 0x7d8794, retracted: 0x8d8d8d };
const fmt = y => y < 0 ? `${-y} BCE` : `${y} CE`;

let place, labels, phase, walk, me = { x: 0, y: 0, z: 0 }, yaw = 0, pitch = 0, dirty = true, evidence = false, tour = null, moving = null, loadNo = 0;
const reading = {}, models = {}, byId = {};

// ---------- drawing ----------
const canvas = $('view'); let renderer;
try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true }); } catch (e) { fail('This browser cannot draw 3D here. The list of buildings and sources still works.'); throw e; }
renderer.setPixelRatio(Math.min(devicePixelRatio, touch ? 1.5 : 2)); renderer.toneMapping = THREE.NoToneMapping;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.shadowMap.autoUpdate = false;
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(66, 1, .1, 6000), HAZE = 0xeee3cd; scene.fog = new THREE.FogExp2(HAZE, .00062);
const sky = new THREE.Mesh(new THREE.SphereGeometry(5000, 24, 12), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, vertexShader: 'varying float h;void main(){h=normalize(position).y;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying float h;void main(){gl_FragColor=vec4(mix(vec3(.933,.890,.804),vec3(.62,.73,.78),smoothstep(0.,.75,h)),1.);}' })); scene.add(sky);
scene.add(new THREE.HemisphereLight(0xfdf6ea, 0xc4ae92, 1.7)); const fill = new THREE.DirectionalLight(0xf2e6d8, .75); fill.position.set(.8, .35, -.6); scene.add(fill); const sun = new THREE.DirectionalLight(0xffedd0, 2.3), SUN = new THREE.Vector3(-.62, .72, .52).normalize(), R = 95;
sun.castShadow = true; sun.shadow.mapSize.set(touch ? 1024 : 2048, touch ? 1024 : 2048); Object.assign(sun.shadow.camera, { left: -R, right: R, top: R, bottom: -R, near: 1, far: 500 }); sun.shadow.normalBias = .12; sun.shadow.bias = -.0004; scene.add(sun, sun.target);

// Stone courses, brick and earth are drawn from the position in the world, so the models carry no pictures.
const NOISE = 'float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}';
const JOINT = 'float jt(vec2 uv,vec2 s,float o){vec2 q=uv/s;float r=floor(q.y);q.x+=o*mod(r,2.);vec2 f=fract(q),w=fwidth(q)+.012,e=min(f,1.-f)/w;return mix(1.,.78,(1.-smoothstep(.4,1.4,min(e.x,e.y)))*clamp(1.-max(w.x,w.y)*2.6,0.,1.));}';
function surface(m, kind) {
  m.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 wP;varying vec3 wN;').replace('#include <begin_vertex>', `#include <begin_vertex>
      vec4 wq=vec4(transformed,1.);vec3 wn=objectNormal;
      #ifdef USE_INSTANCING
      wq=instanceMatrix*wq;wn=mat3(instanceMatrix)*wn;
      #endif
      wP=(modelMatrix*wq).xyz;wN=wn;`);
    const body = { stone: 'vec3 a=abs(normalize(wN));vec2 uv=a.y>.6?wP.xz:(a.x>a.z?wP.zy:wP.xy);if(a.y<.6)c*=jt(uv,vec2(2.3,.98),.5);else c*=.93+.1*ns(uv*.13);c*=(.9+.2*ns(uv*.45)*.6+.1*ns(uv*7.));',
      brick: 'vec3 a=abs(normalize(wN));vec2 uv=a.x>a.z?wP.zy:wP.xy;c*=.86+.2*ns(uv*.7+wP.y)+.1*ns(vec2(uv.x*3.,uv.y*9.));', plain: 'c*=.93+.12*ns(wP.xz*3.+wP.y*2.);',
      earth: 'float n=ns(wP.xz*.02)*.6+ns(wP.xz*.11)*.4;c=mix(c*.86,c*vec3(1.05,1.03,.96),n)*(.93+.12*ns(wP.xz*1.7));c=mix(c,vec3(.36,.30,.22),clamp((1.-normalize(wN).y)*2.2,0.,.75));' }[kind];
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 wP;varying vec3 wN;${NOISE}${JOINT}`).replace('#include <color_fragment>', `#include <color_fragment>\n{vec3 c=diffuseColor.rgb;${body}diffuseColor.rgb=c;}`);
  }; m.customProgramCacheKey = () => 'cg-' + kind; return m;
}
const inkLine = (o, far) => { const m = o.dashed ? new THREE.LineDashedMaterial({ color: 0x2a1f16, transparent: true, opacity: o.opacity, dashSize: .5, gapSize: .35, depthWrite: false }) : new THREE.LineBasicMaterial({ color: 0x2a1f16, transparent: true, opacity: o.opacity, depthWrite: false });
  m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying float dE;').replace('#include <fog_vertex>', '#include <fog_vertex>\ndE=-mvPosition.z;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float dE;').replace('#include <opaque_fragment>', `diffuseColor.a*=1.-smoothstep(${(far * .25).toFixed(1)},${far.toFixed(1)},dE);\n#include <opaque_fragment>`); };
  m.customProgramCacheKey = () => `cg-ink${far}${!!o.dashed}`; return m; };
const INK = inkLine({ opacity: .42 }, 90), INK_EV = inkLine({ opacity: .8 }, 220), INK_DASH = inkLine({ opacity: .9, dashed: true }, 220), mats = new Map();
const KIND = { ground: 'earth', limestone: 'stone', darkstone: 'plain', plaster: 'brick', mudbrick: 'brick', rock: 'brick' };
function material(name, color, inst, el) {
  const e = byId[el], key = evidence ? `${name}|${inst}|${e.label}|${e.evidence}` : `${name}|${inst}`; if (mats.has(key)) return mats.get(key);
  const c = color.clone(), o = { color: c };
  if (evidence) { const L = new THREE.Color(LABEL[e.label]), W = new THREE.Color(0xf6ecd6), k = { survives: [.35, 1], excavated: [.6, 1], reconstructed: [.55, .5], disagree: [.65, .75], illustration: [.7, .35] }[e.evidence]; if (name !== 'ground') { c.lerp(L, k[0]); if (e.evidence === 'reconstructed') c.lerp(W, .35); } if (k[1] < 1) Object.assign(o, { transparent: true, opacity: k[1] }); }
  const m = surface(new THREE.MeshLambertMaterial(o), inst && KIND[name] === 'stone' ? 'plain' : KIND[name] || 'plain'); mats.set(key, m); return m;
}
function dress() { // materials, outlines and which readings are drawn
  const g = models[phase.id]; if (!g) return;
  for (const m of g.userData.parts) {
    const { element, material: name, reading: r } = m.userData, e = byId[element]; m.material = material(name, m.userData.color, m.isInstancedMesh, element); m.visible = !r || chosen(element) === r;
    m.castShadow = name !== 'ground' && name !== 'ash' && !(evidence && m.material.transparent); if (m.userData.ink) { const k = m.userData.ink; k.visible = m.visible; k.material = !evidence ? INK : e.evidence === 'disagree' ? INK_DASH : INK_EV; }
  }
  walk.set(Object.fromEntries(place.elements.filter(e => e.readings).map(e => [e.id, chosen(e.id)]))); renderer.shadowMap.needsUpdate = dirty = true;
}
const chosen = id => reading[id] || byId[id].readings?.[0].id;

async function model(id) {
  if (models[id]) return models[id];
  const [gltf, nav] = await Promise.all([new GLTFLoader().loadAsync(`${base}model-${id}.glb`), json(`${base}walk-${id}.json`)]), g = gltf.scene, parts = []; g.traverse(o => { if (o.isMesh) parts.push(o); });
  for (const m of parts) {
    if (!byId[m.userData.element]) throw new Error('the model and its place file do not match'); m.userData.color = m.material.color.clone(); m.receiveShadow = true;
    if (m.isInstancedMesh) { m.computeBoundingSphere(); continue; } if (['ground', 'ash'].includes(m.userData.material)) continue;
    const edges = new THREE.EdgesGeometry(m.geometry, 32);
    if (KIND[m.userData.material] === 'brick') { // seams between parts of one wall are not real corners
      const a = edges.attributes.position.array, keep = []; for (let i = 0; i < a.length; i += 6) if (Math.abs(a[i] - a[i + 3]) + Math.abs(a[i + 2] - a[i + 5]) > .01) keep.push(...a.subarray(i, i + 6)); edges.setAttribute('position', new THREE.Float32BufferAttribute(keep, 3));
    }
    const k = new THREE.LineSegments(edges, INK); k.computeLineDistances(); k.raycast = () => {}; m.add(k); m.userData.ink = k;
  }
  g.userData = { parts, nav }; return models[id] = g;
}

// ---------- phases ----------
const phaseFor = y => place.phases.find(p => (p.from === null || y >= p.from) && (p.to === null || y <= p.to));
async function enter(id, keep) {
  const no = ++loadNo, next = place.phases.find(p => p.id === id); stopTour(); $('load').textContent = `Opening ${place.name}, ${next.date}`; $('load').hidden = false;
  let g; try { g = await model(id); } catch (e) { console.error(e); if (no === loadNo) fail('The 3D model did not load. Check your connection and reload the page.'); return; } if (no !== loadNo) return;
  if (phase && models[phase.id]) scene.remove(models[phase.id]); phase = next; scene.add(g); walk = new Walk(g.userData.nav); dress();
  const spot = keep && walk.start(me.x, me.y, me.z + 2); if (spot && spot.z !== null && Math.abs(spot.z - me.z) < 4 && !walk.blocked(spot.x, spot.y, spot.z)) me = spot; else { me = walk.start(...phase.start.at); face(phase.start.look); }
  $('load').hidden = true; $('phase').textContent = `${phase.name}, ${phase.date}`; document.querySelectorAll('#years button').forEach(b => b.setAttribute('aria-pressed', b.dataset.id === id)); $('tour').hidden = !(place.path[id] || []).length;
  $('card').hidden = true; if (!$('evid').hidden) showEvidence(); say(`${phase.name}, ${phase.date}. ${phase.text}`); dirty = true; window.__place = { phase: id };
}
function setYear(y) { Q.set('year', y); history.replaceState(null, '', `${location.pathname}?${Q}`); }
function face([x, y, z]) { const dx = x - me.x, dy = y - me.y; yaw = Math.atan2(dx, dy); pitch = Math.max(-.5, Math.min(.6, Math.atan2(z - me.z - EYE, Math.hypot(dx, dy)))); dirty = true; }
const say = t => { $('live').textContent = t; };
function fail(t) { $('intro').hidden = true; $('load').innerHTML = `${esc(t)} <button class="btn" type="button">See the list</button>`; $('load').hidden = false; $('load').querySelector('button').onclick = () => $('about').showModal(); }

// ---------- cards ----------
const src = id => place.sources.find(s => s.id === id), chip = e => `<span class="chip k-${esc(e.label)}">${esc(labels.labels.find(l => l.key === e.label).name)}</span>`;
const picks = e => `<h3>Readings</h3>${e.readings.map(r => `<label class="pick"><input type="radio" name="r-${esc(e.id)}" data-el="${esc(e.id)}" value="${esc(r.id)}"${chosen(e.id) === r.id ? ' checked' : ''}>${esc(r.name)}<br><span class="soft">${esc(r.says)}</span></label>`).join('')}`;
function showElement(id) {
  const e = byId[id], L = labels.labels.find(l => l.key === e.label); $('evid').hidden = true; $('card').hidden = false;
  $('card').innerHTML = `<button class="shut" type="button" aria-label="Close">×</button><h2>${esc(e.name)}</h2><p>${chip(e)} ${esc(place.evidence_kinds[e.evidence])}</p><p>${esc(e.what)}</p>
   <p class="soft">${esc(e.why || L.meaning)}</p>${e.readings ? picks(e) : ''}<h3>Sources</h3><ul>${e.sources.map(s => `<li>${esc(s.says)} <a href="${esc(src(s.id).url)}" target="_blank" rel="noopener">${esc(src(s.id).cite.split(',').slice(0, 2).join(','))}</a></li>`).join('')}</ul>
   ${e.assumed ? `<h3>Our estimate, not from a source</h3><ul>${e.assumed.map(a => `<li>${esc(a)}</li>`).join('')}</ul>` : ''}`;
  $('card').scrollTop = 0; $('card').querySelector('.shut').onclick = () => { $('card').hidden = true; }; hide(touch || innerWidth <= 900);
}
const hide = small => { if (small) $('stop').hidden = true; };
function showEvidence() {
  const now = place.elements.filter(e => e.phases[phase.id] !== 'absent'), how = { survives: 'Solid, close to its natural colour', excavated: 'Solid, tinted', reconstructed: 'Pale and see-through, outlined', disagree: 'Dashed outline', illustration: 'Faint' };
  $('card').hidden = true; $('evid').hidden = false; $('evid').innerHTML = `<button class="shut" type="button" aria-label="Close">×</button><h2>What is known, and how</h2><p>Colour shows the label. Tap any part for its sources.</p>${['confirmed', 'debated', 'unconfirmed-lead', 'unchecked'].map(k => `<div><span class="sw" style="background:#${LABEL[k].toString(16)}"></span>${esc(labels.labels.find(l => l.key === k).name)} <span class="soft">(${now.filter(e => e.label === k).length})</span></div>`).join('')}
   <h3>How it looks</h3><ul>${Object.entries(how).map(([k, t]) => `<li>${esc(place.evidence_kinds[k])}: ${t.toLowerCase()}</li>`).join('')}</ul><p class="soft">${esc(place.frame.placement.why)}</p>${now.filter(e => e.readings).map(e => `<h3>${esc(e.name)}</h3>${picks(e).replace('<h3>Readings</h3>', '')}`).join('')}`;
  $('evid').querySelector('.shut').onclick = () => { $('evid').hidden = true; }; hide(touch || innerWidth <= 900);
}
document.addEventListener('change', e => { const t = e.target; if (t.dataset?.el) { reading[t.dataset.el] = t.value; dress(); } });
function setEvidence(on) { evidence = on; $('evb').setAttribute('aria-pressed', on); dress(); on ? showEvidence() : $('evid').hidden = true; }

// ---------- guided path ----------
function startTour() { $('intro').hidden = true; tour = { i: -1 }; me = walk.start(...phase.start.at); go(0); }
function stopTour() { tour = moving = null; $('stop').hidden = true; $('tour')?.setAttribute('aria-pressed', false); }
function go(i) {
  const L = place.path[phase.id]; if (!L[i]) return; const back = i < tour.i, s = L[i]; tour.i = i; $('card').hidden = $('evid').hidden = true;
  $('tour').setAttribute('aria-pressed', true); $('stop').hidden = false; $('stop').innerHTML = `<h2>${esc(s.title)}</h2><p>${esc(s.text)}</p><p class="soft" id="strayed" hidden>You left the path. Next carries on from this stop.</p><div class="row"><button class="btn" type="button" data-go="${i - 1}"${i ? '' : ' disabled'}>Back</button>${L[i + 1] ? `<button class="btn main" type="button" data-go="${i + 1}">Next</button>` : '<button class="btn main" type="button" data-go="end">Walk on freely</button>'}<span class="soft">${i + 1} of ${L.length}</span></div>`;
  $('stop').querySelectorAll('[data-go]').forEach(b => { b.onclick = () => { if (b.dataset.go === 'end') return stopTour(); if (moving || tour.strayed) arrive(L[tour.i]); tour.strayed = false; go(+b.dataset.go); }; }); say(`${s.title}. ${s.text}`);
  if (back || still) return arrive(s); const pts = [...s.via, s.at]; let len = 0, p = [me.x, me.y]; for (const q of pts) { len += Math.hypot(q[0] - p[0], q[1] - p[1]); p = q; } moving = { stop: s, pts, speed: Math.max(4, Math.min(11, len / 11)), turn: 0 };
}
// The visitor takes over: stop the guided walk where it is. Next first returns to this stop, so nobody is led through a wall.
function stray() { if (!tour) return; tour.strayed = true; if (moving) $('strayed').hidden = false; moving = null; }
function arrive(s) { let p = walk.start(...place.path[phase.id][0].at); for (const t of place.path[phase.id]) { for (const [x, y] of [...t.via, t.at]) p = stride(p, x, y); if (t === s) break; } me = p; moving = null; face(s.look); renderer.shadowMap.needsUpdate = true; }
function stride(p, x, y) { for (let n = 0; n < 9000; n++) { const d = Math.hypot(x - p.x, y - p.y); if (d < .06) break; const k = Math.min(.25, d) / d, q = walk.move(p, (x - p.x) * k, (y - p.y) * k); if (q === p) break; p = q; } return p; }
const turnTo = (a, k) => { yaw += Math.atan2(Math.sin(a - yaw), Math.cos(a - yaw)) * k; };
function glide(dt) {
  const m = moving, ease = 1 - Math.exp(-dt * 2.6);
  if (!m.pts.length) { const [x, y, z] = m.stop.look, a = Math.atan2(x - me.x, y - me.y), b = Math.max(-.5, Math.min(.6, Math.atan2(z - me.z - EYE, Math.hypot(x - me.x, y - me.y)))); turnTo(a, ease); pitch += (b - pitch) * ease; if (Math.abs(Math.sin((a - yaw) / 2)) < .004 && Math.abs(b - pitch) < .005) moving = null; return; }
  let left = m.speed * dt; while (left > 0 && m.pts.length) { const [x, y] = m.pts[0], d = Math.hypot(x - me.x, y - me.y); if (d < .06) { m.pts.shift(); continue; } const k = Math.min(.12, left, d), q = walk.move(me, (x - me.x) / d * k, (y - me.y) / d * k); if (q === me) { m.pts.shift(); continue; } me = q; left -= k; }
  const ahead = m.pts.find(([x, y]) => Math.hypot(x - me.x, y - me.y) > 3.5); if (ahead) turnTo(Math.atan2(ahead[0] - me.x, ahead[1] - me.y), ease); pitch += (.06 - pitch) * ease;
}

// ---------- moving about ----------
const keys = new Set(), fingers = new Map(); let stick = null;
addEventListener('keydown', e => { if (e.ctrlKey || e.metaKey || e.altKey || $('about').open || /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName)) return; if (e.key === 'Escape') { $('card').hidden = $('evid').hidden = true; return; } if (/^(Key[WASDQE]|Arrow\w+|Shift\w+)$/.test(e.code)) { if (e.code.startsWith('Arrow')) e.preventDefault(); keys.add(e.code); if (!e.code.startsWith('Shift')) stray(); $('intro').hidden = true; } });
addEventListener('keyup', e => keys.delete(e.code)); addEventListener('blur', () => keys.clear());
canvas.addEventListener('pointerdown', e => { canvas.setPointerCapture(e.pointerId); const f = { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, far: false, t: performance.now() }; fingers.set(e.pointerId, f); if (e.pointerType === 'touch' && !stick && e.clientX < innerWidth * .45 && e.clientY > innerHeight * .35) { f.stick = true; stick = { f, dx: 0, dy: 0 }; } });
canvas.addEventListener('pointermove', e => { const f = fingers.get(e.pointerId); if (!f) return; const dx = e.clientX - f.x, dy = e.clientY - f.y; f.x = e.clientX; f.y = e.clientY; if (Math.hypot(f.x - f.x0, f.y - f.y0) > 7) f.far = true; if (!f.far) return; stray();
  if (f.stick) { const a = f.x - f.x0, b = f.y - f.y0, l = Math.max(1, Math.hypot(a, b) / 46); stick.dx = a / l / 46; stick.dy = b / l / 46; $('stick').hidden = false; $('stick').style.left = f.x0 + 'px'; $('stick').style.top = f.y0 + 'px'; $('stick').firstChild.style.transform = `translate(${a / l}px,${b / l}px)`; return; }
  const k = (e.pointerType === 'touch' ? 1.5 : 1) * 1.15 / innerHeight; yaw -= dx * k; pitch = Math.max(-1.3, Math.min(1.3, pitch + dy * k)); dirty = true; });
const up = e => { const f = fingers.get(e.pointerId); fingers.delete(e.pointerId); if (f?.stick) { stick = null; $('stick').hidden = true; } if (f && !f.far && e.type === 'pointerup' && performance.now() - f.t < 600) pick(e.clientX, e.clientY); };
canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
const ray = new THREE.Raycaster(); function pick(x, y) { if (!phase) return; ray.setFromCamera(new THREE.Vector2(x / innerWidth * 2 - 1, 1 - y / innerHeight * 2), camera); const h = ray.intersectObjects(models[phase.id].userData.parts.filter(m => m.visible), false)[0]; h ? showElement(h.object.userData.element) : $('card').hidden = true; }
function step(dt) {
  if (moving) { glide(dt); dirty = true; return; } const K = c => keys.has(c) ? 1 : 0, turn = K('ArrowRight') + K('KeyE') - K('ArrowLeft') - K('KeyQ'); if (turn) { yaw += turn * dt * 1.6; dirty = true; }
  let f = K('KeyW') + K('ArrowUp') - K('KeyS') - K('ArrowDown') - (stick?.dy || 0), s = K('KeyD') - K('KeyA') + (stick?.dx || 0); const l = Math.hypot(f, s); if (l < .08) return; if (l > 1) { f /= l; s /= l; }
  const v = (keys.has('ShiftLeft') || keys.has('ShiftRight') ? 9 : 4.2) * dt, n = Math.ceil(v / .15), dx = (Math.sin(yaw) * f + Math.cos(yaw) * s) * v / n, dy = (Math.cos(yaw) * f - Math.sin(yaw) * s) * v / n; for (let i = 0; i < n; i++) me = walk.move(me, dx, dy); dirty = true;
}
let last = 0, eye = null; const lit = new THREE.Vector3(1e9, 0, 0);
function draw() {
  const p = V(me.x, me.y, me.z); eye = eye === null || Math.abs(me.z - eye) > 2.5 ? me.z : eye + (me.z - eye) * .3; camera.position.set(p.x, eye + EYE, p.z); camera.rotation.set(pitch, -yaw, 0, 'YXZ'); sky.position.copy(camera.position); if (Math.abs(me.z - eye) > .004) dirty = true;
  if (lit.distanceTo(p) > 14) { lit.copy(p); sun.target.position.copy(p).addScaledVector(new THREE.Vector3(Math.sin(yaw), 0, -Math.cos(yaw)), 40); sun.position.copy(sun.target.position).addScaledVector(SUN, 250); renderer.shadowMap.needsUpdate = true; } renderer.render(scene, camera);
}
function frame(t) { requestAnimationFrame(frame); const dt = Math.min(.05, (t - last) / 1000); last = t; if (!phase || document.hidden) return; step(dt); if (dirty || renderer.shadowMap.needsUpdate) { dirty = false; draw(); } }
function size() { renderer.setSize(innerWidth, innerHeight, false); camera.aspect = innerWidth / innerHeight; camera.fov = innerWidth < innerHeight ? 78 : 66; camera.updateProjectionMatrix(); dirty = true; } addEventListener('resize', size); size();

// ---------- start ----------
[place, labels] = await Promise.all([json(base + 'place.json'), json('/data/labels.json')]).catch(e => { fail('The place file did not load. Check your connection and reload the page.'); throw e; });
for (const e of place.elements) byId[e.id] = e;
const back = (Q.get('from') || '').split(',').map(Number), O = place.frame.origin, first = parseInt(Q.get('year')) || place.phases.find(p => p.id === 'complete')?.year || place.phases[0].year;
const [lat, lng, alt, gy] = back.length === 4 && back.every(Number.isFinite) ? back : [O.lat, O.lng, 1.2, first]; $('back').href = '/?' + new URLSearchParams({ year: gy, lat, lng, alt, site: place.site });
$('years').innerHTML = place.phases.map(p => `<button type="button" data-id="${esc(p.id)}" aria-pressed="false">${esc(p.date)}</button>`).join(''); $('years').querySelectorAll('button').forEach(b => { b.onclick = () => { const p = place.phases.find(q => q.id === b.dataset.id); setYear(p.year); enter(p.id, true); }; });
$('tour').onclick = () => tour ? stopTour() : startTour(); $('evb').onclick = () => setEvidence(!evidence); $('info').onclick = () => $('about').showModal(); $('free').onclick = () => { $('intro').hidden = true; canvas.focus(); }; $('guide').onclick = startTour; $('about').querySelector('.close').onclick = () => $('about').close();
$('guide').disabled = $('free').disabled = true; const film = (place.stories || []).find(s => s.phase === phaseFor(first).id && /^(https:\/\/|\/)/.test(s.url || '')); if (film) $('intro').querySelector('.row').insertAdjacentHTML('beforeend', `<a class="btn" href="${esc(film.url)}">Watch the story</a>`);
await enter(phaseFor(first).id); if (phase) { $('when').textContent = `${phase.date[0].toUpperCase()}${phase.date.slice(1)}: ${phase.text}${first > 0 ? ` This is not how the ruins look in ${fmt(first)}.` : ''}`; $('guide').hidden = !(place.path[phase.id] || []).length; $('guide').disabled = $('free').disabled = false; $('intro').hidden = false; requestAnimationFrame(frame); }
// For checks: stand somewhere, look somewhere, draw one frame.
window.__stand = (x, y, look, hide) => { me = walk.start(x, y); face(look); eye = null; moving = null; lit.x = 1e9; if (hide) $('intro').hidden = true; draw(); return { ...me, calls: renderer.info.render.calls, triangles: renderer.info.render.triangles }; }; window.__go = i => { if (!tour) { $('intro').hidden = true; tour = { i: -1 }; } go(i); arrive(place.path[phase.id][i]); eye = null; lit.x = 1e9; draw(); return { ...me }; };
