// Made by hand: nothing at this house was ruler-straight. Takes the exact boxes of model.mjs and gives them soft, worn edges
// and slightly wandering faces. Every point is moved by one and the same slow field, so walls, paint and pictures stay together.
// The size of the unevenness is our choice; no source measures it. First written for Teotihuacan; the foot of a wall stays on the ground here.
import { Geo, random } from '../lib.mjs';

const T = Array.from({ length: 4096 }, ((r) => () => r() * 2 - 1)(random(77)));
const at3 = (i, j, k) => T[((i * 73856093) ^ (j * 19349663) ^ (k * 83492791)) & 4095], ease = t => t * t * t * (t * (t * 6 - 15) + 10);
export function noise(x, y, z) { // smooth, -1..1
  const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), u = ease(x - i), v = ease(y - j), w = ease(z - k), mix = (a, b, t) => a + (b - a) * t;
  return mix(mix(mix(at3(i, j, k), at3(i + 1, j, k), u), mix(at3(i, j + 1, k), at3(i + 1, j + 1, k), u), v), mix(mix(at3(i, j, k + 1), at3(i + 1, j, k + 1), u), mix(at3(i, j + 1, k + 1), at3(i + 1, j + 1, k + 1), u), v), w);
}
const ramp = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
// How far a point has wandered, in metres. Floors hardly move, so that feet stay on them; the roof edge moves most.
export function drift([x, y, z]) {
  const side = .012 + .014 * ramp(.6, 2.4, z) + .012 * ramp(3.5, 4, z), up = (.003 + .022 * ramp(1.9, 3.5, z)) * ramp(0, .3, z), f = (a, b, c) => noise(x / 1.9 + a, y / 1.9 + b, z / 1.7 + c) + .38 * noise(x / .8 + b, y / .8 + c, z / .8 + a);
  return [side * f(3.1, 7.7, 1.3), side * f(11.9, 2.3, 5.1), up * f(5.3, 9.1, 13.7)];
}

const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], sub = (a, b) => add(a, b, -1), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len = a => Math.hypot(...a), unit = a => { const l = len(a) || 1; return a.map(v => v / l); };
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];

// The solid parts of the house, as [solids, holes] of boxes: tells whether a point lies inside something.
export class Mass {
  constructor() { this.parts = []; }
  put(solids, holes = []) { this.parts.push([solids, holes]); }
  has([x, y, z]) { const in_ = b => x > b[0] && x < b[1] && y > b[2] && y < b[3] && z > b[4] && z < b[5]; return this.parts.some(([s, h]) => s.some(in_) && !h.some(in_)); }
}

// Remake a shape that consists of four-cornered faces. r: radius of its worn edges; step: how finely its faces are cut; still: no wandering.
export function hand(g, mass, { r = .035, step = .4, still = false, paint = 0 } = {}) {
  // paint: height of the upper edge of a painted band. It has no thickness to see, and the brush did not follow a ruler.
  const P = k => [g.p[k * 3], -g.p[k * 3 + 2], g.p[k * 3 + 1]], move = still ? () => [0, 0, 0] : drift, faces = [], worn = new Map(), key = p => p.map(v => Math.round(v * 2000)).join();
  if (g.i.length % 6) throw new Error('hand() needs four-cornered faces');
  for (let q = 0; q < g.i.length; q += 6) {
    const [ka, kb, kc, , , kd] = g.i.slice(q, q + 6), [a, b, c, d] = [ka, kb, kc, kd].map(P), U = sub(b, a), V = sub(d, a), n = unit(cross(sub(c, a), sub(d, b))), lu = len(U), lv = len(V), u = unit(U), v = unit(V), square = len(sub(add(b, V), c)) < 1e-4 && Math.abs(dot(u, v)) < 1e-4, axis = square && Math.max(...n.map(Math.abs)) > .9999;
    if (paint && n[2] > .9) continue;
    const f = { axis, a, b, c, d, n, u, v, lu, lv, t: g.t && [ka, kb, kd].map(k => [g.t[k * 2], g.t[k * 2 + 1]]) };
    const cuts = (w, l) => { // where the face is cut along w: at round numbers of the plan, so that neighbours are cut at the same spots
      if (!axis) { const m = Math.max(1, Math.round(l / step)); return Array.from({ length: m + 1 }, (_, i) => l * i / m); }
      const k = w.findIndex(q => Math.abs(q) > .5), s = Math.sign(w[k]), o = a[k], L = [0, l]; for (let i = Math.ceil(Math.min(o, o + s * l) / step); i * step <= Math.max(o, o + s * l); i++) { const x = (i * step - o) * s; if (x > .06 && x < l - .06) L.push(x); }
      if (mass) for (const [S, H] of mass.parts) for (const B of [...S, ...H]) for (const e of [B[k * 2], B[k * 2 + 1]]) { const x = (e - o) * s; if (x > .02 && x < l - .02 && !L.some(y => Math.abs(y - x) < .02) && (near(B, [a, add(a, w, l)]) || near(B, w === u ? [d, c] : [b, c]))) L.push(x); }
      return L.sort((p, q) => p - q);
    };
    f.U = cuts(u, lu); f.V = cuts(v, lv);
    if (axis && mass && r) { // which stretches of its four sides stand free
      const rr = Math.min(r, lu * .45, lv * .45), e = .006, free = (p, m) => !mass.has(add(add(p, m, e), n, -e)) && !mass.has(add(add(p, m, -e), n, e)), sides = [[f.U, s => add(a, u, s), v.map(q => -q)], [f.U, s => add(d, u, s), v], [f.V, s => add(a, v, s), u.map(q => -q)], [f.V, s => add(b, v, s), u]];
      f.free = sides.map(([L, on, m]) => { const o = L.slice(1).map((x, i) => free(on((x + L[i]) / 2), m)); o.forEach((yes, i) => { if (yes) for (const x of [L[i], L[i + 1]]) { const id = key(on(x)), w = worn.get(id) || { r: 9, n: new Map() }; w.r = Math.min(w.r, rr); for (const q of [n, m]) w.n.set(q.map(Math.round).join(), q.map(Math.round)); worn.set(id, w); } }); return o.some(Boolean) && { ends: L.slice(1, -1).flatMap((x, i) => o[i] === o[i + 1] ? [] : [o[i] ? x + rr : x - rr]) }; }); // ends: a cut just past the spot where wear stops, or its shading runs on to the next cut
      const more = (L, l, lo, hi) => { const M = L.filter(x => x === 0 || x === l || !(lo && x < rr * 1.5) && !(hi && x > l - rr * 1.5)); if (lo) M.push(rr); if (hi) M.push(l - rr); return M.sort((p, q) => p - q); };
      const past = (L, l, ...F) => { for (const x of F.flatMap(q => q ? q.ends : [])) if (x > .01 && x < l - .01 && !L.some(y => Math.abs(y - x) < .008)) L.push(x); return L.sort((p, q) => p - q); };
      f.V = past(more(f.V, lv, f.free[0], f.free[1]), lv, f.free[2], f.free[3]); f.U = past(more(f.U, lu, f.free[2], f.free[3]), lu, f.free[0], f.free[1]);
    }
    faces.push(f);
  }
  const buried = ({ a, u, v, n }, x0, x1, y0, y1) => [.5, 0, 1].every(s => [.5, 0, 1].every(t => mass.has(add(add(add(a, u, x0 + (x1 - x0) * s), v, y0 + (y1 - y0) * t), n, .006))));
  const out = new Geo(), seen = new Map(); if (g.t) out.t = [];
  const vert = (p, n, t) => { const k = [...p.map(v => Math.round(v * 1e4)), ...n.map(v => Math.round(v * 60)), ...(t || []).map(v => Math.round(v * 1e5))].join(); if (!seen.has(k)) { seen.set(k, out.vert(...p, ...n)); if (t) out.t.push(...t); } return seen.get(k); };
  for (const f of faces) { // what lies buried in another part is left out: nobody sees it, and it would take room in the picture of the light
    const { a, b, c, d, n, u, v, lu, lv } = f, W = f.U.length, idx = [];
    for (const y of f.V) for (const x of f.U) {
      const s = x / lu, t = y / lv, p = add(add(add([0, 0, 0], a, (1 - s) * (1 - t)), b, s * (1 - t)), add(add([0, 0, 0], c, s * t), d, (1 - s) * t)), w = worn.get(key(p)), e = .08;
      let q = p, m = n; const go = move(p);
      if (w && w.n.has(n.map(Math.round).join())) { const N = [...w.n.values()].filter((h, i, L) => !L.some(o => dot(o, h) < -.5)); if (N.length > 1) { const sum = N.reduce((h, o) => add(h, o), [0, 0, 0]), k = w.r * (.72 + .28 * noise(p[0] * 2.3, p[1] * 2.3, p[2] * 2.3)); q = add(p, sum, -k * (1 - 1 / Math.sqrt(N.length))); m = unit(sum); } }
      if (!still) { const tilt = h => dot(sub(move(add(p, h, e)), move(add(p, h, -e))), n) / (2 * e); m = unit(add(add(m, u, -tilt(u)), v, -tilt(v))); }
      if (paint && Math.abs(p[2] - paint) < .02) go[2] += .016 * noise(p[0] / 1.1, p[1] / 1.1, 4.4) + .006 * noise(p[0] / .45, p[1] / .45, 8.8);
      idx.push(vert(add(q, go), m, f.t && [f.t[0][0] + (f.t[1][0] - f.t[0][0]) * s + (f.t[2][0] - f.t[0][0]) * t, f.t[0][1] + (f.t[1][1] - f.t[0][1]) * s + (f.t[2][1] - f.t[0][1]) * t]));
    }
    for (let j = 0; j + 1 < f.V.length; j++) for (let i = 0; i + 1 < W; i++) { const k = j * W + i; if (f.axis && mass && buried(f, f.U[i] + .002, f.U[i + 1] - .002, f.V[j] + .002, f.V[j + 1] - .002)) continue; const [A, B, C, D] = [idx[k], idx[k + 1], idx[k + W + 1], idx[k + W]]; if ((i + j) % 2) out.i.push(A, B, C, A, C, D); else out.i.push(A, B, D, B, C, D); }
  }
  g.p = out.p; g.n = out.n; g.i = out.i; g.t = out.t; return g;
}
function near(B, [p, q]) { // does this box touch this side of a face?
  const lo = [0, 1, 2].map(k => Math.min(p[k], q[k]) - .02), hi = [0, 1, 2].map(k => Math.max(p[k], q[k]) + .02); return [0, 1, 2].every(k => B[k * 2] <= hi[k] && B[k * 2 + 1] >= lo[k]);
}

// Bring along something that was made round already: only let it wander with the walls round it.
export function carry(g) { for (let k = 0; k < g.p.length; k += 3) { const d = drift([g.p[k], -g.p[k + 2], g.p[k + 1]]); g.p[k] += d[0]; g.p[k + 1] += d[2]; g.p[k + 2] -= d[1]; } return g; }
