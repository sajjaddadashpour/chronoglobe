// The fortress wall: large fitted stones outside, an earth bank with grass inside, a parapet with three loopholes in every length.
// The line is OpenStreetMap's; how high the wall stood at each spot is ours, between the 4 and 6 m that UNESCO gives (place.json).
import { Geo, random } from '../lib.mjs';
import { PLAN, clamp, ease, mix, near, noise } from './land.mjs';

export const TONES = ['granite', 'granitewarm', 'granitegrey'];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], cross = (u, v) => [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], unit = v => { const l = Math.hypot(...v) || 1; return v.map(x => x / l); };

// One stone with a soft swelling face: corners [lower left, lower right, upper right, upper left] as seen from outside. joint: half the gap; proud: how far it swells.
export function pillow(g, C, proud = .05, joint = .007, soft = .05) {
  const [a, b, c, d] = C, N = unit(cross(sub(b, a), sub(d, a))), w = (len(sub(b, a)) + len(sub(c, d))) / 2, h = (len(sub(d, a)) + len(sub(c, b))) / 2, eu = Math.min(.3, (joint + soft) / w), ev = Math.min(.3, (joint + soft) / h), ju = joint / w, jv = joint / h;
  const P = (u, v, o) => [0, 1, 2].map(k => mix(mix(a[k], b[k], u), mix(d[k], c[k], u), v) + N[k] * o), U = unit(sub(b, a)), V = unit(sub(d, a)), us = [ju, eu, 1 - eu, 1 - ju], vs = [jv, ev, 1 - ev, 1 - jv], id = [];
  for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) { const ri = i === 0 ? -1 : i === 3 ? 1 : 0, rj = j === 0 ? -1 : j === 3 ? 1 : 0, rim = ri || rj, n = unit(N.map((v, k) => v + U[k] * (ri * .8 + (i === 1 ? -.10 : i === 2 ? .10 : 0)) + V[k] * (rj * .8 + (j === 1 ? -.10 : j === 2 ? .10 : 0)))); id.push(g.vert(...P(us[i], vs[j], rim ? -.022 : proud), ...n)); }
  for (let j = 0; j < 3; j++) for (let i = 0; i < 3; i++) { const p = j * 4 + i; g.i.push(id[p], id[p + 1], id[p + 5], id[p], id[p + 5], id[p + 4]); } return g;
}
const len = v => Math.hypot(...v);
// A face laid in courses. P(u, z) is a spot of the wall's face, u to the right as seen from outside. lo(u), hi(u): its foot and its top.
export function laid(put, P, u0, u1, lo, hi, { size = .62, rise = .46, seed = 1, proud = .05, crook = .05, hole } = {}) {
  const q = random(seed); let z0 = 1e9, z1 = -1e9; for (let i = 0; i <= 40; i++) { const u = mix(u0, u1, i / 40); z0 = Math.min(z0, lo(u)); z1 = Math.max(z1, hi(u)); }
  const wob = (u, k) => crook * noise(u / 1.9, k * 3.7, seed); let z = z0, k = 0;
  while (z < z1 - .02) {
    const t = (z - z0) / Math.max(3, z1 - z0), h = rise * (1.18 - .36 * t) * (.86 + .28 * q()), za = z, zb = z1 - z - h < .16 ? z1 : z + h; let u = u0 - q() * size * .6; const A = (u, s) => clamp((s ? zb : za) + (s && zb === z1 || !s && !k ? 0 : wob(u, k + s)), lo(u), hi(u));
    while (u < u1 - .01) {
      let w = size * (1.3 - .35 * t) * (.62 + .85 * q()), a = Math.max(u0, u), b = u + w; if (u1 - b < size * .35) b = u1; u = b; if (b - a < .06) continue; const la = clamp((q() - .5) * .10, u0 - a, 9), lb = 0, C = [[a, A(a, 0)], [b, A(b, 0)], [b, A(b, 1)], [a, A(a, 1)]]; if (C[3][1] - C[0][1] < .05 && C[2][1] - C[1][1] < .05) continue; if (hole?.((a + b) / 2, (za + zb) / 2, b - a, zb - za)) continue;
      put(Math.floor(q() * 3), C.map(([x, y]) => P(x, y)), proud * (.35 + 1.1 * q()));
    }
    z = zb; k++;
  }
}
export const layer = (S, el) => { const G = [0, 1, 2].map(k => S.mesh(el, TONES[k])); return (k, C, o) => pillow(G[k], C, o); };

// ---------- the line of the wall ----------
export class Rampart {
  // line: plan points from east to west, so that the outside lies to the right. pins: [x, y, height of the walk] near gates and towers.
  constructor(land, line, pins, { step = 1.5, lift = 4.0 } = {}) {
    const P = []; let L = 0; this.at = []; for (let i = 0; i + 1 < line.length; i++) { const [a, b] = [line[i], line[i + 1]], l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(l / step)); for (let q = 0; q < n; q++) P.push([mix(a[0], b[0], q / n), mix(a[1], b[1], q / n), L + l * q / n]); L += l; } P.push([...line.at(-1), L]); this.L = L; this.line = line;
    const n = P.length; this.P = P.map((p, i) => { const a = P[Math.max(0, i - 1)], b = P[Math.min(n - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return { x: p[0], y: p[1], s: p[2], o: [(b[1] - a[1]) / l, -(b[0] - a[0]) / l] }; });
    const G = this.P.map(p => land.at(p.x - p.o[0] * 9, p.y - p.o[1] * 9)), smooth = G.map((_, i) => { let s = 0, w = 0; for (let q = -9; q <= 9; q++) if (G[i + q] !== undefined) { s += G[i + q]; w++; } return s / w; });
    const pin = pins.map(([x, y, z]) => [near(line, x, y).s, z]).sort((a, b) => a[0] - b[0]);
    this.P.forEach((p, i) => { const auto = smooth[i] + lift; if (!pin.length) { p.z = auto; return; } const [a, b] = [pin[0], pin.at(-1)]; if (p.s <= a[0]) p.z = mix(a[1], auto, ease(0, 34, a[0] - p.s)); else if (p.s >= b[0]) p.z = mix(b[1], auto, ease(0, 34, p.s - b[0])); else { let k = 1; while (pin[k][0] < p.s) k++; p.z = mix(pin[k - 1][1], pin[k][1], (p.s - pin[k - 1][0]) / (pin[k][0] - pin[k - 1][0] || 1)); } });
    this.P.forEach(p => { p.g = land.at(p.x + p.o[0] * .8, p.y + p.o[1] * .8); p.i = land.at(p.x - p.o[0] * 9, p.y - p.o[1] * 9); });
  }
  k(s) { let lo = 0, hi = this.P.length - 2; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (this.P[m].s <= s) lo = m; else hi = m - 1; } const a = this.P[lo], b = this.P[lo + 1]; return [a, b, clamp((s - a.s) / (b.s - a.s || 1))]; }
  z(s) { const [a, b, t] = this.k(s); return mix(a.z, b.z, t); }
  ground(s) { const [a, b, t] = this.k(s); return mix(a.g, b.g, t); }
  spot(s, o = 0, z = 0) { const [a, b, t] = this.k(s); return [mix(a.x, b.x, t) + mix(a.o[0], b.o[0], t) * o, mix(a.y, b.y, t) + mix(a.o[1], b.o[1], t) * o, z]; }
  s(x, y) { return near(this.line, x, y).s; }
  rot(s) { const [a, b] = this.k(s); return Math.atan2(b.y - a.y, b.x - a.x); }
  // Where the line turns sharply between s0 and s1: no stone may lie across such a corner.
  corners(s0, s1) { const L = this.line, out = [s0]; let s = 0; for (let i = 1; i + 1 < L.length; i++) { const [a, b, c] = [L[i - 1], L[i], L[i + 1]], d = Math.atan2(c[1] - b[1], c[0] - b[0]) - Math.atan2(b[1] - a[1], b[0] - a[0]); s += Math.hypot(b[0] - a[0], b[1] - a[1]); if (Math.abs(Math.atan2(Math.sin(d), Math.cos(d))) > .3 && s > s0 + .3 && s < s1 - .3) out.push(s); } return [...out, s1]; }
  // The outer face from s0 to s1. fine: single stones; otherwise a plain band with a picture of stones. up: 0 to 1, how much of it is built.
  face(S, el, s0, s1, fine, up = () => 1) {
    const foot = s => this.ground(s) - .5, top = s => mix(foot(s) + .3, this.z(s), up(s)), P = (s, z) => this.spot(s, .08 * (this.z(s) - z) + .05 * Math.sin(clamp((this.z(s) - z) / 5) * 3.14), z);
    if (fine) { const put = layer(S, el); const C = this.corners(s0, s1); for (let c = 0; c + 1 < C.length; c++) for (let s = C[c]; s < C[c + 1] - .02; s += 24) laid(put, P, s, Math.min(C[c + 1], s + 24), foot, top, { seed: Math.round(s * 7) + 3, size: .78, rise: .50, crook: .09 }); }
    const g = S.mesh(el, fine ? 'joints' : 'wallstone'), back = fine ? .06 : 0, C = fine ? this.corners(s0, s1) : [s0, s1], D = C.slice(1).flatMap((e, c) => { const n = Math.max(1, Math.round((e - C[c]) / (fine ? 1.2 : 4))); return Array.from({ length: n }, (_, i) => [mix(C[c], e, i / n), mix(C[c], e, (i + 1) / n)]); });
    for (const [a, b] of D) { const Q = (s, z) => { const p = P(s, z), o = this.spot(s, 0), e = this.spot(s, 1); return [p[0] - (e[0] - o[0]) * back, p[1] - (e[1] - o[1]) * back, z]; }; for (const [t0, t1] of [[0, .5], [.5, 1]]) g.quad(Q(a, mix(foot(a), top(a), t0)), Q(b, mix(foot(b), top(b), t0)), Q(b, mix(foot(b), top(b), t1)), Q(a, mix(foot(a), top(a), t1))); }
  }
  // The walk on top, trodden earth, and the grass bank down to the ground inside. open: the bank is left out (beside a gate).
  bank(S, el, s0, s1, { wide = 3.4, up = () => 1, run = 1.45, coarse = false } = {}) {
    const n = Math.max(1, Math.round((s1 - s0) / (coarse ? 6 : 1.5))), walk = S.mesh(el, 'walkway'), slope = S.mesh(el, 'bank'), row = i => { const s = mix(s0, s1, i / n), [p, q, t] = this.k(s), z = mix(this.ground(s), this.z(s), up(s)), low = mix(p.i, q.i, t) - .25, reach = Math.max(.6, (z - low) * run), f = o => { const c = clamp((o - wide) / reach); return z + (low - z) * (c * c * (3 - 2 * c) * .55 + c * .45); }; return { s, f, reach, pts: [0, 1.2, 2.4, wide].map(o => this.spot(s, -o, z + (o === 0 ? 0 : -.02 * o))), down: [0, .14, .32, .55, .78, 1].map(c => { const o = wide + c * reach; return this.spot(s, -o, f(o) - .07); }) }; };
    let last = row(0); for (let i = 1; i <= n; i++) { const r = row(i); for (const [G, A, B] of [[walk, last.pts, r.pts], [slope, last.down, r.down]]) for (let k = 0; k + 1 < A.length; k++) smoothQuad(G, A[k], B[k], B[k + 1], A[k + 1]); last = r; }
    (this.zones ||= []).push({ s0, s1, wide, up, run });
  }
  // Height one stands at on the wall or its bank, or null.
  stand(x, y) { const q = near(this.line, x, y); if (q.side > 0 && q.d > .1) return null; const Z = this.zones?.find(z => q.s >= z.s0 - .05 && q.s <= z.s1 + .05); if (!Z) return null; const [p, r, t] = this.k(q.s), z = mix(this.ground(q.s), this.z(q.s), Z.up(q.s)), low = mix(p.i, r.i, t) - .25, reach = Math.max(.6, (z - low) * Z.run), c = (q.d - Z.wide) / reach; if (c > 1) return null; const e = clamp(c); return z + (low - z) * (e * e * (3 - 2 * e) * .55 + e * .45) - (c > 0 ? .07 : .02 * q.d); }
  // The parapet: lengths of about four metres with a gap between, each with a loophole that looks far and one on each side that looks down.
  parapet(S, el, s0, s1, { every = 4.3, step = true, bars = true } = {}) {
    const n = Math.max(1, Math.round((s1 - s0) / every));
    for (let i = 0; i < n; i++) { const a = mix(s0, s1, i / n), b = mix(s0, s1, (i + 1) / n), m = (a + b) / 2, A = this.spot(a), B = this.spot(b), l = Math.hypot(B[0] - A[0], B[1] - A[1]), rot = Math.atan2(B[1] - A[1], B[0] - A[0]), z = Math.min(this.z(a), this.z(b)) - .05, mx = (A[0] + B[0]) / 2, my = (A[1] + B[1]) / 2, k = i % 3; if (l < 1) continue; merlon(S, el, mx, my, z, rot, l, k); if (bars) S.nav.bars.push({ l: [...A, ...B].filter((_, q) => q % 3 !== 2).concat(.42), z: z - 9, h: z + 1.4 }); }
  }
  // The wall as a barrier only, where it has no parapet yet.
  barrier(S, s0, s1, top) { const n = Math.max(1, Math.round((s1 - s0) / 4.3)); for (let i = 0; i < n; i++) { const a = mix(s0, s1, i / n), b = mix(s0, s1, (i + 1) / n), A = this.spot(a), B = this.spot(b), z = Math.min(this.z(a), this.z(b)); S.nav.bars.push({ l: [A[0], A[1], B[0], B[1], .42], z: z - 9, h: top ?? z - .2 }); } }
}
const smoothQuad = (g, a, b, c, d) => g.quad(a, b, c, d); // a to b leads inwards, a to d onwards: the outside is up
// ---------- one length of parapet, 4.3 m, its face on y = 0, body to y = .82 ----------
const HOLES = [[-1.25, .22, .34, 1], [0, .24, .52, 0], [1.25, .22, .34, 1]]; // where, how wide, height, looks down
export function merlonShape(seed, L = 4.02, H = 1.28, D = .80) {
  const K = { stone: [new Geo(), new Geo(), new Geo()], core: new Geo(), cap: new Geo(), line: new Geo() }, hole = (u, z, w, h) => HOLES.some(([x, q, y]) => Math.abs(u - x) < (w + q) / 2 - .02 && Math.abs(z - y - .13) < (h + .26) / 2 - .02), put = f => (k, C, o) => pillow(K.stone[k], C.map(f), o, .014, .03);
  // two faces of small stones in lime, the holes left open
  for (const [side, f] of [[1, ([u, z]) => [u, 0, z]], [-1, ([u, z]) => [-u, D, z]]]) { const cuts = [-L / 2, ...HOLES.flatMap(([x, w]) => [x - w / 2, x + w / 2]), L / 2], q = random(seed * 13 + side); for (let i = 0; i + 1 < cuts.length; i++) { const a = cuts[i], b = cuts[i + 1], h = i % 2 ? HOLES[(i - 1) / 2] : null, parts = h ? [[0, h[2] - (side < 0 ? 0 : h[3] * .22)], [h[2] + .26, H]] : [[0, H]]; for (const [z0, z1] of parts) laid(put(f), (u, z) => [u, z], a * side < b * side ? a : -b, a * side < b * side ? b : -a, () => z0, () => z1, { size: .36, rise: .25, seed: seed * 31 + i * 7 + side, proud: .018, crook: .012 }); } }
  const solid = [[-L / 2 + .02, L / 2 - .02, .03, D - .03, -.3, H - .01]], cut = HOLES.map(([x, w, z]) => [x - w / 2, x + w / 2, -.1, D + .1, z, z + .26]);
  { // the body behind the stones, with the holes through it
    const g = K.core, xs = [-L / 2 + .02, ...HOLES.flatMap(([x, w]) => [x - w / 2, x + w / 2]), L / 2 - .02], y0 = .03, y1 = D - .03; for (let i = 0; i + 1 < xs.length; i++) { const h = i % 2 ? HOLES[(i - 1) / 2] : null, a = xs[i], b = xs[i + 1]; if (!h) { g.box(a, b, y0, y1, -.3, H - .01); continue; } const d = h[3] * .30; g.box(a, b, y0, y1, h[2] + .26, H - .01); g.quad([a, y0, -.3], [b, y0, -.3], [b, y0, h[2] - d], [a, y0, h[2] - d]); g.quad([b, y1, -.3], [a, y1, -.3], [a, y1, h[2]], [b, y1, h[2]]); g.quad([a, y0, h[2] - d], [b, y0, h[2] - d], [b, y1, h[2]], [a, y1, h[2]]); } }
  // a cap of stone slabs that sheds the rain to both sides, and the thin course that juts out below the parapet
  { let x = -L / 2 - .03; const q = random(seed + 5); while (x < L / 2 - .05) { let w = .55 + .35 * q(); if (L / 2 + .03 - x - w < .3) w = L / 2 + .03 - x; K.cap.slab([[-.06, H], [D + .06, H], [D + .06, H + .07], [D / 2, H + .20 + .015 * q()], [-.06, H + .07]].map(([u, v]) => [u, v]), 'y', -(x + w - .006), -(x + .006)); x += w; } }
  K.line.box(-L / 2 - .15, L / 2 + .15, -.07, .06, -.16, -.06); return K;
}
const SHAPES = [1, 2, 3].map(k => merlonShape(k)), FAR = () => { const g = new Geo().box(-2.01, 2.01, 0, .8, -.3, 1.28); return g; }, SLITS = () => { const g = new Geo(); for (const [x, w, z] of HOLES) { g.quad([x - w / 2, -.004, z], [x + w / 2, -.004, z], [x + w / 2, -.004, z + .26], [x - w / 2, -.004, z + .26]); g.quad([x + w / 2, .804, z], [x - w / 2, .804, z], [x - w / 2, .804, z + .26], [x + w / 2, .804, z + .26]); } return g; };
export function merlon(S, el, x, y, z, rot, l, k, mats = TONES) { const at = { x, y, z, rot, s: [Math.round(l / 4.3 * 1000) / 1000, 1, 1] }; mats.forEach((m, i) => S.put(el, m, 'merlon' + k + i, () => SHAPES[k].stone[i], at, () => i ? new Geo() : FAR(), 46)); S.put(el, 'limejoint', 'merlon' + k, () => SHAPES[k].core, at, SLITS, 46); S.put(el, 'granitegrey', 'cap' + k, () => SHAPES[k].cap, at, () => new Geo().slab([[-.06, 1.28], [.86, 1.28], [.4, 1.47]], 'y', -2.03, 2.03), 60); S.put(el, 'granitegrey', 'line', () => SHAPES[k].line, at); }
// A plain wall with a low parapet for the far side of the town: a band, a walk, a jagged edge.
export function sweepWall(S, el, line, zAt, { h = 5.2, teeth = true } = {}) {
  const g = S.mesh(el, 'wallstone'), w = S.mesh(el, 'bank'), t = S.mesh(el, 'parapetfar'); for (let i = 0; i + 1 < line.length; i++) { const [a, b] = [line[i], line[i + 1]], l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (l < .5) continue; const o = [(b[1] - a[1]) / l, -(b[0] - a[0]) / l], za = zAt(...a), zb = zAt(...b), P = (p, d, z) => [p[0] + o[0] * d, p[1] + o[1] * d, z]; g.quad(P(a, .4, za - 1.5), P(b, .4, zb - 1.5), P(b, 0, zb + h), P(a, 0, za + h)); w.quad(P(b, -.8, zb + h - .1), P(b, -4, zb + h - .2), P(a, -4, za + h - .2), P(a, -.8, za + h - .1)); w.quad(P(b, -4, zb + h - .2), P(b, -10, zb - .3), P(a, -10, za - .3), P(a, -4, za + h - .2)); for (const [p, z, at] of [[a, za, 0], [b, zb, line.length - 2]]) if (i === at) for (const C of [[-.4, -4, -10]]) { const q = [P(p, C[0], z - 1), P(p, C[2], z - .4), P(p, C[1], z + h - .2), P(p, C[0], z + h - .1)]; w.quad(...q); w.quad(...q.reverse()); const k = at ? 1 : -1, e = [(b[0] - a[0]) / l * k, (b[1] - a[1]) / l * k], G = (s, d, y) => { const v = P(p, d, y); return [v[0] + e[0] * s, v[1] + e[1] * s, y]; }, top = G(0, -4, z + h - .2), F = [G(4.8, -.4, z - .4), G(4.8, -4, z - .4), G(4.2, -6.4, z - .4), G(2.6, -8.7, z - .4), G(0, -10, z - .3)], mid = F.map((v, i) => [mix(top[0], v[0], .55), mix(top[1], v[1], .55), mix(top[2], v[2], .42)]); const tri = (...v) => { w.tri(...v); w.tri(...v.reverse()); }; tri(G(0, -.4, z + h - .1), top, mid[0]); for (let i = 0; i + 1 < F.length; i++) { tri(top, mid[i], mid[i + 1]); tri(mid[i], F[i], F[i + 1]); tri(mid[i], F[i + 1], mid[i + 1]); } } /* its two ends */ const n = teeth ? Math.max(1, Math.round(l / 5)) : 1; for (let q = 0; q < n; q++) { const u0 = q / n, u1 = (q + (teeth ? .92 : 1)) / n, A = [mix(a[0], b[0], u0), mix(a[1], b[1], u0)], B = [mix(a[0], b[0], u1), mix(a[1], b[1], u1)], z0 = mix(za, zb, u0) + h, z1 = mix(za, zb, u1) + h, H = 1.4; t.quad(P(A, 0, z0 - .2), P(B, 0, z1 - .2), P(B, 0, z1 + H), P(A, 0, z0 + H)); t.quad(P(B, -.8, z1 - .2), P(A, -.8, z0 - .2), P(A, -.8, z0 + H), P(B, -.8, z1 + H)); t.quad(P(A, 0, z0 + H), P(B, 0, z1 + H), P(B, -.8, z1 + H), P(A, -.8, z0 + H)); t.quad(P(A, -.8, z0 - .2), P(A, 0, z0 - .2), P(A, 0, z0 + H), P(A, -.8, z0 + H)); t.quad(P(B, 0, z1 - .2), P(B, -.8, z1 - .2), P(B, -.8, z1 + H), P(B, 0, z1 + H)); } }
}
export const EAST = PLAN.walls[1], GUNS = PLAN.named['bukdong-poru'], WEST = PLAN.walls[2].filter(([x, y]) => Math.hypot(x - GUNS[0], y - GUNS[1]) > 9.5); // the map's line runs round the brick tower; ours goes on behind it
