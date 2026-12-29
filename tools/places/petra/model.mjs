// Petra in the reign of King Aretas IV, about 30 CE. Three times: 'before' (312 BCE, tents and herds in a bare valley),
// 'complete' (about 30 CE) and 'after' (what stands today). Sources, labels and guesses are in place.json.
import { materials as plants } from '../plants.mjs';
import { city, pads } from './city.mjs';
import { cliff, country, face, ground, level, lines } from './land.mjs';
import { canyon, cuts, tombs } from './siq.mjs';
import { chart } from '../nature.mjs';
import { theatre, theatrePad } from './theatre.mjs';
import { life, tents } from './life.mjs';
import { hole, treasury, world } from './treasury.mjs';

const sand = { rough: .92 };
export const materials = {
  ground: { colour: 'cda98a', surface: 'earth', rough: .97, bands: [1, 0, .12] },
  cliff: { colour: 'b87a5c', surface: 'limestone', tile: 3.4, rough: .97, bands: [1, 1, .4], bump: 1.5 },
  rosehewn: { colour: 'c08463', surface: 'plaster', ...sand, bands: [1, .5, .5, .7], bump: 1.4 },
  rosecut: { colour: 'c08463', surface: 'plaster', ...sand, bands: [1, .12, .5, .8] },
  rosecarved: { colour: 'c08463', surface: 'plaster', ...sand, bands: [1, .1, .5], bump: .6 },
  pavement: { colour: 'd9b596', surface: 'limestone', tile: 1.6, rough: .9, bump: 1.1, bands: [.55, 0, .4] },
  tombcut: { colour: 'c08463', surface: 'plaster', ...sand, bands: [1, .2, .5, 1], bump: 1.0 },
  housestone: { colour: 'd0a684', surface: 'ashlar', rough: .95, bands: [.5, 0, .4] },
  blockstone: { colour: 'c9a07e', surface: 'plaster', rough: .95, bands: [.5, 0, .5, .6], bump: 1.1 },
  stucco: { colour: 'f2e4c8', surface: 'plaster', bands: [0, 0, 0.5], rough: .86 },
  lime: { colour: 'd9cdb8', surface: 'plaster', bands: [0, 0, 0.5], rough: .95 },
  terracotta: { colour: 'b5623c', surface: 'plaster', rough: .85, bump: .4 },
  water: { colour: '5f8a80', surface: 'polished', rough: .06 }, pool: { colour: '5f8a80', surface: 'polished', rough: .06 }, jet: { colour: 'f4faf8', surface: 'plaster', bands: [0, 0, 0.5], rough: .1, bump: .05 },
  whitestone: { colour: 'e8e0d2', surface: 'limestone', bands: [0, 0, 0.4], tile: 2.2, rough: .8, bump: .7 },
  redstucco: { colour: '9c4a38', surface: 'plaster', bands: [0, 0, 0.5], rough: .78 }, yellowstucco: { colour: 'cf9f5a', surface: 'plaster', bands: [0, 0, 0.5], rough: .8 }, bluestucco: { colour: '5b7f9c', surface: 'plaster', bands: [0, 0, 0.5], rough: .8 },
  mudplaster: { colour: 'c9ab88', surface: 'plaster', bands: [0, 0, 0.5], rough: .96, bump: .9 }, limeroof: { colour: 'd6c8b0', surface: 'plaster', bands: [0, 0, 0.5], rough: .96, bump: 1.5 }, tiles: { colour: 'b9694a', surface: 'plaster', rough: .9 },
  oldwood: { colour: 'd0ffff', surface: 'cedar', rough: .85 }, potclay: { colour: 'cd9169', surface: 'plaster', rough: .88, bump: .5 },
  timber: { colour: 'a8d0cc', surface: 'cedar', rough: .8 }, shade: { colour: '2a201a', surface: 'plaster', rough: 1 }, gravel: { colour: 'c2a68a', surface: 'earth', bands: [0, 0, 0.12], rough: .98, bump: 1.4 }, soil: { colour: '8a6a50', surface: 'earth', bands: [0, 0, 0.12], rough: 1 },
  clothred: { colour: 'a63d30', surface: 'cloth', rough: .9 }, clothblue: { colour: '3b557c', surface: 'cloth', rough: .9 }, clothcream: { colour: 'e8dcc0', surface: 'cloth', rough: .92 }, clothochre: { colour: 'c98f3f', surface: 'cloth', rough: .92 },
  nabataean: { colour: 'dea07c', surface: 'plaster', rough: .6, bump: .2 }, sack: { colour: 'c7ae84', surface: 'cloth', rough: .95 }, incense: { colour: 'e9d9a6', surface: 'earth', rough: .7 }, spice: { colour: 'a4582a', surface: 'earth', rough: .9 },
  person: { colour: 'ffffff', surface: 'cloth', rough: .9 }, goathair: { colour: '3a302a', surface: 'cloth', rough: .97 },
  hide: { colour: 'ffffff', surface: 'cloth', rough: .85 },
  ...plants,
  flame: { colour: 'ffb060', surface: 'polished', rough: 1, glow: 3 },
  bronze: { colour: '7d5c34', surface: 'polished', rough: .45, metal: .8 },
  carved: { colour: 'c08463', surface: 'plaster', rough: .92, bands: [1, .1, .5], picture: 'carved', bump: .5 },
  figure: { colour: 'c08463', surface: 'plaster', ...sand, bands: [1, .1, .5], bump: .5 },
};

export function build(S) {
  const ruin = S.phase === 'after', none = S.phase === 'before';
  if (!build.done) { build.done = true; level([{ at: [4, -8], half: [16, 16], rot: 0, z: 0, fall: 16 }]); pads(); theatrePad(); }
  country(S, ruin);
  const tight = (x, y) => x > 26 && y > -5;
  // The cliffs, flattened where the Treasury's front was cut
  const cut = cuts(none);
  cliff(S, 'cliffs', lines.south, 1, { tight, cuts: none ? [] : [...GAP, ...cut.south], hole: none ? null : hole, step: 1.3 });
  cliff(S, 'cliffs', lines.north, -1, { tight, cuts: cut.north, step: 1.3 });
  S.nature = chart([-20, -20, 20, 20], 10, () => [0, .1, .3, 0]); // only the water is alive here (site.json: only); the map of the ground is a stub
  if (none) return tents(S);
  treasury(S, ruin); canyon(S, ruin); tombs(S); theatre(S, ruin); city(S, ruin); if (!ruin) life(S);
}
const run = (p, a, b) => { let s = 0, A = 0, B = 0; for (let i = 1; i < p.length; i++) { s += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); if (p[i][0] === a[0] && p[i][1] === a[1]) A = s; if (p[i][0] === b[0] && p[i][1] === b[1]) B = s; } return [A, B]; };
const [g0, g1] = run(lines.south, [1.9, -16.7], [-9.1, 6.7]), GAP = [{ from: g0 - 2.5, to: g1 + 2.5, z: 44, o: 0 }];
// How finely light is stored for each part, in metres a point; 0 for the grid alone (fine.py). Copies share one shape and take the grid.
const FINE = { treasury: .11, 'treasury-recess': .3, 'god-blocks': .05, 'street-of-facades': .3, 'east-cliff-tombs': .4, theatre: .2, 'great-temple': .2, 'temple-court': .25, elephants: .2, pavilion: .12, pool: .3, 'qasr-al-bint': .2, 'winged-lions': .25 };
export const fine = () => (el, mat, copies) => copies || mat === 'water' || mat === 'pool' || mat === 'jet' || mat === 'flame' ? 0 : FINE[el] || 0;
