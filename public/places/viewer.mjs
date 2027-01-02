// The 3D place viewer: walk freely or follow the path, tap anything for its source and label. See docs/places.md.
import * as THREE from 'three';
import { View, stamp } from './render.mjs';
import { Walk, inPoly, crews } from './walk.mjs';
import { Sound } from './sound.mjs';
import { Marks } from './marks.mjs';

const $ = id => document.getElementById(id), esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const slug = document.body.dataset.place, base = `/places/${slug}/`, Q = new URLSearchParams(location.search);
const touch = matchMedia('(pointer:coarse)').matches, still = matchMedia('(prefers-reduced-motion:reduce)').matches;
const json = async u => { const r = await fetch(stamp(u)); if (!r.ok) throw new Error(`${u}: ${r.status}`); return r.json(); };
const EYE = 1.62;
const LABEL = { confirmed: 0xb8861f, debated: 0xc25a35, 'unconfirmed-lead': 0x7a68bd, unchecked: 0x7d8794, retracted: 0x8d8d8d };
const fmt = y => y < 0 ? `${-y} BCE` : `${y} CE`;

let painted = true, place, labels, phase, walk, me = { x: 0, y: 0, z: 0 }, yaw = 0, pitch = 0, dirty = true, evidence = false, tour = null, moving = null, loadNo = 0;
const reading = {}, models = {}, byId = {};

// ---------- drawing ----------
const canvas = $('view'); let view;
// A visit on a phone that ended without a goodbye was most likely closed for want of memory: for a week the picture is then made in a lighter way. The note stays on this device.
const mark = (k, v) => { try { return v === undefined ? +localStorage[k] || 0 : v ? localStorage[k] = v : localStorage.removeItem(k); } catch { return 0; } };
if (touch && Date.now() - mark('cg_open') < 36e5) mark('cg_light', Date.now()); const weak = touch && Date.now() - mark('cg_light') < 6048e5;
if (touch) { const on = () => mark('cg_open', document.hidden ? 0 : Date.now()); on(); document.addEventListener('visibilitychange', on); addEventListener('pagehide', () => mark('cg_open', 0)); }
try { view = new View(canvas, { touch, tier: Q.has('tier') ? +Q.get('tier') : weak ? 0 : undefined }); } catch (e) { fail('This browser cannot draw 3D here. The list of buildings and sources still works.'); throw e; }
const marks = new Marks(); view.over = (...a) => { if (fly) { marks.show = 1; return marks.draw(...a, true); } marks.show = still ? 1 : Math.min(1, (performance.now() - landed) / 500); marks.draw(...a); }; // lines on the ground round buildings that stood right here
const camera = view.camera, tint = Object.fromEntries(Object.entries(LABEL).map(([k, v]) => [k, new THREE.Color(v).toArray()]));
function look(m) { // how one part is dressed: natural, or by what is known of it
  const e = byId[m.userData.element], bare = !painted || phase.bare || chosen(e.id) === 'bare' || !!e.bare?.includes(m.userData.material), o = { paint: bare ? 0 : 1, seeThrough: 1, ...(m.userData.folk ? { folk: m.userData.folk.name } : {}) }; if (!evidence || m.userData.material === 'ground') return o;
  return { ...o, colour: tint[e.label], strength: { survives: .55, excavated: .72, reconstructed: .8, disagree: .8, illustration: .8 }[e.evidence], seeThrough: { reconstructed: .5, illustration: .35 }[e.evidence] || 1, hatch: e.evidence === 'disagree' };
}
function dress() { // materials, and which readings are drawn
  const g = models[phase.id]; if (!g) return;
  const gone = place.elements.flatMap(e => e.readings?.find(r => r.id === chosen(e.id))?.unroof || []);
  for (const m of g.userData.parts) { const r = m.userData.reading, l = look(m); if (m.userData.material === 'ground') { m.userData.traced ??= m.userData.fine; m.userData.fine = m.userData.traced && !gone.length; } /* the ground's own stored light still knows the building */ m.material = view.skin(m, l); m.visible = (!m.userData.afar || !!g.userData.wide) && (!r || chosen(m.userData.element) === r) && !(m.userData.piece && !m.userData.piece.paint ? l.paint && !m.userData.plain : m.userData.twin && (m.userData.gone || !l.paint)); /* the finest carving is bare stone; in colour our own painted statue stands there; a plain wall (plain) is the same in both */ m.userData.solid = l.seeThrough === 1; }
  { const u = g.userData, stands = (el, r) => !r || chosen(el) === r; if (u.nav?.smoke) { u.smokes ||= u.nav.smoke; if (u.smokes.some(q => q[5])) u.nav.smoke = u.smokes.filter(q => stands(q[5], q[6])); } view.unroof(g, gone); } // smoke and stored light go with the reading
  walk.set(Object.fromEntries(place.elements.filter(e => e.readings || e.follows).map(e => [e.id, chosen(e.id)]))); view.stale = dirty = true; view.reset();
}
const chosen = id => byId[id].follows ? chosen(byId[id].follows) : reading[id] || byId[id].readings?.[0].id; // `follows`: it stands and goes with another element
async function model(id) {
  if (models[id]) return models[id]; const [g, nav] = await Promise.all([view.model(base, id), json(`${base}walk-${id}.json`)]);
  if (g.userData.parts.some(m => !byId[m.userData.element])) throw new Error('the model and its place file do not match'); g.userData.nav = nav; g.userData.crews = crews(place, id, nav); return models[id] = g;
}

// ---------- phases ----------
const phaseFor = y => place.phases.find(p => (p.from === null || y >= p.from) && (p.to === null || y <= p.to));
const stopsOf = p => (place.path[p.id] || []).filter(s => !s.brief).length, main = () => place.phases.find(p => p.id === 'complete') || place.phases.find(p => p.onward), told = () => main() || place.phases.reduce((a, p) => stopsOf(p) > stopsOf(a) ? p : a); // main: the time the place opens at (the same rule as in places3d.py), also when its guide begins in an earlier one; told: that time, or the one with the fullest guided path
// Where a visit begins: the time of the year asked for. Has it no guided path, or is the place long left by then, the visit begins at the time with the fullest path, unless the year is exactly that time's own (picked on the time line).
// `opens` in place.json names one time at which every visit begins, whatever the year asked for, with the same exception.
const opening = y => { const p = phaseFor(y), best = place.phases.find(q => q.id === place.opens); return y === p.year || !best && stopsOf(p) && p.to !== null ? p : best || told(); };
const named = p => p.name.toLowerCase() === p.date.toLowerCase() ? p.name : `${p.name}, ${p.date}`;
// Standing still while the date changes: the last picture of the old time stays, and melts into the new one.
function lastSight() { draw(); const c = document.createElement('canvas'), k = Math.min(1, 1600 / canvas.width); c.width = canvas.width * k; c.height = canvas.height * k; c.getContext('2d').drawImage(canvas, 0, 0, c.width, c.height); c.className = 'was js'; c.setAttribute('aria-hidden', 'true'); canvas.after(c); return c; }
function aside(t) { const p = document.createElement('p'); p.className = 'aside js'; p.setAttribute('role', 'status'); p.textContent = t; document.querySelectorAll('.aside').forEach(q => q.remove()); document.body.append(p); setTimeout(() => p.remove(), 7000); }
async function enter(id, keep) {
  const no = ++loadNo, next = place.phases.find(p => p.id === id); document.querySelectorAll('.was').forEach(q => q.remove()); const old = keep && place.stay && phase && next !== phase && !fly && !still ? lastSight() : null; stopTour(); seen = -1; land(); $('load').textContent = `Opening ${place.name}, ${next.date}`; $('load').hidden = false;
  let g; try { if (touch && view.group && !models[id]) { await view.ready(base, id); if (no !== loadNo) { old?.remove(); return; } view.leave(); for (const k of Object.keys(models)) { view.free(models[k]); delete models[k]; } } /* a phone has no room for two times at once: the next one is fetched, the last one let go, and only then the next one is unpacked */ g = await model(id); } catch (e) { console.error(e); old?.remove(); if (no === loadNo) fail('The 3D model did not load. Check your connection and reload the page.'); return; } if (no !== loadNo) { old?.remove(); return; } seen = -1; if (tour) stopTour(); /* a stop picked while this was loading belonged to the time before */
  phase = next; calm = 0; view.dressed = () => models[phase.id] === view.group && dress(); view.show(g); view.fine(base, id, g).catch(e => console.warn(e.message)); walk = new Walk(g.userData.nav); view.sight = (...a) => walk.sight(...a); dress(); view.grassAt = null; view.height = (x, y) => { const k = walk.nav.mask, i = k && Math.round((x - k.x0) / k.step), j = k && Math.round((y - k.y0) / k.step); if (k?.rows[j] && parseInt(k.rows[j][i >> 2] || '0', 16) >> (i & 3) & 1) return null; if (view.land.bare.some(q => x > q[0] && x < q[1] && y > q[2] && y < q[3]) || walk.near(x, y).floors.some(f => x > f.b[0] - .5 && x < f.b[1] + .5 && y > f.b[2] - .5 && y < f.b[3] + .5)) return null; const c = walk.nav.courts.filter(c => inPoly(c.poly, x, y)); const inside = q => x > q[0] && x < q[1] && y > q[2] && y < q[3]; if (walk.nav.wet.some(inside)) return null; const lawn = walk.nav.lawns.some(inside); return c.length ? [Math.max(...c.map(q => q.z)), false, lawn] : [walk.ground(x, y), !lawn, lawn]; };
  walk.home = phase.start.at; const was = { ...me }, spot = keep && walk.kept(me, [phase.start.at, ...(place.path[id] || []).map(s => s.at)], !!place.stay); if (spot) me = spot; else { me = walk.start(...phase.start.at); face(phase.start.look); }
  const lie = (x, y) => { const z = Math.max(walk.ground(x, y), ...walk.nav.courts.filter(c => inPoly(c.poly, x, y)).map(c => c.z)); return walk.floor(x, y, z) ?? z; }; marks.glow = view.nature ? .35 : 1; marks.sea = walk.nav.deep ? -1e9 : view.nature?.set.sea; /* water that lies below a line in the air never hides it, and where one may dive no water does */ marks.set((place.marks || []).filter(m => m.phases.includes(id)), lie); $('lines').hidden = $('key').hidden = !marks.mesh;
  $('load').hidden = true; $('phase').textContent = named(phase); document.querySelectorAll('#years .tile').forEach(b => b.setAttribute('aria-pressed', b.dataset.id === id)); $('years').now(); $('tour').hidden = !stopsOf(told()); $('paint').hidden = !!phase.bare; list(); finds();
  $('card').hidden = true; if (!$('evid').hidden) showEvidence(); say(`${named(phase)}. ${phase.text}`); dirty = true; window.__place = { phase: id };
  if (keep && place.stay) aside(spot ? `${Math.hypot(spot.x - was.x, spot.y - was.y) < 1.5 ? 'You are standing on the same spot' : 'You are standing a few steps from the same spot'}. It is ${phase.date === 'today' ? 'today' : phase.date.replace(/ in (?=\d)/, ' in the year ')}.` : 'Nobody could stand there at this date, so you are at its entrance.'); if (old) { if (spot) requestAnimationFrame(() => requestAnimationFrame(() => { old.classList.add('gone'); setTimeout(() => old.remove(), 2600); })); else old.remove(); }
  { const g = models[id]; delete models[id]; models[id] = g; for (const k of Object.keys(models).slice(0, touch ? -1 : -2)) { view.free(models[k]); delete models[k]; } } // the times last seen: one on a phone, two on a computer. A phone that runs out of memory closes the page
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
const stood = e => { const m = (place.marks || []).find(m => m.elements.includes(e.id) && m.phases.includes(phase.id)); return m?.gone ? `<p><b>${esc(m.name)}</b> ${/s$/.test(m.name) ? 'are' : 'is'} drawn in lines of light, because nothing of it can be seen here.</p>` : m?.to_come ? `<p><b>${esc(m.name)}</b> is drawn in lines of light where it was built later. Its remains stand there today.</p>` : m ? `<p><b>${esc(m.name)}</b> ${m.found ? 'stood in this exact place. The unbroken line on the ground follows its remains. What rises above them is our reconstruction.' : 'stood about here. The broken line shows a place that was worked out, not dug.'}</p>` : (place.guessed || []).includes(e.id) ? '<p><b>An educated guess.</b> There is no line round it, because its exact place and form are our own choice.</p>' : ''; };
function showElement(id) {
  const e = byId[id], L = labels.labels.find(l => l.key === e.label); $('evid').hidden = true; $('card').hidden = false;
  $('card').innerHTML = `<button class="shut" type="button" aria-label="Close">×</button><h2>${esc(e.name)}</h2><p>${chip(e)} ${esc(place.evidence_kinds[e.evidence])}</p><p>${esc(e.what)}</p>${stood(e)}
   <p class="soft">${esc(e.why || L.meaning)}</p>${e.readings ? picks(e) : e.follows ? picks(byId[e.follows]) : ''}<h3>Sources</h3><ul>${e.sources.map(s => `<li>${esc(s.says)} ${linkTo(s)}</li>`).join('')}</ul>
   ${e.assumed ? `<h3>Our estimate, not from a source</h3><ul>${e.assumed.map(a => `<li>${esc(a)}</li>`).join('')}</ul>` : ''}`;
  $('card').scrollTop = 0; $('card').querySelector('.shut').onclick = () => { $('card').hidden = true; if (tour) $('stop').hidden = false; }; hide(touch || innerWidth <= 900);
}
const hide = small => { if (small) $('stop').hidden = true; };
function showEvidence() {
  const now = place.elements.filter(e => e.phases[phase.id] !== 'absent'), how = { survives: 'Solid, close to its natural colour', excavated: 'Solid, tinted', reconstructed: 'Pale and see-through', disagree: 'Striped', illustration: 'Faint' };
  $('card').hidden = true; $('evid').hidden = false; $('evid').innerHTML = `<button class="shut" type="button" aria-label="Close">×</button><h2>What is known, and how</h2><p>Colour shows how sure we are: how well the sources were checked, and whether specialists agree. How solid a part looks shows what it rests on, as listed below. Tap any part for its sources.</p>${['confirmed', 'debated', 'unconfirmed-lead', 'unchecked'].map(k => `<div><span class="sw" style="background:#${LABEL[k].toString(16)}"></span>${esc(labels.labels.find(l => l.key === k).name)} <span class="soft">(${now.filter(e => e.label === k).length})</span></div>`).join('')}
   <h3>How it looks</h3><ul>${Object.entries(how).map(([k, t]) => `<li>${esc(place.evidence_kinds[k])}: ${t.toLowerCase()}</li>`).join('')}</ul><p class="soft">${esc(place.frame.placement.why)}</p>${now.filter(e => e.readings).map(e => `<h3>${esc(e.name)}</h3>${picks(e).replace('<h3>Readings</h3>', '')}`).join('')}`;
  $('evid').querySelector('.shut').onclick = () => { $('evid').hidden = true; if (tour) $('stop').hidden = false; }; hide(touch || innerWidth <= 900);
}
document.addEventListener('change', e => { const t = e.target; if (t.dataset?.el) { reading[t.dataset.el] = t.value; dress(); } });
function linkTo(s) { const q = src(s.id), t = esc(q.cite.split(',').slice(0, 2).join(',')); return q.url ? `<a href="${esc(q.url)}" target="_blank" rel="noopener">${t}</a>` : t; }
function setEvidence(on) { evidence = on; $('evb').setAttribute('aria-pressed', on); dress(); on ? showEvidence() : $('evid').hidden = true; }

// ---------- guided path ----------
// The guide and free walking change places at any time. At every time the guide starts at its first stop, wherever the
// visitor stands; once begun, it picks up at the stop nearest to the visitor and carries on in order from there. After its end it starts anew.
let seen = -1; // the last stop seen at this time; -1: not begun, or told to the end
// The guide speaks if the place has clips and the sound is on. On the guided path the words then show as captions; a road's cards keep their whole text.
const kept = (k, v) => { try { if (v === undefined) return localStorage[k]; v === null ? localStorage.removeItem(k) : localStorage[k] = v; } catch { /* private window: it lasts for this visit */ } }; // small notes on this device only: listening or reading, and the last stop seen
let clips = null, aloud = !kept('cg_read'), held = 0, rest = 0, looked = -9e3;
const greeted = new Set(); // a road's meeting place says its words once, not on every return
const speaks = () => !!(clips && aloud && ear?.on), clipFile = key => stamp(`${base}guide/${key}.mp3`);
const voiced = (key, card) => { if (tour.clip !== key) { held = 0; ear?.hush(); tour.told = key?.endsWith('-hub') && greeted.has(key) ? key : null; tour.clip = key; if (speaks() && clips[key]) ear.clip(clipFile(key)); } tour.card = card; }; // what the card on show says, and how to draw it again
const again = () => { if (tour && !tour.strayed) tour.card?.(); };
function hearGuide(on) { aloud = on; kept('cg_read', on ? null : 1); held = 0; if (tour) tour.told = null; ear?.hush(); if (on && !ear?.on) $('ear').click(); again(); }
function hold() { // held is 0, or 1 + the second to go on from
  const key = tour.clip; if (held) { const from = held - 1; held = 0; if (from) { tour.told = key; ear.tell(clipFile(key), from); } else tour.told = null; } else held = 1 + (tour.told !== key ? 0 : ear.guide?.ended ? clips[key].seconds : ear.hush()); again();
}
// Three ways to follow: listen (the words pass by as captions), read (the whole text), look (one line with the title; the voice goes on, the picture is free).
let slim = false; const way = () => slim ? 'look' : speaks() ? 'listen' : 'read';
const voiceRow = () => `<div class="voice"><span class="ways" role="group" aria-label="How to follow the guide">${[['listen', 'Listen'], ['read', 'Read'], ['look', 'Look']].filter(([k]) => clips || k !== 'listen').map(([k, n]) => `<button type="button" data-way="${k}" aria-pressed="${way() === k}"${k === 'look' ? ' title="Hide the text and keep the picture"' : ''}>${n}</button>`).join('')}</span>${clips && speaks() ? `<button class="plain" type="button" data-do="hold" aria-pressed="${!!held}">${held ? 'Go on' : 'Pause'}</button>` : ''}<button class="plain bare" type="button" data-do="veil">Hide everything</button>${tour.from ? `<button class="plain home" type="button" data-do="home">Back to “${esc(place.path[tour.from.phase][tour.from.i].title)}”</button>` : ''}</div>`;
function follow(k) { const was = slim, on = speaks(); slim = k === 'look'; if (k !== 'look' && clips && on !== (k === 'listen')) hearGuide(k === 'listen'); else again(); $('stop').querySelector(`[data-way=${k}]`)?.focus({ preventScroll: true }); if (was !== slim) facing(); }
function facing() { const s = tour && !tour.strayed && trail()[tour.i]; if (s && !moving) moving = { stop: { look: tour.show?.look || s.look }, pts: [], looked: -9 }; } // the caption has another height now: look at the same thing again
function voiceKeys() { const stop = $('stop').querySelector('[data-do=hold]'); $('stop').querySelectorAll('[data-way]').forEach(b => { b.onclick = () => follow(b.dataset.way); }); if (stop) stop.onclick = hold; for (const [k, f] of [['veil', () => quiet(true)], ['home', goHome], ['skip', () => { land(); arrive(trail()[tour.i]); }], ['soar', () => { const s = soarOf(); fly?.up ? fly.up = false : s && soar(s); again(); }]]) { const b = $('stop').querySelector(`[data-do=${k}]`); if (b) b.onclick = f; } $('stop').querySelectorAll('[data-tale]').forEach(b => { b.onclick = () => takeRoad(place.roads.find(r => r.id === b.dataset.tale), true); }); $('stop').querySelectorAll('[data-find]').forEach(b => { b.onclick = () => showFind(place.finds.find(f => f.id === b.dataset.find)); }); }
// The picture alone, for a sunset or a painted wall: every sheet steps aside, and one small button brings them back.
function quiet(on) { document.body.classList.toggle('quiet', on); $('unveil').hidden = !on; if (on) $('unveil').focus({ preventScroll: true }); else $('stop').querySelector('[data-do=veil]')?.focus({ preventScroll: true }); facing(); }
$('unveil').onclick = () => quiet(false);
const piece = id => { const f = place.finds.find(f => f.id === id), m = f.museum; return `<button class="shown" type="button" data-find="${esc(id)}">${m ? `<img src="${esc(m.image)}" alt="${esc(m.alt)}" referrerpolicy="no-referrer" onerror="this.remove()">` : ''}<span>${esc(f.name)}<br><span class="soft">${m ? esc(m.holder) : 'Tap to read it'}</span></span></button>`; };
function showing(s) { // the guide turns to what it speaks of, and holds up the real piece
  tour.show = s; for (const { f, b } of spots) b.classList.toggle('told', !!s && f.id === s.find); if (!s) return; if ($('piece') && s.find && $('piece').dataset.of !== s.find) { $('piece').dataset.of = s.find; $('piece').innerHTML = piece(s.find); voiceKeys(); }
  if (s.from) return soar(s); if (fly?.soar) fly.up = false;
  if (s.look && performance.now() - looked > 4000) moving = { stop: { look: s.look }, pts: [], looked: -9 };
}
function guideOn(dt) {
  if (!tour || tour.strayed || !speaks()) { if (ear?.guide) ear.hush(); return; } const key = tour.clip, c = clips[key], L = trail(), i = tour.i; if (!c || held || tour.away) return;
  if (tour.told !== key) { tour.told = key; greeted.add(key); rest = 0; ear.tell(clipFile(key)); } const now = ear.told, line = c.at.filter(([at]) => at <= now + .1).pop()?.[1] ?? '';
  if (tour.line !== line) { tour.line = line; const s = !tour.road && L[i].shows?.find(s => line.startsWith(s.on)); if (s) showing(s); } if ($('line') && $('line').textContent !== line) $('line').textContent = line;
  if (ear.guide?.failed) { aloud = false; again(); return; } // no clip: the text takes over
  if (!ear.guide?.ended || still || !(L[i + 1] || dated() || leadsOn()) || document.querySelector('dialog[open]') || !$('card').hidden || !$('evid').hidden || !$('menu').hidden) { rest = 0; return; }
  const here = (place.voices || []).some(({ phases, inside: q }) => q && (!phases || phases.includes(phase.id)) && me.x > q[0] && me.x < q[1] && me.y > q[2] && me.y < q[3]); // someone reads aloud in this room: let them finish
  rest = performance.now() - looked < 4000 ? 0 : rest + dt; if (rest > (here ? 17 : 3.5)) L[i + 1] ? go(i + 1) : onward();
}
const trail = () => tour?.list || place.path[phase.id]; // the stops being followed: the guide's, or those of a road
const far = s => { const [x, y] = s.at, z = (stopPhase(s) === phase.id ? levels().get(s)?.z : null) ?? walk.start(...s.at).z ?? 0; return Math.hypot(x - me.x, y - me.y) + 3 * Math.abs(z - me.z); };
const nearest = () => place.path[phase.id].reduce((m, s, i, L) => far(s) < far(L[m]) ? i : m, 0);
// The guide leads through every time of a place, in one of two orders. The story: the time the place is known for first, then back to what came before it,
// then forward to what came after (`story` in place.json sets another order). Or, from "Start from the beginning", all of them by date.
let byDate = false; const toldTimes = new Set(); // the times whose last stop has been reached
const story = () => { const L = place.phases, a = L.find(p => p.id === place.opens) || told(); return place.story ? place.story.map(id => L.find(p => p.id === id)) : [a, ...L.filter(p => p !== a)]; };
const order = () => byDate ? place.phases : story();
const following = () => { const L = order(); if (byDate) return L[L.indexOf(phase) + 1];
  const Q = toldTimes.has(L[0].id) ? L : place.phases, n = Q.indexOf(phase); return [...Q.slice(n + 1), ...Q.slice(0, n)].find(p => !toldTimes.has(p.id)); }; // forward first. A story begun at another time goes on by date from there, and comes back in the end to the times it has not told
const leadsOn = () => tour?.road || !stopsOf(told()) ? undefined : following();
const when = p => p.to === null && /^today/.test(p.date) ? 'today' : (/^(about|before about|c\.|400s)/.test(p.date) ? 'about ' : '') + (/\d+ BCE/.exec(p.date)?.[0] || (p.year < 1000 ? fmt(p.year) : p.year)); // the date as the place tells it: two scenes of one day have years of their own
function invites(p) { // what the last button says: where the guide goes next
  if (phase.onward?.to === p.id) return phase.onward.say; const what = p.invite || p.name[0].toLowerCase() + p.name.slice(1), gap = p.year - phase.year;
  return Math.abs(gap) < 2 ? `Go on to ${what}` : `Go ${gap < 0 ? 'back' : 'on'} to ${when(p)}: ${what}`;
}
// After its last walk a place may have a dated record and a page about today (`record` in place.json, record.mjs): offered once at the last stop of that time, and always in the row of dates.
let wasRead = false, pages = null; const dated = () => place.record && !wasRead && !tour?.road && phase.id === place.record.after;
async function annals(to = 'record') {
  closeMenu(); ear?.hush(); held = 0; try { const [{ record }, data] = await Promise.all([import('./record.mjs'), json(`${base}record.json`)]); pages ||= record({ data, esc, chip, still, go: 'Back to the walk', again: 'Start from the beginning', begin, closed: () => { $('years').now(); if (tour && !tour.strayed && !tour.list) { const i = tour.i; tour.told = tour.clip; /* what was said is not said again */ stopCard(i); } dirty = true; } }); if (dated() && tour && tour.i === trail().length - 1) wasRead = true; pages(to); }
  catch (e) { console.warn(e.message); aside('The record could not be loaded. Please try again.'); }
}
const nextTime = () => { if (dated()) return ['record', place.record.go]; const p = leadsOn(); return p && ['onward', invites(p)]; };
async function onward() { if (dated()) return annals(); const to = leadsOn(); if (!to) return; setYear(to.year); await enter(to.id); if (phase === to && !tour) { rise(); startTour(); } }
async function startTour() {
  closeMenu(); $('intro').hidden = true; if (!place.path[phase.id]?.length) { setYear(told().year); await enter(told().id); if (phase !== told() || tour) return; } // from a time without a guide to the one that has it
  tour = { i: -1 }; me = walk.start(...phase.start.at); go(0);
}
// Every time by date, whatever time the place opened at and wherever the visitor is by now: the earliest one, seen from high above first.
async function begin() {
  byDate = true; wasRead = false; toldTimes.clear(); const p = place.phases[0]; closeMenu(); $('intro').hidden = $('card').hidden = $('evid').hidden = true;
  if (phase !== p) { setYear(p.year); await enter(p.id); if (phase !== p || tour) return; rise(); }
  else if (!fly || fly.t) { loadNo++; $('load').hidden = true; stopTour(); land(); me = walk.start(...phase.start.at); face(phase.start.look); rise(); } // behind the start card the view waits above already
  startTour();
}
function resume(i) {
  closeMenu(); $('intro').hidden = true; const L = tour?.list; if (!L) { i ??= nearest(); tour = { i }; return go(i); }
  const here = L.map((s, n) => [s, n]).filter(([s]) => stopPhase(s) === phase.id); go(here.length ? here.reduce((m, q) => far(q[0]) < far(m[0]) ? q : m)[1] : 0); // on a road: its nearest stop
}
function stopTour() { if (document.body.classList.contains('quiet')) quiet(false); if (tour) showing(null); tour = moving = ringed = null; held = 0; ear?.hush(); $('stop').hidden = true; mode(); }
function mode() { const on = !!tour && !tour.strayed; $('tour').textContent = on ? 'Walk freely' : seen < 0 ? 'Guided path' : 'Back to the guide'; }
const stopPhase = s => s.phase || tour?.road?.phase || phase.id;
async function go(i) {
  const L = trail(), s = L[i]; if (!s) return; const back = i < tour.i; ringed = null;
  if (stopPhase(s) !== phase.id) { const same = tour, id = stopPhase(s); setYear(place.phases.find(p => p.id === id).year); await enter(id); if (phase.id !== id || tour) return; tour = same; moving = null; me = { x: 1e6, y: 1e6, z: 0 }; } // a road may lead through time
  if (tour.i >= 0 || i) land(); /* only the very first stop is told on the way down from above */ tour.i = i; if (!tour.list) { seen = i; if (i === L.length - 1) toldTimes.add(phase.id); kept(noted, JSON.stringify({ phase: phase.id, i, byDate, told: [...toldTimes] })); forgets(); } tour.strayed = false; $('card').hidden = $('evid').hidden = true; mode(); showing(null); tour.line = null; tour.clip = null; tour.away = false;
  tour.card = () => tour.road ? tell(i) : stopCard(i);
  const aim = { yaw, pitch }, own = !s.by || i && Math.hypot(me.x - L[i - 1].at[0], me.y - L[i - 1].at[1]) < 20; /* a way of its own (`by`) is safe only from the stop before */
  if (s.above && own && !still && !back && far(s) > 60) { const { x, y, z } = me; land(); put(s); tour.away = true; tour.card(); say(`${s.title}. On the way there.`); fly = { secs: s.secs || 9, r: 250, look: s.look, over: s.look, from: [x, y, s.by ? z + EYE : s.above], by: s.by, aim: s.by && aim, shade: 1, t: .001, cover: 0, tries: 0, leg: true }; view.wideShade(fly.over, fly.r); dirty = true; return; } // too far to walk: over the roofs
  const pts = still || s.above || (back && far(s) > 60) ? null : route(s); if (!pts) return arrive(s); let len = 0, p = [me.x, me.y]; for (const q of pts) { len += Math.hypot(q[0] - p[0], q[1] - p[1]); p = q; } moving = { stop: s, pts, speed: Math.max(4, Math.min(11, len / 11)), looked: -9 };
  tour.away = pts.length > 12; tour.card(); tour.away ? say(`${s.title}. On the way there.`) : told1(s);
}
// The words wait until the visitor stands there and faces the thing. Until then the caption shows the title and a way to skip the walk.
const told1 = s => say(speaks() ? s.title : [s.title + '.', ...[].concat(s.text), s.know || ''].join(' '));
function settled() { if (!tour?.away || fly?.leg || moving?.stop === trail()[tour.i] && !moving.near) return; tour.away = false; const open = !$('card').hidden || !$('evid').hidden; tour.card?.(); if (open) hide(touch || innerWidth <= 900); told1(trail()[tour.i]); }
const onWay = () => '<p class="soft">On the way there.</p><p><button class="btn" type="button" data-do="skip">Skip the walk</button></p>';
// One line under the title: what of this scene is written down, what is rebuilt, what is imagined. A tap opens the reasons.
const sure = (s, on) => !s.sure ? '' : on && s.know ? `<details class="sure"><summary>${esc(s.sure)}</summary><p>${esc(s.know)}</p></details>` : `<p class="sure">${esc(s.sure)}</p>`;
function stopCard(i) { // stop i of the guided path: captions while the guide speaks, else the whole text
  const L = trail(), s = L[i]; voiced(`${phase.id}-${i}`, () => stopCard(i)); if (tour.away) return caption(s.title, onWay(), i, L.length, nextTime()); const on = speaks() && !s.brief, tales = (place.roads || []).filter(r => r.phase === phase.id && Math.hypot(r.mark.at[0] - s.at[0], r.mark.at[1] - s.at[1]) < TALE), finds = [...new Set((s.shows || []).map(q => q.find).filter(Boolean))], up = soarOf(), now = tour.show?.find;
  caption(s.title, sure(s, on) + (on ? `<div id="piece" data-of="${esc(now || '')}">${now ? piece(now) : ''}</div><p id="line">${esc(tour.line || '')}</p>` : `<p>${esc(s.text)}</p>${s.know ? `<p class="soft">${esc(s.know)}</p>` : ''}${finds.map(piece).join('')}`) + tales.map(r => `<button class="ask tale" type="button" data-tale="${esc(r.id)}"><span class="soft">A story starts here</span><br>${esc(r.name)}</button>`).join(''), i, L.length, nextTime()); $('stop').classList.toggle('spoken', on);
  if (up) { $('stop').querySelector('.foot').insertAdjacentHTML('beforebegin', `<p><button class="btn" type="button" data-do="soar">${esc(fly?.up ? 'Come back down' : up.offer || 'See it from above')}</button></p>`); voiceKeys(); }
}
// The one caption at the foot of the picture: the guide and the roads all speak through it.
const TALE = 18; // metres from a stop within which it offers a road's question
function caption(title, html, i, n, last = ['end', 'Walk on freely'], first = null) {
  const b = $('stop'), held1 = b.contains(document.activeElement), P = tour.road || !stopsOf(told()) ? [] : order(), part = byDate ? P.indexOf(phase) + 1 : [...toldTimes].filter(id => id !== phase.id).length + 1, btn = (go, name, main) => `<button class="btn${main ? ' main' : ''}" type="button" data-go="${go}">${esc(name)}</button>`; b.hidden = false; b.className = `sheet js${slim ? ' slim' : ''}`; b.innerHTML = `<p class="where">${P.length > 1 ? `Part ${part} of ${P.length} · stop` : 'Stop'} ${i + 1} of ${n}</p><h2>${esc(title)}</h2>${html}<div class="foot"><div class="row">${i ? btn(i - 1, 'Back') : first ? btn(...first) : '<button class="btn" type="button" disabled>Back</button>'}${i + 1 < n ? btn(i + 1, 'Next', true) : last ? btn(...last, true) : ''}</div>${voiceRow()}</div>${i + 1 === n && P.length > 1 && P.every(p => toldTimes.has(p.id)) ? `<p class="soft">You have now walked through the whole story, in all ${P.length} parts.</p>` : ''}`; b.scrollTop = 0; voiceKeys(); if (held1) (b.querySelector('.btn.main') || b.querySelector('.btn:not([disabled])'))?.focus({ preventScroll: true }); /* the keyboard stays in the caption */
  b.querySelectorAll('[data-go]').forEach(q => { q.onclick = () => { const to = q.dataset.go; if (to === 'end') { if (tour && !tour.list) { seen = -1; toldTimes.clear(); forget(); } return stopTour(); } if (to === 'onward') return onward(); if (to === 'record') return annals(); if (moving?.pts.length) put(trail()[tour.i]); to === 'roads' ? hub('roads') : go(+to); }; });
}
// A way on foot from where the visitor stands to a stop: straight there, or along the guided path, which leads everywhere. Null: there is none.
function route(s) {
  if (s.far) return null; const L = place.path[phase.id] || [], line = L.flatMap(q => [...q.via, q.at]), d = (q, x, y) => Math.hypot(q[0] - x, q[1] - y);
  const straight = d(s.at, me.x, me.y) < 40 && walk.way(me, [s.at]), z = levels().get(s)?.z, right = w => z === undefined || Math.abs((w.at(-1)?.[2] ?? me.z) - z) < 1; if (straight && right(straight)) return straight; // not the floor above or below the stop
  const by = (x, y, n) => line.map((_, k) => k).sort((a, b) => d(line[a], x, y) - d(line[b], x, y)).slice(0, n), own = line.indexOf(s.at), ends = own < 0 ? by(...s.at, 4).filter(k => d(line[k], ...s.at) < 40) : [own];
  for (const end of ends) for (const k of by(me.x, me.y, own < 0 ? 5 : 10)) {
    const way = k <= end ? line.slice(k, end + 1) : line.slice(end, k + 1).reverse(); if (own < 0) way.push(s.at); let len = d(line[k], me.x, me.y); way.forEach((a, n) => { if (n) len += d(a, ...way[n - 1]); }); const steps = len < 420 && walk.way(me, way); if (steps && right(steps)) return steps;
  } return null;
}
// The visitor takes over: the guided walk stops where it is, and waits.
function stray() {
  if (!tour || tour.strayed) return; tour.strayed = true; tour.away = false; moving = null; if (fly?.soar) fly.up = false; held = 0; ear?.hush(); showing(null); mode(); $('stop').className = 'sheet js small'; $('stop').innerHTML = `<div class="row"><span>You are walking freely.${place.stay ? ' <span class="soft">Tap another date: you stay on this spot and time changes round you.</span>' : ''}</span><button class="btn main" type="button">Back to the ${tour.road ? 'story' : 'guide'}</button><button class="shut" type="button" aria-label="Close">×</button></div>`;
  $('stop').querySelector('.main').onclick = () => resume(); $('stop').querySelector('.shut').onclick = stopTour;
}
// Straight to a stop. The way there is still walked, unseen, because it decides on which floor one arrives; a leg that is barred is stepped over.
// A stop marked `far` lies too far off to walk to: one is set down on its highest floor, and the way goes on from there.
function arrive(s) { if (fly?.leg) land(); put(s); if (tour && !tour.strayed && trail()[tour.i] === s) { tour.away = false; tour.road ? tell(tour.i) : stopCard(tour.i); told1(s); face(s.look); } } // the caption comes first: how tall it is decides how far the view tips
function put(s) { const was = me; me = place.path[phase.id]?.includes(s) ? { ...levels().get(s) } : walk.start(...s.at); moving = null; face(s.look); if (was && Math.hypot(me.x - was.x, me.y - was.y) > 3) view.cutTo(); }
// Where each stop of the guided path stands, with its height: one room can lie below another, so a place on the map alone does not say on which floor a stop is.
function levels() {
  if (walk.levels) return walk.levels; const L = place.path[phase.id] || [], out = walk.levels = new Map(); let p = L.length && walk.start(...L[0].at);
  for (const t of L) { if (t.far || t.above) p = walk.start(...t.at); if (!t.far) for (const [x, y] of [...t.via, t.at]) { const w = walk.way(p, [[x, y]]), q = w?.at(-1); p = q ? { x: q[0], y: q[1], z: q[2] } : w ? p : walk.start(x, y, p.z + 1.5); } out.set(t, p); } return out;
}
const turnTo = (a, k) => { yaw += Math.atan2(Math.sin(a - yaw), Math.cos(a - yaw)) * k; };
function glide(dt) {
  const m = moving, ease = 1 - Math.exp(-dt * 2.6);
  if (performance.now() / 1000 - m.looked < 2.5) { if (!m.pts.length) moving = null; } // the visitor is looking about: walk on, leave the head alone
  else if (!m.pts.length) { const [x, y, z] = m.stop.look, a = Math.atan2(x - me.x, y - me.y), b = tilt(z, Math.hypot(x - me.x, y - me.y)); turnTo(a, ease); pitch += (b - pitch) * ease; if (Math.abs(Math.sin((a - yaw) / 2)) < .12 && Math.abs(b - pitch) < .2) m.near = true; if (Math.abs(Math.sin((a - yaw) / 2)) < .004 && Math.abs(b - pitch) < .005) moving = null; }
  if (!m.pts.length) return;
  for (let left = m.speed * dt; left > 0 && m.pts.length;) { const [x, y, z] = m.pts[0], d = Math.hypot(x - me.x, y - me.y); if (d <= left) { me = { x, y, z }; left -= d; m.pts.shift(); } else { const k = left / d; me = { x: me.x + (x - me.x) * k, y: me.y + (y - me.y) * k, z: me.z + (z - me.z) * k }; left = 0; } }
  if (performance.now() / 1000 - m.looked < 2.5) return; const ahead = m.pts.find(([x, y]) => Math.hypot(x - me.x, y - me.y) > 3.5); if (ahead) turnTo(Math.atan2(ahead[0] - me.x, ahead[1] - me.y), ease); pitch += (.06 + (ahead ? Math.atan2(ahead[2] - me.z, Math.hypot(ahead[0] - me.x, ahead[1] - me.y)) * .8 : 0) - pitch) * ease; // on a stair the eyes follow the steps, down or up
}

// ---------- roads ----------
// A road starts from one question about one thing. It walks there, answers from the sources, and then the visitor chooses how to go on. See docs/places.md.
let ringed = null; // the group of figures that was tapped
const walked = new Set();
const backing = s => `<details class="backing"><summary>${s.label ? chip(s) : ''}How we know</summary><ul>${s.sources.map(q => `<li>${esc(q.says)} ${linkTo(q)}</li>`).join('')}</ul></details>`;
const paras = t => [].concat(t).map(q => `<p>${esc(q)}</p>`).join('');
function takeRoad(r, there) { closeMenu(); $('intro').hidden = true; const list = [...r.lead, r.hub]; const from = tour?.road ? tour.from : tour ? { phase: phase.id, i: Math.max(0, tour.i) } : seen >= 0 ? { phase: phase.id, i: seen } : null; tour = { i: -1, road: r, list, from }; if (there) return go(list.length - 1); go(0); }
// From a road back to the very stop of the guide that the visitor left for it.
async function goHome() { const { phase: id, i } = tour.from; if (phase.id !== id) { setYear(place.phases.find(p => p.id === id).year); await enter(id); if (phase.id !== id || tour) return; } showing(null); land(); tour = { i: -1 }; put(place.path[id][i]); go(i); }
function tell(i) { // the caption of stop i on a road
  const { road: r, way, list } = tour, s = list[i], last = way ? ['roads', 'Choose another road'] : null, first = way ? ['roads', 'Back'] : null; if (tour.away) { voiced(s === r.hub ? `${r.id}-hub` : way ? `${r.id}-${way.id}-${i}` : `${r.id}-lead-${i}`, () => tell(i)); return caption(s.title, onWay(), i, list.length, last, first); } if (s === r.hub) return hub();
  voiced(way ? `${r.id}-${way.id}-${i}` : `${r.id}-lead-${i}`, () => tell(i));
  caption(s.title, paras(s.text) + backing(s), i, list.length, last, first);
  if (way && i === list.length - 1) walked.add(way.id);
}
const ask = (what, name, more = '', cls = '') => `<button class="ask ${cls}" type="button" data-ask="${esc(what)}">${esc(name)}${more ? `<br><span class="soft">${esc(more)}</span>` : ''}</button>`;
// At the thing itself. `at`: nothing for the questions, 'roads', the number of a question, or p and the number of a people.
function hub(at = '') {
  const r = tour?.road; if (!r) return; const h = r.hub; if (tour.way || stopPhase(h) !== phase.id || tour.list[tour.i] !== h) { tour = { i: -1, road: r, list: [...r.lead, h], from: tour.from }; return go(r.lead.length).then(() => at && hub(at)); }
  const b = $('stop'), held1 = b.contains(document.activeElement), q = h.asks[at]; b.hidden = false; b.className = 'sheet js'; ringed = null; tour.strayed = false; mode(); voiced(at === 'roads' ? null : `${r.id}-${at[0] === 'p' ? `people-${at.slice(1)}` : q ? `ask-${at}` : 'hub'}`, () => hub(at));
  if (at[0] === 'p') { const n = r.peoples.findIndex(p => p.d === +at.slice(1)), N = r.peoples.length, p = r.peoples[n]; ring(p.d); b.innerHTML = people(r, p) + `<div class="row">${ask('', 'Back', '', 'btn')}${ask(`p${r.peoples[(n + N - 1) % N].d}`, 'Previous', '', 'btn')}${ask(`p${r.peoples[(n + 1) % N].d}`, 'Next', '', 'btn')}</div>`; }
  else if (at === 'roads') b.innerHTML = `<h2>${esc(r.choose)}</h2>${r.ways.map(w => ask(`w${w.id}`, w.name + (walked.has(w.id) ? ' (walked)' : ''), w.hint)).join('')}<div class="row">${ask('', 'Back', '', 'btn')}${ask('free', 'Walk freely', '', 'btn')}</div>`;
  else if (q) b.innerHTML = `<h2>${esc(q.ask)}</h2>${paras(q.text)}${backing(q)}<div class="row">${ask('', 'Back', '', 'btn')}${h.asks[+at + 1] ? ask(`${+at + 1}`, h.asks[+at + 1].ask, '', 'btn main') : ask('roads', r.choose, '', 'btn main')}</div>`;
  else b.innerHTML = `<h2>${esc(h.title)}</h2>${paras(h.text)}${h.asks.map((a, n) => ask(`${n}`, a.ask)).join('')}${ask('roads', r.choose, '', 'btn main wide')}`;
  if (at !== 'roads' || tour.from) b.insertAdjacentHTML('beforeend', voiceRow()); voiceKeys(); if (held1) b.querySelector('.btn')?.focus({ preventScroll: true }); b.scrollTop = 0; b.querySelectorAll('[data-ask]').forEach(e => { e.onclick = () => { const to = e.dataset.ask; if (to === 'free') return stopTour(); const w = to[0] === 'w' && r.ways.find(w => `w${w.id}` === to); if (!w) return hub(to); tour = { i: -1, road: r, way: w, list: w.stops, from: tour.from }; go(0); }; });
  if (!moving?.pts.length) moving = { stop: { look: ringed ? ringed.look : h.look }, pts: [], looked: -9 }; dirty = true;
}
const people = (r, p) => `<h2>${esc(p.name)}</h2><p>${chip(p)} <span class="soft">Group ${p.d} of ${r.of}</span></p>${paras(p.text)}${backing({ sources: p.sources || r.peoples_sources.map(s => ({ ...s, says: s.says.replace('{pages}', p.page) })) })}`;
function ring(d, near = me) { // marks one group on the wall it was tapped on, or on the nearer wall
  const L = (walk.nav.groups || []).filter(g => g.d === d); if (!L.length) return; const g = L.reduce((m, q) => Math.hypot(q.a[0] - near.x, q.a[1] - near.y) < Math.hypot(m.a[0] - near.x, m.a[1] - near.y) ? q : m), [x, y, z] = g.a, [u, v, w] = g.b;
  ringed = { at: [[x, y, z], [u, v, z], [u, v, w], [x, y, w]].map(([i, j, k]) => new THREE.Vector3(i, k, -j)), look: [(x + u) / 2, (y + v) / 2, (z + w) / 2] };
}
function tapped(p) { // a tap on the carving: which group stands there?
  const x = p.x, y = -p.z, z = p.y, on = (a, b, v) => v > Math.min(a, b) - .12 && v < Math.max(a, b) + .12, g = (walk.nav.groups || []).find(g => on(g.a[0], g.b[0], x) && on(g.a[1], g.b[1], y) && z > g.a[2] - .02 && z < g.b[2] + .02), r = g && (place.roads || []).find(r => r.phase === phase.id && r.peoples?.some(p => p.d === g.d)); if (!r) return false;
  if (tour?.road === r && !tour.way && tour.list[tour.i] === r.hub) { hub(`p${g.d}`); return true; }
  ring(g.d, { x, y }); $('evid').hidden = true; $('card').hidden = false; $('card').innerHTML = `<button class="shut" type="button" aria-label="Close">×</button>${people(r, r.peoples.find(p => p.d === g.d))}<div class="row"><button class="btn main" type="button">${esc(r.mark.name)}</button></div>`;
  $('card').scrollTop = 0; $('card').querySelector('.shut').onclick = () => { $('card').hidden = true; ringed = null; if (tour) $('stop').hidden = false; }; $('card').querySelector('.main').onclick = () => takeRoad(r, true); hide(touch || innerWidth <= 900); dirty = true; return true;
}

// ---------- moving about ----------
const keys = new Set(), fingers = new Map(); let stick = null;
addEventListener('keydown', e => { if (e.ctrlKey || e.metaKey || e.altKey || document.querySelector('dialog[open]') || /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName)) return; if (e.key === 'Escape') { if (document.body.classList.contains('quiet')) return quiet(false); closeMenu(); $('card').hidden = $('evid').hidden = true; return; } if (fly?.t && !fly.up) fly.fast = true; if (/^(Key[WASDQE]|Arrow\w+|Shift\w+)$/.test(e.code)) { if (e.code.startsWith('Arrow')) e.preventDefault(); keys.add(e.code); if (!e.code.startsWith('Shift')) stray(); $('intro').hidden = true; } });
addEventListener('keyup', e => keys.delete(e.code)); addEventListener('blur', () => keys.clear());
canvas.addEventListener('pointerdown', e => { if (fly?.t && !fly.up) fly.fast = true; canvas.setPointerCapture(e.pointerId); const f = { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, far: false, t: performance.now() }; fingers.set(e.pointerId, f); if (e.pointerType === 'touch' && !stick && e.clientX < innerWidth * .45 && e.clientY > innerHeight * .35) { f.stick = true; stick = { f, dx: 0, dy: 0 }; } });
canvas.addEventListener('pointermove', e => { const f = fingers.get(e.pointerId); if (!f) return; const dx = e.clientX - f.x, dy = e.clientY - f.y; f.x = e.clientX; f.y = e.clientY; if (Math.hypot(f.x - f.x0, f.y - f.y0) > 7) f.far = true; if (!f.far) return; $('intro').hidden = true; if (fly) return;
  if (f.stick) { stray(); const a = f.x - f.x0, b = f.y - f.y0, l = Math.max(1, Math.hypot(a, b) / 46); stick.dx = a / l / 46; stick.dy = b / l / 46; $('stick').hidden = false; $('stick').style.left = f.x0 + 'px'; $('stick').style.top = f.y0 + 'px'; $('stick').firstChild.style.transform = `translate(${a / l}px,${b / l}px)`; return; }
  looked = performance.now(); if (moving) moving.looked = looked / 1000; const k = (e.pointerType === 'touch' ? 1.5 : 1) * 1.15 / innerHeight; yaw -= dx * k; pitch = Math.max(-1.3, Math.min(1.3, pitch + dy * k)); dirty = true; });
const up = e => { const f = fingers.get(e.pointerId); fingers.delete(e.pointerId); if (f?.stick) { stick = null; $('stick').hidden = true; } if (f && !f.far && e.type === 'pointerup' && performance.now() - f.t < 600) pick(e.clientX, e.clientY); };
canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
const ray = new THREE.Raycaster(); function pick(x, y) { if (!phase || fly || !view.group) return; ray.setFromCamera(new THREE.Vector2(x / innerWidth * 2 - 1, 1 - y / innerHeight * 2), camera); const h = ray.intersectObjects(models[phase.id].userData.parts.filter(m => m.visible || m.userData.stirs), false)[0]; if (h && tapped(h.point)) return; ringed = null; dirty = true; h ? showElement(h.object.userData.element) : $('card').hidden = true; }
function step(dt, real = dt) { move(dt, real); settled(); }
function move(dt, real) { // real: the time that truly passed, so that a guided walk and the flight take no longer on a slow computer
  if (fly) sink(real); if (moving) { glide(real); dirty = true; return; } const K = c => keys.has(c) ? 1 : 0, turn = K('ArrowRight') + K('KeyE') - K('ArrowLeft') - K('KeyQ'); if (turn) { yaw += turn * dt * 1.6; dirty = true; }
  if (fly) return; let f = K('KeyW') + K('ArrowUp') - K('KeyS') - K('ArrowDown') - (stick?.dy || 0), s = K('KeyD') - K('KeyA') + (stick?.dx || 0); const l = Math.hypot(f, s); if (l < .08) return; if (l > 1) { f /= l; s /= l; }
  const v = (keys.has('ShiftLeft') || keys.has('ShiftRight') ? 9 : 4.2) * dt, n = Math.ceil(v / .15), dx = (Math.sin(yaw) * f + Math.cos(yaw) * s) * v / n, dy = (Math.cos(yaw) * f - Math.sin(yaw) * s) * v / n; for (let i = 0; i < n; i++) me = walk.move(me, dx, dy); dirty = true;
}
// ---------- arriving from above ----------
// A place may show itself whole before the walk: with `above` in a time's `start` (place.json) the visit opens high over it, behind the card, and once the
// card is gone the view sinks to the eyes of the person who stands at the start. A key or a tap hurries it. The visitor is already standing there all the
// while, so the guide can speak on the way down. Those who asked their device for less movement start on the ground.
let landed = -1e9; // when the flight ended: the lines on the ground come in after it
let fly = null; // { from, look, over, secs, t }: t runs from 0 (above) to 1 (on the ground), and waits at 0 while the card is open
const smooth = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
function land() { if (!fly) return; fly = null; landed = performance.now(); view.wideShade(null); dirty = true; $('intro').classList.remove('low'); }
function rise() { const a = phase.start.above; if (!a || still) return; fly = { secs: 11, over: a.look, r: 250, ...a, t: 0, cover: 0, tries: 60 }; $('intro').classList.add('low'); view.wideShade(fly.over, fly.r); view.cutTo(); dirty = true; }
// A stop may lift the visitor off the ground to show what cannot be seen from there (`from` in one of its `shows`): the flight backwards, up to that place, where the
// view waits until the guide goes on or the visitor wants to come down. Whoever listens is lifted when the words come to it; whoever reads finds a button.
const soarOf = () => tour && !tour.strayed && !tour.list ? trail()[tour.i]?.shows?.find(s => s.from) : null;
function soar(s) { if (fly?.soar) { fly.up = true; return; } land(); moving = null; fly = { secs: 12, r: 250, over: s.look, ...s, shade: 1, near: 0, t: still ? 0 : 1, cover: 0, tries: 0, soar: true, up: true }; view.wideShade(fly.over, fly.r); if (still) view.cutTo(); dirty = true; }
function sink(dt) { if (fly.up) { if (fly.t > 0) { fly.t = Math.max(0, fly.t - dt / fly.secs); dirty = true; } return; } if (fly.soar && still) return land(); if (!$('intro').hidden) return; dirty = true; fly.t += dt / fly.secs * (fly.fast ? 5 : 1); if (fly.by && !fly.near && fly.t > (fly.shade || .6)) { fly.near = true; view.wideShade(null); } /* a long flight: from here on the shadows belong to where it lands */ if (fly.t >= 1) land(); }
// A smooth way through some points in space, at an even pace: s runs from 0 to 1. For a landing where the straight way down is barred, as in a canyon (`by`).
function along(P, s) {
  const Q = [], n = P.length - 1; for (let i = 0; i < n; i++) for (let k = 0; k < 16; k++) { const [a, b, c, d] = [P[Math.max(0, i - 1)], P[i], P[i + 1], P[Math.min(n, i + 2)]], t = k / 16, m = Math.hypot(...b.map((v, j) => c[j] - v)), g = (p, q, r, j) => (r[j] - p[j]) / (Math.hypot(...q.map((v, l) => v - p[l])) + Math.hypot(...q.map((v, l) => r[l] - v)) || 1) * m; Q.push(b.map((v, j) => { const u = g(a, b, c, j), w = g(b, c, d, j); return v + u * t + (3 * (c[j] - v) - 2 * u - w) * t * t + (2 * (v - c[j]) + u + w) * t ** 3; })); } Q.push(P[n]);
  const L = [0]; for (let i = 1; i < Q.length; i++) L.push(L[i - 1] + Math.hypot(...Q[i].map((v, j) => v - Q[i - 1][j]))); const d = s * L.at(-1); let i = 1; while (i < L.length - 1 && L[i] < d) i++; const k = (d - L[i - 1]) / (L[i] - L[i - 1] || 1); return Object.fromEntries(['x', 'y', 'z'].map((n, j) => [n, Q[i - 1][j] + (Q[i][j] - Q[i - 1][j]) * k]));
}
// Where the eyes are during the flight: over the place first, then down along a curve that ends level with the ground.
function aloft(z) {
  const { look, t, aim } = fly, up = innerWidth < innerHeight && !aim ? 1.45 : 1, from = fly.from.map((v, i) => look[i] + (v - look[i]) * up), s = smooth(0, 1, t), end = { x: me.x, y: me.y, z }, go = smooth(0, .85, t), at = { x: from[0] + (end.x - from[0]) * go, y: from[1] + (end.y - from[1]) * go, z: end.z + (from[2] - end.z) * (1 - s) ** 1.6 }, turn = smooth(.25, .92, t);
  if (fly.by) Object.assign(at, along([from, ...fly.by, [end.x, end.y, end.z]], s)); else { const low = walk.ground(at.x, at.y) + 7 * (1 - smooth(.8, .97, t)) + 1.2, d = at.z - low, k = 7 * (1 - smooth(.7, 1, t)); if (t < 1) at.z = low + (d + Math.hypot(d, k)) / 2; } /* never into a roof or a slope, and rounded where the two paths meet */ const dx = look[0] - at.x, dy = look[1] - at.y, sheet = fly.soar ? !$('stop').hidden && $('stop').getBoundingClientRect() : $('intro').hidden ? 0 : $('intro').getBoundingClientRect(), covered = (fly.cover = sheet?.height && sheet.width > innerWidth * .5 ? Math.max(0, 1 - sheet.top / innerHeight) * .5 : fly.cover) * (1 - smooth(0, .5, t)), a = Math.atan2(dx, dy), b = Math.atan2(look[2] - at.z, Math.hypot(dx, dy)) - Math.atan(Math.tan(view.camera.fov * Math.PI / 360) * covered);
  const to = { yaw: a + Math.atan2(Math.sin(yaw - a), Math.cos(yaw - a)) * turn, pitch: Math.max(-1.5, b + (pitch - b) * turn) }; if (aim) { const k = 1 - smooth(0, .22, t); to.yaw += Math.atan2(Math.sin(aim.yaw - to.yaw), Math.cos(aim.yaw - to.yaw)) * k; to.pitch += (aim.pitch - to.pitch) * k; } // from a stop to a stop: the eyes begin where they were
  return { ...at, glide: { ...(fly.soar ? { near: 4 } : {}), up: at.z - Math.min(z, walk.ground(at.x, at.y)), by: Math.min(...[end, ...(aim ? [{ x: from[0], y: from[1], z: from[2] }] : [])].map(q => Math.hypot(at.x - q.x, at.y - q.y, at.z - q.z))), to: { ...end, yaw } }, ...to };
}
// Guided stops may ask for a longer lens (`lens`; `upright` for a phone held upright); it eases in on arrival and out again as soon as the visitor moves on.
function lens(dt) { const s = tour && !tour.strayed && !(moving && moving.pts.length) ? trail()[tour.i] : null, want = tour?.show?.lens || s?.lens, goal = s && want && innerWidth > innerHeight ? want : s?.upright || 1, d = goal - view.zoom; if (Math.abs(d) < .002) return; view.lens(Math.abs(d) < .006 || still ? goal : view.zoom + d * (1 - Math.exp(-dt * 2.2))); dirty = true; }
let last = 0, eye = null, ratio = 1, slow = 0, calm = 0, wide = 0, tall = 0, later = 0;
function draw(busy = false, dt = 1 / 60, real = dt) { eye = eye === null || Math.abs(me.z - eye) > 2.5 ? me.z : eye + (me.z - eye) * (1 - Math.exp(-dt * 20)); if (Math.abs(me.z - eye) > .004) busy = true; view.eye = !fly && !moving && tour && !tour.strayed && trail()[tour.i]?.eye || 1; const more = view.draw({ ...(fly ? aloft(eye + EYE) : { x: me.x, y: me.y, z: eye + EYE, yaw, pitch }), moving: busy, dt, real, ink: evidence ? .8 : 0, time: still ? 7 : performance.now() / 1000 % 3600 }); point(); return busy || more; }
function frame(t) {
  requestAnimationFrame(frame); const gap = t - last, dt = Math.min(.05, gap / 1000); last = t; if (!phase || document.hidden || pages?.box.open || window.__hold || lost || !view.group) return; const real = Math.min(1, gap / 1000); dirty = false; step(dt, real); lens(dt); const trial = fly?.tries > 0 && !$('intro').hidden; if (trial) { fly.tries--; dirty = true; } const busy = dirty;
  // A slow device gets a slightly softer picture, once or twice, and keeps it. Going back and forth would show as a flash each time.
  // A flight has its speed tried behind the start card, and then keeps its sharpness all the way down.
  if (busy && gap < 250 && (trial || !fly) && ++calm > (trial ? 24 : 90)) { slow = slow * .95 + gap * .05; if (slow > 30 && !view.lean) { view.lean = true; slow = 20; calm = 0; size(); if (trial) fly.tries = 60; } else if (slow > 36 && ratio > .56 * top()) { ratio *= .84; slow = 24; calm = 0; size(); if (trial) fly.tries = 60; } } draw(busy, dt, real); hear(); guideOn(gap / 1000);
}
const top = () => Math.min(devicePixelRatio || 1, 2, touch ? Math.max(weak ? .8 : 1, Math.sqrt((weak ? 6e5 : 1.1e6) / (innerWidth * innerHeight))) : 2); // a phone holds the picture some fifteen times over while it is made
const shelf = () => { const y = $('years').getBoundingClientRect(), css = document.documentElement.style; css.setProperty('--years', $('years').offsetHeight + 'px'); css.setProperty('--lift', y.width && y.left < 412 ? `${y.height + 28}px` : '16px'); }; /* a long row of dates reaches under the caption: the caption then stands above it */ new ResizeObserver(shelf).observe($('years')); // how high the row of dates stands, so that no card covers it
function size() { shelf(); wide = innerWidth; tall = innerHeight; view.size(wide, tall, ratio); dirty = true; }
// A phone reports a new size each time its address bar slides: wait until it has settled, and do nothing if nothing changed.
addEventListener('resize', () => { clearTimeout(later); later = setTimeout(() => { if (innerWidth !== wide || innerHeight !== tall) size(); }, innerWidth === wide ? 350 : 60); });
let lost = false; canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); lost = true; }); canvas.addEventListener('webglcontextrestored', () => { lost = false; ratio = Math.max(.5 * top(), ratio * .7); if (phase) size(); }); // short of memory: come back with a smaller picture

// ---------- sound ----------
let ear = null, been = null, since = 0, waited = 0;
let clock = 0;
function hear() { // what is near, ten times a second, by the clock and not by the pictures drawn
  const t = performance.now() / 1000; since = Math.min(1, since + t - clock); clock = t; if (!ear?.on || since < .1) return; const { nav, hot, walkers } = models[phase.id].userData, box = L => L.reduce((m, q) => { const x = Math.max(q[0] - me.x, 0, me.x - q[1]), y = Math.max(q[2] - me.y, 0, me.y - q[3]), d = Math.hypot(x, y); return d < m[0] ? [d, Math.atan2((q[0] + q[1]) / 2 - me.x, (q[2] + q[3]) / 2 - me.y)] : m; }, [1e9, 0]); let flame = [1e9, 0];
  for (let i = 0; i < hot.length; i += 3) { const x = hot[i] - me.x, y = -hot[i + 2] - me.y, d = Math.hypot(x, y, hot[i + 1] - me.z); if (d < flame[0]) flame = [d, Math.atan2(x, y)]; }
  const ears = models[phase.id].userData.ears ||= { trees: models[phase.id].userData.parts.filter(m => m.userData.material === 'bark' && m.userData.M).flatMap(({ userData: { M, all } }) => Array.from({ length: all }, (_, i) => [M[i * 16 + 12], -M[i * 16 + 14]])), beasts: (models[phase.id].userData.props || []).filter(p => ['camel', 'horse', 'ram', 'bull', 'duck'].includes(p.shape)).flatMap(p => p.at.map(([x, y]) => ({ kind: p.shape, x, y }))).concat((models[phase.id].userData.crews || []).flatMap(c => c.who.filter(w => c.stir?.[w[0]]?.voice).map(([k, x, y]) => ({ kind: c.stir[k].voice, x, y })))) }, from = (x, y) => ({ d: Math.hypot(x - me.x, y - me.y), bearing: Math.atan2(x - me.x, y - me.y) });
  let tree = [1e9, 0]; for (const [x, y] of ears.trees) if (Math.hypot(x - me.x, y - me.y) < tree[0]) { const t = from(x, y); tree = [t.d, t.bearing]; }
  const voices = (place.voices || []).filter(v => !v.phases || v.phases.includes(phase.id)).map(v => { // `inside`: heard at one strength within a room, and nowhere else
    const q = v.inside, spot = q ? { d: me.x > q[0] && me.x < q[1] && me.y > q[2] && me.y < q[3] ? 0 : v.reach * 2, bearing: yaw } : [].concat(Array.isArray(v.at[0]) ? v.at : [v.at]).map(a => from(...a)).sort((a, b) => a.d - b.d)[0]; return { ...v, file: stamp(base + v.file), ...spot }; });
  const time = performance.now() / 1000 % 3600, walked = been ? Math.min(2, Math.hypot(me.x - been.x, me.y - been.y)) : 0; been = { ...me }; const steps = still ? [] : walkers?.heard(time, me.x, me.y) || []; ear.update({ dt: since, time, open: view.open(me.x, me.y, me.z + 2.4), yaw, walked, x: me.x, y: me.y, z: me.z, falls: nav.brooks ? [...nav.falls || [], ...nav.brooks] : nav.falls, cascades: nav.cascades, stone: walk.near(me.x, me.y).floors.some(f => me.x > f.b[0] && me.x < f.b[1] && me.y > f.b[2] && me.y < f.b[3] && Math.abs((f.z ?? me.z) - me.z) < .6), water: box(nav.wet), trees: tree, flame, walkers: steps, calls: place.calls, beasts: [...ears.beasts.map(b => ({ kind: b.kind, ...from(b.x, b.y) })), ...steps.filter(w => w.hoof)], voices, music: [].concat(place.music || []).map(m => ({ ...m, on: !m.phases || m.phases.includes(phase.id), file: stamp(base + m.file) })) }); since = 0; waited = ear.stuck ? waited + 1 : 0; heard(waited > 12 ? 'The sound is paused. Tap anywhere to start it.' : ear.telling ? '' : voices.find(v => v.text && v.d < v.reach * .8)?.text);
}
const heard = (t = '') => { if ($('heard').textContent === t) return; $('heard').textContent = t; $('heard').hidden = !t; }; // what a recorded voice says, and what made it
$('ear').onclick = () => { try { ear ||= new Sound(); } catch { $('ear').textContent = 'No sound here'; $('ear').disabled = true; return; } ear.set(!ear.on); if (!ear.on) heard(); for (const k of ['ear', 'hark']) $(k).setAttribute('aria-pressed', ear.on); $('ear').textContent = ear.on ? 'Sound on' : 'Sound off'; $('hark').textContent = ear.on ? 'Turn sound off' : 'Turn sound on'; if (clips) again(); };
$('hark').onclick = () => $('ear').click();
document.addEventListener('visibilitychange', () => { if (ear?.on) document.hidden ? ear.c.suspend() : ear.wake(); });
for (const k of ['pointerup', 'touchend', 'click', 'keydown']) document.addEventListener(k, () => ear?.wake(), true);

// ---------- where the visitor was ----------
// The last stop of the guide, kept on this device and nowhere else, so that a later visit can go on from there.
const noted = `cg_walk_${slug}`;
function note() { try { const n = JSON.parse(kept(noted) || 'null'); return n && place.path[n.phase]?.[n.i] ? n : null; } catch { return null; } }
function forgets() { $('forget').hidden = !note(); }
function forget() { kept(noted, null); forgets(); }
$('forget').onclick = () => { forget(); say('Forgotten.'); };

// ---------- the menu ----------
function closeMenu() { $('menu').classList.remove('peek'); $('menu').hidden = true; $('more').setAttribute('aria-expanded', false); }
$('more').onclick = () => { const on = $('menu').hidden; $('menu').hidden = !on; $('more').setAttribute('aria-expanded', on); if (on) { const h = $('head').getBoundingClientRect(), t = $('tools').getBoundingClientRect(), m = $('menu'), y = Math.round(m.getBoundingClientRect().left < h.right ? Math.max(h.bottom, t.bottom) : t.bottom) + 8; m.style.top = `${y}px`; m.style.maxHeight = `calc(100dvh - ${y + 90}px)`; /* below the title, never over it */ $('intro').hidden = $('card').hidden = $('evid').hidden = true; $('menu').scrollTop = 0; const n = (place.path[phase.id] || []).length ? nearest() : -1; $('goto').querySelectorAll('[data-i]').forEach((b, i) => { b.toggleAttribute('aria-current', i === n); }); } };
$('menu').querySelector('.shut').onclick = closeMenu;
function list() { const L = place.path[phase.id] || [], R = (place.roads || []).filter(r => r.phase === phase.id); $('goto').innerHTML = (R.length ? '<h3>Explore stories</h3>' : '') + R.map(r => `<button type="button" data-road="${esc(r.id)}">${esc(r.name)}</button>`).join('') + (L.length ? `<h3>Go to</h3>${L.map((s, i) => `<button type="button" data-i="${i}">${esc(s.title)}</button>`).join('')}` : ''); $('goto').querySelectorAll('[data-road]').forEach(b => { b.onclick = () => takeRoad(R.find(r => r.id === b.dataset.road), far(place.path[phase.id][0]) > 30); }); $('goto').querySelectorAll('[data-i]').forEach(b => { b.onclick = () => { closeMenu(); land(); tour = { i: -1 }; const i = +b.dataset.i; put(place.path[phase.id][i]); go(i); }; }); }
// How wide the visitor sees, in percent of the usual view; kept on this device for every place. While the slider moves, the rest of the menu steps aside.
function widen(n, keep) { n = Math.max(70, Math.min(150, Math.round(n) || 100)); $('wide').value = n; $('wideness').textContent = `${n}%`; $('wide').setAttribute('aria-valuetext', `${n} percent`); view.widen(n / 100); dirty = true; if (keep) try { localStorage.cg_wide = n; } catch { /* private window: it lasts for this visit */ } }
$('wide').oninput = () => { $('menu').classList.add('peek'); widen(+$('wide').value, true); };
for (const k of ['change', 'pointerup', 'pointercancel', 'touchend', 'blur']) $('wide').addEventListener(k, () => $('menu').classList.remove('peek'));
{ let n = 100; try { n = +localStorage.cg_wide || 100; } catch { /* no storage here */ } widen(n); }
$('paint').onclick = () => { painted = !painted; $('paint').setAttribute('aria-pressed', painted); dress(); };

// ---------- finds: marks in the scene that open a museum piece or a text ----------
let spots = [];
function finds() {
  $('finds').replaceChildren(); spots = (place.finds || []).filter(f => f.phases.includes(phase.id)).map(f => { const b = document.createElement('button'); b.type = 'button'; b.hidden = true; b.className = f.kind === 'text' ? 'find text' : 'find'; b.setAttribute('aria-label', f.name); b.innerHTML = `<i></i><span>${esc(f.name)}</span>`; b.onclick = () => showFind(f); $('finds').append(b); return { f, b, at: new THREE.Vector3(f.at[0], f.at[2], -f.at[1]) }; });
  for (const r of (place.roads || []).filter(r => r.phase === phase.id)) { const b = document.createElement('button'); b.type = 'button'; b.hidden = true; b.className = 'find question'; b.innerHTML = `<i>?</i><span>${esc(r.mark.name)}</span>`; b.setAttribute('aria-label', r.mark.name); b.onclick = () => takeRoad(r, true); $('finds').append(b); spots.push({ f: { ...r.mark, road: r }, b, at: new THREE.Vector3(r.mark.at[0], r.mark.at[2], -r.mark.at[1]) }); }
  $('finds').insertAdjacentHTML('beforeend', '<svg id="ring" aria-hidden="true" hidden><polygon/></svg>');
}
const seat = new THREE.Vector3();
function point() { // where each mark falls on the screen; seen only from the side it faces, within its reach
  for (const { f, b, at } of spots) { const dx = me.x - f.at[0], dy = me.y - f.at[1], d = Math.hypot(dx, dy); let on = !fly && d < (f.reach || 26) && dx * f.face[0] + dy * f.face[1] > .12 * d && !(f.road && tour?.road === f.road); if (on) { seat.copy(at).project(camera); on = seat.z < 1 && Math.abs(seat.x) < 1.05 && Math.abs(seat.y) < 1.05; } if (b.hidden === on) b.hidden = !on; if (on) { b.style.transform = `translate(${((seat.x + 1) / 2 * innerWidth).toFixed(1)}px,${((1 - seat.y) / 2 * innerHeight).toFixed(1)}px)`; b.classList.toggle('near', d < 11); } }
  const svg = $('ring'), at = ringed?.at.map(p => seat.copy(p).project(camera).z < 1 && [(seat.x + 1) / 2 * innerWidth, (1 - seat.y) / 2 * innerHeight]), show = !!at && at.every(Boolean); svg.toggleAttribute('hidden', !show); if (show) svg.firstChild.setAttribute('points', at.map(p => p.map(v => v.toFixed(1)).join()).join(' '));
}
function showFind(f) {
  const m = f.museum; $('evid').hidden = true; $('card').hidden = false; closeMenu(); $('card').innerHTML = `<button class="shut" type="button" aria-label="Close">×</button><h2>${esc(f.name)}</h2>${m?.image ? `<a class="photo" href="${esc(m.url)}" target="_blank" rel="noopener"><img src="${esc(m.image)}" alt="${esc(m.alt)}" referrerpolicy="no-referrer"></a>` : ''}
   ${m ? `<p class="soft">${esc(m.what)}, ${esc(m.date)}. ${esc(m.holder)}${m.number ? `, ${esc(m.number)}` : ''}. ${esc(m.credit)}. ${esc(m.rights)}</p>` : ''}${f.lines ? `<div class="lines">${f.lines.map(([a, b, lang = 'peo-Latn']) => `<p><i lang="${esc(lang)}">${esc(a)}</i><br>${esc(b)}</p>`).join('')}</div>` : ''}${f.text.map(t => `<p>${esc(t)}</p>`).join('')}
   ${m ? `<p><a href="${esc(m.url)}" target="_blank" rel="noopener">${m.what === 'Photograph' ? 'See the original photograph and its licence' : 'See it at the museum'}</a></p>` : ''}${f.label ? `<p>${chip(f)}</p>` : ''}<h3>Sources</h3><ul>${f.sources.map(s => `<li>${esc(s.says)} ${linkTo(s)}</li>`).join('')}</ul>`;
  const img = $('card').querySelector('img'); if (img) img.onerror = () => { img.closest('a').replaceWith(Object.assign(document.createElement('p'), { className: 'soft', textContent: 'The photo did not load here. Use the link below to see it.' })); };
  $('card').scrollTop = 0; $('card').querySelector('.shut').onclick = () => { $('card').hidden = true; if (tour) $('stop').hidden = false; }; hide(touch || innerWidth <= 900);
}

// ---------- start ----------
[place, labels] = await Promise.all([json(base + 'place.json'), json('/data/labels.json')]).catch(e => { fail('The place file did not load. Check your connection and reload the page.'); throw e; });
for (const e of place.elements) byId[e.id] = e;
if (place.phases.some(stopsOf)) for (const p of place.phases) if (!stopsOf(p)) place.path[p.id] = [{ title: p.name, at: p.start.at, look: p.start.look, via: [], elements: [], text: p.text, brief: true }]; // a time without a guide of its own still belongs to the story: one stop, with the words of its date
if (place.guide) { clips = await json(base + 'guide/guide.json').catch(() => null); if (clips) { $('says').hidden = false; $('says').textContent = `The guide speaks and leads the way. You can pause, read instead, or walk off at any time. ${place.guide.credit}`; again(); } }
try { await view.load(base, opening(parseInt(Q.get('year')) || (main() || place.phases[0]).year).id); ratio = top(); size(); } catch (e) { fail('The 3D model did not load. Check your connection and reload the page.'); throw e; }
const back = (Q.get('from') || '').split(',').map(Number), O = place.frame.origin, first = parseInt(Q.get('year')) || (main() || place.phases[0]).year;
const [lat, lng, alt, gy] = back.length === 4 && back.every(Number.isFinite) ? back : [O.lat, O.lng, 1.2, first]; $('back').href = '/?' + new URLSearchParams({ year: gy, lat, lng, alt, site: place.site });
// The dates as a belt, like the places on the main page: tiles in a row that a finger pulls along. One tap folds it into a small button and leaves the view free; another brings it back.
{ const el = $('years'), short = p => p.date.replace(/^told as /, '').split(',')[0]; el.innerHTML = `<div class="belt">${place.phases.map(p => `<button type="button" class="tile" data-id="${esc(p.id)}" aria-pressed="false" title="${esc(p.date)}">${p.picture ? `<img src="${esc(base + p.picture)}" alt="" draggable="false">` : ''}<span><b>${esc(short(p))}</b><small>${esc(p.name)}</small></span></button>`).join('')}${(place.record?.tiles || []).map(([to, a, b]) => `<button type="button" class="tile page" data-page="${esc(to)}"><span><b>${esc(a)}</b><small>${esc(b)}</small></span></button>`).join('')}</div><button type="button" id="fold" aria-expanded="true"><span></span><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 7l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2"/></svg></button>`;
  el.classList.toggle('pictured', place.phases.some(p => p.picture)); const belt = el.firstElementChild, fold = el.lastElementChild, name = () => { const open = !el.classList.contains('folded'); fold.setAttribute('aria-expanded', open); fold.setAttribute('aria-label', open ? 'Fold the dates away' : 'Show all the dates'); fold.title = fold.getAttribute('aria-label'); fold.firstElementChild.textContent = open || !phase ? '' : short(phase); };
  el.now = () => { name(); const b = belt.querySelector('[aria-pressed=true]'); if (b) belt.scrollTo({ left: b.offsetLeft - (belt.clientWidth - b.offsetWidth) / 2, behavior: still ? 'auto' : 'smooth' }); };
  fold.onclick = () => { el.classList.toggle('folded'); el.now(); }; belt.addEventListener('wheel', e => { if (Math.abs(e.deltaY) > Math.abs(e.deltaX) && belt.scrollWidth > belt.clientWidth) { belt.scrollLeft += e.deltaY; e.preventDefault(); } }, { passive: false }); name();
  belt.querySelectorAll('button').forEach(b => { b.onclick = () => { if (b.dataset.page) return annals(b.dataset.page); closeMenu(); const p = place.phases.find(q => q.id === b.dataset.id); setYear(p.year); enter(p.id, true); }; b.onfocus = () => b.matches(':focus-visible') && b.scrollIntoView({ block: 'nearest', inline: 'nearest' }); }); }
$('tour').onclick = () => tour && !tour.strayed ? stopTour() : seen < 0 ? startTour() : resume(); $('evb').onclick = () => { closeMenu(); setEvidence(!evidence); }; $('lines').onclick = () => { marks.show = 1 - marks.show; $('lines').setAttribute('aria-pressed', !!marks.show); view.reset(); dirty = true; }; $('info').onclick = () => closeMenu() || $('about').showModal(); $('free').onclick = () => { $('intro').hidden = true; canvas.focus(); }; $('guide').onclick = () => { voiceOn(); byDate = false; toldTimes.clear(); startTour(); }; $('here').onclick = () => { voiceOn(); begin(); }; $('begin').onclick = () => { if (!ear) voiceOn(); /* who turned the sound off keeps it off */ begin(); }; $('about').querySelector('.close').onclick = () => $('about').close();
const voiceOn = () => { if (place.guide && aloud && !ear?.on) $('ear').click(); };
// Stories: the questions of the roads, offered beside the guide before the walk begins. The start card stays, so the view from above waits behind it.
if (place.roads?.length) {
  $('tales').innerHTML = `<h3>Which question will you follow?</h3>${place.roads.map(r => `<button class="ask" type="button" data-tale="${esc(r.id)}">${esc(r.name)}<br><span class="soft">${esc(r.ways.map(w => w.name).join(' · '))}</span></button>`).join('')}<div class="row"><button class="btn" type="button">Back</button></div>`;
  const show = on => { $('intro').classList.toggle('choosing', on); $('tales').hidden = !on; $('explore').setAttribute('aria-expanded', on); (on ? $('tales') : $('explore')).querySelector?.('button')?.focus({ preventScroll: true }); if (!on) $('explore').focus({ preventScroll: true }); };
  $('explore').hidden = false; $('explore').onclick = () => show(true); $('tales').querySelector('.btn').onclick = () => show(false);
  $('tales').querySelectorAll('[data-tale]').forEach(b => { b.onclick = () => { show(false); voiceOn(); takeRoad(place.roads.find(r => r.id === b.dataset.tale)); }; });
}
$('guide').disabled = $('free').disabled = true; const film = (place.stories || []).find(s => s.phase === opening(first).id && /^(https:\/\/|\/)/.test(s.url || '')); if (film) $('intro').querySelector('.row').insertAdjacentHTML('beforeend', `<a class="btn" href="${esc(film.url)}">Watch the story</a>`);
if (opening(first) !== phaseFor(first)) setYear(opening(first).year); await enter(opening(first).id); if (phase) { $('when').textContent = `${phase.date[0].toUpperCase()}${phase.date.slice(1)}: ${phase.text}${first > 0 && phase.to === null && first !== phase.year ? ` This is not how the ruins look in ${fmt(first)}.` : ''}${Q.get('year') && phase !== phaseFor(first) ? ` You came from ${fmt(first)}. The visit opens at another time; the row of dates leads to the others.` : ''}`; const W = place.welcome; if (W && phase === told()) { $('when').textContent = W.text; $('guide').textContent = W.guide; $('here').textContent = W.begin; $('free').textContent = W.free; } $('guide').hidden = $('begin').hidden = !stopsOf(told()); $('guide').disabled = $('free').disabled = false; const way = (place.roads || []).find(r => r.id === Q.get('road') && r.phase === phase.id); if (way) takeRoad(way); else {
    if (place.phases.length > 1 && stopsOf(told())) { // the two ways through time
      const L = [phase, ...story().filter(p => p !== phase)], same = L.every((p, i) => p === place.phases[i]), way = esc(L.filter((p, i) => !L.slice(0, i).some(q => Math.abs(q.year - p.year) < 2)).map(when).join(', ')); $('here').hidden = same; $('parts').hidden = false;
      $('parts').innerHTML = W && !same ? `The guide leads you through every date<span>: ${way}</span>. “${esc(W.begin)}” takes them in order of time.` : same ? `The guide leads you through every date in order<span>: ${way}</span>.` : `The guide starts here and leads you through every date<span>: ${way}</span>. “Start from the beginning” takes them in order of time.`;
    }
    if (clips && !aloud) $('says').textContent = 'You chose to read last time, so the guide shows its words in writing. Tap “Hear the guide” to listen.';
    const n = note(); if (n && (n.i || n.phase !== phase.id)) { const s = place.path[n.phase][n.i]; $('goon').hidden = false; $('goon').textContent = `Go on from “${s.title}”`; $('guide').classList.remove('main'); $('goon').onclick = async () => { voiceOn(); byDate = !!n.byDate; toldTimes.clear(); for (const id of n.told || []) toldTimes.add(id); $('intro').hidden = true; if (phase.id !== n.phase) { setYear(place.phases.find(p => p.id === n.phase).year); await enter(n.phase); if (phase.id !== n.phase || tour) return; } land(); tour = { i: -1 }; put(s); go(n.i); }; }
    forgets(); $('intro').hidden = false; rise();
  } requestAnimationFrame(frame); view.rest(); }
// For checks: hold the clock, stand somewhere, look somewhere, draw n frames of the finish.
const shot = n => { view.gliding = 0; view.trail = null; view.expo = 0; view.reset(); eye = null; for (let i = 0; i < n; i++) draw(); return { ...me, calls: view.calls, triangles: view.tris, exposure: view.expo }; };
window.__heavy = (n = 12) => { const q = {}; view.scene.traverse(m => { if (!m.isMesh || !m.visible || !m.geometry) return; const t = (m.geometry.index?.count ?? m.geometry.attributes.position?.count ?? 0) / 3 * (m.isInstancedMesh ? m.count : 1); const k = [m.userData.element, m.userData.kind || m.name, m.userData.material, m.userData.near === undefined ? 'far' : 'near', Math.round((m.geometry.index?.count || 0) / 3)].join('|'); (q[k] ||= [0, 0])[0] += t; q[k][1] += m.count ?? 1; }); return Object.entries(q).sort((a, b) => b[1][0] - a[1][0]).slice(0, n).map(([k, [t, c]]) => `${(t / 1e6).toFixed(2)} million, ${c} of ${k}`); }; // what weighs most in the last picture
window.__me = () => ({ ...me, yaw, pitch, tour: tour && { i: tour.i, strayed: tour.strayed, road: tour.road?.id, way: tour.way?.id }, moving: !!moving, ratio, expo: view.expo }); window.__late = () => view.late; window.__crews = () => view.peopled && (models[phase.id].userData.crews || []).every(c => c.here) && (models[phase.id].userData.pieces || []).every(p => !p.asked || p.here || p.failed); window.__run = secs => { let t = 0; for (; t < secs && (moving || fly); t += 1 / 30) { step(1 / 30); lens(1 / 30); } for (let i = 0; i < 90; i++) lens(1 / 30); return { still: !moving, took: Math.round(t) }; }; window.__tick = (dt, { walk: k = 0, yaw: a = 0 }) => { yaw += a; if (k) me = walk.move(me, Math.sin(yaw) * k, Math.cos(yaw) * k); return draw(!!(k || a), dt); }; window.__road = async (id, at = '', w = null, i = 0) => { const r = place.roads.find(r => r.id === id); $('intro').hidden = true; if (w) { tour = { i: -1, road: r, way: r.ways.find(q => q.id === w) }; tour.list = tour.way.stops; await go(i); } else { tour = { i: -1, road: r, list: [...r.lead, r.hub] }; await go(r.lead.length); } arrive(trail()[tour.i]); if (at) hub(at); if (ringed) face(ringed.look); return { ...me }; }; window.__fly = (t, n = 1) => { if (!fly) rise(); if (!fly) return null; fly.t = t; return { ...shot(n), ...aloft(me.z + EYE) }; }; window.__film = (t, dt = 1 / 30) => { if (fly) fly.t = t; if (t >= 1) land(); if (dt) draw(true, dt); return fly && aloft(me.z + EYE); }; window.__put = (x, y) => { me = walk.start(x, y); }; window.__stand = (x, y, at, hide, n = 1, z, k = 1) => { land(); view.lens(k); me = walk.start(x, y, z); face(at); moving = null; if (hide) $('intro').hidden = true; return shot(n); }; window.__go = (i, n = 1) => { land(); if (!tour) { $('intro').hidden = true; tour = { i: -1 }; } go(i); arrive(place.path[phase.id][i]); seen = i; view.lens(place.path[phase.id][i].lens || 1); return shot(n); };
