// The land of Carthage: a flat shore with two harbours, the hill Byrsa to the north, a lake to the west, mountains across the gulf.
// Heights are measured (terrain.py). The shore of the second century BCE is ours: today's shore, moved out to where dark reefs of
// sunken walls lie off it. The two basins follow the lagoons that are still there and the measures of the British dig (place.json).
import { readFileSync } from 'node:fs';
import { Geo } from '../lib.mjs';
import { noise } from '../teotihuacan/hand.mjs';

const all = JSON.parse(readFileSync(new URL('./terrain.json', import.meta.url)));
export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), mix = (a, b, t) => a + (b - a) * t;
export const ease = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const cell = (a, v) => { let lo = 0, hi = a.length - 2; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (a[m] <= v) lo = m; else hi = m - 1; } return [lo, clamp((v - a[lo]) / (a[lo + 1] - a[lo]))]; };
export const inside = (p, x, y) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > y) !== (p[j][1] > y) && x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; };
export const toLine = (p, x, y, shut = false) => { let d = 1e9; for (let i = 0, n = p.length - (shut ? 0 : 1); i < n; i++) { const a = p[i], b = p[(i + 1) % p.length], ux = b[0] - a[0], uy = b[1] - a[1], t = clamp(((x - a[0]) * ux + (y - a[1]) * uy) / (ux * ux + uy * uy)); d = Math.min(d, Math.hypot(x - a[0] - ux * t, y - a[1] - uy * t)); } return d; };
export const sd = (p, x, y) => toLine(p, x, y, true) * (inside(p, x, y) ? -1 : 1); // less than 0 inside

// ---------- the plan of the water ----------
export const R0 = 150, ISLE = 60; // the round basin's edge and the island's edge
export const QUAY = .9; // height of the quays above the sea
export const BASIN = [[-100, -172], [18, -172], [26, -300], [22, -520], [-20, -566], [-68, -566], [-104, -470], [-108, -300]]; // the merchants' harbour
export const GATE = { x: -38, w: 21 }; // the way between the harbours
export const MOUTH = [[18, -541], [250, -541], [250, -520], [18, -520]]; // the way in from the sea, seventy feet wide as Appian says
export const CUT = [[140, -9], [252, -9], [252, 9], [140, 9]]; // the new way out, dug in 147 BCE
// The shore, from south to north; the sea lies east of it.
const THEN = [[190, -2200], [205, -1300], [222, -900], [238, -560], [238, -380], [240, -150], [244, 0], [250, 120], [300, 225], [398, 350], [500, 540], [625, 730], [785, 795], [900, 990], [1010, 1058], [1500, 1500]];
const NOW = [[120, -2200], [140, -1300], [156, -970], [175, -560], [122, -380], [140, -240], [125, -150], [160, -60], [200, 5], [204, 40], [237, 130], [258, 225], [358, 350], [458, 542], [583, 733], [742, 792], [858, 992], [967, 1058], [1500, 1500]];
export const LAGOON = [[-22, -206], [12, -244], [21, -294], [21, -356], [12, -444], [-31, -538], [-60, -546], [-90, -494], [-102, -419], [-100, -344], [-85, -275], [-56, -219]]; // today
const shoreAt = (L, y) => { for (let i = 1; i < L.length; i++) if (y <= L[i][1]) { const [a, b] = [L[i - 1], L[i]]; return a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]); } return L.at(-1)[0]; };

export class Land {
  constructor(phase) {
    this.phase = phase; this.xs = all.xs; this.ys = all.ys; this.h = all.h.map(r => [...r]); this.at = this.at.bind(this); const now = phase === 'after', L = now ? NOW : THEN; this.shore = y => shoreAt(L, y);
    this.edit((x, y, h) => {
      if (y < -2200 || y > 1500 || x > 1500 || x < -700) return h;
      const d = this.shore(y) - x, low = Math.max(h, 1.1 + ease(300, 0, x + 200) * .1); // metres of land before the sea
      if (d < 0) return Math.max(-6, -.5 + d * .06);
      let z = d < 260 || h < 0 ? Math.min(Math.max(low, 1.2), .5 + d * .11 + Math.max(0, h) * ease(20, 200, d)) : h;
      if (!now) z = mix(z, QUAY, clamp(Math.max(ease(300, 215, Math.hypot(x, y)), ease(90, 20, Math.max(Math.abs(x + 41) - 80, -590 - y, y + 150))) * ease(0, 14, d)));
      return z;
    });
    if (now) { this.edit((x, y, h) => { const r = Math.hypot(x, y), a = Math.atan2(y, x) * 57.3; if (r > 150 && sd(LAGOON, x, y) > 14) return h; if (r <= 150) { const bridge = a > -58 && a < -4; if (r > 132 || (r < 66)) return r > 132 ? mix(-1.2, Math.max(1.3, Math.min(h, 2.2)), ease(132, 146, r)) : mix(1.9, -.9, ease(50, 66, r)); return bridge ? 1.4 : -1.6; } return mix(-1.5, Math.max(h, 1.2), ease(-10, 12, sd(LAGOON, x, y))); }); }
    else if (phase !== 'before') this.edit((x, y, h) => { const r = Math.hypot(x, y); if (r < R0 + 1) return -3.2; if (sd(BASIN, x, y) < 5 || (Math.abs(x - GATE.x) < GATE.w / 2 + 5 && y < -120 && y > -180) || sd(MOUTH, x, y) < 5) return -3.2; if (phase === 'siege' && sd(CUT, x, y) < 5) return -2.6; const a = (Math.atan2(y, x) * 57.2958 + 360) % 360; if (r < 189 && ((a > 283 || a < 83) || (a > 95 && a < 234))) return -1.2; return r < 212 ? .4 : h; }); // under the ramps of the sheds the ground lies low
    else this.edit((x, y, h) => { if (Math.hypot(x, y) > 330 && !(x > -160 && x < 90 && y < 0 && y > -700)) return h; const c = toLine(CHANNEL, x, y); return Math.min(h, mix(-1.4, Math.max(.8, h), ease(5, 20, c + 3 * noise(x / 17, y / 17, 1)))); });
  }
  at(x, y) { const [i, u] = cell(this.xs, x), [j, v] = cell(this.ys, y), h = this.h; return mix(mix(h[j][i], h[j][i + 1], u), mix(h[j + 1][i], h[j + 1][i + 1], u), v); }
  edit(f) { for (let j = 0; j < this.ys.length; j++) for (let i = 0; i < this.xs.length; i++) this.h[j][i] = f(this.xs[i], this.ys[j], this.h[j][i]); }
  // Level ground under something: a turned rectangle, its fall outside it.
  level(cx, cy, a, b, rot, z, fall = 10) { const c = Math.cos(rot), s = Math.sin(rot); this.edit((x, y, h) => { const dx = x - cx, dy = y - cy; if (Math.abs(dx) > 160 || Math.abs(dy) > 160) return h; const u = Math.abs(dx * c + dy * s) - a, v = Math.abs(-dx * s + dy * c) - b, d = Math.hypot(Math.max(u, 0), Math.max(v, 0)); return mix(z, h, ease(0, fall, d)); }); }
  draw(S) {
    const { xs, ys, h } = this, nx = xs.length, ny = ys.length, g = new Geo(), far = new Geo(), sea = new Geo(), k = (i, j) => j * nx + i, F = new Map(), W = new Map();
    const put = (M, G, i, j, z) => { const q = k(i, j); if (!M.has(q)) { if (z !== undefined) { M.set(q, G.vert(xs[i], ys[j], z, 0, 0, 1)); return M.get(q); } const a = Math.max(0, i - 1), b = Math.min(nx - 1, i + 1), c = Math.max(0, j - 1), d = Math.min(ny - 1, j + 1), dx = (h[j][b] - h[j][a]) / (xs[b] - xs[a]), dy = (h[d][i] - h[c][i]) / (ys[d] - ys[c]), l = Math.hypot(dx, dy, 1); M.set(q, G.vert(xs[i], ys[j], h[j][i], -dx / l, -dy / l, 1 / l)); } return M.get(q); };
    const harbour = (x, y) => this.phase !== 'after' && this.phase !== 'before' ? Math.hypot(x, y) < 214 || (x < 60 && x > -130 && y < -120 && y > -590) : false, N = new Map();
    for (let j = 0; j + 1 < ny; j++) for (let i = 0; i + 1 < nx; i++) {
      const Q = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]], H = Q.map(([a, b]) => h[b][a]), near = Math.abs(xs[i]) < 1300 && Math.abs(ys[j]) < 1500, x = (xs[i] + xs[i + 1]) / 2, y = (ys[j] + ys[j + 1]) / 2, face = (G, v) => { const [a, b, c, d] = v; (i + j) % 2 ? G.i.push(a, b, c, a, c, d) : G.i.push(a, b, d, b, c, d); };
      const drop = BEND * (x * x + y * y);
      if (Math.max(...H) > -4.4 - drop) near ? face(g, Q.map(([a, b]) => put(F, g, a, b))) : face(far, Q.map(([a, b]) => put(N, far, a, b)));
      if (Math.min(...H) < .3 && !harbour(x, y)) face(sea, Q.map(([a, b]) => put(W, sea, a, b, -BEND * (xs[a] ** 2 + ys[b] ** 2))));
    }
    S.mesh('land', 'ground').add(g); S.mesh('land', 'hills').add(far); S.mesh('sea', 'sea').add(sea);
    S.nav.terrain = { xs, ys, h: h.map(r => r.map(v => Math.round(v * 100) / 100)) };
  }
}
const BEND = .87 / (2 * 6371000);
export const CHANNEL = [[-30, 40], [-18, -30], [-34, -110], [-40, -220], [-36, -340], [-50, -470], [-90, -620], [-150, -760]]; // the older channel: the dig found one under the harbour, its course is only known in places
