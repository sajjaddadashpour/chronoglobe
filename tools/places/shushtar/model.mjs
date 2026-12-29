// Shushtar in Khuzestan: how a river was split, lifted and led under a town. Sources, labels and guesses are in place.json.
import { random } from '../lib.mjs';
import { chart } from '../nature.mjs';
import { materials as green, planting } from '../plants.mjs';
import { CANALS, dig, falls, footing, gorge, MILLS, RIM } from './gorge.mjs';
import { axis, curve, DARIUN, GARGAR, HEAD, KARUN, karunLevel, DAR, Land, natural, noise, rivers, stream, TAIL, toEdge, toLine } from './land.mjs';

export const materials = {
  ground: { colour: 'ffffff', surface: 'earth', rough: .97 }, crust: { colour: 'e2d3bf', surface: 'earth', rough: .97 }, cliff: { colour: 'd9d2cc', surface: 'rock', rough: .93, bump: 1.4 }, wetrock: { colour: '9c9388', surface: 'rock', rough: .8, bump: 1.4 },
  rubble: { colour: 'ffe6c4', surface: 'rubble', rough: .93, bump: 1.1 }, ashlar: { colour: 'f8dfb8', surface: 'ashlar', rough: .9 }, sand: { colour: 'f4e6d2', surface: 'sandstone', rough: .9 }, stone: { colour: 'b8ae9e', surface: 'sandstone', rough: .85 }, paving: { colour: 'fff0dc', surface: 'cobbles', rough: .9 },
  brick: { colour: 'f6e6d2', surface: 'brick', rough: .92 }, brickhouse: { colour: 'fff2de', surface: 'brick', rough: .93 }, plaster: { colour: 'f6e8d2', surface: 'plaster', rough: .95 }, timber: { colour: 'd8c0a0', surface: 'timber', rough: .85 }, sack: { colour: 'c9b48e', surface: 'cloth', rough: .95 },
  water: { colour: '4f7a70', surface: 'cloth', rough: .06 }, sea: { colour: '4f7a70', surface: 'cloth', rough: .06 }, person: { colour: 'ffffff', surface: 'cloth', rough: .9 },
  frond: green.frond, bark: { colour: 'c9b8a0', surface: 'palmbark', rough: .95, bump: 1.4 }, glossy: green.glossy, scarlet: green.scarlet, fruitleaf: green.fruitleaf, leaf: green.leaf,
};

export function build(S) {
  const xs = axis(-86, 66, 1.25, 26, 1500), ys = axis(-236, -40, 1.25, 26, 1500), wild = (x, y) => rivers(natural(x, y), x, y, S.phase), L = new Land(xs, ys, (x, y) => dig(wild(x, y), x, y)); L.wild = wild;
  gorge(S, L, 1882); L.draw(S, 'land', footing); S.nav.cascades = falls.map(f => [f.x, f.y, f.z, f.to, f.dir, f.w, f.v].map(v => Math.round(v * 1000) / 1000));
  stream(S, 'river', KARUN.map(([x, y, w]) => [x, y, w + 8, karunLevel(x)]), { scale: .4 }); stream(S, 'gargar', GARGAR.map(([x, y, w]) => [x, y, w + 2, HEAD]), { scale: .5 }); stream(S, 'gargar', TAIL.filter(p => p[1] < -345).map(([x, y, w]) => [x, y, w + 2, .02]), { scale: .5 }); stream(S, 'dariun', DARIUN.map(([x, y, w]) => [x, y, w + 1, DAR]), { scale: .5 });
  const rnd = random(5), P = planting(S, rnd, L.at); for (const [x, y, s] of [[36, -87, 1.1], [44, -103, 1.2], [46, -124, 1.0], [41, -138, 1.15], [33, -176, 1.0], [-34, -96, 1.1], [-52, -140, 1.0], [-36, -163, 1.15], [-48, -168, .95], [-24, -182, 1.0], [-32, -76, 1.0], [35, -78, 1.0]]) P.wild('palms', 'palm', x, y, s);
  for (let i = 0; i < 700; i++) { const a = rnd() * 6.283, r = 60 + 700 * rnd() ** 1.3, x = -10 + Math.cos(a) * r, y = -130 + Math.sin(a) * r, e = toEdge(RIM, x, y); if (e > -3 || Math.abs(x) > 900) continue; const g = toLine(GARGAR, x, y), t = toLine(TAIL, x, y); if (g.d < g.v[0] + 3 || t.d < t.v[0] + 3 || toLine(KARUN, x, y).d < 100) continue; if (S.nav.posts.some(p => Math.hypot(p.c[0] - x, p.c[1] - y) < p.c[2] + 2.2)) continue; if (rnd() < .5 || g.d < 60 || t.d < 60) P.wild('palms', 'palm', x, y, .8 + .5 * rnd()); }
  for (const [x, y, k] of [[-46, -160, 'pomegranate'], [38, -90, 'fig'], [47, -140, 'fig'], [-54, -118, 'fig'], [-26, -70, 'pomegranate']]) P.wild('palms', k, x, y, .8);
  S.nature = chart([-100, -260, 80, -30], .5, (x, y) => { const z = L.at(x, y), e = toEdge(RIM, x, y); if (z < .1) return [1, 1, 0, 0]; const on = footing(x, y, z) > z + .3 || MILLS.some(([a, b, , r, w, d]) => { const c = Math.cos(r), k = Math.sin(r), u = (x - a) * c + (y - b) * k, v = -(x - a) * k + (y - b) * c; return Math.abs(u) < w / 2 + .1 && v > -d / 2 - .3 && v < d / 2 + .1; }), n = .5 + .5 * noise(x / 3, y / 3, 1); if (e > 0) { let w = 9; for (const P of Object.values(CANALS)) { const q = toLine(P, x, y); w = Math.min(w, q.d - q.v[0]); } const near = Math.exp(-Math.max(0, w - .3) / .9), m = .5 + .5 * noise(x / 6, y / 6, 4), lush = on ? 0 : Math.min(1, near * (.55 + .7 * m) + .75 * Math.max(0, n * m - .30)); return [on ? .9 : Math.max(.04, .62 - 1.0 * lush), .10 + .62 * near * near, lush, .1]; }return [.45 + .4 * n, .55, on ? 0 : .5 * n * n, .1]; });
  void curve;
}
