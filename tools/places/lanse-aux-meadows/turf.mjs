// Houses of cut turf. The outlines, rooms and doorways are the excavated ones (plan.json). What stood above the lowest courses is
// rebuilt: thick walls of sods that lean inwards, a frame of poles, birch bark over it and living turf on top.
import { Geo, random } from '../lib.mjs';
import { noise } from '../teotihuacan/hand.mjs';
import { clamp, ease, fringe, ground, inside, mix, patch, plan, sd, steps, toLine } from './land.mjs';

export const EAVE = 1.95, PITCH = .78, THICK = .42, WALL = 1.25, COURSE = .13; // metres; the slope and heights are ours (place.json, assumed)
const fract = v => v - Math.floor(v), hash = (x, y) => { let a = fract(x * .1031), b = fract(y * .1031), c = fract(x * .1031); const d = a * (b + 33.33) + b * (c + 33.33) + c * (a + 33.33); return fract((a + b + 2 * d) * (c + d)); }; // the viewer's own, so that shape and picture agree on each sod
const unit = (a, b) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; };

// A block at any angle: centre, three half axes.
export function block(g, c, u, v, w) {
  const P = (a, b, d) => c.map((q, i) => q + u[i] * a + v[i] * b + w[i] * d), F = (a, b, d, e) => g.quad(a, b, d, e);
  F(P(-1, -1, 1), P(1, -1, 1), P(1, 1, 1), P(-1, 1, 1)); F(P(-1, 1, -1), P(1, 1, -1), P(1, -1, -1), P(-1, -1, -1)); F(P(-1, -1, -1), P(1, -1, -1), P(1, -1, 1), P(-1, -1, 1)); F(P(1, 1, -1), P(-1, 1, -1), P(-1, 1, 1), P(1, 1, 1)); F(P(-1, 1, -1), P(-1, -1, -1), P(-1, -1, 1), P(-1, 1, 1)); F(P(1, -1, -1), P(1, 1, -1), P(1, 1, 1), P(1, -1, 1)); return g;
}
// lib's bar() turns its faces inwards; this turns them out again.
export const pole = (path, r, seg = 7) => { const g = new Geo().bar(path, r, seg); for (let i = 0; i < g.i.length; i += 3) [g.i[i + 1], g.i[i + 2]] = [g.i[i + 2], g.i[i + 1]]; for (let i = 0; i < g.n.length; i++) g.n[i] = -g.n[i]; return g; };
// The same pole as a piece of its own, so that its bark runs along it and it is stored once for each length.
const round2 = v => Math.round(v * 20) / 20;
export function log(S, el, mat, a, b, r, taper = .8) { // from a to b, any direction
  const d = b.map((v, i) => v - a[i]), L = round2(Math.hypot(...d)), flat = Math.hypot(d[0], d[1]), rot = Math.atan2(d[1], d[0]), up = Math.round(Math.atan2(d[2], flat) * 30) / 30, R = Math.round(r * 100) / 100;
  S.put(el, mat, `log${L},${up},${R}`, () => { const q = random(Math.round(L * 100 + R * 1000)), w = .012 * L * (q() - .5), n = 3; return pole(Array.from({ length: n + 1 }, (_, i) => { const t = i / n, s = Math.sin(t * Math.PI) * w; return [Math.cos(up) * L * t, s, Math.sin(up) * L * t]; }), Array.from({ length: n + 1 }, (_, i) => R * mix(1, taper, i / n)), 7); }, { x: a[0], y: a[1], z: a[2], rot });
}
export const frame = r => { const [cx, cy, a] = r.box, c = Math.cos(a), s = Math.sin(a); return { at: (u, v) => [cx + u * c - v * s, cy + u * s + v * c], rot: a, L: r.box[3], W: r.box[4], u: [c, s], v: [-s, c] }; };

export class House {
  constructor(name, { eave = EAVE, pitch = PITCH, base = null, round = false, lift = .30, only = null } = {}) {
    const { outline, rooms, roofs, doors, walls } = plan.buildings[name]; Object.assign(this, { outline, rooms, roofs, doors, rings: walls, name, eave, pitch }); const [x, y] = this.rooms[0].at; this.z = base ?? this.outline.reduce((s, p) => s + ground(...p), 0) / this.outline.length; this.round = round; this.up = lift; if (only) this.roofs = only.map(i => this.roofs[i]);
    this.gates = this.doors.filter(d => Math.abs(sd(this.outline, (d[0][0] + d[1][0]) / 2, (d[0][1] + d[1][1]) / 2)) < .75);
    this.rough = (X, Y) => .07 * noise(X / 2.3, Y / 2.3, x) + .035 * noise(X / .6, Y / .6, y);
  }
  // Height of the turf on the roof above the ground outside. A real ridge runs along each part of the house: the ends rise 1.5 times as
  // steeply as the sides, and turf that lies on poles and bark rounds every edge, so the whole is worked out on a grid and smoothed.
  peak(x, y) {
    if (!this.hill) {
      const o = this.outline, c = .2, x0 = Math.min(...o.map(p => p[0])) - 1.2, y0 = Math.min(...o.map(p => p[1])) - 1.2, w = Math.ceil((Math.max(...o.map(p => p[0])) + 1.2 - x0) / c) + 1, h = Math.ceil((Math.max(...o.map(p => p[1])) + 1.2 - y0) / c) + 1, END = 1.5;
      const parts = this.roofs.map(r => { const n = r.length, m = [0, 1].map(k => r.reduce((s, p) => s + p[k], 0) / n); let a = 0, b = 0, d = 0; r.forEach((p, i) => { const q = r[(i + 1) % n], l = Math.hypot(q[0] - p[0], q[1] - p[1]), X = p[0] - m[0], Y = p[1] - m[1]; a += X * X * l; b += X * Y * l; d += Y * Y * l; }); const t = .5 * Math.atan2(2 * b, a - d), C = Math.cos(t), S = Math.sin(t), f = (X, Y) => [((X - m[0]) * C + (Y - m[1]) * S) * END, -(X - m[0]) * S + (Y - m[1]) * C]; return { r, f, long: r.map(p => f(...p)) }; });
      let H = new Float64Array(w * h); for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const X = x0 + i * c, Y = y0 + j * c; let v = 0; if (this.round) v = 1.9 * Math.sqrt(clamp(1 - ((X - this.rooms[0].at[0]) ** 2 + (Y - this.rooms[0].at[1]) ** 2) / 12.5)); else for (const { r, f, long } of parts) { const s = sd(r, X, Y); v = Math.max(v, Math.max(0, WALL - (s > 0 ? s : sd(long, ...f(X, Y)))) * this.pitch); } H[j * w + i] = v; }
      for (let k = 0; k < 4; k++) for (const e of [1, w]) { const q = H.slice(); for (let i = e; i < H.length - e; i++) q[i] = (H[i - e] + 2 * H[i] + H[i + e]) / 4; H = q; }
      this.hill = (X, Y) => { const u = clamp((X - x0) / c, 0, w - 1.001), v = clamp((Y - y0) / c, 0, h - 1.001), i = Math.floor(u), j = Math.floor(v), k = j * w + i; return mix(mix(H[k], H[k + 1], u - i), mix(H[k + w], H[k + w + 1], u - i), v - j); };
    }
    return this.hill(x, y);
  }
  top(x, y) {
    const edge = this.round ? 0 : clamp(-sd(this.outline, x, y), 0, 1.3) * .35, h = Math.max(this.peak(x, y), edge); // where a wall is thicker than the roof reaches, turf fills up behind
    let lift = 0; for (const [a, b] of this.gates) lift = Math.max(lift, this.up * (1 - ease(.5, 1.5, toLine([a, b], x, y)))); return this.z + this.eave + h + lift + this.rough(x, y);
  }
  under(x, y) { const s = this.THICK ?? THICK; return this.top(x, y) - s - this.rough(x, y) * .6; }

  // Walls of cut sods: every sod is pushed out or in on its own and the courses sag; the joints, the roots and the grass that hangs out
  // of them are drawn by the viewer (`sods` in the material) from two numbers kept here: metres along the wall and courses up.
  walls(S, el, mat = 'sod', { step = .2, low = null } = {}) {
    for (const ring of this.rings) {
      const deep = ring.reduce((b, p, i) => sd(this.outline, ...p) < sd(this.outline, ...ring[b]) ? i : b, 0), R = [...ring.slice(deep), ...ring.slice(0, deep)]; // the count of metres starts indoors, where the seam is out of sight
      const P = [], n0 = R.length; for (let i = 0; i < n0; i++) { const a = R[i], b = R[(i + 1) % n0], l = Math.hypot(b[0] - a[0], b[1] - a[1]), k = Math.max(1, Math.round(l / (sd(this.outline, ...a) > -.3 ? step : step * 1.6))); for (let q = 0; q < k; q++) P.push([mix(a[0], b[0], q / k), mix(a[1], b[1], q / k)]); }
      const n = P.length, solid = (x, y) => this.solid(x, y), N = P.map((p, i) => { const a = P[(i + n - 1) % n], b = P[(i + 1) % n], [ux, uy] = unit(a, b); let v = [-uy, ux]; if (!solid(p[0] + v[0] * .09, p[1] + v[1] * .09)) v = [uy, -ux]; return v; }); // v looks into the wall
      const flip = (() => { let s = 0; for (let i = 0; i < n; i++) { const [ux, uy] = unit(P[i], P[(i + 1) % n]); s += ux * N[i][1] - uy * N[i][0]; } return s < 0; })();
      const H = P.map(([x, y], i) => low ? low(x, y) : sd(this.outline, x, y) > -.12 ? this.top(x + N[i][0] * .1, y + N[i][1] * .1) - .10 : this.under(x - N[i][0] * .02, y - N[i][1] * .02) + .06), Z = P.map(([x, y]) => Math.min(ground(x, y), this.z) - .2), gate = P.map(([x, y]) => Math.min(1, ...this.doors.map(d => toLine(d, x, y))));
      const run = [0]; for (let i = 1; i <= n; i++) run.push(run[i - 1] + Math.hypot(P[i % n][0] - P[i - 1][0], P[i % n][1] - P[i - 1][1])); const base = Math.min(...Z), rows = Math.ceil((Math.max(...H) - base) / COURSE), seed = R[0][0] * 7 + R[0][1];
      const spot = (i, j) => { const k = (i % n + n) % n, [x, y] = P[k], s = run[k], sag = .035 * noise(s / 1.3, j * .35, seed) + .012 * noise(s / .4, j, seed), z = clamp(base + (j + .5) * COURSE + sag, Z[k], H[k]), up = z - this.z, sod = hash(Math.floor(s / .58 + hash(j, 3)), j) - .5, free = .3 + .7 * ease(.1, .5, gate[k]); const b = clamp(up, -.3, 2.6) * .075 * ease(.05, .6, gate[k]) + (.075 * noise(x / 1.1, y / 1.1, z / .7) + .075 * sod) * free; return [x + N[k][0] * b, y + N[k][1] * b, z, i === n ? run[n] : s, (z - base - sag) / COURSE]; };
      const face = P.map(p => sd(this.outline, ...p) > -.3), V = [new Map(), new Map()], out = [mat + 'in', mat].map(m => { const g = S.mesh(el, m); g.t ||= []; return g; }), put = (o, i, j) => { const g = out[o], W = V[o]; const id = j * (n + 1) + i; if (!W.has(id)) { const [x, y, z, s, c] = spot(i, j), a = spot(i - 1, j), b = spot(i + 1, j), l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, e = flip ? -1 : 1, q = [e * (b[1] - a[1]) / l, -e * (b[0] - a[0]) / l]; if (q[0] * N[i % n][0] + q[1] * N[i % n][1] > 0) q.forEach((v, k) => { q[k] = -v; }); W.set(id, g.vert(x, y, z, q[0] * .997, q[1] * .997, .07)); g.t.push(s, c); } return W.get(id); };
      for (let j = -1; j < rows; j++) for (let i = 0; i < n; i++) { const [a, b, c, d] = [spot(i, j)[2], spot(i + 1, j)[2], spot(i + 1, j + 1)[2], spot(i, j + 1)[2]]; if (d - a < 1e-3 && c - b < 1e-3) continue; const q = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]].map(v => put(+(face[i] && face[(i + 1) % n]), ...v)), g = out[+(face[i] && face[(i + 1) % n])]; flip ? g.i.push(q[0], q[2], q[1], q[0], q[3], q[2]) : g.i.push(q[0], q[1], q[2], q[0], q[2], q[3]); }
      R.forEach((a, i) => { const b = R[(i + 1) % n0]; (S.nav.bars ||= []).push({ l: [...a, ...b, .03], z: this.z - 2, h: this.z + 3 }); });
      if (!low) { const rnd = random(Math.round(Math.abs(seed) * 100)); for (let k = 0; k < run[n] * 3.2; k++) { const i = Math.floor(rnd() * n), j = Math.floor(rnd() ** .8 * rows), [x, y, z] = spot(i, j); if (!face[i] || z < Z[i] + .25 || z > H[i] - .1 || gate[i] < .35) continue; fringe(S, el, x, y, z + COURSE * .5, .35 + .45 * rnd(), Math.atan2(-N[i][1], -N[i][0]) + (rnd() - .5) * .5, rnd() < .25 ? 'strawtuft' : 'rooftuft'); } }
    }
  }
  solid(x, y) { let k = 0; for (const r of this.rings) if (inside(r, x, y)) k++; return k % 2 === 1; }

  // The roof: turf above, bark below, a lip of cut sods round the edge, grass that goes on growing.
  roof(S, el, { cell = .30, hole = null, lining = 'birch' } = {}) {
    const o = this.outline, x0 = Math.min(...o.map(p => p[0])) - .4, x1 = Math.max(...o.map(p => p[0])) + .4, y0 = Math.min(...o.map(p => p[1])) - .4, y1 = Math.max(...o.map(p => p[1])) + .4, gx = steps(x0, x1, cell), gy = steps(y0, y1, cell), over = (x, y) => .17 + .06 * noise(x / .55, y / .55, 6) + .03 * noise(x / .2, y / .2, 2), field = (x, y) => Math.min(over(x, y) - sd(o, x, y), hole ? hole(x, y) : 1);
    const top = (x, y) => this.top(x, y) - .20 * ease(-.5, .28, sd(o, x, y)) ** 2; // the mat bends down over the edge of the wall
    patch(S.mesh(el, 'turf'), gx, gy, field, top); patch(S.mesh(el, lining), gx, gy, (x, y) => Math.min(field(x, y), .34 - Math.min(...this.rooms.map(r => sd(r.ring, x, y)), ...this.gates.map(d => toLine(d, x, y) - .7))), (x, y) => this.under(x, y), { down: true });
    const s = (() => { const [px, py] = unit(o[0], o[1]); return inside(o, (o[0][0] + o[1][0]) / 2 - py * .1, (o[0][1] + o[1][1]) / 2 + px * .1) ? 1 : -1; })(), run = o.reduce((q, a, i) => { const b = o[(i + 1) % o.length]; q.push(q[i] + Math.hypot(b[0] - a[0], b[1] - a[1])); return q; }, [0]), long = run[o.length], rim = w => { w = (w % long + long) % long; let i = 0; while (run[i + 1] <= w) i++; const t = (w - run[i]) / (run[i + 1] - run[i]), a = o[i], b = o[(i + 1) % o.length]; return [mix(a[0], b[0], t), mix(a[1], b[1], t)]; }, edge = w => { const [x, y] = rim(w), [ux, uy] = unit(rim(w - .25), rim(w + .25)); return [x, y, uy * s, -ux * s]; };
    const n = Math.round(long * 4), lip = (u, v) => { const [x, y, nx, ny] = edge(u * long), e = over(x, y), k = Math.round(v * 3), f = [[e - .03, .012], [e, -.03], [e - .05, -.075 - .03 * noise(x * 4, y * 4, 1)], [-.16, -.08]][k], z = top(x + nx * e, y + ny * e); return [x + nx * f[0], y + ny * f[0], z + f[1]]; };
    if (!hole) { const l = new Geo().sheet(n, 3, lip, true); this.face(l); S.mesh(el, 'eaves').add(l); }
    const rnd = random(this.name.charCodeAt(0) * 7); if (!hole) for (let i = 0; i < long * 6; i++) { const [x, y, nx, ny] = edge(rnd() * long), e = over(x, y) - .05 - .1 * rnd(); fringe(S, el, x + nx * e, y + ny * e, top(x + nx * e, y + ny * e) - .01, .6 + .6 * rnd(), Math.atan2(ny, nx) + (rnd() - .5) * .7, rnd() < .5 ? 'strawtuft' : 'rooftuft'); }
  }
  face(g) { // turns a shell the right way round if its faces look into the wall
    let s = 0; const c = this.rooms[0].at; for (let i = 0; i < g.i.length; i += 3) { const [a, b, d] = [g.i[i], g.i[i + 1], g.i[i + 2]].map(k => [g.p[k * 3], -g.p[k * 3 + 2], g.p[k * 3 + 1]]), u = b.map((v, k) => v - a[k]), v = d.map((q, k) => q - a[k]), n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2]], l = Math.hypot(...n); if (l < 1e-9) continue; s += (sd(this.outline, a[0] + n[0] / l * .1, a[1] + n[1] / l * .1) > sd(this.outline, a[0], a[1]) ? 1 : -1) * l; }
    if (s < 0) { for (let i = 0; i < g.i.length; i += 3) [g.i[i + 1], g.i[i + 2]] = [g.i[i + 2], g.i[i + 1]]; for (let i = 0; i < g.n.length; i++) g.n[i] = -g.n[i]; }
  }
  floor(S, el, ring, mat = 'floor', lift = .035) { const f = (x, y) => .22 - sd(ring, x, y), xs = ring.map(p => p[0]), ys = ring.map(p => p[1]); patch(S.mesh(el, mat), steps(Math.min(...xs) - .3, Math.max(...xs) + .3, .5), steps(Math.min(...ys) - .3, Math.max(...ys) + .3, .5), f, (x, y) => ground(x, y) + lift + .012 * noise(x / .9, y / .9, 3)); }

  // Rafters, purlins and two rows of posts, as the post-holes in the halls suggest.
  timber(S, el, i, { every = 1.15, posts = true, aside = .95, shift = 0 } = {}) {
    const r = this.rooms[i], f = frame(r), reach = (u, s) => { let v = 0; while (v < 5 && inside(r.ring, ...f.at(u, s * (v + .1)))) v += .1; return v; }, z = (u, v, d) => this.under(...f.at(u, v)) - d, L = f.L - .25;
    const pt = (u, v, d) => { const [x, y] = f.at(u, v); return [x, y, z(u, v, d)]; }, n = Math.max(1, Math.round(2 * L / every));
    for (let k = 0; k <= n; k++) { const u = -L + 2 * L * k / n; if (!inside(r.ring, ...f.at(u, 0))) continue; for (const s of [-1, 1]) { const e = reach(u, s); if (e < .5) continue; const a = pt(u, 0, .05), b = pt(u, s * (e + .12), .05), m = pt(u, s * e * .5, .05); log(S, el, 'pole', b, m, .055, .9); log(S, el, 'pole', m, a, .05, .9); } }
    const line = (v, d, rad) => { let from = null; for (let u = -L; u <= L + .01; u += .25) { const ok = inside(r.ring, ...f.at(u, v)); if (ok && from === null) from = u; if (from !== null && (!ok || u + .25 > L)) { const to = ok ? u : u - .25; for (let a = from; a < to - .3; a += 2.4) log(S, el, 'pole', pt(a, v, d), pt(Math.min(to, a + 2.5), v, d), rad, .92); from = null; } } };
    line(0, .15, .07); const w = Math.min(aside, f.W * .55); if (f.W > 1.3) for (const s of [-1, 1]) line(s * w, .16, .075); for (const s of [-1, 1]) line(s * f.W * .82, .13, .05);
    if (posts && f.W > 1.3) for (let u = -L + .7 + shift; u < L - .4; u += 2.3) for (const s of [-1, 1]) { const [x, y] = f.at(u, s * w); if (!inside(r.ring, x, y) || Math.min(...this.doors.map(d => toLine(d, x, y))) < .8) continue; const h = z(u, s * w, .2), g = ground(x, y); log(S, el, 'pole', [x, y, g - .1], [x, y, h], .115, .85); S.post(x, y, .13, g - .5, h); }
  }
  // A timber doorway in the gap: two jambs, a lintel, a sill, boards above it where a ceiling is higher, and a plank door that stands open.
  door(S, el, k, { leaf = true, side = 1, open = 1.9, high = 1.80 } = {}) {
    const [a, b] = this.doors[k], [ux, uy] = unit(a, b), W = Math.hypot(b[0] - a[0], b[1] - a[1]), m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], z = ground(...m), rot = Math.atan2(uy, ux), gate = this.gates.includes(this.doors[k]), h = Math.min(high, this.under(...m) - z - .1), Lk = Math.round(W * 20) / 20;
    // axe-hewn posts, not quite straight, a heavy lintel that runs into the turf, and boards that nobody planed
    const beam = (g, a, b, w, t, q) => { const m = 5, P = Array.from({ length: m + 1 }, (_, i) => { const k = i / m, bow = Math.sin(k * 3.14) * (q() - .5) * .02; return { c: a.map((v, e) => mix(v, b[e], k) + (e < 2 ? bow : 0)), w: w * (1 + .10 * (q() - .5)), t: t * (1 + .10 * (q() - .5)) }; }), up = Math.abs(b[2] - a[2]) > Math.abs(b[0] - a[0]), C = P.map(p => [[-1, -.75], [-.75, -1], [.75, -1], [1, -.75], [1, .75], [.75, 1], [-.75, 1], [-1, .75]].map(([u, v]) => up ? [p.c[0] + u * p.w, p.c[1] + v * p.t, p.c[2]] : [p.c[0], p.c[1] - v * p.t, p.c[2] + u * p.w])); for (let i = 0; i < m; i++) for (let k = 0; k < 8; k++) { const l = (k + 1) % 8; g.quad(C[i][k], C[i][l], C[i + 1][l], C[i + 1][k]); } for (let k = 1; k < 7; k++) { g.tri(C[0][0], C[0][k + 1], C[0][k]); g.tri(C[m][0], C[m][k], C[m][k + 1]); } };
    S.put(el, 'board', `frame${Lk},${h.toFixed(1)},${gate}`, () => { const g = new Geo(), H = +h.toFixed(2), w = Lk / 2 + .05, q = random(Math.round(Lk * 100 + H * 10)); for (const e of [-1, 1]) beam(g, [e * (w + .02), 0, -.15], [e * w, .01, H + .01], .085, .13, q); beam(g, [-w - .30, 0, H + .10], [w + .30, .01, H + .10 + .03 * (q() - .5)], .105, .15, q); beam(g, [-w, 0, .0], [w, 0, .01], .055, .11, q); return g; }, { x: m[0], y: m[1], z, rot });
    const up = this.under(...m) - z - h - .16; if (up > .12) S.put(el, 'board', `above${Lk},${up.toFixed(1)}`, () => { const g = new Geo(), H = +up.toFixed(1) + .12, k = 5, q = random(9); for (let i = 0; i < k; i++) { const a = -Lk / 2 - .12 + (Lk + .24) * i / k; g.box(a + .004, a + (Lk + .24) / k - .004, -.022 - .012 * q(), .022 + .012 * q(), 0, H); } return g; }, { x: m[0], y: m[1], z: z + h + .16, rot });
    if (leaf) { const e = side > 0 ? b : a, dir = rot + (side > 0 ? Math.PI - open : open); S.put(el, 'board', `leaf${Lk}`, () => { const g = new Geo(), w = Lk - .08, q = random(21), cut = [0, .23, .41, .66, .82, 1]; for (let i = 0; i < 5; i++) g.box(cut[i] * w + .005, cut[i + 1] * w - .005, -.020 - .008 * q(), .016 + .008 * q(), .05 + .03 * q(), 1.70 + .05 * q()); for (const z of [.30, 1.34]) beam(g, [.03, .045, z], [w - .04, .045, z + .03 * (q() - .5)], .062, .026, q); for (const z of [.30, 1.34]) for (const c of [.11, .32, .53, .74, .92]) g.box(c * w - .013, c * w + .013, .06, .086, z - .013, z + .013); beam(g, [.0, 0, .02], [0, 0, 1.78], .04, .04, q); return g; }, { x: e[0], y: e[1], z, rot: dir }); }
  }
  shell(S, el, o = {}) { this.walls(S, el, 'sod', o); this.roof(S, el, o); }
}
// What is left of a house after nine hundred years: low grassy ridges.
export function ridge(S, el, name, high = .42) {
  const b = plan.buildings[name], o = b.outline, x = o.map(p => p[0]), y = o.map(p => p[1]), deep = (X, Y) => { let k = 0, d = 1e9; for (const r of b.walls) { if (inside(r, X, Y)) k++; d = Math.min(d, toLine(r, X, Y, true)); } return k % 2 ? d : -d; };
  patch(S.mesh(el, 'turf'), steps(Math.min(...x) - 1.2, Math.max(...x) + 1.2, .4), steps(Math.min(...y) - 1.2, Math.max(...y) + 1.2, .4), (X, Y) => deep(X, Y) + .75, (X, Y) => ground(X, Y) - .05 + high * ease(-.75, .55, deep(X, Y)) * (1 + .3 * noise(X / 2, Y / 2, 1)) + .05 * noise(X / .8, Y / .8, 2));
}
