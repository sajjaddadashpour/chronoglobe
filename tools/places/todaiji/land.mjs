// The land of Todaiji: a shelf cut into the foot of the eastern hills of Nara. Heights from Copernicus DEM (terrain.py); the level court, the slope behind it and the
// casting ground are shaped here. The zero point is the middle of the Great Buddha Hall, z = 0 the court before it. Which part is measured and which is ours: place.json.
import { readFileSync } from 'node:fs';
import { Geo } from '../lib.mjs';
import { chart } from '../nature.mjs';
import { noise } from '../plain.mjs';
export { noise };

const all = JSON.parse(readFileSync(new URL('./terrain.json', import.meta.url)));
export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), mix = (a, b, t) => a + (b - a) * t, ease = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const near = (p, x, y) => { let d = 1e9; for (let i = 0; i + 1 < p.length; i++) { const a = p[i], b = p[i + 1], ux = b[0] - a[0], uy = b[1] - a[1], t = clamp(((x - a[0]) * ux + (y - a[1]) * uy) / (ux * ux + uy * uy || 1e-9)); d = Math.min(d, Math.hypot(x - a[0] - ux * t, y - a[1] - uy * t)); } return d; };
const cell = (a, v) => { let lo = 0, hi = a.length - 2; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (a[m] <= v) lo = m; else hi = m - 1; } return [lo, clamp((v - a[lo]) / (a[lo + 1] - a[lo]))]; };
const finer = (a, lo, hi, step) => [...a.filter(v => v < lo), ...Array.from({ length: Math.round((hi - lo) / step) + 1 }, (_, i) => lo + i * step), ...a.filter(v => v > hi)];
// The court inside the corridors: 54.6 by 65 jo. The hall stands in it with its side wings.
export const COURT = { x: 81, y0: -118, y1: 74 }, GATE = -118;
export const WAYS = { before: [[[0, -300], [0, -96], [0, -34]], [[0, -60], [-34, -46], [-58, -20], [-60, 14]], [[0, -52], [40, -44], [60, -16], [58, 22]], [[-160, -84], [-70, -74], [0, -70], [66, -72], [130, -60]]], court: [[[0, -420], [0, 30]], [[-60, -132], [60, -132]]], hill: [[[80, -22], [112, -20], [150, -6], [215, 6], [300, 12], [372, 14]]], winter: [[[0, -300], [0, -30]], [[0, -58], [-20, -62], [-39, -52]], [[0, -58], [22, -52], [43, -50]]] };
export class Land {
  constructor(phase) {
    this.phase = phase; this.at = this.at.bind(this); const from = (x, y) => { const [i, u] = cell(all.xs, x), [j, v] = cell(all.ys, y), h = all.h; return mix(mix(h[j][i], h[j][i + 1], u), mix(h[j + 1][i], h[j + 1][i + 1], u), v); }, raw = phase === 'building';
    this.xs = raw ? finer(all.xs, -96, 96, 2) : all.xs; this.ys = raw ? finer(all.ys, -120, 60, 2) : all.ys; this.h = this.ys.map(y => this.xs.map(x => { const R = Math.hypot(x, y); let z = from(x, y); if (R > 1500) return z;
      const u = Math.max(Math.abs(x) - 92, 0), v = Math.max(y - 92, -y - 150, 0), d = Math.hypot(u, v), rough = .10 * noise(x / 6.3, y / 6.3, 3) + .05 * noise(x / 2.1, y / 2.1, 5); z = mix(0, z + .3 * noise(x / 31, y / 31, 7), ease(0, 46, d)); if (Math.abs(x) < 40 && y < -140) z = mix(0, z, ease(150, 420, -y)); // the great way south runs down gently
      if (raw) z += rough * (R > 24 ? 1 : 0); return z; }));
  }
  at(x, y) { const [i, u] = cell(this.xs, x), [j, v] = cell(this.ys, y), h = this.h; return mix(mix(h[j][i], h[j][i + 1], u), mix(h[j + 1][i], h[j + 1][i + 1], u), v); }
  draw(S) {
    const { xs, ys, h } = this, nx = xs.length, ny = ys.length, g = new Geo(), far = new Geo(), F = new Map(), N = new Map(), put = (M, G, i, j) => { const q = j * nx + i; if (!M.has(q)) { const a = Math.max(0, i - 1), b = Math.min(nx - 1, i + 1), c = Math.max(0, j - 1), d = Math.min(ny - 1, j + 1), dx = (h[j][b] - h[j][a]) / (xs[b] - xs[a]), dy = (h[d][i] - h[c][i]) / (ys[d] - ys[c]), l = Math.hypot(dx, dy, 1); M.set(q, G.vert(xs[i], ys[j], h[j][i], -dx / l, -dy / l, 1 / l)); } return M.get(q); };
    for (let j = 0; j + 1 < ny; j++) for (let i = 0; i + 1 < nx; i++) { const x = (xs[i] + xs[i + 1]) / 2, y = (ys[j] + ys[j + 1]) / 2, [G, M] = Math.hypot(x, y) < 9000 ? [g, F] : [far, N], [a, b, c, d] = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]].map(q => put(M, G, ...q)); (i + j) % 2 ? G.i.push(a, b, c, a, c, d) : G.i.push(a, b, d, b, c, d); }
    S.mesh('land', 'ground').add(g); S.mesh('land', 'hills').add(far); S.nav.terrain = { xs: xs.map(v => Math.round(v * 100) / 100), ys: ys.map(v => Math.round(v * 100) / 100), h: h.map((r, j) => r.map((v, i) => { const k = Math.max(Math.abs(xs[i]), Math.abs(ys[j])) > 900 ? 1 : 100; return Math.round(v * k) / k; })) };
  }
}
// What grows and what is trodden. In the court of the temple nothing grows: raked earth and gravel.
export function soil(S) {
  const p = S.phase, ways = p === 'building' ? WAYS.before : p === 'snow' ? WAYS.winter : p === 'after' ? [...WAYS.court, ...WAYS.hill] : WAYS.court; S.nature = chart([-260, -330, 260, 170], 1, (x, y) => {
    const n = noise(x / 7, y / 7, 3) * .5 + noise(x / 2.3, y / 2.3, 5) * .3; let b = 0; for (const w of ways) { const thin = p === 'building' ? 2.4 : w === WAYS.hill[0] ? 1.8 : 7; b = Math.max(b, 1 - ease(thin, thin * 1.7 + 1, near(w, x, y) + 1.6 * n)); };
    if (p === 'building') { const r = Math.hypot(x, y); b = Math.max(b, 1 - ease(58, 92, r + 9 * n)); const mud = clamp((noise(x / 5.2, y / 5.2, 11) - .22) * 2.2) * (1 - ease(40, 70, r)); return [clamp(b + .10 * n), .16 + .42 * mud, clamp((1 - b) * (.45 + .5 * n)), 0]; }
    if (p === 'snow') { let k = 0; for (const w of ways) k = Math.max(k, 1 - ease(1.6, 4.2, near(w, x, y) + 1.4 * n)); return [clamp(k + .12 * n), .30 + .25 * clamp(noise(x / 6, y / 6, 11)), clamp((1 - k) * (.30 + .34 * n)), 0]; }
    const inner = Math.max(Math.abs(x) - COURT.x - 7, y - COURT.y1 - 7, COURT.y0 - 14 - y); if (inner < 0) { if (p === 'after' && Math.abs(x) > 12 && y < -44 && y > -104 && Math.abs(x) < 70) { const e = Math.min(Math.abs(x) - 12, 70 - Math.abs(x), -44 - y, y + 104); return [1 - ease(0, .8, e), .22, .16 * ease(0, .8, e), 0]; } return [1, 0, 0, 0]; }
    b = Math.max(b, 1 - ease(0, 9, inner + 3 * n)); return [clamp(b + .06 * n), .18, clamp((1 - b) * (p === 'after' ? .30 + .30 * n : .42 + .5 * n)), 0]; });
}
