// The ordinary buildings: about a hundred houses of field stone, their places and outlines mapped, their doors, niches and roofs by the common pattern.
import { Geo, random } from '../lib.mjs';
import { clamp, ground, land, mix, noise, plan, toWay, ways } from './land.mjs';
import { bars, beam, thatch, wall } from './masonry.mjs';

export const byNumber = new Map(plan.houses.map(h => [h.n, h]));
export const frame = h => { const c = Math.cos(h.rot), s = Math.sin(h.rot); return { ...h, z: land.rooms[h.n], at: (u, v) => [h.x + u * c - v * s, h.y + u * s + v * c], turn: a => h.rot + a }; };
// A wall that stops the visitor, with gaps where the doors are.
export function stop(S, A, B, gaps, z, high, thick = .8) { const L = Math.hypot(B[0] - A[0], B[1] - A[1]), U = [(B[0] - A[0]) / L, (B[1] - A[1]) / L], N = [-U[1] * thick / 2, U[0] * thick / 2]; const r = Math.min(.24, thick / 2); let a = 0; for (const [u, w] of [...gaps.sort((p, q) => p[0] - q[0]), [L + 9, 0]]) { const b = Math.min(L, u - w / 2); if (b - a > 2 * r + .02) (S.nav.bars ||= []).push({ l: [A[0] + U[0] * (a + r) + N[0], A[1] + U[1] * (a + r) + N[1], A[0] + U[0] * (b - r) + N[0], A[1] + U[1] * (b - r) + N[1], r], z: z - .5, h: z + high }); a = u + w / 2; } }

// o: { el, doors: [[side, u], ...], open: side, high, up, roof, niches, stone, seed, plaster }. Sides: 0 towards -v, 1 towards +u, 2 towards +v, 3 towards -u.
export function house(S, h, o = {}) {
  const F = frame(h), seed = h.n, rnd = random(900 + seed), ruin = S.phase === 'after', el = o.el, a = F.long / 2, b = F.wide / 2, small = F.wide < 3.6, high = o.high ?? (small ? 2.25 : 2.75 + .35 * rnd()), up = o.up ?? clamp(F.wide * .5 * 1.28, 1.6, 4.6), thick = o.thick ?? (small ? .6 : .78), mat = o.stone || 'fieldstone', C = [[-a, -b], [a, -b], [a, b], [-a, b]], z = F.z;
  let doors = o.doors; if (!doors && o.open === undefined) { const sides = [0, 2, 1, 3].map(k => { const e = 1.1, [x, y] = k % 2 ? F.at(k === 1 ? a + e : -a - e, 0) : F.at(0, k ? b + e : -b - e), step = ground(x, y) - z; return { k, d: toWay(x, y, 9) + (k % 2 ? 4 : 0) + (step > .5 ? 7 + 4 * step : step < -.8 ? 5 - step : 0) }; }).sort((p, q) => p.d - q.d), long = sides[0].k % 2 ? F.wide : F.long, n = sides[0].k % 2 ? 1 : F.long > 14 ? 3 : F.long > 9.5 ? 2 : 1; doors = Array.from({ length: n }, (_, i) => [sides[0].k, long * (i + .5) / n]); }
  doors ||= []; const g = new Geo(), extra = new Geo(), dw = o.door ?? (small ? .85 : 1.0), dh = small ? 1.75 : 1.95;
  const crumble = (k, L) => ruin && !o.keep ? u => .80 + .20 * noise((u + k * 13) / 2.4, seed, 2) - .16 * Math.max(0, noise((u + k * 7) / 1.1, seed, 6)) : () => 1;
  for (let k = 0; k < 4; k++) {
    const A = C[k], B = C[(k + 1) % 4], L = Math.hypot(B[0] - A[0], B[1] - A[1]), gable = k % 2 === 1, holes = [], my = doors.filter(d => d[0] === k).map(d => d[1]);
    if (o.open === k) { // an open front: two short ends and a pillar between
      const w = .75, ends = [[0, w], [L / 2 - .45, L / 2 + .45], [L - w, L]]; for (const [p, q] of ends) g.add(wall({ A: [mix(A[0], B[0], p / L), mix(A[1], B[1], p / L)], B: [mix(A[0], B[0], q / L), mix(A[1], B[1], q / L)], ztop: () => high * (ruin ? .9 : 1), thick, ends: true, seed: seed + p, step: .5 })); stop(S, F.at(...A), F.at(...B), [[(w + L / 2 - .45) / 2, L / 2 - .45 - w], [(L / 2 + .45 + L - w) / 2, L / 2 - .45 - w]], z, high, thick);
      if (!ruin) { const [x, y] = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2 + (k ? -1 : 1) * .35]; extra.add(new Geo().box(-L / 2, L / 2, -.13, .13, high - .02, high + .2), { x, y }); } continue;
    }
    for (const u of my) { holes.push({ u, w: dw, t: dw * .8, z0: 0, z1: dh }); if (!ruin || rnd() < .8) { const f = u / L, l = dw + .55, q = { x: mix(A[0], B[0], f), y: mix(A[1], B[1], f), rot: Math.atan2(B[1] - A[1], B[0] - A[0]) }, i = [-(B[1] - A[1]) / L, (B[0] - A[0]) / L]; S.mesh(el, 'granite').add(beam(l, .34, .26, seed + u), { x: F.at(q.x + i[0] * .24, q.y + i[1] * .24)[0], y: F.at(q.x + i[0] * .24, q.y + i[1] * .24)[1], z: z + dh + .12, rot: F.turn(q.rot) }); } }
    if (gable && !small && L > 5) holes.push({ u: L / 2, w: .62, t: .5, z0: high + .45, z1: high + 1.35 });
    if (!small && o.niches !== false) { const n = Math.floor((L - 1.9) / 1.25); for (let i = 0; i < n; i++) { const u = L / 2 + (i - (n - 1) / 2) * 1.25; if (my.some(d => Math.abs(d - u) < dw / 2 + .5) || (gable && Math.abs(u - L / 2) < .7 && false)) continue; holes.push({ u, w: .42, t: .34, z0: 1.18, z1: 1.76, deep: .3 }); } }
    const top = (u => { const c = crumble(k, L); return gable ? u => high * Math.min(1, .5 + c(u) * .55) + Math.max(0, up * (1 - Math.abs(2 * u - L) / (L - .3)) * (ruin ? Math.min(1, c(u) * 1.1) : 1)) : u => high * c(u); })();
    if (ruin) for (const q of holes) q.z1 = Math.min(q.z1, 9); const fits = holes.filter(q => { for (let t = -.5; t <= .5; t += .25) if (top(clamp(q.u + q.w * t * 1.2, 0, L)) < q.z1 + .06) return false; return true; }), cutDoor = holes.filter(q => !q.deep && q.z0 === 0 && !fits.includes(q)).map(q => ({ ...q, z1: Math.max(.6, Math.min(...[-.6, -.3, 0, .3, .6].map(t => top(clamp(q.u + q.w * t, 0, L)))) - .05) }));
    g.add(wall({ A, B, ztop: top, thick, holes: [...fits, ...cutDoor], seed: seed + k * 3, step: small ? .7 : .8, rise: .65 })); stop(S, F.at(...A), F.at(...B), my.map(u => [u, dw * 1.3]), z, ruin ? 2 : high, thick);
    if (gable && !small && !o.plain) for (const s of [-1, 1]) for (let i = 0; i < 4; i++) { // ring-stones along the slope and pegs under the eaves line, to tie the roof to
      const t = (i + .6) / 4.4, u = L / 2 + s * (L / 2 - .25) * (1 - t), zz = high + up * t - .28, X = mix(A[0], B[0], u / L), Y = mix(A[1], B[1], u / L), n = [(B[1] - A[1]) / L, -(B[0] - A[0]) / L]; if (ruin && (top(u) < zz + .1 || rnd() < .4)) continue; const [x, y] = F.at(X + n[0] * (.06 - .055 * zz), Y + n[1] * (.06 - .055 * zz)); S.put(el, 'granite', 'peg', () => outwardPeg(), { x, y, z: z + zz, rot: F.turn(Math.atan2(n[1], n[0])) }, () => new Geo().box(0, .3, -.06, .06, -.06, .06), 30); }
  }
  S.mesh(el, mat).add(g, { x: F.x, y: F.y, z, rot: F.rot }); if (extra.p.length) S.mesh(el, 'timber').add(extra, { x: F.x, y: F.y, z, rot: F.rot });
  S.mesh(el, 'clayfloor').add(new Geo().sheet(Math.max(2, Math.round(F.long / 2)), Math.max(2, Math.round(F.wide / 2)), (u, v) => [(u * 2 - 1) * (a - .3), (v * 2 - 1) * (b - .3), .035]), { x: F.x, y: F.y, z, rot: F.rot });
  if (!ruin && o.roof !== false) { const t = thatch(F.long, F.wide, high, up, { seed }); for (const [m, k] of [['thatch', 'roof'], ['timber', 'wood'], ['rope', 'rope']]) S.mesh(el === 'temple' ? el : o.roofs || el, m).add(t[k], { x: F.x, y: F.y, z, rot: F.rot }); }
  return { ...F, high, up, a, b, thick, doors, dw, s: (o.open ?? doors[0]?.[0]) === 2 ? -1 : 1 };
}
const outwardPeg = () => bars([[[[-.1, 0, 0], [.33, 0, .02]], [.075, .06], 8]]);

// What stands in a house: hearth, jars, mats, bundles. Which house had what is not known; the kinds are.
export function goods(S, el, F, seed, rich = 1) {
  const rnd = random(4000 + seed), inX = F.a - F.thick - .45, inY = F.b - F.thick - .45; if (inX < .5 || inY < .4) return; const free = (u, v, r) => !F.doors.some(([k, d]) => { const p = k === 0 ? [-F.a + d, -F.b] : k === 2 ? [F.a - d, F.b] : k === 1 ? [F.a, -F.b + d] : [-F.a, F.b - d]; return Math.hypot(u - p[0], v - p[1]) < r + 1.35; });
  const spots = []; for (let i = 0; i < 40 && spots.length < 5 * rich; i++) { const long = rnd() < .7, s = rnd() < .5 ? -1 : 1, u = long ? (rnd() * 2 - 1) * inX : s * inX, v = long ? s * inY : (rnd() * 2 - 1) * inY; if (!free(u, v, .3) || spots.some(p => Math.hypot(p[0] - u, p[1] - v) < .75)) continue; spots.push([u, v]); }
  spots.forEach(([u, v], i) => { const [x, y] = F.at(u, v), kind = ['jar', 'pot', 'mat', 'jar2', 'basket'][i % 5]; S.put(el, kind === 'mat' ? 'mat' : kind === 'basket' ? 'basket' : 'pottery', kind, SHAPES[kind], { x, y, z: F.z + .04, rot: rnd() * 6.3, s: .85 + .3 * rnd() }, null, 28); if (kind !== 'mat') S.post(x, y, .22, F.z - .2, F.z + 1); });
}
// The great Inca jar (urpu): pointed foot, high shoulder, long flaring neck; and a footed cooking pot, a rolled mat and a basket.
const lathe = P => () => new Geo().lathe(P, 24);
export const urpu = (s = 1) => { const P = [[0, 0], [.03, .01], [.10, .07], [.19, .18], [.245, .30], [.255, .40], [.225, .50], [.15, .58], [.085, .63], [.068, .70], [.072, .77], [.10, .83], [.135, .86], [.125, .865], [.07, .80], [.0, .78]].map(([r, z]) => [r * s, (z - .05) * s]); return new Geo().lathe(P, 26).add(new Geo().lathe([[.125, 0], [.185, 0], [.175, .05], [.14, .062], [.115, .035]].map(([r, z]) => [r * s, z * s]), 18)).add(bars([-1, 1].map(k => [[[k * .24 * s, 0, .27 * s], [k * .31 * s, 0, .31 * s], [k * .31 * s, 0, .37 * s], [k * .245 * s, 0, .41 * s]], .018 * s, 6]))); };
export const SHAPES = {
  jar: () => urpu(1), jar2: () => urpu(.72), pot: lathe([[0, 0], [.09, 0], [.075, .02], [.035, .06], [.04, .10], [.11, .15], [.155, .22], [.15, .29], [.115, .33], [.135, .37], [.125, .37], [.1, .33], [.0, .30]]),
  mat: () => bars([[[[-.7, 0, .12], [.7, 0, .12]], .12, 12]]), basket: lathe([[0, 0], [.17, 0], [.21, .12], [.225, .26], [.21, .26], [.19, .1], [0, .08]]),
};
