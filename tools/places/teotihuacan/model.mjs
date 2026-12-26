// Teotihuacan: the house of Tepantitla, built from the measured plan. Horizontal positions come from plan.json (read by
// eye from Evans 2016, p. 151). NO height below comes from a source about Tepantitla: each one is a guess, listed under
// "assumed" in place.json. The wall paintings are photographs
// of the real walls, straightened and hung where they stand. The people stand where people.json puts them.
import { readFileSync } from 'node:fs';
import { carve, Geo, random } from '../lib.mjs';

export const materials = {
  ground: { colour: 'b9a588', surface: 'earth', rough: .97 },
  courtfloor: { clean: 1, bump: .5, colour: 'e6dfd0', surface: 'plaster', rough: .7 },
  plaster: { clean: 1, bump: .15, colour: 'ece6da', surface: 'plaster', rough: .85 },
  redplaster: { clean: 1, bump: .15, colour: '9c3b30', surface: 'plaster', rough: .6 },
  roof: { clean: 1, bump: .6, colour: 'd9d0bf', surface: 'plaster', rough: .9 },
  painted: { clean: 1, bump: .15, colour: 'ffffff', surface: 'plaster', rough: .6, picture: 'flat' },
  plainred: { clean: 1, bump: .15, colour: '8b443a', surface: 'plaster', rough: .6 },
  curb: { colour: '8b8782', surface: 'masonry', rough: .9 },
  clay: { colour: 'a8663f', surface: 'plaster', rough: .75 },
  basalt: { colour: '5d5a57', surface: 'masonry', rough: .95 },
  reed: { colour: 'b79f62', surface: 'earth', rough: .9 },
  maizeleaf: { colour: '7f9a46', surface: 'cloth', rough: .7, leaf: 1 },
  agaveleaf: { colour: '86a893', surface: 'cloth', rough: .6, leaf: 1 },
  nopalpad: { clean: 1, colour: '6d8a45', surface: 'plaster', rough: .65 },
  maizecob: { colour: 'd9ab4a', surface: 'plaster', rough: .8 },
  flame: { colour: 'ffb060', surface: 'polished', rough: 1, glow: 3 },
  pole: { colour: 'a98a62', surface: 'cedar', rough: .8 },
  rubble: { colour: 'b3a08c', surface: 'masonry', rough: .95, tile: .9 },
  oldfloor: { colour: 'cdbfa8', surface: 'plaster', rough: .95 },
  mound: { colour: 'a08a70', surface: 'rock', rough: 1 },
  person: { colour: 'ffffff', surface: 'cloth', rough: .9 },
  timber: { colour: '8a6a48', surface: 'cedar', rough: .7 },
};

const sheet = JSON.parse(readFileSync(new URL('../../../public/places/teotihuacan/reliefs.json', import.meta.url))).panels;
const plan = JSON.parse(readFileSync(new URL('./plan.json', import.meta.url))), folk = JSON.parse(readFileSync(new URL('./people.json', import.meta.url))).at;

// The ground: real heights from terrain.json, level round the house.
const land = JSON.parse(readFileSync(new URL('./terrain.json', import.meta.url)));
const height = (x, y) => { const f = v => { let i = 0; while (i < land.xs.length - 2 && land.xs[i + 1] <= v) i++; return [i, (v - land.xs[i]) / (land.xs[i + 1] - land.xs[i])]; }, [c, u] = f(x), [r, v] = f(y), h = land.h; return (h[r][c] * (1 - u) + h[r][c + 1] * u) * (1 - v) + (h[r + 1][c] * (1 - u) + h[r + 1][c + 1] * u) * v; };

// Guessed heights, in metres above the main court's floor.
export const H = { rooms: .45, wall: 3.35, beam: .28, roof: .35, parapet: .35, platform: 1.2, steps: 5, base: .75, patio2: .12 };

const G0 = -.32, CURB = .34, DOOR = 2.05; // metres: the stone edge of Patio 2 (by eye from photographs); door height above the room floor (a guess)
const flip = ([x0, x1, y0, y1]) => [x0, x1, -y1, -y0]; // plan.json has y to the south, the model has y to the north
const R = v => Math.round(v * 1000) / 1000;

// Three times: 'before' is open ground, 'complete' the painted house, 'after' the house as it may have looked when it was dug up.
export function build(S) {
  if (S.phase === 'before') return country(S);
  const ruin = S.phase === 'after', rnd0 = random(1942), wallof = ruin ? 'rubble' : 'plaster', floorof = ruin ? 'oldfloor' : 'courtfloor';
  const walls = plan.walls.map(flip), courts = Object.values(plan.courts).map(flip), top = H.wall;
  const [bx0, bx1, by0, by1] = flip(plan.platform.body), [ax0, ax1, ay0, ay1] = flip(plan.platform.apron), [sx0, sx1, sy0, sy1] = flip(plan.platform.steps);
  const X = [-14, 24.8], Y = [-20.75, 21.7];

  // Round timbers: a log lying along one axis. The thin poles above the logs are drawn by the viewer, on the roof's underside.
  const log = (g, axis, a, b, at, z, r) => g.bar(axis === 'x' ? [[a, at, z], [b, at, z]] : [[at, a, z], [at, b, z]], r, 10);

  // ---------- floors ----------
  // The rooms stand one step above the courts; each court is a hole in the raised floor.
  // Patio 2 is only a hand's breadth lower than its portico, with a stone curb: read by eye from the photographs.
  const names = Object.keys(plan.courts), deep = names.map(n => n === 'patio2' ? R(H.rooms - H.patio2) : 0);
  const raised = carve([[X[0], X[1], Y[0], Y[1], -.9, H.rooms]], courts.map((c, i) => { const w = names[i] === 'patio2' ? CURB : 0; return [c[0] - w, c[1] + w, c[2] - w, c[3] + w, deep[i], H.rooms]; }), { lo: 9, hi: 10 });
  S.mesh('house-walls', floorof).add(raised.geo);
  const xs = [...new Set([...X, ...courts.flatMap(c => [c[0], c[1]])])].sort((a, b) => a - b); // the floor to walk on, without the courts
  for (let i = 0; i + 1 < xs.length; i++) {
    let runs = [[Y[0], Y[1]]];
    for (const c of courts) if (c[0] < xs[i + 1] - 1e-6 && c[1] > xs[i] + 1e-6) runs = runs.flatMap(([a, b]) => [[a, Math.min(b, c[2])], [Math.max(a, c[3]), b]].filter(([u, v]) => v - u > 1e-6));
    for (const [a, b] of runs) S.floor(xs[i], xs[i + 1], a, b, H.rooms);
  }
  courts.forEach((c, i) => {
    S.floor(...c, deep[i]);
    if (names[i] === 'main') S.mesh('main-court', floorof).quad([c[0], c[2], .002], [c[1], c[2], .002], [c[1], c[3], .002], [c[0], c[3], .002]);
    if (names[i] !== 'patio2') return;
    const w = CURB, g = S.mesh('house-walls', 'curb'), z0 = deep[i], z1 = H.rooms + .012;
    g.box(c[0] - w, c[0], c[2] - w, c[3] + w, z0, z1); g.box(c[1], c[1] + w, c[2] - w, c[3] + w, z0, z1); g.box(c[0], c[1], c[2] - w, c[2], z0, z1); g.box(c[0], c[1], c[3], c[3] + w, z0, z1);
  });

  // ---------- walls, with a red band at the foot ----------
  // As a ruin: low and uneven, but the painted walls still stand to above their lower pictures. All of these heights are guesses.
  const painted = [[15.7, 16.2, 7.4, 17.2], [16, 23.7, 7.2, 7.55], [10.1, 10.45, 13.7, 17.15]], cut = ([a, b, c, d]) => { const along = b - a > d - c, n = Math.max(1, Math.round((along ? b - a : d - c) / 1.4)); return Array.from({ length: n }, (_, i) => { const q = along ? [a + (b - a) * i / n, a + (b - a) * (i + 1) / n, c, d] : [a, b, c + (d - c) * i / n, c + (d - c) * (i + 1) / n], tall = painted.some(w => Math.min(q[1], w[1]) - Math.max(q[0], w[0]) > .05 && Math.min(q[3], w[3]) - Math.max(q[2], w[2]) > .05); return [...q.map(R), H.rooms, R(H.rooms + (tall ? 1.95 + .2 * rnd0() : .5 + .55 * rnd0()))]; }); };
  const solid = ruin ? walls.flatMap(cut) : walls.map(w => [...w, H.rooms, top + H.beam]), body = carve(solid, [], { lo: H.rooms + .3, hi: H.rooms + 1.9 });
  S.mesh('house-walls', wallof).add(body.geo); for (const [a, b, c, d] of body.stops) S.solid(a, b, c, d, H.rooms, top);
  const t = .012; if (!ruin) S.mesh('house-walls', 'redplaster').add(carve(walls.map(([a, b, c, d]) => [a - t, b + t, c - t, d + t, H.rooms, H.rooms + H.base]), []).geo);

  // A gap of 0.7 to 1.7 m between two walls in one line is a doorway: a timber lintel, and wall above it.
  if (!ruin) for (const a of walls) for (const b of walls) for (const k of [0, 2]) {
    const m = 2 - k, lo = Math.max(a[m], b[m]), hi = Math.min(a[m + 1], b[m + 1]), g0 = a[k + 1], g1 = b[k];
    if (hi - lo < .2 || g1 - g0 < .7 || g1 - g0 > 1.7 || walls.some(w => w[k] < g1 - .01 && w[k + 1] > g0 + .01 && w[m] < hi && w[m + 1] > lo)) continue;
    const at = (e, l, h) => k ? [lo + l, hi - l, g0 - e, g1 + e, h[0], h[1]] : [g0 - e, g1 + e, lo + l, hi - l, h[0], h[1]], z = H.rooms + DOOR;
    S.mesh('house-walls', 'timber').box(...at(0, -.01, [z, z + .16])); S.mesh('house-walls', 'plaster').box(...at(0, .001, [z + .16, top + H.beam]));
  }

  // ---------- the wall paintings ----------
  // at(u, out): the place on the plan u metres from the painting's left end and out metres in front of its wall.
  const hang = (el, at, list) => { const g = S.mesh(el, 'painted'); for (const [name, out] of list) { if (ruin && ['deity', 'pendant-top'].includes(name)) continue; const p = sheet[name], [u, z] = p.at, [w, h] = p.m, a = at(u, out), b = at(u + w, out), z0 = H.rooms + z, z1 = z0 + h; g.card([...a, z0], [...b, z0], [...b, z1], [...a, z1], p.uv); } };
  const plain = (el, at, u1, z) => { const z1 = ruin ? Math.min(z, 1.92) : z; S.mesh(el, 'painted').card([...at(0, .014), H.rooms], [...at(u1, .014), H.rooms], [...at(u1, .014), H.rooms + z1], [...at(0, .014), H.rooms + z1], sheet.plain.uv); };
  const band = (el, at, u0, u1) => { const [a, b] = at(u0, 0), [c, e] = at(u1, .05); S.mesh(el, 'plainred').box(Math.min(a, c), Math.max(a, c), Math.min(b, e), Math.max(b, e), H.rooms + .87, H.rooms + 1.18); S.mesh(el, 'painted').card([...at(u0, .052), H.rooms + .87], [...at(u1, .052), H.rooms + .87], [...at(u1, .052), H.rooms + 1.18], [...at(u0, .052), H.rooms + 1.18], sheet.plain.uv); }; // the framed band stands out from the wall
  const mountain = (u, o) => [15.8 - o, 11.5 - u], pendant = (u, o) => [15.8 - o, 17.1 - u], west = (u, o) => [16.1 + o, 7.5 + u], south = (u, o) => [23.6 - u, 7.5 + o], fields = (u, o) => [10.4 + o, 13.75 + u];
  plain('mural-portico2-3', mountain, 4, 2.88); band('mural-portico2-3', mountain, .7, 4); hang('mural-portico2-3', mountain, [['water', .018], ['deity', .018], ['water-jamb', .018], ['water-band', .054]]);
  plain('mural-portico2-2', pendant, 4, 2.88); band('mural-portico2-2', pendant, 0, 3.3); hang('mural-portico2-2', pendant, [['pendant', .018], ['pendant-top', .018], ['pendant-jamb', .018], ['pendant-band', .054]]);
  plain('mural-room2', west, 4, 1.77); plain('mural-room2', south, 7.5, 1.77); hang('mural-room2', west, [['priests-west', .018]]); hang('mural-room2', south, [['priests-south', .018]]);
  plain('mural-portico2-6', fields, 3.35, 1.5); hang('mural-portico2-6', fields, [['fields-jamb', .018], ['fields', .018]]);

  // ---------- pillars and corner piers ----------
  const half = plan.pillars.size / 2, posts = [...plan.pillars.at.map(([x, y]) => [x - half, x + half, -y - half, -y + half]), ...plan.corner_piers.map(flip)];
  for (const [a, b, c, d] of posts) { S.mesh('house-walls', wallof).box(a, b, c, d, H.rooms, ruin ? H.rooms + .45 + .3 * rnd0() : top); if (!ruin) S.mesh('house-walls', 'redplaster').box(a - t, b + t, c - t, d + t, H.rooms, H.rooms + H.base); S.solid(a, b, c, d, H.rooms, top); }

  // ---------- platform: a sloping foot under an upright framed panel ----------
  const P = S.mesh('platform', wallof), foot = .4, lean = .22, z1 = H.rooms + H.platform, zf = H.rooms + H.platform * foot;
  const low = [[bx0, by0], [bx1, by0], [bx1, by1], [bx0, by1]], high = [[bx0 + lean, by0 + lean], [bx1 - lean, by0 + lean], [bx1 - lean, by1 - lean], [bx0 + lean, by1 - lean]];
  low.forEach((a, i) => { const j = (i + 1) % 4; P.quad([...a, H.rooms], [...low[j], H.rooms], [...high[j], zf], [...high[i], zf]); });
  const rim = .14, out = .06; P.box(bx0, bx1, by0, by1, zf + rim, z1 - rim);
  // The painting with the darts, on the platform's south side: none of our photographs shows it clearly, so only its red ground is drawn.
  S.mesh('mural-patio9', 'painted').card([12.4, by0 - .012, zf + rim], [15.3, by0 - .012, zf + rim], [15.3, by0 - .012, z1 - rim], [12.4, by0 - .012, z1 - rim], sheet.plain.uv);
  for (const [a, b] of [[zf, zf + rim], [z1 - rim, z1]]) P.box(bx0 - out, bx1 + out, by0 - out, by1 + out, a, b);
  S.floor(bx0 - out, bx1 + out, by0 - out, by1 + out, z1); S.solid(bx0, bx1, by0, by1, H.rooms, z1 - .02);
  P.box(ax0, ax1, ay0, ay1, H.rooms, H.rooms + .02);
  const stair = [[bx0 - .001, .003]]; for (let i = H.steps; i > 0; i--) { const z = z1 * i / H.steps - .001; stair.push([sx0 + (bx0 - sx0) * i / H.steps - (i === H.steps ? .001 : 0), z], [sx0 + (bx0 - sx0) * (i - 1) / H.steps, z]); } stair.push([sx0, .003]);
  P.slab(stair, 'x', sy0, sy1);
  S.ramp(sx0, bx0, sy0, sy1, 'x', 0, z1);

  if (ruin) return country(S);

  // ---------- the temple on the platform: its size is published, its walls, porch, door and roof are guesses ----------
  const T = { in: .3, wall: .42, high: 2.9, porch: 3, door: 1.5 }, tx0 = bx0 + T.in, tx1 = bx1 - T.in, ty0 = by0 + T.in, ty1 = by1 - T.in, xd = bx0 + T.porch, ym = R((sy0 + sy1) / 2), zt = z1 + T.high;
  const cella = [[tx0, tx1, ty0, ty0 + T.wall], [tx0, tx1, ty1 - T.wall, ty1], [tx1 - T.wall, tx1, ty0, ty1], [xd, xd + T.wall, ty0, ym - T.door / 2], [xd, xd + T.wall, ym + T.door / 2, ty1]].map(w => [...w, z1, zt + H.beam]);
  const tw = carve(cella, [], { lo: z1 + .3, hi: z1 + 1.9 }); S.mesh('temple', 'plaster').add(tw.geo); for (const [a, b, c, d] of tw.stops) S.solid(a, b, c, d, z1, zt);
  S.mesh('temple', 'redplaster').add(carve(cella.map(([a, b, c, d]) => [a - t, b + t, c - t, d + t, z1, z1 + H.base]), []).geo);
  S.mesh('temple', 'timber').box(xd - .01, xd + T.wall + .01, ym - T.door / 2, ym + T.door / 2, z1 + DOOR + .2, z1 + DOOR + .38); S.mesh('temple', 'plaster').box(xd + .001, xd + T.wall - .001, ym - T.door / 2, ym + T.door / 2, z1 + DOOR + .38, zt + H.beam);
  for (const y of [ty0 + (ty1 - ty0) / 3, ty0 + (ty1 - ty0) * 2 / 3]) { const a = tx0, b = tx0 + .5, c = R(y - .25), d = R(y + .25); S.mesh('temple', 'plaster').box(a, b, c, d, z1, zt); S.mesh('temple', 'redplaster').box(a - t, b + t, c - t, d + t, z1, z1 + H.base); S.solid(a, b, c, d, z1, zt); }
  S.mesh('temple', 'timber').box(tx0 + .1, tx0 + .4, ty0 + T.wall, ty1 - T.wall, zt, zt + .14); for (let x = tx0 + .85; x < tx1 - .5; x += .8) if (Math.abs(x - xd - T.wall / 2) > .3) log(S.mesh('temple', 'timber'), 'y', ty0 + T.wall, ty1 - T.wall, R(x), zt + .2, .085);
  S.mesh('temple', 'roof').box(tx0 - .15, tx1 + .15, ty0 - .15, ty1 + .15, zt + H.beam, zt + H.beam + H.roof);
  const tz = zt + H.beam + H.roof; S.mesh('temple', 'plaster').add(carve([[tx0 - .15, tx1 + .15, ty0 - .15, ty1 + .15, tz, tz + H.parapet]], [[tx0 + .15, tx1 - .15, ty0 + .15, ty1 - .15, tz, tz + 1]], { base: false }).geo);
  const horn = () => new Geo().slab([[-.36, 0], [.36, 0], [.36, .24], [.23, .24], [.23, .48], [.1, .48], [.1, .72], [-.1, .72], [-.1, .48], [-.23, .48], [-.23, .24], [-.36, .24]], 'x', -.08, .08);
  for (let i = 0; i < 6; i++) S.put('temple', 'redplaster', 'horn', horn, { x: tx0, y: ty0 + (ty1 - ty0) * (i + .5) / 6, z: tz + H.parapet, rot: Math.PI / 2 });

  // ---------- roofs: everything but the courts, the platform and its apron ----------
  const open = [...courts, [ax0, X[1], Math.min(ay0, by0) - .3, Math.max(ay1, by1) + .3]].map(c => [...c, 0, 9]);
  const roof = carve([[X[0], X[1], Y[0], Y[1], top + H.beam, top + H.beam + H.roof]], open, { base: false });
  S.mesh('roofs', 'roof').add(roof.geo);
  const edge = courts.map(([a, b, c, d]) => [a - .3, b + .3, c - .3, d + .3, top + H.beam + H.roof, top + H.beam + H.roof + H.parapet]);
  S.mesh('roofs', 'plaster').add(carve(edge, open).geo);
  // Beams carry the roof across the porticoes; they run east to west and stop at the open courts.
  const beam = S.mesh('roofs', 'timber');
  for (let y = Y[0] + .4; y < Y[1]; y += .8) {
    let runs = [[X[0] + .4, X[1] - .4]];
    for (const c of open) if (y > c[2] - .1 && y < c[3] + .1) runs = runs.flatMap(([a, b]) => [[a, Math.min(b, c[0])], [Math.max(a, c[1]), b]].filter(([u, v]) => v - u > .1));
    for (const [a, b] of runs) log(beam, 'x', R(a), R(b), R(y), top + .13, .105);
  }

  // Thin poles lie close together across the beams and carry the earth of the roof. Only their undersides are drawn.
  { const g = S.mesh('roofs', 'pole'), rp = .036, zp = top + H.beam, wob = random(12), full = [...open, ...walls.map(w => [w[0] - .01, w[1] + .01, w[2], w[3]])];
    for (let x = X[0] + .1; x < X[1] - .05; x += .078) {
      let runs = [[Y[0] + .05, Y[1] - .05]]; const u = R(x + (wob() - .5) * .012), q = rp * (.86 + .28 * wob());
      for (const c of full) if (u > c[0] - .02 && u < c[1] + .02) runs = runs.flatMap(([a, b]) => [[a, Math.min(b, c[2])], [Math.max(a, c[3]), b]].filter(([v, w]) => w - v > .1));
      for (const [a, b] of runs) { const p = [[-q, 0], [-q * .62, -q * .9], [q * .62, -q * .9], [q, 0]]; for (let i = 0; i < 3; i++) { const [k, l] = [p[i], p[i + 1]]; g.quad([u + k[0], a, zp + k[1]], [u + k[0], b, zp + k[1]], [u + l[0], b, zp + l[1]], [u + l[0], a, zp + l[1]]); } }
    } }

  // Stepped ornaments along the edge above the main court. Their shape is the common stepped one, not found at this house.
  const crest = () => new Geo().slab([[-.3, 0], [.3, 0], [.3, .2], [.19, .2], [.19, .4], [.08, .4], [.08, .6], [-.08, .6], [-.08, .4], [-.19, .4], [-.19, .2], [-.3, .2]], 'x', -.07, .07);
  { const [a, b, c, d] = courts[names.indexOf('main')], z = top + H.beam + H.roof + H.parapet, n = 9;
    for (let i = 0; i < n; i++) { const t2 = (i + .5) / n; for (const y of [c - .15, d + .15]) S.put('roofs', 'redplaster', 'crest', crest, { x: a + (b - a) * t2, y, z }); S.put('roofs', 'redplaster', 'crest', crest, { x: a - .15, y: c + (d - c) * t2, z, rot: Math.PI / 2 }); } }

  // ---------- neighbouring compounds: three simple shapes on a regular grid (an illustration, not a plan) ----------
  const block = k => () => {
    const w = 28, yards = [[[-8, 8, -8, 8], [14, 22, 12, 21], [-22, -14, -20, -12]], [[-18, -4, -6, 9], [8, 20, -18, -8], [9, 17, 10, 20]], [[-6, 10, 2, 17], [-21, -13, -19, -9], [6, 16, -20, -12]]][k];
    return carve([[-w, w, -w, w, 0, 4], [-w, w, -w, -w + .4, 4, 4.4], [-w, w, w - .4, w, 4, 4.4], [-w, -w + .4, -w, w, 4, 4.4], [w - .4, w, -w, w, 4, 4.4], ...(k ? [[-27, -19, 14, 26, 4, 5.2]] : [[16, 26, -26, -14, 4, 5.4]])], yards.map(y => [...y, .3, 9])).geo;
  }, rnd = random(500), redBand = () => { const g = new Geo(), w = 28; for (const q of [[-w - .03, w + .03, -w - .03, -w], [-w - .03, w + .03, w, w + .03], [-w - .03, -w, -w, w], [w, w + .03, -w, w]]) g.box(...q, -.5, 1.15); return g; };
  for (let i = -4; i <= 4; i++) for (let j = -5; j <= 5; j++) {
    if (!i && !j || i === 1 && j === 0) continue; // the house itself, and an open plot east of it
    const k = Math.floor(rnd() * 3), x = 5.4 + i * 60.5, y = .5 + j * 60.5, turn = Math.floor(rnd() * 4) * Math.PI / 2;
    const z = Math.min(...[-28, 28].flatMap(a => [-28, 28].map(b => height(x + a, y + b)))); S.put('neighbours', 'plaster', 'block' + k, block(k), { x, y, z, rot: turn }); S.put('neighbours', 'redplaster', 'redband', redBand, { x, y, z, rot: turn }); S.solid(x - 28, x + 28, y - 28, y + 28, z - .1, z + 4.3);
  }

  // ---------- plants and household things (illustration) ----------
  const agave = () => { const g = new Geo(); for (let i = 0; i < 22; i++) { const a = i * 2.39996, r = .25 + i * .038, up = 1.05 - i * .036, c = Math.cos(a), q = Math.sin(a), w = .075; g.sheet(2, 5, (u, v) => { const e = (u - .5) * 2 * w * (1 - v ** 3) * (.6 + 1.2 * v * (1 - v)), d = .06 + r * v * (1 + .25 * v), lift = up * v * (1.15 - .25 * v) + Math.abs(u - .5) * .07 * (1 - v); return [c * d + q * e, q * d - c * e, lift]; }); } return g; };
  const nopal = () => { const g = new Geo(), pad = (x, y, z, r, t) => g.ball(x, y, z, r * .72, .05, r, 12, 7, t); pad(0, 0, .26, .3, 0); pad(-.2, .02, .72, .26, .35); pad(.21, -.02, .7, .27, -.4); pad(-.42, .03, 1.1, .2, .6); pad(-.1, 0, 1.14, .21, -.1); pad(.46, -.02, 1.06, .22, -.55); pad(.16, .02, 1.12, .19, .1); return g; };
  const maize = () => { const g = new Geo().bar([[0, 0, 0], [.01, 0, .9], [.03, .01, 1.8]], [.018, .015, .006], 5); for (let i = 0; i < 8; i++) { const a = i * Math.PI * .97, c = Math.cos(a), q = Math.sin(a), z = .25 + i * .18, l = .62 - i * .03; for (const side of [0, 1]) g.sheet(1, 5, (u, v) => { const e = ((side ? 1 - u : u) - .5) * .075 * (1 - .97 * v ** 2), d = l * v; return [c * d + q * e, q * d - c * e, z + .34 * v - .62 * v * v]; }); } return g; };
  const round = (p, n = 28) => () => new Geo().lathe(p, n), F = H.rooms;
  // The open plot east of the house: rows of maize, with agave and prickly pear at the edges. All three plants were found at the city.
  for (let r = 0; r < 26; r++) for (let q = 0; q < 34; q++) { const x = 44 + r * 1.15 + rnd() * .3, y = -21 + q * 1.2 + rnd() * .3; S.put('daily-life', 'maizeleaf', 'maize', maize, { x, y, z: G0, rot: rnd() * 6.28, s: .8 + rnd() * .35 }); }
  for (let q = 0; q < 16; q++) { S.put('daily-life', 'agaveleaf', 'agave', agave, { x: 40.2 + rnd() * .6, y: -20 + q * 2.6, z: G0, rot: rnd() * 6.28, s: .9 + rnd() * .5 }); if (q % 2) S.put('daily-life', 'nopalpad', 'nopal', nopal, { x: 37.6 + rnd(), y: -19 + q * 2.6, z: G0, rot: rnd() * 6.28, s: .9 + rnd() * .5 }); }
  const jar = round([[.0001, .01], [.1, 0], [.21, .13], [.25, .29], [.2, .44], [.1, .51], [.105, .57], [.15, .61], [.13, .61], [.085, .56], [.0001, .5]]), bowl = round([[.0001, .01], [.07, 0], [.15, .06], [.18, .12], [.165, .12], [.13, .065], [.0001, .03]]);
  for (const [x, y, k] of [[-12.6, 3.7, 1.1], [-12.55, 3.1, .9], [-12.0, 3.75, .7], [-6.9, 10.6, 1], [-6.4, 10.75, .75], [22.9, 16.4, 1.05], [23.3, 15.8, .85], [17.0, 16.6, .8]]) { S.put('daily-life', 'clay', 'jar', jar, { x, y, z: F, s: k }); S.post(x, y, .25 * k, F, F + .6); }
  for (const [x, y] of [[-10.9, 2.9], [-10.5, 3.2], [-7.6, 9.9], [22.2, 16.6]]) S.put('daily-life', 'clay', 'bowl', bowl, { x, y, z: F });
  const metate = stone => () => { const g = new Geo().slab([[-.24, .2], [-.24, .14], [-.18, .1], [-.18, 0], [-.12, 0], [-.12, .09], [.14, .06], [.14, 0], [.2, 0], [.24, .09], [.24, .13], [0, .13]], 'x', -.15, .15); return stone ? g.bar([[.02, -.2, .165], [.02, .2, .165]], .035, 8) : g; };
  S.put('daily-life', 'basalt', 'metate-used', metate(false), { x: -10.2, y: 2.4, z: F + .012, rot: .4, s: 1.2 }); // its hand stone is in the hands of the kneeling woman
  S.put('daily-life', 'basalt', 'metate', metate(true), { x: -8.2, y: 10.4, z: F, rot: 2.2 });
  for (const [name, [x, y, z, turn]] of Object.entries(folk)) { S.statue('people', 'person', name, { x, y, z, rot: turn * Math.PI / 180 }, 22); S.post(x, y, .3, z, z + 1.6); }
  // Maize drying on a mat in the sun, with jars beside it (illustration).
  const cob = () => new Geo().ball(0, 0, .028, .085, .026, .026, 9, 7, 0), dry = random(77);
  S.mesh('daily-life', 'reed').box(2.9, 4.5, 4.9, 6.1, .004, .016);
  for (let i = 0; i < 74; i++) S.put('daily-life', 'maizecob', 'cob', cob, { x: 3.1 + (i % 10) * .136 + dry() * .06, y: 5.06 + Math.floor(i / 10) * .12 + dry() * .05, z: .016, rot: dry() * 6.28, s: .85 + dry() * .35 });
  for (const [x, y, k] of [[4.95, 5.95, 1.15], [5.35, 6.35, .9]]) { S.put('daily-life', 'clay', 'jar', jar, { x, y, z: .004, s: k }); S.post(x, y, .25 * k, 0, .6); }
  S.put('daily-life', 'clay', 'bowl', bowl, { x: 4.75, y: 5.3, z: .004 });
  // A clay fire bowl in the painted room and one in the temple, so that these rooms can be seen (a guess, no source).
  const fire = round([[.0001, 0], [.16, 0], [.13, .05], [.08, .16], [.09, .30], [.2, .40], [.235, .50], [.21, .50], [.17, .43], [.0001, .41]]), flame = round([[.0001, 1.31], [.15, 1.30], [.13, 1.335], [.06, 1.36], [.0001, 1.365]], 18); // glowing charcoal; the viewer draws the flames, and bake.py takes the light 1.45 m above the foot
  for (const [x, y, z] of [[22.6, 11.4, F], [21.2, .65, z1]]) { S.put('daily-life', 'clay', 'fire', fire, { x, y, z }); S.put('daily-life', 'flame', 'flame', flame, { x, y, z: z - .86 }); S.post(x, y, .24, z, z + .7); }
  for (const [x0, x1, y0, y1] of [[-11.2, -9.4, 1.4, 2.7], [18.2, 20.0, 14.4, 15.6]]) S.mesh('daily-life', 'reed').box(x0, x1, y0, y1, F, F + .012);

  country(S);
}

// ---------- the Pyramid of the Sun and the ground out to the hills ----------
function country(S) {
  if (S.has('sun-pyramid')) {
  // Each stage is [x0, x1, y0, y1] at its foot, the same at its top, and its two heights above the ground. Plan sizes are
  // measured from OpenStreetMap; the total of 66 m is Sarabia 2020; how it is shared between the stages is a guess.
  const G = height(-518.7, -292.4), stages = [
    [[-631.8, -405.5, -403.8, -180.9], [-603.5, -433.8, -376, -208.7], 0, 16.5], [[-596.5, -440.8, -368.9, -215.8], [-575.3, -462.1, -348.1, -236.6], 16.5, 33],
    [[-568.2, -469.1, -341.1, -243.6], [-550.5, -486.9, -323.7, -261], 33, 49.5], [[-547, -490.4, -320.2, -264.5], [-537.4, -499.9, -310.7, -274], 49.5, 66]];
  const old = S.phase === 'after', sun = S.mesh('sun-pyramid', old ? 'mound' : 'redplaster'), ring = ([a, b, c, d]) => [[a, c], [b, c], [b, d], [a, d]];
  for (const [f, t2, z0, z2] of stages) { const p = ring(f), q = ring(t2); p.forEach((v, i) => { const j = (i + 1) % 4; sun.quad([...v, G + z0], [...p[j], G + z0], [...q[j], G + z2], [...q[i], G + z2]); }); sun.quad(...q.map(v => [...v, G + z2])); }
  // The great platform round it: 375 m a side, 35 m thick, 6 m high (Sarabia 2020 gives 350-400 m). Its west side is out of sight.
  const cx = -518.7, cy = -292.4, r = 187.5, bank = S.mesh('sun-pyramid', old ? 'mound' : 'plaster');
  bank.box(cx + r - 35, cx + r, cy - r, cy + r, G, G + 6); for (const y of [cy - r, cy + r - 35]) bank.box(cx - r, cx + r - 35, y, y + 35, G, G + 6);
  }
  {
    const { xs, ys, h } = land, g = S.mesh('ground', 'ground'), W = xs.length, at = [], hold = (a, i) => a[Math.max(0, Math.min(a.length - 1, i))];
    ys.forEach((y, r) => xs.forEach((x, c) => { const dx = (hold(h[r], c + 1) - hold(h[r], c - 1)) / (hold(xs, c + 1) - hold(xs, c - 1)), dy = (hold(h, r + 1)[c] - hold(h, r - 1)[c]) / (hold(ys, r + 1) - hold(ys, r - 1)), l = Math.hypot(dx, dy, 1); at.push(g.vert(x, y, h[r][c], -dx / l, -dy / l, 1 / l)); }));
    for (let r = 0; r + 1 < ys.length; r++) for (let c = 0; c + 1 < W; c++) { const a = at[r * W + c], b = a + 1, d = a + W, e = d + 1; g.i.push(a, b, e, a, e, d); }
    const keep = xs.map((x, i) => [x, i]).filter(([x]) => Math.abs(x) < 1500).map(q => q[1]);
    S.nav.terrain = { xs: keep.map(i => xs[i]), ys: keep.map(i => ys[i]), h: keep.map(r => keep.map(c => h[r][c])) };
  }
}

// How finely light is stored for each part, in metres a point; 0 for the grid alone (fine.py). The paintings come first.
const FINE = { 'house-walls': .045, 'main-court': .06, platform: .06, temple: .06, roofs: .09 }, FLAT = new Set(['plaster', 'redplaster', 'courtfloor', 'curb', 'timber', 'roof', 'plainred', 'painted']);
export const fine = phase => phase !== 'complete' ? null : (el, mat, copies) => copies || !FLAT.has(mat) ? 0 : el.startsWith('mural-') ? .02 : el === 'house-walls' && mat === 'timber' ? .06 : FINE[el] || 0;
