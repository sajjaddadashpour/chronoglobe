// The plain things of any place, made with care: crooked poles, plank doors, beam ends, spouts, worn wall tops, earth heaped against a wall, tents that
// hang on their ropes, jars, mats, sacks and millstones. Every function returns a Geo in metres, or an object of them by kind of material; a seed makes
// each one a little different. Which wood, cloth or clay they are made of is the place's own choice (docs/places.md, "Plain things").
import { Geo, random } from './lib.mjs';

const mix = (a, b, t) => a + (b - a) * t, clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), ease = (a, b, v) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
const H = (i, j, k) => { const s = Math.sin(i * 127.1 + j * 311.7 + k * 74.7) * 43758.5453; return (s - Math.floor(s)) * 2 - 1; };
// Geo's bar() draws the inside of a pole: older places, and their stored light, are made that way. A new place calls outward() before it builds anything;
// from then on every bar, pole and rope shows its near side.
export function outward() {
  if (Geo.outward) return; Geo.outward = true; const bar = Geo.prototype.bar;
  Geo.prototype.bar = function (...a) { const i = this.i.length, n = this.n.length; bar.apply(this, a); for (let k = i; k < this.i.length; k += 3) [this.i[k], this.i[k + 1]] = [this.i[k + 1], this.i[k]]; for (let k = n; k < this.n.length; k++) this.n[k] = -this.n[k]; return this; };
}
export function noise(x, y = 0, z = 0) { const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), f = t => t * t * (3 - 2 * t), u = f(x - i), v = f(y - j), w = f(z - k), e = c => mix(mix(H(i, j, k + c), H(i + 1, j, k + c), u), mix(H(i, j + 1, k + c), H(i + 1, j + 1, k + c), u), v); return mix(e(0), e(1), w); }

// ---------- wood and rope ----------
// A trunk or branch from a to b: thinner at one end, never quite straight, cut roughly at both ends.
export function pole(a, b, r, { thin = .72, bend = .012, seg = 9, seed = 1, n = 0 } = {}) {
  const L = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), m = n || Math.max(3, Math.min(14, Math.round(L / .35))), P = [], R = [], off = t => L * bend * Math.sin(Math.PI * t);
  for (let i = 0; i <= m; i++) { const t = i / m; P.push([0, 1, 2].map(k => mix(a[k], b[k], t) + off(t) * noise(t * 2.3 + k * 9, seed, k))); R.push(r * mix(1, thin, t) * (1 + .09 * noise(t * L * 2.2, seed, 5))); }
  const g = new Geo().bar(P, R, seg); // both ends are closed with a flat cut
  for (const [i, s] of [[0, 1], [m, -1]]) { const c = P[i], ring = []; for (let q = 0; q < seg; q++) { const v = (i * (seg + 1) + q) * 3; ring.push([g.p[v], -g.p[v + 2], g.p[v + 1]]); } for (let q = 0; q < seg; q++) { const u = ring[q], w = ring[(q + 1) % seg]; (s > 0) !== !!Geo.outward ? g.tri(c, w, u) : g.tri(c, u, w); } }
  return g;
}
// A sawn or hewn board: a box whose corners are not quite true and whose edges are rubbed off.
export function board(x0, x1, y0, y1, z0, z1, seed = 1, off = .006) {
  const g = new Geo(), j = (q, k) => off * noise(q * 3.7 + seed * 1.3, k * 5.1, seed), c = Math.min(.006, (x1 - x0) / 5, (y1 - y0) / 5, (z1 - z0) / 5), P = {};
  const X = [x0, x1], Y = [y0, y1], Z = [z0, z1], at = (i, k, m, a) => { const e = [i ? -1 : 1, k ? -1 : 1, m ? -1 : 1], b = P[[i, k, m]] ||= [X[i] + j(i + k * 2 + m * 4, 1), Y[k] + j(i + k * 2 + m * 4, 2), Z[m] + j(i + k * 2 + m * 4, 3)]; return b.map((v, q) => v + (q === a ? 0 : c * e[q])); };
  const F = [[0, [0, 0, 0], [0, 1, 0], [0, 1, 1], [0, 0, 1], -1], [0, [1, 0, 0], [1, 1, 0], [1, 1, 1], [1, 0, 1], 1], [1, [0, 0, 0], [1, 0, 0], [1, 0, 1], [0, 0, 1], 1], [1, [0, 1, 0], [1, 1, 0], [1, 1, 1], [0, 1, 1], -1], [2, [0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0], -1], [2, [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1], 1]];
  for (const [a, p, q, r, s, w] of F) { const V = [p, q, r, s].map(v => at(...v, a)); w > 0 ? g.quad(...V) : g.quad(V[3], V[2], V[1], V[0]); }
  for (const [a, b] of [[0, 1], [1, 2], [0, 2]]) { const o = 3 - a - b; for (const s of [0, 1]) for (const t of [0, 1]) { const v = k => { const q = [0, 0, 0]; q[a] = s; q[b] = t; q[o] = k; return q; }, V = [at(...v(0), a), at(...v(0), b), at(...v(1), b), at(...v(1), a)], u = V[1].map((e, k) => e - V[0][k]), w = V[3].map((e, k) => e - V[0][k]), n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]; n[a] * (s ? 1 : -1) + n[b] * (t ? 1 : -1) > 0 ? g.quad(...V) : g.quad(V[3], V[2], V[1], V[0]); } }
  return g;
}
export const rope = (a, b, sag = .05, r = .011, seg = 5) => { const P = [], n = 8, L = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]); for (let i = 0; i <= n; i++) { const t = i / n; P.push([mix(a[0], b[0], t), mix(a[1], b[1], t), mix(a[2], b[2], t) - sag * L * 4 * t * (1 - t)]); } return new Geo().bar(P, r, seg); };

// ---------- doors, beams, spouts ----------
// A door of boards in its frame, standing in an opening w wide and h high in a wall whose outside is y = 0. ajar: how far it stands open (radians).
export function door(w, h, { seed = 1, ajar = 0, deep = .16, arch = false } = {}) {
  const g = new Geo(), rnd = random(seed * 91 + 7), n = Math.max(3, Math.round(w / .24)), leaf = new Geo(); let u = 0; const W = w - .16, cut = Array.from({ length: n }, () => .8 + .4 * rnd()), sum = cut.reduce((a, b) => a + b, 0);
  cut.forEach((c, i) => { const b = W * c / sum, t = arch ? h - .1 - .55 * w * (1 - Math.sqrt(Math.max(0, 1 - ((u + b / 2) / W * 2 - 1) ** 2))) : h - .1; leaf.add(board(u + .004, u + b - .004, -.02 + .006 * rnd(), .022, .03 + .02 * rnd(), t - .015 * rnd(), seed * 9 + i)); u += b; });
  for (const z of [.28, h * .5, h - .42]) leaf.add(board(.02, W - .02, -.055, -.018, z, z + .11, seed * 5 + z * 7)); for (const z of [.33, h * .5 + .05, h - .37]) for (let i = 0; i < n; i++) leaf.ball((i + .5) * W / n, -.058, z, .014, .010, .014, 6, 3); leaf.add(new Geo().lathe([[.052, -.008], [.060, 0], [.052, .008], [.044, 0], [.052, -.008]], 12), { x: W - .14, y: -.075, z: h * .47 }); // nail heads and a ring to pull it by
  g.add(leaf, { x: -w / 2 + .08, y: deep, rot: ajar }); const S = .09; g.add(board(-w / 2 - .01, -w / 2 + S, deep - .05, deep + .1, -.02, h, seed + 40)).add(board(w / 2 - S, w / 2 + .01, deep - .05, deep + .1, -.02, h, seed + 41)); if (!arch) g.add(board(-w / 2 - .16, w / 2 + .16, deep - .13, deep + .12, h - .10, h + .06, seed + 42)); g.add(board(-w / 2, w / 2, deep - .10, deep + .10, -.05, .035, seed + 43)); return g;
}
// A small shutter of two leaves standing open against the wall beside a window u wide, from z0 to z1.
export function shutter(u, z0, z1, seed = 1) { const g = new Geo(), h = z1 - z0; for (const s of [-1, 1]) { const l = new Geo(), b = u / 2; for (let i = 0; i < 2; i++) l.add(board(i * b / 2 + .003, (i + 1) * b / 2 - .003, -.03, -.005, 0, h - .02 * i, seed * 7 + i + s)); for (const z of [.12 * h, .78 * h]) l.add(board(.01, b - .01, -.05, -.028, z, z + .05, seed + z)); g.add(l, { x: s * u / 2 + (s < 0 ? 0 : 0), y: -.012, z: z0, rot: s > 0 ? -.22 - .3 * Math.abs(noise(seed, 3)) : Math.PI + .25 + .3 * Math.abs(noise(seed, 7)) }); } return g; }
// The ends of the roof beams, sticking out of a wall along the x axis (outside: -y). Every one has its own length, height and thickness.
export function beams(x0, x1, z, { every = .62, out = .32, r = .062, seed = 1 } = {}) { const g = new Geo(), rnd = random(seed * 53 + 3), n = Math.max(2, Math.round((x1 - x0) / every)); for (let i = 0; i < n; i++) { if (rnd() < .06) continue; const x = x0 + (i + .5) / n * (x1 - x0) + .09 * (rnd() - .5), o = out * (.55 + .75 * rnd()), k = r * (.8 + .4 * rnd()), h = z + .03 * (rnd() - .5); g.add(pole([x, .3, h], [x + .03 * (rnd() - .5), -o, h - .015], k, { seg: 8, n: 2, thin: .95, seed: seed + i })); } return g; }
// A wooden gutter that throws the rain of a flat roof clear of the wall.
export function spout(x, z, { out = .62, seed = 1 } = {}) { const g = new Geo(), w = .085, d = -.10 * out; for (const s of [-1, 1]) g.add(board(x + s * w - .014, x + s * w + .014, -out, .2, z, z + .10, seed + s)); g.add(board(x - w, x + w, -out - .02, .2, z - .025, z + .005, seed + 5)); void d; return g; }

// ---------- walls and earth ----------
// The top of a wall of clay or brick after years of rain: rounded, sunk in places, never level. top: its height; deep: how much may be gone.
export function wear(g, top, deep = .16, wave = 1.3, seed = 0) { for (let i = 0; i < g.p.length; i += 3) { const z = g.p[i + 1]; if (z < top - .5) continue; const x = g.p[i], y = -g.p[i + 2], k = ease(top - .5, top - .05, z), n = .5 + .5 * noise(x / wave + seed, y / wave, 3) + .25 * noise(x / .45, y / .45, seed); g.p[i + 1] = z - deep * k * clamp(n, 0, 1.2); } return g; }
// Earth, washed down and swept up, against the foot of a house w by d: hides the line where wall and ground meet. gaps: stretches left free, [side, from, to], side 0 is the front.
export function drift(w, d, { high = .30, wide = .85, seed = 1, down = 1.2, gaps = [] } = {}) {
  const g = new Geo(), L = 2 * (w + d), n = Math.round(L / .5), C = s => { s = (s % L + L) % L; if (s < w) return [-w / 2 + s, -d / 2, 0, -1, 0, s - w / 2]; s -= w; if (s < d) return [w / 2, -d / 2 + s, 1, 0, 1, s - d / 2]; s -= d; if (s < w) return [w / 2 - s, d / 2, 0, 1, 2, s - w / 2]; s -= w; return [-w / 2, d / 2 - s, -1, 0, 3, s - d / 2]; };
  return g.sheet(n, 4, (u, v) => { const s = (1 - u) * L, [x, y, , , side, t] = C(s), r = Math.max(.5 * w, .5 * d), hx = x / (w / 2), hy = y / (d / 2), c = Math.max(Math.abs(hx) ** 6, Math.abs(hy) ** 6), nx = Math.sign(hx) * Math.abs(hx) ** 5, ny = Math.sign(hy) * Math.abs(hy) ** 5, l = Math.hypot(nx, ny) || 1, k = .55 + .45 * noise(s / 1.7, seed, 1) + .2 * noise(s / .6, seed, 2), free = gaps.some(([a, p, q]) => a === side && t > p && t < q) ? .12 : 1, o = Math.min(v, .75) * wide * (.7 + .5 * k) + (v > .8 ? down * 1.5 : 0), h = high * k * free; void r; void c; return [x - nx / l * .05 + nx / l * o, y - ny / l * .05 + ny / l * o, v < .3 ? h * (1 - v * 1.3) : v < .6 ? h * .36 : v < .9 ? .015 - .03 * k : -down]; }, true);
}
// Bricks set on end round an arch: P is its outline, [u, z] from one springing to the other. They stand out of the wall's face (y = 0) by `out`.
export function voussoirs(P, { deep = .42, out = .035, thick = .10, gap = .012, seed = 1 } = {}) { const g = new Geo(); let run = 0; const S = [0]; for (let i = 1; i < P.length; i++) S.push(run += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); const at = s => { let i = 1; while (i < P.length - 1 && S[i] < s) i++; const t = clamp((s - S[i - 1]) / (S[i] - S[i - 1])), a = P[i - 1], b = P[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; let n = [(b[1] - a[1]) / l, -(b[0] - a[0]) / l]; return [mix(a[0], b[0], t), mix(a[1], b[1], t), n]; }, m = Math.round(run / thick), c = P.reduce((q, p) => [q[0] + p[0] / P.length, q[1] + p[1] / P.length], [0, 0]);
  for (let i = 0; i < m; i++) { const a = at(run * i / m + gap / 2), b = at(run * (i + 1) / m - gap / 2), k = deep * (1 + .05 * noise(i * 1.7, seed)), o = out * (1 + .5 * noise(i * 2.3, seed, 4)), up = q => { const s = (q[2][0] * (q[0] - c[0]) + q[2][1] * (q[1] - c[1])) < 0 ? -1 : 1; return [q[0] + q[2][0] * s * k, q[1] + q[2][1] * s * k]; }, A = up(a), B = up(b), f = (p, y) => [p[0], y, p[1]], Q = [f(a, -o), f(b, -o), f(B, -o), f(A, -o)], turn = (b[0] - a[0]) * (A[1] - a[1]) - (b[1] - a[1]) * (A[0] - a[0]) > 0; turn ? g.quad(...Q) : g.quad(Q[3], Q[2], Q[1], Q[0]); const E = [f(a, .02), f(b, .02), f(B, .02), f(A, .02)]; for (let e = 0; e < 4; e++) { const p = (e + 1) % 4; turn ? g.quad(E[e], E[p], Q[p], Q[e]) : g.quad(Q[e], Q[p], E[p], E[e]); } }
  return g; }

// ---------- a tent on its ropes ----------
// Woven strips sewn side by side, over a ridge that sags between its poles; the edge is held up by ropes and hangs between them. The door looks to -y.
export function tent({ l = 5, w = 3.8, h = 2.05, eave = .72, seed = 1, open = .8, strips = 6 } = {}) {
  const cloth = new Geo(), wood = new Geo(), line = new Geo(), rnd = random(seed * 37 + 5), q = 4, N = (a, b) => noise(a + seed * 3.1, b, seed), ridge = y => { const t = (y / l + .5) * 2, f = Math.abs(t - Math.round(t)) * 2; return h - .15 * Math.sin(Math.PI * Math.min(1, Math.abs(f))) * .9 + .02 * N(y, 1); };
  const gy = Array.from({ length: q }, (_, i) => -l / 2 + .25 + i * (l - .5) / (q - 1)), hang = y => { let a = 1e9; for (const p of gy) a = Math.min(a, Math.abs(y - p)); return ease(0, (l - .5) / (q - 1) / 2, a); };
  const roof = (s, y, t) => { const zr = ridge(y), d = hang(y), e = eave - .17 * d, x = t * (w / 2 + .1 - .16 * d), sag = Math.sin(Math.PI * t) * (.16 + .06 * d) + .012 * N(y * 4, t * 3) + .02 * Math.sin((y / l + .5) * strips * Math.PI * 2) * t * .5, q_ = ((((y / l + .5) * strips) % 1 + 1) % 1 - .5) / .03, seam = -.012 * Math.exp(-(q_ * q_)); return [s * x, y + .03 * N(t * 3, y), mix(zr, e, t ** .94) - sag + seam]; };
  for (const s of [-1, 1]) { cloth.sheet(strips * 6, 12, (u, v) => roof(s, (s > 0 ? u : 1 - u) * l - l / 2, 1 - v));
    cloth.sheet(strips * 6, 5, (u, v) => { const y = (s > 0 ? u : 1 - u) * l - l / 2, a = roof(s, y, 1), t = 1 - v, fold = .05 * Math.sin(y * 7.3 + 2 * N(y, 2)) + .03 * N(y * 5, 7); return [a[0] - s * .01 + s * t * (.08 + fold), a[1], mix(a[2] + .006, -.10, t)]; }); }
  // the back, and the front with its two flaps drawn aside
  const end = (y0, dir, part) => { for (const s of [-1, 1]) cloth.sheet(12, 10, (u, v) => { const k = s * dir > 0 ? u : 1 - u, a = roof(s, y0, k), z = mix(-.08, a[2] + .006, v), pull = part * (1 - v) ** .8 * (1 - k) * .92, x = a[0] + s * pull * (w / 2) * .72, f = .06 * Math.sin(k * 17 + seed) * (1 - v * .7) * (.5 + part); return [x, mix(y0 + dir * (.03 + f + .16 * (1 - v) * part), a[1] - dir * .01, v ** 6), z]; }); };
  end(-l / 2 + .02, -1, open); end(l / 2 - .02, 1, 0);
  for (const y of [-l / 2 + .02, 0, l / 2 - .02]) wood.add(pole([.03 * N(y, 5), y, -.35], [.02 * N(y, 6), y, ridge(y) + (y ? .16 : 0)], .036, { seed: seed + y, thin: .8 }));
  for (const s of [-1, 1]) for (const y of gy) { const a = roof(s, y, 1), far = .95 + .35 * rnd(), p = [a[0] + s * far, y + .2 * (rnd() - .5), 0]; line.add(rope([a[0], a[1], a[2]], [p[0], p[1], .07], .015)); wood.add(pole([p[0] - s * .06, p[1], -.2], [p[0] + s * .05, p[1], .15], .022, { seed: seed + y, seg: 6, n: 2 })); }
  for (const e of [-1, 1]) { const p = [.2 * (rnd() - .5), e * (l / 2 + 1.7 + .3 * rnd()), 0]; line.add(rope([0, e * (l / 2 - .02), ridge(e * l / 2) + .08], [p[0], p[1], .07], .02, .014)); wood.add(pole([p[0], p[1] - e * .06, -.2], [p[0], p[1] + e * .05, .16], .025, { seed: seed + e, seg: 6, n: 2 })); }
  return { cloth, wood, rope: line };
}

// ---------- things people leave about ----------
export function jar(h = .6, r = .22, seed = 1) { const g = new Geo(), P = [[.10, 0], [.42, .02], [.78, .22], [1, .48], [.93, .68], [.62, .84], [.42, .90], [.40, .95], [.52, 1], [.46, 1.005], [.33, .95], [.33, .85], [0, .80]]; const S = 20; g.sheet(S, P.length - 1, (u, v) => { const [a, z] = P[Math.round(v * (P.length - 1))], t = u * 6.2832, k = r * a * (1 + .02 * noise(Math.cos(t) * 2, Math.sin(t) * 2, z * 3 + seed)); return [Math.cos(t) * k, Math.sin(t) * k, z * h]; }, true); return g; }
export function basket(r = .24, h = .26, seed = 1) { const g = new Geo(), P = []; const n = 9; for (let i = 0; i <= n; i++) { const t = i / n; P.push([r * (.72 + .28 * t ** .7) + (i % 2 ? .008 : 0), h * t]); } P.push([r * .95, h], [r * .7, .05], [0, .04]); g.sheet(26, P.length - 1, (u, v) => { const [a, z] = P[Math.round(v * (P.length - 1))], t = u * 6.2832, k = a * (1 + .025 * noise(Math.cos(t) * 1.5, Math.sin(t) * 1.5, seed)) + .004 * Math.sin(t * 26); return [Math.cos(t) * k, Math.sin(t) * k, z]; }, true); return g; }
export function mat(w = 1.8, l = 1.1, seed = 1) { return new Geo().sheet(16, 10, (u, v) => { const x = (u - .5) * w, y = (v - .5) * l, e = Math.min(u, 1 - u, v, 1 - v); return [x, y + .02 * noise(x * 2, seed), .022 + .012 * noise(x * 2.3, y * 2.3, seed) + (e < .03 ? -.02 : 0) + .09 * ease(.92, 1, u) * (.5 + .5 * noise(y * 2, seed))]; }); }
// A full sack, tied at the neck, sunk where it stands and creased where it is tied.
export function sack(h = .78, r = .27, seed = 1) { return new Geo().sheet(28, 18, (u, v) => { const a = u * 6.2832, c = Math.cos(a), s = Math.sin(a), body = v < .80 ? Math.sin(Math.min(1, v / .80 * 1.02 + .14) * Math.PI * .93) ** .42 : v < .88 ? mix(.46, .17, ease(.80, .88, v)) : mix(.17, .42, ease(.88, 1, v)), crease = .035 * Math.sin(a * 9 + seed) * ease(.55, .86, v) + .05 * noise(c * 1.6, s * 1.6, v * 4 + seed) + .02 * noise(c * 4, s * 4, v * 9), k = r * (body + crease * (v < .02 ? 0 : 1)) * (v < .01 ? .0 : 1); return [c * k * 1.05, s * k * .82, h * (v < .8 ? v : .8 + (v - .8) * .95) - .012 * Math.max(0, 1 - v * 9)]; }, true)
  .sheet(18, 2, (u, v) => { const a = -u * 6.2832, q = r * .30 * v; return [Math.cos(a) * q * 1.05, Math.sin(a) * q * .82, h * .905 + .02 * noise(q * 30, a, seed) * (1 - v)]; }, true); } // the mouth is stuffed with cloth: one does not look down into nothing
export function firewood(n = 9, len = .8, seed = 1) { const g = new Geo(), rnd = random(seed * 17 + 1), wide = Math.ceil((Math.sqrt(8 * n + 1) - 1) / 2); let k = 0; for (let row = 0; k < n; row++) for (let i = 0; i < Math.max(1, wide - row) && k < n; i++, k++) { const x = (i - (wide - 1 - row) / 2) * .115 + .02 * rnd(), z = .05 + row * .095; g.add(pole([x, -len / 2 + .12 * rnd(), z], [x + .05 * (rnd() - .5), len / 2 + .12 * rnd(), z + .02 * rnd()], .038 + .018 * rnd(), { seg: 7, seed: seed + k, n: 3 })); } return g; }

// ---------- a hand mill's or water mill's stones ----------
// The upper stone has a hand's breadth of worn furrows, a chipped rim and an eye for the grain; the lower one lies in a ring of boards or clay.
export function millstones(r = .62, seed = 1) {
  const g = new Geo(), S = 72, chip = (a, z) => -.018 * ease(.35, .8, noise(Math.cos(a) * 5 + seed, Math.sin(a) * 5, z * 9)) + .006 * noise(Math.cos(a) * 11, Math.sin(a) * 11, z * 12), ring = P => g.sheet(S, P.length - 1, (u, v) => { const [q, z, k = 1] = P[Math.round(v * (P.length - 1))], a = u * 6.2832, d = q > r * .8 ? chip(a, z) * k : 0; return [Math.cos(a) * (q + d), Math.sin(a) * (q + d), z + (q > r * .25 && q < r * .95 && P.top ? -.006 * (.5 + .5 * Math.sin(a * 16 + q * 9)) + .004 * noise(Math.cos(a) * q * 14, Math.sin(a) * q * 14, seed) : 0)]; }, true);
  ring([[r * 1.0, 0], [r * 1.03, .02], [r * 1.03, .06], [r * 1.02, .12], [r * 1.0, .15], [r * .96, .158]]); const T = [[r * .95, .166], [r * .985, .172], [r * 1.0, .20], [r * 1.0, .25], [r * .995, .30], [r * .97, .325], [r * .92, .338], [r * .8, .342], [r * .62, .346], [r * .45, .35], [r * .3, .352], [r * .22, .345], [r * .185, .30], [r * .18, .18], [0, .17]]; T.top = true; ring(T);
  return g;
}
