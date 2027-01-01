// The Pyramid of the Sun from close by, about 500 CE: its west front with the stairs, the platform built on to it, the square before it and the
// temple on top. model.mjs calls it. Known (Sarabia 2020; the finds of 2012): four stages, 66 m and more, a facing of volcanic stone under thick plaster,
// a broad stair on the west side from the second to the fourth stage, three platforms built on to the first stage with stone cats, feathered serpents and
// wall paintings, a great platform 6 m high round it, and on top a base, probably of a temple, with the old god of fire and slabs of green stone under it.
// Ours: every size below that is not in that list, the red (we follow other walls of the city), the pattern of the platforms, and the temple.
import { Geo, random } from '../lib.mjs';
import { storey } from './houses.mjs';

export const SUN = { cx: -518.7, cy: -292.4, west: -735, inner: -707, front: -659, top: [-537.4, -499.9, -310.7, -274], high: 66 };
export const STAGES = [
  [[-631.8, -405.5, -403.8, -180.9], [-603.5, -433.8, -376, -208.7], 0, 16.5], [[-596.5, -440.8, -368.9, -215.8], [-575.3, -462.1, -348.1, -236.6], 16.5, 33],
  [[-568.2, -469.1, -341.1, -243.6], [-550.5, -486.9, -323.7, -261], 33, 49.5], [[-547, -490.4, -320.2, -264.5], [-537.4, -499.9, -310.7, -274], 49.5, 66]];
// The builders made one level floor under it all (ours: how high). The land falls 2.5 m in a hundred towards the south, and the terrain grid has no trace of their terrace.
export const settle = land => { const f = land.xs, C = land.ys, mid = -1.09; return { ...land, h: land.h.map((r, j) => r.map((z, i) => f[i] > -790 && f[i] < -320 && C[j] > -500 && C[j] < -100 ? mid : z)) }; };
const mix = (a, b, t) => a + (b - a) * t, C = SUN.cy;
export const materials = { sunred: { over: 1, colour: '81382b', surface: 'limestone', rough: .8 }, sundark: { colour: '6d2f26', surface: 'limestone', rough: .8 }, step: { colour: 'd3c6b0', surface: 'limestone', rough: .88 }, jade: { colour: '5d8f78', surface: 'plaster', rough: .5 }, greenstone: { colour: '7d9580', surface: 'rock', rough: .55 }, andesite: { colour: 'ffffff', surface: 'cloth', rough: .9 } };

const lie = g => { const q = new Geo(); q.i = [...g.i]; for (let k = 0; k < g.p.length; k += 3) { q.p.push(-g.p[k + 1], g.p[k], g.p[k + 2]); q.n.push(-g.n[k + 1], g.n[k], g.n[k + 2]); } return q; }; // a turned disc laid against a wall that faces west

// A stair that climbs towards the east between two sloping walls: real steps, about 30 cm each.
function flight(S, G, x0, x1, y0, y1, z0, z1, side = 1.5, way = 1) {
  const st = S.mesh('sun-pyramid', 'step'), red = S.mesh('sun-pyramid', 'sunred'), pale = S.mesh('sun-pyramid', 'plaster'), n = Math.round((z1 - z0) / .30), X = t => way > 0 ? mix(x0, x1, t) : mix(x1, x0, t), Z = t => G + mix(z0, z1, t);
  for (let k = 0; k < n; k++) { const a = X(k / n), b = X((k + 1) / n), za = Z(k / n), zb = Z((k + 1) / n), q = way > 0 ? [[a, y1], [a, y0]] : [[a, y0], [a, y1]]; st.quad([...q[0], za], [...q[1], za], [...q[1], zb], [...q[0], zb]); st.quad([Math.min(a, b), y0, zb], [Math.max(a, b), y0, zb], [Math.max(a, b), y1, zb], [Math.min(a, b), y1, zb]); }
  // the walls beside it follow the steps, with a pale line along each edge, and end at the top in an upright block with a pale cap
  const L = Math.abs(x1 - x0), m = (z1 - z0) / L, block = Math.min(1.5, L * .16), low = .5, hi = z1 > 60 ? .42 : .72, za = G + z0, zb = G + z1, U = d => way > 0 ? x0 + d : x1 - d, line = (a, b) => [[U(-1.4), za + a], [U(-1.4), za + b], [U(L - block), zb - block * m + b], [U(L - block), zb - block * m + a]];
  for (const s of [-1, 1]) { const c = s > 0 ? y1 : y0 - side, d = c + side;
    red.slab([[U(-1.4), za - .5], [U(-1.4), za + low], [U(L - block), zb - block * m + low], [U(L - block), zb + hi], [U(L + .02), zb + hi], [U(L + .02), zb - 4]], 'x', c, d);
    for (const [a, b] of [[c - .06, c + .24], [d - .24, d + .06]]) pale.slab(line(low - .16, low + .05), 'x', a, b);
    const e = [U(L - block - .09), U(L + .1)].sort((p, q) => p - q); pale.box(...e, c - .09, d + .09, zb + hi, zb + hi + .15); if (hi > .5) pale.box(...e.map((v, k) => v + (k ? -.04 : .04)), c - .05, d + .05, zb + .16, zb + .3); }
  S.nav.floors.push({ b: [Math.min(x0, x1), Math.max(x0, x1), y0, y1], a: 'x', z: way > 0 ? G + z0 : G + z1, z2: way > 0 ? G + z1 : G + z0 });
}

// One step of a platform in the manner of the city: a sloping foot, and over it an upright panel in a raised frame.
function tier(S, G, x0, x1, y0, y1, z0, z1, { gap, heads } = {}) {
  const red = S.mesh('sun-pyramid', 'sunred'), dark = S.mesh('sun-pyramid', 'sundark'), pale = S.mesh('sun-pyramid', 'plaster'), jade = S.mesh('sun-pyramid', 'jade'), h = z1 - z0, foot = h * .42, lean = foot * .42, f = .34, deep = .34, zf = G + z0 + foot, zt = G + z1;
  const o = [[x0 - lean, y0 - lean], [x1, y0 - lean], [x1, y1 + lean], [x0 - lean, y1 + lean]], i = [[x0 + .30, y0 + .30], [x1, y0 + .30], [x1, y1 - .30], [x0 + .30, y1 - .30]];
  for (const [a, b] of [[3, 0], [0, 1], [2, 3]]) red.quad([...o[a], G + z0], [...o[b], G + z0], [...i[b], zf], [...i[a], zf]);
  dark.box(x0 + deep, x1, y0 + deep, y1 - deep, zf, zt - .02); // the panel
  const band = (a, b, c, d, e, g) => red.box(a, b, c, d, e, g);
  for (const [e, g] of [[zf, zf + f], [zt - f, zt]]) { band(x0, x0 + deep + .02, y0, y1, e, g); band(x0, x1, y0, y0 + deep + .02, e, g); band(x0, x1, y1 - deep - .02, y1, e, g); }
  for (const y of [y0, y1 - f, ...(gap ? [C - gap - f, C + gap] : [])]) band(x0, x0 + deep + .02, y, y + f, zf + f, zt - f);
  pale.quad([x0, y0, zt + .012], [x1, y0, zt + .012], [x1, y1, zt + .012], [x0, y1, zt + .012]);
  const disc = () => new Geo().lathe([[.118, 0], [.10, .035], [.058, .035], [.055, .05], [.0001, .05]], 18);
  for (const z of [zf + f / 2, zt - f / 2]) for (let y = y0 + .5; y < y1 - .3; y += .62) if (!gap || Math.abs(y - C) > gap) S.put('sun-pyramid', 'jade', 'disc', () => lie(disc()), { x: x0, y, z }, null, 60);
  if (heads) for (const s of [-1, 1]) { const a = gap + .9, b = (y1 - y0) / 2 - 1.0, n = Math.max(1, Math.round((b - a) / 2.6)); for (let k = 0; k <= n; k++) { const y = C + s * mix(a, b, k / n); S.statue('sun-pyramid', 'andesite', k % 2 ? 'serpent' : 'jaguar', { x: x0 + deep, y, z: (zf + zt) / 2, rot: Math.PI }, 60); } }
}

// A step and hook in low relief on a wall that faces west: one of the common patterns of the city. s: its height in metres.
const fret = (g, x, y, z, s, m = 1, deep = .05) => { for (const [a, b, c, d] of [[0, 1, 0, .2], [.2, 1, .2, .4], [.4, 1, .4, .6], [.8, 1, .6, 1], [.45, .8, .82, 1], [.45, .62, .68, .82]]) g.box(x - deep, x, y + (m > 0 ? a : -b) * s, y + (m > 0 ? b : -a) * s, z + c * s, z + d * s); };

export function sun(S, G) {
  const red = S.mesh('sun-pyramid', 'sunred'), pale = S.mesh('sun-pyramid', 'plaster');
  // the rims of the stages, pale against the red
  for (const [f, [a, b, c, d], , z] of STAGES) { void f; for (const q of [[a - .4, b + .4, c - .4, c + 1.0], [a - .4, b + .4, d - 1.0, d + .4], [a - .4, a + 1.0, c, d], [b - 1.0, b + .4, c, d]]) pale.box(...q, G + z - .7, G + z + .18); }
  // a frame in low relief along the head and the foot of every slope: two pale lines with a dark band between them
  { const dark = S.mesh('sun-pyramid', 'sundark'), ring = ([a, b, c, d]) => [[a, c], [b, c], [b, d], [a, d]], strip = (g, [f, t, z0, z1], a, b, out) => { const p = ring(f), q = ring(t), cx = (f[0] + f[1]) / 2, cy = (f[2] + f[3]) / 2, run = f[1] - t[1], l = Math.hypot(run, z1 - z0), nx = (z1 - z0) / l * out, nz = run / l * out, at = (i, v, on) => { const x = mix(p[i][0], q[i][0], v), y = mix(p[i][1], q[i][1], v); return [x + Math.sign(x - cx) * nx * on, y + Math.sign(y - cy) * nx * on, G + mix(z0, z1, v) + nz * on]; };
    for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; g.quad(at(i, a, 1), at(j, a, 1), at(j, b, 1), at(i, b, 1)); g.quad(at(i, a, 0), at(j, a, 0), at(j, a, 1), at(i, a, 1)); g.quad(at(i, b, 1), at(j, b, 1), at(j, b, 0), at(i, b, 0)); } };
    for (const s of STAGES) { strip(pale, s, .835, .85, .3); strip(dark, s, .85, .915, .1); strip(pale, s, .915, .93, .3); strip(dark, s, .004, .06, .16); strip(pale, s, .06, .073, .26); } }
  // the middle platform before the first stage: four steps, with a stair up its front; its top runs back to the first terrace
  const gap = 7.5, n = 4, H = 16.5;
  for (let k = 0; k < n; k++) tier(S, G, SUN.front + 1.2 + k * 3.4, -606 + k * 1.2, C - 21 + k * 1.5, C + 21 - k * 1.5, H * k / n, H * (k + 1) / n, { gap: gap + 1.6, heads: true });
  const T = [SUN.front + 1.2 + 3 * 3.4, -596, C - 16.5, C + 16.5]; pale.quad([T[0], T[2], G + H + .03], [T[1], T[2], G + H + .03], [T[1], T[3], G + H + .03], [T[0], T[3], G + H + .03]); S.floor(...T, G + H + .03);
  flight(S, G, SUN.front - 11, T[0] + .5, C - gap, C + gap, 0, H, 1.6);
  for (const y of [C - 68, C + 68]) for (let k = 0; k < 2; k++) { const w = 8 - k * 1.4; tier2(S, G, SUN.front + 12 + k * 3, -618 + k * 5, y - w, y + w, k * 3.4, (k + 1) * 3.4); for (const z of [k * 3.4 + 1.6, k * 3.4 + 3.23]) for (let v = y - w + .5; v < y + w - .3; v += .75) S.put('sun-pyramid', 'jade', 'disc', () => lie(new Geo().lathe([[.118, 0], [.10, .035], [.058, .035], [.055, .05], [.0001, .05]], 18)), { x: SUN.front + 12 + k * 3, y: v, z: G + z }, null, 60); } // the two smaller platforms at its sides
  // the great stair over the second, third and fourth stages
  STAGES.slice(1).forEach(([f, t, z0, z1], i) => flight(S, G, f[0] - 1.2, t[0] + .3, C - [13, 10.5, 8][i], C + [13, 10.5, 8][i], z0 + .1, z1 + .1, 1.4));
  for (const [f, , , z] of [STAGES[1], STAGES[2], STAGES[3]].map((s, i) => [s[0], 0, 0, STAGES[i][3]])) S.floor(f[0] - 8, f[0] + .5, C - 40, C + 40, G + z + .1);
  // the great platform round it, 6 m high; a broad stair leads over its west side, from the street to the square
  const out = [SUN.west, SUN.inner, C - 187.5, C + 187.5]; const east = SUN.cx + 187.5;
  // the faces only, with no red top under the pale one: from far away it would show through
  const wall = (x0, x1, y0, y1) => { const P = (x, y, z) => [x, y, z], lo = G - 1, hi = G + 5.62; red.quad(P(x0, y0, lo), P(x1, y0, lo), P(x1, y0, hi), P(x0, y0, hi)); red.quad(P(x1, y1, lo), P(x0, y1, lo), P(x0, y1, hi), P(x1, y1, hi)); red.quad(P(x0, y1, lo), P(x0, y0, lo), P(x0, y0, hi), P(x0, y1, hi)); red.quad(P(x1, y0, lo), P(x1, y1, lo), P(x1, y1, hi), P(x1, y0, hi)); };
  const faces = { red, dark: S.mesh('sun-pyramid', 'sundark'), pale }; void wall;
  const bank = (a, b, c, d, long = [a, b, c, d]) => { const [e, f, g, h] = long; storey(faces, long, G, G + 3, 0); storey(faces, [e + .9, f - .9, g + .9, h - .9], G + 3, G + 5.8, 0); red.box(...long, G - 3, G + .02); const nx = Math.max(1, Math.round((b - a) / 30)), ny = Math.max(1, Math.round((d - c) / 30)); for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) { const q = [mix(a, b, i / nx), mix(a, b, (i + 1) / nx), mix(c, d, j / ny), mix(c, d, (j + 1) / ny)]; pale.quad([q[0] + (i ? 0 : .9), q[2] + (j ? 0 : .9), G + 6], [q[1] - (i < nx - 1 ? 0 : .9), q[2] + (j ? 0 : .9), G + 6], [q[1] - (i < nx - 1 ? 0 : .9), q[3] - (j < ny - 1 ? 0 : .9), G + 6], [q[0] + (i ? 0 : .9), q[3] - (j < ny - 1 ? 0 : .9), G + 6]); } S.floor(a, b, c, d, G + 6); };
  bank(...out); for (const y of [C - 187.5, C + 152.5]) bank(SUN.inner - 2.8, east, y, y + 35, [SUN.inner - 4, east, y, y + 35]); bank(east - 35, east, C - 155.3, C + 155.3, [east - 35, east, C - 156, C + 156]);
  flight(S, G, SUN.west - 9, SUN.west, C - 20, C + 20, 0, 6, 1.6); flight(S, G, SUN.inner, SUN.inner + 9, C - 20, C + 20, 0, 6, 1.6, -1);
  // the floor of the square, and a low altar in its middle
  const fl = S.mesh('sun-pyramid', 'courtfloor'); for (let i = 0; i < 10; i++) for (let j = 0; j < 9; j++) { const x = k => mix(SUN.inner, east - 35, k / 10), y = k => mix(C - 152.5, C + 152.5, k / 9); fl.quad([x(i), y(j), G + .12], [x(i + 1), y(j), G + .12], [x(i + 1), y(j + 1), G + .12], [x(i), y(j + 1), G + .12]); } S.floor(SUN.inner, -600, C - 152.5, C + 152.5, G + .12);
  for (const y of [C - 58, C + 58]) { red.ring([[-690, y - 4], [-682, y - 4], [-682, y + 4], [-690, y + 4]], G, G + 1.0); pale.box(-690.1, -681.9, y - 4.1, y + 4.1, G + 1.0, G + 1.25); }
  top(S, G + SUN.high);
  crowd(S, G);
}
function tier2(S, G, x0, x1, y0, y1, z0, z1) { const c = SUN.cy; void c; const red = S.mesh('sun-pyramid', 'sunred'), dark = S.mesh('sun-pyramid', 'sundark'), pale = S.mesh('sun-pyramid', 'plaster'), zf = G + mix(z0, z1, .42), zt = G + z1, l = .6; const o = [[x0 - l, y0 - l], [x1, y0 - l], [x1, y1 + l], [x0 - l, y1 + l]], i = [[x0 + .3, y0 + .3], [x1, y0 + .3], [x1, y1 - .3], [x0 + .3, y1 - .3]]; for (const [a, b] of [[3, 0], [0, 1], [2, 3]]) red.quad([...o[a], G + z0], [...o[b], G + z0], [...i[b], zf], [...i[a], zf]); dark.box(x0 + .34, x1, y0 + .34, y1 - .34, zf, zt - .02); for (const [e, g] of [[zf, zf + .34], [zt - .34, zt]]) { red.box(x0, x0 + .36, y0, y1, e, g); red.box(x0, x1, y0, y0 + .36, e, g); red.box(x0, x1, y1 - .36, y1, e, g); } for (const y of [y0, y1 - .34]) red.box(x0, x0 + .36, y, y + .34, zf, zt); pale.quad([x0, y0, zt + .01], [x1, y0, zt + .01], [x1, y1, zt + .01], [x0, y1, zt + .01]); }

// The top: a floor of plaster, a temple that faces west, the old god of fire with his bowl, two slabs of green stone.
function top(S, z) {
  const el = 'sun-top', [x0, x1, y0, y1] = SUN.top, red = S.mesh(el, 'redplaster'), pale = S.mesh(el, 'plaster'), dark = S.mesh(el, 'plainred'), wood = S.mesh(el, 'timber'), fl = S.mesh(el, 'step');
  fl.quad([x0 + .2, y0 + .2, z + .19], [x1 - .2, y0 + .2, z + .19], [x1 - .2, y1 - .2, z + .19], [x0 + .2, y1 - .2, z + .19]); S.floor(x0, x1, y0, y1, z + .19); const F = z + .19;
  // its base: a sloping foot and a panel, with four steps to the west
  const B = [-522.5, -504, C - 8.5, C + 8.5], b = 1.5, l = .5; const o = [[B[0] - l, B[2] - l], [B[1] + l, B[2] - l], [B[1] + l, B[3] + l], [B[0] - l, B[3] + l]], i = [[B[0] + .2, B[2] + .2], [B[1] - .2, B[2] + .2], [B[1] - .2, B[3] - .2], [B[0] + .2, B[3] - .2]];
  o.forEach((p, k) => { const j = (k + 1) % 4; red.quad([...p, F], [...o[j], F], [...i[j], F + .7], [...i[k], F + .7]); }); dark.box(B[0] + .25, B[1] - .25, B[2] + .25, B[3] - .25, F + .7, F + b); for (const [e, g] of [[.7, .9], [1.3, 1.5]]) red.box(...B, F + e, F + g); pale.quad([B[0], B[2], F + b + .01], [B[1], B[2], F + b + .01], [B[1], B[3], F + b + .01], [B[0], B[3], F + b + .01]); S.floor(...B, F + b + .01);
  // rings along its frame, steps and hooks in its panels, and a red line painted round the floor
  const rings = (x, y2, y3, z2, step, r) => { for (let y = y2; y <= y3 + .01; y += step) S.put(el, 'jade', 'ring' + r, () => lie(new Geo().lathe([[r, 0], [r * .87, .035], [r * .46, .035], [r * .43, .06], [.0001, .06]], 18)), { x, y, z: z2 }, null, 60); };
  for (const s of [-1, 1]) { const p = [C + s * 5.95 - 2.35, C + s * 5.95 + 2.35]; rings(B[0], ...p, F + 1.4, .47, .075); for (let k = 0; k < 9; k++) fret(pale, B[0] + .25, p[0] + .1 + k * .52, F + .92, .36, 1, .06); }
  for (const [w, a, g] of [[.32, .5, red], [.10, 1.0, S.mesh(el, 'plainred')]]) { const X0 = x0 + a, X1 = x1 - a, Y0 = y0 + a, Y1 = y1 - a; for (const [p, q, u, v] of [[X0, X1, Y0, Y0 + w], [X0, X1, Y1 - w, Y1], [X0, X0 + w, Y0 + w, Y1 - w], [X1 - w, X1, Y0 + w, Y1 - w]]) for (const [c, d] of u < C - 8 && v > C + 8 && p < -530 ? [[u, C - 8], [C + 8, v]] : [[u, v]]) g.quad([p, c, F + .012], [q, c, F + .012], [q, d, F + .012], [p, d, F + .012]); }
  const st = S.mesh(el, 'step'); for (let k = 0; k < 5; k++) st.box(B[0] - 2.0 + k * .4, B[0] + .1, C - 2.6, C + 2.6, F + k * .3, F + (k + 1) * .3 + .012); S.nav.floors.push({ b: [B[0] - 2, B[0], C - 2.6, C + 2.6], a: 'x', z: F, z2: F + b }); for (const s of [-1, 1]) red.box(B[0] - 2.2, B[0] + .1, s > 0 ? C + 2.6 : C - 3.3, s > 0 ? C + 3.3 : C - 2.6, F, F + b + .12);
  // walls with a porch of two pillars, a flat roof, and stepped stones along its edge
  const W = [-518.6, -505.4, C - 7, C + 7], f = F + b, h = 4.2, t = .75, wall = (a, c, d, e, k = 0, m = h) => { red.box(a, c, d, e, f + k, f + m); S.solid(a, c, d, e, f, f + h); };
  wall(W[1] - t, W[1], W[2], W[3]); wall(W[0], W[1], W[2], W[2] + t); wall(W[0], W[1], W[3] - t, W[3]); const mid = W[0] + 4.6; wall(mid, mid + t, W[2], C - 1.4); wall(mid, mid + t, C + 1.4, W[3]); red.box(mid, mid + t, C - 1.4, C + 1.4, f + 2.8, f + h); wood.box(mid - .06, mid + t + .06, C - 1.8, C + 1.8, f + 2.6, f + 2.82);
  for (const y of [C - 2.7, C + 2.7]) { red.box(W[0], W[0] + 1.0, y - .5, y + .5, f, f + h); pale.box(W[0] - .03, W[0] + 1.03, y - .53, y + .53, f + .9, f + 1.15); S.solid(W[0], W[0] + 1, y - .5, y + .5, f, f + h); }
  pale.box(W[0] - .05, W[1] + .05, W[2] - .05, W[3] + .05, f, f + .35); // a pale foot
  // the pillars and the front corners: a pale frame round a dark field with three rings, on the three sides one sees
  { const X = W[0]; for (const [y, w] of [[C - 2.7, .5], [C + 2.7, .5], [W[2] + t / 2, t / 2], [W[3] - t / 2, t / 2]]) { const a = y - w + .07, c = y + w - .07; for (const q of [[a, a + .08, 1.4, 3.9], [c - .08, c, 1.4, 3.9], [a, c, 1.4, 1.48], [a, c, 3.82, 3.9]]) pale.box(X - .035, X, q[0], q[1], f + q[2], f + q[3]); dark.box(X - .012, X, a + .08, c - .08, f + 1.48, f + 3.82); for (const z2 of [1.95, 2.65, 3.35]) S.put(el, 'jade', 'eye', () => lie(new Geo().lathe([[w * .5, 0], [w * .43, .04], [w * .24, .04], [w * .22, .07], [.0001, .07]], 20)), { x: X - .01, y, z: f + z2 }, null, 60); }
    // the side walls and the back: a sloping foot, and a framed panel with a dark field
    for (const s of [-1, 1]) { const y = s > 0 ? W[3] : W[2], o = s * .32, p = (x, u, z2) => [x, y + u, f + z2], q = [p(W[0], o, .35), p(W[1], o, .35), p(W[1], 0, 1.3), p(W[0], 0, 1.3)]; red.quad(...(s > 0 ? q.reverse() : q)); for (const [a, c, z2, z3] of [[W[0] + .5, W[1] - .5, 1.6, 1.76], [W[0] + .5, W[1] - .5, 3.7, 3.86], [W[0] + .5, W[0] + .66, 1.76, 3.7], [W[1] - .66, W[1] - .5, 1.76, 3.7]]) pale.box(a, c, s > 0 ? y : y - .06, s > 0 ? y + .06 : y, f + z2, f + z3); dark.box(W[0] + .66, W[1] - .66, s > 0 ? y : y - .015, s > 0 ? y + .015 : y, f + 1.76, f + 3.7); }
    { const x = W[1], q = [[x + .32, W[2], f + .35], [x + .32, W[3], f + .35], [x, W[3], f + 1.3], [x, W[2], f + 1.3]]; red.quad(...q); for (const [a, c, z2, z3] of [[W[2] + .5, W[3] - .5, 1.6, 1.76], [W[2] + .5, W[3] - .5, 3.7, 3.86], [W[2] + .5, W[2] + .66, 1.76, 3.7], [W[3] - .66, W[3] - .5, 1.76, 3.7]]) pale.box(x, x + .06, a, c, f + z2, f + z3); dark.box(x, x + .015, W[2] + .66, W[3] - .66, f + 1.76, f + 3.7); }
    // the wall behind the porch: a border of steps and hooks round the door, and a line along the foot
    const m = mid; for (const s of [-1, 1]) { for (let k = 0; k < 6; k++) fret(pale, m, C + s * 1.95, f + .75 + k * .46, .38, s, .035); pale.box(m - .03, m, s > 0 ? C + 2.5 : W[2] + t, s > 0 ? W[3] - t : C - 2.5, f + .75, f + .83); pale.box(m - .03, m, s > 0 ? C + 2.5 : W[2] + t, s > 0 ? W[3] - t : C - 2.5, f + 3.42, f + 3.5); for (let k = 0; k < 3; k++) S.put(el, 'jade', 'shield', () => lie(new Geo().lathe([[.52, 0], [.47, .04], [.36, .04], [.34, .02], [.22, .02], [.20, .07], [.09, .09], [.0001, .09]], 32)), { x: m, y: C + s * (3.2 + k * 1.28), z: f + 2.1 }, null, 60); } }
  wood.box(W[0] - .1, W[0] + 1.1, W[2], W[3], f + h, f + h + .35); red.box(W[0] - .3, W[1] + .3, W[2] - .3, W[3] + .3, f + h + .35, f + h + 1.35); pale.box(W[0] - .42, W[1] + .42, W[2] - .42, W[3] + .42, f + h + 1.35, f + h + 1.6);
  S.mesh(el, 'plaster').box(W[0] + .02, W[1] - .02, W[2] + .02, W[3] - .02, f + h - .02, f + h + .3); for (let y = W[2] + .6; y < W[3]; y += .75) S.put(el, 'rafter', 'beam', () => new Geo().bar([[W[0] - .55, 0, 0], [mid + .2, 0, 0]], .10, 10), { x: 0, y, z: f + h - .10 });
  // under and over the rings of the roof: a fringe of feathers, green and white by turns, and a row of small pale squares
  { const y0 = W[2] - .3, y1 = W[3] + .3, x0 = W[0] - .3, x1 = W[1] + .3, jade = S.mesh(el, 'jade'), n = 47, m = 45, at = f + h + .35; for (let k = 0; k < n; k++) { const y = y0 + (y1 - y0) * (k + .5) / n, g = k % 2 ? jade : pale; g.box(x0 - .05, x0 + .02, y - .125, y + .125, at - .02, at + .27); } for (let k = 0; k < m; k++) { const x = x0 + (x1 - x0) * (k + .5) / m, g = k % 2 ? jade : pale; for (const [a, c] of [[y0 - .05, y0 + .02], [y1 - .02, y1 + .05]]) g.box(x - .12, x + .12, a, c, at - .02, at + .27); }
    pale.box(x0 - .06, x1 + .06, y0 - .06, y1 + .06, at + .27, at + .33); for (let k = 0; k < 28; k++) pale.box(x0 - .04, x0 + .02, y0 + (y1 - y0) * (k + .5) / 28 - .09, y0 + (y1 - y0) * (k + .5) / 28 + .09, at + .82, at + .94); }
  for (let k = 0; k < 14; k++) S.put(el, 'jade', 'round', () => lie(new Geo().lathe([[.23, 0], [.20, .03], [.105, .03], [.10, .06], [.0001, .06]], 20)), { x: W[0] - .3, y: W[2] + .55 + k * .99, z: f + h + .85 });
  const merlon = () => { const g = new Geo(), s = [[.62, 0, .32], [.42, .32, .62], [.22, .62, .92]]; for (const [w, a, c] of s) g.box(-.14, .14, -w, w, a, c); return g; }, inlay = () => { const g = new Geo(); for (const [w, a, c] of [[.46, .07, .26], [.27, .26, .56], [.10, .56, .82]]) { g.box(-.17, -.13, -w, w, a, c); } return g; };
  for (let y = W[2] + .3; y < W[3]; y += 1.68) S.put(el, 'redplaster', 'inlay', inlay, { x: W[0] - .1, y, z: f + h + 1.6 }); for (let y = W[2] + .3; y < W[3]; y += 1.68) S.put(el, 'jade', 'spot', () => lie(new Geo().lathe([[.13, 0], [.11, .03], [.05, .03], [.0001, .04]], 14)), { x: W[0] - .27, y, z: f + h + 1.82 }, null, 60);
  for (let y = W[2] + .3; y < W[3]; y += 1.68) for (const x of [W[0] - .1, W[1] + .1]) S.put(el, 'plaster', 'merlon', merlon, { x, y, z: f + h + 1.6 }); for (let x = W[0] + 1.6; x < W[1] - .8; x += 1.68) for (const y of [W[2] - .1, W[3] + .1]) S.put(el, 'plaster', 'merlon', merlon, { x, y, z: f + h + 1.6, rot: Math.PI / 2 });
  // the old god, on a low block before the steps, with fire on his head; the green slabs stand at both sides
  const A = [-529.2, C]; red.box(A[0] - 0.9, A[0] + 0.9, A[1] - 0.9, A[1] + 0.9, F, F + .62); pale.box(A[0] - 0.96, A[0] + 0.96, A[1] - 0.96, A[1] + 0.96, F + .62, F + .76); S.solid(A[0] - .96, A[0] + .96, A[1] - .96, A[1] + .96, F, F + 1.4);
  S.statue(el, 'andesite', 'huehue', { x: A[0], y: A[1], z: F + .76, rot: Math.PI }, 60); S.put(el, 'flame', 'flame', () => new Geo().lathe([[.0001, 1.31], [.15, 1.30], [.13, 1.335], [.06, 1.36], [.0001, 1.365]], 18), { x: A[0], y: A[1], z: F + .76 + .575 - 1.31, s: 1 });
  const slab = (w, d, hi, sd) => { const g = new Geo(), N = 24; g.sheet(N, 30, (a, v) => { const q = a * Math.PI * 2, e = 1 - .10 * v - .55 * Math.max(0, v - .9) ** 1.4 * 3, r = (Math.abs(Math.cos(q)) ** 5 + Math.abs(Math.sin(q)) ** 5) ** -.2, wob = 1 + .03 * Math.sin(q * 3 + v * 5 + sd) + .02 * Math.sin(q * 7 - v * 11); return [Math.cos(q) * r * d * e * wob, Math.sin(q) * r * w * e * wob, hi * v]; }); g.cap(Array.from({ length: N }, (_, k) => { const q = k / N * Math.PI * 2, e = .765, r = (Math.abs(Math.cos(q)) ** 5 + Math.abs(Math.sin(q)) ** 5) ** -.2; return [Math.cos(q) * r * d * e, Math.sin(q) * r * w * e]; }), hi); return g; };
  S.put(el, 'greenstone', 'slab', () => slab(.42, .16, 2.36, 1), { x: -526.2, y: C + 5.2, z: F }); S.put(el, 'greenstone', 'slab2', () => slab(.30, .13, 1.30, 4), { x: -526.2, y: C - 5.2, z: F }); for (const s of [1, -1]) S.post(-526.2, C + 5.2 * s, .45, F, F + 2.4);
}

// People in the square, on the stairs and on the top, and incense on the altars. All of it is ours.
function crowd(S, G) {
  const el = 'square-people', F = G + .12, R = random(31), T = G + SUN.high + .19, who = (n, x, y, tx, ty, z = F) => { S.statue(el, 'person', n, { x, y, z, rot: Math.atan2(ty - y, tx - x) }, 30); S.post(x, y, .27, z - .2, z + 1.7); }, all = ['speaker', 'elder', 'farmer', 'weaver', 'mother'];
  const lane = (path, speed, n, gap, off = [-.9, .8, 0, 1.3]) => { const P = []; for (let i = 1; i < path.length; i++) { const [a, b] = [path[i - 1], path[i]], m = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 6)); for (let k = i > 1 ? 1 : 0; k <= m; k++) P.push([0, 1, 2].map(j => +mix(a[j], b[j], k / m).toFixed(2))); } S.troupes.push({ path: P, speed, who: Array.from({ length: n }, (_, i) => [all[(i * 3 + n) % 5], i * gap + (i % 3) * 2.3, off[i % off.length]]) }); };
  // small groups that talk or look up
  for (const [x, y, n] of [[-688, C + 26, 3], [-679, C - 31, 4], [-668, C + 44, 3], [-694, C - 58, 2], [-672, C - 74, 3], [-690, C + 84, 3], [-664, C + 24.5, 2], [-701, C - 12, 2]]) { const t = R() * 6; for (let k = 0; k < n; k++) { const a = t + k * 6.283 / n + R() * .5, q = .75 + R() * .35; who(all[Math.floor(R() * 5)], x + Math.cos(a) * q, y + Math.sin(a) * q, n > 2 || k ? x : x - 9, y); } }
  for (const y of [C - 58, C + 58]) for (let k = 0; k < 3; k++) who(['mother', 'elder', 'weaver'][k], -693.4 - k * .3, y - 2 + k * 2, -686, y); // before the altars
  lane([[-704, C - 100, F], [-684, C - 40, F], [-676, C + 40, F], [-700, C + 110, F]], .85, 9, 15); lane([[-662, C + 120, F], [-690, C + 30, F], [-697, C - 30, F], [-664, C - 120, F]], .8, 8, 17); lane([[-716, C - 160, G + 6], [-720, C - 60, G + 6], [-720, C + 60, G + 6], [-716, C + 160, G + 6]], .75, 7, 21);
  const fire = (x, y, z, s, h, r) => { S.put('sun-pyramid', 'flame', 'coals' + s, () => new Geo().lathe([[.0001, 1.31], [.15, 1.30], [.13, 1.335], [.06, 1.36], [.0001, 1.365]].map(([q, u]) => [q * s, u]), 18), { x, y, z: z - 1.31 }); /* the viewer sets its flame 1.31 m above the foot, whatever the size */ (S.nav.smoke ||= []).push([x, y, z, h, r]); };
  const bowl = () => new Geo().lathe([[.0001, 0], [.24, 0], [.20, .06], [.11, .14], [.12, .24], [.30, .36], [.36, .50], [.32, .50], [.26, .42], [.0001, .40]], 28);
  for (const y of [C - 58, C + 58]) { S.put('sun-pyramid', 'andesite', 'censer', bowl, { x: -686, y, z: G + 1.25 }); fire(-686, y, G + 1.68, 1.2, 7, .34); }
  for (const s of [-1, 1]) { const x = SUN.front + 1.2 + 3 * 3.4 + 1.6, y = C + s * 12.5, z = G + 16.53; S.put('sun-pyramid', 'andesite', 'censer', bowl, { x, y, z, s: 1.5 }); fire(x, y, z + .64, 1.7, 11, .5); }
  S.nav.smoke.push([-529.2, C, T + 1.45, 6, .26]);
  for (const s of [-1, 1]) { const x = -535.7, y = C + s * 16.9; S.mesh('sun-top', 'redplaster').box(x - .55, x + .55, y - .55, y + .55, T, T + .55); S.mesh('sun-top', 'plaster').box(x - .62, x + .62, y - .62, y + .62, T + .55, T + .68); S.put('sun-pyramid', 'andesite', 'censer', bowl, { x, y, z: T + .68, s: 1.15 }); fire(x, y, T + 1.17, 1.25, 9, .36); S.solid(x - .62, x + .62, y - .62, y + .62, T, T + 1.5); }
who('mother', -523.6, C - 6.2, -529.2, C, T); who('farmer', -524.4, C + 7.4, -529.2, C, T); // the priest and the keeper of the fire are fetched near the top (crews in place.json)
}
