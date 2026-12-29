// The land of Petra: the floor of the canyon and the valley, the cliffs along it and the mountains behind.
// Where the cliffs stand follows lines.json (OpenStreetMap); how high they are, Copernicus DEM (terrain.py). A 30 m grid knows
// nothing of ledges, bulges and gullies: their shapes are ours.
import { readFileSync } from 'node:fs';
import { Geo, random } from '../lib.mjs';
import { noise } from '../teotihuacan/hand.mjs';

const read = f => JSON.parse(readFileSync(new URL(f, import.meta.url)));
export const lines = read('./lines.json');
const land = read('./terrain.json'), { xs, ys } = land, clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), mix = (a, b, t) => a + (b - a) * t;
export const ease = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const cell = (a, v) => { let lo = 0, hi = a.length - 2; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (a[m] <= v) lo = m; else hi = m - 1; } return [lo, clamp((v - a[lo]) / (a[lo + 1] - a[lo]))]; };
const pick = (h, x, y) => { const [i, u] = cell(xs, x), [j, v] = cell(ys, y); return mix(mix(h[j][i], h[j][i + 1], u), mix(h[j + 1][i], h[j + 1][i + 1], u), v); };
export const inside = (p, x, y) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > y) !== (p[j][1] > y) && x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; };
const toLine = (p, x, y, shut) => { let d = 1e9; for (let i = 0, n = p.length - (shut ? 0 : 1); i < n; i++) { const a = p[i], b = p[(i + 1) % p.length], ux = b[0] - a[0], uy = b[1] - a[1], t = clamp(((x - a[0]) * ux + (y - a[1]) * uy) / (ux * ux + uy * uy)); d = Math.min(d, Math.hypot(x - a[0] - ux * t, y - a[1] - uy * t)); } return d; };

// The two blocks of mountain. Their far sides, where we have no cliff, slope into the measured land.
const farS = [[-640, -60], [-600, -420], [470, -420], [470, 14]], farN = [[-60, 930], [470, 930], [470, 28]];
export const south = [...lines.south, ...farS], north = [...lines.north, ...farN];
const open = [[lines.south.at(-1), ...farS.slice(0, 3)], [lines.north.at(-1), ...farN.slice(0, 2)]];

export const ground = (x, y) => pick(land.h, x, y);

// Level places for buildings: { at: [x, y], half: [a, b], rot, z, fall }.
export function level(pads) {
  for (let j = 0; j < ys.length; j++) for (let i = 0; i < xs.length; i++) for (const p of pads) {
    const dx = xs[i] - p.at[0], dy = ys[j] - p.at[1]; if (Math.abs(dx) > 160 || Math.abs(dy) > 160) continue; const c = Math.cos(p.rot || 0), s = Math.sin(p.rot || 0), u = Math.abs(dx * c + dy * s) - p.half[0], v = Math.abs(-dx * s + dy * c) - p.half[1], d = Math.hypot(Math.max(u, 0), Math.max(v, 0));
    land.h[j][i] = mix(p.z, land.h[j][i], ease(0, p.fall || 14, d));
  }
}

// The tops: the DEM blurs a cliff edge over 30 m, so each spot takes the highest ground round it.
let high = null;
function tops() {
  if (high) return high; const n = 4, H = land.top.map(r => [...r]); for (let j = 0; j < ys.length; j++) for (let i = 0; i < xs.length; i++) { if (xs[i] < -760 || xs[i] > 470 || ys[j] < -420 || ys[j] > 960) continue; let m = -1e9; for (let b = -n; b <= n; b++) for (let a = -n; a <= n; a++) { const h = land.top[j + b]?.[i + a]; if (h > m && Math.abs(xs[i + a] - xs[i]) < 30 && Math.abs(ys[j + b] - ys[j]) < 30) m = h; } H[j][i] = m; }
  high = H.map((r, j) => r.map((v, i) => { let s = 0, k = 0; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { const h = H[j + b]?.[i + a]; if (h !== undefined) { s += h; k++; } } return s / k; })); return high;
}
// Steep land outside the two blocks is the same rock with the same domes, so that no straight edge shows from above. Weight 0 in and near the city.
const lay = (x, y) => { const e = 9, a = (ground(x + e, y) - ground(x - e, y)) / (2 * e), b = (ground(x, y + e) - ground(x, y - e)) / (2 * e), off = Math.hypot(Math.max(-1200 - x, x + 300, 0), Math.max(300 - y, y - 1000, 0)); return ease(.2, .42, Math.hypot(a, b)) * ease(10, 70, off) * (1 - Math.max(ease(1040, 1118, Math.abs(x)), ease(1040, 1118, Math.abs(y)))); };
const domes = (x, y) => Math.abs(noise(x / 23, y / 23, 3.3)) * 13 + Math.abs(noise(x / 9, y / 9, 8.1)) * 4.5;
export const rough = (x, y) => { const w = lay(x, y); return w > 0 ? ground(x, y) + w * (domes(x, y) - 1.5) : ground(x, y); };
// Where tombs stand in rows above each other, the rock must be higher than the highest row. The measured grid blurs these cliffs away.
const RIDGES = [['south', [-190, 110], [-350, 118], 43], ['south', [-336, 150], [-402, 218], 33], ['north', [-192, 154], [-222, 246], 33], ['north', [-300, 372], [-286, 608], 21]].map(([name, a, b, h]) => {
  const L = lines[name], near = ([x, y]) => L.reduce((m, p, i) => Math.hypot(p[0] - x, p[1] - y) < Math.hypot(L[m][0] - x, L[m][1] - y) ? i : m, 0), [i, j] = [near(a), near(b)].sort((p, q) => p - q); return { p: L.slice(i, j + 1), h }; });
function bearing(x, y, dome, v) { for (const { p, h } of RIDGES) { const d = toLine(p, x, y); if (d > 120) continue; let g = 0, k = 1e9; for (const [X, Y] of p) { const l = Math.hypot(X - x, Y - y); if (l < k) { k = l; g = ground(X, Y); } } v = Math.max(v, mix(v, g + h + dome * .35, 1 - ease(48, 120, d))); } return v; }
export function crown(x, y) { // the mountain top, with the round domes that wind and rain cut from this sandstone
  const gate = Math.hypot(x - 48, y - 4), t = Math.min(pick(tops(), x, y), 44 + Math.max(0, gate - 42) * 1.1), dome = Math.abs(noise(x / 23, y / 23, 3.3)) * 13 + Math.abs(noise(x / 9, y / 9, 8.1)) * 4.5 - 7, edge = Math.min(...open.map(l => toLine(l, x, y))); return bearing(x, y, dome, mix(rough(x, y), t + dome, ease(4, 110, edge)));
}

// Walk along a line in even steps: [x, y, along, into the rock x, y].
export function pace(line, side, step) {
  const out = [], d = [0]; for (let i = 1; i < line.length; i++) d.push(d[i - 1] + Math.hypot(line[i][0] - line[i - 1][0], line[i][1] - line[i - 1][1]));
  const L = d.at(-1), n = Math.round(L / step), at = s => { let i = 0; while (i < d.length - 2 && d[i + 1] <= s) i++; const t = (s - d[i]) / (d[i + 1] - d[i]); return [mix(line[i][0], line[i + 1][0], t), mix(line[i][1], line[i + 1][1], t)]; };
  const smooth = s => { let x = 0, y = 0, k = 0; for (let q = -2; q <= 2; q++) { const w = 3 - Math.abs(q), p = at(clamp(s + q * 1.3, 0, L)); x += p[0] * w; y += p[1] * w; k += w; } return [x / k, y / k]; };
  for (let i = 0; i <= n; i++) { const s = L * i / n, p = smooth(s), a = smooth(Math.max(0, s - 1)), b = smooth(Math.min(L, s + 1)), l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; out.push([p[0], p[1], s, -(b[1] - a[1]) / l * side, (b[0] - a[0]) / l * side]); }
  return out;
}

// How far the face of the rock lies behind (+) or before (-) its line, at height z above the ground.
export function face(x, y, z, tight) {
  const a = .14 + .86 * ease(.8, 6, z), bed = noise(x / 31, y / 31, 1.7) * 2.4, layer = z / 2.6 + bed, saw = layer - Math.floor(layer);
  const big = 2.1 * noise(x / 14, y / 14, z / 9), flute = 1.5 * (1 - 2 * Math.abs(noise(x / 5.2, y / 5.2, z / 21 + 4))), small = .42 * noise(x / 1.9, y / 1.9, z / 1.3) + .15 * noise(x / .7, y / .7, z / .55);
  const ledge = .34 * ease(.55, 1, saw) - .16; // soft beds weather back under the hard ones
  const lean = tight ? -1.7 * ease(2.5, 13, z) * (.55 + noise(x / 18, y / 18, 9.2)) : 0; // in the canyon the walls close in overhead
  return a * (big * (tight ? .5 : 1) + flute * (tight ? .6 : 1) + ledge) + small * (.35 + .65 * a) + lean + z * .035;
}

// One cliff. cuts: { from, to, z, o } along the line where people cut the rock flat; hole: a test that leaves out what a building fills.
export function cliff(S, el, line, side, { step = 1.3, rows = 34, tight = () => false, cuts = [], hole = null, low = 9 } = {}) {
  const P = pace(line, side, step), n = P.length, T = P.map(([x, y, s, nx, ny]) => { const g = ground(x, y); return Math.max(low * ease(0, 80, P.at(-1)[2] - s) + .4, Math.min(118, Math.max(crown(x + nx * 9, y + ny * 9), crown(x + nx * 18, y + ny * 18)) - g)); });
  const H = T.map((_, i) => { let s = 0, k = 0; for (let q = -3; q <= 3; q++) { const v = T[clamp(i + q, 0, n - 1)]; s += v; k++; } return s / k; }), g = S.mesh(el, 'cliff'), grid = [];
  // The way into the rock at each step, turned gradually round the corners. Round a spur these ways meet the other flank: `room` is half the rock
  // in between, and neither the weathering nor the top goes past it, or the two flanks would cross and stick out of each other.
  const way = P.map((_, i) => { let a = 0, b = 0; for (let q = -6; q <= 6; q++) { const p = P[clamp(i + q, 0, n - 1)], w = 7 - Math.abs(q); a += p[3] * w; b += p[4] * w; } const l = Math.hypot(a, b) || 1; return [a / l, b / l]; });
  const thick = P.map(([x, y], i) => { let t = 99; const [u, v] = way[i]; for (let k = Math.max(0, i - 90); k < Math.min(n - 1, i + 90); k++) { if (Math.abs(k - i) < 2) continue; const ax = P[k][0] - x, ay = P[k][1] - y, bx = P[k + 1][0] - P[k][0], by = P[k + 1][1] - P[k][1], D = u * by - v * bx; if (Math.abs(D) < 1e-6) continue; const h = (ax * by - ay * bx) / D, m = (ax * v - ay * u) / D; if (h > .3 && m >= 0 && m <= 1 && h < t) t = h; } return t / 2; });
  const room = thick.map((_, i) => { let k = 99; for (let q = -3; q <= 3; q++) k = Math.min(k, thick[clamp(i + q, 0, n - 1)] + Math.abs(q) * .9); return Math.max(.4, k); });
  for (let i = 0; i < n; i++) {
    const [x, y, s] = P[i], [nx, ny] = way[i], z0 = ground(x, y), col = [], near = tight(x, y);
    for (let j = 0; j <= rows; j++) {
      const z = H[i] * (j / rows) ** 1.45 * (1 + .02 * noise(x / 3, y / 3, j)) - (j ? 0 : 1.2); let o = face(x, y, z0 + z, near); o = mix(o, 3 + o, ease(.86, 1, j / rows)); // the rim is worn round
      for (const c of cuts) { const w = ease(c.from - 1.4, c.from, s) * (1 - ease(c.to, c.to + 1.4, s)) * (1 - ease(c.z, c.z + 1.6, z)); o = mix(o, c.o ?? .1, w); }
      if (o > 0) o = room[i] * Math.tanh(o / room[i]);
      col.push([x + nx * o, y + ny * o, z0 + z]);
    }
    const rim = (col.at(-1)[0] - x) * nx + (col.at(-1)[1] - y) * ny; for (const [q0, d] of [[5, .5], [11, .2], [21, -.4], [38, -2.5]]) { const q = Math.min(Math.max(q0, rim + 1.5 + q0 * .4), Math.max(room[i], rim + .1 + q0 * .01)), X = x + nx * q, Y = y + ny * q; col.push([X, Y, mix(z0 + H[i], crown(X, Y), Math.min(1, q / 11)) + (q < q0 ? Math.min(d, 0) - q0 * .01 : d)]); } // the last one runs under the coarse rock behind, so that no sky shows between them
    grid.push(col);
  }
  const m = rows + 5, k = g.p.length / 3, sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const a = sub(grid[Math.min(n - 1, i + 1)][j], grid[Math.max(0, i - 1)][j]), b = sub(grid[i][Math.min(m - 1, j + 1)], grid[i][Math.max(0, j - 1)]), N = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]].map(v => v * -side * -1), l = Math.hypot(...N) || 1; g.vert(...grid[i][j], N[0] / l, N[1] / l, N[2] / l); }
  for (let i = 0; i + 1 < n; i++) for (let j = 0; j + 1 < m; j++) { if (hole && hole(grid[i][j], grid[i + 1][j + 1], P[i][2])) continue; const a = k + i * m + j, b = a + m, c = b + 1, d = a + 1; // On top the ways do cross. Faces that lie upside down there are left out: the other flank covers them.
    const out = [-P[i][3] * .35, -P[i][4] * .35, 1], v = [grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]], shows = (p, q, r) => { const u = sub(q, p), w = sub(r, p); return (u[1] * w[2] - u[2] * w[1]) * out[0] + (u[2] * w[0] - u[0] * w[2]) * out[1] + (u[0] * w[1] - u[1] * w[0]) * out[2] > 0; }, T = side > 0 ? [[0, 1, 2], [0, 2, 3]] : [[1, 0, 3], [1, 3, 2]];
    for (const t of T) if (j < rows || shows(...t.map(q => v[q]))) g.i.push(...t.map(q => [a, b, c, d][q])); }
  const B = pace(line, side, 3.2); for (let i = 0; i + 1 < B.length; i++) { const [x, y, , nx, ny] = B[i], [X, Y, , mx, my] = B[i + 1], z = ground(x, y); if (hole && hole([x, y, z], [X, Y, z], B[i][2])) continue; (S.nav.bars ||= []).push({ l: [x + nx * .75, y + ny * .75, X + mx * .75, Y + my * .75, .75], z: z - 3, h: z + 30 }); }
  return { P, H, grid };
}

// The mountains outside the walk. The measured grid rounds them off; this sandstone breaks into sheer steps, so they are cut into
// steps again. Their mass is measured, each single step is ours.
// The coarse land is drawn as flat triangles; this is their height. The fine squares meet it at their edge, so that no sky shows between.
const flat = (x, y) => { const [i, u] = cell(xs, x), [j, v] = cell(ys, y), [a, b, c, d] = [land.h[j][i], land.h[j][i + 1], land.h[j + 1][i + 1], land.h[j + 1][i]]; return (i + j) % 2 ? (u > v ? a + (b - a) * u + (c - b) * v : a + (c - d) * u + (d - a) * v) : (u + v < 1 ? a + (b - a) * u + (d - a) * v : c + (d - c) * (1 - u) + (b - c) * (1 - v)); };
export function mesa(x, y) {
  const rim = ease(0, 260, Math.min(x + 2700, 1000 - x, y + 1000, 2400 - y)), h = mix(flat(x, y) + .3, ground(x, y), rim), far = Math.max(ease(1120, 1230, Math.abs(x)), ease(1120, 1230, Math.abs(y))) * ease(-46, -30, h) * rim; if (far <= 0) return h; // no step where the fine squares end
  const n = noise(x / 210, y / 210, 5.5) * 34 + noise(x / 60, y / 60, 2.5) * 15, step = 58, q = (h + n) / step, i = Math.floor(q), t = q - i, cut = (i + .16 * t + .84 * ease(.50, .72, t)) * step - n;
  return mix(h, cut + 9 * Math.abs(noise(x / 33, y / 33, 7.7)) + 3 * noise(x / 13, y / 13, 1.1), far);
}
// Stones that fell from the walls, and pebbles.
function rubble(S) {
  const rnd = random(404), stone = k => () => { const g = new Geo(), q = random(50 + k), a = q() * 9; g.sheet(9, 6, (u, v) => { const b = u * 6.2832, c = (v - .5) * Math.PI, x = Math.cos(b) * Math.cos(c), y = Math.sin(b) * Math.cos(c), z = Math.sin(c), r = .5 + .22 * noise(x * 1.7 + a, y * 1.7, z * 1.7); return [x * r * 1.25, y * r, Math.max(-.22, z * r * .75)]; }, true); return g; };
  for (const [name, side] of [['south', 1], ['north', -1]]) for (const [x, y, , nx, ny] of pace(lines[name], side, 1.7)) { if (x > -150 && rnd() > .22) continue; if (rnd() < .45) continue; if (Math.hypot(x + 10, y + 8) < 24 || Math.hypot(x + 443, y - 290) < 62) continue; const o = x > -150 ? .25 : .3 + rnd() ** 2 * 7, X = x - nx * o, Y = y - ny * o, s = x > -150 ? .25 + rnd() * .25 : .3 + 1.5 * rnd() ** 3; S.put('land', 'cliff', 'stone' + Math.floor(rnd() * 4), stone(Math.floor(rnd() * 4)), { x: X, y: Y, z: ground(X, Y) + s * .1, rot: rnd() * 6.3, s }, () => new Geo().box(-.5, .5, -.4, .4, -.2, .35), 60); }
  const P = lines.path; for (let i = 1; i < P.length; i++) { const L = Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); if (P[i][0] > -170) continue; for (let s = 0; s < L; s += 1.1) { const t = s / L, a = (rnd() - .5) * 46, x = P[i - 1][0] + (P[i][0] - P[i - 1][0]) * t + a * .8, y = P[i - 1][1] + (P[i][1] - P[i - 1][1]) * t + (rnd() - .5) * 40; if (inside(south, x, y) || inside(north, x, y)) continue; S.put('land', 'cliff', 'pebble', stone(2), { x, y, z: ground(x, y) + .01, rot: rnd() * 6.3, s: .07 + .22 * rnd() ** 3 }, null, 45); } }
}

// Everything that is not a cliff: the ground to walk on and the mountains, in the squares of terrain.json.
export function country(S, ruin) {
  const nx = xs.length, ny = ys.length, core = (x, y) => x > -760 && x < 470 && y > -420 && y < 960, where = ys.map(y => xs.map(x => { if (!core(x, y)) return [0, 99]; const s = inside(south, x, y), n = inside(north, x, y); return [s || n ? 1 : 0, Math.min(toLine(lines.south, x, y), toLine(lines.north, x, y))]; }));
  const floor = new Geo(), rock = new Geo(), F = new Map(), R = new Map(), E = new Map();
  const slope = (f, x, y, e) => { const a = (f(x + e, y) - f(x - e, y)) / (2 * e), b = (f(x, y + e) - f(x, y - e)) / (2 * e), l = Math.hypot(a, b, 1); return [-a / l, -b / l, 1 / l]; }, soft = (n, x, y) => { const k = .45 + .55 * ease(0, 400, Math.min(x + 2700, 1000 - x, y + 1000, 2400 - y)), l = Math.hypot(n[0] * k, n[1] * k, n[2]); return [n[0] * k / l, n[1] * k / l, n[2] / l]; }; // far off, where one square is hundreds of metres wide, a steep corner would darken all of it
  const put = (M, g, f, i, j, dz) => { const k = j * nx + i; if (!M.has(k)) M.set(k, g.vert(xs[i], ys[j], f(xs[i], ys[j]) + dz, ...soft(slope(f, xs[i], ys[j], 5), xs[i], ys[j]))); return M.get(k); };
  const box = [-2700, 1000, -1000, 2400], wide = (x, y) => x > box[0] && x < box[1] && y > box[2] && y < box[3] && (Math.abs(x) > 1118 || Math.abs(y) > 1118) && ground(x, y) > -50;
  { const st = 16, W = Math.round((box[1] - box[0]) / st), D = Math.round((box[3] - box[2]) / st), V = new Map(), v = (i, j) => { const k = j * (W + 1) + i; if (!V.has(k)) { const x = box[0] + i * st, y = box[2] + j * st; V.set(k, rock.vert(x, y, mesa(x, y) - .3, ...soft(slope(mesa, x, y, 9), x, y))); } return V.get(k); }; for (let j = 0; j < D; j++) for (let i = 0; i < W; i++) { const x = box[0] + i * st, y = box[2] + j * st; if (![[0, 0], [1, 0], [0, 1], [1, 1]].some(([a, b]) => wide(x + a * st, y + b * st))) continue; const a = v(i, j), b = v(i + 1, j), c = v(i + 1, j + 1), d = v(i, j + 1); (i + j) % 2 ? rock.i.push(a, b, c, a, c, d) : rock.i.push(a, b, d, b, c, d); } }
  for (let j = 0; j + 1 < ny; j++) for (let i = 0; i + 1 < nx; i++) {
    const Q = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]]; if (Q.every(([a, b]) => wide(xs[a], ys[b]))) continue; const w = Q.map(([a, b]) => where[b][a]), out = w.some(q => !q[0] || q[1] < 9), deep = w.every(q => q[0] && q[1] > 14), steep = out && !w.some(q => q[1] < 9) && lay((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2) > .45;
    if (out) { const [a, b, c, d] = Q.map(([a, b]) => put(steep ? E : F, steep ? rock : floor, rough, a, b, 0)); (i + j) % 2 ? (steep ? rock : floor).i.push(a, b, c, a, c, d) : (steep ? rock : floor).i.push(a, b, d, b, c, d); }
    if (deep) { const [a, b, c, d] = Q.map(([a, b]) => put(R, rock, crown, a, b, 0)); (i + j) % 2 ? rock.i.push(a, b, c, a, c, d) : rock.i.push(a, b, d, b, c, d); }
  }
  rubble(S); S.mesh('land', 'ground').add(floor); S.mesh('land', 'cliff').add(rock);
  S.nav.terrain = { xs, ys, h: land.h.map(r => r.map(v => Math.round(v * 100) / 100)) };
}
