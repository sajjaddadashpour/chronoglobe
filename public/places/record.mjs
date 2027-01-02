// The years after the last walk, as a page to read, and then a blank sheet: for a place whose story runs on to living people (`record` in place.json, the words in record.json).
// Fetched only when a visitor comes to it. See "A dated record" in docs/places.md.
const INKS = [['Ink', '#2a1f16'], ['Red earth', '#a5492a'], ['Gold', '#c79a2b'], ['Olive', '#66793a'], ['Water', '#3f7288']];
export function record({ data: d, esc, chip, still, go, again, begin, closed }) {
  const box = document.createElement('dialog'); box.id = 'record'; box.className = 'js'; document.body.append(box);
  const T = d.today, link = s => `<li>${esc(s.says)} <a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.cite)}</a></li>`;
  const leaf = '<svg class="leaf" viewBox="0 0 20 20" role="img" aria-label="A good or quiet day"><path d="M3 17C3 8 8 3 17 3c0 9-5 14-14 14zM3 17l8-8"/></svg>';
  const read = () => `<div class="roll" tabindex="-1"><button class="btn out" type="button" data-to="back">${esc(go)}</button><h2>${esc(d.title)}</h2>${d.intro.map(p => `<p>${esc(p)}</p>`).join('')}<ol>${d.entries.map(e => `<li class="${e.quiet ? 'quiet' : ''}">${e.quiet ? leaf : '<i class="dot"></i>'}<p class="when">${esc(e.when)}</p><h3>${esc(e.title)}</h3><p>${esc(e.text)}</p><details class="backing"><summary>${chip(e)}How we know</summary><ul>${e.sources.map(link).join('')}</ul></details></li>`).join('')}</ol><p class="soft">${esc(d.until)}</p><div class="row"><button class="btn" type="button" data-to="back">${esc(go)}</button><button class="btn main" type="button" data-to="today">Go on to today</button></div></div>`;
  const now = () => `<div class="sheet1"><svg class="hill" viewBox="0 0 1000 300" aria-hidden="true">${T.lines.map(l => `<path pathLength="1" d="${l}"/>`).join('')}</svg><canvas aria-label="A blank sheet to draw on"></canvas><div class="words"><h2>${esc(T.title)}</h2>${T.text.map(p => `<p>${esc(p)}</p>`).join('')}<p class="asked">${esc(T.ask)}</p></div><div class="brushes"><div class="row inks" role="group" aria-label="Colour">${INKS.map(([n, c], i) => `<button type="button" aria-label="${n}" title="${n}" aria-pressed="${!i}" data-ink="${c}" style="--c:${c}"></button>`).join('')}<button class="btn" type="button" data-to="undo" disabled>Take back</button></div><p class="soft">${esc(T.hint)}</p><div class="row"><button class="btn" type="button" data-to="record">The record</button><button class="btn" type="button" data-to="back">${esc(go)}</button><button class="btn" type="button" data-to="begin">${esc(again)}</button></div></div></div>`;
  let strokes = [], at, tidy = () => {};
  function paint() { // a soft brush: the line swells where the hand slows down. What is drawn stays in this page's memory and nowhere else
    const c = box.querySelector('canvas'), g = c.getContext('2d'), undo = box.querySelector('[data-to=undo]'); let ink = INKS[0][1], live = null, W = 1, H = 1;
    const size = () => { const k = Math.min(2, devicePixelRatio || 1); W = c.clientWidth; H = c.clientHeight; c.width = W * k; c.height = H * k; g.scale(k, k); g.lineCap = g.lineJoin = 'round'; for (const s of strokes) for (let i = 0; i < s.p.length; i++) part(s, i); undo.disabled = !strokes.length; };
    const part = (s, i) => { const q = s.p[i], o = s.p[Math.max(0, i - 1)]; g.strokeStyle = s.ink; g.lineWidth = q[2]; g.beginPath(); g.moveTo(o[0] * s.w + (W - s.w) / 2, H - o[1]); g.lineTo(q[0] * s.w + (W - s.w) / 2 + .01, H - q[1]); g.stroke(); }; // measured from the middle and from the foot of the sheet, where the hill is
    const dot = e => { const x = e.offsetX / W, y = H - e.offsetY, o = live.p.at(-1), far = o ? Math.hypot((x - o[0]) * W, y - o[1]) : 0; if (o && far < 1.5) return; live.p.push([x, y, o ? o[2] + (Math.max(1.6, 8 - far * .32) - o[2]) * .3 : 4]); part(live, live.p.length - 1); };
    c.onpointerdown = e => { if (e.button) return; c.setPointerCapture(e.pointerId); live = { ink, w: W, p: [] }; strokes.push(live); dot(e); undo.disabled = false; box.classList.add('drawn'); };
    c.onpointermove = e => { if (live) for (const q of e.getCoalescedEvents?.().length ? e.getCoalescedEvents() : [e]) dot(q); }; c.onpointerup = c.onpointercancel = () => { live = null; };
    box.querySelectorAll('[data-ink]').forEach(b => { b.onclick = () => { ink = b.dataset.ink; box.querySelectorAll('[data-ink]').forEach(q => q.setAttribute('aria-pressed', q === b)); }; }); undo.onclick = () => { strokes.pop(); size(); };
    const w = new ResizeObserver(size); w.observe(c); tidy = () => w.disconnect();
  }
  function show(to) {
    tidy(); tidy = () => {}; at = to; box.setAttribute('aria-label', to === 'today' ? T.title : d.title); box.className = `js ${to}${still ? ' still' : ''}`; box.innerHTML = to === 'today' ? now() : read(); if (to === 'today') paint();
    box.querySelectorAll('[data-to]').forEach(b => { const t = b.dataset.to; if (t !== 'undo') b.onclick = () => t === 'back' ? box.close() : t === 'begin' ? (box.close(), begin()) : show(t); });
    if (!box.open) box.showModal(); box.scrollTop = 0; (box.querySelector('.roll') || box.querySelector('canvas')).focus?.({ preventScroll: true });
  }
  box.onclose = () => { tidy(); closed(at); };
  return Object.assign(show, { box });
}
