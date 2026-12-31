// The ridge of Machu Picchu: terraced ground cut cleanly where a wall stands, the stone faces of the terraces, the ways and stairs, and the
// mountains round it. Where walls and ways run is mapped (OpenStreetMap); heights come from Copernicus DEM through terrain.py. How each
// single stone lies is ours.
import { readFileSync } from 'node:fs';
import { Geo, random } from '../lib.mjs';
import { noise } from '../teotihuacan/hand.mjs';

const read = f => JSON.parse(readFileSync(new URL(f, import.meta.url)));
export const plan = read('./plan.json'), land = read('./terrain.json');
export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), mix = (a, b, t) => a + (b - a) * t, ease = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export { noise };
const { xs, ys } = land, X0 = xs[0], Y0 = ys[0], D = xs[1] - xs[0], NX = xs.length, NY = ys.length;
let H = land.h, wild = null; // wild: the ridge before anyone cut it, our guess: the same ground with its steps smoothed away
const smooth = (h, r) => { const line = (L, n) => { const out = []; let s = 0; const at = i => L[clamp(i, 0, n - 1)]; for (let i = -r; i <= r; i++) s += at(i); for (let i = 0; i < n; i++) { out.push(s / (2 * r + 1)); s += at(i + r + 1) - at(i - r); } return out; }; const A = h.map(q => line(q, NX)); const B = xs.map((_, i) => line(A.map(q => q[i]), NY)); return ys.map((_, j) => xs.map((_, i) => B[i][j])); };
export const natural = on => { H = on ? wild ||= smooth(smooth(land.h, 7), 6).map((q, j) => q.map((z, i) => { const e = ease(0, 12, Math.min(i, j, NX - 1 - i, NY - 1 - j)); return Math.round(mix(land.h[j][i], z, e) * 100) / 100; })) : land.h; };
export const inCore = (x, y, m = 0) => x > X0 + m && x < xs[NX - 1] - m && y > Y0 + m && y < ys[NY - 1] - m;
export const ground = (x, y) => { const u = clamp((x - X0) / D, 0, NX - 1.001), v = clamp((y - Y0) / D, 0, NY - 1.001), i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j; return mix(mix(H[j][i], H[j][i + 1], a), mix(H[j + 1][i], H[j + 1][i + 1], a), b); };
// The land round the box, in rings that grow coarser outwards (relief.py).
const rings = read('./relief.json').rings.map(q => { const n = Math.round(2 * q.r / q.step), at = (i, j) => q.h[j * (n + 1) + i]; return { ...q, n, at, f: (x, y) => { const u = clamp((x + q.r) / q.step, 0, n - .001), v = clamp((y + q.r) / q.step, 0, n - .001), i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j; return mix(mix(at(i, j), at(i + 1, j), a), mix(at(i, j + 1), at(i + 1, j + 1), a), b); } }; });
export const country = (x, y) => { if (inCore(x, y)) return ground(x, y); const m = Math.max(Math.abs(x), Math.abs(y)); return (rings.find(q => m <= q.r) || rings.at(-1)).f(x, y); };

// ---------- the lines along which the ground may jump ----------
const CELL = 2.5, cells = new Map(), key = (i, j) => (i + 500) * 4096 + j + 500;
export const cuts = []; // { a, b, kind, line }
// The row of the sixteen fountains. It is mapped as one line with the stair beside it; the row lies on its upper side against the terrace wall. The land
// along it is graded here to one even fall, walls and kerbs stop short of it, and each fountain gets a sunk place of its own.
export const row = (() => {
  const P = plan.fountains, d = [0]; for (let i = 1; i < P.length; i++) d.push(d[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
  const dir = P.slice(1).map((b, i) => { const l = Math.hypot(b[0] - P[i][0], b[1] - P[i][1]); return [(b[0] - P[i][0]) / l, (b[1] - P[i][1]) / l]; }), len = d.at(-1);
  const at = s => { let i = 1; while (i < d.length - 1 && d[i] < s) i++; const t = (s - d[i - 1]) / (d[i] - d[i - 1]), w = clamp((s - d[i]) / 2.4 + .5, 0, 1) * (i < d.length - 1 ? .5 : 0), a = dir[i - 1], b = dir[Math.min(dir.length - 1, i)], q = [mix(a[0], b[0], w), mix(a[1], b[1], w)], l = Math.hypot(...q), u = [q[0] / l, q[1] / l], k = mix(1.25, -.37, ease(d[1] - .7, d[1] + 1.6, s)); return [mix(P[i - 1][0], P[i][0], t) - u[1] * k, mix(P[i - 1][1], P[i][1], t) + u[0] * k, u[0], u[1]]; };
  const N = Math.round(len / .2), Q = Array.from({ length: N + 1 }, (_, k) => [...at(len * k / N), len * k / N]), near = (x, y) => { let b = null; for (const q of Q) { const r = Math.hypot(x - q[0], y - q[1]); if (!b || r < b.r) b = { r, s: q[4], v: (y - q[1]) * q[2] - (x - q[0]) * q[3], u: (x - q[0]) * q[2] + (y - q[1]) * q[3], q }; } return b; };
  let low = 1e9; const fall = Q.map(q => low = Math.min(low, ground(q[0] + q[3] * .5, q[1] - q[2] * .5))), z = s => { let S = 0, W = 0; for (let k = -24; k <= 24; k++) { const w = 25 - Math.abs(k); S += w * fall[clamp(Math.round(s / len * N) + k, 0, N)]; W += w; } return S / W; };
  const spots = Array.from({ length: 16 }, (_, i) => { const s = 3.4 + (len - 4.4) * i / 15, [x, y, ux, uy] = at(s); return { s, x, y, ux, uy, z: z(s + .8) + .03 }; });
  return { len, at, near, z, spots, turn: d[1], right: s => s > d[1] ? 4.2 : mix(.6, 3.3, ease(3.6, 6.5, s)), clear: (x, y, kind) => { const q = near(x, y); return Math.hypot(x - 104.86, y + 25.42) < 1.1 || q.r < Math.abs(q.v) + .15 && (kind === 'lanes' ? q.v > (q.s > d[1] ? -4.4 : -3.4) && q.v < 1.3 : q.v < .8 && q.v > (q.s > d[1] ? -3.6 : -.8)); } };
})();
export const pad = (x, y) => { for (const f of row.spots) { const dx = x - f.x, dy = y - f.y, u = dx * f.ux + dy * f.uy, v = dy * f.ux - dx * f.uy; if (u > -.34 && u < .93 && Math.abs(v) < 1) return f.z - .4; } return null; };
{ const move = [[[90.95, -31.25], [-.4, 1.76]], [[99.14, -29.56], [-.42, 1.76]], [[105.61, -26.74], [-.75, 1.32]]]; for (const l of land.cuts.walls) { const at = l.findIndex(p => Math.hypot(p[0] - 99.14, p[1] + 29.56) < .06), to = l.findIndex(p => Math.hypot(p[0] - 105.61, p[1] + 26.74) < .06); if (at >= 0 && to > at) l.splice(at + 1, to - at - 1); }
  for (const l of land.cuts.walls) for (const p of l) for (const [a, m] of move) if (Math.hypot(p[0] - a[0], p[1] - a[1]) < .06) { p[0] += m[0]; p[1] += m[1]; break; } } // the wall above the first four fountains stands back to make room
{ const trim = (l, kind) => { const out = []; let run = []; for (let i = 1; i < l.length; i++) { const a = l[i - 1], b = l[i], m = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / .3)), p = k => [mix(a[0], b[0], k / m), mix(a[1], b[1], k / m)], bad = Array.from({ length: m }, (_, k) => row.clear(...p(k + .5), kind)); for (let k = 0; k < m; k++) { if (bad[k]) { if (run.length > 1) out.push(run); run = []; continue; } if (!run.length) run.push(p(k)); if (k === m - 1 || bad[k + 1]) run.push(p(k + 1)); } } if (run.length > 1) out.push(run); return out; };
  for (const kind of ['walls', 'floors', 'lanes']) { const far = l => Math.min(...l.map(p => p[0])) > 135 || Math.max(...l.map(p => p[0])) < 85 || Math.min(...l.map(p => p[1])) > 16 || Math.max(...l.map(p => p[1])) < -42, more = []; land.cuts[kind] = land.cuts[kind].map(l => { if (far(l)) return l; const [a, ...b] = trim(l, kind); more.push(...b); return a || []; }); land.cuts[kind].push(...more); } }
for (const kind of ['walls', 'floors', 'lanes']) land.cuts[kind].forEach((l, n) => { for (let i = 1; i < l.length; i++) { const s = { a: l[i - 1], b: l[i], kind, line: kind + n }; if (Math.hypot(s.a[0] - s.b[0], s.a[1] - s.b[1]) < .01) continue; cuts.push(s); for (let p = Math.floor((Math.min(s.a[0], s.b[0]) - .01) / CELL); p <= Math.floor((Math.max(s.a[0], s.b[0]) + .01) / CELL); p++) for (let q = Math.floor((Math.min(s.a[1], s.b[1]) - .01) / CELL); q <= Math.floor((Math.max(s.a[1], s.b[1]) + .01) / CELL); q++) { const k = key(p, q); if (!cells.has(k)) cells.set(k, []); cells.get(k).push(s); } } });
const around = (x0, x1, y0, y1) => { const out = new Set(); for (let p = Math.floor(x0 / CELL); p <= Math.floor(x1 / CELL); p++) for (let q = Math.floor(y0 / CELL); q <= Math.floor(y1 / CELL); q++) for (const s of cells.get(key(p, q)) || []) out.add(s); return out; };
const cross = (a, b, c, d) => { const o = (p, q, r) => (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]); return o(a, b, c) * o(a, b, d) < 0 && o(c, d, a) * o(c, d, b) < 0; };
export const toCut = (x, y, r = 4) => { let d = r; for (const s of around(x - r, x + r, y - r, y + r)) { const ux = s.b[0] - s.a[0], uy = s.b[1] - s.a[1], t = clamp(((x - s.a[0]) * ux + (y - s.a[1]) * uy) / (ux * ux + uy * uy)); d = Math.min(d, Math.hypot(x - s.a[0] - ux * t, y - s.a[1] - uy * t)); } return d; };
{ const walls = cuts.filter(s => s.kind !== 'lanes'), raw = land.h.map(r => r.slice()); for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) { const x = xs[i], y = ys[j]; if (x < 85 || x > 135 || y < -42 || y > 16) continue; const q = row.near(x, y), R = row.right(q.s); if (q.r > Math.abs(q.v) + 1.5 || q.v < -R - 2 || q.v > 4.6) continue; if (walls.some(s => cross([q.q[0], q.q[1]], [x, y], s.a, s.b))) continue; const w = ease(.4, 3.4, q.s) * ease(-R - Math.min(2, R), -R, q.v) * (1 - (q.s < row.turn + 4 ? ease(3.4, 4.6, q.v) : ease(1.4, 3.2, q.v))); land.h[j][i] = mix(raw[j][i], row.z(q.s + (Math.abs(q.s - row.turn) < 3.5 ? .9 * Math.max(0, q.v) : 0)), w); } } // one even fall along the fountains and the stair
{ const O = [[-.34, -1], [.93, -1], [.93, 1], [-.34, 1]]; row.spots.forEach((f, n) => { const c = O.map(([u, v]) => [f.x + f.ux * u - f.uy * v, f.y + f.uy * u + f.ux * v]); c.forEach((a, k) => { const b = c[(k + 1) % 4], s = { a, b, kind: 'pad', line: 'pad' + n }; for (let p = Math.floor((Math.min(a[0], b[0]) - .01) / CELL); p <= Math.floor((Math.max(a[0], b[0]) + .01) / CELL); p++) for (let q = Math.floor((Math.min(a[1], b[1]) - .01) / CELL); q <= Math.floor((Math.max(a[1], b[1]) + .01) / CELL); q++) { const k = key(p, q); if (!cells.has(k)) cells.set(k, []); cells.get(k).push(s); } }); }); } // the edges of the sunk places

// The height of the ground at a point, seen from the side towards (dx, dy) of any wall there: a plane through the grid points that one can see.
export function side(x, y, dx, dy) {
  const p = [x + dx * .03, y + dy * .03], near = [...around(x - 3.4, x + 3.4, y - 3.4, y + 3.4)].filter(s => s.kind !== 'pad'), i0 = Math.floor((x - X0) / D), j0 = Math.floor((y - Y0) / D), pts = [];
  for (let r = 1; r <= 2 && pts.length < 3; r++) { pts.length = 0; for (let j = j0 - r; j <= j0 + 1 + r; j++) for (let i = i0 - r; i <= i0 + 1 + r; i++) { if (i < 0 || j < 0 || i >= NX || j >= NY) continue; const q = [X0 + i * D, Y0 + j * D]; if (near.some(s => cross(p, q, s.a, s.b))) continue; pts.push([q[0] - x, q[1] - y, H[j][i], 1 / (.15 + (q[0] - x) ** 2 + (q[1] - y) ** 2) ** 1.5]); } }
  if (!pts.length) return ground(x + dx * .6, y + dy * .6);
  let W = 0, mx = 0, my = 0, mz = 0; for (const [a, b, z, w] of pts) { W += w; mx += a * w; my += b * w; mz += z * w; } mx /= W; my /= W; mz /= W; let xx = .4 * W, xy = 0, yy = .4 * W, xz = 0, yz = 0; for (const [a, b, z, w] of pts) { xx += w * (a - mx) ** 2; yy += w * (b - my) ** 2; xy += w * (a - mx) * (b - my); xz += w * (a - mx) * (z - mz); yz += w * (b - my) * (z - mz); }
  const det = xx * yy - xy * xy, ga = (xz * yy - yz * xy) / det, gb = (yz * xx - xz * xy) / det, lo = Math.min(...pts.map(q => q[2])), hi = Math.max(...pts.map(q => q[2])); return clamp(mz - ga * mx - gb * my, lo - .1, hi + .1);
}

const graded = (x, y) => { if (x < 85 || x > 135 || y < -42 || y > 16) return false; const q = row.near(x, y); return q.r < Math.abs(q.v) + 1.5 && q.v > -row.right(q.s) - 1.2 && q.v < 3; };
// ---------- the ground ----------
export function draw(S) {
  const g = new Geo(), V = new Map(), v = (i, j) => { const k = j * NX + i; if (!V.has(k)) { const near = around(xs[i] - D, xs[i] + D, ys[j] - D, ys[j] + D), z = H[j][i], see = (a, b) => { const p = H[j + b]?.[i + a]; if (p === undefined) return null; for (const s of near) if (cross([xs[i], ys[j]], [xs[i + a], ys[j + b]], s.a, s.b)) return null; return p; }, l = see(-1, 0), r = see(1, 0), d = see(0, -1), u = see(0, 1), gx = l !== null && r !== null ? (r - l) / (2 * D) : r !== null ? (r - z) / D : l !== null ? (z - l) / D : 0, gy = d !== null && u !== null ? (u - d) / (2 * D) : u !== null ? (u - z) / D : d !== null ? (z - d) / D : 0, n = Math.hypot(gx, gy, 1); V.set(k, g.vert(xs[i], ys[j], z, -gx / n, -gy / n, 1 / n)); } return V.get(k); };
  for (let j = 0; j + 1 < NY; j++) for (let i = 0; i + 1 < NX; i++) {
    const x = xs[i], y = ys[j], Z = [H[j][i], H[j][i + 1], H[j + 1][i + 1], H[j + 1][i]], jump = Math.max(...Z) - Math.min(...Z), all = [...around(x, x + D, y, y + D)].filter(s => s.kind !== 'lanes' || !graded(x + D / 2, y + D / 2)), segs = jump > .22 || all.some(s => s.kind === 'pad') ? all : [];
    let parts = [[[x, y, i, j], [x + D, y, i + 1, j], [x + D, y + D, i + 1, j + 1], [x, y + D, i, j + 1]]], cut = false;
    for (const s of segs) { // only the stretch of the wall inside this square counts
      let t0 = 0, t1 = 1; const ux = s.b[0] - s.a[0], uy = s.b[1] - s.a[1]; for (const [p, q] of [[-ux, s.a[0] - x], [ux, x + D - s.a[0]], [-uy, s.a[1] - y], [uy, y + D - s.a[1]]]) { if (Math.abs(p) < 1e-9) { if (q < 0) t1 = -1; } else if (p < 0) t0 = Math.max(t0, q / p); else t1 = Math.min(t1, q / p); } if ((t1 - t0) * Math.hypot(ux, uy) < .002) continue;
      const f = c => (c[0] - s.a[0]) * uy - (c[1] - s.a[1]) * ux; parts = parts.flatMap(P => { const F = P.map(f); if (F.every(q => q > -1e-3) || F.every(q => q < 1e-3)) return [P]; cut = true; const A = [], B = []; P.forEach((c, k) => { const e = P[(k + 1) % P.length], a = F[k], b = F[(k + 1) % P.length]; if (Math.abs(a) < 1e-6) { A.push(c); B.push(c); return; } (a > 0 ? A : B).push(c); if (a * b < 0 && Math.abs(b) >= 1e-6) { const t = a / (a - b), m = [mix(c[0], e[0], t), mix(c[1], e[1], t)]; A.push(m); B.push(m); } }); return [A, B].filter(q => q.length > 2); });
    }
    if (!cut) { const a = v(i, j), b = v(i + 1, j), c = v(i + 1, j + 1), d = v(i, j + 1); (i + j) % 2 ? g.i.push(a, b, c, a, c, d) : g.i.push(a, b, d, b, c, d); continue; }
    const low = Math.min(...Z) - .05; g.i.push(...(k => [k[0], k[1], k[2], k[0], k[2], k[3]])([[0, 0], [D, 0], [D, D], [0, D]].map(([a, b]) => g.vert(x + a, y + b, low, 0, 0, 1)))); // earth below, where the edges of two walls leave a gap
    for (const P of parts) { const cx = P.reduce((s, q) => s + q[0], 0) / P.length, cy = P.reduce((s, q) => s + q[1], 0) / P.length, sunk = pad(cx, cy), whole = segs.every(s => s.kind === 'pad' || jump <= .22), K = P.map(q => { if (sunk !== null) return g.vert(q[0], q[1], sunk, 0, 0, 1); if (q.length > 2) return v(q[2], q[3]); if (whole) { const gx = (ground(q[0] + .6, q[1]) - ground(q[0] - .6, q[1])) / 1.2, gy = (ground(q[0], q[1] + .6) - ground(q[0], q[1] - .6)) / 1.2, n = Math.hypot(gx, gy, 1); return g.vert(q[0], q[1], ground(q[0], q[1]), -gx / n, -gy / n, 1 / n); } const l = Math.hypot(cx - q[0], cy - q[1]) || 1; return g.vert(q[0], q[1], side(q[0], q[1], (cx - q[0]) / l, (cy - q[1]) / l), 0, 0, 1); }); for (let k = 1; k + 1 < K.length; k++) g.i.push(K[0], K[k], K[k + 1]); }
  }
  S.mesh('terraces', 'ground').add(g);
  S.nav.terrain = { xs, ys, h: H };
}

// The bare ridge, before the city.
export function ridge(S) {
  const n = NX - 1, m = NY - 1; S.mesh('mountains', 'ground').add(new Geo().sheet(n, m, (u, v) => { const i = Math.round(u * n), j = Math.round(v * m); return [xs[i], ys[j], H[j][i]]; })); S.nav.terrain = { xs, ys, h: H };
}

// ---------- the stone faces ----------
export function faces(S, ruin) {
  const lines = new Map(), cliff = s => { const d = p => Math.abs((p[0] - 90.6) * 9.3 + (p[1] + 33.3) * 3.4) / 9.9; return d(s.a) < .5 && d(s.b) < .5 && s.a[1] < -32.5 && s.b[1] < -32.5 && s.a[1] > -43.2 && s.b[1] > -43.2; }; for (const s of cuts) { if (cliff(s)) continue; // the split boulder below the tower stands there instead
    if (!lines.has(s.line)) lines.set(s.line, []); lines.get(s.line).push(s); }
  for (const [name, L] of lines) {
    const kind = L[0].kind, len = L.reduce((s, q) => s + Math.hypot(q.b[0] - q.a[0], q.b[1] - q.a[1]), 0), P = [L[0].a, ...L.map(s => s.b)], d = [0]; for (let i = 1; i < P.length; i++) d.push(d[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
    const stops = [0]; for (let i = 1; i < d.length; i++) { const n = Math.max(1, Math.round((d[i] - d[i - 1]) / .8)); for (let k = 1; k <= n; k++) stops.push(mix(d[i - 1], d[i], k / n)); }
    const at = s => { let i = 1; while (i < d.length - 1 && d[i] < s - 1e-6) i++; const t = clamp((s - d[i - 1]) / (d[i] - d[i - 1])), l = d[i] - d[i - 1]; return [mix(P[i - 1][0], P[i][0], t), mix(P[i - 1][1], P[i][1], t), -(P[i][1] - P[i - 1][1]) / l, (P[i][0] - P[i - 1][0]) / l]; };
    const shut = Math.hypot(P[0][0] - P.at(-1)[0], P[0][1] - P.at(-1)[1]) < .02, E = stops.map((s, k) => { const eps = .02, A = at(Math.max(0, s - eps)), B = at(Math.min(len, s + eps)), a = k === 0 && shut ? at(len) : A, b = k === stops.length - 1 && shut ? at(0) : B; let nx = a[2] + b[2], ny = a[3] + b[3]; const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l; const [x, y] = at(s), m = Math.min(1.6, 1 / Math.max(.4, Math.abs(nx * a[2] + ny * a[3]))); return { x, y, nx, ny, m, zl: side(x, y, nx, ny), zr: side(x, y, -nx, -ny) }; });
    for (let i = 0; i < E.length;) { // runs in which the same side is the higher one
      const up = E[i].zl >= E[i].zr ? 1 : -1; let j = i; while (j + 1 < E.length && (E[j + 1].zl - E[j + 1].zr) * up > -.05) j++; const run = E.slice(i, j + 1); i = j === i ? i + 1 : j; if (i === E.length - 1 && j === E.length - 1) i++;
      const drop = run.map(e => Math.abs(e.zl - e.zr)); if (run.length < 2 || Math.max(...drop) < .22) continue;
      const el = 'terraces', top = (e, k) => (up > 0 ? e.zl : e.zr) + (kind === 'lanes' ? .01 : .04) + .05 * noise(e.x / .9, e.y / .9, 3) - (ruin ? .12 * Math.max(0, noise(e.x / 2.2, e.y / 2.2, 9)) : 0), foot = e => (up > 0 ? e.zr : e.zl) - .35, rows = Math.max(1, Math.min(5, Math.round(Math.max(...drop) / .9))), W = .34;
      // out: the lower side. The face leans back into the slope as it rises.
      const pt = (e, z, q) => { const hgt = top(e) - z, o = .05 * hgt + q + .035 * noise(e.x / 1.1, e.y / 1.1, z / .8) + .02 * noise(e.x / .45, e.y / .45, z / .4); return [e.x - e.nx * up * o * e.m, e.y - e.ny * up * o * e.m, z]; };
      const g = new Geo(), N = run.length - 1, col = run.map(e => { const t = top(e), f = Math.min(foot(e), t - .05), c = []; for (let r = 0; r <= rows; r++) c.push(pt(e, mix(f, t, r / rows), 0)); c.push([e.x + e.nx * up * W, e.y + e.ny * up * W, t + .02 * noise(e.x, e.y, 5)]); c.push([e.x + e.nx * up * (W + .05), e.y + e.ny * up * (W + .05), t - .4]); return c; });
      const split = (a, b) => { const u = Math.max(1, b - a), S_ = new Geo().sheet(N, u, (s, t) => col[Math.round(s * N)][a + Math.round(t * u)]); return S_; }; for (const G of [split(0, rows), split(rows, rows + 1), split(rows + 1, rows + 2)]) { if (up < 0) { for (let q = 0; q < G.n.length; q++) G.n[q] *= -1; for (let q = 0; q < G.i.length; q += 3) [G.i[q + 1], G.i[q + 2]] = [G.i[q + 2], G.i[q + 1]]; } g.add(G); }
      S.mesh(el, 'terracewall').add(g);
      for (let k = 0; k < N; k++) { const a = run[k], b = run[k + 1], hi = Math.max(up > 0 ? a.zl : a.zr, up > 0 ? b.zl : b.zr), lo = Math.min(up > 0 ? a.zr : a.zl, up > 0 ? b.zr : b.zl); if (hi - lo < .55) continue; (S.nav.bars ||= []).push({ l: [a.x, a.y, b.x, b.y, .22], z: lo - .5, h: hi + .75 }); }
    }
  }
  joinBars(S);
}
// Neighbouring pieces in one line become one, which keeps the walking map small.
function joinBars(S) { const out = []; for (const b of S.nav.bars) { const a = out.at(-1); if (a && Math.hypot(a.l[2] - b.l[0], a.l[3] - b.l[1]) < .01 && Math.hypot(b.l[2] - a.l[0], b.l[3] - a.l[1]) < 5 && Math.abs(a.h - b.h) < .3 && Math.abs(a.z - b.z) < .6) { const ux = a.l[2] - a.l[0], uy = a.l[3] - a.l[1], vx = b.l[2] - b.l[0], vy = b.l[3] - b.l[1]; if (Math.abs(ux * vy - uy * vx) < .03 * Math.hypot(ux, uy) * Math.hypot(vx, vy)) { a.l[2] = b.l[2]; a.l[3] = b.l[3]; a.h = Math.max(a.h, b.h); a.z = Math.min(a.z, b.z); continue; } } out.push({ ...b, l: [...b.l] }); } S.nav.bars = out; }

// ---------- ways and stairs ----------
const blockOf = seed => () => { const g = new Geo(), q = random(seed), a = q() * 9; g.sheet(12, 6, (u, v) => { const b = -u * Math.PI * 2, c = (v - .5) * Math.PI, f = (t, p) => Math.sign(t) * Math.abs(t) ** p, x = f(Math.cos(b), .35) * f(Math.cos(c), .3), y = f(Math.sin(b), .35) * f(Math.cos(c), .3), z = f(Math.sin(c), .3), r = 1 + .07 * noise(x * 1.7 + a, y * 1.7, z * 2); return [x * r * .5, y * r * .5, z * .5]; }, true); for (let k = 0; k < g.n.length; k++) g.n[k] *= -1; for (let k = 0; k < g.i.length; k += 3) [g.i[k + 1], g.i[k + 2]] = [g.i[k + 2], g.i[k + 1]]; return g; };
export const ways = land.ways;
// The stair beside the fountains is mapped on the same line as the fountains themselves. It moves down the slope, by a metre or so, until both have room.
for (const w of ways) for (const p of w.p) { if (p[0] < 85 || p[0] > 135 || p[1] < -42 || p[1] > 16) continue; const q = row.near(p[0], p[1]), k = q.r < 3 && q.s > row.turn && q.v < .8 ? Math.min(0, -2.09 - q.v) * ease(14.2, 16.8, q.s) * (1 - ease(50, 52, q.s)) : 0; p[0] -= q.q[3] * k; p[1] += q.q[2] * k; if (p.length > 2 && q.r < 7) p[2] = ground(p[0], p[1]); }
export function toWay(x, y, r = 6) { let d = r; for (const w of ways) for (let i = 1; i < w.p.length; i++) { const a = w.p[i - 1], b = w.p[i]; if (Math.abs(a[0] - x) > r + 2 || Math.abs(a[1] - y) > r + 2) continue; const ux = b[0] - a[0], uy = b[1] - a[1], t = clamp(((x - a[0]) * ux + (y - a[1]) * uy) / (ux * ux + uy * uy)); d = Math.min(d, Math.hypot(x - a[0] - ux * t, y - a[1] - uy * t)); } return d; }
export function paving(S) {
  const rnd = random(77); ways.forEach((w, n) => {
    const P = w.p, d = [0]; for (let i = 1; i < P.length; i++) d.push(d[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); const len = d.at(-1), at = s => { let i = 1; while (i < d.length - 1 && d[i] < s) i++; const t = clamp((s - d[i - 1]) / (d[i] - d[i - 1])), k = [0, 1, 2].map(q => mix(P[i - 1][q], P[i][q], t)); return k; }, dir = s => { const a = at(Math.max(0, s - .6)), b = at(Math.min(len, s + .6)), l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[0] - a[0]) / l, (b[1] - a[1]) / l, (b[2] - a[2]) / l]; };
    // trodden earth and stone under everything
    const m = Math.max(2, Math.round(len / .9)), g = new Geo().sheet(m, 4, (u, v) => { const s = u * len, [x, y] = at(s), [ux, uy] = dir(s), o = (v * 2 - 1) * (.92 + .1 * noise(s * .7, v * 5, n)), X = x - uy * -o * -1, Y = y + ux * -o * -1, e = Math.abs(v * 2 - 1); return [X, Y, ground(X, Y) + (e > .9 ? -.12 : .035)]; }); { const N = g.n; if (N[1] < 0) { for (let q = 0; q < N.length; q++) N[q] *= -1; for (let q = 0; q < g.i.length; q += 3) [g.i[q + 1], g.i[q + 2]] = [g.i[q + 2], g.i[q + 1]]; } } S.mesh('ways', 'paving').add(g);
    let s = .15; while (s < len) { const [x, y] = at(s), [ux, uy, up] = dir(s), rot = Math.atan2(uy, ux), z = ground(x, y); if (Math.abs(up) > .16) { const tread = clamp(.2 / Math.abs(up), .27, 1.1), wide = 1.72, f = .42 + .16 * rnd(); let o = -wide / 2; for (const part of rnd() < .55 ? [1] : [f, 1 - f]) { const c = o + part * wide / 2; o += part * wide; S.put('ways', 'granite', 'step' + Math.floor(rnd() * 4), blockOf(30 + Math.floor(rnd() * 4)), { x: x - uy * c, y: y + ux * c, z: z - .13 + .02 * rnd(), rot: rot + (rnd() - .5) * .05, s: [tread * 1.22, part * wide * .985, .42] }, () => new Geo().box(-.5, .5, -.5, .5, -.5, .5), 34); } s += tread; } else { if (rnd() < .55) { const c = (rnd() - .5) * 1.1, k = .34 + .4 * rnd(); S.put('ways', 'granite', 'slab' + Math.floor(rnd() * 3), blockOf(60 + Math.floor(rnd() * 3)), { x: x - uy * c, y: y + ux * c, z: ground(x - uy * c, y + ux * c) - .015, rot: rnd() * 6.3, s: [k, k * (.7 + .5 * rnd()), .14] }, () => new Geo().box(-.5, .5, -.5, .5, -.5, .5), 26); } s += .42; } }
  });
}

// ---------- the mountains ----------
export function mountains(S) {
  const [x1, y1] = [xs[NX - 1], ys[NY - 1]], inside = (x, y, st) => x > X0 + 4 && x + st < x1 - 4 && y > Y0 + 4 && y + st < y1 - 4;
  rings.forEach((q, k) => {
    const { r, step: st, n, at, f } = q, inner = k ? rings[k - 1].r : 0, m = k < rings.length - 1 ? rings[k + 1].step / st : 1, g = new Geo(), V = new Map();
    const z = (i, j) => { const along = i === 0 || i === n ? j : j === 0 || j === n ? i : 0, e = along % m; if (!e) return at(i, j); const t = e / m, side = i === 0 || i === n; return side ? mix(at(i, j - e), at(i, j - e + m), t) : mix(at(i - e, j), at(i - e + m, j), t); }; // the rim runs along the straight edges of the next ring, so no gap opens
    const v = (i, j) => { const key = j * (n + 1) + i; if (!V.has(key)) { const x = -r + i * st, y = -r + j * st, e = st * .7, a = (f(x + e, y) - f(x - e, y)) / (2 * e), b = (f(x, y + e) - f(x, y - e)) / (2 * e), l = Math.hypot(a, b, 1); V.set(key, g.vert(x, y, z(i, j) - (!k && inCore(x, y, -1) ? 1.2 : 0), -a / l, -b / l, 1 / l)); } return V.get(key); };
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const x = -r + i * st, y = -r + j * st; if (k ? Math.abs(x + st / 2) < inner && Math.abs(y + st / 2) < inner : inside(x, y, st)) continue; const a = v(i, j), b = v(i + 1, j), c = v(i + 1, j + 1), d = v(i, j + 1); Math.abs(at(i, j) - at(i + 1, j + 1)) < Math.abs(at(i + 1, j) - at(i, j + 1)) ? g.i.push(a, b, c, a, c, d) : g.i.push(a, b, d, b, c, d); }
    S.mesh('mountains', 'ground').add(g);
  });
}
