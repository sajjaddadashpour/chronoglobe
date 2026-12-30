// One Hill, about 7000 BCE: the hill of Jerusalem before anyone built on it, on a morning in early March. Plan axes: y runs 8.5 degrees west of
// true north, as the later platform does. z = 0 is the top of the rock. Sources, labels and guesses are in place.json.
import { materials as plants } from '../plants.mjs';
import { cover, downhill, draw, ground, noise, setAge, toLine, water } from './land.mjs';
import { LEDGE, ledge, outcrops, spring, summit } from './rocks.mjs';
import { flowers, olive, rockFlowers, woods } from './growth.mjs';
import * as T from './town.mjs';
import * as Y from './household.mjs';
import * as F from './life.mjs';
import * as LETTERS from './letters.mjs';
import * as KINGS from './threshing.mjs';
import { GATE, PASS, STREET, TOWER, WAYOUT, POOL, PRESS, FLOOR, inBig, inDitch, inMantle, inRuler, span, toLane, within } from './townplan.mjs';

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
// The town about 1780 BCE. `added`: materials of one age only, so that the files of the others stay as they are.
export const added = { town: {
  fieldstone: { colour: 'e6e8e6', surface: 'fieldstone', rough: .95, bump: 1.2 }, wallstone: { colour: 'c9bfa9', surface: 'karst', tile: 2.6, rough: .95, bump: 1.5 }, slab: { colour: 'c4bba9', surface: 'meleke', tile: 2.4, rough: .9, bump: .8 }, poolrock: { colour: 'cdc6b6', surface: 'karst', tile: 3, rough: .9, bump: 1.6 }, stillwater: { colour: '2f3b36', surface: 'cloth', rough: .04 },
  mudplaster: { colour: 'f2e8c8', surface: 'mudplaster', rough: .96 }, mudroof: { colour: 'bcae8e', surface: 'mudplaster', tile: 3.1, rough: .97 }, clayfloor: { colour: 'b0a486', surface: 'mudplaster', tile: 2.0, rough: .96 }, soot: { colour: '1c1815', surface: 'mudplaster', rough: 1 }, timber: { colour: '8c98a4', surface: 'timber', tile: .8, rough: .9 }, mat: { colour: 'd9c79a', surface: 'mat', tile: .5, rough: .95 },
  pottery: { colour: 'cfa684', surface: 'mudplaster', tile: 1.4, rough: .72, bump: .5 }, wool: { colour: 'd8ccb4', surface: 'hide', rough: .95 }, cloth1: { colour: '6c342e', surface: 'cloth', rough: .95 }, grain: { colour: 'cfa95c', surface: 'gravel', tile: .5, rough: .95 }, fruit: { colour: '6a4630', surface: 'gravel', tile: .5, rough: .9 },
  barley: { colour: 'f4e88a', surface: 'cloth', rough: .85, leaf: 4, matte: 1, through: [.98, 1, .5] }, vine: { colour: '6f8a3e', surface: 'cloth', rough: .85, leaf: 1 }, oliveleaf: { colour: '76826a', surface: 'cloth', rough: .8, leaf: 9, matte: 1 }, person: { colour: 'ffffff', surface: 'cloth', rough: .9 },
} };

added.letters = { ...added.town, grape: { colour: '432036', surface: 'cloth', rough: .45 }, must: { colour: '562318', surface: 'cloth', rough: .55 }, glaze: { colour: 'e6dcc6', surface: 'mudplaster', tile: 1.4, rough: .5, bump: .3 }, paint: { colour: '4a2c20', surface: 'cloth', rough: .6 }, bread: { colour: 'c9a063', surface: 'mudplaster', tile: .4, rough: .9 }, mat: { colour: '9ca0a8', surface: 'mat', tile: .5, rough: .95 }, wetclay: { colour: '9a7a60', surface: 'mudplaster', tile: .5, rough: .55, bump: .4 } }; delete added.letters.barley;
added.threshing = { ...added.town, mat: added.letters.mat, glaze: added.letters.glaze, straw: { colour: 'e2c47c', surface: 'cloth', rough: .8 }, chaff: { colour: 'd9bd80', surface: 'gravel', tile: .35, rough: .95 }, silver: { colour: 'b9b7b0', surface: 'cloth', rough: .38 }, bronze: { colour: '9a6b38', surface: 'cloth', rough: .45 } };

export function build(S, place) {
  setAge(S.phase); if (S.phase !== 'hill') return town(S, place, S.phase === 'letters', S.phase === 'threshing');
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
// kings: the town about 1000 BCE
function town(S, place, letters, kings) {
  const stops = place.path[S.phase], P = [place.phases.find(p => p.id === S.phase).start.at]; for (const s of stops) P.push(...s.via, s.at); const way = toLine(P), eyes = stops.map(s => [s.at, s.look]);
  const inside = (x, y) => within(x, y) > -5, works = (x, y) => (x > PASS.x0 - 6 && x < TOWER.x1 + 5 && y > POOL.y0 - 4 && y < PASS.y + 8), clear = (x, y) => inside(x, y) || works(x, y) || Y.inPlot(x, y, 1.5) || (letters && Math.hypot(x - PRESS.x, y - PRESS.y) < 7) || (kings && (inMantle(x, y, 2.5) || inBig(x, y, 4) || inDitch(x, y) > -2.5 || Math.hypot(x - FLOOR.x, y - FLOOR.y) < 11)) ? 0 : Math.min(way(x, y), span(WAYOUT, x, y));
  const open = (x, y) => (kings && (inMantle(x, y, 14) || inDitch(x, y) > -14 || Math.hypot(x - FLOOR.x, y - FLOOR.y) < 26)) || within(x, y) > -42 || Math.hypot(x - 45, y + 520) < 62 || Y.inPlot(x, y, 4) || (Math.hypot(x + 40, y + 560) < 520 && Math.sin(x * 12.9 + y * 4.1) > -.55) || eyes.some(([a, b]) => { const dx = x - a[0], dy = y - a[1], d = Math.hypot(dx, dy), l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, u = (dx * (b[0] - a[0]) + dy * (b[1] - a[1])) / l; return d < 6 || (u > 0 && u < Math.min(l + 6, 130) && u / d > .80); });
  draw(S); water(S); spring(S); summit(S); if (!kings) ledge(S); outcrops(S, (x, y) => Math.min(clear(x, y), Math.hypot(x - LEDGE.x, y - LEDGE.y) < 11 ? 0 : 99)); const trees = woods(S, clear, open, true);
  T.rampart(S); T.waterworks(S); T.lanes(S); if (letters) { LETTERS.build(S); } if (kings) { KINGS.stepped(S); KINGS.great(S); KINGS.ditch(S); KINGS.threshing(S); } const homes = kings ? T.settle(way, (x, y) => inBig(x, y, 3), [], [84, 40, 14], 1000) : letters ? T.settle(way, (x, y) => inRuler(x, y, 2.5), [], [66, 54, 12], 1350) : T.settle(way, () => false), at = letters ? null : homes.find(H => H.shown); if (at) { at.near = at.fine = true; at.up = false; at.shut = 0; } homes.forEach((H, i) => { if (letters && i % 5 === 3) H.fell = .5 + .1 * (i % 7); T.house(S, H); if (H.fell) return; Y.furnish(S, H, i); if (H === at) (kings ? KINGS.yard : F.court)(S, H); }); T.terraces(S, homes); if (letters) LETTERS.gardens(S, way, homes, trees); { const live = homes.filter(H => !H.fell), pens = Y.yards(S, live, way); kings ? KINGS.people(S, pens) : letters ? LETTERS.people(S, pens) : F.people(S, pens); Y.fields(S, way, kings ? 'cut' : letters ? 'grapes' : 'barley'); if (kings) KINGS.harvest(S, way); Y.smokes(S, live); } S.homes = homes;
  for (const [n, x, y, s, r] of [[0, 72, -474, 1.1, 1], [1, 84, -466, 1, 2], [0, 97, -472, 1.1, 3], [1, 108, -462, .95, 4], [0, 70, -458, .95, 5], [1, 122, -447, 1.1, 0], [0, 134, -440, 1, 1], [1, 58, -446, 1, 2], [0, 46, -430, 1.05, 3], [1, 76, -442, 1.1, 4], [0, 98, -494, .9, 1], [1, 30, -556, 1, 2], [0, 24, -580, 1.1, 5], [1, 38, -596, .95, 0], [0, 12, -612, 1, 3]]) if (clear(x, y) > 2.4) { olive(S, 'fields', 0, x, y, s, r); trees.push([x, y, 2.6 * s]); }
  rockFlowers(S, [[-7.6, -4.2], [-7.4, 1.8], [3.6, 9.4]]); cover(S, way, trees, (x, y) => { const k = within(x, y), w = span(WAYOUT, x, y); return Math.max(k > -1 ? .52 + .3 * Math.min(1, Math.max(0, 1.8 - toLane(x, y))) + .16 * noise(x / 5, y / 5, 8) : 0, w < 2.2 ? .8 * (1 - w / 2.2) : 0, works(x, y) ? .22 : 0, letters && inRuler(x, y, 1) ? .9 : 0, kings && (inBig(x, y, 1.2) || inMantle(x, y, .4)) ? .95 : 0, kings ? .9 * Math.min(1, Math.max(0, (FLOOR.r + 6 - Math.hypot(x - FLOOR.x, y - FLOOR.y)) / 5)) : 0, kings && inDitch(x, y) > 0 ? (inDitch(x, y) < 3.4 ? 1 : .45) : 0, letters && Math.hypot(x - PRESS.x, y - PRESS.y) < 5 ? .5 : 0, Y.inPlot(x, y) ? .3 : 0, way(x, y) < 1 ? .35 : 0, kings && inDitch(x, y) > -4 && inDitch(x, y) <= 0 ? .6 : 0); });
  for (const [k, x, y, r, s] of place.beasts[S.phase]) { S.statue('animals', 'hide', k, { x, y, z: ground(x, y), rot: r, s }, 26); S.post(x, y, .32, ground(x, y) - .3, ground(x, y) + 1.1); }
  S.flocks.push([20, -10, 26, 46, 4], [-40, -560, -40, 60, 6], [70, -470, -58, 50, 5]);
}
export const fine = phase => (el, mat) => phase !== 'hill' ? { sakhra: .3, karstrock: .5, ...(phase === 'threshing' && el === 'ditch' ? { poolrock: .8 } : {}) }[mat] || 0 : ({ sakhra: .16, grotto: .16, karstrock: .3 }[mat] || 0);
