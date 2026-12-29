// Shapes that several buildings of Carthage share: stone piers, mouldings, the Ionic column, Egyptian cornices, jars and ropes.
import { Geo } from '../lib.mjs';
import { noise } from '../teotihuacan/hand.mjs';

export { noise };
// Turns a shape made with bar() right side out, from vertex v and index i on.
export const outward = (g, v = 0, i = 0) => { for (let k = v * 3; k < g.n.length; k++) g.n[k] *= -1; for (; i < g.i.length; i += 3) [g.i[i + 1], g.i[i + 2]] = [g.i[i + 2], g.i[i + 1]]; return g; };
export const twin = g => new Geo().add(g).add(outward(new Geo().add(g))); // for thin things that are seen from both sides
export const pole = (path, r, seg = 7) => outward(new Geo().bar(path, r, seg));
export const poles = list => { const g = new Geo(); for (const [path, r, seg] of list) g.add(pole(path, r, seg)); return g; };
export const arc = (x0, z0, x1, z1, bulge, n = 5) => Array.from({ length: n + 1 }, (_, i) => { const t = i / n, h = Math.sin(t * Math.PI) * bulge; return [x0 + (x1 - x0) * t + h * (z1 - z0), z0 + (z1 - z0) * t - h * (x1 - x0)]; });

// Rounded profiles as [out, up] from the wall, from the bottom to the top.
export const gorge = (h, out = h * .62) => [[0, 0], [.02, .01], [.05 * h + .03, .05 * h], [.02, .13 * h], [.01, .16 * h], ...arc(.01, .16 * h, out, h * .84, .20, 8), [out, h], [0, h]]; // the hollow Egyptian cornice with its roll, which Punic builders loved
export const architrave = h => [[0, 0], [0, h * .36], [.03, h * .36], [.03, h * .74], [.06, h * .74], ...arc(.06, h * .78, .13, h * .96, .22, 3), [.13, h], [0, h]];

// Draw a profile along a path seen from above. The outside lies to the right of the way one goes.
export function sweep(g, path, z, profile, { shut = false } = {}) {
  const n = path.length, dir = (a, b) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[1] - a[1]) / l, -(b[0] - a[0]) / l]; }, P = path.map((p, i) => { const a = i || shut ? dir(path[(i + n - 1) % n], p) : null, b = i < n - 1 || shut ? dir(p, path[(i + 1) % n]) : null; if (!a || !b) return a || b; const k = 1 + a[0] * b[0] + a[1] * b[1]; return [(a[0] + b[0]) / k, (a[1] + b[1]) / k]; });
  const at = (i, j) => { const q = i % n; return [path[q][0] + P[q][0] * profile[j][0], path[q][1] + P[q][1] * profile[j][0], z + profile[j][1]]; };
  for (let i = 0; i < (shut ? n : n - 1); i++) for (let j = 0; j + 1 < profile.length; j++) { if (Math.hypot(profile[j + 1][0] - profile[j][0], profile[j + 1][1] - profile[j][1]) < 1e-5) continue; g.quad(at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)); }
  return g;
}

// A pier of squared blocks with worn corners, cut off at both ends by floor and roof.
export function pier(g, x, y, w, d, z0, z1, c = .05, seed = 0, rows = 1) {
  const a = w / 2, b = d / 2, P = [[-a + c, -b], [a - c, -b], [a, -b + c], [a, b - c], [a - c, b], [-a + c, b], [-a, b - c], [-a, -b + c]];
  for (let r = 0; r < rows; r++) { const lo = z0 + (z1 - z0) * r / rows, hi = z0 + (z1 - z0) * (r + 1) / rows, e = rows > 1 ? .025 * noise(seed + r * 3.1, x, y) : 0, f = rows > 1 ? .025 * noise(seed + r * 3.1 + 7, y, x) : 0, k = rows > 1 ? .985 + .02 * noise(r, seed, 3) : 1, q = P.map(([u, v]) => [x + u * k + e, y + v * k + f]); for (let i = 0; i < 8; i++) { const A = q[i], B = q[(i + 1) % 8]; g.quad([...A, lo], [...B, lo], [...B, hi], [...A, hi]); } if (rows > 1) for (let i = 1; i < 7; i++) { g.tri([...q[0], hi], [...q[i], hi], [...q[i + 1], hi]); if (r) g.tri([...q[0], lo], [...q[i + 1], lo], [...q[i], lo]); } }
  return g;
}
// A box with worn upright corners and top edges, turned by rot.
export function slabAt(g, x, y, w, d, z0, z1, rot = 0, c = .03) { const s = new Geo(), a = w / 2, b = d / 2, ring = (k, z) => [[-a + k, -b + k], [a - k, -b + k], [a - k, b - k], [-a + k, b - k]].map(p => [...p, z]), A = ring(0, z0), B = ring(0, z1 - c), C = ring(c, z1); for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; s.quad(A[i], A[j], B[j], B[i]); s.quad(B[i], B[j], C[j], C[i]); } s.quad(...C); s.quad(A[3], A[2], A[1], A[0]); return g.add(s, { x, y, rot }); }

// Flutes: seg must be a multiple of 24.
export const fluted = (R, h, seg = 96, top = .86) => { const k = seg / 24; return new Geo().lathe([[R, 0], [R * .985, h * .35], [R * top, h]], seg, s => 1 - .075 * Math.sin((s % k) / k * Math.PI) ** .7); };
export const footing = r => new Geo().lathe([[.0001, 0], [r * 1.38, 0], [r * 1.38, r * .12], [r * 1.44, r * .24], [r * 1.38, r * .36], [r * 1.18, r * .42], [r * 1.12, r * .54], [r * 1.20, r * .62], [r * 1.26, r * .70], [r * 1.18, r * .80], [r, r * .84]], 40);
// The Ionic capital, its scrolls towards -x and +x. R: radius of the shaft's top. A cap of this kind, in stucco, was found on the island.
export function ionic(R, fine = true) {
  const g = new Geo(), H = R * 1.15, V = R * .62, c = R * 1.02; // V: how large a scroll is, c: how far apart they stand
  if (!fine) { g.box(-R * .95, R * .95, -c - V * .8, c + V * .8, H * .25, H * .82); g.box(-R * 1.1, R * 1.1, -R * 1.25, R * 1.25, H * .82, H); return g; }
  g.lathe([[R, 0], [R * 1.05, R * .04], [R * 1.05, R * .10], [R, R * .13], [R * 1.12, R * .26], [R * 1.22, R * .44], [R * 1.12, R * .58]], 48, s => 1 + .05 * (s % 4 < 2 ? 1 : 0));
  for (const s of [-1, 1]) { const path = []; for (let i = 0; i <= 12; i++) { const t = i / 12; path.push([s * R * 1.0, -c + 2 * c * t, H * .80 - R * .10 * Math.sin(t * Math.PI)]); } g.add(pole(path, R * .07, 6)); g.box(s > 0 ? R * .5 : -R * .97, s > 0 ? R * .97 : -R * .5, -c, c, H * .42, H * .82); // the band between the scrolls
    for (const q of [-1, 1]) { const spiral = Array.from({ length: 44 }, (_, i) => { const t = i / 43, a = Math.PI / 2 - q * -1 * t * Math.PI * 5, r = V * (1 - t) ** .85 * .92 + R * .05; return [s * (R * 1.0 + R * .04 * t), q * c + Math.cos(a) * r * q * q, H * .80 - V + Math.sin(a) * r]; }); g.add(pole(spiral, spiral.map((_, i) => R * .075 * (1 - .5 * i / 43)), 6)); g.ball(s * R * 1.03, q * c, H * .80 - V, R * .09, R * .11, R * .11, 10, 6); } }
  for (const q of [-1, 1]) { const n = 26, m = 8, prof = t => V * (.98 - .30 * Math.sin(t * Math.PI) ** .7 + .05 * (Math.abs(t - .5) < .1 ? 1 : 0)); g.sheet(n, m, (u, v) => { const a = -u * 2 * Math.PI, r = prof(v), x = R * (.97 - 1.94 * v); return [x, q * c + Math.cos(a) * r, H * .80 - V + Math.sin(a) * r]; }, true); // the cushion seen from the side
    for (const s of [-1, 1]) for (let i = 0; i < n; i++) { const p = a => [s * R * .97, q * c + Math.cos(a) * V * .96, H * .80 - V + Math.sin(a) * V * .96], a = i / n * 2 * Math.PI, b = (i + 1) / n * 2 * Math.PI, m0 = [s * R * .97, q * c, H * .80 - V]; s > 0 ? g.tri(m0, p(a), p(b)) : g.tri(m0, p(b), p(a)); } }
  g.box(-R * 1.08, R * 1.08, -R * 1.34, R * 1.34, H * .84, H * .92); g.box(-R * 1.16, R * 1.16, -R * 1.42, R * 1.42, H * .92, H); return g;
}

// Punic and imported jars. kind 0: the long cigar-shaped jar with ears; 1: a Greek or Italian wine jar with two tall handles; 2: a round water jar.
export function jar(kind, light = false) {
  const P = [[[.0001, 0], [.05, .03], [.10, .16], [.135, .40], [.145, .66], [.150, .86], [.135, .98], [.10, 1.04], [.095, 1.07], [.125, 1.10], [.125, 1.12], [.09, 1.11], [.08, 1.0]], [[.0001, 0], [.035, .02], [.045, .12], [.10, .28], [.155, .50], [.165, .64], [.145, .74], [.075, .81], [.062, .90], [.062, 1.0], [.088, 1.02], [.088, 1.05], [.055, 1.05], [.05, .9]], [[.0001, 0], [.09, .0], [.11, .02], [.20, .16], [.235, .30], [.20, .44], [.11, .53], [.085, .60], [.12, .66], [.12, .68], [.085, .67], [.07, .55]]][kind], g = new Geo().lathe(P, light === true ? 8 : light || 22); if (light) return g; // light: true, or how many sides
  if (kind === 0) for (const s of [-1, 1]) g.add(pole([[s * .13, 0, .94], [s * .185, 0, .90], [s * .195, 0, .82], [s * .145, 0, .76]], .014, 6)); if (kind === 1) for (const s of [-1, 1]) g.add(pole([[s * .065, 0, .98], [s * .13, 0, .98], [s * .145, 0, .90], [s * .135, 0, .74]], .016, 6)); if (kind === 2) g.add(pole([[.10, 0, .63], [.19, 0, .62], [.225, 0, .50], [.20, 0, .42]], .013, 6)); return g;
}
export const coil = (R = .34, r = .022, n = 5) => { const P = []; for (let i = 0; i <= n * 18; i++) { const a = i / 18 * Math.PI * 2, k = Math.floor(i / 18) % 2; P.push([Math.cos(a) * (R - .045 * k + .01 * Math.sin(i)), Math.sin(a) * (R - .045 * k), r + Math.floor(i / 18) * r * 1.35]); } return pole(P, r, 5); };
export const basket = (r, h) => new Geo().lathe([[.0001, 0], [r * .78, 0], [r * .95, h * .5], [r, h * .94], [r * 1.04, h], [r * .97, h], [r * .90, h * .55], [r * .7, h * .3], [.0001, h * .3]], 18);
export const sack = seed => new Geo().sheet(14, 9, (u, v) => { const a = u * 2 * Math.PI, b = v * Math.PI, w = Math.sin(b) ** .55, k = 1 + .10 * noise(Math.cos(a) * 2 + seed, Math.sin(a) * 2, v * 3); return [Math.cos(a) * .27 * w * k, Math.sin(a) * .20 * w * k, .30 * (1 - Math.cos(b)) * k + (v > .85 ? (v - .85) * .5 : 0)]; }, true);
