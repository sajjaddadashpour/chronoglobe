// Where a visitor can stand. Shared by the viewer and by tools/places/check.mjs, which walks the guided path.
// Plan metres: x east, y north, z up. A step up of STEP or less is climbed; a drop of more than that is refused.
export const STEP = 0.65, RADIUS = 0.32, TALL = 1.75;
const CELL = 8;
// wade: the height below which nobody walks, such as the bed of a river.
// floors: { b: [x0, x1, y0, y1], z } and, for a stair, a: axis with z2 at its far end; u: how thick it is, where a visitor can walk beneath.
// solids: { b, z, h }, posts: { c: [x, y, r], z, h }, bars: { l: [x0, y0, x1, y1, r], z, h } for walls that run at an angle.

export const inPoly = (p, x, y) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > y) !== (p[j][1] > y) && x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; };

// The companies of figures of one phase (`crews` in place.json): their people and tables join the walls, so that nobody walks through them.
export const crews = (place, phase, nav) => { const L = (place.crews || []).filter(c => c.phases.includes(phase)); for (const c of L) { for (const [, x, y, z] of c.who.filter(w => !c.things?.includes(w[0]))) nav.posts.push({ c: [x, y, .2], z, h: z + 1.7, ...(c.reading ? { r: c.reading } : {}) }); for (const [a, b, d, e, z, h] of c.solids || []) nav.solids.push({ b: [a, b, d, e], z, h }); } return L.map(c => ({ ...c })); };

export class Walk {
  constructor(nav, readings = {}) { this.nav = nav; this.set(readings); }
  // readings: element id -> chosen reading. Parts drawn only under another reading do not block or carry.
  set(readings) {
    const on = o => !o.r || Object.values(readings).includes(o.r); this.cells = new Map(); this.levels = null;
    const file = (kind, o, [a, b, c, d]) => { for (let i = Math.floor((a - 1) / CELL); i <= Math.floor((b + 1) / CELL); i++) for (let j = Math.floor((c - 1) / CELL); j <= Math.floor((d + 1) / CELL); j++) { const k = i * 4096 + j; if (!this.cells.has(k)) this.cells.set(k, { floors: [], solids: [], posts: [], bars: [] }); this.cells.get(k)[kind].push(o); } };
    for (const o of this.nav.floors) if (on(o)) file('floors', o, o.b); for (const o of this.nav.solids) if (on(o)) file('solids', o, o.b); for (const o of this.nav.posts) if (on(o)) { const [x, y, r] = o.c; file('posts', o, [x - r, x + r, y - r, y + r]); }
    for (const o of this.nav.bars || []) if (on(o)) { const [a, b, c, d, r] = o.l; file('bars', o, [Math.min(a, c) - r, Math.max(a, c) + r, Math.min(b, d) - r, Math.max(b, d) + r]); }
  }
  near(x, y) { return this.cells.get(Math.floor(x / CELL) * 4096 + Math.floor(y / CELL)) || { floors: [], solids: [], posts: [], bars: [] }; }
  // sail: the level of water that is travelled by boat (in the walk file of a place that has one). Where the bed lies well below it, one sits in a boat.
  ground(x, y) { const b = this.bed(x, y), w = this.nav.sail; return w !== undefined && b < w - .4 ? w + .1 : b; }
  afloat(p) { const w = this.nav.sail; return w !== undefined && Math.abs(p.z - w - .1) < .06 && this.bed(p.x, p.y) < w - .4; }
  bed(x, y) {
    const { xs, ys, h } = this.nav.terrain, at = (a, v) => { let i = 0; while (i < a.length - 2 && a[i + 1] <= v) i++; return [i, Math.max(0, Math.min(1, (v - a[i]) / (a[i + 1] - a[i])))]; };
    const [i, u] = at(xs, x), [j, v] = at(ys, y); return (h[j][i] * (1 - u) + h[j][i + 1] * u) * (1 - v) + (h[j + 1][i] * (1 - u) + h[j + 1][i + 1] * u) * v;
  }
  // Height of one floor or stair here, or null beside it.
  top(f, x, y) { const [a, b, d, e] = f.b; return x < a || x > b || y < d || y > e ? null : f.a ? f.z + (f.z2 - f.z) * (f.a === 'x' ? (x - a) / (b - a) : (y - d) / (e - d)) : f.z; }
  // Height of a mound here (heights above its floor, in centimetres), or null beside it. `s`: solid earth, nobody walks in under it.
  mound(f, x, y) {
    const u = (x - f.x) / f.d, v = (y - f.y) / f.d, i = Math.floor(u), j = Math.floor(v); if (i < 0 || j < 0 || i >= f.w - 1 || j >= f.h.length / f.w - 1) return null; const p = u - i, q = v - j, k = j * f.w + i, h = (f.h[k] * (1 - p) + f.h[k + 1] * p) * (1 - q) + (f.h[k + f.w] * (1 - p) + f.h[k + f.w + 1] * p) * q; return h > 1 ? f.z + h / 100 : null;
  }
  // Highest floor within reach of feet at height z, or null.
  floor(x, y, z) {
    let best = null; const take = f => { if (f <= z + STEP && (best === null || f > best)) best = f; };
    take(this.ground(x, y)); for (const c of this.nav.courts) if (inPoly(c.poly, x, y)) take(c.z);
    for (const f of this.near(x, y).floors) { const h = this.top(f, x, y); if (h !== null) take(h); }
    for (const f of this.nav.fields) { const h = this.mound(f, x, y); if (h !== null) take(h); }
    return best;
  }
  blocked(x, y, z) {
    const lo = z + STEP, hi = z + TALL, near = this.near(x, y);
    for (const s of near.solids) { if (s.h <= lo || s.z >= hi) continue; const [a, b, d, e] = s.b, dx = Math.max(a - x, 0, x - b), dy = Math.max(d - y, 0, y - e); if (dx * dx + dy * dy < RADIUS * RADIUS) return true; }
    for (const p of near.posts) { if (p.h <= lo || p.z >= hi) continue; const r = p.c[2] + RADIUS; if ((x - p.c[0]) ** 2 + (y - p.c[1]) ** 2 < r * r) return true; }
    for (const s of near.bars) { if (s.h <= lo || s.z >= hi) continue; const [a, b, c, d, w] = s.l, ux = c - a, uy = d - b, t = Math.max(0, Math.min(1, ((x - a) * ux + (y - b) * uy) / (ux * ux + uy * uy))), r = w + RADIUS; if ((x - a - ux * t) ** 2 + (y - b - uy * t) ** 2 < r * r) return true; }
    for (const f of this.nav.fields) if (f.s && (this.mound(f, x, y) ?? -1e9) > lo) return true;
    // Platforms and stairs are solid underneath, unless they say how high their underside is: nobody walks into one that is higher than a step.
    return near.floors.some(f => (this.top(f, x, y) ?? -1e9) > lo && (f.u === undefined || this.top(f, x, y) - f.u < hi)) || this.nav.courts.some(c => c.z > lo && inPoly(c.poly, x, y)) && !near.floors.some(f => this.top(f, x, y) !== null);
  }
  // How far one can look from here towards (ux, uy) before a wall stands in the way, up to `far`. Posts do not count.
  sight(x, y, z, ux, uy, far) {
    for (let t = .4; t < far; t += .4) { const X = x + ux * t, Y = y + uy * t; if (this.near(X, Y).solids.some(s => s.z < z && s.h > z && X > s.b[0] && X < s.b[1] && Y > s.b[2] && Y < s.b[3])) return t; }
    return far;
  }
  // Try to move; slides along walls. Returns the new place, or the old one.
  move(p, dx, dy) {
    for (const [mx, my] of [[dx, dy], [dx, 0], [0, dy]]) {
      if (!mx && !my) continue; const x = p.x + mx, y = p.y + my; const edge = this.nav.reach || 1100, h = this.home; if ((Math.abs(x) > edge || Math.abs(y) > edge) && !(h && Math.hypot(x - h[0], y - h[1]) < 500)) continue; // home: where this date begins, for a date that lies far from the middle of the plan
      const z = this.floor(x, y, p.z); if (z === null || p.z - z > STEP || z < this.nav.wade || this.blocked(x, y, z)) continue; return { x, y, z };
    }
    return p;
  }
  // The way on foot from p past every one of pts, as steps [x, y, z] of 12 cm, or null where a wall, a ledge or an edge bars it. The guided walk follows
  // these very steps, so it ends where it was meant to end on a slow computer and on a quick one. A wall that is only brushed is walked round.
  way(p, pts) {
    const out = []; for (const [x, y] of pts) for (let near = 1e9, spent = 0; ;) {
      const d = Math.hypot(x - p.x, y - p.y); if (d < .06) break; const k = Math.min(.12, d) / d, ux = (x - p.x) * k, uy = (y - p.y) * k; if (d < near - .02) { near = d; spent = 0; } else if ((spent += .12) > 2.5) return null;
      let q = null; for (const a of [0, .5, -.5, 1, -1, 1.45, -1.45]) { const c = Math.cos(a), s = Math.sin(a); if (q = this.to(p, ux * c - uy * s, ux * s + uy * c)) break; } if (!q) { if (d > .4) return null; break; } p = q; out.push([p.x, p.y, p.z]);
    } return out;
  }
  to(p, dx, dy) { const x = p.x + dx, y = p.y + dy, z = this.floor(x, y, p.z); return z === null || p.z - z > STEP || this.blocked(x, y, z) ? null : { x, y, z }; }
  // The same spot in this date for a visitor who comes from another one at p, or null when it is no place to stand: far from everything this date shows (`near`: its start
  // and its stops), inside a wall, under the earth, or on ground that lies much higher or lower than before.
  // `loose`: the place says that one stands still while the date changes; then one is set on whatever ground lies there now, and at most a few steps aside.
  kept(p, near, loose = false) {
    if (loose) { if (!near.some(([x, y]) => Math.hypot(x - p.x, y - p.y) < 150)) return null; for (const r of [0, .6, 1.2, 2, 3, 4.5, 6]) for (let k = 0; k < (r ? 12 : 1); k++) { const x = p.x + Math.cos(k * Math.PI / 6) * r, y = p.y + Math.sin(k * Math.PI / 6) * r, g = this.ground(x, y); let s = this.start(x, y, Math.max(p.z, g) + 2); if (s.z === null || g > s.z + STEP) s = this.start(x, y); if (s.z !== null && !this.blocked(s.x, s.y, s.z)) return s; } return null; }
    const s = this.start(p.x, p.y, p.z + 2); if (s.z === null || Math.abs(s.z - p.z) >= 4 || this.ground(p.x, p.y) > s.z + STEP + 2) return null;
    return near.some(([x, y]) => Math.hypot(x - p.x, y - p.y) < 150) && !this.blocked(s.x, s.y, s.z) ? s : null;
  }
  start(x, y, z = 1e6) { return { x, y, z: this.floor(x, y, z) }; } // without z: the highest floor here
}
