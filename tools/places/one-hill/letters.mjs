// About 1350 BCE, when the ruler of the town wrote to Egypt: his house round a court, the wine press, the caravan at the gate. Nothing of his house has been
// found; everything here is ours. The kinds of things are known: letters on clay from this hill, pots from Cyprus and Greece in tombs near the town.
import { Geo } from '../lib.mjs';
import { wall } from '../machu-picchu/masonry.mjs';
import { ground, mix, noise, toBrook } from './land.mjs';
import { bar, block, house, pole } from './town.mjs';
import { furnish, oven, pot, quern, vine } from './household.mjs';
import { olive } from './growth.mjs';
import { beast, who } from './life.mjs';
import { PRESS, RULER, inRuler, toLane, within } from './townplan.mjs';

const EL = 'ruler-house', lathe = (P, n = 24) => () => new Geo().lathe(P, n);
// A letter of true size, 16.2 by 10.5 cm (EA 288), with lines of small wedges.
const TABLET = () => new Geo().sheet(20, 10, (u, v) => { const a = u * 6.2832, b = (v - .5) * 3.13, p = (x, e) => Math.sign(x) * Math.abs(x) ** e, w = Math.cos(b) ** .3; return [.081 * p(Math.cos(a), .35) * w, .0525 * p(Math.sin(a), .35) * w, .013 + .013 * Math.sin(b)]; }, true);
const WEDGES = () => { const g = new Geo(); for (let r = 0; r < 11; r++) for (let i = 0; i < 17; i++) { if ((i * 7 + r * 5) % 6 === 0) continue; const x = -.070 + i * .0086 + .002 * Math.sin(i * 9 + r), y = .043 - r * .0085, l = .0052, t = (i + r) % 3 ? 0 : 1.2, c = Math.cos(t), s = Math.sin(t), z = .0268; const at = g.p.length / 3; for (const [a, b] of [[-.0012, .0014], [-.0012, -.0014], [l, 0]]) g.vert(x + a * c - b * s, y + a * s + b * c, z, 0, 0, 1); g.i.push(at, at + 1, at + 2); } return g; };
// A "milk bowl" from Cyprus: a white bowl with a dark ladder pattern. A small stirrup jar from Greece.
const MILK = [[0, 0], [.05, .012], [.085, .04], [.098, .075], [.096, .095], [.090, .092], [.078, .04], [0, .014]], STIRRUP = [[0, 0], [.035, 0], [.038, .01], [.075, .05], [.082, .085], [.06, .125], [.02, .14], [.014, .16], [0, .165]];
const things = (S, x, y, z) => { // on the clay bench
  S.put(EL, 'glaze', 'milk', lathe(MILK), { x: x + .95, y, z }, null, 20); S.put(EL, 'paint', 'ladder', () => { const g = new Geo(); for (let k = 0; k < 6; k++) { const a = k * 1.047; for (const d of [-.035, .035]) g.bar([[.0988 * Math.cos(a + d * 4), .0988 * Math.sin(a + d * 4), .084], [.082 * Math.cos(a + d * 3), .082 * Math.sin(a + d * 3), .034]], .0018, 4); for (let i = 0; i < 5; i++) { const h = .040 + i * .0095, r = .0835 + .0035 * i; g.bar([[r * Math.cos(a - .14), r * Math.sin(a - .14), h], [r * Math.cos(a + .14), r * Math.sin(a + .14), h]], .0014, 4); } } return g; }, { x: x + .95, y, z }, null, 14);
  S.put(EL, 'glaze', 'stirrup', lathe(STIRRUP), { x: x + 1.35, y: y + .03, z }, null, 20); S.put(EL, 'paint', 'bands', () => { const g = new Geo(); for (const [r, h] of [[.0655, .040], [.0825, .078], [.0835, .088], [.066, .118]]) for (let i = 0; i < 20; i++) { const a = i / 20 * 6.2832, b = (i + 1) / 20 * 6.2832; g.bar([[r * Math.cos(a), r * Math.sin(a), h], [r * Math.cos(b), r * Math.sin(b), h]], .0026, 4); } return g; }, { x: x + 1.35, y: y + .03, z }, null, 14);
  for (const [u, v, r, k] of [[-.55, .02, .12, 0], [-.30, -.04, -.2, 0], [-.05, .05, .3, 1], [.25, -.02, 1.45, 0]]) { const o = { x: x + u, y: y + v, z, rot: r }; S.put(EL, k ? 'wetclay' : 'pottery', 'tablet', TABLET, o, null, 24); S.put(EL, 'soot', 'wedges', WEDGES, o, null, 9); }
  S.put(EL, 'wetclay', 'lump', () => new Geo().sheet(14, 8, (u, v) => { const a = u * 6.2832, b = (v - .5) * 3.13, k = 1 + .12 * noise(Math.cos(a) * 2, Math.sin(a) * 2, b * 2); return [.14 * Math.cos(a) * Math.cos(b) * k, .11 * Math.sin(a) * Math.cos(b) * k, .06 + .07 * Math.sin(b) * k]; }, true), { x: x - .95, y, z }, null, 24); pot(S, 'bowl', x - 1.25, y + .02, z, .8, 0, EL); };
export function build(S) {
  const { x, y, z } = RULER, H = (dx, dy, rot, a, b, o) => house(S, { x: x + dx, y: y + dy, z: z + .09, rot, a, b, seed: 900 + Math.round(dx * 7), plaster: true, near: true, fine: true, shut: 0, ...o }, EL);
  const wings = [H(0, 6.8, 0, 8.8, 3.2, { high: 2.95, up: true, door: 8.8 }), H(-8.4, -3.2, Math.PI / 2, 5.3, 2.25, { high: 2.5, up: false, door: 6.6 }), H(8.4, -3.2, -Math.PI / 2, 5.3, 2.25, { high: 2.5, up: false, door: 4.0 })]; wings.forEach((W, i) => furnish(S, W, i * 5 + 3));
  // the front wall with its gateway
  for (const s of [-1, 1]) { const A = [x + s * 1.35, y - 10.2], B = [x + s * 10.4, y - 10.2], [p, q] = s > 0 ? [A, B] : [B, A]; S.mesh(EL, 'fieldstone').add(wall({ A: p, B: q, z0: z - .8, ztop: () => z + 2.35, thick: .6, batter: .02, inner: .01, step: .5, rise: .5, rough: .05, seed: 70 + s })); bar(S, p, q, .3, z - 2, z + 2.3); const C = [x + s * 10.4, y - 10.2], D = [x + s * 10.4, y - 8.5]; S.mesh(EL, 'fieldstone').add(wall({ A: s > 0 ? C : D, B: s > 0 ? D : C, z0: z - .8, ztop: () => z + 2.35, thick: .6, batter: .02, inner: .01, step: .5, rise: .5, rough: .05, seed: 80 + s })); bar(S, C, D, .3, z - 2, z + 2.3);
    { const L = new Geo().box(Math.min(p[0], q[0]) - .1, Math.max(p[0], q[0]) + .1, y - 10.55, y - 9.85, z + 2.33, z + 2.47); S.mesh(EL, 'mudroof').add(L); } }
  for (let i = 0; i < 4; i++) pole(S, EL, x, y - 10.4 + i * .16, z + 2.42, 3.5, .08, 0);
  // the porch before the long wing: posts, beams, a clay roof
  const py = y + 1.05, top = z + 2.62, posts = new Geo(); for (const u of [-6.6, -3.3, 0, 3.3, 6.6]) { posts.bar([[x + u, py, z - .1], [x + u + .03, py, top]], .105, 10); S.post(x + u, py, .14, z, z + 2.5); block(S, EL, 'slab', x + u, py, z + .03, [.46, .46, .22], u, Math.round(u + 9)); } posts.bar([[x - 7.2, py, top + .07], [x + 7.2, py, top + .07]], .10, 9); S.mesh(EL, 'timber').add(posts);
  for (let i = 0; i < 23; i++) pole(S, EL, x - 7.1 + i * .645, y + 2.25, top + .20, 3.1, .055, Math.PI / 2 + .02 * Math.sin(i * 5)); S.mesh(EL, 'mudroof').add(new Geo().box(x - 7.4, x + 7.4, py - .4, y + 3.9, top + .25, top + .44));
  // the clay bench at the porch: letters drying, two pots from over the sea
  const b = [x - 4.2, y - .1]; S.mesh(EL, 'mudplaster').add(new Geo().box(b[0] - 1.6, b[0] + 1.6, b[1] - .28, b[1] + .28, z - .1, z + .62)); S.solid(b[0] - 1.6, b[0] + 1.6, b[1] - .28, b[1] + .28, z - 1, z + .62); things(S, b[0], b[1], z + .62);
  // the corner where they bake
  oven(S, x + 4.7, y - 6.8, z - .02, .5); quern(S, x + 3.2, y - 7.8, z, 2.2); pot(S, 'basket', x + 3.9, y - 8.3, z, 1, 1); pot(S, 'jar', x + 5.4, y - 7.9, z, 1, 2); pot(S, 'pithos', x - 5.4, y - 8.8, z, 1.1, 1); pot(S, 'pithos', x - 4.5, y - 9.1, z, 1, 2); S.put(EL, 'mat', 'mat', () => new Geo().sheet(10, 6, (u, v) => [(u - .5) * 1.9, (v - .5) * 1.1, .022 + .012 * noise(u * 4, v * 3, 2)]), { x: x + .6, y: y - 3.5, z, rot: .2 }, null, 30); for (const [u, v, h] of [[.25, -3.6, 0], [.34, -3.3, 0], [.28, -3.45, .035], [.75, -3.5, 0]]) S.put(EL, 'bread', 'loaf', () => new Geo().lathe([[0, 0], [.13, .004], [.15, .018], [.12, .034], [.05, .030], [0, .034]], 22), { x: x + u, y: y + v, z: z + .03 + h, rot: u * 9 }, null, 26);
  press(S);
}
// A press cut into the rock: a shallow square floor where the grapes are trodden, and a deeper basin that the juice runs into.
function press(S) {
  const { x, y, rot } = PRESS, c = Math.cos(rot), s = Math.sin(rot), at = (u, v) => [x + u * c - v * s, y + u * s + v * c], Z = Math.max(...[[-2, -2], [2, -2], [2, 2], [-2, 2], [4, 0]].map(p => ground(...at(...p)))) + .14, g = new Geo(), pit = (u, v) => { const box = (a, b, w, d, deep) => { const e = Math.max(Math.abs(u - a) - w, Math.abs(v - b) - d); return deep * Math.min(1, Math.max(0, -e / .10)); }; return Math.max(box(-.75, 0, 1.35, 1.3, .32), box(2.05, 0, .62, .62, .80), box(1.05, 0, .55, .07, .36)); };
  g.sheet(92, 66, (a, b) => { const u = mix(-3.1, 3.5, a), v = mix(-2.5, 2.5, b), e = Math.max(Math.abs(u - .2) - 2.7, Math.abs(v) - 1.95), [X, Y] = at(u, v), out = Math.min(1, Math.max(0, e / .6)) ** 1.5; return [X, Y, mix(Z - pit(u, v) + .035 * noise(X * 1.3, Y * 1.3, 4), ground(X, Y) - .22, out)]; }); S.mesh('press', 'karst').add(g);
  const pool = (a, b, w, d, z) => S.mesh('press', 'must').add(new Geo().sheet(6, 6, (u, v) => { const [X, Y] = at(a + (u * 2 - 1) * w, b + (v * 2 - 1) * d); return [X, Y, z + .012 * noise(X * 5, Y * 5, 2)]; })); pool(-.75, 0, 1.33, 1.28, Z - .20); pool(2.05, 0, .60, .60, Z - .42);
  for (let i = 0; i < 26; i++) { const [X, Y] = at(-.75 + 1.2 * Math.sin(i * 2.4) * ((i % 7) / 7 + .15), 1.1 * Math.cos(i * 3.1) * ((i % 5) / 5 + .1)); S.put('press', 'grape', 'bunch', () => { const G = new Geo(); for (let k = 0; k < 26; k++) { const a = k * 2.4, r = .02 * Math.sqrt(k); G.ball(r * Math.cos(a), r * Math.sin(a) * .8, .022 + .02 * ((k * 7) % 3) / 2, .019, .019, .019, 6, 4); } return G; }, { x: X, y: Y, z: Z - .20, rot: i }, null, 26); }
  for (const [u, v] of [[-2.6, 1.5], [-2.7, -1.2], [.6, 2.15]]) { const [X, Y] = at(u, v); pot(S, 'basket', X, Y, Math.max(Z, ground(X, Y)) - .02, 1.5, u, 'press'); S.put('press', 'grape', 'full', () => { const G = new Geo(); for (let k = 0; k < 60; k++) { const a = k * 2.4, r = .031 * Math.sqrt(k); G.ball(r * Math.cos(a), r * Math.sin(a), .35 + .035 * Math.cos(r * 6), .024, .024, .024, 6, 4); } return G; }, { x: X, y: Y, z: Math.max(Z, ground(X, Y)) - .02, rot: 0 }, null, 26); } { const [X, Y] = at(3.25, 1.0); pot(S, 'jar', X, Y, ground(X, Y) - .02, 1.1, 0, 'press'); }
  const a = [[-2.2, -1.4], [2.8, -1.4], [2.8, 1.4], [-2.2, 1.4]].map(p => at(...p)); for (let i = 0; i < 4; i++) bar(S, a[i], a[(i + 1) % 4], .25, Z - 3, Z + 1); PRESS.z = Z; PRESS.at = at;
}
// Vines and trees where no house stands any more, and in rows beside the press.
export function gardens(S, way, homes, trees) {
  const free = (x, y, m) => !homes.some(H => Math.hypot(H.x - x, H.y - y) < Math.max(H.a, H.b) + m);
  for (let y = -752; y < -434; y += 2.3) for (let x = -156; x < 12; x += 2.2) { const X = x + .5 * Math.sin(y * 7 + x), Y = y + .5 * Math.cos(x * 5 + y), h = noise(X / 21, Y / 21, 15), i = Math.round(x * 3 + y * 7); if (within(X, Y) < 6 || toLane(X, Y) < 1.5 || way(X, Y) < 1.8 || inRuler(X, Y, 4) || !free(X, Y, 1.0)) continue; const f = ground(X, Y), flat = Math.max(...[[1, 0], [-1, 0], [0, 1], [0, -1]].map(([a, b]) => Math.abs(ground(X + a, Y + b) - f))); if (flat > .7) continue; if (Math.abs(i * 7919) % 41 === 3 && way(X, Y) > 5 && free(X, Y, 2.4)) { olive(S, 'fields', Math.abs(i) % 2, X, Y, .62 + .06 * (Math.abs(i) % 5), i); trees.push([X, Y, 1.7]); } else if (h > -.34) vine(S, X, Y, i, true); }
  for (let v = -13; v < 13; v += 2.0) for (let u = -13; u < 0; u += 1.7) { const [x, y] = [PRESS.x + u * .94 - v * .34, PRESS.y + u * .34 + v * .94]; if (Math.hypot(x - PRESS.x, y - PRESS.y) < 5.4 || toBrook(x, y, 6)[0] < 2.2 || way(x, y) < 1.6) continue; vine(S, x, y, Math.round(u * 5 + v * 3), true); }
}
export function people(S, pens) {
  const { at, z: Z } = PRESS; who(S, 'reaper', ...at(-1.2, .5), ...at(1, -.6), Z - .27); who(S, 'shepherd', ...at(-.2, -.55), ...at(-1.4, .6), Z - .27); who(S, 'drawer', ...at(3.5, -.4), ...at(1.5, 0)); who(S, 'grandmother', ...at(-3.4, -.6), ...at(0, 0)); who(S, 'watergirl', 57.4, -516.9, 55.2, -520.2); who(S, 'elder', 24.6, -504.6, 40, -498); who(S, 'grandmother', 23.5, -505.7, 40, -498);
  who(S, 'grinder', RULER.x + 3.75, RULER.y - 7.1, RULER.x + 3.2, RULER.y - 7.8, RULER.z); who(S, 'watergirl', -50, -506.2, -30, -505); who(S, 'drawer', -73.2, -520, -76, -500);
  for (const [k, x, y, r, s] of [['donkey', 47, -496.0, 0, 1], ['donkey', 31.5, -497.6, -.3, 1], ['donkey', 66, -503.5, -.5, .97], ['goat', 74, -478.5, .4, 1], ['goat', 77.5, -474.6, 2.2, .95], ['goat', 80.4, -479.4, 1.2, 1], ['dog', 65.2, -551.5, .9, 1]]) beast(S, k, x, y, r, s);
  pens.forEach(([x, y, r], i) => { if (i % 3 === 0) beast(S, 'goat', x, y, r + i, .9); });
}
