// The Stories page: a shelf of plates, or one plate with its sound, its hands-on part, and what is known.
const main = document.getElementById('main'), id = new URLSearchParams(location.search).get('s');
const el = (tag, props = {}, ...kids) => { const n = Object.assign(document.createElement(tag), props); for (const k of ['aria-label', 'aria-pressed']) if (k in props) n.setAttribute(k, props[k]); n.append(...kids.filter(k => k != null)); return n; };
const get = p => fetch(new URL(p, import.meta.url)).then(r => { if (!r.ok) throw Error(`${p}: ${r.status}`); return r.json(); });
const TAG = { drawn: ['imagined', 'drawn'], 'not yet checked': ['not yet checked', 'unchecked'], confirmed: ['confirmed', 'confirmed'], debated: ['debated', 'debated'] };
const clock = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;

function shelf(data) {
  main.append(el('div', { className: 'intro' }, el('h1', { textContent: 'Stories' }), el('p', { textContent: 'Short films that end in your hands. Photographs are real. Anything imagined says so in the corner. When something needs explaining, it is drawn for you, and at the end you get to try it.' })));
  main.append(el('div', { className: 'shelf' }, ...data.stories.map(s => el('a', { href: `?s=${s.id}` }, el('img', { src: `${s.id}/poster.jpg`, alt: '', width: 960, height: 540 }), el('h2', { textContent: s.title }), el('p', { className: 'where', textContent: `${s.place}, ${s.when}` }), el('p', { textContent: s.card })))));
}

async function open(info, data) {
  document.title = `${info.title} · Chronoglobe`;
  const canvas = el('canvas', { tabIndex: 0 }); canvas.setAttribute('role', 'img'); canvas.setAttribute('aria-label', `${info.title}. A narrated film. The full text is below.`);
  const start = el('button', { className: 'start', type: 'button', disabled: true }, el('span', { textContent: 'Getting the story ready' })), plate = el('div', { className: 'plate' }, canvas, start);
  const play = el('button', { type: 'button', className: 'play', textContent: 'Play' }), seek = el('input', { type: 'range', min: 0, step: .1, value: 0, 'aria-label': 'Place in the story' }), time = el('span', { className: 'time' }), jump = el('button', { type: 'button', textContent: 'Try it yourself' }), sound = el('button', { type: 'button', textContent: 'Sound', 'aria-pressed': 'true' }), words = el('button', { type: 'button', textContent: 'Captions', 'aria-pressed': 'true' }), full = el('button', { type: 'button', textContent: 'Full screen' });
  const bar = el('div', { className: 'bar' }, play, seek, time, jump, sound, words, plate.requestFullscreen ? full : null), hands = el('div', { className: 'try', hidden: true }); hands.style.display = 'none';
  main.append(plate, bar, hands); about(info, data);

  const [{ Stage }, story] = await Promise.all([import('./stage.mjs'), import(`./${info.id}/story.mjs`).then(m => m.default)]);
  const stage = await new Stage(canvas, story).load(), D = stage.duration, quiet = matchMedia('(prefers-reduced-motion: reduce)').matches; seek.max = D;
  let t = 0, running = false, from = 0, t0 = 0, W = 0, H = 0, sharp = 1, slow = 0, last = 0, asked = 0, picked = 0, drag = null, dirty = true, fresh = true;
  const spin = { yaw: 0, pitch: 0 };

  // Sound through Web Audio, so that no byte-range requests are needed (docs/stories.md).
  let ctx, gain, track, source, loading; const now = () => ctx?.state === 'running' && source ? ctx.currentTime : performance.now() / 1000;
  const prepare = () => { if (!ctx) { const A = window.AudioContext || window.webkitAudioContext; if (!A) return; ctx = new A(); gain = ctx.createGain(); gain.connect(ctx.destination); } ctx.resume?.(); loading ??= stage.bytes(`${info.id}/sound.mp3`).then(b => ctx.decodeAudioData(b)).then(b => { track = b; if (running) begin(); }).catch(() => { sound.disabled = true; sound.textContent = 'No sound'; }); };
  const silence = () => { if (source) { source.onended = null; try { source.stop(); } catch { } source.disconnect(); source = null; } };
  function begin() { const at = t; silence(); if (track && ctx.state === 'running') { source = ctx.createBufferSource(); source.buffer = track; source.connect(gain); source.start(0, Math.min(at, track.duration - .01)); } from = at; t0 = now(); }
  function go() { fresh = false; if (t >= D - .05) t = 0; stage.playing = false; running = true; prepare(); start.hidden = true; start.style.display = 'none'; play.textContent = 'Pause'; begin(); ctx?.resume?.().then(() => { if (running && track && !source) begin(); }); panel(); wake(); }
  function pause() { running = false; silence(); play.textContent = 'Play'; dirty = true; wake(); }
  function handsOn() { fresh = false; pause(); t = D; seek.value = D; start.style.display = 'none'; stage.playing = true; asked = picked = performance.now(); play.textContent = 'Watch again'; panel(); wake(); }
  function panel() {
    hands.style.display = stage.playing ? '' : 'none'; hands.hidden = !stage.playing; jump.disabled = stage.playing; if (!stage.playing || hands.childElementCount) return; const p = story.play; stage.value = p.value; hands.append(el('strong', { textContent: p.label }));
    if (p.choices) { const buttons = p.choices.map((name, i) => el('button', { type: 'button', textContent: name, 'aria-pressed': String(i === p.value), onclick: () => { stage.value = i; picked = performance.now(); buttons.forEach((b, j) => b.setAttribute('aria-pressed', String(i === j))); wake(); } })); hands.append(...buttons); }
    else { const out = el('output', { textContent: p.unit(p.value) }), r = el('input', { type: 'range', min: p.min, max: p.max, step: p.step, value: p.value, 'aria-label': p.label, oninput: () => { stage.value = +r.value; out.textContent = p.unit(+r.value); r.setAttribute('aria-valuetext', out.textContent); dirty = true; wake(); } }); hands.append(r, out); }
  }
  function size() {
    const big = document.fullscreenElement === plate, room = innerHeight, wide = innerWidth, max = big ? wide : main.clientWidth; let ratio = big ? wide / room : wide / room < .8 ? Math.max(.5625, Math.min(.68, max / (room - 150))) : 16 / 9, w = big ? wide : Math.min(max, (room - 130) * ratio); if (!big && ratio > 1) w = Math.max(w, Math.min(max, 480)); const h = big ? room : w / ratio;
    if (!big) { plate.style.width = bar.style.width = hands.style.width = `${w}px`; plate.style.height = `${h}px`; bar.style.width = hands.style.width = `${Math.max(w, Math.min(main.clientWidth, 620))}px`; } const k = Math.min(devicePixelRatio || 1, 2) * sharp; W = Math.round(w * k); H = Math.round(h * k); dirty = true; wake();
  }
  let raf = 0; const wake = () => { raf ||= requestAnimationFrame(tick); };
  function tick(ms) {
    raf = 0; if (running) { t = from + now() - t0; if (t >= D) return handsOn(); if (document.activeElement !== seek || !seek.matches(':active')) seek.value = t; seek.setAttribute('aria-valuetext', clock(t)); }
    time.textContent = `${clock(Math.min(t, D))} / ${clock(D)}`; if (running && !drag) { spin.yaw *= .95; spin.pitch *= .95; } stage.spin.yaw += (spin.yaw - stage.spin.yaw) * .25; stage.spin.pitch += (spin.pitch - stage.spin.pitch) * .25; const turning = Math.abs(spin.yaw - stage.spin.yaw) + Math.abs(spin.pitch - stage.spin.pitch) > .0015;
    const live = running || turning || drag || stage.playing && !(quiet && !story.play.choices); if (!live && !dirty) return;
    stage.since = (ms - picked) / 1000; if (stage.playing) stage.clock = (ms - asked) / 1000; stage.frame(fresh ? 3.2 : t, W, H); dirty = false;
    if (running && last && ms - last < 400) { slow = slow * .92 + (ms - last) * .08; if (slow > 42 && sharp > .5) { sharp *= .8; slow = 20; size(); } } else slow = slow || 16; last = running ? ms : 0; if (live) wake();
  }
  play.onclick = () => running ? pause() : go(); start.onclick = go; jump.onclick = handsOn;
  seek.oninput = () => { fresh = false; t = +seek.value; stage.playing = false; start.style.display = 'none'; panel(); if (running) begin(); else play.textContent = 'Play'; dirty = true; wake(); };
  sound.onclick = () => { const on = sound.getAttribute('aria-pressed') !== 'true'; sound.setAttribute('aria-pressed', String(on)); prepare(); if (gain) gain.gain.value = on ? 1 : 0; };
  words.onclick = () => { stage.captions = !stage.captions; words.setAttribute('aria-pressed', String(stage.captions)); dirty = true; wake(); };
  full.onclick = () => document.fullscreenElement ? document.exitFullscreen() : plate.requestFullscreen();
  canvas.onpointerdown = e => { drag = { x: e.clientX, y: e.clientY, far: 0, yaw: spin.yaw, pitch: spin.pitch, touch: e.pointerType !== 'mouse' }; canvas.setPointerCapture(e.pointerId); };
  canvas.onpointermove = e => { if (!drag) return; const dx = e.clientX - drag.x, dy = e.clientY - drag.y; drag.far = Math.max(drag.far, Math.hypot(dx, dy)); spin.yaw = drag.yaw - dx * .008; if (!drag.touch) spin.pitch = drag.pitch + dy * .006; wake(); };
  canvas.onpointerup = () => { if (drag && drag.far < 5 && !stage.playing) running ? pause() : go(); drag = null; }; canvas.onpointercancel = () => { drag = null; };
  document.addEventListener('keydown', e => { if (e.target.closest?.('button,input,a,summary')) return; if (e.key === ' ' || e.key === 'k') { e.preventDefault(); running ? pause() : go(); } else if (e.target === canvas && e.key === 'ArrowLeft') { spin.yaw -= .2; wake(); } else if (e.target === canvas && e.key === 'ArrowRight') { spin.yaw += .2; wake(); } });
  document.addEventListener('visibilitychange', () => { if (document.hidden && running) pause(); }); document.addEventListener('fullscreenchange', size); addEventListener('resize', size);
  size(); start.disabled = false; start.firstChild.textContent = `Play the story, ${clock(D)}`; time.textContent = `0:00 / ${clock(D)}`; dirty = true; wake();
  document.getElementById('text').append(...stage.talk.lines.map(l => el('p', { textContent: l.text }))); window.story = { stage, go, pause, handsOn, get time() { return t; }, get sharp() { return sharp; }, get hasSound() { return !!track; } };
}

function about(info, data) {
  const link = k => { const s = data.sources[k]; return el('a', { href: s.url, target: '_blank', rel: 'noopener', textContent: s.name, title: `Opened ${s.opened}` }); };
  const claims = info.claims.map(c => { const from = c.sources.flatMap((k, i) => [i ? '; ' : 'Source: ', link(k)]); return el('li', {}, el('span', { className: `tag ${TAG[c.label][1]}`, textContent: TAG[c.label][0] }), el('p', { textContent: c.text }), c.why ? el('p', { className: 'why', textContent: c.why }) : null, from.length ? el('p', { className: 'from' }, ...from) : null); });
  main.append(el('article', { className: 'about' }, el('h1', { textContent: info.title }), el('p', { className: 'where', textContent: `${info.place}, ${info.when}` }), el('p', { className: 'card', textContent: info.card }), el('p', {}, el('a', { href: `../?earth=${info.earth}`, textContent: 'See this moment on the globe' })),
    el('h2', { textContent: 'How do we know?' }), el('ul', { className: 'claims' }, ...claims), el('details', {}, el('summary', { textContent: 'Read the story as text' }), el('div', { id: 'text' })),
    el('p', { className: 'fine', textContent: 'The film is made live in your browser, from photographs, maps and drawings. The voice is a computer voice (Kokoro). The music and pen sounds are made in code. ' }, el('a', { href: 'CREDITS.md', textContent: 'Pictures, models, maps and licences' })),
    el('nav', { className: 'more', 'aria-label': 'More stories' }, ...data.stories.filter(s => s.id !== info.id).map(s => el('a', { href: `?s=${s.id}`, textContent: s.title })))));
}

try {
  const data = await get('../data/stories.json'), info = data.stories.find(s => s.id === id);
  if (info) await open(info, data); else shelf(data);
} catch (e) { console.error(e); main.querySelector('.start')?.remove(); main.prepend(el('p', { className: 'plain', textContent: 'This story could not be drawn on this device. The text and its sources are below, if they loaded.' })); }
