// What a visitor sees of Teotihuacan only from high above, on the flight at the start: the great street, the Pyramid of the Moon, the Ciudadela and
// the compounds of the city round them. build.mjs writes it to afar-<time>.glb, apart from the model, so the stored light does not depend on it.
// Positions of the street, the pyramid and the Ciudadela are read from the Copernicus DEM (30 m), where all three show; heights from the same grid, rounded. The
// platforms along the street and every compound are guesses on a regular grid; place.json says so.
import { readFileSync } from 'node:fs';
import { carve, Geo, random } from '../lib.mjs';
import { settle } from './sun.mjs';
const land = settle(JSON.parse(readFileSync(new URL('./terrain.json', import.meta.url))));
const height = (x, y) => { const f = v => { let i = 0; while (i < land.xs.length - 2 && land.xs[i + 1] <= v) i++; return [i, (v - land.xs[i]) / (land.xs[i + 1] - land.xs[i])]; }, [c, u] = f(x), [r, v] = f(y), h = land.h; return (h[r][c] * (1 - u) + h[r][c + 1] * u) * (1 - v) + (h[r + 1][c] * (1 - u) + h[r + 1][c + 1] * u) * v; };
export const materials = { street: { colour: 'ddd2bd', surface: 'plaster', rough: .9 }, crown: { colour: '5d7439', surface: 'cloth', rough: .85 } };
const STREET = -767, WIDE = 24;

export function build(S) {
  if (S.phase !== 'complete') return;
  const rnd = random(150), between = (a, b) => a + (b - a) * rnd();
  // Stages with sloping sides, as at the Pyramid of the Sun in model.mjs: from [half widths] at the foot to the top.
  // a stepped pyramid with a pale edge on every stage, a stair on one side (0 east, 1 north, 2 west, 3 south) and, if asked, a small temple on top
  const stepped = (g, x, y, z, a, b, up, n, { lean = .62, stair, temple, of } = {}) => {
    const w = of && S.mesh(of, 'plaster'), tier = i => { const p = Math.max(1 - i / n, .14), q = Math.max(1 - (i + lean) / n, .14); return [p, q, z + up * i / n, z + up * (i + 1) / n]; }, at = (k, h) => [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([s, t]) => [x + s * a * k, y + t * b * k, h]);
    for (let i = 0; i < n; i++) { const [p, q, z0, z1] = tier(i), lo = at(p, z0), hi = at(q, z1), e = Math.min(1.6, .13 * up / n + .25); lo.forEach((v, j) => { const k = (j + 1) % 4; g.quad(v, lo[k], hi[k], hi[j]); }); g.quad(...hi);
      if (w) { const A = a * q, B = b * q, o = .35; for (const c of [[-A - o, A + o, -B - o, -B + e], [-A - o, A + o, B - e, B + o], [-A - o, -A + e, -B, B], [A - e, A + o, -B, B]]) w.box(x + c[0], x + c[1], y + c[2], y + c[3], z1 - e, z1 + .15); } }
    if (stair !== undefined && w) { // steps climb each stage straight on, between two pale ramps
      const [ux, uy] = [[1, 0], [0, 1], [-1, 0], [0, -1]][stair], R = ux ? a : b, half = Math.min(.26 * (ux ? b : a), 11), P = (r, s, h) => [x + ux * r - uy * s, y + uy * r + ux * s, h];
      for (let i = 0; i < n; i++) { const [p, q, z0, z1] = tier(i), r0 = R * p + (z1 - z0) * .32 + 1, r1 = R * q - .5, m = Math.max(3, Math.min(9, Math.round((z1 - z0) / 1.1))); for (let k = 0; k < m; k++) { const f = k / m, f2 = (k + 1) / m, ra = r0 + (r1 - r0) * f, rb = r0 + (r1 - r0) * f2, h0 = z0 + (z1 - z0) * f, h1 = z0 + (z1 - z0) * f2 + .1; w.quad(P(ra, -half, h0), P(ra, half, h0), P(ra, half, h1), P(ra, -half, h1)); w.quad(P(ra, -half, h1), P(ra, half, h1), P(rb, half, h1), P(rb, -half, h1)); }
        for (const s of [-1, 1]) { const s0 = s * half, s1 = s * (half + .12 * half + .5), [c, d] = s > 0 ? [s0, s1] : [s1, s0], l = .9; g.quad(P(r0 + .6, c, z0 + l), P(r0 + .6, d, z0 + l), P(r1, d, z1 + l), P(r1, c, z1 + l)); g.quad(P(r0 + .6, d, z0), P(r1, d, z1 - .5), P(r1, d, z1 + l), P(r0 + .6, d, z0 + l)); g.quad(P(r1, c, z1 - .5), P(r0 + .6, c, z0), P(r0 + .6, c, z0 + l), P(r1, c, z1 + l)); g.quad(P(r0 + .6, c, z0), P(r0 + .6, d, z0), P(r0 + .6, d, z0 + l), P(r0 + .6, c, z0 + l)); } }
    }
    if (temple && w) { const q = Math.max(1 - (n - 1 + lean) / n, .14), A = a * q * .62, B = b * q * .62, h = Math.min(5.5, 2.6 + A * .3), t = z + up; w.box(x - A, x + A, y - B, y + B, t, t + h); g.box(x - A - .25, x + A + .25, y - B - .25, y + B + .25, t + h, t + h + .9); g.box(x - A - .06, x + A + .06, y - B - .06, y + B + .06, t, t + .9); } };
  { const g = S.mesh('moon-pyramid', 'redplaster'), x = -770, y = 480, z = height(x, y); stepped(g, x, y, z - 1, 73.5, 65, 44, 4, { of: 'moon-pyramid', stair: 3 }); stepped(g, x, y - 76, z - 1, 23, 25, 20, 4, { of: 'moon-pyramid', stair: 3 }); }
  { const g = S.mesh('great-street', 'street'), r = S.mesh('great-street', 'redplaster'), n = 34; // a floor of plaster, and temple platforms on both sides
    for (let i = 0; i < n; i++) { const y0 = 330 - i * 62, y1 = y0 - 62, z0 = height(STREET, y0) + .35, z1 = height(STREET, y1) + .35; g.quad([STREET - WIDE, y1, z1], [STREET + WIDE, y1, z1], [STREET + WIDE, y0, z0], [STREET - WIDE, y0, z0]); }
    { const z = height(-770, 330) + .6; g.box(-838, -702, 262, 398, z - 3, z); for (const [x, y] of [[-856, 380], [-856, 322], [-856, 268], [-684, 380], [-684, 322], [-684, 268]]) stepped(r, x, y, z - 1, 19, 19, 11, 3, { of: 'great-street', stair: x < -770 ? 0 : 2, temple: true }); stepped(r, -770, 330, z - .1, 10, 10, 3, 1, { of: 'great-street', stair: 1 }); }
    for (let y = 214; y > -1660; y -= 46) for (const s of [-1, 1]) { const w = between(13, 19), h = between(4, 9.5), x = STREET + s * (WIDE + w + 2), z = height(x, y) - 1; if (s > 0 && y < -90 && y > -500) continue; if (s > 0 && y < -1250) continue; stepped(rnd() < .8 ? r : S.mesh('great-street', 'plaster'), x, y, z, w, between(13, 19), h + 1, h > 6 ? 2 : 1, { of: 'great-street', stair: s < 0 ? 0 : 2, temple: rnd() < .72 }); } }
  { const g = S.mesh('ciudadela', 'plaster'), r = S.mesh('ciudadela', 'redplaster'), x0 = -685, x1 = -305, y0 = -1683, y1 = -1267, z = height(-500, -1480) - .5, t = 62, h = 6.5; // four broad platforms round a court, small temples on them, and the Feathered Serpent's pyramid
    for (const q of [[x0, x0 + 40, y0, y1], [x1 - t, x1, y0, y1], [x0 + 40, x1 - t, y0, y0 + t], [x0 + 40, x1 - t, y1 - t, y1]]) g.box(...q, z - 2, z + h); stepped(r, -455, -1475, z, 33, 33, 19, 6, { of: 'ciudadela', stair: 2 }); stepped(r, -512, -1475, z, 22, 24, 7, 2, { of: 'ciudadela', stair: 2 });
    for (let i = 0; i < 4; i++) for (const y of [y0 + 31, y1 - 31]) stepped(r, x0 + 78 + i * 72, y, z + h, 13, 13, 6, 2, { of: 'ciudadela', stair: 0, temple: true }); for (let i = 0; i < 3; i++) stepped(r, x1 - 31, -1575 + i * 100, z + h, 13, 13, 6, 2, { of: 'ciudadela', stair: 0, temple: true }); }
  // Compounds: the same regular grid as near the house, broken by yards and open plots, thinner towards the edge of the city.
  const block = (yards, more, w, d) => () => carve([[-w, w, -d, d, -3, 4], [-w, w, -d, -d + .4, 4, 4.4], [-w, w, d - .4, d, 4, 4.4], [-w, -w + .4, -d, d, 4, 4.4], [w - .4, w, -d, d, 4, 4.4], ...more], yards.map(y => [...y, .3, 9])).geo;
  const tree = () => { const g = new Geo(); for (const [x, y, z, a] of [[0, 0, 4, 2.7], [1.5, .8, 3.1, 2]]) g.ball(x, y, z, a, a, a * .8, 6, 4); return g.bar([[0, 0, -1], [0, 0, 3]], [.3, .2], 3); };
  for (let i = 0; i < 5200; i++) { const x = between(-2300, 900), y = between(-2300, 1300), grove = Math.sin(x * .009 + y * .004) + Math.sin(y * .011 - x * .003), i0 = (x - 5.4) / 60.5, j0 = (y - .5) / 60.5, edge = Math.max(Math.abs(i0 - Math.round(i0)), Math.abs(j0 - Math.round(j0))), town = Math.hypot((x + 560) / 1350, (y + 420) / 1750) < .8; if (grove < (town ? -.6 : .15) || (town && edge < .47) || Math.abs(x - STREET) < 70 || (Math.abs(x + 518) < 200 && Math.abs(y + 292) < 200) || Math.hypot(x, y) < 330) continue; S.put('neighbours', 'crown', 'far-tree', tree, { x, y, z: height(x, y), rot: rnd() * 6.28, s: between(.6, 1.25) }); }
  const kinds = [block([[-9, 7, -8, 8], [13, 22, 10, 21], [-23, -14, -21, -12], [-23, -15, 10, 20]], [[16, 26, -26, -14, 4, 5.4], [-12, -4, 12, 22, 4, 5.6]], 28, 28), block([[-19, -5, -6, 9], [8, 20, -18, -7], [8, 17, 10, 21]], [[-27, -17, 14, 26, 4, 5.3], [0, 8, -3, 6, 4, 5.6]], 28, 27), block([[-7, 10, 2, 17], [-22, -13, -20, -9], [6, 17, -20, -11], [-22, -14, 8, 18]], [[14, 25, 4, 15, 4, 5.4]], 27, 28), block([[-10, 8, -9, 6], [-15, -10, 11, 16]], [[10, 17, -14, -5, 4, 5.5]], 19, 20), block([[-9, 6, -5, 8]], [[-15, -9, 9, 15, 4, 5.2]], 16, 17)];
  const band = () => { const g = new Geo(), w = 28.03; for (const q of [[-w, w, -w, -w + .04], [-w, w, w - .04, w], [-w, -w + .04, -w, w], [w - .04, w, -w, w]]) g.box(...q, -1, 1.15); return g; };
  for (let i = -34; i <= 20; i++) for (let j = -42; j <= 32; j++) {
    const x = 5.4 + i * 60.5, y = .5 + j * 60.5, a = rnd(), b = rnd(), c = rnd(), e = rnd(); if (Math.abs(i) <= 4 && Math.abs(j) <= 5) continue;
    if (Math.abs(x + 518.7) < 225 && Math.abs(y + 292.4) < 225) continue; if (Math.abs(x - STREET) < 92 && y > -1720 && y < 600) continue; if (Math.abs(x + 770) < 135 && y > 200 && y < 600) continue; if (x > -730 && x < -262 && y > -1730 && y < -1222) continue;
    const far = Math.hypot((x + 560) / 1350, (y + 420) / 1750), dense = 1.02 - .95 * Math.max(0, far - .42) + .28 * Math.sin(x * .0052 + 1) * Math.sin(y * .0043); if (a > dense) continue;
    const small = c > .62 + .5 * (1 - far), k = small ? 3 + Math.floor(b * 2) : Math.floor(b * 3), px = x + (small ? (e - .5) * 18 : 0), py = y + (small ? (a - .5) * 14 : 0), z = Math.min(...[-24, 24].flatMap(u => [-24, 24].map(v => height(px + u, py + v)))); S.put('neighbours', 'plaster', 'far-block' + k, kinds[k], { x: px, y: py, z, rot: Math.floor(e * 4) * Math.PI / 2 });
    if (!small && far < .8) S.put('neighbours', 'redplaster', 'far-band', band, { x: px, y: py, z });
  }
}
