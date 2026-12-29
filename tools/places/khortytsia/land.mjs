// The land: the rocky north end of Khortytsia, the Dnipro on both sides, the dam above it and the city of Zaporizhzhia round it.
// Heights and shores from terrain.json, houses and bridges from town.json (terrain.py). Each tree, bush and stone is ours.
import { readFileSync } from 'node:fs';
import { Geo, random } from '../lib.mjs';
import { chart } from '../nature.mjs';
import { beam, clamp, ease, inside, lerp, log, mix, noise, pole, toLine, unit, cross } from './shapes.mjs';
import { boats, cliffs, grove, join, LOW, refine, rocks, water, woods } from './river.mjs';
import { acorns, bole, boughs, grow, litter, plant, sprig, twig, leaf as oneLeaf, wood } from '../trees.mjs';

const read = f => JSON.parse(readFileSync(new URL(f, import.meta.url)));
export const land = read('./terrain.json'), plan = read('./plan.json'), town = read('./town.json'), { xs, ys } = land;
const cell = (a, v) => { let lo = 0, hi = a.length - 2; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (a[m] <= v) lo = m; else hi = m - 1; } return [lo, clamp((v - a[lo]) / (a[lo + 1] - a[lo]))]; };
const from = (H, xs = land.xs, ys = land.ys) => (x, y) => { const [i, u] = cell(xs, x), [j, v] = cell(ys, y); return mix(mix(H[j][i], H[j][i + 1], u), mix(H[j + 1][i], H[j + 1][i + 1], u), v); };
export const walls = [plan.fort, plan.yard, plan.fort2], GATES = [[45.8, -58.1], [-45.2, 48], [-89.2, 58.6]];
// Before the complex was built there was no bank, no ditch, and no lake above a dam.
const wild = land.h.map((row, j) => row.map((h, i) => { const x = xs[i], y = ys[j]; if (land.upper[j][i] > -60) return land.upper[j][i] > 0 ? land.river - LOW - 2 : mix(h, land.river + 2, .5); if (Math.hypot(x, y) > 130) return h; const d = Math.min(...walls.map(w => toLine(w, x, y))), g = Math.min(...GATES.map(p => Math.hypot(x - p[0], y - p[1]))); return h - .75 * (1 - ease(.6, 4.2, d)) * ease(4.5, 7.5, g) + 1.3 * (1 - ease(.5, 3.4, toLine(plan.ditch, x, y))) + .25 * noise(x / 17, y / 17, 3) + .10 * noise(x / 5, y / 5, 4); }));
const shoreAt = from(land.shore), upperAt = from(land.upper), woodAt = from(town.wood.map(r => [...r].map(Number)));
// A finer grid between the fort and the water, with the granite banks put back (river.mjs)
const X = refine(xs, 345, 9.5), Y = refine(ys, 345, 9.5), carved = H => { const f = cliffs(from(H), shoreAt, land.river - 1), G = Y.map(y => X.map(x => f(x, y))); return [G, f]; };
const [NOW, nowFine] = carved(land.h), [WILD, wildFine] = carved(wild), now = from(NOW, X, Y), then = from(WILD, X, Y);
export let ground = now;
export const onLand = (x, y) => shoreAt(x, y) < -8, inFort = (x, y) => inside(FORT, x, y) || inside(plan.yard, x, y);
const FORT = [...plan.fort, ...plan.fort2];
export const SQUARE = [[-17, 23], [-5, 21.5], [10, 15], [15, 1], [20, -9], [16, -19], [2, -26], [-11, -26], [-23, -17], [-30, -6], [-30, 9], [-26, 17]];

// Cuts a grid where a field passes zero: field(x, y) > 0 is drawn, at(x, y) gives the height.
export function patch(g, gx, gy, field, at, e = .25) {
  const F = gy.map(y => gx.map(x => field(x, y))), V = new Map();
  const vert = (x, y) => { const k = Math.round(x * 500) + ',' + Math.round(y * 500); if (!V.has(k)) { const a = (at(x + e, y) - at(x - e, y)) / (2 * e), b = (at(x, y + e) - at(x, y - e)) / (2 * e), l = Math.hypot(a, b, 1); V.set(k, g.vert(x, y, at(x, y), -a / l, -b / l, 1 / l)); } return V.get(k); };
  for (let j = 0; j + 1 < gy.length; j++) for (let i = 0; i + 1 < gx.length; i++) {
    const c = [[gx[i], gy[j], F[j][i]], [gx[i + 1], gy[j], F[j][i + 1]], [gx[i + 1], gy[j + 1], F[j + 1][i + 1]], [gx[i], gy[j + 1], F[j + 1][i]]]; if (c.every(q => q[2] <= 0)) continue; const P = [];
    c.forEach((a, k) => { const b = c[(k + 1) % 4]; if (a[2] > 0) P.push([a[0], a[1]]); if ((a[2] > 0) !== (b[2] > 0)) { const t = a[2] / (a[2] - b[2]); P.push([mix(a[0], b[0], t), mix(a[1], b[1], t)]); } });
    const id = P.map(p => vert(...p)); for (let k = 1; k + 1 < id.length; k++) g.i.push(id[0], id[k], id[k + 1]);
  }
  return g;
}
export const steps = (a, b, s) => { const n = Math.max(1, Math.round((b - a) / s)); return Array.from({ length: n + 1 }, (_, i) => a + (b - a) * i / n); };

// ---------- plants ----------
const sprays = (n, seed, place) => { const g = new Geo(), q = random(seed); g.t = []; for (let i = 0; i < n; i++) { const { p, d, s, w = .4, up = .35 } = place(q, i / n), a = q() * 6.28, u = [Math.cos(a), Math.sin(a), .3 - .6 * q()], c = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]], l = Math.hypot(...c) || 1, e = c.map(v => v / l * s * w), k = d.map(v => v * s), A = p.map((v, i) => v - e[i]), C = p.map((v, i) => v + e[i]), nl = Math.hypot(p[0], p[1], up) || 1, id = [A, C, C.map((v, i) => v + k[i]), A.map((v, i) => v + k[i])].map(v => g.vert(...v, p[0] / nl, p[1] / nl, up / nl)); g.t.push(0, 0, 1, 0, 1, 1, 0, 1); g.i.push(id[0], id[1], id[2], id[0], id[2], id[3]); } return g; };
// Three trees grown by the same rules as the great oak (tools/places/trees.mjs): a broad one, a tall one and a young one. The winter copies keep their twigs.
const WOODS = [[{ seed: 3, height: 10, spread: 4.4, trunk: .20 }], [{ seed: 11, height: 11, spread: 3.2, low: 2.4, trunk: .17, bole: 3 }], [{ seed: 23, height: 8, spread: 3.0, low: 1.2, bole: 1.5, trunk: .13, marks: 800 }]], grown = []; const kind = k => grown[k] ||= wood(...WOODS[k]);
const LEAF = ['oakleaf', 'goldleaf', 'greenleaf'];
export function tree(S, x, y, H, rot, k, mat, bare, near = 60) {
  const at = { x, y, z: ground(x, y) - .05, rot, s: H }, k3 = k % 3; if (!bare && mat !== 'greenleaf') mat = LEAF[k3]; S.put('woods', 'oakbark', 'tree' + k3, () => kind(k3).wood(bare ? 0 : .012), at, () => kind(k3).wood(bare ? .012 : .035), near); if (!bare) S.put('woods', mat, 'crown' + k3, () => kind(k3).crown(), at, () => kind(k3).crown(true), near);
}
const lump = (seed, n) => () => new Geo().sheet(n, 5, (u, v) => { const a = u * 6.2832, c = (v - .42) * Math.PI * .92, x = Math.cos(a) * Math.cos(c), y = Math.sin(a) * Math.cos(c), z = Math.sin(c), r = .5 * (1 + .30 * noise(x * 1.9 + seed, y * 1.9, z * 1.9)); return [x * r, y * r, .52 + z * r * .95]; }, true);
const shrub = (n, seed, size, sort, flat) => () => { const g = new Geo(), q = random(seed); g.t = []; for (let i = 0; i < n; i++) { const a = q() * 6.28, r = Math.sqrt(q()) * .55, z = .95 * (1 - r * r * 1.6) * (.12 + .88 * Math.sqrt(q())), b = a + (q() - .5) * 1.4, up = .9 - r + .5 * (q() - .5); leafOn(g, [Math.cos(a) * r, Math.sin(a) * r, z], unit([Math.cos(b), Math.sin(b), up]), size * (.7 + .6 * q()), Math.floor(q() * 40) + sort * 100, q, flat, sort === 3 ? .5 : .32); } return g; };
const leafOn = (g, p, d, s, id, q, flat, wide) => oneLeaf(g, p, d, unit(cross(d, unit([.6 * (q() - .5), .6 * (q() - .5), 1]))), s, id, { flat, wide, fold: .1 + .25 * q(), droop: .1 + .3 * q() });
export const bush = (S, el, x, y, s, rot, mat = 'greenleaf') => S.put(el, mat, 'bush', shrub(620, 31, .10, 1, true), { x, y, z: ground(x, y) - .03, rot, s }, shrub(60, 32, .42, 3, true), 26);
// Hollyhocks: round lobed leaves on stalks, large at the foot, and cups of flowers up the spire
export function hollyhock(S, x, y, s, rot) { const at = { x, y, z: ground(x, y) - .02, rot, s };
  S.put('garden', 'greenleaf', 'mallow', () => { const g = new Geo(), q = random(8); g.t = []; for (let i = 0; i < 30; i++) { const t = i / 30, a = i * 2.4 + q() * .5, r = .22 * (1 - t) + .03, z = .10 + 1.15 * t + .05 * q(); leafOn(g, [Math.cos(a) * r, Math.sin(a) * r, z], unit([Math.cos(a), Math.sin(a), .15 - .5 * q()]), .26 * (1.12 - .85 * t), 200 + i, q, false, .55); } return g; }, at, null, 24);
  S.put('garden', 'mallow', 'mallowflower', () => { const g = new Geo(), q = random(9); g.t = []; for (let i = 0; i < 24; i++) { const t = i / 24, a = i * 2.4, z = .72 + 1.0 * t, r = .055 - .02 * t, w = .058 * (1.25 - .85 * t), o = [Math.cos(a), Math.sin(a), .25], u = unit([-o[1], o[0], 0]), v = unit(cross(o, u)), k = g.p.length / 3, N = unit(o); const c = g.vert(Math.cos(a) * r, Math.sin(a) * r, z, ...N); g.t.push(.5, .1); for (let j = 0; j <= 10; j++) { const b = j / 10 * 6.2832, R = w * (1 + .10 * Math.cos(b * 5)), p = [0, 1, 2].map(m => [Math.cos(a) * r, Math.sin(a) * r, z][m] + N[m] * w * .55 + (u[m] * Math.cos(b) + v[m] * Math.sin(b)) * R); g.vert(...p, ...unit([0, 1, 2].map(m => N[m] - .5 * (u[m] * Math.cos(b) + v[m] * Math.sin(b))))); g.t.push(.5, .9); if (j) g.i.push(c, k + j, k + j + 1); } } return g; }, at, null, 24);
  S.put('garden', 'stem', 'mallowstem', () => pole([[0, 0, 0], [.02, .01, .9], [0, .03, 1.75]], [.012, .009, .004], 5), at, null, 24); }
const stone = k => far => { const g = new Geo(), a = k * 7.3; return g.sheet(far ? 7 : 10, far ? 4 : 6, (u, v) => { const b = u * 6.2832, c = (v - .5) * Math.PI, x = Math.cos(b) * Math.cos(c), y = Math.sin(b) * Math.cos(c), z = Math.sin(c), r = .5 + .22 * noise(x * 1.7 + a, y * 1.7, z * 1.7); return [x * r * 1.25, y * r, Math.max(-.22, z * r * .75)]; }, true); };
export const boulder = (S, el, x, y, s, rot = 0, k = 0, dz = 0) => S.put(el, 'granite', 'stone' + k, stone(k), { x, y, z: ground(x, y) + s * .1 + dz, rot, s }, () => stone(k)(true), 45);

// The great oak of the oldest story: thick, low and wide, far older than anything round it.
export const OAK = [6, 14];
const GREAT = { seed: 11, height: 19, spread: 13.5, low: 2.9, bole: 3.4, trunk: 1.22, limbs: 9 };
function oldOak(S, x, y) {
  const z = ground(x, y), T = grow(GREAT), at = { x, y, z }; plant(plant(S.mesh('oak', 'oakbark'), bole(T, { hollow: [-1.02, .62, 1.9, .20, .40] }), at), boughs(T), at);
  T.leaves.forEach(l => { const o = { x: x + l.p[0], y: y + l.p[1], z: z + l.p[2], rot: l.a - Math.PI / 2, tilt: l.up, s: l.s }; S.put('oak', 'oakleaves', 'sprig' + l.k, () => sprig(l.k), o, () => sprig(l.k, true), 13); if (l.p[2] < 9) S.put('oak', 'oakbark', 'twig' + l.k, () => twig(l.k), o, () => new Geo(), 14); });
  T.leaves.filter((l, i) => i % 9 === 0 && l.p[2] < 8).forEach(l => { const o = { x: x + l.p[0], y: y + l.p[1], z: z + l.p[2] - .01, rot: l.a }; S.put('oak', 'acorn', 'nut', () => acorns('nut'), o, () => new Geo(), 9); S.put('oak', 'acorncup', 'cup', () => acorns('cup'), o, () => new Geo(), 9); });
  plant(S.mesh('oak', 'fallen'), litter(T, 2600, (u, v) => ground(x + u, y + v) - z, { to: 12 }), at); S.post(x, y, 1.9, z - 1, z + 6);
}
// ---------- the river, the dam, the bridges, the city ----------
function hydro(S) { // the DniproHES dam: a curve of 760 m with 47 openings; ours is simplified
  const L = town.lines['ДніпроГЕС'], g = new Geo(), dark = new Geo(), run = [0]; for (let i = 1; i < L.length; i++) run.push(run[i - 1] + Math.hypot(L[i][0] - L[i - 1][0], L[i][1] - L[i - 1][1])); const T = run[run.length - 1], at = s => { let i = 1; while (i < L.length - 1 && run[i] < s) i++; const t = (s - run[i - 1]) / (run[i] - run[i - 1]); return lerp(L[i - 1], L[i], t); }, way = s => unit([...at(Math.min(T, s + 2)).map((v, i) => v - at(Math.max(0, s - 2))[i]), 0]), top = land.lake + 7, low = land.river - 3;
  const n = 47, w = T / n; for (let i = 0; i < n; i++) { const s = (i + .5) * w, p = at(s), d = way(s), o = [-d[1], d[0], 0], side = o[0] * -1 + o[1] * -1 > 0 ? 1 : -1, N = o.map(v => v * side); // N looks downstream
    const P = (a, b, z) => [p[0] + d[0] * a + N[0] * b, p[1] + d[1] * a + N[1] * b, z], q = (g, a0, a1, prof) => { for (let k = 0; k + 1 < prof.length; k++) { const [b0, z0] = prof[k], [b1, z1] = prof[k + 1], F = [P(a0, b0, z0), P(a1, b0, z0), P(a1, b1, z1), P(a0, b1, z1)]; side > 0 ? g.quad(F[1], F[0], F[3], F[2]) : g.quad(...F); } };
    q(g, -w / 2, w / 2, [[34, low], [20, low + 9], [9, land.lake - 9], [5, land.lake - 6], [-2, land.lake - 5.5]]); q(dark, -w / 2, w / 2, [[-2, land.lake - 6], [-2, top - 1.4]]); beam(g, P(-w / 2 - .1, 0, top), P(w / 2 + .1, 0, top), 9, 1.7); for (const e of [-1, 1]) { const c = P(e * w / 2, 7, 0); beam(g, [c[0], c[1], land.lake - 14], [c[0], c[1], top - .6], 2.6, 13, N); } }
  S.mesh('dam', 'concrete').add(g); S.mesh('dam', 'shade').add(dark);
  const M = town.lines.dam, r = new Geo(); for (const [a, b] of [[M[0], M[4]], [M[M.length - 5], M[M.length - 1]]]) beam(r, [...a, land.lake + 1], [...b, land.lake + 1], 12, 14); S.mesh('dam', 'concrete').add(r); { const [x, y] = M[3]; beam(r, [x - 70, y - 40, land.lake + 3], [x + 8, y + 40, land.lake + 3], 22, 28); S.mesh('dam', 'concrete').add(r); }
}
function bridges(S) {
  const g = new Geo(), one = (L, z, w, pier) => { for (let i = 1; i < L.length; i++) { const a = L[i - 1], b = L[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]); beam(g, [...a, z], [...b, z], w, 1.8); for (let s = 0; s < l; s += pier) { const p = lerp(a, b, s / l); if (shoreAt(...p) > 0) beam(g, [...p, land.river - 4], [...p, z], 3, w * .8); } } };
  const A = town.lines['I міст Преображенського'], z = 4; one(A, z, 16, 24); one(A.map(p => [...p]), z - 9, 12, 48); const B = town.lines['Вантовий міст'], y = 6; one(B, y, 26, 90); const m = lerp(B[0], B[1], .62), d = unit([B[1][0] - B[0][0], B[1][1] - B[0][1], 0]), o = [-d[1], d[0], 0]; const line = new Geo(); for (const s of [-1, 1]) { const f = m.map((v, i) => v + o[i] * s * 17), t = [m[0] + o[0] * s * 3, m[1] + o[1] * s * 3, 118]; beam(g, [...f, land.river - 3], t, 5, 7, d); for (let k = -11; k <= 11; k++) { if (!k) continue; const e = [m[0] + d[0] * k * 17 + o[0] * s * 11, m[1] + d[1] * k * 17 + o[1] * s * 11, y + 1]; line.add(pole([lerp(f.concat(0), t, 0).map((v, i) => i === 2 ? 0 : v) && [lerp(f, t.slice(0, 2), .9)[0], lerp(f, t.slice(0, 2), .9)[1], 105 - Math.abs(k) * 1.5], e], .35, 3)); } }
  S.mesh('bridges', 'concrete').add(g); S.mesh('bridges', 'cable').add(line); }
// How built-up a place is (0..1), and whether a point lies on a house
const BUILT = new Map(); for (const [x, y, L, W, H, a] of town.houses) { const k = Math.round(x / 120) + ',' + Math.round(y / 120); if (!BUILT.has(k)) BUILT.set(k, []); BUILT.get(k).push([x, y, L, W, a * Math.PI / 180]); }
const blocks = (x, y) => { const i = Math.round(x / 120), j = Math.round(y / 120), L = []; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) L.push(...BUILT.get((i + a) + ',' + (j + b)) || []); return L; };
const townAt = (x, y) => Math.min(1, blocks(x, y).reduce((s, [a, b, L, W]) => s + Math.min(1, L * W / 2500) * ease(170, 30, Math.hypot(x - a, y - b)), 0)), inTown = (x, y) => blocks(x, y).some(([a, b, L, W, r]) => { const u = (x - a) * Math.cos(r) + (y - b) * Math.sin(r), v = -(x - a) * Math.sin(r) + (y - b) * Math.cos(r); return Math.abs(u) < L / 2 + 4 && Math.abs(v) < W / 2 + 4; });
function city(S) { const one = () => new Geo().box(-.5, .5, -.5, .5, 0, 1); town.houses.forEach(([x, y, L, W, H, a], i) => S.put('city', H > 20 ? 'housepale' : ['housepale', 'housewarm', 'housegrey'][(i * 7) % 3], 'block', one, { x, y, z: now(x, y) - 1.5, rot: a * Math.PI / 180, s: [L, W, H + 1.5] })); }

const near = (x, y, d) => Object.values(plan.buildings).some(b => { const a = b[4] * Math.PI / 180, u = (x - b[0]) * Math.cos(a) + (y - b[1]) * Math.sin(a), v = -(x - b[0]) * Math.sin(a) + (y - b[1]) * Math.cos(a); return Math.abs(u) < b[2] / 2 + d && Math.abs(v) < b[3] / 2 + d; }) || Math.abs(x) < 11 + d && Math.abs(y) < 7 + d;
export const way = (x, y) => Math.min(...plan.paths.map((p, i) => toLine(p, x, y) - [2.6, 2.2, 1.2][i]));
export const CROSSES = [[4.2, 11.4], [1.9, 12.6]], POOL = [2.6, 15.6, 3.6]; // the puddle in front of the two stone crosses
// Where the boats lie: on the sand below the oak, bows up the shore. Which side of the island they landed on is not known; this is our choice.
const LANDING = ({ shore, level, ground }) => { const spots = [], who = [], edge = a => { let r = 180; while (r < 420 && ground(Math.cos(a) * r, Math.sin(a) * r) > level + .25) r += 1; return r; }; [.02, .085, .15, .215, .29, .37].forEach((a, i) => { const r = edge(a) - 3 - i % 2 * 2; spots.push([Math.cos(a) * r, Math.sin(a) * r, a + Math.PI + .12 * (i % 3 - 1), 0]); });
  for (const [a, d, t] of [[.05, 46, 1.75], [.17, 85, 1.55], [.27, 60, 1.72], [.40, 105, 1.95], [.55, 150, 2.1], [.72, 210, 2.35]]) { const r = edge(a) + d; spots.push([Math.cos(a) * r, Math.sin(a) * r, t, 1]); } const N = ['elder', 'cossack2', 'soldier']; for (let i = 0; i < 0; i++) who.push([N[i % 3], [0, 0], [0, 0]]); void shore; return [spots, who]; };
export function country(S) {
  const old = S.phase === 'before', winter = S.phase === 'after'; ground = old ? then : now; const H = old ? WILD : NOW.map((r, j) => winter ? r.map((h, i) => h - .16 * ease(1.2, .4, Math.hypot((X[i] - POOL[0]) / 1.5, Y[j] - POOL[1]) / POOL[2])) : r); if (winter) ground = from(H, X, Y); const level = land.river - (old || winter ? LOW : 0), W = { ground, shore: shoreAt, upper: upperAt, wood: woodAt, level };
  const g = new Geo(); patch(g, X, Y, () => 1, ground, 1); { const fine = old ? wildFine : nowFine, coarse = ground; // the banks across the water, on a grid of their own
    patch(g, steps(-1400, 1912, 25), steps(-1900, 2217, 25), (x, y) => { const s = shoreAt(x, y), d = Math.max(Math.abs(x), Math.abs(y)); return d < 338 || Math.hypot(x, y) > 2300 || upperAt(x, y) > -40 ? -1 : Math.min(s + 98, 34 - s); }, (x, y) => Math.max(fine(x, y), coarse(x, y)) + .25, 5); }
  g.t = []; for (let k = 0; k < g.p.length; k += 3) { const x = g.p[k], y = -g.p[k + 2]; const sh = shoreAt(x, y); g.t.push(sh > -5 || Math.hypot(x, y) < 225 ? 0 : clamp(Math.max(woodAt(x, y), .35 + 1.3 * grove(x, y, sh, ground(x, y) - level, woodAt, old)[0])), old ? 0 : clamp(townAt(x, y))); } g.t = g.t.map(v => Math.round(v * 16) / 16); join(S.mesh('land', 'ground'), g); water(S, patch, land, { ...W, lake: land.lake, bend: land.bend, dam: !old }); rocks(S, W, (S, x, y, d, rot, k, z) => S.put('rocks', 'cliff', 'block' + k, stone(k + 3), { x, y, z: z + d * .08, rot, s: [d, d, d * 1.1] })); if (!old) { hydro(S); bridges(S); city(S); }
  const rnd = random(1649), dry = winter ? .25 : 0;
  S.nature = chart(old ? [-70, -80, 170, 110] : [-130, -120, 110, 125], .5, (x, y) => {
    const n = noise(x / 5, y / 5, 9), m = noise(x / 1.7, y / 1.7, 4); if (old) { const o = Math.hypot(x - OAK[0], y - OAK[1]), p = toLine([[52, -60], [30, -30], [16, -8], [8, 6]], x, y); return [clamp(Math.max(.75 * ease(5.5, 2.4, o + m), .9 * ease(1.0, .2, p), .45 * ease(.3, .6, n))), .12 + .1 * n, clamp(.72 + .25 * n), 0]; }
    const f = inFort(x, y), sq = inside(SQUARE, x, y) ? 1 : ease(3.2, .2, toLine(SQUARE, x, y, true) + .6 * m), w = ease(1.1, -.5, way(x, y) + .35 * m), in_ = inside(plan.yard, x, y) ? .55 + .5 * n : 0, wall = near(x, y, .1), by = near(x, y, 1.0) ? .35 : 0, c = Math.hypot(x / 1.35, y), burnt = winter ? ease(15, 7, c + 2.2 * m) : 0, trod = winter ? .5 * ease(26, 12, c + 4 * n) : 0;
    const bare = clamp(Math.max(sq, w, in_, f ? .30 + .4 * n : .10 + .25 * n, burnt, trod, by)), pond = winter ? Math.max(ease(1.25, .7, Math.hypot((x - POOL[0]) / 1.5, y - POOL[1]) / POOL[2] + .15 * m), .72 * ease(.2, .55, noise(x / 3.4, y / 3.4, 31)) * ease(24, 13, c)) : 0;
    return [bare, clamp(Math.max(winter ? .34 : .06, pond, .3 * burnt)), wall ? 0 : clamp((f ? .34 : .62) + .22 * n - dry) * (1 - burnt), 0]; });
  // trees: outside the palisade near by, as lumps further off, and as a green cover of the woods beyond that
  const fits = (x, y) => onLand(x, y) && (old || !inFort(x, y) && way(x, y) > 3) && Math.min(...walls.map(w => toLine(w, x, y))) > 7;
  for (let i = 0; i < (old ? 900 : 620); i++) { const a = rnd() * 6.283, r = 62 + 190 * rnd(), x = Math.cos(a) * r - 6, y = Math.sin(a) * r; if (!fits(x, y) || noise(x / 26, y / 26, 6) < (x > 30 && Math.abs(y) < 60 ? .35 : -.05) || old && Math.hypot(x - OAK[0], y - OAK[1]) < 40) continue; const k = Math.floor(rnd() * 3), H = 5.5 + 6 * rnd(); tree(S, x, y, H, rnd() * 6.3, k, old ? 'greenleaf' : LEAF[(rnd(), 0)], winter); if (r < 130) S.post(x, y, .2, ground(x, y) - 1, ground(x, y) + 3); }
  woods(S, { ...W, old, winter, town: old ? null : inTown });
  // granite: the island's own rock comes out of the ground on the slopes to the river
  for (let i = 0; i < 1500; i++) { const a = rnd() * 6.283, r = 60 + 260 * rnd(), x = Math.cos(a) * r, y = Math.sin(a) * r, z = ground(x, y); if (!fits(x, y) || way(x, y) < 5 || z > -1.2 && rnd() < .86) continue; const s = .5 + 2.6 * rnd() ** 3 + (z < -8 ? 1.2 * rnd() : 0); boulder(S, 'land', x, y, s, rnd() * 6.3, Math.floor(rnd() * 3), -s * .12); if (s > .8 && r < 130) S.post(x, y, s * .5, z - 1, z + s); }
  if (!old) for (let i = 0; i < 240; i++) { const x = -100 + 180 * rnd(), y = -90 + 180 * rnd(); if (!fits(x, y)) continue; bush(S, 'woods', x, y, 1 + 1.3 * rnd(), rnd() * 6.3, winter ? 'drygrass' : 'goldleaf'); }
  if (old) { oldOak(S, ...OAK); // arrows set upright in a ring, bread and meat laid down, as the emperor's book tells it
    for (let i = 0; i < 26; i++) { const a = i / 26 * 6.283, x = OAK[0] + 4.6 * Math.cos(a), y = OAK[1] + 4.6 * Math.sin(a), z = ground(x, y); S.put('offerings', 'plank', 'arrow' + i % 3, () => log(new Geo(), [0, 0, -.1], [.05 * (i % 3 - 1), .03, .72], .006, 5), { x, y, z, rot: a }); S.put('offerings', 'whitewash', 'feather' + i % 3, () => { const g = new Geo(); for (const t of [0, 2.09, 4.19]) beam(g, [.05 * (i % 3 - 1) + .012 * Math.cos(t), .03 + .012 * Math.sin(t), .56], [.05 * (i % 3 - 1) + .012 * Math.cos(t), .03 + .012 * Math.sin(t), .70], .022, .003, [Math.cos(t), Math.sin(t), 0]); return g; }, { x, y, z, rot: a }); }
    for (const [u, v, r] of [[-3.2, 1.1, .16], [-3.5, .4, .13], [-3.0, -.4, .15]]) S.put('offerings', 'bread', 'loaf' + r, () => new Geo().lathe([[.0001, 0], [r * .9, .005], [r, r * .3], [r * .8, r * .55], [r * .4, r * .7], [.0001, r * .72]], 18), { x: OAK[0] + u, y: OAK[1] + v, z: ground(OAK[0] + u, OAK[1] + v) + .03 }); boats(S, W, ...LANDING(W)); S.mesh('offerings', 'linen').add(new Geo().sheet(8, 8, (u, v) => [(u - .5) * 1.0, (v - .5) * 1.7, .02 + .015 * noise(u * 4, v * 4, 1)]), { x: OAK[0] - 3.25, y: OAK[1] + .35, z: ground(OAK[0] - 3.25, OAK[1] + .35) + .015 }); }
  S.nav.terrain = { xs: X.filter(v => Math.abs(v) < 330), ys: Y.filter(v => Math.abs(v) < 330) }; S.nav.terrain.h = S.nav.terrain.ys.map(y => S.nav.terrain.xs.map(x => Math.round(ground(x, y) * 1000) / 1000));
  S.nav.courts.push({ poly: SQUARE, z: -9 }); if (!old) for (const L of plan.paths) for (let i = 1; i < L.length; i++) { const [a, b] = [L[i - 1], L[i]], l = Math.hypot(b[0] - a[0], b[1] - a[1]), x = -(b[1] - a[1]) / l * 2, y = (b[0] - a[0]) / l * 2; S.nav.courts.push({ poly: [[a[0] + x, a[1] + y], [a[0] - x, a[1] - y], [b[0] - x, b[1] - y], [b[0] + x, b[1] + y]], z: -9 }); }
}
