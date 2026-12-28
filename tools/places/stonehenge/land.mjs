// The two lands: the dry valley of Durrington Walls with the Avon, and the open down on which Stonehenge stands.
// Heights are measured (terrain.py). The ditch and bank, the level spots under houses and the river's bed are cut in here.
import { readFileSync } from 'node:fs';
import { Geo, random } from '../lib.mjs';
import { bareTree, noise } from './shapes.mjs';

const all = JSON.parse(readFileSync(new URL('./terrain.json', import.meta.url)));
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), mix = (a, b, t) => a + (b - a) * t;
export const ease = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const cell = (a, v) => { let lo = 0, hi = a.length - 2; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (a[m] <= v) lo = m; else hi = m - 1; } return [lo, clamp((v - a[lo]) / (a[lo + 1] - a[lo]))]; };

// One land of its own for each phase, so that what is dug in one does not show in another.
export class Land {
  constructor(name) { const q = all[name]; this.xs = q.xs; this.ys = q.ys; this.h = q.h.map(r => [...r]); this.at = this.at.bind(this); }
  at(x, y) { const [i, u] = cell(this.xs, x), [j, v] = cell(this.ys, y), h = this.h; return mix(mix(h[j][i], h[j][i + 1], u), mix(h[j + 1][i], h[j + 1][i + 1], u), v); }
  edit(r, f) { for (let j = 0; j < this.ys.length; j++) for (let i = 0; i < this.xs.length; i++) if (Math.abs(this.xs[i]) < r && Math.abs(this.ys[j]) < r) this.h[j][i] = f(this.xs[i], this.ys[j], this.h[j][i]); }
  draw(S, el, mat = 'ground') {
    const { xs, ys, h } = this, nx = xs.length, ny = ys.length, g = new Geo(), k = (i, j) => j * nx + i;
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = Math.max(0, i - 1), b = Math.min(nx - 1, i + 1), c = Math.max(0, j - 1), d = Math.min(ny - 1, j + 1), dx = (h[j][b] - h[j][a]) / (xs[b] - xs[a]), dy = (h[d][i] - h[c][i]) / (ys[d] - ys[c]), l = Math.hypot(dx, dy, 1); g.vert(xs[i], ys[j], h[j][i], -dx / l, -dy / l, 1 / l); }
    for (let j = 0; j + 1 < ny; j++) for (let i = 0; i + 1 < nx; i++) { const a = k(i, j), b = a + 1, c = a + nx + 1, d = a + nx; (i + j) % 2 ? g.i.push(a, b, c, a, c, d) : g.i.push(a, b, d, b, c, d); }
    S.mesh(el, mat).add(g); S.nav.terrain = { xs, ys, h: h.map(r => r.map(v => Math.round(v * 100) / 100)) };
  }
}

// ---------- the Avon ----------
export const RIVER = [[1500, -900], [1080, -520], [790, -325], [660, -60], [545, 90], [400, 60], [230, -12], [172, -70], [146, -146], [150, -270], [164, -415], [210, -540], [300, -660], [433, -950], [520, -1300]];
const curve = P => { const out = []; for (let i = 0; i + 1 < P.length; i++) { const a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(P.length - 1, i + 2)], n = Math.ceil(Math.hypot(c[0] - b[0], c[1] - b[1]) / 9); for (let k = 0; k < n; k++) { const t = k / n; out.push([0, 1].map(q => .5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3))); } } out.push(P.at(-1)); return out; };
export const river = curve(RIVER), WATER = -17.7;
export const toRiver = (x, y) => { let d = 1e9; for (let i = 1; i < river.length; i++) { const a = river[i - 1], b = river[i], ux = b[0] - a[0], uy = b[1] - a[1], t = clamp(((x - a[0]) * ux + (y - a[1]) * uy) / (ux * ux + uy * uy)); d = Math.min(d, Math.hypot(x - a[0] - ux * t, y - a[1] - uy * t)); } return d; };
export function avon(S, L) {
  const g = new Geo(), W = 6.5; g.sheet(river.length - 1, 1, (u, v) => { const i = Math.round(u * (river.length - 1)), a = river[Math.max(0, i - 1)], b = river[Math.min(river.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]), o = (v * 2 - 1) * (W + 1.6 * noise(i * .3, v * 9, 1)); return [river[i][0] - (b[1] - a[1]) / l * o, river[i][1] + (b[0] - a[0]) / l * o, WATER]; }); S.mesh('river', 'water').add(g);
}
export const bed = (x, y, h) => { const d = toRiver(x, y); if (d > 60) return h; const flat = Math.max(WATER + .35, mix(WATER + .55, h, ease(10, 55, d))); return d < 11 ? mix(WATER - 1.1, WATER + .5, ease(3.5, 9.5, d)) : flat; };

// ---------- winter trees and scrub ----------
export function trees(S, el, L, list, size = 1) { const rnd = random(91); for (const [x, y, s = 1] of list) { const k = 'tree' + Math.floor(rnd() * 5), n = +k.at(-1); S.put(el, 'bark', k, () => bareTree(11 + n * 7, 8 + n * .8), { x, y, z: L.at(x, y) - .1, rot: rnd() * 6.283, s: s * size * (.75 + .5 * rnd()) }, () => bareTree(11 + n * 7, 8 + n * .8, true), 38); if (Math.hypot(x, y) < 1100) S.nav.posts.push({ c: [x, y, .28], z: L.at(x, y) - 1, h: L.at(x, y) + 4 }); } }
