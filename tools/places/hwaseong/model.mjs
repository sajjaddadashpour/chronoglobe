// Hwaseong, the fortress of Suwon. Three times: 'building' (a day in the autumn of 1794), 'complete' (autumn 1796) and 'after' (today).
// The walk covers the north-east corner: pond, water gate, corner pavilion and the wall as far as the great north gate. Sources, labels and guesses: place.json.
import { random } from '../lib.mjs';
import { materials as plants } from '../plants.mjs';
import { Land, soil } from './land.mjs';
import { darkGate, pavilion, rocks, shields, waterGate, waterPavilion } from './gates.mjs';
import { ramparts } from './town.mjs';
import { CROSS, HOMES, LANE, MAIN, OUT, fields, farWall, market, palace, streets, today, town } from './city.mjs';
import { trees } from './trees.mjs';
import { WORKS, flags, spout, things, works } from './work.mjs';
import { life } from './life.mjs';
import { NG, barbican, brickTower, eastTower, gateStair, northGate, platforms } from './north.mjs';

const paint = { surface: 'plaster', rough: .72, bump: .35 }, wood = { surface: 'cedar', rough: .82 };
export const materials = {
  ground: { colour: 'e8dcc2', surface: 'earth', rough: .97 }, hills: { colour: '7c9356', surface: 'steppe', tile: 40, rough: 1 }, bank: { colour: 'a9a878', surface: 'steppe', tile: 3, rough: 1, grows: 1 }, yardearth: { colour: 'b5a07c', surface: 'earth', rough: 1 }, walkway: { colour: 'e6d6b8', surface: 'earth', tile: 2.2, rough: .98, bump: 1.2 },
  granite: { colour: 'e4dccf', surface: 'limestone', rough: .9, bump: 1.1 }, granitewarm: { colour: 'e6d9c6', surface: 'limestone', rough: .9, bump: 1.1 }, granitegrey: { colour: 'c9c6be', surface: 'limestone', rough: .9, bump: 1.1 }, stone: { colour: 'dcd4c6', surface: 'limestone', rough: .88, bump: .9 }, joints: { colour: '7c7364', surface: 'plaster', rough: 1 }, limejoint: { colour: 'cfc6b4', surface: 'plaster', rough: 1, bump: 1.6 },
  wallstone: { colour: 'e2d8c8', surface: 'masonry', rough: .94, bump: 1.3 }, parapetfar: { colour: 'ddd4c4', surface: 'rubble', rough: .94 }, cliff: { colour: 'd8cfc0', surface: 'rock', tile: 4, rough: .95, bump: 1.3 },
  brick: { colour: 'ffffff', surface: 'brick', rough: .93, bump: 1.1 }, brickdark: { colour: '8f908c', surface: 'tile', rough: .93 }, brickfloor: { colour: 'c9c9c4', surface: 'tile', rough: .9, bump: .9 },
  rooftile: { colour: 'c4c6c8', surface: 'tile', rough: .74, bump: .8 }, lime: { colour: 'e6e0d2', surface: 'plaster', rough: .95, bump: 1.1 }, limewash: { colour: 'e2d4b4', surface: 'plaster', rough: .94, bump: .7 }, soffitdark: { colour: '4a4036', surface: 'plaster', rough: 1 },
  column: { colour: '7a3426', ...paint }, red: { colour: '8a3426', ...paint }, redbright: { colour: 'b2492e', ...paint }, green: { colour: '2f6250', ...paint }, jade: { colour: '4f8a70', ...paint }, blue: { colour: '33507e', ...paint }, ivory: { colour: 'e8dfc8', ...paint }, barge: { colour: '7c3226', ...paint }, rafter: { colour: '3a7560', ...paint },
  timber: { colour: '9a8b78', ...wood }, floorboard: { colour: '9c8a70', ...wood, rough: .7 }, newwood: { colour: 'deceb4', ...wood }, iron: { colour: '4a4440', surface: 'polished', rough: .6, metal: .5 },
  picture: { colour: 'ffffff', surface: 'plaster', rough: .74, bump: .3, picture: 'flat' },
  water: { colour: '3f6f72', surface: 'polished', rough: .07 }, pool: { colour: '3a5a50', surface: 'polished', rough: .06 },
  thatch: { colour: 'd2c6a6', surface: 'thatch', rough: .97, bump: 1.4 }, rope: { colour: 'a08a5c', surface: 'thatch', rough: 1 }, clay: { colour: 'dac6aa', surface: 'mudbrick', rough: .98 }, fieldstone: { colour: 'cfc4b4', surface: 'rubble', rough: .96, bump: 1.4 },
  bund: { colour: '8f9a62', surface: 'steppe', tile: 3, rough: 1 }, stubble: { colour: 'c9ad72', surface: 'steppe', tile: 4, rough: 1 }, rice: { colour: '7fa045', surface: 'cloth', rough: .8, leaf: 6 },
  cityA: { colour: 'c9c4ba', surface: 'plaster', rough: .9 }, cityB: { colour: 'a8836a', surface: 'brick', rough: .92 }, cityC: { colour: 'dcd8d0', surface: 'plaster', rough: .85 }, cityD: { colour: '9a9c9e', surface: 'plaster', rough: .85 }, cityglass: { colour: '3c4a54', surface: 'polished', rough: .15 }, asphalt: { colour: '6a6a6c', surface: 'plaster', rough: .95 },
  awning: { colour: 'efe8d6', surface: 'cloth', rough: .92 }, mat: { colour: 'd0b987', surface: 'thatch', tile: 1.1, rough: .97 }, paper: { colour: 'f0e6cc', surface: 'plaster', rough: .95 }, ink: { colour: '2a2624', surface: 'plaster', rough: .6 }, onggi: { colour: '7a4a30', surface: 'plaster', rough: .34, bump: .5 }, porcelain: { colour: 'e9ebe6', surface: 'polished', rough: .22 }, brass: { colour: 'c69a48', surface: 'polished', rough: .3, metal: .8 },
  clothwhite: { colour: 'ece6d6', surface: 'cloth', rough: .9 }, clothblue: { colour: '4a648e', surface: 'cloth', rough: .9 }, clothrose: { colour: 'b65a62', surface: 'cloth', rough: .9 }, redcloth: { colour: 'a8322a', surface: 'cloth', rough: .9 }, basket: { colour: 'b08c58', surface: 'thatch', tile: .6, rough: .95 }, apricot: { colour: 'e09a48', surface: 'plaster', rough: .7 }, greenveg: { colour: '7f9c4a', surface: 'plaster', rough: .75 }, jujube: { colour: '8a3a2c', surface: 'plaster', rough: .5 },
  person: { colour: 'ffffff', surface: 'cloth', rough: .9 }, hide: { colour: 'ffffff', surface: 'cloth', rough: .9 },
  ...plants, leaf: { ...plants.leaf, colour: '5f7a38' }, needle: { ...plants.needle, colour: '4a6a3a' }, bark: { colour: '8a7a68', surface: 'rock', tile: 1.2, rough: .97 }, pinebark: { colour: 'b0704e', surface: 'rock', tile: 1.1, rough: .97 }, willow: { colour: '93aa4c', surface: 'cloth', rough: .8, leaf: 4 }, willowgold: { colour: 'c2ae48', surface: 'cloth', rough: .8, leaf: 4 }, leafgold: { colour: 'b8762e', surface: 'cloth', rough: .85, leaf: 1 }, paddy: { colour: '86a44c', surface: 'steppe', tile: 5, rough: 1 },
};

// Trodden paths: from the pond to the water gate, round the pond, and up to the pavilion.
const ROUND = [[36, 14], [44, 34], [50, 48], [60, 60], [74, 71], [90, 74], [108, 68], [120, 54], [123, 36], [116, 14], [106, -4], [97, -22], [91, -40], [89, -47], [82, -45], [74, -34], [68, -22], [66, -17]], WALK = [[44, 34], [38, 16], [37, 2], [36, 14]];
const YARD = [[37, -40], [58, -46], [90, -50], [97, -72], [86, -98], [66, -106], [50, -102], [38, -86]]; // where the builders of 1794 have trodden the grass away
export function build(S) {
  const p = S.phase, land = new Land(p), stage = p === 'building' ? 'building' : 'done'; S.nav.bars ||= []; S.lamps = []; S.fires = []; S.nav.falls = [];
  land.level(NG.x, NG.y, 23, 38, NG.rot, NG.z, 22); land.draw(S); const old = p !== 'after', ways = [[MAIN, old ? 3.6 : 3], [LANE, 1.5], [OUT, 2.4], [WALK, .9], [ROUND, .9]]; if (p === 'building') ways.push([[[71, -230], [71, -96]], 4], [[[66, -230], [60, -160], [55, -110], [53, -92]], 2]);
  { const arches = waterGate(S, { stage }); WORKS.arches = stage === 'done' ? null : arches; } if (S.has('water-pavilion')) waterPavilion(S); pavilion(S, { stage }); shields(S, land, { stage }); rocks(S, land); darkGate(S, land, { stage }); const { E, W } = ramparts(S, land, { stage }); northGate(S, land); gateStair(S, land); barbican(S, land); platforms(S, land, W); if (S.has('ne-tower')) eastTower(S, land, E); if (S.has('nw-tower')) brickTower(S, land, W);
  farWall(S, land, { stage }); palace(S, land); if (S.has('town')) { town(S, land); streets(S, land); } if (S.has('market')) market(S, land); if (S.has('fields')) fields(S, land); if (S.has('today')) today(S, land); soil(S, land, ways, p === 'building' ? [[YARD, .9]] : [], S.has('town') ? HOMES : []); trees(S, land);
  if (S.has('works')) works(S, land); if (S.has('spout')) spout(S, land); if (S.has('things')) things(S, land); if (S.has('flags')) flags(S, land); life(S, land);
}
export const fine = () => () => 0;