// Shapes for Stonehenge and Durrington Walls: worked and wild stones, posts, houses, pots and bare winter trees. Everything is computed; nothing is a scan.
import { Geo, random } from '../lib.mjs';

const hash = (x, y, z) => { let n = Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263) + Math.imul(z | 0, 2147483647 - 1274126177); n = Math.imul(n ^ n >>> 13, 1274126177); return ((n ^ n >>> 16) >>> 0) / 4294967296; };
export const noise = (x, y, z) => { const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), f = t => t * t * (3 - 2 * t), u = f(x - i), v = f(y - j), w = f(z - k), m = (a, b, t) => a + (b - a) * t, e = (a, b, c) => hash(i + a, j + b, k + c); return m(m(m(e(0, 0, 0), e(1, 0, 0), u), m(e(0, 1, 0), e(1, 1, 0), u), v), m(m(e(0, 0, 1), e(1, 0, 1), u), m(e(0, 1, 1), e(1, 1, 1), u), v), w) * 2 - 1; };
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), smooth = (a, b, v) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

// Points joined where they meet, and one smooth direction for each: for shapes made of several grids.
export function weld(points, faces, g = new Geo()) {
  const ids = new Map(), to = [], P = []; for (const p of points) { const k = p.map(v => Math.round(v * 2000)).join(); if (!ids.has(k)) { ids.set(k, P.length); P.push(p); } to.push(ids.get(k)); }
  const N = P.map(() => [0, 0, 0]), F = []; for (const f of faces) { const [a, b, c] = f.map(i => to[i]); if (a === b || b === c || a === c) continue; F.push([a, b, c]); const A = P[a], B = P[b], C = P[c], u = [B[0] - A[0], B[1] - A[1], B[2] - A[2]], v = [C[0] - A[0], C[1] - A[1], C[2] - A[2]], n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; for (const i of [a, b, c]) for (let k = 0; k < 3; k++) N[i][k] += n[k]; }
  const at = g.p.length / 3; P.forEach((p, i) => { const l = Math.hypot(...N[i]) || 1; g.vert(...p, ...N[i].map(v => v / l)); }); for (const f of F) g.i.push(...f.map(i => at + i)); return g;
}

// A block with rounded edges: w along x, t along y, h along z, its middle at 0. bend(p, n) moves each point p of its skin, whose outward direction is n.
export function block(w, t, h, r, step, bend, open = false) {
  const A = [w / 2, t / 2, h / 2], cut = A.map(a => Math.max(2, Math.round(a * 2 / step))), R = Math.min(r, ...A.map(a => a * .95)), pts = [], faces = [];
  for (let ax = 0; ax < 3; ax++) for (const s of [-1, 1]) { if (open && ax === 2 && s < 0) continue; // the foot of a standing stone is under the ground
    const [u, v] = [(ax + 1) % 3, (ax + 2) % 3], n = cut[u], m = cut[v], k = pts.length;
    for (let j = 0; j <= m; j++) for (let i = 0; i <= n; i++) { const q = [0, 0, 0]; q[ax] = s * A[ax]; q[u] = (i / n * 2 - 1) * A[u]; q[v] = (j / m * 2 - 1) * A[v]; const c = q.map((e, d) => clamp(e, -(A[d] - R), A[d] - R)), d = q.map((e, i) => e - c[i]), l = Math.hypot(...d) || 1, N = d.map(e => e / l); pts.push(bend(c.map((e, i) => e + N[i] * R), N)); }
    for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { const a = k + j * (n + 1) + i, b = a + 1, c = a + n + 2, d = a + n + 1; s > 0 ? faces.push([a, b, c], [a, c, d]) : faces.push([a, c, b], [a, d, c]); }
  }
  return weld(pts, faces);
}

// A standing stone. Its foot is `deep` under the ground at z = 0; x runs across its broad face, and the face towards -y is the finer one.
// rough: 0 for a stone dressed all over, 1 for one as it was found.
export function stone({ w, t, h, seed, rough = .2, taper = .9, thin = .86, deep = .35, step = .13, round = .12, tenon = 0, lean = 0, top = 0 }) {
  const H = h + deep, s = seed * 7.13, g = block(w, t, H, round + .10 * rough, step, (p, n) => {
    const z = p[2] + H / 2, f = z / H, k = 1 - (1 - taper) * f ** 1.6 + .035 * Math.sin(f * 3.1) * (1 - rough), q = 1 - (1 - thin) * f ** 1.5, back = p[1] > 0 ? 1 : .35;
    const big = noise(p[0] * .8 + s, p[1] * .8, z * .55) * (.075 + .19 * rough) + noise(p[0] * 1.9, p[1] * 1.9 + s, z * 1.4) * (.042 + .08 * rough), fine = noise(p[0] * 5.1 + s, p[1] * 5.1, z * 4.3) * (.016 + .022 * rough);
    const hollow = -.17 * Math.max(0, noise(p[0] * 2.3 + s, p[1] * 2.3 + 4, z * 1.15) - .38) * (1 + 1.6 * rough) - .035 * Math.max(0, noise(p[0] * 7 + s, p[1] * 7, z * 5) - .35), run = -.026 * Math.max(0, 1 - Math.abs(noise(p[0] * 2.6 + s + .25 * noise(z, s, 1), p[1] * 2.6, z * .16)) * 7) * (1 - .5 * rough); // pits that weather opened, and long furrows left by the dressing
    const d = ((big + fine) * (rough > .5 ? 1 : back) + hollow + run) * smooth(-.2, .5, z);
    const tip = top * smooth(.72, 1, f) * (p[0] / w); // a sloping head
    return [(p[0] + n[0] * d) * k + lean * z, (p[1] + n[1] * d) * q, z - deep + (n[2] * d) * (rough > .5 ? 1.5 : .4) + tip + (rough > .5 ? -.35 * rough * w * Math.abs(p[0] / w) ** 1.7 * smooth(.5, 1, f) * 1.6 : 0)];
  }, true);
  if (tenon) for (const x of [].concat(tenon)) g.add(block(.42, .42, .34, .16, .09, p => [p[0] + x, p[1], p[2] + h + .06]));
  return g;
}
// A lintel of the outer ring, bent along the ring of radius R; or straight, for a trilithon (R = 0), wider at the top than at the foot.
export function lintel({ l, d, h, seed, R = 0, step = .10, flare = 0 }) {
  const s = seed * 3.7; return block(l, d, h, .07, step, (p, n) => {
    const k = noise(p[0] * .9 + s, p[1], p[2]) * .05 + noise(p[0] * 3.9, p[1] * 3.9 + s, p[2] * 3.9) * .022 - .09 * Math.max(0, noise(p[0] * 2.4, p[1] * 2.4 + s, p[2] * 2.4) - .36), f = 1 + flare * (p[2] / h + .5), x = (p[0] + n[0] * k * .3) * f, y = (p[1] + n[1] * k) * f, z = p[2] + n[2] * k * .6; if (!R) return [x, y, z];
    const a = x / R, r = R + y; return [r * Math.sin(a), r * Math.cos(a) - R, z]; }); // y points away from the centre
}
// A stone that lies on the ground, half sunk.
export const lying = ({ w, t, h, seed, rough = .3, step = .14 }) => { const s = seed * 5.3; return block(h, w, t, .16, step, (p, n) => { const d = noise(p[0] * .9 + s, p[1], p[2]) * (.05 + .1 * rough) + noise(p[0] * 2.8, p[1] * 2.8 + s, p[2]) * (.02 + .05 * rough); return [p[0] + n[0] * d, p[1] + n[1] * d, p[2] + n[2] * d]; }); };

// Turns a shape made with bar() right side out.
export const outward = g => { for (let v = 0; v < g.n.length; v++) g.n[v] *= -1; for (let i = 0; i < g.i.length; i += 3) [g.i[i + 1], g.i[i + 2]] = [g.i[i + 2], g.i[i + 1]]; return g; };
export const bars = list => { const g = new Geo(); for (const [path, r, seg = 7] of list) g.add(outward(new Geo().bar(path, r, seg))); return g; };

// An oak trunk set upright, bark on, its head cut slanting with a stone axe.
export const post = (h, r, seed, seg = 14, rows = 9) => { const s = seed * 2.3, g = new Geo(), R = (a, z) => r * (1.06 - .16 * z / h) * (1 + .09 * noise(Math.cos(a) * 1.3 + s, Math.sin(a) * 1.3, z * .5) + .035 * Math.sin(a * 5 + s)), bx = z => .05 * h * noise(s, z * .22, 1) * z / h, by = z => .05 * h * noise(s + 9, z * .22, 1) * z / h, head = a => h + .22 * r * Math.cos(a - s);
  g.sheet(seg, rows, (u, v) => { const a = u * Math.PI * 2, z = -.3 + v * (h + .3), Z = v === 1 ? head(a) : z, q = R(a, z); return [bx(z) + Math.cos(a) * q, by(z) + Math.sin(a) * q, Z]; }, true);
  const c = [bx(h), by(h), h + .02], k = i => { const a = i / seg * Math.PI * 2, q = R(a, h); return [bx(h) + Math.cos(a) * q, by(h) + Math.sin(a) * q, head(a)]; }; const cut = new Geo(); for (let i = 0; i < seg; i++) cut.tri(c, k(i), k(i + 1)); return { bark: g, cut }; };

// ---------- the house: 5.25 m square with rounded corners, a door in the side towards -y ----------
export const HOUSE = { half: 2.62, wall: .17, high: 1.5, door: .42, eave: 1.28, over: .55, top: 4.35 };
const corner = .95; // how round the corners are, in metres
// The way round a square with round corners, starting and ending at the middle of the door's side. t from 0 to 1; gives the point and the way out.
const round = (t, half) => { const c = corner * half / HOUSE.half, a = half - c, arc = Math.PI / 2 * c, L = 8 * a + 4 * arc; let s = t * L; const S = [[a, 0, -half, 1, 0], [arc, a, -a, 0], [2 * a, half, -a, 0, 1], [arc, a, a, 1], [2 * a, a, half, -1, 0], [arc, -a, a, 2], [2 * a, -half, a, 0, -1], [arc, -a, -a, 3], [a, -a, -half, 1, 0]]; for (const [l, x, y, u, v] of S) { if (s > l + 1e-9) { s -= l; continue; } if (v === undefined) { const w = -Math.PI / 2 + u * Math.PI / 2 + s / c; return [x + Math.cos(w) * c, y + Math.sin(w) * c, Math.cos(w), Math.sin(w)]; } return [x + u * s, y + v * s, v, -u]; } return [0, -half, 0, -1]; };
export function house(seed, light = false) {
  const { half, wall, high, door, eave, over, top } = HOUSE, s = seed * 11.7, daub = new Geo(), thatch = new Geo(), wood = [], perim = 8 * (half - corner) + 2 * Math.PI * corner, d0 = door / perim, n = light ? 24 : 72, m = light ? 1 : 7;
  const skin = (out, h) => (u, v) => { const t = d0 + (1 - 2 * d0) * u, [x, y, nx, ny] = round(t, half - (out ? 0 : wall)), z = -.7 + v * (h + .7), b = light ? 0 : (.045 * noise(x * .9 + s, y * .9, z * .9) + .018 * noise(x * 3.1, y * 3.1 + s, z * 3.1)) * (out ? 1 : .6); return [x + nx * b, y + ny * b, z]; };
  daub.sheet(n, m, skin(true, high)); if (!light) { const inner = new Geo().sheet(n, m, skin(false, high)); outward(inner); daub.add(inner); for (const u of [0, 1]) for (let j = 0; j < m; j++) { const a = skin(true, high)(u, j / m), b = skin(false, high)(u, j / m), c = skin(false, high)(u, (j + 1) / m), d = skin(true, high)(u, (j + 1) / m); u ? daub.quad(a, b, c, d) : daub.quad(b, a, d, c); } }
  // the roof: bundles of straw in courses, each lying over the one below; square at the eaves, round at the top
  const slope = 7, rows = light ? 4 : slope * 3, N = light ? 20 : 64, R = half + over, shape = (t, f) => { const k = R * (1 - f), [x, y] = round(t, R), l = Math.hypot(x, y), q = smooth(.1, .85, f), e = (x / l) * R * 1.04, w = (y / l) * R * 1.04; return [(x * (1 - q) + e * q) * (1 - f), (y * (1 - q) + w * q) * (1 - f)]; };
  const roof = (drop) => (u, v) => { const f = v * .985, j = v * slope, c = j - Math.floor(j + 1e-6), [x, y] = shape(u, f), l = Math.hypot(x, y) || 1, step_ = light ? 0 : .10 * (1 - c) * (v < .999 ? 1 : 0), rag = light ? 0 : .035 * noise(u * 90 + s, Math.floor(j + 1e-6) * 3.1, 1) * (c < .34 ? 1 : .2) + .05 * noise(u * 9 + s, v * 4, 2); const swell = .16 * Math.sin(v * Math.PI), z = eave + (top - eave) * f ** 1.04 + swell - drop; return [x + x / l * (step_ + rag - drop * .6), y + y / l * (step_ + rag - drop * .6), z + step_ * .5]; };
  thatch.sheet(N, rows, roof(0), true);
  if (!light) { const under = new Geo().sheet(40, 8, roof(.30), true); outward(under); thatch.add(under); for (let i = 0; i < N; i++) { const a = roof(0)(i / N, 0), b = roof(0)((i + 1) / N, 0), c = roof(.30)((i + 1) / N, 0), d = roof(.30)(i / N, 0); thatch.quad(d, c, b, a); }
    for (let i = 0; i < 22; i++) { const t = (i + .5) / 22, p = k => { const q = roof(.36)(t, k); return q; }; wood.push([[p(.10), p(.45), p(.94)], [.035, .032, .022], 5]); } for (const k of [.22, .44, .66]) wood.push([Array.from({ length: 25 }, (_, i) => roof(.40)(i / 24, k)), .016, 4]); }
  const hood = [[-door - .02, -half - .04], [door + .02, -half - .04]]; for (const [x, y] of hood) wood.push([[[x, y, -.3], [x + .01, y, .8], [x, y, high + .02]], [.065, .06, .055], 7]); wood.push([[[-door - .22, -half - .05, high - .02], [door + .22, -half - .05, high + .01]], [.06, .055], 7]);
  return { daub, thatch, wood: bars(wood) };
}

// A fence of hazel rods woven round stakes, along a way on the ground. at(x, y): the height of the ground.
export function fence(g, rods, way, at, h = 1.05) { for (let i = 0; i + 1 < way.length; i++) { const [a, b] = [way[i], way[i + 1]], L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(L / .6)); let p = null; for (let k = 0; k <= n; k++) { const x = a[0] + (b[0] - a[0]) * k / n, y = a[1] + (b[1] - a[1]) * k / n, z = at(x, y), w = .03 * noise(x * 1.3, y * 1.3, 5), q = [x + w * (b[1] - a[1]) / L, y - w * (b[0] - a[0]) / L, z, h * (.95 + .1 * noise(x, y, 3))]; if (p) { const ux = (b[1] - a[1]) / L * .035, uy = -(b[0] - a[0]) / L * .035, f = (A, B, e) => g.quad([A[0] + ux * e, A[1] + uy * e, A[2] - .1], [B[0] + ux * e, B[1] + uy * e, B[2] - .1], [B[0] + ux * e, B[1] + uy * e, B[2] + B[3]], [A[0] + ux * e, A[1] + uy * e, A[2] + A[3]]); f(p, q, 1); f(q, p, -1); g.quad([p[0] + ux, p[1] + uy, p[2] + p[3]], [q[0] + ux, q[1] + uy, q[2] + q[3]], [q[0] - ux, q[1] - uy, q[2] + q[3]], [p[0] - ux, p[1] - uy, p[2] + p[3]]); } if (k % 2 === 0) rods.push([[[q[0], q[1], z - .1], [q[0] + .01, q[1], z + h + .12 + .1 * hash(k, i, 7)]], [.028, .02], 5]); p = q; } } }

// Grooved Ware: a flat-based tub of brown clay, built up by hand, with raised cords and scored lines. Heights and patterns are ours, after the
// family of shapes. kind: 0 upright cords with ladders of lines between them, 1 raised hoops over chevrons, 2 a net of lozenges, 3 plain and scored, 4 lines in steps.
export const POTS = 5;
export const pot = (r, h, kind) => {
  const s = kind * 5.7, fold = (v, n) => Math.abs(((v * n) % 1 + 1) % 1 - .5) * 2, line = (v, w) => Math.max(0, 1 - v / w) ** .7, tau = 6.28318;
  const mark = (u, f) => { if (f < .08 || f > .93) return 0; const cut = v => -.028 * v, cord = v => .055 * Math.sqrt(v); // in parts of the radius
    if (kind === 0) { const c = line(1 - fold(u, 8), .16); return c > 0 ? cord(c) : cut(line(1 - fold(f + (Math.floor(u * 8 + .5) % 2) * .04, 9), .34)); }
    if (kind === 1) { const c = Math.max(...[.60, .74, .88].map(q => line(Math.abs(f - q), .028))); return c > 0 ? cord(c) : f < .56 ? cut(line(1 - fold(f * 3.2 + fold(u, 9) * .42, 1.6), .26)) : 0; }
    if (kind === 2) return f > .84 ? cord(line(Math.abs(f - .88), .03)) : cut(Math.max(line(1 - fold(u * 9 + f * 2.6, 1), .16), line(1 - fold(u * 9 - f * 2.6, 1), .16)));
    if (kind === 3) return f > .62 ? cut(line(1 - fold(f, 12), .30)) : 0;
    return cut(Math.max(line(1 - fold(f, 8), .26) * (Math.floor(u * 10) % 2), line(1 - fold(u, 5), .05))); };
  const hand = (a, f) => 1 + .040 * noise(Math.cos(a) * 1.3 + s, Math.sin(a) * 1.3, f * 2.2) + .014 * noise(Math.cos(a) * 4 + s, Math.sin(a) * 4, f * 9), side = f => .70 + .32 * f ** .8;
  const g = new Geo().sheet(84, 34, (u, v) => { const a = u * tau, f = v, q = r * side(f) * (hand(a, f) + mark(u, f)) - (v === 0 ? .02 * r : 0); return [Math.cos(a) * q, Math.sin(a) * q, h * f * (1 + .012 * noise(Math.cos(a) * 1.5, Math.sin(a) * 1.5, s))]; }, true);
  g.sheet(84, 9, (u, v) => { const a = u * tau, k = [[1.02, 1], [1.00, 1.022], [.95, 1.025], [.91, 1.0], [.86, .8], [.82, .55], [.76, .3], [.66, .1], [.30, .07], [.0001, .07]][Math.round(v * 9)], q = r * k[0] * hand(a, 1); return [Math.cos(a) * q, Math.sin(a) * q, h * k[1] * (1 + .012 * noise(Math.cos(a) * 1.5, Math.sin(a) * 1.5, s))]; }, true);
  return g; };

// A leafless tree: a trunk that parts again and again.
export function bareTree(seed, H = 8, light = false) { const q = random(seed), list = [], grow = (p, d, L, r, n) => { const k = 3, path = [p]; let e = d; for (let i = 1; i <= k; i++) { e = e.map((v, j) => v + (q() - .5) * .34 + (j === 2 ? .05 : 0)); const l = Math.hypot(...e); e = e.map(v => v / l); path.push(path[i - 1].map((v, j) => v + e[j] * L / k)); } const end = path[k]; list.push([path, [r, r * .88, r * .74, r * .60], n > 3 ? 7 : n > 1 ? 4 : 3]); if (n <= (light ? 1 : 0)) return; const m = n > 3 ? 3 : 2 + Math.floor(q() * 1.7); for (let i = 0; i < m; i++) { const a = q() * 6.283 + i * 6.283 / m, t = .45 + .45 * q(), s = [e[1], -e[0], 0], l = Math.hypot(...s) || 1, u = s.map(v => v / l), v = [e[1] * u[2] - e[2] * u[1], e[2] * u[0] - e[0] * u[2], e[0] * u[1] - e[1] * u[0]]; grow(i ? path[2 + (i % 2)] : end, e.map((w, j) => w * Math.cos(t) + (u[j] * Math.cos(a) + v[j] * Math.sin(a)) * Math.sin(t)), L * (.66 + .2 * q()), r * .52, n - 1); } }; grow([0, 0, -.2], [0, 0, 1], H * .30, H * .026, light ? 4 : 5); return bars(list); }

// A round flat thing: at(a, r) for the angle a and r from 0 in the middle to 1 at the rim, seen from above.
export const disc = (nu, nv, at) => new Geo().sheet(nu, nv, (u, v) => at(-u * Math.PI * 2, v), true);
