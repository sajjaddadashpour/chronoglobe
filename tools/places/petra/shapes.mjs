// Carved shapes that several buildings share: mouldings, columns, floral capitals, leafy friezes.
import { Geo } from '../lib.mjs';
import { noise } from '../teotihuacan/hand.mjs';

export const outward = (g, v = 0, i = 0) => { for (; v < g.p.length; v++) g.n[v] *= -1; for (; i < g.i.length; i += 3) [g.i[i + 1], g.i[i + 2]] = [g.i[i + 2], g.i[i + 1]]; return g; };
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), step = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };

// Rounded profiles for mouldings, as [out, up] from the wall, from the bottom to the top.
const arc = (x0, z0, x1, z1, bulge, n = 5) => Array.from({ length: n + 1 }, (_, i) => { const t = i / n, h = Math.sin(t * Math.PI) * bulge; return [x0 + (x1 - x0) * t + h * (z1 - z0), z0 + (z1 - z0) * t - h * (x1 - x0)]; });
export const PROFILE = {
  architrave: h => [[0, 0], [0, h * .30], [.035, h * .30], [.035, h * .62], [.07, h * .62], [.07, h * .88], ...arc(.07, h * .88, .16, h, .25, 3), [0, h]],
  cornice: h => [[0, 0], ...arc(0, 0, .12, h * .16, .2, 3), [.12, h * .40], [.42, h * .42], [.42, h * .60], ...arc(.42, h * .60, .50, h * .66, .2, 2), ...arc(.50, h * .66, .66, h * .96, -.28, 5), [.66, h], [0, h]],
  base: h => [[.14, 0], [.14, h * .3], ...arc(.14, h * .3, .13, h * .52, .5, 4), ...arc(.08, h * .52, .06, h * .74, -.3, 3), ...arc(.07, h * .74, 0, h, .5, 4)],
};
export const scaled = (p, k) => p.map(([a, b]) => [a * k, b]);

// Draw a profile along a path seen from above. The outside lies to the right of the way one goes.
export function sweep(g, path, z, profile, { shut = false } = {}) {
  const n = path.length, dir = (a, b) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[1] - a[1]) / l, -(b[0] - a[0]) / l]; }, P = path.map((p, i) => { const a = i || shut ? dir(path[(i + n - 1) % n], p) : null, b = i < n - 1 || shut ? dir(p, path[(i + 1) % n]) : null; if (!a || !b) return a || b; const k = 1 + a[0] * b[0] + a[1] * b[1]; return [(a[0] + b[0]) / k, (a[1] + b[1]) / k]; });
  const at = (i, j) => { const q = i % n; return [path[q][0] + P[q][0] * profile[j][0], path[q][1] + P[q][1] * profile[j][0], z + profile[j][1]]; };
  for (let i = 0; i < (shut ? n : n - 1); i++) for (let j = 0; j + 1 < profile.length; j++) { if (Math.hypot(profile[j + 1][0] - profile[j][0], profile[j + 1][1] - profile[j][1]) < 1e-5) continue; g.quad(at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)); }
  return g;
}
// The same for a sloping cornice that faces -y: from (x0, z0) to (x1, z1) in the plane y, cut upright at its ends.
export function rake(g, x0, z0, x1, z1, y, profile, ends = true) {
  const p = (e, j) => [e ? x1 : x0, y - profile[j][0], (e ? z1 : z0) + profile[j][1]]; for (let j = 0; j + 1 < profile.length; j++) g.quad(p(0, j), p(1, j), p(1, j + 1), p(0, j + 1));
  if (ends) for (const e of [0, 1]) { const c = [e ? x1 : x0, y, (e ? z1 : z0) + profile.at(-1)[1] / 2]; for (let j = 0; j + 1 < profile.length; j++) e ? g.tri(c, p(e, j), p(e, j + 1)) : g.tri(c, p(e, j + 1), p(e, j)); } return g;
}
export function teeth(g, path, z, { w = .11, gap = .09, h = .13, d = .12 } = {}) { // dentils
  for (let i = 0; i + 1 < path.length; i++) { const [a, b] = [path[i], path[i + 1]], l = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / l, uy = (b[1] - a[1]) / l, n = Math.floor(l / (w + gap)); for (let k = 0; k < n; k++) { const s = (l - n * (w + gap) + gap) / 2 + k * (w + gap), q = (t, o, zz) => [a[0] + ux * t + uy * o, a[1] + uy * t - ux * o, zz], c = [q(s, 0, z), q(s + w, 0, z), q(s + w, d, z), q(s, d, z)], e = c.map(v => [v[0], v[1], z + h]); g.quad(c[3], c[2], e[2], e[3]); g.quad(c[0], c[3], e[3], e[0]); g.quad(c[2], c[1], e[1], e[2]); g.quad(c[0], c[1], c[2], c[3]); } }
  return g;
}

// A plate of carving: depth(u, v) in metres in front of the plane, u and v in metres. at(u, v, d) gives the point.
export function relief(g, w, h, cell, depth, at) { const nu = Math.max(2, Math.round(w / cell)), nv = Math.max(2, Math.round(h / cell)); return g.sheet(nu, nv, (s, t) => at(s * w, t * h, depth(s * w, t * h))); }
// A running vine: a wavy stem that throws a curl into every bend, with leaves and a flower or fruit in each curl.
export function vine(h, period, high = .09) {
  const R = h * .36, curl = (u, v, cx, cy, turn) => { const x = (u - cx) * turn, y = v - cy, r = Math.hypot(x, y), a = Math.atan2(y, x); if (r > R * 1.25) return 0; const arm = R * (1.02 - .11 * ((a + Math.PI) / (2 * Math.PI) + 0) * 2.2), d1 = Math.abs(r - arm), d2 = Math.abs(r - arm * .56); let k = Math.max(step(.055, .02, d1), step(.045, .015, d2)); const petals = r / (R * .36) - .72 - .28 * Math.cos(a * 5 + cx * 9); k = Math.max(k, step(.25, -.4, petals) * (.75 + .25 * step(0, .09, r))); const leaf = Math.abs(((a * 3.5) % 1 + 1) % 1 - .5); if (r > arm && r < arm + R * .3) k = Math.max(k, step(.42, .1, leaf + (r - arm) / R) * .85); return k; };
  return (u, v) => { const i = Math.round(u / period), c = i * period, up = i % 2 ? 1 : -1; let k = 0; for (const q of [-1, 0, 1]) { const j = i + q, s = j % 2 ? 1 : -1; k = Math.max(k, curl(u, v, j * period, h * .5 - s * h * .04, s)); } const stem = h * .5 + Math.cos((u / period) * Math.PI) * h * .40; k = Math.max(k, step(.06, .02, Math.abs(v - stem))); void c; void up; return high * k * step(0, .05, v) * step(0, .05, h - v); };
}
// A thick garland of leaves and fruit that hangs or runs along.
export const swag = (h, high = .13) => (u, v) => { const y = (v / h - .5) * 2, body = Math.max(0, 1 - y * y), a = Math.abs((((u * 4.2 + y * 1.1 * Math.sign(y)) % 1) + 1) % 1 - .5), b = noise(u * 7.5, v * 7.5, 2.2); return high * (Math.sqrt(body) * (.62 + .38 * step(.5, .12, a)) + (body > .3 ? .16 * b : 0)); };

// The floral capital of Petra: two rings of leaves, vine curls, four volutes under a hollow-sided slab, a cone in the middle.
export function capital(R, fine = true) {
  const g = new Geo(), H = R * 1.86, A = fine ? 96 : 20, hA = H * .16, bell = z => R * (.94 + .06 * (z / H) + .34 * (z / H) ** 4);
  if (!fine) { g.lathe([[R, 0], [R * 1.12, H * .1], [R * 1.05, H * .45], [R * 1.2, H * .62], [R * 1.45, H - hA], [.0001, H - hA]], 12); }
  else {
    const leaves = (a, z) => { // depth of the carving on the bell
      let d = 0; for (const [n, z0, z1, off, k] of [[8, 0, .40, 0, 1], [8, 0, .60, .5, .82]]) { const t = ((a / (2 * Math.PI) * n + off) % 1 + 1) % 1 - .5, q = (z / H - z0) / (z1 - z0); if (q < 0 || q > 1.02) continue; const half = .47 * Math.sin(Math.PI * Math.min(1, .28 + q * .72)) ** .7, e = half - Math.abs(t); if (e < 0) continue; const lobe = .5 + .5 * Math.cos((q * 5.2 - Math.abs(t) * 3.2) * Math.PI * 2), rib = step(.05, .0, Math.abs(t)); d = Math.max(d, k * R * (.07 + .10 * step(0, .16, e) * (.68 + .32 * lobe) + .05 * rib + .17 * step(.74, 1, q))); }
      const q = (z / H - .56) / .27; if (q > 0 && q < 1) { const t = ((a / (2 * Math.PI) * 4) % 1 + 1) % 1 - .5, u = t * 2 * Math.PI * R / 4 * 1.25, v = q * H * .27; for (const s of [-1, 1]) for (const [cu, r0] of [[.31, .125], [.68, .10]]) { const x = u - s * cu * R, y = v - H * .125, r = Math.hypot(x, y) / R; d = Math.max(d, R * (.13 * step(.045, .012, Math.abs(r - r0 * 1.35)) + .15 * step(.075, .02, r))); } }
      return d;
    };
    g.sheet(A, 34, (s, t) => { const a = s * 2 * Math.PI, z = t * (H - hA), r = bell(z) + leaves(a, z); return [Math.cos(a) * r, Math.sin(a) * r, z]; }, true);
  }
  const W = R * 1.30, top = [], n = fine ? 12 : 3; for (let c = 0; c < 4; c++) for (let i = 0; i < n; i++) { const t = i / n * 2 - 1, inn = W * (1 - .17 * (1 - t * t)), a = c * Math.PI / 2, x = t * W * .985, y = -inn; top.push([x * Math.cos(a) - y * Math.sin(a), x * Math.sin(a) + y * Math.cos(a)]); }
  const lay = (k, z0, z1) => g.prism(top.map(([x, y]) => [x * k, y * k]), z0, z1); lay(.93, H - hA, H - hA * .55); lay(1, H - hA * .55, H);
  if (fine) {
    for (let c = 0; c < 4; c++) { // volutes under the corners
      const a = c * Math.PI / 2 + Math.PI / 4, d = [Math.cos(a), Math.sin(a)], s = [-d[1], d[0]], path = [], rr = [], c0 = R * 1.50, z0 = H - hA - R * .27; for (let i = 0; i <= 8; i++) { const t = i / 8; path.push([R * (.98 + .36 * t ** 1.6), H * .42 + (z0 + R * .27 - H * .42) * Math.sin(t * Math.PI / 2)]); rr.push(R * (.085 - .01 * t)); } for (let i = 1; i <= 22; i++) { const q = i / 22, b = Math.PI / 2 - q * Math.PI * 3.6, r = R * .27 * (1 - .82 * q); path.push([c0 - R * .16 + Math.cos(b) * r, z0 + Math.sin(b) * r]); rr.push(R * .07 * (1 - .35 * q)); }
      for (const side of [-1, 1]) { const v = g.p.length, i = g.i.length; g.bar(path.map(([r, z]) => [d[0] * r + s[0] * side * R * .10, d[1] * r + s[1] * side * R * .10, z]), rr, 6); outward(g, v, i); }
      g.ball(d[0] * (c0 - R * .16), d[1] * (c0 - R * .16), z0, R * .10, R * .10, R * .10, 8, 5);
    }
    for (let c = 0; c < 4; c++) { const a = c * Math.PI / 2, d = [Math.cos(a), Math.sin(a)]; for (let j = 0; j < 7; j++) for (let k = -1; k <= 1; k++) { const z = H - hA * 1.15 + j * R * .062, w = Math.sin((j + 1) / 8 * Math.PI) * R * .10; g.ball(d[0] * (W * .86 + R * .02) - d[1] * k * w, d[1] * (W * .86 + R * .02) + d[0] * k * w, z, R * .055, R * .055, R * .05, 6, 4); } } // the cone in the middle of each side
  }
  return g;
}
// The plain capital of Nabataean builders, with its blunt horns.
export function horned(R) { const g = new Geo(), H = R * 1.15, q = (k, z) => [[-k, -k], [k, -k], [k, k], [-k, k]].map(([x, y]) => [x * R, y * R, z]); g.lathe([[R, 0], [R * 1.07, .02], [R * 1.07, H * .16], [R, H * .18], [R, H * .3]], 20); const ring = [q(.98, H * .3), q(1.04, H * .45), q(1.2, H * .62), q(1.52, H * .72), q(1.52, H * .84), q(1.36, H * .86), q(1.36, H)]; for (let j = 0; j + 1 < ring.length; j++) for (let i = 0; i < 4; i++) g.quad(ring[j][i], ring[j][(i + 1) % 4], ring[j + 1][(i + 1) % 4], ring[j + 1][i]); const t = ring.at(-1); g.quad(...t); return g; }
export function shaft(r, h, { seg = 28, top = .88 } = {}) { const p = Array.from({ length: 9 }, (_, i) => { const t = i / 8; return [r * (1 - (1 - top) * t ** 1.7), h * t]; }); p.splice(1, 0, [r * 1.0, .06]); return new Geo().lathe(p, seg); }
export const footing = r => new Geo().lathe([[.0001, 0], [r * 1.36, 0], [r * 1.36, r * .16], [r * 1.40, r * .26], [r * 1.36, r * .37], [r * 1.2, r * .42], [r * 1.14, r * .52], [r * 1.2, r * .6], [r * 1.22, r * .68], [r * 1.16, r * .76], [r * 1.0, r * .82]], 32);
