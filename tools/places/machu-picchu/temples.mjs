// The fine buildings and the worked rocks: the Sacred Plaza, the Intihuatana, the tower over its cave, the royal house, the Condor, the row of
// fountains, the gate and the watch house. Where they stand is mapped; what is measured and what is guessed is said in place.json.
import { Geo, random } from '../lib.mjs';
import { clamp, ease, ground, land, mix, noise, plan } from './land.mjs';
import { COURSE, COURSEFAR, bars, carpentry, fitted, outward, roof, wall } from './masonry.mjs';
import { byNumber, frame, goods, house, stop } from './houses.mjs';

const f = (t, p) => Math.sign(t) * Math.abs(t) ** p;
// A granite boulder: a rounded block, split along flat faces here and there. l, w, h are its full sizes; its foot is at z = -.15 h.
export function boulder(l, w, h, seed, { nu = 26, nv = 14, flat = 0, lean = 0 } = {}) {
  const s = seed * 2.71, q = random(seed), cutsAt = Array.from({ length: 5 }, () => { const a = q() * 6.283, b = q() * 1.2 - .1, k = .68 + .2 * q(); return [Math.cos(a) * Math.cos(b), Math.sin(a) * Math.cos(b), Math.sin(b), k]; });
  const at = (u, v) => { const a = u * Math.PI * 2, b = (v - .5) * Math.PI; let x = f(Math.cos(a), .75) * f(Math.cos(b), .6), y = f(Math.sin(a), .75) * f(Math.cos(b), .6), z = f(Math.sin(b), .75); const r = 1 + .13 * noise(x * 1.3 + s, y * 1.3, z * 1.3) + .05 * noise(x * 3.1 + s, y * 3.1, z * 3.1) + .02 * noise(x * 7 + s, y * 7, z * 7); x *= r; y *= r; z *= r; for (const [p, m, n, k] of cutsAt) { const d = x * p + y * m + z * n - k; if (d > 0) { x -= p * d * .85; y -= m * d * .85; z -= n * d * .85; } } if (flat && z > flat) z = flat + (z - flat) * .12; return [x * l / 2 + lean * z * h / 2, y * w / 2, (z + .7) * h / 1.7]; };
  return new Geo().sheet(nu, nv, at, true);
}
// A block with soft edges between two corners, a little uneven, as a mason leaves granite.
export function block(x0, x1, y0, y1, z0, z1, seed = 1, k = .012) { const g = new Geo(), c = [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], h = [(x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2], r = .16; g.sheet(24, 12, (u, v) => { const a = u * Math.PI * 2, b = (v - .5) * Math.PI, X = f(Math.cos(a), r) * f(Math.cos(b), r), Y = f(Math.sin(a), r) * f(Math.cos(b), r), Z = f(Math.sin(b), r); return [c[0] + X * h[0] + k * noise(X * 3 + seed, Y * 3, Z * 3), c[1] + Y * h[1] + k * noise(X * 3, Y * 3 + seed, Z * 3), c[2] + Z * h[2] + k * noise(X * 3, Y * 3, Z * 3 + seed)]; }, true); return g; }
const place = (S, el, mat, g, F, z = 0, rot = 0) => S.mesh(el, mat).add(g, { x: F.x, y: F.y, z: F.z + z, rot: F.rot + rot });
const floorOf = (a, b, z = .04, n = 6) => new Geo().sheet(n, n, (u, v) => [(u * 2 - 1) * a, (v * 2 - 1) * b, z]);


// ---------- the Sacred Plaza ----------
export const PLAZA = land.squares.sacred;
function principal(S) { // three walls, open towards the plaza; it had no roof when it was found, and perhaps never had one
  const el = 'principal', ruin = S.phase === 'after', F = { x: 12.6, y: 12.6, z: PLAZA, rot: .5327 }, a = 5.45, d0 = -4.6, d1 = 2.6, H = 3.75, t = 1.05, g = new Geo(), big = new Geo(), o = { thick: t, rough: .012, batter: .045, inner: .04, step: .7, rise: .55 }, n = (L, k, z = 2.05) => Array.from({ length: k }, (_, i) => ({ u: L * (i + .5) / k, w: .62, t: .52, z0: z, z1: z + .72, deep: .36 }));
  const sink = u => H - (ruin ? .34 * ease(.45, 1, u / (2 * a)) : 0); g.add(wall({ ...o, A: [a, d1], B: [-a, d1], z0: .9, ztop: u => ruin ? sink(2 * a - u) : H, holes: n(2 * a - 2.2, 7).map(h => ({ ...h, u: h.u + 1.1 })), seed: 5 }));
  g.add(wall({ ...o, A: [a, d0], B: [a, d1], z0: .9, ztop: () => sink(2 * a), holes: n(5.0, 5).map(h => ({ ...h, u: h.u + 1.0 })), ends: true, seed: 6 })); g.add(wall({ ...o, A: [-a, d1], B: [-a, d0], z0: .9, ztop: () => H, holes: n(5.0, 5).map(h => ({ ...h, u: h.u + 1.2 })), ends: true, seed: 7 }));
  // the lowest course: single stones, some longer than three and a half metres
  let k = 1; for (const [p, q] of [[-a, -a + 3.75], [-a + 3.75, a - 3.7], [a - 3.7, a]]) big.add(block(p, q - .015, d1 - t - .06, d1 + .03, -.35, .93, k++, .02)); for (const s of [-1, 1]) for (const [p, q] of [[d0 - .04, d0 + 3.3], [d0 + 3.3, d1 - t]]) { const x0 = s > 0 ? a - t - .05 : -a - .03; big.add(block(x0, x0 + t + .08, p, q - .015, -.35, .93, k++, .02)); }
  place(S, el, 'ashlar', g, F); place(S, el, 'granite', big, F); place(S, el, 'granite', block(-2.13, 2.13, d1 - t - 1.45, d1 - t - .1, -.3, 1.55, 40, .03), F); for (const s of [-1, 1]) place(S, el, 'granite', block(s * 3.4 - .8, s * 3.4 + .8, d1 - t - 1.0, d1 - t - .1, -.3, .62, 41 + s, .02), F); place(S, el, 'sand', floorOf(a - .5, 3.1, .05), { ...F, x: F.x + Math.sin(F.rot) * 1.0, y: F.y - Math.cos(F.rot) * 1.0 });
  const W = (u, v) => [F.x + u * Math.cos(F.rot) - v * Math.sin(F.rot), F.y + u * Math.sin(F.rot) + v * Math.cos(F.rot)]; stop(S, W(a, d1), W(-a, d1), [], PLAZA, H, t); stop(S, W(a, d0), W(a, d1), [], PLAZA, H, t); stop(S, W(-a, d1), W(-a, d0), [], PLAZA, H, t); const p = W(-2.13, d1 - t - .8), r = W(2.13, d1 - t - .8); S.nav.bars.push({ l: [...p, ...r, .7], z: PLAZA - 1, h: PLAZA + 1.5 });
}
export const WINDOWS = { ...frame(byNumber.get(79)), z: PLAZA };
function threeWindows(S) { // open towards the plaza, with a pillar in the middle; three great windows and two blind ones look out over the main square
  const el = 'windows', ruin = S.phase === 'after', F = WINDOWS, a = F.long / 2, b = F.wide / 2, H = 3.3, t = .95, up = 2.7, K = carpentry(F.wide, H, up, .05), g = new Geo(), o = { thick: t, rough: .012, batter: .05, step: .6, rise: .5 }; // v = +b looks north-east? the side that looks away from the plaza is found below
  const out = Math.hypot(F.at(0, b)[0] - 18, F.at(0, b)[1] - 3) > Math.hypot(F.at(0, -b)[0] - 18, F.at(0, -b)[1] - 3) ? 1 : -1, V = v => v * out, line = (p, q) => out > 0 ? [p, q] : [q, p], holes = [-3.7, -1.85, 0, 1.85, 3.7].map((x, i) => ({ u: a + x, w: 1.16, t: .98, z0: .95, z1: 2.42, ...(i % 4 === 0 ? { deep: .42 } : {}) }));
  { const [A, B] = line([a, V(b)], [-a, V(b)]); g.add(wall({ ...o, A, B, ztop: u => H - (ruin ? .5 + .3 * noise(u / 2, 3, 1) : 0), holes, seed: 21 })); stop(S, F.at(...A), F.at(...B), [], F.z, H, t); }
  for (const s of [-1, 1]) { const [A, B] = line([s * a, V(s > 0 ? -b : b)], [s * a, V(s > 0 ? b : -b)]), gab = u => K.wall(Math.abs(u - b)); g.add(wall({ ...o, A, B, ztop: ruin ? u => Math.min(gab(u), H - .3) : gab, holes: [{ u: b, w: .6, t: .5, z0: 1.3, z1: 1.95, deep: .35 }], ends: true, seed: 24 + s })); stop(S, F.at(...A), F.at(...B), [], F.z, H, t); }
  place(S, el, 'ashlar', g, F); const pillar = F.at(0, V(-K.rest + .2)); S.mesh(el, 'granite').add(block(-.33, .33, -.33, .33, -.3, 1.95, 30, .015), { x: pillar[0], y: pillar[1], z: F.z, rot: F.rot }); S.post(...pillar, .36, F.z - 1, F.z + 2.4);
  if (!ruin) { const v = V(-K.rest + .2); place(S, el, 'timber', new Geo().box(-.14, .14, v - .13, v + .13, 1.98, H - .30).add(bars([[[[-a + t - .25, v, H - .15], [a - t + .25, v, H - .15]], .145, 14]], true)), F); roof(S, el, F, { high: H, up, seed: 6, thick: t, batter: .05, pegs: false }); }
  place(S, el, 'sand', floorOf(a - .4, b - .4), F); { const [x, y] = F.at(0, V(-b - 1.2)); S.mesh(el, 'granite').add(block(-.55, .55, -.12, .12, -.2, 1.25, 33, .02), { x, y, z: F.z, rot: F.rot }); S.post(x, y, .5, F.z - 1, F.z + 1.2); } // the cut stone that stands before it
}
function chamber(S) { const h = byNumber.get(77); const F = house(S, h, { el: 'chamber', stone: 'ashlar', high: 2.7, up: 2.2, doors: [[0, h.long * .72]], thick: .85, plain: true }); const [x, y] = F.at(-1.4, F.b - 1.25); S.mesh('chamber', 'granite').add(block(-2.6, 2.6, -.42, .42, -.2, .52, 50, .02), { x, y, z: F.z, rot: F.rot }); }

// ---------- the Intihuatana ----------
export const INTI = [-20, 69];
function intihuatana(S) {
  const el = 'intihuatana', z = ground(...INTI), at = { x: INTI[0], y: INTI[1], z, rot: .35 }, g = new Geo(), prow = (P, z0, z1, seed) => { // a low mass of bedrock with cut sides
    const n = 40, ring = u => { const m = P.length, k = u * m, i = Math.floor(k) % m, t = k - Math.floor(k), a = P[i], b = P[(i + 1) % m]; return [mix(a[0], b[0], t), mix(a[1], b[1], t)]; }; g.sheet(n, 5, (u, v) => { const [x, y] = ring(u % 1), s = 1 - .05 * v - (v > .9 ? .015 : 0); return [x * s, y * s, mix(z0, z1, Math.min(1, v * 1.04)) + .02 * noise(x * 2, y * 2, seed)]; }, true); g.sheet(n, 3, (u, v) => { const [x, y] = ring(u % 1), s = .95 * (1 - v); return [x * s, y * s, z1 + .025 * noise(x * s * 1.6, y * s * 1.6, seed + 1) + (1 - v) * -.015]; }, true); };
  prow([[-2.9, -1.3], [-1.2, -2.2], [1.5, -1.9], [2.7, -.4], [2.1, 1.3], [.4, 1.7], [-1.9, 1.9], [-3.1, .5]], -.8, .38, 1); prow([[-1.2, -1.45], [1.35, -1.6], [2.1, -.3], [1.55, .95], [-.2, 1.2], [-1.5, .5]], .2, .74, 2); prow([[-2.6, .1], [-1.35, -.4], [-1.05, .9], [-2.2, 1.3]], .2, .58, 4); prow([[-.75, -1.05], [.95, -1.15], [1.3, .05], [.7, .6], [-.6, .55]], .6, 1.0, 3);
  { const P = [[-.27, -.24], [.25, -.27], [.28, .19], [-.23, .23]], T = [[-.17, -.16], [.19, -.17], [.20, .13], [-.15, .16]], m = 6; for (let i = 0; i < 4; i++) { const a = P[i], b = P[(i + 1) % 4], c = T[(i + 1) % 4], d = T[i]; g.quad([...a, 0.93], [...b, 0.93], [c[0], c[1], 2.02 + c[0] * .12], [d[0], d[1], 2.02 + d[0] * .12]); } g.quad(...T.map(([x, y]) => [x, y, 2.02 + x * .12])); }
  S.mesh(el, 'livingrock').add(g, at); S.post(...INTI, 1.7, z - 1, z + 1.6); // the room beside it, open to the rock, and the low wall round the top
  const w = [[-29.6, 60], [-26, 57.4], [-15.4, 58.6], [-11.6, 66]]; for (let i = 0; i + 1 < w.length; i++) { const [A, B] = [w[i], w[i + 1]], zz = Math.min(ground(...A), ground(...B)) - .3; S.mesh(el, 'ashlar').add(wall({ A, B, ztop: () => 1.15, thick: .55, ends: true, rough: .02, seed: 60 + i }), { z: zz }); stop(S, A, B, [], zz, 1.2, .55); }
}

// ---------- the Sacred Rock ----------
function sacredRock(S) {
  const h = byNumber.get(31), F = frame(h), el = 'sacredrock', g = new Geo(), prof = u => 2.05 + .95 * Math.exp(-(((u - .60) / .13) ** 2)) + .55 * Math.exp(-(((u - .30) / .12) ** 2)) + .25 * Math.exp(-(((u - .85) / .07) ** 2)) - 1.3 * Math.max(0, Math.abs(u - .5) - .36) / .14 + .12 * noise(u * 9, 1, 1); // its upper edge answers the mountain behind it
  const L = 7.6, face = s => (u, v) => { const x = (u - .5) * L, z = -.3 + v * (prof(u) + .3), e = Math.min(1, (1 - v) * 5, Math.min(u, 1 - u) * 9); return [x, s * (.18 + .5 * Math.max(0, e) ** .5 * (1 - .35 * v)) + .13 * noise(x / 1.4, z / 1.4, s * 3 + 9) + .05 * noise(x / .4, z / .4, s) - s * .17 * Math.max(0, 1 - 7 * Math.abs(noise(x / 2.1 + z * .28, z / 2.6 - x * .1, s + 20))) - s * .09 * Math.max(0, 1 - 9 * Math.abs(noise(x / 1.1 - z * .4, z / 1.5, s + 31))) + s * .10 * Math.round(2 * noise(x / 1.9 + 3, z / 1.5, s + 5)), z]; }; g.add(new Geo().sheet(88, 34, face(-1))); g.add(outward(new Geo().sheet(88, 34, face(1)))); { const T = new Geo(); for (let i = 0; i < 88; i++) { const a = face(-1)(i / 88, 1), b = face(-1)((i + 1) / 88, 1), c = face(1)((i + 1) / 88, 1), d = face(1)(i / 88, 1); T.quad(a, b, c, d); } for (const u of [0, 1]) for (let j = 0; j < 34; j++) { const a = face(-1)(u, j / 34), b = face(-1)(u, (j + 1) / 34), c = face(1)(u, (j + 1) / 34), d = face(1)(u, j / 34); u ? T.quad(a, d, c, b) : T.quad(a, b, c, d); } g.add(T); }
  // it stands on the side away from the open yard
  const yard = [-33, 217], out = Math.hypot(F.at(0, 1)[0] - yard[0], F.at(0, 1)[1] - yard[1]) > Math.hypot(F.at(0, -1)[0] - yard[0], F.at(0, -1)[1] - yard[1]) ? 1 : -1, [x, y] = F.at(0, -out * .6); S.mesh(el, 'livingrock').add(g, { x, y, z: F.z + .3, rot: F.rot }); S.mesh(el, 'terracewall').add(block(-4.5, 4.5, -1.35, 1.35, -.6, .34, 7, .05), { x, y, z: F.z, rot: F.rot }); S.nav.bars.push({ l: [...F.at(-3.6, -out * .6), ...F.at(3.6, -out * .6), 1.1], z: F.z - 1, h: F.z + 2.5 });
}

// ---------- the tower (Torreon), the cave under it, and the house beside it ----------
export const TOWER = { x: 87.3, y: -39.2, z: land.squares.tower, rot: -.39 };
export const towerAt = (u, v) => [TOWER.x + u * Math.cos(TOWER.rot) - v * Math.sin(TOWER.rot), TOWER.y + u * Math.sin(TOWER.rot) + v * Math.cos(TOWER.rot)];
export const CLIFF = [[90.6, -33.3], [94.0, -42.6]];
function tower(S) {
  const el = 'tower', ruin = S.phase === 'after', F = TOWER, H = 3.15, R = 3.55, t = .8, g = new Geo(), n = 15, arc = Array.from({ length: n + 1 }, (_, i) => { const a = -1.75 + 3.5 * i / n; return [Math.cos(a) * R - .3, Math.sin(a) * R]; }), nearWin = [[4, .62], [10, .62]]; // u points down the slope, to the east-south-east; the wall runs round that side
  const z = F.z, put = (G, m = 'ashlar') => S.mesh(el, m).add(G, { x: F.x, y: F.y, z, rot: F.rot });
  { const l = R * 3.5, half = l / 2 / n; g.add(roundWall(R, 1.75, { ztop: u => H - (ruin ? .25 * Math.max(0, noise(u / 1.6, 1, 1)) : 0), thick: t, batter: .05, inner: .02, rough: .008, step: .3, rise: .42, seed: 100, ends: true, holes: Array.from({ length: n }, (_, i) => ({ u: half * (2 * i + 1), i })).filter(({ i }) => nearWin.some(w => w[0] === i) || (i % 2 && i > 1 && i < n - 1)).map(({ u, i }) => nearWin.some(w => w[0] === i) ? { u, w: .60, t: .50, z0: 1.15, z1: 1.95 } : { u, w: .46, t: .40, z0: 1.2, z1: 1.82, deep: .3 }) }, -.3)); }
  for (let i = 0; i < n; i++) { const A = arc[i], B = arc[i + 1]; S.nav.bars.push({ l: [...towerAt(A[0] * .9, A[1] * .9), ...towerAt(B[0] * .9, B[1] * .9), .3], z: z - .4, h: z + H }); }
  { const a = arc.at(-1), b = arc[0], m = [-3.6, a[1]], k = [-3.6, b[1]]; for (const [A, B, door] of [[a, m, null], [m, k, a[1] * 1 + .2], [k, b, null]]) { const L = Math.hypot(B[0] - A[0], B[1] - A[1]); g.add(wall({ A, B, ztop: () => H, thick: t, rough: .008, batter: .05, holes: door === null ? [{ u: L / 2, w: .46, t: .4, z0: 1.2, z1: 1.82, deep: .3 }] : [{ u: L / 2 + 2, w: 1.02, t: .82, z0: 0, z1: 2.05 }], seed: 80, step: .5, rise: .45 })); stop(S, towerAt(...A), towerAt(...B), door === null ? [] : [[L / 2 + 2, 1.05]], z, H, t); } }
  put(g); put(boulder(3.3, 2.5, .95, 71, { flat: .35, nu: 34, nv: 16 }), 'livingrock'); S.post(...towerAt(0, 0), 1.05, z - 1, z + .9); put(floorOf(3.1, 3.1, .035), 'sand');
  if (!ruin) { const N = 22, r = new Geo(), E = H + .42, top = E + 2.9, wood = []; // the thatch stands on short posts, so that light comes in all round: our guess
    for (let i = 0; i < N; i += 2) { const a = i / N * 6.283, s = Math.cos(a) < 0 ? 1.02 : 1; wood.push([[[Math.cos(a) * R * s - .3, Math.sin(a) * R, H - .1], [Math.cos(a) * R * s - .3, Math.sin(a) * R, E - .2]], .07, 6]); }
    for (const under of [0, 1]) { const G = new Geo().sheet(N, 9, (u, v) => { const a = u * Math.PI * 2, e = 1 - v, squash = Math.cos(a) < 0 ? 1.06 : 1, rr = (R + .62 - under * .3) * e + .02, c = v * 6 - Math.floor(v * 6 + 1e-6), l = under ? 0 : .07 * (1 - c); return [Math.cos(a) * (rr * squash + l) - .3, Math.sin(a) * (rr * 1.02 + l), E - .32 + (top - E + .5) * v - under * .42 + l + (under ? 0 : .04 * noise(u * 40, v * 9, 1))]; }, true); r.add(under ? outward(G) : G); } for (let i = 0; i < N; i++) { const a = u => { const q = u / N * Math.PI * 2, s = Math.cos(q) < 0 ? 1.06 : 1; return [[Math.cos(q) * ((R + .62) * s + .07) - .3, Math.sin(q) * ((R + .62) * 1.02 + .07), E - .25], [Math.cos(q) * (R + .32) * s - .3, Math.sin(q) * (R + .32) * 1.02, E - .74]]; }, p = a(i), q = a(i + 1); r.quad(p[0], p[1], q[1], q[0]); wood.push([[[Math.cos(i / N * 6.283) * R - .3, Math.sin(i / N * 6.283) * R, E - .25], [-.3, 0, top - .55]], .045, 5]); } put(r, 'thatch'); put(bars(wood, true), 'timber');
    const rise = top - E + .5, out = R + .62, rows = 7, rnd = random(77); for (let j = 0; j < rows; j++) { const v = j / rows, m = Math.max(6, Math.round(out * (1 - v) * 6.283 / .92)); for (let i = 0; i < m; i++) { const a = (i + .5 * (j % 2)) / m * 6.283, sq = Math.cos(a) < 0 ? 1.06 : 1, rr = out * (1 - v) + .02, k = Math.floor(rnd() * 3), [x, y] = towerAt(Math.cos(a) * rr * sq - .3, Math.sin(a) * rr * 1.02); S.put(el, 'thatch', 'course' + k, COURSE[k], { x, y, z: z + E - .32 + rise * v + .04, rot: F.rot + a + Math.PI / 2, tilt: Math.atan(rise / out), s: [1.06 * out * (1 - v) * 6.283 / m * sq, .92, 1] }, COURSEFAR, 34); } } }
  // the boulder that carries it, split open below: a chamber lined with fine stone, four niches, a stair of cut rock at the mouth
  const [A, B] = CLIFF, L = Math.hypot(B[0] - A[0], B[1] - A[1]), foot = Math.min(...[.3, .5, .7].map(q => ground(mix(A[0], B[0], q) + 1.5, mix(A[1], B[1], q) - .6))) - .05, deepZ = z - foot, U = [(B[0] - A[0]) / L, (B[1] - A[1]) / L], IN = [U[1], -U[0]], C = (u, d) => [A[0] + U[0] * u + IN[0] * d, A[1] + U[1] * u + IN[1] * d];
  const mouth = { u: L * .5, w: 3.1, t: 1.0, z0: 0, z1: Math.min(2.45, deepZ - .9) }; caveInfo = { foot, mouth: C(L * .5, -1), in: C(L * .5, 1.9), deepZ };
  S.mesh('cave', 'livingrock').add(wall({ A: B, B: A, ztop: u => deepZ + .1 + .2 * noise(u / 2, 5, 2), z0: -.6, thick: 1.2, batter: .10, inner: .16, rough: .32, step: .4, rise: .35, holes: [{ ...mouth, u: L - mouth.u }], ends: true, seed: 90 }), { z: foot });
  const rw = 1.9, D = 3.5, room = new Geo(), hz = mouth.z1 + .15, q = [C(mouth.u - rw, 1.0), C(mouth.u + rw, 1.0), C(mouth.u + rw, D + 1), C(mouth.u - rw, D + 1)], nich = l => [.3, .7].map(k => ({ u: l * k, w: .62, t: .5, z0: .75, z1: 1.75, deep: .4 })); for (const [i, j] of [[1, 2], [2, 3], [3, 0]]) { const l = Math.hypot(q[j][0] - q[i][0], q[j][1] - q[i][1]); room.add(inside(wall({ A: q[j], B: q[i], ztop: () => hz, thick: .5, batter: .03, rough: .01, holes: nich(l).map(h => ({ ...h, out: true })), seed: 95 + i, ends: true, step: .5 }))); S.nav.bars.push({ l: [...q[i], ...q[j], .12], z: foot - 1, h: foot + 2.4 }); }
  S.mesh('cave', 'ashlar').add(room, { z: foot }); const ce = new Geo().sheet(10, 10, (u, v) => { const [x, y] = C(mouth.u - rw - .3 + (2 * rw + .6) * u, .5 + (D + .9) * v); return [x, y, foot + hz - .02 - .45 * v + .16 * noise(x, y, 3)]; }); if (ce.n[1] > 0) outward(ce); S.mesh('cave', 'livingrock').add(ce); const fl = new Geo().sheet(8, 8, (u, v) => { const [x, y] = C(mouth.u - rw - .2 + (2 * rw + .4) * u, -.7 + (D + 2) * v); return [x, y, foot + .03]; }); if (fl.n[1] < 0) outward(fl); S.mesh('cave', 'sand').add(fl);
  S.nav.floors.push(...grid(C, mouth.u - rw, mouth.u + rw, -.5, D + 1, foot + .03)); for (let i = 0; i < 4; i++) { const [x, y] = C(mouth.u + 1.55 - .1 * i, .15 + .38 * i); S.mesh('cave', 'livingrock').add(block(-.55, .55, -.2, .2, 0, .28 * (i + 1), 96 + i, .03), { x, y, z: foot, rot: Math.atan2(U[1], U[0]) }); }
  for (const [p, r2] of [[mouth.u - 1.6, 0], [mouth.u + 1.6, L]]) S.nav.bars.push({ l: [...C(Math.min(p, r2), .2), ...C(Math.max(p, r2), .2), .4], z: foot - 1, h: z + .6 });
}
export let caveInfo = null;
const inside = g => g; // these walls already show their outer side to the chamber
const grid = (C, u0, u1, d0, d1, z) => { const out = []; for (let u = u0; u < u1; u += .4) for (let d = d0; d < d1; d += .4) { const [x, y] = C(u + .2, d + .2); out.push({ b: [x - .3, x + .3, y - .3, y + .3], z, u: z - .1 }); } return out; };
// A round wall: a straight one, bent about its middle. Its ends lie at the angles -to and to; x0 moves the middle.
function roundWall(R, to, o, x0) { const G = wall({ ...o, A: [0, 0], B: [R * 2 * to, 0] }), g = new Geo(); for (let i = 0; i < G.p.length; i += 3) { const a = G.p[i] / R - to, r = R + G.p[i + 2], c = Math.cos(a), s = Math.sin(a), nu = G.n[i], nd = -G.n[i + 2]; g.vert(c * r + x0, s * r, G.p[i + 1], -s * nu - c * nd, c * nu - s * nd, G.n[i + 1]); } g.i.push(...G.i); return g; }

// ---------- the Condor ----------
export const CONDOR = { x: 104.2, y: 12.6, z: 0 };
function condor(S) {
  const el = 'condor', h = byNumber.get(88), z = CONDOR.z = land.rooms[88], ruin = S.phase === 'after', put = (g, x, y, rot = 0, zz = 0, m = 'livingrock') => S.mesh(el, m).add(g, { x, y, z: z + zz, rot }); // the yard is mapped; how the parts lie in it is ours
  put(floorSheet([[97.8, 19.6], [105.4, 1.0], [113.2, 11], [112.4, 18.8], [101, 20.4]], .04), 0, 0, 0, 0, 'sand');
  for (const [s, x, y, r, k] of [[-1, 100.6, 15.6, 2.25, 120], [1, 106.6, 17.0, .95, 124]]) { put(boulder(6.6, 2.2, 5.6, k, { nu: 44, nv: 24, lean: .34 }), x, y, r); const c = Math.cos(r), q = Math.sin(r); S.nav.bars.push({ l: [x - c * 1.9, y - q * 1.9, x + c * 1.9, y + q * 1.9, 1.05], z: z - 1, h: z + 4 }); }
  // the carved stone in the floor: beak, head and ruff
  const rot = -1.95, slab = new Geo().sheet(48, 8, (u, v) => { const a = u * Math.PI * 2, r = (1 - v), foot = v ? 0 : -.2, ruff = 1.0 + .05 * Math.cos(a * 14) * r, hx = Math.cos(a) * r * 1.0 * ruff, hy = Math.sin(a) * r * .9 * ruff; return [hx, hy, foot + .06 + .11 * ease(0, .25, v) - .05 * ease(.35, .5, v) * (1 - ease(.5, .65, v))]; }, true), head = new Geo().sheet(36, 9, (u, v) => { const a = u * Math.PI * 2, r = 1 - v, x = Math.cos(a), y = Math.sin(a), len = x > 0 ? .95 + .75 * Math.max(0, x) ** 6 : .5, wd = .34 * (1 - .45 * Math.max(0, x) ** 3); return [.95 + x * r * len, y * r * wd, (v ? .05 : -.2) + .20 * Math.sqrt(Math.max(0, 1 - r * r)) + .02 * noise(x * 3, y * 3, v * 3)]; }, true); put(slab, 103.2, 12.6, rot, .05); put(head, 103.2, 12.6, rot, .10);
  // rooms built on and against the rocks, with niches at the back
  const N = [[110.2, 18.6], [111.6, 11.6]], hs = Array.from({ length: 4 }, (_, i) => ({ u: 1.3 + 1.5 * i, w: .8, t: .62, z0: .9, z1: 2.3, deep: .5 })); put(wall({ A: N[1], B: N[0], ztop: u => 3.4 - (ruin ? .7 + .4 * noise(u, 1, 2) : 0), thick: .9, holes: hs, ends: true, seed: 130, rough: .03 }), 0, 0, 0, 0, 'fieldstone'); stop(S, N[1], N[0], [], z, 3.3, .9);
  for (const [x, y, k, r] of [[101.0, 17.0, 5, 2.5], [106.2, 18.4, 6, 1.25]]) { const c = Math.cos(r), s = Math.sin(r), p = [x - c * 2 , y - s * 2], q = [x + c * 2, y + s * 2]; put(wall({ A: p, B: q, z0: 3.3, ztop: u => 5.2 - (ruin ? .7 : 0), thick: .7, holes: [{ u: 2, w: .5, t: .42, z0: 4.1, z1: 4.75 }], ends: true, seed: 131 + k }), 0, 0, 0, -.35, 'fieldstone'); }
}
const floorSheet = (P, z) => { const g = new Geo(), m = [P.reduce((s, p) => s + p[0], 0) / P.length, P.reduce((s, p) => s + p[1], 0) / P.length], area = P.reduce((s, a, i) => { const b = P[(i + 1) % P.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0), Q = area < 0 ? [...P].reverse() : P; for (let i = 0; i < Q.length; i++) g.tri([...m, z], [...Q[i], z], [...Q[(i + 1) % Q.length], z]); return g; };

// ---------- the sixteen fountains ----------
export const FOUNTAINS = [];
export function fountains(S) {
  const P = plan.fountains, d = [0], el = 'fountains'; for (let i = 1; i < P.length; i++) d.push(d[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); const at = s => { let i = 1; while (i < d.length - 1 && d[i] < s) i++; const t = (s - d[i - 1]) / (d[i] - d[i - 1]), l = d[i] - d[i - 1]; return [mix(P[i - 1][0], P[i][0], t), mix(P[i - 1][1], P[i][1], t), (P[i][0] - P[i - 1][0]) / l, (P[i][1] - P[i - 1][1]) / l]; }; FOUNTAINS.length = 0;
  for (let i = 0; i < 16; i++) { const s = 3.4 + (d.at(-1) - 4.4) * i / 15, [x, y, ux, uy] = at(s), z = Math.min(ground(x, y), ground(x + ux * .7, y + uy * .7)) + .02, rot = Math.atan2(uy, ux), put = (g, m) => S.mesh(el, m).add(g, { x, y, z, rot }), g = new Geo(); FOUNTAINS.push([x, y, z, rot]); // water comes from behind (u < 0), falls, and leaves through the floor
    g.add(block(-.75, -.35, -.85, .85, -.5, 1.18, 140 + i, .012)); for (const k of [-1, 1]) g.add(block(-.4, .55, k * .72 - .16, k * .72 + .16, -.5, 1.18, 160 + i + k, .012)); g.add(block(-.42, -.02, -.12, .12, 1.12, 1.24, 170 + i, .004)); g.add(block(-.36, .62, -.6, .6, -.5, .06, 180 + i, .01)); g.add(block(.44, .62, -.58, .58, 0, .2, 190 + i, .01)); put(g, i < 4 ? 'ashlar' : 'granite');
    put(new Geo().sheet(4, 4, (u, v) => [-.34 + .78 * u, -.55 + 1.1 * v, .15]), 'water'); put(new Geo().sheet(5, 10, (u, v) => { const a = (u - .5) * .15, f_ = v; return [-.02 + .16 * Math.sqrt(1 - f_) * 1 + .02 * noise(u * 5, v * 6, i), a * (1 - .35 * (1 - f_)), .15 + 1.0 * f_]; }), 'fall'); S.nav.wet.push([x - .9, x + .9, y - .9, y + .9]); S.nav.bars.push({ l: [x - ux * .5 - uy * .7, y - uy * .5 + ux * .7, x - ux * .5 + uy * .7, y - uy * .5 - ux * .7, .3], z: z - 1, h: z + 1.2 });
    if (i < 15) { const m = 6, c = new Geo(), w = new Geo(); for (let k = 0; k < m; k++) { const a = at(s + .7 + ((d.at(-1) - 4.4) / 15 - 1.4) * k / m), b = at(s + .7 + ((d.at(-1) - 4.4) / 15 - 1.4) * (k + 1) / m), za = ground(a[0], a[1]) + .02, zb = ground(b[0], b[1]) + .02, r = Math.atan2(b[1] - a[1], b[0] - a[0]), nx = -Math.sin(r), ny = Math.cos(r); for (const o of [-1, 1]) { const q = (p, zz, u, v) => [p[0] + nx * (o * .17 + u), p[1] + ny * (o * .17 + u), zz + v]; const A1 = q(a, za, -.11, .14), A2 = q(a, za, .11, .14), B1 = q(b, zb, -.11, .14), B2 = q(b, zb, .11, .14); c.quad(A1, B1, B2, A2); c.quad(q(a, za, .11, .14), q(b, zb, .11, .14), q(b, zb, .13, -.3), q(a, za, .13, -.3)); c.quad(q(b, zb, -.11, .14), q(a, za, -.11, .14), q(a, za, -.13, -.3), q(b, zb, -.13, -.3)); } w.quad([a[0] - nx * -.07, a[1] - ny * -.07, za + .07], [a[0] + nx * -.07, a[1] + ny * -.07, za + .07], [b[0] + nx * -.07, b[1] + ny * -.07, zb + .07], [b[0] - nx * -.07, b[1] - ny * -.07, zb + .07]); } up(c); up(w); S.mesh(el, 'granite').add(c); S.mesh(el, 'water').add(w); } }
}
// Turns every flat face that looks down so that it looks up.
const up = g => { for (let q = 0; q < g.i.length; q += 6) { const a = g.i[q]; if (g.n[a * 3 + 1] < -.3) { for (const k of new Set(g.i.slice(q, q + 6))) for (let e = 0; e < 3; e++) g.n[k * 3 + e] *= -1; for (const e of [q, q + 3]) [g.i[e + 1], g.i[e + 2]] = [g.i[e + 2], g.i[e + 1]]; } } return g; };

// ---------- the gate, the watch house, the quarry ----------
export const GATE = { x: 49.8, y: -116.5 };
function gate(S) {
  const el = 'gate', z = ground(GATE.x, GATE.y), ruin = S.phase === 'after', L = 7.2, A = [GATE.x + L / 2, GATE.y + .5], B = [GATE.x - L / 2, GATE.y + .5], place = { x: GATE.x, y: GATE.y - .07, z };
  // large stones of the same granite as the steps, no two alike: piers beside a door that narrows upwards, one long lintel, smaller stones above. Which stone lies where is ours.
  const walls = fitted([
    [[-3.6, -1.2], [-2.2, -1.2], [-2.42, 2.0], [-3.6, 1.95]], // low, where the roof of the house beside it comes down
    [[-2.2, -1.2], [-.72, -1.2], [-.56, 2.33], [-2.44, 2.28]], [[.72, -1.2], [3.6, -1.2], [3.55, 2.4], [.56, 2.33]],
    [[-2.44, 2.28], [-1.19, 2.31], [-1.26, 2.90], [-2.42, 2.96]], [[1.24, 2.35], [3.55, 2.40], [3.53, 2.86], [1.18, 2.91]],
    [[-2.42, 2.96], [-1.26, 2.90], [1.18, 2.91], [3.53, 2.86], [3.5, 3.5], [-2.4, 3.55]],
  ], { size: w => w > 2.8 ? .56 : mix(.95, .62, clamp((w + .2) / 2.4)), thick: w => .575 - .022 * w, seed: 217, top: [3.2, ruin ? .6 : .35] });
  for (const q of walls) S.mesh(el, q.pick < .55 ? 'granite' : q.pick < .8 ? 'granitegrey' : 'granitewarm').add(q.g, place);
  for (const q of fitted([[[-1.21, 2.34], [1.24, 2.36], [1.18, 2.90], [-1.25, 2.89]]], { size: () => 9, thick: () => .545, seed: 219, crook: .03 })) S.mesh(el, 'granite').add(q.g, place);
  const ring = new Geo(); for (let i = 0; i < 1; i++) ring.add(bars([[Array.from({ length: 11 }, (_, k) => { const a = k / 10 * Math.PI * 2; return [0, Math.cos(a) * .13, 3.05 + Math.sin(a) * .13]; }), .055, 7]])); S.mesh(el, 'granite').add(ring, { x: GATE.x, y: GATE.y + .47, z, rot: 1.57 }); stop(S, A, B, [[L / 2, 1.35]], z, 3.4, 1.15); // above it, inside, the stone ring from which the door hung
}
export function boulders(S) {
  const rnd = random(515), el = 'quarry', put = (x, y, s, kind = Math.floor(rnd() * 5), rot = rnd() * 6.28, m = 'livingrock') => { const l = [2.6, 2.2, 3.0, 1.9, 2.4][kind], w = [1.7, 1.9, 1.8, 1.6, 1.3][kind], h = [1.5, 1.8, 1.3, 1.5, 1.1][kind]; S.put(el, m, 'boulder' + kind, () => boulder(l, w, h, 300 + kind), { x, y, z: ground(x, y) - .18 * s, rot, s }, () => boulder(l, w, h, 300 + kind, { nu: 11, nv: 6 }), 45); S.post(x, y, .42 * l * s, ground(x, y) - 1, ground(x, y) + h * s * .8); };
  for (let i = 0; i < 260; i++) { const a = rnd() * 6.283, r = Math.sqrt(rnd()), x = 17 + Math.cos(a) * r * 17, y = -56 + Math.sin(a) * r * 26; if (Math.hypot(x - 34, y + 74) < 7 || clear(x, y) < 2.6) continue; put(x, y, .3 + 1.15 * rnd() ** 2); }
  for (const [x, y, s] of [[14, -45, 2.0], [21, -62, 1.7], [9, -63, 1.9], [24, -40, 1.5]]) put(x, y, s); return put;
}
let clear = () => 99; export const setClear = fn => { clear = fn; };
export const WATCH = frame(byNumber.get(132));

export function temples(S) {
  const ruin = S.phase === 'after'; principal(S); threeWindows(S); chamber(S); intihuatana(S); sacredRock(S); tower(S); condor(S); fountains(S); gate(S); const put = boulders(S);
  house(S, byNumber.get(86), { el: 'priest', stone: 'ashlar', high: 3.3, up: 4.2, doors: [[2, 3.2], [2, 8]], thick: .95 });
  const open = h => { const F = frame(h), c = [-33, 217], d = [0, 2].map(k => Math.hypot(F.at(0, k ? h.wide / 2 : -h.wide / 2)[0] - c[0], F.at(0, k ? h.wide / 2 : -h.wide / 2)[1] - c[1])); return d[0] < d[1] ? 0 : 2; }; const halls = [29, 30].map(n => house(S, byNumber.get(n), { el: 'wayronas', open: open(byNumber.get(n)), high: 2.8 }));
  house(S, byNumber.get(132), { el: 'watch', open: watchSide(), high: 2.5, up: 2.7 }); { const [x, y] = [88, -184]; S.mesh('watch', 'livingrock').add(boulder(3.4, 1.9, 1.35, 320, { flat: .3, nu: 34, nv: 16 }), { x, y, z: ground(x, y) - .2, rot: .6 }); S.post(x, y, 1.3, ground(x, y) - 1, ground(x, y) + 1.2); }
  const N = byNumber.get(161), T = house(S, N, { el: 'princess', stone: 'ashlar', high: Math.max(4.6, land.squares.tower - land.rooms[161] + 2.1), up: 2.6, doors: [[0, N.long * .5]], thick: .8 }); void T;
  const royal = []; for (const [n, dr] of [[80, 1], [85, 1], [87, 2]]) royal.push(house(S, byNumber.get(n), { el: 'royal', stone: 'ashlar', high: 3.05, up: 3.6, thick: .85, door: 1.1 })); house(S, byNumber.get(81), { el: 'royal', stone: 'ashlar', high: 2.3 });
  return { put, royal, halls };
}
const watchSide = () => { const F = WATCH, c = [70, 60], d = [0, 2].map(k => Math.hypot(F.at(0, k ? 3 : -3)[0] - c[0], F.at(0, k ? 3 : -3)[1] - c[1])); return d[0] < d[1] ? 0 : 2; };
WATCH.s = watchSide() === 2 ? -1 : 1;
