// People, animals and goods: who stands and walks where. All of it is illustration: that these things were done here is known, not by whom or on which spot.
import { Geo, random } from '../lib.mjs';
import { frame, GT, jar, QB } from './city.mjs';
import { ground, lines } from './land.mjs';
import { TH } from './theatre.mjs';
import { world } from './treasury.mjs';

const seatOf = (x, y) => ground(x, y) + .06;
export function tents(S) { // 312 BCE: herders camp in the bare valley
  const el = 'camp', cloth = () => { const g = new Geo(), roof = (u, v) => { const x = -4 + 8 * u, y = -2.2 + 4.6 * v, ridge = 2.1 - 1.15 * Math.abs(v - .45) ** 1.3 * 1.9; return [x, y, ridge - .16 * Math.sin(u * Math.PI * 3) ** 2 - .35 * Math.abs(u - .5) ** 2]; }; g.sheet(24, 12, roof); g.sheet(24, 12, (u, v) => { const p = roof(1 - u, v); return [p[0], p[1], p[2] - .02]; }); g.sheet(16, 4, (u, v) => { const p = roof(u, 1); return [p[0], p[1] + .1 * v, p[2] * (1 - v)]; }); g.sheet(16, 4, (u, v) => { const p = roof(1 - u, 1); return [p[0], p[1] + .1 * v - .02, p[2] * (1 - v)]; }); return g; }, poles = () => { const g = new Geo(); for (const x of [-3.8, -1.3, 1.3, 3.8]) for (const y of [-2.1, -.15]) g.bar([[x, y, -.2], [x, y, y > -1 ? 2.05 : 1.15]], [.04, .035], 6); return g; };
  for (const [x, y, r] of [[-430, 610, .4], [-446, 594, 1.2], [-420, 640, -.4], [-520, 716, 2.1], [-545, 704, 1.6], [-505, 738, 2.8], [-216, 160, 1], [-232, 178, 1.9], [-418, 420, .2]]) { const p = { x, y, z: ground(x, y), rot: r }; S.put(el, 'goathair', 'tent', cloth, p); S.put(el, 'timber', 'tentpoles', poles, p); }
  // a family by the nearest tent, and a string of camels that has just come in
  { const who = (n, x, y, tx, ty) => S.statue('people', 'person', n, { x, y, z: ground(x, y), rot: Math.atan2(ty - y, tx - x) }, 22), load = (k, x, y, rot) => S.statue(el, 'hide', k, { x, y, z: ground(x, y), rot }, 26);
    who('elder', -426, 604.4, -424, 602); who('leader', -423.6, 602.8, -426, 604.4); who('wife', -428.6, 608.4, -432, 606); who('girl', -430.4, 606.6, -428.6, 608.4); load('camel-rest', -421.5, 607.5, 2.5); load('camel', -432, 599.6, 5.6);
    who('leader', -447.6, 655.2, -452, 660); who('porter', -449, 653.4, -447.6, 655.2); load('camel', -451.5, 659.5, .9); load('camel-rest', -455, 655.4, .3); load('camel-rest', -457.5, 661, 5.8); load('camel', -444.4, 660.8, 2.4);
    S.put(el, 'rosecut', 'hearth', () => { const g = new Geo(), q = random(4); for (let i = 0; i < 9; i++) { const a = i * .7; g.box(Math.cos(a) * .42 - .1 - q() * .04, Math.cos(a) * .42 + .1, Math.sin(a) * .42 - .1, Math.sin(a) * .42 + .1 + q() * .04, -.05, .14 + q() * .06); } return g; }, { x: -424.6, y: 605.6, z: ground(-424.6, 605.6) }); S.put(el, 'flame', 'flame', () => new Geo().lathe([[.0001, 1.31], [.15, 1.30], [.13, 1.335], [.06, 1.36], [.0001, 1.365]], 18), { x: -424.6, y: 605.6, z: ground(-424.6, 605.6) - 1.26 }); }
  herd(S, el, [[-436, 594, 9], [-425, 575, 16], [-480, 700, 14], [-226, 196, 7], [-400, 440, 8]]); const c = (x, y, r) => S.statue(el, 'hide', 'camel-rest', { x, y, z: ground(x, y), rot: r }, 26); c(-440, 622, 1); c(-436, 628, .7); c(-512, 706, 2); c(-228, 168, 4); c(-534, 716, .2); troupe(S, [...lines.path].reverse(), .8, false);
}
function herd(S, el, list) { const rnd = random(77); for (const [x, y, n] of list) for (let i = 0; i < n; i++) { const a = rnd() * 6.3, d = Math.sqrt(rnd()) * n * .75, X = x + Math.cos(a) * d, Y = y + Math.sin(a) * d; S.statue(el, 'hide', 'goat', { x: X, y: Y, z: ground(X, Y), rot: rnd() * 6.3, s: .85 + rnd() * .3 }, 22); } }
function troupe(S, path, speed, city = true) { const P = []; for (let i = 1; i < path.length; i++) { const L = Math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]), n = Math.max(1, Math.round(L / 9)); for (let j = 0; j < n; j++) { const x = path[i - 1][0] + (path[i][0] - path[i - 1][0]) * j / n, y = path[i - 1][1] + (path[i][1] - path[i - 1][1]) * j / n; P.push([+x.toFixed(2), +y.toFixed(2), +(ground(x, y) + (city ? .1 : 0)).toFixed(2)]); } } S.troupes.push({ path: P, speed, who: [['leader', 0, .7], ['camel', 2.9, .5], ['camel', 6.6, .6], ['camel', 10.3, .4], ['leader', 13.4, -.6], ['camel', 14.6, .6], ['donkey', 18.4, .4], ['porter', 20.2, -.3]] }); }

export function life(S) {
  const el = 'people', who = (name, x, y, tx, ty, z) => { S.statue(el, 'person', name, { x, y, z: z ?? seatOf(x, y), rot: Math.atan2(ty - y, tx - x) }, 22); S.post(x, y, .26, (z ?? seatOf(x, y)) - .3, (z ?? seatOf(x, y)) + 1.7); }, inF = (F, name, x, y, tx, ty, z) => { const [X, Y] = F.at(x, y), [A, B] = F.at(tx, ty); who(name, X, Y, A, B, F.z0 + z); }, beast = (kind, x, y, rot, s = 1) => { S.statue('animals', 'hide', kind, { x, y, z: ground(x, y), rot, s }, 26); S.post(x, y, kind === 'goat' ? .25 : .7, ground(x, y) - .3, ground(x, y) + 1.5); };
  // before the Treasury: a caravan rests, two men look up
  beast('camel-rest', 9.5, 18.2, 3.6); beast('camel-rest', 5.6, 21.2, 4.3); beast('camel', 1.5, 23.4, 4.0); who('leader', 8.2, 16.2, 5, 14); who('trader', 6.3, 15.0, 8.2, 16.2); who('elder', 1.2, 7.6, -8, -6); who('wife', 2.4, 6.7, -8, -6); who('porter', 14.5, 2.5, 6, 6);
  who('mason', -230.5, 163, -236, 150); who('mason', -262, 187, -266, 178); who('wife', -204, 170, -210, 160);
  who('elder', 131.4, 77.4, 128, 80); 
  // the road and the theatre
  who('girl', -392, 306, -400, 330); who('trader', -414, 322, -430, 300); who('leader', -412, 318, -414, 322); beast('donkey', -409, 316, 2.2); beast('camel-rest', -398, 340, .6); beast('camel-rest', -396, 346, 1.1); beast('camel', -406, 412, 1.5); who('porter', -404, 410, -406, 416);
  { const z0 = ground(TH.x + 8, TH.y), F = frame(TH.x, TH.y, 270, z0); // a rehearsal: two on the boards, some who listen, some who climb to their places
    inF(F, 'priest', 1.2, 7.4, -1, 0, 1.35); inF(F, 'elder', -2.4, 6.6, 1.2, 7.4, 1.35); inF(F, 'leader', -14, 9, -10, 11, 1.35); inF(F, 'trader', -8.2, -2.2, 0, 6, .06); inF(F, 'girl', 5.4, -6, 1, 6, .06); inF(F, 'wife', 6.4, -5.4, 1, 6, .06); inF(F, 'porter', -4.6, -6.2, 0, 6, .06);}
  // the street: buyers and sellers stand before the shops
  const rnd = random(303), A = [-560, 726], B = [-862, 779], L = Math.hypot(302, 53), u = [(B[0] - A[0]) / L, (B[1] - A[1]) / L], names = ['trader', 'wife', 'elder', 'girl', 'trader', 'leader', 'wife', 'porter', 'mason']; for (let i = 0; i < 30; i++) { const s = 18 + i * 9.2 + rnd() * 3, side = i % 2 ? 1 : -1, o = side * (5.0 + rnd() * 1.1), x = A[0] + u[0] * s - u[1] * o, y = A[1] + u[1] * s + u[0] * o; who(names[i % 9], x, y, x - u[1] * side + u[0] * (rnd() - .5), y + u[0] * side + u[1] * (rnd() - .5)); if (i % 3 === 0) who(names[(i + 4) % 9], x + u[0] * 1.1, y + u[1] * 1.1, x, y); if (i % 7 === 3) { beast('donkey', x - u[0] * 2.4 + u[1] * side * 1.4, y - u[1] * 2.4 - u[0] * side * 1.4, rnd() * 6); } }
  // camels being unloaded in the street
  beast('camel-rest', -706.5, 757.6, 2.9); beast('camel', -713.4, 758.4, 3.3); beast('camel-rest', -722, 747.6, .4); beast('donkey', -676.8, 755.2, 5.9); who('leader', -705.4, 755.4, -708, 754); who('porter', -709.6, 757.4, -706, 757);
  // fires: bowls of oil on stone stands in the hall of the Treasury, incense on the altar of Dushara
  const stand = () => new Geo().lathe([[.0001, 0], [.2, 0], [.2, .08], [.09, .16], [.075, .8], [.13, .9], [.21, 1.0], [.2, 1.02], [.06, .97], [.0001, .97]], 20), flame = () => new Geo().lathe([[.0001, 1.31], [.15, 1.30], [.13, 1.335], [.06, 1.36], [.0001, 1.365]], 18), basin = () => new Geo().lathe([[.0001, 0], [.34, 0], [.38, .1], [.62, .34], [.6, .36], [.3, .2], [.0001, .2]], 26);
  for (const [u, v] of [[-3.6, 12.6], [3.6, 12.6], [-3.6, 18.6], [3.6, 18.6]]) { const [x, y] = world(u, v); S.put('fires', 'housestone', 'lampstand', stand, { x, y, z: 1.8 }); S.put('fires', 'flame', 'flame', flame, { x, y, z: 1.8 - .34 }); S.post(x, y, .24, 1.8, 3); }
  { const p = QB.o(0, -26.7, 4.1); S.put('fires', 'bronze', 'basin', basin, p); S.put('fires', 'flame', 'flame', flame, { ...p, z: p.z - 1.02 }); }
  // the great courts
  inF(GT, 'trader', -4, 27, -3, 28.5, 2.62); inF(GT, 'elder', -3, 28.4, -4, 27, 2.62); inF(GT, 'priest', 8, 44, 0, 52, 2.62); inF(GT, 'wife', -11, 19, -14, 22, 2.62); inF(GT, 'girl', 12.5, 15, 14, 28, 2.62); inF(GT, 'mason', 14, 36, 18, 36, 2.62); inF(GT, 'porter', -19, 70, -8, 74, 8.2); inF(GT, 'priest', 5, 69.5, 0, 60, 8.2);
  inF(GT, 'girl', -63.6, 64.6, -62, 80, 3.92); inF(GT, 'wife', -58, 65.6, -60, 80, 3.92); inF(GT, 'trader', -56.8, 65.2, -58, 65.6, 3.92); inF(GT, 'porter', -66, 41, -70, 44, 2.82); inF(GT, 'mason', -47.6, 27, -52, 22, 2.82);
  // the temple of Dushara
  inF(QB, 'priest', 0, -17.6, 0, -25, .1); inF(QB, 'elder', 4.4, -15.2, 0, -25, .1); inF(QB, 'wife', 5.6, -14.8, 0, -25, .1); inF(QB, 'trader', -5.2, -14.6, 0, -25, .1); inF(QB, 'leader', -6.4, -13.8, 0, -25, .1); inF(QB, 'mason', 12, -33, 5, -28, .1); { const [x, y] = QB.at(13.4, -34); beast('goat', x, y, 2); const [X, Y] = QB.at(14.3, -33); beast('goat', X, Y, 1); }
  herd(S, 'animals', [[-388, 455, 9], [-470, 640, 8], [-960, 770, 8], [-650, 815, 7]]);
  // jars and loads set down
  for (const [x, y] of [[11, 15.8], [11.6, 16.3], [10.4, 15.2], [-411, 326], [-411.6, 325.2], [-400, 344]]) S.put('animals', 'terracotta', 'loadjar', jar(.72, .22), { x, y, z: ground(x, y) + .05 }, null, 45);
  troupe(S, lines.path, .95); troupe(S, [...lines.path.slice(0, 1), ...lines.path].reverse().slice(0, -1).map(([x, y]) => [x, y]), .9);
}
