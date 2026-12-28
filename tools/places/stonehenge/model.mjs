// Stonehenge and the village of its builders, about 2500 BCE. Four times: 'before' (about 2900 BCE, ditch, bank and graves), 'village'
// (Durrington Walls, 2.8 km to the north-east, on a midwinter morning), 'complete' (the finished stones the same evening) and 'after' (today).
// The village has a plan of its own, with its own zero. Sources, labels and guesses are in place.json.
import { random } from '../lib.mjs';
import { henge, works } from './circle.mjs';
import { avon, bed, Land, river, trees } from './land.mjs';
import { life } from './life.mjs';
import { PLACES, shape, village } from './village.mjs';

export const materials = {
  ground: { colour: 'ffffff', surface: 'earth', rough: .97 },
  sarsen: { colour: 'fffaf0', surface: 'sarsen', rough: .9 }, sarsenwild: { colour: 'e9e2d6', surface: 'sarsen', rough: .93, bump: 1.4 }, sarsenrough: { colour: 'f4efe6', surface: 'fieldsarsen', rough: .95, bump: 1.3 }, bluestone: { colour: 'ffffff', surface: 'bluestone', rough: .82 }, altarstone: { colour: 'b9c4a4', surface: 'sarsen', tile: 1.7, rough: .85, bump: .7 },
  chalk: { colour: 'ffffff', surface: 'chalkfloor', rough: .96, bump: 1.6 }, chalkworn: { colour: 'b9b39a', surface: 'chalkfloor', rough: .97, bump: 1.4 }, chalkbank: { colour: 'cfc7ae', surface: 'chalkfloor', tile: 2.2, rough: .97, bump: 1.6 }, chalkfloor: { colour: 'f2ebdc', surface: 'chalkfloor', rough: .92 },
  ditchgrass: { colour: 'e6e0b4', surface: 'turf', rough: .97 },
  daub: { colour: 'ffffff', surface: 'daub', rough: .95, bump: 1.2 }, thatch: { colour: 'fff4de', surface: 'thatch', rough: .95, bump: 1.4, strands: { n: 210, long: .34, wide: .011, lift: .10, stray: .10, tone: [.45, 1.25], blunt: true, down: true } }, wattle: { colour: 'ffffff', surface: 'wattle', rough: .9, bump: 1.4 }, hazel: { colour: 'b9a184', surface: 'bark', tile: .45, rough: .92, bump: .8 }, timber: { colour: 'e8d8c2', surface: 'oak', wood: [.09, .3, .45, .0032], rough: .85 }, oakend: { colour: 'fff0dc', surface: 'oak', wood: [.012, .15, .3, .0034], tile: .9, rough: .85 }, barkpost: { colour: 'fff6ea', surface: 'bark', rough: .95, bump: 1.6 }, bark: { colour: 'c9c2b4', surface: 'bark', rough: .95 },
  flint: { colour: 'ffffff', surface: 'flint', rough: .8, bump: 1.3 }, flintdark: { colour: '4a4a4c', surface: 'sarsen', tile: .5, rough: .38 }, flintpale: { colour: 'f2ecdd', surface: 'chalkfloor', tile: .8, rough: .85 }, flintbrown: { colour: '8d7f6c', surface: 'sarsen', tile: .5, rough: .6 }, earth: { colour: '9a8a78', surface: 'earth', tile: 1.8, rough: 1, bump: 1.4 }, fieldstone: { colour: 'e4d8cc', surface: 'flint', tile: .9, rough: .85 }, ash: { colour: '8b857d', surface: 'earth', tile: .9, rough: 1 }, scorched: { colour: '3a332d', surface: 'earth', tile: 1.3, rough: 1 }, roast: { colour: 'ffffff', surface: 'cloth', rough: .42, dyed: true }, charred: { colour: '2c241e', surface: 'bark', tile: .5, rough: .95 },
  pottery: { colour: '9c7452', surface: 'daub', tile: .6, rough: .93, bump: .9 }, potdark: { colour: '574a3e', surface: 'daub', tile: .6, rough: .9, bump: .9 }, potpale: { colour: 'b8926a', surface: 'daub', tile: .7, rough: .94, bump: .9 }, basket: { colour: 'd8b98a', surface: 'wattle', tile: .22, rough: .9 }, nuts: { colour: '8a5a34', surface: 'flint', tile: .16, rough: .7 }, bone: { colour: 'e8dcc0', surface: 'cloth', rough: .6 }, leather: { colour: '9c6b44', surface: 'hide', rough: .8 }, fur: { colour: '7d6148', surface: 'hide', tile: .5, rough: .95, bump: 1.4 }, rope: { colour: 'b39c74', surface: 'thatch', tile: .2, rough: .95 },
  water: { colour: '4d6358', surface: 'cloth', rough: .06 }, person: { colour: 'ffffff', surface: 'cloth', rough: .9 }, hide: { colour: 'ffffff', surface: 'hide', rough: .85 }, ember: { colour: 'ffa030', surface: 'cloth', rough: 1, glow: 16 }, flame: { colour: 'ffb060', surface: 'cloth', rough: 1, glow: 3 },
};

export function build(S) {
  if (S.phase === 'village') {
    const L = new Land('village'); shape(L); L.edit(1600, bed); L.draw(S, 'valley'); avon(S, L); village(S, L);
    const rnd = random(12), list = []; river.forEach(([x, y], i) => { for (const s of [-1, 1]) for (let k = 0; k < 2; k++) if (rnd() < .5) { const b = river[Math.min(river.length - 1, i + 1)], a = river[Math.max(0, i - 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]), o = s * (11 + rnd() * 22); const X = x - (b[1] - a[1]) / l * o, Y = y + (b[0] - a[0]) / l * o; if (Math.hypot(X - 131, Y + 110) > 24) list.push([X, Y, .8 + .4 * rnd()]); } });
    for (let i = 0; i < 900 && list.length < 520; i++) { const a = rnd() * 6.283, r = 240 + 1100 * rnd() ** 1.4, cx = Math.cos(a) * r, cy = Math.sin(a) * r, n = 1 + Math.floor(rnd() * 6); for (let k = 0; k < n; k++) list.push([cx + (rnd() - .5) * 34, cy + (rnd() - .5) * 34, .7 + .6 * rnd()]); }
    trees(S, 'trees', L, list.filter(([x, y]) => !PLACES.some(q => Math.hypot(q[0] - x, q[1] - y) < 8))); life(S, L); return;
  }
  const L = new Land('circle'); L.edit(70, works(S.phase)); L.draw(S, 'down'); henge(S, L, S.phase);
  if (S.phase !== 'after') { const rnd = random(29), list = []; for (let i = 0; i < 90; i++) { const a = rnd() * 6.283, r = 420 + 1500 * rnd(), cx = Math.cos(a) * r, cy = Math.sin(a) * r, az = (Math.atan2(cx, cy) * 57.3 + 360) % 360; if (Math.abs(az - 229) < 7 || Math.abs(az - 50) < 8) continue; for (let k = 0; k < 1 + 7 * rnd(); k++) list.push([cx + (rnd() - .5) * 60, cy + (rnd() - .5) * 60, .7 + .5 * rnd()]); } trees(S, 'scrub', L, list); }
  life(S, L);
}
