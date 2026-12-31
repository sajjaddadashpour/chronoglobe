// Notre-Dame of Paris. Three times: 'choir' (19 May 1182: the choir in use, the nave rising), 'complete' (a June afternoon of 1258: the south front of the
// transept begun four months ago) and 'after' (today). Sources, labels and guesses: place.json.
import { modern, whole } from './when.mjs';
import { burning, materials as fires, quay } from './burning.mjs';
import { materials as plants } from '../plants.mjs';
import { outward } from '../plain.mjs';
import { Land, PARVIS, YARD, soil } from './land.mjs';
import { CHAP, FL, FLOORPLAN, NAVE, choir, nave, roofs, spire, transept } from './church.mjs';
import { NORTH, SOUTH, end, front, oldEnd } from './front.mjs';
import { materials as townstuff, town } from './town.mjs';
import { materials as goods, market } from './market.mjs';
import { across } from './afar.mjs';
import { first } from './first.mjs';
import { life, materials as living, smoke } from './life.mjs';
import { materials as yards, leaving, quarter } from './quarter.mjs';
import { interior, materials as inside } from './interior.mjs';
import { materials as green, trees } from './trees.mjs';
import { inscription, landing, lodge, rising, scaffold, yard } from './works.mjs';
import { atelier } from './atelier.mjs';
import { dock } from './dock.mjs';
import { materials as underfoot, paving, yardGround } from './ground.mjs';

outward();
const oak = { surface: 'cedar', rough: .84 }, stone = { surface: 'limestone', rough: .93, bump: 1.0 };
export const materials = {
  ...townstuff, ...goods, ...green, ...inside, ...living, ...yards, ...underfoot, ...fires,
  ground: { colour: 'd6d3cc', surface: 'earth', rough: .97 }, hills: { colour: '7f9358', surface: 'steppe', tile: 40, rough: 1 }, water: { colour: '4a6a62', surface: 'polished', rough: .06 },
  stone: { colour: 'eceae6', ...stone, ashlar: .34 }, smooth: { colour: 'efece6', ...stone }, web: { colour: 'efede8', ...stone, ashlar: .24 }, floor: { colour: 'd8ccb4', surface: 'ashlar', rough: .62, bump: .6 }, painted: { colour: 'ffffff', surface: 'plaster', rough: .74, bump: .35 },
  glass: { colour: 'ffffff', surface: 'polished', rough: .18, stained: .8, slim: true }, dark: { colour: '1c1a18', surface: 'plaster', rough: 1 }, lead: { colour: '8b9094', surface: 'polished', rough: .55, metal: .35 }, gold: { colour: 'd8a840', surface: 'polished', rough: .28, metal: 1 }, bronze: { colour: '6f5a34', surface: 'polished', rough: .45, metal: .8 },
  laid: { colour: 'f4f1ea', ...stone }, laidb: { colour: 'e9e4d8', ...stone }, laidc: { colour: 'faf4e6', ...stone }, newstone: { colour: 'fdf9ee', ...stone }, freshstone: { colour: 'fdf9ee', surface: 'limestone', rough: .92, bump: .5, bare: 1 }, crock: { colour: 'a86a48', surface: 'plaster', rough: .72, bump: .8 }, lime: { colour: 'ece6d8', surface: 'plaster', rough: .97, bump: 1.4 }, rubble: { colour: 'cfc4b0', surface: 'limestone', rough: 1 }, chips: { colour: 'efe6d2', surface: 'limestone', rough: 1 }, mortar: { colour: 'c9bfa8', surface: 'plaster', rough: .9, bump: 1.4 }, sand: { colour: 'd9bd8a', surface: 'earth', tile: 1.4, rough: 1 }, limestonedust: { colour: 'ece2cc', surface: 'plaster', rough: 1 }, screed: { colour: 'd8cfbd', surface: 'plaster', rough: .8 },
  oldoak: { colour: '8d8a86', ...oak }, newoak: { colour: 'bdb09c', ...oak }, polewood: { colour: 'a49c90', surface: 'cedar', rough: .95 }, barkoak: { colour: '85807a', surface: 'rock', tile: 1.2, rough: .98, bark: [.03, .012, .4, 0] }, hull: { colour: '66605a', ...oak }, rope: { colour: 'b09a70', surface: 'thatch', tile: .3, rough: 1 }, basket: { colour: 'b08c58', surface: 'thatch', tile: .6, rough: .95 }, sacking: { colour: 'bba887', surface: 'cloth', rough: .97 }, daub: { colour: 'e6dfd0', surface: 'plaster', tile: 2.2, rough: .98, bump: 1.6 }, batten: { colour: '78736c', ...oak }, rooftile: { colour: 'c9c4bc', surface: 'rooftile', rough: .9 }, tubwater: { colour: '4a5652', surface: 'polished', rough: .08 },
  picture: { colour: 'ffffff', surface: 'plaster', rough: .8, bump: .3, picture: 'flat' }, carved: { colour: 'ffffff', surface: 'limestone', rough: .9, bump: .6, picture: 'carved' },
  citywall: { colour: 'd9d0bf', surface: 'masonry', rough: .97 }, oak: { colour: '958d82', ...oak }, iron: { colour: '3a3634', surface: 'polished', rough: .6, metal: .5 },
};
// today the figures of the doors are bare stone, and the land is a paved city
const paved = { painted: { colour: 'e6dfd0', surface: 'limestone', rough: .92, bump: .5, bare: 1 }, ground: { colour: 'aaa7a0', surface: 'plaster', rough: .95 }, hills: { colour: '9a9890', surface: 'plaster', tile: 40, rough: 1 } };
export const added = { after: paved, fire: { ...paved, glass: { colour: 'ffb070', surface: 'polished', rough: .3, stained: .9, slim: true } } };
export function build(S) {
  const p = S.phase, old = p === 'choir', land = new Land(p); S.nav.bars ||= []; S.lamps = []; S.fires = []; land.draw(S); if (p === 'complete' || p === 'mother') paving(S, land);
  choir(S, { old, chapels: whole(p) }); transept(S, { old, long: [!old, whole(p)] }); const south = whole(p) ? -CHAP : -20.7, north = old ? 20.7 : CHAP;
  if (!old) { nave(S, {}); front(S, { today: modern(p) }); end(S, 1, { el: 'rose-north', open: [0, 1.35] }); for (const s of [-1, 1]) S.solid(-53.4, -52.2, s > 0 ? 20 : -25.4, s > 0 ? 25.4 : -20, -1, 12); if (p !== 'fire') spire(S, { first: p !== 'after' }); }
  if (whole(p)) end(S, -1, { el: 'rose-south', trumeau: 'bishop', open: [1.2, 1.2] }); else oldEnd(S, -1, { el: 'transept', open: [1.3, 1.3] });
  if (p === 'fire') { burning(S, land); S.nav.bars.push({ l: [-64.6, -21, -64.6, 21, .5], z: -1, h: 6 }, { l: [-6, CHAP - .5, 6, CHAP - .5, .5], z: -1, h: 6 }, { l: [-6, -CHAP + .5, 6, -CHAP + .5, .5], z: -1, h: 6 }); } else roofs(S, { x0: old ? 4 : -55, north, south });
  const P = FLOORPLAN(north, south).map(([x, y]) => old ? [Math.max(x, -7.3), y] : [x, y]).filter((q, i, L) => !i || Math.hypot(q[0] - L[i - 1][0], q[1] - L[i - 1][1]) > .01); S.mesh('floor', 'floor').prism(P, -.6, FL); (S.nav.courts ||= []).push({ poly: P, z: FL });
  if (old) { const Q = [[-51, -19.5], [-7.3, -19.5], [-7.3, 19.5], [-51, 19.5]]; S.mesh('floor', 'limestonedust').prism(Q, -.6, FL - .12); S.nav.courts.push({ poly: Q, z: FL - .12 }); }
  if (p === 'complete') { rising(S); scaffold(S); lodge(S); atelier(S); yard(S, land); yardGround(S, land); landing(S, land); dock(S, land); market(S, land); } else if (whole(p)) { inscription(S, 'rose-south'); if (p === 'mother') market(S, land); }
  interior(S);
  if (old) first(S, land);
  const T = town(S, land); if (p === 'complete' || p === 'mother') quarter(S, land); else if (old) leaving(S, land); across(S, land); if (modern(p)) quay(S); trees(S, land, T); life(S, land); smoke(S, T.houses, land);
  soil(S, land, { bare: [[YARD, .95], [PARVIS, .97], ...T.houses.filter(h => h.B.some(([x, y]) => x > -160 && x < 110 && y > -100 && y < 80)).map(h => [h.B, 1])] });
}
export const fine = () => () => 0;
