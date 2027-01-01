// Stone details that repeat on Khmer temples: gables with a naga frame, eave leaves, window bars, door posts and mouldings.
// They follow the general form seen in photographs of Angkor Wat. No single piece here copies a particular surviving stone.
import { Geo } from './shape.mjs';

// A leaf with a ridge, standing in the plane that faces south. at and dir are [across, up].
export function leaf(g, [u, z], [du, dz], long, wide, y = 0, deep = .06) {
  const l = Math.hypot(du, dz) || 1, a = du / l, b = dz / l, q = (t, s, d) => [u + a * long * t + b * wide * s, y + d, z + b * long * t - a * wide * s];
  const B = q(0, 0, 0), T = q(1, .12, 0), [R, r] = [q(.34, 1, 0), q(.72, .68, 0)], [L, k] = [q(.34, -1, 0), q(.72, -.5, 0)], [F, f] = [q(.34, 0, -deep), q(.72, .08, -deep * .6)], [K, j] = [q(.34, 0, deep), q(.72, .08, deep * .6)];
  for (const [M, m, s] of [[F, f, 1], [K, j, 0]]) for (const t of [[B, R, M], [R, r, m], [R, m, M], [r, T, m], [T, k, m], [k, L, M], [k, M, m], [L, B, M]]) s ? g.tri(...t) : g.tri(t[1], t[0], t[2]);
  return g;
}

const curl = (g, u, z, r, s, y, thick = .035, from = -Math.PI / 2) => g.bar(Array.from({ length: 17 }, (_, i) => { const t = i / 16, a = from + s * t * Math.PI * 3.2, k = r * (1 - .82 * t); return [u + Math.cos(a) * k * s, y, z + Math.sin(a) * k]; }), thick, 5);

// Pointed gable, half as wide as w, standing on z = 0 and facing south: wavy naga frame, flame leaves, scrolls.
export function gable(w, h) {
  const g = new Geo(), n = 22, side = k => Array.from({ length: n + 1 }, (_, i) => { const t = i / n, b = .05 * Math.abs(Math.sin(t * Math.PI * 3)); return [w * k * ((1 - t * t) * .62 + (1 - t) * .38 + b), h * k * (t + b * .5)]; });
  const line = k => { const R = side(k); return [...R, ...R.slice(0, -1).reverse().map(([u, z]) => [-u, z])]; }, L = line(1);
  g.slab(L, 'x', 0, .34); g.bar(L.map(([u, z]) => [u, -.02, z]), .055 * w, 8); g.bar(line(.84).map(([u, z]) => [u, -.02, z]), .02 * w, 6);
  for (let i = 2; i < L.length - 2; i += 2) { const [a, b] = [L[i - 1], L[i + 1]], d = [b[1] - a[1], a[0] - b[0]], mid = 1 - Math.abs(i / (L.length - 1) * 2 - 1); leaf(g, L[i], d, (.12 + .1 * mid) * w, .05 * w, 0, .06); }
  leaf(g, [0, h], [0, 1], .32 * w, .075 * w, 0, .09);
  for (const s of [-1, 1]) { // many-headed naga at each lower corner
    for (let i = 0; i < 5; i++) { const a = .15 + i * .32; leaf(g, [s * w * 1.0, .02 * w], [s * Math.cos(a), Math.sin(a)], (.3 + .1 * Math.sin((i + .5) / 5 * Math.PI)) * w, .06 * w, -.03, .09); } g.ball(s * w * 1.02, -.05, .05 * w, .085 * w, .1, .085 * w, 8, 5);
    for (const [u, z, r] of [[.18, .12, .12], [.43, .12, .12], [.67, .11, .1], [.17, .32, .11], [.4, .31, .11], [.58, .27, .07], [.15, .5, .095], [.35, .48, .085], [.13, .67, .075]]) { curl(g, s * u * w, z * h, r * w, s, -.02, .017 * w); leaf(g, [s * (u + .1) * w, z * h], [s * .55, 1], r * 1.5 * w, .035 * w, -.02, .05); g.ball(s * u * w, -.02, z * h, .035 * w, .05, .035 * w, 6, 4); }
  }
  for (const z of [.02, .2, .4, .58, .72]) leaf(g, [0, z * h], [0, 1], .2 * w, .05 * w, -.02, .07);
  return g;
}

// Upright leaf at the end of each row of roof tiles, facing south.
export const eaveLeaf = () => { const g = new Geo().slab([[-.095, 0], [.095, 0], [.1, .12], [.06, .21], [0, .28], [-.06, .21], [-.1, .12]], 'x', -.035, .035); return leaf(g, [0, .02], [0, 1], .2, .05, -.035, .03); };

// Turned stone bar for a window, h high.
export const bar = h => () => { const L = [[.05, 0], [.075, .02], [.075, .07], [.05, .1]], m = 4; for (let i = 0; i < m; i++) { const z = .1 + (h - .2) * (i + .5) / m; L.push([.06, z - .13], [.045, z - .06], [.08, z - .03], [.08, z + .03], [.045, z + .06], [.06, z + .13]); } L.push([.05, h - .1], [.075, h - .07], [.075, h - .02], [.05, h]); return new Geo().lathe(L, 8); };

// Eight-sided door post with rings.
export const doorPost = h => () => { const L = [[.13, 0], [.13, .16], [.1, .2]], m = 5; for (let i = 0; i < m; i++) { const z = .2 + (h - .4) * (i + .5) / m; L.push([.095, z - .1], [.125, z - .07], [.105, z - .03], [.135, z], [.105, z + .03], [.125, z + .07], [.095, z + .1]); } L.push([.1, h - .2], [.13, h - .16], [.13, h]); return new Geo().lathe(L, 8); };

// Carved lintel, facing south, w to each side of the middle.
export function lintel(w, h) { const g = new Geo().box(-w, w, 0, .25, 0, h); g.bar([[-w + .08, -.01, h * .5], [-w * .5, -.03, h * .62], [0, -.04, h * .42], [w * .5, -.03, h * .62], [w - .08, -.01, h * .5]], .035, 6); for (const s of [-1, 1]) for (const [k, up] of [[.25, 0], [.55, 0], [.84, 0], [.4, 1], [.7, 1]]) curl(g, s * w * k, h * (up ? .78 : .27), h * .16, s, -.01, .018, up ? Math.PI / 2 : -Math.PI / 2); leaf(g, [0, h * .1], [0, 1], h * .8, h * .22, 0, .09); return g; }

// A moulding carried round a plan outline (counter-clockwise, square corners). profile: [how far out, height] from bottom to top.
// flat: edges that are not pushed out, because the building goes on there. gaps: { edge: [from, to] } leaves a doorway open.
export function moulding(g, poly, profile, { flat = [], gaps = {} } = {}) {
  const n = poly.length, way = poly.map((a, i) => { const b = poly[(i + 1) % n], l = Math.hypot(b[0] - a[0], b[1] - a[1]); return flat.includes(i) ? [0, 0] : [(b[1] - a[1]) / l, (a[0] - b[0]) / l]; });
  const at = (i, d) => { const p = way[(i + n - 1) % n], q = way[i % n], a = poly[i % n]; return [a[0] + (p[0] + q[0]) * d, a[1] + (p[1] + q[1]) * d]; };
  for (let i = 0; i < n; i++) {
    if (flat.includes(i)) continue; const a = poly[i], b = poly[(i + 1) % n], l = Math.hypot(b[0] - a[0], b[1] - a[1]), on = (s, d) => [a[0] + (b[0] - a[0]) * s / l + way[i][0] * d, a[1] + (b[1] - a[1]) * s / l + way[i][1] * d];
    for (const [from, to] of gaps[i] ? [[null, gaps[i][0]], [gaps[i][1], null]] : [[null, null]]) for (let j = 0; j + 1 < profile.length; j++) {
      const [d, z] = profile[j], [e, y] = profile[j + 1], A = k => from === null ? at(i, k) : on(from, k), B = k => to === null ? at(i + 1, k) : on(to, k); g.quad([...A(d), z], [...B(d), z], [...B(e), y], [...A(e), y]);
    }
  }
  return d => poly.map((_, i) => at(i, d));
}
