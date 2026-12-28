// The ordinary buildings: about a hundred houses of field stone, their places and outlines mapped, their doors, niches and roofs by the common pattern.
import { Geo, random } from '../lib.mjs';
import { clamp, ground, land, mix, noise, plan, toWay, ways } from './land.mjs';
import { bars, carpentry, roof, stone, wall } from './masonry.mjs';

export const byNumber = new Map(plan.houses.map(h => [h.n, h]));
export const frame = h => { const c = Math.cos(h.rot), s = Math.sin(h.rot); return { ...h, z: land.rooms[h.n], at: (u, v) => [h.x + u * c - v * s, h.y + u * s + v * c], turn: a => h.rot + a }; };
// A wall that stops the visitor, with gaps where the doors are.
export function stop(S, A, B, gaps, z, high, thick = .8) { const L = Math.hypot(B[0] - A[0], B[1] - A[1]), U = [(B[0] - A[0]) / L, (B[1] - A[1]) / L], N = [-U[1] * thick / 2, U[0] * thick / 2]; const r = Math.min(.24, thick / 2); let a = 0; for (const [u, w] of [...gaps.sort((p, q) => p[0] - q[0]), [L + 9, 0]]) { const b = Math.min(L, u - w / 2); if (b - a > 2 * r + .02) (S.nav.bars ||= []).push({ l: [A[0] + U[0] * (a + r) + N[0], A[1] + U[1] * (a + r) + N[1], A[0] + U[0] * (b - r) + N[0], A[1] + U[1] * (b - r) + N[1], r], z: z - .5, h: z + high }); a = u + w / 2; } }

// o: { el, doors: [[side, u], ...], open: side, high, up, roof, niches, stone, seed, plaster }. Sides: 0 towards -v, 1 towards +u, 2 towards +v, 3 towards -u.
export function house(S, h, o = {}) {
  const F = frame(h), seed = h.n, rnd = random(900 + seed), ruin = S.phase === 'after', el = o.el, a = F.long / 2, b = F.wide / 2, small = F.wide < 3.6, high = o.high ?? (small ? 2.25 : 2.75 + .35 * rnd()), up = o.up ?? clamp(F.wide * .5 * 1.28, 1.6, 4.6), thick = o.thick ?? (small ? .6 : .78), mat = o.stone || 'fieldstone', C = [[-a, -b], [a, -b], [a, b], [-a, b]], z = F.z;
  let doors = o.doors; if (!doors && o.open === undefined) { const sides = [0, 2, 1, 3].map(k => { const e = 1.1, [x, y] = k % 2 ? F.at(k === 1 ? a + e : -a - e, 0) : F.at(0, k ? b + e : -b - e), step = ground(x, y) - z; return { k, d: toWay(x, y, 9) + (k % 2 ? 4 : 0) + (step > .5 ? 7 + 4 * step : step < -.8 ? 5 - step : 0) }; }).sort((p, q) => p.d - q.d), long = sides[0].k % 2 ? F.wide : F.long, n = sides[0].k % 2 ? 1 : F.long > 14 ? 3 : F.long > 9.5 ? 2 : 1; doors = Array.from({ length: n }, (_, i) => [sides[0].k, long * (i + .5) / n]); }
  doors ||= []; const g = new Geo(), extra = new Geo(), dw = o.door ?? (small ? .85 : 1.0), dh = small ? 1.75 : 1.95;
  // what is left of the walls today, by the spot, so that two walls agree where they meet
  const crumble = (A, B, L) => ruin && !o.keep ? u => { const x = mix(A[0], B[0], u / L), y = mix(A[1], B[1], u / L); return .80 + .20 * noise(x / 2.4 + 4, y / 2.4, seed) - .16 * Math.max(0, noise(x / 1.1, y / 1.1 + 7, seed)); } : () => 1, K = carpentry(F.wide, high, up), rock = (A, B, L, u, d, zz, size, k) => { const U = [(B[0] - A[0]) / L, (B[1] - A[1]) / L], [x, y] = F.at(A[0] + U[0] * u - U[1] * d, A[1] + U[1] * u + U[0] * d); stone(S, el, x, y, z + zz, size, F.turn(Math.atan2(U[1], U[0])), k); }; // one dressed stone in a wall: u along it, d inwards from its foot line
  for (let k = 0; k < 4; k++) {
    const A = C[k], B = C[(k + 1) % 4], L = Math.hypot(B[0] - A[0], B[1] - A[1]), gable = k % 2 === 1, holes = [], my = doors.filter(d => d[0] === k).map(d => d[1]);
    if (o.open === k) { // an open front: the square ends of the two gables, a pillar in the middle, and a beam across all three
      const w = .95, m = (thick + L / 2 - w / 2) / 2, gap = L / 2 - w / 2 - thick, q = u => [mix(A[0], B[0], u / L), mix(A[1], B[1], u / L)]; g.add(wall({ A: q(L / 2 - w / 2), B: q(L / 2 + w / 2), ztop: () => high * (ruin ? .8 : 1) - .26, thick, ends: true, seed: seed + 3, step: .5 })); stop(S, F.at(...A), F.at(...B), [[m, gap], [L - m, gap]], z, high, thick);
      for (let i = 0, zz = 0; zz < high * (ruin ? .72 : 1) - .5; i++) { const t = .30 + .05 * ((i * 7 + seed) % 3); for (const s of [-1, 1]) { const l = (i + (s > 0 ? 1 : 0)) % 2 ? .52 : .34; rock(A, B, L, L / 2 + s * (w / 2 - l / 2 + .015), (.055 * zz + thick - .03 * zz) / 2, zz + t / 2, [l, thick - .085 * zz + .02, t - .015], seed + i * 3 + s); } zz += t; }
      if (!ruin) { const d = K.rest - .19, v = k ? d : -d; extra.add(bars([[[[-a + thick - .3, v, high - .13], [a - thick + .3, v, high - .13]], .125, 12]], true)); } continue;
    }
    for (const u of my) { holes.push({ u, w: dw, t: dw * .8, z0: 0, z1: dh }); }
    if (gable && !small && L > 5) holes.push({ u: L / 2, w: .62, t: .5, z0: high + .45, z1: high + 1.35 });
    if (!small && o.niches !== false) { const n = Math.floor((L - 1.9) / 1.25); for (let i = 0; i < n; i++) { const u = L / 2 + (i - (n - 1) / 2) * 1.25; if (my.some(d => Math.abs(d - u) < dw / 2 + .5) || (gable && Math.abs(u - L / 2) < .7 && false)) continue; holes.push({ u, w: .42, t: .34, z0: 1.18, z1: 1.76, deep: .3 }); } }
    const top = (u => { const c = crumble(A, B, L); return gable ? u => ruin ? high * Math.min(1, .5 + c(u) * .55) * mix(c(u) / Math.min(1, .5 + c(u) * .55), 1, clamp(Math.min(u, L - u) / 1.2)) + Math.max(0, (K.wall(Math.abs(u - L / 2)) - high) * Math.min(1, c(u) * 1.1)) : K.wall(Math.abs(u - L / 2)) : u => high * c(u); })();
    if (ruin) for (const q of holes) q.z1 = Math.min(q.z1, 9); const fits = holes.filter(q => { for (let t = -.5; t <= .5; t += .25) if (top(clamp(q.u + q.w * t * 1.2, 0, L)) < q.z1 + .06) return false; return true; }), cutDoor = holes.filter(q => !q.deep && q.z0 === 0 && !fits.includes(q)).map(q => ({ ...q, z1: Math.max(.6, Math.min(...[-.6, -.3, 0, .3, .6].map(t => top(clamp(q.u + q.w * t, 0, L)))) - .05) }));
    const square = [o.open === (k + 3) % 4, o.open === (k + 1) % 4]; g.add(wall({ A, B, ztop: top, thick, holes: [...fits, ...cutDoor], seed: seed + k * 3, step: small ? .7 : .8, rise: .65, ends: square })); stop(S, F.at(...A), F.at(...B), my.map(u => [u, dw * 1.3]), z, ruin ? 2 : high, thick);
    // dressed stones where it matters: at the corners, turn and turn about; up both sides of each doorway; and across the head of every opening
    const mid = zz => (.055 * zz + thick - .03 * zz) / 2, deep = zz => thick - .085 * zz + .024;
    if (!small) for (let i = 0, zz = 0; ; i++) { const t = .30 + .05 * ((i * 5 + seed + k) % 3), l = i % 2 ? .74 : .40, w = i % 2 ? .40 : .74, cz = zz + t / 2; if (square[0]) { if (zz + t > top(.2) - .02) break; rock(A, B, L, (i % 2 ? .44 : .28) / 2 - .012, mid(cz), cz, [i % 2 ? .44 : .28, deep(cz), t - .015], seed + i); } else { if (zz + t > Math.min(top(.35), high) - .01) break; const o_ = .055 * cz - .016; rock(A, B, L, o_ + l / 2, o_ + w / 2, cz, [l, w, t - .012], seed + i * 3 + k); } zz += t; }
    if (square[1]) for (let i = 0, zz = 0; ; i++) { const t = .30 + .05 * ((i * 5 + seed) % 3), l = i % 2 ? .28 : .44, cz = zz + t / 2; if (zz + t > top(L - .2) - .02) break; rock(A, B, L, L - l / 2 + .012, mid(cz), cz, [l, deep(cz), t - .015], seed + i + 2); zz += t; }
    for (const q of [...fits, ...cutDoor]) { const wide = zz => mix(q.w, q.t, clamp((zz - q.z0) / (q.deep || q.z0 ? q.z1 - q.z0 : dh))), door = !q.deep && q.z0 === 0, whole = fits.includes(q);
      if (door) for (let i = 0, zz = 0, n = Math.max(1, Math.round(q.z1 / .33)), t = q.z1 / n; i < n; i++, zz += t) for (const s of [-1, 1]) { const l = (i + (s > 0 ? 1 : 0)) % 2 ? .50 : .30, cz = zz + t / 2; rock(A, B, L, q.u + s * (wide(cz) / 2 - .012 + l / 2), mid(cz), cz, [l, deep(cz), t - .012], seed + i * 7 + s); }
      if (!whole) continue; const h = door ? .30 : q.deep ? .13 : .22, zl = q.z1 + h / 2 - .006, l = wide(q.z1) + (door ? .62 : q.deep ? .20 : .40), room = Math.min(top(clamp(q.u - l / 2, 0, L)), top(clamp(q.u + l / 2, 0, L))); if (zl + h / 2 > room - .02) continue; if (q.deep) rock(A, B, L, q.u, thick - .03 * zl - .14 + .012, zl, [l, .28, h], seed + q.u * 5 | 0); else for (const s of [0, 1]) { const D = deep(zl) / 2 - .004; rock(A, B, L, q.u, mid(zl) + (s - .5) * (D + .008), zl, [l + .08 * s, D, h], (seed + q.u * 5 | 0) + s); } }
    if (ruin && !o.keep) for (let u = .5, n = 0; u < L - .4; u += .3 + .5 * rnd(), n++) { const near = [-.4, -.2, 0, .2, .4].map(d => top(clamp(u + d, 0, L))), zt = Math.min(...near); if (Math.max(...near) - zt > .22 || zt < .7 || rnd() < .35) continue; const w = .22 + .26 * rnd(), h = .12 + .14 * rnd(); rock(A, B, L, u, .055 * zt + .2 + (thick - .085 * zt - .4) * rnd(), zt + h * .28, [w, .2 + .2 * rnd(), h], seed + n); } // the loose stones on a broken wall's head
  }
  S.mesh(el, mat).add(g, { x: F.x, y: F.y, z, rot: F.rot }); if (extra.p.length) S.mesh(el, 'timber').add(extra, { x: F.x, y: F.y, z, rot: F.rot });
  S.mesh(el, 'clayfloor').add(new Geo().sheet(Math.max(2, Math.round(F.long / 2)), Math.max(2, Math.round(F.wide / 2)), (u, v) => [(u * 2 - 1) * (a - .3), (v * 2 - 1) * (b - .3), .035]), { x: F.x, y: F.y, z, rot: F.rot });
  if (!ruin && o.roof !== false) roof(S, el, F, { high, up, thick, seed, ...reach(F, high, up), pegs: !small && !o.plain });
  return { ...F, high, up, a, b, thick, doors, dw, s: (o.open ?? doors[0]?.[0]) === 2 ? -1 : 1 };
}

// How far the eaves and the gable ends can reach out before the grass would run into a terrace wall, higher ground or the next house.
export function reach(F, high, up, batter = .055) {
  const C = carpentry(F.wide, high, up, batter), others = plan.houses.filter(h => h.n !== F.n && ![31, 88, 159, 160].includes(h.n) && Math.hypot(h.x - F.x, h.y - F.y) < (h.long + F.long) / 2 + 3).map(frame), top = (x, y, pad = .22) => { let z = ground(x, y); for (const h of others) { const c = Math.cos(h.rot), s = Math.sin(h.rot), u = (x - h.x) * c + (y - h.y) * s, v = (y - h.y) * c - (x - h.x) * s; if (Math.abs(u) < h.long / 2 + pad && Math.abs(v) < h.wide / 2 + pad) z = Math.max(z, h.z + 3.35 + Math.max(0, 1.28 * (h.wide / 2 - Math.abs(v)))); } return z - F.z; };
  const line = (n, f) => Array.from({ length: n }, (_, i) => f(i / (n - 1))), free = (list, test) => list.find(test) ?? list.at(-1);
  return { over: [-1, 1].map(s => free([.6, .5, .4, .3, .2, .1, 0, -.15, -.3], o => line(3, k => (o > 0 ? .15 : -.3) + (o + .1) * k).every(d => line(12, t => mix(-F.long / 2 - .3, F.long / 2 + .3, t)).every(u => top(...F.at(u, s * (C.rest + d))) < C.grass(C.rest + d) - .12)))), gable: [-1, 1].map(s => free([.44, .3, .2, .1, 0, -.12, -.24, -.5, -.75, -1], o => line(3, k => (o > 0 ? .1 : -.1) + (o + .1) * k).every(d => line(9, t => mix(-C.rest, C.rest, t)).every(v => top(...F.at(s * (F.long / 2 + d), v), o > .3 ? .5 : .22) < C.grass(Math.abs(v)) - .12)))) };
}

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
