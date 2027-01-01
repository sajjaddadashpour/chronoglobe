// Who stands, sits and walks where, deer, birds. That such people were here is known; who they were and on which spot is ours.
// The old emperor, the empress and the monk with the brush are not shown.
import { readFileSync } from 'node:fs';
import { Geo, random } from '../lib.mjs';
import { near, mix } from './land.mjs';
import { STAGE } from './court.mjs';
import { MEAL, WORK, TOP, ground } from './yard.mjs';
import { BEG, FORGE } from './winter.mjs';
import { CURE } from './things.mjs';
import { EDO, HOLE } from './hall.mjs';
import { strands } from './cordline.mjs';

const { PI } = Math, hour = JSON.parse(readFileSync(new URL('../../../public/places/todaiji/place.json', import.meta.url))).path;
const mat = () => { const g = new Geo(), n = 7; for (let i = 0; i < n; i++) g.box(-.55, .55, -.52 + i * .149, -.52 + (i + 1) * .149 - .012, .0, .035 + .004 * (i % 2)); return g; };

export function life(S, land) {
  if (process.env.NOPEOPLE) return; // to look at a place before its people are ready
  const p = S.phase, q = random(752), stops = Array.isArray(hour[p]) ? hour[p] : hour[p].stops, way = stops.flatMap(s => [...(s.via || []), s.at]);
  const at = (x, y) => p === 'building' ? ground(land, x, y) : land.at(x, y), free = (x, y, r = .95) => near(way, x, y) > r && stops.every(s => Math.hypot(x - s.at[0], y - s.at[1]) > 1.7);
  // Most of those who stand are alive (walkers.mjs, `idle`): they look about, work, dance. The first of each element stays a statue, so that the element has a body of its own; so do those far from the way.
  const once = new Set(), lively = (n, x, y, z, rot, idle, own) => S.troupes.push({ path: [[x, y, z], [x + Math.cos(rot), y + Math.sin(rot), z]].map(v => v.map(k => +k.toFixed(3))), speed: 0, idle, who: [[n, 0, 0, ...(own === undefined ? [] : [own])]] });
  const does = { carpenter: 3, founder: 3, 'gigaku-red': 4, 'gigaku-beard': 4 };
  const who = (el, n, x, y, tx, ty, z, big = 1) => { if (!free(x, y)) return false; const Z = z ?? at(x, y); if (once.has(el) && big === 1 && near(way, x, y) < 32) { lively(n, x, y, Z + .01, Math.atan2(ty - y, tx - x), does[n] || 1); S.post(x, y, .3, Z - .3, Z + 1.7); return true; } once.add(el); S.statue(el, 'person', n, { x, y, z: Z + .01, rot: Math.atan2(ty - y, tx - x), s: big }, 16); S.post(x, y, .3, Z - .3, Z + 1.7); return true; };
  const fine = (P, step = 3) => { const L = []; for (let i = 1; i < P.length; i++) { const [a, b] = [P[i - 1], P[i]], n = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / step)); for (let k = 0; k < n; k++) { const x = mix(a[0], b[0], k / n), y = mix(a[1], b[1], k / n); L.push([x, y, at(x, y) + .01]); } } const e = P.at(-1); L.push([...e, at(...e) + .01]); return L; };
  const troupe = (P, speed, list) => S.troupes.push({ path: fine(P), speed, who: list });

  if (p === 'snow') {
    const base = 2.07, b = (n, x, y, tx, ty, z) => who('beggars', n, x, y, tx, ty, z), f = (n, x, y, tx, ty, z = base) => who('founders', n, x, y, tx, ty, z), [gx, gy] = BEG, [fx, fy] = FORGE;
    b('beggar', gx + .9, gy + .5, -2.4, -62.0); b('monk-now', gx - .6, gy + 1.9, -3, -62); b('founder', gx + 2.7, gy - 1.0, gx + .9, gy + .5); b('child', gx + 2.5, gy + .15, gx + .9, gy + .5); b('porter', gx + 3.6, gy - 2.2, gx + .9, gy + .4); b('eater-old', gx - 1.9, gy + .55, -3, -63, .24);
    who('poet', 'poet', 2.9, -50.4, .4, -20);
    f('founder', fx - 2.2, fy - 1.3, fx - 2.2, fy + .3); f('porter', fx - 3.6, fy - .9, fx - 2.2, fy + .3); f('founder', fx + 1.4, fy - 1.1, fx + 1.4, fy + .5); f('carpenter', fx - .4, fy - 5.0, fx - 1.6, fy - 5.4); f('carpenter', fx + 4.0, fy - 5.9, fx + 2.6, fy - 5.6); f('monk', fx - 5.6, fy + 4.4, fx - 4, fy - 1); f('founder', -2.4, 13.6, 0, 6, base + 7 * 2.62 + .22); f('porter', 3.0, 13.8, 0, 6, base + 7 * 2.62 + .22); f('founder', 13.6, 3.2, 8, 3, base + 5 * 2.6 + .22);
    who('beggars', 'porter', -36.4, -51.6, -30, -56); who('beggars', 'monk-now', 39.4, -49.8, 30, -54); troupe([[3.4, -210], [2.6, -150], [3.0, -104], [4.6, -96]], .55, [['porter', 0, 0], ['child', 1.7, .3], ['founder', 9, 0]]);
    for (const [n, x, y, rot] of [['deer', 19, -80, 2.6], ['deer-graze', 23, -83.5, 1.2], ['stag', 27, -78, 2.9], ['deer-rest', 16.6, -86, 2.2], ['deer', -27, -84, .4], ['deer-graze', -31, -80, .9]]) if (free(x, y, .8)) { S.statue('animals', 'hide', n, { x, y, z: at(x, y), rot, s: .96 + .08 * q() }, 26); S.post(x, y, .5, at(x, y) - .3, at(x, y) + 1.2); }
    S.flocks.push([90, -40, 34, 60, 6]); return;
  }

  if (p === 'after') {
    { const g = (n, x, y, tx, ty, z) => who('visitors', n, x, y, tx, ty, z), M = 'visitor', F = 'visitor-woman', C = 'visitor-child', b = 2.07, hx = EDO.xs[HOLE[0]], hy = EDO.ys[HOLE[1]]; g(M, 13.4, -146.6, 15.4, -143.2); g(F, 12.2, -147.0, 15.4, -143.2); g(C, 13.0, -145.4, 15.4, -143.2); g(F, -4.4, -137.0, -5.4, -143.4); g(M, -5.8, -137.2, -5.4, -143.4);
      for (const [x, y, n] of [[-3.4, -88, M], [-4.6, -87.6, F], [6.2, -82, F], [6.9, -83.1, C], [7.7, -82.2, M], [-8, -72, M], [4.8, -66, F], [-2.2, -61, F], [-3.4, -60.8, F], [-2.0, -52.6, C], [-3.0, -53.4, M], [9.4, -58, M], [10.6, -57.4, F], [-13, -50, F], [-6, -38.6, M]]) g(n, x, y, 0, -30); for (const [x, y, n] of [[-4.2, -21.8, F], [-5.2, -21.4, M], [-4.9, -22.7, C], [4.6, -19.4, M], [-9.6, -18.6, F], [-10.8, -18.0, F], [8.0, -20.6, F]]) g(n, x, y, 0, 0, b);
      // the queue at the hole: it runs along the wall side, so that the hole itself stays in view
      g(C, hx + 1.15, hy - .95, hx, hy, b); g(F, hx - 1.25, hy - .7, hx, hy, b); g(C, hx + 1.75, hy - 1.6, hx, hy, b); g(M, hx + 2.35, hy - 2.0, hx, hy, b); g(C, hx + 2.5, hy - 3.0, hx, hy, b); g(M, hx - 1.9, hy - 1.3, hx, hy, b); g(F, hx + 3.3, hy - 3.4, hx, hy, b); }
    who('visitors', 'monk-now', 5.2, -139, 9, -152); who('visitors', 'monk-now', 6.5, -138.2, 9, -152);
    const deer = [['stag', 3.4, -141.6, -1.0], ['deer', 6.2, -145.0, -1.9], ['deer-graze', 1.2, -146.4, .4], ['deer-rest', 13.8, -141.6, 2.6], ['deer-rest', 15.4, -143.2, 2.0], ['deer', -5.4, -143.4, -.4], ['deer-graze', -8.6, -149.5, 1.9], ['deer-graze', 19.6, -147.6, 3.6], ['deer', 22.0, -140.4, -2.2], ['stag', -14.6, -141.6, -.9], ['deer-rest', -17.4, -146.0, .3], ['deer-graze', 27.6, -152.4, 1.0], ['deer-rest', 12.2, -139.4, -1.4], ['deer', 17.0, -154.0, 2.7]];
    for (const [n, x, y, rot] of deer) if (free(x, y, .8)) { S.statue('animals', 'hide', n, { x, y, z: at(x, y), rot, s: n === 'stag' ? 1.04 : .94 + .1 * q() }, 26); S.post(x, y, .5, at(x, y) - .3, at(x, y) + 1.2); }
    for (let i = 0; i < 26; i++) { const x = (q() - .5) * 190, y = -160 - q() * 90; if (Math.abs(x) < 9) continue; S.statue('animals', 'hide', ['deer', 'deer-graze', 'deer-rest', 'deer-graze'][i % 4], { x, y, z: at(x, y), rot: q() * 6.28, s: .94 + .1 * q() }, 26); }
    S.flocks.push([60, -60, 30, 60, 9], [-120, 60, 26, 60, 8]); return;
  }

  if (p === 'building') {
    const W = WORK, el = 'workers', w = (n, x, y, tx, ty, z) => who(el, n, x, y, tx, ty, z);
    // men on the bellows: two rows back to back; they tread the board, and hold on to ropes, one in each hand
    for (const [bx, by, a, bz] of W.bellows) { const c = Math.cos(a + PI / 2), s = Math.sin(a + PI / 2); for (const side of [1, -1]) for (const u of [-1.5, -.9, -.3, .3, .9, 1.5]) { const v = .40 * side, x = bx + c * u - s * v, y = by + s * u + c * v; lively('treader', x, y, bz + .405 + .10 * u, side > 0 ? a + PI : a, 2, u < 0 ? 0 : .5); } }
    // the masters, by the furnaces and on the rim
    W.furnaces.forEach(([x, y, a], i) => { const o = [x + Math.cos(a + 1.35) * 1.75, y + Math.sin(a + 1.35) * 1.75]; w(i % 3 === 1 ? 'founder' : 'porter', ...o, x, y); if (i % 3 === 0) w('founder', x + Math.cos(a - 1.35) * 1.8, y + Math.sin(a - 1.35) * 1.8, x, y); });
    w('official', 1.6, -9.4, 6.9, -6.6); w('founder', 3.0, -9.9, 6.9, -6.6); w('monk', .3, -9.0, 6.9, -6.6); w('founder', -9.8, 1.6, -5, 1); w('carpenter', -10.3, -.2, -6, 0); w('founder', -10.2, 4.0, -12.4, 4); w('porter', -11.6, -7.6, -10.4, -6);
    // the way up: earth in baskets
    for (const [s, off] of [[1, 0], [-1, 1]]) { const X = -17 + s * 2.05, P = s > 0 ? [[X - 6, -84], [X, -64], [X, -13]] : [[X, -13], [X, -64], [X - 8, -84]]; const list = []; for (let i = 0; i < 11; i++) list.push([(i + off) % 4 === 3 ? 'porter-woman' : 'porter', i * 6.4 + 1.2 * q(), (q() - .5) * .5]); troupe(P, s > 0 ? .55 : .7, list); }
    // the old monk and his pupils, where the way up begins
    w('monk-young', -26.0, -51.8, -24.2, -56.6); w('monk', -27.6, -52.6, -25, -54); w('porter-woman', -25.6, -50.0, -27, -52.4); w('porter', -28.4, -50.6, -27, -52.4); w('founder', -29.6, -53.4, -27, -52.4);
    // the meal: men and a cook, two rows on straw; a child and a girl who brought earth
    MEAL.eaters.forEach(([x, y], i) => S.statue('eaters', 'person', i % 3 === 1 ? 'eater-old' : 'eater', { x, y, z: at(x, y) + .05, rot: (y > -64.6 ? -PI / 2 : PI / 2) + .3 * (q() - .5), s: .97 + .05 * q() }, 16)); MEAL.eaters.forEach(([x, y]) => S.post(x, y, .5, -1, 1.4)); who('eaters', 'porter-woman', -45.1, -59.4, -45, -57.4); who('eaters', 'porter', -42.0, -59.2, -40.6, -58.4); who('eaters', 'girl', -40.0, -62.2, -43, -63);
    w('child', -25.0, -65.3, -21.8, -64.6); w('girl', -25.8, -64.5, -21.8, -64.6);
    // copper is counted
    w('official', -23.4, -67.4, -25.6, -66); w('founder', -23.6, -69.9, -25.2, -68.6); w('porter', -27.0, -63.9, -25.6, -66); w('guard', -30.6, -66.4, -20, -64);
    // the clay pit, the post, the bench
    { const [x, y] = W.pit; for (let i = 0; i < 6; i++) { const a = i * 1.05 + .3; w(i % 2 ? 'porter' : 'porter-woman', x + Math.cos(a) * 5.3, y + Math.sin(a) * 4.3, x, y); } }
    { const [x, y, a] = W.beam, c = Math.cos(a), s = Math.sin(a); for (const [u, v] of [[-6.5, -1.15], [-3.5, 1.15], [-.5, -1.15], [2.8, 1.1], [6.4, -1.1]]) w('carpenter', x + c * u - s * v, y + s * u + c * v, x + c * u, y + s * u); w('official', x + c * 9 - s * 3.2, y + s * 9 + c * 3.2, x, y); }
    { const [x, y] = W.bench; for (const s of [-1, 1]) w('carpenter', x + s * 2, y - 1.0, x + s * 2, y, at(x, y)); }
    troupe([[62, -96], [50, -80], [44, -64], [36, -60], [20, -66], [-4, -88], [-30, -90]], .7, [['porter', 0, 0], ['porter-woman', 3, .4], ['porter', 17, 0], ['porter', 30, .3], ['carpenter', 44, 0], ['porter-woman', 61, 0], ['porter', 64, .4]]);
    S.flocks.push([80, -60, 40, 60, 9], [-90, 40, 34, 60, 8]); return;
  }

  // ---- 752: monks on mats, in rows on both sides of the court
  const seat = ['monk-seat', 'monk-seat-young', 'monk-seat', 'monk-seat-young', 'monk-seat', 'monk-seat-old'], sit = (x, y, tx, ty, z = 0) => { if (!free(x, y, 1.25)) return; S.put('monks', 'straw', 'mat', mat, { x, y, z: z - .005, rot: Math.atan2(ty - y, tx - x) }, null, 60); S.statue('monks', 'person', seat[Math.floor(q() * 6)], { x, y, z: z + .035, rot: Math.atan2(ty - y, tx - x) + .08 * (q() - .5), s: .96 + .08 * q() }, 14); S.post(x, y, .5, z - .3, z + 1); };
  for (const s of [-1, 1]) for (let i = 0; i < 9; i++) for (let j = 0; j < 27; j++) { const x = s * (20 + i * 1.75), y = -100.5 + j * 2.35; if (Math.abs(y + 58) < 3 && Math.abs(x) < 21.5) continue; sit(x, y, x - s * 3, y + 4.5); }
  for (const s of [-1, 1]) for (let i = 0; i < 7; i++) for (const y of [-20.6, -22.9]) sit(s * (15.6 + i * 1.7), y, s * (15.6 + i * 1.7) - s * 3, y + 4, 2.07);
  // the reader and the lecturer on their high seats
  for (const s of [-1, 1]) S.statue('monks', 'person', 'monk-seat-old', { x: s * 9.5, y: -39, z: 1.625, rot: -PI / 2 }, 20);
  // those who hold the cord: monks, officials, ladies
  for (const { who: held } of strands(at)) for (const h of held) { S.statue('people', 'person', h.name, { x: h.x, y: h.y, z: h.z + .01, rot: h.rot, s: 1 }, 16); S.post(h.x, h.y, .3, h.z - .3, h.z + 1.7); if (near(way, h.x, h.y) < .8) console.warn('a holder of the cord stands in the way of the guide:', h.name, h.x.toFixed(1), h.y.toFixed(1)); }
  // the court, on the east side before the terrace
  for (let i = 0; i < 6; i++) for (let j = 0; j < 4; j++) who('people', i % 6 === 2 || (i === 4 && j % 2) ? 'lady' : 'official', 12.6 + i * 1.1 + .25 * (j % 2), -34.0 - j * 1.5 - .2 * q(), 6, -30);
  for (let i = 0; i < 5; i++) for (let j = 0; j < 3; j++) who('people', j === 1 && i % 2 ? 'lady' : i % 3 ? 'official' : 'monk', -13.0 - i * 1.15, -34.2 - j * 1.6 - .2 * q(), -5, -30);
  // the empress's gift: a lady of her household, those who are ill, a man who grinds herbs
  { const [x, y] = CURE, c = (...a) => who('healers', ...a); c('empress', x - .5, y + 1.0, x - 1, y - 2); c('lady', x + .9, y + 1.1, x, y - 2); c('eater-old', x - 1.5, y - 1.7, x, y); c('girl', x - .5, y - 1.75, x - .4, y); c('porter-woman', x + .9, y - 1.6, x + .4, y); c('founder', x + 1.9, y - 2.4, x, y); c('monk-young', x + 2.3, y + .3, x, y); }
  // people round the stage; the players, the drummers and the dancers
  for (const [m, x, y] of [['official', -6.4, -79.6], ['monk', -7.6, -79.0], ['lady', -4.6, -80.2], ['lady', -3.6, -79.4], ['official', -8.8, -80.2], ['monk-young', -5.4, -78.2], ['official', 5.2, -78.8], ['official', 6.4, -79.6], ['monk', 4.0, -79.8], ['lady', 7.8, -78.4], ['monk', 8.9, -79.4], ['official', -9.9, -65.4], ['lady', -9.8, -62.6], ['official', -10.0, -59.4], ['monk', 9.8, -64.2], ['official', 9.9, -61.4], ['monk', 9.7, -58.9]]) who('people', m, x, y, 0, -62);
  for (const [x, y] of [[-4.9, -57.4], [-3.8, -57.0], [3.8, -57.0], [4.9, -57.4]]) who('dancers', 'piper', x, y, 0, -63, STAGE.h);
  for (const s of [-1, 1]) who('dancers', 'drummer', s * 17, -59.25, s * 17, -58);
  who('dancers', 'gigaku-red', -1.5, -63.6, -6, -70, STAGE.h); who('dancers', 'gigaku-beard', 1.6, -62.2, -3.6, -69, STAGE.h); who('dancers', 'gigaku-beard', -4.0, -60.4, -8, -70, STAGE.h); who('dancers', 'gigaku-red', 3.9, -64.8, -5, -73, STAGE.h);
  for (const s of [-1, 1]) { who('people', 'guard', s * 4.4, -112.6, s * 4.4, -100); who('people', 'guard', s * 7.8, -33.6, s * 7.8, -60); who('people', 'guard', s * 13.2, -103, 0, -99); }
  // a line of monks on their way along the corridor
  for (const s of [-1, 1]) troupe([[s * 46, -108], [s * 46, -30], [s * 44, -8]], .5, Array.from({ length: 12 }, (_, i) => [['monk', 'monk-young', 'monk-cord'][i % 3], i * 2.1, 0]));
  S.flocks.push([80, 40, 40, 60, 9], [-100, 60, 36, 60, 9]);
}
