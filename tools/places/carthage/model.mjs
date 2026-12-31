// Carthage about 150 BCE. Five times: 'before' (about 300 BCE, a channel with wooden slips), 'complete' (the two harbours, morning),
// 'city' (the town and the hill Byrsa, the same afternoon), 'siege' (147 BCE, ships built in secret) and 'after' (today).
// Sources, labels and guesses are in place.json.
import { random } from '../lib.mjs';
import { chart } from '../nature.mjs';
import { materials as plants, planting } from '../plants.mjs';
import { blocks, climb, HOUSE, lodge, STREET, TERRACE, tophet, square } from './city.mjs';
import { harbour } from './harbour.mjs';
import { Land } from './land.mjs';
import { life } from './life.mjs';
import { siege } from './siege.mjs';
import { after, before } from './today.mjs';

const wash = { surface: 'plaster', rough: .94, bump: .8 };
export const materials = {
  ground: { colour: 'e6dcc4', surface: 'earth', rough: .97 }, hills: { colour: '8f8f66', surface: 'steppe', tile: 40, rough: 1 },
  sandstone: { colour: 'ffffff', surface: 'ashlar', rough: .93, bump: 1.3 }, paving: { colour: 'e2d8c6', surface: 'masonry', rough: .9, bump: 1.1 }, citywall: { colour: 'f0e2c8', surface: 'ashlar', tile: 4.2, rough: .94, bump: 1.4 }, masonryold: { colour: 'd8c6a6', surface: 'ashlar', rough: .96, bump: 1.7 }, africanum: { colour: 'f4e6cc', surface: 'africanum', rough: .95, bump: 1.4 }, whitestone: { colour: 'f2eee6', surface: 'limestone', rough: .6, bump: .6 },
  stucco: { colour: 'f6f0e2', surface: 'plaster', rough: .78, bump: .55 }, redstucco: { colour: 'b0604f', surface: 'plaster', rough: .8, bump: .7 }, yellowstucco: { colour: 'd9a650', surface: 'plaster', rough: .8, bump: .7 },
  limewash: { colour: 'f1ebdd', ...wash }, ochrewash: { colour: 'ead8ba', ...wash }, pinkwash: { colour: 'e2c2ac', ...wash }, mudplaster: { colour: 'cdb79a', surface: 'plaster', rough: .97, bump: 1.6 }, clayroof: { colour: 'b99a7c', surface: 'plaster', tile: 3.1, rough: .97, bump: 1.7 }, limeroof: { colour: 'd9cbb0', surface: 'plaster', tile: 3.1, rough: .97, bump: 1.7 },
  rampfill: { colour: 'd6cdb8', surface: 'earth', tile: 2.6, rough: .98, bump: 1.4 }, mudfloor: { colour: 'c4b49c', surface: 'earth', tile: 2.2, rough: .98 }, mortarfloor: { colour: 'dcd2b8', surface: 'pavimentum', tile: 2.2, rough: .85 }, courtfloor: { colour: 'd9ccb4', surface: 'masonry', tile: 1.3, rough: .9 }, punicfloor: { colour: 'd4f4ee', surface: 'pavimentum', rough: .62, bump: .6 },
  timber: { colour: '9a9a86', surface: 'cedar', rough: .8 }, newwood: { colour: 'f4f6d2', surface: 'cedar', rough: .8 }, newplank: { colour: 'f0ffd8', surface: 'cedar', tile: 1.4, rough: .82 }, pile: { colour: '75817c', surface: 'cedar', rough: .85 }, reed: { colour: 'c8a868', surface: 'cloth', tile: .5, rough: .95, bump: 1.8 }, reedgreen: { colour: '8a9450', surface: 'cloth', rough: .9 },
  hull: { colour: 'b9b4ad', surface: 'strakes', rough: .7 }, hullwood: { colour: 'adaa85', surface: 'cedar', rough: .7 }, pitch: { colour: '3a322c', surface: 'strakes', rough: .55 }, redpaint: { colour: 'c4675f', surface: 'strakes', rough: .62 }, whitepaint: { colour: 'f0e8d6', surface: 'plaster', rough: .65 }, bluepaint: { colour: '58b0f0', surface: 'cedar', rough: .7 },
  weed: { colour: '5c5236', surface: 'plaster', tile: 1.3, rough: .5, bump: 2.2 },
  bronze: { colour: 'b8863e', surface: 'polished', rough: .38, metal: .85 }, gold: { colour: 'e0b050', surface: 'polished', rough: .28, metal: .9 }, iron: { colour: '4a423c', surface: 'polished', rough: .6, metal: .6 }, lead: { colour: '8a8c90', surface: 'polished', rough: .55, metal: .5 },
  sail: { colour: 'e6d9ba', surface: 'cloth', tile: 1.2, rough: .93 }, rope: { colour: 'b39c74', surface: 'cloth', tile: .2, rough: .95 }, sack: { colour: 'c7ae84', surface: 'cloth', rough: .95 }, basketry: { colour: 'c79c60', surface: 'cloth', tile: .3, rough: .92, bump: 2 },
  clothred: { colour: 'a63d30', surface: 'cloth', rough: .9 }, clothblue: { colour: '3b557c', surface: 'cloth', rough: .9 }, clothcream: { colour: 'e8dcc0', surface: 'cloth', rough: .92 }, clothochre: { colour: 'c98f3f', surface: 'cloth', rough: .92 }, purplecloth: { colour: '6d2747', surface: 'cloth', rough: .88 },
  jarclay: { colour: 'cf9a6c', surface: 'plaster', tile: .9, rough: .88, bump: .5 }, jarred: { colour: 'a8522f', surface: 'plaster', tile: .8, rough: .7, bump: .3 }, ovenclay: { colour: 'a87a54', surface: 'plaster', rough: .97, bump: 1.8 }, figs: { colour: '5c3a4a', surface: 'plaster', tile: .3, rough: .6 }, flatbread: { colour: 'd8a55e', surface: 'earth', tile: .5, rough: .9 }, ivory: { colour: 'eadcb8', surface: 'polished', rough: .45 },
  shade: { colour: '2a211b', surface: 'plaster', rough: 1 }, ember: { colour: 'ff7a30', surface: 'earth', rough: 1, glow: 1.2 },
  hair: { colour: '3a2820', surface: 'cloth', tile: .3, rough: .6 },
  water: { colour: '3f6f72', surface: 'polished', rough: .07 }, sea: { colour: '235059', surface: 'polished', rough: .16, water: 2 },
  lampflame: { colour: 'ffc070', surface: 'polished', rough: 1, glow: 3 },
  person: { colour: 'ffffff', surface: 'cloth', rough: .9 }, hide: { colour: 'ffffff', surface: 'cloth', rough: .85 }, flame: { colour: 'ffb060', surface: 'polished', rough: 1, glow: 3 },
  ...plants,
};

export function build(S) {
  map(S); const p = S.phase, land = new Land(p); S.nav.bars ||= []; S.lamps = []; S.fires = []; S.garden = null; S.altar = null;
  for (let y = -1100; y < 1100; y += 50) S.nav.bars.push({ l: [land.shore(y) + 3, y, land.shore(y + 50) + 3, y + 50, .2], z: -9, h: 4 }); // the sea
  if (p === 'before') { land.draw(S); before(S, land); life(S, land); return; }
  if (p === 'after') { land.level(HOUSE.x + 8, HOUSE.y, 9, 30, 0, 0, 0.01); const L = new Land(p); L.draw(S); after(S, L); life(S, L); return; }
  const T = TERRACE; HOUSE.z = land.at(STREET, HOUSE.y) + .12; HOUSE.at = p === 'city' ? [HOUSE.x - .5, HOUSE.x + 17.5, HOUSE.y - 5.5, HOUSE.y + 5.5] : null;
  land.level(T.x, T.y, T.half[0] - 2, T.half[1] - 2, 0, T.z - .3, 5); if (p === 'city') land.level(HOUSE.x + 8.8, HOUSE.y, 8.4, 5, 0, HOUSE.z - .45, 2);
  { const x = -130, y = 652, z = land.at(x, y); land.level(x, y, 27, 27, 0, z - .1, 12); }
  land.draw(S); harbour(S, land, { war: p === 'siege', plain: p === 'city' }); blocks(S, land); square(S, land); climb(S, land); if (p === 'city') lodge(S, land); tophet(S, land, false); if (p === 'siege') siege(S, land);
  // orchards and gardens beyond the houses to the west, where the rich quarter Megara lay
  { const rnd = random(77), P = planting(S, rnd, land.at); for (let i = 0; i < 520; i++) { const x = -540 - rnd() ** 1.6 * 900, y = -500 + rnd() * 1700, row = Math.round(y / 9) * 9; if (land.at(x, row) < 1) continue; P.wild('gardens', ['olive', 'olive', 'fig', 'almond', 'pomegranate', 'palm'][Math.floor(i / 9) % 6], Math.round(x / 9) * 9, row, .85 + rnd() * .35, false); } }
  life(S, land);
}
const map = S => { S.nature = chart([-700, -1100, 700, 1100], 100, () => [1, 0, 0, 0]); }; // only the water is alive here (nature.only in site.json), so the map of the ground is a stub
// How finely light is stored for each part, in metres a point; 0 for the grid alone (fine.py). Copies share one shape and take the grid.
const FINE = { complete: { 'admirals-building': .16, 'island-sheds': .34, 'double-wall': .4 }, city: { house: .07, household: .06, square: .3, 'eshmun-temple': .16, 'reshef-temple': .2, terrace: .4 }, siege: { 'admirals-building': .3, 'island-sheds': .4, 'double-wall': .5 } };
export const fine = phase => (el, mat, copies) => copies || mat === 'water' || mat === 'flame' ? 0 : FINE[phase]?.[el] || 0;
