// The land of Hampi round the king's court: granite hills, the river Tungabhadra, the level ground of the royal quarter. Heights: court_terrain.py.
// Plan: metres, x to the east, y to the north, zero in the middle of the great platform, z = 0 the ground of the court.
import { readFileSync } from 'node:fs';
import { axis, clamp, curve, ease, Land, mix, noise, toLine } from '../shushtar/land.mjs';

export { axis, clamp, curve, ease, Land, mix, noise, toLine };
const { rings, river } = JSON.parse(readFileSync(new URL('./court.json', import.meta.url)));
const ring = ({ r, step, h }, x, y) => { const n = h.length, u = clamp((x + r) / step, 0, n - 1.001), v = clamp((y + r) / step, 0, n - 1.001), i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j; return mix(mix(h[j][i], h[j][i + 1], a), mix(h[j + 1][i], h[j + 1][i + 1], a), b); };
const raw = (x, y) => { const m = Math.max(Math.abs(x), Math.abs(y)); let z = ring(rings[2], x, y); if (m < 6000) z = mix(ring(rings[1], x, y), z, ease(4700, 5950, m)); if (m < 1490) z = mix(ring(rings[0], x, y), z, ease(1150, 1480, m)); return z; };
export const slope = (x, y) => { const d = Math.max(Math.abs(x), Math.abs(y)) < 1500 ? 22 : 80; return Math.hypot(raw(x + d, y) - raw(x - d, y), raw(x, y + d) - raw(x, y - d)) / 2 / d; };
// Hampi's hills are heaps of round granite boulders. A height every 30 metres cannot show them: on slopes we add lumps of our own.
export function natural(x, y) { const z = raw(x, y), m = Math.max(Math.abs(x), Math.abs(y)), k = m > 9000 ? 0 : ease(.07, .26, slope(x, y)); return z + k * (6.5 * (1 - 2.2 * Math.abs(noise(x / 38, y / 38, 9))) + 3.0 * (1 - 2.4 * Math.abs(noise(x / 15, y / 15, 5)))) + .30 * noise(x / 17, y / 17, 2) + .07 * noise(x / 4, y / 4, 8); }

// The river runs where the survey shows its bed: past the temple of Virupaksha, then north-east through the gorge. [x, y, half width, water]
export const WATER = river;
export const RIVER = curve([[-9000, 1900, 90], [-6000, 1500, 90], [-4500, 1950, 90], [-3300, 2100, 85], [-2700, 2250, 80], [-2100, 2250, 75], [-1500, 2130, 70], [-1000, 2090, 65], [-560, 1980, 55], [-330, 2120, 45], [-60, 2520, 45], [300, 2850, 60], [900, 3220, 70], [1500, 2960, 70], [2200, 2930, 75], [2850, 3130, 80], [3600, 3830, 85], [4300, 4400, 90], [5400, 5400, 95], [9000, 9200, 100]], 60).map(([x, y, w]) => [x, y, w * (1 + .22 * noise(x / 160, y / 160, 3)), WATER + 20 * ease(-3000, -6000, x) - 14 * ease(4000, 9000, x)]);
export const TANK = [-980, -2400, 620, 330, 16.2]; // the lake of Kamalapur, south of the royal quarter: middle, half sizes, water
export const COURT = [-98, 42, -50, 50]; // inside the walls: x from, to, y from, to
// The ground as people made it: level in the court, a street before the gate, the river in its bed.
export function ground(x, y) {
  let h = natural(x, y); const far = Math.max(Math.abs(x), Math.abs(y));
  if (far < 700) { const e = Math.max(Math.max(COURT[0] - 60 - x, x - COURT[1] - 20, 0), Math.max(COURT[2] - 20 - y, y - COURT[3] - 20, 0)); h = mix(.02 * noise(x / 7, y / 7, 4), h, ease(0, 150, e)); }
  if (far < 9500) { const q = toLine(RIVER, x, y); if (q.d < 420) { const w = q.v[0], l = q.v[1]; h = mix(Math.min(h, l + 3 + .03 * (q.d - w)), h, ease(w + 60, 420, q.d)); if (q.d < w + 14) h = mix(l - 2.4, Math.max(h, l + .8), ease(w - 10, w + 14, q.d)); } }
  const [a, b, u, v, l] = TANK, e = Math.hypot((x - a) / u, (y - b) / v); if (e < 1.3) h = mix(l - 2, Math.max(l + .6, h), ease(.96, 1.05, e));
  return h;
}
