// Amarna: the house of the vizier Nakht (K.50.1). Rooms, columns and doors come from plan.json, read from Peet and Woolley
// 1923, plate III. Heights, except the 0.60 m platform, are estimates listed under "assumed" in place.json.
// Paintings come from paint.py, plants from plants.mjs. The land comes from terrain.json. People come from people.py.
import { readFileSync } from 'node:fs';
import { Geo, carve as join, random } from '../lib.mjs';
import { Mass, carry, hand } from './hand.mjs';
import { materials as plants, planting } from '../plants.mjs';
import { after, materials as dig, shut } from './after.mjs';
import { FLOOR, before, materials as dawn } from './before.mjs';
const terrain = JSON.parse(readFileSync(new URL('./terrain.json', import.meta.url)));

// A material's colour multiplies the scan of its surface. on() finds the colour that gives the wanted one on that scan.
const MEAN = Object.fromEntries(JSON.parse(readFileSync(new URL('../../../public/places/amarna/surfaces/surfaces.json', import.meta.url))).layers.map(l => [l.name, l.mean])); // this place brings its own surfaces: surfaces.py
const on = (hex, surface) => hex.match(/../g).map((h, i) => { let c = parseInt(h, 16) / 255; c = Math.min(1, (c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4) / MEAN[surface][i]); return Math.round((c <= .0031308 ? c * 12.92 : 1.055 * c ** (1 / 2.4) - .055) * 255).toString(16).padStart(2, '0'); }).join('');
const of = (hex, surface, more = {}) => ({ colour: on(hex, surface), surface, rough: .9, ...more });
export const materials = {
  ...plants,
  cliff: of('c9ab80', 'limestone', { rough: 1, tile: 60 }), sand: of('cfb58c', 'earth', { rough: .97, tile: 3.4 }), mud: of('b7976d', 'plaster', { rough: .95 }), brick: of('a08360', 'mudbrick', { rough: .96 }), floor: of('bd9d74', 'tiles', { rough: .86 }),
  white: of('ece6d8', 'limewash', { rough: .9 }), blue: of('2f62a6', 'limewash', { rough: .8 }), green: of('5f8f62', 'limewash', { rough: .8, tile: .9 }), red: of('8f2f25', 'limewash', { rough: .8 }), yellow: of('d3a544', 'limewash', { rough: .8 }),
  column: { colour: 'ffffff', surface: 'painted', rough: .72 }, timber: of('80603f', 'cedar', { rough: .75 }), upright: of('80603f', 'trunk', { rough: .78 }), stone: of('d3c9b2', 'limestone', { rough: .8 }), coal: { colour: '6a5f58', surface: 'cedar', rough: 1 }, flame: { colour: 'ffb060', surface: 'cloth', rough: 1, glow: 3 }, ember: { colour: 'ffb060', surface: 'cloth', rough: 1, glow: 9 },
  clay: of('a87a55', 'limewash', { rough: .85, bump: .6, tile: .8 }), soil: of('55422f', 'earth', { rough: .97 }), rope: of('b89a66', 'cloth', { rough: .95, tile: .3 }), basket: of('b08a4e', 'cloth', { rough: .95, tile: .25, bump: 2 }),
  linen: of('ebe4d3', 'cloth', { rough: .95, tile: .5 }), blanket: of('c4a878', 'cloth', { rough: .97, tile: .4, bump: 1.6 }), glass: { colour: '2b56a0', surface: 'cloth', rough: .25 },
  person: { colour: 'ffffff', surface: 'cloth', rough: .9 },
  picture: { colour: 'ffffff', surface: 'limewash', rough: .82, picture: 'flat' }, woven: { colour: 'ffffff', surface: 'cloth', rough: .9, picture: 'flat', bump: .8, tile: .4 },
};

export const added = { before: dawn(of), after: dig(of) }; // what only one date is made of

const plan = JSON.parse(readFileSync(new URL('./plan.json', import.meta.url)));
const F = .6, C = 3.7, ROOF = 4.05, EDGE = 4.55, HALL = 5.8, HALLTOP = 6.15, UP = 6.55; // z in metres above the ground outside
const WIDE = { '3-8 middle': 1.7, '8-16': 1.6, '1-2': 1.2, '2-3': 1.1, '1-steps': 1.2 };
const PIC = JSON.parse(readFileSync(new URL('../../../public/places/amarna/reliefs.json', import.meta.url))).panels;
const YELLOW = ['3-8 middle', '8-16', '1-2', '1-steps'];
const WRITTEN = { '1-steps': 3, '3-8 middle': 2, '8-16': 2 }; // stone frames with the vizier's name: lines of writing on each post (signs.py)

// A round bar. Geo.bar() draws it inside out, and other places' shapes hang on that, so it is turned here.
const rod = (g, ...a) => { let v = g.n.length, i = g.i.length; g.bar(...a); for (; v < g.n.length; v++) g.n[v] *= -1; for (; i < g.i.length; i += 3) [g.i[i + 1], g.i[i + 2]] = [g.i[i + 2], g.i[i + 1]]; return g; };

// A floor of mud tiles. The surface draws the tiles (surfaces.py); the floor is cut every 2 m, so that its light is stored in handy pieces.
function tiled(S, [x0, x1, y0, y1]) {
  const g = S.mesh('platform', 'floor'), z = F + .008;
  for (let x = Math.floor(x0 / 2) * 2; x < x1; x += 2) for (let y = Math.floor(y0 / 2) * 2; y < y1; y += 2) {
    const a = Math.max(x, x0), b = Math.min(x + 2, x1), c = Math.max(y, y0), d = Math.min(y + 2, y1); if (b - a < .005 || d - c < .005) continue;
    g.quad([a, c, z], [b, c, z], [b, d, z], [a, d, z]);
  }
}

// The gap between two rooms at a door, as a hole through the wall.
function opening(name, [x, y]) {
  const [a, b] = name.split(' ')[0].split('-'), A = plan.rooms[a], B = plan.rooms[b], w = (WIDE[name] || .95) / 2, h = F + (WIDE[name] ? 2.1 : 1.95);
  if (b === 'steps') return name === '1-steps' ? [-6.65, -6.05, y - w, y + w, F, h] : null;
  if (b === 'side') return [-13.05, A[0], y - w, y + w, F, h];
  const inX = x > A[0] && x < A[1] && x > B[0] && x < B[1];
  if (inX) { const [s, n] = A[2] > B[2] ? [B[3], A[2]] : [A[3], B[2]]; return [x - w, x + w, s, n, F, h]; }
  const [l, r] = A[0] > B[0] ? [B[1], A[0]] : [A[1], B[0]]; return [l, r, y - w, y + w, F, h];
}

// Does a visitor walk through this door along y (true) or along x (false)?
function alongY(name, [x]) {
  const [a, b] = name.split(' ')[0].split('-'), A = plan.rooms[a], B = plan.rooms[b];
  return !!B && x > A[0] && x < A[1] && x > B[0] && x < B[1];
}

export function build(S) {
  const R = plan.rooms, H = plan.house, hall = R[8], ho = [hall[0] - .65, hall[1] + .65, hall[2] - .65, hall[3] + .65], stair = R[11], porch = R[1];
  const doors = Object.entries(plan.doors).map(([k, p]) => [k, opening(k, p)]).filter(d => d[1]);
  const mass = new Mass(), carve = (solids, holes, o) => { mass.put(solids, holes); return join(solids, holes, o); }, box = (el, mat, ...b) => { mass.put([b]); return S.mesh(el, mat).box(...b); };

  // ---------- ground ----------
  const wx = [-1.5, 7.5], wy = [29.5, 38.5]; // the well's pit is left open in the ground
  const g = S.mesh('ground', 'sand'), mid = 90; // the ground by the house is flat and leaves the well's pit open; terrain.json gives the rest
  if (S.phase === 'complete') for (const [a, b, c, d] of [[-mid, mid, -mid, wy[0]], [-mid, mid, wy[1], mid], [-mid, wx[0], ...wy], [wx[1], mid, ...wy]]) g.quad([a, c, 0], [b, c, 0], [b, d, 0], [a, d, 0]);
  land(S, g, mid);

  if (S.phase === 'before') return void before(S, high, REINS);
  if (S.phase === 'after') { ruin(S, doors.filter(d => d[0] !== '15-12'), porch, stair, box, carve); return byHand(S, mass, .07); }

  // ---------- windows ----------
  const north = [-3.6, .2, 4], west = [-2.9, 0, 2.9], hi = [HALL - .95, HALL - .2];
  const loggiaWin = [...north.map(x => [x - 1.15, x + 1.15, R[3][3], H[3], F + 1.05, F + 2.6]), ...west.map(y => [H[0], R[9][0], y - 1.05, y + 1.05, F + 1.05, F + 2.6])];
  const bedWin = [7.2, -6.8].map(x => [x - .6, x + .6, H[2], R[21][2], F + 2.1, F + 2.8]); // small and high, for light and not for looking out (p. 46). That these two rooms had one is ours
  const hallWin = [...[-3, 0, 3].map(x => [x - .7, x + .7, ho[2], hall[2], ...hi]), ...[-2.4, 0, 2.4].map(y => [hall[1], ho[1], y - .7, y + .7, ...hi])];

  // ---------- walls: one block, with the rooms cut out ----------
  const rooms = Object.entries(R).filter(([k]) => !['1', '8', '11', '12'].includes(k)).map(([, r]) => [...r, F, C]);
  const solids = [[...H, 0, ROOF], [...ho, 0, HALLTOP],
    [H[0], H[1], H[2], H[2] + .4, ROOF, EDGE], [H[0], H[1], H[3] - .4, H[3], ROOF, EDGE], [H[0], H[0] + .4, H[2], H[3], ROOF, EDGE], [H[1] - .4, H[1], H[2], H[3], ROOF, EDGE]];
  const holes = [...rooms, [...hall, F, HALL], [...stair, F, 9], ...doors.map(d => d[1]), ...loggiaWin, ...hallWin, ...bedWin];
  const block = carve(solids, holes, { lo: F + .66, hi: F + 1.7 });
  S.mesh('walls', 'mud').add(block.geo); for (const b of block.stops) S.solid(...b, F, C);
  S.floor(...H, F);
  for (const [k, r] of Object.entries(R)) if (!['1', '11', '12', '23'].includes(k)) tiled(S, r);

  // ---------- roof to walk on ----------
  for (const r of [[H[0], H[1], H[2], ho[2]], [H[0], H[1], ho[3], H[3]], [H[0], ho[0], ho[2], ho[3]], [ho[1], H[1], ho[2], stair[2]], [stair[1], H[1], stair[2], ho[3]], [ho[1], H[1], stair[3], ho[3]]]) S.nav.floors.push({ b: r, z: ROOF, u: ROOF - C });
  S.nav.solids.push({ b: ho, z: ROOF, h: HALLTOP });
  for (const b of [[H[0], H[1], H[2], H[2] + .4], [H[0], H[1], H[3] - .4, H[3]], [H[0], H[0] + .4, H[2], H[3]], [H[1] - .4, H[1], H[2], H[3]]]) S.nav.solids.push({ b, z: ROOF, h: ROOF + 1 });
  // A visitor cannot fall into the stairwell, except at its open end.
  for (const b of [[stair[0], stair[1] - .95, stair[3], stair[3] + .15], [stair[0], stair[1], stair[2] - .15, stair[2]]]) { box('stairs', 'mud', ...b, ROOF, EDGE); S.nav.solids.push({ b, z: ROOF, h: ROOF + 1 }); }

  // ---------- wall colours: a thin skin inside a room, with the doors and windows left open ----------
  const cut = [...doors.map(d => d[1]), ...loggiaWin, ...hallWin, ...bedWin].map(([a, b, c, d, e, f]) => [a - .03, b + .03, c - .03, d + .03, e, f]);
  const skin = (el, mat, r, z0, z1, t = .012) => { const near = cut.filter(h => h[0] < r[1] + .1 && h[1] > r[0] - .1 && h[2] < r[3] + .1 && h[3] > r[2] - .1 && h[4] < z1 && h[5] > z0); S.mesh(el, mat).add(join([[...r, z0, z1]], [[r[0] + t, r[1] - t, r[2] + t, r[3] - t, z0, z1], ...near.map(h => [Math.max(h[0], r[0]), Math.min(h[1], r[1]), Math.max(h[2], r[2]), Math.min(h[3], r[3]), Math.max(z0, h[4]), Math.min(z1, h[5])]).filter(h => h[1] - h[0] > 1e-3 && h[3] - h[2] > 1e-3)]).geo); };
  for (const [k, r] of Object.entries(R)) if (!['1', '3', '8', '9', '11', '12', '23'].includes(k)) skin('walls', 'white', r, F, C);
  skin('north-loggia', 'white', R[3], F, C);
  skin('west-loggia', 'white', R[9], F, C); skin('hall', 'white', hall, F, HALL);
  const under = (el, mat, r, z) => S.mesh(el, mat).quad([r[0], r[3], z], [r[1], r[3], z], [r[1], r[2], z], [r[0], r[2], z]);
  under('north-loggia', 'blue', R[3], C - .02); under('west-loggia', 'blue', R[9], C - .02); under('hall-roof', 'blue', hall, HALL - .02);

  // A painted band along the four walls of a room; each picture is `wide` metres long.
  const band = (el, name, r, z0, z1, wide, t = .02) => {
    const [u0, v0, u1, v1] = PIC[name].uv, g = S.mesh(el, 'picture');
    for (const [p, q] of [[[r[0], r[3] - t], [r[1], r[3] - t]], [[r[1], r[2] + t], [r[0], r[2] + t]], [[r[0] + t, r[2]], [r[0] + t, r[3]]], [[r[1] - t, r[3]], [r[1] - t, r[2]]]]) {
      const L = Math.hypot(q[0] - p[0], q[1] - p[1]), n = Math.max(1, Math.round(L / wide)), at = i => [p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n];
      for (let i = 0; i < n; i++) g.card([...at(i), z0], [...at(i + 1), z0], [...at(i + 1), z1], [...at(i), z1], [u0, v0, u1, v1]);
    }
  };
  band('north-loggia', 'frieze', R[3], C - .42, C, 1.6); band('hall-colour', 'garland', hall, HALL - 1.6, HALL - 1.0, 1.6);

  // ---------- columns ----------
  const base = r => () => new Geo().lathe([[r * 1.55, 0], [r * 1.62, .06], [r * 1.5, .17], [0, .17]], 24);
  const column = (el, x, y, z0, z1, r, tops = false) => {
    S.put(el, 'stone', `base${r}`, base(r), { x, y, z: z0 });
    const h = z1 - z0 - .25, capital = tops ? .62 : 0;
    S.put(tops ? 'hall-colour' : el, 'column', `shaft${r}-${h.toFixed(2)}`, () => new Geo().lathe([[r * .9, .17], [r, .5], [r * .95, h * .5], [r * .8, h - capital]], 40), { x, y, z: z0 });
    if (tops) S.put('hall-colour', 'green', 'palm', () => new Geo().lathe([[r * .84, 0], [r * .9, .1], [r * .95, .35], [r * 1.35, .56], [r * 1.5, .62], [0, .62]], 24, s => 1 + .07 * Math.cos(s * Math.PI * 2 * 8 / 24)), { x, y, z: z0 + h - capital });
    S.post(x, y, r * 1.62, z0, z1);
  };
  const beamY = (el, x, y0, y1, z) => box(el, 'timber', x - .13, x + .13, y0, y1, z - .25, z), beamX = (el, y, x0, x1, z) => box(el, 'timber', x0, x1, y - .13, y + .13, z - .25, z);
  for (const [x, y] of plan.columns[3]) column('north-loggia', x, y, F, C, .22); for (const y of [7.76, 10.45]) beamX('north-loggia', y, R[3][0], R[3][1], C);
  for (const [x, y] of plan.columns[9]) column('west-loggia', x, y, F, C, .22); for (const x of [-10.19, -7.72]) beamY('west-loggia', x, R[9][2], R[9][3], C);
  for (const [x, y] of plan.columns[8]) column('hall', x, y, F, HALL, .27, true); for (const x of [-1.75, 1.56]) beamY('hall-roof', x, hall[2], hall[3], HALL);
  column('inner-room', ...plan.columns[16][0], F, C, .22); beamX('inner-room', plan.columns[16][0][1], R[16][0], R[16][1], C);
  column('porch', ...plan.columns[2][0], F, C, .2);

  // ---------- porch, front steps, side steps ----------
  const flight = (el, L) => S.mesh(el, 'mud').add(carve(L, []).geo); // steps in one piece, with nothing hidden inside
  const po = [H[0], -6.1, H[3], 19.45], pt = 3.5, pd = doors.find(d => d[0] === '1-steps')[1];
  const pw = carve([[...po, 0, pt + .3]], [[...porch, F, pt], pd, [po[0], porch[0], 15.4, 17.2, F + 1.2, F + 2.3], doors.find(d => d[0] === '1-2')[1]], { lo: F + .66, hi: F + 1.7 });
  S.mesh('porch', 'mud').add(pw.geo); for (const b of pw.stops) S.solid(...b, F, pt); S.floor(...po, F);
  tiled(S, porch);
  skin('porch', 'white', porch, F, pt); for (const [x, y] of plan.columns[1]) column('porch', x, y, F, pt, .2);
  const step = [-5.7, -.45, 14.1, 16.55], n = 6;
  flight('porch', Array.from({ length: n }, (_, i) => [po[1], step[1] - (step[1] - step[0]) * i / n, step[2] - .24, step[3], F * i / n, F * (i + 1) / n]));
  S.ramp(step[0], step[1], step[2] - .24, step[3], 'x', F, 0); S.floor(po[1], step[0], step[2] - .24, step[3], F);
  box('porch', 'mud', po[1], step[1], step[3], step[3] + .35, 0, F + .55); S.solid(po[1], step[1], step[3], step[3] + .35, 0, F + 1);
  flight('side-steps', Array.from({ length: 4 }, (_, i) => [-14.7, H[0], -7.4, -3.5 - 2.4 * i / 4, F * i / 4, F * (i + 1) / 4]));
  S.ramp(-14.7, H[0], -5.9, -3.5, 'y', F, 0); S.floor(-14.7, H[0], -7.4, -5.9, F);

  // ---------- the three great door frames: stone painted yellow, with the vizier's name, and a cornice above ----------
  const frame = ([a, b, c, d, z0, z1], across, n) => {
    const w = n * .1 + .06, t = .05, top = z1 + .3, half = (across ? b - a : d - c) / 2, mid = across ? (a + b) / 2 : (c + d) / 2;
    for (const out of [1, -1]) { // the face a visitor comes to, and the back
      const wall = across ? (out > 0 ? d : c) : (out > 0 ? b : a), P = (s, o, z) => across ? [mid - out * s, wall + out * o, z] : [wall + out * o, mid + out * s, z]; // s: to the viewer's right; o: out of the wall
      const slab = (s0, s1, y0, y1) => { const p = P(s0, 0, y0), q = P(s1, t, y1); box('doors', 'yellow', Math.min(p[0], q[0]), Math.max(p[0], q[0]), Math.min(p[1], q[1]), Math.max(p[1], q[1]), y0, y1); };
      slab(-half - w, -half, z0, z1); slab(half, half + w, z0, z1); slab(-half - w, half + w, z1, top);
      if (out < 0) continue;
      const g = S.mesh('doors', 'picture'), o = t + .005, y1 = z1 - .06, y0 = y1 - 1.8;
      for (let i = 0; i < n; i++) { // the lines look towards the doorway, so those on the left are turned over
        const [u0, v0, u1, v1] = PIC[i % 2 ? 'favourite' : 'works'].uv, s = half + .08 + i * .1, k = .05;
        g.card(P(s - k, o, y1), P(s - k, o, y0), P(s + k, o, y0), P(s + k, o, y1), [u0, v0, u1, v1]);
        g.card(P(-s - k, o, y1), P(-s - k, o, y0), P(-s + k, o, y0), P(-s + k, o, y1), [u0, v1, u1, v0]);
      }
      const L = half + w - .04, h = L * 188 / 2016; g.card(P(-L, o, z1 + .15 - h), P(L, o, z1 + .15 - h), P(L, o, z1 + .15 + h), P(-L, o, z1 + .15 + h), PIC.lintel.uv);
      // Roll and hollow cornice with painted leaves, as in another great house of the city.
      const E = half + w, roll = Array.from({ length: 7 }, (_, i) => [t + .035 * Math.sin(i / 6 * Math.PI), top + .035 - .035 * Math.cos(i / 6 * Math.PI)]), hollow = Array.from({ length: 6 }, (_, i) => [t + .11 * (1 - Math.cos(i / 5 * Math.PI / 2)), top + .07 + .14 * Math.sin(i / 5 * Math.PI / 2)]), last = hollow[5], lip = [last, [last[0], last[1] + .035]];
      const run = (mat, s0, s1, pts) => { const m = S.mesh('doors', mat); for (let i = 0; i + 1 < pts.length; i++) m.quad(P(s0, ...pts[i]), P(s1, ...pts[i]), P(s1, ...pts[i + 1]), P(s0, ...pts[i + 1])); };
      run('yellow', -E, E, roll); run('yellow', -E, E, [...lip, [0, lip[1][1]]]);
      const k = Math.round(2 * E / .062), e = 2 * E / k; for (let i = 0; i < k; i++) { const s = -E + i * e; run(['blue', 'red', 'green'][i % 3], s, s + e * .8, hollow); run('white', s + e * .8, s + e, hollow); }
      const all = [...roll, ...hollow, lip[1]], m = S.mesh('doors', 'yellow');
      for (let i = 0; i + 1 < all.length; i++) { const [p, q] = [all[i], all[i + 1]]; if (q[1] - p[1] < 1e-4) continue; m.quad(P(-E, 0, p[1]), P(-E, ...p), P(-E, ...q), P(-E, 0, q[1])); m.quad(P(E, ...p), P(E, 0, p[1]), P(E, 0, q[1]), P(E, ...q)); }
    }
  };

  // ---------- door frames: a flat border on both faces ----------
  for (const [k, [a, b, c, d, z0, z1]] of doors) {
    if (WRITTEN[k]) { frame([a, b, c, d, z0, z1], alongY(k, plan.doors[k]), WRITTEN[k]); continue; }
    const m = YELLOW.includes(k) ? 'yellow' : 'white', t = .03, w = .18, across = alongY(k, plan.doors[k]);
    if (across) for (const [p, q] of [[c - t, c], [d, d + t]]) { box('doors', m, a - w, a, p, q, z0, z1); box('doors', m, b, b + w, p, q, z0, z1); box('doors', m, a - w, b + w, p, q, z1, z1 + w); }
    else for (const [p, q] of [[a - t, a], [b, b + t]]) { box('doors', m, p, q, c - w, c, z0, z1); box('doors', m, p, q, d, d + w, z0, z1); box('doors', m, p, q, c - w, d + w, z1, z1 + w); }
  }

  // ---------- whitewashed borders round the loggia windows, outside ----------
  for (const [a, b, c, d, z0, z1] of loggiaWin) { const w = .14, t = .02, y = H[3], x = H[0]; for (const [p, q, e, f] of [[-w, 0, z0 - w, z1 + w], [1, w, z0 - w, z1 + w], [0, 1, z1, z1 + w], [0, 1, z0 - w, z0]]) { const at = (lo, hi) => p < 0 ? [lo - w, lo] : p === 1 ? [hi, hi + w] : [lo, hi]; b - a > d - c ? box('loggia-windows', 'white', ...at(a, b), y, y + t, e, f) : box('loggia-windows', 'white', x - t, x, ...at(c, d), e, f); } }

  // ---------- window bars ----------
  const bars = (el, [a, b, c, d, z0, z1], mat, k) => { const alongX = b - a > d - c, mid = alongX ? (c + d) / 2 : (a + b) / 2; for (let i = 1; i < k; i++) { const p = (alongX ? a : c) + (alongX ? b - a : d - c) * i / k; alongX ? box(el, mat, p - .035, p + .035, mid - .05, mid + .05, z0, z1) : box(el, mat, mid - .05, mid + .05, p - .035, p + .035, z0, z1); } };
  for (const w of loggiaWin) bars('loggia-windows', w, 'upright', 9); for (const w of hallWin) bars('hall-roof', w, 'stone', 8); for (const w of bedWin) bars('bedrooms', w, 'upright', 7);

  // ---------- niches ----------
  const niche = (x, y, nx, ny, w = .95, h = 2.1) => { // stands .03 proud of the wall; (nx, ny) looks into the room
    const k = .05, L = [x + nx * k + ny * w / 2, y + ny * k - nx * w / 2], Q = [x + nx * k - ny * w / 2, y + ny * k + nx * w / 2], t = k - .003, q = ny ? [x - w / 2, x + w / 2, Math.min(y, y + ny * t), Math.max(y, y + ny * t)] : [Math.min(x, x + nx * t), Math.max(x, x + nx * t), y - w / 2, y + w / 2];
    box('niches', 'red', ...q, F, F + h); S.mesh('niches', 'picture').card([...L, F], [...Q, F], [...Q, F + h], [...L, F + h], PIC.niche.uv);
    const at = (f, z) => [L[0] + (Q[0] - L[0]) * f + nx * .004, L[1] + (Q[1] - L[1]) * f + ny * .004, z], e = .05 / w, g = S.mesh('niches', 'picture'), top = F + 1.96, foot = top - 1.8; // yellow writing on the red frame, looking inwards
    for (const [f, name, turn] of [[.155, 'works', 1], [.845, 'favourite', 0]]) { const [u0, v0, u1, v1] = PIC[name + '-niche'].uv; g.card(at(f - e, top), at(f - e, foot), at(f + e, foot), at(f + e, top), turn ? [u0, v1, u1, v0] : [u0, v0, u1, v1]); }
  };
  niche(-3.6, hall[2], 0, 1); niche(-8.9, R[9][3], 0, -1); niche(-8.9, R[9][2], 0, 1); niche(R[16][0], -10.2, 1, 0, .8);

  // ---------- hall: divan, hearth, washing slab ----------
  const divan = (el, [a, b, c, d], side) => { // side: x of the open edge
    box(el, 'mud', a, b, c, d, F, F + .1); const e = side > 0 ? [a - .01, a + .14] : [b - .14, b + .01], L = d - c, gap = .55, z = F + .24;
    box(el, 'white', a, b, c, c + .14, F, z); box(el, 'white', a, b, d - .14, d, F, z);
    const cs = [c + L * .2, (c + d) / 2, d - L * .2], cutAt = [c, ...cs.flatMap(m => [m - gap / 2, m + gap / 2]), d]; for (let i = 0; i < cutAt.length; i += 2) if (cutAt[i + 1] - cutAt[i] > .05) box(el, 'white', ...e, cutAt[i], cutAt[i + 1], F, z);
    S.floor(a, b, c, d, F + .1);
  };
  const slab = (el, [a, b, c, d], back) => { box(el, 'stone', a, b, c, d, F, F + .16); const t = .1; for (const r of [[a, b, c, c + t], [a, b, d - t, d], [a, a + t, c, d], [b - t, b, c, d]]) box(el, 'stone', ...r, F + .16, F + .24); box(el, 'stone', ...back, F, F + .95); S.solid(a, b, c, d, F, F + .95); };
  const jar = (el, x, y, z, s = 1) => S.put(el, 'clay', 'jar', () => new Geo().lathe([[0, 0], [.12, .02], [.27, .25], [.3, .42], [.2, .66], [.13, .74], [.17, .82], [.13, .82], [0, .7]], 20), { x, y, z, s });
  const hearth = (el, x, y) => { S.put(el, 'clay', 'dish', () => new Geo().lathe([[.2, 0], [.36, .12], [.33, .13], [0, .07]], 20), { x, y, z: F }); S.put(el, 'coal', 'coals', () => new Geo().ball(0, 0, .08, .27, .27, .06, 10, 5), { x, y, z: F }); S.post(x, y, .3, F, F + .9); };
  divan('hall', [2.83, hall[1], -2.68, 2.42], 1); hearth('hall', 1.95, -.13);
  slab('hall', [hall[0], hall[0] + 1.33, -1, 1], [hall[0], hall[0] + .1, -1, 1]); box('hall', 'stone', hall[0] + 1.33, hall[0] + 1.68, -.3, .3, F, F + .09); jar('hall', hall[0] + .66, 0, F + .16);
  // ---------- inner room, bed recesses, bath, shelves ----------
  divan('inner-room', [R[16][0], -1.95, -9.1, -6.9], -1); hearth('inner-room', -.7, -7.2); slab('inner-room', [-1.55, 0, R[16][2], R[16][2] + 1.2], [-1.55, 0, R[16][2], R[16][2] + .1]);
  box('bedrooms', 'white', -4.98, R[27][1], R[27][2], R[27][3], F, F + .15); S.floor(-4.98, R[27][1], R[27][2], R[27][3], F + .15);
  box('bedrooms', 'white', R[21][0], R[21][1], R[21][2], -12.85, F, F + .15); S.floor(R[21][0], R[21][1], R[21][2], -12.85, F + .15);
  slab('bedrooms', [R[29][0], R[29][0] + 1.1, R[29][3] - 1.1, R[29][3]], [R[29][0], R[29][0] + .08, R[29][3] - 1.1, R[29][3]]);
  slab('bedrooms', [9.72, 10.8, -9.1, -8.0], [9.72, 9.8, -9.1, -8.0]);
  // Rooms 22 and 23: one long chamber behind a thin screen of brick with moulded panels.
  const sy = R[23][3]; for (const q of [[9.72, 11.2, sy, sy + .16, F, F + 2.1], [11.1, 11.26, sy - .14, sy + .3, F, F + 2.16]]) { box('bedrooms', 'white', ...q); S.solid(...q); }
  for (const y of [sy - .03, sy + .16]) for (const q of [[9.76, 11.06, F + 1.9, F + 2.0], [9.76, 11.06, F + .95, F + 1.03], [9.76, 11.06, F + .1, F + .2], ...[9.76, 10.17, 10.59, 11.0].map(x => [x, x + .07, F + .1, F + 2.0])]) box('bedrooms', 'white', q[0], q[1], y, y + .03, q[2], q[3]);
  // A lavatory: two brick supports and a wooden seat with a gap, over a pot of sand.
  const seat = (x, y) => { for (const k of [-1, 1]) { box('bedrooms', 'mud', x + k * .28 - .1, x + k * .28 + .1, y, y + .5, F, F + .36); box('bedrooms', 'timber', x + k * .23 - .15, x + k * .23 + .15, y, y + .5, F + .36, F + .4); } S.put('bedrooms', 'clay', 'dish', () => new Geo().lathe([[.2, 0], [.36, .12], [.33, .13], [0, .07]], 20), { x, y: y + .27, z: F, s: .5 }); S.solid(x - .4, x + .4, y, y + .5, F, F + .6); };
  seat(-11.4, R[28][2] + .02); seat(10.95, R[23][2] + .02);
  for (const [k, north2] of [[14, 1], [15, 1], [17, 0], [18, 0]]) { const r = k === 15 ? [R[15][0], 10.8, R[15][2], R[15][3]] : R[k], y0 = north2 ? r[3] - .6 : r[2], w = r[1] - r[0]; for (let i = 1; i < 3; i++) box('shelves', 'mud', r[0] + w * i / 3 - .12, r[0] + w * i / 3 + .12, y0, y0 + .6, F, F + .7); box('shelves', 'timber', r[0], r[1], y0, y0 + .6, F + .7, F + .75); S.solid(r[0], r[1], y0, y0 + .6, F, F + 1); }

  // ---------- stairs ----------
  const s0 = stair[0] + .55, s1 = stair[1] - .95, k = 18;
  box('stairs', 'mud', ...stair, F - .02, F + .004);
  flight('stairs', Array.from({ length: k }, (_, i) => [s0 + (s1 - s0) * i / k, stair[1], stair[2], stair[3], F + (ROOF - F) * i / k, F + (ROOF - F) * (i + 1) / k]));
  // Room 12, a closet under the upper steps, entered by a low door from room 15.
  const cx = R[12][0]; box('stairs', 'mud', cx - .12, cx, stair[2], stair[3], F, F + (ROOF - F) * (cx - .12 - s0) / (s1 - s0) - .02); S.solid(cx - .12, cx, stair[2], stair[3], F, F + 1.9);
  S.nav.floors.push({ b: [s0, s1, stair[2], stair[3]], a: 'x', z: F, z2: ROOF, u: .3 }, { b: [s1, stair[1], stair[2], stair[3]], z: ROOF, u: .3 }); // the closet lies beneath
  // The parapet beside the landing stays open towards the roof on the north.

  // ---------- upper floor: two readings ----------
  S.reading = 'galleries';
  const gallery = (r, open, cols) => { // walls on three sides and a columned front
    const o = [r[0], r[1], r[2], r[3], ROOF, UP + .3], w = .3, inside = [r[0] + w, r[1] - w, r[2] + w, r[3] - w, ROOF, UP], c = carve([o], [inside, ...open], { lo: ROOF + .66, hi: ROOF + 1.7 });
    S.mesh('upper', 'mud').add(c.geo); for (const b of c.stops) S.solid(...b, ROOF, UP); for (const [x, y] of cols) column('upper', x, y, ROOF, UP, .16);
  };
  const [n3, w9] = [R[3], R[9]];
  gallery([n3[0] - .3, n3[1] + .3, 5.05, H[3] - .4], [...north.map(x => [x - 1, x + 1, H[3] - .8, H[3], ROOF + .9, UP - .3]), [n3[1] - .1, n3[1] + .4, 8.4, 9.8, ROOF, ROOF + 2.05]], plan.columns[3]);
  gallery([H[0] + .4, ho[0] - .02, w9[2] - .1, w9[3] + .1], [...west.map(y => [H[0], H[0] + .8, y - 1, y + 1, ROOF + .9, UP - .3]), [-9.6, -8.4, w9[3] - .3, w9[3] + .3, ROOF, ROOF + 2.05]], plan.columns[9]);
  S.reading = 'open';
  for (const [x, y] of [[-3, 7], [1, 7], [-3, 11], [1, 11]]) rod(S.mesh('upper', 'timber'), [[x, y, ROOF], [x, y, ROOF + 2.2]], .06); // a light shelter
  box('upper', 'timber', -3.3, 1.3, 6.7, 11.3, ROOF + 2.2, ROOF + 2.26);
  S.reading = null;

  // ---------- grounds (illustration) ----------
  const E = [-30, 36, -36, 46], t = .7, gate = [32.4, 35.6], ew = carve([[E[0], E[1], E[2], E[2] + t, 0, 3.3], [E[0], E[1], E[3] - t, E[3], 0, 3.3], [E[0], E[0] + t, E[2], E[3], 0, 3.3], [E[1] - t, E[1], E[2], E[3], 0, 3.3]], [[E[1] - t, E[1], ...gate, 0, 3.3]], { lo: .66, hi: 1.7 });
  S.mesh('enclosure', 'mud').add(ew.geo); for (const b of ew.stops) S.solid(...b, 0, 3.3);
  for (const y of [gate[0] - .8, gate[1]]) { box('enclosure', 'mud', E[1], E[1] + 2.4, y, y + .8, 0, 3.6); S.solid(E[1], E[1] + 2.4, y, y + .8, 0, 3.6); }
  const pit = () => new Geo().lathe([[.72, 0], [.72, .14], [.5, .14], [.5, .03]], 18), soil = () => new Geo().lathe([[.5, .04], [0, .07]], 18);
  const P = planting(S, random(11), () => 0), KIND = { palm: 'palm', 1: 'almond', 2: 'pomegranate', 3: 'fig' };
  const tree = (x, y, kind, s = 1) => {
    const k = KIND[kind]; S.put('garden', 'clay', 'pit', pit, { x, y, z: 0 }); S.put('garden', 'soil', 'soil', soil, { x, y, z: 0 });
    P.put('garden', k, x, y, .06, s * (k === 'almond' ? 1.3 : k === 'palm' ? .9 : 1.1), false); S.post(x, y, .72, 0, 3);
  };
  for (let i = 1; i < 6; i++) for (const y of [30.8, 37.2]) tree(12 + i * 4, y, i % 2 ? 'palm' : 1, .92 + (i * 5 % 4) * .05);
  for (const [x, y, q] of [[-22, 28, 'palm'], [-22, 40, 'palm'], [-14, 41, 1], [-6, 42, 2], [4, 42, 1], [-14, 26.5, 2], [-5, 25.5, 1], [20, 22, 'palm'], [27, 20, 1], [-19, 22, 2], [30, 14, 'palm'], [30, 4, 1], [30, -6, 'palm'], [-23, 18, 2], [-23, 8, 'palm'], [-23, -2, 1]]) tree(x, y, q);
  for (let i = 0; i < 4; i++) P.put('garden', 'vine', -10.6 + i * 1.5, 40.4, 0, 1.2, false); // vines behind the garden house
  for (const y of [27.6, 40.4]) for (let i = 0; i < 9; i++) { S.put('garden', 'clay', 'flowerpot', () => new Geo().lathe([[.2, 0], [.26, .16], [.2, .16], [.18, .1], [0, .1]], 14), { x: 12 + i * 1.7, y, z: 0 }); P.put('garden', 'shrub', 12 + i * 1.7, y, .06, .34, false); }
  // The well: a square pit, a platform 3 m down with a stair, and the shaft in its middle.
  const [a, b] = wx, [c, d] = wy, wz = -3, W = S.mesh('well', 'mud'), D = S.mesh('well', 'soil'), m = [(a + b) / 2, (c + d) / 2], q = 1.1;
  W.quad([a, c, wz], [a, d, wz], [a, d, 0], [a, c, 0]); W.quad([b, d, wz], [b, c, wz], [b, c, 0], [b, d, 0]); W.quad([b, c, wz], [a, c, wz], [a, c, 0], [b, c, 0]); W.quad([a, d, wz], [b, d, wz], [b, d, 0], [a, d, 0]);
  for (const f of [[a, b, c, m[1] - q], [a, b, m[1] + q, d], [a, m[0] - q, m[1] - q, m[1] + q], [m[0] + q, b, m[1] - q, m[1] + q]]) D.quad([f[0], f[2], wz], [f[1], f[2], wz], [f[1], f[3], wz], [f[0], f[3], wz]);
  const sh = [[m[0] - q, m[1] - q], [m[0] + q, m[1] - q], [m[0] + q, m[1] + q], [m[0] - q, m[1] + q]]; sh.forEach((p, i) => { const r = sh[(i + 1) % 4]; W.quad([...r, -8], [...p, -8], [...p, wz], [...r, wz]); }); D.quad(...sh.map(p => [...p, -8]));
  for (let i = 0; i < 12; i++) box('well', 'mud', a, a + 1.1, c + (d - c) * i / 12, c + (d - c) * (i + 1) / 12, wz, -3 * (i + 1) / 12);
  for (const w of [[a - .3, b + .3, c - .3, c], [a - .3, b + .3, d, d + .3], [a - .3, a, c, d], [b, b + .3, c, d]]) { box('well', 'mud', ...w, 0, .55); S.solid(...w, 0, 1); }
  S.solid(a, b, c, d, 0, 1);
  // Garden house, west of the well, open to the east.
  const K = [-19, -12.5, 31, 37], kh = .7, kt = 3.5, kc = carve([[...K, 0, kt + .25]], [[-18.5, -15.2, 31.5, 36.5, kh, kt], [-14.8, K[1], 31.5, 36.5, kh, kt], [-15.2, -14.8, 33.45, 34.55, kh, kh + 2.05]], { lo: kh + .66, hi: kh + 1.7 });
  S.mesh('garden-house', 'white').add(kc.geo); for (const r of kc.stops) S.solid(...r, kh, kt); S.floor(...K, kh); for (const y of [32.8, 35.2]) column('garden-house', -13, y, kh, kt, .17);
  S.mesh('garden-house', 'mud').slab([[K[1], 0], [K[1] + 4.2, 0], [K[1], kh]], 'x', 33.2, 34.8); S.ramp(K[1], K[1] + 4.2, 33.2, 34.8, 'x', kh, 0);
  furnish(S, R, hall, jar); leaves(S, doors); neighbours(S); people(S);
  // Yard: granaries and ovens.
  for (const [x, y] of [[20, -26], [24.6, -26], [29.2, -26]]) { S.put('yard', 'mud', 'granary', () => new Geo().sheet(40, 22, (u, v) => { const a = u * 6.2832, k = v * 3.95, up = Math.min(1, Math.max(0, (k - 1.55) / 2.4)), w = 1 + .008 * Math.sin(a * 5 + k * 3) + .006 * Math.sin(a * 9 - k * 5), r = 1.9 * Math.cos(up * Math.PI / 2) ** .8 * w; return [Math.cos(a) * r, Math.sin(a) * r, Math.min(k, 1.55) + Math.sin(up * Math.PI / 2) * 2.15]; }, true), { x, y, z: 0 }); S.put('yard', 'timber', 'hatch', () => new Geo().box(-.3, .3, 1.84, 1.95, .35, 1.0), { x, y, z: 0 }); S.post(x, y, 1.95, 0, 3.7); }
  for (let i = 0; i < 4; i++) { S.put('yard', 'clay', 'oven', () => new Geo().lathe([[.52, 0], [.5, .6], [.42, 1], [.3, 1], [.36, .5], [0, .2]], 20), { x: 21 + i * 1.3, y: -16, z: 0 }); S.post(21 + i * 1.3, -16, .52, 0, 1); }
  byHand(S, mass, .035);
}

// Hand-laid mud: edges worn round, faces a little uneven (hand.mjs). Paint, floors and timbers follow the walls they lie on.
function byHand(S, mass, r) {
  const HOUSE = new Set([...INSIDE, ...SHELL, 'enclosure']);
  for (const [k, g] of S.meshes) {
    const [el, mat] = k.split('|'); if (g.asIs || !g.i.length || !HOUSE.has(el) || k.startsWith('garden-house|mud')) continue; // the ramp there has three-cornered faces
    if (mat === 'timber' || mat === 'upright') carry(g);
    else if (mat === 'mud' || mat === 'brick' || el === 'garden-house') hand(g, mass, { r: el === 'enclosure' ? r * 1.5 : r, step: el === 'enclosure' ? .8 : .4 });
    else if (mat === 'stone') hand(g, mass, { r: .018, step: .4 });
    else hand(g, null, { step: mat === 'floor' ? .8 : .4 });
  }
}

// Things of daily life. The kinds follow what the report found, mostly in the workmen's village (pp. 61-63); where they stand is ours.
function furnish(S, R, hall, jar) {
  const E = 'furniture', put = (mat, kind, make, x, y, z, rot = 0, s = 1) => S.put(E, mat, kind, make, { x, y, z, rot, s });
  const mat = ([a, b, c, d], z) => S.mesh(E, 'woven').card([a, c, z], [b, c, z], [b, d, z], [a, d, z], PIC.mat.uv);
  const mats = ([a, b, c, d], z, size = 1.1) => { const n = Math.max(1, Math.round((b - a) / size)), m = Math.max(1, Math.round((d - c) / size)); for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) mat([a + (b - a) * i / n, a + (b - a) * (i + 1) / n, c + (d - c) * j / m, c + (d - c) * (j + 1) / m], z); };
  const stool = (x, y, rot = 0, z = F) => { // low, four legs, a string seat
    put('timber', 'stool', () => { const g = new Geo(); for (const [i, j] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) rod(g, [[i * .2, j * .17, 0], [i * .17, j * .145, .15], [i * .185, j * .16, .33]], [.02, .018, .026], 8); for (const j of [-1, 1]) { rod(g, [[-.21, j * .165, .33], [.21, j * .165, .33]], .024, 8); rod(g, [[-.18, j * .15, .14], [.18, j * .15, .14]], .012, 6); } for (const i of [-1, 1]) rod(g, [[i * .19, -.18, .33], [i * .19, .18, .33]], .024, 8); return g; }, x, y, z, rot);
    put('rope', 'seat', () => new Geo().box(-.18, .18, -.155, .155, .32, .336), x, y, z, rot); S.post(x, y, .2, z, z + .4); };
  const tripod = (x, y, rot = 0) => { put('stone', 'tripod', () => { const g = new Geo(), arc = Array.from({ length: 13 }, (_, i) => [Math.cos(i / 12 * Math.PI) * .21, Math.sin(i / 12 * Math.PI) * .26 - .1]); g.prism(arc, .17, .25); for (const [i, j] of [[-.14, -.05], [.14, -.05], [0, .1]]) rod(g, [[i, j, 0], [i, j, .18]], .045, 8); return g; }, x, y, F, rot); S.post(x, y, .22, F, F + .3); };
  const table = (x, y, z, food = true) => { // a stone slab on ridges, with bread and fruit
    put('stone', 'table', () => new Geo().box(-.3, .3, -.2, .2, .1, .16).box(-.28, .28, -.18, -.12, 0, .1).box(-.28, .28, .12, .18, 0, .1), x, y, z); if (!food) return;
    put('basket', 'tray', () => new Geo().lathe([[.02, 0], [.17, .015], [.19, .04], [.17, .03], [0, .012]], 20), x - .1, y, z + .16);
    put('clay', 'loaf', () => new Geo().ball(0, 0, .025, .055, .04, .03, 10, 6), x - .15, y + .02, z + .175, .4); put('clay', 'loaf', null, x - .06, y - .04, z + .175, 1.9); put('red', 'fruit', () => new Geo().ball(0, 0, .03, .032, .032, .03, 10, 6), x + .16, y + .05, z + .16); put('red', 'fruit', null, x + .2, y - .02, z + .16); put('red', 'fruit', null, x + .13, y - .04, z + .16); };
  // A burning saucer lamp. bake.py takes the light 1.45 m above the foot of a flame, so the flame's foot lies below the lamp.
  const lamp = (x, y, z) => { put('clay', 'lamp', () => new Geo().lathe([[.03, 0], [.07, .025], [.062, .027], [0, .01]], 16), x, y, z); put('flame', 'lampflame', () => new Geo().lathe([[.0001, 1.368], [.011, 1.378], [.009, 1.395], [.0001, 1.425]], 10), x + .05, y, z - 1.35); };
  const pegs = (x, y, nx, ny) => { put('mud', 'bracket', () => new Geo().box(-.09, .09, -.09, .09, -.05, 0), x + nx * .09, y + ny * .09, F + 1.45); lamp(x + nx * .09, y + ny * .09, F + 1.45); }; // a lamp on a bracket of mud over two pegs
  const cushion = (x, y, z, rot = 0) => { const g = S.mesh(E, 'woven'), c = Math.cos(rot), k = Math.sin(rot), at = (u, v, h) => [x + u * c - v * k, y + u * k + v * c, z + h], h = .26, d = .13, [u0, v0, u1, v1] = PIC.cloth.uv, uv = [u0, v0, u1, v1], side = [u0, v0, u1, v0 + (v1 - v0) * .4]; const q = .2; g.card(at(-q, -q, d), at(q, -q, d), at(q, q, d), at(-q, q, d), uv); const r = [[-h, -h], [h, -h], [h, h], [-h, h]], t = [[-q, -q], [q, -q], [q, q], [-q, q]]; r.forEach((p, i) => { const n = (i + 1) % 4; g.card(at(...p, .03), at(...r[n], .03), at(...t[n], d), at(...t[i], d), side); }); };
  const pot = (kind, mat, profile) => (x, y, z, s = 1) => { put(mat, kind, () => new Geo().lathe(profile, 24), x, y, z, 0, s); };
  const tall = pot('amphora', 'clay', [[0, .06], [.07, .08], [.17, .3], [.185, .5], [.12, .68], [.065, .76], [.065, .86], [.085, .88], [.05, .88], [0, .8]]), ring = pot('ringstand', 'clay', [[.17, 0], [.12, .09], [.15, .18], [.12, .18], [.1, .09], [.14, 0]]), bowl = pot('bowl', 'clay', [[.05, 0], [.13, .05], [.15, .09], [.14, .09], [0, .03]]), basket = pot('basket', 'basket', [[.16, 0], [.22, .14], [.2, .3], [.21, .31], [.12, .37], [0, .39]]);
  const stand = (x, y, s = 1) => { ring(x, y, F, s); tall(x, y, F + .06 * s, s); S.post(x, y, .2, F, F + 1); };
  // The made-up bed of Merit (Museo Egizio, Suppl. 8629: 1.77 x 0.665 x 0.765 m): white, on lion's legs, with sheets, a blanket and two head-rests. u runs from head to foot.
  const bed = (x, y, rot) => {
    const z = F + .15, L = .885, W = .3325, at = (mat, kind, make) => put(mat, kind, make, x, y, z, rot);
    at('white', 'bedframe', () => {
      const g = new Geo(); for (const k of [-1, 1]) rod(g, [[-L, k * (W - .03), .37], [0, k * (W - .03), .355], [L, k * (W - .03), .37]], .028, 10); for (const k of [-1, 1]) rod(g, [[k * (L - .03), -W, .37], [k * (L - .03), W, .37]], .028, 10);
      for (const u of [-L + .1, L - .1]) for (const k of [-1, 1]) { const v = k * (W - .035); rod(g, [[u + .015, v, .05], [u - .02, v, .13], [u - .012, v, .2], [u + .018, v, .28], [u, v, .37]], [.022, .021, .026, .036, .04], 10); g.ball(u + .03, v, .055, .05, .03, .026, 10, 6); g.add(new Geo().lathe([[0, 0], [.03, 0], [.034, .015], [.028, .03], [0, .032]], 12), { x: u + .02, y: v }); }
      g.box(L - .03, L, -W, W, .38, .765); for (const v of [-W, -.13, .1, W - .03]) g.box(L - .042, L - .03, v, v + .03, .38, .765); g.box(L - .042, L - .03, -W, W, .735, .765); return g; });
    at('rope', 'bedcord', () => new Geo().box(-L + .04, L - .04, -W + .04, W - .04, .35, .362));
    const spread = (u0, u1, up, low, wave) => () => { const w = W + .012 + up, path = [[-w - .012, low], [-w - .008, .36], [-w + .035, .41 + up], [-.12, .418 + up], [.12, .418 + up], [w - .035, .41 + up], [w + .008, .36], [w + .012, low]], top = (p, q) => .006 * Math.sin(p * 23 + q * 9) * Math.sin(q * 17 + p * 5) * wave;
      return new Geo().sheet(24, 21, (p, q) => { const t = q * 7, i = Math.min(6, Math.floor(t)), f = t - i, m = [0, 1].map(k => path[i][k] + (path[i + 1][k] - path[i][k]) * f), hang = q < .15 || q > .85; return [u0 + (u1 - u0) * p, m[0] + (hang ? .007 * Math.sin(p * 31) * wave : 0), m[1] + (hang ? .012 * Math.sin(p * 11 + 1) * wave : top(p, q))]; }); };
    at('linen', 'bedsheet', spread(-L + .035, L - .045, 0, .24, 1)); at('blanket', 'bedblanket', spread(-.28, L - .05, .02, .2, 1)); at('linen', 'bedfold', spread(-.34, -.16, .04, .19, 1));
    at('linen', 'mattress', () => new Geo().box(-L + .035, L - .045, -W + .02, W - .02, .362, .405));
    const rest = v => () => { const g = new Geo(), n = 10, arc = r => Array.from({ length: n + 1 }, (_, i) => { const a = Math.PI * (1.18 + .64 * i / n); return [Math.cos(a) * r, .27 + Math.sin(a) * r]; }), k = new Geo().slab([...arc(.125), ...arc(.105).reverse()], 'y', -.04, .04); return g.add(k, { x: -L + .22, y: v, z: .42 }).box(-L + .195, -L + .245, v - .022, v + .022, .45, .568).box(-L + .175, -L + .265, v - .09, v + .09, .425, .45); };
    at('timber', 'headrest', rest(-.15)); at('linen', 'wrappedrest', rest(.15));
    const [c, k] = [Math.abs(Math.cos(rot)), Math.abs(Math.sin(rot))], a = c * L + k * W, b = k * L + c * W; S.solid(x - a, x + a, y - b, y + b, F, F + .9);
  };
  // A lamp on a wooden stand shaped like a papyrus stalk, about 1.5 m tall, as in the same tomb.
  const lampstand = (x, y, z) => { put('timber', 'lampstand', () => new Geo().lathe([[0, 0], [.13, 0], [.14, .03], [.11, .06], [.03, .08], [.026, .3], [.02, 1.2], [.024, 1.26], [.03, 1.27], [.024, 1.29], [.045, 1.36], [.085, 1.46], [.09, 1.48], [0, 1.47]], 20), x, y, z); lamp(x, y, z + 1.48); S.post(x, y, .15, z, z + 1.5); };
  // A white chest with bands painted to look like inlay.
  const painted = (x, y, rot = 0) => {
    put('white', 'whitechest', () => { const g = new Geo().box(-.34, .34, -.2, .2, .1, .44); for (const i of [-1, 1]) for (const j of [-1, 1]) g.box(i * .31 - .03, i * .31 + .03, j * .17 - .03, j * .17 + .03, 0, .1); const lid = [[-.225, .44], [.225, .44], [.225, .47], [0, .56], [-.225, .47]]; return g.slab(lid, 'y', -.37, .37); }, x, y, F, rot);
    const bits = (kind, mat, pick) => put(mat, kind, () => { const g = new Geo(), t = .003, n = 22; for (const [h0, h1] of [[.13, .16], [.38, .41]]) { for (let i = 0; i < n; i++) if (pick(i)) for (const s of [-1, 1]) g.box(-.33 + .66 * i / n, -.33 + .66 * (i + .86) / n, s * .2 - t, s * .2 + t, h0, h1); for (let i = 0; i < 12; i++) if (pick(i)) for (const s of [-1, 1]) g.box(s * .34 - t, s * .34 + t, -.19 + .38 * i / 12, -.19 + .38 * (i + .86) / 12, h0, h1); }
      for (const u of [-.32, -.012, .296]) for (let i = 0; i < 7; i++) if (pick(i)) for (const s of [-1, 1]) g.box(u, u + .024, s * .2 - t, s * .2 + t, .17 + .2 * i / 7, .17 + .2 * (i + .86) / 7); return g; }, x, y, F, rot);
    bits('inlay1', 'blue', i => i % 4 === 0 || i % 4 === 2); bits('inlay2', 'red', i => i % 4 === 1); bits('inlay3', 'yellow', i => i % 4 === 3); S.post(x, y, .34, F, F + .7);
  };
  // The beauty box (Suppl. 8479: 0.49 x 0.295 x 0.22 m), a comb, small stone jars and a kohl tube of blue glass, on a low wooden table.
  const beauty = (x, y, rot) => { const at = (mat, kind, make, du = 0, dv = 0, h = .42, s = 1) => put(mat, kind, make, x + du * Math.cos(rot) - dv * Math.sin(rot), y + du * Math.sin(rot) + dv * Math.cos(rot), F + h, rot, s);
    at('timber', 'smalltable', () => { const g = new Geo().box(-.42, .42, -.24, .24, .385, .42).box(-.37, .37, -.2, -.17, .33, .385).box(-.37, .37, .17, .2, .33, .385); for (const i of [-1, 1]) for (const j of [-1, 1]) rod(g, [[i * .39, j * .21, 0], [i * .365, j * .185, .385]], [.018, .024], 8); return g; }, 0, 0, 0);
    at('yellow', 'beautybox', () => new Geo().box(-.245, .245, -.11, .11, 0, .23).slab([[-.12, .23], [.12, .23], [.12, .25], [0, .295], [-.12, .25]], 'y', -.255, .255), -.12, .06);
    at('blue', 'boxband', () => { const g = new Geo(); for (const s of [-1, 1]) { g.box(-.235, .235, s * .11 - .003, s * .11 + .003, .015, .035).box(-.235, .235, s * .11 - .003, s * .11 + .003, .195, .215); for (let i = 0; i < 5; i++) g.box(-.235 + .1125 * i, -.215 + .1125 * i, s * .11 - .003, s * .11 + .003, .035, .195); } return g; }, -.12, .06); at('red', 'boxfield', () => { const g = new Geo(); for (const s of [-1, 1]) for (let i = 0; i < 4; i++) g.box(-.205 + .1125 * i, -.133 + .1125 * i, s * .11 - .002, s * .11 + .002, .05, .18); return g; }, -.12, .06);
    const pot1 = () => new Geo().lathe([[0, 0], [.022, 0], [.036, .03], [.034, .055], [.02, .07], [.028, .08], [.018, .08], [0, .072]], 16); at('white', 'saltjar', pot1, .2, .1); at('white', 'saltjar', pot1, .29, .04, .42, .8); at('white', 'saltjar', pot1, .33, .13, .42, 1.2);
    at('glass', 'kohltube', () => new Geo().lathe([[0, 0], [.018, 0], [.012, .015], [.011, .07], [.02, .095], [.012, .095], [0, .09]], 12), .2, -.03); at('yellow', 'kohlband', () => new Geo().lathe([[.0122, .035], [.0128, .04], [.0128, .046], [.0122, .051]], 12), .2, -.03);
    at('timber', 'comb', () => { const g = new Geo().box(-.045, .045, 0, .025, 0, .008); for (let i = 0; i < 11; i++) g.box(-.044 + i * .0083, -.040 + i * .0083, -.03, 0, 0, .006); return g; }, .27, -.14); S.solid(x - .42, x + .42, y - .3, y + .3, F, F + .8); };
  // One high-backed chair on lion's legs, with a string seat.
  const chair = (x, y, rot) => {
    put('timber', 'chair', () => { const g = new Geo(); for (const k of [-1, 1]) { const v = k * .22; for (const u of [-.21, .21]) { rod(g, [[u + .012, v, .05], [u - .016, v, .14], [u + .012, v, .28], [u, v, .42]], [.02, .021, .031, .032], 10); g.ball(u + .025, v, .045, .045, .026, .024, 10, 6); g.add(new Geo().lathe([[0, 0], [.027, 0], [.03, .012], [0, .028]], 10), { x: u + .015, y: v }); } rod(g, [[-.23, v, .42], [.24, v, .42]], .024, 8); rod(g, [[-.21, v, .42], [-.27, v, .72], [-.31, v, .94]], [.024, .021, .018], 8); rod(g, [[-.02, v, .43], [-.14, v, .47], [-.23, v, .6]], .014, 8); }
      for (const u of [-.22, .23]) rod(g, [[u, -.22, .42], [u, .22, .42]], .023, 8); rod(g, [[-.31, -.235, .94], [-.31, .235, .94]], .022, 8); for (let i = 0; i < 6; i++) { const v = -.17 + i * .068; rod(g, [[-.225, v, .46], [-.27, v, .72], [-.308, v, .93]], .013, 6); } return g; }, x, y, F, rot);
    put('rope', 'chairseat', () => new Geo().box(-.21, .22, -.2, .2, .415, .43), x, y, F, rot); S.post(x, y, .28, F, F + 1); };

  // Central Hall: the divan is spread for the family and a guest.
  mats([3.0, hall[1] - .03, -2.5, 2.25], F + .106); for (const [y, r] of [[-1.7, .1], [-.55, -.08], [.75, .05], [1.8, -.1]]) cushion(hall[1] - .38, y, F + .1, r);
  table(3.55, -1.1, F + .11); table(3.55, 1.25, F + .11); stool(1.0, 1.25, .5); stool(.9, -1.35, -.4); tripod(-.3, .9, 1.2); bowl(-3.3, .55, F); lamp(4.3, -2.45, F + .24); lamp(4.3, 2.2, F + .24);
  for (const [x, y] of [[-4.1, -3.7], [-3.5, -3.8], [2.55, -4.0], [8.7, -2.25]]) stand(x, y); basket(9.3, -2.2, F);
  // Lamps where no daylight comes: the family's room, the two rooms with a recess, passages and stores.
  pegs(R[16][1], -8.2, -1, 0); pegs(R[16][0], -6.75, 1, 0); for (const k of [14, 15, 17, 18, 21, 27]) { const r = R[k]; r[1] - r[0] > r[3] - r[2] ? pegs((r[0] + r[1]) / 2, k < 16 ? r[2] : r[3], 0, k < 16 ? 1 : -1) : pegs(r[0], (r[2] + r[3]) / 2, 1, 0); }
  for (const q of [[9.7, 12.92, 0, -1], [12.11, 7.6, -1, 0], [9.38, 8.4, -1, 0], [-8.7, 8.61, 0, -1], [-12.19, 7, 1, 0], [12.11, 3.5, -1, 0], [8.8, -4.39, 0, 1], [5.12, -9.5, -1, 0], [3.8, -7.89, 0, 1], [12.19, -7.4, -1, 0], [12.19, -12, -1, 0], [-5.1, -8.06, 0, 1], [-9.19, -8.4, 1, 0], [-4.09, -9.6, -1, 0], [-10.57, -13.2, -1, 0], [-12.19, -9.6, 1, 0], [-10.2, -5.67, 0, -1]]) pegs(...q);
  // Guest rooms, the porter's room, stores, the servant's room and the wardrobe. The report proposes these uses (pp. 6-8); the things are ours.
  const chest = (x, y, rot = 0, linen = true) => { // a painted box with a sloping lid, and folded cloth on it
    put('timber', 'chest', () => { const g = new Geo(); g.box(-.36, .36, -.22, .22, .1, .46).box(-.39, .39, -.25, .25, .46, .5); for (const i of [-1, 1]) for (const j of [-1, 1]) g.box(i * .33 - .03, i * .33 + .03, j * .19 - .03, j * .19 + .03, 0, .1); return g; }, x, y, F, rot);
    put('yellow', 'chestband', () => { const g = new Geo(); for (const s of [-1, 1]) g.box(-.3, .3, s * .2205 - .004, s * .2205 + .004, .2, .23).box(-.3, .3, s * .2205 - .004, s * .2205 + .004, .36, .39); return g; }, x, y, F, rot);
    if (linen) { put('white', 'linen', () => new Geo().box(-.24, .02, -.16, .16, .5, .54).box(-.23, .01, -.15, .15, .54, .575).box(.07, .28, -.14, .14, .5, .545), x, y, F, rot); } S.post(x, y, .36, F, F + .7); };
  const sleeps = (b, x, y, r) => { mats(b, F + .012, .8); cushion(x, y, F + .012, r); };
  sleeps([7.95, 9.85, 10.3, 11.1], 9.6, 10.7, .1); stand(11.7, 12.5); basket(7.7, 12.6, F); sleeps([11.2, 12.0, 5.6, 7.5], 11.6, 5.95, 0); basket(10.3, 5.8, F); stool(10.6, 7.6, .4); sleeps([8.5, 9.3, 7.3, 9.2], 8.9, 8.9, 0); stand(7.7, 9.1);
  S.mesh(E, 'timber').box(-9.86, -9.4, 6.9, 7.75, F, F + 1.15).box(-9.4, -9.375, 6.94, 7.31, F + .08, F + 1.08).box(-9.4, -9.375, 7.34, 7.71, F + .08, F + 1.08); S.solid(-9.86, -9.4, 6.9, 7.75, F, F + 1.2); stool(-8.3, 7.7, .3); // the porter's cupboard
  stand(-11.8, 8.15); basket(-10.7, 8.2, F); chest(-10.72, 6.9, Math.PI / 2);
  sleeps([4.1, 4.9, -10.85, -8.95], 4.5, -10.5, 0); basket(2.95, -8.75, F); // a servant's room
  chest(-4.5, -10.4, Math.PI / 2); chest(-4.5, -9.2, Math.PI / 2, false); chest(-5.5, -8.75); chest(-7.12, -8.7, Math.PI / 2); stand(8.7, -5.6);
  for (const y of [2.85, 3.4, 3.95]) tall(11.85, y, F, .9); basket(10.6, 4.2, F); // the closet under the stairs
  // The hearth is lit.
  S.put(E, 'ember', 'embers', () => new Geo().ball(0, 0, .105, .2, .2, .045, 12, 5), { x: 1.95, y: -.13, z: F });
  // North Loggia: a seat for those who wait.
  mats([4.2, 6.4, 11.35, 12.75], F + .012); stool(3.4, 11.9, .3); table(5.3, 11.6, F + .012, false); stand(-8.9, 6.2); stand(-8.3, 6.0);
  // West Loggia.
  mats([-12.35, -10.8, -1.2, 1.2], F + .012); cushion(-12.05, -.6, F + .01, .1); cushion(-12.05, .6, F + .01, -.1); stool(-11.6, 2.1, 1.1); basket(-7.2, -2.4, F);
  // The family's room and the two rooms with a recess.
  mats([R[16][0] + .1, -2.2, -8.95, -7.05], F + .106); cushion(R[16][0] + .4, -8.4, F + .1, .1); cushion(R[16][0] + .4, -7.5, F + .1, -.1); stool(.55, -8.6, .7); basket(1.2, -9.6, F, 1.1);
  bed(7.2, -13.66, 0); lampstand(8.45, -13.3, F + .15); put('timber', 'footstep', () => new Geo().box(-.28, .28, -.11, .11, .09, .13).box(-.25, -.2, -.1, .1, 0, .09).box(.2, .25, -.1, .1, 0, .09), 7.3, -13.12, F + .15);
  mats([6.35, 8.35, -12.7, -11.5], F + .012, 1); beauty(6.4, -12.25, .35); chair(8.1, -11.95, 2.2); painted(6.02, -10.7, Math.PI / 2); basket(8.65, -10.7, F, 1.1);
  bed(-4.12, -12.96, -Math.PI / 2); lampstand(-4.75, -11.86, F + .15); painted(-7.6, -14.0); chair(-6.6, -13.7, 1.9);
  // Storerooms: jars and baskets on the shelves.
  for (const [k, north] of [[14, 1], [15, 1], [17, 0], [18, 0]]) { const r = R[k], y = north ? r[3] - .3 : r[2] + .3; for (let i = 0; i < 4; i++) { const x = r[0] + (r[1] - r[0]) * (i + .5) / 4; (i + k) % 3 ? tall(x, y, F + .7, .72) : basket(x, y, F + .75, .85); } }
}

// Long after: what the excavators uncovered. Low walls, the stone bases, steps and slab; wood, paint and roofs are gone.
function ruin(S, doors, porch, stair, box, carve) {
  const { 12: under, 23: screened, ...R } = plan.rooms, H = plan.house, hall = R[8], po = [H[0], -6.1, H[3], 19.45];
  const c = carve([[...H, 0, F + 1.3], [...po, 0, F + 1.3]], [...Object.values(R).map(r => [...r, F, 9]), ...doors.map(([, d]) => [...d.slice(0, 4), F, 9])], { lo: F + .66, hi: F + 1.7 }); // only for walking: after.mjs draws the worn walls
  for (const b of c.stops) S.solid(...b, F, F + 2); S.floor(...H, F); S.floor(...po, F); const at = after(S, { rooms: plan.rooms, house: H, porch, doors, PIC, F, land: high }); shut(S, at);
  for (const r of [...Object.values(R)]) tiled(S, r);
  const base = (el, x, y, r) => { S.put(el, 'stone', `base${r}`, () => new Geo().lathe([[r * 1.55, 0], [r * 1.62, .06], [r * 1.5, .17], [0, .17]], 24), { x, y, z: F }); S.post(x, y, r * 1.62, F, F + .9); };
  for (const [k, el, r] of [[1, 'porch', .2], [3, 'north-loggia', .22], [8, 'hall', .27], [9, 'west-loggia', .22], [16, 'inner-room', .22]]) for (const [x, y] of plan.columns[k]) base(el, x, y, r);
  box('hall', 'oldbrick', 2.83, hall[1], -2.68, 2.42, F, F + .1); box('hall', 'stone', hall[0], hall[0] + 1.33, -1, 1, F, F + .16); S.floor(2.83, hall[1], -2.68, 2.42, F + .1); S.solid(hall[0], hall[0] + 1.33, -1, 1, F, F + .9);
  box('inner-room', 'stone', -1.55, 0, R[16][2], R[16][2] + 1.2, F, F + .16);
  const step = [-5.7, -.45, 14.1, 16.55]; for (let i = 0; i < 6; i++) box('porch', 'mud', po[1], step[1] - (step[1] - step[0]) * i / 6, step[2] - .24, step[3], F * i / 6, F * (i + 1) / 6);
  S.ramp(step[0], step[1], step[2] - .24, step[3], 'x', F, 0); S.floor(po[1], step[0], step[2] - .24, step[3], F);
  for (let i = 0; i < 4; i++) box('side-steps', 'mud', -14.7, H[0], -7.4, -3.5 - 2.4 * i / 4, F * i / 4, F * (i + 1) / 4);
  S.ramp(-14.7, H[0], -5.9, -3.5, 'y', F, 0); S.floor(-14.7, H[0], -7.4, -5.9, F);
  const s0 = stair[0] + .55; for (let i = 0; i < 5; i++) { box('stairs', 'mud', s0 + i * .33, stair[1], stair[2], stair[3], F + i * .17, F + (i + 1) * .17); } S.solid(s0 + .3, stair[1], stair[2], stair[3], F, F + 1.5);
}

// The great double doors stand open: planks on battens, folded back against the wall of the room behind.
function leaves(S, doors) {
  for (const [k, [a, b, c, d, z0, z1]] of doors) {
    if (!['3-8 middle', '8-16', '1-2'].includes(k)) continue; const alongX = alongY(k, plan.doors[k]), g = S.mesh('doors', 'upright'), w = (alongX ? b - a : d - c) / 2 - .03, h = z1 - z0 - .05, t = .045;
    for (const side of [0, 1]) { // each leaf lies in the thickness of the wall, along its cheek
      const L = Math.min(w, (alongX ? d - c : b - a) - .04), n = 4;
      for (let i = 0; i < n; i++) { const p = L * i / n + .004, q = L * (i + 1) / n - .004; alongX ? g.box(side ? b - .012 - t : a + .012, side ? b - .012 : a + .012 + t, c + .02 + p, c + .02 + q, z0 + .02, z0 + h) : g.box(a + .02 + p, a + .02 + q, side ? d - .012 - t : c + .012, side ? d - .012 : c + .012 + t, z0 + .02, z0 + h); }
      for (const z of [.3, h * .55, h - .3]) alongX ? g.box(side ? b - .03 - t : a + .012, side ? b - .012 : a + .03 + t, c + .03, c + .01 + L, z0 + z, z0 + z + .09) : g.box(a + .03, a + .01 + L, side ? d - .03 - t : c + .012, side ? d - .012 : c + .03 + t, z0 + z, z0 + z + .09);
    }
  }
}

// The household. Each one looks towards the point (tx, ty), mostly where a visitor stops.
function people(S) {
  const who = (name, x, y, z, tx, ty) => { S.statue('people', 'person', name, { x, y, z, rot: Math.atan2(ty - y, tx - x) }, 22); S.post(x, y, .24, z, z + 1.7); };
  who('doorman', .8, 14.7, 0, 2.6, 17.5); who('steward', -.2, 9.9, F, -5.4, 9.1); who('master', 1.05, -3.3, F, 0, 2.9); who('lady', -1.5, -6.6, F, .9, -7.2);
  who('baker', 23, -14.6, 0, 22.2, -12); who('gardener', 9.4, 31.9, 0, 14, 34); who('gardener', 25, 28.4, 0, 30, 32);
}

// Houses across the lanes: plain blocks behind their own walls, seen from the roof and over the garden wall.
function neighbours(S) {
  const E = 'neighbours', rnd = random(23), house = (x, y, w, d, big) => {
    const h = big ? 4.1 : 3.4, up = big ? h + 1.9 : h, solids = [[x, x + w, y, y + d, 0, h]], holes = [[x + .3, x + w - .3, y + .3, y + d - .3, h - .45, h]];
    if (big) solids.push([x + w * .28, x + w * .72, y + d * .3, y + d * .7, 0, up]), holes.push([x + w * .28 + .3, x + w * .72 - .3, y + d * .3 + .3, y + d * .7 - .3, up - .3, up]);
    if (big) holes[0] = [x + .3, x + w * .28, y + .3, y + d - .3, h - .45, h], holes.push([x + w * .72, x + w - .3, y + .3, y + d - .3, h - .45, h], [x + w * .28, x + w * .72, y + .3, y + d * .3, h - .45, h], [x + w * .28, x + w * .72, y + d * .7, y + d - .3, h - .45, h]);
    for (const [px, py, along] of [[x + w * .3, y, 1], [x + w * .7, y + d - .4, 1], [x, y + d * .4, 0], [x + w - .4, y + d * .6, 0]]) holes.push(along ? [px - .55, px + .55, py, py + .4, 1.9, 2.7] : [px, px + .4, py - .55, py + .55, 1.9, 2.7]);
    S.mesh(E, rnd() > .75 ? 'white' : 'mud').add(join(solids, holes).geo); S.solid(x, x + w, y, y + d, 0, up);
  };
  // Further off, the houses of the city, closer together: each stands on the land as terrain.json has it. Only that the city was crowded is known, not one of these places.
  const { xs, ys, h: Z } = terrain, spot = (L, v) => { let i = 0; while (i + 2 < L.length && L[i + 1] < v) i++; return [i, Math.max(0, Math.min(1, (v - L[i]) / (L[i + 1] - L[i])))]; }, land = (x, y) => { const [c, p] = spot(xs, x), [r, q] = spot(ys, y); return (Z[r][c] * (1 - p) + Z[r][c + 1] * p) * (1 - q) + (Z[r + 1][c] * (1 - p) + Z[r + 1][c + 1] * p) * q; }, far = random(77);
  for (let x = -270; x < 270; x += 19) for (let y = -290; y < 290; y += 18) {
    const w = 9 + 6 * far(), d = 9 + 5 * far(), px = x + 3 * far(), py = y + 3 * far(), tall = far() > .8, white = far() > .82, skip = far() > .8; if (skip || Math.max(Math.abs(px + w / 2), Math.abs(py + d / 2)) < 112) continue;
    const at = [land(px, py), land(px + w, py), land(px, py + d), land(px + w, py + d)], z = Math.min(...at), h = Math.max(...at) + 2.9 + .7 * far(), k = .35, solids = [[px, px + w, py, py + d, z - .3, h]], holes = [[px + k, px + w - k, py + k, py + d - k, h - .4, h]];
    if (tall) { const a = [px + w * .5, px + w, py, py + d * .5]; solids.push([...a, h - .5, h + 2.2]); holes[0] = [px + k, px + w * .5, py + k, py + d - k, h - .4, h]; holes.push([px + w * .5, px + w - k, py + d * .5, py + d - k, h - .4, h]); }
    S.mesh(E, white ? 'white' : 'mud').add(join(solids, holes).geo); S.solid(px, px + w, py, py + d, z, h);
  }
  // A lane of 5 m runs outside each side of the garden wall.
  for (const [x, y, w, d, big] of [[-54, -34, 17, 15, 1], [-52, -12, 13, 12, 0], [-55, 8, 18, 17, 1], [-50, 32, 12, 13, 0], [44, -36, 13, 13, 0], [45, -16, 18, 17, 1], [44, 8, 12, 13, 0], [45, 42, 17, 16, 1], [-27, 54, 16, 15, 1], [-4, 53, 12, 11, 0], [14, 54, 17, 16, 1], [-26, -57, 13, 13, 0], [-6, -60, 18, 17, 1], [19, -57, 13, 13, 0], [-82, -22, 18, 17, 1], [-80, 12, 13, 14, 0], [72, -30, 13, 14, 0], [74, 2, 18, 17, 1], [74, 34, 13, 13, 0], [-20, 82, 18, 16, 1], [18, 84, 13, 13, 0], [-14, -88, 13, 13, 0], [14, -90, 18, 16, 1]]) house(x, y, w, d, big);
  const P = planting(S, random(31), () => 0); for (const [x, y] of [[-36.5, -2], [-37, 26], [40.5, -2], [41, 24], [40.6, 60], [-8, 71], [8, 72], [2, -69], [64, -10], [-64, 4], [-62, 34], [66, 26]]) P.put(E, 'palm', x, y, 0, .95, false);
}

// Height of the wide land at any point.
const REINS = [[.539, .102, FLOOR + 1.146], [.539, -.102, FLOOR + 1.146]]; // the king's two fists (founders.py prints them), in the frame of the chariot
function high(x, y) {
  const { xs, ys, h } = terrain, spot = (L, v) => { let i = 0; while (i + 2 < L.length && L[i + 1] < v) i++; return [i, Math.max(0, Math.min(1, (v - L[i]) / (L[i + 1] - L[i])))]; }, [c, p] = spot(xs, x), [r, q] = spot(ys, y);
  return (h[r][c] * (1 - p) + h[r][c + 1] * p) * (1 - q) + (h[r + 1][c] * (1 - p) + h[r + 1][c + 1] * p) * q;
}

// The land from terrain.json (Copernicus DEM), outside the flat patch by the house. The steep edge of the high desert gets a rock surface.
function land(S, sand, mid) {
  const { xs, ys, h } = terrain, W = xs.length, V = ys.length, H = (r, c) => h[Math.max(0, Math.min(V - 1, r))][Math.max(0, Math.min(W - 1, c))], rock = S.mesh('ground', 'cliff'), ids = new Map();
  const vert = (g, r, c) => { const k = `${g === rock}|${r}|${c}`; if (!ids.has(k)) { const dx = (H(r, c + 1) - H(r, c - 1)) / (xs[Math.min(c + 1, W - 1)] - xs[Math.max(c - 1, 0)]), dy = (H(r + 1, c) - H(r - 1, c)) / (ys[Math.min(r + 1, V - 1)] - ys[Math.max(r - 1, 0)]), l = Math.hypot(dx, dy, 1); ids.set(k, g.vert(xs[c], ys[r], h[r][c], -dx / l, -dy / l, 1 / l)); } return ids.get(k); };
  for (let r = 0; r + 1 < V; r++) for (let c = 0; c + 1 < W; c++) {
    if (xs[c] >= -mid && xs[c + 1] <= mid && ys[r] >= -mid && ys[r + 1] <= mid) continue;
    const q = [h[r][c], h[r][c + 1], h[r + 1][c], h[r + 1][c + 1]], steep = (Math.max(...q) - Math.min(...q)) / Math.hypot(xs[c + 1] - xs[c], ys[r + 1] - ys[r]), g = steep > .06 && Math.hypot(xs[c], ys[r]) > 1500 ? rock : sand;
    const a = vert(g, r, c), b = vert(g, r, c + 1), e = vert(g, r + 1, c + 1), f = vert(g, r + 1, c); g.i.push(a, b, e, a, e, f);
  }
  const near = a => a.map((v, i) => [v, i]).filter(([v]) => Math.abs(v) < ({ before: 6300, after: 1600 }[S.phase] || 1300)).map(q => q[1]), kx = near(xs), ky = near(ys);
  S.nav.terrain = { xs: kx.map(i => xs[i]), ys: ky.map(i => ys[i]), h: ky.map(r => kx.map(c => h[r][c])) };
}

// How finely light is stored for each part, in metres a point; 0 for the grid alone (fine.py). Rooms come first.
const INSIDE = new Set(['hall', 'inner-room', 'north-loggia', 'west-loggia', 'porch', 'bedrooms', 'shelves', 'platform', 'hall-roof', 'hall-colour', 'loggia-windows', 'niches', 'doors']), SHELL = new Set(['walls', 'upper', 'stairs', 'side-steps', 'garden-house']);
const FLAT = new Set(['white', 'mud', 'blue', 'picture', 'floor', 'upright', 'timber', 'red', 'yellow', 'stone', 'green', 'column']);
export const fine = phase => phase !== 'complete' ? null : (el, mat, copies) => {
  if (!FLAT.has(mat)) return 0; if (copies) return (INSIDE.has(el) || SHELL.has(el)) && ['column', 'stone'].includes(mat) ? .03 : 0;
  return INSIDE.has(el) ? (mat === 'mud' ? .06 : mat === 'blue' || el === 'doors' ? .04 : .03) : el === 'walls' && mat === 'white' ? .045 : SHELL.has(el) ? .1 : el === 'enclosure' ? .2 : 0;
};
