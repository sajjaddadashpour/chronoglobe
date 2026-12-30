// The land round Shushtar: the plain and its low hills, the river Karun, the canal called Gargar, the Dariun canal, and the gorge below the
// dam where the mills stand. Heights: terrain.py. Courses of rivers and canals: OpenStreetMap. Plan: metres, zero over the gorge, z = 0 its water.
import { readFileSync } from 'node:fs';
import { Geo } from '../lib.mjs';
import { noise } from '../teotihuacan/hand.mjs';

export { noise };
const { rings } = JSON.parse(readFileSync(new URL('./land.json', import.meta.url)));
export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), mix = (a, b, t) => a + (b - a) * t, ease = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const ring = ({ r, step, h }, x, y) => { const n = h.length, u = clamp((x + r) / step, 0, n - 1.001), v = clamp((y + r) / step, 0, n - 1.001), i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j; return mix(mix(h[j][i], h[j][i + 1], a), mix(h[j + 1][i], h[j + 1][i + 1], a), b); };
// The land as it lies without any river: natural height, blended from ring to ring.
export function natural(x, y) { const m = Math.max(Math.abs(x), Math.abs(y)); let z = ring(rings[2], x, y); if (m < 12000) z = mix(ring(rings[1], x, y), z, ease(9500, 12000, m)); if (m < 2400) z = mix(ring(rings[0], x, y), z, ease(1900, 2400, m)); return z + .5 * noise(x / 19, y / 19, 2) + .16 * noise(x / 5, y / 5, 8); }

// ---------- lines and areas ----------
export const inside = (p, x, y) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > y) !== (p[j][1] > y) && x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; };
// Nearest point of a line: distance, how far along it is (metres), and whatever numbers its points carry after x and y.
export function toLine(P, x, y) {
  let best = { d: 1e9 }, run = 0; for (let i = 1; i < P.length; i++) { const a = P[i - 1], b = P[i], ux = b[0] - a[0], uy = b[1] - a[1], l = Math.hypot(ux, uy), t = clamp(((x - a[0]) * ux + (y - a[1]) * uy) / (l * l || 1)), d = Math.hypot(x - a[0] - ux * t, y - a[1] - uy * t); if (d < best.d) best = { d, s: run + l * t, side: Math.sign(ux * (y - a[1]) - uy * (x - a[0])), v: a.slice(2).map((q, k) => mix(q, b[k + 2], t)) }; run += l; } return best;
}
export const toEdge = (P, x, y) => { const d = toLine([...P, P[0]], x, y).d; return inside(P, x, y) ? d : -d; }; // above nought inside
export function curve(P, step = 1) { // through the points, rounded
  const out = []; for (let i = 0; i + 1 < P.length; i++) { const a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(P.length - 1, i + 2)], n = Math.max(1, Math.round(Math.hypot(c[0] - b[0], c[1] - b[1]) / step)); for (let k = 0; k < n; k++) { const t = k / n; out.push(b.map((_, q) => q > 1 ? mix(b[q], c[q], t) : .5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3))); } } out.push(P.at(-1)); return out;
}

// ---------- the river and the canals: [x, y, half width] ----------
export const KARUN = curve([[1290, 3700, 60], [1080, 3205, 60], [450, 2930, 60], [-215, 2570, 58], [-330, 2300, 58], [-160, 2060, 58], [103, 1800, 55], [309, 1604, 45], [392, 1307, 36], [401, 1136, 58], [370, 960, 62], [285, 815, 72], [100, 725, 68], [-21, 690, 75], [-204, 635, 82], [-330, 623, 86], [-433, 672, 54], [-545, 722, 48], [-640, 790, 52], [-750, 860, 58], [-875, 935, 72], [-1000, 990, 62], [-1080, 980, 90], [-1180, 950, 82], [-1335, 912, 80], [-1530, 850, 140], [-1700, 760, 180], [-1950, 560, 190], [-2200, 350, 190], [-2520, 100, 170], [-2900, -20, 150], [-3400, -30, 140], [-3520, -400, 130], [-3300, -1500, 130], [-3500, -4000, 130], [-3000, -9000, 130], [-3600, -20000, 130]], 60);
export const GARGAR = curve([[215, 662, 34], [148, 570, 28], [100, 489, 21], [80, 409, 17], [80, 276, 15], [60, 130, 14], [53, 48, 13], [33, 4, 13], [24, -35, 12], [20, -60, 11]], 14);
export const TAIL = curve([[4, -160, 14], [2, -205, 11], [12, -232, 11], [33, -264, 11], [54, -296, 12], [51, -362, 14], [40, -425, 15], [30, -495, 15], [7, -546, 15], [-69, -659, 16], [-152, -734, 16], [-302, -827, 17], [-396, -973, 18], [-455, -1064, 18], [-645, -1267, 20], [-650, -1467, 20], [-604, -1596, 20], [-620, -1798, 22], [-671, -2036, 24], [-703, -2416, 26], [-900, -4200, 30], [-1500, -9000, 30], [-2400, -20000, 30]], 16);
export const DARIUN = curve([[-744, 607, 5], [-796, 586, 7], [-863, 549, 8], [-940, 538, 8], [-1006, 523, 8], [-1100, 477, 8], [-1159, 453, 8], [-1316, 359, 8], [-1585, -109, 8], [-1713, -269, 8], [-1812, -594, 8], [-1737, -876, 8], [-1844, -1172, 8], [-2168, -1285, 8], [-2258, -1788, 8], [-2473, -2038, 8], [-2371, -2488, 8]], 24);
export const UP = 8.2, DOWN = 5.6, HEAD = 8, DAR = 7; // water of the Karun above the splitting dam and below the dam-bridge, of the Gargar above its dam, of the Dariun
// Water of the Karun at a point of its course: it drops at the dam-bridge (x about -1085).
export const karunLevel = x => mix(UP - .5, DOWN, ease(-1078, -1094, x));

// A bed cut into land: level bottom, then a bank that is steep in rock and gentle in silt.
const cut = (h, d, w, bed, water, run) => { if (d > w + run) return h; if (d < w) return Math.min(h, mix(bed, water + .15, ease(w * .55, w, d))); return Math.min(h, mix(water + .15, h, ease(0, 1, (d - w) / run) ** .8)); };
export function rivers(h, x, y, phase) {
  const k = toLine(KARUN, x, y); { const w = k.v[0], L = phase === 'city' ? 8.9 : karunLevel(x), high = Math.max(h, L + .6); if (k.d < w + 160) h = cut(high, k.d, w, L - 2.6, L, x < -560 && x > -760 && y < 760 ? 16 : 46 + 34 * noise(x / 90, y / 90, 4)); }
  if (phase === 'before') return h;
  if (y > -60) { const g = toLine(GARGAR, x, y), H = phase === 'city' ? 6.5 : HEAD; if (g.d < 90) h = cut(Math.max(h, H + .5), g.d, g.v[0], H - 2.4, H, 6 + 3 * noise(x / 30, y / 30, 5)); }
  if (y < -190) { const g = toLine(TAIL, x, y); if (g.d < 120) h = cut(Math.max(h, .5), g.d, g.v[0], -1.9, 0, 6 + 14 * ease(-500, -1200, y)); }
  const d = toLine(DARIUN, x, y); if (d.d < 60 && x < -744) h = cut(Math.max(h, DAR + .3), d.d, d.v[0], DAR - 1.6, DAR, 5); return h;
}

// ---------- the drawn ground: a grid, fine where a visitor walks, coarse far away ----------
export const axis = (lo, hi, fine, mid, far, reach = 44000, grow = 1.13) => { const a = []; for (let v = lo; v <= hi + 1e-6; v += fine) a.push(v); for (const s of [1, -1]) { let v = s > 0 ? a.at(-1) : a[0], d = fine; while (Math.abs(v) < reach) { d = Math.min(d * grow, Math.abs(v) < far ? mid : 4000); v += s * d; s > 0 ? a.push(v) : a.unshift(v); } } return a.map(v => Math.round(v * 100) / 100); };
export class Land {
  constructor(xs, ys, f) { Object.assign(this, { xs, ys }); this.h = ys.map(y => xs.map(x => f(x, y))); this.at = this.at.bind(this); }
  cell(a, v) { let lo = 0, hi = a.length - 2; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (a[m] <= v) lo = m; else hi = m - 1; } return [lo, clamp((v - a[lo]) / (a[lo + 1] - a[lo]))]; }
  at(x, y) { const [i, u] = this.cell(this.xs, x), [j, v] = this.cell(this.ys, y), h = this.h; return mix(mix(h[j][i], h[j][i + 1], u), mix(h[j + 1][i], h[j + 1][i + 1], u), v); }
  // walk(x, y, z): the height that carries a visitor, where that is not the drawn ground (terraces, ledges and bridges with shapes of their own)
  draw(S, el, walk = (x, y, z) => z, mat = 'ground') {
    const { xs, ys, h } = this, nx = xs.length, ny = ys.length, g = new Geo(), k = (i, j) => j * nx + i;
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = Math.max(0, i - 1), b = Math.min(nx - 1, i + 1), c = Math.max(0, j - 1), d = Math.min(ny - 1, j + 1), dx = (h[j][b] - h[j][a]) / (xs[b] - xs[a]), dy = (h[d][i] - h[c][i]) / (ys[d] - ys[c]), l = Math.hypot(dx, dy, 1); g.vert(xs[i], ys[j], h[j][i], -dx / l, -dy / l, 1 / l); }
    for (let j = 0; j + 1 < ny; j++) for (let i = 0; i + 1 < nx; i++) { const a = k(i, j), b = a + 1, c = a + nx + 1, d = a + nx; Math.abs(h[j][i] - h[j + 1][i + 1]) < Math.abs(h[j][i + 1] - h[j + 1][i]) ? g.i.push(a, b, c, a, c, d) : g.i.push(a, b, d, b, c, d); }
    S.mesh(el, mat).add(g); S.nav.terrain = { xs, ys, h: h.map((r, j) => r.map((v, i) => Math.round(walk(xs[i], ys[j], v) * 100) / 100)) };
  }
}

// Flowing water along a line [x, y, half width, level]: metres along and -1 to 1 across go with it, so that it runs the right way.
export function stream(S, el, P, { mat = 'water', across = 2, level = null, scale = 1 } = {}) {
  const n = P.length - 1, run = [0]; for (let i = 1; i <= n; i++) run.push(run[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); const g = new Geo(); g.t = [];
  for (let j = 0; j <= across; j++) for (let i = 0; i <= n; i++) g.t.push(run[i] * scale, (j / across * 2 - 1) * Math.max(1, P[i][2] / 1.6)); // a wide river has more ripples across, not wider ones
  g.sheet(n, across, (u, v) => { const i = Math.round(u * n), a = P[Math.max(0, i - 1)], b = P[Math.min(n, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, o = (v * 2 - 1) * P[i][2]; return [P[i][0] - (b[1] - a[1]) / l * o, P[i][1] + (b[0] - a[0]) / l * o, level ?? P[i][3]]; }); S.mesh(el, mat).add(g);
}
