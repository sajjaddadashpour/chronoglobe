// How a Siamese building is put together: a base whose line hangs like a boat, walls that lean in a little, and steep roofs laid in steps, one over the other, with
// a gilded gable, a saw of flames along its edge and a horn on its tip. The forms follow halls of the seventeenth and eighteenth centuries that still stand; no hall at this
// temple is known to keep its old roof, so sizes that place.json does not name are ours. A building looks to -y, its ridge runs along y; z = 0 is the ground.
import { Geo } from '../lib.mjs';
import { board, pole } from '../plain.mjs';
import { bar, clamp, ease, Kit, lay, mix } from '../changan/timber.mjs';
export { bar, board, clamp, ease, Kit, lay, mix, pole };
const PI = Math.PI;
// Four corners, turned so that the face looks the way of `out`.
export const face = (g, a, b, c, d, out) => { const u = c.map((v, i) => v - a[i]), w = d.map((v, i) => v - b[i]), n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]; return n[0] * out[0] + n[1] * out[1] + n[2] * out[2] > 0 ? g.quad(a, b, c, d) : g.quad(d, c, b, a); };

// ---------- roofs ----------
// The horn on the tip of a gable, a slender bird's neck; it leans to -y. Foot at 0, height h.
export const horn = (h = 1.6) => { const P = [], R = [], n = 14; for (let i = 0; i <= n; i++) { const t = i / n; P.push([0, -h * (.10 + .34 * Math.sin(t * 2.5) * (1 - t * .25) - .16 * t * t), h * (t - .04)]); R.push(h * mix(.085, .008, t ** .8) * (1 + .5 * Math.exp(-(((t - .30) / .09) ** 2)))); } const g = bar(P, R, 8); g.add(bar([[0, -h * .30, h * .30], [0, -h * .50, h * .27], [0, -h * .60, h * .33]], [h * .05, h * .028, h * .004], 7)); return g; };
// The upturned end at the foot of a gable board: a small crest of three flames; it turns out to +x.
export const crest = (h = .9) => { const g = new Geo(); for (const [k, a] of [[1, 0], [.68, .22], [.42, .40]]) g.add(bar([[a * h * .2, 0, 0], [(.25 + a) * h * .8, 0, .25 * h * k], [(.38 + a) * h * .8, 0, .62 * h * k], [(.28 + a) * h * .8, 0, h * k]], [h * .10 * k, h * .09 * k, h * .05 * k, .004], 7)); return g; };
const tooth = s => new Geo().slab([[0, 0], [.17 * s, .02 * s], [.20 * s, .16 * s], [.10 * s, .36 * s], [.12 * s, .20 * s], [0, .13 * s]], 'x', -.035, .035);
// One length of roof from y0 to y1. prof: lines of [x, z] from the ridge out, each a slope of its own (upper first), with the next one under its edge.
// front, back: whether a gable closes that end ('gold', 'plain' or null).
export function slope(K, prof, y0, y1, { front = 'gold', back = 'plain', fine = true, tile = 'rooftile', edge = 'gilt', under = 'redwood', over = .5, course = .42, seed = 1 } = {}) {
  const T = K.g(tile), W = K.g(under), G = K.g(edge), n = Math.max(1, Math.round((y1 - y0) / 2.2));
  for (const q of [-1, 1]) prof.forEach((L, m) => {
    const [[xa, za], [xb, zb]] = L, hang = L[2] ?? .10, N = Math.hypot(xb - xa, zb - za), at = t => [mix(xa, xb, t), mix(za, zb, t) - hang * 4 * t * (1 - t) * (za - zb) * .28], rows = fine ? Math.max(2, Math.round(N / course)) : 2;
    if (fine) for (let i = 0; i < rows; i++) { const a = at(i / rows), b = at((i + 1) / rows), lift = .045; lay(T, n, 1, (u, v) => { const p = v ? b : a, z = p[1] + (v ? lift : .004) + (m || i ? 0 : 0); return [q * p[0], mix(y0, y1, u), z]; }); lay2(T, n, q, b, lift, y0, y1); }
    else lay(T, 1, 2, (u, v) => { const p = at(v); return [q * p[0], mix(y0, y1, u), p[1]]; });
    lay(W, 1, fine ? 4 : 1, (u, v) => { const p = at(v); return [q * p[0], mix(y0, y1, u), p[1] - .16]; }, true); // the boards below
    const e = at(1); face(W, [q * e[0], y0, e[1] - .16], [q * e[0], y1, e[1] - .16], [q * e[0], y1, e[1] + .045], [q * e[0], y0, e[1] + .045], [q, 0, 0]);
    // the edge at each open end: a board, gilded on a fine roof, with its saw of flames
    for (const [y, s, kind] of [[y0, -1, front], [y1, 1, back]]) { if (!kind) { const a = at(0), b = at(1); face(W, [q * a[0], y, a[1] - .16], [q * b[0], y, b[1] - .16], [q * b[0], y, b[1]], [q * a[0], y, a[1]], [0, s, 0]); continue; }
      const M = kind === 'gold' ? G : W, k = fine ? 8 : 2, w = m ? .24 : .34; for (let i = 0; i < k; i++) { const a = at(i / k), b = at((i + 1) / k), P = (p, y, z) => [q * p[0], y, p[1] + z], A = y + s * .10, B = y - s * .06; face(M, P(a, A, -w), P(b, A, -w), P(b, A, .10), P(a, A, .10), [0, s, 0]); face(M, P(a, A, .10), P(b, A, .10), P(b, B, .10), P(a, B, .10), [0, 0, 1]); face(M, P(a, A, -w), P(b, A, -w), P(b, B, -w), P(a, B, -w), [0, 0, -1]); }
      if (fine && kind === 'gold') { const teeth = Math.max(3, Math.round(N / .42)); for (let i = 1; i < teeth; i++) { const p = at(i / teeth), d = at(i / teeth + .01), a = Math.atan2(d[1] - p[1], d[0] - p[0]), g = new Geo(), t = tooth(m ? .9 : 1.15), c = Math.cos(a), z = Math.sin(a); for (let j = 0; j < t.p.length; j += 3) { const X = -t.p[j], Z = t.p[j + 1], Y = -t.p[j + 2], nx = -t.n[j], nz = t.n[j + 1]; g.vert(q * (p[0] + X * c - Z * z), y + s * .02 + Y, p[1] + .10 + X * z + Z * c, q * (nx * c - nz * z), -t.n[j + 2], nx * z + nz * c); } for (let j = 0; j < t.i.length; j += 3) q > 0 ? g.i.push(t.i[j], t.i[j + 2], t.i[j + 1]) : g.i.push(t.i[j], t.i[j + 1], t.i[j + 2]); M.add(g); }
        const f = at(1); M.add(crest(m ? .8 : 1.05), { x: q * f[0], y: y + s * .02, z: f[1] - .05, rot: q > 0 ? 0 : PI }); } }
  });
  const top = prof[0][0][1]; K.g(tile === 'attap' ? 'attap' : 'lime').add(bar([[0, y0, top + .05], [0, y1, top + .05]], tile === 'attap' ? .16 : .17, 7)); // the ridge is sealed with lime
  for (const [y, s, kind] of [[y0, -1, front], [y1, 1, back]]) if (kind) { const [[, za], [xb, zb]] = prof[0], Y = y - s * .25, P = []; for (let i = 0; i <= 6; i++) { const t = i / 6; P.push([mix(0, xb, t) * .97, mix(za, zb, t) - (prof[0][2] ?? .10) * 4 * t * (1 - t) * (za - zb) * .28 - .2]); } const M = K.g(kind === 'gold' ? 'stencilgold' : under); for (const q of [-1, 1]) for (let i = 0; i < 6; i++) face(M, [q * P[i][0], Y, zb - .25], [q * P[i + 1][0], Y, zb - .25], [q * P[i + 1][0], Y, P[i + 1][1]], [q * P[i][0], Y, P[i][1]], [0, s, 0]); if (kind === 'gold' && fine) K.g(edge).add(horn(1.1 + .07 * xb), { y: y + s * .02, z: za + .06, rot: s > 0 ? PI : 0 }); }
  void seed; return K;
}
const lay2 = (T, n, q, b, lift, y0, y1) => { for (let i = 0; i < n; i++) { const a = mix(y0, y1, i / n), c = mix(y0, y1, (i + 1) / n); face(T, [q * b[0], a, b[1]], [q * b[0], c, b[1]], [q * b[0], c, b[1] + lift], [q * b[0], a, b[1] + lift], [q, 0, -.1]); } }; // the thickness of one row of tiles

// ---------- base and walls ----------
// A base with mouldings round a rectangle. prof: [out, z] from the ground up; sag: how far its long sides hang in the middle, like a boat.
export function base(g, X, Y, prof, { sag = 0, n = 10 } = {}) {
  const S = [[[-X, -Y], [X, -Y], [0, -1]], [[X, -Y], [X, Y], [1, 0]], [[X, Y], [-X, Y], [0, 1]], [[-X, Y], [-X, -Y], [-1, 0]]];
  for (const [a, b, o] of S) { const long = o[0] !== 0, m = long ? n : 2; for (let k = 0; k + 1 < prof.length; k++) for (let i = 0; i < m; i++) { const P = (t, [e, z]) => { const x = mix(a[0] + (o[0] || Math.sign(a[0])) * e, b[0] + (o[0] || Math.sign(b[0])) * e, t), y = mix(a[1] + (o[1] || Math.sign(a[1])) * e, b[1] + (o[1] || Math.sign(b[1])) * e, t), d = clamp(z / (prof.at(-1)[1] || 1)); return [x, y, z - sag * d * (1 - (y / Y) ** 2) * (Math.abs(y) < Y ? 1 : 0)]; }, t0 = i / m, t1 = (i + 1) / m, dz = prof[k + 1][1] - prof[k][1], de = prof[k + 1][0] - prof[k][0]; face(g, P(t0, prof[k]), P(t1, prof[k]), P(t1, prof[k + 1]), P(t0, prof[k + 1]), [o[0] * (dz + 1e-3), o[1] * (dz + 1e-3), -de]); } }
  return g;
}
export const LOTUS = (h, e = .5) => [[e, -.5], [e, .14 * h], [e * .8, .18 * h], [e * .45, .30 * h], [e * .15, .36 * h], [e * .15, .58 * h], [e * .45, .66 * h], [e * .8, .76 * h], [e, .84 * h], [e, h], [0, h]];
// A capital of long lotus petals on a pilaster or column; foot at 0, radius r, height h.
export const capital = (r, h, n = 16) => { const g = new Geo().lathe([[r * 1.02, 0], [r * 1.16, .03 * h], [r * 1.02, .07 * h], [r * 1.0, .1 * h]], 20); for (let i = 0; i < n; i++) { const a = i / n * 2 * PI, w = 2 * PI * r / n * .62; for (const s of [0, 1]) { const b = a + s * PI / n, c = Math.cos(b), d = Math.sin(b), R = z => r * (1.0 + (s ? .05 : .12) + .34 * (z / h) ** 2.4); g.sheet(2, 5, (u, v) => { const z = h * (.08 + .92 * v), k = w * Math.sin(PI * Math.min(1, .28 + v * .72)) ** .8 * (u * 2 - 1) * (1 + v * .3), o = R(z) + .035 * r * (1 - (u * 2 - 1) ** 2); return [c * o - d * k, d * o + c * k, z]; }); } } return g; };
// A door or window in its stepped frame under a pointed crown, before a wall whose outside is y = 0: opening w by h. leaf: how far its two wings stand open.
export function opening(K, x, z, w, h, { y = 0, rot = 0, leaf = 1.9, crown = true, gold = 'gilt', door = 'stencil' } = {}) {
  const k = new Kit(), F = k.g('stucco'), L = k.g('darkroom'); for (const [o, d] of [[0, .22], [.16, .14], [.30, .07]]) { for (const s of [-1, 1]) F.box(s > 0 ? w / 2 + o : -w / 2 - o - .16, s > 0 ? w / 2 + o + .16 : -w / 2 - o, -d, .02, 0, h); F.box(-w / 2 - o - .16, w / 2 + o + .16, -d, .02, h + o, h + o + .16); } F.box(-w / 2 - .55, w / 2 + .55, -.30, .02, -.16, 0);
  if (crown) for (let i = 0; i < 4; i++) { const W = (w / 2 + .5) * (1 - i * .2), z0 = h + .46 + i * (w * .22), H = w * .62 * (1 - i * .12), sh = []; for (let j = 0; j <= 10; j++) { const t = j / 10 * 2 - 1; sh.push([t * W, z0 + H * (1 - Math.abs(t)) ** 1.35]); } F.slab([[-W, z0 - .02], ...sh.slice(1, -1), [W, z0 - .02]], 'x', -.20 + i * .035, .02); if (!i) k.g(gold).slab(sh.slice(1, -1).map(([a, b]) => [a * .72, mix(z0 + .05, b, .72)]).concat([[W * .55, z0 + .05], [-W * .55, z0 + .05]].filter(() => false)), 'x', -.235, -.18); }
  if (leaf !== null) for (const s of [-1, 1]) { const d = new Geo().box(0, w / 2 - .01, -.05, .03, .02, h - .02); k.g(door).add(d, s < 0 ? { x: -w / 2, y: .1, rot: leaf } : { x: w / 2, y: .1, rot: PI - leaf }); } else L.quad([-w / 2, -.01, 0], [w / 2, -.01, 0], [w / 2, -.01, h], [-w / 2, -.01, h]);
  K.add(k, { x, y, z, rot }); return K;
}
// A wall with openings along x, thickness t, outside at y = 0 (looking to -y); holes: [x, z, w, h]. In one piece, as rectangles round the holes.
export function wall(g, x0, x1, z0, z1, t, holes = []) {
  const X = [x0, x1, ...holes.flatMap(([x, , w]) => [x - w / 2, x + w / 2])].sort((a, b) => a - b), Z = [z0, z1, ...holes.flatMap(([, z, , h]) => [z, z + h])].sort((a, b) => a - b), hole = (x, z) => holes.some(([a, b, w, h]) => Math.abs(x - a) < w / 2 && z > b && z < b + h);
  for (let i = 0; i + 1 < X.length; i++) for (let j = 0; j + 1 < Z.length; j++) { const a = X[i], b = X[i + 1], c = Z[j], d = Z[j + 1]; if (b - a < 1e-4 || d - c < 1e-4 || hole((a + b) / 2, (c + d) / 2)) continue; g.quad([a, 0, c], [b, 0, c], [b, 0, d], [a, 0, d]); g.quad([b, t, c], [a, t, c], [a, t, d], [b, t, d]); }
  for (const [x, z, w, h] of holes) { const a = x - w / 2, b = x + w / 2; face(g, [a, 0, z], [a, t, z], [a, t, z + h], [a, 0, z + h], [1, 0, 0]); face(g, [b, 0, z], [b, t, z], [b, t, z + h], [b, 0, z + h], [-1, 0, 0]); face(g, [a, 0, z + h], [b, 0, z + h], [b, t, z + h], [a, t, z + h], [0, 0, -1]); face(g, [a, 0, z], [b, 0, z], [b, t, z], [a, t, z], [0, 0, 1]); }
  return g;
}

// ---------- a bell-shaped relic tower ----------
export function chedi(h = 12) { const K = new Kit(), s = h / 12, R = (r, z) => [r * s, z * s]; for (let i = 0; i < 3; i++) base(K.g('stucco'), (2.5 - i * .45) * s, (2.5 - i * .45) * s, LOTUS(.9, .28).map(([a, b]) => [a * s, (b + (b < 0 ? 0 : i * .9)) * s]), { n: 2 }); K.g('stucco').lathe([R(1.75, 2.6), R(1.78, 2.9), R(1.62, 2.95), R(1.66, 3.15), R(1.5, 3.2), R(1.52, 3.4), R(1.36, 3.5), R(1.24, 3.8), R(1.12, 4.3), R(1.04, 4.9), R(.94, 5.3), R(.72, 5.6), R(.4, 5.72), R(.42, 5.72)], 28).box(-.55 * s, .55 * s, -.55 * s, .55 * s, 5.7 * s, 6.25 * s); const P = [R(.34, 6.2), R(.34, 6.6)]; for (let i = 0; i < 14; i++) { const r = .40 * (1 - i / 16), z = 6.65 + i * .2; P.push(R(r, z), R(r * 1.02, z + .08), R(r * .84, z + .14)); } P.push(R(.06, 9.5), R(.10, 9.8), R(.05, 10.2), R(.07, 10.9), R(.001, 12)); K.g('stucco').lathe(P, 16); return K; }

// ---------- homes on posts ----------
// A wooden or bamboo house on posts, its ridge along x; w long, d deep, floor at z. kind: 'teak' (panelled walls, tiled or thatched) or 'bamboo'.
export function home({ w = 6, d = 3.4, z = 2.2, kind = 'bamboo', porch = 2.2, seed = 1, fine = true, tall = 2.15, tile = 'attap' } = {}) {
  const K = new Kit(), q = (i, k) => { const s = Math.sin(seed * 12.9 + i * 78.2 + k * 37.7) * 43758.5; return s - Math.floor(s); }, teak = kind === 'teak', P = K.g(teak ? 'teak' : 'bamboopole'), W = K.g(teak ? 'teakwall' : 'bamboowall'), F = K.g('teak'), r = teak ? .13 : .085, bays = Math.max(2, Math.round(w / 2.3)), seg = fine ? 8 : 4, rise = d * .92, yb = d / 2, D0 = -yb - porch;
  for (let i = 0; i <= bays; i++) { const x = -w / 2 + w * i / bays; for (const y of [-yb, yb]) P.add(fine ? pole([x * 1.02, y * 1.04, -.6], [x, y, z + tall], r, { seg, seed: seed + i, n: 3, thin: .85, bend: teak ? .002 : .008 }) : new Geo().box(x - r, x + r, y - r, y + r, -.5, z + tall)); if (porch) P.add(fine ? pole([x, D0 + .15, -.6], [x, D0 + .15, z + (i % 2 ? .02 : .75)], r * .9, { seg, seed: seed + i + 30, n: 2 }) : new Geo().box(x - r, x + r, D0 + .1, D0 + .25, -.5, z)); }
  if (fine) { const n = Math.round(w / .26); for (let i = 0; i < n; i++) F.add(board(-w / 2 - .1 + i * (w + .2) / n + .008, -w / 2 - .1 + (i + 1) * (w + .2) / n - .008, D0, yb + .1, z - .05, z + .01 * q(i, 1), seed + i)); } else F.box(-w / 2 - .1, w / 2 + .1, D0, yb, z - .08, z);
  for (const y of [D0 + .1, -yb, yb]) F.box(-w / 2 - .25, w / 2 + .25, y - .06, y + .06, z - .24, z - .08);
  const hole = [[w * (.1 + .2 * q(3, 3)), .05, .95, 1.75]], win = [[-w * .28, .75, .8, .75]], A = new Geo(); wall(A, -w / 2, w / 2, 0, tall, .05, fine ? [...hole, ...win] : hole); W.add(A, { y: -yb, z }); const B = new Geo(); wall(B, -w / 2, w / 2, 0, tall, .05, fine ? [[w * .2, .75, .8, .75]] : []); W.add(B, { y: yb, z, rot: PI });
  for (const s of [-1, 1]) { const S = new Geo(); wall(S, -yb, yb, 0, tall, .05, fine ? [[0, .8, .7, .7]] : []); W.add(S, { x: s * w / 2, z, rot: s * PI / 2 }); const x = s * w / 2; face(W, [x, -yb, z + tall], [x, yb, z + tall], [x, .02, z + tall + rise * .96], [x, -.02, z + tall + rise * .96], [s, 0, 0]); face(W, [x - s * .05, -yb, z + tall], [x - s * .05, yb, z + tall], [x - s * .05, .02, z + tall + rise * .96], [x - s * .05, -.02, z + tall + rise * .96], [-s, 0, 0]); }
  if (fine && teak) for (const y of [-yb - .015, yb + .015]) for (let i = 0; i <= Math.round(w / .62); i++) { const x = -w / 2 + i * w / Math.round(w / .62); if (Math.abs(x - hole[0][0]) < .5 && y < 0) continue; F.box(x - .03, x + .03, y - .025, y + .025, z, z + tall); }
  // roof: steep, its ends curved up, the eaves drawn far out against sun and rain
  const o = .55, up = new Kit(), pf = [[[0, z + tall + rise], [yb + o * .5, z + tall - .05], .5], [[yb + o * .3, z + tall + .02], [yb + o + .75, z + tall - .62], .1]]; slope(up, pf, -w / 2 - .55, w / 2 + .55, { front: 'plain', back: 'plain', fine: fine && tile !== 'attap', tile, under: teak ? 'teak' : 'bamboopole', edge: 'teak' }); for (const [k, g] of Object.entries(up.m)) K.g(k).add(g, { rot: PI / 2 });
  if (fine && tile === 'attap') { const g = K.g('attap'), m = 9; for (const s of [-1, 1]) for (let j = 1; j < m; j++) { const t = j / m, y = mix(0, yb + o * .5, t), zz = z + tall + mix(rise, -.05, t) - .5 * 4 * t * (1 - t) * (rise + .05) * .28 + .03; g.add(pole([-w / 2 - .6, s * y, zz], [w / 2 + .6, s * y, zz], .055, { seg: 5, seed: seed * 3 + j, n: 6, thin: .95, bend: .004 })); } } // the lower edge of each row of palm leaves
  if (porch) { const n = Math.round(z / .28), x = -w * .25; for (const s of [-1, 1]) P.add(pole([x + s * .36, D0 - n * .17, -.15], [x + s * .36, D0 + .05, z + .55], .05, { seg, seed: seed + 9, n: 2 })); for (let i = 0; i < n; i++) P.add(pole([x - .40, D0 - (n - i) * .17 + .1, (i + .4) * z / n], [x + .40, D0 - (n - i) * .17 + .1, (i + .4) * z / n], .034, { seg: fine ? 6 : 3, seed: i, n: 1 })); if (fine) for (const s of [-1, 1]) P.add(pole([s * w / 2, D0 + .15, z + .72], [s * (s > 0 ? .1 : .32) * w, D0 + .15, z + .72], .035, { seg: 6, seed, n: 3 })); }
  K.size = { w, d, z, D0, yb }; return K;
}
// A house that floats on bundles of bamboo; z = 0 is the water.
export function raft({ w = 7, d = 4, seed = 1, fine = true, shop = true } = {}) {
  const K = new Kit(), B = K.g('bamboopole'); for (let i = 0; i < 9; i++) { const y = -d / 2 - 1.1 + i * (d + 2.2) / 8; for (let j = 0; j < (fine ? 4 : 1); j++) B.add(pole([-w / 2 - 1.0 + .2 * Math.sin(i * 7 + j), y + (j % 2) * .16, -.22 + (j >> 1) * .16], [w / 2 + 1.0 + .2 * Math.sin(i * 3 + j), y + (j % 2) * .16, -.20 + (j >> 1) * .16], .085, { seg: fine ? 7 : 4, seed: seed + i * 4 + j, n: 2, thin: .9 })); }
  const H = home({ w, d, z: .38, porch: 1.3, seed, fine, tall: 1.95, kind: seed % 3 ? 'bamboo' : 'teak' }); delete H.size; K.add(H, { z: 0 }); void shop; return K;
}
export function place(S, el, K, at, names = {}) { for (const [k, g] of Object.entries(K.m || K)) if (g.i.length) S.mesh(el, names[k] || k).add(g, at); }
export function copies(S, el, kind, K, F, at, near = 45) { for (const [k, g] of Object.entries(K.m)) if (g.i.length) S.put(el, k, kind + k, () => g, at, () => F.m[k]?.i.length ? F.m[k] : new Geo().tri([0, 0, 0], [.01, 0, 0], [0, .01, 0]), near); }
