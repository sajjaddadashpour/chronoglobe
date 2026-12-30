// The land round Hwaseong: heights from Copernicus DEM (terrain.py), and what they are too coarse for, shaped here: the bed and banks of the
// stream, the pond Yongyeon, the hill under the pavilion and the streets by the gates. Which of it is measured and which is ours: place.json.
import { readFileSync } from 'node:fs';
import { Geo } from '../lib.mjs';
import { noise } from '../teotihuacan/hand.mjs';
import { chart } from '../nature.mjs';
export { noise };

const all = JSON.parse(readFileSync(new URL('./terrain.json', import.meta.url)));
export const PLAN = JSON.parse(readFileSync(new URL('./plan.json', import.meta.url)));
export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), mix = (a, b, t) => a + (b - a) * t;
export const ease = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const inside = (p, x, y) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > y) !== (p[j][1] > y) && x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; };
// Nearest spot on a line: distance, metres along it, and the side (1: to the right of the way it runs).
export const near = (p, x, y, shut = false) => { let r = { d: 1e9, s: 0, side: 1 }, s = 0; for (let i = 0, n = p.length - (shut ? 0 : 1); i < n; i++) { const a = p[i], b = p[(i + 1) % p.length], ux = b[0] - a[0], uy = b[1] - a[1], l = Math.hypot(ux, uy) || 1e-9, t = clamp(((x - a[0]) * ux + (y - a[1]) * uy) / (l * l)), dx = x - a[0] - ux * t, dy = y - a[1] - uy * t, d = Math.hypot(dx, dy); if (d < r.d) r = { d, s: s + t * l, side: Math.sign(ux * dy - uy * dx) > 0 ? -1 : 1, i, t }; s += l; } return r; };
export const sd = (p, x, y) => near(p, x, y, true).d * (inside(p, x, y) ? -1 : 1);

// ---------- water ----------
export const DECK = 1.0, POND = -1.55, UP = -2.35, DOWN = -3.35; // the bridge, the pond, the stream above and below the water gate
export const GATE = { x0: 3.4, x1: 33.9, y0: -19.6, y1: -10.0 }; // the bridge of the water gate: 95 by 31 feet of the time
export const pond = PLAN.pond[0], isle = [[88.5, 33.0], 4.6]; // the island of today is larger; the record says "a small island"
const S0 = PLAN.stream[0], S1 = PLAN.stream[2];
export const stream = [...S0.slice(0, -4), [22.0, 24], [19.4, 8], [18.6, -4], [18.6, -26], [20, -40], [21.7, -56], ...S1.slice(6)];
export const half = y => y > 60 ? 8 : y > 14 ? mix(12.5, 8, ease(14, 60, y)) : y > -26 ? mix(15.2, 12.5, ease(-2, 14, y)) : mix(15.2, 8.5, ease(-26, -58, y)) || 8.5; // half its width
const halfAt = y => y < -26 ? mix(15.2, 8.5, clamp((-26 - y) / 32)) : half(y);
export const waterAt = y => y > -19.9 ? UP + Math.max(0, y - 40) * .006 : DOWN - Math.max(0, -60 - y) * .004;
const cell = (a, v) => { let lo = 0, hi = a.length - 2; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (a[m] <= v) lo = m; else hi = m - 1; } return [lo, clamp((v - a[lo]) / (a[lo + 1] - a[lo]))]; };
const finer = (a, lo, hi, step) => [...a.filter(v => v < lo), ...Array.from({ length: Math.round((hi - lo) / step) + 1 }, (_, i) => lo + i * step), ...a.filter(v => v > hi)].map(v => Math.round(v * 100) / 100);
export const HILL = { x: 62.5, y: -14.5, z: 6.2 }; // the top of the Dragon Head

export class Land {
  constructor(phase) {
    this.phase = phase; this.at = this.at.bind(this); const raw = { xs: all.xs, ys: all.ys, h: all.h };
    const from = (x, y) => { const [i, u] = cell(raw.xs, x), [j, v] = cell(raw.ys, y), h = raw.h; return mix(mix(h[j][i], h[j][i + 1], u), mix(h[j + 1][i], h[j + 1][i + 1], u), v); };
    this.xs = finer(all.xs, -12, 129, 1.5); this.ys = finer(all.ys, -60, 78, 1.5); this.h = this.ys.map(y => this.xs.map(x => from(x, y)));
    this.edit((x, y, h) => {
      const R = Math.hypot(x, y); if (R > 1100) return h; let z = h; const c = near(stream, x, y);
      if (c.d < 90) z += (1 - ease(20, 90, c.d)) * (y < -30 ? 1.7 : .35); // the radar saw bed and banks as one hollow
      if (y > -4) z = mix(z, Math.min(z, -.95), (1 - ease(26, 60, Math.hypot(x - 45, (y - 12) * .8))) * .85); // the meadow by the pond
      z = mix(z, DECK - .12, (1 - ease(10, 34, Math.hypot(Math.max(0, GATE.x0 - x, x - GATE.x1), y + 26))) * (y < -3 ? 1 : 0)); // the street inside
      { const u = Math.hypot((x - HILL.x) / 1.0, (y - HILL.y) * (y > HILL.y ? 1.45 : .78)), k = 1 - ease(10.5, y > HILL.y ? 17 : 30, u); z = mix(z, HILL.z, k); } // the hill of the pavilion
      { const u = Math.hypot(x - 91, y + 41); z = mix(z, .55, (1 - ease(4, 17, u)) * .92); } // the way to the dark gate
      const p = sd(pond, x, y); if (p < 9) z = p < 0 ? mix(-.95, -2.7, ease(0, -5, p)) : mix(-.95, z, ease(0, 9, p));
      { const r = Math.hypot(x - isle[0][0], y - isle[0][1]); if (r < 11) z = Math.max(z, mix(-.25, -2.7, ease(2.2, 7.4, r))); }
      const w = halfAt(y), q = c.d - w; if (q < 7) { const bed = waterAt(y) - .62 + .22 * noise(x / 3, y / 3, 1), bank = Math.min(z, y > -3 ? -.95 : 1.2), stone = y < 12 && y > -40; z = mix(bed, bank, stone ? ease(-.4, .9, q) : ease(-3.4, 2.6, q)); if (q > 2.6) z = mix(bank, h + (y < -30 ? 1.7 : .35), ease(2.6, 7, q)) * (y < -3 && y > -60 ? 0 : 1) + (y < -3 && y > -60 ? bank : 0); }
      return z + (R < 420 ? .07 * noise(x / 4.3, y / 4.3, 3) * ease(0, 6, Math.abs(q)) : 0);
    });
  }
  at(x, y) { const [i, u] = cell(this.xs, x), [j, v] = cell(this.ys, y), h = this.h; return mix(mix(h[j][i], h[j][i + 1], u), mix(h[j + 1][i], h[j + 1][i + 1], u), v); }
  edit(f) { for (let j = 0; j < this.ys.length; j++) for (let i = 0; i < this.xs.length; i++) this.h[j][i] = f(this.xs[i], this.ys[j], this.h[j][i]); }
  level(cx, cy, a, b, rot, z, fall = 10) { const c = Math.cos(rot), s = Math.sin(rot); this.edit((x, y, h) => { const dx = x - cx, dy = y - cy; if (Math.abs(dx) > a + b + fall + 4 || Math.abs(dy) > a + b + fall + 4) return h; const u = Math.abs(dx * c + dy * s) - a, v = Math.abs(-dx * s + dy * c) - b, d = Math.hypot(Math.max(u, 0), Math.max(v, 0)); return mix(typeof z === 'function' ? z(x, y) : z, h, ease(0, fall, d)); }); }
  draw(S) {
    const { xs, ys, h } = this, nx = xs.length, ny = ys.length, g = new Geo(), far = new Geo(), k = (i, j) => j * nx + i, F = new Map(), N = new Map();
    const put = (M, G, i, j) => { const q = k(i, j); if (!M.has(q)) { const a = Math.max(0, i - 1), b = Math.min(nx - 1, i + 1), c = Math.max(0, j - 1), d = Math.min(ny - 1, j + 1), dx = (h[j][b] - h[j][a]) / (xs[b] - xs[a]), dy = (h[d][i] - h[c][i]) / (ys[d] - ys[c]), l = Math.hypot(dx, dy, 1); M.set(q, G.vert(xs[i], ys[j], h[j][i], -dx / l, -dy / l, 1 / l)); } return M.get(q); };
    for (let j = 0; j + 1 < ny; j++) for (let i = 0; i + 1 < nx; i++) { const x = (xs[i] + xs[i + 1]) / 2, y = (ys[j] + ys[j + 1]) / 2, close = Math.hypot(x, y) < 5200, [G, M] = close ? [g, F] : [far, N], [a, b, c, d] = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]].map(q => put(M, G, ...q)); (i + j) % 2 ? G.i.push(a, b, c, a, c, d) : G.i.push(a, b, d, b, c, d); }
    S.mesh('land', 'ground').add(g); S.mesh('land', 'hills').add(far);
    // The stream: metres along it, and -1 to 1 across. It stops at the gate's lower edge and goes on a metre lower.
    const w = S.mesh('stream', 'water'); w.t = []; const path = []; for (let i = 0; i + 1 < stream.length; i++) { const [a, b] = [stream[i], stream[i + 1]], n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 4)); for (let q = 0; q < n; q++) path.push([mix(a[0], b[0], q / n), mix(a[1], b[1], q / n)]); }
    const lay = pts => { let s = 0, last = null; pts.forEach((p, i) => { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = [(b[1] - a[1]) / l, -(b[0] - a[0]) / l], W = halfAt(p[1]) + (p[1] < 12 && p[1] > -40 ? .3 : 1.5); if (i) s += Math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]); const row = [-1, -.5, 0, .5, 1].map(u => { w.t.push(s, u); return w.vert(p[0] + n[0] * W * u, p[1] + n[1] * W * u, p[2] ?? waterAt(p[1]), 0, 0, 1); }); if (last) for (let q = 0; q < 4; q++) w.i.push(last[q], row[q + 1], row[q], last[q], last[q + 1], row[q + 1]); last = row; }); };
    const N0 = path.filter(p => p[1] > -19.9 && Math.hypot(...p) < 900), S2 = path.filter(p => p[1] < -21.5 && Math.hypot(...p) < 1300); lay([...N0, [18.6, -19.85, UP]]); lay([[18.6, -21.0, DOWN], ...S2]);
    { const v = S.mesh('pond', 'pool'), n = pond.length, c = v.vert(85, 32, POND, 0, 0, 1), id = pond.map(([x, y]) => { const d = Math.hypot(x - 85, y - 32); return v.vert(x + (x - 85) / d * 1.2, y + (y - 32) / d * 1.2, POND, 0, 0, 1); }), area = pond.reduce((s, a, i) => { const b = pond[(i + 1) % n]; return s + a[0] * b[1] - b[0] * a[1]; }, 0); id.forEach((a, i) => { const b = id[(i + 1) % n]; area > 0 ? v.i.push(c, a, b) : v.i.push(c, b, a); }); }
    S.nav.terrain = { xs, ys, h: h.map((r, j) => r.map((v, i) => { const k = Math.max(Math.abs(xs[i]), Math.abs(ys[j])) > 900 ? 1 : 100; return Math.round(v * k) / k; })) }; // nobody walks out there
    for (let i = 0; i + 1 < pond.length + 1; i++) { const a = pond[i % pond.length], b = pond[(i + 1) % pond.length]; S.nav.bars.push({ l: [...a, ...b, .1], z: -4, h: .2 }); }
  }
}
// The map of the ground for the living grass: ways are trodden, banks are damp, nothing grows in houses and in the water.
export function soil(S, land, ways, bare = [], homes = [], lived = null) {
  homes = homes.filter(([x, y]) => x > -365 && x < 235 && y > -150);
  S.nature = chart([-345, -130, 215, 210], .75, (x, y) => {
    if (Math.hypot(x - isle[0][0], y - isle[0][1]) < 5.2) return [0, .35, .75, 0];
    if (Math.hypot(x - 57.5, y - 47.2) < 1.9) return [.55, .3, 0, 0]; // under the mat
    const p = sd(pond, x, y), c = near(stream, x, y), q = c.d - halfAt(y); if (p < -.6 || (q < -.8)) return [.7, .9, 0, q < -.8 ? .95 : .1];
    let b = 0; for (const [line, w] of ways) { const d = near(line, x, y).d; b = Math.max(b, 1 - ease(w * .55, w * 1.35, d + .5 * noise(x / 1.7, y / 1.7, 2))); } for (const [poly, k] of bare) b = Math.max(b, k * (1 - ease(-4, 1.5, sd(poly, x, y) + 1.6 * noise(x / 3.1, y / 3.1, 7))));
    for (const [hx, hy, r] of homes) { const dx = x - hx, dy = y - hy, R = r + 7; if (Math.abs(dx) < R && Math.abs(dy) < R) b = Math.max(b, .92 * (1 - ease(r - 1, R, Math.hypot(dx, dy) + 2.4 * noise(x / 3.3, y / 3.3, 8)))); }
    if (lived && x < 2 && inside(lived, x, y)) b = Math.max(b, clamp(.62 + .42 * noise(x / 7, y / 7, 12) + .16 * noise(x / 2.2, y / 2.2, 13)) * ease(8, 17, near(lived, x, y, true).d)); // a town of that time had trodden earth and weeds, no lawns
    const wet = Math.max(.12, .62 * (1 - ease(.2, 3.2, p)), .5 * (1 - ease(-.4, 2.2, q))), grow = (1 - b) * (.34 + .3 * noise(x / 9, y / 9, 5) + .5 * (1 - ease(.4, 4, p))); return [b, wet, clamp(grow, b > .6 ? 0 : .12, 1), 0];
  });
}
