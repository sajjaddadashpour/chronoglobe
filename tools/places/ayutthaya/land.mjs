// The land at Bang Kaja, where the rivers meet. The plain is level within a metre or two (Copernicus DEM), so its shape is worked out here: the banks of today from
// plan.json, drawn closer together for the old times, because the plan that La Loubère printed in 1691 shows the arm between the fort and the temple much narrower than now.
// How high the water stood on each of the four days, the slope of the banks and the canals' widths are ours: place.json.
import { readFileSync } from 'node:fs';
import { Geo } from '../lib.mjs';
import { noise } from '../plain.mjs';
import { chart } from '../nature.mjs';
export { noise };

export const PLAN = JSON.parse(readFileSync(new URL('./plan.json', import.meta.url)));
export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), mix = (a, b, t) => a + (b - a) * t;
export const ease = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const inside = (p, x, y) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > y) !== (p[j][1] > y) && x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; };
export const near = (p, x, y, shut = false) => { let r = { d: 1e9, s: 0 }, s = 0; for (let i = 0, n = p.length - (shut ? 0 : 1); i < n; i++) { const a = p[i], b = p[(i + 1) % p.length], ux = b[0] - a[0], uy = b[1] - a[1], l = Math.hypot(ux, uy) || 1e-9, t = clamp(((x - a[0]) * ux + (y - a[1]) * uy) / (l * l)), d = Math.hypot(x - a[0] - ux * t, y - a[1] - uy * t); if (d < r.d) r = { d, s: s + t * l, i, t, rot: Math.atan2(uy, ux) }; s += l; } return r; };
export const sd = (p, x, y) => near(p, x, y, true).d * (inside(p, x, y) ? -1 : 1);

// The height of the water on each day. 1685: 4 November, the fields have just come out of the flood (Choisy, 15 November). 1767: April, the driest time of the year. 1324: the cool season.
export const WATER = { first: -1.7, complete: -1.15, fall: -3.0, after: -2.1 };
// Canals of the old city and of the block of the Dutch lodge, as La Loubère's plan has them; their lines are those of today. Each with half its width.
export const CANALS = [
  { line: [[-212, 138], [-192, 176], [-130, 230], [-92, 290], [-74, 330], [-84, 520], [-118, 800], [-150, 1100]], half: 7, name: 'nai-kai' },
  { line: [[570, -105], [604, -165], [601, -270], [640, -430], [650, -608], [560, -655], [470, -640], [400, -720], [330, -850], [240, -900], [70, -930]], half: 8, name: 'suan-phlu' },
  { line: [[-85, -300], [-210, -250], [-330, -300], [-470, -290], [-640, -380], [-900, -470]], half: 5, name: 'chinese' },
];
// How much narrower each bank is drawn than today, in metres: most along the arm between fort and temple.
const nearer = (x, y, old) => !old ? 0 : 4 + 15 * ease(20, 120, x) * (1 - ease(430, 560, x)) * (y < 60 ? 1 : 0) + 12 * ease(440, 520, x) * ease(-60, 80, y);

const line = (a, b, s0, grow) => { const o = [a]; let s = s0; while (o.at(-1) < b) { o.push(o.at(-1) + s); s *= grow; } return o; };
const axis = (lo, hi, step, far) => { const up = line(hi, far, step, 1.16), down = line(-lo, far, step, 1.16).map(v => -v).reverse(), mid = Array.from({ length: Math.round((hi - lo) / step) - 1 }, (_, i) => lo + (i + 1) * step); return [...down, ...mid, ...up].map(v => Math.round(v * 100) / 100); };
const cell = (a, v) => { let lo = 0, hi = a.length - 2; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (a[m] <= v) lo = m; else hi = m - 1; } return [lo, clamp((v - a[lo]) / (a[lo + 1] - a[lo]))]; };
const cache = new Map();

export class Land {
  constructor(phase) {
    this.phase = phase; this.old = phase !== 'after'; this.water = WATER[phase]; this.at = this.at.bind(this);
    this.xs = axis(-176, 346, 3, 42000); this.ys = axis(-322, 130, 3, 42000);
    this.h = this.ys.map(y => this.xs.map(x => this.shape(x, y)));
  }
  // Distance to the water's edge at the height of the bank: below 0 in the river or a canal.
  bank(x, y) {
    const k = Math.round(x * 10) + ':' + Math.round(y * 10) + this.old; if (cache.has(k)) return cache.get(k);
    let d; const R = Math.max(Math.abs(x), Math.abs(y)); if (R > 2250) d = 400; else { d = sd(PLAN.river, x, y) + nearer(x, y, this.old); if (d < 0) for (const i of PLAN.isles) d = Math.max(d, -sd(i, x, y)); }
    if (this.old && R < 1400) for (const c of CANALS) d = Math.min(d, near(c.line, x, y).d - c.half); else if (R < 1400) for (const c of CANALS.slice(0, 2)) d = Math.min(d, near(c.line, x, y).d - 3.5);
    d += this.old && d < 40 ? 1.3 * noise(x / 13, y / 13, 3) + .5 * noise(x / 4, y / 4, 8) : 0; cache.set(k, d); return d;
  }
  shape(x, y) {
    const R = Math.hypot(x, y), d = this.bank(x, y), bend = -(Math.max(0, R - 2200) ** 2) / (2 * 6371000) * .87;
    const dry = (.25 * noise(x / 60, y / 60, 2) + .07 * noise(x / 5, y / 5, 5)) * ease(2, 20, d) + .35 * ease(3, 22, d) * (1 - ease(40, 140, d)) - .62 * ease(160, 420, d) * (this.old ? 1 : .6); // the banks are a little higher than the fields behind them
    const wet = -1.9 * ease(0, -5, d) - 3.4 * ease(-4, -26, d) + .25 * noise(x / 9, y / 9, 7) * ease(-1, -8, d);
    return (d > 0 ? dry : wet) + bend;
  }
  at(x, y) { const [i, u] = cell(this.xs, x), [j, v] = cell(this.ys, y), h = this.h; return mix(mix(h[j][i], h[j][i + 1], u), mix(h[j + 1][i], h[j + 1][i + 1], u), v); }
  edit(f) { for (let j = 0; j < this.ys.length; j++) for (let i = 0; i < this.xs.length; i++) this.h[j][i] = f(this.xs[i], this.ys[j], this.h[j][i]); }
  // Level ground for a building: middle, half sizes, direction, height, and over how many metres it runs out.
  level(cx, cy, a, b, rot, z, fall = 6) { const c = Math.cos(rot), s = Math.sin(rot); this.edit((x, y, h) => { const dx = x - cx, dy = y - cy; if (Math.hypot(dx, dy) > a + b + fall + 2) return h; const u = Math.abs(dx * c + dy * s) - a, v = Math.abs(-dx * s + dy * c) - b; return mix(z, h, ease(0, fall, Math.hypot(Math.max(u, 0), Math.max(v, 0)))); }); }
  // The bed before a wall that stands in the water: nothing higher than z within `a` metres of the line.
  dig(path, a, z) { this.edit((x, y, h) => { if (Math.abs(x) > 1000 || Math.abs(y) > 1000) return h; const d = near(path, x, y).d; return d < a ? Math.min(h, mix(z, h, ease(a * .6, a, d))) : h; }); }
  draw(S) {
    const { xs, ys, h, water } = this, nx = xs.length, ny = ys.length, g = new Geo(), far = new Geo(), w = S.mesh('river', 'sea'), F = new Map(), N = new Map(), Q = new Map();
    const put = (M, G, i, j) => { const q = j * nx + i; if (!M.has(q)) { const a = Math.max(0, i - 1), b = Math.min(nx - 1, i + 1), c = Math.max(0, j - 1), d = Math.min(ny - 1, j + 1), dx = (h[j][b] - h[j][a]) / (xs[b] - xs[a]), dy = (h[d][i] - h[c][i]) / (ys[d] - ys[c]), l = Math.hypot(dx, dy, 1); M.set(q, G.vert(xs[i], ys[j], h[j][i], -dx / l, -dy / l, 1 / l)); } return M.get(q); };
    const pool = (i, j) => { const q = j * nx + i; if (!Q.has(q)) Q.set(q, w.vert(xs[i], ys[j], water, 0, 0, 1)); return Q.get(q); };
    for (let j = 0; j + 1 < ny; j++) for (let i = 0; i + 1 < nx; i++) {
      const x = (xs[i] + xs[i + 1]) / 2, y = (ys[j] + ys[j + 1]) / 2, close = Math.hypot(x, y) < 5200, [G, M] = close ? [g, F] : [far, N], K = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]], [a, b, c, d] = K.map(q => put(M, G, ...q)); (i + j) % 2 ? G.i.push(a, b, c, a, c, d) : G.i.push(a, b, d, b, c, d);
      if (Math.max(Math.abs(x), Math.abs(y)) < 2200 && Math.min(...K.map(([p, q]) => h[q][p])) < water + .05) { const [p, q, r, s] = K.map(k => pool(...k)); w.i.push(p, q, r, p, r, s); }
    }
    S.mesh('land', 'ground').add(g); S.mesh('land', 'hills').add(far);
    S.nav.terrain = { xs, ys, h: h.map((r, j) => r.map((v, i) => { const k = Math.max(Math.abs(xs[i]), Math.abs(ys[j])) > 700 ? 1 : 100; return Math.round(v * k) / k; })) };
    S.nav.sail = water; // on the river the visitor sits in a boat (walk.mjs)
  }
}
// The map for the living ground: ways are trodden, the edge of the water is wet, nothing grows under houses and in the river.
export function soil(S, land, { ways = [], bare = [], homes = [] }) {
  S.nature = chart([-180, -330, 350, 135], 1, (x, y) => {
    const d = land.bank(x, y), z = land.at(x, y), wetness = z - land.water; if (wetness < -.05) return [.8, .9, 0, 0];
    let b = 0; for (const [path, w] of ways) { const e = near(path, x, y).d; b = Math.max(b, 1 - ease(w * .55, w * 1.35, e + .5 * noise(x / 1.7, y / 1.7, 2))); }
    for (const [poly, k] of bare) b = Math.max(b, k * (1 - ease(-3, 1.5, sd(poly, x, y) + 1.4 * noise(x / 3.1, y / 3.1, 7))));
    for (const [hx, hy, r] of homes) { const e = Math.hypot(x - hx, y - hy); if (e < r + 4) b = Math.max(b, .9 * (1 - ease(r - 1, r + 4, e + 1.6 * noise(x / 3, y / 3, 8)))); }
    b = Math.max(b, .95 * (1 - ease(.3, 1.5, wetness))); const wet = Math.max(.14, .62 * (1 - ease(.1, 1.1, wetness)));
    return [b, wet, clamp((1 - b) * (.34 + .3 * noise(x / 9, y / 9, 5) + .35 * (1 - ease(2, 9, d))), b > .6 ? 0 : .1, 1), 0];
  });
}
