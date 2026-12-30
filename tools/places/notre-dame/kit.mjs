// Gothic building parts for any place: pointed arches, walls with openings, mouldings, ribbed vaults, columns with leaf capitals, windows with tracery,
// roses. Everything is drawn from a few measures. (docs/places.md, "Gothic buildings")
//   A wall is drawn on a plane of its own: u runs along it, z up, d into it (the front looks to -d). `on(u, z, d)` puts that plane into the place.
import { Geo, random } from '../lib.mjs';

export const mix = (a, b, t) => a + (b - a) * t, clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), ease = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const flat = (u, z, d) => [u, d, z];
// Stone work in two parts: walls of laid blocks, which show their joints, and what the carver cut from single pieces (shafts, mouldings, leaves), kept in `fine`.
export class Stone extends Geo { constructor() { super(); this.fine = new Geo(); } add(q, at) { super.add(q, at); if (q.fine?.i.length) this.fine.add(q.fine, at); return this; } }
export const own = g => g.fine || g;
export const masonry = (S, el) => { const g = S.mesh(el, 'stone'); if (!g.fine) { const f = S.mesh(el, 'smooth'); Object.defineProperty(g, 'fine', { value: f }); g.add = function (q, at) { Geo.prototype.add.call(g, q, at); if (q.fine?.i.length) f.add(q.fine, at); return g; }; } return g; };

// ---------- curves ----------
// One limb of a pointed arch: from the springing P straight up and over to the crown A, along one circle (or an ellipse, if it is flatter than a half circle).
export function limb(P, A, n = 9) {
  const dx = A[0] - P[0], dy = A[1] - P[1], d = Math.hypot(dx, dy) || 1e-6, h = A[2] - P[2], R = (d * d + h * h) / (2 * d), m = h >= d ? Math.asin(Math.min(1, h / R)) : Math.PI / 2;
  return Array.from({ length: n + 1 }, (_, i) => { const t = m * i / n, s = h >= d ? R * (1 - Math.cos(t)) : d * (1 - Math.cos(t)), z = h >= d ? R * Math.sin(t) : h * Math.sin(t); return [P[0] + dx * s / d, P[1] + dy * s / d, P[2] + z]; });
}
// The outline of an opening, from the left foot over the crown to the right foot: [u, z]. a: half its width.
export function outline({ c = 0, a, sill, spring, rise, n = 8 }) {
  const L = limb([c - a, 0, spring], [c, 0, spring + rise], n).map(p => [p[0], p[2]]), R = L.slice(0, -1).reverse().map(([u, z]) => [2 * c - u, z]);
  return [...(sill < spring - 1e-6 ? [[c - a, sill]] : []), ...L, ...R, ...(sill < spring - 1e-6 ? [[c + a, sill]] : [])];
}
export const circle = (c, z, r, n = 24, a0 = 0) => Array.from({ length: n + 1 }, (_, i) => { const t = a0 + i / n * Math.PI * 2; return [c + Math.cos(t) * r, z + Math.sin(t) * r]; });
// A flower with k round lobes round (c, z): the foils of Gothic tracery.
export const foils = (c, z, r, k = 4, n = 5, turn = 0) => { const P = [], q = Math.PI / k, m = r / (1 + Math.sin(q)), s = m * Math.sin(q); for (let i = 0; i < k; i++) for (let j = 0; j < n; j++) { const a = turn + i * 2 * q, b = a - Math.PI / 2 + Math.PI * (j + .5) / n; P.push([c + Math.cos(a) * m + Math.cos(b) * s, z + Math.sin(a) * m + Math.sin(b) * s]); } P.push(P[0]); return P; };

// ---------- walls ----------
// Heights of a hole at u: [lower, upper], or null beside it. A hole is a closed outline, given as points in order.
function span(H, u) { let lo = 1e9, hi = -1e9; const P = H.p; for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length]; if (Math.abs(a[0] - b[0]) < 1e-9) continue; const t = (u - a[0]) / (b[0] - a[0]); if (t < -1e-7 || t > 1 + 1e-7) continue; const z = mix(a[1], b[1], clamp(t)); lo = Math.min(lo, z); hi = Math.max(hi, z); } return hi > -1e9 ? [lo, hi] : null; }
// A wall from u0 to u1 and z0 to z1 (numbers, or functions of u), d0 to d1 deep, with holes through it. faces: which of front and back to draw.
export function pierced(g, { u0, u1, z0, z1, d0 = 0, d1 = .5, holes = [], on = flat, front = true, back = true, ends = false, top = false, foot = false, step = 0, reveal = true, more = [] }) {
  const H = holes.map(h => ({ p: Array.isArray(h) ? h : outline(h) })), f0 = typeof z0 === 'function' ? z0 : () => z0, f1 = typeof z1 === 'function' ? z1 : () => z1;
  for (const h of H) { h.a = Math.min(...h.p.map(q => q[0])); h.b = Math.max(...h.p.map(q => q[0])); }
  let U = [u0, u1, ...more, ...H.flatMap(h => h.p.map(q => q[0]))]; if (step) for (let u = u0 + step; u < u1; u += step) U.push(u); U = U.filter(u => u >= u0 - 1e-6 && u <= u1 + 1e-6).sort((a, b) => a - b).filter((u, i, L) => !i || u - L[i - 1] > 1e-4);
  const q = (a, b, za, zb, ya, yb) => { if (yb - ya < 1e-4 && zb - za < 1e-4) return; if (front) g.quad(on(a, za, d0), on(b, ya, d0), on(b, yb, d0), on(a, zb, d0)); if (back) g.quad(on(b, ya, d1), on(a, za, d1), on(a, zb, d1), on(b, yb, d1)); };
  for (let i = 0; i + 1 < U.length; i++) { const a = U[i], b = U[i + 1], m = (a + b) / 2, e = (b - a) * 1e-3, C = H.filter(h => h.a < m && h.b > m).map(h => [span(h, a + e), span(h, b - e)]).filter(s => s[0] && s[1]).sort((p, r) => p[0][0] + p[1][0] - r[0][0] - r[1][0]);
    let A = f0(a), B = f0(b); for (const [s, t] of C) { if (s[0] > A - 1e-6 || t[0] > B - 1e-6) q(a, b, A, Math.max(A, s[0]), B, Math.max(B, t[0])); A = Math.max(A, s[1]); B = Math.max(B, t[1]); } const za = f1(a), zb = f1(b); if (za > A + 1e-5 || zb > B + 1e-5) q(a, b, A, Math.max(A, za), B, Math.max(B, zb));
    if (top) g.quad(on(a, za, d0), on(b, zb, d0), on(b, zb, d1), on(a, za, d1)); if (foot) g.quad(on(b, f0(b), d0), on(a, f0(a), d0), on(a, f0(a), d1), on(b, f0(b), d1)); }
  if (reveal) for (const h of H) { const P = h.p, area = P.reduce((s, a, i) => { const b = P[(i + 1) % P.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0), Q = area > 0 ? P : [...P].reverse(); Q.forEach((a, i) => { const b = Q[(i + 1) % Q.length]; if (Math.hypot(a[0] - b[0], a[1] - b[1]) < 1e-5 || (Math.abs(a[1] - f0(a[0])) < 1e-4 && Math.abs(b[1] - f0(b[0])) < 1e-4)) return; g.quad(on(a[0], a[1], d0), on(b[0], b[1], d0), on(b[0], b[1], d1), on(a[0], a[1], d1)); }); }
  if (ends) for (const [u, s] of [[u0, 1], [u1, -1]]) { const a = f0(u), b = f1(u); s > 0 ? g.quad(on(u, a, d1), on(u, a, d0), on(u, b, d0), on(u, b, d1)) : g.quad(on(u, a, d0), on(u, a, d1), on(u, b, d1), on(u, b, d0)); }
  return g;
}
// A moulding drawn along a path [u, z] of the wall. prof: [out, d] from the inside of the opening outwards; out is measured away from the path's left hand
// when it runs over the crown from left to right, so a path from `outline` gives a frame round the opening.
export function mould(g, path, prof, { on = flat, close = false } = {}) {
  const n = path.length, P = close ? path.slice(0, -1) : path, m = P.length, N = P.map((p, i) => { const a = close ? P[(i + m - 1) % m] : P[Math.max(0, i - 1)], b = close ? P[(i + 1) % m] : P[Math.min(m - 1, i + 1)], w = (s, t) => { const x = t[0] - s[0], y = t[1] - s[1], l = Math.hypot(x, y) || 1; return [-y / l, x / l]; }, s = a === p ? w(p, b) : w(a, p), t = b === p ? s : w(p, b), x = s[0] + t[0], y = s[1] + t[1], k = x * s[0] + y * s[1] || 1; return [x / k, y / k]; });
  const at = (i, j) => { const k = i % m; return on(P[k][0] + N[k][0] * prof[j][0], P[k][1] + N[k][1] * prof[j][0], prof[j][1]); };
  own(g).sheet(close ? n - 1 : n - 1, prof.length - 1, (u, v) => at(Math.round(u * (n - 1)), Math.round(v * (prof.length - 1))), close); return g;
}
// Profiles for mouldings. roll: a round bar between two hollows; splay: steps with a roll on each.
export const roll = (r, d = 0, o = 0) => Array.from({ length: 7 }, (_, i) => { const a = Math.PI * i / 6; return [o + r - r * Math.cos(a), d - r * Math.sin(a)]; });
export const splay = (orders, w, deep, d = 0) => { const P = []; for (let i = 0; i < orders; i++) { const o = i * w, y = d - i * deep, r = Math.min(w, deep) * .30; P.push([o, y], [o + w * .12, y - deep * .16], ...roll(r, y - deep * .16, o + w * .16), [o + w - .02, y - deep * .16], [o + w, y - deep * .3]); } P.push([orders * w, d - orders * deep]); return P; };

// ---------- ribs and vaults ----------
// A rib that hangs under a vault along a curve of points: a square back with a round roll below.
export function rib(g, C, w = .34, h = .42, seg = 6) {
  const S = [[-w / 2, .10], [-w / 2, -h * .32], [-w * .36, -h * .42], ...Array.from({ length: seg + 1 }, (_, i) => { const a = Math.PI * i / seg; return [-Math.cos(a) * w * .34, -h * .55 - Math.sin(a) * h * .45]; }), [w * .36, -h * .42], [w / 2, -h * .32], [w / 2, .10]], n = C.length;
  const F = C.map((p, i) => { const a = C[Math.max(0, i - 1)], b = C[Math.min(n - 1, i + 1)], t = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(...t) || 1, e = [C[n - 1][0] - C[0][0], C[n - 1][1] - C[0][1]], q = Math.hypot(...e) || 1, s = [-e[1] / q, e[0] / q, 0], T = t.map(v => v / l); return [p, s, [s[1] * T[2], -s[0] * T[2], s[0] * T[1] - s[1] * T[0]]]; });
  own(g).sheet(S.length - 1, n - 1, (u, v) => { const [p, s, q] = F[Math.round(v * (n - 1))], [a, b] = S[Math.round(u * (S.length - 1))], k = q[2] < 0 ? -1 : 1; return [0, 1, 2].map(i => p[i] + s[i] * a + q[i] * k * b); }); return g;
}
// The curved web of a vault between two curves that start at the same springing: seen from below.
export function web(g, A, B, m = 5, crown = .12) {
  const n = A.length - 1, f = (u, v) => { const i = Math.round(v * n), t = u, a = A[i], b = B[i]; return [mix(a[0], b[0], t), mix(a[1], b[1], t), mix(a[2], b[2], t) + crown * Math.sin(Math.PI * t) * v]; };
  const a = f(.4, .6), b = f(.6, .6), c = f(.5, Math.min(1, .6 + 1 / n)), z = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); return z < 0 ? g.sheet(m, n, f) : g.sheet(m, n, (u, v) => f(1 - u, v));
}
// A ribbed vault. keys: the middle; feet: springings in order round it, [x, y, z]; arches: the crown height over the side from one foot to the next (0: open).
export function vault(g, r, { key, feet, crowns, n = 9, w = .34, h = .42, side = true, wall = .3 }) {
  const K = feet.map(f => limb(f, key, n)), m = feet.length;
  feet.forEach((f, i) => { rib(r, K[i], w, h); const e = feet[(i + 1) % m], z = crowns[i]; if (!z) return; const A = [(f[0] + e[0]) / 2, (f[1] + e[1]) / 2, z], a = limb(f, A, n), b = limb(e, A, n); web(g, K[i], a); web(g, K[(i + 1) % m], b); g.tri(K[i][n], K[(i + 1) % m][n], a[n]); if (side) { rib(r, a, wall, wall); rib(r, b, wall, wall); } });
  boss(r, key, w * .95); return g;
}
export function boss(g, [x, y, z], r = .32) { const q = new Geo().lathe([[.001, -.46], [r * .5, -.45], [r * .72, -.38], [r, -.30], [r * 1.05, -.16], [r * .9, .05]], 14); for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; q.ball(Math.cos(a) * r * .62, Math.sin(a) * r * .62, -.42, r * .30, r * .30, r * .22, 7, 5); } own(g).add(q, { x, y, z }); return g; }

// ---------- columns ----------
// Foot of a column: square plinth, two rounds with a hollow between, a leaf on each corner.
export function base(g, r, { x = 0, y = 0, z = 0, h = .62, wide = 1.62, seg = 24, round = false } = {}) { const b = r * wide, q = new Geo(); if (round) q.lathe([[b, 0], [b, h * .42], [b * .97, h * .45]], 8); else { q.box(-b, b, -b, b, 0, h * .42); }
  q.lathe([[b * .92, h * .42], [b * .985, h * .48], [b * .98, h * .58], [b * .90, h * .64], [r * 1.18, h * .70], [r * 1.13, h * .78], [r * 1.16, h * .84], [r * 1.25, h * .87], [r * 1.25, h * .93], [r * 1.12, h * .98], [r * 1.0, h]], seg); if (!round) for (let i = 0; i < 4; i++) { const a = Math.PI / 4 + i * Math.PI / 2; q.ball(Math.cos(a) * b * 1.1, Math.sin(a) * b * 1.1, h * .45, b * .20, b * .20, h * .13, 7, 5); } own(g).add(q, { x, y, z }); return g; }
// Leaves of a capital, one row: broad ribs that bend outwards and roll up at the tip.
function leaf(g, a, r, z, h, w, out) { const c = Math.cos(a), s = Math.sin(a), P = t => [r * (1 + .02) + out * t ** 2.6, z + h * (t < .82 ? t : .82 + (t - .82) * .1)], f = (u, v) => { const [q, y] = P(v), k = (u - .5) * w * (1 - .55 * v ** 2) * (1 + .18 * Math.sin(v * 17)), lift = -Math.abs(u - .5) * .16 * w + .05 * w * Math.exp(-(((u - .5) / .09) ** 2)); return [c * (q + lift) - s * k, s * (q + lift) + c * k, y]; }; g.sheet(4, 7, f); const [q, y] = P(1); g.ball(c * (q + .01), s * (q + .01), y - h * .03, h * .085, w * .24, h * .10, 7, 5); }
export function capital(g, r, h, { x = 0, y = 0, z = 0, n = 8, rows = 2, top = 1.42, abacus = 'square', seg = 20, turn = 0 } = {}) {
  const q = new Geo(), H = h * .80, R = r * top; q.lathe([[r * 1.0, -.02], [r * 1.14, .0], [r * 1.14, h * .05], [r * 1.02, h * .07], [r * 1.02, H * .4], [r * 1.10, H * .7], [R * .92, H * .95], [R * .93, H]], seg);
  for (let k = 0; k < rows; k++) for (let i = 0; i < n; i++) leaf(q, turn + (i + (k % 2 ? .5 : 0)) / n * Math.PI * 2, r * (1.0 + .05 * k), H * (.08 + k * .34), H * (rows > 1 ? .55 : .85), Math.PI * 2 * r * 1.05 / n * .86, (R - r) * (rows > 1 ? .55 + .5 * k : 1.0));
  if (abacus === 'square') { q.box(-R, R, -R, R, H, H + h * .11); q.box(-R * 1.07, R * 1.07, -R * 1.07, R * 1.07, H + h * .11, h); } else { const e = Array.from({ length: 8 }, (_, i) => [Math.cos((i + .5) * Math.PI / 4), Math.sin((i + .5) * Math.PI / 4)]); q.prism(e.map(v => [v[0] * R * 1.06, v[1] * R * 1.06]), H, H + h * .11); q.prism(e.map(v => [v[0] * R * 1.14, v[1] * R * 1.14]), H + h * .11, h); }
  own(g).add(q, { x, y, z }); return g;
}
export function column(g, r, z0, z1, { x = 0, y = 0, cap = r * 1.7, foot = r * .9, n = 8, rows = 2, seg = 24, abacus = 'square', top = 1.42 } = {}) { base(g, r, { x, y, z: z0, h: foot, seg }); g.add(new Geo().lathe([[r, z0 + foot], [r * .985, z1 - cap]], seg), { x, y }); return capital(g, r * .985, cap, { x, y, z: z1 - cap, n, rows, abacus, top }); }
// A slim shaft with a small foot and a leaf capital.
export function shaft(g, x, y, z0, z1, r = .09, { cap = r * 3.4, seg = 10, leaves = 5 } = {}) { g = own(g); g.add(new Geo().lathe([[r * 1.7, 0], [r * 1.7, r * .8], [r * 1.35, r * 1.3], [r * 1.5, r * 1.8], [r * 1.05, r * 2.4], [r, r * 2.5], [r, z1 - z0 - cap], [r * 1.22, z1 - z0 - cap], [r * 1.22, z1 - z0 - cap + r * .25], [r * 1.05, z1 - z0 - cap + r * .4], [r * 1.25, z1 - z0 - cap * .45], [r * 1.85, z1 - z0 - r * .8], [r * 1.9, z1 - z0]], seg), { x, y, z: z0 }); for (let i = 0; i < leaves; i++) { const a = i / leaves * 6.2832 + .4; g.ball(x + Math.cos(a) * r * 1.62, y + Math.sin(a) * r * 1.62, z1 - r * 1.25, r * .42, r * .42, r * .46, 6, 4); } return g; }

// ---------- windows ----------
// Glass: flat panes that carry a drawing of their own. uv: across the light from -1 to 1, and up it in half widths; `id` tells one light from the next.
export function pane(g, P, c, a, sill, d, on, id = 0) { // P: the outline of a light, [u, z]
  g.t ||= []; const lo = Math.min(...P.map(p => p[0])), hi = Math.max(...P.map(p => p[0])), U = [...new Set(P.map(p => +p[0].toFixed(4)))].sort((x, y) => x - y), H = { p: P }, k = (u, z) => g.t.push((u - c) / a * .98 + id * 4, (z - sill) / a), N = (() => { const o = on(0, 0, d), x = on(1, 0, d), y = on(0, 1, d), p = [0, 1, 2].map(i => x[i] - o[i]), q = [0, 1, 2].map(i => y[i] - o[i]), n = [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]], l = Math.hypot(...n); return n.map(v => v / l * (on === flat ? -1 : 1)); })(); // it looks out of the building: a front is seen from outside, everything drawn without `on` from inside
  for (let i = 0; i + 1 < U.length; i++) { const e = (U[i + 1] - U[i]) * 1e-3, A = span(H, Math.max(lo, U[i] + e)), B = span(H, Math.min(hi, U[i + 1] - e)); if (!A || !B) continue; const v = [[U[i], A[0]], [U[i + 1], B[0]], [U[i + 1], B[1]], [U[i], A[1]]].map(([u, z]) => { k(u, z); return g.vert(...on(u, z, d), ...N); }); g.i.push(v[0], v[1], v[2], v[0], v[2], v[3]); } return g;
}
// Two lights and a round one over them, in a pointed opening: plate `d` deep. Returns the outlines of the lights.
export function twin({ c = 0, a, sill, spring, rise, n = 8 }, { mid = .20, edge = .16, eye = .40, foil = 0 } = {}) {
  const l = (a - edge - mid / 2) / 2, x = mid / 2 + l, r = a * eye, top = spring + rise, zr = top - r - edge * 1.9 - rise * .06, s = zr - r * .62 - l * 1.55, R = foil ? foils(c, zr, r, foil, 5, Math.PI / 4) : circle(c, zr, r, 20);
  return [{ p: outline({ c: c - x, a: l, sill, spring: s, rise: l * 1.45, n: 6 }), c: c - x, a: l }, { p: outline({ c: c + x, a: l, sill, spring: s, rise: l * 1.45, n: 6 }), c: c + x, a: l }, { p: R, c, a: r, sill: zr }];
}
export function window(stone, glass, W, { d0 = .25, d1 = .55, on = flat, frame = .12, lights = null, id = 0, open = false, panes = true, bars = null } = {}) {
  const L = lights || [{ p: outline({ ...W, a: W.a - .1, rise: W.rise - .1 }), c: W.c || 0, a: W.a }], big = outline(W), H = { p: big };
  stone = own(stone); if (lights) { const f = u => { const s = span(H, clamp(u, (W.c || 0) - W.a + 1e-4, (W.c || 0) + W.a - 1e-4)); return s ? s[1] : W.spring; }; pierced(stone, { u0: (W.c || 0) - W.a, u1: (W.c || 0) + W.a, z0: W.sill, z1: f, d0, d1, holes: L.map(q => q.p), on, more: big.map(p => p[0]) }); for (const q of L) mould(stone, q.p[0][1] === q.p.at(-1)[1] && q.p[0][0] !== q.p.at(-1)[0] ? q.p : [...q.p].reverse(), roll(.045, d0, -.05), { on, close: q.p[0][0] === q.p.at(-1)[0] }); }
  if (panes && !open) L.forEach((q, i) => pane(glass, q.p, q.c, q.a, q.sill ?? W.sill, (d0 + d1) / 2, on, id + i));
  if (bars) for (const q of L) { if (q.a < .3) continue; for (let z = (q.sill ?? W.sill) + .8; z < Math.max(...q.p.map(p => p[1])) - .3; z += .85) { const s = q.a; const [x0, x1] = [q.c - s, q.c + s], A = on(x0, z, d0 + .02), B = on(x1, z, d0 + .02); bars.bar([A, B], .02, 4); } }
}
// A rose: a wheel of `k` petals (doubled in the outer ring), with stone as thin as the masons dared. Returns the outlines of its panes.
export function rose(stone, glass, { z, r, k = 12, d0 = .2, d1 = .55, on = flat, bars = .13, hub = .17, id = 0 }) { stone = own(stone);
  const b = (p, q, w = bars) => { const m = (d0 + d1) / 2, A = on(p[0], p[1], m), B = on(q[0], q[1], m); stone.bar([A, B], w, 6); }, P = (a, s) => [Math.sin(a) * s, z + Math.cos(a) * s], arcAt = (a, s, w, up, n = 6) => Array.from({ length: n + 1 }, (_, i) => { const t = i / n * Math.PI, q = a + w * Math.cos(t); return P(q, s + up * Math.sin(t)); }), line = (L, w) => stone.bar(L.map(p => on(p[0], p[1], (d0 + d1) / 2)), w, 6);
  const ring = (s, w, n = 48) => line(Array.from({ length: n + 1 }, (_, i) => P(i / n * 6.2832, s)), w), R = r - .02, r0 = r * hub, r1 = r * .60, r2 = r * .64;
  ring(r0, bars * 1.15, 24); ring(R - .1, bars * 1.5, 64); const w = Math.PI / k; for (let i = 0; i < k; i++) { const a = i * 2 * w; b(P(a + w, r0), P(a + w, r1 - .02), bars * .95); line(arcAt(a, r1 - w * r1 * .8, w, w * r1 * .95), bars * .85); for (const s of [0, 1]) { const q = a + s * w; b(P(q + w / 2, r2 + w * r * .10), P(q + w / 2, R - w * r * .5), bars * .8); line(arcAt(q, R - w * r * .58, w / 2, w * r * .48), bars * .8); } line([...Array(9)].map((_, j) => P(a - w + j / 8 * 2 * w, r1 + w * r1 * .18 + .02 * 0)), bars * .7);
    for (const s of [-1, 1]) line(circle(0, 0, w * r * .20, 8).map(([x, y]) => { const q = P(a + s * w, r1 + w * r * -.02); return [q[0] + x, q[1] + y]; }), bars * .55); }
  // glass behind it all: one disc, cut into petals so that each carries its own pattern
  glass.t ||= []; const m = (d0 + d1) / 2 + .02, o = on(0, 0, m), X = on(1, 0, m), Y = on(0, 1, m), u = [0, 1, 2].map(i => X[i] - o[i]), v = [0, 1, 2].map(i => Y[i] - o[i]), N = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], put = (p, s, t, j) => { glass.t.push(s * .98 + j * 4, t); return glass.vert(...on(p[0], p[1], m), ...N); };
  const cell = (a, h, s0, s1, j, n = 4) => { const wide = h * (s0 + s1) / 2; for (let i = 0; i < n; i++) { const A = a - h + i / n * 2 * h, B = a - h + (i + 1) / n * 2 * h, x = i / n * 2 - 1, y = (i + 1) / n * 2 - 1, q = [put(P(A, s0), x, 0, j), put(P(A, s1), x, (s1 - s0) / wide, j), put(P(B, s1), y, (s1 - s0) / wide, j), put(P(B, s0), y, 0, j)]; glass.i.push(q[0], q[1], q[2], q[0], q[2], q[3]); } };
  for (let i = 0; i < k; i++) { cell(i * 2 * w, w, r0, r1, id + i); cell(i * 2 * w, w / 2, r1, R, id + i + 20); cell(i * 2 * w + w, w / 2, r1, R, id + i + 33); cell(i * 2 * w, w, .02, r0, id + 50, 2); }
}
// Crockets: small curled leaves up a sloping edge, and the flower on top.
export function crockets(g, A, B, n, s = .16, side = [0, 0, 1]) { g = own(g); for (let i = 0; i < n; i++) { const t = (i + .5) / n, p = [0, 1, 2].map(k => mix(A[k], B[k], t)); g.ball(p[0] + side[0] * s * .7, p[1] + side[1] * s * .7, p[2] + side[2] * s * .7, s * .62, s * .62, s * .5, 6, 4); g.ball(p[0] + side[0] * s * 1.25, p[1] + side[1] * s * 1.25, p[2] + side[2] * s * 1.25 - s * .1, s * .42, s * .42, s * .34, 6, 4); } return g; }
export function finial(g, x, y, z, s = .3) { g = own(g); g.add(new Geo().lathe([[s * .35, 0], [s * .28, s * .8], [s * .5, s * .95], [s * .25, s * 1.15], [s * .2, s * 1.5], [s * .42, s * 1.75], [s * .2, s * 2.05], [.001, s * 2.2]], 8), { x, y, z }); for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2; g.ball(x + Math.cos(a) * s * .62, y + Math.sin(a) * s * .62, z + s * 1.05, s * .30, s * .30, s * .24, 6, 4); } return g; }
// A pinnacle: a square turret with a steep spire, crockets on its edges.
export function pinnacle(g, x, y, z, w, h, spire, { n = 6, rot = 0 } = {}) { const q = new Stone(); q.box(-w, w, -w, w, 0, h); for (let i = 0; i < 4; i++) { const f = new Stone(); pierced(f, { u0: -w * .98, u1: w * .98, z0: h, z1: u => h + (w - Math.abs(u)) * 2.1, d0: -w - .06, d1: -w + .2, holes: [], more: [0], back: false }); f.box(-w * 1.06, w * 1.06, -w * 1.06, -w, h - .12, h); q.add(f, { rot: i * Math.PI / 2 }); const a = Math.PI / 4 + i * Math.PI / 2, d = [Math.cos(a), Math.sin(a), .25]; crockets(q, [d[0] * w * 1.2, d[1] * w * 1.2, h + .2], [d[0] * .06, d[1] * .06, h + spire], n, w * .30, d); }
  q.lathe([[w * 1.30, h], [.05, h + spire]], 4, () => 1); finial(q, 0, 0, h + spire - .1, w * .55); return g.add(q, { x, y, z, rot }); }
// A gable over a window or a door: a steep stone triangle with crockets, pierced by a round.
export function gable(g, { a, z, h, d0 = 0, d1 = .3, on = flat, eye = .28, n = 7, edge = .16, crocket = .16, foot = 0 }) { const top = g; g = own(g); const f = u => z + h * (1 - Math.abs(u) / a), hole = eye ? [foils(0, z + h * .36, a * eye, 3, 5, Math.PI / 2)] : []; pierced(g, { u0: -a, u1: a, z0: foot ? u => Math.max(z, foot(u)) : z, z1: f, d0, d1, holes: hole, on, more: [0] }); for (const s of [-1, 1]) { const P = [[s * a, z], [0, z + h]].map(([u, y]) => [u, y]), m = (d0 + d1) / 2; g.bar([on(P[0][0], P[0][1], m), on(P[1][0], P[1][1], m)], edge, 6); const A = on(P[0][0], P[0][1], m), B = on(P[1][0], P[1][1], m), l = Math.hypot(a, h), o = on(0, 0, 0), q = on(s * h / l, a / l, 0); crockets(g, A, B, n, crocket, [q[0] - o[0], q[1] - o[1], q[2] - o[2]]); } const T = on(0, z + h, (d0 + d1) / 2); return finial(g, T[0], T[1], T[2], crocket * 2); }
// A balustrade of small arches or foils along u.
export function rail(g, { u0, u1, z, h = 1.05, d = 0, t = .16, on = flat, every = .55 }) { g = own(g); const n = Math.max(1, Math.round((u1 - u0) / every)), w = (u1 - u0) / n, H = []; for (let i = 0; i < n; i++) H.push(outline({ c: u0 + (i + .5) * w, a: w * .33, sill: z + .16, spring: z + h * .60, rise: w * .42, n: 3 })); pierced(g, { u0, u1, z0: z, z1: z + h, d0: d, d1: d + t, holes: H, on, top: true, ends: true }); const A = on(u0, z + h, d + t / 2), B = on(u1, z + h, d + t / 2); g.bar([A, B], t * .62, 6); return g; }
export { flat, random, span };
