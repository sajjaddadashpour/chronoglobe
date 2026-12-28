// Houses of cut turf. The outlines, rooms and doorways are the excavated ones (plan.json). What stood above the lowest courses is
// rebuilt: thick walls of sods that lean inwards, a frame of poles, birch bark over it and living turf on top.
import { Geo, random } from '../lib.mjs';
import { noise } from '../teotihuacan/hand.mjs';
import { clamp, ease, ground, inside, mix, patch, plan, sd, steps, toLine, tuft } from './land.mjs';

export const EAVE = 1.95, PITCH = .78, THICK = .42, WALL = 1.25; // metres; the slope and heights are ours (place.json, assumed)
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
  // Height of the turf on the roof above the ground outside.
  top(x, y) {
    let h = -9; for (const r of this.roofs) { const d = WALL - sd(r, x, y), e = Math.max(d, 0) * this.pitch; h = Math.max(h, this.round ? 1.9 * Math.sqrt(clamp(1 - ((x - this.rooms[0].at[0]) ** 2 + (y - this.rooms[0].at[1]) ** 2) / 12.5)) : e); }
    const edge = this.round ? 0 : clamp(-sd(this.outline, x, y), 0, 1.3) * .35; h = Math.max(h, edge); // where a wall is thicker than the roof reaches, turf fills up behind
    let lift = 0; for (const [a, b] of this.gates) lift = Math.max(lift, this.up * (1 - ease(.5, 1.5, toLine([a, b], x, y)))); return this.z + this.eave + h + lift + this.rough(x, y);
  }
  under(x, y) { const s = this.THICK ?? THICK; return this.top(x, y) - s - this.rough(x, y) * .6; }

  walls(S, el, mat = 'sod', { step = .34, rows = 7, low = null } = {}) {
    const g = S.mesh(el, mat);
    for (const R of this.rings) {
      const P = [], n0 = R.length; for (let i = 0; i < n0; i++) { const a = R[i], b = R[(i + 1) % n0], l = Math.hypot(b[0] - a[0], b[1] - a[1]), k = Math.max(1, Math.round(l / step)); for (let q = 0; q < k; q++) P.push([mix(a[0], b[0], q / k), mix(a[1], b[1], q / k)]); }
      const n = P.length, solid = (x, y) => this.solid(x, y), N = P.map((p, i) => { const a = P[(i + n - 1) % n], b = P[(i + 1) % n], [ux, uy] = unit(a, b); let v = [-uy, ux]; if (!solid(p[0] + v[0] * .09, p[1] + v[1] * .09)) v = [uy, -ux]; return v; }); // v looks into the wall
      const flip = (() => { let s = 0; for (let i = 0; i < n; i++) { const [ux, uy] = unit(P[i], P[(i + 1) % n]); s += ux * N[i][1] - uy * N[i][0]; } return s < 0; })();
      const H = P.map(([x, y], i) => { const out = sd(this.outline, x, y) > -.12, t = low ? low(x, y) : out ? this.top(x + N[i][0] * .1, y + N[i][1] * .1) - .06 : this.under(x - N[i][0] * .02, y - N[i][1] * .02) + .06; return t; });
      const at = (i, j) => { i = (i + n) % n; const [x, y] = P[i], z0 = Math.min(ground(x, y), this.z) - .25, z = mix(z0, H[i], j / rows), up = z - this.z, gate = Math.min(1, ...this.doors.map(d => toLine(d, x, y))), lean = clamp(up, -.3, 2.6) * .075 * ease(.05, .6, gate), bump = (.05 * noise(x / .9, y / .9, z / .5) + .025 * noise(x / .3, y / .3, z / .16)) * (.3 + .7 * ease(.1, .5, gate)); return [x + N[i][0] * (lean + bump), y + N[i][1] * (lean + bump), z]; };
      g.sheet(n, rows, (u, v) => { const p = at(flip ? n - Math.round(u * n) : Math.round(u * n), Math.round(v * rows)); return p; }, true);
      R.forEach((a, i) => { const b = R[(i + 1) % n0]; (S.nav.bars ||= []).push({ l: [...a, ...b, .03], z: this.z - 2, h: this.z + 3 }); });
    }
  }
  solid(x, y) { let k = 0; for (const r of this.rings) if (inside(r, x, y)) k++; return k % 2 === 1; }

  // The roof: turf above, bark below, a lip of cut sods round the edge, grass that goes on growing.
  roof(S, el, { cell = .30, hole = null, lining = 'birch' } = {}) {
    const o = this.outline, x0 = Math.min(...o.map(p => p[0])) - .4, x1 = Math.max(...o.map(p => p[0])) + .4, y0 = Math.min(...o.map(p => p[1])) - .4, y1 = Math.max(...o.map(p => p[1])) + .4, gx = steps(x0, x1, cell), gy = steps(y0, y1, cell), field = (x, y) => Math.min(.12 - sd(o, x, y), hole ? hole(x, y) : 1);
    const top = (x, y) => this.top(x, y) - .10 * ease(-.15, .12, sd(o, x, y));
    patch(S.mesh(el, 'turf'), gx, gy, field, top); patch(S.mesh(el, lining), gx, gy, (x, y) => Math.min(field(x, y), .34 - Math.min(...this.rooms.map(r => sd(r.ring, x, y)), ...this.gates.map(d => toLine(d, x, y) - .7))), (x, y) => this.under(x, y), { down: true });
    const n = Math.round(o.length * 2), lip = (u, v) => { const t = u * o.length, i = Math.floor(t) % o.length, a = o[i], b = o[(i + 1) % o.length], x = mix(a[0], b[0], t % 1), y = mix(a[1], b[1], t % 1), [ux, uy] = unit(o[(i + o.length - 1) % o.length], o[(i + 2) % o.length]), s = this.turn_ ??= (() => { const [px, py] = unit(o[0], o[1]); return inside(o, (o[0][0] + o[1][0]) / 2 - py * .1, (o[0][1] + o[1][1]) / 2 + px * .1) ? 1 : -1; })(), nx = uy * s, ny = -ux * s, z = top(x + nx * .1, y + ny * .1), f = [[.12, 0], [.15, -.10], [.11, -.24], [-.12, -.28]][Math.round(v * 3)]; return [x + nx * f[0], y + ny * f[0], z + f[1] + .02 * noise(x * 3, y * 3, v * 5)]; };
    if (!hole) { const l = new Geo().sheet(n, 3, lip, true); this.face(l); S.mesh(el, 'sod').add(l); }
    const rnd = random(this.name.charCodeAt(0) * 7), A = (x1 - x0) * (y1 - y0); for (let i = 0; i < A * 3.4; i++) { const x = mix(x0, x1, rnd()), y = mix(y0, y1, rnd()); if (field(x, y) < .05 || noise(x / 1.6, y / 1.6, 4) < -.12) continue; tuft(S, el, x, y, this.top(x, y) - .02, .45 + .5 * rnd(), rnd() * 6.3, rnd() < .4 ? 'sedge' : 'rooftuft'); }
    for (let i = 0; i < o.length; i++) for (let k = 0; k < 3; k++) { const [x, y] = [mix(o[i][0], o[(i + 1) % o.length][0], rnd()), mix(o[i][1], o[(i + 1) % o.length][1], rnd())]; tuft(S, el, x, y, this.top(x, y) - .06, .5 + .4 * rnd(), rnd() * 6.3, 'sedge'); }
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
    S.put(el, 'board', `frame${Lk},${h.toFixed(1)},${gate}`, () => { const g = new Geo(), H = +h.toFixed(2), w = Lk / 2 + .04; for (const s of [-1, 1]) g.box(s * w - .06, s * w + .06, -.10, .10, -.1, H); g.box(-w - .16, w + .16, -.12, .12, H, H + .14); g.box(-w, w, -.09, .09, -.1, .05); return g; }, { x: m[0], y: m[1], z, rot });
    const up = this.under(...m) - z - h - .1; if (up > .12) S.put(el, 'board', `above${Lk},${up.toFixed(1)}`, () => new Geo().box(-Lk / 2 - .1, Lk / 2 + .1, -.03, .03, 0, +up.toFixed(1) + .12), { x: m[0], y: m[1], z: z + h + .1, rot });
    if (leaf) { const e = side > 0 ? b : a, dir = rot + (side > 0 ? Math.PI - open : open); S.put(el, 'board', `leaf${Lk}`, () => { const g = new Geo(), w = Lk - .06, n = 4; for (let i = 0; i < n; i++) g.box(i * w / n + .004, (i + 1) * w / n - .004, -.018, .018, .06, 1.72); for (const q of [.35, 1.35]) g.box(.04, w - .04, .018, .05, q, q + .11); return g; }, { x: e[0], y: e[1], z, rot: dir }); }
  }
  shell(S, el, o = {}) { this.walls(S, el, 'sod', o); this.roof(S, el, o); }
}
// What is left of a house after nine hundred years: low grassy ridges.
export function ridge(S, el, name, high = .42) {
  const b = plan.buildings[name], o = b.outline, x = o.map(p => p[0]), y = o.map(p => p[1]), deep = (X, Y) => { let k = 0, d = 1e9; for (const r of b.walls) { if (inside(r, X, Y)) k++; d = Math.min(d, toLine(r, X, Y, true)); } return k % 2 ? d : -d; };
  patch(S.mesh(el, 'turf'), steps(Math.min(...x) - 1.2, Math.max(...x) + 1.2, .4), steps(Math.min(...y) - 1.2, Math.max(...y) + 1.2, .4), (X, Y) => deep(X, Y) + .75, (X, Y) => ground(X, Y) - .05 + high * ease(-.75, .55, deep(X, Y)) * (1 + .3 * noise(X / 2, Y / 2, 1)) + .05 * noise(X / .8, Y / .8, 2));
  const rnd = random(name.charCodeAt(0)); for (let i = 0; i < 160; i++) { const X = mix(Math.min(...x), Math.max(...x), rnd()), Y = mix(Math.min(...y), Math.max(...y), rnd()), d = deep(X, Y); if (d < -.4) continue; tuft(S, el, X, Y, ground(X, Y) + high * ease(-.75, .55, d) - .06, .6 + .5 * rnd(), rnd() * 6.3); }
}
