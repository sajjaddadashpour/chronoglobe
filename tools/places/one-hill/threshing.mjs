// About 1000 BCE: the stepped stones, a great house on the ridge above them, the ditch to the north, and a farmer who threshes wheat beside the rock. What was
// found and what is argued is in place.json. Single stones, all heights, the plan of the house and the whole threshing floor are ours.
import { Geo, random } from '../lib.mjs';
import { clamp, ease, ground, mix, noise, smooth } from './land.mjs';
import { bar, block, core, face, house, pole } from './town.mjs';
import { PLOTS, furnish, oven, pot, quern, stalks } from './household.mjs';
import { beast, who } from './life.mjs';
import { BIG, DITCH, FLOOR, MANTLE as M, inDitch, within } from './townplan.mjs';

const at = (u, d) => [M.x + M.u[0] * u + M.n[0] * d, M.y + M.u[1] * u + M.n[1] * d], ROT = Math.atan2(M.u[1], M.u[0]);
// The stepped stones: a coat of boulders over the slope, course behind course. Its top follows the foot of the wall.
const crown = u => Math.min(-51.7, smooth(...at(u, 1)) + 5.2), coat = (u, d) => Math.max(crown(u) - .80 * (d - 1.8), ground(...at(u, d)) + .55);
const mark = (S, from) => S.nav.bars.slice(from).forEach(b => { b.r = S.reading; }); // walls that stand only in one reading
export function stepped(S, lo = M.from) { // lo: where they begin; later houses stand on their upper part
  const from = S.nav.bars.length;
  S.reading = lo > M.from ? null : 'early'; const q = random(1961), nu = 40, nd = 44, g = new Geo(), el = 'stepped-stones';
  g.sheet(nu, nd, (a, b) => { const u = mix(-M.half + .25, M.half - .25, a), d = mix(lo - .6, M.to + 1.2, b), [x, y] = at(u, d); return [x, y, b > .93 ? ground(x, y) - 1.2 : coat(u, d) - .46]; }); S.mesh(el, 'fieldstone').add(g);
  for (let d = lo, r = 0; d < M.to; r++) { const deep = .74 + .22 * q(); for (let u = -M.half - .1 + .4 * q(); u < M.half - .3;) { const l = .52 + .62 * q() * q() + (q() < .1 ? .35 : 0), m = u + l / 2, dd = d + deep / 2 + .16 * noise(m * .3, d * .3, 4), z = coat(m, dd), [x, y] = at(m, dd); u += l * .97; const h = .46 + .16 * q(); if (q() < .012) continue;
    block(S, el, q() < .55 ? 'karst' : q() < .6 ? 'karstrock' : 'wallstone', x, y, z - h / 2 + .10 * q(), [l * 1.04, deep * 1.18, h], ROT + (q() - .5) * .16, Math.floor(q() * 7), 30); } d += deep * .92; }
  for (const s of [-1, 1]) { const u = s * M.half, A = at(u, lo), B = at(u, M.to), P = s > 0 ? [A, B] : [B, A], D = t => s > 0 ? mix(lo, M.to, t) : mix(M.to, lo, t); face(S, el, ...(s > 0 ? [B, A] : [A, B]), t => ground(...at(u, D(1 - t))) - .2, t => coat(u * .99, D(1 - t)) + .05, { size: [.6, 1.1], tall: .55, deep: .7, seed: 60 + s, lean: 0 }); }
  const C = [[-M.half, lo + .4], [M.half, lo + .4], [M.half, M.to], [-M.half, M.to]].map(p => at(...p)); for (const [a, b] of [[1, 2], [2, 3], [3, 0]]) bar(S, C[a], C[b], .5, -90, -48); mark(S, from); S.reading = null;
}
// The great house. The digger found only large walls and a few corners; here they carry one house of two floors. A visitor can choose the other reading, in
// which no such house stood here: then the place lies empty.
export function great(S) {
  const from = S.nav.bars.length; S.reading = 'one'; const el = 'great-house', { x, y, z, a, b } = BIG, H = house(S, { x, y, rot: -Math.PI / 2, a: a - .75, b: b - .75, z: z + .12, high: 6.3, seed: 1005, door: a - .75, plaster: true, near: true, fine: true, shut: 0, up: true }, el), X0 = x - b, X1 = x + b, Y0 = y - a, Y1 = y + a, foot = () => z - .4;
  const stones = (A, B, k, up = 3.4) => face(S, el, A, B, foot, t => z + up + .35 * noise(t * 7, k), { size: [.7, 1.5], tall: .62, deep: .95, seed: 500 + k, lean: .03, near: 30, mat: ['karst', 'wallstone', 'karstrock'] });
  stones([X0, Y1], [X0, y + .95], 1); stones([X0, y - .95], [X0, Y0], 2); stones([X0, Y0], [X1, Y0], 3); stones([X1, Y0], [X1, Y1], 4); stones([X1, Y1], [X0, Y1], 5);
  { const g = new Geo(), P = [[X0, Y0, X1, Y0 + .9], [X0, Y1 - .9, X1, Y1], [X1 - .9, Y0, X1, Y1], [X0, Y0, X0 + .9, y - .95], [X0, y + .95, X0 + .9, Y1]]; for (const [c, d, e, f] of P) g.box(c + .22, e - .22, d + .22, f - .22, z - .5, z + 3.35); S.mesh(el, 'fieldstone').add(g); for (const [c, d, e, f] of P) S.solid(c, e, d, f, z - 3, z + 6); }
  for (const s of [-1, 1]) for (let k = 0; k < 5; k++) block(S, el, 'slab', X0 + .30, y + s * 1.18, z + .30 + k * .56, [1.05 - .12 * (k % 2), .60 + .16 * (k % 2), .56], 0, k + 2, 40);
  for (let k = 0; k < 3; k++) pole(S, el, X0 + .16 + .36 * k, y, z + 3.0, 3.5, .15, Math.PI / 2); block(S, el, 'slab', X0 - .1, y, z - .02, [1.0, 1.9, .24], 0, 3, 40);
  { const g = new Geo(); for (const [u, h] of [[-5, 4.6], [-2.4, 4.6], [2.4, 4.6], [5, 4.6]]) { g.box(X0 + .70, X0 + .775, y + u - .24, y + u + .24, z + h, z + h + .85); } for (const u of [-8, -4, 0, 4, 8]) { g.box(x + u - .24, x + u + .24, Y0 + .70, Y0 + .775, z + 4.6, z + 5.45); g.box(x + u - .24, x + u + .24, Y1 - .775, Y1 - .70, z + 4.6, z + 5.45); } S.mesh(el, 'soot').add(g); }
  for (const u of [-5, -2.4, 2.4, 5]) for (const h of [4.54, 5.51]) pole(S, el, X0 + .70, y + u, z + h, .8, .06, Math.PI / 2);
  // the edge of the roof
  { const g = new Geo(), t = z + 6.42, B0 = X0 + .7, B1 = X1 - .7, C0 = Y0 + .7, C1 = Y1 - .7; for (const [c, d, e, f] of [[B0, C0, B1, C0 + .4], [B0, C1 - .4, B1, C1], [B0, C0, B0 + .4, C1], [B1 - .4, C0, B1, C1]]) g.box(c, e, d, f, t, t + .82); S.mesh(el, 'mudplaster').add(g); }
  furnish(S, H, 3); mark(S, from); S.reading = null;
  for (const [i, u, v] of [[0, -1.0, 2.4], [1, -1.5, 3.1], [2, -.9, -2.6], [3, -2.0, 3.6]]) pot(S, i % 2 ? 'pithos' : 'jar', X0 + u, y + v, ground(X0 + u, y + v) - .02, 1, i);
}
// The ditch: steep sides cut in the rock, a floor of rubble and earth.
export function ditch(S) {
  const q = random(99), D = DITCH, el = 'ditch';
  for (const [north, y] of [[0, D.y0], [1, D.y1]]) { const g = new Geo(), n = 150, X = i => mix(D.x0 + 4, D.x1 + 1.2, i / n), edge = x => { let a = y - 4, b = y + 4; for (let k = 0; k < 14; k++) { const m = (a + b) / 2; (inDitch(x, m) > 0) === !north ? b = m : a = m; } return (a + b) / 2; }, s = north ? -1 : 1;
    g.sheet(n, 22, (u, v) => { const x = X(Math.round(u * n)), e = edge(x), top = ground(x, e - s * 1.1) + .08, low = Math.min(top, D.floor(x) - .4), z = v < .05 ? top : mix(top - .05, low, (v - .045) / .955), o = v < .02 ? -1.4 : v < .05 ? .15 : .30 + 2.2 * v + .42 * noise(x * .35, z * .55, 3) + .17 * noise(x * 1.1, z * 1.7, 5); return [x, e + s * o + (v < .05 ? .15 * noise(x * .9, 7) : 0), z]; });
    let sum = 0; for (let i = 0; i < g.n.length; i += 3) sum -= g.n[i + 2]; if (sum * s < 0) { for (let i = 0; i < g.n.length; i++) g.n[i] *= -1; for (let i = 0; i < g.i.length; i += 3) [g.i[i + 1], g.i[i + 2]] = [g.i[i + 2], g.i[i + 1]]; } S.mesh(el, 'poolrock').add(g); }
  for (let i = 0; i < 520; i++) { const x = mix(D.x0 + 6, D.x1 - 1, q()), y = mix(D.y0 + 1, D.y1 - 1, q()), k = inDitch(x, y); if (k < .8 || (k > 4 && q() < .72)) continue; const s = .25 + .9 * q() ** 3; block(S, el, q() < .6 ? 'karst' : 'karstwarm', x, y, ground(x, y) + s * .12, [s * 1.3, s, s * .7], q() * 6.3, i, 26); }
  for (const y of [D.y0, D.y1]) for (let x = D.x0 + 5; x < D.x1 - 2; x += 6) bar(S, [x, y], [Math.min(x + 6, D.x1 - 1), y], .8, -75, -40); bar(S, [D.x1, D.y0], [D.x1, D.y1], .7, -75, -40);
}
// ---------- the threshing floor ----------
const FX = (r, a) => [FLOOR.x + r * Math.cos(a), FLOOR.y + r * Math.sin(a)];
const litter = seed => () => { const g = new Geo(), q = random(seed); for (let i = 0; i < 150; i++) { const x = (q() - .5) * 1.5, y = (q() - .5) * 1.5, a = q() * 6.283, l = .07 + .13 * q(), z = .008 + .05 * q() * q(), t = (q() - .5) * .10, c = Math.cos(a) * l, s = Math.sin(a) * l, w = .0032; const k = g.p.length / 3; for (const [X, Y, Z] of [[x - c - s * w / l, y - s + c * w / l, z - t * l], [x - c + s * w / l, y - s - c * w / l, z - t * l], [x + c + s * w / l, y + s - c * w / l, z + t * l + .004], [x + c - s * w / l, y + s + c * w / l, z + t * l + .004]]) g.vert(X, Y, Z, 0, 0, 1); g.i.push(k, k + 1, k + 2, k, k + 2, k + 3); } return g; };
const mound = (seed, w, h) => () => new Geo().sheet(40, 12, (u, v) => { const a = u * 6.2832, r = 1 - v * .985, k = 1 + .10 * Math.sin(a * 3 + seed) + .06 * Math.sin(a * 7 + seed); return [Math.cos(a) * r * w * k, Math.sin(a) * r * w * .86 * k, h * (1 - r * r) ** .8 * (1 + .06 * noise(Math.cos(a) * r * 3, Math.sin(a) * r * 3, seed)) - .03]; }, true);
export function threshing(S) {
  const el = 'threshing-floor', z = FLOOR.z, q = random(50), g = new Geo(); g.sheet(56, 14, (u, v) => { const a = u * 6.2832, r = FLOOR.r * v * (1 + .02 * Math.sin(a * 5)), [x, y] = FX(r, a); return [x, y, z + .035 + .012 * noise(x, y, 6) - .10 * ease(.93, 1, v)]; }, true); S.mesh(el, 'clayfloor').add(g);
  for (let i = 0; i < 400; i++) { const a = q() * 6.283, r = 1.9 + 3.6 * Math.sqrt(q()), [x, y] = FX(r, a); S.put(el, 'straw', 'litter' + i % 3, litter(40 + i % 3), { x, y, z: z + .035 + .02 * q(), rot: q() * 6.28, s: .8 + .5 * q() }, null, 22); }
  for (let i = 0; i < 34; i++) { const a = i / 34 * 6.283, [x, y] = FX(FLOOR.r + .25 * noise(i, 1), a); if (a > 5.2 && a < 6.1) continue; block(S, el, i % 3 ? 'karst' : 'karstrock', x, y, z + .08, [.5 + .4 * q(), .34, .26 + .14 * q()], a + 1.57 + .3 * (q() - .5), i, 26); }
  const heap = (k, x, y, w, h, m) => { S.put(el, m, k, mound(k.length, w, h), { x, y, z: z + .03, rot: 0 }, null, 60); S.post(x, y, w * .7, z - 1, z + h); };
  heap('chaffheap', ...FX(4.5, 1.50), 1.35, .70, 'chaff'); heap('grainheap', ...FX(3.3, 2.55), .74, .40, 'grain');
  for (let i = 0; i < 46; i++) { const a = 2.75 + 1.05 * (i % 12) / 12 + .05 * q(), row = Math.floor(i / 12), [x, y] = FX(FLOOR.r + 1.0 + .32 * (i % 3), a); S.put(el, 'barley', 'sheaf', stalks(150, .13, .85, 91), { x, y, z: Math.max(ground(x, y), z - .1) + row * .24, rot: q() * 6.28, s: .92 + .15 * q() }, null, 70); }
  // chaff in the wind, above the fork
  { const G = new Geo(), [cx, cy] = FX(4.3, 1.75); for (let i = 0; i < 1100; i++) { const t = q(), s = .12 + 1.15 * t, x = cx + 2.9 * t + s * (q() - .5) * .8, y = cy + .7 * t + s * (q() - .5), h = z + 2.15 + .55 * Math.sin(t * 2.6) - 1.5 * t * t + s * .5 * (q() - .5), a = q() * 6.28, b = q() * 3, l = .020 + .026 * q(), k = G.p.length / 3; for (const [U, V] of [[-1, 0], [0, -.22], [1, 0], [0, .22]]) G.vert(x + l * (U * Math.cos(a) - V * Math.sin(a)), y + l * (U * Math.sin(a) + V * Math.cos(a)), h + l * U * Math.sin(b), 0, 0, 1); G.i.push(k, k + 1, k + 2, k, k + 2, k + 3); } S.mesh(el, 'straw').add(G); }
  // the sledge: thick boards with stones set underneath, a rope to the yoke
  { const { x, y, rot } = TEAM, c = Math.cos(rot), s = Math.sin(rot), P = (u, v, h) => [x + u * c - v * s, y + u * s + v * c, z + h], W = new Geo(), box = (u0, u1, v0, v1, h0, h1, lift = 0) => { const n = 5, V = (i, v, h) => { const t = i / n, u = mix(u0, u1, t); return P(u, v, h + lift * Math.max(0, t - .7) * 3.3); }; for (let i = 0; i < n; i++) { W.quad(V(i, v0, h1), V(i + 1, v0, h1), V(i + 1, v1, h1), V(i, v1, h1)); W.quad(V(i, v0, h0), V(i + 1, v0, h0), V(i + 1, v0, h1), V(i, v0, h1)); W.quad(V(i + 1, v1, h0), V(i, v1, h0), V(i, v1, h1), V(i + 1, v1, h1)); } W.quad(V(n, v0, h0), V(n, v1, h0), V(n, v1, h1), V(n, v0, h1)); W.quad(V(0, v1, h0), V(0, v0, h0), V(0, v0, h1), V(0, v1, h1)); };
    for (let i = 0; i < 4; i++) box(-3.5, -1.75, -.42 + i * .212, -.42 + i * .212 + .20, .07, .125, .22); for (const u of [-3.2, -2.25]) box(u, u + .11, -.42, .425, .125, .17); W.bar([P(.93, -.98, 1.23), P(.93, -.35, 1.27), P(.93, .35, 1.27), P(.93, .98, 1.23)], .048, 9); for (const v of [-.86, -.42, .42, .86]) W.bar([P(.93, v, 1.24), P(.95, v, .86)], .017, 6); W.bar([P(.93, 0, 1.26), P(0, 0, .72), P(-1.7, 0, .26)], .036, 8); S.mesh(el, 'timber').add(W); }
  // silver and a balance on a cloth: what was paid, as the book tells it
  { const [x, y] = SCALE, h = Math.max(ground(x, y), z) + .02, G = new Geo(), L = new Geo(); S.put(el, 'wool', 'spread', () => new Geo().sheet(14, 10, (u, v) => [(u - .5) * 1.15, (v - .5) * .85, .016 + .010 * noise(u * 5, v * 4, 3)]), { x, y, z: h, rot: .3 }, null, 40);
    G.bar([[x - .16, y, h], [x - .16, y + .004, h + .44]], .010, 7); G.bar([[x - .16, y - .19, h + .425], [x - .16, y, h + .44], [x - .16, y + .19, h + .445]], .007, 7); G.box(x - .24, x - .08, y - .06, y + .06, h, h + .025); S.mesh(el, 'timber').add(G);
    for (const [v, t] of [[-.19, .13], [.19, .15]]) { S.mesh(el, 'bronze').add(new Geo().lathe([[0, 0], [.035, .003], [.062, .014], [.066, .018], [.060, .017], [0, .006]], 22), { x: x - .16, y: y + v, z: h + t, rot: 0 }); for (let k = 0; k < 3; k++) { const a = k * 2.094; L.bar([[x - .16, y + v, h + .43], [x - .16 + .062 * Math.cos(a), y + v + .062 * Math.sin(a), h + t + .016]], .0014, 4); } } S.mesh(el, 'timber').add(L);
    for (let i = 0; i < 50; i++) { const pan = i < 7, a = q() * 6.28, r = pan ? .035 * Math.sqrt(q()) : .13 * Math.sqrt(q()), X = pan ? x - .16 + r * Math.cos(a) : x + .20 + r * Math.cos(a), Y = pan ? y - .19 + r * Math.sin(a) : y - .02 + r * Math.sin(a); block(S, el, 'silver', X, Y, h + (pan ? .143 : .026 + .010 * (i % 3)), [.016 + .020 * q(), .012 + .010 * q(), .010], q() * 6.28, i, 16); } for (let i = 0; i < 5; i++) block(S, el, 'karst', x - .32 + .05 * i, y - .24, h + .026, [.030 + .006 * i, .030 + .006 * i, .028 + .004 * i], i, i, 14); }
}
export const TEAM = { x: FX(3.55, 5.55)[0], y: FX(3.55, 5.55)[1], rot: 5.55 + Math.PI / 2 + .12 }, SCALE = FX(8.6, .42);
// Sheaves and stubble in the fields, and sheaves carried up on donkeys.
export function harvest(S, way) {
  const q = random(77); PLOTS.forEach(([X, Y, a, b, r], n) => { const c = Math.cos(r), s = Math.sin(r); if (n % 3 === 2) return; for (let i = 0; i < 26; i++) { const u = (q() * 2 - 1) * (a - 1), v = (q() * 2 - 1) * (b - 1), x = X + u * c - v * s, y = Y + u * s + v * c; if (way(x, y) < 1.4) continue; S.put('fields', 'barley', 'sheaf', stalks(150, .13, .85, 91), { x, y, z: ground(x, y) - .02, rot: q() * 6, s: 1 }, null, 60); } });
}
// The poor man's yard: an oven, a quern, one bowl. He and the girl come with the crew; the lamb too.
export function yard(S, H) {
  const c = Math.cos(H.rot), s = Math.sin(H.rot), out = (u, d) => [H.x + u * c + (H.b + d) * s, H.y + u * s - (H.b + d) * c], g = p => ground(...p), side = H.door > H.a ? -1 : 1;
  const O = out(side * (H.a - .5), .55), Q = out(side * (H.a - .4), 1.9); oven(S, ...O, g(O) - .02, 1); quern(S, ...Q, g(Q), H.rot + 1.1); for (const [k, u, d, z] of [['jar', side * .9, .32, 1], ['bowl', side * .35, 1.55, .9], ['basket', side * 1.5, .36, .9]]) { const p = out(u, d); pot(S, k, ...p, g(p) - .015, z, u * 3); }
  { const p = out(side * .15, 1.35); S.mesh('household', 'mat').add(new Geo().sheet(20, 12, (u, v) => { const a = (u - .5) * 1.8, b = (v - .5) * 1.1, X = p[0] + a * c - b * s, Y = p[1] + a * s + b * c; return [X, Y, ground(X, Y) + .035 + .012 * noise(u * 4, v * 3, 2)]; })); } if (process.env.YARD) console.log('yard', JSON.stringify({ at: [H.x, H.y], rot: H.rot, a: H.a, b: H.b, side, mat: out(side * .15, 1.35), front: out(0, 4) }));
}
export function people(S, pens) {
  who(S, 'watergirl', 57.4, -516.9, 55.2, -520.2); who(S, 'drawer', 25.4, -499.8, 40, -498); who(S, 'reaper', 88, -470, 96, -474); who(S, 'reaper', 101.4, -507.2, 98, -509.6); who(S, 'shepherd', 45, -432, 38, -426); { const z = ground(-19.2, -502.6); oven(S, -19.2, -502.6, z - .02, 2); who(S, 'grandmother', -18.5, -502.9, -17.6, -505.0); who(S, 'drawer', -17.7, -505.1, -18.3, -503.0); pot(S, 'basket', -18.0, -502.4, ground(-18.0, -502.4), 1, 1); }
  who(S, 'guard', -39.9, -443.6, -52, -452); who(S, 'elder', -50.5, -444.4, -47, -449); who(S, 'drawer', -58.6, -470, -61, -480);
  for (const [k, x, y, r, s] of [['donkey', 23.6, -497.4, 2.9, 1], ['donkey', -11.6, -14.6, 2.2, 1], ['donkey', -12.9, -16.6, 2.5, .97], ['goat', 41.6, -430.4, .4, 1], ['goat', 38.2, -428.2, 2.2, .95], ['goat', 43.0, -424.6, 5.2, .9], ['goat', 36.4, -423.4, 1.2, 1], ['dog', 7.6, -25.4, 2.6, .9]]) beast(S, k, x, y, r, s);
  pens.forEach(([x, y, r], i) => { if (i % 3 === 0) beast(S, 'goat', x, y, r + i, .9); });
}
