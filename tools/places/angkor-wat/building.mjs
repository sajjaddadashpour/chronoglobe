// Angkor Wat about 1130, half built. That the work took decades is known; how far it had come in any year is not, and nobody wrote down
// how the stones were lifted. So every height, ramp, rope and scaffold here is ours (see "assumed" in place.json). What is known: the
// sandstone came down from Mount Kulen by water, the inside is sand and laterite, blocks have small round holes for lifting, and they were
// rubbed against each other until they fitted without mortar.
import { random } from '../lib.mjs';
import { pole, rope as cord, basket } from '../plain.mjs';
import { Geo } from './shape.mjs';

export const buildingMaterials = {
  raw: { colour: 'f6f2ea', surface: 'limestone', rough: .9 }, rawdark: { colour: 'd9d6d0', surface: 'limestone', rough: .92 }, lat: { colour: 'a9826c', surface: 'earth', rough: .97, bump: 1.1 }, latdark: { colour: '8f6a57', surface: 'earth', rough: .97, bump: 1.1 },
  bamboo: { colour: 'c9b27c', surface: 'cedar', rough: .7 }, coir: { colour: 'a98a5c', surface: 'cloth', rough: .95 }, sandy: { colour: 'f0e2c6', surface: 'earth', rough: .98, bump: .5 }, hole: { colour: '2c2926', surface: 'limestone', rough: 1 },
};

const TAU = Math.PI * 2, clamp = (v, a, b) => Math.max(a, Math.min(b, v));
// One hewn block, 1 x 1 x 1 around its middle, with worn edges and faces that are not quite flat. Four kinds, so that neighbours differ.
const hewn = k => () => {
  const q = random(300 + k), g = new Geo(), c = .028, d = () => (q() - .5) * .022, V = {};
  const at = (x, y, z, a) => { const m = [x, y, z].map((v, i) => i === a ? v * .5 : v * (.5 - c)); return m.map((v, i) => v + (i === a ? (V[[x, y, z, a]] ??= d()) : 0)); };
  for (let a = 0; a < 3; a++) for (const s of [-1, 1]) { const u = (a + 1) % 3, v = (a + 2) % 3, P = (i, j) => { const e = [0, 0, 0]; e[a] = s; e[u] = i; e[v] = j; return at(...e, a); }; s > 0 ? g.quad(P(-1, -1), P(1, -1), P(1, 1), P(-1, 1)) : g.quad(P(-1, 1), P(1, 1), P(1, -1), P(-1, -1)); }
  for (let a = 0; a < 3; a++) { const b = (a + 1) % 3, w = (a + 2) % 3; for (const s of [-1, 1]) for (const t of [-1, 1]) { const e = (r, f) => { const m = [0, 0, 0]; m[a] = s; m[b] = t; m[w] = r; return at(...m, f); }, L = [e(-1, a), e(1, a), e(1, b), e(-1, b)]; s * t > 0 ? g.quad(L[3], L[2], L[1], L[0]) : g.quad(...L); } }
  return g;
};
const plain = () => new Geo().box(-.5, .5, -.5, .5, -.5, .5);
const peg = () => { const g = new Geo(), n = 9, o = g.vert(0, 0, 0, 0, -1, 0), P = []; for (let i = 0; i <= n; i++) { const a = i / n * TAU; P.push(g.vert(Math.cos(a), 0, Math.sin(a), 0, -1, 0)); } for (let i = 0; i < n; i++) g.i.push(o, P[i], P[i + 1]); return g; };
const nothing = () => new Geo();

export function mason(S, el, seed = 7) {
  const q = random(seed), near = 60;
  // A block with its middle at x, y, z. w along, d deep, h high; two round holes in the face that looks to local south.
  const block = (x, y, z, w, d, h, rot = 0, { lat = false, holes = q() < .8, face = -1 } = {}) => {
    const k = Math.floor(q() * 4), mat = lat ? (q() < .7 ? 'lat' : 'latdark') : q() < .72 ? 'raw' : 'rawdark'; S.put(el, mat, 'hewn' + k, hewn(k), { x, y, z, rot, s: [w - .012, d, h - .010] }, plain, near);
    if (holes && !lat) for (const s of [-1, 1]) { const u = s * w * (.22 + .05 * q()), c = Math.cos(rot), n = Math.sin(rot), v = face * (d / 2 + .0135 * d); S.put(el, 'hole', 'peg', peg, { x: x + u * c - v * n, y: y + u * n + v * c, z: z + h * (.10 + .1 * q()), rot: face > 0 ? rot + Math.PI : rot, s: .021 }, nothing, 14); }
  };
  // A wall laid course by course from a to b. top(u): how high it has come, u metres from a. Blocks lie in bond, so the unfinished end stops in steps.
  const wall = (a, b, thick, z0, top, { h = .46, lat = false, long = 1.2, stop = true, face = -1 } = {}) => {
    const L = Math.hypot(b[0] - a[0], b[1] - a[1]), rot = Math.atan2(b[1] - a[1], b[0] - a[0]), c = (b[0] - a[0]) / L, s = (b[1] - a[1]) / L; let most = 0;
    for (let k = 0; k < 60; k++) {
      let u = 0, any = false, w = (k % 2 ? .55 : 1) * long * (.85 + .3 * q()); const z = z0 + (k + .5) * h;
      while (u < L - .05) { if (u + w > L - .35) w = L - u; const m = u + w / 2; if (z + h / 2 <= Math.min(top(u + .1), top(u + w - .1)) + .02) { any = true; block(a[0] + c * m, a[1] + s * m, z, w, thick * (1 + .02 * (q() - .5)), h, rot, { lat, face }); } u += w; w = long * (.78 + .44 * q()); }
      if (!any) break; most = z + h / 2;
    }
    if (stop && most > z0 + .6) { const n = Math.ceil(L / 4); for (let i = 0; i < n; i++) if (top((i + .5) * L / n) > z0 + .6) { const p = [a[0] + c * L * i / n, a[1] + s * L * i / n], r = [a[0] + c * L * (i + 1) / n, a[1] + s * L * (i + 1) / n], t = thick / 2; S.solid(Math.min(p[0], r[0]) - Math.abs(s) * t, Math.max(p[0], r[0]) + Math.abs(s) * t, Math.min(p[1], r[1]) - Math.abs(c) * t, Math.max(p[1], r[1]) + Math.abs(c) * t, z0, most); } }
    return most;
  };
  const pile = (x, y, z, n, rot = 0, o = {}) => { for (let i = 0; i < n; i++) { const row = Math.floor(i / 3), j = i % 3; if (row > 1) break; block(x + Math.cos(rot) * (j - 1) * 1.28 + (row ? .3 : 0), y + Math.sin(rot) * (j - 1) * 1.28, z + .25 + row * .5, 1.15 + .1 * q(), .62, .48, rot + (q() - .5) * .08, o); } S.solid(x - 1.9, x + 1.9, y - 1.9 * Math.abs(Math.sin(rot)) - .5, y + 1.9 * Math.abs(Math.sin(rot)) + .5, z, z + 1); };
  return { block, wall, pile, q };
}

// Bamboo scaffolding along a face: uprights, two rows of rails, and boards to stand on. p: foot at its left end, rot: along, L long, up high.
export function scaffold(S, el, x, y, z, rot, L, up, { deep = 1.3, floor = 2.0, seed = 1, mat = 'bamboo' } = {}) {
  const g = S.mesh(el, mat), t = S.mesh(el, 'coir'), c = Math.cos(rot), s = Math.sin(rot), at = (u, v, h) => [x + u * c - v * s, y + u * s + v * c, z + h], n = Math.max(1, Math.round(L / 2.1)), floors = Math.floor(up / floor), q = random(seed * 91);
  const stick = (a, b, r, k) => g.add(pole(a, b, r, { thin: .8, bend: .006, seg: 7, seed: k }));
  for (let i = 0; i <= n; i++) for (const v of [0, deep]) { const u = i * L / n; stick(at(u + (q() - .5) * .1, v, -.05), at(u + (q() - .5) * .14, v + (q() - .5) * .06, up + .5 + q() * .8), .052, i * 7 + v); }
  for (let f = 1; f <= floors; f++) { const h = f * floor; for (const v of [-.06, deep + .06]) { stick(at(-.5, v, h), at(L + .5, v, h + .02), .042, f * 13 + v); if (v > 0) stick(at(-.4, v, h + 1), at(L + .4, v, h + 1.0), .034, f * 17); }
    for (let i = 0; i <= n; i++) { const u = i * L / n; stick(at(u, -.25, h + .06), at(u, deep + .3, h + .06), .036, f * 31 + i); for (const v of [0, deep]) t.ball(...at(u, v, h + .02), .075, .075, .055, 7, 5); }
    for (let k = 0; k < 6; k++) stick(at(.05, .12 + k * .2, h + .13), at(L - .05, .12 + k * .2, h + .13), .034, f * 41 + k); }
  for (let i = 0; i < n; i += 2) stick(at(i * L / n, deep + .1, 0), at((i + 1) * L / n, deep + .1, Math.min(up, floors * floor)), .036, i * 57); // a slanting stay
  return at;
}

// A lifting frame of bamboo: two legs and a boom, a block on ropes, and the rope that a team pulls.
export function hoist(S, el, x, y, z, rot, up, { lift = 1.1, pull = [-5, -1.2], mat = 'bamboo' } = {}) {
  const c = Math.cos(rot), s = Math.sin(rot), at = (u, v, h) => [x + u * c - v * s, y + u * s + v * c, z + h], g = S.mesh(el, mat), r = S.mesh(el, 'coir');
  for (const v of [-1.1, 1.1]) { g.add(pole(at(-1.6, v, 0), at(.05, v * .10, up), .085, { thin: .8, bend: .004, seg: 9, seed: v + 5 })); g.add(pole(at(1.7, v, 0), at(-.05, v * .10, up), .085, { thin: .8, bend: .004, seg: 9, seed: v + 9 })); }
  for (const u of [-1.05, 1.1]) g.add(pole(at(u, -.95, up * .32), at(u, .95, up * .32), .05, { seg: 7, seed: 3 }));
  for (let i = 0; i < 7; i++) r.ball(...at(0, 0, up - .10 + i * .045), .15, .15, .04, 9, 5); r.ball(...at(0, 0, up - .32), .10, .10, .13, 9, 7);
  const b = lift + .5; for (const u of [-.30, .30]) r.add(cord(at(0, 0, up - .40), at(u, -.36, b - .10), 0, .017)).add(cord(at(0, 0, up - .40), at(u, .36, b - .10), 0, .017));
  for (const u of [-.30, .30]) for (const v of [-.36, .36]) g.add(pole(at(u, v * .82, b - .13), at(u, v * 1.18, b - .13), .019, { seg: 6, seed: 2 }));
  r.add(cord(at(0, 0, up - .3), at(pull[0], pull[1], pull[2] ?? 1.05), .25, .019)); return { stone: at(0, 0, b), at };
}

// The road of a block: rollers under a sledge of two logs. Returns where the block lies.
export function sledge(S, el, x, y, z, rot, { long = 1.5, slope = 0 } = {}) {
  const c = Math.cos(rot), s = Math.sin(rot), at = (u, v, h) => [x + u * c - v * s, y + u * s + v * c, z + h + u * slope], t = S.mesh(el, 'timber');
  for (let i = -3; i <= 3; i++) t.add(pole(at(i * .42, -.75, .085), at(i * .42, .75, .085), .08, { thin: .95, seg: 9, seed: i + 4 }));
  for (const v of [-.32, .32]) t.add(pole(at(-1.15, v, .25), at(1.25, v, .27), .085, { thin: .95, seg: 9, seed: v * 9 + 7 })); for (const u of [-.8, .85]) t.add(pole(at(u, -.5, .37), at(u, .5, .37), .04, { seg: 7, seed: 6 }));
  return at;
}

export function raising(S, z, K) {
  const { P, SO, N, wallFace, inner, innerS, outer, outerS, EDGE, HIGH2, HIGH3, pillar, STEP, moulding, rect } = K, el = 'rising', yard = 'yard', M = mason(S, el, 7), Y = mason(S, yard, 23), H2 = Math.PI / 2, W0 = -93, E0 = 8.9;

  // ---------- the south gallery: one line that shows every step of the work, finished in the west and not begun in the east ----------
  const face = -34, stone = S.mesh(el, 'sandstone'), smooth = S.mesh(el, 'smooth'), LX = [-92, 5];
  stone.slab([...STEP.map(([d, h]) => [SO + d, h]), [N + .9, P], ...STEP.filter(([d]) => d < .6).reverse().map(([d, h]) => [N + .9 - d, h])], 'y', -face, -W0); // the part that is dressed and moulded
  { // further east the core of laterite is still bare: long steps, each one course high
    const top = x => clamp(Math.floor((LX[1] - x) / 4.2) * .43 + .86, 0, P); for (const [y, f] of [[SO + 1.05, -1], [N + .35, 1]]) M.wall([face, y], [LX[1], y], .7, 0, u => top(face + u), { h: .43, lat: true, long: .95, stop: false, face: f });
    for (let i = 0; i < 10; i++) { const x0 = face + i * (LX[1] - face) / 10, x1 = face + (i + 1) * (LX[1] - face) / 10, h = Math.min(top(x0), top(x1 - .01)) - .02; S.mesh(el, 'sandy').box(x0, x1, SO + 1.38, N + .02, 0, h); if (h >= P - .1) S.floor(x0, x1, SO + .7, N + .7, P); S.solid(x0, x1, SO + .7, N + .7, 0, h - .3); }
    M.wall([face, SO + .42], [-16, SO + .42], .56, 0, u => clamp(P - .5 - u * .16, 0, P), { h: .46, stop: false }); // sandstone goes in front of it, block by block
  }
  S.floor(W0, face, SO + .7, N + .7, P); S.solid(W0, face, SO + .7, N + .7, 0, P - .3);
  const built = u => { const x = W0 + u; return x < -62 ? P + 4.3 : P + clamp((-24 - x) / 38, 0, 1) * 4.3; }; M.wall([W0, (wallFace + N) / 2], [-20, (wallFace + N) / 2], N - wallFace, P, built, { h: .43, long: 1.25 });
  { // the first pillars stand; beams lie on some of them
    const n = 27, dx = 2.11; for (let i = 0; i < n; i++) { const x = W0 + .4 + i * dx; if (x > -46) break; if (x < -52) { S.put(el, 'smooth', 'pillar2.8', pillar(.4, 2.8), { x, y: (inner + innerS) / 2, z: P }); S.post(x, (inner + innerS) / 2, .24, P, P + 2.8); } if (x < -66) { S.put(el, 'smooth', 'pillar2.02', pillar(.4, 2.02), { x, y: (outer + outerS) / 2, z: P }); S.post(x, (outer + outerS) / 2, .24, P, P + 2); } if (x < -72) M.block(x + dx / 2, (inner + innerS) / 2, P + 3.03, dx, .44, .46, 0, { holes: true }); if (x < -78) M.block(x + dx / 2, (outer + outerS) / 2, P + 2.16, dx, .44, .28); }
    for (const [x, y, r] of [[-47.6, -83.6, .1], [-44.8, -84.4, -.16]]) { S.put(el, 'smooth', 'lying', () => { const g = new Geo(), a = pillar(.4, 2.8)(); for (let i = 0; i < a.p.length; i += 3) { g.p.push(a.p[i + 1], a.p[i] + .32, a.p[i + 2]); g.n.push(a.n[i + 1], a.n[i], a.n[i + 2]); } for (let i = 0; i < a.i.length; i += 3) g.i.push(a.i[i], a.i[i + 2], a.i[i + 1]); return g; }, { x, y, z: P + .1, rot: r }); for (const u of [.5, 2.2]) S.mesh(yard, 'timber').add(pole([x + u, y - .5, P + .06], [x + u, y + .5, P + .06], .06, { seg: 8 })); }
  }
  const A = scaffold(S, yard, -63, wallFace - 1.75, P, 0, 14, 4.2, { floor: 1.9, seed: 3 }); void A; S.solid(-63.3, -48.7, wallFace - 1.8, wallFace - .1, P, P + 1.5);

  // ---------- the other sides of the first gallery: their core of laterite, at different heights ----------
  const side = (a, b, c, d, h, seed) => { const m = mason(S, el, seed), top = s => u => h - .43 * Math.floor(2.4 * (.5 + .5 * Math.sin(u * .13 + s))); S.mesh(el, 'sandy').box(a + .6, b - .6, c + .6, d - .6, 0, h - .9); for (const [p, q, f, s] of [[[a, c + .35], [b, c + .35], -1, 0], [[a, d - .35], [b, d - .35], 1, 2], [[a + .35, c + .7], [a + .35, d - .7], 1, 4], [[b - .35, c + .7], [b - .35, d - .7], -1, 6]]) m.wall(p, q, .7, 0, top(s + seed), { h: .43, lat: true, long: 1.5, stop: false, face: f }); S.solid(a, b, c, d, 0, h); };
  side(-106, -95.5, -70, -30, 3.44, 31); side(-106, -95.5, 30, 78, 2.58, 32); side(-108, -56, -26, 25, 3.44, 33); side(97, 106, -76, -32, 2.15, 34); side(97, 106, 30, 78, 1.72, 35); side(24, 95, -88, -81.2, 1.72, 36); side(-90, 8, 81.5, 89, 1.72, 37); side(20, 95, 81.5, 89, 1.29, 38);

  // ---------- the second level: its wall goes up in the west and south ----------
  const v = (seed, lo, hi) => u => HIGH2 + lo + (hi - lo) * (.5 + .5 * Math.sin(u * .11 + seed)); M.wall([-51.5, -46], [-51.5, -4], .8, HIGH2, v(1, .9, 4.4), { h: .5, long: 1.4, face: 1 }); M.wall([-51.5, 5], [-51.5, 47], .8, HIGH2, v(3, .5, 3.2), { h: .5, long: 1.4, face: 1 }); M.wall([-49, -48.6], [8, -48.6], .8, HIGH2, v(2, .5, 4.0), { h: .5, long: 1.4 }); M.wall([22, -48.6], [63, -48.6], .8, HIGH2, v(6, .5, 2.4), { h: .5, long: 1.4 }); M.wall([-49, 50], [63, 50], .8, HIGH2, v(5, .3, 1.8), { h: .5, long: 1.4, face: 1 });

  // ---------- the top: foot of the four corner towers, and the middle tower with its scaffold ----------
  const cx = 14.1, tower = (x, y, r, h, seed) => { const m = mason(S, el, seed), up = k => u => HIGH3 + h - .5 * Math.floor(2.2 * (.5 + .5 * Math.sin(u * .8 + k + seed))), plan = [[r, -r * .42], [r, r * .42], [r * .8, r * .42], [r * .8, r * .8], [r * .42, r * .8], [r * .42, r], [-r * .42, r], [-r * .42, r * .8], [-r * .8, r * .8], [-r * .8, r * .42], [-r, r * .42], [-r, -r * .42], [-r * .8, -r * .42], [-r * .8, -r * .8], [-r * .42, -r * .8], [-r * .42, -r], [r * .42, -r], [r * .42, -r * .8], [r * .8, -r * .8], [r * .8, -r * .42]];
    plan.forEach((p, i) => { const q = plan[(i + 1) % plan.length], door = Math.abs(Math.hypot(p[0] - q[0], p[1] - q[1]) - r * .84) < .01; const a = [x + p[0], y + p[1]], b = [x + q[0], y + q[1]]; if (door) { const c = t => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t], d = .85 / (r * .84); m.wall(a, c(.5 - d), .9, HIGH3, up(i), { h: .5, long: 1.1 }); m.wall(c(.5 + d), b, .9, HIGH3, up(i + 1), { h: .5, long: 1.1 }); if (h > 4) m.wall(c(.5 - d - .06), c(.5 + d + .06), .9, HIGH3 + 3, up(i), { h: .5, long: 2.2, stop: false }); } else m.wall(a, b, .9, HIGH3, up(i), { h: .5, long: 1.1 }); }); };
  tower(cx, 0, 7.2, 10.5, 51); tower(-11, -25.4, 4.8, 3.5, 52); tower(-11, 25.4, 4.8, 2.5, 53); tower(39, -25.4, 4.8, 2.0, 54); tower(39, 25.4, 4.8, 1.5, 55);
  for (const [x, y, r] of [[cx - 7.4, -8.9, 0], [cx + 7.4, 8.9, Math.PI], [cx - 8.9, 7.4, -H2], [cx + 8.9, -7.4, H2]]) scaffold(S, yard, x + (r === 0 || r === Math.PI ? 0 : 0), y, HIGH3, r, 14.8, 11.5, { seed: 5 + x, deep: -1.2 < 0 ? 1.2 : 1.2 });
  { const L = hoist(S, yard, -13.8, -7.2, HIGH3, 0, 5.4, { lift: 1.3, pull: [6.5, -2.4, 1.1] }); Y.block(...L.stone, 1.2, .72, .62, .12); }
  for (const [x, y, n, r] of [[-7, 9, 6, .2], [2, -14, 5, 0], [26, 12, 6, 1.4], [-13, 14, 4, .5], [28, -12, 6, -.1]]) Y.pile(x, y, HIGH3, n, r);

  // ---------- the long ramp of earth from the south road up to the second level ----------
  const rx = 15.5, y0 = -152, y1 = -52.6, zA = z, zB = HIGH2, w = 3.6, zz = y => zA + (zB - zA) * clamp((y - y0) / (y1 - y0), 0, 1), R = S.mesh(yard, 'way'), F = S.mesh(yard, 'way');
  R.sheet(8, 60, (u, t) => { const y = y0 + (y1 - y0) * t, x = rx + (u * 2 - 1) * w; return [x, y, zz(y) + .03 + .05 * Math.sin(x * 2.1 + y) * Math.sin(y * 1.3) - .06 * Math.exp(-(((Math.abs(x - rx) - .5) / .18) ** 2))]; });
  for (const s of [-1, 1]) { const lay = (y, k, h) => [rx + s * (w + (h - k) * .28), y, k]; F.sheet(60, 6, (u, t) => { const y = s > 0 ? y0 + (y1 - y0) * u : y1 - (y1 - y0) * u, h = zz(y) + .03, foot = y < EDGE.south ? z - .05 : -.05, k = h + (foot - h) * (1 - t); return lay(y, k, h); });
    for (let i = 0; i < 24; i++) { const y = y0 + 8 + i * 3.8; S.mesh(yard, 'bamboo').add(pole([rx + s * (w + .1), y, zz(y) - .5], [rx + s * (w + .02), y, zz(y) + .75], .045, { seg: 7, seed: i })); } S.mesh(yard, 'bamboo').add(pole([rx + s * w, y0 + 7, zz(y0 + 7) + .62], [rx + s * w, y1 - 2, zz(y1 - 2) + .62], .035, { seg: 6, bend: .001, thin: .9 })); }
  S.ramp(rx - w, rx + w, y0, y1, 'y', zA, zB); S.floor(rx - w, rx + w, y1 - .1, -51.6, zB); for (let i = 0; i < 16; i++) { const a = y0 + 6 + i * (y1 - y0 - 6) / 16, b = a + (y1 - y0 - 6) / 16; for (const s of [-1, 1]) S.solid(Math.min(rx + s * w, rx + s * (w + 1.4)), Math.max(rx + s * w, rx + s * (w + 1.4)), a, b, -2, zz(b) + .7); }

  { const a = 3.2, b = 7.4, c = -134.2, d = -126.7, h = y => zA - .04 + (.05 - zA) * clamp((y - c) / (d - c - .5), 0, 1); // a short ramp of earth into the yard
    R.sheet(8, 14, (u, t) => { const y = c + (d - c) * t, x = a + (b - a) * u; return [x, y, h(y) + .02 + .03 * Math.sin(x * 2.7 + y) * Math.sin(y * 1.9)]; });
    for (const s of [-1, 1]) F.sheet(12, 3, (u, t) => { const y = s > 0 ? c + (d - c) * u : d - (d - c) * u, k = h(y) + .02 - (h(y) - zA + .06) * (1 - t); return [(s > 0 ? b : a) + s * (h(y) - k) * .5, y, k]; });
    S.ramp(a, b, c, d, 'y', zA, 0); }

  // ---------- the stone yard on the terrace ----------
  for (const [x, y, n, r] of [[-30, -112, 6, 0], [-22, -114, 6, .1], [-37, -118, 5, -.1], [-14, -119, 6, .05], [-52, -116, 6, 0], [-4, -112, 4, .3], [28, -112, 6, 0], [36, -117, 6, .1], [-64, -119, 5, .1], [48, -112, 5, -.2]]) Y.pile(x, y, 0, n, r, { lat: x > 25 });
  { const x = -6.35, y = -113.35, w = 1.3, d = .66, h = .56, k = .13; Y.block(x, y, k + h / 2, w, d, h, 0, { holes: false }); const g = S.mesh(yard, 'bamboo'), r = S.mesh(yard, 'coir'); // a block made ready to lift: rods in its holes, ropes tied to the rods
    for (const u of [-.4, .4]) g.add(pole([x + u, y - .6, k / 2], [x + u, y + .6, k / 2], k / 2, { seg: 9, thin: .95, seed: u + 2 }));
    for (const u of [-.33, .33]) { for (const f of [-1, 1]) { const v = y + f * d / 2, z = k + h * .66; g.add(pole([x + u, v - f * .06, z], [x + u, v + f * .15, z + .012], .020, { seg: 9, thin: .92 })); r.ball(x + u, v + f * .075, z, .036, .022, .036, 8, 6); r.add(pole([x + u, v + f * .072, z], [x + u * .8, v + f * .018, k + h + .02], .0125, { seg: 7 })); r.add(pole([x + u * .8, v + f * .018, k + h + .02], [x + u * .25, y + f * .10, k + h + .03], .0125, { seg: 7 })); } }
    for (let c = 0; c < 5; c++) for (let i = 0; i < 16; i++) { const A = i / 16 * TAU, B = (i + 1) / 16 * TAU, R = .09 + c * .028, q = t => [x + .02 + R * Math.cos(t) * .9, y + R * Math.sin(t), k + h + .022 + .004 * c]; r.add(pole(q(A), q(B), .0125, { seg: 5 })); }
    S.solid(x - .7, x + .7, y - .6, y + .6, 0, .9); }
  { const at = [-26, -106.6]; Y.block(at[0], at[1], .62, 1.35, .7, .5, 0, { holes: false }); Y.block(at[0], at[1], .18, 1.5, .9, .36, 0, { lat: true }); Y.block(at[0] + .1, at[1], 1.09, 1.25, .66, .44, .03, { holes: true }); S.solid(at[0] - .8, at[0] + .8, at[1] - .5, at[1] + .5, 0, 1.4); // two blocks rubbed one on the other
    const g = S.mesh(yard, 'bamboo'); for (const s of [-1, 1]) g.add(pole([at[0] - 1.75, at[1] + s * .40, 1.08], [at[0] + 1.75, at[1] + s * .40, 1.08], .030, { seg: 8, seed: s + 3, thin: .9 })); }
  for (let i = 0; i < 70; i++) { const a = Y.q() * TAU, d = 1 + Y.q() * 5; S.put(yard, 'rawdark', 'chip', () => new Geo().ball(0, 0, 0, 1, .7, .4, 5, 3), { x: -26 + Math.cos(a) * d, y: -108 + Math.sin(a) * d * .6, z: .02, rot: a, s: .03 + Y.q() * .07 }, nothing, 25); }
  for (const [x, y] of [[-28.6, -108.2], [12, -118], [20.8, -140], [-31, -109]]) { S.put(yard, 'basket', 'load', () => basket(.24, .26, 3), { x, y, z: y < EDGE.south ? z : 0, rot: x }); }
  { const l = hoist(S, yard, -40, -92.6, 0, 0, 5.6, { lift: 2.2, pull: [-7, -1.6, 1.1] }); Y.block(...l.stone, 1.25, .7, .6, .1); }

  // ---------- a block on its way: rollers, ropes; and the landing at the moat ----------
  { const y = -132, h = zz(y), k = (zB - zA) / (y1 - y0), at = sledge(S, yard, rx, y, h + .02, H2, { slope: k }); Y.block(...at(0, 0, .71), 1.5, .85, .62, H2); S.solid(rx - .7, rx + .7, y - 1.3, y + 1.3, h, h + 1.2); const r = S.mesh(yard, 'coir'); for (const s of [-1, 1]) { r.add(cord(at(1.2, s * .3, .32), at(2.6, s * .62, .85), .05, .021)); r.add(cord(at(2.6, s * .62, .85), at(9.2, s * .62, .95), .10, .021)); } }
  const LY = -443, LX0 = 12, water = z - 2.3; { const g = S.mesh('raft', 'timber'); for (let i = 0; i < 17; i++) g.add(pole([LX0 + i * .235, LY - 13, z - .30], [LX0 + i * .235, LY + .6, z + .02], .122, { seg: 8, thin: .9, seed: i })); S.ramp(LX0 - .3, LX0 + 3.9, LY - 13, LY + .6, 'y', z - .28, z + .1); for (const y of [-453, -449]) for (const x of [LX0 - .1, LX0 + 3.7]) g.add(pole([x, y, z - 4.4], [x, y, z + .2], .13, { seg: 8 })); }
  for (const [x, y, n] of [[LX0 + 7, LY - 13.2, 3], [LX0 - 12, LY - 17, 3], [LX0 + 24, LY - 22, 2]]) { const g = S.mesh('raft', 'bamboo'), r = S.mesh('raft', 'coir'); for (let k = 0; k < 2; k++) for (let i = 0; i < 17; i++) g.add(pole([x - 4.6 + .2 * Y.q(), y - 1.5 + i * .19, water - .06 + k * .15], [x + 4.4 + .3 * Y.q(), y - 1.5 + i * .19, water - .05 + k * .15], .092, { seg: 7, bend: .002, thin: .8, seed: i + k * 20 })); for (const u of [-3.4, -1.1, 1.2, 3.4]) { g.add(pole([x + u, y - 1.75, water + .24], [x + u, y + 1.75, water + .24], .06, { seg: 7, seed: u })); for (const w of [-1.5, 0, 1.5]) r.ball(x + u, y + w, water + .22, .11, .14, .11, 7, 5); }
    for (let i = 0; i < n; i++) { const m = mason(S, 'raft', 60 + i + Math.round(x)); m.block(x - 2 + i * 1.9, y, water + .62, 1.45, 1.0, .62, .04 * i); } S.nav.floors.push({ b: [x - 4.4, x + 4.4, y - 1.6, y + 1.6], z: water + .3 }); }
  Y.pile(LX0 + 12, LY + 7, z, 6, .1); Y.pile(LX0 - 8, LY + 6, z, 6, 0); Y.pile(LX0 - 9, LY + 10, z, 5, .1);
  { const y = -430, at = sledge(S, yard, 14, y, z + .03, H2); Y.block(...at(0, 0, .71), 1.45, .85, .62, H2); S.solid(13.3, 14.7, y - 1.2, y + 1.3, z, z + 1.1); }

  // ---------- the rest of the yard: roofs of palm leaf over the stonecutters, heaps of sand, earth and laterite, jars of water ----------
  for (const [x, y, w, d, r] of [[-46, -108, 7, 4.2, .05], [-8, -106.5, 6, 4, -.04], [36, -107, 6.5, 4, .03]]) shelter(S, yard, x, y, 0, w, d, r);
  for (const [x, y, r, h, m] of [[-58, -109, 2.6, 1.1, 'sandy'], [24.5, -119, 2.8, 1.3, 'sandy'], [44, -122.5, 3.2, 1.4, 'lat'], [22.6, -111, 1.6, .8, 'sandy']]) heap(S, yard, x, y, 0, r, h, m);
  for (const [x, y] of [[-42.2, -110.6], [-11.4, -108.9], [32.4, -109.3], [19.9, -134]]) { S.put(yard, 'clay', 'water-jar', () => jar(.34, .62), { x, y, z: y < EDGE.south ? z : 0 }); S.post(x, y, .36, -2, 1); }
  for (const [x, y, w] of [[-47.4, -108, 1.4], [-44.6, -108.4, 1.2], [-9, -106.4, 1.3]]) { Y.block(x, y, .30, w, .72, .56, .1 * w, { holes: true }); S.solid(x - .7, x + .7, y - .4, y + .4, 0, .6); }
  for (let i = 0; i < 130; i++) { const [cx, cy] = [[-46, -108], [-8, -106.5], [36, -107]][i % 3], a = Y.q() * TAU, d = 1 + Y.q() * 3.4; S.put(yard, i % 4 ? 'rawdark' : 'raw', 'chip', () => new Geo().ball(0, 0, 0, 1, .7, .4, 5, 3), { x: cx + Math.cos(a) * d, y: cy + Math.sin(a) * d * .6, z: .02, rot: a, s: .02 + Y.q() * .06 }, nothing, 25); }
  // ---------- elephants: one drags a trunk along the road from the south, one waits at the landing ----------
  if (S.has('elephants')) { const el = 'elephants', e = (n, x, y, h, rot) => { S.statue(el, 'hide', n, { x, y, z: h, rot, s: 1 }, 45); S.solid(x - (Math.abs(Math.cos(rot)) * 1.7 + .7), x + (Math.abs(Math.cos(rot)) * 1.7 + .7), y - (Math.abs(Math.sin(rot)) * 1.7 + .7), y + (Math.abs(Math.sin(rot)) * 1.7 + .7), h, h + 2.6); };
    e('elephant', 23.5, -160, z, H2 + .15); e('elephant-pull', 24, -430, z, 2.6); S.mesh(el, 'timber').add(pole([24.6, -170, z + .24], [23.9, -164.6, z + .34], .24, { seg: 12, thin: .8, seed: 5 })); for (const s of [-1, 1]) S.mesh(el, 'coir').add(cord([23.9, -164.9, z + .5], [23.4 + s * .62, -159.2, z + 1.55], .12, .022)); }
}

// A roof of palm leaf on six posts.
function shelter(S, el, x, y, z, w, d, rot) {
  const c = Math.cos(rot), s = Math.sin(rot), at = (u, v, h) => [x + u * c - v * s, y + u * s + v * c, z + h], g = S.mesh(el, 'bamboo'), t = S.mesh(el, 'thatch');
  for (const u of [-w / 2, 0, w / 2]) for (const v of [-d / 2, d / 2]) { g.add(pole(at(u, v, -.1), at(u, v, 2.35), .06, { seg: 8, seed: u + v })); S.post(...at(u, v, 0).slice(0, 2), .1, z, z + 2.3); } for (const v of [-d / 2, 0, d / 2]) g.add(pole(at(-w / 2 - .4, v, v ? 2.35 : 3.5), at(w / 2 + .4, v, v ? 2.35 : 3.5), .05, { seg: 7, seed: v + 9 })); for (const u of [-w / 2, w / 2]) g.add(pole(at(u, 0, 2.3), at(u, 0, 3.5), .05, { seg: 7 }));
  for (const k of [-1, 1]) for (const lift of [0, -.13]) { const up = k > 0 === !lift; t.sheet(up ? 14 : 8, up ? 8 : 14, (a, b) => { const [u, r] = up ? [a, b] : [b, a]; return at((u - .5) * (w + 1.2), k * (d / 2 + .55) * (1 - r), 2.12 + 1.5 * r + lift + .05 * Math.sin(u * 23 + k) * (1 - r)); }); }
}
function heap(S, el, x, y, z, r, h, mat) { const q = random(Math.round(x * 7 + y)), n = 22, a = Array.from({ length: n + 1 }, () => .86 + q() * .28); a[n] = a[0]; S.mesh(el, mat).sheet(n, 6, (u, t) => { const i = Math.min(n - 1, Math.floor(u * n)), f = u * n - i, k = r * (a[i] + (a[i + 1] - a[i]) * f) * (1 - t); return [x + Math.cos(u * TAU) * k, y + Math.sin(u * TAU) * k, z - .03 + h * (1 - (1 - t) ** 1.4)]; }); S.solid(x - r * .7, x + r * .7, y - r * .7, y + r * .7, z, z + h); }
const jar = (r, h) => new Geo().lathe([[0, 0], [r * .45, 0], [r * .9, h * .35], [r, h * .55], [r * .72, h * .82], [r * .52, h * .9], [r * .62, h], [r * .5, h], [r * .42, h * .88], [r * .6, h * .5], [0, h * .5]], 24);
