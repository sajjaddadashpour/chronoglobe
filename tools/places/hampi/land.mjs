// The valley of the lake works near Hospet: two ridges, the gap between them, and the bank that was to close it. Heights: terrain.py.
// Plan: metres, x along the bank, y to the side below it, zero in the broken gap, z = 0 the ground below the bank.
import { readFileSync } from 'node:fs';
import { axis, clamp, curve, ease, Land, mix, noise, stream, toLine } from '../shushtar/land.mjs';

export { axis, clamp, curve, ease, Land, mix, noise, stream, toLine };
const { rings } = JSON.parse(readFileSync(new URL('./land.json', import.meta.url)));
const ring = ({ r, step, h }, x, y) => { const n = h.length, u = clamp((x + r) / step, 0, n - 1.001), v = clamp((y + r) / step, 0, n - 1.001), i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j; return mix(mix(h[j][i], h[j][i + 1], a), mix(h[j + 1][i], h[j + 1][i + 1], a), b); };
const raw = (x, y) => { const m = Math.max(Math.abs(x), Math.abs(y)); let z = ring(rings[2], x, y); if (m < 6000) z = mix(ring(rings[1], x, y), z, ease(4600, 5900, m)); if (m < 1290) z = mix(ring(rings[0], x, y), z, ease(1000, 1280, m)); return z; };
// Gullies and ribs that a height every 30 metres cannot show: only on slopes, and ours.
export function natural(x, y) { const z = raw(x, y), m = Math.max(Math.abs(x), Math.abs(y)), d = m < 1300 ? 24 : 110, sl = m > 9000 ? 0 : Math.hypot(raw(x + d, y) - raw(x - d, y), raw(x, y + d) - raw(x, y - d)) / 2 / d, k = ease(.10, .34, sl); return z + k * (7 * noise(x / 46, y / 46, 3) + 3.2 * (1 - 3 * Math.abs(noise(x / 21, y / 21, 9))) + 1.1 * noise(x / 6, y / 6, 4)) + .35 * noise(x / 17, y / 17, 2) + .10 * noise(x / 4, y / 4, 8); }

// ---------- the bank ----------
export const TOP = 28, GAP = 39, UPS = 1.1, DOWNS = 1.5, HALF = 6; // full height; half the gap; metres out for each metre down on the lake side and on the other
const STAGES = [[-420, 28], [-262, 28], [-238, 24], [-152, 24], [-122, 19], [-20, 19], [20, 13], [150, 13], [186, 17], [330, 17], [382, 22], [800, 22]]; // how far the men have come
export const crest = x => { let i = 1; while (i < STAGES.length - 1 && STAGES[i][0] < x) i++; const [a, b] = [STAGES[i - 1], STAGES[i]]; return x < a[0] ? a[1] : mix(a[1], b[1], x < 20 && a[0] === -20 ? (x < 0 ? 0 : 1) : ease(a[0], b[0], x)); };
export const lakeEdge = z => -(HALF + UPS * (TOP - z)), farEdge = z => HALF + DOWNS * (TOP - z); // where the two faces lie at a height
const bankAt = (x, y) => Math.min(crest(x) + .22 * noise(x / 5, y / 5, 6) + .9 * Math.max(0, noise(x / 8, y / 6, 12) - .25) * ease(0, 5, Math.min(y - lakeEdge(crest(x)), farEdge(crest(x)) - y)), y < 0 ? TOP - (-y - HALF) / UPS : TOP - (y - HALF) / DOWNS);
// the ways up for those who carry, [x, y, z], and the way down to the lake side through the gap
export const RAMP = [[-32, 51, 2.0], [-44, 47.5, 3.4], [-118, 22.5, 18.8], [-128, 14, 20.0]], RAMP2 = [[34, 53, 1.4], [46, 49, 2.6], [112, 31, 12.9], [122, 22, 13.1]];
export const PITS = [[92, 118, 44, 26, 4.2], [-84, 128, 38, 24, 3.6], [120, -112, 46, 26, 3.4]]; // where the earth is dug: middle, half sizes, depth
export const STREAM = curve([[120, -1300], [60, -900], [95, -600], [40, -360], [34, -200], [22, -110], [14, -60], [8, -20], [3, 15], [5, 48], [-4, 84], [8, 130], [4, 190], [-30, 300], [-20, 460], [-90, 700], [-60, 1000], [-160, 1290]], 9);
export const level = y => mix(mix(4.6, 9.5, ease(-120, -1200, y)), mix(-1.6, -9, ease(130, 1290, y)), ease(-130, 130, y)) ; // of the water; what is left of the lake stands in a hollow up the valley
export const RUN = STREAM.map(([x, y]) => [x, y, 2.4 + .7 * noise(x / 30, y / 30, 2) + (Math.abs(y) < 45 ? .5 : 0) + 17 * Math.exp(-(((y + 430) / 95) ** 2)), level(y)]);
export const gapEdge = (s, y) => s * (GAP + 2.6 * noise(y / 9, s * 3, 1) + 1.1 * noise(y / 3.1, s, 5)); // the torn sides, x at a given y
// pools that stay where the lake was: [x, y, half sizes, water]
export const PUDDLES = [[-22, -104, 9, 5], [47, -92, 7, 4], [76, -118, 10, 5], [-34, -142, 7, 6], [52, -150, 12, 7], [-8, -136, 5, 4]].map(p => [...p, 0]);
const hollow = (x, y) => { let d = 0; for (const [a, b, u, v] of PUDDLES) { const e = Math.hypot((x - a) / u, (y - b) / v) + .16 * noise(x / 3, y / 3, a); if (e < 1.5) d = Math.max(d, .38 * ease(1.5, .55, e)); } return d; };
export function ground(x, y) {
  let h = natural(x, y); const far = Math.hypot(x, y);
  if (far < 1500) { const q = toLine(RUN, x, y), w = q.v[0], l = q.v[1]; if (q.d < 60) { const shore = Math.max(l + .35, Math.min(h, l + 4)); h = mix(Math.min(h, shore + (q.d - w) * .05), h, ease(24, 60, q.d)); if (q.d < w + 3) h = mix(l - .45, Math.max(h, l + .2), ease(w * .5, w + 3, q.d)); } }
  h -= hollow(x, y);
  for (const [a, b, u, v, d] of PITS) { const e = Math.max(Math.abs(x - a) / u, Math.abs(y - b) / v) + .10 * noise(x / 9, y / 9, a); if (e < 1.15) { const t = clamp((1.1 - e) / .55) * 3, s = Math.floor(t) + ease(.72, 1, t - Math.floor(t)); h -= d * s / 3; } } // dug in steps
  if (Math.abs(x) < 640 && Math.abs(y) < 60) {
    const inGap = Math.abs(x) < Math.abs(gapEdge(Math.sign(x) || 1, y)) + 1.2; if (!inGap) h = Math.max(h, bankAt(x, y) - (y < -2 ? .75 * ease(.3, 1.9, crest(x) - bankAt(x, y)) : 0)); // the stones of the facing lie on it
    else if (Math.abs(x) > 24) h += 1.5 * ease(24, 40, Math.abs(x)) * (1 - ease(26, 44, Math.abs(y))) * (.6 + .5 * noise(x / 4, y / 4, 7)); // earth fallen from the sides
  }
  for (const R of [RAMP, RAMP2]) { const q = toLine(R, x, y); if (q.d < 16) h = Math.max(h, q.v[0] + .05 * noise(x / 2, y / 2, 3) - Math.max(0, q.d - 2.9) * .85); }
  return h;
}

for (const p of PUDDLES) p[4] = Math.min(...Array.from({ length: 24 }, (_, i) => ground(p[0] + Math.cos(i / 3.82) * p[2] * 1.0, p[1] + Math.sin(i / 3.82) * p[3] * 1.0))) + .02;
