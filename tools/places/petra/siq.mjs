// What people made in the canyon and along the road to the theatre: paving, water channels, god blocks, the caravan in stone, tombs, seats.
import { readFileSync } from 'node:fs';
import { carve, Geo, random } from '../lib.mjs';
import { ground, lines, pace, face } from './land.mjs';
import { capital, PROFILE, rake, scaled, shaft, sweep } from './shapes.mjs';

export const at = (line, x, y) => { let s = 0, best = 1e9, q = 0; for (let i = 1; i < line.length; i++) { const a = line[i - 1], b = line[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]), t = Math.max(0, Math.min(1, ((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / l / l)), d = Math.hypot(x - a[0] - t * (b[0] - a[0]), y - a[1] - t * (b[1] - a[1])); if (d < best) { best = d; q = s + t * l; } s += l; } return q; };
// A spot on a cliff: where it is and which way one looks from the rock to the path.
export function spot(line, side, s, out = 0) { const P = pace(line, side, .5), p = P[Math.max(0, Math.min(P.length - 1, Math.round(s / .5)))]; return { x: p[0] - p[3] * out, y: p[1] - p[4] * out, rot: Math.atan2(-p[4], -p[3]) + Math.PI / 2, n: [p[3], p[4]] }; } // rot: turns a front that faces -y towards the path

const PANEL = JSON.parse(readFileSync(new URL('../../../public/places/petra/reliefs.json', import.meta.url))).panels;
const SITES = { // on which wall, near which point, how wide, how high the rock was dressed
  relief: ['south', 176, 83, 26, 5.4], society: ['north', -128, 112, 4.4, 3.4], block1: ['north', 128, 80, 3.4, 4.2], block2: ['south', 118, 54, 5, 4.4], block3: ['north', 202, 98, 3.4, 4],
};
export function cuts(none) {
  const south = [], north = []; if (none) return { south, north };
  for (const [wall, x, y, w, z] of Object.values(SITES)) { const L = lines[wall], s = at(L, x, y); (wall === 'south' ? south : north).push({ from: s - w / 2, to: s + w / 2, z, o: .15 }); }
  south.push({ from: at(lines.south, -196, 114), to: at(lines.south, -352, 124), z: 36, o: .5 }, { from: at(lines.south, -339, 152), to: at(lines.south, -400, 216), z: 26, o: .5 }, { from: at(lines.south, -440, 239), to: at(lines.south, -458, 335), z: 27, o: 0 });
  north.push({ from: at(lines.north, -196, 160), to: at(lines.north, -222, 240), z: 24, o: .5 }, { from: at(lines.north, -300, 380), to: at(lines.north, -286, 600), z: 20, o: .5 });
  return { south, north };
}

const strip = (g, P, profile) => { // draw an outline along a line that rises and falls; P: [x, y, z, out x, out y]
  const q = (i, j) => { const [x, y, z, ox, oy] = P[i], [a, b] = profile[j]; return [x + ox * a, y + oy * a, z + b]; }; for (let i = 0; i + 1 < P.length; i++) for (let j = 0; j + 1 < profile.length; j++) g.quad(q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)); return g; };

export function canyon(S, ruin) {
  const rnd = random(71), S0 = at(lines.south, 365, -10), S1 = at(lines.south, 33, 9.4), N0 = at(lines.north, 365, 12), N1 = at(lines.north, 33, 16);
  // paving: large squared stones, laid in rows across the path
  { const g = S.mesh('paving', 'pavement'), P = pace(lines.path, 1, 1); let s = at(lines.path, 352, -3); const end = at(lines.path, -178, 127); while (s < end) { const l = .62 + .5 * rnd(), i = Math.round(s), p = P[i], q = P[Math.min(P.length - 1, i + 1)], dx = q[0] - p[0], dy = q[1] - p[1], L = Math.hypot(dx, dy), u = [dx / L, dy / L], v = [-u[1], u[0]], inPlaza = p[0] < 24 && p[0] > -16, W = inPlaza ? 3.2 : 2.3, f = s - i; let o = -W + .5 * rnd();
      while (o < W - .1) { const w = .55 + .75 * rnd(), a = o, b = Math.min(W + .3, o + w); o = b + .025; if (rnd() < (ruin ? .82 : .02)) continue; const c = (t, k) => { const x = p[0] + u[0] * (f + t) + v[0] * k, y = p[1] + u[1] * (f + t) + v[1] * k; return [x, y, ground(x, y)]; }, z = .05 + .035 * rnd(), tilt = (rnd() - .5) * .02, Q = [c(0, a), c(0, b), c(l - .02, b), c(l - .02, a)].map((k, j) => [k[0], k[1], k[2] + z + (j > 1 ? tilt : -tilt)]); const n = [Q[3], Q[2], Q[1], Q[0]]; g.quad(...n); for (let j = 0; j < 4; j++) { const A = n[j], B = n[(j + 1) % 4]; g.quad([A[0], A[1], A[2] - .16], [B[0], B[1], B[2] - .16], B, A); } }
      s += l; } }
  // the open channel on the left as one comes in, partly cut from the rock, under loose slabs
  const wall = (line, side, a, b, k, z) => pace(line, side, .8).filter(p => p[2] > a && p[2] < b).map(([x, y, , nx, ny]) => { const g = ground(x, y), o = Math.min(...[0, .5, 1, 1.6].map(h => face(x, y, g + z + h, true))) + k; return [x + nx * o, y + ny * o, g, -nx, -ny]; });
  { const P = wall(lines.south, 1, S0, S1, .25, 0), g = S.mesh('channel', 'rosehewn'); strip(g, P, [[1.02, -.6], [.98, .62], [.96, .66], [.80, .67], [.78, .64], [.78, .30], [.30, .30], [.30, .70], [-.5, .72]]); 
    const w = S.mesh('channel', 'water'); if (!ruin) strip(w, P, [[.79, .46], [.29, .46]]);
    const slab = S.mesh('channel', 'pavement'); for (let i = 0; i + 1 < P.length; i++) { if (rnd() < (ruin ? .93 : i % 13 < 3 ? 1 : .03)) continue; const [x, y, z, ox, oy] = P[i], [X, Y, Z] = P[i + 1], h = .69 + .02 * rnd(), q = (t, a, b) => [x + (X - x) * t + ox * a, y + (Y - y) * t + oy * a, z + (Z - z) * t + b], e = [.02 + .03 * rnd(), .97], T = [q(e[0], .97, h + .13), q(e[1], .97, h + .13), q(e[1], .1, h + .14), q(e[0], .1, h + .14)]; slab.quad(...T); const B = T.map(p => [p[0], p[1], p[2] - .14]); for (let j = 0; j < 4; j++) slab.quad(B[j], B[(j + 1) % 4], T[(j + 1) % 4], T[j]); } }
  // the line of clay pipes on the right, bedded in lime in a groove higher up the wall
  { const P = wall(lines.north, -1, N0, N1, .1, 1.3).reverse(), g = S.mesh('pipeline', 'rosehewn'), lime = S.mesh('pipeline', 'lime'); strip(g, P, [[.05, .85], [.44, 1.22], [.45, 1.28], [.38, 1.30], [-.4, 1.32]]); strip(lime, P, [[.36, 1.30], [.33, 1.37], [-.1, 1.44]]);
    const pipe = () => { const q = new Geo(); q.sheet(10, 4, (u, v) => { const a = u * Math.PI * 2, r = v < .2 ? .115 : v > .9 ? .085 : .102 + .004 * Math.sin(v * 40); return [v * .42, Math.cos(a) * r, Math.sin(a) * r]; }, true); return q; }; for (let i = 0; i + 1 < P.length; i++) { const [x, y, z, ox, oy] = P[i], [X, Y, Z] = P[i + 1], L = Math.hypot(X - x, Y - y), rot = Math.atan2(Y - y, X - x); for (let k = 0; k < 2; k++) { if (ruin && rnd() < .8) continue; const t = k / 2; S.put('pipeline', 'terracotta', 'pipe', pipe, { x: x + (X - x) * t + ox * .15, y: y + (Y - y) * t + oy * .15, z: z + (Z - z) * t + 1.44, rot, s: L / 2 / .40 }, () => new Geo().box(0, .42, -.09, .09, -.09, .09), 26); } } }
  // god blocks in their niches
  const block = kind => () => { const g = new Geo(); if (kind === 2) { g.box(-2.2, 2.2, -.05, .3, .7, 1.05); for (const [x, w, h] of [[-1.25, .42, .85], [0, .6, 1.35], [1.25, .42, .85]]) { g.box(x - w / 2, x + w / 2, -.22, .3, 1.05, 1.05 + h); } g.add(gate(4, 1.05, 2.0)); return g; }
    g.add(gate(1.3, 1.0, 1.55)); g.box(-.27, .27, -.2, .3, 1.1, 2.0 + .1 * kind); g.box(-.42, .42, -.26, .3, 1.0, 1.1); if (kind) for (const s of [-1, 1]) g.box(s * .13 - .06, s * .13 + .06, -.225, 0, 1.62, 1.74); if (kind) g.box(-.035, .035, -.235, 0, 1.36, 1.7); return g; };
  const gate = (w, z0, h) => { const g = new Geo(), k = w / 2, y = -.1; for (const s of [-1, 1]) { g.box(s * (k + .14) - .13, s * (k + .14) + .13, y, .3, z0 - .1, z0 + h); } sweep(g, [[-k - .3, .3], [-k - .3, y], [k + .3, y], [k + .3, .3]], z0 + h, scaled(PROFILE.architrave(.2), .8)); const t = z0 + h + .2, r = Math.min(.5, w * .2); g.slab([[-k - .3, t], [k + .3, t], [0, t + r]], 'x', y, .3); const pr = scaled(PROFILE.cornice(.16), .28); rake(g, -k - .36, t, 0, t + r, y, pr); rake(g, 0, t + r, k + .36, t, y, pr); return g; };
  for (const [id, kind] of [['block1', 1], ['block2', 2], ['block3', 0]]) { const [w, x, y] = SITES[id], L = lines[w], p = spot(L, w === 'south' ? 1 : -1, at(L, x, y), -.12); S.put('god-blocks', 'rosecut', id, block(kind), { x: p.x, y: p.y, z: ground(p.x, p.y) + .25, rot: p.rot }); }
  // the caravan in the rock: two camels and a man, larger than life, half sunk into the wall
  { const L = lines.south, s0 = at(L, 176, 83), el = 'caravan-relief', put = (who, ds, o, k) => { const p = spot(L, 1, s0 + ds, o); S.statue(el, 'figure', who, { x: p.x, y: p.y, z: ground(p.x, p.y) + .95, rot: p.rot + Math.PI, s: k }, 34); }; for (const g of [0, 1]) { const m = g * 13.4 - 6.7, p = spot(L, 1, s0 + m, .12); S.mesh(el, 'rosecut').add(new Geo().box(-5.2, 5.2, -.9, .4, -.2, .95), { x: p.x, y: p.y, z: ground(p.x, p.y), rot: p.rot }); if (ruin) continue; for (const q of [-2.55, 2.55]) { put('camel-stone', m + q - .75, .22, 1.22); put('leader', m + q + 2.05, .10, 1.36); } } }
  // a real text, brought here from the plateau of ed-Deir
  if (!ruin) { const [w, x, y] = SITES.society, L = lines[w], p = spot(L, -1, at(L, x, y), -.02), z = ground(p.x, p.y) + 1.05, c = Math.cos(p.rot), n = Math.sin(p.rot), q = (a, b, o) => [p.x + c * a + n * o, p.y + n * a - c * o, z + b]; S.mesh('inscription', 'rosecut').add(new Geo().box(-1.45, 1.45, -.02, 1.6, -1.3, 1.45), { x: p.x, y: p.y, z, rot: p.rot }); S.mesh('inscription', 'carved').card(q(-1.3, 0, .026), q(1.3, 0, .026), q(1.3, 1.3, .026), q(-1.3, 1.3, .026), PANEL.society.uv); }
}

// ---------- tombs with stepped tops ----------
export function tomb(kind, w, h, high) {
  const g = new Geo(), k = w / 2, d = 4.5, door = 1.05 + w * .05, dh = 2.5 + h * .06;
  const body = carve([[-k, k, 0, d, 0, h]], [[-door / 2, door / 2, -.1, 1.2, .3, dh], [-k * .7, k * .7, 1.1, 4.2, .3, 3.4]]).geo; g.add(body);
  const ring = [[-k, .3], [-k, 0], [k, 0], [k, .3]], cav = [[0, 0], [.03, .1], [.10, .1], [.10, .2], [.05, .25], [.10, .45], [.24, .62], [.45, .72], [.45, .88], [0, .88]];
  const steps = (z0, n, unit, y0, wide) => { for (const s of [-1, 1]) for (let i = 0; i < n; i++) g.box(s < 0 ? -k : k - wide + i * wide / n, s < 0 ? -k + wide - i * wide / n : k, y0, 1.2, z0 + i * unit, z0 + (i + 1) * unit); };
  if (kind === 0 || kind === 1) { for (let r = 0; r <= kind; r++) { const z = h - 1.25 - r * 1.75; sweep(g, ring, z - .34, scaled(PROFILE.cornice(.24), .3)); const n = Math.round(w / 1.15), u = w / n; for (let i = 0; i < n; i++) { const c = -k + u * (i + .5); for (const [a, z0, z1] of [[.5, 0, .3], [.36, .3, .6], [.2, .6, .9], [.07, .9, 1.15]]) g.box(c - a * u, c + a * u, -.14, 0, z + z0, z + z1); } } }
  else { sweep(g, ring, h - .9, cav); steps(h - .02, 5, .42, 0, k * .92); if (kind === 3) { sweep(g, ring, h - 2.2, scaled(PROFILE.cornice(.4), .4)); for (const s of [-1, 1]) { g.box(s * (k - .32) - .3, s * (k - .32) + .3, -.16, 0, 0, h - 2.75); g.add(new Geo().box(-.42, .42, -.26, 0, h - 2.75, h - 2.5), { x: s * (k - .32) }); g.box(s * (k - .32) - .36, s * (k - .32) + .36, -.2, 0, h - 2.95, h - 2.75); } } }
  const y = -.02; for (const s of [-1, 1]) g.box(s * (door / 2 + .2) - .17, s * (door / 2 + .2) + .17, y - .12, 0, .3, dh); g.box(-door / 2 - .42, door / 2 + .42, y - .16, 0, dh, dh + .3); sweep(g, [[-door / 2 - .42, 0], [-door / 2 - .42, -.16], [door / 2 + .42, -.16], [door / 2 + .42, 0]], dh + .3, scaled(PROFILE.cornice(.2), .3)); if (kind > 1) { const t = dh + .5, q = door / 2 + .5; g.slab([[-q, t], [q, t], [0, t + .55]], 'x', -.1, 0); const pr = scaled(PROFILE.cornice(.14), .25); rake(g, -q, t, 0, t + .55, -.1, pr); rake(g, 0, t + .55, q, t, -.1, pr); }
  if (high) { const n = 1, p = i => [.9 * i, -1.5 * i]; for (let i = 0; i < n; i++) { const [a, b] = p(i), [c, e] = p(i + 1); g.quad([-k, c, e], [k, c, e], [k, a, b], [-k, a, b]); g.quad([-k, d, e], [-k, c, e], [-k, a, b], [-k, d, b]); g.quad([k, c, e], [k, d, e], [k, d, b], [k, a, b]); } } // an upper tomb runs out into the rock below it
  g.box(-door / 2 - .2, door / 2 + .2, high ? -.2 : -.55, .02, 0, .3); return g;
}
export function tombs(S) {
  const rnd = random(312), TYPES = [[0, 6.2, 9], [1, 7.4, 11.5], [2, 6.6, 9.5], [3, 8.4, 12.5], [1, 5.6, 8.6], [3, 7.2, 11]], far = (w, h) => () => new Geo().box(-w / 2, w / 2, -.1, 4, 0, h);
  const row = (name, el, a, b, tiers) => { const L = lines[name], side = name === 'south' ? 1 : -1, s0 = Math.min(at(L, ...a), at(L, ...b)), s1 = Math.max(at(L, ...a), at(L, ...b)); for (let t = 0; t < tiers; t++) { let s = s0 + 3 + t * 2.5 + rnd() * 2; while (s < s1 - 4) { const i = Math.floor(rnd() * 6), [k, w, h] = TYPES[i], z = t ? 10.5 * t + rnd() * 2 : 0; if (s + w > s1) break; if (rnd() < (t ? .78 : .93)) { const p = spot(L, side, s + w / 2, t ? -.12 : .3); S.put(el, 'tombcut', 'tomb' + i + (t ? 'high' : ''), () => tomb(k, w, h, t > 0), { x: p.x, y: p.y, z: ground(p.x, p.y) + z - .15, rot: p.rot, s: t ? .82 : 1 }, far(w, h), 230); } s += w + .9 + rnd() * 2.4; } } };
  row('south', 'street-of-facades', [-196, 114], [-246, 156], 3); row('south', 'street-of-facades', [-249, 156], [-344, 113], 3); row('south', 'street-of-facades', [-338, 156], [-398, 214], 2); row('north', 'street-of-facades', [-196, 160], [-222, 240], 2); row('north', 'east-cliff-tombs', [-300, 380], [-286, 600], 1);
}

// ---------- the theatre ----------
export const TH = { x: -443, y: 290, r0: 12.2, rows: 45, tread: .74, rise: .385 };
export function theatre(S, ruin) {
  const { x, y, r0, rows, tread, rise } = TH, z0 = ground(x + 8, y), g = S.mesh('theatre', 'tombcut'), a0 = Math.PI * .475, a1 = Math.PI * 1.525, seg = 84, p = (r, i, z) => { const a = a0 + (a1 - a0) * i / seg; return [x + Math.cos(a) * r, y + Math.sin(a) * r, z0 + z]; }, rnd = random(5);
  for (let j = 0; j < rows; j++) { const r = r0 + j * tread, z = .9 + j * rise; for (let i = 0; i < seg; i++) { const aisle = i % 14 === 0 && i; const wear = ruin ? .16 * rnd() : 0; if (aisle) { if (!j) g.quad(p(r, i + 1, z - rise - .9), p(r, i, z - rise - .9), p(r, i, z - rise), p(r, i + 1, z - rise)); for (let q = 0; q < 2; q++) { const A = z - rise + (q + 1) * rise / 2, R = r + q * tread / 2; g.quad(p(R, i + 1, A - rise / 2), p(R, i, A - rise / 2), p(R, i, A), p(R, i + 1, A)); g.quad(p(R, i + 1, A), p(R, i, A), p(R + tread / 2, i, A), p(R + tread / 2, i + 1, A)); } } else { const b = z - rise - (j ? 0 : .9), l = z - .11; g.quad(p(r + .13, i + 1, b), p(r + .13, i, b), p(r + .06, i, l), p(r + .06, i + 1, l)); g.quad(p(r + .06, i + 1, l), p(r + .06, i, l), p(r, i, l + .015), p(r, i + 1, l + .015)); g.quad(p(r, i + 1, l + .015), p(r, i, l + .015), p(r, i, z - wear), p(r, i + 1, z - wear)); g.quad(p(r, i + 1, z - wear), p(r, i, z - wear), p(r + tread, i, z), p(r + tread, i + 1, z)); } } }
  const R = r0 + rows * tread, H = .9 + (rows - 1) * rise; for (let i = 0; i < seg; i++) g.quad(p(R, i + 1, H), p(R, i, H), p(R + 5, i, H), p(R + 5, i + 1, H));
  for (const e of [0, seg]) for (let j = 0; j < rows; j++) { const r = r0 + j * tread, z = .9 + j * rise, A = p(r, e, -2), B = p(r + tread, e, -2), C = p(r + tread, e, z), D = p(r, e, z); e ? g.quad(A, B, C, D) : g.quad(B, A, D, C); } 
  for (let i = 0; i < seg; i += 3) { const q = p(r0 - .5, i, 0), w = p(r0 - .5, i + 3, 0); S.nav.bars.push({ l: [q[0], q[1], w[0], w[1], .4], z: z0 - 1, h: z0 + 4 }); }
  const fl = S.mesh('theatre', 'pavement'); for (let i = 0; i < 48; i++) { const a = i / 48 * 6.2832, b = (i + 1) / 48 * 6.2832; fl.tri([x, y, z0 + .06], [x + Math.cos(a) * r0, y + Math.sin(a) * r0, z0 + .06], [x + Math.cos(b) * r0, y + Math.sin(b) * r0, z0 + .06]); }
  for (let i = 0; i < 24; i++) { const v = i => -r0 + i / 12 * r0, w = i => Math.sqrt(Math.max(0, r0 * r0 - v(i) ** 2)); fl.quad([x + w(i), y + v(i), z0 + .055], [x + 17, y + v(i), z0 + .055], [x + 17, y + v(i + 1), z0 + .055], [x + w(i + 1), y + v(i + 1), z0 + .055]); }
  // the stage and its front wall
  const wall = carve([[x + 17, x + 18.4, y - 25, y + 25, z0 - 1, z0 + (ruin ? 1.1 : 6.4)]], [-14, 0, 14].map(q => [x + 16.9, x + 18.5, y + q - 1.1, y + q + 1.1, z0, z0 + 3.4])); S.mesh('theatre', 'housestone').add(wall.geo); for (const b of wall.stops) S.solid(...b, z0 - 1, z0 + 6);
  if (!ruin) for (const q of [-22, -18, -10, -4, 4, 10, 18, 22]) { S.put('theatre', 'stucco', 'stagecol', () => shaft(.36, 4.3), { x: x + 16.5, y: y + q, z: z0 }, () => shaft(.36, 4.3, { seg: 8 }), 40); S.put('theatre', 'stucco', 'stagecap', () => capital(.32), { x: x + 16.5, y: y + q, z: z0 + 4.3 }, () => capital(.32, false), 24); S.post(x + 16.5, y + q, .42, z0, z0 + 5); }
  if (!ruin) S.mesh('theatre', 'stucco').box(x + 16.1, x + 18.5, y - 25.1, y + 25.1, z0 + 4.95, z0 + 5.4);
}

export const places = () => Object.fromEntries(Object.entries(SITES).map(([k, [w, x, y]]) => { const p = spot(lines[w], w === 'south' ? 1 : -1, at(lines[w], x, y)); return [k, [p.x, p.y, ground(p.x, p.y), ...p.n]]; }));
