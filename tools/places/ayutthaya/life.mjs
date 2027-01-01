// Who sits, stands, walks and rows where. That such people were here is known; who they were and on which spot is ours: place.json.
import { Geo, random } from '../lib.mjs';
import { mat as straw } from '../plain.mjs';
import { bar } from './thai.mjs';
import { BALON, seatAt } from './boats.mjs';
import { BUDDHA, CELLS, FLOOR, inHall, TURN } from './temple.mjs';
import { MARKET, SHIPS } from './town.mjs';
const CREW = [['boatman', -2.2, -1.2, 1.2], ['porter', 2.6, .9, 2.4], ['resting', 5.0, -1.9, 1.5], ['carrier', 7.4, .4, -2.6], ['leaving', -4.4, 1.6, -1.2]], DECK = 2.07; // the crew of the junk: along, across, turned
const { PI, cos, sin, hypot, atan2 } = Math;
const SIT = new Set(['seller', 'hatted', 'granny', 'resting', 'oarsman', 'monksit', 'pilgrim']);
// The lanes of the river, in the middle of the water, clear of ships and of the visitor's own way.
const DOWN = [[-300, 170], [-235, 125], [-160, 60], [-108, 0], [-88, -50], [-78, -120], [-76, -220], [-66, -400], [-50, -600]], UP = [[10, -600], [8, -420], [6, -330], [4, -236], [-2, -200], [10, -124], [12, -84], [-30, -42], [-70, -4], [-124, 55], [-200, 115], [-290, 160]], ROUND = [[470, -126], [300, -112], [222, -92], [196, -96], [222, -104], [300, -126], [470, -142]];

// The paddle of a rower of the barge, held before the chest and reaching over the side into the water: a shaft in red, a blade in gold.
const SHAFT = () => new Geo().add(bar([[0, -.02, .98], [0, .30, .58], [.02, .74, .06]], .017, 6)), BLADE = () => { const g = new Geo(); for (const f of [0, 1]) g.sheet(6, 10, (u, v) => { const U = (f ? 1 - u : u) * 2 - 1, w = .095 * sin(PI * (.14 + .80 * v)) ** .55; return [.02 + U * w, .68 + .36 * v + (f ? .008 : -.008), .13 - .45 * v]; }); return g; };
export function life(S, land) {
  if (process.env.NOPEOPLE) return;
  const p = S.phase, q = random(1324), W = land.water, c = cos(TURN), s = sin(TURN), at = (x, y) => S.ground(x, y), once = new Set();
  // the first of each element is a statue, so that the element has a body of its own; those who stand near the way are alive
  const who = (el, n, x, y, tx, ty, z, { idle = 1, k = 1, live = true } = {}) => { const Z = (z ?? at(x, y)) + .01, rot = atan2(ty - y, tx - x); if (!SIT.has(n) && live && once.has(el)) S.troupes.push({ path: [[x, y, Z], [x + cos(rot), y + sin(rot), Z]].map(v => v.map(a => +a.toFixed(3))), speed: 0, idle, who: [[n, 0, 0]] }); else { once.add(el); S.statue(el, 'person', n, { x, y, z: Z, rot, s: k }, 15); } if (Z > W + .5) S.post(x, y, .3, Z - .3, Z + 1.6); };
  const fine = P => { const L = []; for (let i = 1; i < P.length; i++) { const [a, b] = [P[i - 1], P[i]], n = Math.max(1, Math.round(hypot(b[0] - a[0], b[1] - a[1]) / 3)); for (let k = 0; k < n; k++) { const t = k / n, x = a[0] + (b[0] - a[0]) * t, y = a[1] + (b[1] - a[1]) * t; L.push([x, y, +(at(x, y) + .01).toFixed(3)]); } } L.push([...P.at(-1), at(...P.at(-1)) + .01]); return L; };
  const walk = (P, speed, list) => S.troupes.push({ path: fine(P), speed, who: list });
  const row = (P, speed, list) => S.troupes.push({ path: P.map(([x, y]) => [x, y, +W.toFixed(3)]), speed, who: list.flatMap(([boat, behind, aside, ...crew]) => [[boat, behind, aside, 0], ...crew.map(([n, d, e = 0]) => [n, behind + d, aside + e])]) });
  const goods = (b, a, n = 'hatted') => ['run-goods', b, a, [n, 1.9]], roofed = (b, a) => ['run-covered', b, a, ['hatted', 3.0], ['granny', -2.7]], empty = (b, a, n = 'hatted') => ['run-empty', b, a, [n, 1.5]];
  const seated = (el, n, x, y, tx, ty, z) => { S.put(el, 'sackcloth', 'seat', () => straw(1.0, .8), { x, y, z: z + .01, rot: atan2(ty - y, tx - x) }, null, 40); who(el, n, x, y, tx, ty, z + .03); };

  if (p === 'after') {
    const el = 'visitors'; ROBE(S);
    for (const [x, y, n] of [[-1.5, -10.6, 'pilgrim'], [.2, -11.2, 'pilgrim'], [1.7, -10.8, 'pilgrim'], [-.8, -12.6, 'pilgrim'], [1.0, -13.0, 'pilgrim'], [-1.9, -13.9, 'pilgrim']]) who(el, n, ...inHall(x, y), ...BUDDHA, FLOOR);
    for (const [x, y, n] of [[-2.9, -9.4, 'helper'], [2.9, -9.6, 'helper'], [-2.9, -12.0, 'helper'], [2.9, -12.3, 'helper']]) who(el, n, ...inHall(x, y), ...inHall(0, y + .6), FLOOR);
    for (const [x, y, n] of [[-5.2, -9, 'visitor'], [-5.9, -9.8, 'pupil'], [5.0, -12, 'visitor'], [6.2, -18, 'visitor'], [5.4, -18.6, 'pupil'], [-6.4, -20, 'visitor']]) who(el, n, ...inHall(x, y), ...BUDDHA, FLOOR);
    who(el, 'monk', ...inHall(4.4, -6.2), ...inHall(0, -10), FLOOR); for (const [x, y, n, tx, ty] of [[170.6, -196, 'visitor', 166, -190], [171.3, -197, 'pupil', 166, -190], [200, -214, 'visitor', 250, -222], [164, -214, 'helper', 150, -205], [5.0, -30, 'visitor', 90, -140], [-10, 2, 'visitor', 0, 20], [-11, 1.2, 'pupil', 0, 20]]) who(el, n, x, y, tx, ty);
    walk([[168, -184], [172, -212], [206, -224], [222, -222]], .6, [['visitor', 0, 0], ['pupil', .6, .7], ['visitor', 11, 0], ['monk', 24, .4]]);
    row([[20, -44], [60, -72], [120, -104], [158, -126]], 1.5, [['run-ferry', 0, 0, ['helper', 3.4], ['visitor', -.6, .4], ['pupil', 1.0, -.4]]]); row(UP, 1.8, [['run-ferry', 120, 0, ['helper', 3.4]], ['run-ferry', 420, 0, ['helper', 3.4]]]);
    S.flocks.push([150, -190, 24, 40, 9], [-40, -60, 30, 60, 7]); return;
  }

  if (p === 'first') {
    const b = (x, y) => [BUDDHA[0] + x * c - y * s, BUDDHA[1] + x * s + y * c], m = (n, x, y, tx, ty, o) => who('makers', n, ...b(x, y), ...b(tx, ty), undefined, o);
    m('plasterer', -6.6, -12.0, -8.2, -12.6); m('carrier', -3.0, -11.6, -3, -8); m('plasterer', 6.4, -11.4, 8.2, -12.6, { idle: 3 }); m('carrier', 9.9, -11.2, 8.2, -12.6); m('resting', -9.6, -10.6, -6, -12); m('monk', 1.4, -15.6, 0, 0); m('monk', 2.3, -15.0, 0, 0); m('mother', -.6, -17.0, 0, 0); m('child', -1.3, -16.6, 0, 0); m('porter', 4.2, -17, 0, 0); m('seller', -11.2, -9.6, -8, -12);
    for (const [x, y, k] of [[-10.0, -2.6, 2], [-9.2, 1.6, 5], [9.4, -1.2, 4], [10.0, 2.4, 1], [9.2, 3.2, 6]]) { const P = b(x, y); S.statue('makers', 'person', k % 2 ? 'plasterer' : 'carrier', { x: P[0], y: P[1], z: at(...BUDDHA) + k * 2.05 + .165, rot: atan2(BUDDHA[1] - P[1], BUDDHA[0] - P[0]) }, 26); }
    walk([[168, -166], [168, -200], [176, -214], [214, -221], [234, -218]], .55, [['carrier', 0, 0], ['carrier', 6, .3], ['porter', 14, 0], ['carrier', 22, .2], ['mother', 31, 0], ['porter', 37, .3]]); walk([[234, -226], [206, -228], [180, -224], [170, -204], [170, -168]], .65, [['porter', 0, 0], ['carrier', 9, .2], ['carrier', 19, 0]]);
    for (const [x, y, n, tx, ty] of [[170.2, -176, 'monk', 168, -160], [171.2, -175.4, 'resting', 168, -160], [7.0, -27, 'boatman', 30, -80], [4.2, -25, 'granny', 10, -40]]) who('makers', n, x, y, tx, ty);
    row(UP, .9, [goods(40, 0), empty(190, 1), roofed(420, 0)]); row(DOWN, 1.0, [goods(20, 0), roofed(300, 1)]); row(ROUND, .8, [empty(30, 0), goods(260, 0)]); S.flocks.push([190, -200, 26, 50, 9], [20, 30, 24, 50, 8]); return;
  }

  if (p === 'fall') {
    const el = 'captives', g = (n, x, y, tx = 168, ty = -140) => who(el, n, x, y, tx, ty);
    for (const [n, x, y] of [['mother', 170.3, -172.6], ['child', 171.1, -172.2], ['leaving', 172.0, -173.6], ['granny', 173.6, -171.4], ['resting', 174.8, -172.4], ['mother', 175.6, -174.6], ['monk', 165.4, -172.4], ['monksit', 163.8, -174.2], ['leaving', 162.8, -172.0], ['child', 166.0, -174.9], ['mother', 164.2, -176.6], ['granny', 161.6, -175.6], ['leaving', 177.4, -173.2], ['mother', 178.6, -175.2], ['child', 179.2, -174.4], ['resting', 160.0, -173.2], ['porter', 176.6, -178.0]]) g(n, x, y);
    who(el, 'mother', ...inHall(-1.6, -11.4), ...BUDDHA, FLOOR); who(el, 'granny', ...inHall(1.7, -10.6), ...BUDDHA, FLOOR); who(el, 'monksit', ...inHall(3.4, -11.6), ...BUDDHA, FLOOR); who(el, 'leaving', 171.4, -199, 254, -222); who(el, 'child', 172.3, -199.6, 254, -222);
    walk([[224, -222], [190, -224], [170, -214], [168, -190], [168, -178]], .42, [['leaving', 0, 0], ['mother', 3, .5], ['child', 3.4, -.3], ['monk', 11, 0], ['leaving', 18, .3], ['mother', 20, -.4], ['porter', 27, 0], ['leaving', 36, 0], ['child', 37, .6]]);
    row(DOWN, .7, [['run-covered', 30, 0, ['leaving', 3.0], ['granny', -2.7]], ['run-covered', 58, 1, ['boatman', 3.0], ['resting', -2.7]], ['run-empty', 84, -1, ['mother', -.4], ['hatted', 1.5]]]); S.flocks.push([200, -210, 40, 50, 7], [-30, 20, 34, 60, 8]); return;
  }

  // ---------- December 1685 ----------
  const P = ['seller', 'hatted', 'granny', 'seller', 'hatted', 'resting']; MARKET.forEach(([x, y, r, k], i) => { const d = -1.85, X = x + cos(r) * d, Y = y + sin(r) * d; S.statue('market-people', 'person', P[(i * 5 + k) % 6], { x: X, y: Y, z: W + .015, rot: r + .25 * (q() - .5) }, 17); if (i % 4 === 1) S.statue('market-people', 'person', i % 8 === 1 ? 'child' : 'hatted', { x: x + cos(r) * 2.02, y: y + sin(r) * 2.02, z: W + .15, rot: r + PI + .4 * (q() - .5) }, 17); });
  S.spots.filter(r => r[3] === 'raft').forEach(([x, y, r], i) => { if (hypot(x - 110, y + 120) > 190 || i % 3 === 2) return; const u = (q() - .5) * 3.4, v = -2.55, X = x + cos(r) * u - sin(r) * v, Y = y + sin(r) * u + cos(r) * v; S.statue('river-people', 'person', ['granny', 'resting', 'seller'][i % 3], { x: X, y: Y, z: W + .42, rot: r - PI / 2 + .6 * (q() - .5) }, 17); if (i % 4 === 0) S.statue('river-people', 'person', 'child', { x: X + cos(r) * .8, y: Y + sin(r) * .8, z: W + .42, rot: r - PI / 2 }, 17); });
  { const [x, y, r] = SHIPS.balon, C = cos(r), D = sin(r), o = (n, u, v, z, turn = 0) => S.statue(n === 'envoy' ? 'envoy' : 'paddlers', 'person', n, { x: x + C * u - D * v, y: y + D * u + C * v, z: W + z, rot: r + turn }, 26); for (let i = 0; i < BALON.seats; i++) { const u = seatAt(i) * BALON.L / 2; if (Math.abs(u) < 2.6) continue; for (const v of [-1, 1]) { const H = .9 * Math.abs(seatAt(i)) ** 6, B = .40 * (1 - Math.abs(seatAt(i)) ** 3.4) ** .5; for (const [m, k, g] of [['gilt', 'blade', BLADE], ['lacquerred', 'shaft', SHAFT]]) S.put('paddlers', m, k, g, { x: x + C * (u + .26) - D * v * B, y: y + D * (u + .26) + C * v * B, z: W + .1 + H, rot: r + (v > 0 ? 0 : PI) }, null, 60); o('oarsman', u - .1, v * .40 * (1 - Math.abs(seatAt(i)) ** 3.4) ** .5, .10 + .9 * Math.abs(seatAt(i)) ** 6, 0); } } o('envoy', -2.15, 0, .12, .0); }
  { const [x, y, r] = SHIPS.junk, o = (n, u, v, z, t) => S.statue('sailors', 'person', n, { x: x + cos(r) * u - sin(r) * v, y: y + sin(r) * u + cos(r) * v, z: W + z, rot: r + t }, 22); for (const [n, u, v, t] of CREW) o(n, u, v, DECK, t); }
  // the fort: soldiers on the wall, porters and sellers below
  for (const [x, y, tx, ty] of [[1.0, -20.2, 20, -90], [-22.6, -8.6, -90, -40], [20.0, -6.6, 90, -40], [-33.6, 11.6, -120, 20], [14.6, 18.6, 30, 60]]) who('guards', 'soldier', x, y, tx, ty, 5.0);
  for (const [n, x, y, tx, ty] of [['soldier', -5.4, -5.4, 0, -20], ['soldier', -4.2, -6.4, -5.4, -5.4], ['porter', 4.4, 2.6, 0, -6], ['resting', -14.6, 2.2, -5, 0], ['soldier', 10.8, -29.6, 8, -40]]) who('guards', n, x, y, tx, ty);
  for (const [n, x, y, tx, ty] of [['seller', 4.0, -28.4, 9, -30], ['granny', 3.4, -30.2, 9, -31], ['mother', 11.4, -27.0, 8, -34], ['child', 12.1, -27.5, 8, -34]]) who('river-people', n, x, y, tx, ty); walk([[9, -33], [7.4, -27], [3, -23.5]], .5, [['porter', 0, 0]]);
  // the temple
  for (const [n, x, y] of [['granny', -2.0, -10.8], ['seller', -.7, -11.4], ['resting', 1.4, -10.9], ['granny', 2.5, -12.0]]) seated('faithful', n, ...inHall(x, y), ...BUDDHA, FLOOR); who('faithful', 'mother', ...inHall(-4.2, -13.2), ...BUDDHA, FLOOR); who('faithful', 'child', ...inHall(-3.5, -13.5), ...BUDDHA, FLOOR);
  for (const [x, y] of [[4.6, -6.8], [5.6, -7.2], [6.6, -7.6], [-6.0, -7.3]]) seated('monks', 'monksit', ...inHall(x, y), ...BUDDHA, FLOOR);
  for (const [n, x, y, tx, ty] of [['monk', 165.2, -193.4, 168, -180], ['monk', 173.0, -208, 190, -222], ['monk', 173.8, -209.1, 173, -208], ['monk', 200.5, -231.4, 220, -226]]) who('monks', n, x, y, tx, ty); CELLS.slice(0, 5).forEach(([x, y, r], i) => { const X = x + (i % 2 ? 1.1 : -.9), Y = y + 5.2; if (i % 2) who('monks', 'monk', X, Y, X + 2, Y + 4); void r; });
  for (const [n, x, y, tx, ty] of [['seller', 171.6, -172.2, 168, -168], ['granny', 171.9, -174.4, 168, -174], ['mother', 164.6, -170.6, 168, -160], ['child', 164.0, -171.4, 168, -160], ['resting', 180.2, -208.6, 172, -214], ['porter', 184, -216, 200, -222]]) who('faithful', n, x, y, tx, ty);
  for (const [el, n, x, y, tx, ty] of [['monks', 'monk', 196.2, -289.6, 198.4, -290.8], ['faithful', 'mother', 198.5, -290.9, 196.2, -289.6], ['faithful', 'child', 199.2, -290.2, 196.2, -289.6], ['faithful', 'leaving', 199.6, -291.8, 196.2, -289.6], ['monks', 'monk', 194.6, -288.3, 196.2, -289.6], ['monks', 'monk', 193.2, -287.2, 196.2, -289.6], ['faithful', 'porter', 201.6, -288.6, 196.2, -289.6], ['faithful', 'mother', 214.0, -229.6, 224, -222], ['faithful', 'child', 214.8, -230.2, 224, -222], ['faithful', 'leaving', 209.4, -215.6, 224, -222], ['faithful', 'porter', 211.0, -214.4, 209.4, -215.6], ['faithful', 'resting', 191.2, -239.4, 200, -230], ['faithful', 'granny', 190.0, -240.6, 200, -230], ['monks', 'monk', 217.5, -218.4, 205, -222], ['faithful', 'boatman', 179.0, -226.4, 190, -222]]) who(el, n, x, y, tx, ty);
  walk([[168, -166], [168, -196], [172, -214], [204, -223], [221, -222.6]], .6, [['mother', 0, 0], ['child', .7, .7], ['porter', 15, .3], ['monk', 31, 0], ['leaving', 44, .2]]); walk([[222, -226.6], [196, -229], [176, -228], [171, -250], [174, -270], [190, -286], [206, -287]], .5, [['monk', 0, 0], ['monk', 2.2, .3], ['monk', 31, 0]]);
  row(UP, .9, [goods(20, 0), empty(74, 1), roofed(150, 0), goods(262, -1), goods(330, 1), roofed(455, 0), empty(560, 0)]); row(DOWN, 1.05, [roofed(30, 0), goods(110, 1), empty(160, -1), goods(300, 0), roofed(395, 1), goods(520, 0)]); row(ROUND, .8, [goods(30, 0), empty(120, 0), roofed(330, 0), goods(470, 0)]);
  S.flocks.push([180, -200, 30, 50, 10], [30, 40, 26, 50, 8], [-90, -200, 40, 30, 7]);
}
// Today: the long saffron cloth that is drawn over the Buddha's knees and out over the people
function ROBE(S) { const A = [[-.3, 7.9], [-2.4, 6.3], [-4.6, 4.9], [-7.0, 3.55], [-9.2, 2.95], [-12.6, 2.94]], g = new Geo(), L = A.length - 1; for (const side of [0, 1]) g.sheet(120, 64, (u, v) => { const t = u * L, i = Math.min(L - 1, Math.floor(t)), f = t - i, a = A[i], b = A[i + 1], y = a[0] + (b[0] - a[0]) * f, hang = Math.min(1, Math.max(0, (u - .55) / .2)), U = side ? 1 - v : v, x = (U * 2 - 1) * (2.9 + .5 * (1 - u)), z = a[1] + (b[1] - a[1]) * f - hang * .42 * (1 - (x / 2.9) ** 2) * (.6 + .4 * Math.cos(y * 2.35)) + .05 * sin(x * 7 + y * 1.3) + .03 * sin(x * 13 - y * 2); return [x, y, z - side * .012]; }); const o = inHall(0, 0); S.mesh('robe-cloth', 'robe').add(g, { x: o[0], y: o[1], z: 0, rot: TURN }); }
