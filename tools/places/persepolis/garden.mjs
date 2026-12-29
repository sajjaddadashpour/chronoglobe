// The gardens, water and animals of Persepolis. No garden bed has been dug up on the terrace: where each plant stands
// is a guess, and place.json says so. The ditches on the plain follow a magnetic survey, the stone channels follow
// the garden of Pasargadae, and the kinds of plants follow the carvings, the garden tablet and lake pollen.
import { Geo, random } from '../lib.mjs';

export const materials = {
  cypress: { colour: '3a4a2c', surface: 'cloth', rough: .8, leaf: 2 }, leaf: { colour: '56683a', surface: 'cloth', rough: .85, leaf: 1 }, bark: { colour: 'a3a4a2', surface: 'limestone', rough: .95 }, water: { colour: '34504c', surface: 'polished', rough: .06 },
  needle: { colour: '4c6436', surface: 'cloth', rough: .8, leaf: 5 }, frond: { colour: '6b7d45', surface: 'cloth', rough: .7, leaf: 4 }, glossy: { colour: '4f7030', surface: 'cloth', rough: .86, leaf: 1 }, fruitleaf: { colour: '748a4a', surface: 'cloth', rough: .8, leaf: 1 }, blade: { colour: '6d8a45', surface: 'cloth', rough: .8, leaf: 6 },
  scarlet: { colour: 'd8412a', surface: 'cloth', rough: .8, leaf: 3 }, rose: { colour: 'd9809a', surface: 'cloth', rough: .8, leaf: 3 }, blossom: { colour: 'f3e3e2', surface: 'cloth', rough: .8, leaf: 3 }, iris: { colour: '6a62b8', surface: 'cloth', rough: .8, leaf: 3 }, saffron: { colour: 'e6b63c', surface: 'cloth', rough: .8, leaf: 3 },
  turf: { colour: '7f9a58', surface: 'steppe', rough: .95, over: 1 }, soil: { colour: 'b9b1a8', surface: 'earth', rough: .98, over: 1 }, hide: { colour: 'ffffff', surface: 'cloth', rough: .8 },
};

export function gardens(S, { terrain, phase, PLAIN, LOW, FLOOR, HIGH, person }) {
  const rnd = random(2026), done = phase === 'complete', lerp = (a, b, t) => a + (b - a) * t, { xs, ys } = terrain, h = phase === 'before' ? terrain.bare : terrain.cut;
  const cell = (a, v) => { let i = 0; while (i < a.length - 2 && a[i + 1] <= v) i++; return [i, (v - a[i]) / (a[i + 1] - a[i])]; };
  const at = (x, y) => { const [i, u] = cell(xs, x), [j, v] = cell(ys, y), a = h[j][i], b = h[j][i + 1], d = h[j + 1][i], e = h[j + 1][i + 1]; return u > v ? a + (b - a) * u + (e - b) * v : a + (e - d) * u + (d - a) * v; }; // on the drawn ground, triangle for triangle
  const line = (a, b, d) => { const n = Math.max(1, Math.round(Math.abs(b - a) / d)); return Array.from({ length: n + 1 }, (_, i) => lerp(a, b, i / n)); };

  // ---------- shapes ----------
  // Cards with twigs, needles, or petals drawn on them; place(q, t) gives the foot p, the way d, the size s, and the half width w.
  const sprays = (n, seed, place, g = new Geo()) => { const q = random(seed); g.t ||= []; for (let i = 0; i < n; i++) { const { p, d, s, w = .4, up = .35 } = place(q, i / n), a = q() * 6.28, u = [Math.cos(a), Math.sin(a), .3 - .6 * q()], c = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]], l = Math.hypot(...c) || 1, e = c.map(v => v / l * s * w), k = d.map(v => v * s), A = p.map((v, i) => v - e[i]), B = p.map((v, i) => v + e[i]), nl = Math.hypot(p[0], p[1], up) || 1; const id = [A, B, B.map((v, i) => v + k[i]), A.map((v, i) => v + k[i])].map(v => g.vert(...v, p[0] / nl, p[1] / nl, up / nl)); g.t.push(0, 0, 1, 0, 1, 1, 0, 1); g.i.push(id[0], id[1], id[2], id[0], id[2], id[3]); } return g; };
  const ball = (q, B, z0 = 1.75) => { const [cx, cy, cz, r] = B[Math.floor(q() * B.length)], a = q() * 6.28, b = Math.acos(1 - z0 * q()), k = r * (.8 + .25 * q()), d = [Math.cos(a) * Math.sin(b), Math.sin(a) * Math.sin(b), Math.cos(b)]; return { p: [cx + d[0] * k, cy + d[1] * k, cz + d[2] * k * .8], d }; };
  const cy = n => () => sprays(n, 5, (q, t) => { const z = .5 + 10.5 * t ** .9, r = 1.05 * Math.sin(Math.min(1, (t * 1.02) ** .62) * Math.PI) ** .75 * (.72 + .36 * q()), a = q() * 6.28, L = Math.hypot(.4, 1); return { p: [Math.cos(a) * r, Math.sin(a) * r, z], d: [Math.cos(a) * .4 / L, Math.sin(a) * .4 / L, 1 / L], s: (n < 900 ? 1.0 : .46) * (.7 + .5 * q()), w: .30 }; });
  const blob = (n, B, s, w = .5) => () => sprays(n, 9, q => ({ ...ball(q, B), s: s * 1.35 * (.7 + .6 * q()), w }));
  const dots = (n, B, s, seed = 21) => () => sprays(n, seed, q => { const o = ball(q, B, 1.5); return { p: o.p.map((v, i) => v + o.d[i] * .06), d: [o.d[1] * .8, -o.d[0] * .8, .6], s: s * (.7 + .6 * q()), w: .5 }; });
  const trunk = (H, r) => () => new Geo().bar([[0, 0, -.3], [.03 * H, 0, H * .4], [0, .04 * H, H]], [r * 1.25, r * .8, r * .4], 7);
  const limbs = (H, r, n, out, top) => () => { const g = trunk(H, r)(); for (let i = 0; i < n; i++) { const a = i / n * 6.283 + .4, c = Math.cos(a), s = Math.sin(a), z = H * (.55 + .3 * (i % 3) / 3); g.bar([[0, .02 * H, z], [c * out * .5, s * out * .5, z + (top - z) * .55], [c * out, s * out, top]], [r * .55, r * .35, r * .15], 5); } return g; };
  const PLANE = [[0, 0, 6.4, 2.3], [1.7, .4, 5.2, 1.8], [-1.6, .8, 5.4, 1.8], [.3, -1.8, 5, 1.7], [-.4, 1.9, 5.8, 1.7]], FRUIT = PLANE.map(([a, b, c, r]) => [a, b, c - 1.4, r]), SHRUB = [[0, 0, .8, .75], [.6, .2, .6, .6], [-.5, -.3, .65, .6]], POM = [[0, 0, 2.1, .95], [.7, .3, 1.6, .75], [-.65, .35, 1.7, .75], [.1, -.7, 1.55, .75], [0, .1, 1.0, .7]], PINE = [[0, 0, 7.6, 1.5], [1.4, .3, 6.4, 1.3], [-1.3, .7, 6.7, 1.3], [.2, -1.5, 6.1, 1.3], [-.3, 1.5, 5.6, 1.2], [1.1, -1.0, 5.2, 1.1], [-1.4, -.9, 5.0, 1.1]], ROSE = [[0, 0, .55, .42], [.3, .12, .42, .32], [-.26, -.2, .45, .32]];
  // Date palm: a scarred stem, and fronds that rise, arch and hang.
  const stem = () => new Geo().sheet(12, 44, (u, v) => { const a = u * 6.283, z = -.3 + v * 7.3, r = (.24 - .06 * v + .05 * Math.exp(-v * 20)) * (1 + .16 * (1 - ((v * 22 + (Math.round(u * 12) % 2) * .5) % 1))); return [Math.cos(a) * r + .25 * v * v, Math.sin(a) * r, z]; }, true);
  const crownOf = (n, m) => () => { const g = new Geo(), q = random(33); g.t = []; for (let i = 0; i < n; i++) { const a = i * 2.39996, lift = 1.25 - 1.75 * (i / n), c = Math.cos(a), s = Math.sin(a), L = 2.7 + .6 * q(), wide = .42, P = []; for (let j = 0; j <= m; j++) { const t = j / m, e = lift - t * t * 1.35; P.push([(P[j - 1]?.[0] || .1) + (j ? Math.cos(e) * L / m : 0), (P[j - 1]?.[1] || 0) + (j ? Math.sin(e) * L / m : 0)]); } for (const side of [-1, 1]) for (let j = 0; j < m; j++) { const v = (k, out) => { const [r, z] = P[k], w = out * wide * side; return [.25 + c * r - s * w, s * r + c * w, 6.95 + z - Math.abs(w) * .45]; }, id = [[j, 0], [j, 1], [j + 1, 1], [j + 1, 0]].map(([k, o]) => { g.t.push(.5 + .5 * o * side, k / m); return g.vert(...v(k, o), c * .3 - s * side * .3, s * .3 + c * side * .3, .85); }); g.i.push(id[0], id[1], id[2], id[0], id[2], id[3]); } } return g; };
  const bladesOf = (n, r, H) => () => sprays(n, 14, q => { const a = q() * 6.28, d = Math.sqrt(q()) * r, l = .15 + .4 * q(), b = q() * 6.28, m = Math.hypot(l, 1); return { p: [Math.cos(a) * d, Math.sin(a) * d, -.02], d: [Math.cos(b) * l / m, Math.sin(b) * l / m, 1 / m], s: H * (.7 + .6 * q()), w: .16, up: 2 }; });
  const heads = (n, r, H, s) => () => sprays(n, 15, q => { const a = q() * 6.28, d = Math.sqrt(q()) * r, b = q() * 6.28; return { p: [Math.cos(a) * d, Math.sin(a) * d, H * (.75 + .5 * q())], d: [Math.cos(b) * .75, Math.sin(b) * .75, .65], s: s * (.75 + .5 * q()), w: .5, up: 2 }; });

  // ---------- planting ----------
  // One plant: leaves near and far, stem, and flowers. s scales it.
  const kinds = {
    cypress: [['cypress', cy(5200), cy(420)], ['bark', trunk(2, .16)]], plane: [['leaf', blob(4200, PLANE, .27), blob(300, PLANE, 1.0)], ['bark', limbs(4.4, .26, 6, 1.5, 5.6)]], pine: [['needle', blob(3400, PINE, .30, .5), blob(300, PINE, .85)], ['bark', limbs(6.4, .22, 7, 1.2, 6.2)]],
    fruit: [['fruitleaf', blob(2000, FRUIT, .28), blob(170, FRUIT, 1.15)], ['bark', limbs(3.0, .18, 5, 1.3, 4.0)]], laden: [['fruitleaf', blob(2000, FRUIT, .28), blob(170, FRUIT, 1.15)], ['saffron', dots(230, FRUIT, .12), dots(50, FRUIT, .24)], ['bark', limbs(3.0, .18, 5, 1.3, 4.0)]],
    pomegranate: [['glossy', blob(1900, POM, .16), blob(150, POM, .6)], ['scarlet', dots(110, POM, .13), dots(40, POM, .2)], ['bark', limbs(1.0, .07, 5, .5, 1.6)]], palm: [['frond', crownOf(46, 7), crownOf(20, 3)], ['bark', stem]],
    roses: [['glossy', blob(420, ROSE, .10), blob(40, ROSE, .4)], ['rose', dots(90, ROSE, .11), dots(24, ROSE, .2)]], irises: [['blade', bladesOf(90, .55, .42), bladesOf(20, .55, .5)], ['iris', heads(46, .5, .42, .12), heads(14, .5, .42, .22)]], daisies: [['blade', bladesOf(80, .5, .22), bladesOf(18, .5, .25)], ['blossom', heads(60, .5, .22, .08), heads(16, .5, .22, .16)]], poppies: [['blade', bladesOf(80, .55, .3), bladesOf(18, .55, .35)], ['scarlet', heads(46, .5, .34, .11), heads(14, .5, .34, .2)]],
    almond: [['leaf', blob(1100, PLANE, .5), blob(240, PLANE, 1.1)], ['bark', trunk(5, .24)]], shrub: [['leaf', blob(420, SHRUB, .3), blob(90, SHRUB, .7)]], vine: [['glossy', blob(300, [[0, 0, 1.0, .5], [.7, 0, .95, .45], [-.7, 0, .95, .45]], .2), blob(36, [[0, 0, 1.0, .5], [.7, 0, .95, .45], [-.7, 0, .95, .45]], .6)], ['bark', trunk(1.0, .05)]],
  }, reach = { roses: 26, irises: 22, daisies: 20, poppies: 22, vine: 34, pomegranate: 40 }, block = { cypress: .5, plane: .4, pine: .35, fruit: .3, laden: .3, pomegranate: .7, palm: .32 };
  const put = (el, kind, x, y, z, s = 1, stops = true) => { const o = { x, y, z: z - .03, rot: rnd() * 6.28, s: s * (.9 + rnd() * .2) }; for (const [mat, near, far] of kinds[kind]) S.put(el, mat, kind, near, o, far || null, reach[kind] || 55); if (stops && block[kind]) S.nav.posts.push({ c: [x, y, block[kind] * s], z: z - 1, h: z + 5 }); };
  const wild = (el, kind, x, y, s, stops) => put(el, kind, x, y, at(x, y), s, stops);

  // ---------- water ----------
  // A stone channel level with the ground: two rows of slabs and 25 cm of water between them (Pasargadae).
  function channel(el, x0, y0, x1, y1, z) { const along = x0 !== x1, a = Math.min(x0, x1), b = Math.max(x0, x1), c = Math.min(y0, y1), d = Math.max(y0, y1), g = S.mesh(el, 'limestone'), n = Math.max(1, Math.round((along ? b - a : d - c) / 1.1)); for (let i = 0; i < n; i++) for (const s of [-1, 1]) { const p = i / n, q = (i + 1) / n, j = .006, up = .05 + .012 * rnd(); along ? g.box(lerp(a, b, p) + j, lerp(a, b, q) - j, y0 + Math.min(s * .125, s * .42), y0 + Math.max(s * .125, s * .42), z - .05, z + up) : g.box(x0 + Math.min(s * .125, s * .42), x0 + Math.max(s * .125, s * .42), lerp(c, d, p) + j, lerp(c, d, q) - j, z - .05, z + up); } along ? sheet(el, a, b, y0 - .13, y0 + .13, z + .022) : sheet(el, x0 - .13, x0 + .13, c, d, z + .022); }
  const sheet = (el, a, b, c, d, z, mat = 'water') => S.mesh(el, mat).quad([a, c, z], [b, c, z], [b, d, z], [a, d, z]);
  function basin(el, x, y, z, w = .44, l = w, rim = .3, up = .07) { const g = S.mesh(el, 'limestone'), W = w + rim, L = l + rim; g.box(x - W, x + W, y - L, y - l, z - .05, z + up).box(x - W, x + W, y + l, y + L, z - .05, z + up).box(x - W, x - w, y - l, y + l, z - .05, z + up).box(x + w, x + W, y - l, y + l, z - .05, z + up); sheet(el, x - w, x + w, y - l, y + l, z + Math.min(.03, up - .02) + (up > .2 ? up - .12 : 0)); if (up > .2) S.solid(x - W, x + W, y - L, y + L, z - .1, z + up + .6); }
  const lotus = (el, x, y, w, l, z, n) => { for (let i = 0; i < n; i++) { const o = { x: x + (rnd() * 2 - 1) * w, y: y + (rnd() * 2 - 1) * l, z: z + .012 + .004 * (i % 3), rot: rnd() * 6, s: .7 + rnd() * .6 }; S.put(el, 'glossy', 'pad', () => { const g = new Geo(), m = 14; for (let k = 0; k < m; k++) { const f = t => [Math.cos(.25 + t * 5.8) * .19, Math.sin(.25 + t * 5.8) * .19, .006]; const A = f(k / m), B = f((k + 1) / m), id = [[0, 0, 0], A, B].map(v => g.vert(...v, v[0] * .4, v[1] * .4, .95)); g.i.push(...id); } return g; }, o); if (i % 3 === 0) S.put(el, i % 2 ? 'blossom' : 'iris', 'lotus', () => sprays(9, 3, (q, t) => ({ p: [0, 0, .02], d: [Math.cos(t * 6.28) * .55, Math.sin(t * 6.28) * .55, .75], s: .15, w: .5, up: 1 })), { ...o, x: o.x + .12 }); } };
  const lawn = (el, a, b, c, d, z) => { sheet(el, a, b, c, d, z + .045, 'turf'); S.nav.lawns.push([a, b, c, d]); };
  // Flowers in drifts along a line, a few of one kind together.
  const border = (el, x0, y0, x1, y1, z, list, gap = .8, wide = .35) => { const L = Math.hypot(x1 - x0, y1 - y0), n = Math.round(L / gap); let k = 0, left = 0; for (let i = 0; i <= n; i++) { if (!left--) { k = Math.floor(rnd() * list.length); left = 2 + Math.floor(rnd() * 5); } const t = i / n, j = (rnd() - .5) * wide; put(el, list[k], lerp(x0, x1, t) + (x0 === x1 ? j : 0), lerp(y0, y1, t) + (y0 === y1 ? j : 0), z, 1 + rnd() * .25); } };
  // An earth ditch between low banks, on the plain.
  function ditch(el, pts, { half = .55, water = .12, bank = .34, stone = false } = {}) {
    const g = S.mesh(el, stone ? 'limestone' : 'soil'), w = S.mesh(el, 'water'), side = stone ? [[half + .42, -.06], [half + .38, bank], [half, bank], [half, 0]] : [[half + 1.15, -.04], [half + .55, bank], [half + .3, bank * .9], [half, .02]];
    const rows = pts.map(([x, y], i) => { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]), nx = -(b[1] - a[1]) / l, ny = (b[0] - a[0]) / l, z = at(x, y), P = (o, up) => { const X = x + nx * o, Y = y + ny * o; return [X, Y, (stone ? z : at(X, Y)) + up + (stone ? .05 * Math.sin(x * 3 + y * 5) : 0)]; }; return { l: side.map(([o, u]) => P(o, u)), r: side.map(([o, u]) => P(-o, u)), w: [[x + nx * half, y + ny * half, z + water], [x - nx * half, y - ny * half, z + water]] }; });
    const R = half + .5, wet = (p, q) => S.nav.wet.push([Math.min(p[0], q[0]) - R, Math.max(p[0], q[0]) + R, Math.min(p[1], q[1]) - R, Math.max(p[1], q[1]) + R]), last = pts[pts.length - 1]; if (pts.every(p => p[0] === last[0]) || pts.every(p => p[1] === last[1])) wet(pts[0], last); else pts.slice(1).forEach((p, i) => wet(pts[i], p)); // no dry grass grows in the water
    for (let i = 0; i + 1 < rows.length; i++) { const a = rows[i], b = rows[i + 1]; for (let k = 0; k + 1 < side.length; k++) { g.quad(a.l[k + 1], b.l[k + 1], b.l[k], a.l[k]); g.quad(a.r[k], b.r[k], b.r[k + 1], a.r[k + 1]); } w.quad(a.w[1], b.w[1], b.w[0], a.w[0]); }
  }

  // ---------- the hill and the avenue ----------
  if (S.has('plants')) {
    const el = 'plants'; if (phase !== 'before') for (let i = 0; i < 26; i++) for (const s of [-1, 1]) { const x = -96 - i * 9, kind = i % 3 === 1 ? 'plane' : i % 6 === 3 ? 'pine' : 'cypress'; if (Math.abs(((x + 156) % 96 + 96) % 96) < 5) continue; if (done && s > 0 && x < -154 && x > -200) continue; if (done && x > -154 && x < -98) { if (Math.abs(x + 126) > 3 && (s < 0 || x > -122)) put(el, 'cypress', x, 125.5 + s * 10.6, PLAIN, .8); continue; } wild(el, kind, x, 125.5 + s * 11, .85 + rnd() * .3); }
    for (let i = 0; i < 900; i++) { const far = rnd(), a = rnd() * 6.283, d = 90 + far * far * 900, x = Math.cos(a) * d + 90, y = Math.sin(a) * d; if (x > -70 && x < 240 && y > -330 && y < 240) continue; if (x < -95 && x > -460 && y > -250 && y < 330) continue; const hill = at(x, y) > 6; if (!hill && rnd() < .45) continue; hill && rnd() < .16 ? wild(el, 'almond', x, y, .32 + rnd() * .22, false) : wild(el, 'shrub', x, y, .6 + rnd() * .9, false); }
  }

  // ---------- gardens on the plain: a grid of ditches, planted cell by cell ----------
  if (S.has('garden-plain')) {
    const el = 'garden-plain', X = [-156, -252, -348, -444], rows = [[36, 96], [156, 228], [240, 312], [-156, -84], [-240, -168]], used = (i, j) => i < 2 || (i === 2 && (j === 1 || j === 2));
    for (const [i, x] of X.entries()) for (const [a, b] of i === 3 ? [[150, 318]] : [[30, 104], [147, 318], [-246, -78]]) for (const s of [-2.2, 2.2]) ditch(el, line(a, b, 6).map(y => [x + s, y]));
    for (const y of [30, 104, 147, 234, 318, -78, -162, -246]) { const last = y > 140 ? 3 : 2; for (let i = 0; i < last; i++) ditch(el, line(X[i] - 3.8, X[i + 1] + 3.8, 6).map(x => [x, y])); }
    const plan = [['laden', 'fruit', 'pomegranate', 'palm', 'fruit'], ['vine', 'laden', 'grove', 'fruit', 'pomegranate'], [null, 'fruit', 'laden']];
    X.slice(0, 3).forEach((x, i) => rows.forEach(([a, b], j) => {
      if (!used(i, j)) return; const what = plan[i][j], x0 = x - 92, x1 = x - 6, ax = [x0, ...line(Math.ceil(x0 / 12) * 12, Math.floor(x1 / 12) * 12, 12), x1], ay = [a, ...line(Math.ceil(a / 12) * 12, Math.floor(b / 12) * 12, 12), b], g = S.mesh(el, 'turf'), P = (u, v) => [u, v, at(u, v) + .05];
      for (let p = 0; p + 1 < ax.length; p++) for (let q = 0; q + 1 < ay.length; q++) if (ax[p + 1] - ax[p] > .01 && ay[q + 1] - ay[q] > .01) g.quad(P(ax[p], ay[q]), P(ax[p + 1], ay[q]), P(ax[p + 1], ay[q + 1]), P(ax[p], ay[q + 1])); S.nav.lawns.push([x0, x1, a, b]);
      const dx = what === 'vine' ? 2.6 : what === 'pomegranate' ? 6 : what === 'grove' ? 11 : 9, dy = what === 'vine' ? 6 : dx, M = Math.floor((x1 - x0 - 4) / dx), N = Math.floor((b - a - 4) / dy);
      for (let p = 0; p <= M; p++) for (let q = 0; q <= N; q++) { if (rnd() < .05) continue; const jit = what === 'grove' ? 3.5 : .7, X1 = x0 + 2 + p * dx + (what === 'vine' ? 0 : (rnd() - .5) * jit), Y1 = a + 2 + q * dy + (q % 2 && what === 'grove' ? 3 : 0) + (what === 'vine' ? 0 : (rnd() - .5) * jit); if (what === 'vine') { const o = { x: X1, y: Y1, z: at(X1, Y1), rot: rnd() < .5 ? 0 : Math.PI, s: .9 + rnd() * .25 }; for (const [mat, near, far] of kinds.vine) S.put(el, mat, 'vine', near, o, far || null, 34); } else wild(el, what === 'grove' ? ['pine', 'plane', 'cypress'][Math.floor(rnd() * 3)] : what, X1, Y1, (what === 'fruit' || what === 'laden' ? .72 : what === 'pomegranate' ? 1.1 : .95) + rnd() * .2); }
    }));
    for (const y of [150.2, 100.8]) for (let i = 0; i < 60; i++) { const x = -160 - i * 1.45; wild(el, ['poppies', 'irises', 'daisies'][Math.floor(i / 5 + (y > 120 ? 0 : 1)) % 3], x, y + rnd() * .8, 1.1); }
  }
  // The canal along the foot of the hill, from the north; it follows one level, falling 2 in 1000.
  if (S.has('canal')) { const pts = []; for (let y = 780; y >= 324; y -= 8) { const z = -10.35 - (780 - y) * .0011; let x = -230; while (x < 60 && at(x, y) < z) x += 1; pts.push([x, y]); } for (let k = 0; k < 6; k++) for (let i = 1; i + 1 < pts.length; i++) pts[i][0] = (pts[i - 1][0] + 2 * pts[i][0] + pts[i + 1][0]) / 4; ditch('canal', pts, { half: .27, water: .16, bank: .3, stone: true }); }
  // The square cistern cut into the rock above the terrace: its low wall, and planks with an opening.
  if (S.has('cistern')) { const el = 'cistern', x = 285, y = -106, r = 2.075, z = Math.max(...[-r, r].flatMap(a => [-r, r].map(b => at(x + a, y + b)))) + .1, g = S.mesh(el, 'limestone'); for (const [a, b, c, d, t] of [[r, r + .55, -r - .55, r + .55, .55], [-r - .4, -r, -r - .4, r + .4, .12], [-r, r, r, r + .4, .12], [-r, r, -r - .4, -r, .12]]) g.box(x + a, x + b, y + c, y + d, z - 2.5, z + t); const w = S.mesh(el, 'cedar'); for (let i = 0; i < 14; i++) { const a = x - r + i * 2 * r / 14, b = a + 2 * r / 14 - .015; if (i > 4 && i < 9) { w.box(a, b, y - r, y - .6, z, z + .07); w.box(a, b, y + .6, y + r, z, z + .07); } else w.box(a, b, y - r, y + r, z, z + .07); } sheet(el, x - .65, x + .65, y - .65, y + .65, z - .25); }
  if (!done) return { at, put, wild, ditch };

  // ---------- the palace garden: two beds inside a stone channel, as at Pasargadae ----------
  if (S.has('garden-palace')) {
    const el = 'garden-palace', z = FLOOR, X = [2, 15, 28, 41, 54], Y = [-80, -70.5, -61];
    const run = (a, b, y) => { for (let i = 0; i + 1 < X.length; i++) channel(el, X[i] + .74, y, X[i + 1] - .74, y, z); void a; void b; }; run(0, 0, Y[0]); run(0, 0, Y[2]);
    for (const x of [2, 54]) for (let i = 0; i < 2; i++) channel(el, x, Y[i] + .74, x, Y[i + 1] - .74, z); channel(el, 28, Y[0] + .74, 28, Y[1] - 3.3, z); channel(el, 28, Y[1] + 3.3, 28, Y[2] - .74, z);
    for (const x of X) for (const y of Y) if ((x !== 28 || y !== Y[1]) && (y !== Y[1] || x === 2 || x === 54)) basin(el, x, y, z); basin(el, 28, Y[1], z, 4.2, 2.9, .4, .36); lotus(el, 29.6, Y[1] + .7, 1.9, 1.5, z + .27, 26);
    for (const [a, b] of [[3.4, 22.6], [33.4, 52.6]]) {
      lawn(el, a, b, -78.6, -62.4, z); const m = (a + b) / 2; put(el, 'plane', m, Y[1], z, 1.15);
      for (const x of [a + 2.6, b - 2.6]) for (const y of [-75.6, -65.4]) put(el, 'laden', x, y, z, .62); for (const y of [-75.8, -65.2]) put(el, 'pomegranate', m, y, z, 1); for (const x of [a + 2.2, b - 2.2]) put(el, 'pomegranate', x, Y[1], z, .95);
      for (const y of [-78.9, -62.1]) border(el, a, y, b, y, z, ['roses', 'irises', 'poppies', 'daisies']); for (const x of [a - .3, b + .3]) border(el, x, -78, x, -63, z, ['roses', 'irises', 'poppies']);
    }
    for (const s of [-1, 1]) for (const t of [-1, 1]) put(el, 'palm', 28 + s * 3.6, Y[1] + t * 6, z, .95); border(el, 23.4, -78.7, 27.2, -78.7, z, ['irises']); border(el, 28.8, -78.7, 32.6, -78.7, z, ['irises']);
    for (const x of [-.4, 56.4]) for (let y = -82.5; y < -58; y += 4.9) put(el, 'cypress', x, y, z, .82); for (let i = 0; i < 12; i++) { const x = 3.6 + i * 4.5; if (Math.abs(x - 28) > 5) put(el, 'cypress', x, -58.4, z, .8 + .1 * (i % 2)); } for (const x of [4, 13, 43, 52]) put(el, 'pine', x, -83.4, z, .74);
  }

  // ---------- the garden before the stairway: a long pool in the avenue, water and flowers along both sides ----------
  if (S.has('garden-avenue')) {
    const el = 'garden-avenue', z = PLAIN, Y = 125.5, X = [-152, -139, -126, -113, -100], x0 = -151, x1 = -101, mid = -126; basin(el, -125, Y, z, 14, 2.3, .55, .3); lotus(el, -135, Y, 3, 1.7, z + .21, 26); lotus(el, -115, Y, 2.6, 1.7, z + .21, 20);
    for (const s of [-1, 1]) {
      const y = d => Y + s * d; for (let i = 0; i + 1 < X.length; i++) channel(el, X[i] + .74, y(7.6), X[i + 1] - .74, y(7.6), z); for (const x of X) basin(el, x, y(7.6), z);
      for (const [a, b] of [[x0, mid - 1.4], [mid + 1.4, x1]]) {
        lawn(el, a, b, Math.min(y(9.4), y(20)), Math.max(y(9.4), y(20)), z); border(el, a, y(8.75), b, y(8.75), z, ['roses', 'irises', 'poppies', 'daisies'], .62, .3); border(el, a, y(20.5), b, y(20.5), z, ['roses', 'daisies', 'irises'], .9);
        const m = (a + b) / 2; if (s < 0 || a > mid) put(el, 'plane', m, y(15.6), z, 1.1); for (const x of [a + 3, b - 3]) { put(el, 'pomegranate', x, y(12.6), z, 1.1); put(el, 'laden', x + 1, y(17.6), z, .72); } for (const x of [m - 4.4, m + 4.4]) put(el, 'roses', x, y(11.2), z, 1.7);
      }
      for (const x of [-142.6, -107.4]) put(el, 'palm', x, y(4.3), z, 1);
    }
  }

  // ---------- garden courts between the Harem's west wing and the wall ----------
  if (S.has('garden-harem')) {
    const el = 'garden-harem', z = LOW, y = -212.4; for (let i = 0; i < 3; i++) channel(el, -4 + i * 13.5 + .74, y, -4 + (i + 1) * 13.5 - .74, y, z); for (let i = 0; i < 4; i++) basin(el, -4 + i * 13.5, y, z); channel(el, -14.5, -177, -14.5, -200, z); basin(el, -14.5, -201, z, 1.4, 1.4, .4, .3);
    lawn(el, -4.6, 38.6, -211.4, -206, z); lawn(el, -4.6, 38.6, -219.4, -213.4, z); lawn(el, -28, -15.6, -187, -175, z); lawn(el, -22, -15.6, -203, -188, z);
    for (const x of [4, 17, 30]) put(el, 'plane', x, -216.2, z, 1.25); for (let x = -3; x < 40; x += 6.5) put(el, 'cypress', x, -220.2, z, .95); for (const x of [-2, 10.5, 23.5, 36]) put(el, 'pomegranate', x, -208.4, z, 1.05); for (const x of [10.5, 23.5, 37]) put(el, 'palm', x, -215.6, z, 1.1); for (const [x, yy] of [[-26, -177.5], [-20, -178], [-25.5, -184.5], [-19, -185], [-19.5, -193], [-19, -199.5]]) put(el, 'laden', x, yy, z, .75); for (const [x, yy] of [[-11.5, -177], [-11.5, -186], [-11.5, -195]]) put(el, 'cypress', x, yy, z, .95);
    border(el, -4, -211.2, 38, -211.2, z, ['roses', 'irises', 'poppies']); border(el, -4, -213.6, 38, -213.6, z, ['roses', 'daisies', 'irises']); border(el, -15.8, -178, -15.8, -199, z, ['roses', 'irises']);
  }

  // ---------- trees along the walls of the north court ----------
  if (S.has('court-trees')) { const el = 'court-trees', pit = (x, y, kind, s) => { const g = S.mesh(el, 'limestone'); g.box(x - 1, x + 1, y - 1, y - .8, -.05, .1).box(x - 1, x + 1, y + .8, y + 1, -.05, .1).box(x - 1, x - .8, y - .8, y + .8, -.05, .1).box(x + .8, x + 1, y - .8, y + .8, -.05, .1); sheet(el, x - .8, x + .8, y - .8, y + .8, .04, 'soil'); put(el, kind, x, y, .04, s); put(el, 'roses', x + .5, y - .5, .04, .8, false); }; for (let i = 0; i < 7; i++) pit(95.6, 54 + i * 7, i % 2 ? 'pine' : 'cypress', i % 2 ? .85 : .9); for (let i = 0; i < 9; i++) pit(27 + i * 7, 107, i % 3 === 1 ? 'palm' : i % 3 === 2 ? 'pine' : 'cypress', .88); }

  // ---------- the pool garden south of the terrace ----------
  if (S.has('garden-south')) {
    const el = 'garden-south', z = PLAIN, c = -290, X0 = 26, X1 = 94; basin(el, 60, c, z, 28, 10, .8, .4); lotus(el, 78, c + 5, 7, 3.6, z + .31, 60); lotus(el, 42, c - 5.5, 6, 3, z + .31, 40);
    for (const [a, b, p, q] of [[X0 - 8, X1 + 8, c + 14, c + 27], [X0 - 8, X1 + 8, c - 27, c - 14], [X0 - 18, X0 - 10, c - 27, c + 27], [X1 + 10, X1 + 18, c - 27, c + 27]]) lawn(el, a, b, p, q, z);
    for (let x = X0 - 4; x <= X1 + 4; x += 9) for (const s of [-1, 1]) { put(el, 'plane', x, c + s * 17.5, z, 1.1); put(el, 'laden', x + 4.5, c + s * 23, z, .75); } for (const x of [X0 - 14, X1 + 14]) for (let y = c - 24; y <= c + 24; y += 6) put(el, 'cypress', x, y, z, 1); for (let x = X0; x < X1; x += 13.5) for (const s of [-1, 1]) put(el, 'palm', x, c + s * 12.8, z, 1.05); for (const s of [-1, 1]) border(el, X0 - 6, c + s * 14.6, X1 + 6, c + s * 14.6, z, ['irises', 'poppies', 'roses', 'daisies'], 1.1);
  }

  // ---------- animals, and people with them ----------
  if (S.has('animals')) {
    const el = 'animals', a = (name, x, y, z, rot, s = 1) => S.statue(el, 'hide', name, { x, y, z, rot, s: s * (.96 + rnd() * .08) }, name === 'duck' || name === 'dove' ? 12 : 30), solid = (x, y, z, r = .7) => S.nav.posts.push({ c: [x, y, r], z, h: z + 2 }), big = (n, x, y, z, rot, s) => { a(n, x, y, z, rot, s); solid(x, y, z); };
    big('horse', -66.5, 134.6, PLAIN, .1); person(-65, 135.6, PLAIN, 'mede', -.2); big('horse', -69.6, 135.4, PLAIN, .15); big('camel', -96, 121.6, PLAIN, .05); person(-93.6, 122.6, PLAIN, 'bearer', 0); big('camel', -101, 122, PLAIN, -.05); big('bull', -112, 129.4, PLAIN, .1); person(-109.8, 130.4, PLAIN, 'bearer2', 0); big('ram', -76, 141, PLAIN, .2); big('ram', -77.6, 142, PLAIN, -.1); person(-78.8, 140.4, PLAIN, 'mede', .1);
    big('horse', 86, 33, 0, 2.8); person(84.4, 34.4, 0, 'mede', 2.6); big('horse', 89.4, 32.2, 0, 2.7); big('ram', 18.6, 71.4, 0, 2.9); big('ram', 20.2, 72.2, 0, 3.1); person(21.8, 72.4, 0, 'mede', 3.0);
    for (const [x, y, r] of [[-190, 166, 0], [-193, 168, 1], [-189, 170, 2.2], [-196, 164, 4], [-199, 170, .4], [-186, 176, 5]]) big('ram', x, y, at(x, y), r, .92);
    for (const [x, y, r] of [[26.2, -70, .4], [26.9, -71.2, .9], [25.4, -71.6, 2.4], [27.6, -69.2, 5.1]]) a('duck', x, y, FLOOR + .23, r); for (let i = 0; i < 14; i++) a('duck', 50 + rnd() * 22, -297 + rnd() * 13, PLAIN + .27, rnd() * 6);
    for (const [x, y, z, n, r] of [[24, 98, 0, 9, 3], [11, 100, 0, 6, 2.2], [88, 62, 0, 8, 3], [-78, 122, PLAIN, 7, 2.4], [20, -86.8, FLOOR, 8, 2.2], [36, -88, FLOOR, 5, 1.6]]) for (let i = 0; i < n; i++) { const t = rnd() * 6.28, d = Math.sqrt(rnd()) * r; a('dove', x + Math.cos(t) * d, y + Math.sin(t) * d, z, rnd() * 6.28); }
    person(17.4, -84.6, FLOOR, 'noble', .6); person(18.6, -83.8, FLOOR, 'noble2', 3.6); person(33.4, -82.2, FLOOR, 'bearer2', 1.8); person(38.2, -81.4, FLOOR, 'mede', 1.4); person(20.6, -213.4 + 1.6, LOW, 'bearer', 1.4); person(-170, 152.6, at(-170, 152.6), 'bearer', .3); person(-181, 160, at(-181, 160), 'mede', 2.2); person(-150, 140, PLAIN, 'bearer2', -.6);
    S.flocks.push([-10, 70, 17, 26, 17], [30, -72, 15, 18, 12], [-170, 150, 4, 30, 16], [150, 60, 20, 32, 14]);
  }
}
