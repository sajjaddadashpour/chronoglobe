// Shapes that every building here is made of: poles, beams, boards, shingles and thatch. Local axes: u along, v across, z up.
import { Geo, random } from '../lib.mjs';
import { noise } from '../teotihuacan/hand.mjs';

export { noise };
export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), mix = (a, b, t) => a + (b - a) * t, ease = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const lerp = (p, q, t) => p.map((v, i) => v + (q[i] - v) * t), sub = (a, b) => a.map((v, i) => v - b[i]), cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit = a => { const l = Math.hypot(...a) || 1; return a.map(v => v / l); };
export const toLine = (p, x, y, shut = false) => { let d = 1e9; for (let i = 0, n = p.length - (shut ? 0 : 1); i < n; i++) { const a = p[i], b = p[(i + 1) % p.length], ux = b[0] - a[0], uy = b[1] - a[1], t = clamp(((x - a[0]) * ux + (y - a[1]) * uy) / (ux * ux + uy * uy || 1)); d = Math.min(d, Math.hypot(x - a[0] - ux * t, y - a[1] - uy * t)); } return d; };
export const inside = (p, x, y) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > y) !== (p[j][1] > y) && x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; };

// lib's bar() turns its faces inwards; this turns them out again and closes the ends.
export const pole = (path, r, seg = 7) => { const g = new Geo().bar(path, r, seg); for (let i = 0; i < g.i.length; i += 3) [g.i[i + 1], g.i[i + 2]] = [g.i[i + 2], g.i[i + 1]]; for (let i = 0; i < g.n.length; i++) g.n[i] = -g.n[i]; return g; };
export function log(g, a, b, r, seg = 7, r2 = r) { // round timber with cut ends
  g.add(pole([a, b], [r, r2], seg)); const d = unit(sub(b, a)), s = unit(cross(d, Math.abs(d[2]) > .9 ? [1, 0, 0] : [0, 0, 1])), q = cross(s, d);
  for (const [p, R, w] of [[a, r, -1], [b, r2, 1]]) { const P = Array.from({ length: seg }, (_, i) => { const t = i / seg * Math.PI * 2, c = Math.cos(t) * R, k = Math.sin(t) * R; return p.map((v, j) => v + s[j] * c + q[j] * k); }), id = P.map(v => g.vert(...v, ...d.map(e => e * w))), n = cross(sub(P[1], P[0]), sub(P[2], P[0])), f = n[0] * d[0] + n[1] * d[1] + n[2] * d[2] > 0 === w > 0; for (let i = 1; i + 1 < seg; i++) g.i.push(id[0], f ? id[i] : id[i + 1], f ? id[i + 1] : id[i]); }
  return g;
}
export function block(g, c, u, v, w) { // a block at any angle: centre and three half axes (right-handed)
  const P = (a, b, d) => c.map((q, i) => q + u[i] * a + v[i] * b + w[i] * d), F = (a, b, d, e) => g.quad(a, b, d, e);
  F(P(-1, -1, 1), P(1, -1, 1), P(1, 1, 1), P(-1, 1, 1)); F(P(-1, 1, -1), P(1, 1, -1), P(1, -1, -1), P(-1, -1, -1)); F(P(-1, -1, -1), P(1, -1, -1), P(1, -1, 1), P(-1, -1, 1)); F(P(1, 1, -1), P(-1, 1, -1), P(-1, 1, 1), P(1, 1, 1)); F(P(-1, 1, -1), P(-1, -1, -1), P(-1, -1, 1), P(-1, 1, 1)); F(P(1, -1, -1), P(1, 1, -1), P(1, 1, 1), P(1, -1, 1)); return g;
}
export function beam(g, a, b, w, h, up = [0, 0, 1]) { // squared timber from a to b
  const d = sub(b, a), l = Math.hypot(...d), t = d.map(v => v / l); let s = cross(up, t); if (Math.hypot(...s) < .05) s = cross([1, 0, 0], t); s = unit(s); const q = cross(t, s); return block(g, lerp(a, b, .5), t.map(v => v * l / 2), s.map(v => v * w / 2), q.map(v => v * h / 2));
}
export const frame = ([cx, cy, L, W, deg], z = 0) => { const a = deg * Math.PI / 180, c = Math.cos(a), s = Math.sin(a); return { at: (u, v, h = 0) => [cx + u * c - v * s, cy + u * s + v * c, z + h], back: (x, y) => [(x - cx) * c + (y - cy) * s, -(x - cx) * s + (y - cy) * c], rot: a, x: cx, y: cy, z, L, W, c, s }; };
export const turned = f => ({ x: f.x, y: f.y, z: f.z, rot: f.rot });

// Shingles on a sloping four-sided face: A, B along the eave (left to right as seen from outside), C, D along the top (right to left).
// `give(k)` hands out the shapes they go to, so that neighbours can differ in colour. Each is lifted at its lower end; `round` cuts scallops.
export function shingles(give, A, B, C, D, { w = .13, h = .20, round = true, lift = .020, seed = 1, sink = 0, skip = null } = {}) {
  const N = unit(cross(sub(B, A), sub(lerp(D, C, .5), A))), up = Math.hypot(...sub(lerp(D, C, .5), lerp(A, B, .5))), rows = Math.max(1, Math.round(up / h)), q = random(seed);
  for (let j = 0; j < rows; j++) {
    const t = j / rows, L = lerp(A, D, t), R = lerp(B, C, t), top = Math.min(1, t + 1.25 / rows), L2 = lerp(A, D, top), R2 = lerp(B, C, top), wide = Math.hypot(...sub(R, L)); if (wide < .05) continue;
    const n = Math.max(1, Math.round(wide / w)), off = (j % 2) * .5;
    for (let i = -(j % 2); i < n; i++) {
      const u0 = clamp((i + off) / n), u1 = clamp((i + 1 + off) / n); if (u1 - u0 < .1 / n) continue; const g = give(q()), e = .05 / n, a = u0 + e * q(), b = u1 - e * q(), d = lift * (.6 + .8 * q()), y = (q() - .5) * .22 / rows, P = (u, v, o) => { const l = lerp(lerp(A, D, v), lerp(B, C, v), u); return l.map((c, k) => c + N[k] * o); };
      if (skip && skip(P((a + b) / 2, t, 0))) continue; const m = [N[0], N[1], N[2] + .12 * (q() - .3)], V = p => g.vert(...p, ...unit([m[0] + .1 * (q() - .5), m[1] + .1 * (q() - .5), m[2]])), lo = Math.max(0, t + y);
      const F = round ? [P(a, lo + .30 / rows, d * .8), P(mix(a, b, .22), lo + .06 / rows, d), P(mix(a, b, .5), lo, d), P(mix(a, b, .78), lo + .06 / rows, d), P(b, lo + .30 / rows, d * .8), P(b, top, .002), P(a, top, .002)] : [P(a, lo, d), P(b, lo + (q() - .5) * .06 / rows, d), P(b, top, .002), P(a, top, .002)];
      const id = F.map(V); for (let k = 1; k + 1 < id.length; k++) g.i.push(id[0], id[k], id[k + 1]);
      if (!round) { const o = g.vert(...F[0], ...N.map(v => -v * .2 + 0)), O = [F[0], F[1], P(b, lo, 0), P(a, lo, 0)]; g.quad(O[3], O[2], O[1], O[0]); void o; }
    }
  }
}
// The plain slope under the shingles, and the soffit of an eave.
export const slope = (g, A, B, C, D) => { const s = (p, q) => Math.hypot(...sub(p, q)); return s(C, D) < .02 ? g.tri(A, B, C) : g.quad(A, B, C, D); };

// A hipped roof over a rectangle L x W with an overhang: the four faces, as corners from the outside. z: height of the eave line.
export function hipped(L, W, z, over, rise, hip = .55) { const a = L / 2 + over, b = W / 2 + over, r = Math.max(.02, a - b * (2 * hip)), t = z + rise, E = [[-a, -b, z], [a, -b, z], [a, b, z], [-a, b, z]], R = [[-r, 0, t], [r, 0, t]]; return [[E[0], E[1], R[1], R[0]], [E[1], E[2], R[1], R[1]], [E[2], E[3], R[0], R[1]], [E[3], E[0], R[0], R[0]]]; }

// Reed thatch over a rectangle: one skin with rounded hips and ridge, a thick cut edge, and a dark underside.
// Laid in courses from the eave up: each ends in a ragged step, and one skin runs from the wall round the thick cut edge to the ridge. uv: metres round the roof and up the slope (material `reed`).
export function thatch(L, W, z, over, rise, thick = .32, seed = 1) {
  const g = new Geo(), a = L / 2 + over, b = W / 2 + over, r = a - b * 1.05, H = (x, y) => { const e = Math.min(b - Math.abs(y), (a - Math.abs(x)) * (b / (a - r))) / b; return rise * (1 - (1 - clamp(e)) ** 1.10); };
  const c = .9, q = [[-a + c, -b], [a - c, -b], [a - c * .30, -b + c * .30], [a, -b + c], [a, b - c], [a - c * .30, b - c * .30], [a - c, b], [-a + c, b], [-a + c * .30, b - c * .30], [-a, b - c], [-a, -b + c], [-a + c * .30, -b + c * .30]], l = q.map((v, i) => Math.hypot(q[(i + 1) % 12][0] - v[0], q[(i + 1) % 12][1] - v[1])), all = l.reduce((x, y) => x + y);
  const rim = t => { let k = 0, o = all * (((t % 1) + 1) % 1); while (o > l[k] && k < 11) o -= l[k++]; const p = lerp(q[k], q[(k + 1) % 12], o / l[k]); return p; }, soft = t => { const d = .012, A = rim(t - d), B = rim(t), C = rim(t + d); return [(A[0] + 2 * B[0] + C[0]) / 4, (A[1] + 2 * B[1] + C[1]) / 4]; };
  const inner = (e, v) => [mix(e[0], clamp(e[0], -r, r), v), mix(e[1], 0, v)], N = Math.round(all / .22), slope = Math.hypot(b, rise), rows = Math.round(slope / .42), n2 = (x, y, k) => noise(x / k, y / k, seed);
  const line = [[.32, -.30, 0], [.10, -.16, 0], [.012, -.06, .3], [-.018, .04, 1], [-.022, .16, 1], [.0, thick * .72, .8]]; for (let k = 0; k < rows; k++) for (const [t, o] of [[.02, .030], [.30, .022], [.70, .010], [.97, .0]]) line.push([(k + t) / rows * .985, o, 2, k]); line.push([1, .02, 2, rows]);
  const along = (e, x, y) => { const k = Math.min(b - Math.abs(e[1]), (a - Math.abs(e[0]))) === b - Math.abs(e[1]); return k ? e[1] < 0 ? x : 2 * (a + b) - x : e[0] > 0 ? a + b + y : 3 * a + 3 * b - y; }; // straws lie straight up each slope, not squeezed towards the ridge
  const T = []; g.sheet(N, line.length - 1, (u, v) => { const [t, o, kind, k = 0] = line[Math.round(v * (line.length - 1))], e = soft(u), ragged = kind === 2 ? .030 * noise(u * all * 2.6, k * 7.3, seed) + .016 * noise(u * all * 7, k * 3.1, seed) : .012 * noise(u * all * 1.4, seed, o * 9) * Math.min(1, kind), s = kind === 2 ? clamp(t + ragged * (t < .98 ? 1 : 0)) : t, [x, y] = inner(e, s); T.push(kind === 2 ? along(e, x, y) : u * all, kind === 2 ? t * slope : -.6 + kind * .1 + o); const w = .06 * n2(x, y, 1.4) + .02 * n2(x, y, .4); return [x, y, kind === 2 ? z + thick + H(x, y) + o + w : z + (kind ? H(x, y) * 0 : H(x, y) * .9) + (kind ? o + ragged : .02 + o * .1) + (kind ? w * .5 : 0)]; }, true);
  g.t = T; return { geo: g, ridge: r, top: z + thick + rise, at: (x, y) => z + thick + H(x, y) + .05 };
}
// A round-ended opening is drawn with these: half width at height z (0 at the sill) of a window w wide and h high with clipped corners.
export const arched = (w, h) => z => z > h - w * .28 ? w / 2 - (z - h + w * .28) * .85 : w / 2;
// A flame whose foot stands at z. The viewer draws every flame of a scene at one size, `flame` in site.json: .06 for candles, .6 in the ruin.
export const flame = (S, el, x, y, z, k = .06) => { const up = 1 + (1 - k) * .42; S.put(el, 'flame', 'flame', () => new Geo().lathe([[.0001, up], [.004, up + .004], [.0001, up + .012]], 6), { x, y, z: z - up, rot: 0 }); };
