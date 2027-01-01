// The bank across the valley: packed earth between two hills, faced with red stone, and the gap where the water went through.
// 91 feet high, 130 feet thick, more than half a mile long and faced with red stone: Archaeology, 2009. Everything finer is ours (place.json).
import { Geo, random } from '../lib.mjs';
import { rough } from '../shushtar/shapes.mjs';
import { cut } from '../shushtar/stones.mjs';
import { clamp, crest, curve, ease, gapEdge, lakeEdge, mix, noise, toLine, TOP, UPS } from './land.mjs';

export const TONES = ['red', 'redpale', 'reddark'], RISE = .56;
// Stones of the facing: a rough block each, its face dressed a little, its tail left as it broke.
const block = (k, l) => () => { const g = new Geo(), q = random(70 + k); cut(g, [[-l / 2, 0], [l / 2, 0], [l / 2, RISE], [-l / 2, RISE]], -.06, .92, (u, z, d) => [u, d, z], { rnd: q, off: .045, gap: .012, boss: .05, true_: .05, both: false }); return g; };
const plainBlock = l => () => new Geo().box(-l / 2 + .02, l / 2 - .02, -.04, .9, 0, RISE - .01);
const LONG = [1.28, .98, 1.55, .80, 1.12, 1.40];
// How high the facing has been laid at x: it lags behind the earth and ends in steps towards the gap.
export const faced = x => { const a = Math.abs(x); if (a < 41) return 0; if (x < 0) return Math.min(crest(x) - .4, 5 + (a - 41) * .36 + 1.2 * Math.round(2 * noise(x / 7, 3, 1))); return Math.min(crest(x) - 1, 5 + Math.max(0, a - 58) * .16 + 1.2 * Math.round(1.5 * noise(x / 11, 8, 1))); };
export const SLUICE = -112;
export function facing(S, L) {
  const rnd = random(1520), near = [-176, -41]; let n = 0;
  for (let j = 0; ; j++) { const z = 3.6 + j * RISE; if (z > TOP) break; const y = lakeEdge(z) - .05; for (let x = near[0] + rnd(); x < near[1];) { const k = Math.floor(rnd() * 6), l = LONG[k], m = x + l / 2; x += l + .015; if (z + RISE > faced(m) || L.natural(m, y) > z + RISE || (Math.abs(m - SLUICE) < 4.4 && z < 12)) continue; n++; S.put('facing', TONES[rnd() < .5 ? 0 : rnd() < .55 ? 1 : 2], 'face' + k, block(k, l), { x: m, y: y + .06 * (rnd() - .5), z: z + .012 * (rnd() - .5), rot: .035 * (rnd() - .5) }, plainBlock(l), 46); } }
  // further off: the same steps, in lengths of a few metres
  for (const [a, b] of [[-560, near[0]], [41, 540]]) { const g = new Geo(), N = Math.round((b - a) / 7); for (let i = 0; i < N; i++) { const x0 = mix(a, b, i / N), x1 = mix(a, b, (i + 1) / N), top = faced((x0 + x1) / 2); for (let j = 0; ; j++) { const z = 3.6 + j * RISE; if (z + RISE > top) break; const y = lakeEdge(z) + .10 * (rnd() - .5); if (L.natural(x0, y) > z + RISE && L.natural(x1, y) > z + RISE) continue; g.quad([x0, y, z], [x1, y, z], [x1, y, z + RISE], [x0, y, z + RISE]); g.quad([x0, y, z + RISE], [x1, y, z + RISE], [x1, y + UPS * RISE + .2, z + RISE], [x0, y + UPS * RISE + .2, z + RISE]); } } S.mesh('facing', 'redwall').add(g); }
  return n;
}

// The torn sides of the gap: one sees how the bank was made, basket by basket, in thin layers of different earth.
export function torn(S, L) {
  const LAYER = .23, H = (i, k = 0) => { const q = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return q - Math.floor(q); }, EARTH = ['torna', 'tornb', 'tornc', 'tornd'];
  for (const s of [-1, 1]) { const C = []; let run = 0; for (let y = -44; y <= 52; y += .62) C.push([gapEdge(s, y), y, run += .62]);
    const top = y => Math.max(Math.min(crest(s * 46) + .1, y < 0 ? TOP - (-y - 6) / UPS : TOP - (y - 6) / 1.5), L.at(gapEdge(s, y) - s * 2, y) - .3), K = s * 31; // below: soft earth gullied by rain, each day's layer a little harder or softer than the next, here and there a bite
    const out = (y, z, i, t) => { const k = Math.max(0, (t - z) / 20), bite = Math.max(0, noise(y / 7 + K, z / 5, 4) - .30) * 2.2; return 1.9 * noise(y / 15, z / 11, K) + .55 * noise(y / 3.4, z / 4.5, K) - .55 * Math.max(0, 1 - 3.2 * Math.abs(noise(y / 2.6 + .05 * z, 7, K))) * (.4 + k) + .26 * (H(i, s) - .5) * (.6 + .8 * H(Math.floor(y / 3.1 + H(i) * 5), i)) + .10 * noise(y / .8, z / .5, K) - bite + .10 * (t - z); };
    const seam = (y, i) => i * LAYER + .30 * noise(y / 13, i / 9, K) + .07 * noise(y / 2.2, i, K) - 3, E = EARTH.map(() => new Geo()), cap = new Geo(), P = (c, i, z, t) => { const o = -s * out(c[1], z, i, t); return [c[0] + o, c[1], z]; };
    for (let j = 0; j + 1 < C.length; j++) { const a = C[j], b = C[j + 1], ta = top(a[1]), tb = top(b[1]), m = (ta + tb) / 2, fa = L.at(a[0] - s * 2.5, a[1]) - .6; const q = (g, p0, p1, p2, p3) => s > 0 ? g.quad(p1, p0, p3, p2) : g.quad(p0, p1, p2, p3);
      for (let i = 0; i < 150; i++) { const za = Math.min(seam(a[1], i), ta), zb = Math.min(seam(b[1], i), tb), wa = Math.min(seam(a[1], i + 1), ta), wb = Math.min(seam(b[1], i + 1), tb); if (wa < fa || (wa - za < .004 && wb - zb < .004)) continue; const g = E[Math.floor(H(i, 9) * 1.3 + (i % 3))]; q(g, P(a, i, za, ta), P(b, i, zb, tb), P(b, i, wb, tb), P(a, i, wa, ta)); if (wa < ta - .004 || wb < tb - .004) q(g, P(a, i, wa, ta), P(b, i, wb, tb), P(b, i + 1, wb, tb), P(a, i + 1, wa, ta)); }
      const N = 40, back = (c, t, d) => [c[0] + s * d, c[1], d > 3 ? t - .3 : t + .03 * noise(c[1], d, 3)], e0 = P(a, N, ta, ta), e1 = P(b, N, tb, tb); void m; for (const [u, v] of [[0, 1.6], [1.6, 4.6]]) q(cap, u ? back(a, ta, u) : e0, u ? back(b, tb, u) : e1, back(b, tb, v), back(a, ta, v)); }
    E.forEach((g, i) => S.mesh('gap', EARTH[i]).add(g)); S.mesh('gap', 'crust').add(cap); }
  // whole pieces of the bank that slid down, still showing their layers
  { const q = random(41); for (const [x, y, w, d, h, rot, tilt] of [[-35.5, 12, 4.2, 3.2, 3.4, .4, .32], [-34.5, -9, 5.4, 3.0, 2.7, 1.5, -.28], [31.5, 24, 5.0, 3.6, 3.6, 2.2, .36], [30, -4, 4.4, 3.4, 2.5, .9, -.34], [33.5, -24, 3.8, 3.0, 3.0, 2.9, .30], [24, 9, 2.6, 2.0, 1.5, .2, .42]]) { const G = EARTH.map(() => new Geo()), n = Math.round(h / LAYER); for (let i = 0; i < n; i++) { const k = 1 - .30 * Math.abs(i / n - .35) - .08 * q(), N = 22, ring = (z, j) => { const a = j / N * 6.283, c = Math.cos(a), e = Math.sin(a), m = (Math.abs(c) ** 4 + Math.abs(e) ** 4) ** -.25, r = k * m * (1 + .13 * noise(c * 2, e * 2 + z * .7, x)) + .0; return [c * w / 2 * r, e * d / 2 * r, z]; }, g = G[Math.floor(H(i, 9) * 1.3 + (i % 3))]; for (let j = 0; j < N; j++) { const z = i * LAYER - .8, a = ring(z, j), b = ring(z, j + 1), c = ring(z + LAYER, j + 1), e = ring(z + LAYER, j); g.quad(a, b, c, e); g.quad(e, c, [0, 0, z + LAYER], [0, 0, z + LAYER]); } } const c = Math.cos(tilt), t = Math.sin(tilt); G.forEach((g, i) => { for (const A of [g.p, g.n]) for (let j = 0; j < A.length; j += 3) { const X = A[j], Z = A[j + 1]; A[j] = X * c - Z * t; A[j + 1] = X * t + Z * c; } S.mesh('gap', EARTH[i]).add(g, { x, y, z: L.at(x, y), rot }); }); S.post(x, y, Math.max(w, d) * .5, L.at(x, y) - 1, L.at(x, y) + 2); } }
  // what came down: clods, and blocks of the facing that the water carried out below the gap
  const rnd = random(77), clod = k => () => rough(new Geo().box(-.5, .5, -.4, .4, -.25, .45), { step: .30, amp: .17, wave: .55 + .1 * k });
  for (let i = 0; i < 420; i++) { const s = rnd() < .5 ? -1 : 1, y = -34 + 76 * rnd(), x = gapEdge(s, y) - s * (1 + 9 * rnd() ** 2), k = i % 3; if (toLine([[-25, 44], [-25, 24], [-27, -40]], x, y).d < 2.6) continue; S.put('gap', 'clod', 'clod' + k, clod(k), { x, y, z: L.at(x, y) - .05, rot: rnd() * 6.3, s: .25 + 1.0 * rnd() ** 2.4 }, () => new Geo().box(-.5, .5, -.4, .4, -.25, .45), 40); }
  for (let i = 0; i < 330; i++) { const t = rnd() ** 1.3, y = -6 + 130 * t, x = 4 + (rnd() - .5) * (34 + 50 * t), k = Math.floor(rnd() * 6), w = toLine([[-25, 30], [-25, 24], [-24, -40]], x, y).d; if (w < 2.8 || toLine([[-32, 51], [-25, 40]], x, y).d < 3.5 || (Math.abs(x) > 22 && Math.abs(y - 51) < 7)) continue; const big = .55 + .7 * rnd(); S.put('gap', TONES[i % 3], 'face' + k + 'l', () => { const g = new Geo(); cut(g, [[-LONG[k] / 2, -RISE / 2], [LONG[k] / 2, -RISE / 2], [LONG[k] / 2, RISE / 2], [-LONG[k] / 2, RISE / 2]], -.42, .42, (u, z, d) => [u, d, z], { rnd: random(170 + k), off: .06, boss: .05, true_: .07, both: true }); return g; }, { x, y, z: L.at(x, y) + .10 * big, rot: rnd() * 6.3, tilt: .5 * (rnd() - .5), s: big }, plainBlock(LONG[k]), 42); if (big > .8) S.post(x, y, .5, L.at(x, y) - 1, L.at(x, y) + .8); }
}
// The land where a visitor meets it: the slopes of the facing cannot be walked, the torn sides neither.
export function walls(S) { const b = S.nav.bars ||= []; for (const s of [-1, 1]) { let p = null; for (let y = -40; y <= 46; y += 4) { const q = [gapEdge(s, y) + s * .2, y]; if (p) b.push({ l: [...p, ...q, 1.5], z: -2, h: 17 }); p = q; } } }
void clamp; void curve; void ease;
