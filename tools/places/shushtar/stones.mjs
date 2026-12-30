// The great bridge, stone by stone. Every block is a solid of its own: cut to its course, to the curve of the arch beside it, and a little different from
// its neighbours. So what is still unbuilt looks unbuilt: courses that stop in steps, the bare core behind the facing, wedges on a wooden frame.
// Cut sandstone outside, cobbles in lime mortar inside, iron clamps set in lead: UNESCO nomination file, sections 10.1 and 12.1. The size of each stone is ours.
// One bay is 12 m: the arch stands over u = 0 to 8, the pier from 8 to 12. y: across the bridge, the downstream side is below 0. z: height.
import { Geo, random } from '../lib.mjs';
import { mix, noise } from './land.mjs';
import { arch } from './shapes.mjs';

export const COURSES = [7.42, 8.0, 8.55, 9.1, 9.55, 9.95, 10.3, 10.9, 11.5, 12.0, 12.55, 13.1, 13.72], TONES = ['stonewarm', 'stonepale', 'stonedark'];
const SPRING = 9.1, HALF = 4, RISE = 3.8, DEEP = .75, FACE = 5.3, WEDGES = 21, KEY = 10;
const X = z => z >= SPRING + RISE + DEEP ? 0 : z <= SPRING ? HALF : (HALF + DEEP) * Math.sqrt(Math.max(0, 1 - ((z - SPRING) / (RISE + DEEP)) ** 2)); // half the width that the arch takes up at a height, its wedges included
const big = c => ({ c, half: X, line: Array.from({ length: 241 }, (_, i) => { const a = i / 240 * Math.PI; return [c + (HALF + DEEP) * Math.cos(a), SPRING + (RISE + DEEP) * Math.sin(a)]; }), low: 0, spring: SPRING });
const S_ = { w: .75, spring: 11.5, rise: .75, t: .34, sill: 10.3 }, small = { c: 10, half: z => z < S_.sill + .01 ? 0 : z <= S_.spring ? S_.w : z >= S_.spring + S_.rise + S_.t ? 0 : (S_.w + S_.t) * Math.sqrt(1 - ((z - S_.spring) / (S_.rise + S_.t)) ** 2), line: Array.from({ length: 121 }, (_, i) => { const a = i / 120 * Math.PI; return [10 + (S_.w + S_.t) * Math.cos(a), S_.spring + (S_.rise + S_.t) * Math.sin(a)]; }), low: S_.sill, spring: S_.spring };

// ---------- one stone ----------
// P: its outline [u, z], any winding, convex. It runs from depth d0 (the side that shows) to d1; at(u, z, d) gives the point. both: the back shows too.
const sub = (a, b) => a.map((v, k) => v - b[k]), cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
function side(g, F, mid) { const n = cross(sub(F[1], F[0]), sub(F[F.length - 1], F[0])), c = F.reduce((q, p) => q.map((v, k) => v + p[k] / F.length), [0, 0, 0]), o = sub(c, mid), flip = n[0] * o[0] + n[1] * o[1] + n[2] * o[2] < 0, Q = flip ? [...F].reverse() : F; Q.length === 3 ? g.tri(...Q) : g.quad(...Q); }
export function cut(g, P, d0, d1, at, { rnd = Math.random, off = .024, gap = .007, both = false, boss = .016, true_ = .010 } = {}) {
  const c = P.reduce((q, p) => [q[0] + p[0] / P.length, q[1] + p[1] / P.length], [0, 0]), s = Math.sign(d1 - d0), out = -s * true_ * 1.4 * (rnd() - .4), j = () => true_ * (rnd() - .5), pull = (p, k) => { const l = Math.hypot(p[0] - c[0], p[1] - c[1]) || 1; return [p[0] + (c[0] - p[0]) / l * k * 1.35, p[1] + (c[1] - p[1]) / l * k * 1.35]; };
  const E = P.map(p => { const q = pull(p, gap); return [q[0] + j(), q[1] + j()]; }), I = E.map(p => pull(p, off * (.7 + .8 * rnd()))), n = P.length, m = (d0 + d1) / 2, mid = at(c[0], c[1], m), D = d0 + out;
  const end = (d, dir) => { const F = I.map(p => at(...p, d + j() * .5)), B = E.map(p => at(...p, d + dir * off * .8)), t = at(c[0] + .2 * j(), c[1] + .2 * j(), d - dir * boss * (.3 + rnd())); for (let i = 0; i < n; i++) { const k = (i + 1) % n; side(g, [F[i], F[k], t], mid); side(g, [B[i], B[k], F[k], F[i]], mid); } return B; };
  const A = end(D, s), Z = both ? end(d1, -s) : E.map(p => at(...p, d1)); for (let i = 0; i < n; i++) { const k = (i + 1) % n; side(g, [A[i], A[k], Z[k], Z[i]], mid); } return g;
}
// What is left of a convex outline on the side of the line a-b where the point q lies.
const keep = (P, a, b, q) => { const f = p => (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]), s = Math.sign(f(q)) || 1, O = []; P.forEach((p, i) => { const r = P[(i + 1) % P.length], u = f(p) * s, v = f(r) * s; if (u >= 0) O.push(p); if (u * v < 0) { const t = u / (u - v); O.push([mix(p[0], r[0], t), mix(p[1], r[1], t)]); } }); return O.filter((p, i) => { const r = O[(i + 1) % O.length]; return Math.hypot(p[0] - r[0], p[1] - r[1]) > .02; }); };
const area = P => Math.abs(P.reduce((s, a, i) => { const b = P[(i + 1) % P.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0)) / 2;

// ---------- a set of stones, in three tones ----------
export class Pile {
  constructor(seed) { this.rnd = random(seed); this.g = Object.fromEntries([...TONES, 'mortar', 'cobble', 'lead', 'iron'].map(k => [k, new Geo()])); }
  tone() { const q = this.rnd(); return this.g[q < .5 ? TONES[0] : q < .8 ? TONES[1] : TONES[2]]; }
  cut(P, d0, d1, at, more = {}) { cut(this.tone(), P, d0, d1, at, { rnd: this.rnd, ...more }); }
  // a course along a line from a to b: joints at uneven distances
  joints(a, b, long = 1.25, first = 0) { const L = [a], w = b - a; let x = a + (first || long * (.6 + .7 * this.rnd())); while (x < b - long * .5) { L.push(x); x += long * (.62 + .85 * this.rnd()); } L.push(b); void w; return L; }
  // the iron that ties two stones: a bar with bent ends in a bed of lead
  clamp(x, y, z, rot, s = 1) { const D = [[-.23, -.075], [-.05, -.03], [.05, -.03], [.23, -.075], [.23, .075], [.05, .03], [-.05, .03], [-.23, .075]]; this.g.lead.add(new Geo().prism(D, -.02, .012), { x, y, z, rot, s }); this.g.iron.add(new Geo().box(-.19, .19, -.017, .017, .008, .026).box(-.19, -.155, -.045, .045, .008, .030).box(.155, .19, -.045, .045, .008, .030), { x, y, z, rot, s }); }
  // hearting: cobbles in lime mortar, as it lies open on top of an unfinished wall
  core(x0, x1, y0, y1, z, every = .17) { const g = new Geo(), nu = Math.max(2, Math.round((x1 - x0) / .35)), nv = Math.max(2, Math.round((y1 - y0) / .35)); g.sheet(nu, nv, (u, v) => { const x = mix(x0, x1, u), y = mix(y0, y1, v); return [x, y, z + .05 * noise(x * 1.7, y * 1.7, z)]; }); this.g.mortar.add(g); const n = Math.round((x1 - x0) * (y1 - y0) / every ** 2 * .55); for (let i = 0; i < n; i++) { const x = mix(x0 + .1, x1 - .1, this.rnd()), y = mix(y0 + .1, y1 - .1, this.rnd()), r = .035 + .055 * this.rnd() ** 1.5; this.g.cobble.ball(x, y, z + .05 * noise(x * 1.7, y * 1.7, z) + .25 * r * (this.rnd() - .5), r * 1.3, r, r * .7, 7, 4); } }
}

// ---------- the facing ----------
// The two faces of a bay. from, to (z0, z1): how far a course reaches; top: height of the last course. Holes: the arches that cut into it.
function faces(p, holes, reach, top, { skip = null, z0 = 0 } = {}) {
  for (const s of [-1, 1]) for (let j = z0; j + 1 < COURSES.length; j++) { const zb = COURSES[j], zt = COURSES[j + 1]; if (zt > top + .01) break; const [A, B] = reach(zb, zt, s, j); if (B - A < .15) continue;
    let free = [[A, B]]; for (const h of holes) { if (zt <= h.low + .01) continue; const w = Math.min(h.half(zb), h.half(zt)); if (w <= 0) { free = free.flatMap(([a, b]) => h.c > a + .2 && h.c < b - .2 && zb < h.line[Math.floor(h.line.length / 2)][1] ? [[a, h.c], [h.c, b]] : [[a, b]]); continue; } free = free.flatMap(([a, b]) => b <= h.c - w || a >= h.c + w ? [[a, b]] : [[a, h.c - w], [h.c + w, b]].filter(([u, v]) => v - u > .06)); }
    for (const [a, b] of free) { const L = p.joints(a, b, 1.2); for (let i = 0; i + 1 < L.length; i++) { let P = [[L[i], zb], [L[i + 1], zb], [L[i + 1], zt], [L[i], zt]]; if (skip?.(L[i], L[i + 1], zb, zt, s)) continue; const m = [(L[i] + L[i + 1]) / 2, (zb + zt) / 2];
      for (const h of holes) { if (zb < h.spring - .01 || Math.abs(m[0] - h.c) > 8) continue; const on = h.line.filter(q => q[0] >= L[i] - .001 && q[0] <= L[i + 1] + .001 && q[1] >= zb - .001 && q[1] <= zt + .001); if (on.length > 1) P = keep(P, on[0], on[on.length - 1], [m[0] + (m[0] - h.c) * 9, m[1] + 40]); }
      if (P.length < 3 || area(P) < .02) continue; const deep = .42 + .3 * p.rnd(); if (p.tie === zt && i) p.clamp(L[i], s * (FACE - .21), zt - .004, 0); p.cut(P, s * FACE, s * (FACE - deep), (u, z, d) => [u, d, z]); } } }
}
// The side of a pier under the arch, looking at the next one. x: where it stands; dir: the way it looks.
function cheek(p, x, dir, z1) { for (let j = 0; COURSES[j + 1] <= z1 + .01; j++) { const L = p.joints(-FACE + (j % 2 ? .75 : .42), FACE - (j % 2 ? .42 : .75), 1.3); for (let i = 0; i + 1 < L.length; i++) p.cut([[L[i], COURSES[j]], [L[i + 1], COURSES[j]], [L[i + 1], COURSES[j + 1]], [L[i], COURSES[j + 1]]], x, x - dir * .45, (v, z, d) => [d, v, z]); } }
// The wedges of an arch over a middle c. has(i, r, n): whether wedge i (0 at the right foot, KEY on top) of row r across the bridge is laid yet.
export const wedge = (i, c = HALF, up = i === KEY ? .10 : 0, lead = 0) => { const a0 = i / WEDGES * Math.PI, a1 = (i + 1) / WEDGES * Math.PI, q = (a, r, k) => [c + (HALF + r) * Math.cos(a), SPRING + (RISE + r + k) * Math.sin(a)]; void lead; return [q(a0, 0, 0), q(a1, 0, 0), q(a1, DEEP, up), q(a0, DEEP, up)]; };
export const ROWS = [-5.42, -4.2, -2.7, -1.1, .5, 2.1, 3.7, 5.42];
function wedges(p, c, has) { for (let i = 0; i < WEDGES; i++) { const Y = ROWS.map((y, k) => k && k < ROWS.length - 1 && i % 2 ? y + .62 : y); for (let r = 0; r + 1 < Y.length; r++) { if (!has(i, r)) continue; const last = r + 2 === Y.length, up = r && !last ? 0 : undefined; p.cut(wedge(i, c, up), last ? Y[r + 1] : Y[r], last ? Y[r] : Y[r + 1], (u, z, d) => [u, d, z], { both: !r || last ? !has(i, last ? r - 1 : r + 1) : true, boss: .008 }); } } }
function little(p, h) { // the small opening over the pier: sill, sides, nine wedges
  const n = 9, q = (a, r) => [10 + (S_.w + r) * Math.cos(a), S_.spring + (S_.rise + r) * Math.sin(a)]; if (h > S_.spring + .3) for (const s of [-1, 1]) for (let i = 0; i < n; i++) { const a = i / n * Math.PI, b = (i + 1) / n * Math.PI; if (q((a + b) / 2, S_.t)[1] > h) continue; p.cut([q(a, 0), q(b, 0), q(b, S_.t), q(a, S_.t)], s * (FACE + .04), s * (FACE - .7), (u, z, d) => [u, d, z]); }
}
function feet(p, low) { // the pointed nose upstream (y > 0) and the flat buttress downstream
  for (let j = 0; COURSES[j + 1] <= low + .01; j++) { const zb = COURSES[j], zt = COURSES[j + 1];
    for (const s of [-1, 1]) { const a = [10 + s * 2, 5.2], b = [10, 7.9], l = Math.hypot(b[0] - a[0], b[1] - a[1]), t = [(b[0] - a[0]) / l, (b[1] - a[1]) / l], n = [s * t[1], -s * t[0]].map(v => v), o = n[0] * s > 0 ? n : n.map(v => -v), L = p.joints(0, l - ((j % 2 ? 1 : -1) === s ? .32 : 0), 1.15); for (let i = 0; i + 1 < L.length; i++) p.cut([[L[i], zb], [L[i + 1], zb], [L[i + 1], zt], [L[i], zt]], 0, -.45, (u, z, d) => [a[0] + t[0] * u + o[0] * d, a[1] + t[1] * u + o[1] * d, z]); }
    { const L = p.joints(8.2, 11.8, 1.15); for (let i = 0; i + 1 < L.length; i++) p.cut([[L[i], zb], [L[i + 1], zb], [L[i + 1], zt], [L[i], zt]], -6.4, -5.7, (u, z, d) => [u, d, z]); if (p.tie === zt) for (let i = 1; i + 1 < L.length; i++) p.clamp(L[i], -6.05, zt - .004, 0); for (const s of [-1, 1]) p.cut([[-5.92, zb], [-5.28, zb], [-5.28, zt], [-5.92, zt]], 10 + s * 1.8, 10 + s * 1.35, (v, z, d) => [d, v, z]); } }
}
function nose(p) { // its roof: three courses, each cut back
  for (let j = 0; j < 3; j++) { const a = 1 - j / 3, b = 1 - (j + 1) / 3 * .97, z0 = SPRING + j * .5, z1 = z0 + .5, Q = (k, z) => [[10 - 2 * k, 5.25, z], [10, 5.25 + 2.65 * k, z], [10 + 2 * k, 5.25, z], [10, 5.25, z]].map(v => v), A = Q(a, z0), B = Q(b, z1); for (const [m, n] of [[0, 1], [1, 2]]) { const g = p.tone(), mid = [10 + (m ? .5 : -.5) * a, 5.6, z0 + .2], f = [A[m], A[n], B[n], B[m]].map(v => [mix(v[0], mid[0], .012), mix(v[1], mid[1], .012), v[2]]); side(g, f, mid); side(g, [B[m], B[n], B[3]], mid); } }
}
const inside = (g, P, y) => g.slab(P, 'x', -y, y);

// ---------- what the bridge is made of ----------
const RIGHT = big(16), OWN = big(4), rail = (p, u0, u1, s, z0) => { for (const [a, b, h0, h1, y0, y1, l] of [[u0, u1, z0, z0 + .30, 5.56, 4.9, 1.35], [u0, u1, z0 + .30, z0 + .86, 5.30, 4.75, 1.2], [u0, u1, z0 + .86, z0 + 1.42, 5.34, 4.71, 1.5]]) { const L = p.joints(a, b, l); for (let i = 0; i + 1 < L.length; i++) p.cut([[L[i], h0], [L[i + 1], h0], [L[i + 1], h1], [L[i], h1]], s * y0, s * y1, (u, z, d) => [u, d, z], { both: true }); } };
// A finished bay. last: the newest one, whose end still stands in steps and has no rail over the landing of the ramp.
export function finished({ last = false, seed = 5 } = {}) {
  const p = new Pile(seed), lean = z => last ? z > 13.2 ? 10.35 : z > 12.6 ? 10.95 : z > 12.1 ? 11.5 : 12.1 : 0; faces(p, [OWN, RIGHT, small], (zb, zt, s, j) => { const o = zb < SPRING - .01 ? 0 : j % 2 ? .28 : -.22; return [zb < SPRING - .01 ? 8 : o, zb < SPRING - .01 ? 12 : last && zb > 12 ? lean(zb) : 12 + o]; }, 13.72); cheek(p, 8, -1, SPRING); cheek(p, 12, 1, SPRING); wedges(p, 4, () => true); little(p, 99); feet(p, SPRING); nose(p);
  for (const s of [-1, 1]) rail(p, 0, last ? s < 0 ? .8 : 10.3 : 12, s, 13.72); const M = p.g.mortar, end = last ? 10.4 : 12, A = arch(8.24, SPRING, RISE + .12, 16).map(([u, z]) => [u + 4, z]), a = arch(1.74, S_.spring, S_.rise + .12, 8).map(([u, z]) => [u + 10, z]);
  inside(M, [...A, [-.12, 14.2], [8.12, 14.2]], 5.16); for (const [u0, u1] of [[8.1, 9.13], [10.87, last ? 11.9 : 11.9]]) inside(M, [[u0, 7.4], [u1, 7.4], [u1, last && u1 > 11 ? 12 : 14.2], [u0, last && u1 > 11 ? 12 : 14.2]], 5.16); inside(M, [[9.13, 7.4], [10.87, 7.4], [10.87, 10.28], [9.13, 10.28]], 5.16); inside(M, [...a, [9.13, 14.2], [last ? end : 10.87, 14.2], ...(last ? [[end, 12.7], [10.87, 12.7]] : [])], 5.16); if (last) { inside(M, [[10.3, 12], [11.4, 12], [11.4, 12.5], [10.3, 12.5]], 5.1); inside(M, [[10.3, 12.4], [10.9, 12.4], [10.9, 13.05], [10.3, 13.05]], 5.1); p.core(10.9, 11.45, -4.95, 4.95, 12.5); p.core(10.35, 10.95, -4.95, 4.95, 13.05); p.core(11.4, 12.0, -4.95, 4.95, 12.0); }
  return p.g;
}
// A pier at height h (one of COURSES), as far as the men have come. left: the arch on its left is being laid by arching(); springers: feet of the arches to
// come, as many as stand without a frame; over: a course begun on top, laid only where over(u, y) says so.
export function pier(h, { left = false, seed = 9, over = null } = {}) {
  const p = new Pile(seed); if (over) p.tie = h; const up = h > SPRING + .01, W = z => X(Math.max(SPRING, z)), lo = z => z <= SPRING + .01 ? 8 : left ? 4 + W(z) : Math.max(4 + W(z), 7.95), hi = z => z <= SPRING + .01 ? 12 : Math.min(16 - W(z), 12.05);
  faces(p, up ? [OWN, RIGHT, small] : [], (zb, zt, s, j) => zb < SPRING - .01 ? [8, 12] : [left ? 4 + X(zt) : Math.max(4 + X(zt), 7.95), Math.max(12 + (j % 2 ? .02 : -.04), 0)], h); cheek(p, 8, -1, Math.min(h, SPRING)); cheek(p, 12, 1, Math.min(h, SPRING)); little(p, h); feet(p, Math.min(h, SPRING)); if (up) nose(p);
  if (up) { const n = i => { const P = wedge(i, 0); return Math.max(...P.map(q => q[1])) < h + .06 && i < 5; }; if (!left) wedges(p, 4, i => n(i)); wedges(p, 16, i => n(WEDGES - 1 - i)); }
  const M = p.g.mortar, t = h - .07, cols = z => [lo(z), hi(z)], Z = [...COURSES.filter(z => z < h - .01), t]; for (let i = 0; i + 1 < Z.length; i++) { const [a0, b0] = cols(Z[i]), [a1, b1] = cols(Z[i + 1]), y = 5.14; const hole = Z[i] >= S_.sill - .01 && Z[i] < 12.2; const P = (a, b, c, d) => inside(M, [[a + .12, Z[i]], [b - .12, Z[i]], [d - .12, Z[i + 1]], [c + .12, Z[i + 1]]], y); if (hole) { P(a0, 9.35, a1, 9.35); P(10.65, b0, 10.65, b1); } else P(a0, b0, a1, b1); }
  { const [a, b] = cols(t); const slot = h > S_.sill + .1 && h < 12.4; if (slot) { p.core(a + .4, 9.25, -4.85, 4.85, t); p.core(10.75, b - .15, -4.85, 4.85, t); } else p.core(a + .35, b - .3, -4.85, 4.85, t); if (!up) { p.g.mortar.prism([[8.3, 5], [11.7, 5], [10, 7.4]], 7.4, t); p.core(9.2, 10.8, 5.0, 6.3, t + .01); p.core(8.5, 11.5, -5.9, -4.9, t + .01); } }
  if (over) { const L = p.joints(8, 12, 1.4), Y = [-5.3, -4.5, -3.7, -2.9, -2.1, -1.3, -.5, .3, 1.1, 1.9, 2.7, 3.5, 4.3, 5.3]; for (let j = 0; j + 1 < Y.length; j++) { const Q = j % 2 ? [8, 9.1, 10.7, 12] : [8, 9.9, 12]; void L; for (let i = 0; i + 1 < Q.length; i++) if (over((Q[i] + Q[i + 1]) / 2, (Y[j] + Y[j + 1]) / 2)) { p.cut([[Q[i], Y[j]], [Q[i + 1], Y[j]], [Q[i + 1], Y[j + 1]], [Q[i], Y[j + 1]]], h + .48, h, (u, v, d) => [u, v, d], { boss: .006 }); if (i + 2 < Q.length && over((Q[i + 1] + Q[i + 2]) / 2, (Y[j] + Y[j + 1]) / 2)) p.clamp(Q[i + 1], (Y[j] + Y[j + 1]) / 2, h + .487, 0); } } }
  return p.g;
}
// The arch that is being closed: wedges on the frame from both sides. The two rows on the downstream face lack only the stone in the middle; behind them
// the rows end lower and lower, so that one sees how it goes.
export function arching(seed = 13) { const p = new Pile(seed), upTo = [10, 10, 8, 7, 6, 5, 5]; wedges(p, 4, (i, r) => Math.min(i, WEDGES - 1 - i) < upTo[r]); return p.g; }
export const KEYSTONE = () => { const p = new Pile(3), P = wedge(KEY, 0), z = Math.min(...P.map(q => q[1])); cut(p.g.stonewarm, P.map(([u, v]) => [u, v - z]), -.60, .60, (u, v, d) => [u, d, v], { rnd: p.rnd, both: true }); return p.g; };
// Loose stones for the yard: long blocks and wedges, cut and waiting. k: which.
export const loose = k => { const p = new Pile(40 + k), g = new Geo(), l = [1.95, 1.6, 1.35, 1.1][k % 4]; if (k < 4) cut(g, [[-l / 2, 0], [l / 2, 0], [l / 2, .5], [-l / 2, .5]], -.42, .42, (u, z, d) => [u, d, z], { rnd: p.rnd, both: true }); else cut(g, [[-.30, 0], [.30, 0], [.36, .75], [-.36, .75]], -.62, .62, (u, z, d) => [u, d, z], { rnd: p.rnd, both: true }); return g; };
// The paved floor under a bay: long slabs, side by side, some tied with iron.
export function pavement(top, seed = 21) { const p = new Pile(seed), n = 20; for (let j = 0; j < n; j++) { const y0 = -9 + j * .9, L = p.joints(0, 12, 1.7, .7 + (j % 2) * .8); for (let i = 0; i + 1 < L.length; i++) { p.cut([[L[i], y0], [L[i + 1], y0], [L[i + 1], y0 + .9], [L[i], y0 + .9]], top + .012 * (p.rnd() - .5), top - (j && j < n - 1 ? .12 : .6), (u, v, d) => [u, v, d], { boss: .004, off: .016 }); if (i && p.rnd() < .3) p.clamp(L[i], y0 + .45, top + .012, 0); } } p.g.mortar.box(0, 12, -8.95, 8.95, top - .5, top - .035); return p.g; }
