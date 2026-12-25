// The Stories page: a shelf of plates, or one film with its hands-on part, and what is known.
const main = document.getElementById('main'), id = new URLSearchParams(location.search).get('s');
const el = (tag, props = {}, ...kids) => { const n = Object.assign(document.createElement(tag), props); for (const k of ['aria-label', 'aria-pressed']) if (k in props) n.setAttribute(k, props[k]); n.append(...kids.filter(k => k != null)); return n; };
const get = p => fetch(new URL(p, import.meta.url)).then(r => { if (!r.ok) throw Error(`${p}: ${r.status}`); return r.json(); });
const TAG = { drawn: ['imagined', 'drawn'], 'not yet checked': ['not yet checked', 'unchecked'], confirmed: ['confirmed', 'confirmed'], debated: ['debated', 'debated'] };
const clock = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;

function shelf(data) {
  main.append(el('div', { className: 'intro' }, el('h1', { textContent: 'Stories' }), el('p', { textContent: 'Short films that end in your hands. Photographs are real. Anything imagined says so in the corner. When something needs explaining, it is drawn for you. At the end you get to try it, or to walk into the place itself.' })));
  main.append(el('div', { className: 'shelf' }, ...data.stories.map(s => el('a', { href: `?s=${s.id}` }, el('img', { src: `${s.id}/poster.jpg`, alt: '', width: 960, height: 540 }), el('h2', { textContent: s.title }), el('p', { className: 'where', textContent: `${s.place}, ${s.when}` }), el('p', { textContent: s.card })))));
}

async function open(info, data) {
  document.title = `${info.title} · Chronoglobe`;
  const tall = innerWidth / innerHeight < .8, here = p => new URL(`${info.id}/${p}`, import.meta.url), wait = 'Getting the story ready';
  const film = el('video', { playsInline: true, preload: 'none', tabIndex: 0, 'aria-label': `${info.title}. A narrated film. The full text is below.` }); film.setAttribute('playsinline', ''); film.poster = here(tall ? 'poster-tall.jpg' : 'poster.jpg');
  const canvas = el('canvas', { tabIndex: 0, hidden: true }); canvas.setAttribute('role', 'img'); canvas.setAttribute('aria-label', 'A drawing you can change with the controls below.');
  const said = el('p', { className: 'said', 'aria-hidden': 'true' }), start = el('button', { className: 'start', type: 'button', disabled: true }, el('span', { textContent: wait })), enter = info.enter ? el('a', { className: 'start enter', href: info.enter, hidden: true }, el('span', { textContent: 'Enter this world' })) : null, plate = el('div', { className: `plate${tall ? ' tall' : ''}` }, film, canvas, said, start, ...(enter ? [enter] : [])); // a story that leads into a 3D place ends on the picture where the walk opens
  const play = el('button', { type: 'button', className: 'play', textContent: 'Play', disabled: true }), seek = el('input', { type: 'range', min: 0, step: .1, value: 0, disabled: true, 'aria-label': 'Place in the story' }), time = el('span', { className: 'time' }), jump = enter ? el('a', { className: 'jump', href: info.enter, textContent: 'Enter this world' }) : el('button', { type: 'button', textContent: 'Try it yourself', disabled: true }), sound = el('button', { type: 'button', textContent: 'Sound', 'aria-pressed': 'true' }), words = el('button', { type: 'button', textContent: 'Captions', 'aria-pressed': 'true' }), full = el('button', { type: 'button', textContent: 'Full screen' });
  const bar = el('div', { className: 'bar' }, play, seek, time, jump, sound, words, plate.requestFullscreen ? full : null), hands = el('div', { className: 'try' }); hands.style.display = 'none';
  main.append(plate, bar, hands); about(info, data);
  const talk = await get(`${info.id}/words.json`), D = talk.duration; seek.max = D; time.textContent = `0:00 / ${clock(D)}`; document.getElementById('text').append(...talk.lines.map(l => el('p', { textContent: l.text })));

  // The film. It is fetched whole, so that moving about in it works on every phone and server (docs/stories.md).
  let live = false, captions = true, stage, story, failed = false; const light = t => talk.light.filter(x => x <= t).length % 2 === 1;
  function follow() { // the caption, the clock and the slider follow the film
    const t = live ? D : film.currentTime, l = captions && !live && talk.lines.find(l => t >= l.start - .15 && t < l.end + .35), text = l ? l.text : live && story ? story.play.hint : '';
    if (said.textContent !== text) said.textContent = text; said.classList.toggle('light', !live && light(t)); if (!seek.matches(':active')) seek.value = t; seek.setAttribute('aria-valuetext', clock(t)); time.textContent = `${clock(Math.min(t, D))} / ${clock(D)}`;
  }
  let beat = 0; const run = () => { follow(); beat = film.paused ? 0 : requestAnimationFrame(run); };
  function go() { if (failed) return; if (enter) enter.hidden = true; if (live || film.ended || film.currentTime >= D - .1) film.currentTime = 0; show(false); start.style.display = 'none'; film.play().catch(e => { console.warn(e); start.style.display = ''; }); }
  function show(hand) { live = hand; size(); if (hand) plate.after(hands); else bar.after(hands); film.style.visibility = hand ? 'hidden' : ''; canvas.hidden = !hand; hands.style.display = hand ? '' : 'none'; jump.disabled = hand || !stage; play.textContent = hand ? 'Watch again' : film.paused ? 'Play' : 'Pause'; follow(); }
  film.onplay = () => { play.textContent = 'Pause'; beat ||= requestAnimationFrame(run); }; film.onpause = () => { if (!live) play.textContent = 'Play'; }; film.onseeked = follow; film.onended = () => { if (!enter) return handsOn(); enter.hidden = false; play.textContent = 'Watch again'; enter.focus({ preventScroll: true }); };
  play.onclick = () => film.paused || live ? go() : film.pause(); start.onclick = go; film.onclick = () => play.onclick(); full.onclick = () => document.fullscreenElement ? document.exitFullscreen() : plate.requestFullscreen();
  seek.oninput = () => { if (live) show(false); if (enter) enter.hidden = true; start.style.display = 'none'; film.currentTime = Math.min(+seek.value, D - .05); };
  sound.onclick = () => { film.muted = !film.muted; sound.setAttribute('aria-pressed', String(!film.muted)); }; words.onclick = () => { captions = !captions; words.setAttribute('aria-pressed', String(captions)); follow(); };
  document.addEventListener('keydown', e => { if (e.target.closest?.('button,input,a,summary')) return; if (e.key === ' ' || e.key === 'k') { e.preventDefault(); play.onclick(); } else if (!live && e.key === 'ArrowLeft') film.currentTime = Math.max(0, film.currentTime - 5); else if (!live && e.key === 'ArrowRight') film.currentTime = Math.min(D - .05, film.currentTime + 5); });
  document.addEventListener('visibilitychange', () => { if (document.hidden) film.pause(); });

  // The hands-on part is drawn live, on a canvas that takes the film's place.
  let raf = 0, W = 0, H = 0, sharp = 1, slow = 16, last = 0, asked = 0, picked = 0; const wake = () => { raf ||= requestAnimationFrame(tick); };
  function tick(ms) {
    raf = 0; if (!live || !stage) { last = 0; return; } if (last && ms - last < 400) { slow = slow * .92 + (ms - last) * .08; if (slow > 42 && sharp > .5) { sharp *= .8; slow = 20; size(); } } last = ms;
    stage.playing = true; stage.since = (ms - picked) / 1000; stage.clock = (ms - asked) / 1000; stage.frame(D, W, H); wake();
  }
  function handsOn() { film.pause(); if (!stage) { start.style.display = ''; return; } start.style.display = 'none'; asked = picked = performance.now(); show(true); if (tall && !document.fullscreenElement) plate.scrollIntoView({ block: 'start', behavior: 'smooth' }); wake(); }
  if (!enter) jump.onclick = handsOn;
  function panel() {
    const p = story.play; stage.value = p.value; hands.append(el('strong', { textContent: p.label }));
    if (p.choices) { const buttons = p.choices.map((name, i) => el('button', { type: 'button', textContent: name, 'aria-pressed': String(i === p.value), onclick: () => { stage.value = i; picked = performance.now(); buttons.forEach((b, j) => b.setAttribute('aria-pressed', String(i === j))); } })); hands.append(...buttons); }
    else { const out = el('output', { textContent: p.unit(p.value) }), r = el('input', { type: 'range', min: p.min, max: p.max, step: p.step, value: p.value, 'aria-label': p.label, oninput: () => { stage.value = +r.value; out.textContent = p.unit(+r.value); r.setAttribute('aria-valuetext', out.textContent); } }); hands.append(r, out); }
  }
  function size() {
    const big = document.fullscreenElement === plate, max = main.clientWidth, ratio = !tall ? 16 / 9 : live && !big ? 2 / 3 : 9 / 16; let w = Math.min(max, (innerHeight - (!tall ? 130 : live ? 190 : 64)) * ratio); if (!tall) w = Math.max(w, Math.min(max, 480)); if (big) w = Math.min(innerWidth, innerHeight * ratio);
    plate.style.setProperty('--w', `${w}px`); plate.style.setProperty('--h', `${w / ratio}px`); if (!big) bar.style.width = hands.style.width = `${Math.max(w, Math.min(max, 620))}px`; const k = Math.min(devicePixelRatio || 1, 2) * sharp; W = Math.round(w * k); H = Math.round(w / ratio * k);
  }
  document.addEventListener('fullscreenchange', size); addEventListener('resize', size); size(); follow();

  try {
    const r = await fetch(here(tall ? 'film-tall.mp4' : 'film-wide.mp4')); if (!r.ok) throw Error(`film: ${r.status}`); const all = +r.headers.get('content-length') || info.films?.[tall ? 1 : 0] || 0, parts = []; let got = 0;
    if (r.body?.getReader) for (const reader = r.body.getReader(); ;) { const { done, value } = await reader.read(); if (done) break; parts.push(value); got += value.length; if (all) start.firstChild.textContent = `${wait}, ${Math.min(99, Math.floor(got / all * 100))}%`; } else parts.push(await r.arrayBuffer());
    film.preload = 'auto'; film.src = URL.createObjectURL(new Blob(parts, { type: 'video/mp4' })); film.load(); start.disabled = play.disabled = seek.disabled = false; start.firstChild.textContent = `Play the story, ${clock(D)}`;
    film.onerror = () => { failed = true; start.disabled = true; start.style.display = ''; start.firstChild.textContent = 'This device could not play the film. The text is below.'; };
  } catch (e) { console.error(e); failed = true; start.firstChild.textContent = 'The film did not load. The text is below.'; }
  if (!enter) try {
    const [{ Stage }, m] = await Promise.all([import('./stage.mjs'), import(`./${info.id}/story.mjs`)]); story = m.default; stage = await new Stage(canvas, story, false).load(); stage.captions = false; stage.hint = false; panel(); jump.disabled = false; if (film.ended) handsOn();
  } catch (e) { console.error(e); stage = null; jump.textContent = 'Nothing to try on this device'; }
  window.story = { film, stage, go, handsOn, get live() { return live; } };
}

function about(info, data) {
  const link = k => { const s = data.sources[k]; return el('a', { href: s.url, target: '_blank', rel: 'noopener', textContent: s.name, title: `Opened ${s.opened}` }); };
  const claims = info.claims.map(c => { const from = c.sources.flatMap((k, i) => [i ? '; ' : 'Source: ', link(k)]); return el('li', {}, el('span', { className: `tag ${TAG[c.label][1]}`, textContent: TAG[c.label][0] }), el('p', { textContent: c.text }), c.why ? el('p', { className: 'why', textContent: c.why }) : null, from.length ? el('p', { className: 'from' }, ...from) : null); });
  main.append(el('article', { className: 'about' }, el('h1', { textContent: info.title }), el('p', { className: 'where', textContent: `${info.place}, ${info.when}` }), el('p', { className: 'card', textContent: info.card }), el('p', {}, info.enter ? el('a', { href: info.enter, textContent: 'Enter this world: walk through it in 3D' }) : el('a', { href: `../?earth=${info.earth}`, textContent: 'See this moment on the globe' })),
    el('h2', { textContent: 'How do we know?' }), el('ul', { className: 'claims' }, ...claims), el('details', {}, el('summary', { textContent: 'Read the story as text' }), el('div', { id: 'text' })),
    el('p', { className: 'fine', textContent: 'The film is made from photographs, maps, computer pictures and drawings. ' + (info.enter ? 'It was filmed inside the 3D place that you can walk through. ' : 'The part you can try is drawn live in your browser. ') + 'The voice is a computer voice (Kokoro). The music and the other sounds are made in code. ' }, el('a', { href: 'CREDITS.md', textContent: 'Pictures, models, maps and licences' })),
    el('nav', { className: 'more', 'aria-label': 'More stories' }, ...data.stories.filter(s => s.id !== info.id).map(s => el('a', { href: `?s=${s.id}`, textContent: s.title })))));
}

try {
  const data = await get('../data/stories.json'), info = data.stories.find(s => s.id === id);
  if (info) await open(info, data); else shelf(data);
} catch (e) { console.error(e); main.querySelector('.start')?.remove(); main.prepend(el('p', { className: 'plain', textContent: 'This story could not be drawn on this device. The text and its sources are below, if they loaded.' })); }
