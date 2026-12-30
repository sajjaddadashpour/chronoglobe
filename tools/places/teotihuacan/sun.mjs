// The Pyramid of the Sun from close by, about 500 CE: its west front with the stairs, the platform built on to it, the square before it and the
// temple on top. model.mjs calls it. Known (Sarabia 2020; the finds of 2012): four stages, 66 m and more, a facing of volcanic stone under thick plaster,
// a broad stair on the west side from the second to the fourth stage, three platforms built on to the first stage with stone cats, feathered serpents and
// wall paintings, a great platform 6 m high round it, and on top a base, probably of a temple, with the old god of fire and slabs of green stone under it.
// Ours: every size below that is not in that list, the red (we follow other walls of the city), the pattern of the platforms, and the temple.
import { Geo } from '../lib.mjs';

export const SUN = { cx: -518.7, cy: -292.4, west: -735, inner: -707, front: -659, top: [-537.4, -499.9, -310.7, -274], high: 66 };
export const STAGES = [
  [[-631.8, -405.5, -403.8, -180.9], [-603.5, -433.8, -376, -208.7], 0, 16.5], [[-596.5, -440.8, -368.9, -215.8], [-575.3, -462.1, -348.1, -236.6], 16.5, 33],
  [[-568.2, -469.1, -341.1, -243.6], [-550.5, -486.9, -323.7, -261], 33, 49.5], [[-547, -490.4, -320.2, -264.5], [-537.4, -499.9, -310.7, -274], 49.5, 66]];
const mix = (a, b, t) => a + (b - a) * t, C = SUN.cy;
export const materials = { step: { colour: 'c9b79c', surface: 'plaster', rough: .9 }, jade: { colour: '5d8f78', surface: 'plaster', rough: .5 }, greenstone: { colour: '6f8671', surface: 'limestone', rough: .5 }, andesite: { colour: 'ffffff', surface: 'cloth', rough: .9 } };

const lie = g => { const q = new Geo(); q.i = [...g.i]; for (let k = 0; k < g.p.length; k += 3) { q.p.push(-g.p[k + 2], g.p[k + 1], g.p[k]); q.n.push(-g.n[k + 2], g.n[k + 1], g.n[k]); } return q; }; // a turned disc laid against a wall that faces west

// A stair that climbs towards the east between two sloping walls: real steps, about 30 cm each.
function flight(S, G, x0, x1, y0, y1, z0, z1, side = 1.5, way = 1) {
  const st = S.mesh('sun-pyramid', 'step'), red = S.mesh('sun-pyramid', 'redplaster'), pale = S.mesh('sun-pyramid', 'plaster'), n = Math.round((z1 - z0) / .30), X = t => way > 0 ? mix(x0, x1, t) : mix(x1, x0, t), Z = t => G + mix(z0, z1, t);
  for (let k = 0; k < n; k++) { const a = X(k / n), b = X((k + 1) / n), za = Z(k / n), zb = Z((k + 1) / n), q = way > 0 ? [[a, y1], [a, y0]] : [[a, y0], [a, y1]]; st.quad([...q[0], za], [...q[1], za], [...q[1], zb], [...q[0], zb]); st.quad([Math.min(a, b), y0, zb], [Math.max(a, b), y0, zb], [Math.max(a, b), y1, zb], [Math.min(a, b), y1, zb]); }
  for (const s of [-1, 1]) { const c = s > 0 ? y1 : y0 - side, d = c + side, lift = 1.05, foot = X(-1.4 / Math.abs(x1 - x0)), P = (x, y, z) => [x, y, z], za = G + z0, zb = G + z1, e = X(1), up = [foot, X(0), e], [f] = up;
    const body = (g, y2, y3, l, w) => { const lo = za + l, hi = zb + l; const quad = (...p) => way > 0 ? g.quad(...p) : g.quad(...p.reverse()); quad(P(f, y2, lo), P(e, y2, hi), P(e, y3, hi), P(f, y3, lo)); quad(P(f, y3, za - .5), P(f, y3, lo), P(e, y3, hi), P(e, y3, zb - w)); quad(P(f, y2, za - .5), P(e, y2, zb - w), P(e, y2, hi), P(f, y2, lo)); quad(P(f, y3, za - .5), P(f, y2, za - .5), P(f, y2, lo), P(f, y3, lo)); quad(P(e, y2, zb - w), P(e, y3, zb - w), P(e, y3, hi), P(e, y2, hi)); };
    body(red, c, d, lift, 4); body(pale, c - .06, c + .30, lift + .05, .3); body(pale, d - .30, d + .06, lift + .05, .3); }
  S.nav.floors.push({ b: [Math.min(x0, x1), Math.max(x0, x1), y0, y1], a: 'x', z: way > 0 ? G + z0 : G + z1, z2: way > 0 ? G + z1 : G + z0 });
}

// One step of a platform in the manner of the city: a sloping foot, and over it an upright panel in a raised frame.
function tier(S, G, x0, x1, y0, y1, z0, z1, { gap, heads } = {}) {
  const red = S.mesh('sun-pyramid', 'redplaster'), dark = S.mesh('sun-pyramid', 'plainred'), pale = S.mesh('sun-pyramid', 'plaster'), jade = S.mesh('sun-pyramid', 'jade'), h = z1 - z0, foot = h * .42, lean = foot * .42, f = .34, deep = .34, zf = G + z0 + foot, zt = G + z1;
  const o = [[x0 - lean, y0 - lean], [x1, y0 - lean], [x1, y1 + lean], [x0 - lean, y1 + lean]], i = [[x0 + .30, y0 + .30], [x1, y0 + .30], [x1, y1 - .30], [x0 + .30, y1 - .30]];
  for (const [a, b] of [[3, 0], [0, 1], [2, 3]]) red.quad([...o[a], G + z0], [...o[b], G + z0], [...i[b], zf], [...i[a], zf]);
  dark.box(x0 + deep, x1, y0 + deep, y1 - deep, zf, zt - .02); // the panel
  const band = (a, b, c, d, e, g) => red.box(a, b, c, d, e, g);
  for (const [e, g] of [[zf, zf + f], [zt - f, zt]]) { band(x0, x0 + deep + .02, y0, y1, e, g); band(x0, x1, y0, y0 + deep + .02, e, g); band(x0, x1, y1 - deep - .02, y1, e, g); }
  for (const y of [y0, y1 - f, ...(gap ? [C - gap - f, C + gap] : [])]) band(x0, x0 + deep + .02, y, y + f, zf + f, zt - f);
  pale.quad([x0, y0, zt + .012], [x1, y0, zt + .012], [x1, y1, zt + .012], [x0, y1, zt + .012]);
  const disc = () => new Geo().lathe([[.0001, .05], [.055, .05], [.058, .035], [.10, .035], [.118, 0]], 18);
  for (const z of [zf + f / 2, zt - f / 2]) for (let y = y0 + .5; y < y1 - .3; y += .62) if (!gap || Math.abs(y - C) > gap) S.put('sun-pyramid', 'jade', 'disc', () => lie(disc()), { x: x0, y, z }, null, 60);
  if (heads) for (const s of [-1, 1]) { const a = gap + .9, b = (y1 - y0) / 2 - 1.0, n = Math.max(1, Math.round((b - a) / 2.6)); for (let k = 0; k <= n; k++) { const y = C + s * mix(a, b, k / n); S.statue('sun-pyramid', 'andesite', k % 2 ? 'serpent' : 'jaguar', { x: x0 + deep, y, z: (zf + zt) / 2, rot: Math.PI }, 60); } }
}

export function sun(S, G) {
  const red = S.mesh('sun-pyramid', 'redplaster'), pale = S.mesh('sun-pyramid', 'plaster');
  // the rims of the stages, pale against the red
  for (const [f, [a, b, c, d], , z] of STAGES) { void f; for (const q of [[a - .4, b + .4, c - .4, c + 1.0], [a - .4, b + .4, d - 1.0, d + .4], [a - .4, a + 1.0, c, d], [b - 1.0, b + .4, c, d]]) pale.box(...q, G + z - .7, G + z + .18); }
  // the middle platform before the first stage: four steps, with a stair up its front; its top runs back to the first terrace
  const gap = 7.5, n = 4, H = 16.5;
  for (let k = 0; k < n; k++) tier(S, G, SUN.front + 1.2 + k * 3.4, -606 + k * 1.2, C - 21 + k * 1.5, C + 21 - k * 1.5, H * k / n, H * (k + 1) / n, { gap: gap + 1.6, heads: true });
  const T = [SUN.front + 1.2 + 3 * 3.4, -596, C - 16.5, C + 16.5]; pale.quad([T[0], T[2], G + H + .03], [T[1], T[2], G + H + .03], [T[1], T[3], G + H + .03], [T[0], T[3], G + H + .03]); S.floor(...T, G + H + .03);
  flight(S, G, SUN.front - 11, T[0] + .5, C - gap, C + gap, 0, H, 1.6);
  for (const y of [C - 68, C + 68]) for (let k = 0; k < 2; k++) { const w = 8 - k * 1.4; tier2(S, G, SUN.front + 12 + k * 3, -618 + k * 5, y - w, y + w, k * 3.4, (k + 1) * 3.4); } // the two smaller platforms at its sides
  // the great stair over the second, third and fourth stages
  STAGES.slice(1).forEach(([f, t, z0, z1], i) => flight(S, G, f[0] - 1.2, t[0] + .3, C - [13, 10.5, 8][i], C + [13, 10.5, 8][i], z0 + .1, z1 + .1, 1.4));
  for (const [f, , , z] of [STAGES[1], STAGES[2], STAGES[3]].map((s, i) => [s[0], 0, 0, STAGES[i][3]])) S.floor(f[0] - 8, f[0] + .5, C - 40, C + 40, G + z + .1);
  // the great platform round it, 6 m high; a broad stair leads over its west side, from the street to the square
  const out = [SUN.west, SUN.inner, C - 187.5, C + 187.5]; red.box(...out, G - 1, G + 5.6); pale.box(out[0] - .15, out[1] + .15, out[2] - .15, out[3] + .15, G + 5.6, G + 6); S.floor(...out, G + 6);
  flight(S, G, SUN.west - 9, SUN.west, C - 20, C + 20, 0, 6, 1.6); flight(S, G, SUN.inner, SUN.inner + 9, C - 20, C + 20, 0, 6, 1.6, -1);
  // the floor of the square, and a low altar in its middle
  const fl = S.mesh('sun-pyramid', 'courtfloor'); fl.quad([SUN.inner, C - 152.5, G + .05], [-600, C - 152.5, G + .05], [-600, C + 152.5, G + .05], [SUN.inner, C + 152.5, G + .05]); S.floor(SUN.inner, -632, C - 152.5, C + 152.5, G + .05);
  for (const y of [C - 58, C + 58]) { red.box(-690, -682, y - 4, y + 4, G, G + 1.0); pale.box(-690.1, -681.9, y - 4.1, y + 4.1, G + 1.0, G + 1.25); }
  top(S, G + SUN.high);
}
function tier2(S, G, x0, x1, y0, y1, z0, z1) { const c = SUN.cy; void c; const red = S.mesh('sun-pyramid', 'redplaster'), dark = S.mesh('sun-pyramid', 'plainred'), pale = S.mesh('sun-pyramid', 'plaster'), zf = G + mix(z0, z1, .42), zt = G + z1, l = .6; const o = [[x0 - l, y0 - l], [x1, y0 - l], [x1, y1 + l], [x0 - l, y1 + l]], i = [[x0 + .3, y0 + .3], [x1, y0 + .3], [x1, y1 - .3], [x0 + .3, y1 - .3]]; for (const [a, b] of [[3, 0], [0, 1], [2, 3]]) red.quad([...o[a], G + z0], [...o[b], G + z0], [...i[b], zf], [...i[a], zf]); dark.box(x0 + .34, x1, y0 + .34, y1 - .34, zf, zt - .02); for (const [e, g] of [[zf, zf + .34], [zt - .34, zt]]) { red.box(x0, x0 + .36, y0, y1, e, g); red.box(x0, x1, y0, y0 + .36, e, g); red.box(x0, x1, y1 - .36, y1, e, g); } for (const y of [y0, y1 - .34]) red.box(x0, x0 + .36, y, y + .34, zf, zt); pale.quad([x0, y0, zt + .01], [x1, y0, zt + .01], [x1, y1, zt + .01], [x0, y1, zt + .01]); }

// The top: a floor of plaster, a temple that faces west, the old god of fire with his bowl, two slabs of green stone.
function top(S, z) {
  const el = 'sun-top', [x0, x1, y0, y1] = SUN.top, red = S.mesh(el, 'redplaster'), pale = S.mesh(el, 'plaster'), dark = S.mesh(el, 'plainred'), wood = S.mesh(el, 'timber'), fl = S.mesh(el, 'courtfloor');
  fl.quad([x0 + .2, y0 + .2, z + .19], [x1 - .2, y0 + .2, z + .19], [x1 - .2, y1 - .2, z + .19], [x0 + .2, y1 - .2, z + .19]); S.floor(x0, x1, y0, y1, z + .19); const F = z + .19;
  // its base: a sloping foot and a panel, with four steps to the west
  const B = [-522.5, -504, C - 8.5, C + 8.5], b = 1.5, l = .5; const o = [[B[0] - l, B[2] - l], [B[1] + l, B[2] - l], [B[1] + l, B[3] + l], [B[0] - l, B[3] + l]], i = [[B[0] + .2, B[2] + .2], [B[1] - .2, B[2] + .2], [B[1] - .2, B[3] - .2], [B[0] + .2, B[3] - .2]];
  o.forEach((p, k) => { const j = (k + 1) % 4; red.quad([...p, F], [...o[j], F], [...i[j], F + .7], [...i[k], F + .7]); }); dark.box(B[0] + .25, B[1] - .25, B[2] + .25, B[3] - .25, F + .7, F + b); for (const [e, g] of [[.7, .9], [1.3, 1.5]]) red.box(...B, F + e, F + g); pale.quad([B[0], B[2], F + b + .01], [B[1], B[2], F + b + .01], [B[1], B[3], F + b + .01], [B[0], B[3], F + b + .01]); S.floor(...B, F + b + .01);
  const st = S.mesh(el, 'step'); for (let k = 0; k < 5; k++) st.box(B[0] - 2.0 + k * .4, B[0] + .1, C - 2.6, C + 2.6, F + k * .3, F + (k + 1) * .3 + .012); S.nav.floors.push({ b: [B[0] - 2, B[0], C - 2.6, C + 2.6], a: 'x', z: F, z2: F + b }); for (const s of [-1, 1]) red.box(B[0] - 2.2, B[0] + .1, s > 0 ? C + 2.6 : C - 3.3, s > 0 ? C + 3.3 : C - 2.6, F, F + b + .12);
  // walls with a porch of two pillars, a flat roof, and stepped stones along its edge
  const W = [-518.6, -505.4, C - 7, C + 7], f = F + b, h = 4.2, t = .75, wall = (a, c, d, e, k = 0, m = h) => { red.box(a, c, d, e, f + k, f + m); S.solid(a, c, d, e, f, f + h); };
  wall(W[1] - t, W[1], W[2], W[3]); wall(W[0], W[1], W[2], W[2] + t); wall(W[0], W[1], W[3] - t, W[3]); const mid = W[0] + 4.6; wall(mid, mid + t, W[2], C - 1.4); wall(mid, mid + t, C + 1.4, W[3]); red.box(mid, mid + t, C - 1.4, C + 1.4, f + 2.8, f + h); wood.box(mid - .06, mid + t + .06, C - 1.8, C + 1.8, f + 2.6, f + 2.82);
  for (const y of [C - 2.7, C + 2.7]) { red.box(W[0], W[0] + 1.0, y - .5, y + .5, f, f + h); pale.box(W[0] - .03, W[0] + 1.03, y - .53, y + .53, f + .9, f + 1.15); S.solid(W[0], W[0] + 1, y - .5, y + .5, f, f + h); }
  pale.box(W[0] - .05, W[1] + .05, W[2] - .05, W[3] + .05, f, f + .35); // a pale foot
  wood.box(W[0] - .1, W[0] + 1.1, W[2], W[3], f + h, f + h + .35); red.box(W[0] - .3, W[1] + .3, W[2] - .3, W[3] + .3, f + h + .35, f + h + 1.35); pale.box(W[0] - .42, W[1] + .42, W[2] - .42, W[3] + .42, f + h + 1.35, f + h + 1.6);
  S.mesh(el, 'plaster').box(W[0] + .02, W[1] - .02, W[2] + .02, W[3] - .02, f + h - .02, f + h + .3); for (let y = W[2] + .6; y < W[3]; y += .75) S.put(el, 'rafter', 'beam', () => new Geo().bar([[W[0] - .55, 0, 0], [mid + .2, 0, 0]], .10, 10), { x: 0, y, z: f + h - .10 });
  for (let k = 0; k < 14; k++) S.put(el, 'jade', 'round', () => lie(new Geo().lathe([[.0001, .06], [.10, .06], [.105, .03], [.20, .03], [.23, 0]], 20)), { x: W[0] - .3, y: W[2] + .55 + k * .99, z: f + h + .85 });
  const merlon = () => { const g = new Geo(), s = [[.62, 0, .32], [.42, .32, .62], [.22, .62, .92]]; for (const [w, a, c] of s) g.box(-.14, .14, -w, w, a, c); return g; };
  for (let y = W[2] + .3; y < W[3]; y += 1.68) for (const x of [W[0] - .1, W[1] + .1]) S.put(el, 'plaster', 'merlon', merlon, { x, y, z: f + h + 1.6 }); for (let x = W[0] + 1.6; x < W[1] - .8; x += 1.68) for (const y of [W[2] - .1, W[3] + .1]) S.put(el, 'plaster', 'merlon', merlon, { x, y, z: f + h + 1.6, rot: Math.PI / 2 });
  // the old god, on a low block before the steps, with fire on his head; the green slabs stand at both sides
  const A = [-529.2, C]; red.box(A[0] - 1.1, A[0] + 1.1, A[1] - 1.1, A[1] + 1.1, F, F + .62); pale.box(A[0] - 1.16, A[0] + 1.16, A[1] - 1.16, A[1] + 1.16, F + .62, F + .76); S.solid(A[0] - 1.16, A[0] + 1.16, A[1] - 1.16, A[1] + 1.16, F, F + 1.4);
  S.statue(el, 'andesite', 'huehue', { x: A[0], y: A[1], z: F + .76, rot: Math.PI }, 60); S.put(el, 'flame', 'embers', () => new Geo().ball(0, 0, 0, .20, .20, .035, 14, 6), { x: A[0], y: A[1], z: F + .76 + .60 });
  const slab = (w, d, hi, sd) => { const g = new Geo(), N = 24; g.sheet(N, 30, (a, v) => { const q = a * Math.PI * 2, e = 1 - .10 * v - .55 * Math.max(0, v - .9) ** 1.4 * 3, r = (Math.abs(Math.cos(q)) ** 5 + Math.abs(Math.sin(q)) ** 5) ** -.2, wob = 1 + .03 * Math.sin(q * 3 + v * 5 + sd) + .02 * Math.sin(q * 7 - v * 11); return [Math.cos(q) * r * d * e * wob, Math.sin(q) * r * w * e * wob, hi * v]; }); g.cap(Array.from({ length: N }, (_, k) => { const q = k / N * Math.PI * 2, e = .765, r = (Math.abs(Math.cos(q)) ** 5 + Math.abs(Math.sin(q)) ** 5) ** -.2; return [Math.cos(q) * r * d * e, Math.sin(q) * r * w * e]; }), hi); return g; };
  S.put(el, 'greenstone', 'slab', () => slab(.42, .16, 2.36, 1), { x: -526.2, y: C + 5.2, z: F }); S.put(el, 'greenstone', 'slab2', () => slab(.30, .13, 1.30, 4), { x: -526.2, y: C - 5.2, z: F }); for (const s of [1, -1]) S.post(-526.2, C + 5.2 * s, .45, F, F + 2.4);
}
