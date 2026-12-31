// The land: heath, bog, brook, beach, sea, rocks, firs. Heights and shore from terrain.json (terrain.py); plants, stones and every
// single tuft are ours, placed where the diggers and botanists say such ground was.
import { readFileSync } from 'node:fs';
import { Geo, random } from '../lib.mjs';
import { chart } from '../nature.mjs';
import { noise } from '../teotihuacan/hand.mjs';
import { worn as older } from './before.mjs';

const read = f => JSON.parse(readFileSync(new URL(f, import.meta.url)));
export const land = read('./terrain.json'), plan = read('./plan.json'), { xs, ys, sea } = land;
export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), mix = (a, b, t) => a + (b - a) * t, ease = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const cell = (a, v) => { let lo = 0, hi = a.length - 2; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (a[m] <= v) lo = m; else hi = m - 1; } return [lo, clamp((v - a[lo]) / (a[lo + 1] - a[lo]))]; };
export const ground = (x, y) => { const h = land.h, [i, u] = cell(xs, x), [j, v] = cell(ys, y); return mix(mix(h[j][i], h[j][i + 1], u), mix(h[j + 1][i], h[j + 1][i + 1], u), v); };
export const inside = (p, x, y) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > y) !== (p[j][1] > y) && x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; };
export const toLine = (p, x, y, shut = false) => { let d = 1e9; for (let i = 0, n = p.length - (shut ? 0 : 1); i < n; i++) { const a = p[i], b = p[(i + 1) % p.length], ux = b[0] - a[0], uy = b[1] - a[1], t = clamp(((x - a[0]) * ux + (y - a[1]) * uy) / (ux * ux + uy * uy || 1)); d = Math.min(d, Math.hypot(x - a[0] - ux * t, y - a[1] - uy * t)); } return d; };
export const sd = (p, x, y) => toLine(p, x, y, true) * (inside(p, x, y) ? -1 : 1); // less than 0 inside
const B = plan.buildings, near = (x, y, d) => Object.values(B).some(b => sd(b.outline, x, y) < d);
// Pools of brown water in the bog, as raised bogs of this coast have them. Ours: none is recorded for 1021. The grid is made finer round them first.
export const POOLS = [[-27, 22, 3.3], [-20.5, 11.5, 2.3], [-36, 11, 2.9], [-12.5, 27, 2.0], [-37.5, -11, 3.1], [-20, -3, 1.9]];
{ const finer = (a, lo, hi) => a.flatMap((v, i) => i + 1 < a.length && v >= lo && v < hi && a[i + 1] - v > 1.2 ? [v, (v + a[i + 1]) / 2] : [v]), X = finer(xs, -44, -8), Y = finer(ys, -18, 30), H = Y.map(y => X.map(x => ground(x, y))); xs.splice(0, xs.length, ...X); ys.splice(0, ys.length, ...Y); land.h = H; }
export const pools = POOLS.map(([x, y, r], k) => { const P = Array.from({ length: 16 }, (_, i) => ground(x + Math.cos(i * .3927) * r, y + Math.sin(i * .3927) * r)).sort((a, b) => a - b); return { x, y, r, z: P[2] - .05, out: (X, Y) => { const d = Math.hypot(X - x, Y - y), a = Math.atan2(Y - y, X - x); return d - r * (1 + .20 * Math.sin(a * 2 + k) + .13 * Math.sin(a * 3 + k * 2)); } }; });
ys.forEach((y, j) => xs.forEach((x, i) => { for (const p of pools) { const d = p.out(x, y); if (d > 2) continue; const h = land.h[j][i]; land.h[j][i] = d > 0 ? Math.max(h, p.z + .05) : p.z - .50 * ease(.25, -1.1, d) + .04 * ease(-.5, 0, d); } }));
export const brook = land.brook.map(([x, y]) => [x, y]);

// Cuts a grid where a field passes zero and keeps the part above it: field(x, y) > 0 is drawn. at(x, y) gives the height.
export function patch(g, gx, gy, field, at, { down = false, e = .25 } = {}) {
  const nx = gx.length, F = gy.map(y => gx.map(x => field(x, y))), V = new Map();
  const vert = (x, y) => { const k = Math.round(x * 500) + ',' + Math.round(y * 500); if (!V.has(k)) { const a = (at(x + e, y) - at(x - e, y)) / (2 * e), b = (at(x, y + e) - at(x, y - e)) / (2 * e), l = Math.hypot(a, b, 1) * (down ? -1 : 1); V.set(k, g.vert(x, y, at(x, y), -a / l, -b / l, 1 / l)); } return V.get(k); };
  for (let j = 0; j + 1 < gy.length; j++) for (let i = 0; i + 1 < nx; i++) {
    const c = [[gx[i], gy[j], F[j][i]], [gx[i + 1], gy[j], F[j][i + 1]], [gx[i + 1], gy[j + 1], F[j + 1][i + 1]], [gx[i], gy[j + 1], F[j + 1][i]]]; if (c.every(q => q[2] <= 0)) continue; const P = [];
    c.forEach((a, k) => { const b = c[(k + 1) % 4]; if (a[2] > 0) P.push([a[0], a[1]]); if ((a[2] > 0) !== (b[2] > 0)) { const t = a[2] / (a[2] - b[2]); P.push([mix(a[0], b[0], t), mix(a[1], b[1], t)]); } });
    const id = P.map(p => vert(...p)); if (P.length === 4 && (i + j) % 2) { const [a, b, c, d] = id; down ? g.i.push(a, d, b, b, d, c) : g.i.push(a, b, d, b, c, d); continue; } for (let k = 1; k + 1 < id.length; k++) down ? g.i.push(id[0], id[k + 1], id[k]) : g.i.push(id[0], id[k], id[k + 1]);
  }
  return g;
}
export const steps = (a, b, s) => { const n = Math.max(1, Math.round((b - a) / s)); return Array.from({ length: n + 1 }, (_, i) => a + (b - a) * i / n); };

const stoneShape = k => () => { const g = new Geo(), q = random(50 + k), a = q() * 9; return g.sheet(9, 6, (u, v) => { const b = u * 6.2832, c = (v - .5) * Math.PI, x = Math.cos(b) * Math.cos(c), y = Math.sin(b) * Math.cos(c), z = Math.sin(c), r = .5 + .2 * noise(x * 1.7 + a, y * 1.7, z * 1.7); return [x * r * 1.25, y * r, Math.max(-.22, z * r * .75)]; }, true); };
export const boulder = (S, el, x, y, s, rot = 0, k = 0, dz = 0) => S.put(el, 'boulder', 'stone' + k, stoneShape(k), { x, y, z: ground(x, y) + s * .1 + dz, rot, s }, () => new Geo().box(-.5, .5, -.4, .4, -.2, .33), 50);

// Cards with needles or blades drawn on them.
const sprays = (n, seed, place) => { const g = new Geo(), q = random(seed); g.t = []; for (let i = 0; i < n; i++) { const { p, d, s, w = .4, up = .35 } = place(q, i / n), a = q() * 6.28, u = [Math.cos(a), Math.sin(a), .3 - .6 * q()], c = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]], l = Math.hypot(...c) || 1, e = c.map(v => v / l * s * w), k = d.map(v => v * s), A = p.map((v, i) => v - e[i]), C = p.map((v, i) => v + e[i]), nl = Math.hypot(p[0], p[1], up) || 1, id = [A, C, C.map((v, i) => v + k[i]), A.map((v, i) => v + k[i])].map(v => g.vert(...v, p[0] / nl, p[1] / nl, up / nl)); g.t.push(0, 0, 1, 0, 1, 1, 0, 1); g.i.push(id[0], id[1], id[2], id[0], id[2], id[3]); } return g; };
// Balsam fir near its northern limit: a narrow spire of flat, drooping whorls. H 1 = one metre; scaled when planted.
const fir = (n, seed) => () => sprays(n, seed, (q, t) => { const tier = Math.floor(t * 13), z = .10 + .86 * (tier + .25 * q()) / 13, r = .27 * (1 - z) ** .8 + .012, a = q() * 6.28, o = r * (.25 + .6 * q()), s = (n < 200 ? .26 : .13) * (.7 + .5 * q()) * (1.15 - .6 * z); return { p: [Math.cos(a) * o, Math.sin(a) * o, z - o * .25], d: [Math.cos(a) * .93, Math.sin(a) * .93, -.12 - .22 * q()].map(v => v), s, w: .42, up: .5 }; });
const firTop = (n, seed) => () => { const g = fir(n, seed)(); return g; };
const stem = () => new Geo().bar([[0, 0, .99], [0, 0, .5], [0, 0, -.03]], [.004, .014, .024], 6);
export function tree(S, el, x, y, H, rot) { const at = { x, y, z: ground(x, y) - .03, rot, s: H }, k = Math.floor(rot * 10) % 2; S.put(el, 'needle', 'fir' + k, firTop(900, 5 + k), at, fir(90, 7 + k), 34); S.put(el, 'pole', 'firstem', stem, at, () => new Geo().bar([[0, 0, .6], [0, 0, -.03]], [.01, .024], 3), 34); }
// Tuckamore: firs that wind and salt keep knee-high.
const bush = n => () => sprays(n, 31, q => { const a = q() * 6.28, r = Math.sqrt(q()) * .9, z = .42 * (1 - r * r) * (.5 + .5 * q()); return { p: [Math.cos(a) * r, Math.sin(a) * r, z], d: [Math.cos(a) * .6 + .5, Math.sin(a) * .6, .35], s: (n < 100 ? .55 : .27) * (.7 + .6 * q()), w: .4, up: .6 }; });
export const shrub = (S, el, x, y, s, rot) => S.put(el, 'needle', 'tuckamore', bush(420), { x, y, z: ground(x, y) - .03, rot, s }, bush(50), 26);
// Real blades, bent and pointed, for tufts that grow on roofs and walls, where the living ground of the viewer does not reach.
const blades = (n, r, H) => () => { const g = new Geo(), q = random(14); for (let i = 0; i < n; i++) { const a = q() * 6.28, d = Math.sqrt(q()) * r, b = a + (q() - .5) * 2.2, l = H * (.45 + .8 * q()), c = [Math.cos(b), Math.sin(b)], lean = l * (.25 + .6 * q()), w = n < 30 ? .010 : .0042, x = Math.cos(a) * d, y = Math.sin(a) * d, P = [0, .4, .75, 1].map(t => [x + c[0] * lean * t * t, y + c[1] * lean * t * t, -.03 + l * t * (1 - .22 * t)]), id = P.map((p, k) => (k < 3 ? [-1, 1] : [0]).map(s => g.vert(p[0] - c[1] * s * w * (1 - k * .22), p[1] + c[0] * s * w * (1 - k * .22), p[2], c[0] * .5 - c[1] * s * .3, c[1] * .5 + c[0] * s * .3, .8))); for (let k = 0; k < 2; k++) g.i.push(id[k][0], id[k][1], id[k + 1][1], id[k][0], id[k + 1][1], id[k + 1][0]); g.i.push(id[2][0], id[2][1], id[3][0]); } return g; };
export const tuft = (S, el, x, y, z, s, rot, mat = 'sedge') => S.put(el, mat, 'tuft', blades(64, .27, .34), { x, y, z, rot, s }, blades(18, .27, .34), 16);
// Grass that grows out of a joint or over an eave: it leans out (along x) and then hangs down.
const hang = (n, H) => () => { const g = new Geo(), q = random(77); for (let i = 0; i < n; i++) { const y0 = (q() + q() - 1) * .24, l = H * (.35 + .8 * q()), out = .25 + .45 * q(), way = (q() - .5) * .9, w = n < 20 ? .011 : .0045, P = [0, .3, .65, 1].map(t => [-.02 + l * out * Math.sin(t * 2.2) * .8 + l * .1 * t, y0 + way * l * t * .5, l * (.30 * Math.sin(t * 3.0) - .95 * t * t * (1.1 - out))]), id = P.map((p, k) => (k < 3 ? [-1, 1] : [0]).map(s => g.vert(p[0], p[1] + s * w * (1 - k * .2), p[2], .72, s * .25, .62))); for (let k = 0; k < 2; k++) g.i.push(id[k][0], id[k + 1][1], id[k][1], id[k][0], id[k + 1][0], id[k + 1][1]); g.i.push(id[2][0], id[3][0], id[2][1]); } return g; };
export const fringe = (S, el, x, y, z, s, rot, mat) => S.put(el, mat, 'fringe', hang(46, .36), { x, y, z, rot, s }, hang(12, .36), 14);
// Dwarf shrubs lie flat: crowberry and bilberry.
const berries = (n, k = 1) => () => { const g = new Geo(), q = random(41); for (let i = 0; i < n; i++) { const a = q() * 6.28, r = Math.sqrt(q()) * .5, z = .015 + .15 * q() ** .7 * (1.15 - 1.6 * r), x = Math.cos(a) * r, y = Math.sin(a) * r, b = q() * 6.28, l = (.009 + .009 * q()) * k, w = l * .55, t = .2 + .5 * q(), c = Math.cos(b), e = Math.sin(b), u = (.5 - q()) * .5, P = [[0, 0, 0], [l, -w, t * l], [2 * l, 0, 1.6 * t * l], [l, w, t * l]].map(([X, Y, Z]) => g.vert(x + X * c - Y * e, y + X * e + Y * c, z + Z, -t * c * .6 + u, -t * e * .6 - u, .85)); g.i.push(P[0], P[1], P[2], P[0], P[2], P[3]); } return g; };

const BEACH = -3.35; // above this the beach gives way to turf
// How bare, wet, grown and stony each spot is, for the living ground of the viewer.
const soil = (S, onBeach, line) => {
  const camp = S.phase === 'complete', doors = Object.values(B).flatMap(b => b.doors || []);
  return (x, y) => {
    const z = ground(x, y), q = toLine(brook, x, y), n = noise(x / 5, y / 5, 9), stone = onBeach(x, y) ? ease(.35, -.25, line(x, y)) : 0, built = Math.min(...Object.values(B).map(b => sd(b.outline, x, y))), home = camp ? built : 99, grazed = S.phase === 'after' ? .75 * ease(4, .5, built) : 0; // the grass beside the ridges is kept low so that they can be made out; that is our choice
    const way = camp ? Math.max(ease(1.55, .35, toLine(PATHS[0], x, y)), ...PATHS.slice(1).map(p => ease(1.2, .25, toLine(p, x, y)))) : 0, yard = camp ? .5 * ease(1.1, .2, home) * ease(4.5, 1.5, Math.min(...doors.map(d => toLine(d, x, y)))) : 0, rank = ease(1.3, .1, home); // nobody treads the grass down beside a wall, so it stands taller there
    // the carpenters' ground at the edge of the bog, the trodden spots before the doors, and the strip where sods for the roofs were cut
    const work = camp ? ease(-.8, .9, 5.4 - Math.hypot((x - 1.6) * 1.05, (y + 1.5) * .62) + 1.1 * noise(x / 1.6, y / 1.6, 9)) : 0, door = camp ? ease(2.1, .7, Math.min(...doors.map(d => toLine(d, x, y)))) : 0, cut = camp ? ease(-.2, .3, Math.min(3.2 - Math.abs((x + 27) * .8 + (y + 30) * .6), 5 - Math.abs((x + 27) * -.6 + (y + 30) * .8))) : 0;
    const bog = ease(-.75, -1.7, z) * ease(-3.3, -2.9, z) * (.62 + .5 * n), bank = ease(3.6, 1.4, q), pond = Math.min(...pools.map(p => p.out(x, y))), hollow = .5 + .5 * noise(x / 3.1, y / 3.1, 17), wet = clamp(Math.max(ease(2.6, .2, pond) * .92, .10 + bog * .72, bank * .85, way * (.34 + .55 * hollow), yard * (.3 + .6 * hollow), work * (.30 + .5 * hollow), door * .42, cut * (.5 + .4 * hollow)));
    const bare = clamp(Math.max(way, yard, work * .95, door, cut, .5 * bank * (.5 + n), .52 * ease(.35, .6, noise(x / 8, y / 8, 33)) * ease(-1.2, -.4, z))), heath = ease(.05, .4, noise(x / 14, y / 14, 12)), growth = home < .05 ? 0 : clamp((.60 + .22 * n - .28 * heath + .25 * bog + .3 * rank) * (1 - .55 * Math.max(way, work, door)) * (1 - cut) * (1 - grazed) * (q < 1.3 ? .35 : 1));
    return [bare, wet, z < sea + .05 || pond < -.35 ? 0 : growth, stone];
  };
};
export function country(S) {
  const g = new Geo(), core = (x, y) => x > -180 && x < 130 && y > -170 && y < 160, rim = (x, y) => .28 * noise(x / 6, y / 6, 2) + .12 * noise(x / 1.7, y / 1.7, 5);
  const onBeach = (x, y) => x < -28 && core(x, y) && toLine(brook.slice(28), x, y) > 6, line = (x, y) => ground(x, y) - BEACH - rim(x, y);
  const bed = S.phase === 'before' ? (x, y) => { const z = ground(x, y); return z < sea ? z - .4 * ease(0, .10, sea - z) : z; } : ground; patch(g, xs, ys, () => 1, bed, { e: 1 }); /* a little deeper off the beach, or the waves lay the bottom bare far out */ S.mesh('land', 'ground').add(g);
  S.nature = chart([S.phase === 'before' ? -250 : -150, -140, 100, 140], .5, S.phase === 'before' ? older(soil(S, onBeach, line)) : soil(S, onBeach, line));
  const x0 = -70000; { // the sea: rings that sink with the curve of the earth
    const w = new Geo(), R = [0, 60, 140, 300, 700, 1600, 3500, 7000, 12000, 20000, 32000, 48000, 70000], n = 48, id = R.map((r, i) => Array.from({ length: n }, (_, k) => { const a = k / n * 6.28318; return w.vert(Math.cos(a) * r - 60, Math.sin(a) * r + 60, sea - r * r * land.bend, 0, 0, 1); })); for (let i = 0; i + 1 < R.length; i++) for (let k = 0; k < n; k++) { const l = (k + 1) % n; w.i.push(id[i][k], id[i + 1][k], id[i + 1][l], id[i][k], id[i + 1][l], id[i][l]); } S.mesh('shore', 'sea').add(w); }
  { const w = new Geo(), L = land.brook, P = L.map(([x, y, z, h], i) => { const a = L[Math.max(0, i - 1)], b = L[Math.min(L.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [x, y, z, h + 1.1, -(b[1] - a[1]) / l, (b[0] - a[0]) / l]; }); let run = 0; const along = P.map((p, i) => i ? run += Math.hypot(p[0] - P[i - 1][0], p[1] - P[i - 1][1]) : 0); w.t = [-1, 1].flatMap(side => along.flatMap(s => [s, side])); /* in the order of sheet(): first one bank from end to end, then the other */ w.sheet(P.length - 1, 1, (u, v) => { const [x, y, z, h, nx, ny] = P[Math.round(u * (P.length - 1))], s = (v - .5) * 2 * h; return [x + nx * s, y + ny * s, z]; }); S.mesh('brook', 'water').add(w); for (let i = 0; i < P.length; i += 4) { const [x, y, , h] = P[i]; if (Math.hypot(x, y) < 260) S.nav.wet.push([x - h, x + h, y - h, y + h]); } }
  for (const p of pools) { const w = new Geo(), n = 28, c = w.vert(p.x, p.y, p.z, 0, 0, 1), id = Array.from({ length: n }, (_, i) => { const a = i / n * 6.28318; return w.vert(p.x + Math.cos(a) * (p.r * 1.33 + .7), p.y + Math.sin(a) * (p.r * 1.33 + .7), p.z, 0, 0, 1); }); id.forEach((a, i) => w.i.push(c, a, id[(i + 1) % n])); S.mesh('bog', 'pool').add(w); S.post(p.x, p.y, p.r * .92, p.z - 2, p.z + 3); }
  const rnd = random(1021), grass = S.phase !== 'before';
  // rocks along the water, on the beach, a few on the heath
  for (let i = 0; i < 2600; i++) { const x = -135 + rnd() * 110, y = -120 + rnd() * 260, z = ground(x, y); if (z > -3.0 || z < sea - .5) continue; const s = .07 + .3 * rnd() ** 4 + (z < sea + .3 && rnd() < .16 ? .5 + rnd() * .7 : 0); boulder(S, 'shore', x, y, s, rnd() * 6.3, Math.floor(rnd() * 3)); if (s > .6) S.post(x, y, s * .55, z - 1, z + s); }
  for (let i = 0; i < 90; i++) { const x = -110 + rnd() * 230, y = -160 + rnd() * 320, z = ground(x, y); if (z < -3 || near(x, y, 2) || toLine(brook, x, y) < 3) continue; const s = .3 + 1.1 * rnd() ** 3; boulder(S, 'land', x, y, s, rnd() * 6.3, Math.floor(rnd() * 3)); if (s > .6) S.post(x, y, s * .5, z - 1, z + s); }
  for (let i = 0; i < 260; i++) { const [x, y, , h] = land.brook[Math.floor(rnd() * 170)], a = rnd() * 6.3, X = x + Math.cos(a) * h * 1.2, Y = y + Math.sin(a) * h * 1.2; boulder(S, 'brook', X, Y, .12 + .3 * rnd() ** 2, rnd() * 6.3, Math.floor(rnd() * 3)); }
  // sedge on the bog and the banks, dwarf shrubs on the drier heath, tuckamore, and firs further from the wind
  const worn = (x, y) => S.phase === 'complete' ? Math.max(0, 1 - toLine(PATHS[0], x, y) / 2.2, ...PATHS.slice(1).map(p => 1 - toLine(p, x, y) / 1.4)) : 0;
  for (let i = 0; i < 1500; i++) { const x = -60 + rnd() * 190, y = -130 + rnd() * 270, z = ground(x, y); if (z < -1.6 || near(x, y, .4) || pools.some(p => p.out(x, y) < .6) || worn(x, y) > .05 || noise(x / 7, y / 7, 8) < .08) continue; const red = noise(x / 5, y / 5, 21) > .25; S.put('land', red ? 'bilberry' : 'crowberry', 'heath', berries(760), { x, y, z: z - .01, rot: rnd() * 6.3, s: .8 + rnd() * 1.1 }, berries(70, 2.7), 11); }
  for (let i = 0; i < 520; i++) { const x = -110 + rnd() * 260, y = -190 + rnd() * 400, z = ground(x, y), d = Math.max(x - 34, -y - 84, y - 96); if (z < -2.6 || near(x, y, 6) || toLine(brook, x, y) < 4 || d < 0 && rnd() < .93 || noise(x / 17, y / 17, 4) < .02) continue; shrub(S, 'woods', x, y, .7 + rnd() * 1.1, rnd() * 6.3); }
  const old = S.phase === 'after'; // today the point is open; about 1000 the climate was kinder and wood stood nearer
  for (let i = 0; i < (old ? 500 : 5200); i++) { const a = rnd() * 6.283, r = 55 + 520 * rnd() ** 1.2, x = Math.cos(a) * r + 20, y = Math.sin(a) * r - 20, z = ground(x, y); if (z < -1.5 || near(x, y, 12) || toLine(brook, x, y) < 5 || x < 30 && y > -78 || noise(x / 34, y / 34, 6) < .02 - r / 2600) continue; const H = (1.6 + 4.2 * rnd()) * (old ? .5 : 1) * mix(.7, 1.25, clamp((r - 60) / 200)); tree(S, 'woods', x, y, H, rnd() * 6.3); if (r < 170) S.post(x, y, .16, z - 1, z + 3); }
  S.nav.terrain = { xs, ys, h: land.h };
}
// Trodden ways of the camp: shore to the halls, along the terrace, to the brook and the furnace.
export const PATHS = [[[4, 86], [-14, 62], [-14, 50], [-6, 48], [0, 34], [5, 24], [2.6, 12], [1.6, -3], [4, -12], [-2, -26], [-2, -40], [-5, -56], [-14, -64]], [[-72, 60], [-52, 52], [-32, 44], [-12, 40], [0, 34]], [[2, 2], [-14, -10], [-24, -26], [-36, -40], [-48, -42]], [[-56, -42], [-66, -44], [-76, -45]]];
