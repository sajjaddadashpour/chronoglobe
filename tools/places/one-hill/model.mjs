// One Hill, about 7000 BCE: the hill of Jerusalem before anyone built on it, on a morning in early March. Plan axes: y runs 8.5 degrees west of
// true north, as the later platform does. z = 0 is the top of the rock. Sources, labels and guesses are in place.json.
import { materials as plants } from '../plants.mjs';
import { cover, downhill, draw, ground, noise, toLine, water } from './land.mjs';
import { LEDGE, ledge, outcrops, spring, summit } from './rocks.mjs';
import { flowers, rockFlowers, woods } from './growth.mjs';

const leaf = plants.leaf, one = { surface: 'cloth', rough: .85, leaf: 9, matte: 1 }, petal = colour => ({ colour, surface: 'cloth', rough: .7 });
export const materials = {
  ground: { colour: 'ffffff', surface: 'earth', rough: .97 },
  karst: { colour: 'd3cfc6', surface: 'karst', rough: .95, bump: 1.4 }, karstwarm: { colour: 'd8c8ae', surface: 'karst', tile: 2.2, rough: .95, bump: 1.4 }, karstrock: { colour: 'c0c6cf', surface: 'meleke', tile: 2.2, rough: .95, bump: 1.3 }, sakhra: { colour: 'cbc3b2', surface: 'karst', tile: 2.4, rough: .94, bump: 2.1 }, grotto: { colour: 'ffffff', surface: 'grotto', rough: .55, bump: 1.1 },
  water: { colour: '51645c', surface: 'cloth', rough: .06 },
  oakleaf: { ...one, colour: '55663a' }, oakdeep: { ...one, colour: '485a32' }, mastic: { ...one, colour: '5c7236' }, budding: { ...one, colour: '67783c', through: [.52, .62, .2] }, farwood: { ...leaf, colour: '46592a' }, fardeep: { ...leaf, colour: '3a4d26' }, thorn: { ...leaf, colour: '6f7044' }, blossom: { colour: 'fbeeee', surface: 'cloth', rough: .8, leaf: 3 },
  bark: { colour: '8f8a80', surface: 'bark', bark: [.040, .012, .10, 0], rough: .95 }, oakbark: { colour: '827e73', surface: 'bark', bark: [.034, .011, .30, 0], rough: .95 }, almondbark: { colour: '6e645c', surface: 'bark', bark: [.026, .009, .05, 0], rough: .95 },
  red: petal('c8201a'), white: petal('f4f0e4'), pink: petal('e6a4b8'), yellow: petal('e8c02a'), rose: petal('d884a4'),
  hide: { colour: 'ffffff', surface: 'hide', rough: .9 },
};

export function build(S, place) {
  const stops = place.path[S.phase], P = [place.phases[0].start.at]; for (const s of stops) P.push(...s.via, s.at); const way = toLine(P), eyes = stops.map(s => [s.at, s.look]);
  const wobble = (x, y) => way(x, y), clear = (x, y) => way(x, y);
  // from each stop the view is open for a stretch towards what it speaks of
  const open = (x, y) => eyes.some(([a, b]) => { const dx = x - a[0], dy = y - a[1], d = Math.hypot(dx, dy), l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, u = (dx * (b[0] - a[0]) + dy * (b[1] - a[1])) / l; const e = dx * .76 - dy * .65, f = Math.abs(dx * .65 + dy * .76); /* and no tree stands between the visitor and the sun */ return d < 5 || (e > 0 && e < 24 && f < 6) || (u > 0 && u < Math.min(l + 6, 95) && u / d > .86); });
  draw(S); water(S); spring(S); summit(S); ledge(S); outcrops(S, (x, y) => Math.hypot(x - LEDGE.x, y - LEDGE.y) < 11 ? 0 : open(x, y) ? Math.min(way(x, y), 3) : way(x, y)); const trees = woods(S, clear, open); flowers(S, clear); rockFlowers(S, [[-7.6, -4.2], [-7.4, 1.8], [-6.9, 5.8], [3.6, 9.4], [6.9, -5.2], [2.4, -9.6], [47.5, -516.4], [48.6, -523.8]]); cover(S, wobble, trees);
  const beast = (shape, x, y, rot, s = 1) => { S.statue('animals', 'hide', shape, { x, y, z: ground(x, y), rot, s }, 26); S.post(x, y, shape === 'chukar' ? .12 : .34, ground(x, y) - .3, ground(x, y) + 1.1); };
  for (const [k, x, y, r, s] of place.beasts[S.phase]) beast(k, x, y, r, s);
  S.flocks.push([20, -10, 26, 46, 4], [285, -215, 6, 60, 5], [70, -470, -58, 50, 5], [10, -330, -4, 60, 3]); for (let i = 0; i < 40; i++) { const x = -4900 + 34 * (i % 8 - 4) + 9 * Math.sin(i * 7), y = 60 + 38 * (Math.floor(i / 8) - 2) + 8 * Math.cos(i * 5), z = ground(x, y); S.mesh('motza-town', 'karstwarm').box(x, x + 9, y, y + 7, z - 3, z + 3); } // the town of Motza, behind the hills
  S.nav.smoke = [[-4900, 60, -60, 1000, 3.6], [-4960, 180, -60, 760, 2.4]];
}
export const fine = () => (el, mat) => ({ sakhra: .16, grotto: .16, karstrock: .3 }[mat] || 0);
