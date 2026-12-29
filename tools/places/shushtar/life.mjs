// People and animals of three days in Shushtar. Who stood where is a guess; that such work was done is not (place.json tells which is which).
import { random } from '../lib.mjs';
import { BAY, DECK, DONE, HIGH, on, S0, way } from './bridge.mjs';
import { CREST, DAM, LANES, SMALL } from './city.mjs';
import { footing, MILLS, WAY } from './gorge.mjs';
import { DARIUN, toLine } from './land.mjs';

const hash = (a, b) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); }; // no two people equally tall, or turned quite the same way
const kit = (S, at) => { const off = process.env.NOPEOPLE, r = v => +v.toFixed(2);
  const who = (name, x, y, tx, ty, z = at(x, y)) => { if (off) return; S.statue('people', 'person', name, { x, y, z: z + .04, rot: Math.atan2(ty - y, tx - x) + .5 * (hash(x, y) - .5), s: .94 + .11 * hash(y, x) }, 22); S.post(x, y, .24, z - .3, z + 1.7); };
  const beast = (name, x, y, rot, s = 1, z = at(x, y)) => { S.statue('animals', 'hide', name, { x, y, z: z + .02, rot, s }, 26); if (name !== 'duck' && name !== 'dove') S.post(x, y, { ox: .62, horse: .6 }[name] || .32, z - .3, z + 1.3); };
  const route = (path, speed, list, z = at) => { if (off) return; const P = []; for (let i = 1; i < path.length; i++) { const l = Math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]), n = Math.max(1, Math.round(l / 4)); for (let j = 0; j < n; j++) { const x = path[i - 1][0] + (path[i][0] - path[i - 1][0]) * j / n, y = path[i - 1][1] + (path[i][1] - path[i - 1][1]) * j / n; P.push([r(x), r(y), r(z(x, y) + .04)]); } } const [x, y] = path.at(-1); P.push([r(x), r(y), r(z(x, y) + .04)]); S.troupes.push({ path: P, speed, who: list }); };
  const doves = (x, y, n, k, rnd, z) => { for (let i = 0; i < n; i++) { const a = rnd() * 6.283, d = k * Math.sqrt(rnd()), X = x + Math.cos(a) * d, Y = y + Math.sin(a) * d; beast('dove', X, Y, rnd() * 6.28, 1, z ?? at(X, Y)); } };
  return { who, beast, route, doves }; };

export function builders(S, L) {
  const at = (x, y) => L.at(x, y), { who, beast, route, doves } = kit(S, at), rnd = random(268), P = (s, o) => on(s, o), W = (n, s, o, s2, o2, z) => who(n, ...P(s, o), ...P(s2, o2), z);
  // round the pier where the newest stones are being tied together
  const p = S0 + (DONE + 7) * BAY + 10; W('mason', p - .9, -7.5, p, -4); W('legionary', p - 3.4, -6.4, p, -3); W('engineer', p + 3.6, -5.2, p, -4); W('overseer', p + 4.9, -7.4, p, -4); W('carrier', p + 1.6, -10.5, p, -5);
  // the men on the rope of the crane, leaning away from the bridge
  const s0 = S0 + (DONE + 1) * BAY + 4; for (let i = 0; i < 6; i++) W('legionary', s0 + (i % 2 ? .5 : -.5), -21.5 - i * 1.75, s0 + (i % 2 ? .5 : -.5), -60); W('overseer', s0 + 4.2, -19, s0, -8); W('mason', s0 - 4.5, -10.4, s0 - 1, -6);
  // the stone yard, the hearth and the mortar
  for (const [s, o, n] of [[448, -20, 'mason'], [458, -30, 'legionary'], [469, -18.5, 'mason'], [478, -34, 'legionary'], [462, -39, 'carrier'], [490, -14.9, 'mason'], [486.4, -18.6, 'legionary'], [494.6, -13, 'carrier'], [501, -16.6, 'legionary']]) W(n, s, o, s + 6 * (rnd() - .5), o + 4 * (rnd() - .5));
  beast('ox', ...P(454, -46), .4); beast('ox', ...P(456.4, -46.4), .5, .95); beast('dog', ...P(330, 57), 2.1);
  // the camp
  for (const [s, o, n, S2, O2] of [[312.0, 60.1, 'veteran', 312, 70], [313.9, 61.6, 'woman', 312, 62], [310.4, 63.4, 'legionary', 312, 62], [336, 60.2, 'woman', 336, 62], [338, 62.8, 'mason', 336, 62], [324, 57.5, 'woman', 300, 50], [346, 69.5, 'legionary', 336, 62], [301, 57, 'overseer', 330, 60]]) W(n, s, o, S2, O2);
  // the finished part: carriers walk up the ramp and along the top
  if (S.ramp_) { const R = Array.from({ length: 18 }, (_, i) => S.ramp_(i / 17)), top = []; for (let s = S0 + (DONE + 1) * BAY - 6; s > 40; s -= 12) top.push([...on(s, .6), DECK + .09]); if (!process.env.NOPEOPLE) S.troupes.push({ path: [...R, ...top].map(q => [+q[0].toFixed(2), +q[1].toFixed(2), +(q[2] + .04).toFixed(2)]), speed: .8, who: [['carrier', 0, 0], ['legionary', 2.2, 0], ['carrier', 4.6, 0], ['mason', 40, 0], ['carrier', 90, 0], ['woman', 93, .4], ['carrier', 180, 0], ['legionary', 182.5, 0], ['engineer', 270, 0]] }); }
  route([[505, -52], [470, -48], [430, -44], [380, -40], [330, -34], [280, -34]].map(q => P(...q)), .62, [['ox', 0, 0, 'animals'], ['ox', 2.9, .1, 'animals'], ['legionary', -2, .6], ['carrier', 30, 0], ['mason', 33, .3]].filter(q => q.length < 4));
  for (let i = 0; i < 9; i++) beast('duck', ...P(60 + 90 * rnd(), 16 + 24 * rnd()), rnd() * 6.28, 1, HIGH - .02); for (let i = 0; i < 7; i++) beast('ram', ...P(372 + 12 * rnd(), 92 + 14 * rnd()), rnd() * 6.28, .92); W('carrier', 366, 96, 380, 100);
  doves(...P(330, 40), 10, 3, rnd); S.flocks.push([...P(240, 0), 24, 30, 16], [...P(430, 30), 30, 34, 10]); void way;
}

export function townsfolk(S, L) {
  const at = (x, y) => { const q = toLine(DAM, x, y); return q.d < 3.1 && q.s > 1 ? CREST + .07 : L.at(x, y); }, { who, beast, route, doves } = kit(S, at), rnd = random(270);
  route([[290, 723], [230, 694], [170, 668], [100, 642], [40, 614], [-14, 594.6], [-40, 560], [-90, 512], [-190, 520], [-330, 545], [-470, 560], [-600, 572], [-670, 572], [-671, 600]], .85, [['carrier', 0, .4], ['woman', 2.4, -.5], ['mason', 60, .5], ['carrier', 128, -.4], ['overseer', 190, .6], ['woman', 240, -.7], ['carrier', 330, .4], ['carrier', 333, -.6], ['engineer', 430, .5], ['woman', 500, .2], ['legionary', 570, -.5], ['carrier', 640, .3], ['overseer', 720, .5]]);
  route([[-180, 330], [-200, 430], [-190, 520]], .8, [['woman', 0, .3], ['carrier', 40, -.4], ['mason', 110, .3]]); route([[-400, 380], [-430, 470], [-420, 555]], .8, [['carrier', 0, .3], ['woman', 50, -.3], ['carrier', 90, .4]]);
  // on and beside the dam
  who('engineer', 169.2, 666.0, 190, 690); who('overseer', 171.6, 667.2, 169, 660); who('mason', 118, 646.2, 122, 640); who('legionary', 121, 650.4, 121, 700); who('woman', -30, 575, -10, 590); who('carrier', -33, 571, -28, 577);
  // the castle: guards, horses, people in the court
  for (const [n, x, y, tx, ty] of [['overseer', -673.5, 583.5, -671, 560], ['overseer', -666.8, 583.7, -668, 560], ['engineer', -672, 633, -672, 600], ['overseer', -669.4, 634, -672, 632], ['carrier', -684.5, 617.5, -680, 620], ['woman', -652, 624, -660, 618], ['carrier', -650, 622.6, -652, 624], ['mason', -700, 628, -690, 622]]) who(n, x, y, tx, ty);
  beast('horse', -684, 575, .4); beast('horse', -687, 577.6, .7); beast('horse', -646, 632, 2.6); beast('dog', -660, 576, 4);
  // the cool of the cellar: a family rests, somebody fetches water
  who('woman', -709.7, 624.9, -707, 622, 12.02); who('overseer', -706.5, 621.4, -709, 624, 12.02); who('mason', -707.6, 627.2, -708, 623, 12.3); who('carrier', -704.4, 610.55, -705, 606, 7.6);
  // fields and the canal
  for (let i = 0; i < 16; i++) beast('ram', -782 + 20 * rnd(), 548 + 16 * rnd(), rnd() * 6.28, .92); who('carrier', -786, 566, -770, 556); for (const [x, y] of [[-800, 560], [-806, 572], [-822, 540], [-794, 534], [-832, 558]]) if (toLine(DARIUN, x, y).d > 6) who(['mason', 'carrier', 'woman'][Math.floor(rnd() * 3)], x, y, x + rnd() - .5, y + rnd() - .5); beast('ox', -826, 540, 1.1); beast('ox', -823.4, 539, 1.1, .95);
  for (let i = 0; i < 10; i++) beast('duck', 120 + 90 * rnd(), 640 + 8 * rnd() - .0, rnd() * 6.28, 1, SMALL); doves(-40, 540, 12, 5, rnd); doves(-660, 612, 12, 5, rnd); S.flocks.push([190, 660, 20, 30, 16], [-670, 640, 34, 40, 22], [-200, 500, 26, 40, 14]); void LANES;
}

export function millers(S, L) {
  const at = (x, y) => footing(x, y, L.at(x, y)), { who, beast, doves, route } = kit(S, at), rnd = random(1882);
  // flour goes up to the town and grain comes down: along the way in the rock, over the dam's street, and between the mills
  route([...WAY].reverse().map(([x, y]) => [x + .5, y]).concat([[-14, -52.5], [10, -53], [34, -53]]), .72, [['miller', 0, .3], ['miller', 2.6, -.4], ['miller', 21, .2], ['miller', 48, -.5], ['miller', 51, .4], ['miller', 83, 0]]); route([[34, -51], [8, -51.2], [-16, -51], [-30, -53], [-40, -63], [-51, -73], [-64, -86], [-70.5, -98]], .8, [['miller', 0, .4], ['miller', 14, -.4], ['miller', 37, .2], ['miller', 40, -.5], ['miller', 72, .3]]);
  MILLS.forEach(([x, y, , r, w, d], k) => { const c = Math.cos(r), s = Math.sin(r), P = (u, v) => [x + u * c - v * s, y + u * s + v * c], z = at(...P(0, -d / 2 - 1.2)); if (k % 3 === 0) who('miller', ...P(1.5, -d / 2 - 1.1), ...P(1.2, -d / 2 - 6), z); if (k % 5 === 2) who('miller', ...P(-1.5, -d / 2 - 1.3), ...P(3, -d / 2 - 1.6), z); if (k % 4 === 1) { const q = P(-1.7, -d / 2 - 1.0); beast('dove', ...q, 1, 1, z); beast('dove', q[0] + .4, q[1] + .3, 3, 1, z); } if (k === 1 || k === 10) who('miller', ...P(k % 2 ? -.2 : -.3, k === 10 ? 1.9 : .1), ...P(k % 2 ? 1 : -.9, .7), at(x, y) + .06); });
  doves(4.0, -84.5, 9, 2.2, rnd); for (let i = 0; i < 9; i++) beast('duck', -8 + 16 * rnd(), -176 + 40 * rnd(), rnd() * 6.28, 1, .0); S.flocks.push([0, -120, 26, 34, 26], [10, -60, 30, 40, 14]);
}
