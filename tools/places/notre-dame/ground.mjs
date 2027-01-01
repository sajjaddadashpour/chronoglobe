// What lies under the feet. The streets paved by order of King Philip Augustus from about 1186: great slabs of sandstone on the square and on the way to the
// bridges, with a gutter in the middle; and the trodden mud of the building yard, with the ruts of the carts, planks, puddles and straw. That the main ways of
// Paris were paved, and with large square stones, is recorded; which ones lay here, and every rut, is ours (place.json).
import { Geo, random } from '../lib.mjs';
import { board, noise } from '../plain.mjs';
import { CITE, clamp, ease, mix, near, sd } from './land.mjs';
import { STREETS } from './town.mjs';
import { Kit, once } from './works.mjs';

export const materials = { pavers: { colour: 'd9d4c9', surface: 'mudbrick', rough: .82, bump: 1.2 }, mud: { colour: 'a3917b', surface: 'earth', rough: .86, bump: 1.6 }, puddle: { colour: '5d5c50', surface: 'polished', rough: .05 } };
const SQUARE = [[-109.6, -23.6], [-66.9, -23.6], [-66.9, 21.4], [-109.6, 21.4]];
export function paving(S, land) {
  const lines = STREETS.slice(0, S.phase === 'mother' ? 5 : 2).map(([l, w]) => [l, w / 2]), c = 1.0, g = new Geo(), V = new Map(), X0 = -240, Y0 = -66, nx = 176, ny = 270;
  const far = (x, y) => { let d = sd(SQUARE, x, y), t = 9; for (const [l, w] of lines) { const q = near(l, x, y).d; d = Math.min(d, q - w); if (q < t) t = q; } return [d, t]; };
  const D = new Map(), of = (i, j) => { const k = i * 1000 + j; if (!D.has(k)) D.set(k, far(X0 + i * c, Y0 + j * c)); return D.get(k); };
  const high = (i, j) => { const x = X0 + i * c, y = Y0 + j * c, [d, t] = of(i, j), e = d + .5 * noise(x / 2.3, y / 2.3, 3); return land.at(x, y) + .045 + .015 * noise(x / 1.9, y / 1.9, 9) - .30 * ease(-.7, .5, e) - (sd(SQUARE, x, y) > 1 ? .07 * (1 - ease(0, 1.1, t)) : 0); };
  const vert = (i, j) => { const k = i * 1000 + j; if (!V.has(k)) { const dx = (high(i + 1, j) - high(i - 1, j)) / (2 * c), dy = (high(i, j + 1) - high(i, j - 1)) / (2 * c), l = Math.hypot(dx, dy, 1); V.set(k, g.vert(X0 + i * c, Y0 + j * c, high(i, j), -dx / l, -dy / l, 1 / l)); } return V.get(k); };
  for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) { if (Math.min(of(i, j)[0], of(i + 1, j)[0], of(i, j + 1)[0], of(i + 1, j + 1)[0]) > .4) continue; if (sd(CITE, X0 + i * c, Y0 + j * c) > -3) continue; const a = vert(i, j), b = vert(i + 1, j), d = vert(i + 1, j + 1), e = vert(i, j + 1); (i + j) % 2 ? g.i.push(a, b, d, a, d, e) : g.i.push(a, b, e, b, d, e); }
  S.mesh('paving', 'pavers').add(g); S.lift = (x, y) => { const [d, t] = far(x, y); return d > -.4 ? 0 : .042 - (sd(SQUARE, x, y) > 1 ? .07 * (1 - ease(0, 1.1, t)) : 0); };
}
// A cart way through mud: two ruts, a trodden back between them, soft shoulders that sink into the ground on both sides.
export function ruts(K, land, P, { wide = 1.55, deep = .07, seed = 1, lift = .045 } = {}) {
  const L = [0]; for (let i = 1; i < P.length; i++) L.push(L[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); const T = L[L.length - 1], n = Math.round(T / .55), U = [-1, -.82, -.62, -.52, -.42, -.32, -.18, 0, .18, .32, .42, .52, .62, .82, 1];
  const mid = s => { let i = 1; while (i < P.length - 1 && L[i] < s) i++; const t = clamp((s - L[i - 1]) / (L[i] - L[i - 1])); const a = P[Math.max(0, i - 2)], b = P[i - 1], c = P[i], d = P[Math.min(P.length - 1, i + 1)], h = k => .5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3); return [h(0), h(1)]; };
  const at = (u, v) => { const s = u * T, p = mid(s), q = mid(Math.min(T, s + .2)), o = mid(Math.max(0, s - .2)), l = Math.hypot(q[0] - o[0], q[1] - o[1]) || 1, w = U[Math.round(v * 14)], x = p[0] - (q[1] - o[1]) / l * w * wide, y = p[1] + (q[0] - o[0]) / l * w * wide, a = Math.abs(w), rut = Math.exp(-(((a - .42 - .03 * noise(s / 3, seed)) / .10) ** 2)), ends = ease(0, 2, s) * ease(0, 2, T - s); return [x, y, land.at(x, y) + (lift - deep * 1.35 * rut * (1 + .5 * noise(s / 1.7, w * 3, seed)) + .035 * Math.exp(-(((a - .60) / .07) ** 2)) + .02 * noise(x * 1.7, y * 1.7, seed)) * ends - .16 * ease(.72, 1, a) - .1 * (1 - ends)]; };
  K.g('mud').sheet(n, 14, at); return { at, T };
}
const puddle = (K, land, x, y, r, rot, seed) => K.g('puddle').add(new Geo().sheet(18, 1, (u, v) => { const a = u * Math.PI * 2, q = v ? .001 : r * (1 + .28 * noise(Math.cos(a) * 1.6 + seed, Math.sin(a) * 1.6)); return [Math.cos(a) * q, Math.sin(a) * q * .5, 0]; }), { x, y, z: land.at(x, y) + .034, rot });
export function yardGround(S, land) {
  const K = new Kit(), rnd = random(415);
  const W = [[[-23.0, -68], [-22.8, -61], [-18.5, -52], [-12.6, -44.6], [-7.6, -40], [-6.8, -36], [-9.4, -33.4]], [[-18.5, -52], [-26, -49], [-38, -48.2], [-50, -46], [-58, -40], [-61.5, -34], [-63, -29.5]], [[-12.6, -44.6], [-15, -39.8], [-20.6, -36.4], [-30, -35.6], [-42, -35.4], [-52, -36.2], [-60, -36]]]; const R = W.map((p, i) => ruts(K, land, p, { seed: i + 3, lift: .05 + .012 * i }));
  for (const [i, u, r] of [[0, .22, .75], [0, .55, .55], [0, .8, .5], [1, .25, .9], [1, .62, .6], [2, .30, .6], [2, .66, .85]]) { const p = R[i].at(u, 4 / 14), q = R[i].at(Math.min(1, u + .02), 4 / 14); puddle(K, land, p[0], p[1], r, Math.atan2(q[1] - p[1], q[0] - p[0]), i * 7 + u * 9); }
  // planks laid over the worst of it, from the lodge to the crane, and straw trodden in
  for (const [a, b, n] of [[[-26.6, -36.7], [-19.6, -32.3], 3], [[-6.6, -34.6], [-3.4, -31.4], 2], [[-24.4, -63.6], [-24.0, -57.4], 2]]) { const l = Math.hypot(b[0] - a[0], b[1] - a[1]), rot = Math.atan2(b[1] - a[1], b[0] - a[0]), m = Math.max(1, Math.round(l / 3.2)); for (let k = 0; k < m; k++) for (let i = 0; i < n; i++) { const t = (k + .5) / m, x = mix(a[0], b[0], t), y = mix(a[1], b[1], t), o = (i - (n - 1) / 2) * .33 + .05 * (rnd() - .5); K.g(i % 2 ? 'oldoak' : 'newoak').add(board(-l / m / 2 - .12 + .15 * rnd(), l / m / 2 + .1 * rnd(), -.14, .14, 0, .045, k * 5 + i + a[0], .012), { x: x - Math.sin(rot) * o, y: y + Math.cos(rot) * o, z: land.at(x, y) + .07 + .012 * (k % 2), rot: rot + .03 * (rnd() - .5) }); } }
  for (const [x, y, r, n] of [[-20.5, -45.8, 2.4, 80], [-45, -38.2, 2.2, 60], [-6, -45, 2.0, 60], [-14.6, -34.4, 1.6, 50], [-52, -51, 2.6, 70]]) for (let i = 0; i < n; i++) { const a = rnd() * 6.3, q = r * Math.sqrt(rnd()), X = x + Math.cos(a) * q, Y = y + Math.sin(a) * q, t = rnd() * 3.2, l = .08 + .14 * rnd(), z = land.at(X, Y) + .035 + .02 * rnd(); K.g('strawbed').bar([[X - Math.cos(t) * l, Y - Math.sin(t) * l, z], [X + Math.cos(t) * l, Y + Math.sin(t) * l, z + .01]], .004, 3); }
  once(S, 'yard', K);
}
