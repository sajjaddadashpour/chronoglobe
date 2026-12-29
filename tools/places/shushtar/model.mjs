// Shushtar in Khuzestan: how a river was split, lifted and led under a town. Sources, labels and guesses are in place.json.
import { Geo, random } from '../lib.mjs';
import { chart } from '../nature.mjs';
import { materials as green, planting } from '../plants.mjs';
import { CANALS, dig, falls, footing, gorge, MILLS, RIM } from './gorge.mjs';
import { bridge, camp, carry, flood, on } from './bridge.mjs';
import { castle, city, houses, CREST, DAM, LANES, site, SMALL, TOP } from './city.mjs';
import { builders, millers, townsfolk } from './life.mjs';
import { axis, curve, DARIUN, GARGAR, HEAD, KARUN, karunLevel, DAR, Land, natural, noise, rivers, stream, TAIL, toEdge, toLine } from './land.mjs';

export const apart = [[["person", "bark", "leaf", "frond", "fruitleaf", "glossy"], ["mudbrick", "ashlar", "rubble", "brickhouse", "plasterwall", "timber"]]]; // for overlaps.mjs: nobody stands, and no tree grows, inside a wall
export const materials = {
  ground: { colour: 'ffffff', surface: 'earth', rough: .97 }, crust: { colour: 'e2d3bf', surface: 'earth', rough: .97 }, cliff: { colour: 'd9d2cc', surface: 'rock', rough: .93, bump: 1.4 }, wetrock: { colour: '9c9388', surface: 'rock', rough: .8, bump: 1.4 },
  rubble: { colour: 'ffe6c4', surface: 'rubble', rough: .93, bump: 1.1 }, ashlar: { colour: 'eee2cc', surface: 'ashlar', rough: .9 }, sand: { colour: 'f4e6d2', surface: 'sandstone', rough: .9 }, stone: { colour: 'b8ae9e', surface: 'sandstone', rough: .85 }, paving: { colour: 'fff0dc', surface: 'cobbles', rough: .9 },
  brick: { colour: 'f6e6d2', surface: 'brick', rough: .92 }, mudbrick: { colour: 'dccfbc', surface: 'mudbrick', rough: .96, bump: 1.1 }, plasterwall: { colour: 'e2d6c2', surface: 'plaster', rough: .96 }, brickhouse: { colour: 'fff2de', surface: 'brick', rough: .93 }, plaster: { colour: 'f6e8d2', surface: 'plaster', rough: .95 }, timber: { colour: 'd8c0a0', surface: 'timber', rough: .85 }, sack: { colour: 'c9b48e', surface: 'cloth', rough: .95 },
  earthwork: { colour: 'd8c4a8', surface: 'earth', rough: .97 }, lead: { colour: '8a8c92', surface: 'plaster', rough: .5 }, iron: { colour: '5a4a40', surface: 'plaster', rough: .6, metal: 1 }, rope: { colour: 'a08a62', surface: 'cloth', rough: .95 }, tent: { colour: '8a7a66', surface: 'cloth', rough: .95 }, tentdark: { colour: '54483e', surface: 'cloth', rough: .95 },
  charred: { colour: '3a322c', surface: 'timber', rough: .95 }, ember: { colour: 'ffa030', surface: 'cloth', rough: 1, glow: 16 }, flame: { colour: 'ffb060', surface: 'cloth', rough: 1, glow: 3 }, ash: { colour: 'c9c2b8', surface: 'earth', rough: 1 },
  water: { colour: '4f7a70', surface: 'cloth', rough: .06 }, sea: { colour: '4f7a70', surface: 'cloth', rough: .06 }, hide: { colour: 'ffffff', surface: 'cloth', rough: .92 }, person: { colour: 'ffffff', surface: 'cloth', rough: .9 },
  frond: green.frond, bark: { colour: 'c9b8a0', surface: 'palmbark', rough: .95, bump: 1.4 }, glossy: green.glossy, scarlet: green.scarlet, fruitleaf: green.fruitleaf, leaf: green.leaf,
};

// A fuller crown for palms far off, so that they do not look bare.
const crown = () => { const g = new Geo(), q = random(33), n = 30, m = 3; g.t = []; for (let i = 0; i < n; i++) { const a = i * 2.39996, lift = 1.25 - 1.75 * (i / n), c = Math.cos(a), s = Math.sin(a), L = 2.8 + .6 * q(), P = [[.1, 0]]; for (let j = 1; j <= m; j++) { const t = j / m, e = lift - t * t * 1.35; P.push([P[j - 1][0] + Math.cos(e) * L / m, P[j - 1][1] + Math.sin(e) * L / m]); } for (const side of [-1, 1]) for (let j = 0; j < m; j++) { const id = [[j, 0], [j, 1], [j + 1, 1], [j + 1, 0]].map(([k, o]) => { const [r, z] = P[k], w = o * .72 * side; g.t.push(.5 + .5 * o * side, k / m); return g.vert(.25 + c * r - s * w, s * r + c * w, 6.95 + z - Math.abs(w) * .4, c * .3 - s * side * .3, s * .3 + c * side * .3, .85); }); g.i.push(id[0], id[1], id[2], id[0], id[2], id[3]); } } return g; };
const grove = (S, rnd, at) => { const P = planting(S, rnd, at); P.kinds.palm[0][2] = crown; return P; };

export function build(S) { return S.phase === 'bridge' ? works(S) : S.phase === 'city' ? divided(S) : mills(S); }

// The dam-bridge in its last season of building, and the camp of the men who build it.
function works(S) {
  const xs = axis(-1192, -940, 2.2, 26, 1700), ys = axis(505, 990, 2.4, 26, 1700), wild = (x, y) => rivers(natural(x, y), x, y, S.phase), L = new Land(xs, ys, (x, y) => flood(wild(x, y), x, y)); L.wild = wild;
  bridge(S, L); camp(S, L); builders(S, L); castle(S, L); houses(S, L); pebbles(S, L); L.draw(S, 'land', carry(S)); S.nav.cascades = S.nav.cascades.map(f => f.map(v => Math.round(v * 1000) / 1000));
  stream(S, 'gargar', GARGAR.map(([x, y, w]) => [x, y, w + 2, HEAD]), { scale: .5 }); stream(S, 'dariun', DARIUN.map(([x, y, w]) => [x, y, w + 1, DAR]), { scale: .5 });
  const rnd = random(9), P = grove(S, rnd, L.at); for (let i = 0; i < 620; i++) { const a = rnd() * 6.283, r = 70 + 620 * rnd() ** 1.2, x = -1040 + Math.cos(a) * r, y = 640 + Math.sin(a) * r, k = toLine(KARUN, x, y); if (k.d < k.v[0] + 14) continue; if (y < 1000 && y > 505 && Math.abs(x + 1040) < (y < 880 && y > 570 ? 120 : 60)) continue; if (Math.hypot(x + 965, y - 785) < 60 || (x > -770 && x < -565 && y > 575 && y < 720)) continue; const d = toLine(DARIUN, x, y); if (d.d < d.v[0] + 3) continue; if (rnd() < .3 && d.d > 60 && k.d > k.v[0] + 90) continue; P.wild('palms', 'palm', x, y, .8 + .5 * rnd()); }
  S.nature = chart([-1215, 500, -915, 1105], 1.25, (x, y) => { const z = L.at(x, y), k = toLine(KARUN, x, y), n = .5 + .5 * noise(x / 5, y / 5, 1), near = Math.exp(-Math.max(0, k.d - k.v[0] - 4) / 9), bed = z < 9.2 ? 1 : 0; const lush = Math.min(1, near * (.4 + .7 * n) + (bed ? .3 * Math.max(0, n - .6) : .5 * Math.max(0, n - .3))); return [Math.max(.05, (bed ? .8 : .5) - lush), .08 + .6 * near * near, lush, bed ? Math.min(1, .45 + .75 * n) * (1 - .5 * near) : 0]; });
}

// The garden court of the castle: a long pool between fruit trees, as in the palace gardens of Persia. A guess.
function court(S, L) {
  const z = 20.9, x0 = -672, y0 = 623.5, g = new Geo(); for (const [a, b, c, d] of [[-2.6, -2.1, -6.5, 6.5], [2.1, 2.6, -6.5, 6.5], [-2.1, 2.1, -6.5, -6], [-2.1, 2.1, 6, 6.5]]) g.box(x0 + a, x0 + b, y0 + c, y0 + d, z - .6, z + .32); S.mesh('castle', 'sand').add(g); S.mesh('castle', 'brick').add(new Geo().box(x0 - 2.1, x0 + 2.1, y0 - 6, y0 + 6, z - .5, z - .1)); const w = new Geo(); w.t = []; for (let j = 0; j <= 2; j++) for (let i = 0; i <= 6; i++) w.t.push(i, j - 1); w.sheet(6, 2, (u, v) => [x0 + (u * 2 - 1) * 2.1, y0 + (v * 2 - 1) * 6, z + .2]); S.mesh('castle', 'water').add(w);
  S.nav.bars.push({ l: [x0, y0 - 5.2, x0, y0 + 5.2, 2.7], z: z - 1, h: z + .6 }); const P = grove(S, random(14), L.at); for (const s of [-1, 1]) for (let i = 0; i < 5; i++) P.put('palms', i % 2 ? 'pomegranate' : 'palm', x0 + s * 5.6, y0 - 7 + i * 3.6, z, i % 2 ? 1.05 : .72); for (const [x, y, k] of [[-706, 640, 'fig'], [-640, 640, 'fig'], [-700, 655, 'palm'], [-632, 655, 'palm'], [-716, 622, 'pomegranate']]) P.put('palms', k, x, y, z, 1);
}

// Rounded pebbles of the river, thick near the places where a visitor stands.
function pebbles(S, L) {
  const rnd = random(77); for (const [s, o, r, n] of [[215, -80, 26, 900], [462, -44, 24, 700], [518, -12, 18, 500], [318, 60, 22, 500], [240, -30, 40, 700]]) { const [x0, y0] = on(s, o); for (let i = 0; i < n; i++) { const a = rnd() * 6.283, d = r * Math.sqrt(rnd()), x = x0 + Math.cos(a) * d, y = y0 + Math.sin(a) * d, z = L.at(x, y); if (z < 5.7 || z > 9.2) continue; S.put('land', 'stone', 'pebble' + i % 4, () => { const k = i % 4, g = new Geo(); g.sheet(9, 6, (u, v) => { const b = u * 6.283, c = Math.cos((v - .5) * Math.PI), e = Math.sin((v - .5) * Math.PI); return [Math.cos(b) * c * (.10 + .02 * k), Math.sin(b) * c * (.075 + .008 * k), e * .045 + .015]; }, true); return g; }, { x, y, z, rot: rnd() * 6.28, s: .45 + 1.1 * rnd() * rnd() }, null, 45); } }
}

// The town where the river is divided.
function divided(S) {
  const xs = axis(-830, 352, 3, 26, 1500), ys = axis(505, 762, 3, 26, 1500), wild = (x, y) => rivers(natural(x, y), x, y, S.phase), L = new Land(xs, ys, (x, y) => site(wild(x, y), x, y)); L.wild = wild;
  city(S, L); court(S, L); townsfolk(S, L); L.draw(S, 'land', (x, y, z) => { const q = toLine(DAM, x, y); return q.d < 3.0 && q.s > 1 ? CREST + .07 : z; }); S.nav.cascades = S.nav.cascades.map(f => f.map(v => Math.round(v * 1000) / 1000));
  stream(S, 'river', KARUN.filter(p => p[0] > -1060).map(([x, y, w]) => [x, y, w + 8, TOP]), { scale: .4 }); { const G = GARGAR.map(([x, y, w]) => [x, y, w + 3, SMALL]); stream(S, 'gargar', G, { scale: .5 }); } stream(S, 'dariun', DARIUN.map(([x, y, w]) => [x, y, w + 1, DAR]), { scale: .5 });
  const rnd = random(12), P = grove(S, rnd, L.at), free = (x, y, m) => { const k = toLine(KARUN, x, y), g = toLine(GARGAR, x, y), d = toLine(DARIUN, x, y); return k.d > k.v[0] + 8 && g.d > g.v[0] + 4 && d.d > d.v[0] + 2.5 && toLine(DAM, x, y).d > 7 && L.at(x, y) > 9.5 && !LANES.some(l => toLine(l, x, y).d < 3) && !S.nav.posts.some(p => Math.hypot(p.c[0] - x, p.c[1] - y) < p.c[2] + m); };
  for (let i = 0; i < 900; i++) { const x = -1000 + 1500 * rnd(), y = 250 + 560 * rnd(); if (!free(x, y, 2) || (x > -770 && x < -575 && y > 575)) continue; const garden = toLine(DARIUN, x, y).d < 70 || toLine(GARGAR, x, y).d < 60; if (rnd() < (garden ? .75 : .22)) P.wild('palms', rnd() < .78 ? 'palm' : ['pomegranate', 'fig', 'almond'][i % 3], x, y, .8 + .45 * rnd()); }
  const F = { c: Math.cos(-.5), s: Math.sin(-.5) }; S.nature = chart([-1010, 380, 360, 800], 2.5, (x, y) => { const z = L.at(x, y), n = .5 + .5 * noise(x / 6, y / 6, 1); if (z < TOP - 2.6) return [1, 1, 0, 0]; if (x < -742 && y < 640) { const u = x * F.c - y * F.s, v = x * F.s + y * F.c, a = ((u % 26) + 26) % 26, b = ((v % 17) + 17) % 17, i = Math.floor(u / 26), j = Math.floor(v / 17), edge = a < 2.5 || b < 2.5; return edge ? [.5, .3, .2, 0] : [.05, .45, .45 + .5 * Math.abs(Math.sin(i * 7.1 + j * 3.3)), 0]; } const k = toLine(KARUN, x, y), g = toLine(GARGAR, x, y), w = Math.min(k.d - k.v[0] - 3, g.d - g.v[0] - 2), near = Math.exp(-Math.max(0, w) / 6), lane = LANES.some(l => toLine(l, x, y).d < 3); const lush = lane ? 0 : Math.min(1, near * (.5 + .6 * n) + .4 * Math.max(0, n - .45)); return [Math.max(.05, .6 - lush), .08 + .6 * near * near, lush, 0]; });
}

// The gorge of the mills as travellers drew it.
function mills(S) {
  const xs = axis(-86, 66, 1.25, 26, 1500), ys = axis(-236, -40, 1.25, 26, 1500), wild = (x, y) => rivers(natural(x, y), x, y, S.phase), L = new Land(xs, ys, (x, y) => dig(wild(x, y), x, y)); L.wild = wild;
  gorge(S, L, 1882); millers(S, L); L.draw(S, 'land', footing); S.nav.cascades = falls.map(f => [f.x, f.y, f.z, f.to, f.dir, f.w, f.v].map(v => Math.round(v * 1000) / 1000));
  stream(S, 'river', KARUN.map(([x, y, w]) => [x, y, w + 8, karunLevel(x)]), { scale: .4 }); stream(S, 'gargar', GARGAR.map(([x, y, w]) => [x, y, w + 2, HEAD]), { scale: .5 }); stream(S, 'gargar', TAIL.filter(p => p[1] < -345).map(([x, y, w]) => [x, y, w + 2, .02]), { scale: .5 }); stream(S, 'dariun', DARIUN.map(([x, y, w]) => [x, y, w + 1, DAR]), { scale: .5 });
  const rnd = random(5), P = grove(S, rnd, L.at); for (const [x, y, s] of [[36, -87, 1.1], [44, -103, 1.2], [46, -124, 1.0], [41, -138, 1.15], [33, -176, 1.0], [-34, -96, 1.1], [-52, -140, 1.0], [-36, -163, 1.15], [-48, -168, .95], [-24, -182, 1.0], [-32, -76, 1.0], [35, -78, 1.0]]) P.wild('palms', 'palm', x, y, s);
  for (let i = 0; i < 700; i++) { const a = rnd() * 6.283, r = 60 + 700 * rnd() ** 1.3, x = -10 + Math.cos(a) * r, y = -130 + Math.sin(a) * r, e = toEdge(RIM, x, y); if (e > -3 || Math.abs(x) > 900 || (Math.abs(x) < 34 && y > -64 && y < -44)) continue; const g = toLine(GARGAR, x, y), t = toLine(TAIL, x, y); if (g.d < g.v[0] + 3 || t.d < t.v[0] + 3 || toLine(KARUN, x, y).d < 100) continue; if (S.nav.posts.some(p => Math.hypot(p.c[0] - x, p.c[1] - y) < p.c[2] + 2.2)) continue; if (rnd() < .5 || g.d < 60 || t.d < 60) P.wild('palms', 'palm', x, y, .8 + .5 * rnd()); }
  for (const [x, y, k] of [[-46, -160, 'pomegranate'], [38, -90, 'fig'], [47, -140, 'fig'], [-54, -118, 'fig'], [-26, -70, 'pomegranate']]) P.wild('palms', k, x, y, .8);
  S.nature = chart([-100, -260, 80, -30], .5, (x, y) => { const z = L.at(x, y), e = toEdge(RIM, x, y); if (z < .1) return [1, 1, 0, 0]; const on = footing(x, y, z) > z + .3 || MILLS.some(([a, b, , r, w, d]) => { const c = Math.cos(r), k = Math.sin(r), u = (x - a) * c + (y - b) * k, v = -(x - a) * k + (y - b) * c; return Math.abs(u) < w / 2 + .1 && v > -d / 2 - .3 && v < d / 2 + .1; }), n = .5 + .5 * noise(x / 3, y / 3, 1); if (e > 0) { let w = 9; for (const P of Object.values(CANALS)) { const q = toLine(P, x, y); w = Math.min(w, q.d - q.v[0]); } const near = Math.exp(-Math.max(0, w - .3) / .9), m = .5 + .5 * noise(x / 6, y / 6, 4), lush = on ? 0 : Math.min(1, near * (.55 + .7 * m) + .75 * Math.max(0, n * m - .30)); return [on ? .9 : Math.max(.04, .62 - 1.0 * lush), .10 + .62 * near * near, lush, .1]; }return [.45 + .4 * n, .55, on ? 0 : .5 * n * n, .1]; });
  void curve;
}
