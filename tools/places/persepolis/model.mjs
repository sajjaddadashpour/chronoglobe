// Persepolis, built from measurements. Sizes and their sources are in public/places/persepolis/place.json; a number
// here that no source gives is listed there under "assumed". Positions follow the building outlines (frame.placement).
import { readFileSync } from 'node:fs';
import { Geo, random } from '../lib.mjs';

export const materials = { ground: 'c4b595', rock: 'a39580', limestone: 'd3cbbc', darkstone: '77736c', plaster: 'e2d3b6', mudbrick: 'b3997a', cedar: '86634a', redfloor: '9c3f2c', greyfloor: '9aa294', blue: '2f5f9e', green: '4f8a6a', orange: 'cf7f36', gold: 'c99a3c', ash: '3d3733', charcoal: '231f1d', robe: '8a4b3a', robe2: '466a7a', skin: '9b6b4a' };

const terrain = JSON.parse(readFileSync(new URL('./terrain.json', import.meta.url)));
const PLAIN = -12, FL = .38; // depth of a step (Iranica, terrace stairway)

export function build(S, place) {
  const rnd = random(518), phase = S.phase, lerp = (a, b, t) => a + (b - a) * t;

  // ---------- parts ----------
  function ground() {
    const { xs, ys } = terrain, h = phase === 'before' ? terrain.bare : terrain.cut, g = S.mesh('ground', 'ground'), at = [];
    const H = (r, c) => h[Math.max(0, Math.min(ys.length - 1, r))][Math.max(0, Math.min(xs.length - 1, c))];
    ys.forEach((y, r) => xs.forEach((x, c) => {
      const dx = (H(r, c + 1) - H(r, c - 1)) / ((xs[Math.min(c + 1, xs.length - 1)] - xs[Math.max(c - 1, 0)]) || 1), dy = (H(r + 1, c) - H(r - 1, c)) / ((ys[Math.min(r + 1, ys.length - 1)] - ys[Math.max(r - 1, 0)]) || 1), l = Math.hypot(dx, dy, 1);
      at.push(g.vert(x, y, h[r][c], -dx / l, -dy / l, 1 / l));
    }));
    const W = xs.length;
    for (let r = 0; r + 1 < ys.length; r++) for (let c = 0; c + 1 < W; c++) { const a = at[r * W + c], b = a + 1, d = a + W, e = d + 1; g.i.push(a, b, e, a, e, d); }
    S.nav.terrain = { xs, ys, h };
  }
  // A straight flight. z rises from lo to hi as the coordinate goes from a to b (b may be smaller than a).
  function flight(el, axis, a, b, c0, c1, lo, hi, n, foot, mat = 'limestone') {
    const g = S.mesh(el, mat);
    for (let i = 0; i < n; i++) {
      const p = lerp(a, b, i / n), q = lerp(a, b, (i + 1) / n), z = lerp(lo, hi, (i + 1) / n), u0 = Math.min(p, q), u1 = Math.max(p, q);
      axis === 'x' ? g.box(u0, u1, c0, c1, foot, z) : g.box(c0, c1, u0, u1, foot, z);
    }
    const [m0, m1, z0, z1] = a < b ? [a, b, lo, hi] : [b, a, hi, lo];
    axis === 'x' ? S.ramp(m0, m1, c0, c1, 'x', z0, z1) : S.ramp(c0, c1, m0, m1, 'y', z0, z1);
  }
  const merlon = (w, h, t) => () => { const s = [], k = 4; for (let i = 0; i < k; i++) s.push([-w / 2 + w / 2 * i / k, h * i / k], [-w / 2 + w / 2 * i / k, h * (i + 1) / k]); for (let i = k - 1; i >= 0; i--) s.push([w / 2 - w / 2 * i / k, h * (i + 1) / k], [w / 2 - w / 2 * i / k, h * i / k]); return new Geo().slab(s.filter((p, i) => !i || p[0] !== s[i - 1][0] || p[1] !== s[i - 1][1]), 'x', -t / 2, t / 2); };
  // Low wall with four-stepped teeth between two plan points along x or y.
  function parapet(el, mat, x0, y0, x1, y1, z, { base = .55, h = .75, w = 1.5, t = .5 } = {}) {
    const alongX = Math.abs(x1 - x0) > Math.abs(y1 - y0), L = alongX ? Math.abs(x1 - x0) : Math.abs(y1 - y0), n = Math.max(1, Math.floor(L / (w * 1.12)));
    const X0 = Math.min(x0, x1), X1 = Math.max(x0, x1), Y0 = Math.min(y0, y1), Y1 = Math.max(y0, y1);
    alongX ? S.mesh(el, mat).box(X0, X1, Y0 - t / 2, Y0 + t / 2, z, z + base) : S.mesh(el, mat).box(X0 - t / 2, X0 + t / 2, Y0, Y1, z, z + base);
    for (let i = 0; i < n; i++) { const f = (i + .5) / n; S.put(el, mat, `merlon${w}${h}${t}`, merlon(w, h, t), { x: lerp(x0, x1, f), y: lerp(y0, y1, f), z: z + base, rot: alongX ? 0 : Math.PI / 2 }); }
  }
  function rubble(el, x0, x1, y0, y1, z) {
    const n = Math.ceil((x1 - x0) * (y1 - y0) / 14) || 1;
    for (let i = 0; i < n; i++) { const s = 1.1 + rnd() * 1.5; S.put(el, 'mudbrick', 'mound', () => new Geo().ball(0, 0, 0, 1, 1, .32, 8, 4), { x: lerp(x0, x1, rnd()), y: lerp(y0, y1, rnd()), z: z - .05, rot: rnd() * 6, s }); }
  }
  function brick(el, x0, x1, y0, y1, z0, z1, mat = 'plaster') { // a mud-brick mass, whole, half built or fallen
    const st = S.state(el);
    if (st === 'standing') { S.mesh(el, mat).box(x0, x1, y0, y1, z0, z1); S.solid(x0, x1, y0, y1, z0, z1); return; }
    const g = S.mesh(el, 'mudbrick'), alongX = x1 - x0 > y1 - y0, L = alongX ? x1 - x0 : y1 - y0, n = Math.max(1, Math.round(L / 3.2));
    for (let i = 0; i < n; i++) {
      const a = i / n, b = (i + 1) / n, h = st === 'ruin' ? .35 + rnd() * .95 : (z1 - z0) * (.34 + .16 * Math.round(rnd() * 2) / 2), q = alongX ? [lerp(x0, x1, a), lerp(x0, x1, b), y0, y1] : [x0, x1, lerp(y0, y1, a), lerp(y0, y1, b)];
      g.box(...q, z0, z0 + h); S.solid(...q, z0, z0 + h);
    }
    if (st === 'ruin') rubble(el, x0 - .8, x1 + .8, y0 - .8, y1 + .8, z0);
  }
  // Wall along one axis with doors, windows and niches. Stone frames belong to their own element and outlast the brick.
  function wall(el, frames, axis, c, a, b, t, z0, z1, holes = [], stone = 'darkstone') {
    const R = (u0, u1, v0, v1) => axis === 'x' ? [u0, u1, v0, v1] : [v0, v1, u0, u1], v0 = c - t / 2, v1 = c + t / 2, fr = frames && S.has(frames); let u = a;
    for (const h of [...holes].sort((p, q) => p.at - q.at)) {
      const w = h.w / 2, j = h.j ?? .35, l0 = h.at - w - j, l1 = h.at + w + j, sill = h.sill || 0, top = z0 + sill + h.h, out = fr ? .12 : 0;
      if (S.has(el)) { brick(el, ...R(u, l0, v0, v1), z0, z1); if (S.state(el) === 'standing') { S.mesh(el, 'plaster').box(...R(l0, l1, v0, v1), top + j, z1); if (sill) S.mesh(el, 'plaster').box(...R(l0, l1, v0, v1), z0, z0 + sill); } }
      if (sill) S.solid(...R(l0, l1, v0, v1), z0, z0 + sill);
      if (fr) {
        const g = S.mesh(frames, stone), d = h.deep ?? Math.min(t, 2.6), f0 = c - d / 2 - out, f1 = c + d / 2 + out;
        g.box(...R(l0, l0 + j, f0, f1), z0 + sill, top); g.box(...R(l1 - j, l1, f0, f1), z0 + sill, top); g.box(...R(l0, l1, f0, f1), top, top + j);
        g.box(...R(l0 - .15, l1 + .15, f0 - .15, f1 + .15), top + j, top + j + .35);
        if (h.kind === 'window') g.box(...R(l0, l1, f0, f1), z0 + sill - .3, z0 + sill);
        if (h.kind === 'niche') g.box(...R(l0, l1, c - .2, c + .2), z0 + sill, top);
      }
      if (S.has(el) || fr) { S.solid(...R(l0, l0 + j, v0, v1), z0, top); S.solid(...R(l1 - j, l1, v0, v1), z0, top); }
      if (h.kind === 'niche' && !h.sill) S.solid(...R(l0, l1, c - .2, c + .2), z0, top);
      u = l1;
    }
    if (S.has(el)) brick(el, ...R(u, b, v0, v1), z0, z1);
  }
  const block = (el, x0, x1, y0, y1, z0, z1) => { // closed building with a stepped edge
    if (S.state(el) !== 'ruin') { brick(el, x0, x1, y0, y1, z0, z1); parapet(el, 'plaster', x0 + .3, y0 + .3, x1 - .3, y0 + .3, z1); parapet(el, 'plaster', x0 + .3, y1 - .3, x1 - .3, y1 - .3, z1); parapet(el, 'plaster', x0 + .3, y0 + .3, x0 + .3, y1 - .3, z1); parapet(el, 'plaster', x1 - .3, y0 + .3, x1 - .3, y1 - .3, z1); return; }
    const t = 1.8; brick(el, x0, x1, y0, y0 + t, z0, z1); brick(el, x0, x1, y1 - t, y1, z0, z1); brick(el, x0, x0 + t, y0 + t, y1 - t, z0, z1); brick(el, x1 - t, x1, y0 + t, y1 - t, z0, z1);
    for (let x = x0 + 14; x < x1 - 8; x += 16) brick(el, x, x + 1.4, y0 + t, y1 - t, z0, z1);
  };

  // ---------- columns ----------
  const flute = s => s % 2 ? 1 : .9;
  function bullHalf(kind) { // forepart of a kneeling animal looking along +x; unit = shaft diameter
    const g = new Geo(); g.ball(.62, 0, .55, .62, .44, .55, 10, 5); g.ball(1.0, 0, .98, .34, .3, .52, 8, 5, -.5);
    for (const q of [-1, 1]) { g.box(.55, 1.25, q * .28 - .12, q * .28 + .12, 0, .2); g.ball(1.22, q * .28, .22, .16, .14, .2, 6, 3); }
    if (kind === 'manbull') { g.ball(1.22, 0, 1.45, .25, .24, .3, 8, 5); g.box(1.28, 1.52, -.17, .17, .95, 1.4); g.add(new Geo().lathe([[.0001, 1.6], [.27, 1.6], [.3, 1.95], [.0001, 1.95]], 10), { x: 1.2 }); return g; }
    g.ball(1.28, 0, 1.36, .34, .21, .24, 8, 5, -.6); g.ball(1.52, 0, 1.14, .17, .15, .14, 6, 4, -.6);
    if (kind === 'lion') { g.ball(1.1, 0, 1.28, .36, .36, .4, 8, 5); for (const q of [-1, 1]) g.ball(1.08, q * .22, 1.64, .07, .07, .1, 6, 3); } else for (const q of [-1, 1]) { g.ball(1.1, q * .27, 1.46, .06, .13, .07, 6, 3); g.ball(1.16, q * .14, 1.6, .06, .07, .13, 6, 3, -.7); }
    return g;
  }
  const animal = kind => { const g = new Geo(), h = bullHalf(kind); g.box(-.6, .6, -.42, .42, 0, .95); g.add(h); g.add(h, { mirror: true }); return g; };
  function volutes() { // drooping leaves, palm, and a fluted block with scrolls; height 2.3 shaft diameters
    const g = new Geo(); g.lathe([[.5, 0], [.68, .06], [.66, .3], [.52, .62], [.5, .66]], 20); g.lathe([[.44, .66], [.46, .8], [.62, 1.05], [.6, 1.12], [.4, 1.12]], 20);
    g.box(-.36, .36, -.36, .36, 1.1, 2.3);
    for (const z of [1.28, 2.1]) for (const [x, y] of [[-.5, 0], [.5, 0], [0, -.5], [0, .5]]) { const c = new Geo().lathe([[.0001, -.3], [.17, -.3], [.17, .3], [.0001, .3]], 10), r = new Geo(); for (let j = 0; j < c.p.length; j += 3) { const X = c.p[j], Y = -c.p[j + 2], Z = c.p[j + 1], nx = c.n[j], ny = -c.n[j + 2], nz = c.n[j + 1]; x ? r.vert(X + x, Z, Y + z, nx, nz, ny) : r.vert(Z, X + y, Y + z, nz, nx, ny); } for (let j = 0; j < c.i.length; j += 3) x ? r.i.push(c.i[j], c.i[j + 2], c.i[j + 1]) : r.i.push(c.i[j], c.i[j + 1], c.i[j + 2]); g.add(r); }
    return g;
  }
  // o: H total height, d shaft diameter, base 'bell' | 'plinth', cap 'volute' | 'bull' | 'lion' | 'manbull', el, cap element, turn (animals face along y)
  function column(o, x, y, z, show = 'whole') {
    const { H, d, el, capEl = el, mat = 'limestone' } = o, k = `${H}${d}${o.base}${o.cap}`, bh = o.base === 'bell' ? .95 * d : .7 * d, ch = 1.0 * d + (o.cap === 'volute' ? 2.3 * d : 0), sh = H - bh - ch;
    S.put(el, 'limestone', 'base' + k, () => o.base === 'bell' ? new Geo().lathe([[.86 * d, 0], [.88 * d, .08 * d], [.8 * d, .4 * d], [.62 * d, .68 * d], [.62 * d, .7 * d], [.68 * d, .78 * d], [.62 * d, .95 * d], [.0001, .95 * d]], 24) : new Geo().box(-.85 * d, .85 * d, -.85 * d, .85 * d, 0, .22 * d).box(-.7 * d, .7 * d, -.7 * d, .7 * d, .22 * d, .44 * d).lathe([[.6 * d, .44 * d], [.68 * d, .56 * d], [.6 * d, .7 * d], [.0001, .7 * d]], 20), { x, y, z });
    if (show === 'base') { S.post(x, y, .8 * d, z, z + bh); return; }
    const part = show === 'whole' || show === 'shaft' ? 1 : show; // a number is the share of the shaft that is up
    S.put(el, mat, `shaft${k}${part}`, () => new Geo().lathe([[.5 * d, 0], [lerp(.5, .43, part) * d, sh * part], [.0001, sh * part]], 40, flute), { x, y, z: z + bh });
    S.post(x, y, .75 * d, z, z + H);
    if (show !== 'whole' || !S.has(capEl)) return;
    const rot = o.turn ? Math.PI / 2 : 0;
    if (o.cap === 'volute') S.put(capEl, mat, 'volute' + d, () => new Geo().add(volutes(), { s: d }), { x, y, z: z + bh + sh, rot });
    S.put(capEl, mat, `${o.cap === 'volute' ? 'bull' : o.cap}${d}`, () => new Geo().add(animal(o.cap === 'volute' ? 'bull' : o.cap), { s: d }), { x, y, z: z + H - d, rot });
  }
  const grid = (cx, cy, nx, ny, sx, sy = sx) => { const out = []; for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) out.push([cx + (i - (nx - 1) / 2) * sx, cy + (j - (ny - 1) / 2) * sy]); return out; };
  // Flat roof: beams over the column lines, a boarded ceiling, earth layers and a stepped edge.
  function roof(el, x0, x1, y0, y1, z, { bx = [], by = [], t = 1.5, bw = .55, edge = true, open = null } = {}) {
    if (!S.has(el)) return;
    const c = S.mesh(el, 'cedar'), p = S.mesh(el, 'plaster');
    for (const [y, a, b] of bx) c.box(a, b, y - bw / 2, y + bw / 2, z - .02, z + .5); for (const [x, a, b] of by) c.box(x - bw / 2, x + bw / 2, a, b, z + .1, z + .48);
    c.box(x0, x1, y0, y1, z + .48, z + .66); p.box(x0 - .25, x1 + .25, y0 - .25, y1 + .25, z + .66, z + t);
    if (edge) { const e = .1; parapet(el, 'plaster', x0 + e, y0 + e, x1 - e, y0 + e, z + t); parapet(el, 'plaster', x0 + e, y1 - e, x1 - e, y1 - e, z + t); parapet(el, 'plaster', x0 + e, y0 + e, x0 + e, y1 - e, z + t); parapet(el, 'plaster', x1 - e, y0 + e, x1 - e, y1 - e, z + t); }
  }
  const figure = () => new Geo().slab([[-.17, 0], [.17, 0], [.14, .46], [.2, .56], [.13, .68], [.07, .7], [.09, .8], [.06, .92], [-.06, .92], [-.09, .8], [-.07, .7], [-.13, .68], [-.2, .56], [-.14, .46]], 'x', -.035, .035);
  function person(x, y, z, mat, rot = 0) {
    S.put('people', mat, 'robe', () => new Geo().lathe([[.3, 0], [.27, .5], [.2, 1.0], [.24, 1.32], [.1, 1.45], [.0001, 1.46]], 10), { x, y, z, rot });
    S.put('people', 'skin', 'head', () => new Geo().ball(0, 0, 1.58, .1, .1, .13, 8, 5), { x, y, z, rot }); S.put('people', mat, 'hat', () => new Geo().lathe([[.12, 1.62], [.13, 1.8], [.0001, 1.8]], 10), { x, y, z, rot });
  }
  function ash(x0, x1, y0, y1, z) {
    if (!S.has('ash')) return; S.mesh('ash', 'ash').box(x0, x1, y0, y1, z, z + .05); const n = Math.round((x1 - x0) * (y1 - y0) / 55);
    for (let i = 0; i < n; i++) S.put('ash', 'charcoal', 'beam', () => new Geo().box(-1, 1, -.05, .05, 0, .16), { x: lerp(x0 + 3, x1 - 3, rnd()), y: lerp(y0 + 3, y1 - 3, rnd()), z: z + .04, rot: rnd() * 3.1, s: 1 + rnd() * 1.6 });
    for (let i = 0; i < n / 3; i++) S.put('ash', 'limestone', 'drum', () => { const c = new Geo().lathe([[.0001, -.7], [.62, -.7], [.62, .7], [.0001, .7]], 14), r = new Geo(); for (let j = 0; j < c.p.length; j += 3) r.vert(c.p[j + 1], c.p[j], -c.p[j + 2] + .55, c.n[j + 1], c.n[j], -c.n[j + 2]); for (let j = 0; j < c.i.length; j += 3) r.i.push(c.i[j], c.i[j + 2], c.i[j + 1]); return r; }, { x: lerp(x0 + 3, x1 - 3, rnd()), y: lerp(y0 + 3, y1 - 3, rnd()), z, rot: rnd() * 3.1 });
  }

  // ---------- the place ----------
  ground();
  if (phase === 'before') return;
  const done = phase === 'complete', burned = phase === 'burned', T = place.terrace_outline;

  S.mesh('terrace', 'limestone').prism(T, -17, 0);
  S.nav.court = { poly: T, z: 0 };
  if (S.has('battlement')) for (let i = 0; i < T.length; i++) {
    const [a, b] = [T[i], T[(i + 1) % T.length]], notch = p => p[0] > -40 && p[0] < -30, west = a[0] === b[0] && a[0] < 0, north = a[1] === 230 && b[1] === 230, alongX = a[1] === b[1];
    if (notch(a) && notch(b)) { parapet('battlement', 'limestone', -35.9, 166.1, -35.9, 136.8, 0, { w: 2 }); parapet('battlement', 'limestone', -35.9, 111.2, -35.9, 81.9, 0, { w: 2 }); } else if (west || north || (alongX && a[0] < 0 && b[0] < 0 && a[1] > -200)) { const k = .3; west ? parapet('battlement', 'limestone', a[0] + k, a[1], b[0] + k, b[1], 0, { w: 2 }) : parapet('battlement', 'limestone', a[0], a[1] + (a[1] > 100 && a[1] !== 166.1 ? -k : k), b[0], b[1] + (a[1] > 100 && a[1] !== 166.1 ? -k : k), 0, { w: 2 }); }
  }
  if (S.has('east-wall')) {
    brick('east-wall', 231.5, 235, -225, 230, 0, 7); brick('east-wall', -10, 231.5, -225, -221.6, 0, 7);
    const tower = (x, y) => { brick('east-wall', x - 4, x + 4, y - 4, y + 4, 0, 12); if (done) { for (const s of [-3.7, 3.7]) { parapet('east-wall', 'plaster', x - 3.7, y + s, x + 3.7, y + s, 12); parapet('east-wall', 'plaster', x + s, y - 3.7, x + s, y + 3.7, 12); } } };
    for (let y = -221; y <= 230; y += 45) tower(231, y); for (const x of [6, 54, 102, 150, 194]) tower(x, -221.6);
    if (done) { parapet('east-wall', 'plaster', 234.7, -225, 234.7, 230, 7); parapet('east-wall', 'plaster', -10, -224.7, 231, -224.7, 7); }
  }
  if (S.has('south-stair')) flight('south-stair', 'y', -239, -225, 16, 24, PLAIN, 0, 60, -17);

  // Great stairway: 63 steps out, a landing, 48 steps back. Before it was built its bay in the wall is solid.
  if (S.has('grand-stair')) {
    const el = 'grand-stair', gy = 124, mid = lerp(PLAIN, 0, 63 / 111);
    for (const s of [1, -1]) {
      const y0 = gy + s * (7 + 63 * FL), y1 = gy + s * 42.1, a = Math.min(y0, y1), b = Math.max(y0, y1), top = y0 - s * 48 * FL, t0 = Math.min(gy, top), t1 = Math.max(gy, top);
      flight(el, 'y', gy + s * 7, y0, -49.5, -42.8, PLAIN, mid, 63, -17); S.mesh(el, 'limestone').box(-49.5, -35.6, a, b, -17, mid); S.floor(-49.5, -35.6, a, b, mid);
      flight(el, 'y', y0, top, -42.8, -35.6, mid, 0, 48, -17); S.floor(-42.8, -35.6, t0, t1, 0); if (s > 0) S.mesh(el, 'limestone').box(-42.8, -35.6, gy - (t1 - t0), t1, -17, 0);
      parapet(el, 'limestone', -49.3, y0, -49.3, y1, mid); parapet(el, 'limestone', -42.6, gy + s * 1, -42.6, top, 0);
    }
  } else { S.mesh('terrace', 'limestone').box(-49.5, -35.6, 81.9, 166.1, -17, 0); S.floor(-49.5, -35.6, 81.9, 166.1, 0); }

  // Gate of All Lands
  if (S.has('gate-doors')) {
    const x = -1.5, y = 125, hall = 24.75 / 2, t = 4.4, H = 16.5, door = { w: 3.9, h: 10.5, j: 1.1, deep: t, kind: 'door' }, W = hall + t / 2, z1 = H + 1.2;
    wall('gate-walls', 'gate-doors', 'y', x - W, y - hall, y + hall, t, 0, z1, [{ ...door, at: y }], 'limestone'); wall('gate-walls', 'gate-doors', 'y', x + W, y - hall, y + hall, t, 0, z1, [{ ...door, at: y }], 'limestone');
    wall('gate-walls', 'gate-doors', 'x', y - W, x - hall - t, x + hall + t, t, 0, z1, [{ ...door, at: x }], 'limestone'); wall('gate-walls', null, 'x', y + W, x - hall - t, x + hall + t, t, 0, z1);
    S.mesh('gate-doors', 'greyfloor').box(x - hall, x + hall, y - hall, y + hall, 0, .03);
    const bench = S.mesh('gate-doors', 'limestone'); bench.box(x - hall, x + hall, y + hall - .52, y + hall, 0, .52); for (const s of [-1, 1]) { const a = x + s * hall; for (const [p, q] of [[y - hall, y - 4], [y + 4, y + hall - .52]]) bench.box(Math.min(a, a - s * .52), Math.max(a, a - s * .52), p, q, 0, .52); }
    if (done) for (const [m, z] of [['blue', 1.6], ['orange', 2.2], ['green', 2.8], ['blue', 13.2], ['orange', 13.8]]) { const g = S.mesh('gate-walls', m); g.box(x - hall, x + hall, y + hall - .06, y + hall, z, z + .5); for (const s of [-1, 1]) for (const [p, q] of [[y - hall, y - 3.4], [y + 3.4, y + hall]]) g.box(x + s * hall - .06, x + s * hall + .06, p, q, z, z + .5); for (const [p, q] of [[x - hall, x - 3.4], [x + 3.4, x + hall]]) g.box(p, q, y - hall, y - hall + .06, z, z + .5); }
    for (const s of [-1, 1]) for (const e of [-1, 1]) S.put('gate-doors', 'limestone', 'guardian' + s, () => { // west: bulls; east: winged, man-headed
      const g = new Geo(), man = s > 0; // chest and forelegs stand out in front of the jamb; the flank runs back along the passage
      g.slab([[-3.4, 2.5], [.7, 2.3], [1.15, 2.9], [1.2, 4.2], [.75, 5.1], [-.4, 5.0], [-1.2, 4.55], [-3.3, 4.5], [-3.6, 4.0]], 'x', -.58, .58); g.ball(.75, 0, 3.55, .72, .7, 1.2, 14, 8);
      for (const q of [-1, 1]) { g.lathe([[.0001, 0], [.3, 0], [.3, .3], [.19, .42], [.2, 1.3], [.25, 1.5], [.3, 2.8], [.0001, 2.9]], 10); const n = 10 * 7 * 4 * 3; for (let j = g.p.length - n; j < g.p.length; j += 3) { g.p[j] += .8; g.p[j + 2] += q * .33; } g.slab([[-3.35, 0], [-2.75, 0], [-2.85, 1.2], [-2.45, 2.7], [-3.4, 2.7], [-3.2, 1.3]], 'x', q * .36 - .2, q * .36 + .2); }
      for (let i = 0; i < 5; i++) g.box(.7 + i * .06, 1.32, -.42 + i * .03, .42 - i * .03, 2.7 + i * .3, 2.92 + i * .3); // rows of curls on the chest
      if (man) { g.ball(.95, 0, 5.45, .42, .4, .55, 12, 8); g.box(1.1, 1.48, -.3, .3, 4.35, 5.3); const c = new Geo().lathe([[.0001, 5.8], [.45, 5.8], [.5, 6.55], [.0001, 6.6]], 16); g.add(c, { x: .92 }); for (const q of [-1, 1]) for (let i = 0; i < 7; i++) g.box(-3.3 + i * .3, -.3 - i * .02, q * .64 - .08, q * .64 + .08, 3.5 + i * .36, 3.8 + i * .36); }
      else { g.ball(1.0, 0, 5.25, .5, .38, .5, 12, 7, -.5); g.ball(1.38, 0, 4.82, .4, .27, .27, 10, 6, -.95); g.box(1.52, 1.74, -.2, .2, 4.32, 4.62); for (const q of [-1, 1]) { g.ball(.78, q * .52, 5.22, .09, .25, .09, 8, 4); g.ball(.98, q * .32, 5.68, .08, .24, .09, 8, 4); g.ball(1.02, q * .52, 5.86, .07, .08, .22, 8, 4); g.ball(1.35, q * .24, 5.08, .06, .05, .06, 6, 3); } }
      return g; }, { x: x + s * (W + 1.6), y: y + e * 2.65, z: 0, rot: s > 0 ? 0 : Math.PI });
    for (const s of [-1, 1]) for (const e of [-1, 1]) S.solid(...(s > 0 ? [x + W - 2, x + W + 3.4] : [x - W - 3.4, x - W + 2]), y + e * 2.65 - .7, y + e * 2.65 + .7, 0, 6);
    grid(x, y, 2, 2, 9.2).forEach(([a, b], i) => column({ H, d: 1.45, base: 'bell', cap: 'volute', el: 'gate-columns' }, a, b, 0, burned ? (i < 2 ? 'shaft' : 'base') : 'whole'));
    const lines = [y - 4.6, y + 4.6].map(q => [q, x - hall, x + hall]); roof('gate-roof', x - hall - t, x + hall + t, y - hall - t, y + hall + t, H, { bx: lines, by: [-3, -2, -1, 0, 1, 2, 3].map(i => [x + i * 3.1, y - hall, y + hall]), t: 1.7, bw: .7 });
    ash(x - hall + 1, x + hall - 1, y - hall + 1, y + hall - 1, .03);
    for (const s of [-1, 1]) brick('army-street', 20, 107.3, y + s * (4.85 + .8) - .8, y + s * (4.85 + .8) + .8, 0, 6);
  }

  // Apadana
  {
    const cx = .9, cy = -5.5, z = 3, H = 19.5, p = 60 / 7, hall = 30, t = 5.32, o = hall + t, dep = 21.2, N = 57, Ee = 64.5, L = 81.67 / 2;
    S.mesh('apadana-podium', 'limestone').box(-62.8, Ee, -54.2, N, 0, z); S.mesh('apadana-podium', 'greyfloor').box(cx - hall, cx + hall, cy - hall, cy + hall, z, z + .03); S.floor(-62.8, Ee, -54.2, N, z); S.solid(-62.7, Ee - .1, -54.1, N - .1, 0, z - .4);
    const zt = z + H + .1, door = { w: 4.4, h: 15, j: .5, kind: 'door' }, win = { w: 2, h: 4, sill: 2, j: .35, kind: 'window' };
    wall('apadana-walls', null, 'x', cy + hall + t / 2, cx - o, cx + o, t, z, zt, [...[-1, 1].map(i => ({ ...door, at: cx + i * p })), ...[-3, -2, 0, 2, 3].map(i => ({ ...win, at: cx + i * p }))]);
    for (const s of [-1, 1]) wall('apadana-walls', null, 'y', cx + s * (hall + t / 2), cy - hall, cy + hall, t, z, zt, [{ ...door, at: cy }, ...[-3, -2, -1, 1, 2, 3].map(i => ({ ...win, at: cy + i * p }))]);
    wall('apadana-walls', null, 'x', cy - hall - t / 2, cx - o, cx + o, t, z, zt);
    for (const s of [-1, 1]) { brick('apadana-walls', Math.min(cx + s * o, cx + s * (o + dep)), Math.max(cx + s * o, cx + s * (o + dep)), cy + o, cy + o + dep, z, zt); brick('apadana-walls', Math.min(cx + s * o, cx + s * (o + dep)), Math.max(cx + s * o, cx + s * (o + dep)), -54.2, cy - o, z, zt); }
    brick('apadana-walls', cx - o, cx + o, -54.2, cy - o, z, zt);
    if (S.has('apadana-doors')) for (const i of [-1, 1]) for (const s of [-1, 1]) { const u = cx + i * p + s * 2.25; S.mesh('apadana-doors', 'cedar').box(u - .09, u + .09, cy + hall - 2, cy + hall + .2, z, z + 14.8); for (let k = 0; k < 6; k++) S.mesh('apadana-doors', 'gold').box(u - .12, u + .12, cy + hall - 2, cy + hall + .22, z + .5 + k * 2.7, z + .8 + k * 2.7); }
    const C = { H, d: 1.6, el: 'apadana-columns', capEl: 'apadana-capitals' }, all = [];
    for (const q of grid(cx, cy, 6, 6, p)) all.push([{ ...C, base: 'plinth', cap: 'volute' }, q]);
    for (const q of grid(cx, cy + o + p * 1.5, 6, 2, p)) all.push([{ ...C, base: 'bell', cap: 'volute' }, q]);
    for (const q of grid(cx + o + p * 1.5, cy, 2, 6, p)) all.push([{ ...C, base: 'bell', cap: 'lion', turn: true }, q]);
    for (const q of grid(cx - o - p * 1.5, cy, 2, 6, p)) all.push([{ ...C, base: 'bell', cap: 'bull', turn: true }, q]);
    const stands = new Set([8, 14, 15, 37, 40, 49, 52, 55, 57, 60, 63, 66, 70]); // thirteen; which ones is assumed
    all.forEach(([k, [x, y]], i) => column(k, x, y, z, burned ? (stands.has(i) ? 'shaft' : 'base') : done ? 'whole' : i % 5 === 0 ? 'shaft' : i % 3 === 0 ? .5 : 'base'));
    const rows = [-2.5, -1.5, -.5, .5, 1.5, 2.5], bx = [], by = [];
    for (const r of rows) { bx.push([cy + r * p, cx - hall, cx + hall]); by.push([cx + r * p, cy - hall, cy + hall], [cx + r * p, cy + o, cy + o + dep]); }
    for (const r of [1, 2]) { bx.push([cy + o + r * p, cx - o, cx + o]); for (const s of [-1, 1]) by.push([cx + s * (o + r * p), cy - o, cy + o]); } for (const r of rows) for (const s of [-1, 1]) bx.push([cy + r * p, Math.min(cx + s * o, cx + s * (o + dep)), Math.max(cx + s * o, cx + s * (o + dep))]);
    for (let i = -20; i <= 20; i++) if (i % 3) { const u = cx + i * p / 3; if (Math.abs(u - cx) < hall) by.push([u, cy - hall, cy + hall]); }
    roof('apadana-roof', cx - o - dep, cx + o + dep, -54.2, cy + o + dep, z + H, { bx, by, t: 2.5, bw: .6 });
    ash(cx - hall + 1, cx + hall - 1, cy - hall + 1, cy + hall - 1, z + .03);

    // Two carved stairways: long outer flights beside the podium, short inner flights in front.
    if (S.has('apadana-stairs')) for (const side of ['n', 'e']) {
      const g = (m = 'limestone') => S.mesh('apadana-stairs', m), c = side === 'n' ? cx : cy, e = side === 'n' ? N : Ee, el = 'apadana-stairs', run = 30 * FL, Q = side === 'n' ? (u0, u1, v0, v1) => [c + u0, c + u1, e + v0, e + v1] : (u0, u1, v0, v1) => [e + v0, e + v1, c + u0, c + u1], ax = side === 'n' ? 'x' : 'y';
      const para = (u0, u1, v, zz) => side === 'n' ? parapet(el, 'limestone', c + u0, e + v, c + u1, e + v, zz) : parapet(el, 'limestone', e + v, c + u0, e + v, c + u1, zz);
      g().box(...Q(-L + run, L - run, 0, 4), 0, z); S.floor(...Q(-L + run, L - run, 0, 4), z); g().box(...Q(-4, 4, 4, 8), 0, z); S.floor(...Q(-4, 4, 4, 8), z); S.solid(...Q(-L + run + .1, L - run - .1, .1, 3.9), 0, z - .4);
      for (const s of [-1, 1]) {
        flight(el, ax, c + s * L, c + s * (L - run), e, e + 4, 0, z, 30, 0); flight(el, ax, c + s * (4 + run), c + s * 4, e + 4, e + 8, 0, z, 30, 0);
        const [a, b] = s > 0 ? [4 + run, L - run] : [-L + run, -4 - run]; para(a, b, 3.75, z);
        S.reading = 'painted'; g('blue').box(...Q(a + .3, b - .3, 4, 4.05), .35, 2.85); S.reading = null;
        for (let r = 0; r < 3; r++) { g().box(...Q(a, b, 4, 4.12), .3 + r * .87, .38 + r * .87); for (let u = a + .7; u < b - .5; u += .62) S.put('apadana-figures', 'limestone', 'relief', figure, { x: side === 'n' ? c + u : e + 4.08, y: side === 'n' ? e + 4.08 : c + u, z: .4 + r * .87, rot: side === 'n' ? 0 : Math.PI / 2, s: .84 }); }
        S.reading = 'painted'; g('blue').box(...Q(s > 0 ? .4 : -3.8, s > 0 ? 3.8 : -.4, 8, 8.05), .35, 2.85); S.reading = null;
        for (const u of [.9, 1.7, 2.5, 3.3]) S.put('apadana-figures', 'limestone', 'guard', figure, { x: side === 'n' ? c + s * u : e + 8.08, y: side === 'n' ? e + 8.08 : c + s * u, z: .4, rot: side === 'n' ? 0 : Math.PI / 2, s: 2.4 });
      }
      para(-4, 4, 7.75, z);
    }
  }

  // Palace of Darius
  {
    const cx = -22.1, z = 2.6, x0 = -38.7, x1 = -5.5, y0 = -99.6, y1 = -55.6, hy = -75.5, h = 7.75, t = 1.5, H = 7.2, zt = z + H + .05, W = h + t / 2;
    S.mesh('tachara-platform', 'limestone').box(x0, x1, y0, y1, 0, z); S.floor(x0, x1, y0, y1, z); S.solid(x0 + .1, x1 - .1, y0 + .1, y1 - .1, 0, z - .4);
    S.mesh('tachara-floor', 'redfloor').box(cx - h, cx + h, hy - h, hy + h, z, z + .03); S.mesh('tachara-floor', 'redfloor').box(cx - h - t, cx + h + t, y0 + 2.6, hy - h - t, z, z + .03);
    const door = { w: 1.7, h: 4.6, j: .4, kind: 'door' }, win = { w: 1.5, h: 2.6, sill: 1.1, j: .35, kind: 'window' }, nic = { ...win, kind: 'niche' };
    wall('tachara-walls', 'tachara-frames', 'x', hy - W, cx - h - t, cx + h + t, t, z, zt, [{ ...door, at: cx }, ...[-6, -3, 3, 6].map(u => ({ ...win, at: cx + u }))]);
    wall('tachara-walls', 'tachara-frames', 'x', hy + W, cx - h - t, cx + h + t, t, z, zt, [...[-4.6, 4.6].map(u => ({ ...door, kind: 'niche', at: cx + u })), ...[-1.4, 1.4].map(u => ({ ...nic, at: cx + u }))]);
    for (const s of [-1, 1]) { wall('tachara-walls', 'tachara-frames', 'y', cx + s * W, hy - h, hy + h, t, z, zt, [{ ...door, kind: 'niche', at: hy }, ...[-5, 5].map(u => ({ ...nic, at: hy + u }))]); if (!burned) brick('tachara-walls', Math.min(cx + s * (h + t), cx + s * 16.6), Math.max(cx + s * (h + t), cx + s * 16.6), hy - h - t - 10, y1, z, zt); }
    if (!burned) brick('tachara-walls', cx - h - t, cx + h + t, hy + h + t, y1, z, zt);
    if (S.has('tachara-columns')) { const C = { H, d: .75, base: 'plinth', cap: 'bull', el: 'tachara-columns', mat: 'plaster' }; for (const [x, y] of grid(cx, hy, 4, 3, 3.1, 3.9)) column(C, x, y, z); for (const [x, y] of grid(cx, hy - h - t - 5.3, 4, 2, 4.2, 4)) column(C, x, y, z); }
    roof('tachara-roof', x0, x1, hy - h - t - 9.6, y1, z + H, { t: 1.2, bw: .4, bx: [...[-1, 0, 1].map(i => [hy + i * 3.9, cx - h, cx + h]), ...[-3.3, -7.3].map(u => [hy - h - t + u, cx - h - t, cx + h + t])], by: [-4, -3, -2, -1, 0, 1, 2, 3, 4].map(i => [cx + i * 1.7, hy - h, hy + h]) });
    for (const s of [-1, 1]) flight('tachara-platform', 'x', cx + s * (3 + 26 * FL), cx + s * 3, y0 - 3, y0, 0, z, 26, 0); S.mesh('tachara-platform', 'limestone').box(cx - 3, cx + 3, y0 - 3, y0, 0, z); S.floor(cx - 3, cx + 3, y0 - 3, y0, z);
  }

  // Central Palace. In the c. 500 BCE phase its platform is drawn only under the early dating.
  {
    if (phase === 'building') S.reading = 'early';
    const cx = 79.4, cy = -79, z = 2.6, h = 7.73, t = 1.8, W = h + t / 2, H = 8.4, zt = z + H + .05, x0 = 68.2, x1 = 90.6, y0 = -98.6, y1 = -59.7;
    S.mesh('tripylon-base', 'limestone').box(x0, x1, y0, y1, 0, z); S.floor(x0, x1, y0, y1, z); S.solid(x0 + .1, x1 - .1, y0 + .1, y1 - .1, 0, z - .4);
    for (const s of [-1, 1]) flight('tripylon-base', 'x', cx + s * (3 + 26 * FL), cx + s * 3, y1, y1 + 3.4, 0, z, 26, 0); S.mesh('tripylon-base', 'limestone').box(cx - 3, cx + 3, y1, y1 + 3.4, 0, z); S.floor(cx - 3, cx + 3, y1, y1 + 3.4, z);
    S.reading = null;
    if (S.has('tripylon-frames')) {
      const door = { w: 2.1, h: 5.6, j: .5, kind: 'door' };
      wall('tripylon-walls', 'tripylon-frames', 'x', cy + W, x0, x1, t, z, zt, [{ ...door, at: cx }]); wall('tripylon-walls', 'tripylon-frames', 'x', cy - W, x0, x1, t, z, zt, [{ ...door, at: cx }]);
      wall('tripylon-walls', 'tripylon-frames', 'y', cx + W, cy - h, cy + h, t, z, zt, [{ ...door, at: cy }]); wall('tripylon-walls', null, 'y', cx - W, cy - h, cy + h, t, z, zt);
      const C = { H, d: .9, base: 'bell', cap: 'bull', el: 'tripylon-walls' }, sh = burned ? 'base' : 'whole'; for (const [x, y] of grid(cx, cy, 2, 2, 6)) column(C, x, y, z, sh); for (const s of [-1, 1]) for (const [x, y] of grid(cx, cy + s * (h + t + 4.6), 2, 1, 7)) column({ ...C, cap: 'manbull' }, x, y, z, sh);
      if (done) { roof('tripylon-walls', x0, x1, y0 + 2.5, y1 - 2.5, z + H, { t: 1.3, bw: .5, bx: [-3, 3, h + t + 4.6, -(h + t + 4.6)].map(u => [cy + u, x0, x1]), by: [-3, -2, -1, 0, 1, 2, 3].map(i => [cx + i * 2, cy - h, cy + h]) }); for (const s of [-1, 1]) brick('tripylon-walls', Math.min(cx + s * 9.6, cx + s * 11.2), Math.max(cx + s * 9.6, cx + s * 11.2), cy + h + t, y1 - 2.6, z, zt); }
    }
  }

  // Hundred Column Hall
  if (S.has('hundred-columns')) {
    const cx = 145.45, cy = -27.1, h = 34.25, t = 2.8, W = h + t / 2, H = 14, p = 68.5 / 11, zt = H + .05;
    const door = { w: 3, h: 9, j: .6, kind: 'door', deep: t }, win = { w: 1.7, h: 3, sill: 1.6, j: .4, kind: 'window' }, nic = { ...win, kind: 'niche' };
    const set = (c, n) => [...[-2, 2].map(i => ({ ...door, at: c + i * p })), ...(n ? [-3, -1, 0, 1, 3] : [-1, 1]).map(i => ({ ...win, at: c + i * p })), ...(n ? [-4, 4] : [-4, 0, 4]).map(i => ({ ...nic, at: c + i * p }))];
    wall('hundred-walls', 'hundred-frames', 'x', cy + W, cx - h - t, cx + h + t, t, 0, zt, set(cx, true)); wall('hundred-walls', 'hundred-frames', 'x', cy - W, cx - h - t, cx + h + t, t, 0, zt, set(cx)); for (const s of [-1, 1]) wall('hundred-walls', 'hundred-frames', 'y', cx + s * W, cy - h, cy + h, t, 0, zt, set(cy));
    const C = { H, d: 1.15, base: 'bell', cap: 'bull', el: 'hundred-columns', capEl: 'hundred-capitals' }, sh = burned ? 'base' : 'whole', py = cy + h + t;
    for (const [x, y] of grid(cx, cy, 10, 10, p)) column(C, x, y, 0, sh); for (const [x, y] of grid(cx, py + 9.3, 8, 2, 8, 7)) column({ ...C, cap: 'manbull' }, x, y, 0, sh);
    for (const s of [-1, 1]) { const x = cx + s * 35; brick('hundred-walls', x - 2, x + 2, py, py + 14.5, 0, zt); if (S.has('hundred-capitals')) S.put('hundred-capitals', 'limestone', 'porchbull', () => new Geo().box(-1.5, 1.4, -1, 1, 0, 1.4).add(bullHalf('bull'), { s: 2.5, z: 1.4 }), { x, y: py + 16, z: 0, rot: Math.PI / 2 }); S.solid(x - 1.2, x + 1.2, py + 14.5, py + 20, 0, 5); }
    const u = [-4.5, -3.5, -2.5, -1.5, -.5, .5, 1.5, 2.5, 3.5, 4.5].map(i => i * p); roof('hundred-roof', cx - h - t, cx + h + t, cy - h - t, py + 14.5, H, { t: 1.8, bw: .5, bx: [...u.map(q => [cy + q, cx - h, cx + h]), [py + 5.8, cx - 33, cx + 33], [py + 12.8, cx - 33, cx + 33]], by: [...u.map(q => [cx + q, cy - h, cy + h]), ...u.map(q => [cx + q + p / 2, cy - h, cy + h]), ...u.map(q => [cx + q, py, py + 14.5])] });
    ash(cx - h + 1, cx + h - 1, cy - h + 1, cy + h - 1, 0);
  }

  // Palace of Xerxes
  if (S.has('hadish-platform')) {
    const cx = 22.1, cy = -146, z = 6, h = 18.25, t = 1.45, W = h + t / 2, H = 11, p = 36.5 / 7, zt = z + H + .05, x0 = -6.4, x1 = 50.6, y0 = -179.9, y1 = -106.2;
    S.mesh('hadish-platform', 'rock').box(x0, x1, y0, y1, 0, z - .4); S.mesh('hadish-platform', 'limestone').box(x0, x1, y0, y1, z - .4, z); S.floor(x0, x1, y0, y1, z); S.solid(x0 + .1, x1 - .1, y0 + .1, y1 - .1, 0, z - .4);
    flight('hadish-platform', 'x', x0 - 11.4, x0, -121, -115, 0, z, 30, 0); flight('hadish-platform', 'x', x1 + 11.4, x1, -121, -115, 0, z, 30, 0);
    const door = { w: 2.2, h: 6, j: .5, kind: 'door' }, win = { w: 1.6, h: 3, sill: 1.2, j: .4, kind: 'window' }, nic = { ...win, kind: 'niche' }, at = (c, k, L) => L.map(i => ({ ...k, at: c + i * p }));
    wall('hadish-walls', 'hadish-frames', 'x', cy + W, cx - h - t, cx + h + t, t, z, zt, [...at(cx, door, [-1, 1]), ...at(cx, win, [-3, -2, 0, 2, 3])]); wall('hadish-walls', 'hadish-frames', 'x', cy - W, cx - h - t, cx + h + t, t, z, zt, [...at(cx, door, [0]), ...at(cx, win, [-3, -2, -1, 1, 2, 3])]);
    for (const s of [-1, 1]) { wall('hadish-walls', 'hadish-frames', 'y', cx + s * W, cy - h, cy + h, t, z, zt, [...at(cy, { ...door, kind: 'niche' }, [0]), ...at(cy, win, [-2, -1, 1, 2]), ...at(cy, nic, [-3, 3])]); if (done) brick('hadish-walls', ...(s < 0 ? [x0 + .4, cx - h - t] : [cx + h + t, x1 - .4]), cy - h - t, cy + h + t, z, zt - 1.5); else brick('hadish-walls', ...(s < 0 ? [x0 + .4, x0 + 2] : [x1 - 2, x1 - .4]), cy - h - t, cy + h + t, z, zt); }
    if (S.has('hadish-columns')) { const C = { H, d: .95, base: 'plinth', cap: 'bull', el: 'hadish-columns' }; for (const [x, y] of grid(cx, cy, 6, 6, p)) column(C, x, y, z); for (const [x, y] of grid(cx, cy + h + t + 7, 6, 2, p * 1.08, 5.4)) column(C, x, y, z); }
    const r = [-2.5, -1.5, -.5, .5, 1.5, 2.5].map(i => i * p); roof('hadish-roof', cx - h - t, cx + h + t, cy - h - t, cy + h + t + 11, z + H, { t: 1.4, bw: .45, bx: [...r.map(q => [cy + q, cx - h, cx + h]), ...[4.3, 9.7].map(q => [cy + h + t + q, cx - h - t, cx + h + t])], by: r.map(q => [cx + q, cy - h, cy + h]) });
    ash(cx - h + 1, cx + h - 1, cy - h + 1, cy + h - 1, z);
  }
  if (S.has('palace-h')) { S.mesh('palace-h', 'limestone').box(-53.4, -6.4, -180.8, -140, 0, 1.5); S.floor(-53.4, -6.4, -180.8, -140, 1.5); S.solid(-53.3, -6.5, -180.7, -140.1, 0, 1.1); parapet('palace-h', 'limestone', -53.1, -180.8, -53.1, -140, 1.5, { w: 2.2, h: 1.1 }); parapet('palace-h', 'limestone', -53.1, -180.5, -10, -180.5, 1.5, { w: 2.2, h: 1.1 }); }
  if (S.has('harem-main')) {
    const cx = 116.1, w = 18.1, y1 = -124.8, H = 7.5, el = 'harem-main', t = 1.6, hy = -149, hh = 9.6, door = { w: 1.9, h: 5, j: .4, kind: 'door' }, win = { w: 1.5, h: 2.6, sill: 1.1, j: .35, kind: 'window' }, C = { H, d: .8, base: 'bell', cap: 'bull', el }, sh = burned ? 'base' : 'whole';
    wall(el, null, 'x', hy + hh + t / 2, cx - w, cx + w, t, 0, H + .05, [...[-3, 3].map(u => ({ ...door, at: cx + u })), ...[-8, 8].map(u => ({ ...win, at: cx + u }))]); wall(el, null, 'x', hy - hh - t / 2, cx - w, cx + w, t, 0, H + .05);
    for (const s of [-1, 1]) brick(el, ...(s < 0 ? [cx - w, cx - 12] : [cx + 12, cx + w]), hy - hh, y1, 0, H + .05);
    for (const [x, y] of grid(cx, hy, 4, 3, 4.9, 4.9)) column(C, x, y, 0, sh); for (const [x, y] of grid(cx, y1 - 6.2, 4, 2, 4.9, 4.4)) column(C, x, y, 0, sh);
    block(el, cx - w, cx + w, -208.3, hy - hh - t, 0, H + 1); if (done) roof(el, cx - w, cx + w, hy - hh - t, y1, H, { t: 1.2, bw: .4, bx: [...[-1, 0, 1].map(i => [hy + i * 4.9, cx - 12, cx + 12]), ...[-8.4, -4].map(u => [y1 + u, cx - 12, cx + 12])], by: [-5, -3, -1, 1, 3, 5].map(i => [cx + i * 2, hy - hh, hy + hh]) });
  }
  if (S.has('harem-west')) { block('harem-west', -5.8, 46, -209, -181.2, 0, 5.4); block('harem-west', 46.4, 97.4, -220.4, -181.2, 0, 5.4); }
  phase === 'building' ? block('treasury', 100, 220.1, -213.3, -153.3, 0, 8) : block('treasury', 139.2, 220.1, -213.3, -65.4, 0, 8);
  if (!burned) { S.mesh('treasury', 'cedar').box(212, 214.4, (phase === 'building' ? -153.3 : -65.4) - .1, (phase === 'building' ? -153.3 : -65.4) + .08, 0, 4); }

  if (S.has('people')) for (const [i, [x, y, z]] of (done ? [[-30, 120, 0], [-31.5, 121.4, 0], [-9, 119, .03], [3, 98, 0], [4.4, 97.2, 0], [30, 84, 0], [31.2, 85, 0], [32.6, 83.6, 0], [-20, 88, 0], [96, 20, 0], [97.4, 21, 0], [118, 36, 0], [170, 40, 0], [10, 12, 3.03], [-15, -10, 3.03], [130, -14.6, 0], [159, -21, 0], [56, 6, 3], [-60, 118, PLAIN], [-61, 131, PLAIN], [-63, 129.5, PLAIN]] : [[24, -205, 0], [25.4, -204, 0], [14, -190, 0], [84, 4, 0], [85.5, 5, 0], [88, -20, 0], [10, 70, 0], [12, 71, 0], [-30, -110, 0], [22, -246, PLAIN - .6], [90, -40, 0]]).entries()) person(x, y, z, i % 3 ? 'robe' : 'robe2', i);
}
