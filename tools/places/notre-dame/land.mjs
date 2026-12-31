// The land of Paris: heights from Copernicus DEM and the course of the Seine from OpenStreetMap (terrain.py), and what is ours: the island before its
// quays, with low banks where boats land, two islets upstream instead of the one of today, and the ground of the square and the building yard.
import { modern } from './when.mjs';
import { readFileSync } from 'node:fs';
import { Geo } from '../lib.mjs';
import { noise } from '../plain.mjs';
import { chart } from '../nature.mjs';
export { noise };

const all = JSON.parse(readFileSync(new URL('./terrain.json', import.meta.url))), PLAN = JSON.parse(readFileSync(new URL('./plan.json', import.meta.url)));
export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), mix = (a, b, t) => a + (b - a) * t, ease = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const inside = (p, x, y) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > y) !== (p[j][1] > y) && x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; };
export const near = (p, x, y, shut = false) => { let r = { d: 1e9, s: 0 }, s = 0; for (let i = 0, n = p.length - (shut ? 0 : 1); i < n; i++) { const a = p[i], b = p[(i + 1) % p.length], ux = b[0] - a[0], uy = b[1] - a[1], l = Math.hypot(ux, uy) || 1e-9, t = clamp(((x - a[0]) * ux + (y - a[1]) * uy) / (l * l)), d = Math.hypot(x - a[0] - ux * t, y - a[1] - uy * t); if (d < r.d) r = { d, s: s + t * l }; s += l; } return r; };
export const sd = (p, x, y) => near(p, x, y, true).d * (inside(p, x, y) ? -1 : 1);

export const WATER = -5.0;
// The island of the city about 1258: shorter at its western end, where two bare islets lay, and with a tongue of rubble, the Terrain, at its eastern end.
export const CITE = [[-612, -12], [-560, -40], [-480, -57], [-400, -62], [-300, -60], [-220, -63], [-150, -70], [-90, -75], [-30, -74], [30, -72], [90, -70], [140, -66], [190, -52], [222, -28], [232, 0], [214, 22], [176, 46], [140, 84], [100, 128], [60, 160], [16, 184], [-60, 206], [-140, 216], [-240, 212], [-330, 205], [-400, 200], [-470, 176], [-540, 130], [-596, 72], [-618, 26]];
const isles = [[[300, 60], [330, 20], [420, -4], [500, 10], [560, 40], [566, 84], [500, 120], [400, 128], [330, 110]], [[592, 62], [650, 60], [760, 90], [846, 124], [838, 146], [740, 150], [640, 132], [596, 100]], [[-690, 36], [-660, 20], [-638, 40], [-650, 70], [-684, 66]], [[-740, 6], [-700, -14], [-660, -6], [-668, 12], [-720, 26]]];
const boxed = P => { const xs = P.map(p => p[0]), ys = P.map(p => p[1]); return [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)]; };
const river = { p: PLAN.river, b: boxed(PLAN.river) }, LANDS = [CITE, ...isles].map(p => ({ p, b: boxed(p) }));
// How far a spot lies from the water's edge: below 0 in the water.
// today one island stands upstream where there were two, and the western point reaches to the islets there
export const LOUIS = [[296, 60], [328, 14], [430, -8], [560, 20], [660, 44], [780, 76], [862, 122], [850, 150], [740, 160], [600, 150], [480, 140], [380, 132], [320, 112]], POINT = [[-596, -14], [-690, -4], [-745, 14], [-730, 32], [-690, 66], [-596, 70]], NOW = [CITE, LOUIS, POINT].map(p => ({ p, b: boxed(p) }));
export function shore(x, y, lands = LANDS) { let r = -sd(river.p, x, y); // above 0: inside the banks of today
  if (r < -400) return -r; let isl = 1e9; for (const { p, b } of lands) { if (x < b[0] - 160 || x > b[1] + 160 || y < b[2] - 160 || y > b[3] + 160) continue; isl = Math.min(isl, sd(p, x, y)); }
  const w = r + 5; /* no quays: the banks lay a little further back */ return Math.max(-w, -isl); }

export const YARD = [[-62, -27], [8, -27], [8, -60], [-10, -66], [-62, -66]], PARVIS = [[-108, -23], [-70, -23], [-70, 21], [-108, 21]];
const cell = (a, v) => { let lo = 0, hi = a.length - 2; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (a[m] <= v) lo = m; else hi = m - 1; } return [lo, clamp((v - a[lo]) / (a[lo + 1] - a[lo]))]; };
export class Land {
  constructor(phase) {
    this.phase = phase; this.at = this.at.bind(this); this.xs = all.xs; this.ys = all.ys; this.s = this.ys.map(y => this.xs.map(x => Math.hypot(x, y) < 9000 ? shore(x, y, modern(phase) ? NOW : LANDS) : 1e4));
    this.rise = (x, y, s, raw) => { const isle = x > -760 && x < 900 && y > -85 && y < 260 && (sd(CITE, x, y) < 12 || (modern(phase) ? [LOUIS, POINT] : isles).some(p => sd(p, x, y) < 12)), low = x > 270 && x < 900 || x < -625;
      let top = isle ? (low ? -2.6 : 0) + .25 * noise(x / 23, y / 23, 1) * ease(20, 60, Math.hypot(Math.max(0, -110 - x, x - 60), Math.max(0, Math.abs(y) - 60))) : Math.max(raw, -1.2 + .4 * noise(x / 60, y / 60, 3)); if (!isle && s > 900) top = raw;
      const soft = isle ? (x > -70 && x < 20 && y < 0 ? 20 : 11) : 26, bed = WATER - 1.7 * ease(0, -24, s) - 1.0 * ease(0, -3, s); if (s < 0) return bed; return mix(WATER - .02, top, ease(-soft * .25, soft, s) * 1.0) + (s > 2 && s < 200 ? .12 * noise(x / 5, y / 5, 5) * ease(2, 10, s) * (Math.abs(y) < 23 && x > -110 && x < 70 ? 0 : 1) : 0); };
    this.h = this.ys.map((y, j) => this.xs.map((x, i) => this.rise(x, y, this.s[j][i], all.h[j][i])));
  }
  // The edge of the water beside the walk, drawn along the true line of the bank: the squares of the land are too coarse for it and would leave a row of teeth.
  bank(S) {
    const lands = modern(this.phase) ? NOW : LANDS, f = (x, y) => shore(x, y, lands), raw = (x, y) => { const [i, u] = cell(this.xs, x), [j, v] = cell(this.ys, y), q = all.h; return mix(mix(q[j][i], q[j][i + 1], u), mix(q[j + 1][i], q[j + 1][i + 1], u), v); };
    const slope = (x, y) => { const a = (f(x + 1, y) - f(x - 1, y)) / 2, b = (f(x, y + 1) - f(x, y - 1)) / 2, l = Math.hypot(a, b) || 1; return [a / l, b / l]; };
    for (const [y0, y1, way, wide] of [[-95, -170, -1, 32], [-95, -45, 1, 9]]) {
      let y = y0; while (f(0, y) < 0 && y !== y1) y += way * .25; const line = [];
      for (const e of [-1, 1]) { let p = [0, y]; const L = []; for (let i = 0; i < 80 && Math.abs(p[0]) < 250; i++) { const [a, b] = slope(...p), t = e * -Math.sign(b) * -1; p = [p[0] + 3 * b * t * -1 * (b < 0 ? 1 : 1), p[1] - 3 * a * t * -1]; for (let k = 0; k < 3; k++) { const n = slope(...p), d = f(...p); p = [p[0] - n[0] * d, p[1] - n[1] * d]; } L.push([...p, ...slope(...p)]); } line.push(L); }
      const [A, B] = line[0].at(-1)[0] < line[1].at(-1)[0] ? line : [line[1], line[0]], C = [...A.reverse(), [0, y, ...slope(0, y)], ...B], N = C.map((c, i) => { let a = 0, b = 0; for (let k = -2; k <= 2; k++) { const q = C[clamp(i + k, 0, C.length - 1)]; a += q[2]; b += q[3]; } const l = Math.hypot(a, b); return [a / l, b / l]; }), R = [-2.5, -1, 0, .7, 1.6, 3, 5, 6.5, 9, 13, 18, 25, 32].filter(r => r <= wide);
      S.mesh('land', 'ground').add(new Geo().sheet(C.length - 1, R.length - 1, (u, v) => { const i = Math.round((way > 0 ? u : 1 - u) * (C.length - 1)), r = R[Math.round(v * (R.length - 1))], c = C[i], x = c[0] + N[i][0] * r, q = c[1] + N[i][1] * r, s = Math.max(f(x, q), .01); return [x, q, r <= 0 ? WATER + .22 * r : r < 1 ? WATER + .12 : this.rise(x, q, s, raw(x, q)) + (r === R.at(-1) ? -.04 : r < 20 ? .05 : .02)]; }));
    }
  }
  shore(x, y) { const [i, u] = cell(this.xs, x), [j, v] = cell(this.ys, y), h = this.s; return mix(mix(h[j][i], h[j][i + 1], u), mix(h[j + 1][i], h[j + 1][i + 1], u), v); }
  at(x, y) { const [i, u] = cell(this.xs, x), [j, v] = cell(this.ys, y), h = this.h; return mix(mix(h[j][i], h[j][i + 1], u), mix(h[j + 1][i], h[j + 1][i + 1], u), v); }
  draw(S) {
    const { xs, ys } = this, old = !modern(this.phase), dug = (x, y, s) => old && s < (y < -95 ? 16 : 2.5) && x > -240 && x < 240 && y > -190 && y < -40, h = this.h.map((r, j) => r.map((v, i) => dug(xs[i], ys[j], this.s[j][i]) ? (this.s[j][i] < 1 ? Math.min(v, WATER - .8) : v - 1.4) : v)), nx = xs.length, ny = ys.length, g = new Geo(), far = new Geo(), town = new Geo(), T = new Map(), today = modern(this.phase), k = (i, j) => j * nx + i, F = new Map(), N = new Map();
    const put = (M, G, i, j) => { const q = k(i, j); if (!M.has(q)) { const a = Math.max(0, i - 1), b = Math.min(nx - 1, i + 1), c = Math.max(0, j - 1), d = Math.min(ny - 1, j + 1), dx = (h[j][b] - h[j][a]) / (xs[b] - xs[a]), dy = (h[d][i] - h[c][i]) / (ys[d] - ys[c]), l = Math.hypot(dx, dy, 1); M.set(q, G.vert(xs[i], ys[j], h[j][i], -dx / l, -dy / l, 1 / l)); } return M.get(q); };
    for (let j = 0; j + 1 < ny; j++) for (let i = 0; i + 1 < nx; i++) { const x = (xs[i] + xs[i + 1]) / 2, y = (ys[j] + ys[j + 1]) / 2, close = Math.hypot(x, y) < 5200, paved = today && close && Math.max(this.s[j][i], this.s[j + 1][i + 1]) > 1 && !(x > -56 && x < 140 && y < -24 && y > -92 || x > 44 && x < 140 && y < 60), /* a paved city, but for the garden round the choir */ [G, M] = paved ? [town, T] : close ? [g, F] : [far, N], [a, b, c, d] = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]].map(q => put(M, G, ...q)); (i + j) % 2 ? G.i.push(a, b, c, a, c, d) : G.i.push(a, b, d, b, c, d); }
    S.mesh('land', 'ground').add(g); if (old) this.bank(S); S.mesh('land', 'hills').add(far); if (today) S.mesh('land', 'paving').add(town); const R = 5200, w = S.mesh('river', 'water'); w.quad([-R, -R, WATER], [R, -R, WATER], [R, 1500, WATER], [-R, 1500, WATER]); w.t = [[-R, -R], [R, -R], [R, 1500], [-R, 1500]].flatMap(([x, y]) => [-x, y / 18]); // it flows to the west
    const I = xs.map((x, i) => i).filter(i => Math.abs(xs[i]) < 420), J = ys.map((y, j) => j).filter(j => ys[j] > -330 && ys[j] < 330); S.nav.terrain = { xs: I.map(i => xs[i]), ys: J.map(j => ys[j]), h: J.map(j => I.map(i => h[j][i])) }; S.nav.reach = 235; S.nav.wade = WATER - .15;
  }
}
// How bare, wet, grown and stony the ground is, for nature.mjs. free(x, y): how far a spot is from the next house or path (0: under it).
export function soil(S, land, { paved = [], bare = [], houses = [] }) {
  const old = !modern(S.phase); S.nature = chart([-150, -140, 100, 66], .75, (x, y) => {
    const s = land.shore(x, y), church = x > -71 && x < 60 && Math.abs(y) < 25.5 && !(x > 34.3 && Math.hypot(x - 34.3, y) > 25); if (church) return [1, 0, 0, 0]; if (s < -.5) return [.8, .9, 0, .4];
    let b = 0; for (const [p, k] of bare) b = Math.max(b, k * (1 - ease(-4, 1.5, sd(p, x, y) + 1.4 * noise(x / 3.1, y / 3.1, 7)))); for (const [L, w] of paved) b = Math.max(b, 1 - ease(w * .6, w * 1.3, near(L, x, y).d + .5 * noise(x / 1.7, y / 1.7, 2)));
    if (old) b = Math.max(b, clamp(.72 + .36 * noise(x / 6, y / 6, 12) + .18 * noise(x / 2, y / 2, 13))); const wet = Math.max(.10 + .16 * ease(.1, .6, noise(x / 5, y / 5, 21)), .62 * (1 - ease(.4, 5, s)));
    return [b, wet, clamp((1 - b) * (.5 + .4 * noise(x / 8, y / 8, 5)), b > .75 ? 0 : .1, 1), .25 * (1 - ease(1, 7, s))]; });
}
