// The three works in which rock, masonry and water are one: the Condor, the cave under the tower, and the sixteen fountains.
// Their forms follow what the real ones show (photographs were looked at, none was used); the measures are ours. See place.json.
import { Geo, random } from '../lib.mjs';
import { clamp, ease, ground, mix, noise, row } from './land.mjs';
import { fitted, wall } from './masonry.mjs';

const pw = (t, p) => Math.sign(t) * Math.abs(t) ** p;
// A mass of split granite. P is its outline seen from the front, [across, up], counter-clockwise; T how thick it is. It is broken along flat
// faces and swells between them, as granite does. In the shape's own axes x runs across, y away from the viewer, z up.
const turn = g => { for (let i = 0; i < g.n.length; i++) g.n[i] *= -1; for (let i = 0; i < g.i.length; i += 3) [g.i[i + 1], g.i[i + 2]] = [g.i[i + 2], g.i[i + 1]]; return g; }; // the other side out
export function crag(P, T, seed, { nu = 120, nv = 46, splits = 9, lean = 0, rough = 1, deep = .74, box = .55 } = {}) {
  const q = random(seed), s = seed * 1.7; let L = P; for (let k = 0; k < 2; k++) L = L.flatMap((a, i) => { const b = L[(i + 1) % L.length]; return [[mix(a[0], b[0], .2), mix(a[1], b[1], .2)], [mix(a[0], b[0], .8), mix(a[1], b[1], .8)]]; });
  const d = [0]; L.forEach((a, i) => { const b = L[(i + 1) % L.length]; d.push(d[i] + Math.hypot(b[0] - a[0], b[1] - a[1])); }); const rim = Array.from({ length: nu }, (_, k) => { const t = k / nu * d.at(-1); let i = 1; while (d[i] < t) i++; const a = L[(i - 1) % L.length], b = L[i % L.length], w = (t - d[i - 1]) / (d[i] - d[i - 1] || 1); return [mix(a[0], b[0], w), mix(a[1], b[1], w)]; });
  const c = [0, 1].map(k => rim.reduce((m, p) => m + p[k], 0) / nu), R = Math.max(...rim.map(p => Math.hypot(p[0] - c[0], p[1] - c[1]))), raw = (a, b) => { const p = rim[Math.round(a * nu) % nu], f = b * Math.PI, ro = Math.max(.002, Math.sin(f) ** box), y = -pw(Math.cos(f), .72) * T; return [c[0] + (p[0] - c[0]) * ro, y + lean * (c[1] + (p[1] - c[1]) * ro), c[1] + (p[1] - c[1]) * ro]; };
  const cuts = Array.from({ length: splits }, (_, i) => { const a = (i + .3 + .5 * q()) / splits * 6.283, k = i % 3 ? .75 : .35, n = [Math.cos(a) * k, i % 4 === 3 ? .5 : -1, Math.sin(a) * k], l = Math.hypot(...n), N = n.map(v => v / l); let top = -9; for (let x = 0; x < 24; x++) for (let y = 1; y < 12; y++) { const p = raw(x / 24, y / 12); top = Math.max(top, (p[0] - c[0]) * N[0] + p[1] * N[1] + (p[2] - c[1]) * N[2]); } return [N, top * (deep + .2 * q())]; });
  const point = (a, b) => { let p = raw(a, b); const u = [(p[0] - c[0]) / R, p[1] / T * .6, (p[2] - c[1]) / R]; const m = rough * (.16 * noise(p[0] * .7 + s, p[1] * .7, p[2] * .7) + .07 * noise(p[0] * 1.9 + s, p[1] * 1.9, p[2] * 1.9)); p = p.map((v, k) => v + u[k] * m * 1.3);
    for (const [N, k] of cuts) { const o = (p[0] - c[0]) * N[0] + p[1] * N[1] + (p[2] - c[1]) * N[2] - k; if (o > 0) p = p.map((v, i) => v - N[i] * o * .93); }
    const st = (f, k) => { const t = noise(p[0] * f + s * 3 + p[2] * f * .35, p[1] * f, p[2] * f * .55 - p[0] * f * .25) * 3.2, w = t - Math.floor(t); return k * (Math.floor(t) + ease(.80, 1, w)); }, broke = rough * Math.sin(b * Math.PI) ** .5 * (st(.42, .13) + st(1.1, .045)), fine = rough * (.035 * noise(p[0] * 4.1 + s, p[1] * 4.1, p[2] * 4.1) + .016 * noise(p[0] * 9 + s, p[1] * 9, p[2] * 9)), crease = rough * .08 * Math.max(0, 1 - 9 * Math.abs(noise(p[0] * .8 + p[2] * .35 + s, p[1] * .5, p[2] * .45 - p[0] * .2))) * Math.sin(b * Math.PI); const o = fine - crease + broke; return [p[0] + u[0] * o, p[1] + o * pw(u[1], .4), p[2] + u[2] * o]; };
  // where a break folds the surface over itself, the fold is eased out until every face looks outward again
  const V = Array.from({ length: nv + 1 }, (_, j) => Array.from({ length: nu }, (_, i) => point(i / nu, j / nv))), at = (Q, i, j) => Q[clamp(j, 0, nv)][(i + nu) % nu], mean = (Q, i, j) => [0, 1, 2].map(k => (at(Q, i - 1, j)[k] + at(Q, i + 1, j)[k] + at(Q, i, j - 1)[k] + at(Q, i, j + 1)[k]) / 4), across = (Q, i, j) => { const a = at(Q, i + 1, j).map((v, k) => v - at(Q, i, j)[k]), b = at(Q, i, j + 1).map((v, k) => v - at(Q, i, j)[k]); return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; };
  for (let round = 0; round < 14; round++) { let Q = V; for (let k = 0; k < 4; k++) { const O = Q; Q = O.map((r, j) => j === 0 || j === nv ? r : r.map((_, i) => mean(O, i, j))); } const bad = new Set(); for (let j = 1; j < nv - 1; j++) for (let i = 0; i < nu; i++) { const n = across(V, i, j), m = across(Q, i, j); if (n[0] * m[0] + n[1] * m[1] + n[2] * m[2] < .15 * Math.hypot(...n) * Math.hypot(...m)) for (const [a, b] of [[0, 0], [1, 0], [0, 1], [1, 1]]) bad.add((i + a) % nu + (j + b) * nu); } if (!bad.size) break; const N = [...bad].map(k => [k, mean(V, k % nu, Math.floor(k / nu))]); for (const [k, p] of N) { const j = Math.floor(k / nu); if (j > 0 && j < nv) V[j][k % nu] = p; } }
  const g = new Geo().sheet(nu, nv, (a, b) => at(V, Math.round(a * nu), Math.round(b * nv)), true);
  let out = 0; for (let i = 0; i < g.p.length; i += 3) out += (g.p[i] - c[0]) * g.n[i] + (g.p[i + 1] - c[1]) * g.n[i + 1] + g.p[i + 2] * g.n[i + 2]; if (out < 0) turn(g); return g;
}
const TONES = ['granitewarm', 'granite', 'granitegrey'];
// Stones cut to fit one another and the rock they sit on: `regions` as for fitted(), in the axes of a crag, y metres behind the front.
const mason = (S, el, F, y, regions, { size = .55, thick = .32, seed = 1, crook = .03, tight = 1 } = {}) => { const q = random(seed); for (const s of fitted(regions, { size: () => size, thick: () => thick, seed, crook, tight })) S.mesh(el, TONES[Math.floor(q() * 3)]).add(s.g, { ...F, x: F.x - Math.sin(F.rot) * y, y: F.y + Math.cos(F.rot) * y }); };
const bar = (S, W, a, b, r, z, h) => S.nav.bars.push({ l: [...W(...a), ...W(...b), r], z, h });

// ---------- the Condor ----------
export function condorWings(S, z, ruin) {
  const el = 'condor', F = { x: 103.9, y: 13.5, z, rot: .672 }, W = (u, v) => [F.x + u * Math.cos(F.rot) - v * Math.sin(F.rot), F.y + u * Math.sin(F.rot) + v * Math.cos(F.rot)], rock = (g, u, v) => { const [x, y] = W(u, v); S.mesh(el, 'livingrock').add(g, { x, y, z, rot: F.rot }); };
  // the left wing: a tall rock that hangs over a dark hollow
  rock(crag([[-4.5, 1.2], [-3.5, .55], [-1.9, .35], [-.5, .8], [.45, 1.75], [.75, 2.7], [.1, 3.55], [-.75, 4.4], [-1.35, 6.2], [-2.1, 7.1], [-3.0, 6.5], [-3.9, 4.4], [-4.7, 2.8]], 1.35, 11, { lean: -.05, splits: 15, deep: .60, box: .42, rough: 1.25 }), 0, 2.0);
  rock(crag([[-5.6, -.7], [.9, -.7], [1.0, 1.3], [-1.2, 2.3], [-5.4, 2.4]], 1.0, 13, { nu: 48, nv: 18, splits: 6 }), 0, 4.0); // the back of the hollow
  // the right wing: a slab that climbs to a point
  rock(crag([[.2, -1.7], [4.0, -1.7], [4.7, .7], [5.4, 2.5], [6.6, 4.7], [7.35, 6.7], [6.3, 6.5], [4.3, 5.1], [1.9, 3.35], [.3, 1.95]], .85, 14, { lean: .04, splits: 14, deep: .60, box: .40, rough: 1.25 }), 0, 1.9);
  // masonry that sits on the slab and follows its slope
  mason(S, el, F, 2.15, [[[1.75, 2.45], [3.3, 3.5], [3.3, 5.15], [1.75, 5.05]], [[3.3, 3.5], [4.9, 4.6], [4.9, 6.2], [3.3, 6.25]], [[4.9, 4.6], [6.45, 5.7], [6.3, ruin ? 6.5 : 6.75], [4.9, ruin ? 6.4 : 6.75]]], { size: .46, thick: .36, seed: 31, tight: .75 });
  // the low wall that shuts the gap between the wings
  mason(S, el, F, 2.6, [[[-.4, .5], [2.2, 1.6], [2.2, 3.25], [-.5, 3.2]]], { size: .5, thick: .34, seed: 32, tight: .75 });
  // its foot on the right, laid against the rock; and the wall that joins the left wing to the hill
  mason(S, el, F, 1.25, [[[4.15, -.4], [6.7, -.4], [6.7, 1.75], [5.0, 1.75]]], { size: .5, thick: .5, seed: 33 }); mason(S, el, F, 3.1, [[[-6.6, -.4], [-3.9, -.4], [-4.1, 2.4], [-6.6, 2.4]], [[-6.6, 2.4], [-4.1, 2.4], [-3.4, 5.0], [-6.6, 5.0]]], { size: .62, thick: .45, seed: 34 });
  // the rooms above and behind, whose windows look out between the wings
  { const top = 5.75, A = W(-2.6, 5.0), B = W(6.6, 4.3), g = wall({ A, B, z0: 1.2, ztop: u => top - (ruin ? .55 + .45 * noise(u / 1.3, 2, 3) : 0), thick: .75, rough: .045, seed: 130, ends: true, holes: [{ u: 3.55, w: .62, t: .5, z0: 3.7, z1: 4.85 }, { u: 5.0, w: .62, t: .5, z0: 3.7, z1: 4.85, deep: .45, out: true }] }); S.mesh(el, 'fieldstone').add(g, { z }); }
  // the bird on the floor: its body is a flat three-sided rock, its beak and head are worked, and two curved stones are the ruff
  const tip = -3.55;
  { const Q = [[-1.62, 2.05], [-1.35, 1.72], [-.24, .20], [0, .08], [.22, .22], [1.28, 2.0], [1.1, 2.35], [-1.2, 2.45]], n = 72, per = [0]; Q.forEach((a, i) => { const b = Q[(i + 1) % Q.length]; per.push(per[i] + Math.hypot(b[0] - a[0], b[1] - a[1])); }); const rim = k => { const t = k * per.at(-1); let i = 1; while (i < per.length - 1 && per[i] < t) i++; const a = Q[(i - 1) % Q.length], b = Q[i % Q.length], w = (t - per[i - 1]) / (per[i] - per[i - 1]); return [mix(a[0], b[0], w), mix(a[1], b[1], w)]; }, c = [-.1, 1.55];
    const G = new Geo().sheet(n, 14, (a, b) => { const p = rim(a % 1), k = b < .28 ? 1 : 1 - (b - .28) / .72, up = b < .28 ? -.25 + .40 * ease(0, .28, b) : .15 + .055 * ease(.28, .5, b), x = c[0] + (p[0] - c[0]) * Math.max(.002, k - .03 * ease(.1, .3, b)), y = c[1] + (p[1] - c[1]) * Math.max(.002, k - .03 * ease(.1, .3, b)), beak = .13 * Math.exp(-(((x) / .13) ** 2) - (((y - .42) / .24) ** 2)) - .03 * Math.exp(-(((Math.hypot(x, (y - .42) * .6) - .21) / .05) ** 2)); return [x + .03 * noise(x * 3, y * 3, 1), y + .03 * noise(x * 3, y * 3, 5), up + beak * (b > .28 ? 1 : 0) + .02 * noise(x * 2.4, y * 2.4, 9)]; }, true); const [x, y] = W(-.15, tip); S.mesh(el, 'granite').add(G, { x, y, z, rot: F.rot }); }
  for (const [a0, a1, k] of [[2.72, 4.55, 1], [4.75, 6.62, 2]]) { const path = [], r = []; for (let i = 0; i <= 14; i++) { const t = i / 14, a = mix(a0, a1, t); path.push([Math.cos(a) * .60, Math.sin(a) * .55 + .28, .055 + .012 * noise(i * .4, k, 1)]); r.push(.165 * Math.min(1, Math.sin(Math.PI * clamp(t, .02, .98)) * 3.4) ** .5); } const g = new Geo().bar(path, r, 14); for (let i = 0; i < g.n.length; i++) g.n[i] *= -1; for (let i = 0; i < g.i.length; i += 3) [g.i[i + 1], g.i[i + 2]] = [g.i[i + 2], g.i[i + 1]]; const [x, y] = W(-.15, tip); S.mesh(el, 'granitewarm').add(g, { x, y, z, rot: F.rot }); }
  bar(S, W, [-3.9, 2.1], [-.6, 2.1], 1.0, z - 1, z + 6); bar(S, W, [-.3, 2.5], [5.8, 2.0], .8, z - 1, z + 6); bar(S, W, [4.6, 1.25], [6.5, 1.25], .5, z - 1, z + 1.75); bar(S, W, [-6.6, 3.1], [-3.9, 3.1], .45, z - 1, z + 5); bar(S, W, [-2.6, 5], [6.6, 4.3], .5, z - 1, z + 5.6);
}

// ---------- the cave under the tower ----------
// The boulder that carries the tower has split. Its front hangs over; under the slanting lip is a room, shut on one side by fitted stones that
// narrow and widen with the rock, like an hourglass. u runs along the front from A to B, d goes into the hill.
export function cave(S, { A, B, z, ruin }) {
  const L = Math.hypot(B[0] - A[0], B[1] - A[1]), foot = Math.min(...[.3, .5, .7].map(q => ground(mix(A[0], B[0], q) + 1.5, mix(A[1], B[1], q) - .6))) - .05, H = z - foot, U = [(B[0] - A[0]) / L, (B[1] - A[1]) / L], IN = [U[1], -U[0]], C = (u, d) => [A[0] + U[0] * u + IN[0] * d, A[1] + U[1] * u + IN[1] * d], el = 'cave', rot = Math.atan2(U[1], U[0]);
  const cu = 5.0, lipTop = Math.min(2.75, H - .75), lip = u => { const a = ease(2.0, 5.5, u) ** .8, b = 1 - ease(7.6, 8.5, u) ** 1.2; return Math.min(a, b) * lipTop + .10 * noise(u * 1.3, 2, 4) * Math.min(a, b); };
  const ends = u => ease(-1.2, .5, u) * (1 - ease(L - .5, L + 1.2, u)), front = (u, h) => { const t = clamp(h / H), e = ends(u); return mix(1.6, -.55 * Math.sin(Math.PI * clamp(.18 + t * .72)) - .10 + .5 * t * t + .34 * noise(u * .55, h * .6, 7) + .12 * noise(u * 1.6, h * 1.5, 3) - .20 * Math.round(1.6 * noise(u * .42 + 5, h * .5, 11)), e); };
  const nu = 104, nv = 46, face = new Geo().sheet(nu, nv, (a, b) => { const u = mix(-1.2, L + 1.2, a), l = Math.max(-.6, lip(u) < .06 ? -.6 : lip(u)), e = ends(u); let d, h;
    if (b < .20) { const t = b / .20; d = mix(2.6, .75, t); h = H + .02 + .22 * Math.sin(Math.PI * t * .8) * e + .10 * noise(u, d, 5); } // the bare top round the wall of the tower
    else if (b < .66) { const t = (b - .20) / .46; h = mix(H + .10, l + .22, t ** 1.05); d = front(u, h) + (1 - ease(0, .16, t)) * (.75 - front(u, H)); }
    else { const t = (b - .66) / .34, f = front(u, l + .22), r = ease(0, .16, t); d = f + .10 * r + 4.9 * Math.max(0, t - .06) ** 1.15; h = l + .22 * (1 - r) - .30 * ease(.16, 1, t) * Math.max(0, l) / lipTop + .13 * noise(u * .9, d * .9, 21) * r; }
    const [x, y] = C(u, d), k = .03 * noise(x * 3.7, y * 3.7, h * 3.7) + .014 * noise(x * 9, y * 9, h * 9); return [x + IN[0] * k, y + IN[1] * k, foot + h + k * .5]; });
  { let s = 0; for (let i = 0; i < face.p.length; i += 3) s += face.n[i] * -IN[0] + face.n[i + 2] * IN[1]; if (s < 0) { for (let i = 0; i < face.n.length; i++) face.n[i] *= -1; for (let i = 0; i < face.i.length; i += 3) [face.i[i + 1], face.i[i + 2]] = [face.i[i + 2], face.i[i + 1]]; } } S.mesh(el, 'livingrock').add(face);
  const F0 = (() => { const [x, y] = C(0, 0); return { x, y, z: foot, rot }; })(), at = (u, d) => { const [x, y] = C(u, d); return { x, y, z: foot, rot }; }, side = Math.sign(IN[0] * -Math.sin(rot) + IN[1] * Math.cos(rot)); // +1: into the hill is +y of the shapes
  const mas = (d, regions, o) => mason(S, el, F0, d * side, regions, o);
  // the hourglass, on a sill of rock, and the rock beside it that it was cut to
  { const W0 = [-.35, .10, .47, .80, 1.12, 1.42, 1.76, 2.12, 2.52, 3.0], bend = w => Math.abs(clamp((w - 1.18) / 1.6, -1, 1)) ** 1.25, edge = (w, o) => o < 0 ? 6.13 - .62 * bend(w) : 7.08 + .66 * bend(w), q = random(53), R = []; // even courses of long stones, no two joints above each other
    for (let k = 0; k + 1 < W0.length; k++) { const n = k % 2 ? 2 : 3, cut = [0]; for (let i = 1; i < n; i++) cut.push(i / n + (q() - .5) * .16); cut.push(1); const lay = o => W0[k + o] + .02 * Math.sin(k + o), p = (t, w) => [mix(edge(w, -1), edge(w, 1), t), w]; for (let i = 0; i < n; i++) R.push([p(cut[i], lay(0)), p(cut[i + 1], lay(0)), p(cut[i + 1], lay(1)), p(cut[i], lay(1))]); }
    for (const [i, r] of R.entries()) mas(.55, [r], { size: 9, thick: .36 + .012 * q(), seed: 500 + i, crook: .007, tight: .28 }); }
  { const g = crag([[7.0, 1.3], [7.35, .5], [7.6, -.6], [9.4, -.6], [9.4, 2.6], [7.9, 2.9], [7.45, 2.3]], .85, 52, { nu: 56, nv: 22, splits: 7 }), p = at(0, 1.0); S.mesh(el, 'livingrock').add(side > 0 ? g : flip(g, side), p); }
  { const g = crag([[-.5, -.8], [2.3, -.8], [2.5, .2], [2.0, .8], [1.2, 1.5], [.4, 1.95], [-.3, 1.6], [-.6, .5]], .75, 54, { nu: 60, nv: 22, splits: 9, deep: .64 }), p = at(0, -.85); S.mesh(el, 'livingrock').add(side > 0 ? g : flip(g, side), p); }
  // the white stone at the mouth, cut into steps
  { const g = new Geo(); for (const [k, u0, u1, h] of [[0, 3.15, 5.2, .34], [1, 3.15, 4.72, .66], [2, 3.15, 4.24, .98], [3, 3.15, 3.74, 1.28]]) g.add(slab(u0, u1, -.28 + k * .10, .92, -.35, h, 160 + k)); const p = at(0, 0); S.mesh(el, 'granitewarm').add(flip(g, side), p); }
  // the room: fine courses with four niches, up to the rock
  const u0 = 2.7, u1 = 7.9, D = 4.0, roof_ = (u, d) => Math.max(.4, lip(u)) - .10, nich = l => [.24, .5, .76].map(k => ({ u: l * k, w: .58, t: .47, z0: .72, z1: 1.55, deep: .38, out: true }));
  const inner = (p, q, seed, holes = []) => { const a = C(...p), b = C(...q); S.mesh(el, 'ashlar').add(wall({ A: a, B: b, z0: -.4, ztop: () => lipTop + .1, thick: .5, batter: .03, rough: .012, holes, seed, ends: true, step: .4, rise: .3 }), { z: foot }); }; // its outer side shows to the room
  inner([u1, D], [u0 - .6, D], 95, nich(u1 - u0 + .6).slice(0, 2).map(h => h)); inner([u1 - .3, .7], [u1 - .3, D], 96, [{ u: 1.7, w: .58, t: .47, z0: .72, z1: 1.55, deep: .38, out: true }]);
  const fl = new Geo().sheet(12, 10, (a, b) => { const [x, y] = C(mix(1.9, 8.0, a), mix(-.95, D + .3, b)), e = Math.min(1, b * 8, a * 8, (1 - a) * 8); return [x, y, foot + .03 * e - .14 * (1 - e) + .012 * noise(x * 2, y * 2, 1)]; }); if (fl.n[1] < 0) { for (let i = 0; i < fl.n.length; i++) fl.n[i] *= -1; for (let i = 0; i < fl.i.length; i += 3) [fl.i[i + 1], fl.i[i + 2]] = [fl.i[i + 2], fl.i[i + 1]]; } S.mesh(el, 'sand').add(fl);
  for (let u = 2.6; u < 7.9; u += .4) for (let d = -.8; d < D; d += .4) { const [x, y] = C(u + .2, d + .2); S.nav.floors.push({ b: [x - .3, x + .3, y - .3, y + .3], z: foot + .03, u: foot - .07 }); }
  for (const [p, q, r, h] of [[[-.4, -.1], [2.9, -.1], .45, H], [[3.4, .2], [4.6, .2], .35, 1.2], [[.2, -.85], [1.7, -.85], .5, 1.6], [[5.7, .5], [L + .4, .3], .4, H], [[7.6, .7], [7.6, D], .2, 2.5], [[2.2, D], [7.6, D], .2, 2.5], [[2.5, .4], [2.9, D], .3, 2.5]]) S.nav.bars.push({ l: [...C(...p), ...C(...q), r], z: foot - 1, h: foot + h });
  return { foot, mouth: C(cu, -1), in: C(6.3, 2.7), deepZ: H, C };
}
const flip = (g, side) => { if (side > 0) return g; for (let i = 0; i < g.p.length; i += 3) { g.p[i + 2] *= -1; g.n[i + 2] *= -1; } for (let i = 0; i < g.i.length; i += 3) [g.i[i + 1], g.i[i + 2]] = [g.i[i + 2], g.i[i + 1]]; return g; };
// A cut stone with clear but worn edges.
function slab(x0, x1, y0, y1, z0, z1, seed, k = .010) { const c = [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], h = [(x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2], R = .085, g = new Geo(); // each face runs to its edge, which is rounded over R
  const n = v => Math.max(3, Math.min(9, Math.round(v / .16))); for (let a = 0; a < 3; a++) for (const s of [-1, 1]) { const b = (a + 1) % 3, e = (a + 2) % 3, B = s > 0 ? b : e, E = s > 0 ? e : b; g.sheet(n(h[B] * 2) + 2, n(h[E] * 2) + 2, (u, v) => { const nb = n(h[B] * 2) + 2, ne = n(h[E] * 2) + 2, put = (t, m, len) => { const i = Math.round(t * m), r = R / len; return i === 0 ? -1 : i === m ? 1 : -1 + r + (2 - 2 * r) * (i - 1) / (m - 2); }, p = [0, 0, 0]; p[a] = s * h[a]; p[B] = put(u, nb, h[B]) * h[B]; p[E] = put(v, ne, h[E]) * h[E]; const q = p.map((w, i) => clamp(w, -h[i] + R, h[i] - R)), d = p.map((w, i) => w - q[i]), l = Math.hypot(...d) || 1, o = p.map((w, i) => q[i] + d[i] / l * Math.min(l, R)), X = o.map((w, i) => w + c[i]); return X.map((w, i) => w + k * noise(X[0] * 2.7 + seed + i * 5, X[1] * 2.7, X[2] * 2.7) + k * .5 * noise(X[0] * 8 + seed, X[1] * 8 + i * 3, X[2] * 8)); }); } return g; }

// ---------- the sixteen fountains ----------
export const FOUNTAINS = [];
const MADE = new Map();
// One fountain in its own axes: x the way the water runs, y to the left, z up from the floor. High: how far above the floor the spout stone lies.
function fountain(high, kind) {
  if (MADE.has(kind)) return MADE.get(kind); const parts = TONES.map(() => new Geo()), q = random(300 + kind);
  const put = g => parts[Math.floor(q() * 3)].add(g), box = (...a) => slab(...a, 400 + kind * 20 + Math.floor(q() * 99));
  put(box(-.42, 0, -.80, .80, -.6, high - .16)); // one great stone behind the jet
  put(box(-.46, .015, -.80, -.055, high - .16, high + .20)); put(box(-.46, .01, .055, .80, high - .16, high + .20)); parts[0].add(box(-.46, .055, -.075, .075, high - .20, high - .035)); // the spout: a groove between two stones, over a lip
  for (const s of [-1, 1]) { const h1 = high + .22 + .14 * q(), y0 = s > 0 ? .80 : -1.12, y1 = s > 0 ? 1.12 : -.80, cut = .42 + .25 * q(); put(box(-.46, cut, y0, y1, -.6, h1 * .56)); put(box(cut + .004, .98, y0, y1, -.6, h1 * (.40 + .14 * q()))); put(box(-.46, .30 + .2 * q(), y0, y1, h1 * .56 + .003, h1)); if (high > .9) put(box(.36, .86, y0 + .01, y1 - .01, h1 * .56 + .003, h1 * .80)); }
  put(box(-.02, .80, -.82, .82, -.6, .035)); put(box(.70, .96, -.82, -.10, -.4, .17)); put(box(.70, .96, .10, .82, -.4, .17)); put(box(.70, .96, -.11, .11, -.4, .085)); // the basin, with the outlet cut through its rim
  MADE.set(kind, parts); return parts;
}
export function fountains(S) {
  const el = 'fountains', at = row.at, HIGH = [.56, .72, .88, 1.05, 1.22];
  FOUNTAINS.length = 0; S.nav.falls = []; S.nav.rills = []; S.nav.bars ||= []; let before = null;
  for (let i = 0; i < 16; i++) {
    const { s, x, y, ux, uy, z } = row.spots[i], rot = Math.atan2(uy, ux), room = before === null ? 1.25 : before.z + .07 - z - .02, n = Math.max(0, HIGH.findLastIndex(h => h <= room)), high = HIGH[n], kind = n * 2 + i % 2;
    TONES.forEach((m, k) => S.put(el, m, `fountain${kind}`, () => fountain(high, kind)[k], { x, y, z, rot }, null, 60)); FOUNTAINS.push([x, y, z, rot]); S.nav.falls.push([x, y, z, rot, high - .035]);
    S.nav.wet.push([x - .9, x + .9, y - .9, y + .9]); for (const [a, b] of [[[-.4, -.95], [-.4, .95]], [[-.4, .95], [.85, .95]], [[-.4, -.95], [.85, -.95]]]) S.nav.bars.push({ l: [x + ux * a[0] - uy * a[1], y + uy * a[0] + ux * a[1], x + ux * b[0] - uy * b[1], y + uy * b[0] + ux * b[1], .18], z: z - 1, h: z + high + .2 });
    if (before) rill(S, el, at, before.s + .88, s - .44, before.z + .085, z + high - .035); before = { s, z };
  }
  { const f = row.spots[3], g = crag([[-1.5, -1.6], [1.75, -2.4], [1.9, -.2], [1.35, 1.0], [.7, 1.9], [-.2, 2.35], [-1.0, 2.0], [-1.6, .8]], 1.5, 63, { nu: 72, nv: 26, splits: 8 }); S.mesh(el, 'livingrock').add(g, { x: f.x + f.ux * .75 - f.uy * 2.3, y: f.y + f.uy * .75 + f.ux * 2.3, z: f.z, rot: Math.atan2(f.uy, f.ux) + .22 }); } // the rock that the terrace wall turns on
}
// The channel from one basin to the spout of the next: it never climbs, and stands on stones where the ground falls away under it.
function rill(S, el, at, s0, s1, z0, z1) {
  const m = Math.max(3, Math.round((s1 - s0) / .34)), Q = []; let zz = z0; for (let k = 0; k <= m; k++) { const [x, y, ux, uy] = at(mix(s0, s1, k / m)), g = ground(x, y); zz = k === m ? Math.min(z1, zz) : Math.min(zz, Math.max(z1 + .004 * (m - k), Math.min(g + .10, zz))); Q.push([x, y, zz, -uy, ux, g]); } Q[m][2] = z1;
  const side = new Geo(), bed = new Geo(); for (const o of [-1, 1]) { const g = new Geo().sheet(m * 2, 7, (a, b) => { const k = a * m, i = Math.min(m - 1, Math.floor(k)), t = k - i, p = Q[i].map((v, n) => mix(v, Q[i + 1][n], t)), prof = [[.075, -.08], [.078, .075], [.095, .105], [.17, .115], [.245, .105], [.27, .07], [.285, -.1], [.30, -9]][Math.round(b * 7)], w = prof[0] + .016 * noise(p[0] * 3.1, p[1] * 3.1, o * 4 + prof[1]) * (prof[0] > .08 ? 1 : .3); return [p[0] + p[3] * w * o, p[1] + p[4] * w * o, prof[1] < -1 ? Math.min(p[2], p[5]) - .4 : p[2] + prof[1] + .02 * noise(p[0] * 2.6, p[1] * 2.6, o * 7) * (prof[1] > 0 ? 1 : 0)]; }); let up = 0; for (let i = 0; i < g.n.length; i += 3) up += g.n[i + 1]; if (up < 0) { for (let i = 0; i < g.n.length; i++) g.n[i] *= -1; for (let i = 0; i < g.i.length; i += 3) [g.i[i + 1], g.i[i + 2]] = [g.i[i + 2], g.i[i + 1]]; } side.add(g); }
  for (let k = 0; k < m; k++) { const [a, b] = [Q[k], Q[k + 1]], q = (p, o) => [p[0] + p[3] * .09 * o, p[1] + p[4] * .09 * o, p[2] - .035]; bed.quad(q(a, -1), q(b, -1), q(b, 1), q(a, 1)); } if (bed.n[1] < 0) { for (let i = 0; i < bed.n.length; i++) bed.n[i] *= -1; for (let i = 0; i < bed.i.length; i += 3) [bed.i[i + 1], bed.i[i + 2]] = [bed.i[i + 2], bed.i[i + 1]]; }
  S.mesh(el, 'granite').add(side); S.mesh(el, 'granitegrey').add(bed); S.nav.rills.push(Q.map(p => [p[0], p[1], p[2]]));
}
