// The land: heath, bog, brook, beach, sea, rocks, firs. Heights and shore from terrain.json (terrain.py); plants, stones and every
// single tuft are ours, placed where the diggers and botanists say such ground was.
import { readFileSync } from 'node:fs';
import { Geo, random } from '../lib.mjs';
import { noise } from '../teotihuacan/hand.mjs';

const read = f => JSON.parse(readFileSync(new URL(f, import.meta.url)));
export const land = read('./terrain.json'), plan = read('./plan.json'), { xs, ys, sea } = land;
export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), mix = (a, b, t) => a + (b - a) * t, ease = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const cell = (a, v) => { let lo = 0, hi = a.length - 2; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (a[m] <= v) lo = m; else hi = m - 1; } return [lo, clamp((v - a[lo]) / (a[lo + 1] - a[lo]))]; };
export const ground = (x, y) => { const h = land.h, [i, u] = cell(xs, x), [j, v] = cell(ys, y); return mix(mix(h[j][i], h[j][i + 1], u), mix(h[j + 1][i], h[j + 1][i + 1], u), v); };
export const inside = (p, x, y) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > y) !== (p[j][1] > y) && x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; };
export const toLine = (p, x, y, shut = false) => { let d = 1e9; for (let i = 0, n = p.length - (shut ? 0 : 1); i < n; i++) { const a = p[i], b = p[(i + 1) % p.length], ux = b[0] - a[0], uy = b[1] - a[1], t = clamp(((x - a[0]) * ux + (y - a[1]) * uy) / (ux * ux + uy * uy || 1)); d = Math.min(d, Math.hypot(x - a[0] - ux * t, y - a[1] - uy * t)); } return d; };
export const sd = (p, x, y) => toLine(p, x, y, true) * (inside(p, x, y) ? -1 : 1); // less than 0 inside
const B = plan.buildings, near = (x, y, d) => Object.values(B).some(b => sd(b.outline, x, y) < d);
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
const blades = (n, r, H) => () => sprays(n, 14, q => { const a = q() * 6.28, d = Math.sqrt(q()) * r, l = .15 + .45 * q(), b = q() * 6.28, m = Math.hypot(l, 1); return { p: [Math.cos(a) * d, Math.sin(a) * d, -.02], d: [Math.cos(b) * l / m, Math.sin(b) * l / m, 1 / m], s: H * (.6 + .8 * q()), w: .055, up: 2 }; });
export const tuft = (S, el, x, y, z, s, rot, mat = 'sedge') => S.put(el, mat, 'tuft', blades(70, .27, .46), { x, y, z, rot, s }, blades(16, .27, .46), 16);
// Dwarf shrubs lie flat: crowberry and bilberry.
const berries = n => () => sprays(n, 41, q => { const a = q() * 6.28, r = Math.sqrt(q()) * .5; return { p: [Math.cos(a) * r, Math.sin(a) * r, .02], d: [Math.cos(a * 3) * .7, Math.sin(a * 3) * .7, .55], s: .13 * (.7 + .6 * q()), w: .5, up: 1.2 }; });

const BEACH = -3.35; // above this the beach gives way to turf
export function country(S) {
  const g = new Geo(), beach = new Geo(), wet = new Geo(), core = (x, y) => x > -180 && x < 130 && y > -170 && y < 160, rim = (x, y) => .28 * noise(x / 6, y / 6, 2) + .12 * noise(x / 1.7, y / 1.7, 5);
  const onBeach = (x, y) => x < -28 && core(x, y) && toLine(brook.slice(28), x, y) > 6, line = (x, y) => ground(x, y) - BEACH - rim(x, y);
  patch(g, xs, ys, (x, y) => onBeach(x, y) ? line(x, y) : 1, ground, { e: 1 });
  patch(beach, xs, ys, (x, y) => onBeach(x, y) ? -line(x, y) : -1, ground, { e: 1 });
  S.mesh('land', 'ground').add(g); S.mesh('shore', 'beach').add(beach);
  const x0 = -70000; { // the sea: rings that sink with the curve of the earth
    const w = new Geo(), R = [0, 60, 140, 300, 700, 1600, 3500, 7000, 12000, 20000, 32000, 48000, 70000], n = 48, id = R.map((r, i) => Array.from({ length: n }, (_, k) => { const a = k / n * 6.28318; return w.vert(Math.cos(a) * r - 60, Math.sin(a) * r + 60, sea - r * r * land.bend, 0, 0, 1); })); for (let i = 0; i + 1 < R.length; i++) for (let k = 0; k < n; k++) { const l = (k + 1) % n; w.i.push(id[i][k], id[i + 1][k], id[i + 1][l], id[i][k], id[i + 1][l], id[i][l]); } S.mesh('shore', 'sea').add(w); }
  { const w = new Geo(), L = land.brook, P = L.map(([x, y, z, h], i) => { const a = L[Math.max(0, i - 1)], b = L[Math.min(L.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [x, y, z, h + 1.1, -(b[1] - a[1]) / l, (b[0] - a[0]) / l]; }); w.sheet(P.length - 1, 1, (u, v) => { const [x, y, z, h, nx, ny] = P[Math.round(u * (P.length - 1))], s = (v - .5) * 2 * h; return [x + nx * s, y + ny * s, z]; }); S.mesh('brook', 'water').add(w); for (let i = 0; i < P.length; i += 4) { const [x, y, , h] = P[i]; if (Math.hypot(x, y) < 260) S.nav.wet.push([x - h, x + h, y - h, y + h]); } }
  const rnd = random(1021), grass = S.phase !== 'before';
  // rocks along the water, on the beach, a few on the heath
  for (let i = 0; i < 2600; i++) { const x = -135 + rnd() * 110, y = -120 + rnd() * 260, z = ground(x, y); if (z > -3.0 || z < sea - .5) continue; const s = .07 + .3 * rnd() ** 4 + (z < sea + .3 && rnd() < .16 ? .5 + rnd() * .7 : 0); boulder(S, 'shore', x, y, s, rnd() * 6.3, Math.floor(rnd() * 3)); if (s > .6) S.post(x, y, s * .55, z - 1, z + s); }
  for (let i = 0; i < 90; i++) { const x = -110 + rnd() * 230, y = -160 + rnd() * 320, z = ground(x, y); if (z < -3 || near(x, y, 2) || toLine(brook, x, y) < 3) continue; const s = .3 + 1.1 * rnd() ** 3; boulder(S, 'land', x, y, s, rnd() * 6.3, Math.floor(rnd() * 3)); if (s > .6) S.post(x, y, s * .5, z - 1, z + s); }
  for (let i = 0; i < 260; i++) { const [x, y, , h] = land.brook[Math.floor(rnd() * 170)], a = rnd() * 6.3, X = x + Math.cos(a) * h * 1.2, Y = y + Math.sin(a) * h * 1.2; boulder(S, 'brook', X, Y, .12 + .3 * rnd() ** 2, rnd() * 6.3, Math.floor(rnd() * 3)); }
  // sedge on the bog and the banks, dwarf shrubs on the drier heath, tuckamore, and firs further from the wind
  const worn = (x, y) => S.phase === 'complete' ? Math.max(0, 1 - toLine(PATHS[0], x, y) / 2.2, ...PATHS.slice(1).map(p => 1 - toLine(p, x, y) / 1.4)) : 0;
  for (let i = 0; i < 5200; i++) { const x = -100 + rnd() * 160, y = -110 + rnd() * 215, z = ground(x, y); if (z < -3.35 || z > -.55 && rnd() < .72 || near(x, y, .5) || worn(x, y) > .1 || toLine(brook, x, y) < 1.8) continue; if (noise(x / 9, y / 9, 3) < -.05) continue; tuft(S, 'bog', x, y, z, .7 + rnd() * .7, rnd() * 6.3); }
  for (let i = 0; i < 1500; i++) { const x = -60 + rnd() * 190, y = -130 + rnd() * 270, z = ground(x, y); if (z < -1.6 || near(x, y, .4) || worn(x, y) > .05 || noise(x / 7, y / 7, 8) < .08) continue; const red = noise(x / 5, y / 5, 21) > .25; S.put('land', red ? 'bilberry' : 'crowberry', 'heath', berries(150), { x, y, z: z - .01, rot: rnd() * 6.3, s: .8 + rnd() * 1.1 }, berries(16), 18); }
  for (let i = 0; i < 520; i++) { const x = -110 + rnd() * 260, y = -190 + rnd() * 400, z = ground(x, y), d = Math.max(x - 34, -y - 84, y - 96); if (z < -2.6 || near(x, y, 6) || toLine(brook, x, y) < 4 || d < 0 && rnd() < .93 || noise(x / 17, y / 17, 4) < .02) continue; shrub(S, 'woods', x, y, .7 + rnd() * 1.1, rnd() * 6.3); }
  const old = S.phase === 'after'; // today the point is open; about 1000 the climate was kinder and wood stood nearer
  for (let i = 0; i < (old ? 500 : 5200); i++) { const a = rnd() * 6.283, r = 55 + 520 * rnd() ** 1.2, x = Math.cos(a) * r + 20, y = Math.sin(a) * r - 20, z = ground(x, y); if (z < -1.5 || near(x, y, 12) || toLine(brook, x, y) < 5 || x < 30 && y > -78 || noise(x / 34, y / 34, 6) < .02 - r / 2600) continue; const H = (1.6 + 4.2 * rnd()) * (old ? .5 : 1) * mix(.7, 1.25, clamp((r - 60) / 200)); tree(S, 'woods', x, y, H, rnd() * 6.3); if (r < 170) S.post(x, y, .16, z - 1, z + 3); }
  S.nav.terrain = { xs, ys, h: land.h };
}
// Trodden ways of the camp: shore to the halls, along the terrace, to the brook and the furnace.
export const PATHS = [[[4, 86], [-14, 62], [-14, 50], [-6, 48], [0, 34], [5, 24], [2.6, 12], [1.6, -3], [4, -12], [-2, -26], [-2, -40], [-5, -56], [-14, -64]], [[-72, 60], [-52, 52], [-32, 44], [-12, 40], [0, 34]], [[2, 2], [-14, -10], [-24, -26], [-36, -40], [-48, -42]], [[-56, -42], [-66, -44], [-76, -45]]];
