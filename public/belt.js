// The belt of 3D places at the foot of the main page (docs/main-page.md). It shows as many tiles as --n says and turns one tile
// at a time, slowly, until someone takes over: a touch, an arrow, a sideways scroll or the Tab key stops it, a mouse on it pauses it.
// With no more places than fit, it is a plain row. `tile(place, extra)` gives the link for one place; `extra` marks the copies.
function makeBelt(nav, places, tile) {
  const EVERY = 4200, GLIDE = 900, count = places.length;
  const belt = nav.querySelector('.belt'), track = belt.firstElementChild, turn = nav.querySelector('.turn');
  const still = matchMedia('(prefers-reduced-motion:reduce)');
  let n = 0, first = 0, anim = null, stopped = false, finger = false, over = false, timer = 0;
  const gap = () => { const [a, b] = track.children; return b ? b.getBoundingClientRect().left - a.getBoundingClientRect().left : 1; };
  const go = x => { belt.scrollLeft = x; };
  const free = on => belt.classList.toggle('free', on); // free: no snapping, while we move it ourselves or hold it between two tiles

  // Three copies of the list stand in a row and we stay in the middle one, so there is always more on both sides.
  function draw() {
    const now = parseInt(getComputedStyle(nav).getPropertyValue('--n')) || 4, turns = count > now;
    if (now !== n) {
      n = now; turn.hidden = !turns; nav.classList.toggle('turns', turns);
      const copy = places.map(p => tile(p, ' aria-hidden="true" tabindex="-1"')).join(''), own = places.map(p => tile(p, '')).join('');
      track.innerHTML = turns ? copy + own + copy : own;
    }
    if (turns) { if (anim) { anim.cancel(); anim = null; } go((count + first) * gap()); }
  }
  function home() { // back into the middle copy: the tiles there look the same, so nobody sees it
    const s = gap(), all = s * count, x = belt.scrollLeft, a = document.activeElement;
    if (belt.contains(a)) { const t = a.getBoundingClientRect(), b = belt.getBoundingClientRect(); if (t.left >= b.left - 2 && t.right <= b.right + 2) { first = Math.round(x / s) % count; return; } } // the tile that holds the keyboard has no focus in its copies: stay with it
    if (x < all - s / 2) go(x + all); else if (x >= 2 * all - s / 2) go(x - all);
    first = Math.round(belt.scrollLeft / s) % count;
  }
  function settle() { // once nothing moves any more: line up with a tile, then go home
    if (finger || anim || count <= n) return;
    const s = gap(), x = belt.scrollLeft, near = Math.round(x / s) * s;
    if (belt.classList.contains('free') && Math.abs(near - x) > 1) return belt.scrollTo({ left: near, behavior: still.matches ? 'auto' : 'smooth' });
    home(); free(false);
  }
  const soon = () => { clearTimeout(timer); timer = setTimeout(settle, 160); };

  // The glide moves the track, not the scroll position, so a finger that comes down meets the tile it sees.
  function glide(k) {
    end(); const d = k * gap();
    if (still.matches) { go(belt.scrollLeft + d); home(); return; }
    free(true); anim = track.animate([{ transform: 'translateX(0)' }, { transform: `translateX(${-d}px)` }], { duration: GLIDE, easing: 'cubic-bezier(.45,0,.25,1)', fill: 'forwards' });
    anim.d = d; anim.onfinish = end;
  }
  function end(at = 1) { // the glide is over, or somebody stops it halfway (at < 1): keep every tile where it is seen
    if (!anim) return; const a = anim; anim = null; a.onfinish = null; a.cancel();
    go(belt.scrollLeft + a.d * (typeof at === 'number' ? at : 1)); if (typeof at !== 'number' || at === 1) { home(); free(false); } else soon();
  }
  const hold = () => { stopped = true; if (anim) end((new DOMMatrix(getComputedStyle(track).transform).e || 0) / -anim.d); };

  belt.addEventListener('touchstart', () => { finger = true; hold(); }, { passive: true });
  for (const e of ['touchend', 'touchcancel']) belt.addEventListener(e, () => { finger = false; soon(); }, { passive: true });
  belt.addEventListener('wheel', e => { if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) hold(); }, { passive: true });
  belt.addEventListener('scroll', soon, { passive: true });
  nav.addEventListener('focusin', e => { if (!e.target.matches(':focus-visible')) return; stopped = true; end(); e.target.scrollIntoView({ block: 'nearest', inline: 'nearest' }); });
  nav.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') { over = true; if (anim) anim.pause(); } });
  nav.addEventListener('pointerleave', () => { over = false; if (anim) anim.play(); });
  const [back, on] = turn.children, far = () => Math.max(1, Math.min(n, count - n));
  back.onclick = () => { stopped = true; glide(-far()); }; on.onclick = () => { stopped = true; glide(far()); };
  const seen = () => { const r = belt.getBoundingClientRect(), e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return e && nav.contains(e); }; // not under the opening page or a card
  setInterval(() => { if (count > n && !stopped && !still.matches && !document.hidden && !over && !finger && !anim && seen()) glide(1); }, EVERY);
  draw(); // before the observer, whose first call would set the belt back under someone who already moved it
  let wide = belt.clientWidth; new ResizeObserver(() => { if (belt.clientWidth !== wide) { wide = belt.clientWidth; draw(); } }).observe(belt);
}
