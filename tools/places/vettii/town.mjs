// The houses round the house, from city.json: our own coarse drawing of the real blocks, measured on the city map (city.py).
// Close to the house they get doors, windows and red-painted fronts; which ones, and how high every house was, is a guess.
// afar.mjs draws the rest of the town from the same list, for the flight from above.
import { readFileSync } from 'node:fs';
import { Geo, carve } from '../lib.mjs';
export const city = JSON.parse(readFileSync(new URL('./city.json', import.meta.url)));
const hash = (x, y, k = 0) => { const v = Math.sin(x * 12.9898 + y * 78.233 + k * 37.719) * 43758.5453; return v - Math.floor(v); };
// what can be seen from the ground: the blocks along the streets that meet at the house
export const near = (x, y) => (x > -62 && x < 52 && y > -62 && y < 60) || (Math.abs(x - 12) < 34 && y > -108 && y < 128) || (Math.abs(x + 25) < 32 && y > -108 && y < 128) || (Math.abs(y + 21) < 26 && Math.abs(x) < 112);
export const inTown = (x, y) => { let on = false; const w = city.wall; for (let i = 0, j = w.length - 1; i < w.length; j = i++) if (w[i][1] > y !== w[j][1] > y && x < (w[j][0] - w[i][0]) * (y - w[i][1]) / (w[j][1] - w[i][1]) + w[i][0]) on = !on; return on; };
const FREE = [[10.2, 14.6, -130, 140], [-27.4, -22.8, -130, 140], [-140, 140, -23.6, -19.2], [-22.8, 10.2, -19.3, 13.65], [-22.8, -.1, 13.6, 18.85]]; // the streets as plan.mjs has them, and the house

// which plaster and which tiles: the same for all of one house, more or less
export const dress = (x, y, t, ruin) => { const k = hash(Math.round(x / 14), Math.round(y / 14), Math.round(t * 9)); return [ruin ? 'rubble' : k > .62 ? 'wallb' : 'townwall', k < .3 ? 'tile' : k < .68 ? 'tileb' : 'tilec']; };

// Sides of a piece that lean against a neighbour at least as high, as bits (south, east, north, west): nobody can see those walls.
const cells = new Map(), into = (x, y) => Math.floor(x / 25) + '|' + Math.floor(y / 25);
for (const h of city.houses) for (const i of [-1, 0, 1]) for (const j of [-1, 0, 1]) { const k = into(h[0] + i * 25, h[1] + j * 25); if (!cells.has(k)) cells.set(k, []); cells.get(k).push(h); }
export const shut = me => { const [x, y, w, d, t, h] = me, c = Math.cos(t), s = Math.sin(t); let bits = 0; [[0, -1], [1, 0], [0, 1], [-1, 0]].forEach(([p, q], i) => { const all = [-.42, -.15, .15, .42].every(e => { const u = p * (w / 2 + .7) + (p ? 0 : e * w), v = q * (d / 2 + .7) + (q ? 0 : e * d), X = x + u * c - v * s, Y = y + u * s + v * c; return (cells.get(into(X, Y)) || []).some(n => { if (n === me || n[5] < h - .05) return false; const a = X - n[0], b = Y - n[1], k = Math.cos(n[4]), l = Math.sin(n[4]); return Math.abs(a * k + b * l) < n[2] / 2 + .1 && Math.abs(b * k - a * l) < n[3] / 2 + .1; }); }); if (all) bits |= 1 << i; }); return bits; };

// One rectangle of a house: walls, and a tiled roof with one slope or two, or the roof of a hall that slopes inward to its opening.
export function piece(S, el, [x, y, w, d, t, h, kind, road, court], z, { mats = ['townwall', 'tile'], ruin, fine, coarse, blind = 0 } = {}) {
  const c = Math.cos(t), s = Math.sin(t), a = w / 2, b = d / 2, G = coarse ? v => Math.round(v * 16) / 16 : v => v, P = (u, v, k) => [G(x + u * c - v * s), G(y + u * s + v * c), G(z + k)], W = S.mesh(el, mats[0]), foot = -1.6;
  const wall = (p, q, k0, k1) => W.quad(P(...p, k0), P(...q, k0), P(...q, k1), P(...p, k1)), C = [[-a, -b], [a, -b], [a, b], [-a, b]];
  if (ruin) { // walls without a roof, broken at different heights
    const T = .22, block = (u0, u1, v0, v1, k) => { const Q = [[u0, v0], [u1, v0], [u1, v1], [u0, v1]]; Q.forEach((p, i) => { const q = Q[(i + 1) % 4]; if (!coarse || Math.hypot(p[0] - q[0], p[1] - q[1]) > 1) wall(p, q, foot, k); }); W.quad(...Q.map(p => P(...p, k))); };
    [[-a, a, -b - T, -b + T, 0], [-a, a, b - T, b + T, 0], [-a - T, -a + T, -b, b, 1], [a - T, a + T, -b, b, 1]].forEach(([u0, u1, v0, v1, up], i) => { const L = up ? v1 - v0 : u1 - u0, n = L > 7 ? 2 : 1, gap = L > 4 ? 1.1 : 0; for (let k = 0; k < n; k++) { const e = hash(x + i, y, k), lo = k / n, hi = (k + 1) / n - (k === 0 ? gap / L : 0), q = up ? [u0, u1, v0 + L * lo, v0 + L * hi] : [u0 + L * lo, u0 + L * hi, v0, v1]; if (e > .12) block(...q, 1.1 + 2.3 * e); } }); return; }
  C.forEach((p, i) => { if (!(blind >> i & 1)) wall(p, C[(i + 1) % 4], foot, h); });
  const R = S.mesh(el, mats[1]), o = .28, tiles = (A, B, D, E) => { // a slope: eaves from A to B, top from E to D, with rows of round tiles when seen from close by
    R.quad(P(...A), P(...B), P(...D), P(...E)); if (!fine) return; const n = Math.max(1, Math.round(Math.hypot(B[0] - A[0], B[1] - A[1]) / .62)), m = (p, q, f) => p.map((v, i) => v + (q[i] - v) * f); for (let i = 0; i <= n; i++) { const p = m(A, B, i / n), q = m(E, D, i / n); p[2] += .04; q[2] += .04; R.bar([P(...p), P(...q)], .075, 4); } const u = (p, q) => R.quad(P(p[0], p[1], p[2] - .14), P(q[0], q[1], q[2] - .14), P(...q), P(...p)); u(A, B); };
  if (kind === 2) { const k = Math.max(1.1, Math.min(a, b) * .3), up = h + (Math.min(a, b) - k) * .36, low = h, Q = C.map(([u, v]) => [Math.sign(u) * k, Math.sign(v) * k, low]), top = C.map(([u, v]) => [u + Math.sign(u) * .1, v + Math.sign(v) * .1, up]);
    C.forEach((p, i) => wall(p, C[(i + 1) % 4], h, up)); for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; tiles(Q[j], Q[i], top[i], top[j]); const D = S.mesh(el, 'dark'); D.quad(P(...Q[i].slice(0, 2), low), P(...Q[j].slice(0, 2), low), P(...Q[j].slice(0, 2), low - 2.4), P(...Q[i].slice(0, 2), low - 2.4)); } S.mesh(el, 'dark').quad(...Q.map(q => P(q[0], q[1], low - 2.4))); return; }
  const long = w >= d, L = long ? a : b, B = long ? b : a, E = (l, m, k) => long ? [l, m, k] : [-m, l, k], tri = (l, pts) => { const q = pts.map(([m, k]) => P(...E(l, m, k))); if (l < 0) q.reverse(); W.tri(...q); };
  if (Math.min(w, d) > 4.6) { const up = h + B * .42, l = L + .12; tiles(E(-l, -B - o, h - o * .42), E(l, -B - o, h - o * .42), E(l, 0, up), E(-l, 0, up)); tiles(E(l, B + o, h - o * .42), E(-l, B + o, h - o * .42), E(-l, 0, up), E(l, 0, up)); for (const e of [-L, L]) tri(e, [[-B, h], [B, h], [0, up]]); }
  else { const lo = long ? 8 : 1, hi = long ? 2 : 4, f = (court & lo) ? 1 : (court & hi) ? -1 : (road & lo) ? 1 : (road & hi) ? -1 : hash(x, y) < .5 ? 1 : -1, up = h + 2 * B * .34, l = L + .1; // one slope: water runs into the court, or onto the street
    const p = E(-l * f, -(B + o) * f, h - o * .34), q = E(l * f, -(B + o) * f, h - o * .34); tiles(p, q, E(l * f, B * f, up), E(-l * f, B * f, up)); for (const e of [-L, L]) tri(e, f > 0 ? [[-B, h], [B, h], [B, up]] : [[-B, h], [B, h], [-B, up]]); { const m = B * f, A = P(...E(-L, m, h)), D = P(...E(L, m, h)), D1 = P(...E(L, m, up)), A1 = P(...E(-L, m, up)); f > 0 ? W.quad(D, A, A1, D1) : W.quad(A, D, D1, A1); } }
}

export function town(S, { ruin, at }) {
  const el = 'town';
  for (const q of city.houses) {
    let [x, y, w, d, t, h, kind, road, court, guess] = q; if (!near(x, y) || (ruin && guess)) continue;
    if (x > -23 && x < 10.2 && y > 13) h = Math.min(h, kind === 2 ? 4.3 : 4.6); // low on this side of the street, so that Vesuvius shows above them from the front door
    if (Math.abs(t) < .06) t = 0; else if (Math.abs(Math.abs(t) - Math.PI / 2) < .06) { t = 0; [w, d] = [d, w]; }
    let b = [x - w / 2, x + w / 2, y - d / 2, y + d / 2]; if (!t) for (const f of FREE) { if (b[1] <= f[0] || b[0] >= f[1] || b[3] <= f[2] || b[2] >= f[3]) continue; const cut = [[f[0] - b[0], 1, f[0]], [b[1] - f[1], 0, f[1]], [f[2] - b[2], 3, f[2]], [b[3] - f[3], 2, f[3]]].sort((p, r) => r[0] - p[0])[0]; b[cut[1]] = cut[2]; if (cut[0] < 1) b = null; if (!b) break; }
    if (!b || b[1] - b[0] < 1 || b[3] - b[2] < 1) continue; if (!t) { x = (b[0] + b[1]) / 2; y = (b[2] + b[3]) / 2; w = b[1] - b[0]; d = b[3] - b[2]; if (kind === 2 && Math.min(w, d) < 5) kind = 1; }
    const close = Math.hypot(x + 6, y) < 125, z = close ? -.45 : at(x, y) + .1;
    piece(S, el, [x, y, w, d, t, h, kind, road, court], z, { mats: dress(x, y, t, ruin), ruin, fine: Math.hypot(x + 6, y) < 95 });
    if (Math.abs(x) < 64 && Math.abs(y) < 64) S.solid(x - w / 2, x + w / 2, y - d / 2, y + d / 2, -2, 6);
    if (ruin || kind === 2) continue;
    // fronts on a street: red below, doors, shop openings and small high windows
    const sides = [[1, w / 2, 0, 0, d], [2, 0, d / 2, Math.PI / 2, w], [4, -w / 2, 0, Math.PI, d], [8, 0, -d / 2, -Math.PI / 2, w]]; // turned so that x looks out
    for (const [bit, u, v, r, L] of sides) { if (!(road & bit) || L < 1.6) continue; const k = hash(x, y, bit), shop = k > .62 && L > 4, open = shop ? 2.7 : 1.3, m = (hash(y, x, bit) - .5) * Math.max(0, L - open - 1.2), o = { x: x + u * Math.cos(t) - v * Math.sin(t), y: y + u * Math.sin(t) + v * Math.cos(t), z, rot: r + t }, has = shop || (k > .22 && L > 3), D = new Geo(), F = new Geo();
      const e = L / 2, hole = has ? [[-e, m - open / 2], [m + open / 2, e]] : [[-e, e]]; for (const [p, q] of hole) if (q - p > .15) F.box(-.04, .035, p, q, -1.2, 1.45); if (has) { D.box(-.04, .02, m - open / 2, m + open / 2, .05, 2.75); const J = new Geo(); for (const q of [m - open / 2 - .1, m + open / 2]) J.box(-.04, .07, q, q + .1, .05, 2.85); J.box(-.04, .09, m - open / 2 - .16, m + open / 2 + .16, 2.75, 2.93); S.mesh(el, 'wood').add(J, o); }
      for (let i = 0, n = Math.floor(L / 3.4); i < n; i++) { const p = -e + (i + .5) * L / n + .4 * (hash(x, i, bit) - .5), q = h > 6.4 ? h - 1.5 : 3.25; if (hash(i, y, bit) < .3) continue; D.box(-.04, .02, p - .24, p + .24, q, q + .62); } S.mesh(el, 'townred').add(F, o); S.mesh(el, 'dark').add(D, o); }
  }
}
