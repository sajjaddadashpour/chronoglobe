// Chang'an, the Tang capital. Four times: 'before' (582, the city is laid out on fields), 'complete' (677, noon in the West Market),
// 'temple' (678, dusk in the ward north of it, where Peroz had asked for a temple) and 'end' (904, the city is taken apart for its timber).
// Sources, labels and guesses are in place.json.
import { random } from '../lib.mjs';
import { chart } from '../nature.mjs';
import { materials as plants, planting } from '../plants.mjs';
import { Land, WALL } from './land.mjs';
import { life } from './life.mjs';
import { market, marketWall, rows, TOWER } from './market.mjs';
import { ending, FIRST, founding } from './times.mjs';
import { mix, noise } from './timber.mjs';
import { ward } from './ward.mjs';
import { yards } from './market.mjs';

const wood = { surface: 'cedar', rough: .8, wood: [.05, .1, .35, .003] }, paint = { surface: 'lacquer', rough: .72, bump: .7 }, wash = { surface: 'plaster', rough: .94, bump: .8 }, silk = { surface: 'silk', rough: .42, tile: .6 }, cloth = { surface: 'cloth', rough: .92, thin: 1 }, gem = { surface: 'polished', rough: .12 };
export const materials = {
  ground: { colour: 'e8dcc4', surface: 'earth', rough: .97 }, hills: { colour: '7f8a68', surface: 'steppe', tile: 40, rough: 1 }, street: { colour: 'f2e6d2', surface: 'earth', tile: 2.4, rough: .97, bump: 1.3 }, hardearth: { colour: 'c4b69c', surface: 'earth', tile: 1.7, rough: .95, bump: .8 }, track: { colour: 'b9ab96', surface: 'earth', tile: 1.1, rough: .9 }, lot: { colour: 'c9bda6', surface: 'earth', rough: .98, bump: 1.2 }, rammed: { colour: 'f4ead8', surface: 'mudbrick', rough: .97, bump: 1.3 }, mud: { colour: '6e5a42', surface: 'earth', rough: .55 }, mudwall: { colour: 'c9a878', surface: 'plaster', rough: .97, bump: 1.7 },
  brick: { colour: 'e2e0da', surface: 'ashlar', rough: .92, bump: 1.1 }, floorbrick: { colour: 'e4e0d6', surface: 'masonry', rough: .9 }, whitestone: { colour: 'e6e2d8', surface: 'limestone', tile: 1.2, rough: .8, bump: .7 }, bridgestone: { colour: 'c4beb0', surface: 'limestone', tile: 1.3, rough: .7, bump: 1.4 }, rooftile: { colour: 'c6c8c8', surface: 'rooftile', rough: .8 }, ridgetile: { colour: 'a9acae', surface: 'rooftile', tile: 1.1, rough: .78 },
  limewash: { colour: 'fbfaf4', ...wash }, ochrewash: { colour: 'e6cfa4', ...wash }, timber: { colour: 'b3a48e', ...wood }, oldwood: { colour: '857566', ...wood, wood: [.05, .5, .35, .003] }, newwood: { colour: 'f0dcae', ...wood, wood: [.09, 0, .5, .003] }, plank: { colour: '9a8b76', ...wood, wood: [.09, .7, .4, .003], rough: .9 }, ochrewood: { colour: 'c08a52', ...wood }, vermilion: { colour: 'b4452e', ...paint }, greenpaint: { colour: '5a8468', ...paint }, lacquerdark: { colour: '4a2a22', ...paint, rough: .4 }, lacquer: { colour: '9c3226', ...paint, rough: .42 }, ink: { colour: '1c1a1a', surface: 'plaster', rough: .8 }, gilt: { colour: 'd9ae52', surface: 'polished', rough: .36, metal: .85 },
  bronze: { colour: 'a8803e', surface: 'polished', rough: .38, metal: .85 }, silver: { colour: 'd8d8d4', surface: 'polished', rough: .28, metal: .9 }, iron: { colour: '4a4440', surface: 'polished', rough: .58, metal: .6 }, hidedrum: { colour: 'd8bf94', surface: 'plaster', tile: 1.6, rough: .75, bump: .4 }, leather: { colour: '7a4428', surface: 'plaster', tile: 1.1, rough: .6, bump: .5 },
  silkred: { colour: 'b5342c', ...silk }, silkgold: { colour: 'dca33a', ...silk }, silkgreen: { colour: '4c8462', ...silk }, silkblue: { colour: '35598c', ...silk }, silkcream: { colour: 'efe4c6', ...silk }, clothblue: { colour: '4a6a94', ...cloth }, clothcream: { colour: 'e8dcc0', ...cloth }, clothochre: { colour: 'c98f3f', ...cloth }, clothred: { colour: 'a5402f', ...cloth }, clothgreen: { colour: '66805a', ...cloth }, awning: { colour: 'e8dcc0', ...cloth }, tentcloth: { colour: 'cdbb98', ...cloth },
  sack: { colour: 'c7ae84', surface: 'cloth', rough: .95 }, rope: { colour: 'a88f66', surface: 'cloth', tile: .2, rough: .95 }, reedmat: { colour: 'cbb176', surface: 'cloth', tile: .5, rough: .92, bump: 1.8 }, basketry: { colour: 'c0965a', surface: 'cloth', tile: .3, rough: .92, bump: 2 }, straw: { colour: 'd2b368', surface: 'cloth', tile: .4, rough: .95, bump: 2.2 }, thatch: { colour: 'a68f62', surface: 'cloth', tile: .7, rough: .97, bump: 2.4 }, paper: { colour: 'f0ead6', surface: 'plaster', tile: 1, rough: .85, bump: .2 }, paperyellow: { colour: 'dfc078', surface: 'plaster', tile: 1, rough: .85, bump: .2 },
  clay: { colour: 'c08a5e', surface: 'plaster', tile: .9, rough: .86, bump: .5 }, greyclay: { colour: '84827c', surface: 'plaster', tile: .9, rough: .8, bump: .5 }, greenglaze: { colour: '6f9464', ...gem, rough: .2 }, whiteglaze: { colour: 'ece6d6', ...gem, rough: .22 }, ovenclay: { colour: 'a87a54', surface: 'plaster', rough: .97, bump: 1.8 }, ash: { colour: 'b8b2a8', surface: 'earth', tile: .6, rough: 1 },
  bread: { colour: 'd8a055', surface: 'plaster', tile: .4, rough: .9 }, pepper: { colour: '3a2c24', surface: 'earth', tile: .3, rough: .9 }, saffron: { colour: 'c9571f', surface: 'earth', tile: .3, rough: .95 }, cumin: { colour: 'a8875a', surface: 'earth', tile: .3, rough: .95 }, date: { colour: '6b3320', surface: 'plaster', tile: .3, rough: .5 }, ginger: { colour: 'dcbc84', surface: 'earth', tile: .4, rough: .9 }, herb: { colour: '7a8a56', surface: 'cloth', tile: .3, rough: .9 }, leafgreen: { colour: '6d9148', surface: 'cloth', tile: .3, rough: .8 }, millet: { colour: 'c2a45a', surface: 'cloth', tile: .4, rough: .9 }, bone: { colour: 'ecdfc0', surface: 'polished', rough: .45 },
  gemred: { colour: 'a8202a', ...gem }, gemblue: { colour: '2c58b0', ...gem }, crystal: { colour: 'eef2f2', ...gem, rough: .06 }, amethyst: { colour: '7a4aa0', ...gem }, amber: { colour: 'c96f1e', ...gem }, pearl: { colour: 'f0e8dc', ...gem, rough: .3 },
  shade: { colour: '2a211b', surface: 'plaster', rough: 1 }, ember: { colour: 'ff7a30', surface: 'earth', rough: 1, glow: 1.2 }, water: { colour: '4a6660', surface: 'polished', rough: .06 },
  lampflame: { colour: 'ffc070', surface: 'polished', rough: 1, glow: 3 }, flame: { colour: 'ffb060', surface: 'polished', rough: 1, glow: 3 }, person: { colour: 'ffffff', surface: 'cloth', rough: .9 }, hide: { colour: 'ffffff', surface: 'cloth', rough: .85 },
  ...plants,
};

export function build(S) {
  const p = S.phase, out = [WALL[0], WALL[1], WALL[2], WALL[3]], land = new Land(p === 'before' ? [] : p === 'temple' ? [out, [-1570, 1262, 344, 473], [-668, 360, 473, 1312]] : [out]), P = planting(S, random(33), () => 0);
  S.nav.bars ||= []; S.lamps = []; S.fires = []; land.draw(S); S.nature = p === 'before' ? chart([-300, 340, 100, 640], 1, meadow) : chart([-700, -1100, 700, 1100], 100, () => [1, 0, 0, 0]);
  if (p === 'before') founding(S, P);
  if (p === 'complete') { market(S); trees(S, P); }
  if (p === 'temple') { marketWall(S); S.mesh('market-far', 'lot').box(...out, -.4, 0); rows(S, { skip: [[-618, 309, -687, 60]] }); yards(S, { el: 'market-far', skip: [[-618, 309, -687, 60]] }); ward(S, P); }
  if (p === 'end') { ending(S); trees(S, P); }
  life(S);
}
// 582: which ground is trodden, damp or grown. A cart road, the line of the ward's street, the yard round the new wall and the well.
const meadow = (x, y) => {
  const n = noise(x / 7, y / 7, 3) * .5 + noise(x / 2.3, y / 2.3, 5) * .3, band = (v, a, b, soft) => Math.max(0, Math.min(1, (Math.min(v - a, b - v) + soft) / (2 * soft))), W = FIRST.well, w = Math.hypot(x - W[0], y - W[1]);
  const road = band(y + 1.2 * n, 443, 456, 1.6), street = .75 * band(x + 1.5 * n, -161, -147, 2.5) * band(y, 452, 640, 3), yard = band(y + 2 * n, 463, 490, 3) * band(x + 2 * n, -186, -70, 5) * (.72 + .3 * n), lane = .8 * band(y - 1.4 * n, 528, 535, 1.5) * band(x, -160, 100, 3), well = Math.max(0, Math.min(1, (8 + 2 * n - w) / 4)), trail = .8 * band(y - (456 + (x + 140) * .98) + 2 * n, -1.2, 1.2, 1.2) * band(x, -140, -90, 2);
  const bare = Math.max(road, street, yard, lane, well, trail, .03 + .42 * n); return [Math.max(0, Math.min(1, bare)), .10 + .32 * Math.max(0, 1 - w / 4.5), mix(.5 + .5 * n, .05, Math.min(1, bare)), 0];
};
function trees(S, P) { const r = random(9); for (const [x, y, k, s] of [[-31.5, -13.2, 'plane', 1.1], [-31, -30.5, 'plane', 1.2], [-11.5, -30, 'almond', 1.1], [40.5, 38.5 - 7, 'plane', 1.0], [18.4, 35.6, 'pomegranate', 1.1], [39.6, 18.4, 'plane', 1.1]]) P.wild('trees', k, x, y, s); for (let i = 0; i < 260; i++) { const x = -600 + 890 * r(), y = -670 + 1000 * r(); if ([-309, 0].some(v => Math.abs(x - v) < 17) || [-344, 0].some(v => Math.abs(y - v) < 17) || (Math.abs(x - 28) < 26 && Math.abs(y - 28) < 22) || (Math.abs(x - TOWER.x) < 18 && y < 0 && y > -56)) continue; P.wild('trees', ['plane', 'plane', 'pine', 'almond'][i % 4], x, y, .8 + .5 * r(), false); } }
// How finely light is stored for each part, in metres a point; 0 for the grid alone (fine.py). Copies share one shape and take the grid.
const FINE = { before: { 'first-wall': .16 }, complete: { 'drum-tower': .18, office: .28, inn: .24, 'silk-shop': .11, jeweller: .11, food: .12, 'bone-workshop': .11, bridge: .08, 'market-wall': 0, ditches: .5 }, temple: { temple: .12, 'temple-court': .2, 'ward-gate': .14, 'temple-inside': .08, 'ward-wall': .5 }, end: { 'drum-tower': .2, bridge: .08 } };
export const fine = phase => (el, mat, copies) => copies || /water|flame|ember|gem|crystal|pearl|street|lot|track/.test(mat) ? 0 : FINE[phase]?.[el] || 0;
