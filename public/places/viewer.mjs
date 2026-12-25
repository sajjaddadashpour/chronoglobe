// The 3D place viewer: walk freely or follow the path, tap anything for its source and label. See docs/places.md.
import * as THREE from 'three';
import { View, stamp } from './render.mjs';
import { Walk, inPoly } from './walk.mjs';
import { CALLS, Sound } from './sound.mjs';
import { Marks } from './marks.mjs';

const $ = id => document.getElementById(id), esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const slug = document.body.dataset.place, base = `/places/${slug}/`, Q = new URLSearchParams(location.search);
const touch = matchMedia('(pointer:coarse)').matches, still = matchMedia('(prefers-reduced-motion:reduce)').matches;
const json = async u => { const r = await fetch(stamp(u)); if (!r.ok) throw new Error(`${u}: ${r.status}`); return r.json(); };
const EYE = 1.62;
// The three levels of what a visitor sees. They follow from the kind of evidence, so every place has them.
const LEVEL = { found: { of: ['survives', 'excavated'], name: 'Found', says: 'It still stands, or it was dug up here. Its surface is our copy.', colour: 0xc08a1e }, plausible: { of: ['reconstructed', 'disagree'], name: 'Plausible', says: 'Rebuilt from remains, from texts or from places like it.', colour: 0x2f7f9e }, imagined: { of: ['illustration'], name: 'Imagined', says: 'Our own addition, to show the life that has left no trace.', colour: 0x9a4f9c } };
const levelOf = e => Object.values(LEVEL).find(l => l.of.includes(e.evidence)), level = e => `<span class="chip" style="border-color:#${levelOf(e).colour.toString(16)}">${levelOf(e).name}</span>`;
const fmt = y => y < 0 ? `${-y} BCE` : `${y} CE`;

let painted = true, place, labels, phase, walk, me = { x: 0, y: 0, z: 0 }, yaw = 0, pitch = 0, dirty = true, evidence = false, tour = null, moving = null, loadNo = 0;
const reading = {}, models = {}, byId = {};

// ---------- drawing ----------
const canvas = $('view'); let view;
try { view = new View(canvas, { touch, tier: Q.has('tier') ? +Q.get('tier') : undefined }); } catch (e) { fail('This browser cannot draw 3D here. The list of buildings and sources still works.'); throw e; }
const marks = new Marks(); view.over = (...a) => marks.draw(...a); // lines on the ground round buildings that stood right here
const camera = view.camera, tint = Object.fromEntries(Object.values(LEVEL).map(l => [l.name, new THREE.Color(l.colour).toArray()]));
function look(m) { // how one part is dressed: natural, or by what is known of it
  const e = byId[m.userData.element], bare = !painted || phase.bare || chosen(e.id) === 'bare', o = { paint: bare ? 0 : 1, seeThrough: 1 }; if (!evidence || m.userData.material === 'ground') return o;
  return { ...o, colour: tint[levelOf(e).name], strength: { survives: .55, excavated: .72, reconstructed: .8, disagree: .8, illustration: .8 }[e.evidence], seeThrough: { reconstructed: .5, illustration: .35 }[e.evidence] || 1, hatch: e.evidence === 'disagree' };
}
function dress() { // materials, and which readings are drawn
  const g = models[phase.id]; if (!g) return;
  for (const m of g.userData.parts) { const r = m.userData.reading, l = look(m); m.material = view.skin(m, l); m.visible = !r || chosen(m.userData.element) === r; m.userData.solid = l.seeThrough === 1; }
  walk.set(Object.fromEntries(place.elements.filter(e => e.readings).map(e => [e.id, chosen(e.id)]))); view.stale = dirty = true; view.reset();
}
const chosen = id => reading[id] || byId[id].readings?.[0].id;
async function model(id) {
  if (models[id]) return models[id]; const [g, nav] = await Promise.all([view.model(base, id), json(`${base}walk-${id}.json`)]);
  if (g.userData.parts.some(m => !byId[m.userData.element])) throw new Error('the model and its place file do not match'); g.userData.nav = nav; view.film(base, id, g).then(more => { if (more && phase?.id === id) dress(); }).catch(e => console.warn('The finer pieces did not load; the plain ones stay.', e)); return models[id] = g;
}

// ---------- phases ----------
const phaseFor = y => place.phases.find(p => (p.from === null || y >= p.from) && (p.to === null || y <= p.to));
async function enter(id, keep) {
  const no = ++loadNo, next = place.phases.find(p => p.id === id); stopTour(); seen = -1; $('load').textContent = `Opening ${place.name}, ${next.date}`; $('load').hidden = false;
  let g; try { g = await model(id); } catch (e) { console.error(e); if (no === loadNo) fail('The 3D model did not load. Check your connection and reload the page.'); return; } if (no !== loadNo) return;
  phase = next; calm = 0; view.show(g); view.fine(base, id, g).catch(e => console.warn(e.message)); walk = new Walk(g.userData.nav); dress(); view.grassAt = null; view.height = (x, y) => { if (view.land.bare.some(q => x > q[0] && x < q[1] && y > q[2] && y < q[3]) || walk.near(x, y).floors.some(f => x > f.b[0] - .5 && x < f.b[1] + .5 && y > f.b[2] - .5 && y < f.b[3] + .5)) return null; const c = walk.nav.courts.filter(c => inPoly(c.poly, x, y)); const inside = q => x > q[0] && x < q[1] && y > q[2] && y < q[3]; if (walk.nav.wet.some(inside)) return null; const lawn = walk.nav.lawns.some(inside); return c.length ? [Math.max(...c.map(q => q.z)), false, lawn] : [walk.ground(x, y), !lawn, lawn]; };
  const spot = keep && walk.start(me.x, me.y, me.z + 2); if (spot && spot.z !== null && Math.abs(spot.z - me.z) < 4 && !walk.blocked(spot.x, spot.y, spot.z)) me = spot; else { me = walk.start(...phase.start.at); face(phase.start.look); }
  const lie = (x, y) => { const z = Math.max(walk.ground(x, y), ...walk.nav.courts.filter(c => inPoly(c.poly, x, y)).map(c => c.z)); return walk.floor(x, y, z) ?? z; }; marks.set((place.marks || []).filter(m => m.phases.includes(id)), lie); $('lines').hidden = $('key').hidden = !marks.mesh;
  $('load').hidden = true; $('phase').textContent = `${phase.name}, ${phase.date}`; document.querySelectorAll('#years button').forEach(b => b.setAttribute('aria-pressed', b.dataset.id === id)); $('tour').hidden = !(place.path[id] || []).length; $('paint').hidden = !!phase.bare; list(); finds();
  $('card').hidden = true; if (!$('evid').hidden) showEvidence(); say(`${phase.name}, ${phase.date}. ${phase.text}`); dirty = true; window.__place = { phase: id };
}
function setYear(y) { Q.set('year', y); history.replaceState(null, '', `${location.pathname}?${Q}`); }
// the pitch that looks at height z. On a phone the caption covers the lower part of the picture, so the view tips down to keep its subject above the caption
function tilt(z, d) {
  const r = tour && !$('stop').hidden && $('stop').getBoundingClientRect(), covered = r && r.width > innerWidth * .8 ? 1 - r.top / innerHeight : 0;
  return Math.max(-.8, Math.min(.6, Math.atan2(z - me.z - EYE, d)) - Math.atan(Math.tan(view.camera.fov * Math.PI / 360) * covered) * .55);
}
function face([x, y, z]) { const dx = x - me.x, dy = y - me.y; yaw = Math.atan2(dx, dy); pitch = tilt(z, Math.hypot(dx, dy)); dirty = true; }
const say = t => { $('live').textContent = t; };
function fail(t) { $('intro').hidden = true; $('load').innerHTML = `${esc(t)} <button class="btn" type="button">See the list</button>`; $('load').hidden = false; $('load').querySelector('button').onclick = () => $('about').showModal(); }

// ---------- cards ----------
const src = id => place.sources.find(s => s.id === id), chip = e => `<span class="chip k-${esc(e.label)}">${esc(labels.labels.find(l => l.key === e.label).name)}</span>`;
const picks = e => `<h3>Readings</h3>${e.readings.map(r => `<label class="pick"><input type="radio" name="r-${esc(e.id)}" data-el="${esc(e.id)}" value="${esc(r.id)}"${chosen(e.id) === r.id ? ' checked' : ''}>${esc(r.name)}<br><span class="soft">${esc(r.says)}</span></label>`).join('')}`;
// what the line on the ground says about this part
const stood = e => { const m = (place.marks || []).find(m => m.elements.includes(e.id) && m.phases.includes(phase.id)); return m ? `<p><b>${esc(m.name)}</b> ${m.found ? 'stood in this exact place. The unbroken line on the ground follows its remains. What rises above them is our reconstruction.' : 'stood about here. The broken line shows a place that was worked out, not dug.'}</p>` : (place.guessed || []).includes(e.id) ? '<p><b>An educated guess.</b> There is no line round it, because its exact place and form are our own choice.</p>' : ''; };
function showElement(id) {
  const e = byId[id], L = labels.labels.find(l => l.key === e.label); $('evid').hidden = true; $('card').hidden = false;
  $('card').innerHTML = `<button class="shut" type="button" aria-label="Close">×</button><h2>${esc(e.name)}</h2><p>${level(e)} ${esc(place.evidence_kinds[e.evidence])}</p><p>${esc(e.what)}</p>${stood(e)}
   <p class="soft">${chip(e)} ${esc(e.why || L.meaning)}</p>${e.readings ? picks(e) : ''}<h3>Sources</h3><ul>${e.sources.map(s => `<li>${esc(s.says)} <a href="${esc(src(s.id).url)}" target="_blank" rel="noopener">${esc(src(s.id).cite.split(',').slice(0, 2).join(','))}</a></li>`).join('')}</ul>
   ${e.assumed ? `<h3>Our estimate, not from a source</h3><ul>${e.assumed.map(a => `<li>${esc(a)}</li>`).join('')}</ul>` : ''}`;
  $('card').scrollTop = 0; $('card').querySelector('.shut').onclick = () => { $('card').hidden = true; if (tour) $('stop').hidden = false; }; hide(touch || innerWidth <= 900);
}
const hide = small => { if (small) $('stop').hidden = true; };
function showEvidence() {
  const now = place.elements.filter(e => e.phases[phase.id] !== 'absent');
  $('card').hidden = true; $('evid').hidden = false; $('evid').innerHTML = `<button class="shut" type="button" aria-label="Close">×</button><h2>What is known, and how</h2><p>Tap any part for its sources.</p>${Object.values(LEVEL).map(l => `<p class="level"><span class="sw" style="background:#${l.colour.toString(16)}"></span><b>${l.name}</b> <span class="soft">(${now.filter(e => levelOf(e) === l).length} parts)</span><br>${l.says}</p>`).join('')}
   <p>Solid colour means remains; the paler a part, the more of it is ours. Stripes mark a part that experts still argue about.</p><p class="soft">${esc(place.frame.placement.why)}</p>${now.filter(e => e.readings).map(e => `<h3>${esc(e.name)}</h3>${picks(e).replace('<h3>Readings</h3>', '')}`).join('')}`;
  $('evid').querySelector('.shut').onclick = () => { $('evid').hidden = true; if (tour) $('stop').hidden = false; }; hide(touch || innerWidth <= 900);
}
document.addEventListener('change', e => { const t = e.target; if (t.dataset?.el) { reading[t.dataset.el] = t.value; dress(); } });
function setEvidence(on) { evidence = on; $('evb').setAttribute('aria-pressed', on); dress(); on ? showEvidence() : $('evid').hidden = true; }

// ---------- guided path ----------
// The guide and free walking change places at any time. The guide starts at the beginning the first time from the opening page; after that it
// picks up at the stop nearest to the visitor and carries on in order from there.
let seen = -1;
// The guide speaks if the place has clips and the sound is on. The words then show as captions, and the walk goes on by itself. Otherwise the whole text is on the card.
let clips = null, aloud = true, held = 0, rest = 0, looked = 0;
const speaks = () => !!(clips && aloud && ear?.on), clipOf = i => `${phase.id}-${i}`, clipFile = i => stamp(`${base}guide/${clipOf(i)}.mp3`);
function hearGuide(on) { aloud = on; if (on && !ear?.on) $('ear').click(); if (tour && !tour.strayed) { tour.told = null; stopCard(); } }
function hold() { // held is 0, or 1 + the second to go on from
  const key = clipOf(tour.i); if (held) { const from = held - 1; held = 0; if (from) { tour.told = key; ear.tell(clipFile(tour.i), from); } else tour.told = null; } else held = 1 + (tour.told !== key ? 0 : ear.guide?.ended ? clips[key].seconds : ear.hush()); stopCard();
}
function guideOn(dt) {
  if (!tour || tour.strayed || !speaks()) { if (ear?.guide) ear.hush(); return; } const i = tour.i, c = clips[clipOf(i)], L = place.path[phase.id]; if (!c || held || moving?.pts.length) return;
  if (tour.told !== clipOf(i)) { tour.told = clipOf(i); rest = 0; ear.tell(clipFile(i)); } const now = ear.told, line = c.at.filter(([at]) => at <= now + .1).pop()?.[1] ?? ''; if ($('line') && $('line').textContent !== line) $('line').textContent = line;
  if (ear.guide?.failed) { aloud = false; stopCard(); return; } // no clip: the text takes over
  if (!ear.guide?.ended || still || !L[i + 1] || !$('card').hidden || !$('evid').hidden || !$('menu').hidden) { rest = 0; return; }
  const here = (place.voices || []).some(({ phases, inside: q }) => q && (!phases || phases.includes(phase.id)) && me.x > q[0] && me.x < q[1] && me.y > q[2] && me.y < q[3]); // someone reads aloud in this room: let them finish
  rest = performance.now() - looked < 4000 ? 0 : rest + dt; if (rest > (here ? 17 : 3)) go(i + 1);
}
const far = s => { const [x, y] = s.at, z = walk.start(...s.at).z ?? 0; return Math.hypot(x - me.x, y - me.y) + 3 * Math.abs(z - me.z); };
const nearest = () => place.path[phase.id].reduce((m, s, i, L) => far(s) < far(L[m]) ? i : m, 0);
function startTour() { closeMenu(); $('intro').hidden = true; tour = { i: -1 }; me = walk.start(...phase.start.at); go(0); }
function resume(i = nearest()) { closeMenu(); $('intro').hidden = true; tour = { i }; go(i); }
function stopTour() { tour = moving = null; held = 0; ear?.hush(); $('stop').hidden = true; mode(); }
function mode() { const on = !!tour && !tour.strayed; $('tour').setAttribute('aria-pressed', on); $('tour').textContent = on ? 'Walk freely' : seen < 0 ? 'Guided path' : 'Back to the guide'; }
function go(i) {
  const L = place.path[phase.id]; if (!L[i]) return; const back = i < seen && tour.i >= 0, s = L[i]; tour.i = seen = i; tour.strayed = false; $('card').hidden = $('evid').hidden = true; mode();
  held = 0; ear?.hush(); tour.told = null; stopCard(); if (speaks()) { ear.clip(clipFile(i)); say(s.title); } else say(`${s.title}. ${s.text} ${s.know || ''}`);
  const pts = still || (back && far(s) > 60) ? null : route(i); if (!pts) return arrive(s); let len = 0, p = [me.x, me.y]; for (const q of pts) { len += Math.hypot(q[0] - p[0], q[1] - p[1]); p = q; } moving = { stop: s, pts, speed: Math.max(4, Math.min(11, len / 11)), looked: -9 };
}
function stopCard() {
  const L = place.path[phase.id], i = tour.i, s = L[i], on = speaks(), swap = clips ? `<button class="plain" type="button" data-do="swap">${on ? 'Read instead' : 'Hear the guide'}</button>` : '';
  $('stop').hidden = false; $('stop').className = `sheet js${on ? ' spoken' : ''}`; $('stop').innerHTML = `<h2>${esc(s.title)}</h2>${on ? '<p id="line"></p>' : `<p>${esc(s.text)}</p>${s.know ? `<p class="soft">${esc(s.know)}</p>` : ''}`}
   <div class="row"><button class="btn" type="button" data-go="${i - 1}"${i ? '' : ' disabled'}>Back</button>${on ? `<button class="btn" type="button" data-do="hold" aria-pressed="${!!held}">${held ? 'Go on' : 'Pause'}</button>` : ''}${L[i + 1] ? `<button class="btn main" type="button" data-go="${i + 1}">Next</button>` : '<button class="btn main" type="button" data-go="end">Walk on freely</button>'}<span class="soft">${i + 1} of ${L.length}</span></div>${swap}`;
  $('stop').querySelectorAll('[data-go]').forEach(b => { b.onclick = () => { if (b.dataset.go === 'end') return stopTour(); if (moving?.pts.length) arrive(L[tour.i]); go(+b.dataset.go); }; });
  const swapper = $('stop').querySelector('[data-do=swap]'), holder = $('stop').querySelector('[data-do=hold]'); if (swapper) swapper.onclick = () => { held = 0; hearGuide(!on); }; if (holder) holder.onclick = hold;
}
// A way on foot from where the visitor stands to stop i: straight there, or by the nearest point of the path that can be walked to. Null: there is none.
function route(i) {
  const L = place.path[phase.id], line = L.flatMap((s, n) => [...s.via, s.at].map(at => ({ at, n }))), end = line.findIndex(q => q.at === L[i].at), to = (p, a) => { const q = stride(p, ...a); return Math.hypot(q.x - a[0], q.y - a[1]) < .4 ? q : null; }, d = q => Math.hypot(q.at[0] - me.x, q.at[1] - me.y);
  if (d(line[end]) < 40 && to(me, L[i].at)) return [L[i].at];
  for (const k of line.map((_, k) => k).sort((a, b) => d(line[a]) - d(line[b])).slice(0, 10)) {
    const way = (k <= end ? line.slice(k, end + 1) : line.slice(end, k + 1).reverse()).map(q => q.at); let p = me, len = d(line[k]); for (const [n, a] of way.entries()) { if (n) len += Math.hypot(a[0] - way[n - 1][0], a[1] - way[n - 1][1]); p = len < 420 && to(p, a); if (!p) break; } if (p) return way;
  } return null;
}
// The visitor takes over: the guided walk stops where it is, and waits.
function stray() {
  if (!tour || tour.strayed) return; tour.strayed = true; moving = null; held = 0; ear?.hush(); mode(); $('stop').className = 'sheet js small'; $('stop').innerHTML = '<div class="row"><span>You are walking freely.</span><button class="btn main" type="button">Back to the guide</button><button class="shut" type="button" aria-label="Close">×</button></div>';
  $('stop').querySelector('.main').onclick = () => resume(); $('stop').querySelector('.shut').onclick = stopTour;
}
function arrive(s) { let p = walk.start(...place.path[phase.id][0].at); for (const t of place.path[phase.id]) { for (const [x, y] of [...t.via, t.at]) p = stride(p, x, y); if (t === s) break; } me = p; moving = null; face(s.look); }
function stride(p, x, y) { for (let n = 0; n < 9000; n++) { const d = Math.hypot(x - p.x, y - p.y); if (d < .06) break; const k = Math.min(.25, d) / d, q = walk.move(p, (x - p.x) * k, (y - p.y) * k); if (q === p) break; p = q; } return p; }
const turnTo = (a, k) => { yaw += Math.atan2(Math.sin(a - yaw), Math.cos(a - yaw)) * k; };
function glide(dt) {
  const m = moving, ease = 1 - Math.exp(-dt * 2.6);
  if (performance.now() / 1000 - m.looked < 2.5) { if (!m.pts.length) moving = null; } // the visitor is looking about: walk on, leave the head alone
  else if (!m.pts.length) { const [x, y, z] = m.stop.look, a = Math.atan2(x - me.x, y - me.y), b = tilt(z, Math.hypot(x - me.x, y - me.y)); turnTo(a, ease); pitch += (b - pitch) * ease; if (Math.abs(Math.sin((a - yaw) / 2)) < .004 && Math.abs(b - pitch) < .005) moving = null; }
  if (!m.pts.length) return;
  let left = m.speed * dt; while (left > 0 && m.pts.length) { const [x, y] = m.pts[0], d = Math.hypot(x - me.x, y - me.y); if (d < .06) { m.pts.shift(); continue; } const k = Math.min(.12, left, d), q = walk.move(me, (x - me.x) / d * k, (y - me.y) / d * k); if (q === me) { m.pts.shift(); continue; } me = q; left -= k; }
  if (performance.now() / 1000 - m.looked < 2.5) return; const ahead = m.pts.find(([x, y]) => Math.hypot(x - me.x, y - me.y) > 3.5); if (ahead) turnTo(Math.atan2(ahead[0] - me.x, ahead[1] - me.y), ease); pitch += (.06 - pitch) * ease;
}

// ---------- moving about ----------
const keys = new Set(), fingers = new Map(); let stick = null;
addEventListener('keydown', e => { if (e.ctrlKey || e.metaKey || e.altKey || $('about').open || /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName)) return; if (e.key === 'Escape') { closeMenu(); $('card').hidden = $('evid').hidden = true; return; } if (/^(Key[WASDQE]|Arrow\w+|Shift\w+)$/.test(e.code)) { if (e.code.startsWith('Arrow')) e.preventDefault(); keys.add(e.code); if (!e.code.startsWith('Shift')) stray(); $('intro').hidden = true; } });
addEventListener('keyup', e => keys.delete(e.code)); addEventListener('blur', () => keys.clear());
canvas.addEventListener('pointerdown', e => { canvas.setPointerCapture(e.pointerId); const f = { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, far: false, t: performance.now() }; fingers.set(e.pointerId, f); if (e.pointerType === 'touch' && !stick && e.clientX < innerWidth * .45 && e.clientY > innerHeight * .35) { f.stick = true; stick = { f, dx: 0, dy: 0 }; } });
canvas.addEventListener('pointermove', e => { const f = fingers.get(e.pointerId); if (!f) return; const dx = e.clientX - f.x, dy = e.clientY - f.y; f.x = e.clientX; f.y = e.clientY; if (Math.hypot(f.x - f.x0, f.y - f.y0) > 7) f.far = true; if (!f.far) return; $('intro').hidden = true;
  if (f.stick) { stray(); const a = f.x - f.x0, b = f.y - f.y0, l = Math.max(1, Math.hypot(a, b) / 46); stick.dx = a / l / 46; stick.dy = b / l / 46; $('stick').hidden = false; $('stick').style.left = f.x0 + 'px'; $('stick').style.top = f.y0 + 'px'; $('stick').firstChild.style.transform = `translate(${a / l}px,${b / l}px)`; return; }
  looked = performance.now(); if (moving) moving.looked = looked / 1000; const k = (e.pointerType === 'touch' ? 1.5 : 1) * 1.15 / innerHeight; yaw -= dx * k; pitch = Math.max(-1.3, Math.min(1.3, pitch + dy * k)); dirty = true; });
const up = e => { const f = fingers.get(e.pointerId); fingers.delete(e.pointerId); if (f?.stick) { stick = null; $('stick').hidden = true; } if (f && !f.far && e.type === 'pointerup' && performance.now() - f.t < 600) pick(e.clientX, e.clientY); };
canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
const ray = new THREE.Raycaster(); function pick(x, y) { if (!phase) return; ray.setFromCamera(new THREE.Vector2(x / innerWidth * 2 - 1, 1 - y / innerHeight * 2), camera); const h = ray.intersectObjects(models[phase.id].userData.parts.filter(m => m.visible), false)[0]; h ? showElement(h.object.userData.element) : $('card').hidden = true; }
function step(dt) {
  if (moving) { glide(dt); dirty = true; return; } const K = c => keys.has(c) ? 1 : 0, turn = K('ArrowRight') + K('KeyE') - K('ArrowLeft') - K('KeyQ'); if (turn) { yaw += turn * dt * 1.6; dirty = true; }
  let f = K('KeyW') + K('ArrowUp') - K('KeyS') - K('ArrowDown') - (stick?.dy || 0), s = K('KeyD') - K('KeyA') + (stick?.dx || 0); const l = Math.hypot(f, s); if (l < .08) return; if (l > 1) { f /= l; s /= l; }
  const v = (keys.has('ShiftLeft') || keys.has('ShiftRight') ? 9 : 4.2) * dt, n = Math.ceil(v / .15), dx = (Math.sin(yaw) * f + Math.cos(yaw) * s) * v / n, dy = (Math.cos(yaw) * f - Math.sin(yaw) * s) * v / n; for (let i = 0; i < n; i++) me = walk.move(me, dx, dy); dirty = true;
}
// Guided stops may ask for a longer lens; it eases in on arrival and out again as soon as the visitor moves on.
function lens(dt) { const s = tour && !tour.strayed && !(moving && moving.pts.length) ? place.path[phase.id][tour.i] : null, goal = s?.lens && innerWidth > innerHeight ? s.lens : 1, d = goal - view.zoom; if (Math.abs(d) < .002) return; view.lens(Math.abs(d) < .006 || still ? goal : view.zoom + d * (1 - Math.exp(-dt * 2.2))); dirty = true; }
let last = 0, eye = null, ratio = 1, slow = 0, calm = 0, wide = 0, tall = 0, later = 0;
function draw(busy = false, dt = 1 / 60) { eye = eye === null || Math.abs(me.z - eye) > 2.5 ? me.z : eye + (me.z - eye) * (1 - Math.exp(-dt * 20)); if (Math.abs(me.z - eye) > .004) busy = true; const more = view.draw({ x: me.x, y: me.y, z: eye + EYE, yaw, pitch, moving: busy, dt, ink: evidence ? .8 : 0, time: still ? 7 : performance.now() / 1000 % 3600 }); point(); return busy || more; }
function frame(t) {
  requestAnimationFrame(frame); const gap = t - last, dt = Math.min(.05, gap / 1000); last = t; if (!phase || document.hidden || window.__hold || lost) return; dirty = false; step(dt); lens(dt); const busy = dirty;
  // A slow device gets a slightly softer picture, once or twice, and keeps it. Going back and forth would show as a flash each time.
  if (busy && gap < 250 && ++calm > 90) { slow = slow * .95 + gap * .05; if (slow > 42 && ratio > .56 * top()) { ratio *= .84; slow = 24; calm = 0; size(); } } draw(busy, dt); hear(); guideOn(gap / 1000);
}
const top = () => Math.min(devicePixelRatio || 1, 2);
function size() { wide = innerWidth; tall = innerHeight; view.size(wide, tall, ratio); dirty = true; }
// A phone reports a new size each time its address bar slides: wait until it has settled, and do nothing if nothing changed.
addEventListener('resize', () => { clearTimeout(later); later = setTimeout(() => { if (innerWidth !== wide || innerHeight !== tall) size(); }, innerWidth === wide ? 350 : 60); });
let lost = false; canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); lost = true; }); canvas.addEventListener('webglcontextrestored', () => { lost = false; ratio = Math.max(.5 * top(), ratio * .7); if (phase) size(); }); // short of memory: come back with a smaller picture

// ---------- sound ----------
let ear = null, been = null, since = 0, waited = 0;
let clock = 0;
function hear() { // what is near, ten times a second, by the clock and not by the pictures drawn
  const t = performance.now() / 1000; since = Math.min(1, since + t - clock); clock = t; if (!ear?.on || since < .1) return; const { nav, hot, walkers } = models[phase.id].userData, box = L => L.reduce((m, q) => { const x = Math.max(q[0] - me.x, 0, me.x - q[1]), y = Math.max(q[2] - me.y, 0, me.y - q[3]), d = Math.hypot(x, y); return d < m[0] ? [d, Math.atan2((q[0] + q[1]) / 2 - me.x, (q[2] + q[3]) / 2 - me.y)] : m; }, [1e9, 0]); let flame = [1e9, 0];
  for (let i = 0; i < hot.length; i += 3) { const x = hot[i] - me.x, y = -hot[i + 2] - me.y, d = Math.hypot(x, y, hot[i + 1] - me.z); if (d < flame[0]) flame = [d, Math.atan2(x, y)]; }
  const ears = models[phase.id].userData.ears ||= { trees: models[phase.id].userData.parts.filter(m => m.userData.material === 'bark' && m.userData.M).flatMap(({ userData: { M, all } }) => Array.from({ length: all }, (_, i) => [M[i * 16 + 12], -M[i * 16 + 14]])), beasts: (models[phase.id].userData.props || []).filter(p => p.shape in CALLS).flatMap(p => p.at.map(([x, y]) => ({ kind: p.shape, x, y }))) }, from = (x, y) => ({ d: Math.hypot(x - me.x, y - me.y), bearing: Math.atan2(x - me.x, y - me.y) });
  let tree = [1e9, 0]; for (const [x, y] of ears.trees) if (Math.hypot(x - me.x, y - me.y) < tree[0]) { const t = from(x, y); tree = [t.d, t.bearing]; }
  const voices = (place.voices || []).filter(v => !v.phases || v.phases.includes(phase.id)).map(v => { // `inside`: heard at one strength within a room, and nowhere else
    const q = v.inside, spot = q ? { d: me.x > q[0] && me.x < q[1] && me.y > q[2] && me.y < q[3] ? 0 : v.reach * 2, bearing: yaw } : [].concat(Array.isArray(v.at[0]) ? v.at : [v.at]).map(a => from(...a)).sort((a, b) => a.d - b.d)[0]; return { ...v, file: stamp(base + v.file), ...spot }; });
  const time = performance.now() / 1000 % 3600, walked = been ? Math.min(2, Math.hypot(me.x - been.x, me.y - been.y)) : 0; been = { ...me }; const steps = still ? [] : walkers?.heard(time, me.x, me.y) || []; ear.update({ dt: since, time, open: view.open(me.x, me.y, me.z + 2.4), yaw, walked, ash: view.light?.hours?.[phase.id]?.view?.ash || 0, stone: walk.near(me.x, me.y).floors.some(f => me.x > f.b[0] && me.x < f.b[1] && me.y > f.b[2] && me.y < f.b[3] && Math.abs((f.z ?? me.z) - me.z) < .6), water: box(nav.wet), trees: tree, flame, walkers: steps, beasts: [...ears.beasts.map(b => ({ kind: b.kind, ...from(b.x, b.y) })), ...steps.filter(w => w.hoof)], voices, music: [].concat(place.music || []).map(m => ({ ...m, on: !m.phases || m.phases.includes(phase.id), file: stamp(base + m.file) })) }); since = 0; waited = ear.stuck ? waited + 1 : 0; heard(waited > 12 ? 'The sound is paused. Tap anywhere to start it.' : voices.find(v => v.text && v.d < v.reach * .8)?.text);
}
const heard = (t = '') => { if ($('heard').textContent === t) return; $('heard').textContent = t; $('heard').hidden = !t; }; // what a recorded voice says, and what made it
$('ear').onclick = () => { try { ear ||= new Sound(); } catch { $('ear').textContent = 'No sound here'; $('ear').disabled = true; return; } ear.set(!ear.on); if (!ear.on) heard(); for (const k of ['ear', 'hark']) $(k).setAttribute('aria-pressed', ear.on); $('ear').textContent = ear.on ? 'Sound on' : 'Sound off'; $('hark').textContent = ear.on ? 'Turn sound off' : 'Turn sound on'; if (clips && tour && !tour.strayed) stopCard(); };
$('hark').onclick = () => $('ear').click();
document.addEventListener('visibilitychange', () => { if (ear?.on) document.hidden ? ear.c.suspend() : ear.wake(); });
for (const k of ['pointerup', 'touchend', 'click', 'keydown']) document.addEventListener(k, () => ear?.wake(), true);

// ---------- the menu ----------
function closeMenu() { $('menu').hidden = true; $('more').setAttribute('aria-expanded', false); }
$('more').onclick = () => { const on = $('menu').hidden; $('menu').hidden = !on; $('more').setAttribute('aria-expanded', on); if (on) { $('intro').hidden = $('card').hidden = $('evid').hidden = true; $('menu').scrollTop = 0; const n = (place.path[phase.id] || []).length ? nearest() : -1; $('goto').querySelectorAll('button').forEach((b, i) => { b.toggleAttribute('aria-current', i === n); }); } };
$('menu').querySelector('.shut').onclick = closeMenu;
// where this moment belongs in Chronoglobe: its place, its people and who ruled
function ties() { const { lat, lng } = place.frame.origin, r = phase.rulers || []; return `${place.civilization ? `${esc(place.civilization)}. ` : ''}${Math.abs(lat).toFixed(2)}° ${lat < 0 ? 'S' : 'N'}, ${Math.abs(lng).toFixed(2)}° ${lng < 0 ? 'W' : 'E'}.${r.map(q => ` ${esc(q.title)}: <a href="${esc(q.url)}" target="_blank" rel="noopener">${esc(q.name)}</a>, ${q.start < 0 ? -q.start : q.start} to ${fmt(q.end)}.`).join('')} <a href="/?${new URLSearchParams({ year: phase.year, lat, lng, alt: 1.2, site: place.site })}">See the world in ${fmt(phase.year)}</a>`; }
function list() { const L = place.path[phase.id] || []; $('ties').innerHTML = ties(); $('goto').innerHTML = L.length ? `<h3>Go to</h3>${L.map((s, i) => `<button type="button" data-i="${i}">${esc(s.title)}</button>`).join('')}` : ''; $('goto').querySelectorAll('button').forEach(b => { b.onclick = () => { closeMenu(); tour = { i: -1 }; const i = +b.dataset.i; arrive(place.path[phase.id][i]); go(i); }; }); }
$('paint').onclick = () => { painted = !painted; $('paint').setAttribute('aria-pressed', painted); dress(); };

// ---------- finds: marks in the scene that open a museum piece or a text ----------
let spots = [];
function finds() {
  $('finds').replaceChildren(); spots = (place.finds || []).filter(f => f.phases.includes(phase.id)).map(f => { const b = document.createElement('button'); b.type = 'button'; b.hidden = true; b.className = f.kind === 'text' ? 'find text' : 'find'; b.setAttribute('aria-label', f.name); b.innerHTML = `<i></i><span>${esc(f.name)}</span>`; b.onclick = () => showFind(f); $('finds').append(b); return { f, b, at: new THREE.Vector3(f.at[0], f.at[2], -f.at[1]) }; });
}
const seat = new THREE.Vector3();
function point() { // where each mark falls on the screen; seen only from the side it faces, within its reach
  for (const { f, b, at } of spots) { const dx = me.x - f.at[0], dy = me.y - f.at[1], d = Math.hypot(dx, dy); let on = d < (f.reach || 26) && dx * f.face[0] + dy * f.face[1] > .12 * d; if (on) { seat.copy(at).project(camera); on = seat.z < 1 && Math.abs(seat.x) < 1.05 && Math.abs(seat.y) < 1.05; } if (b.hidden === on) b.hidden = !on; if (on) { b.style.transform = `translate(${((seat.x + 1) / 2 * innerWidth).toFixed(1)}px,${((1 - seat.y) / 2 * innerHeight).toFixed(1)}px)`; b.classList.toggle('near', d < 11); } }
}
function showFind(f) {
  const m = f.museum; $('evid').hidden = true; $('card').hidden = false; closeMenu(); $('card').innerHTML = `<button class="shut" type="button" aria-label="Close">×</button><h2>${esc(f.name)}</h2>${m?.image ? `<a class="photo" href="${esc(m.url)}" target="_blank" rel="noopener"><img src="${esc(m.image)}" alt="${esc(m.alt)}" referrerpolicy="no-referrer"></a>` : ''}
   ${m ? `<p class="soft">${esc(m.what)}, ${esc(m.date)}. ${esc(m.holder)}, ${esc(m.number)}. ${esc(m.credit)}. ${esc(m.rights)}</p>` : ''}${f.lines ? `<div class="lines">${f.lines.map(([a, b]) => `<p><i lang="${esc(f.lang || 'peo-Latn')}">${esc(a)}</i><br>${esc(b)}</p>`).join('')}</div>` : ''}${f.text.map(t => `<p>${esc(t)}</p>`).join('')}
   ${m ? `<p><a href="${esc(m.url)}" target="_blank" rel="noopener">See it at the museum</a></p>` : ''}<h3>Sources</h3><ul>${f.sources.map(s => `<li>${esc(s.says)} <a href="${esc(src(s.id).url)}" target="_blank" rel="noopener">${esc(src(s.id).cite.split(',').slice(0, 2).join(','))}</a></li>`).join('')}</ul>`;
  const img = $('card').querySelector('img'); if (img) img.onerror = () => { img.closest('a').replaceWith(Object.assign(document.createElement('p'), { className: 'soft', textContent: 'The museum’s photo did not load here. Use the link below to see it.' })); };
  $('card').scrollTop = 0; $('card').querySelector('.shut').onclick = () => { $('card').hidden = true; if (tour) $('stop').hidden = false; }; hide(touch || innerWidth <= 900);
}

// ---------- start ----------
[place, labels] = await Promise.all([json(base + 'place.json'), json('/data/labels.json')]).catch(e => { fail('The place file did not load. Check your connection and reload the page.'); throw e; });
for (const e of place.elements) byId[e.id] = e;
if (place.guide) { clips = await json(base + 'guide/guide.json').catch(() => null); if (clips) { $('guide').textContent = 'Walk with the guide'; $('says').hidden = false; $('says').textContent = `The guide speaks and leads the way. You can pause, read instead, or walk off at any time. ${place.guide.credit}`; } }
try { await view.load(base); ratio = top(); size(); } catch (e) { fail('The 3D model did not load. Check your connection and reload the page.'); throw e; }
const back = (Q.get('from') || '').split(',').map(Number), O = place.frame.origin, first = parseInt(Q.get('year')) || place.phases.find(p => p.id === 'complete')?.year || place.phases[0].year;
const [lat, lng, alt, gy] = back.length === 4 && back.every(Number.isFinite) ? back : [O.lat, O.lng, 1.2, first]; $('back').href = '/?' + new URLSearchParams({ year: gy, lat, lng, alt, site: place.site });
$('years').innerHTML = place.phases.map(p => `<button type="button" data-id="${esc(p.id)}" aria-pressed="false">${esc(p.date)}</button>`).join(''); $('years').querySelectorAll('button').forEach(b => { b.onclick = () => { closeMenu(); const p = place.phases.find(q => q.id === b.dataset.id); setYear(p.year); enter(p.id, true); }; });
$('tour').onclick = () => tour && !tour.strayed ? stopTour() : seen < 0 && far({ at: phase.start.at }) < 12 ? startTour() : resume(); $('evb').onclick = () => { closeMenu(); setEvidence(!evidence); }; $('lines').onclick = () => { marks.show = 1 - marks.show; $('lines').setAttribute('aria-pressed', !!marks.show); view.reset(); dirty = true; }; $('info').onclick = () => closeMenu() || $('about').showModal(); $('free').onclick = () => { $('intro').hidden = true; canvas.focus(); }; $('guide').onclick = () => { if (clips && aloud && !ear?.on) $('ear').click(); startTour(); }; $('about').querySelector('.close').onclick = () => $('about').close();
$('guide').disabled = $('free').disabled = true; const film = (place.stories || []).find(s => s.phase === phaseFor(first).id && /^(https:\/\/|\/)/.test(s.url || '')); if (film) $('intro').querySelector('.row').insertAdjacentHTML('beforeend', `<a class="btn" href="${esc(film.url)}">Watch the story</a>`);
await enter(phaseFor(first).id); if (phase) { $('when').textContent = `${phase.date[0].toUpperCase()}${phase.date.slice(1)}: ${phase.text}${first - phase.year > 300 ? ` This is not how the ruins look in ${fmt(first)}.` : ''}`; $('guide').hidden = !(place.path[phase.id] || []).length; $('guide').disabled = $('free').disabled = false; $('intro').hidden = false; requestAnimationFrame(frame); }
// For checks: hold the clock, stand somewhere, look somewhere, draw n frames of the finish.
const shot = n => { view.expo = 0; view.reset(); eye = null; for (let i = 0; i < n; i++) draw(); return { ...me, calls: view.calls, triangles: view.tris, exposure: view.expo }; };
window.__me = () => ({ ...me, yaw, pitch, tour: tour && { ...tour }, moving: !!moving, ratio, expo: view.expo }); window.__tick = (dt, { walk: k = 0, yaw: a = 0 }) => { yaw += a; if (k) me = walk.move(me, Math.sin(yaw) * k, Math.cos(yaw) * k); return draw(!!(k || a), dt); }; window.__put = (x, y) => { me = walk.start(x, y); }; window.__stand = (x, y, at, hide, n = 1, z, k = 1) => { view.lens(k); me = walk.start(x, y, z); face(at); moving = null; if (hide) $('intro').hidden = true; return shot(n); }; window.__go = (i, n = 1) => { if (!tour) { $('intro').hidden = true; tour = { i: -1 }; } go(i); arrive(place.path[phase.id][i]); seen = i; view.lens(place.path[phase.id][i].lens || 1); return shot(n); };
