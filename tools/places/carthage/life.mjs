// Who stands and walks where, animals, fires, smoke, birds. All of it is illustration: that such things were done here is known, not by whom or on which spot.
import { Geo, random } from '../lib.mjs';
import { HOUSE, STREET, TERRACE } from './city.mjs';
import { COURT, DECK, pol, shedAngle } from './harbour.mjs';
import { mix } from './land.mjs';

const RAD = Math.PI / 180, FLAME = 1.084; // the viewer draws a flame this far above its anchor
export function height(S, land, x, y, top = 1e3) { // the floor one stands on, below `top`
  let z = land.at(x, y); for (const f of S.nav.fields) { const i = Math.round((x - f.x) / f.d), j = Math.round((y - f.y) / f.d); if (i >= 0 && j >= 0 && i < f.w && j * f.w + i < f.h.length) { const h = f.h[j * f.w + i]; if (h > 1 && f.z + h / 100 < top) z = Math.max(z, f.z + h / 100); } } return z;
}
export function life(S, land) {
  const p = S.phase; if (p === 'after') { S.flocks.push([0, 0, 12, 46, 9], [-60, -350, 14, 40, 7], [230, -100, 16, 50, 11]); return; } if (p === 'before') { S.flocks.push([10, -80, 9, 34, 11], [180, -60, 13, 46, 9]); return; }
  const el = 'people', at = (x, y, z) => z ?? height(S, land, x, y), who = (name, x, y, tx, ty, z) => { const Z = at(x, y, z); S.statue(el, 'person', name, { x, y, z: Z, rot: Math.atan2(ty - y, tx - x) }, 24); S.post(x, y, .27, Z - .3, Z + 1.7); }, beast = (n, x, y, rot, z, s = 1) => { const Z = at(x, y, z); S.statue('animals', 'hide', n, { x, y, z: Z, rot, s }, 26); S.post(x, y, .45, Z - .3, Z + 1.2); };
  const flame = (x, y, z, s = 1, e = 'fires') => S.put(e, 'flame', 'flame', () => new Geo().lathe([[.0001, 1.31], [.15, 1.30], [.13, 1.335], [.06, 1.36], [.0001, 1.365]], 18), { x, y, z: z - FLAME, rot: x * 7, s: s > 1 ? s : 1 });
  const kettle = (x, y) => { const z = at(x, y); S.put('fires', 'iron', 'kettle', () => { const g = new Geo().lathe([[.0001, .42], [.22, .45], [.34, .60], [.36, .80], [.39, .84], [.36, .85], [.32, .78], [.0001, .74]], 26); for (let i = 0; i < 3; i++) { const a = i * 2.094; g.box(Math.cos(a) * .28 - .02, Math.cos(a) * .28 + .02, Math.sin(a) * .28 - .02, Math.sin(a) * .28 + .02, 0, .56); } return g; }, { x, y, z, rot: 0 }); S.put('fires', 'pitch', 'pitch', () => new Geo().lathe([[.335, .80], [.0001, .81]], 20), { x, y, z, rot: 0 }); for (const [a, b] of [[.12, 0], [-.08, .1], [-.05, -.12]]) flame(x + a, y + b, z + .06); S.post(x, y, .45, z - .5, z + 1); (S.nav.smoke ||= []).push([x, y, z + 1.0, 9, .34]); };
  const lane = (path, speed, list, n = 1, gap = 14) => { const P = []; for (let i = 1; i < path.length; i++) { const [a, b] = [path[i - 1], path[i]], l = Math.hypot(b[0] - a[0], b[1] - a[1]), m = Math.max(1, Math.round(l / 6)); for (let k = i > 1 ? 1 : 0; k <= m; k++) { const x = mix(a[0], b[0], k / m), y = mix(a[1], b[1], k / m); P.push([+x.toFixed(2), +y.toFixed(2), +at(x, y).toFixed(2)]); } } const crowd = []; for (let i = 0; i < n; i++) crowd.push([list[i % list.length], i * gap + (i % 3) * 2.3, [(-.9), .8, 0, 1.3][i % 4]]); S.troupes.push({ path: P, speed, who: crowd }); };
  const war = p === 'siege', q = random(300);

  if (p !== 'city') { // ---- the harbours
    const men = war ? ['shipwright', 'shorn', 'youth', 'wife', 'shipwright', 'porter', 'spinner', 'sailor'] : ['sailor', 'shipwright', 'porter', 'youth', 'shipwright'];
    // round the back of the sheds, and at work beside the hulls
    for (const [arc, i, s, o] of war ? [[0, 5, 30, 2.3], [0, 10, 28, 2.2], [0, 17, 35, 1.8], [0, 20, 34.6, -1.6], [0, 22, 12, 2.3], [0, 25, 33, 2.2], [0, 27, 35.6, .5], [0, 28, 30, 2.3], [0, 30, 34.8, -1], [0, 41, 34, 2], [0, 46, 30, 2.3], [0, 55, 34.6, 0], [1, 3, 34, 1], [1, 9, 30, 2.3], [1, 17, 35, 0]] : [[0, 5, 34.8, .8], [0, 6, 33.6, 2.2], [0, 7, 30, 1], [0, 9, 34.8, 1.8], [0, 30, 35, 0], [0, 38, 34.6, -1.6], [1, 2, 34.6, 1.6], [1, 21, 34.8, -1.4]]) { const a = shedAngle(arc, i), u = pol(1, a), x = u[0] * (150 + s) - u[1] * o, y = u[1] * (150 + s) + u[0] * o; who(men[(i * 3 + arc) % men.length], x, y, u[0] * 160, u[1] * 160); }
    const ring = (a, b, r = 189) => Array.from({ length: 24 }, (_, i) => pol(r, mix(a, b, i / 23) * RAD)); lane(ring(-70, war ? -8 : 78), .95, men, war ? 9 : 5, war ? 9 : 19); lane([...ring(100, 230)].reverse(), .9, men, war ? 7 : 4, 17);
    lane([[0, 196], [0.8, 172], [.6, 152], [.6, 62], [.6, 48]], .9, men, war ? 7 : 4, 13);
    // the court of the island and the admiral's deck
    who('shipwright', 9.8, 33, 20, 33, COURT); who('youth', 11.2, 34.2, 20, 33, COURT); who('sailor', -10, 26, -20, 27, COURT); who('porter', -8.6, -33, -20, -33, COURT); who('herald', 1.5, -15.4, 0, -60, DECK); if (!war) { who('admiral', -1.7, -12.8, -10, -90, DECK); who('sailor', 3.6, 3, 80, 40, DECK); } else { who('priest', 3.4, 8, -130, 905, DECK); who('wife', 2.2, 9.4, -130, 905, DECK); }
    who('sailor', 6.4, 156.6, 0, 120); who('sailor', -6, 157, 0, 120);
    if (!war) { who('sailor', 9.2, -163.2, 11, -180); // the guard in the passage
      // the quay of the merchants
      const Q = [['merchant', 24.4, -207.6, 27, -206], ['wife', 27, -206, 24.4, -207.6], ['porter', 36, -218, 30, -240], ['porter', 41, -231, 38, -210], ['youth', 21.6, -216, 27, -230], ['sailor', 23, -238, 10, -240], ['merchant', 39.5, -246, 36, -248], ['admiral', 36.6, -248, 39.5, -246], ['porter', 30, -272, 33, -240], ['girl', 40, -262, 37, -280], ['sailor', 21.5, -284, 10, -280], ['merchant', 26, -300, 24, -302], ['shipwright', 24, -302, 26, -300], ['porter', 38, -310, 30, -330], ['spinner', 43, -286, 36, -290]]; for (const [n, x, y, a, b] of Q) who(n, x, y, a, b);
      beast('donkey', 34.6, -225.5, 1.9); beast('donkey', 36.2, -228.6, 1.7); beast('donkey', 31, -291, 4.4); beast('dog', 28.6, -211.6, 2.6); beast('dog', 40, -300, .4);
      lane([[29, -205], [33, -230], [31, -262], [33, -300], [30, -350], [33, -400]], .85, ['porter', 'donkey', 'youth', 'merchant', 'wife', 'donkey', 'sailor', 'girl'], 9, 21); kettle(22.4, -192.5); kettle(44, -272);
    } else { // the yard of weapons: everyone works
      for (const [n, x, y, a, b] of [['shorn', 40.2, -188.6, 43, -188.4], ['shorn', 44.6, -190.0, 43, -188.4], ['wife', 41.6, -190.2, 43, -188.4], ['shorn', 37.4, -188.7, 37, -190.2], ['spinner', 35.4, -191.6, 37, -190.2], ['shipwright', 39.4, -194.8, 41, -193.5], ['youth', 42.8, -195, 44.6, -196.5], ['admiral', 35.4, -198.3, 36.4, -196.8], ['shipwright', 38.0, -197.9, 36.4, -196.8], ['shorn', 33.0, -194.6, 29, -197], ['girl', 32.4, -198.4, 29, -198], ['merchant', 41.8, -203, 40.4, -201.6], ['priest', 39.2, -203, 40.4, -201.6], ['shipwright', 31.8, -190.6, 30, -189.4], ['shorn', 26.4, -193.6, 27, -196]]) who(n, x, y, a, b, .92);
      kettle(22.4, -192.5); lane([[29, -186], [33, -206], [40, -212], [33, -262], [31, -320]], .95, ['porter', 'shorn', 'youth', 'wife', 'shipwright'], 9, 15);
      // the diggers at the new mouth
      for (const [i, n] of ['porter', 'shorn', 'wife', 'youth', 'girl', 'shipwright', 'porter', 'spinner'].entries()) for (const s of [-1, 1]) { if ((i + s) % 3 === 0) continue; const x = 156 + i * 6.2, y = s * (12.6 + (i * 1.7) % 3); who(n, x, y, x + 3, s * 9); } }
    S.flocks.push([20, -60, 20, 70, 13], [60, -300, 18, 60, 11], [280, -100, 16, 60, 9]);
  }
  if (p === 'city') { // ---- the streets, the square, the house, the hill
    const X1 = -86.6; for (const [n, x, y, a, b] of [['shipwright', X1 - 1.9, 498, X1, 502], ['porter', X1 + 1.6, 496, X1 - 1, 500], ['wife', X1 + 2, 512, X1 + 1, 514.4], ['girl', X1 + .7, 514.2, X1 + 2, 512], ['merchant', X1 - 2, 520, X1 - 1, 522], ['spinner', X1 - 1.9, 541, X1 + 2, 541], ['youth', X1 + 2, 553, X1, 550], ['shorn', X1 + 1.9, 575, X1, 572]]) if (n !== 'shorn') who(n, x, y, a, b); beast('donkey', X1 - 1.4, 505, 1.2); beast('dog', X1 + 1.6, 528, 3.9); beast('goat', X1 - 1.8, 563, .5); beast('goat', X1 - 1.2, 565.4, 2.1);
    lane([[X1, 440], [X1, 500], [X1, 560], [X1 - 1, 586], [-128, 588], [-130, 628], [-130, 676], [-130.2, 760], [-130, 858]], .85, ['porter', 'donkey', 'wife', 'merchant', 'girl', 'youth', 'donkey', 'spinner', 'priest', 'sailor', 'porter'], 20, 21); lane([[-129, 858], [-129.2, 760], [-129, 676], [-129, 628], [-127, 587], [X1 + 1, 585], [X1 + 1, 440]], .8, ['wife', 'porter', 'admiral', 'youth', 'donkey', 'girl', 'merchant'], 18, 24);
    lane([[-152, 640], [-120, 636], [-108, 648], [-112, 668], [-138, 664], [-150, 672]], .7, ['merchant', 'girl', 'wife', 'porter', 'sailor'], 7, 13); lane([[-106, 670], [-124, 652], [-140, 634], [-156, 630]], .75, ['wife', 'priest', 'youth', 'spinner'], 5, 14);
    // buyers and sellers in the square
    const names = ['merchant', 'wife', 'spinner', 'porter', 'girl', 'sailor', 'admiral', 'youth', 'wife', 'merchant']; for (let i = 0; i < 9; i++) { const x = STREET - 8 + (i % 3) * 9.5 + (i % 2) * 1.5, y = 634 + Math.floor(i / 3) * 12.5; if (Math.abs(x - STREET) < 4.2) continue; const a = q() * 6.28; who(names[i], x + 2.1, y - 1.3, x, y); who(names[(i * 3 + 4) % 10], x - .6, y + 1.6 + (a % .4), x, y); if (i % 2) who(names[(i * 7 + 2) % 10], x + .5, y - 1.9, x, y); }
    who('priest', -146.6, 648.6, -140, 650); beast('donkey', -121, 627.4, .4); beast('donkey', -118.6, 629.2, .1); beast('dog', -134, 641, 4.0);
    // the house
    const H = HOUSE, z = H.z; for (const [n, x, y, a, b] of [['wife', 9.9, -2.4, 8.9, -2.9], ['girl', 6.5, -3.2, 8.4, -2.6], ['spinner', 9.9, .9, 8, -1], ['merchant', 12.3, 1.9, 14.2, -1.4], ['youth', 2.4, -3.5, 1.2, -3.2]]) who(n, H.x + x, H.y + y, H.x + a, H.y + b, z + (n === 'merchant' ? .05 : 0));
    // the terrace of the temple
    const T = TERRACE, z1 = T.z; who('priest', T.x - 6.6, T.y - 31.4, T.x - 8.5, T.y - 31, z1); who('admiral', T.x - 6.2, T.y - 33, T.x - 8.5, T.y - 31, z1); who('wife', T.x + 7, T.y - 34, T.x, T.y - 14, z1); who('girl', T.x + 8, T.y - 34.8, T.x + 7, T.y - 34, z1); who('merchant', T.x + 20, T.y - 41, T.x + 60, T.y - 300, z1); who('sailor', T.x + 21.4, T.y - 41.6, T.x + 60, T.y - 300, z1); beast('goat', T.x - 11.4, T.y - 32, .3, z1);
    S.flocks.push([-130, 700, 74, 60, 9], [0, 0, 30, 80, 10], [-90, 540, 34, 40, 7]);
  }
  if (p !== 'siege' || war) { for (const s of [-1, 1]) S.statue('terrace', 'hide', 'lion', { x: TERRACE.x + s * 6.4, y: TERRACE.y - TERRACE.half[1] - 23.6, z: land.at(TERRACE.x + s * 6.4, TERRACE.y - TERRACE.half[1] - 23.6) + .02, rot: -Math.PI / 2, s: 1.35 }, 34); }
  if (S.altar) { const [x, y, z] = S.altar; for (let i = 0; i < 5; i++) flame(x + (i - 2) * .26, y + ((i * 3) % 4 - 1.5) * .16, z); (S.nav.smoke ||= []).push([x, y, z + .9, 14, .5]); }
  for (const [x, y, z] of S.fires || []) { flame(x, y, z); flame(x + .1, y - .08, z); } if (S.lamps?.length && p === 'city') for (const [x, y, z] of S.lamps) S.put('fires', 'lampflame', 'lampflame', () => new Geo().lathe([[.0001, 0], [.008, .012], [.006, .03], [.0001, .055]], 8), { x, y, z, rot: 0 });
  // smoke of cooking fires over the town
  if (p !== 'siege') for (let i = 0; i < 16; i++) { const x = -420 + q() * 560, y = 230 + q() * 480; if (land.at(x, y) > 1) (S.nav.smoke ||= []).push([x, y, land.at(x, y) + 7 + q() * 4, 12 + q() * 8, .3 + q() * .2]); }
}
