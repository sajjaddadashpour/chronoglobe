// Timber buildings of Joseon Korea in code: tiled roofs with lifted corners, double rafters, painted beams, bracket sets.
// Everything is built round its own zero point in a Kit, then set down with place(). Which measures are the record's and which are ours is
// said in place.json. Roofs: ridge along x, half sizes at the eaves L and W.
import { Geo } from '../lib.mjs';
import { readFileSync } from 'node:fs';
export const PIC = JSON.parse(readFileSync(new URL('../../../public/places/hwaseong/reliefs.json', import.meta.url))).panels;
export const CH = .3097; // the builders' foot of 1796 in metres (yeongjo-cheok; other studies give .308 to .312)

export class Kit {
  constructor() { this.m = new Map(); }
  g(mat) { if (!this.m.has(mat)) this.m.set(mat, new Geo()); return this.m.get(mat); }
  box(mat, ...b) { this.g(mat).box(...b); return this; }
  pic(name, a, b, c, d, mat = 'picture') { this.g(mat).card(a, b, c, d, PIC[name].uv); return this; }
  add(k, at) { for (const [mat, g] of k.m) this.g(mat).add(g, at); return this; }
  place(S, el, at = {}) { for (const [mat, g] of this.m) if (g.p.length) S.mesh(el, mat).add(g, at); return this; }
}
const len = v => Math.hypot(...v), sub = (a, b) => a.map((v, i) => v - b[i]), clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
// A squared bar along a path, upright sides; w and h may be functions of the way along (0 to 1).
export function sweep(g, path, w, h, down = 0) {
  const F = path.map((p, i) => { const a = path[Math.max(0, i - 1)], b = path[Math.min(path.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, t = i / (path.length - 1), W = (typeof w === 'function' ? w(t) : w) / 2, H = typeof h === 'function' ? h(t) : h; const s = [(b[1] - a[1]) / l * W, -(b[0] - a[0]) / l * W]; return [[p[0] + s[0], p[1] + s[1], p[2] - down], [p[0] + s[0], p[1] + s[1], p[2] + H], [p[0] - s[0], p[1] - s[1], p[2] + H], [p[0] - s[0], p[1] - s[1], p[2] - down]]; });
  for (let i = 0; i + 1 < F.length; i++) { const A = F[i], B = F[i + 1]; g.quad(A[0], B[0], B[1], A[1]); g.quad(A[1], B[1], B[2], A[2]); g.quad(A[2], B[2], B[3], A[3]); g.quad(A[3], B[3], B[0], A[0]); }
  const a = F[0], b = F.at(-1); g.quad(a[0], a[1], a[2], a[3]); g.quad(b[3], b[2], b[1], b[0]); return g;
}

// ---------- a roof ----------
// o: { L, W, z, rise, over (eaves beyond the wall line), up (lift of the corners), g (how far in the gable stands; g = W gives a hipped roof),
//      at: [x, y], turn: true (ridge along y), others: [roofs that run into this one], beasts, plain (thatch or poor tiles: no paint) }
export class Roof {
  constructor(o) { Object.assign(this, { up: .5, over: 1.2, g: 1.3, at: [0, 0], turn: false, others: [], pitch: .3, out: .28, sag: .4, beasts: 0, white: true, half: 0, fine: true }, o.far ? { pitch: .56 } : {}, o); this.R = Math.min(this.W * 1.15, this.L); }
  w(x, y, z) { return this.turn ? [this.at[0] - y, this.at[1] + x, z] : [this.at[0] + x, this.at[1] + y, z]; }
  l(X, Y) { const x = X - this.at[0], y = Y - this.at[1]; return this.turn ? [y, -x] : [x, y]; }
  lz(d, c) { const { W, rise, up, R, z, sag } = this, t = clamp(d / W, -.2); return z + rise * ((1 - sag) * t + sag * t * t) + up * clamp(1 - c / R) ** 2.3 * clamp(1 - t) ** 1.4; }
  G(s) { return s < 0 ? this.g0 ?? this.g : this.g; } // how far in the gable stands at this end of the ridge
  p(x, y, dz = 0) { const { L, W, R, out } = this, a = L - Math.abs(x), b = W - Math.abs(y), o = c => out * clamp(1 - c / R) ** 2, side = a < b && a < this.G(x); const z = side ? this.lz(a, b) : this.lz(b, a); return this.w(x + Math.sign(x) * o(b) * clamp(1 - a / W) ** 2, y + Math.sign(y) * o(a) * clamp(1 - b / W) ** 2, z + dz); }
  // Height of the tiles over a spot of the plan, or null beside the roof.
  top(X, Y) { const [x, y] = this.l(X, Y), a = this.L - Math.abs(x), b = this.W - Math.abs(y); if (a < 0 || b < 0) return null; return a < b && a < this.G(x) ? this.lz(a, b) : this.lz(b, a); }
  hid(q, slack = .1) { return this.others.some(o => { const z = o.top(q[0], q[1]); return z !== null && z > q[2] + slack; }); }
  build(K) { this.tiles(K); this.ridges(K); if (!this.thatch) this.eaves(K); return K; }
  tiles(K) {
    const { L, W, g, pitch: P } = this, tile = K.g(this.tile || 'rooftile'), end = K.g('rooftile'), H = this.far ? [[-.5, 0], [-.2, .10], [.2, .10], [.5, 0]] : this.fine ? [[-.5, 0], [-.27, .034], [-.21, .088], [0, .126], [.21, .088], [.27, .034], [.5, 0]] : [[-.5, 0], [-.22, .07], [0, .12], [.22, .07], [.5, 0]];
    const row = (f, D) => { // f(u, d) is a spot of this face: u across the row, d up the slope
      const n = Math.max(2, Math.ceil(D / (this.far ? 2.2 : this.fine ? .85 : 1.3))), at = tile.p.length / 3, keep = [];
      for (let j = 0; j <= n; j++) { const d = D * j / n, m = f(0, d); keep.push(!this.hid(m)); for (const [u, h] of H) { const q = f(u * P, d), a = f((u + .04) * P, d), b = f((u - .04) * P, d), c = f(u * P, d + .05), e = f(u * P, d - .05), U = sub(a, b), V = sub(c, e), N = [U[1] * V[2] - U[2] * V[1], U[2] * V[0] - U[0] * V[2], U[0] * V[1] - U[1] * V[0]], l = len(N) * Math.sign(N[2]) || 1, k = u ? Math.sign(u) * Math.min(1, Math.abs(u) * 4.4) * (Math.abs(u) > .45 ? 0 : 1) * .82 : 0, lu = len(U) || 1; const nn = N.map((v, i) => v / l * Math.sqrt(1 - k * k) + U[i] / lu * k); tile.vert(q[0], q[1], q[2] + h, ...nn); } }
      const m = H.length, up = (() => { const a = f(0, 0), b = f(.1, 0), c = f(0, .1); return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0; })();
      for (let j = 0; j < n; j++) if (keep[j] || keep[j + 1]) for (let i = 0; i + 1 < m; i++) { const a = at + j * m + i, b = a + 1, c = b + m, d = a + m; up ? tile.i.push(a, b, c, a, c, d) : tile.i.push(a, c, b, a, d, c); }
      if (keep[0] && !this.far) { // the end of the row: a round tile with a pattern, a hanging tile beside it
        const a = f(0, 0), b = f(0, .2), v = sub(a, b), l = Math.hypot(v[0], v[1]) || 1, o = [v[0] / l, v[1] / l], s = [-o[1], o[0]], c = [a[0] + o[0] * .02, a[1] + o[1] * .02, a[2] + .055], N = this.fine ? 12 : 6, Q = (r, i, e) => { const t = i / N * 6.2832; return [c[0] + s[0] * Math.cos(t) * r + o[0] * e, c[1] + s[1] * Math.cos(t) * r + o[1] * e, c[2] + Math.sin(t) * r]; };
        for (let i = 0; i < N; i++) { end.quad(Q(.072, i, -.06), Q(.072, i + 1, -.06), Q(.072, i + 1, .02), Q(.072, i, .02)); end.tri([c[0] + o[0] * .012, c[1] + o[1] * .012, c[2]], Q(.072, i, .02), Q(.072, i + 1, .02)); }
        const A = f(-P * .5, 0), B = f(P * .5, 0), M = f(0, 0), dip = f => [f[0] + o[0] * .02, f[1] + o[1] * .02, f[2] - .10], lift = f => [f[0] + o[0] * .02, f[1] + o[1] * .02, f[2] + .02]; const face = (p, q, r, t) => { end.quad(p, q, r, t); end.quad(t, r, q, p); }; face(dip(A), [dip(A)[0] * .75 + dip(M)[0] * .25, dip(A)[1] * .75 + dip(M)[1] * .25, dip(A)[2] + .05], [lift(A)[0] * .75 + lift(M)[0] * .25, lift(A)[1] * .75 + lift(M)[1] * .25, lift(A)[2]], lift(A)); face([dip(B)[0] * .75 + dip(M)[0] * .25, dip(B)[1] * .75 + dip(M)[1] * .25, dip(B)[2] + .05], dip(B), lift(B), [lift(B)[0] * .75 + lift(M)[0] * .25, lift(B)[1] * .75 + lift(M)[1] * .25, lift(B)[2]]);
      }
    };
    const n = Math.floor(2 * L / P), m = Math.floor(2 * W / P);
    for (const s of [-1, 1]) {
      if (this.half && s !== this.half) continue; // only one slope (a lean-to)
      for (let i = 0; i < n; i++) { const x = (i - (n - 1) / 2) * P, c = L - Math.abs(x); row((u, d) => this.face(x + u * -s, s * (W - d), 'y'), c < this.G(x) ? Math.max(.2, c) : W); }
      if (this.G(s) > .3) for (let i = 0; i < m; i++) { const y = (i - (m - 1) / 2) * P, c = W - Math.abs(y); row((u, d) => this.face(s * (L - d), y + u * s, 'x'), Math.max(.2, Math.min(this.G(s) + .25, c))); }
    }
  }
  face(x, y, k) { const { L, W, R, out } = this, a = L - Math.abs(x), b = W - Math.abs(y), o = c => out * clamp(1 - c / R) ** 2, z = k === 'x' ? this.lz(a, b) : this.lz(b, a); return this.w(x + Math.sign(x) * o(b) * clamp(1 - a / W) ** 2, y + Math.sign(y) * o(a) * clamp(1 - b / W) ** 2, z); }
  ridges(K) {
    const { L, W } = this, big = this.fine, w = this.ridge || .30, h = w * 1.35, body = K.g(this.white ? 'lime' : 'rooftile'), cap = K.g('rooftile'), XX = [-1, 1].map(s => L - this.G(s)), rise = x => .16 * Math.abs(x / Math.max(XX[x < 0 ? 0 : 1], .1)) ** 3;
    const line = (P, w, h) => { let run = []; const flush = () => { if (run.length > 1) { sweep(body, run, w, h, .1); sweep(cap, run.map(p => [p[0], p[1], p[2] + h]), w + .07, .05); sweep(cap, run.map(p => [p[0], p[1], p[2] + h + .05]), w * .62, .07); } run = []; }; for (const p of P) { if (this.hid(p, .25)) flush(); else run.push(p); } flush(); };
    if (XX[0] + XX[1] > .4) line(Array.from({ length: 13 }, (_, i) => { const x = -XX[0] + (XX[0] + XX[1]) * i / 12, p = this.p(x, 0); return [p[0], p[1], p[2] + rise(x) + .02]; }), w, h);
    const ends = [];
    for (const s of [-1, 1]) { const g = this.G(s), X = L - g, hipped = g >= W - .01, bare = g <= .3; ends.push([s * X, 0, s, 1]);
      for (const t of [-1, 1]) {
        if (!bare) { const hip = Array.from({ length: 9 }, (_, i) => { const d = .30 + (g - .30) * i / 8; return this.p(s * (L - d), t * (W - d), .06); }); line(hip, w * .86, h * .8); ends.push([s * (L - .32), t * (W - .32), Math.atan2(t, s), .62]); }
        if (this.beasts && !bare) for (let i = 0; i < this.beasts; i++) { const d = .8 + i * .36, q = this.p(s * (L - d), t * (W - d), .06 + h * .8 + .1), v = K.g('rooftile'); if (d < g - .3) { v.ball(q[0], q[1], q[2] + .08, .07, .07, .10, 7, 5); v.ball(q[0], q[1], q[2] + .22, .05, .05, .055, 7, 4); } }
        if (!hipped) { line(Array.from({ length: 7 }, (_, i) => { const d = g - .1 + (W - .15 - g) * i / 6; return this.p(s * (X - .02), t * (W - d), .06); }), w * .86, h * .8); ends.push([s * X, t * (W - g + .05), t * Math.PI / 2, .7]); }
      }
      if (!hipped) { // the wall in the gable: brick, in a frame of boards
        const x = s * (X - (bare ? .62 : .16)), n = 10, wall = K.g(this.gable || 'brick'), b = K.g('barge'), at = (y, dz) => { const p = this.p(s * (X - .01), y); return this.w(x, y, p[2] + dz); }, zb = this.lz(g, W) - .02, base = y => this.w(x, y, zb), E = W - g;
        for (let i = 0; i < (bare ? 0 : n); i++) { const a = -E + 2 * E * i / n, c = -E + 2 * E * (i + 1) / n; if (this.hid(at((a + c) / 2, -.2), .3)) continue; const q = [base(a), base(c), at(c, -.05), at(a, -.05)]; s > 0 ? wall.quad(...q) : wall.quad(q[1], q[0], q[3], q[2]); }
        if (bare) { const u = K.g('limewash'), at = (e, y) => { const p = this.p(s * (X - .01), y); return this.w(s * (X - e), y, p[2] - .07); }; for (let i = 0; i < 16; i++) { const a = -W + 2 * W * i / 16, c = -W + 2 * W * (i + 1) / 16, q = [at(1.4, a), at(1.4, c), at(.0, c), at(.0, a)]; u.quad(...q); u.quad(q[3], q[2], q[1], q[0]); } } // the underside of the roof beyond an open gable
        for (const t of [-1, 1]) for (let i = 0; i < 6; i++) { const a = t * E * i / 6, c = t * E * (i + 1) / 6, o = s * .10, q = (y, dz, e) => { const p = this.p(s * (X - .01), y); return this.w(x + e, y, p[2] + dz); }; if (this.hid(q(a, -.2, o), .3)) continue; const F = [q(a, -.42, o), q(c, -.42, o), q(c, -.04, o), q(a, -.04, o)]; b.quad(...F); b.quad(F[3], F[2], F[1], F[0]); const G = [q(a, -.42, 0), q(c, -.42, 0), q(c, -.42, o), q(a, -.42, o)]; b.quad(...G); b.quad(G[3], G[2], G[1], G[0]); }
      }
    }
    if (big && this.heads !== false) for (const [x, y, a, k] of ends) { const p = this.p(x, y, k === 1 ? .16 + h * .4 : h * .62), ang = typeof a === 'number' && k === 1 ? (a > 0 ? 0 : Math.PI) : a; if (this.hid(p, .1)) continue; K.g('rooftile').add(k === 1 ? tail() : dragon(), { x: p[0], y: p[1], z: p[2], rot: ang + (this.turn ? Math.PI / 2 : 0), s: (k === 1 ? 1 : .8) * w / .30 }); }
  }
  // Round rafters, square ones above them, lime between them, a board along the edge.
  eaves(K) {
    const { L, W, over, pitch } = this, round = K.g(this.rafter || 'rafter'), sq = K.g(this.rafter || 'rafter'), soffit = K.g('limewash'), edge = K.g(this.plain ? 'timber' : 'red'), n1 = this.far ? 3 : this.fine ? 7 : 5, step = this.far ? .9 : this.fine ? .32 : .5;
    const side = (len, deep, at) => { // at(s, d): along this edge, in from it
      const m = Math.max(2, Math.round(2 * len / step)), E = [];
      for (let i = 0; i <= m; i++) {
        const s = -len + 2 * len * i / m, c = len - Math.abs(s), k = clamp(c / (over + .5)), sg = Math.sign(s) || 1, q = (d, dz, f) => { const S = s + (f ? sg * -(1 - k) * (d) * .92 : 0), p = at(clamp(S, -len, len), d); return [p[0], p[1], p[2] + dz]; };
        E.push([q(.03, -.02, 0), q(.03, -.11, 0)]); if (c < .14 || this.hid(q(.3, -.5), -.25)) continue;
        const a = q(.42, -.235, 1), b = q(over + (k < 1 ? 0 : .7), -.235, 1); round.bar([a, b], .068, n1);
        { const v = sub(a, b), l = len3(v), o = v.map(x => x / l), u = norm([-o[1], o[0], 0]), w = [u[1] * o[2] - 0, -(u[0] * o[2]), u[0] * o[1] - u[1] * o[0]], r = .068, c0 = a.map((x, j) => x + o[j] * .012), P = (e, f) => c0.map((x, j) => x + u[j] * e * r * .76 + w[j] * f * r * .76); if (!this.plain && this.fine) K.pic('rosette', P(-1, 1), P(1, 1), P(1, -1), P(-1, -1)); else if (!this.far) round.ball(...c0, .066, .066, .066, 6, 4); }
        if (!this.single && !this.far) { const e = q(.07, -.10, 1), f = q(1.05, -.13, 1); squared(sq, f, e, .085, .095); if (!this.plain && this.fine) { const v = sub(e, f), l = len3(v), o = v.map(x => x / l), u = norm([-o[1], o[0], 0]), w = [u[1] * o[2], -u[0] * o[2], u[0] * o[1] - u[1] * o[0]], c0 = e.map((x, j) => x + o[j] * .012), P = (g, h) => c0.map((x, j) => x + u[j] * g * .042 + w[j] * h * .047); K.pic('rafterend', P(-1, 1), P(1, 1), P(1, -1), P(-1, -1)); } }
      }
      for (let i = 0; i < m; i++) { const s0 = -len + 2 * len * i / m, s1 = -len + 2 * len * (i + 1) / m; let prev = null; for (const d of [.02, .5, 1.1, over + .5, ...(this.far ? [] : [(over + .5 + deep) / 2, deep])]) { const lim = s => Math.min(d, len - Math.abs(s) + .02), P = [at(s0, lim(s0)), at(s1, lim(s1))].map(p => [p[0], p[1], p[2] - .07]); if (prev && !this.hid([P[0][0], P[0][1], P[0][2] - .4], -.25)) { const a = [prev[0], prev[1], P[1], P[0]]; soffit.quad(...a); soffit.quad(a[3], a[2], a[1], a[0]); } prev = P; } if (!this.far && len - Math.max(Math.abs(s0), Math.abs(s1)) > over - .05) { const f = (s, dz) => { const p = at(s, over + .06); return [p[0], p[1], p[2] + dz]; }, F = [f(s0, -.36), f(s1, -.36), f(s1, -.06), f(s0, -.06)]; if (!this.hid([F[0][0], F[0][1], F[0][2] - .2], -.25)) { soffit.quad(...F); soffit.quad(F[3], F[2], F[1], F[0]); } } // clay between the rafters, over the beam
        const [a, b] = [E[i], E[i + 1]]; if (!this.hid([a[0][0], a[0][1], a[0][2] - .5], -.25)) { edge.quad(a[1], b[1], b[0], a[0]); edge.quad(a[0], b[0], b[1], a[1]); } }
    };
    for (const s of [-1, 1]) { if (this.half && s !== this.half) continue; side(L, W, (x, d) => this.face(x, s * (W - d), 'y')); if (this.G(s) > .3) side(W, Math.max(this.G(s), over + .5), (y, d) => this.face(s * (L - d), y, 'x')); }
  }
}
const len3 = v => Math.hypot(v[0], v[1], v[2]) || 1, norm = v => { const l = len3(v); return v.map(x => x / l); };
export function squared(g, a, b, w, h) { const t = norm(sub(b, a)), s = norm([-t[1], t[0], 0]), u = [s[1] * t[2], -s[0] * t[2], s[0] * t[1] - s[1] * t[0]], P = (p, i, j) => p.map((v, k) => v + s[k] * i * w / 2 + u[k] * j * h / 2), A = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(q => P(a, ...q)), B = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(q => P(b, ...q)); for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; g.quad(A[j], A[i], B[i], B[j]); } g.quad(A[0], A[1], A[2], A[3]); g.quad(B[3], B[2], B[1], B[0]); return g; }

// Ornaments of fired clay: the tail that bites the ridge, and the small dragon heads on the hips. They look along +x.
let TAIL, DRAGON;
const tail = () => TAIL ||= (() => { const g = new Geo(), out = [[-.34, 0], [.16, 0], [.24, .14], [.17, .20], [.25, .30], [.30, .46], [.20, .60], [.02, .66], [-.10, .60], [-.02, .54], [.06, .50], [.05, .40], [-.06, .34], [-.22, .30], [-.36, .16]]; g.slab(out, 'x', -.10, .10); for (const s of [-1, 1]) { g.ball(.10, s * .10, .17, .045, .03, .045, 8, 5); g.ball(-.05, s * .10, .12, .10, .025, .05, 8, 5); g.bar([[.16, s * .10, .30], [.20, s * .115, .42], [.12, s * .11, .54], [0, s * .10, .59]], [.03, .035, .028, .012], 6); } g.bar([[-.04, 0, .30], [.0, 0, .46], [-.08, 0, .56]], [.035, .03, .008], 6); return g; })();
const dragon = () => DRAGON ||= (() => { const g = new Geo(); g.bar([[-.22, 0, .02], [-.05, 0, .12], [.08, 0, .20]], [.11, .12, .11], 9); g.ball(.10, 0, .24, .13, .10, .10, 10, 7); g.bar([[.14, 0, .25], [.27, 0, .27], [.34, 0, .33]], [.075, .06, .035], 8); g.bar([[.12, 0, .17], [.24, 0, .15], [.30, 0, .17]], [.055, .04, .02], 7); for (const s of [-1, 1]) { g.ball(.15, s * .075, .30, .032, .025, .032, 7, 5); g.bar([[.06, s * .05, .32], [-.03, s * .08, .42], [-.14, s * .09, .44]], [.026, .02, .006], 6); g.ball(-.02, s * .10, .20, .07, .03, .08, 7, 5); } return g; })();

// ---------- columns, beams, brackets ----------
export function column(K, x, y, z0, z1, r = .19, mat = 'column') { K.g(mat).lathe([[r * .97, z0], [r, z0 + (z1 - z0) * .35], [r * .90, z1]], 14); const g = K.g(mat), n = g.p.length, k = 3 * 14 * 2 * 4 / 2; for (let i = n - 14 * 2 * 4 * 3; i < n; i += 3) { g.p[i] += x; g.p[i + 2] -= y; } return K; }
// A stone under a column: square below, round above.
export function plinth(K, x, y, z, r = .27, h = .16) { K.box('stone', x - r * 1.25, x + r * 1.25, y - r * 1.25, y + r * 1.25, z - .3, z + h * .35); const g = K.g('stone'), a = g.p.length; g.lathe([[r * 1.12, z + h * .35], [r, z + h], [.001, z + h]], 14); for (let i = a; i < g.p.length; i += 3) { g.p[i] += x; g.p[i + 2] -= y; } return K; }
// A painted beam between two points, seen from both sides.
export function beam(K, a, b, z, h, w, name = 'beam', body = 'green') {
  const l = Math.hypot(b[0] - a[0], b[1] - a[1]), t = [(b[0] - a[0]) / l, (b[1] - a[1]) / l], n = [t[1], -t[0]], P = (s, o, q) => [a[0] + t[0] * s + n[0] * o, a[1] + t[1] * s + n[1] * o, q], g = K.g(body), o = w / 2;
  g.quad(P(0, o, z), P(l, o, z), P(l, o, z + h), P(0, o, z + h)); g.quad(P(l, -o, z), P(0, -o, z), P(0, -o, z + h), P(l, -o, z + h)); g.quad(P(0, -o, z), P(l, -o, z), P(l, o, z), P(0, o, z)); g.quad(P(0, o, z + h), P(l, o, z + h), P(l, -o, z + h), P(0, -o, z + h));
  if (name) { const e = o + .004; K.pic(name, P(0, e, z), P(l, e, z), P(l, e, z + h), P(0, e, z + h)); K.pic(name, P(l, -e, z), P(0, -e, z), P(0, -e, z + h), P(l, -e, z + h)); } return K;
}
// One arm of a bracket: straight on top, its ends cut round below, with a pale line along the edge as painters leave it.
function arm(K, along, u, half, z, h, w, mat = 'green') { const s = Math.min(.13, half * .4), sh = [[-half, z + h], [-half, z + h * .55], [-half + s * .45, z + h * .15], [-half + s, z], [half - s, z], [half - s * .45, z + h * .15], [half, z + h * .55], [half, z + h]]; const g = new Geo().slab(sh, 'x', -w / 2, w / 2); K.g(mat).add(g, along === 'x' ? { y: u } : { x: u, rot: Math.PI / 2 }); const l = new Geo().slab([[-half + .012, z + h - .022], [half - .012, z + h - .022], [half - .012, z + h], [-half + .012, z + h]], 'x', -w / 2 - .003, w / 2 + .003); K.g('ivory').add(l, along === 'x' ? { y: u } : { x: u, rot: Math.PI / 2 }); }
const soro = (K, x, y, z, s = .075) => { K.g('jade').box(x - s, x + s, y - s, y + s, z + .05, z + .10); K.g('red').box(x - s * .72, x + s * .72, y - s * .72, y + s * .72, z, z + .05); };
// A whole bracket set. It stands over the wall line, x along the wall, -y outwards. n steps out, m steps in. Height: .22 + n * .20.
export function bracket(n, m, k = 1) {
  const K = new Kit(), T = .24, H = .2; K.g('green').box(-.17, .17, -.17, .17, .09, .22); K.g('red').box(-.125, .125, -.125, .125, 0, .09);
  for (let i = 0; i < Math.max(n, m); i++) {
    const z = .16 + i * H, o = Math.min(i + 1, n) * T, q = Math.min(i + 1, m) * T; // the arm across the wall: a tongue that turns up outside
    const sh = [[-q - .06, z + .04], [-q, z], [o - .02, z], [o + .10, z + .02], [o + .24, z + .09], [o + .33, z + .20], [o + .21, z + .15], [o + .10, z + .14], [-q - .06, z + .14]]; K.g(i % 2 ? 'jade' : 'green').add(new Geo().slab(sh, 'x', -.05, .05), { rot: -Math.PI / 2 });
    K.g('redbright').add(new Geo().slab([[o + .10, z + .028], [o + .235, z + .10], [o + .30, z + .175], [o + .20, z + .13], [o + .10, z + .10]], 'x', -.054, .054), { rot: -Math.PI / 2 });
    for (let j = 0; j <= Math.min(i, n); j++) { const y = -j * T, half = .30 + .13 * Math.min(i - j, 2); arm(K, 'x', y, half, z + .04, .13, .075, (i + j) % 2 ? 'blue' : 'green'); for (const x of [-half + .07, 0, half - .07]) soro(K, x, y, z + .17); }
    for (let j = 1; j <= Math.min(i, m); j++) { const y = j * T, half = .30 + .13 * Math.min(i - j, 2); arm(K, 'x', y, half, z + .04, .13, .075, 'green'); }
  }
  return K;
}
// The lighter bracket of pavilions: one or two carved wings out of the column head.
export function wing(two = false) { const K = new Kit(), one = (z, o, mat) => { K.g(mat).add(new Geo().slab([[-.42, z + .03], [-.36, z], [.22, z], [.36, z + .02], [.50, z + .11], [.58, z + .24], [.44, z + .18], [.32, z + .19], [.24, z + .22], [-.42, z + .20]].map(([u, v]) => [u + (u > 0 ? o : 0), v]), 'x', -.05, .05), { rot: -Math.PI / 2 }); K.g('redbright').add(new Geo().slab([[.30 + o, z + .035], [.48 + o, z + .12], [.545 + o, z + .21], [.43 + o, z + .155], [.30 + o, z + .13]], 'x', -.054, .054), { rot: -Math.PI / 2 }); }; one(0, 0, 'green'); if (two) one(.2, .1, 'jade'); K.g('green').box(-.15, .15, -.15, .15, .20 + (two ? .2 : 0), .32 + (two ? .2 : 0)); return K; }
export const spread = (a, b, n) => Array.from({ length: n + 1 }, (_, i) => a + (b - a) * i / n);

// ---------- a hall: columns, beams, brackets, roof ----------
// o: { xs, ys: lines of the columns; z: floor; h: height of the columns above it; foot: how far they reach below the floor; r: their radius;
//      brackets: 'wing' | 'wings' | [steps out, steps in]; between: bracket sets between two columns; roof: options for Roof (or a list); inner: also columns
//      inside; bare: new wood without paint or tiles; plinths; ceiling }
export function hall(K, o) {
  const { xs, ys, z, h, foot = 0, r = .18, roof, bare = false, inner = false, plinths = true, skip = () => false, beams = true } = o, X0 = xs[0], X1 = xs.at(-1), Y0 = ys[0], Y1 = ys.at(-1), top = z + h, wood = bare ? 'newwood' : 'column', dap = Array.isArray(o.brackets), hb = dap ? .22 + Math.max(...o.brackets) * .20 : o.brackets === 'wings' ? .52 : .32;
  const cols = []; for (const x of xs) for (const y of ys) { if (skip(x, y) || (!inner && x > X0 && x < X1 && y > Y0 && y < Y1)) continue; cols.push([x, y]); column(K, x, y, z - foot, top, r, wood); if (plinths) plinth(K, x, y, z - foot - .16, r * 1.4); }
  if (!beams) return { cols, top, purlin: top + hb };
  const bh = Math.max(.24, r * 1.7), name = bare ? null : 'beam', body = bare ? 'newwood' : 'green', runs = []; for (const y of [Y0, Y1]) for (let i = 0; i + 1 < xs.length; i++) runs.push([[xs[i], y], [xs[i + 1], y], y === Y0 ? -1 : 1, 0]); for (const x of [X0, X1]) for (let i = 0; i + 1 < ys.length; i++) runs.push([[x, ys[i]], [x, ys[i + 1]], x === X0 ? -1 : 1, 1]);
  for (const [a, b] of runs) beam(K, a, b, top - bh, bh, .15, name, body); if (dap) for (const [a, b] of runs) beam(K, a, b, top, .13, .30, bare ? null : 'beamred', bare ? 'newwood' : 'jade'); const zb = top + (dap ? .13 : 0), zp = zb + hb;
  const stub = () => new Kit().box('green', -.16, .16, -.40, .22, .04, .26).box('redbright', -.05, .05, -.46, -.40, .08, .22), set = roof?.far ? stub() : dap ? bracket(...o.brackets) : wing(o.brackets === 'wings'), corner = dap ? bracket(...o.brackets) : set, turn = { '0-1': 0, '01': Math.PI, '1-1': -Math.PI / 2, '11': Math.PI / 2 };
  if (!bare || o.sets) { const put = (g, x, y, rot) => { for (const [mat, q] of g.m) K.g(bare ? 'newwood' : mat).add(q, { x, y, z: zb, rot }); }; for (const [x, y] of cols) { const sx = x === X0 ? -1 : x === X1 ? 1 : 0, sy = y === Y0 ? -1 : y === Y1 ? 1 : 0; if (sx && sy) { put(corner, x, y, Math.atan2(sy, sx) + Math.PI / 2); if (dap || true) { put(set, x, y, sy < 0 ? 0 : Math.PI); put(set, x, y, sx < 0 ? -Math.PI / 2 : Math.PI / 2); } } else if (sy) put(set, x, y, sy < 0 ? 0 : Math.PI); else if (sx) put(set, x, y, sx < 0 ? -Math.PI / 2 : Math.PI / 2); }
    const per = o.between ?? (dap ? 1 : 0); runs.forEach(([a, b, s, v], ri) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(0, Math.round(l / (dap ? 1.35 : 9)) - 1) || (per ? 1 : 0); for (let i = 1; i <= n; i++) put(set, a[0] + (b[0] - a[0]) * i / (n + 1), a[1] + (b[1] - a[1]) * i / (n + 1), turn[`${v}${s}`]);
      // plaster between the sets, with flowers
      const m = n + 1; for (let i = 0; i < m; i++) { const f = t => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t], p = f((i + .5) / m), w = Math.min(.95, l / m * .55), t = [(b[0] - a[0]) / l * w / 2, (b[1] - a[1]) / l * w / 2], c = (k, q) => [p[0] + t[0] * k, p[1] + t[1] * k, q], pn = (ri + i) % 2 ? 'spray' : 'spray2', nn = [(b[1] - a[1]) / l * .045, -(b[0] - a[0]) / l * .045], sh = (q, e) => [q[0] + nn[0] * e, q[1] + nn[1] * e, q[2]]; if (!bare) { K.g('limewash').quad(sh([...a, zb], 1), sh([...b, zb], 1), sh([...b, zp - .02], 1), sh([...a, zp - .02], 1)); K.g('limewash').quad(sh([...b, zb], -1), sh([...a, zb], -1), sh([...a, zp - .02], -1), sh([...b, zp - .02], -1)); K.pic(pn, sh(c(-1, zb + .02), 1.1), sh(c(1, zb + .02), 1.1), sh(c(1, zp - .06), 1.1), sh(c(-1, zp - .06), 1.1)); K.pic(pn, sh(c(1, zb + .02), -1.1), sh(c(-1, zb + .02), -1.1), sh(c(-1, zp - .06), -1.1), sh(c(1, zp - .06), -1.1)); } } }); }
  // purlins that carry the rafters, and the great beams across
  const pr = .12, out = dap ? o.brackets[0] * .24 : 0; for (const e of out ? [0, out] : [0]) { const q = (x, y) => [x + (x === X0 ? -e : x === X1 ? e : 0), y + (y === Y0 ? -e : y === Y1 ? e : 0)]; for (const [a, b] of [[[X0, Y0], [X1, Y0]], [[X1, Y0], [X1, Y1]], [[X1, Y1], [X0, Y1]], [[X0, Y1], [X0, Y0]]]) { const A = q(...a), B = q(...b), l = Math.hypot(B[0] - A[0], B[1] - A[1]), t = [(B[0] - A[0]) / l * .35, (B[1] - A[1]) / l * .35]; K.g(bare ? 'newwood' : 'green').bar([[A[0] - t[0], A[1] - t[1], zp + pr - (e ? .10 : 0)], [B[0] + t[0], B[1] + t[1], zp + pr - (e ? .10 : 0)]], pr, 9); } }
  for (const x of xs) if (o.cross !== false && !(x > X0 && x < X1 && skip(x, Y0))) beam(K, [x, Y0], [x, Y1], zp - .30, .34, .26, bare ? null : 'beam', bare ? 'newwood' : 'green');
  if (o.ceiling) { const c = .82, nx = Math.max(1, Math.round((X1 - X0) / c)), ny = Math.max(1, Math.round((Y1 - Y0) / c)); for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) { const a = X0 + (X1 - X0) * i / nx, b = X0 + (X1 - X0) * (i + 1) / nx, d = Y0 + (Y1 - Y0) * j / ny, e = Y0 + (Y1 - Y0) * (j + 1) / ny; K.pic('ceiling', [a, e, zp + .05], [b, e, zp + .05], [b, d, zp + .05], [a, d, zp + .05]); } }
  let R = null; if (roof) { const over = roof.over ?? 1.3, L = (X1 - X0) / 2 + over, W = (Y1 - Y0) / 2 + over, t = over / W, sag = roof.sag ?? .4, z0 = zp + .24 + .30 - roof.rise * ((1 - sag) * t + sag * t * t); R = new Roof({ L, W, over, z: z0, at: [(X0 + X1) / 2, (Y0 + Y1) / 2], ...roof }); if (roof.turn) { R.L = W; R.W = L; } if (o.build !== false) R.build(K); }
  return { cols, top, purlin: zp, roof: R, runs };
}
// A railing with cloud-shaped feet below the rail, between two points at floor height z.
export function railing(K, a, b, z, { h = .72, mat = 'red', posts = true } = {}) {
  const l = Math.hypot(b[0] - a[0], b[1] - a[1]), rot = Math.atan2(b[1] - a[1], b[0] - a[0]), n = Math.max(1, Math.round(l / .95)), k = new Kit(); k.box('green', 0, l, -.035, .035, 0, .10); k.box('green', 0, l, -.03, .03, h * .56, h * .56 + .06); k.g(mat).bar([[-.12, 0, h], [l + .12, 0, h]], .042, 9);
  for (let i = 0; i <= n; i++) { const x = l * i / n; k.box(mat, x - .035, x + .035, -.035, .035, 0, h - .03); if (i < n) { const m = l * (i + .5) / n, w = l / n; k.box('green', x + .04, x + w - .04, -.012, .012, .10, h * .56); k.g('jade').add(new Geo().slab([[-.10, h * .56 + .06], [.10, h * .56 + .06], [.05, h - .06], [.09, h - .035], [-.09, h - .035], [-.05, h - .06]], 'x', -.025, .025), { x: m }); for (const s of [-1, 1]) { k.g('redbright').quad([m - w * .28, s * .016, .20], [m + w * .28, s * .016, .20], [m + w * .20, s * .016, h * .44], [m - w * .20, s * .016, h * .44]); k.g('redbright').quad([m - w * .20, s * .016, h * .44], [m + w * .20, s * .016, h * .44], [m + w * .28, s * .016, .20], [m - w * .28, s * .016, .20]); } } }
  return K.add(k, { x: a[0], y: a[1], z, rot });
}
// A panel with two sides (a door, a window, a shutter) from a to b, z0 to z1.
export function leaf(K, a, b, z0, z1, name, { thick = .05, rim = 'jade', back = name, off = 0 } = {}) { const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, n = [(b[1] - a[1]) / l, -(b[0] - a[0]) / l], P = (q, e, z) => [q[0] + n[0] * e, q[1] + n[1] * e, z], t = thick / 2; K.pic(name, P(a, t + off, z0), P(b, t + off, z0), P(b, t + off, z1), P(a, t + off, z1)); K.pic(back, P(b, off - t, z0), P(a, off - t, z0), P(a, off - t, z1), P(b, off - t, z1)); const g = K.g(rim); g.quad(P(a, off - t, z0), P(a, off + t, z0), P(a, off + t, z1), P(a, off - t, z1)); g.quad(P(b, off + t, z0), P(b, off - t, z0), P(b, off - t, z1), P(b, off + t, z1)); g.quad(P(a, off + t, z1), P(b, off + t, z1), P(b, off - t, z1), P(a, off - t, z1)); g.quad(P(a, off - t, z0), P(b, off - t, z0), P(b, off + t, z0), P(a, off + t, z0)); return K; }
// Where a building stands: turns its own measures into plan ones, for shapes and for walking.
export class Frame {
  constructor(S, x, y, z = 0, rot = 0) { Object.assign(this, { S, x, y, z, rot, c: Math.cos(rot), s: Math.sin(rot) }); this.at = { x, y, z, rot }; }
  w(u, v) { return [this.x + u * this.c - v * this.s, this.y + u * this.s + v * this.c]; }
  l(x, y) { const a = x - this.x, b = y - this.y; return [a * this.c + b * this.s, -a * this.s + b * this.c]; }
  post(u, v, r, z0, z1) { this.S.post(...this.w(u, v), r, this.z + z0, this.z + z1); }
  bar(a, b, r, z0, z1) { this.S.nav.bars.push({ l: [...this.w(...a), ...this.w(...b), r], z: this.z + z0, h: this.z + z1 }); }
  // A floor of any outline: hit(u, v) gives its height in the building's own measures, or null.
  field([u0, u1, v0, v1], hit, d = .3) { field(this.S, [this.w(u0, v0), this.w(u1, v0), this.w(u1, v1), this.w(u0, v1)], (x, y) => { const z = hit(...this.l(x, y)); return z === null || z === undefined ? null : z + this.z; }, d); }
}
export function field(S, corners, hit, d = .3, more = {}) { const X = corners.map(p => p[0]), Y = corners.map(p => p[1]), x = Math.min(...X) - d, y = Math.min(...Y) - d, w = Math.ceil((Math.max(...X) - x) / d) + 2, n = Math.ceil((Math.max(...Y) - y) / d) + 2, Z = []; let low = 1e9; for (let j = 0; j < n; j++) for (let i = 0; i < w; i++) { const z = hit(x + i * d, y + j * d); Z.push(z); if (z !== null) low = Math.min(low, z); } low = Math.floor(low) - 6; S.nav.fields.push({ x, y, d, w, z: low, h: Z.map(z => z === null ? 0 : Math.round((z - low) * 100)), ...more }); }
