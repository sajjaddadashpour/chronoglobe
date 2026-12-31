// About 1000 CE: the shore about twenty years before the Norse houses. What is left of older camps, the animals, and the fir that carries the mark of 993.
// Known: the Dorset camped on the south shore of the bay more than 200 years before the Norse (Parks Canada); fireplaces of Indigenous people lie all over the
// site, some of them east of hall D (Wallace 2003); ancestors of the Beothuk made fires on beds of fist-sized stones (Heritage NL). Every exact spot here is ours.
import { Geo, random } from '../lib.mjs';
import { noise } from '../teotihuacan/hand.mjs';
import { boulder, ease, ground, shrub } from './land.mjs';

export const CAMP = [-108, -30], FIRE = [24.5, 3.5], FIR = [36, -10], TAU = Math.PI * 2;
export const materials = {
  burntstone: { colour: 'a88e80', surface: 'rock', tile: .5, rough: .95 }, sootstone: { colour: '7c7470', surface: 'rock', tile: .5, rough: .95 },
  chert: { colour: '8b8f86', surface: 'limestone', tile: .3, rough: .35 }, crumbs: { colour: '1f1c1a', surface: 'cloth', rough: 1 },
};
// How bare, wet, grown and stony: the floor of the old tent is still thin, the fireplace grows over.
export const worn = soil => (x, y) => {
  const [b, w, g, s] = soil(x, y), n = .5 * noise(x / 1.3, y / 1.3, 5) + .35 * noise(x / .5, y / .5, 8), a = Math.hypot(x - CAMP[0], y - CAMP[1]) + n, f = Math.hypot(x - FIRE[0], y - FIRE[1]) + .6 * n;
  const floor = ease(2.6, 1.5, a), round = ease(4.6, 3.0, a), hearth = ease(1.3, .6, f), near = ease(3.2, 1.6, f);
  return [Math.max(b, .72 * floor, .85 * hearth), w * (1 - .8 * round), g * (1 - .82 * floor) * (1 - .45 * round) * (1 - hearth) * (1 - .55 * near), Math.max(s, .55 * floor)];
};
const cobble = k => () => { const g = new Geo(), q = random(90 + k), a = q() * 9, b = q() * 9; return g.sheet(14, 9, (u, v) => { const p = u * TAU, t = (v - .5) * Math.PI, x = Math.cos(p) * Math.cos(t), y = Math.sin(p) * Math.cos(t), z = Math.sin(t), r = 1 + .13 * Math.sin(x * 2.3 + a) * Math.cos(y * 2.1 + b) + .06 * noise(x * 2 + a, y * 2 + z * 2, k); return [x * r * .62, y * r * .5, z * r * .4]; }, true); };
const far = () => new Geo().box(-.5, .5, -.42, .42, -.34, .34);
const flake = k => () => { const g = new Geo(), q = random(30 + k), n = 6, P = Array.from({ length: n }, (_, i) => { const a = i / n * TAU, r = .6 + .5 * q(); return [Math.cos(a) * r, Math.sin(a) * r * .6, 0]; }); for (let i = 0; i < n; i++) { const a = P[i], b = P[(i + 1) % n]; g.tri ? g.tri(a, b, [.1, .05, .22]) : g.quad(a, b, [.12, .05, .22], [.1, .05, .22]); } return g; };

// A flat rock that the tide leaves dry: its top is .34 high for every metre of its size.
const slab = k => () => { const g = new Geo(), q = random(60 + k), a = q() * 9; return g.sheet(26, 12, (u, v) => { const p = u * TAU, t = Math.min(1, v * 1.7), c = Math.cos(p), d = Math.sin(p), R = (1 + .16 * noise(c * 1.7 + a, d * 1.7, k) + .06 * noise(c * 5, d * 5 + a, 3)) * (v > .59 ? 1 - ((v - .59) / .41) : .80 + .20 * Math.sin(t * 1.5708)), z = v < .59 ? -.45 + .74 * t ** .8 : .29 + .05 * Math.sin((v - .59) / .41 * 1.5708); return [c * R * 1.05, d * R * .72, z + .035 * noise(c * R * 3 + a, d * R * 3, 7) * (v > .3 ? 1 : 0)]; }, true); };
// A balsam fir close by: whorls of flat branches with twigs on both sides, bare wood below. Metres.
const FIRH = 7.2;
const boughs = (every, wide, seed) => () => {
  const g = new Geo(), q = random(seed); g.t = []; const card = (p, d, side, l, w) => { const n = [side[1] * d[2] - side[2] * d[1], side[2] * d[0] - side[0] * d[2], side[0] * d[1] - side[1] * d[0]], m = n[2] < 0 ? -1 : 1, e = side.map(v => v * w / 2), N = [p[0] * .35 + n[0] * m, p[1] * .35 + n[1] * m, n[2] * m + .2], L = Math.hypot(...N), id = [[-1, 0], [1, 0], [1, 1], [-1, 1]].map(([a, b]) => g.vert(...p.map((v, i) => v + e[i] * a + d[i] * l * b), N[0] / L, N[1] / L, N[2] / L)); g.t.push(0, 0, 1, 0, 1, 1, 0, 1); g.i.push(id[0], id[1], id[2], id[0], id[2], id[3]); };
  for (let k = 0; k < 27; k++) { const t = k / 27, z = 1.5 + (FIRH - 1.62) * t ** .94, n = 6 - (t > .7 ? 1 : 0), L = 1.42 * (1 - t) ** .82 + .10; for (let i = 0; i < n; i++) { const a = (i + .5 * (k % 2) + .28 * (q() - .5)) / n * TAU, l = L * (.8 + .35 * q()), out = [Math.cos(a), Math.sin(a)], side = [-out[1], out[0], 0], at = s => [out[0] * l * s, out[1] * l * s, z + l * (.16 * s - (.62 - .55 * t) * s * s)], rise = (s, h = .02) => (at(s + h)[2] - at(s)[2]) / h / l;
    for (let s = .16; s < 1; s += every / l * (1 + .3 * q())) for (const w of [-1, 1]) { const p = at(s), up = rise(s), y = .62 + .2 * q(), d = [out[0] * (1 - y) + side[0] * w * y, out[1] * (1 - y) + side[1] * w * y, up * .7 - .06 + .08 * q()], D = Math.hypot(...d), len = (.13 + .36 * l / 1.4 * (1 - s) ** .7) * (.8 + .4 * q()), e = [d[1] / D, -d[0] / D, .16 * (q() - .5)]; card(p, d.map(v => v / D), e, len, wide * (.8 + .4 * q()) + len * .16); }
    const tip = at(.86); card(tip, [out[0] * .95, out[1] * .95, rise(.9) * .8], side, l * .24 + .06, wide + .04); } }
  for (let i = 0; i < 4; i++) { const a = i * 1.57; card([0, 0, FIRH - .16], [Math.cos(a) * .3, Math.sin(a) * .3, .95], [-Math.sin(a), Math.cos(a), 0], .26, .08); } return g;
};
const wood = n => () => { const g = new Geo(), q = random(12); g.bar([[0, 0, FIRH], [.03, .02, 4.4], [-.02, 0, 2], [0, 0, .25], [0, 0, -.15]], [.008, .055, .098, .118, .17], n); for (let i = 0; i < 16; i++) { const a = q() * TAU, z = .55 + 1.0 * q(), l = .18 + .4 * q(); g.bar([[Math.cos(a) * .08, Math.sin(a) * .08, z], [Math.cos(a) * l, Math.sin(a) * l, z - .05 - .1 * q()]], [.009, .003], 4); } for (let k = 0; k < 27; k++) { const t = k / 27, z = 1.5 + (FIRH - 1.62) * t ** .94, L = 1.42 * (1 - t) ** .82 + .10; for (let i = 0; i < 6; i++) { const a = (i + .5 * (k % 2)) / 6 * TAU, at = s => [Math.cos(a) * L * s, Math.sin(a) * L * s, z + L * (.16 * s - (.62 - .55 * t) * s * s) - .008]; g.bar([at(0), at(.45), at(.9)], [.016 * (1 - t) + .004, .009 * (1 - t) + .003, .002], 4); } } return g; };

export function before(S) {
  const rnd = random(1000);
  // the floor of a tent: stones that once held its edge down, half sunk, with a gap for the way in
  for (let i = 0; i < 25; i++) { const a = i / 25 * TAU + .1 * (rnd() - .5); if (Math.abs(a - 2.25) < .24) continue; const r = 1.95 + .28 * (rnd() - .4), s = .22 + .22 * rnd(); boulder(S, 'south-camp', CAMP[0] + Math.cos(a) * r, CAMP[1] + Math.sin(a) * r, s, rnd() * TAU, i % 3, -s * .16); }
  for (let i = 0; i < 9; i++) { const a = i / 9 * TAU, x = CAMP[0] + .1 + Math.cos(a) * .34, y = CAMP[1] - .1 + Math.sin(a) * .28; S.put('south-camp', i % 3 ? 'sootstone' : 'burntstone', 'cobble' + i % 3, cobble(i % 3), { x, y, z: ground(x, y) + .02, rot: rnd() * TAU, s: .15 + .05 * rnd() }, far, 30); }
  for (let i = 0; i < 130; i++) { const a = rnd() * TAU, r = .9 * Math.sqrt(rnd()), x = CAMP[0] + 1.0 + Math.cos(a) * r, y = CAMP[1] + .75 + Math.sin(a) * r * .8; S.put('south-camp', 'chert', 'flake' + i % 3, flake(i % 3), { x, y, z: ground(x, y) + .012, rot: rnd() * TAU, s: .012 + .034 * rnd() ** 2 }, () => new Geo(), 9); }
  // a fire on a bed of fist-sized stones, cracked and reddened, with charcoal between them
  for (let i = 0; i < 190; i++) { const a = i * 2.39996, r = .058 * Math.sqrt(i) * (1 + .12 * (rnd() - .5)), x = FIRE[0] + Math.cos(a) * r, y = FIRE[1] + Math.sin(a) * r * .86, k = Math.floor(rnd() * 3), hot = r < .5 + .15 * rnd(); S.put('fire-bed', hot ? rnd() < .5 ? 'burntstone' : 'sootstone' : rnd() < .7 ? 'boulder' : 'burntstone', 'cobble' + k, cobble(k), { x, y, z: ground(x, y) + .045 * (1 - r) + .02 * rnd(), rot: rnd() * TAU, s: .085 + .06 * rnd() }, far, 24); }
  for (let i = 0; i < 260; i++) { const a = rnd() * TAU, r = .62 * Math.sqrt(rnd()), x = FIRE[0] + Math.cos(a) * r, y = FIRE[1] + Math.sin(a) * r * .86; S.put('fire-bed', 'crumbs', 'far', far, { x, y, z: ground(x, y) + .05 * (1 - r) + .035, rot: rnd() * TAU, s: .010 + .022 * rnd() }, () => new Geo(), 9); }
  // low rocks at the edge of the tide, where the seals lie
  for (const [x, y, s, k] of ROCKS) { S.put('shore', 'boulder', 'slab' + k, slab(k), { x, y, z: SEA + LOW, rot: k * 2.1, s }, slab(k), 60); S.post(x, y, s * .6, SEA - 1, SEA + 1); }
  // the fir of 993, tall and alone, with low growth at its foot
  { const at = { x: FIR[0], y: FIR[1], z: ground(...FIR), rot: 0, s: 1 }; S.put('marked-fir', 'needle', 'boughs', boughs(.050, .055, 3), at, boughs(.17, .16, 3), 45); S.put('marked-fir', 'pole', 'firwood', wood(10), at, wood(5), 45); } S.post(...FIR, .35, ground(...FIR), ground(...FIR) + 2);
  for (const [x, y, s] of [[1.9, 1.2, .8], [-1.4, 2.0, .7], [2.2, -1.5, .9]]) shrub(S, 'woods', FIR[0] + x, FIR[1] + y, s, x);
  S.rows = company();
}
export const SEA = -4.2, LOW = -.27, ROCKS = [[-121.8, -16.2, 1.5, 0], [-123.6, -13.0, 1.7, 1], [-125.8, -17.4, 1.6, 2], [-82.0, 65.5, 1.6, 2], [-84.6, 68.6, 1.4, 0]];

// Who lies, swims and grazes where, as rows for `crews` in place.json: shape, x, y, z, turn. A test compares them.
export function company() {
  const r = q => q.map(v => typeof v === 'number' ? Math.round(v * 1000) / 1000 : v), on = (n, x, y, a, up = 0) => r([n, x, y, Math.max(ground(x, y), SEA - .1) + up, a]), swim = (x, y, a) => r(['eider', x, y, SEA - .045, a]);
  const lie = (n, i, a, dx = 0) => r([n, ROCKS[i][0] + dx, ROCKS[i][1], SEA + LOW + ROCKS[i][2] * .34 - .035, a]);
  return { shore: [lie('seal', 0, 2.6), lie('sleeper', 1, .5), lie('seal', 2, -.7), on('sleeper', -118.2, -19.4, -.25), on('sleeper', -117.0, -21.6, 2.5), on('seal', -118.9, -23.6, -2.9),
    ...[[-132, -8, .3], [-133.2, -6.9, .5], [-131.2, -6.2, .1], [-134.6, -9.2, .6], [-130.4, -9.6, .2]].map(q => swim(...q)), on('eider', -120.4, -9.6, 2.2, .01), on('eider', -119.6, -8.4, 2.7, .01)],
  bay: [lie('seal', 3, -2.3), lie('sleeper', 4, .8), ...[[-88, 62, -.6], [-89.4, 63.2, -.4], [-87.1, 63.9, -.9], [-90.6, 61.4, -.5], [-86.2, 61.0, -.7], [-91.8, 63.4, -.3]].map(q => swim(...q))],
  heath: [on('stag', 30.5, 9.0, 2.6), on('cow', 34.5, 12.6, 1.9), on('cow', 36.0, 7.4, -2.6)] };
}
