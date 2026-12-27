// The home garden, the lotus in the pond and the trees around. The kinds of plants come from remains found inside the temple
// grounds (Castillo and others 2020). No garden bed has been dug up: where each plant stands is a guess, and place.json says so.
import { random } from '../lib.mjs';
import { Geo } from './shape.mjs';
import { HOME } from './home.mjs';

export const gardenMaterials = {
  bark: { colour: 'e6e2da', surface: 'bark', rough: .95, slim: true }, stalk: { colour: '8c9a5e', surface: 'cloth', rough: .7, slim: true },
  broad: { colour: '6f9440', surface: 'cloth', rough: .6, leaf: 1 }, dry: { colour: '94866a', surface: 'cloth', rough: .9, leaf: 1 }, frond: { colour: '66803c', surface: 'cloth', rough: .7, leaf: 4 }, fan: { colour: '6c8450', surface: 'cloth', rough: .7, leaf: 1 },
  highleaf: { colour: '4d6433', surface: 'cloth', rough: .85, leaf: 1 }, glossy: { colour: '4b7030', surface: 'cloth', rough: .8, leaf: 1 }, tree: { colour: '55692f', surface: 'cloth', rough: .85, leaf: 1 }, pad: { colour: '5f8a4c', surface: 'cloth', rough: .55, leaf: 1 },
  petal: { colour: 'f0d3d8', surface: 'cloth', rough: .7, leaf: 1 }, red: { colour: 'a8392f', surface: 'cloth', rough: .6, leaf: 1 }, fruit: { colour: 'b9b04a', surface: 'cloth', rough: .6 }, gourd: { colour: 'a9b06a', surface: 'cloth', rough: .55 }, nut: { colour: '8f8a45', surface: 'cloth', rough: .6 },
};

const TAU = Math.PI * 2;
// Cards with loose leaves drawn on them. place(q) gives the foot p, the way d and the size s.
const sprays = (n, seed, place) => { const g = new Geo(), q = random(seed); g.t = []; for (let i = 0; i < n; i++) { const { p, d, s, up = .35, from = [0, 0] } = place(q, i / n), a = q() * TAU, u = [Math.cos(a), Math.sin(a), .3 - .6 * q()], c = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]], l = Math.hypot(...c) || 1, e = c.map(v => v / l * s * .5), k = d.map(v => v * s), A = p.map((v, j) => v - e[j]), B = p.map((v, j) => v + e[j]), N = [p[0] - from[0], p[1] - from[1], up], m = Math.hypot(...N) || 1, id = [A, B, B.map((v, j) => v + k[j]), A.map((v, j) => v + k[j])].map(v => g.vert(...v, ...N.map(v => v / m))); g.t.push(0, 0, 1, 0, 1, 1, 0, 1); g.i.push(id[0], id[1], id[2], id[0], id[2], id[3]); } return g; };
const cloud = (n, B, s) => () => sprays(n, 9, q => { const [x, y, z, r] = B[Math.floor(q() * B.length)], a = q() * TAU, b = Math.acos(1 - 1.75 * q()), k = r * (.75 + .3 * q()), d = [Math.cos(a) * Math.sin(b), Math.sin(a) * Math.sin(b), Math.cos(b)]; return { p: [x + d[0] * k, y + d[1] * k, z + d[2] * k * .85], d, s: s * (.7 + .6 * q()) }; });
const inside = (B, n, seed, f) => { const q = random(seed), g = new Geo(); for (let i = 0; i < n; i++) { const [x, y, z, r] = B[Math.floor(q() * B.length)], a = q() * TAU, b = 1.2 + q() * 1.4, k = r * (.95 + .1 * q()); f(g, x + Math.cos(a) * Math.sin(b) * k, y + Math.sin(a) * Math.sin(b) * k, z + Math.cos(b) * k * .85, q); } return g; };
const trunk = (H, r, n = 0, out = 1, top = H) => () => { const g = new Geo().bar([[0, 0, -.3], [.03 * H, 0, H * .4], [0, .04 * H, H]], [r * 1.3, r * .85, r * .45], 9); for (let i = 0; i < n; i++) { const a = i / n * TAU + .4, c = Math.cos(a), s = Math.sin(a), z = H * (.5 + .1 * (i % 4)); g.bar([[0, .02 * H, z], [c * out * .5, s * out * .5, z + (top - z) * .55], [c * out, s * out, top]], [r * .5, r * .32, r * .12], 6); } return g; };

// One banana leaf: a strong midrib and a blade torn by the wind into strips that hang a little.
function blade(g, a, lift, L, wide, z0, r0, q, m, bend = 2.0) {
  const c = Math.cos(a), s = Math.sin(a), P = [[r0, z0]]; for (let j = 1; j <= m; j++) { const e = lift - bend * (j / m) ** 1.7; P.push([P[j - 1][0] + Math.cos(e) * L / m, P[j - 1][1] + Math.sin(e) * L / m]); }
  const half = t => wide * Math.sin(Math.min(1, Math.max(0, (t - .1) / .9) ** .55) * Math.PI) ** .55;
  for (const side of [-1, 1]) for (let j = 1; j < m; j++) { const sag = .25 + .35 * q(), gap = q() < .4 ? .82 : 1, V = (t, o) => { const i = Math.min(m - 1, Math.floor(t * m)), f = t * m - i, w = half(t) * o; return [c * (P[i][0] + (P[i + 1][0] - P[i][0]) * f) - s * w * side, s * (P[i][0] + (P[i + 1][0] - P[i][0]) * f) + c * w * side, P[i][1] + (P[i + 1][1] - P[i][1]) * f + (o ? .12 * Math.sin(o * Math.PI) - w * sag * o : 0)]; };
    const t0 = j / m, t1 = (j + 1) / m - 1e-4, tip = t0 + (t1 - t0) * gap, mid = [V(t0, .5), V(tip, .5)], I = [V(t0, 0), V(t1, 0)], O = [V(t0, 1), V(tip, 1)], N = [c * .35 - s * side * .25, s * .35 + c * side * .25, .88], id = [I[0], I[1], mid[1], mid[0], O[1], O[0]].map(v => g.vert(...v, ...N)); g.i.push(id[0], id[1], id[2], id[0], id[2], id[3], id[3], id[2], id[4], id[3], id[4], id[5]); }
}
const banana = (n, m) => () => { const g = new Geo(), q = random(5); for (let i = 0; i < n; i++) blade(g, i * 2.4, 1.42 - .75 * i / n, 1.9 + .5 * q(), .27 + .05 * q(), 2.15 + .1 * q(), .05, q, m); return g; };
const deadLeaves = () => { const g = new Geo(), q = random(8); for (let i = 0; i < 4; i++) blade(g, i * 1.7 + 1, -1.0, .85 + .4 * q(), .09, 2.0, .08, q, 6, .6); return g; };
const stem = () => new Geo().bar([[0, 0, -.2], [.02, 0, .6], [0, .03, 1.5], [0, 0, 2.3]], [.15, .12, .1, .055], 10);
const flower = () => { const g = new Geo(); g.ball(.62, 0, 1.42, .085, .085, .17, 10, 8); return g; };
const bunch = () => { const g = new Geo().bar([[0, 0, 2.25], [.25, 0, 2.5], [.5, 0, 2.3], [.6, 0, 1.55]], [.03, .03, .025, .02], 6); for (let r = 0; r < 5; r++) for (let i = 0; i < 9; i++) { const a = i / 9 * TAU + r, k = .13 - r * .012, x = .52 + r * .018, z = 2.2 - r * .12; g.bar([[x + Math.cos(a) * .03, Math.sin(a) * .03, z - .02], [x + Math.cos(a) * k, Math.sin(a) * k, z], [x + Math.cos(a) * k * 1.1, Math.sin(a) * k * 1.1, z + .1]], [.012, .019, .008], 5); } return g; };

// Coconut palm: a slender leaning stem and long hanging fronds.
const cocoStem = H => () => new Geo().sheet(10, 30, (u, v) => { const a = u * TAU, r = (.15 - .05 * v + .12 * Math.exp(-v * 25)) * (1 + .06 * Math.cos(v * 30 * TAU)); return [Math.cos(a) * r + 1.1 * v ** 1.7, Math.sin(a) * r, -.3 + v * (H + .3)]; }, true);
const cocoCrown = (H, n, m) => () => { const g = new Geo(), q = random(33); g.t = []; for (let i = 0; i < n; i++) { const a = i * 2.39996, lift = 1.2 - 1.9 * (i / n), c = Math.cos(a), s = Math.sin(a), L = 3.6 + .6 * q(), P = [[.05, 0]]; for (let j = 1; j <= m; j++) { const e = lift - (j / m) ** 2 * 1.3; P.push([P[j - 1][0] + Math.cos(e) * L / m, P[j - 1][1] + Math.sin(e) * L / m]); } for (const side of [-1, 1]) for (let j = 0; j < m; j++) { const id = [[j, 0], [j, 1], [j + 1, 1], [j + 1, 0]].map(([k, o]) => { const [r, z] = P[k], w = o * .5 * side; g.t.push(.5 + .5 * o * side, k / m); return g.vert(1.1 + c * r - s * w, s * r + c * w, H + z - Math.abs(w) * .7, c * .3 - s * side * .3, s * .3 + c * side * .3, .85); }); g.i.push(id[0], id[1], id[2], id[0], id[2], id[3]); } } return g; };
const nuts = H => () => { const g = new Geo(); for (let i = 0; i < 9; i++) { const a = i * 2.4; g.ball(1.1 + Math.cos(a) * .24, Math.sin(a) * .24, H - .18 - .1 * (i % 3), .1, .1, .13, 8, 6); } return g; };
// Sugar palm: a round head of stiff fan leaves.
const fans = (H, n, m) => () => { const g = new Geo(), q = random(12); for (let i = 0; i < n; i++) { const a = i * 2.39996, b = 1.35 - 2.0 * (i / n), D = [Math.cos(a) * Math.cos(b), Math.sin(a) * Math.cos(b), Math.sin(b)], U = [-Math.sin(a), Math.cos(a), 0], W = [D[1] * U[2] - D[2] * U[1], D[2] * U[0] - D[0] * U[2], D[0] * U[1] - D[1] * U[0]], o = D.map((v, k) => v * (.75 + .2 * q()) + (k === 2 ? H : 0)), R = .85 + .15 * q(), at = (t, r, fold) => o.map((v, k) => v + (D[k] * Math.cos(t) + U[k] * Math.sin(t)) * r + W[k] * fold); const N = [D[0] * .5, D[1] * .5, .75]; for (let j = 0; j < m; j++) { const t0 = -2.2 + 4.4 * j / m, t1 = -2.2 + 4.4 * (j + 1) / m, mid = (t0 + t1) / 2, id = [at(mid, 0, 0), at(t0, R * .62, 0), at(mid, R * .7, .05), at(t1, R * .62, 0), at(mid, R, -.1)].map(v => g.vert(...v, ...N)); g.i.push(id[0], id[1], id[2], id[0], id[2], id[3], id[1], id[4], id[2], id[2], id[4], id[3]); } } return g; };
const fanStalks = H => () => { const g = new Geo().bar([[0, 0, -.3], [.02, 0, .6], [.05, .03, H * .5], [0, 0, H + .1]], [.36, .24, .19, .2], 12); for (let i = 0; i < 26; i++) { const a = i * 2.39996, b = 1.35 - 2.0 * (i / 26); g.bar([[0, 0, H], [Math.cos(a) * Math.cos(b) * .8, Math.sin(a) * Math.cos(b) * .8, H + Math.sin(b) * .8]], .018, 4); } return g; };

const TALL = [[0, 0, 26, 4.2], [3.2, .8, 23.5, 3], [-3, 1.6, 24, 3.1], [.7, -3.3, 23, 2.9], [-.8, 3.4, 24.5, 2.8], [1.4, -1, 28.6, 2.8], [-2.2, -2.2, 21.5, 2.2]], BUSH = [[0, 0, .7, .8], [.8, .3, .55, .6], [-.7, .4, .6, .65], [.1, -.8, .5, .6]];
const CITRUS = [[0, 0, 2.2, .9], [.6, .2, 1.8, .7], [-.55, .35, 1.9, .7], [.05, -.65, 1.8, .7]], BIG = [[0, 0, 9.5, 3.2], [2.6, .6, 7.8, 2.5], [-2.4, 1.2, 8.2, 2.6], [.5, -2.7, 7.6, 2.4], [-.6, 2.8, 8.4, 2.4], [1.5, -1, 11, 2.2]], POLE = [[0, 0, .5, .28], [.05, 0, 1.1, .3], [0, .05, 1.7, .3], [-.03, 0, 2.2, .26]];
const ginger = (canes, far) => () => { const g = new Geo(), q = random(4); for (let i = 0; i < canes; i++) { const a = q() * TAU, d = .35 * Math.sqrt(q()), x = Math.cos(a) * d, y = Math.sin(a) * d, H = 1.0 + .6 * q(), n = far ? 6 : 15; for (let j = 2; j < n; j++) { const t = j / n, b = a + j * .95, c = Math.cos(b), s = Math.sin(b), z = H * t, X = x + c * .25 * t + Math.cos(a) * .3 * t * t, Y = y + s * .02 + Math.sin(a) * .3 * t * t, L = .24, w = .045, id = [[X, Y, z], [X + c * L * .45 - s * w, Y + s * L * .45 + c * w, z + .1], [X + c * L, Y + s * L, z + .06], [X + c * L * .45 + s * w, Y + s * L * .45 - c * w, z + .1]].map(v => g.vert(...v, c * .4, s * .4, .8)); g.i.push(id[0], id[1], id[2], id[0], id[2], id[3]); } } return g; };
const lily = () => { const g = new Geo(); for (const [n, r, up, w] of [[8, .13, .1, .045], [6, .08, .13, .04]]) for (let i = 0; i < n; i++) { const a = i / n * TAU + r * 9, c = Math.cos(a), s = Math.sin(a), id = [[0, 0, 0], [c * r * .7 - s * w, s * r * .7 + c * w, up * .55], [c * r, s * r, up], [c * r * .7 + s * w, s * r * .7 - c * w, up * .55]].map(v => g.vert(...v, c * .4, s * .4, .8)); g.i.push(id[0], id[1], id[2], id[0], id[2], id[3]); } return g; };
const pad = () => { const g = new Geo(), m = 18, o = g.vert(0, 0, 0, 0, 0, 1), P = []; for (let k = 0; k <= m; k++) { const a = .12 + k / m * 6.04, r = .26 * (1 + .04 * Math.sin(k * 2.3)); P.push(g.vert(Math.cos(a) * r, Math.sin(a) * r, .025 + .012 * Math.sin(k * 1.7), Math.cos(a) * .2, Math.sin(a) * .2, .95)); } for (let k = 0; k < m; k++) g.i.push(o, P[k], P[k + 1]); return g; };

// Sets plants down: set(kind, x, y, ground, size, fruit, element).
export function planter(S, rnd, el = 'garden') {
  const free = [];
  const put = (e, mat, kind, near, far, reach, x, y, h, s, rot) => S.put(e, mat, kind, near, { x, y, z: h, rot, s }, far, reach), some = s => s * (.88 + rnd() * .24);
  const plant = { // each returns the radius that stops a visitor
    banana(e, x, y, h, k = 1, fruit = false) { const s = some(k), r = rnd() * TAU; put(e, 'broad', 'banana', banana(9, 18), banana(6, 6), 30, x, y, h, s, r); put(e, 'dry', 'banana-dry', deadLeaves, null, 40, x, y, h, s, r); put(e, 'stalk', 'banana-stem', stem, null, 40, x, y, h, s, r); if (fruit) { put(e, 'stalk', 'bunch', bunch, null, 40, x, y, h, s, r); put(e, 'red', 'flower', flower, null, 40, x, y, h, s, r); } return .2; },
    coconut(e, x, y, h, k = 1) { const s = some(k), r = rnd() * TAU; put(e, 'frond', 'coconut', cocoCrown(9, 26, 8), cocoCrown(9, 22, 4), 60, x, y, h, s, r); put(e, 'bark', 'coco-stem', cocoStem(9), () => new Geo().bar([[0, 0, -.3], [.5, 0, 4.5], [1.4, 0, 9]], [.2, .13, .1], 5), 40, x, y, h, s, r); put(e, 'nut', 'nuts', nuts(9), () => new Geo(), 40, x, y, h, s, r); return .25; },
    sugar(e, x, y, h, k = 1) { const s = some(k), r = rnd() * TAU; put(e, 'fan', 'sugar', fans(11, 30, 20), cloud(110, [[0, 0, 11.1, 1.25]], 1.1), 50, x, y, h, s, r); put(e, 'bark', 'sugar-stem', fanStalks(11), null, 40, x, y, h, s, r); return .4; },
    citrus(e, x, y, h, k = 1) { const s = some(k), r = rnd() * TAU; put(e, 'glossy', 'citrus', cloud(1500, CITRUS, .2), cloud(130, CITRUS, .7), 35, x, y, h, s, r); put(e, 'bark', 'citrus-stem', trunk(1.3, .08, 5, .5, 1.9), null, 40, x, y, h, s, r); put(e, 'fruit', 'citrus-fruit', () => inside(CITRUS, 34, 6, (g, a, b, c) => g.ball(a, b, c, .04, .04, .04, 7, 5)), null, 40, x, y, h, s, r); return .3; },
    pepper(e, x, y, h) { put(e, 'glossy', 'pepper', cloud(520, POLE, .15), cloud(50, POLE, .5), 25, x, y, h, 1, rnd() * TAU); put(e, 'timber', 'pepper-pole', () => new Geo().bar([[0, 0, -.2], [0, 0, 2.6]], .045, 6), null, 40, x, y, h, 1, 0); return .3; },
    ginger(e, x, y, h) { const s = some(1), r = rnd() * TAU; put(e, 'broad', 'ginger', ginger(12), ginger(7, true), 25, x, y, h, s, r); put(e, 'petal', 'ginger-bloom', () => { const g = new Geo(), q = random(4); for (let i = 0; i < 5; i++) { const a = q() * TAU, d = .5 * Math.sqrt(q()); g.add(lily(), { x: Math.cos(a) * d, y: Math.sin(a) * d, z: 1.15 + .4 * q(), s: .55 }); } return g; }, null, 40, x, y, h, s, r); return .35; },
    big(e, x, y, h, k = 1) { const s = some(k), r = rnd() * TAU; put(e, 'tree', 'big', cloud(5200, BIG, .42), cloud(520, BIG, 1.5), 50, x, y, h, s, r); put(e, 'bark', 'big-stem', trunk(6.5, .38, 7, 2.1, 8), null, 40, x, y, h, s, r); return .55; },
  };
  Object.assign(plant, {
    shade(e, x, y, h, k = 1) { const s = some(k), r = rnd() * TAU; put(e, 'tree', 'shade', cloud(2600, BIG, .5), cloud(170, BIG, 1.75), 45, x, y, h, s, r); put(e, 'bark', 'shade-stem', trunk(6.5, .38, 7, 2.1, 8), trunk(6.5, .38), 60, x, y, h, s, r); return .55; },
    tall(e, x, y, h, k = 1) { const s = some(k), r = rnd() * TAU; put(e, 'highleaf', 'tall', cloud(2400, TALL, .55), cloud(170, TALL, 1.95), 50, x, y, h, s, r); put(e, 'bark', 'tall-stem', trunk(21, .5, 6, 3.6, 25), trunk(21, .5), 70, x, y, h, s, r); return .7; },
    fanpalm(e, x, y, h, k = 1) { const s = some(k), r = rnd() * TAU; put(e, 'fan', 'fanpalm', fans(11, 24, 12), cloud(70, [[0, 0, 11.1, 1.25]], 1.25), 45, x, y, h, s, r); put(e, 'bark', 'fanpalm-stem', fanStalks(11), () => new Geo().bar([[0, 0, -.3], [.05, .03, 5.5], [0, 0, 11]], [.36, .2, .2], 6), 40, x, y, h, s, r); return .4; },
    grove(e, x, y, h, k = 1) { // seven trees standing close together, for the land beyond the moat
      const s = some(k), r = rnd() * TAU, q = random(61), T = Array.from({ length: 7 }, (_, i) => { const a = i / 7 * TAU + q(), d = i ? 7 + 9 * q() : 0; return [Math.cos(a) * d, Math.sin(a) * d, .8 + .55 * q()]; }), all = T.flatMap(([a, b, c], i) => (i % 3 ? BIG : TALL).map(([u, v, w, R]) => [a + u * c, b + v * c, w * c * (i % 3 ? 1 : .8), R * c * 1.05]));
      const low = Array.from({ length: 12 }, () => { const a = q() * TAU, d = 17 * Math.sqrt(q()); return [Math.cos(a) * d, Math.sin(a) * d, 1.2, 1.9]; }), stems = n => () => { const g = new Geo(); for (const [a, b, c] of T) g.bar([[a, b, -.3], [a, b, 9 * c]], [.4 * c, .22 * c], n); return g; };
      put(e, 'tree', 'grove', cloud(3600, [...all, ...low], 1), cloud(400, [...all, ...low], 2.7), 60, x, y, h, s, r); put(e, 'bark', 'grove-stem', stems(8), stems(4), 60, x, y, h, s, r); return 9; },
    bush(e, x, y, h, k = 1) { const s = some(k); put(e, 'glossy', 'bush', cloud(420, BUSH, .3), cloud(46, BUSH, .95), 40, x, y, h, s, rnd() * TAU); return 0; },
  });
  const set = (kind, x, y, h, ...more) => { const e = more[2] || el, r = plant[kind](e, x, y, h - .03, more[0], more[1]); if (r) S.nav.posts.push({ c: [x, y, r], z: h - 1, h: h + 4 }); free.push([x, y]); };
  return { set, free };
}

export function garden(S, z) {
  const rnd = random(1150), top = z + HOME.high, el = 'garden', { set } = planter(S, rnd);

  // ---------- on the mound ----------
  if (S.has(el)) {
    const [a, b, c, d] = HOME.mound;
    for (const [x, y, k, f] of [[a + 1.6, c + 2, 1.15, 1], [a + 2.9, c + 1.1, .85], [a + 1.0, c + 3.6, .7], [a + 2.6, c + 3.5, 1.05], [b - 2, c + 1.8, 1.1, 1], [b - 3.3, c + 1.0, .75], [b - 1.2, c + 3.3, .9], [a + 1.4, d - 2.2, 1.1, 1], [a + 2.6, d - 1.2, .8]]) set('banana', x, y, top, k, !!f);
    set('coconut', a + 1.3, c + 9, top, 1); set('coconut', b - 1.2, c + 9.2, top, .85); set('sugar', a - 5, d - 3, z, 1);
    set('citrus', a + 3.4, c + 14.2, top, 1); set('citrus', b - 2, d - 1.8, top, .8);
    for (let i = 0; i < 4; i++) set('pepper', -76.5 + i * 1.3, c + 1.7, top); for (const [x, y] of [[a + 5.6, c + 1.2], [a + 4.6, c + 2.2], [b - 5.2, c + 1.4], [b - 1.3, c + 6]]) set('ginger', x, y, top);
    // gourds on a frame of poles
    const fx = [a + 5, a + 7.8], fy = [d - 3.4, d - 1.4], hi = top + 1.95, t = S.mesh(el, 'timber'); for (const x of fx) for (const y of fy) { t.bar([[x, y, top - .2], [x, y, hi]], .045, 6); S.post(x, y, .08, top, hi); }
    for (const y of fy) t.bar([[fx[0] - .2, y, hi], [fx[1] + .2, y, hi]], .035, 6); for (let x = fx[0]; x <= fx[1] + .01; x += .35) t.bar([[x, fy[0] - .2, hi + .05], [x, fy[1] + .2, hi + .05]], .022, 5);
    const mx = (fx[0] + fx[1]) / 2, my = (fy[0] + fy[1]) / 2, V = [-1.1, -.4, .3, 1.0].flatMap(x => [-.6, .4].map(y => [x, y, .12, .45])); S.put(el, 'tree', 'gourd-vine', cloud(620, V, .24), { x: mx, y: my, z: hi + .05, rot: 0, s: 1 }, cloud(60, V, .8), 30);
    for (let i = 0; i < 7; i++) S.put(el, 'gourd', 'gourd', () => new Geo().lathe([[0, -.42], [.07, -.4], [.1, -.32], [.085, -.22], [.045, -.13], [.035, -.06], [.012, 0], [.008, .12]], 12), { x: fx[0] + .3 + rnd() * 2.2, y: fy[0] + .2 + rnd() * 1.6, z: hi - .05, rot: 0, s: .75 + rnd() * .5 });
  }
  // ---------- lotus in the pond ----------
  const [p0, p1, q0, q1] = HOME.pond; for (let i = 0; i < 95; i++) { const corner = i % 3, u = rnd() ** 1.4, v = rnd(), x = corner ? p1 - 2.2 - u * 6 : p0 + 2.2 + u * 4, y = q0 + 2.2 + v * (q1 - q0 - 4.4), o = { x, y, z: z - .74 + .004 * (i % 4), rot: rnd() * TAU, s: .7 + rnd() * .8 }; S.put('pond', 'pad', 'pad', pad, o); if (i % 7 === 0) { const h = .18 + .2 * rnd(); S.put('pond', 'petal', 'lily', lily, { ...o, z: z - .75 + h, s: 1 + rnd() * .4 }); S.put('pond', 'stalk', 'lily-stalk', () => new Geo().bar([[0, 0, -.5], [0, 0, 0]], .008, 4), { ...o, z: z - .75 + h, s: 1 }); } }
}
