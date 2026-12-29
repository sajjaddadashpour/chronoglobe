// The land: the rocky north end of Khortytsia, the Dnipro on both sides, the dam above it and the city of Zaporizhzhia round it.
// Heights and shores from terrain.json, houses and bridges from town.json (terrain.py). Each tree, bush and stone is ours.
import { readFileSync } from 'node:fs';
import { Geo, random } from '../lib.mjs';
import { chart } from '../nature.mjs';
import { beam, clamp, ease, inside, lerp, log, mix, noise, pole, toLine, unit } from './shapes.mjs';

const read = f => JSON.parse(readFileSync(new URL(f, import.meta.url)));
export const land = read('./terrain.json'), plan = read('./plan.json'), town = read('./town.json'), { xs, ys } = land;
const cell = (a, v) => { let lo = 0, hi = a.length - 2; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (a[m] <= v) lo = m; else hi = m - 1; } return [lo, clamp((v - a[lo]) / (a[lo + 1] - a[lo]))]; };
const from = H => (x, y) => { const [i, u] = cell(xs, x), [j, v] = cell(ys, y); return mix(mix(H[j][i], H[j][i + 1], u), mix(H[j + 1][i], H[j + 1][i + 1], u), v); };
export const walls = [plan.fort, plan.yard, plan.fort2], GATES = [[45.8, -58.1], [-45.2, 48], [-89.2, 58.6]];
// Before the complex was built there was no bank, no ditch, and no lake above a dam.
const wild = land.h.map((row, j) => row.map((h, i) => { const x = xs[i], y = ys[j]; if (land.upper[j][i] > -60) return land.upper[j][i] > 0 ? land.river - 2 : mix(h, land.river + 2, .5); if (Math.hypot(x, y) > 130) return h; const d = Math.min(...walls.map(w => toLine(w, x, y))), g = Math.min(...GATES.map(p => Math.hypot(x - p[0], y - p[1]))); return h - .75 * (1 - ease(.6, 4.2, d)) * ease(4.5, 7.5, g) + 1.3 * (1 - ease(.5, 3.4, toLine(plan.ditch, x, y))) + .25 * noise(x / 17, y / 17, 3) + .10 * noise(x / 5, y / 5, 4); }));
const now = from(land.h), then = from(wild), shoreAt = from(land.shore);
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
// The bones of a tree of height 1: a trunk that forks four times. Returns the limbs and the tips where leaves grow.
function bones(seed, spread, first) {
  const q = random(seed), limbs = [], tips = [], grow = (a, d, l, r, k) => { const b = a.map((v, i) => v + d[i] * l), m = lerp(a, b, .5).map((v, i) => i < 2 ? v + (q() - .5) * l * .18 : v); limbs.push([[a, m, b], [r, r * .85, r * .68], k]); if (k > 1) tips.push([b, d, k]); if (k === 4) return; const n = k === 0 ? 3 : 2 + (q() < .45 ? 1 : 0), t0 = q() * 6.28; for (let i = 0; i < n; i++) { const t = t0 + i / n * 6.283 + q() * .7, o = spread * (.6 + .6 * q()), e = unit([d[0] + Math.cos(t) * o, d[1] + Math.sin(t) * o, d[2] + .18 * q()]); grow(lerp(a, b, i === 0 || k === 0 ? 1 : .55 + .45 * q()), e, l * (.62 + .22 * q()), r * .62, k + 1); } };
  grow([0, 0, -.02], unit([(q() - .5) * .16, (q() - .5) * .16, 1]), first, .024, 0); return { limbs, tips };
}
const KINDS = [[3, .75, .24], [11, .95, .20], [23, .60, .28]].map(a => bones(...a));
const stick = (k, deep) => () => { const g = new Geo(); for (const [p, r, d] of KINDS[k].limbs) if (d <= deep) g.add(pole(p, r, d < 1 ? 7 : d < 3 ? 4 : 3)); return g; };
const crown = (k, n, s, seed) => () => sprays(n, seed, q => { const [b, d] = KINDS[k].tips[Math.floor(q() * KINDS[k].tips.length)], o = [q() - .5, q() - .5, q() - .5].map(v => v * .16); return { p: b.map((v, i) => v + o[i]), d: unit(d.map((v, i) => v + (q() - .5) * 1.6 - (i === 2 ? .25 : 0))), s: s * (.6 + .8 * q()), w: .5, up: .75 }; });
const LEAF = ['oakleaf', 'goldleaf', 'greenleaf'];
export function tree(S, x, y, H, rot, k, mat, bare, near = 60) {
  const at = { x, y, z: ground(x, y) - .05, rot, s: H }, k3 = k % 3; S.put('woods', 'bark', 'tree' + k3, stick(k3, bare ? 4 : 3), at, stick(k3, bare ? 3 : 1), near); if (!bare) S.put('woods', mat, 'crown' + k3, crown(k3, 520, .062, 5 + k3), at, crown(k3, 90, .15, 8 + k3), near);
}
const lump = (seed, n) => () => new Geo().sheet(n, 5, (u, v) => { const a = u * 6.2832, c = (v - .42) * Math.PI * .92, x = Math.cos(a) * Math.cos(c), y = Math.sin(a) * Math.cos(c), z = Math.sin(c), r = .5 * (1 + .30 * noise(x * 1.9 + seed, y * 1.9, z * 1.9)); return [x * r, y * r, .52 + z * r * .95]; }, true);
export const bush = (S, el, x, y, s, rot, mat = 'greenleaf') => S.put(el, mat, 'bush', () => sprays(260, 31, q => { const a = q() * 6.28, r = Math.sqrt(q()) * .55, z = .9 * (1 - r * r * 1.6) * (.25 + .75 * q()); return { p: [Math.cos(a) * r, Math.sin(a) * r, z], d: unit([Math.cos(a) * .7, Math.sin(a) * .7, .6]), s: .17 * (.7 + .6 * q()), w: .5, up: .6 }; }), { x, y, z: ground(x, y) - .03, rot, s }, () => sprays(36, 32, q => { const a = q() * 6.28, r = Math.sqrt(q()) * .5, z = .8 * (1 - r * r * 1.6) * (.2 + .8 * q()); return { p: [Math.cos(a) * r, Math.sin(a) * r, z], d: unit([Math.cos(a) * .7, Math.sin(a) * .7, .6]), s: .42, w: .5, up: .6 }; }), 26);
export function hollyhock(S, x, y, s, rot) { const at = { x, y, z: ground(x, y) - .02, rot, s }; S.put('garden', 'greenleaf', 'mallow', () => sprays(46, 8, (q, t) => { const a = q() * 6.28, z = .08 + 1.2 * t, r = .05 + .16 * (1 - t); return { p: [Math.cos(a) * r * .4, Math.sin(a) * r * .4, z], d: unit([Math.cos(a), Math.sin(a), .1]), s: .24 * (1.2 - t), w: .55, up: .6 }; }), at, null, 24); S.put('garden', 'mallow', 'mallowflower', () => sprays(26, 9, (q, t) => { const a = q() * 6.28, z = .7 + 1.0 * t; return { p: [Math.cos(a) * .05, Math.sin(a) * .05, z], d: unit([Math.cos(a), Math.sin(a), .35]), s: .11 * (1.2 - .7 * t), w: .5, up: .3 }; }), at, null, 24); S.put('garden', 'greenleaf', 'mallowstem', () => { const g = new Geo(); g.t = []; const a = pole([[0, 0, 0], [.02, .01, .9], [0, .03, 1.75]], [.012, .009, .004], 4); a.t = Array.from({ length: a.p.length / 3 * 2 }, () => .5); return g.add(a); }, at, null, 24); }
const stone = k => () => { const g = new Geo(), a = k * 7.3; return g.sheet(10, 6, (u, v) => { const b = u * 6.2832, c = (v - .5) * Math.PI, x = Math.cos(b) * Math.cos(c), y = Math.sin(b) * Math.cos(c), z = Math.sin(c), r = .5 + .22 * noise(x * 1.7 + a, y * 1.7, z * 1.7); return [x * r * 1.25, y * r, Math.max(-.22, z * r * .75)]; }, true); };
export const boulder = (S, el, x, y, s, rot = 0, k = 0, dz = 0) => S.put(el, 'granite', 'stone' + k, stone(k), { x, y, z: ground(x, y) + s * .1 + dz, rot, s }, () => new Geo().box(-.5, .5, -.4, .4, -.2, .33), 45);

// The great oak of the oldest story: thick, low and wide, far older than anything round it.
function oldOak(S, x, y) {
  const q = random(972), limbs = new Geo(), tips = [], z0 = ground(x, y), grow = (a, d, l, r, k) => { const P = [a], R = [r]; let p = a, e = d; const n = 5; for (let i = 0; i < n; i++) { e = unit([e[0] + (q() - .5) * .55, e[1] + (q() - .5) * .55, e[2] + (q() - .5) * .35 + (k > 1 ? .04 : .10)]); p = p.map((v, j) => v + e[j] * l / n); P.push(p); R.push(r * (1 - .55 * (i + 1) / n)); } limbs.add(pole(P, R, k < 2 ? 12 : k < 3 ? 7 : 4)); if (k >= 3) for (let i = 2; i <= n; i++) tips.push(P[i]); if (k === 4) return; const m = k === 0 ? 0 : 3; for (let i = 0; i < m; i++) { const t = q() * 6.28, b = P[2 + i], w = unit([e[0] + Math.cos(t) * .95, e[1] + Math.sin(t) * .95, e[2] * .6 + .25 * q()]); grow(b, w, l * (.60 + .2 * q()), R[2 + i] * .72, k + 1); } };
  const H = 4.4; limbs.add(new Geo().sheet(36, 14, (u, v) => { const a = u * 6.2832, t = v, r = (1.35 + 1.15 * (1 - t) ** 4 * (1 + .55 * Math.sin(a * 5 + 1)) + .16 * noise(Math.cos(a) * 3, Math.sin(a) * 3, t * 2) + .10 * Math.sin(a * 9 + t * 4)) * (1 - .10 * t); return [Math.cos(a) * r, Math.sin(a) * r, -.4 + t * (H + .4)]; }, true));
  for (let i = 0; i < 7; i++) { const a = i / 7 * 6.283 + q() * .5; grow([Math.cos(a) * .55, Math.sin(a) * .55, H - .7], unit([Math.cos(a) * 1.1, Math.sin(a) * 1.1, .55 + .5 * q()]), 6.2 + 2 * q(), .56, 1); } grow([0, 0, H - .5], [0, 0, 1], 6.5, .7, 1);
  S.mesh('oak', 'bark').add(limbs, { x, y, z: z0 }); const g = sprays(7600, 7, r => { const t = tips[Math.floor(r() * tips.length)], o = [r() - .5, r() - .5, r() - .5].map(v => v * 1.5), p = t.map((v, i) => v + o[i]); return { p, d: unit([p[0] * .1 + r() - .5, p[1] * .1 + r() - .5, r() - .35]), s: .34 * (.6 + .8 * r()), w: .5, up: 5 }; }); S.mesh('oak', 'greenleaf').add(g, { x, y, z: z0 }); S.post(x, y, 1.75, z0 - 1, z0 + 6);
}
export const OAK = [6, 14];

// ---------- the river, the dam, the bridges, the city ----------
function waters(S, dam) {
  const g = new Geo(), F = (H, m) => { const f = from(H); return (x, y) => f(x, y) + m; }, bend = (x, y) => -(x * x + y * y) * land.bend, far = a => a.filter(v => Math.abs(v) < 15000);
  patch(g, far(xs), far(ys), F(land.shore, 14), (x, y) => land.river + bend(x, y), 5); if (dam) patch(g, far(xs), far(ys), F(land.upper, 14), (x, y) => land.lake + bend(x, y), 5); else patch(g, far(xs), far(ys), F(land.upper, 14), (x, y) => land.river + bend(x, y), 5); S.mesh('river', 'river').add(g);
}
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
function city(S) { const one = () => new Geo().box(-.5, .5, -.5, .5, 0, 1); town.houses.forEach(([x, y, L, W, H, a], i) => S.put('city', ['housepale', 'housewarm', 'housegrey'][(i * 7) % 3], 'block', one, { x, y, z: from(land.h)(x, y) - 1.5, rot: a * Math.PI / 180, s: [L, W, H + 1.5] })); }

const near = (x, y, d) => Object.values(plan.buildings).some(b => { const a = b[4] * Math.PI / 180, u = (x - b[0]) * Math.cos(a) + (y - b[1]) * Math.sin(a), v = -(x - b[0]) * Math.sin(a) + (y - b[1]) * Math.cos(a); return Math.abs(u) < b[2] / 2 + d && Math.abs(v) < b[3] / 2 + d; }) || Math.abs(x) < 11 + d && Math.abs(y) < 7 + d;
export const way = (x, y) => Math.min(...plan.paths.map((p, i) => toLine(p, x, y) - [2.6, 2.2, 1.2][i]));
export const CROSSES = [[4.2, 11.4], [1.9, 12.6]], POOL = [2.6, 15.6, 3.6]; // the puddle in front of the two stone crosses
export function country(S) {
  const old = S.phase === 'before', winter = S.phase === 'after'; ground = old ? then : now; const H = old ? wild : land.h.map((r, j) => winter ? r.map((h, i) => h - .16 * ease(1.2, .4, Math.hypot((xs[i] - POOL[0]) / 1.5, ys[j] - POOL[1]) / POOL[2])) : r); if (winter) ground = from(H);
  const g = new Geo(); patch(g, xs, ys, () => 1, ground, 1); S.mesh('land', 'ground').add(g); waters(S, !old); if (!old) { hydro(S); bridges(S); city(S); }
  const rnd = random(1649), dry = winter ? .25 : 0;
  S.nature = chart([-130, -120, 110, 125], .5, (x, y) => {
    const n = noise(x / 5, y / 5, 9), m = noise(x / 1.7, y / 1.7, 4); if (old) { const o = Math.hypot(x - OAK[0], y - OAK[1]), p = toLine([[52, -60], [30, -30], [16, -8], [8, 6]], x, y); return [clamp(Math.max(.75 * ease(5.5, 2.4, o + m), .9 * ease(1.0, .2, p), .45 * ease(.3, .6, n))), .12 + .1 * n, clamp(.72 + .25 * n), 0]; }
    const f = inFort(x, y), sq = inside(SQUARE, x, y) ? 1 : ease(3.2, .2, toLine(SQUARE, x, y, true) + .6 * m), w = ease(1.1, -.5, way(x, y) + .35 * m), in_ = inside(plan.yard, x, y) ? .55 + .5 * n : 0, wall = near(x, y, .1), by = near(x, y, 1.0) ? .35 : 0, c = Math.hypot(x / 1.35, y), burnt = winter ? ease(15, 7, c + 2.2 * m) : 0, trod = winter ? .5 * ease(26, 12, c + 4 * n) : 0;
    const bare = clamp(Math.max(sq, w, in_, f ? .30 + .4 * n : .10 + .25 * n, burnt, trod, by)), pond = winter ? Math.max(ease(1.25, .7, Math.hypot((x - POOL[0]) / 1.5, y - POOL[1]) / POOL[2] + .15 * m), .72 * ease(.2, .55, noise(x / 3.4, y / 3.4, 31)) * ease(24, 13, c)) : 0;
    return [bare, clamp(Math.max(winter ? .34 : .06, pond, .3 * burnt)), wall ? 0 : clamp((f ? .34 : .62) + .22 * n - dry) * (1 - burnt), 0]; });
  // trees: outside the palisade near by, as lumps further off, and as a green cover of the woods beyond that
  const fits = (x, y) => onLand(x, y) && (old || !inFort(x, y) && way(x, y) > 3) && Math.min(...walls.map(w => toLine(w, x, y))) > 7;
  for (let i = 0; i < (old ? 900 : 620); i++) { const a = rnd() * 6.283, r = 62 + 190 * rnd(), x = Math.cos(a) * r - 6, y = Math.sin(a) * r; if (!fits(x, y) || noise(x / 26, y / 26, 6) < (x > 30 && Math.abs(y) < 60 ? .35 : -.05) || old && Math.hypot(x - OAK[0], y - OAK[1]) < 40) continue; const k = Math.floor(rnd() * 3), H = 5.5 + 6 * rnd(); tree(S, x, y, H, rnd() * 6.3, k, old ? 'greenleaf' : LEAF[Math.floor(rnd() * 3)], winter); if (r < 130) S.post(x, y, .2, ground(x, y) - 1, ground(x, y) + 3); }
  const mat = i => winter ? 'twigs' : old ? 'greenleaf2' : ['farleaf', 'farleaf2'][i % 2]; for (let i = 0; i < 5200; i++) { const a = rnd() * 6.283, r = 250 + 2300 * rnd() ** 1.5, x = Math.cos(a) * r, y = Math.sin(a) * r; if (shoreAt(x, y) > -6 || from(land.upper)(x, y) > -6 || noise(x / 90, y / 90, 6) + .5 * noise(x / 23, y / 23, 7) < (r < 900 ? .05 : .22)) continue; const s = 7 + 7 * rnd(); S.put('woods', mat(i), 'lump' + i % 2, lump(i % 2 * 5 + 1, 7), { x, y, z: from(H)(x, y) - .6, rot: rnd() * 6.3, s: [s * 1.2, s * 1.1, s * (.8 + .4 * rnd())] }); }
  { const w = new Geo(), f = from(town.wood.map(r => [...r].map(Number))), at = (x, y) => from(H)(x, y) + 7 + 3 * noise(x / 60, y / 60, 2), k = a => a.filter(v => Math.abs(v) < 9000); patch(w, k(xs), k(ys), (x, y) => Math.hypot(x, y) < 700 ? -1 : f(x, y) - .5, at, 20); S.mesh('woods', winter ? 'twigs' : old ? 'greenleaf2' : 'farleaf').add(w); }
  // granite: the island's own rock comes out of the ground on the slopes to the river
  for (let i = 0; i < 1500; i++) { const a = rnd() * 6.283, r = 60 + 260 * rnd(), x = Math.cos(a) * r, y = Math.sin(a) * r, z = ground(x, y); if (!fits(x, y) || way(x, y) < 5 || z > -1.2 && rnd() < .86) continue; const s = .5 + 2.6 * rnd() ** 3 + (z < -8 ? 1.2 * rnd() : 0); boulder(S, 'land', x, y, s, rnd() * 6.3, Math.floor(rnd() * 3), -s * .12); if (s > .8 && r < 130) S.post(x, y, s * .5, z - 1, z + s); }
  if (!old) for (let i = 0; i < 240; i++) { const x = -100 + 180 * rnd(), y = -90 + 180 * rnd(); if (!fits(x, y)) continue; bush(S, 'woods', x, y, 1 + 1.3 * rnd(), rnd() * 6.3, winter ? 'drygrass' : 'goldleaf'); }
  if (old) { oldOak(S, ...OAK); // arrows set upright in a ring, bread and meat laid down, as the emperor's book tells it
    for (let i = 0; i < 26; i++) { const a = i / 26 * 6.283, x = OAK[0] + 4.6 * Math.cos(a), y = OAK[1] + 4.6 * Math.sin(a), z = ground(x, y); S.put('offerings', 'plank', 'arrow' + i % 3, () => log(new Geo(), [0, 0, -.1], [.05 * (i % 3 - 1), .03, .72], .006, 5), { x, y, z, rot: a }); S.put('offerings', 'whitewash', 'feather' + i % 3, () => { const g = new Geo(); for (const t of [0, 2.09, 4.19]) beam(g, [.05 * (i % 3 - 1) + .012 * Math.cos(t), .03 + .012 * Math.sin(t), .56], [.05 * (i % 3 - 1) + .012 * Math.cos(t), .03 + .012 * Math.sin(t), .70], .022, .003, [Math.cos(t), Math.sin(t), 0]); return g; }, { x, y, z, rot: a }); }
    for (const [u, v, r] of [[-3.2, 1.1, .16], [-3.5, .4, .13], [-3.0, -.4, .15]]) S.put('offerings', 'bread', 'loaf' + r, () => new Geo().lathe([[.0001, 0], [r * .9, .005], [r, r * .3], [r * .8, r * .55], [r * .4, r * .7], [.0001, r * .72]], 18), { x: OAK[0] + u, y: OAK[1] + v, z: ground(OAK[0] + u, OAK[1] + v) + .03 }); S.mesh('offerings', 'linen').add(new Geo().sheet(8, 8, (u, v) => [(u - .5) * 1.0, (v - .5) * 1.7, .02 + .015 * noise(u * 4, v * 4, 1)]), { x: OAK[0] - 3.25, y: OAK[1] + .35, z: ground(OAK[0] - 3.25, OAK[1] + .35) + .015 }); }
  S.nav.terrain = { xs: xs.filter(v => Math.abs(v) < 400), ys: ys.filter(v => Math.abs(v) < 400) }; S.nav.terrain.h = S.nav.terrain.ys.map(y => S.nav.terrain.xs.map(x => Math.round(ground(x, y) * 1000) / 1000));
  S.nav.courts.push({ poly: SQUARE, z: -9 }); if (!old) for (const L of plan.paths) for (let i = 1; i < L.length; i++) { const [a, b] = [L[i - 1], L[i]], l = Math.hypot(b[0] - a[0], b[1] - a[1]), x = -(b[1] - a[1]) / l * 2, y = (b[0] - a[0]) / l * 2; S.nav.courts.push({ poly: [[a[0] + x, a[1] + y], [a[0] - x, a[1] - y], [b[0] - x, b[1] - y], [b[0] + x, b[1] + y]], z: -9 }); }
}
