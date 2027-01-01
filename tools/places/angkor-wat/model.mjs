// Angkor Wat: the gallery of the king's procession. Sizes and their sources are in
// public/places/angkor-wat/place.json. A number that no source gives is in GUESS below, and is listed there under "assumed".
import { readFileSync } from 'node:fs';
import { carve } from '../lib.mjs';
import { Geo, ours, when } from './shape.mjs';
import { around, aroundMaterials } from './around.mjs';
import { buildingMaterials } from './building.mjs';
import { bar, doorPost, eaveLeaf, gable, lintel, moulding } from './carved.mjs';
import { caption, captionMaterials, captionWide } from './captions.mjs';
import { folk, folkMaterials } from './folk.mjs';
import { garden, gardenMaterials } from './garden.mjs';
import { home, homeMaterials } from './home.mjs';
import { housework, workMaterials } from './housework.mjs';
import { laterMaterials } from './later.mjs';
import { storyMaterials } from './storywalls.mjs';

// Each colour multiplies its surface; surfaces.py already gives the stone, thatch and bamboo their own colour.
export const materials = {
  ground: { colour: 'ffffff', surface: 'steppe', rough: .98 }, sand: { colour: 'f4ece0', surface: 'earth', rough: .97, bump: .6 }, earth: { colour: 'dcd6d0', surface: 'earth', rough: .96, bump: .7 },
  sandstone: { colour: 'eaeef6', surface: 'ashlar', rough: .84 }, smooth: { colour: 'e6eaf2', surface: 'limestone', rough: .74 },
  roof: { colour: 'd8dce2', surface: 'limestone', rough: .88 }, carving: { colour: 'f8eaf6', surface: 'plaster', rough: .62, picture: 'carved' },
  wood: { colour: '8a4b2f', surface: 'cedar', rough: .6 }, gilt: { colour: 'c99a45', surface: 'polished', rough: .35, metal: .8 },
  ...homeMaterials, ...gardenMaterials, ...workMaterials, ...captionMaterials, ...folkMaterials, ...aroundMaterials, ...storyMaterials, ...buildingMaterials, ...laterMaterials,
};

// The same stone, older: new and pale while it is being built, greyer after four centuries, dark with lichen after nine. The wooden ceilings are gone today, and the eye meets stone.
const stone = (a, b, c, d, e) => ({ sandstone: { colour: a, surface: 'ashlar', rough: .9 }, smooth: { colour: b, surface: 'limestone', rough: .84 }, roof: { colour: c, surface: 'limestone', rough: .94 }, laterite: { colour: d, surface: 'masonry', rough: .97 }, ...(e ? { carving: { ...materials.carving, colour: e } } : {}) });
export const added = { queen: { ...stone('cfcfc6', 'cfcdc4', 'b2b2a8', 'a5786a'), wood: { colour: '74523a', surface: 'cedar', rough: .75 } }, after: { ...stone('b4b2a8', 'bdb8ac', '8b8b84', '8f6c5c'), wood: { colour: '9c978c', surface: 'limestone', rough: .95 } } };


// How finely light is stored for each part, in metres a point; 0 for the grid alone.
const FINE = { 'gallery-walls': .1, 'gallery-ceiling': .16, 'gallery-roof': .3, 'relief-fill': .05, relief: .05, 'story-wall': .1, 'story-fill': .1, mound: .3, house: .1 };
export const fine = () => (el, mat, copies) => copies > 90 || ['gilt', 'timber'].includes(mat) && copies ? 0 : FINE[el] || 0;

// From sources: the run of the gallery (OpenStreetMap), the 2.45 m passage, the 90 m by 2 m panel (Glaize).
export const FOUND = { west: -93, east: 8.9, south: -88.4, north: -80.9, passage: 2.45, relief: 90, reliefHigh: 2 };
// Measured from two photographs with tools/measure.py, scaled by the 2.45 m passage: good to about a tenth. The photographs show
// other wings of the same outer gallery. wall, foot, reliefWest and the ceiling height are still estimates.
export const GUESS = { base: 3.43, ledge: 2.45, foot: 1.3, wall: 1.1, pillar: .4, outer: .4, aisle: .48, pitch: 2.11, inHigh: 2.8, outHigh: 2.02, beam: .28, spring: 4.3, ridge: 1.7, ceiling: 4.6, dado: .81, border: .43, reliefWest: -87.5 };

const { west: W, east: E, north: N } = FOUND, G = GUESS, P = G.base;
const wallFace = N - G.wall, inner = wallFace - FOUND.passage, innerS = inner - G.pillar, outer = innerS - G.aisle, outerS = outer - G.outer, SO = outerS - G.foot;
export const LEVEL = { floor: P, wallFace, walk: (wallFace + inner) / 2 };

// A pointed Khmer vault as a line of points from one springing to the other.
const ogive = (a, b, z, rise, n = 7) => { const m = (a + b) / 2, f = t => Math.sin(t * Math.PI / 2) ** .8, L = []; for (let i = 0; i <= n; i++) L.push([a + (m - a) * (i / n), z + rise * f(i / n)]); for (let i = n - 1; i >= 0; i--) L.push([b + (m - b) * (i / n), z + rise * f(i / n)]); return L; };
const half = (a, b, z, rise, n = 6) => Array.from({ length: n + 1 }, (_, i) => [a + (b - a) * i / n, z + rise * Math.sin(i / n * Math.PI / 2) ** .9]);

// A straight stair down towards the south from the edge at y, drawn as steps and walked as a slope.
function stairs(S, el, mat, x0, x1, y, high, low, tread = .3) {
  const n = Math.ceil((high - low) / .25), rise = (high - low) / n, end = y - n * tread, g = S.mesh(el, mat);
  for (let i = 0; i < n; i++) g.box(x0, x1, y - (i + 1) * tread, y - i * tread + .02, low - .1, high - (i + 1) * rise + .001);
  for (const x of [x0 - .5, x1]) { g.box(x, x + .5, (y + end) / 2, y, low - .1, high - .05); g.box(x, x + .5, end, (y + end) / 2, low - .1, low + (high - low) * .45); S.solid(x, x + .5, end, y, low, high); }
  S.ramp(x0, x1, end, y, 'y', low, high);
}

// The moulded base, as [distance in from the foot, height]: read off the photograph of an outer gallery.
const L = G.ledge, STEP = [[0, 0], [0, .34], [.1, .4], [.1, .56], [.24, .68], [.24, .8], [.4, .94], [.46, 1.12], [.46, 1.3], [.4, 1.44], [.28, 1.56], [.28, 1.7], [.16, 1.82], [.16, 1.96], [.04, 2.08], [.04, L - .08], [.1, L],
  [.72, L], [.72, L + .16], [.8, L + .22], [.8, L + .34], [.9, L + .44], [.9, L + .6], [.8, L + .7], [.8, L + .8], [.7, L + .86], [.7, P]];

// The inner pillars rise straight from the floor. Only the outer ones have a moulded foot.
const pillar = (w, h) => () => { const g = new Geo(), r = w / 2, b = (k, a, c) => g.box(-r - k, r + k, -r - k, r + k, a, c), foot = w === G.pillar && h === G.inHigh ? 0 : .26; if (foot) { b(.09, 0, .08); b(.06, .08, .13); b(.08, .13, .19); b(.03, .19, foot); } b(0, foot, h - .32); b(.025, h - .32, h - .27); b(.01, h - .27, h - .2); b(.05, h - .2, h - .12); b(.09, h - .12, h); return g; };
const lotus = () => { const g = new Geo().lathe([[0, -.05], [.07, -.05], [.09, 0]], 10); for (const [k, r, s] of [[8, .17, .075], [12, .3, .07]]) for (let i = 0; i < k; i++) { const a = (i + (k === 12 ? .5 : 0)) / k * Math.PI * 2; g.ball(Math.cos(a) * r, Math.sin(a) * r, -.01, s, s, .03, 6, 4); } return g; };
const TILE = .24, rib = q => () => new Geo().bar(q, .05, 5);

// The corner pavilion and the middle gate: two vaulted halls that cross, with gables, barred windows and a porch to the south.
// Where they stand is mapped. Their form follows the photographs in general; the sizes of the halls, windows and gables are ours.
// doors: the sides where the gallery goes on; north: where a door leads out at the back.
function pavilion(S, cx, wide, south, doors) {
  const a = doors.west ? E : cx - wide, b = doors.east ? W : cx + wide, t = .9, r = 1.6, R = r + t, yb = outerS, H = P + G.spring + .9, C = P + G.ceiling, dh = P + 2.5, px = 2.1, ps = south - 1.9, mid = (inner + wallFace) / 2;
  const g = S.mesh('gallery-walls', 'sandstone'), fine = S.mesh('gallery-walls', 'smooth'), roof = S.mesh('gallery-roof', 'roof'), wood = S.mesh('gallery-ceiling', 'wood');
  // walls with their doors and windows
  const z0 = P + .95, z1 = P + 2.45, w = .62, holes = [[a + t, b - t, inner, wallFace, P, C], [cx - r, cx + r, south + t, inner, P, C], [cx - .8, cx + .8, south, south + t, P, dh]], windows = [];
  for (const [x0, x1, open] of [[a, a + t, doors.west], [b - t, b, doors.east]]) if (open || doors.on && x0 !== a) holes.push([x0, x1, inner + .15, wallFace - .15, P, P + 3.1]); else windows.push([(x0 + x1) / 2, mid, 'y', x0, x1, x0 === a ? -Math.PI / 2 : Math.PI / 2]);
  for (const [x0, x1] of [[a + t, cx - R], [cx + R, b - t]]) if (x1 - x0 > 1.7) windows.push([(x0 + x1) / 2, yb + .35, 'x', yb, inner, 0]);
  if (doors.north) holes.push([...doors.north, wallFace, N, P, dh]);
  const run = yb - south - t, n = Math.max(1, Math.floor(run / 3)); for (let i = 0; i < n; i++) for (const s of [-1, 1]) windows.push([cx + s * (r + t / 2), south + t + run * (i + .5) / n, 'y', Math.min(cx + s * r, cx + s * R), Math.max(cx + s * r, cx + s * R), s * Math.PI / 2]);
  for (const [x, y, axis, d0, d1, rot] of windows) {
    holes.push(axis === 'x' ? [x - w, x + w, d0, d1, z0, z1] : [d0, d1, y - w, y + w, z0, z1]);
    for (let i = 0; i < 6; i++) { const k = (i + .5) / 6 * 2 * w - w; S.put('gallery-walls', 'smooth', 'window-bar', bar(z1 - z0), axis === 'x' ? { x: x + k, y, z: z0 } : { x, y: y + k, z: z0 }); }
    const f = new Geo().box(-w - .16, w + .16, -.07, .02, -.14, 0).box(-w - .16, w + .16, -.07, .02, z1 - z0, z1 - z0 + .16).box(-w - .14, -w, -.05, .02, 0, z1 - z0).box(w, w + .14, -.05, .02, 0, z1 - z0); // frame on the outside
    fine.add(f, axis === 'x' ? { x, y: d0, z: z0 } : { x: rot < 0 ? d0 : d1, y, z: z0, rot });
  }
  const walls = carve([[a, b, yb, N, P, H], [cx - R, cx + R, south, yb, P, H]], holes, { lo: P, hi: P + 2 }); g.add(walls.geo); for (const [p, q, u, v] of walls.stops) S.solid(p, q, u, v, P, H);
  // base with the same mouldings as the gallery, then the mouldings of the walls
  const cross = [[a, yb], [cx - R, yb], [cx - R, south], [cx + R, south], [cx + R, yb], [b, yb], [b, N], [a, N]], plan = [...cross.slice(0, 3), [cx - px, south], [cx - px, ps], [cx + px, ps], [cx + px, south], ...cross.slice(3)], side = doors.east ? 2 : 0;
  const base = moulding(g, plan, STEP.map(([d, z]) => [G.foot - d, z]), { flat: [plan.length - 1 - side] }); g.cap(base(G.foot - .7), P);
  const o = { flat: [cross.length - 1 - side], gaps: { 2: [R - 1.2, R + 1.2], ...(doors.on ? { 5: [inner + .15 - yb, wallFace - .15 - yb] } : {}) } };
  moulding(fine, cross, [[0, P], [.14, P], [.14, P + .26], [.08, P + .32], [.08, P + .4], [.12, P + .46], [.12, P + .54], [.03, P + .64], [0, P + .64]], o);
  moulding(fine, cross, [[0, H - .95], [.07, H - .9], [.07, H - .8], [.02, H - .74], [.02, H - .5], [.1, H - .42], [.1, H - .32], [.2, H - .22], [.2, H - .1], [.3, H], [0, H]], { flat: o.flat });
  // floors, and the base as an obstacle for a visitor below
  const e = G.foot - .7; S.floor(a - (doors.west ? 0 : e), b + (doors.east ? 0 : e), yb - e, N, P); S.floor(cx - R - e, cx + R + e, south - e, yb, P); S.floor(cx - px - e, cx + px + e, ps - e, south, P);
  S.solid(a - (doors.west ? 0 : e), b + (doors.east ? 0 : e), yb - e, N, 0, P - .3); S.solid(cx - R - e, cx + R + e, south - e, yb, 0, P - .3); S.solid(cx - px - e, cx + px + e, ps - e, south, 0, P - .3);
  // porch and door
  for (const s of [-1, 1]) for (const y of [ps + .25, south - .35]) { S.put('gallery-walls', 'smooth', 'porch-pillar', pillar(.42, 2.5), { x: cx + s * (px - .3), y, z: P }); S.post(cx + s * (px - .3), y, .25, P, dh); }
  for (const s of [-1, 1]) { g.box(cx + s * (px - .3) - .26, cx + s * (px - .3) + .26, ps, south, dh, dh + .42); S.put('gallery-walls', 'smooth', 'door-post', doorPost(2.15), { x: cx + s * .98, y: south - .12, z: P }); }
  g.box(cx - px - .04, cx + px + .04, ps, ps + .5, dh, dh + .42); fine.box(cx - px - .12, cx + px + .12, ps - .1, south, dh + .42, dh + .58); fine.add(lintel(1.2, .62), { x: cx, y: south - .24, z: P + 2.15 });
  const span = (h, z, rise) => ogive(cx - h, cx + h, z, rise), pz = dh + .58, porch = span(px + .1, pz, 1.35); roof.slab(porch, 'x', ps + .15, south + .1);
  fine.add(gable(px, 1.85), { x: cx, y: ps + .05, z: pz });
  // the two crossing vaults, their gables, tile ribs and eave leaves
  const nave = span(R + .34, H, 2.1), hall = ogive(yb - .34, N + .34, H, 2.1), end = doors.east ? [a + .3, b] : [a, b - .3]; roof.slab(nave, 'x', south + .3, N + (doors.on ? .3 : -.2)); if (doors.on) fine.add(gable(R + .24, 3.15), { x: cx, y: N + .45, z: H, rot: Math.PI }); roof.slab(hall, 'y', -end[1], -end[0]);
  fine.add(gable(R + .24, 3.15), { x: cx, y: south + .05, z: H }); for (const s of [-1, 1]) fine.add(gable((N - yb) / 2 + .2, 3.05), { x: s < 0 ? a + .05 : b - .05, y: (yb + N) / 2, z: H, rot: s * Math.PI / 2 });
  const lay = (kind, line, from, to, put) => { const m = Math.max(1, Math.round((to - from) / TILE)); for (let i = 0; i < m; i++) S.put('gallery-roof', 'roof', kind, rib(line), put(from + (i + .5) * (to - from) / m)); };
  lay('nave-rib', span(R + .34, 0, 2.1).map(([x, z]) => [x - cx, 0, z]), south + .5, N - .3, y => ({ x: cx, y, z: H })); lay('porch-rib', span(px + .1, 0, 1.35).map(([x, z]) => [x - cx, 0, z]), ps + .5, south, y => ({ x: cx, y, z: pz })); lay('hall-rib', hall.map(([y, z]) => [0, y, z - H]), a + .45, b - .45, x => ({ x, y: 0, z: H }));
  const eave = (from, to, put) => { const m = Math.round((to - from) / TILE); for (let i = 0; i < m; i++) S.put('gallery-roof', 'roof', 'eave-leaf', eaveLeaf, put(from + (i + .5) * (to - from) / m)); };
  for (const s of [-1, 1]) eave(south + .5, yb - .4, y => ({ x: cx + s * (R + .34), y, z: H - .04, rot: s * Math.PI / 2 })); eave(a + .4, cx - R - .4, x => ({ x, y: yb - .34, z: H - .04 })); eave(cx + R + .4, b - .4, x => ({ x, y: yb - .34, z: H - .04 }));
  // wooden ceiling, as in the gallery
  wood.box(a + t, b - t, inner, wallFace, C - .06, C - .01); wood.box(cx - r, cx + r, south + t, inner, C - .06, C - .01); for (let y = south + t + .6; y < wallFace - .4; y += 1.2) { wood.box(cx - r, cx + r, y - .65, y - .55, C - .13, C - .06); for (const s of [-1, 1]) S.put('gallery-ceiling', 'gilt', 'lotus', lotus, { x: cx + s * .8, y, z: C - .06 }); }
  stairs(S, 'gallery-walls', 'sandstone', cx - 1.3, cx + 1.3, ps - e, P, 0);
}

export function build(S) {
  ours(S); when(S, 'gallery-walls', () => { pavilion(S, -98.9, 5.95, -95.5, { west: false, east: true, north: [-100.6, -98.6] }); pavilion(S, 14.15, 5.3, -102, { west: true, east: false, on: true, north: [13.3, 15] }); }); // on: beyond the middle gate the gallery runs on
  const along = (g, shape, x0 = W, x1 = E) => g.slab(shape, 'y', -x1, -x0); // a section in (y, z), drawn out along the gallery

  // ---------- ground and terrace ----------
  home(S, -1.2); garden(S, -1.2); housework(S, -1.2); folk(S, -1.2, P, wallFace); around(S, -1.2, { P, STEP, inner, innerS, outer, outerS, SO, wallFace, N, ogive, half, pillar, stairs });

  when(S, 'gallery-walls', () => gallery(S, along));
  // A single corner that is not a number makes the viewer hide the whole piece from some places, so none may pass.
  for (const [k, g] of [...S.meshes, ...[...S.inst].map(([k, v]) => [k, v.geo])]) if (g.p.some(v => !Number.isFinite(v)) || g.n.some(v => !Number.isFinite(v))) throw new Error(k + ' has a corner that is not a number');
}

// The long south gallery itself, west of the middle gate.
function gallery(S, along) {
  // ---------- base: a moulded plinth ----------
  const stone = S.mesh('gallery-walls', 'sandstone'), smooth = S.mesh('gallery-walls', 'smooth');
  const step = STEP;
  along(stone, [...step.map(([d, z]) => [SO + d, z]), [N + .9, P], ...step.filter(([d]) => d < .6).reverse().map(([d, z]) => [N + .9 - d, z])]);
  S.floor(W, E, SO + .7, N, P); S.solid(W, E, SO + .7, N, 0, P - .3);

  // ---------- back wall ----------
  const top = P + G.spring, sill = P + G.dado + FOUND.reliefHigh + G.border; // sill: the underside of the cornice above the carving
  stone.box(W, E, wallFace, N, P, top); S.solid(W, E, wallFace, N, P, top);
  along(smooth, [[wallFace, P], [wallFace - .12, P], [wallFace - .12, P + .3], [wallFace - .05, P + .42], [wallFace - .05, P + G.dado - .06], [wallFace, P + G.dado]]);
  along(smooth, [[wallFace, sill], [wallFace - .06, sill + .03], [wallFace - .06, sill + .12], [wallFace - .12, sill + .18], [wallFace - .12, sill + .3], [wallFace - .05, sill + .36], [wallFace - .05, sill + .6], [wallFace - .16, sill + .7], [wallFace - .16, sill + .84], [wallFace - .24, sill + .94], [wallFace - .24, top], [wallFace, top]]);

  // ---------- the carved panel ----------
  // Panels are carved by carvings.py, after the real wall. riders-a runs on into chief-c, and riders-b into officer, without a break.
  // Their order within the row is ours, except that the officer with the plumed troops marches near the head, at the right.
  const x0 = G.reliefWest, x1 = x0 + FOUND.relief, z0 = P + G.dado, y = wallFace - .015, R = JSON.parse(readFileSync(new URL('../../../public/places/angkor-wat/reliefs.json', import.meta.url))).panels, wide = n => R[n].m[0];
  const hang = (n, x, el = 'relief') => { S.mesh(el, 'carving').card([x, y, z0], [x + wide(n), y, z0], [x + wide(n), y, z0 + FOUND.reliefHigh], [x, y, z0 + FOUND.reliefHigh], R[n].uv); return x + wide(n); };
  const own = [['chief-a', -62], ['chief-b', -52], ['chief-d', -40 - wide('chief-d') / 2], ['riders-a', -29], ['chief-c', -29 + wide('riders-a')], ['riders-b', x1 - wide('officer') - wide('riders-b')], ['officer', x1 - wide('officer')]].sort((p, q) => p[1] - q[1]);
  const spare = ['chief-b', 'riders-b', 'chief-a', 'officer', 'chief-d', 'riders-a', 'chief-c']; let x = x0, turn = 0;
  // The left end has two rows: palace women below, soldiers and then the king's audience above. The women stand at the far left end, as in the photographs of the ISEAS archive.
  // The king is further right in the upper row; how far is our estimate. Women under him and soldiers beside him repeat.
  const part = (el, n, x, w, z, h, v0 = 0) => { const [a, b, c, d] = R[n].uv; S.mesh(el, 'carving').card([x, y, z], [x + w, y, z], [x + w, y, z + h], [x, y, z + h], [a, b + (d - b) * v0, c, d]); };
  const row = R.women.m[1], up = FOUND.reliefHigh - row, ladies = wide('women'), court = wide('audience'), end = x0 + 3 * ladies, kx = end - court;
  for (let i = 0; i < 3; i++) part(i ? 'relief-fill' : 'relief', 'women', x0 + i * ladies, ladies, z0, row);
  part('relief', 'audience', kx, court, z0 + row, up);
  for (let i = 0, n = Math.round((kx - x0) / wide('chief-b')), w = (kx - x0) / n; i < n; i++) part('relief-fill', 'chief-b', x0 + i * w, w, z0 + row, up, row / FOUND.reliefHigh);
  x = end;
  for (const [n, at] of [...own, [null, x1]]) { // between them the same panels stand in for the parts we have no picture of
    const gap = at - x; if (gap > .01) { const L = []; let sum = 0; while (sum < gap - .9) { const s = spare[turn++ % spare.length]; L.push(s); sum += wide(s); } const k = gap / sum; for (const s of L) { const w = wide(s) * k; S.mesh('relief-fill', 'carving').card([x, y, z0], [x + w, y, z0], [x + w, y, z0 + FOUND.reliefHigh], [x, y, z0 + FOUND.reliefHigh], R[s].uv); x += w; } }
    if (n) x = hang(n, at);
  }
  // Captions: text, left edge from the left of its panel, top above the foot of the carving, size of the letters.
  if (S.has('captions')) {
    const left = Object.fromEntries(own), put = (n, x, up, s = .04) => caption(S, n, x, y - .006, z0 + up, s);
    put(2, kx + .03, 1.95, .03); put(10, left['chief-a'] + 1.75, 1.62); put(12, left['chief-b'] + .07, 1.72); put(17, left['chief-d'] + .5, 1.5);
    put(23, left['chief-c'] + 1.35, 1.72); put(27, left['riders-b'] + .75, 1.72, .05); put(28, left.officer + 1.42, 1.6);
  }

  // ---------- pillars ----------
  const far = (w, h) => () => new Geo().box(-w / 2, w / 2, -w / 2, w / 2, 0, h), n = Math.round((E - W) / G.pitch), dx = (E - W) / n;
  for (let i = 0; i <= n; i++) {
    const x = Math.min(E - .3, Math.max(W + .3, W + i * dx));
    for (const [w, h, py] of [[G.pillar, G.inHigh, inner - G.pillar / 2], [G.outer, G.outHigh, outer - G.outer / 2]]) { S.put('gallery-walls', 'smooth', `pillar${h}`, pillar(w, h), { x, y: py, z: P }, far(w, h), 30); S.post(x, py, w * .6, P, P + h); }
  }
  const beam = (a, b, z) => along(stone, [[a, z], [b, z], [b, z + .16], [b + .06, z + .22], [b + .06, z + G.beam], [a - .06, z + G.beam], [a - .06, z + .22], [a, z + .16]]);
  beam(innerS, inner, P + G.inHigh); beam(outerS, outer, P + G.outHigh);
  along(stone, [[innerS, P + G.inHigh + G.beam], [inner, P + G.inHigh + G.beam], [inner, sill + .1], [inner + .1, sill + .2], [inner + .1, sill + .5], [inner + .22, sill + .7], [inner + .22, top], [innerS - .2, top], [innerS - .2, top - .2], [innerS - .1, top - .32], [innerS - .1, top - .5], [innerS, top - .6]]); // the wall above the inner pillars
  for (let i = 0; i <= n; i++) { const x = Math.min(E - .3, Math.max(W + .3, W + i * dx)); stone.box(x - .12, x + .12, outer, innerS, P + G.outHigh - .02, P + G.outHigh + .2); } // the tie-beams across the aisle

  // ---------- roofs: a full vault over the passage, a half vault over the side aisle ----------
  const roof = S.mesh('gallery-roof', 'roof'), out = ogive(innerS - .3, N + .3, top, G.ridge), hollow = ogive(inner + .22, wallFace - .24, top, G.ridge - .4);
  along(roof, [...out, ...[...hollow].reverse()]);
  const low = P + G.outHigh + G.beam, lift = P + 3.22 - low, over = half(outerS - .3, innerS, low, lift), under = half(outer, innerS, low, lift - .28);
  along(roof, [...over, ...[...under].reverse()]);
  const line = q => q.map(([y, z]) => [0, y, z]), ribs = Math.round((E - W) / TILE), at = i => W + (i + .5) * (E - W) / ribs;
  for (let i = 0; i < ribs; i++) { const x = at(i); S.put('gallery-roof', 'roof', 'rib', rib(line(out)), { x, y: 0, z: 0 }); S.put('gallery-roof', 'roof', 'low-rib', rib(line(over)), { x, y: 0, z: 0 }); for (const [y, z] of [[innerS - .3, top], [outerS - .3, low]]) S.put('gallery-roof', 'roof', 'eave-leaf', eaveLeaf, { x, y, z: z - .04 }); }
  const finial = () => new Geo().lathe([[.0, 0], [.1, 0], [.13, .1], [.05, .18], [.11, .32], [.06, .46], [0, .62]], 8), crest = Math.max(...out.map(q => q[1]));
  along(roof, [[(innerS + N) / 2 - .16, crest - .12], [(innerS + N) / 2 + .16, crest - .12], [(innerS + N) / 2 + .16, crest + .14], [(innerS + N) / 2 - .16, crest + .14]]);
  for (let i = 1; i < ribs; i += 3) S.put('gallery-roof', 'roof', 'finial', finial, { x: at(i), y: (innerS + N) / 2, z: crest + .14 });

  // ---------- wooden ceiling with lotus rosettes ----------
  const c = P + G.ceiling, c0 = inner + .3, c1 = wallFace - .32, m = Math.round((E - W) / 1.2), wood = S.mesh('gallery-ceiling', 'wood'); wood.box(W, E, c0, c1, c, c + .05);
  for (let i = 0; i <= m; i++) { const x = W + i * (E - W) / m; wood.box(x - .05, x + .05, c0, c1, c - .07, c); if (i < m) for (const f of [.27, .73]) S.put('gallery-ceiling', 'gilt', 'lotus', lotus, { x: x + (E - W) / m / 2, y: c0 + (c1 - c0) * f, z: c }); }
  wood.box(W, E, (c0 + c1) / 2 - .05, (c0 + c1) / 2 + .05, c - .07, c);
}
