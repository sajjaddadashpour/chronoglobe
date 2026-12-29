// Hwaseong, the fortress of Suwon. Three times: 'building' (a day in the autumn of 1794), 'complete' (autumn 1796) and 'after' (today).
// The walk covers the north-east corner: pond, water gate, corner pavilion and the wall as far as the great north gate. Sources, labels and guesses: place.json.
import { random } from '../lib.mjs';
import { materials as plants } from '../plants.mjs';
import { Land, soil } from './land.mjs';
import { darkGate, pavilion, rocks, shields, waterGate, waterPavilion } from './gates.mjs';
import { ramparts } from './town.mjs';

const paint = { surface: 'plaster', rough: .72, bump: .35 }, wood = { surface: 'cedar', rough: .82 };
export const materials = {
  ground: { colour: 'e8dcc2', surface: 'earth', rough: .97 }, hills: { colour: '9a9a6c', surface: 'steppe', tile: 40, rough: 1 }, bank: { colour: 'a9a878', surface: 'steppe', tile: 3, rough: 1, grows: 1 }, walkway: { colour: 'e6d6b8', surface: 'earth', tile: 2.2, rough: .98, bump: 1.2 },
  granite: { colour: 'e4dccf', surface: 'limestone', rough: .9, bump: 1.1 }, granitewarm: { colour: 'e6d9c6', surface: 'limestone', rough: .9, bump: 1.1 }, granitegrey: { colour: 'c9c6be', surface: 'limestone', rough: .9, bump: 1.1 }, stone: { colour: 'dcd4c6', surface: 'limestone', rough: .88, bump: .9 }, joints: { colour: '7c7364', surface: 'plaster', rough: 1 }, limejoint: { colour: 'cfc6b4', surface: 'plaster', rough: 1, bump: 1.6 },
  wallstone: { colour: 'e2d8c8', surface: 'masonry', rough: .94, bump: 1.3 }, parapetfar: { colour: 'ddd4c4', surface: 'rubble', rough: .94 }, cliff: { colour: 'd8cfc0', surface: 'rock', tile: 4, rough: .95, bump: 1.3 },
  brick: { colour: 'ffffff', surface: 'brick', rough: .93, bump: 1.1 }, brickdark: { colour: '8f908c', surface: 'tile', rough: .93 }, brickfloor: { colour: 'c9c9c4', surface: 'tile', rough: .9, bump: .9 },
  rooftile: { colour: 'c4c6c8', surface: 'tile', rough: .74, bump: .8 }, lime: { colour: 'e6e0d2', surface: 'plaster', rough: .95, bump: 1.1 }, limewash: { colour: 'e2d4b4', surface: 'plaster', rough: .94, bump: .7 }, soffitdark: { colour: '4a4036', surface: 'plaster', rough: 1 },
  column: { colour: '7a3426', ...paint }, red: { colour: '8a3426', ...paint }, redbright: { colour: 'b2492e', ...paint }, green: { colour: '2f6250', ...paint }, jade: { colour: '4f8a70', ...paint }, blue: { colour: '33507e', ...paint }, ivory: { colour: 'e8dfc8', ...paint }, barge: { colour: '7c3226', ...paint }, rafter: { colour: '3a7560', ...paint },
  timber: { colour: 'b08a62', ...wood }, floorboard: { colour: 'a88058', ...wood, rough: .7 }, newwood: { colour: 'f2cc98', ...wood }, iron: { colour: '4a4440', surface: 'polished', rough: .6, metal: .5 },
  picture: { colour: 'ffffff', surface: 'plaster', rough: .74, bump: .3, picture: 'flat' },
  water: { colour: '3f6f72', surface: 'polished', rough: .07 }, pool: { colour: '3a5a50', surface: 'polished', rough: .06 },
  ...plants,
};

export function build(S) {
  const p = S.phase, land = new Land(p), stage = p === 'building' ? 'building' : 'done'; S.nav.bars ||= []; S.lamps = []; S.fires = []; S.nav.falls = [];
  land.draw(S); soil(S, land, [], []);
  waterGate(S, { stage }); if (S.has('water-pavilion')) waterPavilion(S); pavilion(S, { stage }); shields(S, land, { stage }); rocks(S, land); darkGate(S, land, { stage }); ramparts(S, land, { stage });
}
export const fine = () => () => 0;
