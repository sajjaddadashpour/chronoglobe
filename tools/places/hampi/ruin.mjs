// The king's court about 1567, two years after the battle: the platform without its hall, walls with gaps, burned beams, weeds. Federici passed then and found the houses standing but empty, "and there is dwelling in them nothing ... but Tygres and other wild beasts".
// Sure: the platform and long pieces of the walls stand to this day, the wooden halls are gone, and digs found ash and charcoal in the king's quarter. Where each beam and stone lies is ours.
import { Geo, random } from '../lib.mjs';
import { chart } from '../nature.mjs';
import { rough } from '../shushtar/shapes.mjs';
import { dibba, GATE, HALL, TOP, VERANDAH, walls } from './court.mjs';
import { axis, COURT, ease, ground, Land, natural, noise } from './court_land.mjs';

const PI = Math.PI, TAU = PI * 2;
const block = k => () => { const q = random(k + 3), a = .28 + .3 * q(), b = .22 + .16 * q(), c = .18 + .16 * q(); return rough(new Geo().box(-a, a, -b, b, 0, c * 2), { step: .22, amp: .025, wave: .5 }); };
const beam = k => () => { const q = random(k + 11), l = 2.2 + 2.4 * q(); return rough(new Geo().bar([[-l / 2, 0, .12], [0, .02, .12], [l / 2, 0, .12 + .1 * q()]], [.13, .15, .09], 7), { step: .35, amp: .03, wave: .7 }); };
const mound = k => () => new Geo().sheet(26, 9, (u, v) => { const a = u * TAU, r = (1 - v) * (1 + .3 * noise(Math.cos(a) * 1.5, Math.sin(a) * 1.5, k) + .1 * noise(Math.cos(a) * 5, Math.sin(a) * 5, k)); return [Math.cos(a) * r, Math.sin(a) * r, .34 * (1 - (1 - v) ** 2) + .07 * noise(Math.cos(a) * r * 5, Math.sin(a) * r * 5, k) * Math.min(1, 3 * (1 - v))]; }, true);

export function ruin(S) {
  S.nav.bars ||= []; S.lamps = []; S.fires = []; S.trees = []; const rnd = random(1567);
  const xs = axis(-100, 44, 3.2, 20, 3200, 36000, 1.13), ys = axis(-52, 52, 3.2, 20, 3200, 36000, 1.13), L = new Land(xs, ys, ground), at = L.at; L.natural = natural;
  dibba(S, { ruined: true }); walls(S, { lit: false, only: (x, y) => noise(x / 21, y / 21, 4) > -.24 });
  const put = (m, k, make, x, y, z, s = 1, far = null) => S.put('rubble', m, k, make, { x, y, z, rot: rnd() * TAU, s }, far, 50), stone = (x, y, z, s) => { const k = Math.floor(rnd() * 5); put(['granite', 'palegranite', 'pinkgranite', 'limewash', 'granite'][k], 'block' + k, block(k), x, y, z, s); };
  // on top: footings of the pillars, ash, charred beams
  const z = HALL.z; for (const x of [-6, -3, 0, 3, 6]) for (const y of [-6, -3, 0, 3, 6]) { S.put('rubble', 'granite', 'footing', () => rough(new Geo().box(-.34, .34, -.34, .34, 0, .16), { step: .2, amp: .012, wave: .5 }), { x, y, z: z - .02, rot: 0, s: 1 }, null); if (rnd() < .4) S.put('rubble', 'char', 'stump', () => rough(new Geo().bar([[0, 0, 0], [.02, 0, .4], [.0, .03, .8]], [.16, .15, .05], 8), { step: .15, amp: .03, wave: .6 }), { x, y, z: z + .12, rot: rnd() * 6, s: .6 + .9 * rnd() }, null); }
  for (let i = 0; i < 26; i++) { const k = i % 4; put('char', 'beam' + k, beam(k), -6.5 + 13 * rnd(), -6.5 + 13 * rnd(), z + .02 + .1 * rnd(), .7 + .5 * rnd()); } for (let i = 0; i < 9; i++) put(['ash', 'limewash', 'ash'][i % 3], 'mound' + i % 3, mound(i % 3 + 2), -5.5 + 11 * rnd(), -5.5 + 11 * rnd(), z - .03, .7 + 1.3 * rnd());
  for (let i = 0; i < 120; i++) { const a = rnd() * TAU, r = 7.4 * Math.sqrt(rnd()); stone(r * Math.cos(a), r * Math.sin(a), z - .03, .4 + .6 * rnd()); }
  // round the foot, and where the walls have fallen
  for (let i = 0; i < 260; i++) { const f = Math.floor(rnd() * 4) * PI / 2, u = -17 + 34 * rnd(), v = 16.6 + 4.5 * rnd() ** 2; if (Math.abs(u) < 2.6 && Math.abs(Math.sin(f)) < .5) continue; const x = Math.cos(f) * v - Math.sin(f) * u, y = Math.sin(f) * v + Math.cos(f) * u; stone(x, y, at(x, y) - .06, .5 + .9 * rnd()); }
  const [x0, x1, y0, y1] = COURT; for (let i = 0; i < 1500; i++) { const side = Math.floor(rnd() * 4), t = rnd(), x = side < 2 ? x0 + (x1 - x0) * t : side === 2 ? x0 : x1, y = side < 2 ? [y0, y1][side] : y0 + (y1 - y0) * t; if (noise(x / 21, y / 21, 4) > -.20) continue; const X = x + 5.5 * (rnd() - .5) * (1 + rnd()), Y = y + 5.5 * (rnd() - .5) * (1 + rnd()); stone(X, Y, at(X, Y) - .08 + .5 * rnd() ** 3, .8 + 1.3 * rnd()); }
  // the verandahs: their stone floors, stumps of wall, fallen beams
  for (const s of [-1, 1]) { const V = VERANDAH, a = s * V.y, b = s * (V.y + V.d); for (let x = V.x0; x < V.x1 - 1; x += 2.1) { const h = .75 - (rnd() < .2 ? .35 * rnd() : 0); S.put('rubble', ['granite', 'palegranite'][Math.floor(rnd() * 2)], 'plinth', () => rough(new Geo().box(-1.03, 1.03, -2.6, 2.6, -.4, 0), { step: .5, amp: .02, wave: .4 }), { x: x + 1, y: (a + b) / 2, z: h, rot: 0, s: 1 }, null); if (rnd() < .5) S.put('rubble', 'limewash', 'wallstump', () => rough(new Geo().box(-1.03, 1.03, -.17, .17, 0, 1), { step: .25, amp: .06, wave: .5 }), { x: x + 1, y: b, z: h - .05, rot: 0, s: [1, 1, .4 + 2 * rnd()] }, null); if (rnd() < .5) { const k = Math.floor(rnd() * 4); put('char', 'beam' + k, beam(k), x + rnd(), (a + b) / 2 + 3 * (rnd() - .5), h, .7 + .4 * rnd()); } if (rnd() < .4) put('ash', 'mound2', mound(4), x + rnd(), (a + b) / 2 + 3 * (rnd() - .5), h - .02, .6 + .8 * rnd()); } S.solid(V.x0, V.x1, Math.min(a, b), Math.max(a, b), -1, .7); }
  for (const s of [-1, 1]) { const y = s * 4.3; S.mesh('rubble', 'granite').add(rough(new Geo().box(GATE - 3.4, GATE + 3.4, y - 2.1, y + 2.1, -.4, s > 0 ? 4.6 : 2.7), { step: .6, amp: .07, wave: .6 })); S.solid(GATE - 3.4, GATE + 3.4, y - 2.2, y + 2.2, -1, 6); for (let i = 0; i < 46; i++) { const X = GATE + 11 * (rnd() - .5), Y = y + 9 * (rnd() - .5); if (Math.abs(Y) < 1.9 && Math.abs(X - GATE) < 7) continue; stone(X, Y, at(X, Y) - .05, .8 + 1.1 * rnd()); } }
  for (let i = 0; i < 260; i++) { const x = -94 + 74 * rnd(), y = -26 + 52 * rnd(); if (Math.abs(y) < 2.6) continue; stone(x, y, at(x, y) - .05, .25 + .5 * rnd() ** 2); }
  // two years of weeds: thorn and young trees where nobody sweeps
  for (let i = 0, k = 0; i < 3000 && k < 150; i++) { const x = -130 + 200 * rnd(), y = -75 + 150 * rnd(), near = Math.max(Math.abs(x), Math.abs(y)) < 21; if (near || (Math.abs(y) < 6 && x < -18) || noise(x / 15, y / 15, 7) < .05) continue; k++; S.trees.push([x, y, .25 + .5 * rnd(), 0, 'shrub']); } for (let i = 0; i < 46; i++) { const a = rnd() * TAU, r = 75 + 230 * rnd(), x = -28 + r * Math.cos(a), y = r * Math.sin(a); S.trees.push([x, y, .5 + .5 * rnd(), 0, rnd() < .3 ? 'palm' : 'thorn']); }
  L.draw(S, 'hills');
  S.nature = chart([-320, -260, 260, 260], 2.4, (x, y) => { const n = .5 + .5 * noise(x / 9, y / 9, 3), f = .5 + .5 * noise(x / 2.7, y / 2.7, 9), path = ease(1.5, 6, Math.abs(y)) , pf = Math.max(Math.abs(x), Math.abs(y)) < 17 ? 0 : 1, g = Math.max(x > -20 ? ease(17, 20, Math.max(Math.abs(x), Math.abs(y))) : path, 0) * pf * ease(.34, .7, .6 * n + .5 * f); return [0, 0, .85 * g, .2 * (1 - g)]; });
  void TOP; return { L, posts: S.nav.posts };
}
