// The architecture of the city as shapes to be repeated: the stepped platform with a sloping foot and a framed panel (talud and tablero), its stair between two
// sloping walls, the temple with a pillared porch, and the walled compound with courts, porches and a shrine. afar.mjs and model.mjs place them.
// Known: the profile itself, and that compounds have courts, porches and shrines (place.json gives the sources). Ours: every size, the colours and the plans.
// Every shape faces +x. T holds one Geo for each material: red, dark (the panels), pale, step, jade.
import { readFileSync } from 'node:fs';
import { carve, Geo, random } from '../lib.mjs';

export const city = JSON.parse(readFileSync(new URL('./city.json', import.meta.url)));
export const built = (x, y) => city.built[Math.floor((y - city.y0) / city.step)]?.[Math.floor((x - city.x0) / city.step)] || '.'; // what the survey map shows there

export const MAT = { red: 'redplaster', dark: 'sundark', pale: 'plaster', step: 'step', jade: 'jade' };
export const kit = () => Object.fromEntries(Object.keys(MAT).map(k => [k, new Geo()]));
export const place = (S, el, T, at) => { for (const [k, g] of Object.entries(T)) if (g.i.length) S.mesh(el, MAT[k]).add(g, at); };

// One storey on the box [x0, x1, y0, y1]: the foot leans in, the panel stands upright in its frame. look 0: all red with a dark panel; 1: white with a red frame; 2: red, with a white frame.
export function storey(T, [x0, x1, y0, y1], z0, z1, look = 0, discs = 0) {
  const h = z1 - z0, foot = h * .42, zf = z0 + foot, f = Math.min(.42, h * .13), o = foot * .36, d = .34, slope = look === 1 ? T.pale : T.red, frame = look === 2 ? T.pale : T.red;
  const lo = [[x0 - o, y0 - o], [x1 + o, y0 - o], [x1 + o, y1 + o], [x0 - o, y1 + o]], up = [[x0 + d, y0 + d], [x1 - d, y0 + d], [x1 - d, y1 - d], [x0 + d, y1 - d]];
  for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; slope.quad([...lo[i], z0], [...lo[j], z0], [...up[j], zf], [...up[i], zf]); T.dark.quad([...up[i], zf], [...up[j], zf], [...up[j], z1], [...up[i], z1]); }
  for (const [a, b] of [[zf, zf + f], [z1 - f, z1]]) { frame.box(x0, x1, y0, y0 + d + .05, a, b); frame.box(x0, x1, y1 - d - .05, y1, a, b); frame.box(x0, x0 + d + .05, y0 + d, y1 - d, a, b); frame.box(x1 - d - .05, x1, y0 + d, y1 - d, a, b); }
  for (const x of [x0, x1 - f]) for (const y of [y0, y1 - f]) frame.box(x, x + f, y, y + f, zf + f, z1 - f);
  T.pale.quad([x0 - .05, y0 - .05, z1 + .03], [x1 + .05, y0 - .05, z1 + .03], [x1 + .05, y1 + .05, z1 + .03], [x0 - .05, y1 + .05, z1 + .03]);
  if (discs) for (const z of [zf + f / 2, z1 - f / 2]) for (let y = y0 + .7; y < y1 - .5; y += discs) disc(T.jade, x1 + .03, y, z, f * .42);
}
export const disc = (g, x, y, z, r) => { for (let k = 0; k < 6; k++) { const a = k * 1.0472, b = a + 1.0472; g.tri([x, y, z], [x, y + Math.cos(a) * r, z + Math.sin(a) * r], [x, y + Math.cos(b) * r, z + Math.sin(b) * r]); } };

// A stair that comes down towards +x, from (top, z1) to (foot, z0), between two walls that end in an upright block.
export function stair(T, top, foot, z0, z1, half, side, look = 0, base = z0 - 1) {
  const n = Math.max(3, Math.round((z1 - z0) / .36)), X = t => foot + (top - foot) * t, Z = t => z0 + (z1 - z0) * t;
  for (let k = 0; k < n; k++) { const a = X(k / n), b = X((k + 1) / n), u = Z(k / n), v = Z((k + 1) / n); T.step.quad([a, -half, u], [a, half, u], [a, half, v], [a, -half, v]); T.step.quad([b, -half, v], [a, -half, v], [a, half, v], [b, half, v]); }
  const lift = Math.min(.95, .35 + (z1 - z0) * .07), block = Math.min((foot - top) * .16, side * 1.3), flat = (z1 - z0) * block / (foot - top);
  for (const s of [-1, 1]) { const [c, d] = s > 0 ? [half, half + side] : [-half - side, -half], body = look === 1 ? T.pale : T.red, line = look === 1 ? T.red : T.pale;
    body.slab([[top - .3, base], [foot + .45, base], [foot + .45, z0 + lift], [top + block, z1 - flat + lift], [top + block, z1 + .32], [top - .3, z1 + .32]], 'x', c, d);
    for (const [e, g] of [[c - .04, c + .2], [d - .2, d + .04]]) line.slab([[foot + .5, z0 + lift - .16], [foot + .5, z0 + lift + .05], [top + block, z1 - flat + lift + .05], [top + block, z1 - flat + lift - .16]], 'x', e, g);
    line.box(top - .36, top + block + .06, c - .06, d + .06, z1 + .28, z1 + .48); }
}

// A temple with a porch of pillars towards +x, round (x, 0): a dark room behind, a painted band under the roof, stepped stones along its edge.
export function temple(T, x, z, a, b, h, look = 0, pillars = 2) {
  const w = look === 1 ? T.pale : T.red, t = .55, back = x - a, front = x + a, mid = x + a * .15, door = Math.min(1.5, b * .3), P = [...Array(pillars)].map((_, k) => -b + 2 * b * (k + 1) / (pillars + 1));
  T.pale.box(back - .15, front + .15, -b - .15, b + .15, z, z + .28);
  w.box(back, back + t, -b, b, z, z + h); for (const s of [-1, 1]) { w.box(back + t, front, s > 0 ? b - t : -b, s > 0 ? b : t - b, z, z + h); T.dark.box(mid, mid + t, s > 0 ? door : t - b, s > 0 ? b - t : -door, z, z + h); }
  T.dark.box(mid, mid + t, -door, door, z + h * .74, z + h); T.pale.box(mid + t, mid + t + .06, -door - .25, door + .25, z + h * .74, z + h * .80); for (const s of [-1, 1]) T.pale.box(mid + t, mid + t + .06, s > 0 ? door : -door - .25, s > 0 ? door + .25 : -door, z, z + h * .74);
  T.dark.box(back + t, back + t + .05, t - b, b - t, z, z + h); T.pale.quad([back + t, t - b, z + .3], [front, t - b, z + .3], [front, b - t, z + .3], [back + t, b - t, z + .3]);
  for (const y of P) { T.red.box(front - .8, front, y - .4, y + .4, z, z + h); T.pale.box(front - .84, front + .04, y - .44, y + .44, z + .85, z + 1.08); }
  const e = .32; T.dark.box(back - e + .1, front + e - .1, -b - e + .1, b + e - .1, z + h, z + h + .22); T.red.box(back - e, front + e, -b - e, b + e, z + h + .22, z + h + 1.1); T.pale.box(back - e - .1, front + e + .1, -b - e - .1, b + e + .1, z + h + 1.1, z + h + 1.32);
  for (let y = -b + .3; y < b; y += 1.25) disc(T.jade, front + e + .03, y, z + h + .66, .24);
  merlons(T.pale, back - e, front + e, -b - e, b + e, z + h + 1.32);
}
export function merlons(g, x0, x1, y0, y1, z, gap = 1.7, s = 1) {
  const one = (x, y, along) => { for (const [w, a, b] of [[.56, 0, .42], [.27, .42, .82]]) along ? g.box(x - w * s, x + w * s, y - .13, y + .13, z + a * s, z + b * s) : g.box(x - .13, x + .13, y - w * s, y + w * s, z + a * s, z + b * s); };
  const nx = Math.max(1, Math.round((x1 - x0) / gap)), ny = Math.max(1, Math.round((y1 - y0) / gap)); for (let k = 0; k <= ny; k++) for (const x of [x0 + .14, x1 - .14]) one(x, y0 + .5 + (y1 - y0 - 1) * k / ny, false); for (let k = 1; k < nx; k++) for (const y of [y0 + .14, y1 - .14]) one(x0 + (x1 - x0) * k / nx, y, true);
}

// A stepped platform on the box ±hx, ±hy, H high in n storeys, its stair and (if asked) its temple. The stair stands within the box.
export function platform(T, hx, hy, H, n, { look = 0, top = true, discs = 0, wide = .3, heads } = {}) {
  const run = Math.min(hx * .62, H * .62), step = Math.min(2.4, .1 * Math.min(hx, hy) + .25), f = hx - run, half = Math.min(9, Math.max(1.6, hy * wide)), side = Math.min(1.5, .5 + half * .13);
  for (let k = 0; k < n; k++) { const q = [-hx + k * step, f - k * step, -hy + k * step, hy - k * step]; storey(T, q, H * k / n, H * (k + 1) / n, look, discs); heads?.(q, H * k / n, H * (k + 1) / n); }
  T.red.box(-hx, f, -hy, hy, -3, .02); const edge = f - (n - 1) * step; stair(T, edge, hx, 0, H, half, side, look, -3);
  if (top) { const a = (edge + hx - (n - 1) * step) / 2, b = hy - (n - 1) * step, d = Math.min(a * .66, 5.2), m = edge - a - (a - d) * .35, w = Math.min(b * .74, 8); temple(T, m, H + .03, d, w, Math.min(4.4, 2.7 + d * .28), look, w > 4.5 ? 3 : 2); }
}

// A walled compound, 56 m a side. Each kind: a great court with a shrine, other courts, small light wells, and roofs of different heights.
const PLANS = [
  { main: [-8, 9, -8, 8], yards: [[14, 22, 12, 21], [-22, -14, -21, -12], [-21, -13, 12, 20]], wells: [[2, 4.5, 15, 17.5], [15, 17.5, -20, -17.5], [-1, 1.5, -21, -18.5], [18, 20, 1, 3.5]], shrine: [-17.5, 0, 0], high: [[15, 26, -26, -13, .8], [-26.5, -20, -8, 9, .55], [-8, 7, 14, 26, .5]] },
  { main: [-17, -2, -6, 9], yards: [[8, 20, -19, -8], [8, 18, 10, 21], [-20, -11, -22, -14]], wells: [[-15, -12, 16, 18.5], [2, 4.5, -2, .5], [23, 25, 0, 2.5]], shrine: [7.5, 1.5, 2], high: [[-26.5, -18, 13, 26, .8], [-6, 5, -26, -14, .6], [13, 26, -5, 6, .45]] },
  { main: [-7, 9, 1, 17], yards: [[-22, -13, -20, -9], [6, 17, -20, -11], [-23, -15, 8, 18]], wells: [[-5, -2.5, -20, -17.5], [20, 22.5, -6, -3.5], [18, 20.5, 21, 23.5]], shrine: [1, -7.5, 3], high: [[14, 26, 4, 16, .8], [-26, -12, -4, 5, .5], [-8, 3, -26, -13, .6]] }];
export const KINDS = PLANS.length;
const W = 28, ROOF = 4.1;
export function compound(kind, seed = kind) {
  const p = PLANS[kind], R = random(71 + seed * 13), T = kit(), courts = [p.main, ...p.yards], holes = [], back = [];
  for (const [i, [a, b, c, d]] of courts.entries()) { const e = i ? 2.2 : 3.2, m = i ? 1.2 : 2.2; holes.push([a, b, c, d, i ? .35 : .2, 12]); // porches on all four sides, under the roof
    for (const q of [[a - e, a, c + m, d - m], [b, b + e, c + m, d - m], [a + m, b - m, c - e, c], [a + m, b - m, d, d + e]]) holes.push([...q, .6, 3.3]);
    for (const [x, u] of [[a - e, 1], [b + e, -1]]) back.push([Math.min(x, x + u * .06), Math.max(x, x + u * .06), c + m, d - m, .6, 3.3]); for (const [y, u] of [[c - e, 1], [d + e, -1]]) back.push([a + m, b - m, Math.min(y, y + u * .06), Math.max(y, y + u * .06), .6, 3.3]);
    const n = i ? 1 : 2; for (let k = 1; k <= n; k++) { const x = a + m + (b - a - 2 * m) * k / (n + 1), y = c + m + (d - c - 2 * m) * k / (n + 1), r = i ? .32 : .42; for (const [X, Y] of [[a - r, y], [b + r, y], [x, c - r], [x, d + r]]) T.red.box(X - r, X + r, Y - r, Y + r, .5, 3.32); }
    for (const [z0, z1, g, o] of [[3.32, 4.02, T.red, .07], [ROOF, ROOF + .42, T.pale, .22]]) { g.box(a - o, a + .07, c - o, d + o, z0, z1); g.box(b - .07, b + o, c - o, d + o, z0, z1); g.box(a, b, c - o, c + .07, z0, z1); g.box(a, b, d - .07, d + o, z0, z1); } } // a red band and a raised edge round every court
  for (const w of p.wells) holes.push([...w, .4, 12]);
  const rooms = p.high.map(([a, b, c, d, h]) => [a, b, c, d, ROOF, ROOF + h]);
  T.pale.add(carve([[-W, W, -W, W, -3, ROOF], ...rooms], holes).geo);
  for (const [a, b, c, d, , h] of rooms) for (const q of [[a, b, c, c + .28], [a, b, d - .28, d], [a, a + .28, c, d], [b - .28, b, c, d]]) T.pale.box(...q, h - .02, h + .34);
  for (const q of [[-W, W, -W, .4 - W], [-W, W, W - .4, W], [-W, .4 - W, -W, W], [W - .4, W, -W, W]]) T.pale.box(...q, ROOF, ROOF + .6);
  for (const q of back) T.dark.box(...q);
  for (const q of [[-W - .05, W + .05, -W - .05, -W], [-W - .05, W + .05, W, W + .05], [-W - .05, -W, -W, W], [W, W + .05, -W, W]]) T.red.box(...q, -1, 1.15); // the painted foot of the outer wall
  { const y = -4 + R() * 8; T.dark.box(W, W + .06, y - 1.1, y + 1.1, 0, 2.6); T.red.box(W, W + .14, y - 1.5, y - 1.1, 0, 3); T.red.box(W, W + .14, y + 1.1, y + 1.5, 0, 3); T.red.box(W, W + .14, y - 1.5, y + 1.5, 2.6, 3); } // the one door to the street
  const free = (x, y) => ![...courts.map(([a, b, c, d]) => [a - .6, b + .6, c - .6, d + .6]), ...p.wells, ...p.high].some(([a, b, c, d]) => x > a - .2 && x < b + .2 && y > c - .2 && y < d + .2);
  for (const v of [-23.5, -11, 10.6, 22.8]) for (const flip of [0, 1]) { let s = null; for (let u = -27; u <= 27.01; u += 1.5) { const ok = u < 27 && free(...(flip ? [v, u] : [u, v])); if (ok && s === null) s = u; else if (!ok && s !== null) { if (u - s > 4) flip ? T.pale.box(v - .13, v + .13, s, u - 1.5, ROOF - .02, ROOF + .3) : T.pale.box(s, u - 1.5, v - .13, v + .13, ROOF - .02, ROOF + .3); s = null; } } } // low walls between the roofs of the rooms
  { const [x, y, turn] = p.shrine, q = kit(); storey(q, [-3.6, 3.6, -5, 5], ROOF - 1.6, ROOF + .55, 0); temple(q, -.2, ROOF + .55, 2.9, 4.3, 2.7, 1, 2); for (const k of Object.keys(q)) T[k].add(q[k], { x, y, rot: turn * Math.PI / 2 }); } // the shrine looks over the roofs into the great court
  { const [a, b, c, d] = p.main, x = (a + b) / 2, y = (c + d) / 2; storey(T, [x - 1.3, x + 1.3, y - 1.3, y + 1.3], .2, 1.5, 0); } // an altar in its middle
  return T;
}
// The same compound from far away: courts, the band and the shrine as plain blocks.
export function plain(kind) {
  const p = PLANS[kind], T = kit(), courts = [p.main, ...p.yards], [x, y, turn] = p.shrine, [a, b] = turn % 2 ? [4.6, 3.2] : [3.2, 4.6];
  T.pale.add(carve([[-W, W, -W, W, -3, ROOF + .3], ...p.high.map(([a, b, c, d, h]) => [a, b, c, d, ROOF, ROOF + .3 + h]), [x - a, x + a, y - b, y + b, ROOF, ROOF + 4.4]], courts.map(q => [...q, .3, 12])).geo);
  const wall = (g, [x0, y0], [x1, y1], z0, z1) => g.quad([x0, y0, z0], [x1, y1, z0], [x1, y1, z1], [x0, y0, z1]), o = W + .05; for (const [p, q] of [[[-o, -o], [o, -o]], [[o, -o], [o, o]], [[o, o], [-o, o]], [[-o, o], [-o, -o]]]) wall(T.red, p, q, -1, 1.15); T.red.box(x - a - .1, x + a + .1, y - b - .1, y + b + .1, ROOF + 2.9, ROOF + 3.8);
  for (const [a, b, c, d] of courts.map(([a, b, c, d]) => [a + .08, b - .08, c + .08, d - .08])) for (const [p, q] of [[[a, c], [a, d]], [[b, d], [b, c]], [[b, c], [a, c]], [[a, d], [b, d]]]) wall(T.dark, p, q, .5, 3.4); // only the sides that look into the court
  return T;
}
// Puts one compound; near: how close, in metres, the full shape is drawn.
const made = new Map(), once = (k, f) => { if (!made.has(k)) made.set(k, f()); return made.get(k); };
export function house(S, el, kind, at, near = 330) { for (const k of ['pale', 'red', 'dark', 'step', 'jade']) { const T = once('c' + kind, () => compound(kind)), F = once('p' + kind, () => plain(kind)); if (T[k].i.length) S.put(el, MAT[k], 'house' + kind, () => T[k], at, () => F[k], near); } }

// The compounds near the painted house, which a walker sees too (model.mjs builds them, afar.mjs leaves their places free). They lie on a regular grid of ours. The eight squares right
// round the house are all full, so its streets are closed on both sides; farther out a house stands only where the survey map shows buildings, smaller where it shows few.
export function around() {
  const rnd = random(500), size = random(501), out = [];
  for (let i = -4; i <= 4; i++) for (let j = -5; j <= 5; j++) {
    if (!i && !j || i === 1 && j === 0) continue; // the house itself, and an open plot east of it
    const kind = Math.floor(rnd() * KINDS), rot = Math.floor(rnd() * 4) * Math.PI / 2, part = .62 + .3 * size(), x = 5.4 + i * 60.5, y = .5 + j * 60.5, c = Math.abs(i) < 2 && Math.abs(j) < 2 ? '#' : built(x, y);
    if (c !== '.') out.push({ x, y, kind, rot, s: c === '#' ? 1 : part });
  }
  return out;
}
