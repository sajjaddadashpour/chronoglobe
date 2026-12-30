// Shapes with rough edges for Shushtar: rock faces in beds, walls laid by hand, arches, tunnel mouths, mills and houses.
import { Geo, random } from '../lib.mjs';
import { clamp, curve, ease, mix, noise } from './land.mjs';

const hash = (a, b = 0) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };

// Any shape, cut into triangles no longer than `step` and pushed about a little, so that no edge is ruled. Neighbours stay joined, because every
// edge is cut by its own length alone and every point moves by its own place alone.
export function rough(g, { step = .55, amp = .035, wave = .9 } = {}) {
  const out = new Geo(), P = i => [g.p[i * 3], -g.p[i * 3 + 2], g.p[i * 3 + 1]], N = i => [g.n[i * 3], -g.n[i * 3 + 2], g.n[i * 3 + 1]], mid = (a, b) => ({ p: a.p.map((v, k) => (v + b.p[k]) / 2), n: a.n.map((v, k) => (v + b.n[k]) / 2) }), len = (a, b) => Math.hypot(a.p[0] - b.p[0], a.p[1] - b.p[1], a.p[2] - b.p[2]);
  const move = ([x, y, z]) => { const q = noise(x / wave, y / wave, z / wave), r = noise(x / wave + 31, y / wave, z / wave), t = noise(x / wave, y / wave + 57, z / wave), f = noise(x * 3.1, y * 3.1, z * 3.1) * .4; return [x + amp * (q + f), y + amp * (r + f), z + amp * .7 * (t - f)]; };
  const seen = new Map(), area = step * step; // corners of one face are shared, so that a worn face bends softly and only its edges are sharp
  const T = []; for (let i = 0; i < g.i.length; i += 3) T.push([0, 1, 2].map(k => ({ p: P(g.i[i + k]), n: N(g.i[i + k]) })));
  while (T.length) { const [a, b, c] = T.pop(), L = [len(a, b) > step, len(b, c) > step, len(c, a) > step], n = L.filter(Boolean).length; if (!n) { const q = [a, b, c].map(v => { const m = move(v.p); return m; }), u = q[1].map((v, k) => v - q[0][k]), w = q[2].map((v, k) => v - q[0][k]), f = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], l = Math.hypot(...f) || 1; out.i.push(...[a, b, c].map((v, k) => { const id = [...v.p.map(e => Math.round(e * 500)), ...v.n.map(e => Math.round(e * 8))].join(); let i = seen.get(id); if (i === undefined) { i = out.vert(...q[k], ...v.n.map(e => e * 1.2 * area)); seen.set(id, i); } const at = i * 3; out.n[at] += f[0]; out.n[at + 1] += f[2]; out.n[at + 2] -= f[1]; return i; })); continue; }
    if (n === 3) { const d = mid(a, b), e = mid(b, c), f = mid(c, a); T.push([a, d, f], [d, b, e], [f, e, c], [d, e, f]); continue; } const [x, y, z] = n === 1 ? L[0] ? [a, b, c] : L[1] ? [b, c, a] : [c, a, b] : !L[0] ? [c, a, b] : !L[1] ? [a, b, c] : [b, c, a]; // one or two long sides
    if (n === 1) { const d = mid(x, y); T.push([x, d, z], [d, y, z]); } else { const d = mid(x, y), e = mid(z, x); T.push([x, d, e], [d, y, z], [d, z, e]); } } // the long sides are x-y and z-x
  for (let i = 0; i < out.n.length; i += 3) { const l = Math.hypot(out.n[i], out.n[i + 1], out.n[i + 2]) || 1; for (let k = 0; k < 3; k++) out.n[i + k] /= l; } return out;
}

// The noise of the viewer's pictures (vnoise and hash in render.mjs), so that beds cut here lie where strata() paints them. Places: x to the east, y to the north, z up.
const F_ = v => v - Math.floor(v), H_ = (x, y) => { let a = F_(x * .1031), b = F_(y * .1031), e = a; const d = a * (b + 33.33) + b * (e + 33.33) + e * (a + 33.33); a += d; b += d; e += d; return F_((a + b) * e); };
const vn = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u *= u * (3 - 2 * u); v *= v * (3 - 2 * v); return (H_(i, j) * (1 - u) + H_(i + 1, j) * u) * (1 - v) + (H_(i, j + 1) * (1 - u) + H_(i + 1, j + 1) * u) * v; };
const beds = (x, y, z) => { const q = z + 2.2 * vn(x * .031 + 7, -y * .031 + 7) + .6 * vn(x * .16, -y * .16); return (q + .30 * Math.sin(2.1 * q)) / 1.35; };

// ---------- rock faces ----------
// A cliff along a line [x, y]. open(x, y): whether that point lies on the open side. top and foot: heights. Beds of harder stone stand out, soft ones have
// washed back. holes: tunnel mouths { x, y, z, w, h } (z: sill). back: how far the top runs back over the ground behind.
export function cliff(S, el, line, { mat = 'cliff', open, top, foot, holes = [], back = 4.5, step = .62, rise = .46, bulge = 1, seed = 0, behind = null, crag = 0, limit = null }) {
  const L = curve(line, step), n = L.length - 1, E = L.map((p, i) => { const a = L[Math.max(0, i - 2)], b = L[Math.min(n, i + 2)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; let nx = -(b[1] - a[1]) / l, ny = (b[0] - a[0]) / l; return { x: p[0], y: p[1], nx, ny }; });
  let s = 0; const votes = E.reduce((v, e) => v + (open(e.x + e.nx * 1.2, e.y + e.ny * 1.2) ? 1 : -1), 0) >= 0 ? 1 : -1; for (const e of E) { e.nx *= votes; e.ny *= votes; } // the open side lies to one hand all along
  E.forEach((e, i) => { if (i) s += Math.hypot(e.x - E[i - 1].x, e.y - E[i - 1].y); e.s = s; e.t = top(e.x, e.y, e); e.f = foot(e.x, e.y, e); }); const tall = Math.max(...E.map(e => e.t - e.f)), rows = Math.max(3, Math.ceil(tall / rise));
  const cut = (e, z, k) => { // hard beds stand out as ledges, soft ones are washed back under them; each bed has broken along upright clefts, and here and there a cave
    const Y = beds(e.x, e.y, z), i = Math.floor(Y), f = Y - i, a = H_(i, 3.7), b = H_(i + 1, 3.7), hard = mix(a, b, ease(.84, 1, f)), high = clamp((e.t - e.f) / 5, .35, 1), w = 1.1 + 2.4 * H_(i, 17.3), block = H_(Math.floor((e.s + H_(i, 5.9) * 9) / (w * 1.6)), i), cave = ease(.66, .82, vn(e.s / 7 + seed * 3, i * 2.7)) * ease(.62, .40, a);
    const o = bulge * .62 * noise(e.s / 13, z / 9, seed + 3) + crag * high * (2.1 * (hard - .5) - .45 * ease(.30, 0, f) * hard + .75 * (block - .5) - 1.5 * cave * (1 - Math.abs(2 * f - 1) ** 3)) + .16 * noise(e.s / 1.7, z / .8, seed) + .07 * noise(e.s / .7, z / .4, seed) + .10 * (1 - k) * Math.min(8, e.t - e.f) + crag * 1.3 * Math.exp(-(z - e.f) / 1.4) * vn(e.s / 5 + 3, seed) * high - .5 * ease(.88, 1, k); return limit ? Math.min(o, limit(e)) : o; };
  const out = (e, z, k) => { if (crag) return cut(e, z, k); const q = z + .9 * noise(e.s / 23, seed, 1) + .25 * noise(e.s / 5, z / 3, seed), bed = q / 1.15, i = Math.floor(bed), t = bed - i, a = hash(i, seed), b = hash(i + 1, seed), ledge = mix(a, b, ease(.74, 1, t)); // each bed stands out by its own hardness
    return bulge * (.75 * noise(e.s / 11, z / 7, seed + 3) + .62 * (ledge - .5) * clamp((e.t - e.f) / 5, .35, 1) + .20 * noise(e.s / 1.9, z / .9, seed) + .07 * noise(e.s / .7, z / .4, seed)) + .10 * (1 - k) * Math.min(8, e.t - e.f) - .5 * ease(.88, 1, k); };
  const at = (e, r) => { const k = r / rows, z = mix(e.f, e.t, k), o = out(e, z, k); return [e.x + e.nx * o, e.y + e.ny * o, z]; };
  const turn = votes > 0, g = new Geo(), m = E.length, over = [.35, 1.2, 2.6, back], P = E.map(e => { const c = []; for (let r = 0; r <= rows; r++) c.push(at(e, r)); const o0 = out(e, e.t, 1); for (const o of over) { const x = e.x + e.nx * (o0 - o), y = e.y + e.ny * (o0 - o), z = behind ? behind(x, y) : top(x, y, e); c.push([x, y, z + (o === back ? -.16 : o > 2 ? .01 : .06) + .05 * noise(x / 1.1, y / 1.1, seed + 8)]); } return c; }), R = P[0].length, V = [];
  // the mouth of a tunnel keeps a clean outline: points of the grid that fall inside it, beside one outside, move onto its edge
  const rho = (p, h) => { const d = Math.hypot(p[0] - h.x, p[1] - h.y) / (h.w / 2), v = (p[2] - h.z + .35) / (h.h + .35); return v <= 0 ? 9 : v < .55 ? d : Math.hypot(d, (v - .55) / .45); };
  const edge = new Set(); for (const h of holes) { const F = P.map(c => c.map(p => rho(p, h))); for (let i = 1; i + 1 < m; i++) for (let r = 0; r + 1 < R; r++) { if (F[i][r] >= 1 || ![[1, 0], [-1, 0], [0, 1], [1, 1], [-1, 1], [1, -1], [-1, -1], [0, -1]].some(([a, b]) => (F[i + a]?.[r + b] ?? 0) >= 1)) continue; const p = P[i][r], q = Math.max(F[i][r], .05), v = (p[2] - h.z + .35) / (h.h + .35), z0 = h.z - .35 + .55 * (h.h + .35), k = 1 / q; p[0] = h.x + (p[0] - h.x) * k; p[1] = h.y + (p[1] - h.y) * k; if (v >= .55) p[2] = z0 + (p[2] - z0) * k; edge.add(i * R + r); } for (let i = 0; i < m; i++) for (let r = 0; r < R; r++) if (F[i][r] < 1) (h.in ||= new Set()).add(i * R + r); }
  for (let i = 0; i < m; i++) for (let r = 0; r < R; r++) { const a = P[Math.max(0, i - 1)][r], b = P[Math.min(m - 1, i + 1)][r], c = P[i][Math.max(0, r - 1)], d = P[i][Math.min(R - 1, r + 1)], u = b.map((v, k) => v - a[k]), w = d.map((v, k) => v - c[k]), q = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], l = (Math.hypot(...q) || 1) * (turn ? -1 : 1); V.push(g.vert(...P[i][r], q[0] / l, q[1] / l, q[2] / l)); }
  const cap = []; const v = (i, r) => V[i * R + r]; for (let i = 0; i + 1 < m; i++) for (let r = 0; r + 1 < R; r++) { if (holes.some(h => [[i, r], [i + 1, r], [i + 1, r + 1], [i, r + 1]].every(([a, b]) => h.in?.has(a * R + b)))) continue; const a = v(i, r), b = v(i + 1, r), c = v(i + 1, r + 1), d = v(i, r + 1); const I = r > rows ? cap : g.i; turn ? I.push(a, c, b, a, d, c) : I.push(a, b, c, a, c, d); }
  const top_ = new Geo(); { const seen = new Map(); for (const i of cap) { if (!seen.has(i)) seen.set(i, top_.vert(g.p[i * 3], -g.p[i * 3 + 2], g.p[i * 3 + 1], g.n[i * 3], -g.n[i * 3 + 2], g.n[i * 3 + 1])); top_.i.push(seen.get(i)); } } S.mesh(el, mat).add(g); S.mesh(el, 'crust').add(top_); E.ledges = []; for (let i = 2; i < m - 2; i++) for (let r = 3; r < rows - 2; r++) if (g.n[V[i * R + r] * 3 + 1] > .5 && !holes.some(h => rho(P[i][r], h) < 1.6)) E.ledges.push(P[i][r]); return E; // the top is trodden earth, not bedded rock
}
// What one sees behind a mouth in the rock: a rough arched passage that runs back into the dark. way: the direction inwards.
export function tunnel(S, el, { x, y, z, w, h, way, deep = 4, mat = 'cliff', lip = 1.22 }) {
  const c = Math.cos(way), s = Math.sin(way), N = 14, M = 7, g = new Geo(), pt = (t, d) => { const q = d < .001 ? lip : d < .13 ? 1.04 : .94 - .10 * d, a = t * Math.PI * 1.18 - .09 * Math.PI, k = 1 + .10 * noise(t * 5, d * 6, x), u = -Math.cos(a) * w / 2 * q * k, up = Math.max(-.6, .52 * h + Math.sin(a) * h * .5 * q * k - (Math.sin(a) < 0 ? h : 0)); const v = Math.sin(a) <= 0 ? -.6 : up, o = -.9 + d * (deep + .9); return [x + c * o - s * u, y + s * o + c * u, z + v]; };
  g.sheet(N, M, (u, v) => pt(1 - u, v)); const back = []; for (let i = 0; i <= N; i++) back.push(pt(i / N, 1)); const m = back.reduce((q, p) => q.map((v, k) => v + p[k] / back.length), [0, 0, 0]); for (let i = 0; i < N; i++) g.tri(m, back[i + 1], back[i]); S.mesh(el, mat).add(g);
}
// Loose rock.
const boulderOf = seed => () => { const g = new Geo(); g.sheet(14, 9, (u, v) => { const a = u * Math.PI * 2, b = (v - .5) * Math.PI, f = (t, p) => Math.sign(t) * Math.abs(t) ** p, x = f(Math.cos(a), .7) * f(Math.cos(b), .6), y = f(Math.sin(a), .7) * f(Math.cos(b), .6), z = f(Math.sin(b), .7), r = 1 + .22 * noise(x * 1.2 + seed, y * 1.2, z * 1.5) + .07 * noise(x * 4, y * 4, z * 4 + seed); return [x * r * .5, y * r * .5, z * r * .5]; }, true); return g; };
export const boulder = (S, el, x, y, z, s, rnd, mat = 'loose') => { const k = Math.floor(rnd() * 4); S.put(el, mat, 'boulder' + k, boulderOf(3 + k * 5), { x, y, z, rot: rnd() * 6.28, s: [s * (1 + .5 * rnd()), s, s * (.55 + .3 * rnd())] }, null); };

// ---------- masonry ----------
// Outline of an arch over an opening w wide that springs at `spring` and is `rise` high there; point: how pointed (0 round).
export const arch = (w, spring, rise, n = 10, point = 0) => { const P = []; for (let i = 0; i <= n; i++) { const t = i / n * 2 - 1, u = -t * w / 2, k = Math.sqrt(Math.max(0, 1 - t * t)); P.push([u, spring + rise * mix(k, 1 - Math.abs(t) ** 1.55, point)]); } return P; }; // from right to left
// Upright wall from u = 0 to len with openings { u, w, spring, rise, point, sill } cut through it: a plate drawn once, given depth, thickness t.
export function wallWith(len, h, t, openings = [], { z0 = 0, crest = null } = {}) {
  const g = new Geo(), T = u => crest ? crest(u) : h;
  // columns between the sides of openings, so that no polygon has a hole
  const cuts = [...new Set([0, len, ...openings.flatMap(o => [o.u - o.w / 2, o.u + o.w / 2])])].sort((a, b) => a - b);
  for (let i = 0; i + 1 < cuts.length; i++) { const a = cuts[i], b = cuts[i + 1]; if (b - a < 1e-3) continue; const o = openings.find(q => q.u - q.w / 2 < (a + b) / 2 && q.u + q.w / 2 > (a + b) / 2);
    const piece = P => g.slab(P, 'x', 0, t);
    if (!o) { piece([[a, z0], [b, z0], [b, T(b)], [a, T(a)]]); continue; }
    if (o.sill) piece([[a, z0], [b, z0], [b, o.sill], [a, o.sill]]);
    const A = arch(o.w, o.spring, o.rise, o.n || 10, o.point || 0).map(([u, z]) => [u + o.u, z]); // over the opening: from right springing to left, then up and round
    piece([...A, [a, T(a)], [b, T(b)]].filter((q, k, L) => !k || Math.hypot(q[0] - L[k - 1][0], q[1] - L[k - 1][1]) > 1e-3)); }
  return g;
}
// A mill or a small house with thick walls. Local axes: the door looks to -y. dome: a low brick dome coated with clay.
export function building({ w = 6, d = 5, h = 3.2, t = .65, door = { w: 1.1, spring: 1.45, rise: .5 }, windows = [], back = [], sides = [], under = 2.2, parapet = .35, dome = 1, point = .5 }) {
  const walls = new Geo(), roof = new Geo(), H = h + parapet, D = door ? [{ u: w / 2 + (door.at || 0), ...door, point }] : [];
  walls.add(wallWith(w, H, t, [...D, ...windows.map(q => ({ point, ...q }))], { z0: -under }), { x: -w / 2, y: -d / 2 }); walls.add(wallWith(w, H, t, back.map(q => ({ point, ...q })), { z0: -under }), { x: -w / 2, y: d / 2 - t });
  for (const s of [-1, 1]) walls.add(wallWith(d - 2 * t, H, t, sides.filter(q => !q.on || q.on === s).map(q => ({ point, ...q })), { z0: -under }), { x: s * w / 2 + (s < 0 ? t : 0), y: -d / 2 + t, rot: Math.PI / 2 });
  const a = w / 2 - t, b = d / 2 - t; roof.sheet(14, 12, (u, v) => { const x = (u * 2 - 1) * a, y = (v * 2 - 1) * b, r = Math.hypot(x / a, y / b); return [x, y, h + .06 + dome * .95 * Math.max(0, 1 - (r / .86) ** 2) ** .62 + .03 * noise(x, y, w)]; });
  const under_ = new Geo().quad([-a, b, h - .05], [a, b, h - .05], [a, -b, h - .05], [-a, -b, h - .05]), floor = new Geo().quad([-a, -b, .04], [a, -b, .04], [a, b, .04], [-a, b, .04]);
  return { walls, roof, ceiling: under_, floor };
}
export function place(S, el, B, { x, y, z, rot = 0 }, mats, r = {}) { const o = { x, y, z, rot }; S.mesh(el, mats[0]).add(rough(new Geo().add(B.walls, o), { step: .8, amp: .045, ...r })); S.mesh(el, mats[1]).add(B.roof, o); S.mesh(el, mats[2]).add(B.ceiling, o); S.mesh(el, mats[2]).add(B.floor, o); }
// Walls of a turned building, for walking.
export function blockTurned(S, { x, y, z, rot = 0 }, w, d, t, h, doors = []) { const c = Math.cos(rot), s = Math.sin(rot), P = (u, v) => [x + u * c - v * s, y + u * s + v * c], bar = (a, b) => { const A = P(...a), B = P(...b); (S.nav.bars ||= []).push({ l: [...A, ...B, t / 2], z: z - 2, h: z + h }); }, a = w / 2 - t / 2, b = d / 2 - t / 2; bar([-a, b], [a, b]); bar([-a, -b], [-a, b]); bar([a, -b], [a, b]); let u = -a; for (const o of [...doors].sort((p, q) => p.at - q.at)) { bar([u, -b], [o.at - o.w / 2 - t / 2, -b]); u = o.at + o.w / 2 + t / 2; } bar([u, -b], [a, -b]); }

// A solid way with its own height along a line [x, y, z]: a paved top and walls down to `foot`.
export function terrace(S, el, line, half, foot, { top = 'paving', side = 'rubble', steps = 0, curb = 0, step = .8 } = {}) {
  const L = curve(line, step), n = L.length - 1, F = L.map((p, i) => { const a = L[Math.max(0, i - 1)], b = L[Math.min(n, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return { p, nx: -(b[1] - a[1]) / l, ny: (b[0] - a[0]) / l }; }), at = (i, o, z) => { const f = F[i]; return [f.p[0] + f.nx * o, f.p[1] + f.ny * o, z]; };
  const g = new Geo(), q = new Geo(); if (!steps) g.sheet(n, 4, (u, v) => { const i = Math.round(u * n), o = (v * 2 - 1) * half; return at(i, o, F[i].p[2] + .025 * noise(F[i].p[0], F[i].p[1] + o, 4) - (Math.abs(o) > half * .9 ? .03 : 0)); });
  else { let run = 0; const S_ = [0]; for (let i = 1; i <= n; i++) S_.push(run += Math.hypot(L[i][0] - L[i - 1][0], L[i][1] - L[i - 1][1])); const at2 = s => { let i = 1; while (i < n && S_[i] < s) i++; const t = clamp((s - S_[i - 1]) / (S_[i] - S_[i - 1])); return { x: mix(L[i - 1][0], L[i][0], t), y: mix(L[i - 1][1], L[i][1], t), z: mix(L[i - 1][2], L[i][2], t), nx: F[i].nx, ny: F[i].ny }; };
    const down = L[0][2] > L[n][2], k = Math.max(2, Math.round(Math.abs(L[0][2] - L[n][2]) / steps)); for (let j = 0; j < k; j++) { const a = at2(run * j / k), b = at2(run * (j + 1) / k) , hi = down ? a.z : b.z, w = half + .04 * noise(j * 3.1, 2, 7), P = (e, o, h) => [e.x + e.nx * o, e.y + e.ny * o, h], sag = o => -.035 * Math.exp(-((o / half) ** 2) * 6); const c = [-1, -.4, 0, .4, 1]; for (let m = 0; m < 4; m++) { const o0 = c[m] * w, o1 = c[m + 1] * w; g.quad(P(a, o0, hi + sag(o0)), P(b, o0, hi + sag(o0) - .01), P(b, o1, hi + sag(o1) - .01), P(a, o1, hi + sag(o1))); const e = down ? b : a, lo = hi - Math.abs(L[0][2] - L[n][2]) / k - .05; down ? g.quad(P(e, o0, lo), P(e, o1, lo), P(e, o1, hi + sag(o1) - .01), P(e, o0, hi + sag(o0) - .01)) : g.quad(P(e, o1, lo), P(e, o0, lo), P(e, o0, hi + sag(o0)), P(e, o1, hi + sag(o1))); } } }
  if (g.n.length && !steps && g.n[1] < 0) { for (let i = 0; i < g.n.length; i++) g.n[i] *= -1; for (let i = 0; i < g.i.length; i += 3) [g.i[i + 1], g.i[i + 2]] = [g.i[i + 2], g.i[i + 1]]; }
  S.mesh(el, top).add(g);
  for (const s of [-1, 1]) { const W = new Geo(), rows = steps ? 6 : 12; W.sheet(n, rows, (u, v) => { const i = Math.round(u * n), zt = F[i].p[2] + curb, zf = Math.min(zt - .2, foot(...at(i, s * half, 0))), z = mix(zf, zt, v), o = half + .12 * (zt - z) * .5 + .05 * noise(F[i].p[0] * 1.3, F[i].p[1] * 1.3, z * 1.4); return at(i, s * o, z); }); if (s > 0) { for (let i = 0; i < W.n.length; i++) W.n[i] *= -1; for (let i = 0; i < W.i.length; i += 3) [W.i[i + 1], W.i[i + 2]] = [W.i[i + 2], W.i[i + 1]]; } q.add(W); if (curb) { const C = new Geo().sheet(n, 1, (u, v) => { const i = Math.round(u * n); return at(i, s * (half - .32 + (s > 0 ? v : 1 - v) * .34), F[i].p[2] + curb); }); if (C.n[1] < 0) { for (let i = 0; i < C.n.length; i++) C.n[i] *= -1; for (let i = 0; i < C.i.length; i += 3) [C.i[i + 1], C.i[i + 2]] = [C.i[i + 2], C.i[i + 1]]; } q.add(C); const I = new Geo().sheet(n, 1, (u, v) => { const i = Math.round(u * n); return at(i, s * (half - .32), F[i].p[2] - .1 + v * (curb + .1)); }); if (s < 0) { for (let i = 0; i < I.n.length; i++) I.n[i] *= -1; for (let i = 0; i < I.i.length; i += 3) [I.i[i + 1], I.i[i + 2]] = [I.i[i + 2], I.i[i + 1]]; } q.add(I); } }
  S.mesh(el, side).add(q); return L;
}
export { hash, random };

// The stones of a waterfall: some lie at its foot where the water strikes, half under; a high, broad fall has one in its way, on which it breaks. f is the fall
// as cascades.mjs reads it, and gets the measures of that stone. lone: no stone stands in the fall itself.
export function fallStones(S, el, f, rnd, { lone = false, big = 1, mat = 'loosewet' } = {}) {
  const [x, y, z, to, dir, w, v] = f, c = Math.cos(dir), s = Math.sin(dir), H = z - to, run = v * Math.sqrt(2 * H / 9.8), at = (a, u) => [x + c * a - s * u, y + s * a + c * u];
  const n = Math.round(2 + Math.min(w, 9) * .9); for (let i = 0; i < n; i++) { const e = i < 2 ? (i ? 1 : -1) * (w / 2 + .15 + .4 * rnd()) : (rnd() - .5) * w * 1.1, a = i < 2 ? run * .5 + .5 * rnd() : run + .15 + 1.3 * rnd() ** 1.5, k = big * (i < 2 ? .7 + .5 * rnd() : .35 + .6 * rnd()); boulder(S, el, ...at(a, e), to - .10 * k + (i < 2 ? .1 : 0), k, rnd, mat); }
  if (!lone && H > 2.2 && w > 1.5) { const down = H * (.34 + .22 * rnd()), u = (rnd() - .5) * w * .42, half = Math.min(.75, w * .16 + .12), out = v * Math.sqrt(2 * down / 9.8); S.put(el, mat, 'fallstone' + Math.floor(rnd() * 2), boulderOf(Math.floor(rnd() * 2) * 7 + 4), { x: at(out * .35, u)[0], y: at(out * .35, u)[1], z: z - down - .42, rot: dir, s: [out * 1.5 + .7, half * 1.9, .95] }, null); f.splice(7, 4, down, u, half, .30); }
}
