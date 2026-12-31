// Everything round the gallery: the rest of the temple, its terrace, entrance road, wall and moat, the homes of the temple
// grounds, and the land out to the hills. Where the stone parts stand is mapped (OpenStreetMap); the heights that Glaize gives are
// kept. Shapes are simpler than in the gallery itself: no carving is copied here. suite() makes the halls that a visitor can enter. Broken towers are drawn whole, as we think they
// were. Homes follow the grid that the laser survey found, but each one, and every tree, is ours (see place.json).
import { later } from './later.mjs';
import { readFileSync } from 'node:fs';
import { carve, random } from '../lib.mjs';
import { chart } from '../nature.mjs';
import { buildingMaterials, raising } from './building.mjs';
import { Geo } from './shape.mjs';
import { bar, doorPost, eaveLeaf, gable, leaf, lintel, moulding } from './carved.mjs';
import { planter } from './garden.mjs';
import { HOME, hut } from './home.mjs';
import { laterWalls, storyWalls } from './storywalls.mjs';

export const aroundMaterials = {
  laterite: { colour: 'b98468', surface: 'masonry', rough: .95 }, hollow: { colour: '3a342c', surface: 'limestone', rough: 1 }, way: { colour: 'e2d6c8', surface: 'earth', rough: .97, bump: .6 },
  wood_far: { colour: '6f8046', surface: 'steppe', rough: 1 },
};

const TAU = Math.PI * 2, land = JSON.parse(readFileSync(new URL('./terrain.json', import.meta.url)));
// From sources: Glaize gives the 62 m from the causeway to the top, the 42 m of the middle tower, the causeway 1.5 m above the ground,
// 8 m of paving and 9.4 m in all. LEVEL 2 and the heights of the broken towers are our estimates.
const ROAD = .3, TOP = ROAD + 62, HIGH3 = TOP - 42, HIGH2 = 10;
export const EDGE = { west: -184, east: 146, south: -127, north: 128.5 }, MOAT = { out: [-775, 722, -639.5, 642], in: [-580, 537, -445.5, 451], west: [-7.2, 5.2], east: [-37, 27] };
const PONDS = [[-281, -204, 35, 82], [-279.5, -204.5, -81, -31]], WALL = { x: [-541, 487], y: [-404.5, 406.5], high: 4.4 };

const rect = (a, b, c, d) => [[a, c], [b, c], [b, d], [a, d]];
const turn = (x, y, rot) => { const c = Math.cos(rot), s = Math.sin(rot); return [x * c - y * s, x * s + y * c]; };
const smooth = v => v * v * (3 - 2 * v), clamp = (v, a, b) => Math.max(a, Math.min(b, v));
function waves(seed) { // soft random hills and hollows from 0 to 1
  const h = (i, j) => { const s = Math.sin(i * 127.1 + j * 311.7 + seed * 17.3) * 43758.5453; return s - Math.floor(s); };
  return (x, y) => { const i = Math.floor(x), j = Math.floor(y), u = smooth(x - i), v = smooth(y - j); return (h(i, j) * (1 - u) + h(i + 1, j) * u) * (1 - v) + (h(i, j + 1) * (1 - u) + h(i + 1, j + 1) * u) * v; };
}

export function around(S, z, K) {
  const { P, STEP, ogive, half } = K, once = {};
  const vault = (w, rise) => ogive(-w, w, 0, rise);
  const put = (el, mat, kind, make, at, far, near) => S.put(el, mat, kind, make, at, far, near);

  // ---------- pieces that repeat; the near shapes show a grain that the far ones leave out ----------
  // Tile rib over a vault one wide to each side and one high, stretched to size.
  const rib = n => () => { const g = new Geo(), L = ogive(-1, 1, 0, 1, n), o = L.map(([y, h]) => [y * 1.018, h * 1.02 + .006]); for (let i = 0; i + 1 < L.length; i++) for (const s of [-1, 1]) { const a = L[i], b = L[i + 1], A = o[i], B = o[i + 1]; s < 0 ? g.quad([0, ...A], [-.085, ...a], [-.085, ...b], [0, ...B]) : g.quad([.085, ...a], [0, ...A], [0, ...B], [.085, ...b]); } return g; };
  const none = () => new Geo(), H2 = Math.PI / 2;
  const gableAt = (el, x, y, h, rot, w, up) => put(el, 'smooth', 'gable', () => gable(1, 1), { x, y, z: h, rot, s: [w, Math.min(1.6, w), up] }, () => { const g = new Geo(), L = [[1.02, 0], [.93, .3], [.62, .62], [.3, .86], [0, 1.24], [-.3, .86], [-.62, .62], [-.93, .3], [-1.02, 0]], In = k => L.map(([a, b]) => [a * k, b * k]); g.slab(L, 'x', .02, .3); for (const [o, i, y] of [[1, .86, -.07], [.7, .58, -.03]]) for (let n = 0; n + 1 < L.length; n++) g.slab([In(o)[n], In(o)[n + 1], In(i)[n + 1], In(i)[n]], 'x', y, .04); g.slab([[-.13, 0], [.13, 0], [.2, .22], [0, .5], [-.2, .22]], 'x', -.06, .04); return g; }, 42);
  const windowAt = (el, x, y, h, rot, k = 1, dark = true) => { // dark: a dark sheet behind the bars; otherwise a real opening, or a false window on the bare wall
    if (dark) put(el, 'hollow', 'window', () => new Geo().quad([-.62, -.02, 0], [.62, -.02, 0], [.62, -.02, 1.5], [-.62, -.02, 1.5]), { x, y, z: h, rot, s: k });
    put(el, 'smooth', 'frame', () => { const g = new Geo().box(-.8, .8, -.1, .02, -.16, 0).box(-.8, .8, -.1, .02, 1.5, 1.68).box(-.78, -.62, -.08, .02, 0, 1.5).box(.62, .78, -.08, .02, 0, 1.5), b = bar(1.5)(); for (let i = 0; i < 6; i++) g.add(b, { x: -.52 + i * .208, y: -.05 }); return g; }, { x, y, z: h, rot, s: k },
      () => { const g = new Geo().box(-.8, .8, -.1, .02, -.16, 0).box(-.8, .8, -.1, .02, 1.5, 1.68).box(-.78, -.62, -.08, .02, 0, 1.5).box(.62, .78, -.08, .02, 0, 1.5); for (let i = 0; i < 6; i++) g.quad([-.58 + i * .208, -.06, 0], [-.46 + i * .208, -.06, 0], [-.46 + i * .208, -.06, 1.5], [-.58 + i * .208, -.06, 1.5]); return g; }, 34);
  };
  // kind 'open': a doorway one can walk through, with ringed posts and a carved lintel. 'blind': a false door cut in the stone, as the Khmer made them.
  const doorAt = (el, x, y, h, rot, w = .75, up = 2.3, kind = 'blind') => {
    const s = [w, 1, up], frame = () => { const g = new Geo(); for (const s of [-1, 1]) { const a = s < 0 ? -1.34 : 1; g.box(a, a + .34, -.16, .02, 0, 1).box(a - .06, a + .40, -.2, .02, 0, .1).box(a - .06, a + .40, -.2, .02, .92, 1); } return g.box(-1.45, 1.45, -.2, .02, 1, 1.19).box(-1.6, 1.6, -.26, .02, 1.19, 1.25); };
    put(el, 'smooth', 'door-frame', frame, { x, y, z: h, rot, s });
    if (kind === 'blind') put(el, 'smooth', 'false-door', () => { const g = new Geo().box(-1, 1, -.05, .02, 0, 1).box(-.09, .09, -.13, 0, 0, 1); for (const s of [-1, 1]) for (const [a, b] of [[.05, .3], [.36, .64], [.7, .95]]) g.box(s < 0 ? -.88 : .2, s < 0 ? -.2 : .88, -.09, 0, a, b).box(s < 0 ? -.74 : .34, s < 0 ? -.34 : .74, -.12, 0, a + .05, b - .05); for (let i = 0; i < 5; i++) g.ball(0, -.13, .1 + i * .2, .13, .05, .035, 8, 4); return g; }, { x, y, z: h, rot, s }, () => new Geo().box(-1, 1, -.05, .02, 0, 1).box(-.09, .09, -.13, 0, 0, 1), 40);
    for (const q of [-1, 1]) { const [a, b] = turn(q * (w + .17), -.3, rot); put(el, 'smooth', 'ringed-post', doorPost(1), { x: x + a, y: y + b, z: h, rot, s: [1, 1, up] }, none, 40); }
    const [a, b] = turn(0, -.42, rot); put(el, 'smooth', 'lintel', () => lintel(1, .55), { x: x + a, y: y + b, z: h + up, rot, s: [w * 1.42, 1, 1] }, () => new Geo().box(-1, 1, 0, .25, 0, .55), 40);
  };
  const vaultAt = (el, x, y, h, rot, L, w, rise) => { // roof along local x, with ribs, eave leaves and a crest
    const V = vault(w, rise); S.mesh(el, 'roof').add(new Geo().slab(V, 'y', -L / 2, L / 2).box(-L / 2, L / 2, -.14, .14, Math.max(...V.map(q => q[1])) - .1, Math.max(...V.map(q => q[1])) + .16), { x, y, z: h, rot });
    const n = Math.max(1, Math.round(L / .34)); for (let i = 0; i < n; i++) { const u = (i + .5) * L / n - L / 2, [a, b] = turn(u, 0, rot); put(el, 'roof', 'rib', rib(5), { x: x + a, y: y + b, z: h, rot, s: [1, w, rise] }, none, 85); for (const s of [-1, 1]) { const [c, d] = turn(u, s * w, rot); put(el, 'roof', 'eave', eaveLeaf, { x: x + c, y: y + d, z: h - .05, rot: rot + (s > 0 ? Math.PI : 0), s: 1.2 }, none, 42); } }
  };
  // A vaulted hall along local x: walls with mouldings, windows on the long sides, a gable and a door at each end.
  const hall = (el, x, y, rot, L, w, h, wall, rise, { windows = 3, ends = [1, 1], base = 0, door = 1, solid = true } = {}) => {
    const g = new Geo(), f = new Geo(), R = rect(-L / 2, L / 2, -w, w); g.ring(R, h, h + wall);
    moulding(f, R, [[0, h], [.16, h], [.16, h + .28], [.08, h + .36], [.12, h + .5], [.02, h + .66], [0, h + .66]]); moulding(f, R, [[0, h + wall - .9], [.08, h + wall - .84], [.03, h + wall - .7], [.03, h + wall - .5], [.14, h + wall - .38], [.14, h + wall - .26], [.3, h + wall], [0, h + wall]]);
    if (base) { const k = base / 2.45, b = moulding(g, R, STEP.slice(0, 17).map(([d, q]) => [1.5 - d, h - base + q * k])); g.cap(b(1.4), h); }
    S.mesh(el, 'sandstone').add(g, { x, y, rot }); S.mesh(el, 'smooth').add(f, { x, y, rot }); vaultAt(el, x, y, h + wall, rot, L - .3, w + .3, rise);
    for (const s of [-1, 1]) {
      const r = rot + s * Math.PI / 2; if (ends[s > 0 ? 1 : 0]) { const [a, b] = turn(s * (L / 2 + .06), 0, rot); gableAt(el, x + a, y + b, h + wall - .02, r, w + .25, rise * 1.42); if (door) doorAt(el, x + a, y + b, h, r, Math.min(.85, w * .42), Math.min(2.5, wall * .7)); }
      const n = Math.floor((L - 1.5) / windows); for (let i = 0; i < n; i++) { const [a, b] = turn((i + .5 - n / 2) * windows, s * w, rot); windowAt(el, x + a, y + b, h + wall * .24, rot + (s > 0 ? Math.PI : 0), Math.min(1.25, wall / 3.6)); }
    }
    if (solid) { const [a, b] = turn(L / 2 + (base ? 1.5 : .1), w + (base ? 1.5 : .1), rot), A = Math.abs(a), B = Math.abs(b), E = Math.abs(turn(L / 2 + (base ? 1.5 : .1), -w - (base ? 1.5 : .1), rot)[0]), F = Math.abs(turn(L / 2 + (base ? 1.5 : .1), -w - (base ? 1.5 : .1), rot)[1]); S.solid(x - Math.max(A, E), x + Math.max(A, E), y - Math.max(B, F), y + Math.max(B, F), h - base - 1, h + wall); }
  };
  const cross = (el, x, y, rot, L, w, M, v, h, wall, rise, o = {}) => { hall(el, x, y, rot, L, w, h, wall, rise, o); if (M) hall(el, x, y, rot + Math.PI / 2, M, v, h, wall, rise, o); };

  // Tower with many corners: a cross-shaped plan stepped in, storeys that shrink, and a crown of lotus petals.
  const RED = (() => { const q = [[1, .40], [.90, .40], [.90, .60], [.77, .60], [.77, .77], [.60, .77], [.60, .90], [.40, .90], [.40, 1]]; return [0, 1, 2, 3].flatMap(i => q.map(p => turn(...p, i * Math.PI / 2))); })();
  const tower = (r, body, tall, floors, plain, hollow, lost) => () => { // hollow: the lowest part is left to suite(), which cuts rooms into it; lost: how many storeys, and the crown, have fallen
    // r: half width; body: height of the walls; tall: height of the whole
    const g = new Geo(), rings = (L, P0) => { for (let i = 0; i + 1 < L.length; i++) for (let j = 0; j < P0.length; j++) { const a = P0[j], b = P0[(j + 1) % P0.length], [r0, z0] = L[i], [r1, z1] = L[i + 1]; g.quad([a[0] * r0, a[1] * r0, z0], [b[0] * r0, b[1] * r0, z0], [b[0] * r1, b[1] * r1, z1], [a[0] * r1, a[1] * r1, z1]); } };
    const storey = (r0, r1, z0, H, foot) => { const at = t => z0 + H * t; rings([[r0 * 1.05, z0], [r0 * 1.05, at(foot * .5)], [r0, at(foot)], [r0, at(.60)], [r0 * 1.05, at(.65)], [r0 * 1.02, at(.70)], [r0 * 1.11, at(.79)], [r0 * 1.11, at(.86)], [r0 * 1.03, at(.92)], [r1 * 1.05, at(1)]], RED); };
    const flame = (x, y, h, a, tallness, wide) => { const l = new Geo(); leaf(l, [0, 0], [0, 1], tallness, wide, 0, wide * .5); g.add(l, { x, y, z: h, rot: a }); };
    const crownAt = body + (tall - body) * .74, R = Array.from({ length: floors + 1 }, (_, i) => r * (1 - .50 * (i / floors) ** 1.55)), W = Array.from({ length: floors }, (_, i) => 1.18 - .36 * i / (floors - 1)), sum = W.reduce((a, b) => a + b, 0);
    if (hollow) rings([[r, body * .60], [r * 1.05, body * .65], [r * 1.02, body * .70], [r * 1.11, body * .79], [r * 1.11, body * .86], [r * 1.03, body * .92], [R[0] * .97 * 1.05, body]], RED); else storey(r, R[0] * .97, 0, body, .12); let h = body;
    for (let i = 0; i < floors; i++) {
      if (lost && i >= floors - lost) { g.cap(RED.map(([a, b]) => [a * R[i] * .97, b * R[i] * .97]), h); const q = random(41); for (let k = 0; k < 26; k++) { const a = q() * TAU, d = R[i] * .8 * Math.sqrt(q()), w = .3 + q() * .5; g.box(Math.cos(a) * d - w, Math.cos(a) * d + w, Math.sin(a) * d - w * .7, Math.sin(a) * d + w * .7, h - .1, h + .2 + q() * .9 * (1 - d / R[i] / 1.2)); } return g; }
      const H = (crownAt - body) * W[i] / sum, k = R[i] * .97; storey(k, R[i + 1] * .97, h, H, .1);
      for (const [n, p] of RED.entries()) { const m = Math.hypot(...p), a = Math.atan2(p[1], p[0]) + Math.PI / 2; if (!plain && n % 9 % 2 === 0) flame(p[0] * k * 1.08, p[1] * k * 1.08, h + H * .84, a, H * .44, k * .085 / m); }
      for (let q = 0; q < 4; q++) { const a = q * Math.PI / 2, [x, y] = turn(0, -k * 1.03, a), face = new Geo().slab([[-.42 * k, 0], [.42 * k, 0], [.44 * k, H * .52], [.27 * k, H * .74], [0, H * 1.06], [-.27 * k, H * .74], [-.44 * k, H * .52]], 'x', -.05 * k, .16 * k); if (!plain) { face.box(-.2 * k, .2 * k, -.09 * k, 0, H * .05, H * .5); leaf(face, [0, H * .56], [0, 1], H * .36, .1 * k, -.05 * k, .05 * k); } g.add(face, { x, y, z: h, rot: a }); }
      h += H;
    }
    const c = R[floors] * .93, T = tall - crownAt, at = t => crownAt + T * t; // the crown
    g.lathe([[c * .98, at(0)], [c * 1.10, at(.10)], [c * 1.05, at(.24)], [c * .84, at(.30)], [c * .88, at(.38)], [c * .78, at(.50)], [c * .58, at(.55)], [c * .58, at(.62)], [c * .44, at(.72)], [c * .26, at(.77)], [c * .20, at(.86)], [c * .09, at(.93)], [0, at(1)]], plain ? 14 : 24);
    if (!plain) for (const [k, t, n, s] of [[1.08, .06, 16, .30], [.88, .32, 14, .25], [.60, .56, 10, .2]]) for (let i = 0; i < n; i++) { const a = (i + .5) / n * TAU; flame(Math.cos(a) * c * k, Math.sin(a) * c * k, at(t), a + Math.PI / 2, T * s, c * .19); }
    return g;
  };

  // Broad steps facing local south, from the edge down; and the slope a visitor walks on.
  const steps = (el, mat, x, y, rot, w, high, low, tread = .32, walk = true) => {
    const n = Math.max(2, Math.ceil((high - low) / .24)), g = new Geo(), rise = (high - low) / n; for (let i = 0; i < n; i++) g.box(-w, w, -(i + 1) * tread, -i * tread + .02, low - .3, high - (i + 1) * rise + .001);
    for (const s of [-1, 1]) { const a = s < 0 ? -w - .5 : w; g.box(a, a + .5, -n * tread * .55, 0, low - .3, high - .03).box(a, a + .5, -n * tread, -n * tread * .55, low - .3, low + (high - low) * .5); } S.mesh(el, mat).add(g, { x, y, rot }); if (!walk) return;
    const [a, b] = turn(-w, -n * tread, rot), [c, d] = turn(w, 0, rot), side = Math.abs(Math.sin(rot)) > .5, up = side ? c > a : d > b; S.ramp(x + Math.min(a, c), x + Math.max(a, c), y + Math.min(b, d), y + Math.max(b, d), side ? 'x' : 'y', up ? low : high, up ? high : low);
  };
  // ---------- halls one can walk through ----------
  // Several halls on one floor, joined where they cross. Walls are cut open for doors, windows and rows of pillars; the ceiling is flat and of wood.
  // part: { x, y, r: 0 or a quarter turn, L, w: half width, wall, rise, ends: [low end, high end], sides: [right, left], doors: [[along, side]], base, room, rows }
  // ends: 0 nothing, 1 a door, 'blind' a false door, { v, w } a door beside the middle. sides: 'windows', 'false', 'pillars' or 0.
  const suite = (el, h, ceil, parts, towers = []) => {
    const solids = [], holes = [], lids = [], O = parts.map(p => { const s = p.r ? [p.w, p.L / 2] : [p.L / 2, p.w]; return [p.x - s[0], p.x + s[0], p.y - s[1], p.y + s[1]]; });
    const inside = (x, y, me) => O.some((q, i) => i !== me && x > q[0] && x < q[1] && y > q[2] && y < q[3]), swell = ([a, b, c, d], k, z0, z1) => solids.push([a - k, b + k, c - k, d + k, h + z0, h + z1]);
    parts.forEach((p, me) => {
      const { x, y, r, L, w, wall, rise, ends = [1, 1], sides = ['windows', 'windows'], doors = [], base = 0, rows = 0, windows = 3 } = p, t = .6, room = p.room || w - t, at = (u, v) => { const [a, b] = turn(u, v, r); return [x + a, y + b]; };
      const B = (u0, u1, v0, v1, z0, z1) => { const [a, b] = at(u0, v0), [c, d] = at(u1, v1); return [Math.min(a, c), Math.max(a, c), Math.min(b, d), Math.max(b, d), h + z0, h + z1]; }, q = O[me];
      swell(q, 0, 0, wall); for (const [k, a, b] of [[.16, 0, .28], [.08, .28, .46], [.12, .46, .54], [.04, .54, .66], [.08, wall - .84, wall - .7], [.14, wall - .42, wall - .26], [.28, wall - .26, wall]]) swell(q, k, a, b);
      const e = [-1, 1].map(s => inside(...at(s * (L / 2 + .15), 0), me));
      const slim = [-1, 1].map(s => { const [a, b] = at(s * (L / 2 + .15), 0), side = parts.filter((o, i) => i !== me && o.r === r && a > O[i][0] && a < O[i][1] && b > O[i][2] && b < O[i][3]).map(o => o.room || o.w - t); return side.length ? Math.min(room, Math.max(...side)) : room; }); // a wide hall that runs into a narrow one ends in a wall on both sides of the opening
      const rooms = [B(-L / 2 + (e[0] && slim[0] === room ? 0 : t), L / 2 - (e[1] && slim[1] === room ? 0 : t), -room, room, 0, ceil)]; if (e[0] && slim[0] < room) rooms.push(B(-L / 2, -L / 2 + t + .01, -slim[0], slim[0], 0, ceil)); if (e[1] && slim[1] < room) rooms.push(B(L / 2 - t - .01, L / 2, -slim[1], slim[1], 0, ceil));
      for (const q of rooms) { holes.push(q); lids.push([...q.slice(0, 4), h + ceil - .1, h + ceil + .05]); } for (let i = 0, n = Math.round((L - 1.2) / 1.6); i <= n; i++) { const u = (i / n - .5) * (L - 1.4); if ([-.4, 0, .4].every(o => !inside(...at(u + o, room - .05), me) && !inside(...at(u + o, .05 - room), me))) S.mesh(el, 'wood').box(...B(u - .06, u + .06, -room, room, ceil - .19, ceil - .09)); }
      vaultAt(el, x, y, h + wall, r, L - .3, w + .3, rise);
      for (const s of [-1, 1]) {
        const k = s > 0 ? 1 : 0, d = ends[k], turned = r + s * H2, up = Math.min(2.5, wall * .56);
        if (d) gableAt(el, ...at(s * (L / 2 + .06), 0), h + wall - .02, turned, w + .25, rise * 1.42);
        if (d && !e[k]) { const v = d.v || 0, dw = d.w || Math.min(.95, w * .36); doorAt(el, ...at(s * (L / 2 + .02), v), h, turned, dw, up, d === 'blind' ? 'blind' : 'open'); if (d !== 'blind') holes.push(s > 0 ? B(L / 2 - t - .01, L / 2 + .4, v - dw, v + dw, 0, up) : B(-L / 2 - .4, -L / 2 + t + .01, v - dw, v + dw, 0, up)); }
        const side = sides[k], face = s > 0 ? Math.PI : 0, cut = (u, half, z0, z1, out) => holes.push(s > 0 ? B(u - half, u + half, room - .01, w + out, z0, z1) : B(u - half, u + half, -w - out, -room + .01, z0, z1)), clear = (u, m) => [-m, 0, m].every(o => !inside(...at(u + o, s * (w + .15)), me)), own = doors.filter(q => q[1] === s), away = (u, m) => own.every(q => Math.abs(q[0] - u) > m);
        for (const [u] of own) { doorAt(el, ...at(u, s * (w + .02)), h, r + face, .75, up, 'open'); cut(u, .75, 0, up, .4); }
        if (side === 'pillars') { const n = Math.max(1, Math.round((L - 1) / 2.3)), g = (L - 1) / n; for (let i = 0; i < n; i++) { const u = (i + .5 - n / 2) * g; if (clear(u, g / 2) && away(u, 2)) cut(u, g / 2 - .24, 0, Math.min(2.9, ceil - .5), .4); } }
        else if (side) { const n = Math.floor((L - 1.5) / windows), k1 = Math.min(1.2, (ceil - .4 - wall * .24) / 1.6); for (let i = 0; i < n; i++) { const u = (i + .5 - n / 2) * windows; if (!clear(u, .9) || !away(u, 2.1)) continue; windowAt(el, ...at(u, s * w), h + wall * .24, r + face, k1, false); if (side === 'windows') cut(u, .62 * k1, wall * .24, wall * .24 + 1.5 * k1, .001); } }
      }
      if (rows) for (let i = 0, n = Math.max(1, Math.round((L - 1) / 2.3)); i <= n; i++) for (const s of [-1, 1]) { const [a, b] = at((i - n / 2) * (L - 1) / n, s * rows); // in line with the pillars of the wall
        if ([-.5, .5].some(o => [-.5, .5].some(m => inside(a + o, b + m, me)))) continue; put(el, 'smooth', 'inner' + ceil, K.pillar(.36, ceil - .1), { x: a, y: b, z: h, rot: 0 }, () => new Geo().box(-.18, .18, -.18, .18, 0, ceil - .1), 26); S.post(a, b, .2, h, h + ceil); }
      const out = base ? 1.45 : 0; if (base) { const f = base / 2.45, m = moulding(S.mesh(el, 'sandstone'), rect(...q), STEP.slice(0, 17).map(([d, u]) => [1.5 - d, h - base + u * f])); S.mesh(el, 'sandstone').cap(m(1.4), h); S.solid(q[0] - 1.35, q[1] + 1.35, q[2] - 1.35, q[3] + 1.35, h - base - .5, h - .3); }
      S.floor(q[0] - out, q[1] + out, q[2] - out, q[3] + out, h);
    });
    for (const { x, y, r, body } of towers) for (const [a, b] of [[1, .4], [.9, .6], [.77, .77], [.6, .9], [.4, 1]]) { const q = [x - r * a, x + r * a, y - r * b, y + r * b]; swell(q, 0, 0, body * .62); swell(q, .16, 0, .28); swell(q, .08, .28, .66); }
    const walls = carve(solids, holes, { lo: h + .7, hi: h + 1.9 }); S.mesh(el, 'sandstone').add(walls.geo); for (const [a, b, c, d] of walls.stops) S.solid(a, b, c, d, h, h + 4);
    S.mesh(el, 'wood').add(carve(lids, [], { base: false }).geo);
  };

  // Balustrade shaped as a snake's body on blocks.
  const naga = (el, x0, y0, x1, y1, h) => { const L = Math.hypot(x1 - x0, y1 - y0), n = Math.max(1, Math.round(L / 2.4)), rot = Math.atan2(y1 - y0, x1 - x0); S.mesh(el, 'smooth').bar([[x0, y0, h + .72], [x1, y1, h + .72]], .19, 7); for (let i = 0; i <= n; i++) put(el, 'smooth', 'block', () => new Geo().box(-.24, .24, -.2, .2, 0, .56), { x: x0 + (x1 - x0) * i / n, y: y0 + (y1 - y0) * i / n, z: h, rot }); S.nav.bars ||= []; S.nav.bars.push({ l: [x0, y0, x1, y1, .15], z: h - .1, h: h + 1 });
    for (const [x, y, r] of [[x0, y0, rot + Math.PI / 2 + Math.PI], [x1, y1, rot + Math.PI / 2]]) put(el, 'smooth', 'heads', () => { const g = new Geo(); for (let i = 0; i < 7; i++) { const a = (i - 3) * .3; leaf(g, [Math.sin(a) * .3, .55 + .1 * Math.cos(a)], [Math.sin(a), Math.cos(a)], .74 - .04 * Math.abs(i - 3), .12, -.02, .13); } g.slab(Array.from({ length: 15 }, (_, i) => { const a = (i / 14 - .5) * 2.5; return [Math.sin(a) * .92, .5 + Math.cos(a) * (.92 + .1 * Math.cos(a * 2))]; }).concat([[-.3, .1], [.3, .1]]).reverse(), 'x', .02, .13); return g.ball(0, .05, .62, .3, .22, .4, 8, 6); }, { x, y, z: h, rot: r }); };

  // ---------- the level ground, cut open for ponds and moat; beyond it, the hills ----------
  const g = S.mesh('ground', 'ground'), holes = [], homes = [], rnd = random(77), [bx, by] = land.inner;
  { // homes on the grid: a mound every 50 m or so, its pond to the north-east
    const mx = (HOME.mound[0] + HOME.mound[1]) / 2, my = (HOME.mound[2] + HOME.mound[3]) / 2, ways = [-463, -407, -355, -299, -142, 15.5, 129];
    for (const side of [-1, 1]) for (let j = 0; j < 5; j++) for (let i = -8; i <= 10; i++) { const x = mx + 52 * i + (i ? rnd() * 5 - 2.5 : 0), y = side * (-my + 50 * j) + (side > 0 ? -8 : 0) + rnd() * 4 - 2; if (side < 0 && !i && !j) continue; if (ways.some(w => Math.abs(w - x) < 16) || x < -515 || x > 462 || Math.abs(y) > 382) continue; homes.push({ x, y, pond: [x + 28, y + 23], house: rnd() < .8, rot: rnd() < .5 ? 0 : Math.PI, k: .9 + rnd() * .15 }); }
  }
  for (const h of homes) holes.push([h.pond[0] - 7, h.pond[0] + 7, h.pond[1] - 6.5, h.pond[1] + 6.5]); holes.push(HOME.pond, ...PONDS);
  const [o0, o1, o2, o3] = MOAT.out, [i0, i1, i2, i3] = MOAT.in, [w0, w1] = MOAT.west, [e0, e1] = MOAT.east, water = [[o0, i0, w1, i3], [o0, i0, i2, w0], [i1, o1, e1, i3], [i1, o1, i2, e0], [o0, o1, i3, o3], [o0, o1, o2, i2]];
  { // strips from south to north, each cut where a hole lies
    const open = [...(S.has('homes') ? homes.map(h => [h.pond[0] - 7, h.pond[0] + 7, h.pond[1] - 6.5, h.pond[1] + 6.5]) : []), HOME.pond, ...(S.has('precinct') ? PONDS : [])]; // a pond that is not there in this age leaves no hole in the ground
    const all = [...open, ...water, [EDGE.west, EDGE.east, EDGE.south, EDGE.north]], ys = [...new Set([-by, by, ...all.flatMap(q => [q[2], q[3]])])].filter(v => Math.abs(v) <= by).sort((p, q) => p - q);
    for (let j = 0; j + 1 < ys.length; j++) { const [c, d] = [ys[j], ys[j + 1]], cut = all.filter(q => q[2] < d - 1e-6 && q[3] > c + 1e-6).sort((p, q) => p[0] - q[0]); let x = -bx; for (const q of [...cut, [bx, bx]]) { if (q[0] > x + 1e-6) g.quad([x, c, z], [q[0], c, z], [q[0], d, z], [x, d, z]); x = Math.max(x, q[1]); } }
    g.quad([EDGE.west, EDGE.south, 0], [EDGE.east, EDGE.south, 0], [EDGE.east, EDGE.north, 0], [EDGE.west, EDGE.north, 0]);
  }
  { const { xs, ys, h } = land, W = xs.length, id = h.map((r, j) => r.map((v, i) => { const s = (a, b, c, d) => (h[c]?.[a] ?? v) - (h[d]?.[b] ?? v), nx = -s(i + 1, i - 1, j, j) / ((xs[i + 1] ?? xs[i]) - (xs[i - 1] ?? xs[i])), ny = -s(i, i, j + 1, j - 1) / ((ys[j + 1] ?? ys[j]) - (ys[j - 1] ?? ys[j])), l = Math.hypot(nx, ny, 1); return g.vert(xs[i], ys[j], z + v, nx / l, ny / l, 1 / l); }));
    for (let j = 0; j + 1 < ys.length; j++) for (let i = 0; i + 1 < W; i++) if (!(xs[i] >= -bx && xs[i + 1] <= bx && ys[j] >= -by && ys[j + 1] <= by)) g.i.push(id[j][i], id[j][i + 1], id[j + 1][i + 1], id[j][i], id[j + 1][i + 1], id[j + 1][i]);
    S.nav.terrain = { xs: [-1500, 1500], ys: [-1500, 1500], h: [[z, z], [z, z]] }; } // the plain is level; no survey heights are used near the temple

  // ---------- the terrace of the temple ----------
  const T = [[EDGE.west, EDGE.south], [EDGE.east, EDGE.south], [EDGE.east, EDGE.north], [EDGE.west, EDGE.north]], face = S.mesh('terrace', 'sandstone');
  moulding(face, T, [[.5, z - .2], [.5, z + .18], [.32, z + .26], [.32, z + .74], [.44, z + .86], [.44, .03], [-.55, .03], [-.55, -.05]]); S.nav.courts.push({ poly: T, z: 0 });
  for (const [x, w] of [[15.5, 4.6], [-139, 3.6], [124.5, 3.6]]) { steps('terrace', 'sandstone', x, EDGE.south - .45, 0, w, 0, z); steps('terrace', 'sandstone', x, EDGE.north + .45, Math.PI, w, 0, z); } steps('terrace', 'sandstone', EDGE.east + .45, 0, Math.PI / 2, 3.6, 0, z);
  for (const [x, w] of [[15.5, 4.6], [-139, 3.6], [124.5, 3.6]]) { S.floor(x - w, x + w, EDGE.south - .46, EDGE.south + .3, 0); S.floor(x - w, x + w, EDGE.north - .3, EDGE.north + .46, 0); } S.floor(EDGE.east - .3, EDGE.east + .46, -3.6, 3.6, 0);

  // ---------- paths of trodden earth: raised a little in the middle, ragged at the sides ----------
  const soft = waves(4), PATHS = [], path = (L, w, h) => { PATHS.push([L, w]); // L: corner points
    const pts = []; for (let i = 0; i + 1 < L.length; i++) { const [a, b] = [L[i], L[i + 1]], n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 3.6); for (let k = i ? 1 : 0; k <= n; k++) pts.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n]); }
    S.mesh('ground', 'way').sheet(4, pts.length - 1, (u, v) => { const i = Math.round(v * (pts.length - 1)), p = pts[i], a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, s = 2 * u - 1, k = w * s * (.78 + .5 * soft(p[0] * .37 + 9 * Math.sign(s), p[1] * .37)) , e = Math.abs(s); return [p[0] + (b[1] - a[1]) / l * k, p[1] - (b[0] - a[0]) / l * k, h + (e > .99 ? -.03 : .035 + .05 * (1 - e))]; });
  };
  const yS = EDGE.south - 2.4, yN = EDGE.north + 2.4;
  path([[-176, -106.2], [140, -105.6]], 1.7, 0); path([[-176, 107], [140, 107]], 1.7, 0); path([[139, -105.6], [139, 107]], 1.5, 0); path([[15.5, -104], [15.5, EDGE.south]], 2.2, 0); path([[-139, -106], [-139, EDGE.south]], 1.5, 0); path([[-98.9, -106], [-98.9, -101]], 1.2, 0); path([[13, 106], [13, EDGE.north]], 1.8, 0);
  path([[15.5, yS], [15.5, -394]], 2.4, z); path([[-139, yS], [-142, -392]], 2, z); path([[124.5, yS], [129, -392]], 2, z); path([[-500, -149], [-139, -150.5], [15, -148.5], [129, -150], [455, -148]], 2, z);
  path([[13, yN], [12, 396]], 2.4, z); path([[-139, yN], [-142, 385]], 2, z); path([[124.5, yN], [127, 385]], 2, z); path([[-500, 151], [-139, 152], [15, 150], [129, 151], [455, 150]], 2, z);
  for (const x of [-463, -407, -355, -299]) { path([[x, -11], [x + 4, -392]], 1.5, z); path([[x, 9], [x + 3, 385]], 1.5, z); }
  path([[11, -149], [-20, -152], [-44, -166.4], [-58, -166.4]], .9, z); // the way to the home we visit
  for (const h of homes) path([[h.x, h.y - 13], [h.x + 1, h.y - 18], [h.x + (rnd() - .5) * 8, h.y - (h.y < 0 ? 26 : 25)]], .55, z);

  // ---------- the rest of the first gallery ----------
  const half_built = !S.has('temple'), el = half_built ? 'rising' : 'temple', ruin = S.phase === 'after'; /* the towers of the second gallery and of the west gate have lost their tops */ S.hush = half_built;
  const wing = (el, x, y, rot, L, low = 0) => { // as the south gallery: solid wall on the court side, open rows of pillars outside
    const Y = v => v - K.N, sec = q => q.map(([a, b]) => [Y(a), b]), B = new Geo(), F = new Geo(), O = new Geo(), run = (m, q) => m.slab(sec(q), 'y', -L / 2, L / 2), top = P + 4.3, sill = P + 3.24;
    run(B, [...STEP.map(([d, h]) => [K.SO + d, h]), [K.N + .9, P], ...STEP.filter(([d]) => d < .6).reverse().map(([d, h]) => [K.N + .9 - d, h])]); run(B, [[K.wallFace, P], [K.N, P], [K.N, top], [K.wallFace, top]]);
    run(B, [[K.outer, P + 2.02], [K.outer, P + 2.3], [K.outerS, P + 2.3], [K.outerS, P + 2.02]]); run(B, [[K.innerS, P + 2.8], [K.inner, P + 2.8], [K.inner + .2, sill + .7], [K.inner + .2, top], [K.innerS - .2, top], [K.innerS, top - .6]]);
    run(F, [[K.wallFace, P], [K.wallFace - .12, P], [K.wallFace - .12, P + .3], [K.wallFace - .05, P + .75], [K.wallFace, P + .81]]);
    run(F, [[K.wallFace, sill], [K.wallFace - .06, sill + .03], [K.wallFace - .06, sill + .12], [K.wallFace - .12, sill + .18], [K.wallFace - .12, sill + .3], [K.wallFace - .05, sill + .36], [K.wallFace - .05, sill + .6], [K.wallFace - .16, sill + .7], [K.wallFace - .16, sill + .84], [K.wallFace - .24, sill + .94], [K.wallFace - .24, top], [K.wallFace, top]]);
    { const C = new Geo(); run(C, [[K.inner + .2, top - .05], [K.wallFace - .24, top - .05], [K.wallFace - .24, top], [K.inner + .2, top]]); for (let i = 0, n = Math.round(L / 1.6); i < n; i++) { const u = (i + .5) * L / n - L / 2; C.box(u - .05, u + .05, Y(K.inner + .2), Y(K.wallFace - .24), top - .13, top - .05); } S.mesh(el, 'wood').add(C, { x, y, z: low, rot }); }
    const V = ogive(K.innerS - .3, K.N + .3, top, 1.7), A = half(K.outerS - .3, K.innerS, P + 2.3, .92), under = half(K.outer, K.innerS, P + 2.3, .64); run(O, V); run(O, [...A, ...[...under].reverse()]);
    for (const [m, q] of [['sandstone', B], ['smooth', F], ['roof', O]]) S.mesh(el, m).add(q, { x, y, z: low, rot });
    const at = (u, v) => { const [a, b] = turn(u, Y(v), rot); return { x: x + a, y: y + b, rot }; }, n = Math.round(L / 2.11), box = (w, h) => () => new Geo().box(-w / 2, w / 2, -w / 2, w / 2, 0, h);
    for (let i = 0; i <= n; i++) for (const [h, v] of [[2.8, (K.inner + K.innerS) / 2], [2.02, (K.outer + K.outerS) / 2]]) put(el, 'smooth', 'pillar' + h, K.pillar(.4, h), { ...at(-L / 2 + .25 + (L - .5) * i / n, v), z: P + low }, box(.4, h), 26);
    const c = (K.innerS + K.N) / 2, w = (K.N - K.innerS) / 2 + .3, m = Math.round(L / .34); for (let i = 0; i < m; i++) { const u = (i + .5) * L / m - L / 2; put(el, 'roof', 'rib', rib(5), { ...at(u, c), z: top + low, s: [1, w, 1.7] }, none, 85); put(el, 'roof', 'low-rib', () => { const e = new Geo(), Q = A.map(([a, b]) => [a - K.innerS, b - P - 2.3]); for (let i = 0; i + 1 < Q.length; i++) { const a = Q[i], b = Q[i + 1]; e.quad([0, a[0], a[1] + .06], [-.085, ...a], [-.085, ...b], [0, b[0], b[1] + .06]).quad([.085, ...a], [0, a[0], a[1] + .06], [0, b[0], b[1] + .06], [.085, ...b]); } return e; }, { ...at(u, K.innerS), z: P + 2.3 + low }, none, 70); for (const [v, h] of [[K.innerS - .3, top], [K.outerS - .3, P + 2.3]]) put(el, 'roof', 'eave', eaveLeaf, { ...at(u, v), z: h - .04 + low, s: 1.2 }, none, 42); }
    const area = (v0, v1) => { const p = at(-L / 2, v0), q = at(L / 2, v1); return [Math.min(p.x, q.x), Math.max(p.x, q.x), Math.min(p.y, q.y), Math.max(p.y, q.y)]; };
    S.floor(...area(K.SO + .7, K.N), P + low); S.solid(...area(K.SO + .7, K.N), z, P + low - .3); S.solid(...area(K.wallFace, K.N), P + low, P + low + 4);
    for (let i = 0; i <= n; i++) for (const v of [(K.inner + K.innerS) / 2, (K.outer + K.outerS) / 2]) { const p = at(-L / 2 + .25 + (L - .5) * i / n, v); S.post(p.x, p.y, .24, P + low, P + low + 2.8); }
    return { long: L, at: (u, z, off = .015) => { const p = at(u - L / 2, K.wallFace - off); return [p.x, p.y, P + low + .82 + z]; } }; // a point on the wall, from its left end and the foot of its carving
  };
  const hell = wing(el, 57.225, -80.9, 0, 75.55); wing(el, -40.85, 82.2, Math.PI, 100.9); const north = wing(el, 56.7, 82.2, Math.PI, 76.6);
  const kuru = wing(el, -97.3, -55.75, -H2, 50.3), lanka = wing(el, -97.3, 53.825, -H2, 48.85), sea = wing(el, 99.8, -53.875, H2, 46.55); storyWalls(S, { hell: { ...hell, from: 5 }, sea, kuru, lanka }); const east = wing(el, 99.8, 53.825, H2, 48.85); if (S.has('later-wall')) laterWalls(S, { east, north });
  const stair = (e, x, y, rot, w, high = P, low = 0, tread) => steps(e, 'sandstone', x, y, rot, w, high, low, tread), G1 = { wall: 5.2, rise: 2.1, base: 3.2 }, beside = v => ({ v, w: .72 });
  // corner pavilions: two halls that cross, with a door to each gallery and a stair on each outer side
  suite(el, P, 4, [{ x: -100.8, y: 86.3, r: 0, L: 19, w: 3.6, ends: [1, beside(-1.8)], ...G1 }, { x: -98.6, y: 87.5, r: H2, L: 18.5, w: 3.6, ends: [beside(1.25), 1], ...G1 }]); stair(el, -111.7, 86.3, -H2, 1.3); stair(el, -98.6, 98.15, Math.PI, 1.3);
  suite(el, P, 4, [{ x: 104.5, y: 86.3, r: 0, L: 19, w: 3.6, ends: [beside(-1.8), 1], ...G1 }, { x: 102.3, y: 87.5, r: H2, L: 18.5, w: 3.6, ends: [beside(.2), 1], ...G1 }]); stair(el, 115.4, 86.3, H2, 1.3); stair(el, 102.3, 98.15, Math.PI, 1.3);
  suite(el, P, 4, [{ x: 104.5, y: -85.2, r: 0, L: 19, w: 3.6, ends: [beside(1.9), 1], ...G1 }, { x: 102.3, y: -86.4, r: H2, L: 18.5, w: 3.6, ends: [1, beside(.2)], ...G1 }]); stair(el, 115.4, -85.2, H2, 1.3); stair(el, 102.3, -97.05, 0, 1.3);
  suite(el, P, 4, [{ x: 14, y: 93, r: H2, L: 24, w: 4.4, doors: [[-8.5, -1], [-8.5, 1]], ...G1 }, { x: 14, y: 93, r: 0, L: 15, w: 3.4, ends: ['blind', 'blind'], ...G1 }]); stair(el, 14, 79.6, 0, 1.6); stair(el, 14, 106.4, Math.PI, 1.6); // north gate
  suite(el, P, 4, [{ x: 104, y: -.6, r: H2, L: 60, w: 3.6, ends: [beside(1.95), beside(1.95)], ...G1 }, { x: 107.6, y: -.6, r: 0, L: 21, w: 4.2, ...G1, wall: 6, rise: 2.5 }, ...[-24.2, 23.35].map(y => ({ x: 105.6, y, r: 0, L: 18, w: 3.2, ...G1 }))]); // east gates
  stair(el, 95.7, -.6, -H2, 1.6); for (const y of [-24.2, 23.35]) { stair(el, 95.2, y, -H2, 1.3); stair(el, 116, y, H2, 1.3); }
  stair(el, 14.15, -80.8, Math.PI, 1.2); // the middle gate of the south side opens to the court
  // West gates, and behind them the covered cross round four tanks (Glaize): a wide nave with side aisles, and a closed gallery north and south.
  const CX = -74.5, CY = [-24.2, -.2, 23.35], DK = [-97, -55.4, -31, 30], TANK = 1.5, tanks = [[-95.4, CX - 4.1], [CX + 4.1, -61.4]].flatMap(([a, b]) => [[a, b, CY[0] + 3.9, CY[1] - 3.9, 1], [a, b, CY[1] + 3.9, CY[2] - 3.9, -1]]);
  suite(el, P, 4, [{ x: -102, y: -.6, r: H2, L: 60, w: 3.6, ends: [beside(-2.05), beside(-2.05)], ...G1 }, { x: -105.6, y: -.6, r: 0, L: 21, w: 4.2, ...G1, wall: 6, rise: 2.5 }, ...[CY[0], CY[2]].map(y => ({ x: -103.6, y, r: 0, L: 18, w: 3.2, ...G1 })),
    ...CY.map((y, i) => ({ x: -80, y, r: 0, L: 40, w: 3.6, wall: i === 1 ? 6.4 : 5.4, rise: 2.1, rows: i === 1 ? 1.75 : 0, sides: [i ? 'pillars' : 'false', i < 2 ? 'pillars' : 'false'] })), { x: CX, y: -.6, r: H2, L: 60, w: 3.6, wall: 6, rise: 2.1, rows: 1.75, sides: ['pillars', 'pillars'] }]);
  stair(el, -117.5, -.6, -H2, 1.6, P, 2.6); for (const y of [CY[0], CY[2]]) stair(el, -114, y, -H2, 1.3); stair(el, CX, DK[2], 0, 1.4); stair(el, CX, DK[3], Math.PI, 1.4);
  S.mesh(el, 'sandstone').add(carve([[...DK, 0, P], [DK[0], DK[1], DK[2] - .3, DK[3] + .3, 0, .5], [DK[0], DK[1], DK[2] - .2, DK[3] + .2, P - .4, P - .12]], tanks.flatMap(([a, b, c, d]) => [[a, b, c, d, P - .35, P], [a + .2, b - .2, c + .2, d - .2, P - .8, P - .35], [a + .1, b - .1, c + .1, d - .1, TANK + .35, P - .8], [a + .3, b - .3, c + .3, d - .3, TANK, TANK + .35]])).geo);
  for (const [c, d] of [[DK[2], tanks[0][2]], [tanks[0][3], tanks[1][2]], [tanks[1][3], DK[3]]]) S.floor(DK[0], DK[1], c, d, P); for (const [a, b] of [[DK[0], tanks[0][0]], [tanks[0][1], tanks[2][0]], [tanks[2][1], DK[1]]]) S.floor(a, b, tanks[0][2], tanks[1][3], P);
  for (const [a, b, c, d, s] of tanks) { S.floor(a, b, c, d, TANK); stair(el, (a + b) / 2, s > 0 ? d : c, s > 0 ? 0 : Math.PI, .8, P, TANK); }
  for (const y of CY) { // stairs to the second level, under roofs that climb in three steps
    stair(el, -54.8, y, -H2, 1.35, HIGH2, P, .195); for (const s of [-1, 1]) S.solid(-60, -54.9, y + s * 2.15 - .3, y + s * 2.15 + .3, P, HIGH2 + 2.5);
    for (let i = 0; i < 3; i++) { const x = -59 + i * 1.85, f = P + 2.2 * (i + 1); for (const s of [-1, 1]) { const v = y + s * 2.15; S.mesh(el, 'sandstone').box(x - .93, x + .93, v - .3, v + .3, P, f + 2.7); S.mesh(el, 'smooth').box(x - .93, x + .93, v - .4, v + .4, f + 2.5, f + 2.7); } vaultAt(el, x, y, f + 2.7, 0, 1.86, 2.6, 1.7); gableAt(el, x - .93, y, f + 2.68, -H2, 2.6, 2.5); }
  }
  const library = (e, x, y, h, base, L, w, M, v, wall) => cross(e, x, y, 0, L, w, M, v, h + base, wall, 1.9, { base, windows: 2.4 }); for (const y of [-67, 67.8]) library(el, -75.5, y, 0, 4.2, 26, 3.2, 15, 2.6, 4.4);

  // ---------- the second gallery with its corner towers, then the high pyramid ----------
  const base = (a, b, c, d, prof, top) => { const Q = moulding(S.mesh(el, 'sandstone'), rect(a, b, c, d), prof); S.mesh(el, 'sandstone').cap(Q(prof[prof.length - 1][0]), top); };
  S.hush = false; base(-53, 67.2, -50, 51.6, [[2.6, .4], [2.6, 1.6], [2.1, 2.3], [1.9, 3.4], [1.9, 4.6], [2.3, 5.3], [2.3, 5.9], [1.5, 6.8], [1.3, 7.8], [1.3, 8.6], [1.7, 9.2], [1.7, HIGH2]], HIGH2);
  S.hush = half_built; const C2 = [[-50.4, -47.2], [64.6, -47.2], [-50.4, 48.6], [64.6, 48.6]], g2 = { w: 1.85, wall: 4.4, rise: 1.8, windows: 3.1 }, a2 = { w: 3, wall: 5, rise: 2.1 }, c2 = { L: 8, w: 2.6, wall: 5, rise: 2 };
  suite(el, HIGH2, 3.4, [ // closed to the outside, where the windows are false; barred windows to the court
    { x: 7.2, y: -47.2, r: 0, L: 112, sides: ['false', 'windows'], ...g2 }, { x: 7.2, y: 48.6, r: 0, L: 112, sides: ['windows', 'false'], ...g2 }, { x: -50.4, y: .6, r: H2, L: 94, sides: ['windows', 'false'], ...g2 }, { x: 64.6, y: .6, r: H2, L: 94, sides: ['false', 'windows'], ...g2 },
    ...C2.flatMap(([x, y]) => [{ x, y, r: 0, ...c2, ends: [x < 0 ? 'blind' : 1, x < 0 ? 1 : 'blind'] }, { x, y, r: H2, ...c2, ends: [y < 0 ? 'blind' : 1, y < 0 ? 1 : 'blind'] }]),
    ...CY.map(y => ({ x: -47.9, y, r: 0, L: 12.8, ...a2 })), { x: 14.6, y: -47.4, r: H2, L: 7.8, ends: ['blind', 1], ...a2 }, { x: 14.6, y: 48.8, r: H2, L: 7.8, ends: [1, 'blind'], ...a2 }, { x: 64.75, y: 0, r: 0, L: 7.6, ends: [1, 'blind'], ...a2 }], C2.map(([x, y]) => ({ x, y, r: 3.7, body: 7.6 })));
  for (const [x, y] of C2) put(el, 'sandstone', 'tower2', tower(3.7, 7.6, 19.5, 4, false, true, ruin && 3), { x, y, z: HIGH2, rot: 0 }, tower(3.7, 7.6, 19.5, 4, true, true, ruin && 3), 120);
  S.hush = false; S.floor(-54.9, 68.9, -51.7, 53.3, HIGH2); if (half_built) { S.solid(-55.2, 11.5, -52.2, 53.8, z, 7.6); S.solid(19.5, 69.4, -52.2, 53.8, z, 7.6); } else S.solid(-55.2, 69.4, -52.2, 53.8, z, 7.6);
  S.hush = half_built; for (const y of [-15.4, 13.6]) library(el, -33.4, y, HIGH2, 1.4, 17, 2.1, 11, 1.8, 3);
  S.hush = false; const cx = 14.1, X3 = [-17.6, 45.8], Y3 = [-31.8, 31.8]; // the third level
  base(...X3, ...Y3, [[4.3, HIGH2], [4.3, HIGH2 + .7], [3.9, HIGH2 + 1.1], [3.5, HIGH2 + 1.9], [3.5, HIGH2 + 2.7], [3.8, HIGH2 + 3.1], [3.8, HIGH2 + 3.7], [3.3, HIGH2 + 4.3], [3.2, HIGH2 + 5.1], [2.0, HIGH2 + 5.1], [2.0, HIGH2 + 5.8], [1.6, HIGH2 + 6.2], [1.3, HIGH2 + 7], [1.3, HIGH2 + 8.1], [1.7, HIGH2 + 8.6], [1.7, HIGH2 + 9.3], [1.1, HIGH2 + 9.8], [.9, HIGH3]], HIGH3);
  const C3 = [[-11, -25.4], [39, -25.4], [-11, 25.4], [39, 25.4]], climb = () => { const q = new Geo(), n = 36, H = HIGH3 - HIGH2, D = 5.4; for (let i = 0; i < n; i++) q.box(-1.9, 1.9, -D + (i / n) * D, 3, H * i / n, H * (i + 1) / n); for (const s of [-1, 1]) for (let i = 0; i < 4; i++) q.box(s < 0 ? -2.7 : 1.9, s < 0 ? -1.9 : 2.7, -D - .3 + i / 4 * D, 3, H * i / 4, H * (i + 1) / 4 - (i > 2 ? .1 : 0)); return q; };
  for (const [r, out, L] of [[0, -Y3[0], [-11, cx, 39]], [Math.PI, Y3[1], [-11, cx, 39]]]) for (const x of L) put(el, 'sandstone', 'climb', climb, { x, y: r ? out + 1.2 : -out - 1.2, z: HIGH2, rot: r, s: x === cx ? [1.7, 1, 1] : 1 });
  for (const [r, x] of [[-H2, X3[0] - 1.2], [H2, X3[1] + 1.2]]) for (const y of [-25.4, 0, 25.4]) put(el, 'sandstone', 'climb', climb, { x, y, z: HIGH2, rot: r, s: y ? 1 : [1.7, r < 0 ? 1.6 : 1, 1] }); // the west stair is less steep: about 50 degrees (Glaize)
  S.hush = half_built; const g3 = { L: 58, w: 1.75, wall: 4.4, rise: 1.9, windows: 2.7 }, n3 = { w: 3.2, room: 2.45, wall: 4.8, rise: 2.4, sides: ['pillars', 'pillars'], rows: 1.35 };
  suite(el, HIGH3, 3.4, [ // open to both sides: windows outside, pillars to the four small courts
    { x: cx, y: -25.4, r: 0, sides: ['windows', 'pillars'], ...g3 }, { x: cx, y: 25.4, r: 0, sides: ['pillars', 'windows'], ...g3 }, { x: -11, y: 0, r: H2, sides: ['pillars', 'windows'], ...g3 }, { x: 39, y: 0, r: H2, sides: ['windows', 'pillars'], ...g3 },
    ...C3.flatMap(([x, y]) => [0, H2].flatMap(r => [{ x, y, r, L: 14, w: 2.9, wall: 4.8, rise: 2.1, windows: 9 }, { x, y, r, L: 12.6, w: 3.3, room: 2.3, wall: 6.8, rise: 2.4, windows: 9 }])),
    { x: cx, y: 0, r: 0, L: 65, ...n3 }, { x: cx, y: 0, r: H2, L: 64.4, ...n3 }, ...[0, H2].flatMap(r => [{ x: cx, y: 0, r, L: 27, w: 4.1, room: 2.45, wall: 8.2, rise: 2.9, sides: [0, 0] }, { x: cx, y: 0, r, L: 21, w: 4.6, room: 2.45, wall: 11.4, rise: 3.1, sides: [0, 0] }])],
    [...C3.map(([x, y]) => ({ x, y, r: 5.3, body: 9.6 })), { x: cx, y: 0, r: 7.7, body: 15.6 }]);
  for (const [x, y] of C3) put(el, 'sandstone', 'tower3', tower(5.3, 9.6, 43.3 - HIGH3, 4, false, true), { x, y, z: HIGH3, rot: 0 }, tower(5.3, 9.6, 43.3 - HIGH3, 4, true, true), 150); put(el, 'sandstone', 'tower1', tower(7.7, 15.6, 42, 4, false, true), { x: cx, y: 0, z: HIGH3, rot: 0 });
  // The chamber in the middle was open on four sides. The statue is gone; only a plain base stands here.
  { const q = new Geo(); for (const [r, a, b] of [[.95, 0, .16], [.85, .16, .3], [.7, .3, .42], [.62, .42, .7], [.7, .7, .8], [.85, .8, .92], [.95, .92, 1.08]]) q.box(-r, r, -r, r, a, b); S.mesh(el, 'smooth').add(q, { x: cx, y: 0, z: HIGH3 }); S.solid(cx - .9, cx + .9, -.9, .9, HIGH3, HIGH3 + 1.1); }
  S.hush = false; S.floor(X3[0] - 1.2, X3[1] + 1.2, Y3[0] - 1.2, Y3[1] + 1.2, HIGH3);
  { const [a, b, c, d] = [X3[0] - 3.9, X3[1] + 3.9, Y3[0] - 3.9, Y3[1] + 3.9], m = 3.3, stop = (...q) => S.solid(...q, HIGH2, HIGH2 + 5); // the foot of the pyramid, open where the four middle stairs climb
    stop(a, X3[0] - 1.3, c, -m); stop(a, X3[0] - 1.3, m, d); stop(X3[1] + 1.3, b, c, -m); stop(X3[1] + 1.3, b, m, d); stop(a, cx - m, c, Y3[0] - 1.3); stop(cx + m, b, c, Y3[0] - 1.3); stop(a, cx - m, Y3[1] + 1.3, d); stop(cx + m, b, Y3[1] + 1.3, d);
    const run = 5.4, w = 3.1; S.ramp(X3[0] - 1.2 - run * 1.6, X3[0] - 1.2, -w, w, 'x', HIGH2, HIGH3); S.ramp(X3[1] + 1.2, X3[1] + 1.2 + run, -w, w, 'x', HIGH3, HIGH2); S.ramp(cx - w, cx + w, Y3[0] - 1.2 - run, Y3[0] - 1.2, 'y', HIGH2, HIGH3); S.ramp(cx - w, cx + w, Y3[1] + 1.2, Y3[1] + 1.2 + run, 'y', HIGH3, HIGH2); }

  later(S, z, { P, HIGH3, wallFace: K.wallFace }); if (half_built) raising(S, z, { ...K, EDGE, HIGH2, HIGH3, moulding, rect });

  // ---------- the cross-shaped terrace, the entrance road, its libraries and pools ----------
  S.hush = !S.has('precinct'); const pre = 'precinct', deck = (a, b, c, d, lo, hi) => { const m = moulding(S.mesh(pre, 'sandstone'), rect(a, b, c, d), [[.45, lo], [.45, lo + .2], [.2, lo + .34], [.12, lo + .5], [.12, hi - .5], [.3, hi - .34], [.4, hi - .2], [.4, hi]]); S.mesh(pre, 'sandstone').cap(m(.4), hi); };
  for (const [a, b, c, d, h] of [[-161, -124.5, -4.6, 3.8, 2.4], [-147.2, -138, -11.2, 9.8, 2.4], [-168, -119, -8, 7.2, 1.2], [-151, -134, -16, 14.6, 1.2]]) { deck(a, b, c, d, 0, h); S.floor(a, b, c, d, h); } deck(-124.5, -112, -3.8, 3, 0, 2.6); S.floor(-124.5, -112, -3.8, 3, 2.6);
  steps(pre, 'sandstone', -168.4, -.4, -H2, 2.2, 1.2, 0); steps(pre, 'sandstone', -161.4, -.4, -H2, 2.2, 2.4, 1.2); S.floor(-168.5, -167.9, -2.6, 1.8, 1.2); S.floor(-161.5, -160.9, -2.6, 1.8, 2.4);
  for (const s of [-1, 1]) { const y = s < 0 ? -11 : 9.6; naga(pre, -160.6, s < 0 ? -4.3 : 3.5, -147.6, s < 0 ? -4.3 : 3.5, 2.4); naga(pre, -137.6, s < 0 ? -4.3 : 3.5, -124.8, s < 0 ? -4.3 : 3.5, 2.4); naga(pre, -146.8, y, -146.8, y - s * 5, 2.4); naga(pre, -138.4, y, -138.4, y - s * 5, 2.4); }
  const RD = [-523.1, EDGE.west, -5.5, 3.9]; deck(...RD, z, ROAD); S.floor(...RD, ROAD); const stops = [-518, -465, -410, -354.5, -299, -244];
  for (const x of stops) for (const s of [-1, 1]) { const y = s < 0 ? RD[2] : RD[3]; deck(x - 2.6, x + 2.6, s < 0 ? y - 3.6 : y, s < 0 ? y : y + 3.6, z, ROAD); S.floor(x - 2.6, x + 2.6, s < 0 ? y - 4.02 : y, s < 0 ? y : y + 4.02, ROAD); steps(pre, 'sandstone', x, y + s * 4.0, s < 0 ? 0 : Math.PI, 2, ROAD, z); }
  for (const s of [-1, 1]) { const y = s < 0 ? RD[2] + .5 : RD[3] - .5; for (let i = 0; i < stops.length; i++) naga(pre, stops[i] + 2.7, y, i + 1 < stops.length ? stops[i + 1] - 2.7 : EDGE.west - 2, y, ROAD); }
  for (const y of [-33.5, 31]) library(pre, -354.8, y, z, 1.9, 36, 4.4, 24, 3.8, 4.2);
  const bank = (Q, top, bottom, k) => { const n = 7, L = []; for (let i = 0; i < n; i++) { const a = top + (bottom - top) * i / n, d = i * k; L.push([-d, a], [-d - k, a]); L.push([-d - k, top + (bottom - top) * (i + 1) / n]); } return moulding(S.mesh(Q.el, 'sandstone'), [...Q.poly].reverse(), L.reverse().map(([d, h]) => [-d, h])); };
  for (const [a, b, c, d] of PONDS) { bank({ el: pre, poly: rect(a, b, c, d) }, z + .02, z - 1.9, .5); S.mesh(pre, 'earth').quad([a + .6, c + .6, z - 1.9], [b - .6, c + .6, z - 1.9], [b - .6, d - .6, z - 1.9], [a + .6, d - .6, z - 1.9]); S.mesh(pre, 'pool').quad([a + 1, c + 1, z - .95], [b - 1, c + 1, z - .95], [b - 1, d - 1, z - .95], [a + 1, d - 1, z - .95]); S.solid(a + .3, b - .3, c + .3, d - .3, z - 2, z + 1.2); S.nav.wet.push([a, b, c, d]); }

  // ---------- the outer wall with its gates; the long entrance on the west ----------
  const wall = (x0, y0, x1, y1) => { const a = Math.min(x0, x1), b = Math.max(x0, x1), c = Math.min(y0, y1), d = Math.max(y0, y1), side = b - a < .1, q = side ? [a - .5, b + .5, c, d] : [a, b, c - .5, d + .5], t = z + WALL.high; moulding(S.mesh(pre, 'laterite'), rect(...q), [[.3, z - .1], [.3, z + .5], [0, z + .7], [0, t - .5], [.22, t - .36], [.22, t - .1], [-.1, t + .1], [-.3, t + .5]]); S.mesh(pre, 'laterite').cap(rect(q[0] + .3, q[1] - .3, q[2] + .3, q[3] - .3), t + .5); S.solid(...q, z, t); };
  const [a0, a1] = WALL.x, [b0, b1] = WALL.y; wall(a0, b0, 4, b0); wall(26, b0, a1, b0); wall(a0, b1, 1, b1); wall(23, b1, a1, b1); wall(a1, b0, a1, -13); wall(a1, 13, a1, b1); wall(a0, b0, a0, -116); wall(a0, 118, a0, b1);
  for (const [x, y, r] of [[15, b0, H2], [12, b1, H2], [a1 + 1, 0, 0]]) { const q = { wall: 5.2, rise: 2.1, base: 1.1 }; suite(pre, z + 1.2, 4, [{ x, y, r, L: 25, w: 4, ...q }, { x, y, r: r ? 0 : H2, L: 24, w: 3.2, ends: ['blind', 'blind'], ...q }]); for (const s of [-1, 1]) { const [a, b] = turn(s * 13.9, 0, r); steps(pre, 'sandstone', x + a, y + b, r + s * H2, 1.6, z + 1.2, z); } }
  for (const [y, L] of [[-69, 60], [66.8, 58]]) wing(pre, -537.6, y, -H2, L, -3.6);
  { const q = { base: 1.1, rise: 2.2 }, mid = -1.2, side = [-33, 31.5], T = y => y === mid ? [4.8, 9.6, 24] : [4.1, 8.8, 21];
    suite(pre, z + 1.1, 4, [{ x: -541.5, y: -.9, r: H2, L: 76, w: 3.4, wall: 5.4, ends: [beside(-1.55), beside(-1.55)], ...q }, { x: -543, y: mid, r: 0, L: 37, w: 3.7, wall: 6.4, ends: [{ v: 0, w: 1.3 }, { v: 0, w: 1.3 }], ...q }, ...side.map(y => ({ x: -540, y, r: 0, L: 23, w: 3.7, wall: 5.8, ...q }))], [mid, ...side].map(y => ({ x: -541, y, r: T(y)[0], body: T(y)[1] })));
    for (const y of side) { steps(pre, 'sandstone', -552.9, y, -H2, 1.5, z + 1.1, z); steps(pre, 'sandstone', -527.1, y, H2, 1.5, z + 1.1, z); }
    for (const y of [mid, ...side]) put(pre, 'sandstone', y === mid ? 'gate-tower' : 'side-tower', tower(...T(y), 4, false, true, ruin && 3), { x: -541, y, z: z + 1.1, rot: 0 }, tower(...T(y), 4, true, true, ruin && 3), 120); }
  for (const y of [-106, 107.6]) cross(pre, -540.5, y, 0, 23, 3.6, 21, 4, z + .5, 6, 2.4, { base: .5, windows: 3 });

  // ---------- the moat: steps down to the water all round, and the two crossings ----------
  S.hush = false; const level = z - 2.3; for (const [a, b, c, d] of water) { S.mesh('moat', 'earth').quad([a, c, z - 4.1], [b, c, z - 4.1], [b, d, z - 4.1], [a, d, z - 4.1]); { const m = Math.ceil((b - a) / 48), n = Math.ceil((d - c) / 48), X = i => a + (b - a) * i / m, Y = i => c + (d - c) * i / n; for (let i = 0; i < m; i++) for (let j = 0; j < n; j++) S.mesh('moat', 'pool').quad([X(i), Y(j), level], [X(i + 1), Y(j), level], [X(i + 1), Y(j + 1), level], [X(i), Y(j + 1), level]); } /* in small pieces: one sheet a kilometre long, seen edge-on, shone through walls */ S.solid(a, b, c, d, z - 3, z + 1.2); S.nav.wet.push([a, b, c, d]); }
  // The stone steps: those of the west front are as old as the temple, the others were probably added under a later king (Uchida and others 2025). Before that the banks are earth.
  { const W_ = 3, lined = S.phase === 'building' ? 0 : S.phase === 'complete' ? 1 : 2, all = [0, 1, 2, 3], Q = [rect(o0, o1, o2, o3), rect(i0, i1, i2, i3).reverse()];
    for (const poly of Q) { const west = all.filter(i => Math.abs(poly[i][0] - poly[(i + 1) % 4][0]) < .1 && poly[i][0] < 0)[0], stone = lined === 2 ? all : lined ? [west] : [], n = 7, R_ = [...poly].reverse(), at = i => all.find(j => { const a = R_[j], b = R_[(j + 1) % 4], p = poly[i], q = poly[(i + 1) % 4]; return a === q && b === p; });
      const L = []; for (let i = 0; i < n; i++) { const a = z + .04 + (-W_ - .04) * i / n, d = i * .42; L.push([-d, a], [-d - .42, a], [-d - .42, z + .04 + (-W_ - .04) * (i + 1) / n]); }
      if (stone.length) moulding(S.mesh('moat', 'sandstone'), R_, [...L].reverse().map(([d, h]) => [-d, h]), { flat: all.filter(i => !stone.includes(i)).map(at) });
      if (stone.length < 4) moulding(S.mesh('moat', 'earth'), R_, [[5.2, z - 4.1], [3.6, z - 3.0], [2.2, z - 1.7], [1.0, z - .5], [.4, z - .1], [-.6, z + .05]], { flat: stone.map(at) }); } }
  S.hush = !S.has('precinct'); deck(o0 - 12, -563.2, w0, w1, z - 3.2, ROAD); S.floor(o0 - 12, -562.8, w0, w1, ROAD); naga(pre, o0 - 8, w0 + .5, i0, w0 + .5, ROAD); naga(pre, o0 - 8, w1 - .5, i0, w1 - .5, ROAD); for (let x = o0 + 2; x < i0 - 1; x += 3.2) for (const y of [w0 - .35, w1 + .35]) put(pre, 'smooth', 'pier', () => new Geo().lathe([[.3, 0], [.3, .3], [.2, .45], [.2, 2.7], [.32, 3], [.32, 3.3]], 9), { x, y, z: z - 3.2, rot: 0 });
  S.hush = false; S.mesh('ground', 'way').slab([[e0 - 7, z - 3.4], [e1 + 7, z - 3.4], [e1, z + .06], [e0, z + .06]], 'y', -o1 - 1, -i1 + 1);

  // ---------- the neighbours' homes ----------
  const pieces = () => once.hut ||= (() => { const M = {}, mesh = (e, m) => M[m] ||= new Geo(), own = { mesh, put: (e, m, k, make, at) => mesh(e, m).add(make(), at), post() {}, solid() {} }; hut(own, 0); const c = [-(HOME.mound[0] + HOME.mound[1]) / 2, -(HOME.mound[2] + HOME.mound[3]) / 2]; return Object.fromEntries(Object.entries(M).map(([m, q]) => [m, new Geo().add(q, { x: c[0], y: c[1] })])); })();
  const [hx0, hx1, hy0, hy1] = HOME.house, ox = -(HOME.mound[0] + HOME.mound[1]) / 2, oy = -(HOME.mound[2] + HOME.mound[3]) / 2, far = { thatch: () => new Geo().slab([[hy0 + oy - .9, 3.25], [hy1 + oy + .9, 3.25], [(hy0 + hy1) / 2 + oy, 6.4]], 'y', -hx1 - ox - .9, -hx0 - ox + .9), mat: () => new Geo().box(hx0 + ox, hx1 + ox, hy0 + oy, hy1 + oy, 1.75, 3.8), timber: () => { const q = new Geo(); for (const x of [0, 1, 2, 3]) for (const y of [hy0, hy1]) q.box(hx0 + ox + x * 2.5 - .11, hx0 + ox + x * 2.5 + .11, y + oy - .11, y + oy + .11, 0, 1.8); return q; } };
  const mw = (HOME.mound[1] - HOME.mound[0]) / 2, mh = (HOME.mound[3] - HOME.mound[2]) / 2, sl = HOME.slope, bump = (n, m) => () => new Geo().sheet(n, m, (u, v) => { const x = (u * 2 - 1) * (mw + sl + .5), y = (v * 2 - 1) * (mh + sl + .5), k = Math.hypot(Math.max(Math.abs(x) - mw, 0), Math.max(Math.abs(y) - mh, 0)) + .3 * Math.sin(x * .9 + 1) * Math.sin(y * .8), t = clamp(k / sl, 0, 1); return [x, y, 1 - smooth(t) - (k > sl ? .1 : 0) + .02 * Math.sin(x * 1.7) * Math.sin(y * 1.3)]; });
  const dip = (n, m) => () => new Geo().sheet(n, m, (u, v) => { const a = u * TAU, c = Math.cos(a), s = Math.sin(a), sq = 1 / Math.max(Math.abs(c), Math.abs(s)), k = (Math.abs(c) ** 3 + Math.abs(s) ** 3) ** (-1 / 3) * (.92 + .03 * Math.sin(a * 3 + 1) + .02 * Math.sin(a * 7)), w = Math.max(0, v * (m + 1) / m - 1 / m), r = v < .5 / m ? sq * 1.004 : k * (1 - w * .62); return [7 * c * r, 6.5 * s * r, v < .5 / m ? 0 : -1.5 * smooth(w)]; }, true); // corners fall on 45 degrees, so n is a multiple of eight
  if (S.has('homes')) for (const h of homes) {
    const [px, py] = h.pond, e = 'homes', a = { x: h.x, y: h.y, z, rot: 0, s: 1 }; put(e, 'earth', 'mound', bump(26, 24), a, bump(12, 10), 45); S.floor(h.x - mw, h.x + mw, h.y - mh, h.y + mh, z + 1); S.ramp(h.x - mw - sl, h.x - mw, h.y - mh, h.y + mh, 'x', z, z + 1); S.ramp(h.x + mw, h.x + mw + sl, h.y - mh, h.y + mh, 'x', z + 1, z); S.ramp(h.x - mw, h.x + mw, h.y - mh - sl, h.y - mh, 'y', z, z + 1); S.ramp(h.x - mw, h.x + mw, h.y + mh, h.y + mh + sl, 'y', z + 1, z);
    put(e, 'earth', 'dip', dip(40, 6), { x: px, y: py, z, rot: 0, s: 1 }, dip(24, 3), 45); S.mesh(e, 'pool').quad([px - 6.4, py - 5.9, z - .75], [px + 6.4, py - 5.9, z - .75], [px + 6.4, py + 5.9, z - .75], [px - 6.4, py + 5.9, z - .75]); S.solid(px - 6.6, px + 6.6, py - 6.1, py + 6.1, z - 2, z + 1.2); S.nav.wet.push([px - 7, px + 7, py - 6.5, py + 6.5]);
    if (!h.house) continue; for (const m of ['timber', 'mat', 'thatch']) put(e, m, 'hut', () => pieces()[m], { x: h.x, y: h.y, z: z + .98, rot: h.rot, s: h.k }, far[m], 48); const c = h.rot ? -1 : 1, hx = h.x + c * ((hx0 + hx1) / 2 + ox) * h.k, hy = h.y + c * ((hy0 + hy1) / 2 + oy) * h.k; S.solid(hx - 4.2, hx + 4.2, hy - 3.2, hy + 3.2, z, z + 5);
  }

  // ---------- how bare, wet and overgrown the ground is (nature.mjs) ----------
  { const lush = { building: .34, complete: .42, queen: .9, after: .3 }[S.phase], [dry, seed] = [waves(51), waves(52)], seg = PATHS.flatMap(([L, w]) => L.slice(1).map((b, i) => [L[i], b, w])), pond = [...(S.has('precinct') ? PONDS : []), HOME.pond, ...(S.has('homes') ? homes : []).map(h => [h.pond[0] - 7, h.pond[0] + 7, h.pond[1] - 6.5, h.pond[1] + 6.5])], round = homes.filter(h => S.has('homes'));
    const near = (q, x, y) => Math.hypot(Math.max(q[0] - x, 0, x - q[1]), Math.max(q[2] - y, 0, y - q[3])), wall = [...water, [EDGE.west - 1, EDGE.east + 1, EDGE.south - 1, EDGE.north + 1], ...(S.has('precinct') ? [[RD[0], RD[1], RD[2] - 4, RD[3] + 4]] : [])], base = S.has('mound') ? [HOME.mound] : [], trodden = S.phase === 'building' ? [[16, -434, 26, 13], [14, -146, 30, 17], [16, -300, 5, 150], [-50, -139, 60, 9]] : S.phase === 'after' ? [[-285.5, 58, 4.5, 27]] : []; // where people work and wait, no grass is left
    S.nature = chart([-598, -462, 555, 468], 1.5, (x, y) => {
      if (x < -595 || x > 552 || y < -459 || y > 465) return [1, 0, 0, 0]; // the edge goes on over the moat
      if (wall.some(q => near(q, x, y) < .4)) return [1, 0, 0, 0]; let bare = .06 + .5 * smooth(clamp((dry(x / 14, y / 14) - .56) * 4, 0, 1)) * (1 - lush * .6), wet = 0;
      for (const [a, b, w] of seg) { const L = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 || 1, t = clamp(((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / L, 0, 1), d = Math.hypot(a[0] + (b[0] - a[0]) * t - x, a[1] + (b[1] - a[1]) * t - y); if (d < w + 2.5) bare = Math.max(bare, clamp(1 - (d - w * .75) / 1.8, 0, 1)); }
      for (const q of pond) if (Math.min(x - q[0], q[1] - x, y - q[2], q[3] - y) > 1.2) return [1, .5, 0, 0]; // under water nothing grows
      for (const q of pond) { const d = near(q, x, y); if (d < 2.6) wet = Math.max(wet, .32 * (1 - d / 2.6)); }
      for (const h of round) { const d = Math.hypot((x - h.x) / 15, (y - h.y) / 13.5); if (d < 1.15) bare = Math.max(bare, clamp((1.12 - d) * 3, 0, .92)); } for (const q of base) { const d = near(q, x, y); if (d < 4) bare = Math.max(bare, .9 * (1 - d / 4)); }
      for (const [a, b, u, v] of trodden) { const d = Math.hypot((x - a) / u, (y - b) / v); if (d < 1.1) bare = Math.max(bare, clamp((1.1 - d) * 3.2, 0, 1) * (.86 + .14 * seed(x / 3, y / 3))); }
      return [bare, wet, clamp(lush * (.45 + 1.1 * seed(x / 9, y / 9)) * (1 - bare), 0, 1), 0]; }); }

  // ---------- trees: round the homes, along the terrace, and over the land outside the moat ----------
  if (!S.has('trees')) return; const { set, free } = planter(S, rnd, 'trees'), clear = (x, y, r) => free.every(f => Math.abs(f[0] - x) > r || Math.abs(f[1] - y) > r || Math.hypot(f[0] - x, f[1] - y) > r), pick = L => { let q = rnd(); for (const [k, p] of L) if ((q -= p) < 0) return k; return L[0][0]; };
  const taken = (x, y, r) => holes.some(q => x > q[0] - r && x < q[1] + r && y > q[2] - r && y < q[3] + r) || x > HOME.mound[0] - 5 && x < HOME.mound[1] + 5 && y > HOME.mound[2] - 5 && y < HOME.mound[3] + 5 || [15.5, -141, 127, -461, -405, -353, -297].some(w => Math.abs(w - x) < r + 1.5) || Math.abs(Math.abs(y) - 150) < r + 1.5;
  const tree = (kind, x, y, h, k, gap = 6) => { if (!clear(x, y, gap)) return false; set(kind, x, y, h, k, false, 'trees'); return true; }, size = kind => kind === 'shade' ? .75 + rnd() * .55 : kind === 'tall' ? .7 + rnd() * .4 : .85 + rnd() * .35;
  for (const h of homes) { // each home has palms, a shade tree and bananas at the edge of its mound
    for (const [n, L, r0, r1] of [[2, [['fanpalm', .5], ['coconut', .5]], .82, 1.05], [2, [['shade', .75], ['tall', .25]], 1.22, 1.5], [2, [['banana', .7], ['bush', .3]], .8, 1.0], [2, [['bush', 1]], 1.2, 1.5]]) for (let i = 0; i < n; i++) { const a = rnd() * TAU, r = r0 + (r1 - r0) * rnd(), x = h.x + Math.cos(a) * 12 * r * 1.15, y = h.y + Math.sin(a) * 10.5 * r * 1.15, kind = pick(L), on = r < 1.0; if (taken(x, y, 1.2) || (h.house && Math.abs(x - h.x) < 6.5 && Math.abs(y - h.y) < 5.5)) continue; tree(kind, x, y, on && Math.hypot((x - h.x) / 12, (y - h.y) / 10.5) < 1 ? z + 1 : z, size(kind), kind === 'bush' || kind === 'banana' ? 2 : 5); }
  }
  const grove = waves(9); for (let i = 0; i < 2600; i++) { // between them
    const x = -536 + rnd() * 1018, y = -400 + rnd() * 800; if (x > EDGE.west - 6 && x < EDGE.east + 6 && y > EDGE.south - 6 && y < EDGE.north + 6 || taken(x, y, 2.5) || homes.some(h => Math.abs(h.x - x) < 17 && Math.abs(h.y - y) < 15) || Math.abs(y) < 14 || x < EDGE.west && Math.abs(y) < 95 && rnd() < .8 || rnd() > .35 + grove(x / 60, y / 60)) continue; const kind = pick([['shade', .34], ['tall', .18], ['fanpalm', .2], ['bush', .28]]); tree(kind, x, y, z, size(kind), kind === 'bush' ? 4 : 8);
  }
  for (const [x, y] of [[-165, -116], [-166, -72], [-128, -118], [-70, -119.5], [-34, -118], [38, -119], [78, -118], [118, -118], [134, -70], [133, -20], [134, 40], [130, 95], [-160, 60], [-163, 112], [-60, 118], [60, 118], [-126, -70], [-122, 60]]) tree(Math.abs(x) % 3 < 1.5 ? 'fanpalm' : 'shade', x, y, 0, size('fanpalm') * .85);
  const wild = waves(21), e = 'land', { set: sow, free: gone } = planter(S, rnd, e), hamlets = []; if (!S.has(e)) return;
  const groves = []; for (let i = 0; i < 5200 && groves.length < 560; i++) { // groves: thick along the moat and in belts further out
    const a = rnd() * TAU, r = 660 + 1240 * rnd(), x = Math.cos(a) * r * 1.12 - 20, y = Math.sin(a) * r; if (x > o0 - 26 && x < o1 + 26 && y > o2 - 26 && y < o3 + 26 || Math.abs(y) < 30 && x < 0) continue; const near = Math.min(Math.abs(x - o0), Math.abs(x - o1), Math.abs(y - o2), Math.abs(y - o3)) < 90, far = r > 1250; if (rnd() > (near ? .8 : far ? .75 : .12 + .8 * smooth(clamp((wild(x / 170, y / 170) - .5) * 5, 0, 1)))) continue; if (groves.some(q => Math.hypot(q[0] - x, q[1] - y) < 26)) continue; groves.push([x, y]); sow('grove', x, y, z, .8 + rnd() * .4, false, e);
  }
  for (let i = 0; i < 5000 && gone.length < groves.length + 620; i++) { // outside the moat: lines and groups of trees between rice fields
    const a = rnd() * TAU, r = 640 + 1000 * rnd() ** .8, x = Math.cos(a) * r * 1.12 - 20, y = Math.sin(a) * r; if (x > o0 - 7 && x < o1 + 7 && y > o2 - 7 && y < o3 + 7) continue; if (Math.abs(y) < 9 && x < 0) continue; const edge = Math.min(Math.abs(x - o0), Math.abs(x - o1), Math.abs(y - o2), Math.abs(y - o3)) < 45; if (rnd() > (edge ? .75 : smooth(clamp((wild(x / 150, y / 150) - .42) * 4, 0, 1)) * .9 + .04) || !gone.every(f => Math.abs(f[0] - x) > 9 || Math.abs(f[1] - y) > 9)) continue; const kind = pick([['shade', .42], ['tall', .3], ['fanpalm', .28]]); sow(kind, x, y, z, size(kind) * 1.05, false, e);
  }
  for (let i = 0; i < 46; i++) { const a = rnd() * TAU, r = 700 + rnd() * 500, x = Math.cos(a) * r * 1.2, y = Math.sin(a) * r; if (x > o0 - 30 && x < o1 + 30 && y > o2 - 30 && y < o3 + 30) continue; hamlets.push([x, y]); }
  for (const [x, y] of hamlets) { const rot = Math.floor(rnd() * 4) * H2; put(e, 'earth', 'mound', bump(12, 10), { x, y, z, rot, s: 1 }); for (const m of ['mat', 'thatch', 'timber']) put(e, m, 'hut', far[m], { x, y, z: z + 1, rot, s: 1 }); }
  // the edge of the woods, far away: two uneven rings that leave gaps where one looks out over fields
  const line = waves(33); for (const [R, tall, cut] of [[1750, 19, .30], [2700, 24, .22], [4300, 27, .12]]) { const n = Math.round(R * TAU / 17), H = (i, k) => { const t = i / n * TAU, x = Math.cos(t) * R, y = Math.sin(t) * R, d = smooth(clamp((line(x / 420, y / 420) - cut) * 7, 0, 1)); return d * tall * (.62 + .38 * line(i * .8 + k * 31, k + R)) * (.75 + .5 * line(i * .17, 5 + R)) - 1; };
    S.mesh(e, 'wood_far').sheet(n, 4, (u, v) => { const i = Math.round(u * n) % n, k = Math.round(v * 4), t = i / n * TAU, bulge = [0, -9, -7, 0, 14][k] + 5 * line(i * .6, k * 3 + 1), h = [0, .42, .8, 1, .96][k], r = R + bulge; return [Math.cos(t) * r, Math.sin(t) * r, z + H(i, 0) * h * (k > 1 ? .9 + .2 * line(i * .9, k * 7) : 1)]; }, true); }
  // Phnom Bakheng: an older temple stood on this hill, built about 900
  { const x = -1160, y = 1255, h = z + 38; for (let i = 0; i < 5; i++) { const k = 34 - i * 4.6; S.mesh(e, 'sandstone').box(x - k, x + k, y - k, y + k, h - 6 + i * 2.6, h - 6 + (i + 1) * 2.6 + (i ? 0 : 0)); } for (const [a, b, k] of [[0, 0, 1.2], [-11, -11, .8], [11, -11, .8], [-11, 11, .8], [11, 11, .8]]) put(e, 'sandstone', 'hill-tower', tower(3.6, 6, 13, 3, true), { x: x + a, y: y + b, z: h + 7, rot: 0, s: k }); }
}
