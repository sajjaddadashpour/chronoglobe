// Notre-Dame of Paris. Three times: 'choir' (19 May 1182: the choir in use, the nave rising), 'complete' (a June afternoon of 1258: the south front of the
// transept begun four months ago) and 'after' (today). Sources, labels and guesses: place.json.
import { materials as plants } from '../plants.mjs';
import { outward } from '../plain.mjs';
import { Land, PARVIS, YARD, soil } from './land.mjs';
import { CHAP, FL, FLOORPLAN, NAVE, choir, nave, roofs, spire, transept } from './church.mjs';
import { NORTH, SOUTH, end, front, oldEnd } from './front.mjs';
import { inscription, landing, lodge, rising, scaffold, yard } from './works.mjs';

outward();
const oak = { surface: 'cedar', rough: .84 }, stone = { surface: 'limestone', rough: .93, bump: 1.0 };
export const materials = {
  ground: { colour: 'e6dcc8', surface: 'earth', rough: .97 }, hills: { colour: '7f9358', surface: 'steppe', tile: 40, rough: 1 }, water: { colour: '4a6a62', surface: 'polished', rough: .06 },
  stone: { colour: 'eceae6', ...stone, ashlar: .34 }, smooth: { colour: 'efece6', ...stone }, web: { colour: 'efede8', ...stone, ashlar: .24 }, floor: { colour: 'd8ccb4', surface: 'ashlar', rough: .62, bump: .6 }, painted: { colour: 'ffffff', surface: 'plaster', rough: .74, bump: .35 },
  glass: { colour: 'ffffff', surface: 'polished', rough: .18, stained: .8, slim: true }, dark: { colour: '1c1a18', surface: 'plaster', rough: 1 }, lead: { colour: '8b9094', surface: 'polished', rough: .55, metal: .35 }, gold: { colour: 'd8a840', surface: 'polished', rough: .28, metal: 1 }, bronze: { colour: '6f5a34', surface: 'polished', rough: .45, metal: .8 },
  laid: { colour: 'f4f1ea', ...stone }, laidb: { colour: 'e9e4d8', ...stone }, laidc: { colour: 'faf4e6', ...stone }, newstone: { colour: 'fdf9ee', ...stone }, lime: { colour: 'ece6d8', surface: 'plaster', rough: .97, bump: 1.4 }, rubble: { colour: 'cfc4b0', surface: 'limestone', rough: 1 }, chips: { colour: 'efe6d2', surface: 'limestone', rough: 1 }, mortar: { colour: 'c9bfa8', surface: 'plaster', rough: .9, bump: 1.4 }, sand: { colour: 'd9bd8a', surface: 'earth', tile: 1.4, rough: 1 }, limestonedust: { colour: 'ece2cc', surface: 'plaster', rough: 1 }, screed: { colour: 'd8cfbd', surface: 'plaster', rough: .8 },
  oldoak: { colour: '8f8172', ...oak }, newoak: { colour: 'c2a27c', ...oak }, polewood: { colour: 'a68c6c', surface: 'cedar', rough: .95 }, barkoak: { colour: '8a7a68', surface: 'rock', tile: 1.2, rough: .98, bark: [.03, .012, .4, 0] }, hull: { colour: '6d5a48', ...oak }, rope: { colour: 'b09a70', surface: 'thatch', tile: .3, rough: 1 }, basket: { colour: 'b08c58', surface: 'thatch', tile: .6, rough: .95 }, sacking: { colour: 'bba887', surface: 'cloth', rough: .97 }, daub: { colour: 'd8c6a2', surface: 'plaster', tile: 2.2, rough: .98, bump: 1.6 }, batten: { colour: '7a6650', ...oak }, rooftile: { colour: 'e6c8b4', surface: 'rooftile', rough: .9 }, tubwater: { colour: '4a5652', surface: 'polished', rough: .08 },
  picture: { colour: 'ffffff', surface: 'plaster', rough: .8, bump: .3, picture: 'flat' }, carved: { colour: 'ffffff', surface: 'limestone', rough: .9, bump: .6, picture: 'carved' },
  oak: { colour: '9a7f60', ...oak }, iron: { colour: '3a3634', surface: 'polished', rough: .6, metal: .5 },
};
export function build(S) {
  const p = S.phase, old = p === 'choir', land = new Land(p); S.nav.bars ||= []; S.lamps = []; S.fires = []; land.draw(S);
  choir(S, { old, chapels: p === 'after' }); transept(S, { old, long: [!old, p === 'after'] }); const south = p === 'after' ? -CHAP : -20.7, north = old ? 20.7 : CHAP;
  if (!old) { nave(S, {}); front(S, { today: p === 'after' }); end(S, 1, { el: 'rose-north' }); spire(S, { first: p !== 'after' }); }
  if (p === 'after') end(S, -1, { el: 'rose-south', trumeau: 'bishop', open: [1.2, 1.2] }); else oldEnd(S, -1, { el: 'transept', open: [1.3, 1.3] });
  roofs(S, { x0: old ? 4 : -55, north, south });
  const P = FLOORPLAN(north, south); S.mesh('floor', 'floor').prism(P, -.6, FL); (S.nav.courts ||= []).push({ poly: P, z: FL });
  if (p === 'complete') { rising(S); scaffold(S); lodge(S); yard(S, land); landing(S, land); } else if (p === 'after') inscription(S, 'rose-south');
  soil(S, land, { bare: [[YARD, .95], [PARVIS, .97]] });
}
export const fine = () => () => 0;
