// The stone houses on the slopes, about 30 CE. Excavated Nabataean houses (ez-Zantur, among others) have cut-stone walls, rooms round a small
// court, flat roofs carried by arches, and plaster inside. Which house stood where, its height, windows and roof are ours.
// Near by, every stone is a shape (blockstone); far off, the joints are a picture (housestone).
// Eight shapes, used again and again. Each is a set of rooms { x0, x1, y0, y1, h } round a court; x to the right, y into the house, z up.
import { Geo, random } from '../lib.mjs';
import { noise } from '../teotihuacan/hand.mjs';

const DOWN = -5, PAR = .72, T = .36; // how deep the walls go, the height of the wall round a roof, how thick it is
const PLANS = [
  { skin: 'housestone', door: -1.2, rooms: [[-5.5, 1.6, 0, 3.8, 3.5], [1.6, 5.5, 0, 4.6, 6.4], [-5.5, -2, 3.8, 10, 3.3], [2.1, 5.5, 4.6, 10, 3.4], [-2, 2.1, 7, 10, 3.3]], court: [-2, 2.1, 3.8, 7] },
  { skin: 'stucco', door: 1.4, rooms: [[-4.5, 4.5, 0, 3.6, 3.6], [-4.5, -1.2, 3.6, 11, 6.3], [1.6, 4.5, 3.6, 11, 3.2], [-1.2, 1.6, 8, 11, 3.2]], court: [-1.2, 1.6, 3.6, 8] },
  { skin: 'housestone', door: .4, rooms: [[-6.5, 6.5, 0, 3.6, 3.4], [-6.5, -2.6, 3.6, 9, 6.2], [2.8, 6.5, 3.6, 9, 3.3], [-2.6, 2.8, 6.4, 9, 3.3]], court: [-2.6, 2.8, 3.6, 6.4] },
  { skin: 'mudplaster', door: -1, rooms: [[-4, 4, 0, 3.8, 3.2], [.4, 4, 3.8, 8, 5.7]], yard: [-4, .4, 3.8, 8] },
  { skin: 'housestone', door: 1.8, rooms: [[-5, 5, 0, 3.7, 6.5], [-5, -1.8, 3.7, 12, 3.4], [2, 5, 3.7, 12, 3.3], [-1.8, 2, 9.2, 12, 3.4]], court: [-1.8, 2, 3.7, 9.2] },
  { skin: 'mudplaster', door: 0, rooms: [[-5.2, 5.2, 0, 3.6, 3.3], [-5.2, -1.6, 3.6, 9.5, 3.1]], yard: [-1.6, 5.2, 3.6, 9.5] },
  { skin: 'stucco', door: -2.2, rooms: [[-5.6, 0, 0, 4, 3.4], [0, 5.6, 0, 4, 6.6], [2.2, 5.6, 4, 10.4, 3.5], [-5.6, -2, 4, 10.4, 3.3], [-2, 2.2, 7.4, 10.4, 3.3]], court: [-2, 2.2, 4, 7.4] },
  { skin: 'housestone', door: -.6, rooms: [[-3.8, 3.8, 0, 4, 3.4], [-3.8, 3.8, 4, 8, 6.1]] },
];
export const SIZE = PLANS.map(p => { const all = [...p.rooms, ...(p.yard ? [p.yard] : [])]; return { w: 2 * Math.max(...all.map(r => r[1])), d: Math.max(...all.map(r => r[3])), door: p.door }; });

// One face of cut stone, looking to -y: every block stands out a little differently. holes: [x0, x1, z0, z1].
export function courses(g, x0, x1, z0, z1, holes, rnd, y = 0, keep = null) {
  let z = z0; while (z < z1 - .05) {
    let hh = .34 + .13 * rnd(); if (z1 - z - hh < .2) hh = z1 - z; const zm = z + hh / 2, gaps = holes.filter(h => zm > h[2] && zm < h[3]).sort((a, b) => a[0] - b[0]); let x = x0;
    for (const [a, b] of [...gaps.map(h => [h[0], h[1]]), [x1, x1]]) { let q = x; while (q < a - .02) { let l = .5 + rnd() * .75; if (a - q - l < .32) l = a - q; const d = y - .008 - .032 * rnd(), j = .008, t = .014; if (!keep || keep(q + l / 2, zm)) g.quad([q + j, y, z + j], [q + l - j, y, z + j], [q + l - j - t, d, z + j + t], [q + j + t, d, z + j + t]).quad([q + j + t, d, z + hh - j - t], [q + l - j - t, d, z + hh - j - t], [q + l - j, y, z + hh - j], [q + j, y, z + hh - j]).quad([q + j, y, z + hh - j], [q + j, y, z + j], [q + j + t, d, z + j + t], [q + j + t, d, z + hh - j - t]).quad([q + l - j, y, z + j], [q + l - j, y, z + hh - j], [q + l - j - t, d, z + hh - j - t], [q + l - j - t, d, z + j + t]).quad([q + j + t, d, z + j + t], [q + l - j - t, d, z + j + t], [q + l - j - t, d, z + hh - j - t], [q + j + t, d, z + hh - j - t]); q += l; } x = Math.max(x, b); }
    z += hh; }
}
// A flat face looking to -y with openings cut out of it, and the sides of the openings.
function sheet(g, x0, x1, z0, z1, holes, deep) {
  const X = [...new Set([x0, x1, ...holes.flatMap(h => [h[0], h[1]])])].sort((a, b) => a - b);
  for (let i = 0; i + 1 < X.length; i++) { const m = (X[i] + X[i + 1]) / 2; let z = z0; for (const h of holes.filter(h => m > h[0] && m < h[1]).sort((a, b) => a[2] - b[2])) { if (h[2] > z) g.quad([X[i], 0, z], [X[i + 1], 0, z], [X[i + 1], 0, h[2]], [X[i], 0, h[2]]); z = h[3]; } g.quad([X[i], 0, z], [X[i + 1], 0, z], [X[i + 1], 0, z1], [X[i], 0, z1]); }
  for (const [a, b, c, d] of holes) g.quad([a, 0, c], [a, 0, d], [a, deep, d], [a, deep, c]).quad([b, 0, d], [b, 0, c], [b, deep, c], [b, deep, d]).quad([a, 0, d], [b, 0, d], [b, deep, d], [a, deep, d]).quad([b, 0, c], [a, 0, c], [a, deep, c], [b, deep, c]);
}

export function house(n) {
  const plan = PLANS[n], rnd = random(700 + n), G = {}, far = {}, M = m => G[m === 'housestone' ? 'blockstone' : m] ||= new Geo(), W = m => far[m] ||= new Geo(), skin = plan.skin, R = plan.rooms, stone = skin === 'housestone', trim = stone ? 'housestone' : 'limeroof';
  R.forEach(([x0, x1, y0, y1, h], ri) => {
    W(skin).box(x0, x1, y0, y1, DOWN, h + PAR); W('limeroof').box(x0 + T, x1 - T, y0 + T, y1 - T, h + PAR - .02, h + PAR + .012);
    // the roof, the wall round it with its coping
    M('limeroof').quad([x0 + T, y0 + T, h], [x1 - T, y0 + T, h], [x1 - T, y1 - T, h], [x0 + T, y1 - T, h]); const up = h + PAR, rim = M(skin);
    for (const [a, b] of [[[x0 + T, y1 - T], [x0 + T, y0 + T]], [[x1 - T, y0 + T], [x1 - T, y1 - T]], [[x1 - T, y1 - T], [x0 + T, y1 - T]], [[x0 + T, y0 + T], [x1 - T, y0 + T]]]) rim.quad([...b, h], [...a, h], [...a, up], [...b, up]);
    for (const [a, b, c, d] of [[x0 - .05, x1 + .05, y0 - .05, y0 + T + .03], [x0 - .05, x1 + .05, y1 - T - .03, y1 + .05], [x0 - .05, x0 + T + .03, y0 + T + .03, y1 - T - .03], [x1 - T - .03, x1 + .05, y0 + T + .03, y1 - T - .03]]) M(trim).box(a, b, c, d, up, up + .09);
    // the four sides; where another room stands against one, only the part above that room shows
    for (const [side, a, b, at] of [['front', x0, x1, { x: 0, y: y0, z: 0, rot: 0 }], ['right', y0, y1, { x: x1, y: 0, z: 0, rot: Math.PI / 2 }], ['back', -x1, -x0, { x: 0, y: y1, z: 0, rot: Math.PI }], ['left', -y1, -y0, { x: x0, y: 0, z: 0, rot: -Math.PI / 2 }]]) {
      const next = []; R.forEach((q, qi) => { if (qi === ri) return; const [u0, u1, v0, v1, k] = q, hit = side === 'front' ? Math.abs(v1 - y0) < .01 && [u0, u1] : side === 'back' ? Math.abs(v0 - y1) < .01 && [-u1, -u0] : side === 'right' ? Math.abs(u0 - x1) < .01 && [v0, v1] : Math.abs(u1 - x0) < .01 && [-v1, -v0]; if (hit && Math.min(hit[1], b) - Math.max(hit[0], a) > .01) next.push([Math.max(hit[0], a), Math.min(hit[1], b), k + PAR]); });
      const E = [...new Set([a, b, ...next.flatMap(q => [q[0], q[1]])])].sort((p, q) => p - q);
      for (let i = 0; i + 1 < E.length; i++) { const p = E[i], q = E[i + 1], m = (p + q) / 2, k = next.find(v => m > v[0] && m < v[1]), z0 = k ? k[2] : DOWN; if (z0 >= up - .05) continue;
        const inner = side === 'back' ? y1 < SIZE[n].d - .01 : side === 'front' ? y0 > .01 : side === 'right' ? x1 < SIZE[n].w / 2 - .01 : x0 > -SIZE[n].w / 2 + .01, holes = [], L = q - p, entry = side === 'front' && y0 < .01 && plan.door > p && plan.door < q;
        if (entry) holes.push([plan.door - .56, plan.door + .56, 0, 2.15, 'door']);
        if (!k && inner && L > 1.6) holes.push([m - .5, m + .5, 0, 2.1, 'door']);
        if (!k && !inner && side !== 'back') { const c = Math.max(1, Math.floor(L / 2.3)); for (let j = 0; j < c; j++) { const x = p + L * (j + .5) / c + (rnd() - .5) * .35; if (entry && Math.abs(x - plan.door) < 1.15) continue; if (rnd() < .22) continue; holes.push([x - .2, x + .2, 1.95, 2.6, 'slit']); } }
        if (h > 5) { const c = Math.max(1, Math.floor(L / 1.75)); for (let j = 0; j < c; j++) { const x = p + L * (j + .5) / c, w = .36, z = h - 1.75; if (z < z0 + .1 || L < 1.1) continue; holes.push([x - w, x + w, z, z + 1.12, 'window']); } }
        const face = new Geo(), cut = new Geo(), dark = new Geo(), wood = new Geo(), head = new Geo(), black = new Geo(); sheet(face, p, q, z0, up, holes, .3);
        if (stone) courses(cut, p, q, Math.max(z0, -2.4), up, holes, rnd); else { // plaster that has come off near the ground and at a corner shows the stones
          const s = rnd() * 50 + n * 9; if (!k) courses(cut, p, q, -1.6, 2.6, holes, rnd, 0, (x, z) => z + noise(x * .55 + s, z * .8, 2.2) * 2.2 < .12); head.box(p, q, -.05, .02, z0, Math.max(z0 + .01, -.1)); }
        for (const [u, v, c, d, kind] of holes) { dark.quad([u, .3, c], [v, .3, c], [v, .3, d], [u, .3, d]); black.quad([u, -.02, c], [v, -.02, c], [v, -.02, d], [u, -.02, d]);
          if (kind === 'door') { head.box(u - .24, v + .24, -.10, .16, d, d + .3); for (const s of [u - .1, v + .1]) head.box(s - .1, s + .1, -.075, .16, c - .1, d); head.box(u - .2, v + .2, -.36, .3, c - .24, c); const ajar = inner ? .3 : 0; for (let j = 0; j < 4; j++) { const e = u + (v - u - ajar) * j / 4, f = u + (v - u - ajar) * (j + 1) / 4 - .012; wood.box(e, f, .17 - .008 * (j % 2), .22, c + .02, d); } for (const z of [.35, 1.05, 1.75]) wood.box(u, v - ajar, .13, .18, c + z, c + z + .11); }
          else if (kind === 'slit') { head.box(u - .16, v + .16, -.05, .1, d, d + .19); head.box(u - .1, v + .1, -.07, .1, c - .1, c); }
          else { head.box(u - .16, v + .16, -.07, .12, d, d + .22); head.box(u - .16, v + .16, -.13, .12, c - .13, c); for (const s of [-1, 1]) { const e = s < 0 ? u : v, o = rnd() < .25 ? .1 : .32; for (let j = 0; j < 3; j++) { const f = [e + s * (o * j / 3), -.03 - (.36 - o * .5) * j / 3], g2 = [e + s * (o * (j + .94) / 3), -.03 - (.36 - o * .5) * (j + .94) / 3], P = [[...f, c + .03], [...g2, c + .03], [...g2, d - .03], [...f, d - .03]]; wood.quad(...(s > 0 ? P : [P[1], P[0], P[3], P[2]])); wood.quad(...(s > 0 ? [P[1], P[0], P[3], P[2]] : P).map(r => [r[0], r[1] + .025, r[2]])); } } for (const z of [.37, .74]) wood.box(u, v, .1, .14, c + z, c + z + .04); wood.box((u + v) / 2 - .02, (u + v) / 2 + .02, .1, .14, c, d); } }
        if (h > 5 && z0 < h - 3.4) head.box(p, q, -.06, .02, h - 3.1, h - 2.96); for (let x = p + .4; x < q - .25; x += .78) { const r = .062 + .012 * rnd(), l = .14 + .1 * rnd(); if (h - .3 < z0) break; wood.bar([[x, .1, h - .2], [x, -l, h - .2]], [r, r], 7); for (let j = 0; j < 7; j++) { const e = t => [x + Math.cos(t * .8976) * r, -l, h - .2 + Math.sin(t * .8976) * r]; wood.tri([x, -l, h - .2], e(j), e(j + 1)); } }
        if (rnd() < .5 && L > 2) { const x = p + L * (.2 + .6 * rnd()); head.box(x - .1, x + .1, -.5, .1, h + .05, h + .11).box(x - .1, x - .06, -.5, .1, h + .11, h + .17).box(x + .06, x + .1, -.5, .1, h + .11, h + .17); }
        M(skin).add(face, at); M(stone ? skin : 'housestone').add(cut, at); M('shade').add(dark, at); W('shade').add(black, at); M('oldwood').add(wood, at); M(trim).add(head, at); }
    }
  });
  // the court: its floor, the stair to the roof, an oven, jars, a mill of basalt; a yard has a low wall instead of rooms
  const c = plan.yard || plan.court;
  if (c) { const [x0, x1, y0, y1] = c, g = M('pavement'), s = M(trim); g.box(x0, x1, y0, y1, -3, -.02); W('limeroof').box(x0, x1, y0, y1, -3, -.02);
    if (plan.yard) { const wall = M('housestone'), out = x0 < 0 && x1 < 3 ? x0 : x1; for (const [a, b, d, e] of [[Math.min(out, out - Math.sign(out) * .4), Math.max(out, out - Math.sign(out) * .4), y0, y1], [x0, x1, y1 - .4, y1]]) { wall.box(a, b, d, e, DOWN, 1.7); W('housestone').box(a, b, d, e, DOWN, 1.7); M('limeroof').box(a - .05, b + .05, d - .05, e + .05, 1.7, 1.78); } const sd = new Geo(); courses(sd, -x1, -x0, -1.2, 1.7, [], rnd); wall.add(sd, { x: 0, y: y1, z: 0, rot: Math.PI }); const s2 = new Geo(); out < 0 ? courses(s2, -y1, -y0, -1.2, 1.7, [], rnd) : courses(s2, y0, y1, -1.2, 1.7, [], rnd); wall.add(s2, { x: out, y: 0, z: 0, rot: out < 0 ? -Math.PI / 2 : Math.PI / 2 }); }
    const st = Math.min(13, Math.floor((x1 - x0 - .3) / .24)); for (let i = 0; i < st; i++) s.box(x0 + .1 + i * .24, x0 + .34 + i * .24, y0, y0 + .85, -.1, 3.4 * (i + 1) / 13);
    { const o = new Geo().lathe([[.5, 0], [.52, .3], [.4, .62], [.2, .74], [.16, .7], [.001, .4]], 14); M('mudplaster').add(o, { x: x1 - .8, y: y1 - .9, z: 0 }); }
  }
  // on the roofs: a reed shade on poles, jars, a stone roller, mats
  { const [x0, x1, y0, y1, h] = R[n === 7 ? 0 : R.length > 3 ? 2 : 1], a = x0 + .7, b = x1 - .7, d = y0 + .9, e = Math.min(y1 - .7, d + 2.6), P = M('oldwood'); for (const x of [a, b]) for (const y of [d, e]) P.bar([[x, y, h], [x + .03, y, h + 1.1], [x, y, h + 2.1]], [.05, .045, .04], 6); for (const y of [d, e]) P.bar([[a - .3, y, h + 2.1], [b + .3, y, h + 2.12]], [.04, .035], 6); for (let x = a - .2; x < b + .25; x += .13) P.bar([[x, d - .35, h + 2.16 + .02 * rnd()], [x + .02, e + .35, h + 2.16 + .02 * rnd()]], [.02, .018], 4);
    const Q = R[0], z = Q[4], roll = new Geo(); roll.bar([[-.4, 0, .17], [.4, 0, .17]], [.17, .17], 12); for (const s of [-1, 1]) for (let i = 0; i < 12; i++) { const p = t => [s * .4, Math.cos(t * .5236) * .17, .17 + Math.sin(t * .5236) * .17]; s > 0 ? roll.tri([s * .4, 0, .17], p(i), p(i + 1)) : roll.tri([s * .4, 0, .17], p(i + 1), p(i)); } M('limeroof').add(roll, { x: Q[0] + 1.3, y: Q[2] + 2.6, z, rot: .3 }); }
  return { G, far, roofs: R.map(r => r), court: c };
}
