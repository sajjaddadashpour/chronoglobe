// Al-Khazneh, the Treasury. Width 25.3 m and height 39.1 m follow Haddad (2015); columns, storeys, rooms and doors follow the
// measurements in Dalman, "Petra und seine Felsheiligtümer" (1908), pp. 143-156. What stands between them is read by eye from
// photographs. Its own axes: x to the right as one faces it, y into the rock, z up from the court.
import { carve, Geo, random } from '../lib.mjs';
import { capital, footing, outward, PROFILE, rake, relief, scaled, shaft, swag, sweep, teeth, vine } from './shapes.mjs';

// The faces of a carved block meet corner to edge, and the sky glimmers through such seams. Each face grows a little under its neighbours.
const overlap = (g, d) => { for (let v = 0; v < g.p.length; v += 12) for (let k = 0; k < 3; k++) { const q = [0, 3, 6, 9].map(o => g.p[v + o + k]), lo = Math.min(...q), hi = Math.max(...q); if (hi - lo > 1e-6) q.forEach((x, n) => { g.p[v + n * 3 + k] = x === lo ? lo - d : x === hi ? hi + d : x; }); } };
export const AT = { x: -10, y: -8, rot: Math.atan2(.906, -.423) };
const C = Math.cos(AT.rot), K = Math.sin(AT.rot), HALF = 12.9, TOP = 40.6, FRONT = -7.04;
export const world = (x, y) => [AT.x + x * C - y * K, AT.y + x * K + y * C];
export const local = (X, Y) => { const a = X - AT.x, b = Y - AT.y; return [a * C + b * K, -a * K + b * C]; };
// The cliff leaves this opening free.
export const hole = (a, b) => { const [u, v] = local(a[0], a[1]), [s, t] = local(b[0], b[1]); return Math.max(u, s) > -HALF - .8 && Math.min(u, s) < HALF + .8 && Math.abs(v + 7) < 5 && Math.abs(t + 7) < 5 && Math.min(a[2], b[2]) < TOP + .5; };

const Z = { porch: .9, sill: 1.8, col: 12.9, frieze: 13.72, cornice: 14.72, attic: 15.42, upper: 18.4, cap2: 27, frieze2: 27.6, cornice2: 28.35, roof2: 28.95 };

export function treasury(S, ruin) {
  const cut = new Geo(), carved = new Geo(), el = 'treasury', put = (mat, kind, make, x, y, z, rot = 0, s = 1, far, near) => { const [X, Y] = world(x, y); S.put(el, mat, kind, make, { x: X, y: Y, z, rot: AT.rot + rot, s }, far, near); };
  const statue = (name, x, y, z, rot = 0, s = 1) => { if (ruin) return; const [X, Y] = world(x, y); S.statue('treasury-figures', 'figure', name, { x: X, y: Y, z, rot: AT.rot + rot - Math.PI / 2, s }, 60); };

  // ---------- the rock behind the front, with its rooms ----------
  const rooms = [[-7, 7, 1.5, 7.7, Z.porch, Z.col], [-1.27, 1.27, 7.6, 9.4, Z.sill, 9.8], [-.62, .62, 7.6, 9.4, 10.6, 11.8], [-5.5, 5.5, 9.3, 21.8, Z.sill, 11.8], [-.835, .835, 21.7, 23.5, 2.7, 7.4], [-1.6, 1.6, 23.4, 26.6, 2.7, 6.9],
    [-7.4, -5.4, 13.6, 17.6, 2.6, 7.6], [5.4, 7.4, 13.4, 17.8, 2.6, 7.6], [-8.6, -6.9, 3.6, 5.78, Z.porch, 4.9], [6.9, 8.6, 3.6, 5.78, Z.porch, 4.9], [-8.6, -6.9, 4.24, 5.14, 6.0, 6.9], [6.9, 8.6, 4.24, 5.14, 6.0, 6.9], [-16.4, -8.5, 2.7, 9.6, Z.porch, 7.4], [8.5, 17.1, 2.7, 9.6, Z.porch, 7.4]];
  const inn = carve([[-18.5, 18.5, 1.6, 28, -1, Z.attic]], rooms); overlap(inn.geo, .004); cut.add(inn.geo);
  cut.box(-7.65, 7.65, -.1, 1.6, Z.col, Z.attic); cut.box(-HALF, -7.65, .6, 1.6, Z.col, Z.attic); cut.box(7.65, HALF, .6, 1.6, Z.col, Z.attic); // the beam over the columns
  cut.box(-HALF, HALF, .6, 9, Z.attic, Z.upper); // the band between the storeys
  // the walls of the recess, with the notches that climb both sides
  const notches = side => { const L = []; for (let i = 0; i < 30; i++) for (const c of [0, 1]) { if (side < 0 || i % 2 === c) { const z = 12.2 + i * .92 + c * .4, y = -4.9 + c * 1.15 + .05 * Math.sin(i * 7); L.push(side < 0 ? [-HALF - .26, -HALF + .01, y, y + .32, z, z + .3] : [HALF - .01, HALF + .26, y, y + .32, z, z + .3]); } } return L; };
  const flank = new Geo(); for (const s of [-1, 1]) flank.add(carve([s < 0 ? [-17, -HALF, FRONT, 9, -1, TOP + 3.4] : [HALF, 17, FRONT, 9, -1, TOP + 3.4]], notches(s)).geo);
  flank.box(-17, 17, FRONT, 9, TOP, TOP + 3.4); flank.box(-HALF, HALF, 7, 9, Z.upper - .1, TOP + .1);
  const P2 = [[6.7, HALF, 1.5, 7.2, Z.upper, Z.frieze2], [-HALF, -6.7, 1.5, 7.2, Z.upper, Z.frieze2]]; for (const b of P2) cut.box(...b);

  // ---------- lower storey ----------
  for (const [i, z] of [[0, .3], [1, .6], [2, Z.porch]]) cut.box(-8.1 + i * .02, 8.1 - i * .02, -1.65 + i * .4, 1.6, i ? z - .3 : -1, z); // three steps up to the porch
  for (const s of [-1, 1]) cut.box(Math.min(s * 8.1, s * HALF), Math.max(s * 8.1, s * HALF), .15, 1.6, -1, .9);
  const E = [[-HALF, .6], [-7.65, .6], [-7.65, -.1], [7.65, -.1], [7.65, .6], [HALF, .6]];
  sweep(cut, E, Z.col, PROFILE.architrave(.82)); sweep(cut, E, Z.cornice, PROFILE.cornice(.7)); teeth(cut, E, Z.cornice + .15, { w: .13, gap: .1, h: .13, d: .2 });
  const V = vine(.9, .74, .10), G = swag(.62, .14); relief(carved, 15.3, .9, .035, V, (u, v, d) => [-7.65 + u, -.1 - d, Z.frieze + .04 + v]); for (const s of [-1, 1]) relief(carved, 5.25, .9, .035, V, (u, v, d) => [(s < 0 ? -HALF : 7.65) + u, .6 - d, Z.frieze + .04 + v]);
  const lower = (x, y) => { put('rosecut', 'shaft', () => shaft(.65, 12 - 1.13, { seg: 40 }), x, y, Z.porch, 0, 1, () => shaft(.65, 12 - 1.13, { seg: 12 }), 60); put('rosecarved', 'capital', () => capital(.572), x, y, Z.porch + 12 - 1.13, 0, 1.06, () => capital(.572, false), 45); };
  for (const x of [-6.95, -2.75, 2.75, 6.95]) lower(x, .75); for (const x of [-11.75, 11.75]) lower(x, 1.35);
  for (const x of [-7, 7]) { cut.box(x - .55, x + .55, 1.35, 1.7, Z.porch, Z.col - 1); }
  // the gable over the porch
  { const g0 = 7.95, z0 = Z.attic, z1 = z0 + 2.35, y = -.12; cut.slab([[-g0, z0], [g0, z0], [0, z1]], 'x', y, .7); const pr = scaled(PROFILE.cornice(.52), .8); rake(cut, -g0 - .1, z0 - .02, 0, z1, y, pr); rake(cut, 0, z1, g0 + .1, z0 - .02, y, pr);
    for (const s of [-1, 1]) { cut.quad(...(s < 0 ? [[-g0 - .1, y - .5, z0 + .5], [0, y - .5, z1 + .52], [0, 1.2, z1 + .52], [-g0 - .1, 1.2, z0 + .5]] : [[0, y - .5, z1 + .52], [g0 + .1, y - .5, z0 + .5], [g0 + .1, 1.2, z0 + .5], [0, 1.2, z1 + .52]])); } 
    const W = vine(1.5, 1.15, .10); relief(carved, 11, 1.6, .05, (u, v) => { const lim = (1 - Math.abs(u - 5.5) / 6.4) * 2.35 - .35; return v < lim ? W(u, v) * Math.min(1, (lim - v) * 6) : 0; }, (u, v, d) => [u - 5.5, y - .004 - d * Math.min(1, 9), z0 + .08 + v * Math.max(.02, (1 - Math.abs(u - 5.5) / 6.4))]);
    // the crown of Isis on the peak: the sun between two horns and two ears of corn
    const c = new Geo(), zc = z1 + .5; c.box(-.62, .62, -.5, .5, zc - .1, zc + .28); c.ball(0, 0, zc + 1.02, .42, .13, .42, 24, 14); for (const s of [-1, 1]) { const horn = [], r = []; for (let i = 0; i <= 12; i++) { const t = i / 12; horn.push([s * (.16 + .52 * Math.sin(t * 2.0)), 0, zc + .3 + 1.25 * t]); r.push(.12 * (1 - .75 * t)); } const v = c.p.length, i = c.i.length; c.bar(horn, r, 8); outward(c, v, i); for (let k = 0; k < 9; k++) for (const q of [-1, 1]) c.ball(s * (.86 + q * .06 + .10 * Math.sin(k * .25)), 0, zc + .42 + k * .14, .07, .06, .1, 6, 5); } carved.add(c, { y: -.15 });
    for (const s of [-1, 1]) { const a = new Geo(); a.box(-.5, .5, -.45, .45, 0, .25); a.sheet(20, 14, (u, v) => { const b = (u - .5) * 2.4, r = .25 + .65 * v, leaf = .5 + .5 * Math.cos(b * 9); return [Math.sin(b) * r, -.12 - .16 * leaf * Math.sin(v * 3.1), .25 + Math.cos(b) * r * .95]; }); carved.add(a, { x: s * 7.7, y: -.1, z: Z.attic + .45 }); } }
  // the band between the storeys, with its row of rosettes
  const F = [[-HALF, .6], [HALF, .6]]; sweep(cut, F, Z.upper - .42, scaled(PROFILE.cornice(.42), .55)); const rosette = () => { const g = new Geo(); g.sheet(24, 6, (s, t) => { const a = -s * Math.PI * 2, r = t * .19 * (.8 + .2 * Math.cos(a * 4)); return [Math.cos(a) * r, -.03 - .05 * Math.sin(Math.min(1, t * 1.15) * Math.PI) - (t < .2 ? .04 : 0) + (t > .99 ? .03 : 0), Math.sin(a) * r]; }, true); return g; };
  for (let i = 0; i < 27; i++) put('rosecarved', 'rosette', rosette, -12.2 + i * .938, .6, Z.upper - .95);

  // ---------- upper storey ----------
  const h2 = Z.cap2 - Z.upper, r2 = .44, upper = (x, y, a = 0) => { put('rosecut', 'base2', () => footing(r2), x, y, Z.upper); put('rosecut', 'shaft2', () => shaft(r2, h2 - r2 * .82 - .75, { seg: 32 }), x, y, Z.upper + r2 * .82, 0, 1, () => shaft(r2, h2 - r2 * .82 - .75, { seg: 10 }), 60); put('rosecarved', 'capital', () => capital(.572), x, y, Z.cap2 - .75, a, .705, () => capital(.572, false), 45); };
  for (const s of [-1, 1]) for (const [x, y] of [[7.2, 1.25], [12.15, 1.25], [6.95, 6.3]]) upper(s * x, y);
  const U = [[-HALF, .75], [-6.5, .75], [-6.5, 6.9], [6.5, 6.9], [6.5, .75], [HALF, .75]]; for (const s of [-1, 1]) cut.box(Math.min(s * 6.5, s * HALF), Math.max(s * 6.5, s * HALF), .75, 7.1, Z.cap2, Z.roof2);
  sweep(cut, U, Z.cap2, scaled(PROFILE.architrave(.6), .8)); sweep(cut, U, Z.cornice2, scaled(PROFILE.cornice(.6), .85)); teeth(cut, U, Z.cornice2 + .12, { w: .1, gap: .09, h: .11, d: .16 });
  const run = (a, b) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / l, uy = (b[1] - a[1]) / l; relief(carved, l, .66, .04, G, (u, v, d) => [a[0] + ux * u + uy * d, a[1] + uy * u - ux * d, Z.frieze2 + .05 + v]); }; for (let i = 0; i + 1 < U.length; i++) run(U[i], U[i + 1]);
  { const rise = 1.9, z0 = Z.roof2 - .02, z1 = z0 + rise, pr = scaled(PROFILE.cornice(.5), .8), side = new Geo(); // half gables that climb towards the middle and break off
    rake(side, 6.5, z1, HALF, z0, .75, pr); side.slab([[6.5, z0], [HALF, z0], [6.5, z1]], 'x', .78, 1.4); const t2 = z1 + .5, t0 = z0 + .5; side.tri([6, .25, t2], [HALF, .25, t0], [HALF, 7, t0]); side.tri([6, .25, t2], [HALF, 7, t0], [6, 7, t0]);
    const inner = new Geo(); rake(inner, -6.9, z0, -.75, z1, 6.5, pr); inner.slab([[-6.9, z0], [-.75, z0], [-.75, z1]], 'x', 6.53, 7.2); side.add(inner, { rot: -Math.PI / 2 }); side.box(5.75, 7.35, .1, 1.9, t2 - .3, t2 + .35); side.box(11.6, 12.85, .2, 1.4, t0 - .2, t0 + .45);
    cut.add(side); cut.add(side, { mirror: true });
    for (const s of [-1, 1]) { statue('eagle', s * 6.55, 1, t2 + .35, s < 0 ? -.35 : .35); statue('eagle', s * 12.2, .8, t0 + .45, 0, .85); } }
  // the round temple in the middle
  { const cy = 4.15, R = 2.78, seg = 72, circle = r => Array.from({ length: seg }, (_, i) => { const a = i / seg * Math.PI * 2; return [Math.cos(a) * r, cy + Math.sin(a) * r]; }), g = new Geo().lathe([[2.12, Z.upper], [2.12, Z.cap2], [R + .1, Z.cap2], [R + .1, Z.roof2]], seg); cut.add(g, { y: cy });
    for (const a of [-24, 24, -74, 74, -124, 124]) { const b = (a - 90) * Math.PI / 180; upper(Math.cos(b) * R, cy + Math.sin(b) * R, b); }
    sweep(cut, circle(R + .1), Z.cap2, scaled(PROFILE.architrave(.6), .8), { shut: true }); sweep(cut, circle(R + .1), Z.cornice2, scaled(PROFILE.cornice(.6), .85), { shut: true }); teeth(cut, [...circle(R + .1), circle(R + .1)[0]], Z.cornice2 + .12, { w: .1, gap: .09, h: .11, d: .16 });
    const w = 2 * Math.PI * (R + .1); relief(carved, w, .66, .04, G, (u, v, d) => { const a = u / w * Math.PI * 2; return [Math.cos(a) * (R + .1 + d), cy + Math.sin(a) * (R + .1 + d), Z.frieze2 + .05 + v]; });
    const roof = new Geo().lathe([[3.42, 28.86], [3.38, 28.98], [2.7, 29.55], [2.05, 30.25], [1.5, 31.05], [1.05, 31.9], [.72, 32.7], [.62, 33.0], [.66, 33.06], [.60, 33.16]], 48); cut.add(roof, { y: cy });
    const leaf = () => new Geo().sheet(8, 8, (u, v) => { const x = (u - .5) * 2, b = .24 * Math.sin(Math.PI * Math.min(1, .25 + v * .75)) ** .7 * (1 + .12 * Math.cos(v * 20)); return [x * b, -.05 - .12 * (1 - x * x) * (1 - v * .4) - .16 * v * v, v * .55]; }); for (let i = 0; i < 18; i++) { const a = (i / 18) * Math.PI * 2; put('rosecarved', 'leaf', leaf, Math.cos(a) * 3.3, cy + Math.sin(a) * 3.3, 28.95, a + Math.PI / 2); }
    put('rosecarved', 'capital', () => capital(.572), 0, cy, 33.14, 0, 1.12, () => capital(.572, false), 70);
    const urn = new Geo().lathe([[.0001, -.3], [.62, -.3], [.62, .14], [.42, .24], [.27, .42], [.30, .5], [.62, .72], [.98, 1.12], [1.16, 1.6], [1.12, 2.02], [.86, 2.36], [.52, 2.55], [.42, 2.72], [.44, 2.92], [.60, 3.04], [.60, 3.14], [.42, 3.24], [.16, 3.46], [.10, 3.6], [.0001, 3.66]], 40); cut.add(urn, { y: cy, z: 34.32 });
    const foot = (x, y, a) => put('rosecut', 'plinth', () => { const p = new Geo(); p.box(-.72, .72, -.5, .6, 0, 1.5); sweep(p, [[-.72, .6], [-.72, -.5], [.72, -.5], [.72, .6]], 1.5, scaled(PROFILE.cornice(.22), .28)); p.box(-.7, .7, -.48, .6, 1.72, 1.8); sweep(p, [[-.72, .6], [-.72, -.5], [.72, -.5], [.72, .6]], 0, scaled(PROFILE.base(.3), .9)); return p; }, x, y, Z.upper, a);
    foot(0, 1.75, 0); statue('isis', 0, 1.85, Z.upper + 1.8, 0); for (const s of [-1, 1]) { const b = (s * 49 - 90) * Math.PI / 180; foot(Math.cos(b) * 2.45, cy + Math.sin(b) * 2.45, b + Math.PI / 2); statue(s < 0 ? 'amazon-a' : 'amazon-b', Math.cos(b) * 2.4, cy + Math.sin(b) * 2.4, Z.upper + 1.8, b + Math.PI / 2); foot(s * 9.65, 1.25, 0); statue(s < 0 ? 'amazon-b' : 'amazon-a', s * 9.65, 1.3, Z.upper + 1.8, 0); foot(s * 6.5, 3.7, -s * Math.PI / 2); statue(s < 0 ? 'amazon-a' : 'amazon-b', s * 6.55, 3.7, Z.upper + 1.8, -s * Math.PI / 2); foot(s * 4.6, 6.7, 0); statue('victory', s * 4.6, 6.7, Z.upper + 1.8, 0); } }
  // the riders beside the porch
  for (const s of [-1, 1]) { put('rosecut', 'riderbase', () => { const p = new Geo(); p.box(-1.75, 1.75, -.55, .5, 0, 1.7); sweep(p, [[-1.75, .5], [-1.75, -.55], [1.75, -.55], [1.75, .5]], 1.7, scaled(PROFILE.cornice(.3), .3)); return p; }, s * 9.4, 1.15, .9); if (!ruin) { const [X, Y] = world(s * 9.4, 1.15); S.statue('treasury-figures', 'figure', s < 0 ? 'rider-left' : 'rider-right', { x: X, y: Y, z: 2.95, rot: AT.rot }, 60); } }

  // ---------- doors of the porch ----------
  const frame = (w, z0, z1, { cap = .5, crest = true } = {}) => { const g = new Geo(), k = w / 2, b = .16 + w * .13; for (const [o, d] of [[b, .10], [b * .66, .16], [b * .3, .20]]) { g.box(-k - o, -k, -d, 0, z0, z1 + o); g.box(k, k + o, -d, 0, z0, z1 + o); g.box(-k, k, -d, 0, z1, z1 + o); }
    const t = z1 + b, q = k + b + .12, h = cap; relief(g, 2 * q - .1, h, .03, vine(h, h * .82, .06), (u, v, d) => [-q + .05 + u, -.12 - d, t + .02 + v]); g.box(-q, q, -.12, 0, t, t + h); sweep(g, [[-q, 0], [-q, -.12], [q, -.12], [q, 0]], t + h, scaled(PROFILE.cornice(cap * .7), .75)); teeth(g, [[-q, 0], [-q, -.12], [q, -.12], [q, 0]], t + h + cap * .1, { w: .07, gap: .06, h: .08, d: .12 });
    if (crest) for (const s of [-1, 1]) { const a = new Geo(); a.sheet(20, 12, (u, v) => { const e = (u - .5) * 2.4, r = cap * (.2 + .9 * v), l = .5 + .5 * Math.cos(e * 9); return [Math.sin(e) * r, -.1 - .1 * l * Math.sin(v * 3.1), Math.cos(e) * r]; }); g.add(a, { x: s * (q + .02), y: -.1, z: t + h * 1.7 }); }
    return g; };
  carved.add(frame(2.54, Z.sill, 9.8, { cap: .8, crest: false }), { y: 7.7 }); for (const s of [-1, 1]) { const d = frame(2.18, Z.porch, 4.9, { cap: .42 }); carved.add(d, { x: s * 7, y: 4.69, rot: s < 0 ? Math.PI / 2 : -Math.PI / 2 }); const ring = new Geo(), v = 0; ring.bar(Array.from({ length: 33 }, (_, i) => { const a = i / 32 * Math.PI * 2; return [Math.cos(a) * .66, 0, Math.sin(a) * .66]; }), .13, 8); outward(ring, v, 0); carved.add(ring, { x: s * 6.98, y: 4.69, z: 6.45, rot: s < 0 ? Math.PI / 2 : -Math.PI / 2 }); }
  for (let i = 0; i < 5; i++) cut.box(-2.3 + i * .0, 2.3, 6.1 + i * .32, 7.72, Z.porch, Z.porch + (i + 1) * .18);
  for (let i = 0; i < 3; i++) cut.box(-1.5, 1.5, 20.7 + i * .36, 21.82, Z.sill, Z.sill + (i + 1) * .3);
  carved.add(frame(1.67, 2.7, 7.4, { cap: .5 }), { y: 21.8 });
  { const [x0, x1, y0, y1] = [-5.5, 5.5, 9.3, 21.8]; sweep(cut, [[x0, y1], [x0, y0], [x1, y0], [x1, y1], [x0, y1]].reverse(), 11.1, scaled(PROFILE.cornice(.4), .5)); } // a moulding under the ceiling of the hall

  S.mesh(el, 'rosecut').add(cut, AT); S.mesh(el, 'rosecarved').add(carved, AT); S.mesh('treasury-recess', 'rosehewn').add(flank, AT);

  // ---------- where one can walk ----------
  const poly = (x0, x1, y0, y1) => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]].map(p => world(...p)), court = (x0, x1, y0, y1, z) => S.nav.courts.push({ poly: poly(x0, x1, y0, y1), z }), wall = (x0, y0, x1, y1, r, z = 0, h = 12) => S.nav.bars.push({ l: [...world(x0, y0), ...world(x1, y1), r], z, h });
  S.nav.bars ||= []; court(-8.1, 8.1, -1.65, 1.6, .3); court(-8.1, 8.1, -1.25, 1.6, .6); court(-8.1, 8.1, -.85, 7.7, Z.porch); for (let i = 0; i < 5; i++) court(-2.3, 2.3, 6.1 + i * .32, 9.3, Z.porch + (i + 1) * .18); court(-5.5, 5.5, 9.25, 21.8, Z.sill); for (let i = 0; i < 3; i++) court(-1.5, 1.5, 20.7 + i * .36, 23.4, Z.sill + (i + 1) * .3); court(-1.6, 1.6, 23.4, 26.6, 2.7); court(-16.4, -6.9, 2.7, 9.6, Z.porch); court(6.9, 17.1, 2.7, 9.6, Z.porch);
  for (const s of [-1, 1]) { const w = (a, b, c, d, r) => wall(s * a, b, s * c, d, r); w(8.1, .85, 13.4, .85, .75); w(7.75, 1.9, 7.75, 2.9, .75); w(7.75, 6.5, 7.75, 8.9, .75); w(1.97, 8.5, 16.4, 8.5, .8); w(8.4, 2.1, 17, 2.1, .6); w(6.2, 9.6, 6.2, 22, .7); w(1.5, 22.6, 6, 22.6, .8); w(2.3, 23.4, 2.3, 27, .7); w(HALF + .8, -7, HALF + .8, 1, .8); w(s < 0 ? 17.1 : 17.8, 2, s < 0 ? 17.1 : 17.8, 10, .7); w(8.5, 10.3, 17, 10.3, .7); w(12.4, .5, 12.4, -.1, .5); }
  wall(-2, 27.3, 2, 27.3, .7);
  const post = (x, y, r) => { const [X, Y] = world(x, y); S.post(X, Y, r, Z.porch, Z.col); }; for (const x of [-6.95, -2.75, 2.75, 6.95]) post(x, .75, .66);
}
