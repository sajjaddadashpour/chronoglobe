// The land of Chang'an and the plan of the West Market. Heights come from terrain.py: the city rises from the river to the tableland in the south-east, and the Qinling stand beyond.
// Plan: the zero point is the middle of the market's north-east crossroads, dug in 2006. Measures of the market are those of the dig (place.json).
import { readFileSync } from 'node:fs';
import { Geo } from '../lib.mjs';

const all = JSON.parse(readFileSync(new URL('./terrain.json', import.meta.url)));
export const X = [-309, 0], Y = [-344, 0]; // the four main streets
export const WALL = [-618, 309, -687, 344], THICK = 4, TALL = 4; // inner line of the market wall, its base; its height is our guess
export const HALF = 7, DITCH = .9, FRONT = 10.9; // half the carriageway, the ditch, the line of the shops' posts
export const AVENUE = [350, 470], WARD = [-670, 362, 476, 1314], WSTREET = -154; // the avenue north of the market, Liquan ward behind it, its street to the south gate
const RIM = 14; // the street along the wall
const cuts = (a, b, S) => [[a + RIM, S[0] - HALF], [S[0] + HALF, S[1] - HALF], [S[1] + HALF, b - RIM]];
export const BLOCKS = cuts(WALL[2], WALL[3], Y).flatMap(([c, d]) => cuts(WALL[0], WALL[1], X).map(([a, b]) => [a, b, c, d])); // nine blocks: x0, x1, y0, y1

export const ANFU = [1540, 2230]; // the west gate between the Imperial City and the palace, where the lanterns of 713 stood; there the zero of the heights is the street before the gate
const soft = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export class Land {
  constructor(holes = [], night = false) {
    this.holes = holes; const ax = (v, k) => [...new Set([...v, ...holes.flatMap(h => [h[k], h[k + 1]])])].sort((a, b) => a - b); this.xs = ax(all.xs, 0); this.ys = ax(all.ys, 2);
    const f = (L, v) => { let i = 0; while (i < L.length - 2 && L[i + 1] <= v) i++; return [i, (v - L[i]) / (L[i + 1] - L[i])]; }, H = all.h; this.h = this.ys.map(y => { const [j, v] = f(all.ys, y); return this.xs.map(x => { const [i, u] = f(all.xs, x); const z = (H[j][i] * (1 - u) + H[j][i + 1] * u) * (1 - v) + (H[j + 1][i] * (1 - u) + H[j + 1][i + 1] * u) * v; return night ? (z + 3.2) * soft(170, 520, Math.hypot(x - ANFU[0] + 90, y - ANFU[1])) : z; }); });
    this.at = (x, y) => { const [i, u] = f(this.xs, x), [j, v] = f(this.ys, y), h = this.h; return (h[j][i] * (1 - u) + h[j][i + 1] * u) * (1 - v) + (h[j + 1][i] * (1 - u) + h[j + 1][i + 1] * u) * v; };
  }
  draw(S) {
    const { xs, ys, h } = this, nx = xs.length, ny = ys.length, G = { near: new Geo(), far: new Geo() }, F = { near: new Map(), far: new Map() };
    const put = (w, i, j) => { const q = j * nx + i, M = F[w]; if (!M.has(q)) { const a = Math.max(0, i - 1), b = Math.min(nx - 1, i + 1), c = Math.max(0, j - 1), d = Math.min(ny - 1, j + 1), dx = (h[j][b] - h[j][a]) / (xs[b] - xs[a]), dy = (h[d][i] - h[c][i]) / (ys[d] - ys[c]), l = Math.hypot(dx, dy, 1); M.set(q, G[w].vert(xs[i], ys[j], h[j][i], -dx / l, -dy / l, 1 / l)); } return M.get(q); };
    for (let j = 0; j + 1 < ny; j++) for (let i = 0; i + 1 < nx; i++) { const x = (xs[i] + xs[i + 1]) / 2, y = (ys[j] + ys[j + 1]) / 2; if (this.holes.some(q => x > q[0] && x < q[1] && y > q[2] && y < q[3])) continue; const w = Math.hypot(x, y) < 15000 ? 'near' : 'far', [a, b, c, d] = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]].map(q => put(w, ...q)); (i + j) % 2 ? G[w].i.push(a, b, c, a, c, d) : G[w].i.push(a, b, d, b, c, d); }
    S.mesh('land', 'ground').add(G.near); S.mesh('hills', 'hills').add(G.far); S.nav.terrain = { xs, ys, h: h.map(r => r.map(v => Math.round(v * 100) / 100)) };
  }
}
