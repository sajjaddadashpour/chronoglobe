// The Dnipro at the north end of Khortytsia: granite banks, the rocks in the stream, water that mirrors its far shore, the woods along it, and the boats of the Rus.
// Shores: Overture Maps. Heights: Copernicus GLO-30, which smooths cliffs away; the steep granite of the banks is put back by us along the measured shore.
import { Geo, random } from '../lib.mjs';
import { beam, clamp, ease, inside, lerp, log, mix, noise, pole, unit } from './shapes.mjs';

// The lake of the Kakhovka dam (1955-2023) held the river here about four metres higher than it was before, and than it is since.
// A big mesh joins without spreading its long lists into one call, which runs out of stack.
export const join = (M, g) => { M.t ||= []; for (const v of g.t) M.t.push(v); g.t = null; M.add(g); };
export const LOW = 4;
export const refine = (a, R, d) => { const out = [a[0]]; for (let i = 1; i < a.length; i++) { const w = a[i] - a[i - 1], n = Math.abs(a[i]) < R && Math.abs(a[i - 1]) < R ? Math.max(1, Math.round(w / d)) : 1; for (let k = 1; k <= n; k++) out.push(a[i - 1] + w * k / n); } return out; };
const rough = (x, y) => .55 * noise(x / 31, y / 31, 41) + .3 * noise(x / 13, y / 13, 42) + .15 * noise(x / 6, y / 6, 43);
// How rocky a stretch of bank is: 1 a wall of granite, 0 a low shore of sand and reeds.
export const rocky = (hi, x, y) => ease(7, 21, hi) * ease(-.34, .12, noise(x / 210, y / 210, 44) + .3 * noise(x / 60, y / 60, 45) + (Math.hypot(x, y) < 700 ? .12 : .2));
// Puts the cliffs back: h, shore: samplers. The height is taken from further inland, so the bank stands up at the water's edge in broken steps.
export function cliffs(h, shore, level) {
  const at = (x, y) => { const s = shore(x, y), base = h(x, y); if (s < -95) return base; if (s >= 6) return base - .5 * clamp(s / 30) + .9 * clamp(s / 20) * rough(x * .6, y * .6);
    const e = 12, gx = shore(x + e, y) - shore(x - e, y), gy = shore(x, y + e) - shore(x, y - e), l = Math.hypot(gx, gy) || 1, n = [-gx / l, -gy / l], pull = 46 * ease(-95, -48, s), hi = h(x + n[0] * pull, y + n[1] * pull), top = h(x + n[0] * 62, y + n[1] * 62) - level, k = rocky(top, x, y); if (k <= 0) return base;
    const r = rough(x, y), t = clamp((-s - 1 + 9 * r) / (15 + 9 * noise(x / 45, y / 45, 46))), steps = 4, u = t * steps, f = Math.floor(u), rise = clamp((f + ease(.35, .95, u - f)) / steps), z = level + .3 + (hi - level) * mix(t, rise, .7) + 1.3 * r * (1 - ease(-60, -90, s)) * Math.sin(Math.PI * clamp(t + .1)); return mix(base, Math.max(base, z), k); };
  return at;
}

// ---------- water ----------
// Each point of the water knows how high the bank behind it stands in the visitor's view, so the shader can mirror it: uv = (slope up to the top of the bank, depth).
export function water(S, patch, { xs, ys }, { ground, shore, upper, wood, level, lake, bend, dam }) {
  const curve = (x, y) => -(x * x + y * y) * bend, bank = (x, y) => { const r = Math.hypot(x, y) || 1, u = x / r, v = y / r; let best = 0; for (let t = 12, d = 14; t < 1500; t += d, d *= 1.12) { const a = x + u * t, b = y + v * t, s = shore(a, b); if (s > 0) continue; const z = ground(a, b) + (wood(a, b) > .5 || s > -60 ? 7 : 2) - level; best = Math.max(best, z / t); } return best; };
  const steps = (a, b, d) => Array.from({ length: Math.round((b - a) / d) + 1 }, (_, i) => a + i * d), g = new Geo(), add = (gx, gy, F, z, deep) => { const n = g.p.length / 3; patch(g, gx, gy, F, (x, y) => z + curve(x, y), 5); g.t ||= []; for (let k = n; k < g.p.length / 3; k++) { const x = g.p[k * 3], y = -g.p[k * 3 + 2]; g.t.push(Math.round(clamp(bank(x, y), 0, .9) * 512) / 512, Math.round(clamp(deep(x, y)) * 32) / 32); } };
  const IN = (x, y) => x > -1500 && x < 2100 && y > -2100 && y < 2300, far = a => a.filter(v => Math.abs(v) < 15000), low = level + .001, depth = (x, y) => shore(x, y) / 45; // the survey stops at the surface, so how deep it is follows from how far the shore is
  add(steps(-1500, 2100, 36), steps(-2112, 2316, 36), (x, y) => Math.min(shore(x, y) + 20, 400), low, depth);
  add(far(xs), far(ys), (x, y) => IN(x + (x > 0 ? -90 : 90), y + (y > 0 ? -120 : 120)) && IN(x, y) ? -1 : shore(x, y) + 14, level - .12, () => 1);
  add(far(xs), far(ys), (x, y) => upper(x, y) + 14, dam ? lake : level, () => 1); join(S.mesh('river', 'river'), g);
}

// ---------- rocks ----------
// Three Stacks (Try Stohy), between the island and the dam: granite, with bowls cut into them; people have used them since the Stone Age. How high they stand is our guess.
const STACKS = [[318, 962, 24, 10.5, .3], [352, 905, 19, 8.2, 1.4], [296, 1010, 15, 7.0, 2.2], [386, 866, 8, 3.4, .8], [434, 548, 17, 5.2, 1.1], [452, 520, 9, 3.0, 2.6]];
export function rocks(S, { ground, shore, level }, granite) {
  const g = S.mesh('rocks', 'cliff'); for (const [x, y, r, h, rot] of STACKS) { const c = Math.cos(rot), s = Math.sin(rot), z = level - 3; g.add(new Geo().sheet(40, 14, (u, v) => { const a = u * 6.2832, k = 1 - v, n = .30 * noise(Math.cos(a) * 1.6 + x, Math.sin(a) * 1.6, 51) + .16 * noise(Math.cos(a) * 4 + x, Math.sin(a) * 4 + v * 2, 52), R = r * (k ** .42) * (1 + n), t = v * 5, f = Math.floor(t), H = (f + ease(.3, .9, t - f)) / 5; const px = Math.cos(a) * R * 1.35, py = Math.sin(a) * R * .8; return [x + px * c - py * s, y + px * s + py * c, z + (h + 3) * mix(v, H, .6) + .8 * noise(px / 4, py / 4, 53) * Math.min(1, v * 3)]; }, true)); }
  const q = random(977); for (let i = 0, n = 0; i < 60000 && n < 760; i++) { const a = q() * 6.283, r = 190 + 1500 * q() ** 1.3, x = Math.cos(a) * r, y = Math.sin(a) * r, s = shore(x, y); if (s < -34 || s > 26) continue; const z = ground(x, y); if (z < level - 2.2) continue; const k = rocky(ground(x, y) - level + 14, x, y); if (q() > .25 + .75 * k) continue; n++; const d = 1.4 + 6.5 * q() ** 2.4; granite(S, x, y, d, q() * 6.3, n % 3, z); }
}

// ---------- woods far off ----------
// A crown seen from afar: several rounded masses, not one ball. The shader breaks its edge into leaves (material `crown`).
export const crown = seed => { const q = random(seed), L = Array.from({ length: 6 }, (_, i) => { const a = i * 2.4 + q(), r = i ? .30 + .10 * q() : 0; return [Math.cos(a) * r, Math.sin(a) * r, i ? .38 + .22 * q() : .66, i ? .27 + .07 * q() : .34]; }); return () => new Geo().sheet(11, 7, (u, v) => { const a = u * 6.2832, e = (v - .5) * Math.PI, d = [Math.cos(a) * Math.cos(e), Math.sin(a) * Math.cos(e), Math.sin(e)], o = [0, 0, .5]; let t = .16; for (const [x, y, z, r] of L) { const p = [x - o[0], y - o[1], z - o[2]], b = p[0] * d[0] + p[1] * d[1] + p[2] * d[2], c = p[0] ** 2 + p[1] ** 2 + p[2] ** 2 - r * r, D = b * b - c; if (D > 0) t = Math.max(t, b + Math.sqrt(D)); } return [d[0] * t, d[1] * t, Math.max(.02, o[2] + d[2] * t)]; }, true); };
// How much a spot wants to be wood: groves on the slopes, a belt along the shore. Below 0 it is open.
export const grove = (x, y, s, up, wood, old) => { const cliff = rocky(up + 6, x, y) * ease(-34, -12, s) * .9; return [-.40 + 1.15 * noise(x / 110, y / 110, 6) + .5 * noise(x / 31, y / 31, 7) + ease(-120, -25, s) * .5 + ease(16, 5, up) * .25 + (wood(x, y) > .5 ? .95 : 0) - cliff + (old ? .2 : .04) - (!old && Math.hypot(x, y) < 420 ? .1 : 0), cliff]; };
export function woods(S, { ground, shore, upper, wood, level, old, winter, town }) {
  const q = random(4711), mats = winter ? ['twigs', 'twigs', 'twigs'] : old ? ['greenleaf2', 'greenleaf3', 'greenleaf2'] : ['farleaf2', 'farleaf', 'farleaf3']; let n = 0; const most = old ? 10500 : 9300;
  for (let i = 0; i < 120000 && n < most; i++) { const a = q() * 6.283, r = 235 + 2500 * q() ** 1.35, x = Math.cos(a) * r, y = Math.sin(a) * r, s = shore(x, y); if (s > -5 || upper(x, y) > -6) continue; const z = ground(x, y), up = z - level; if (up < 1.2) continue;
    const [want, cliff] = grove(x, y, s, up, wood, old); if (want < 0 || q() > .5 + want * 2) continue;
    if (town && town(x, y)) continue; n++; const H = (8.5 + 7.5 * q() + 4 * ease(.2, .8, want)) * (up < 5 ? .85 : 1) * (cliff > .3 ? .6 : 1); S.put('woods', mats[Math.floor(clamp(noise(x / 70, y / 70, 9) * .9 + q(), 0, .999) * 3)], 'crown' + n % 4, crown(n % 4 * 9 + 5), { x, y, z: z - .5, rot: q() * 6.3, s: [H * (1 + .3 * q()), H * (.95 + .25 * q()), H] }); }
  console.log('  far trees', n); return n;
}

// ---------- the boats of the Rus ----------
// A monoxylon: a keel hollowed from one trunk, with planks added to raise the sides. The emperor's book tells how they were made; no whole one is left, so the shape is ours.
const hull = (L = 15, B = 2.5, H = 1.35) => { const g = new Geo(), side = (o, dz) => (u, v) => { const t = u * 2 - 1, w = B / 2 * (1 - Math.abs(t) ** 2.6) * o + .05, a = (v - .5) * Math.PI, z = -Math.cos(a), sheer = .75 * Math.abs(t) ** 2.8; return [t * L / 2 * (1 + .05 * (z + 1)), Math.sin(a) * w * (1 + .10 * (z + 1)), H * (z + 1) + sheer * (z + 1) + dz + .22 * Math.abs(t) ** 4]; }; g.sheet(26, 12, side(1, 0)); const n = g.i.length, inner = new Geo().sheet(26, 12, side(.92, .07)); for (let i = 0; i < inner.i.length; i += 3) [inner.i[i + 1], inner.i[i + 2]] = [inner.i[i + 2], inner.i[i + 1]]; for (let i = 0; i < inner.n.length; i++) inner.n[i] *= -1; g.add(inner); void n;
  for (const e of [-1, 1]) g.add(pole([[e * L * .46, 0, .5], [e * L * .525, 0, 1.6], [e * L * .545, 0, 2.7]], [.12, .11, .07], 7)); for (let i = -4; i <= 4; i++) beam(g, [i * 1.35, -B * .43, H * .82], [i * 1.35, B * .43, H * .82], .24, .06); for (const s of [-1, 1]) for (let k = 0; k < 3; k++) { const P = []; for (let i = 0; i <= 20; i++) { const t = i / 10 - 1, w = B / 2 * (1 - Math.abs(t) ** 2.6) + .08, z = H * (.62 + .18 * k); P.push([t * L / 2 * 1.02, s * w * (1.02 + .02 * k), z + .75 * Math.abs(t) ** 2.8 * (.62 + .18 * k)]); } g.add(pole(P, .035, 4)); } return g; };
const turn = g => { for (let i = 0; i < g.p.length; i += 3) for (const a of [g.p, g.n]) [a[i], a[i + 2]] = [a[i + 2], -a[i]]; return g; }; // lengthwise along y, so that a boat can lie on a slope
export function boats(S, { ground, shore, level }, spots, who) {
  // The mast and the sail lie in the boat: the book says that they were only set up at the mouth of the river. Until there the men row.
  const rig = () => { const g = new Geo(); log(g, [-3.9, .42, 1.28], [3.6, .36, 1.34], .09, 8, .06); log(g, [-2.7, .16, 1.26], [2.6, .20, 1.30], .055, 6); return g; }, sail = () => new Geo().sheet(24, 8, (u, v) => { const a = v * 6.2832, t = u * 2 - 1, r = .20 * (1 - .5 * Math.abs(t) ** 3) * (1 + .22 * Math.sin(t * 19)); return [t * 2.5, -.12 + Math.cos(a) * r, 1.42 + Math.sin(a) * r * .9]; }), oars = () => { const g = new Geo(); for (let i = 0; i < 6; i++) log(g, [-3 + i * .1, -.75 + i * .07, 1.3], [2.6 + i * .12, -.72 + i * .06, 1.36], .028, 5); return g; };
  const SEATS = [-4, -2.7, -1.35, 0, 1.35, 2.7, 4].flatMap(x => [[x, -1], [x, 1]]), row = () => { const g = new Geo(); for (const [x, s] of SEATS) { const w = 1.25 * (1 - Math.abs(x / 7.5) ** 2.6); log(g, [x + .35, s * (w - .62), 1.78], [x + .95, s * (w + 2.9), .28], .030, 5); g.add(new Geo().sheet(6, 3, (u, v) => { const a = u * 6.2832; return [x + .86 + .10 * Math.cos(a) * (1 - .3 * v), s * (w + 2.45 + .8 * v), .50 - .30 * v + .02 * Math.sin(a)]; }, true)); } return g; };
  const men = (part, seed) => () => { const g = new Geo(), q = random(seed), body = (c, r, n = 10) => g.add(new Geo().sheet(n, 7, (u, v) => { const a = u * 6.2832, e = (v - .5) * Math.PI; return [c[0] + r[0] * Math.cos(a) * Math.cos(e), c[1] + r[1] * Math.sin(a) * Math.cos(e), c[2] + r[2] * Math.sin(e)]; }, true)); for (const [x, s] of [...SEATS, [-6, 0]]) { const w = 1.25 * (1 - Math.abs(x / 7.5) ** 2.6), y = s * (w - .55), up = s ? 0 : .35, o = .05 * q(); if (part === 'tunic') { body([x - .05 + o, y, 1.50 + up], [.17, .23, .40]); if (s) for (const e of [-1, 1]) log(g, [x + .02 + o, y + e * .20, 1.74], [x + .42, y + e * .07, 1.70], .052, 6); } else body([x + .03 + o, y, 2.04 + up + .03 * q()], part === 'hair' ? [.115, .10, .125] : [.10, .085, .135]); } return part === 'hair' ? shift(g, -.035, .035) : g; };
  const shift = (g, dx, dz) => { for (let i = 0; i < g.p.length; i += 3) { g.p[i] += dx; g.p[i + 1] += dz; } return g; };
  for (const [x, y, rot, afloat] of spots) { const z = afloat ? level - .38 : ground(x, y) - .12, d = [Math.cos(rot), Math.sin(rot)], z1 = afloat ? z : ground(x + d[0] * 6, y + d[1] * 6), z0 = afloat ? z : Math.max(level - .4, ground(x - d[0] * 6, y - d[1] * 6)), at = { x, y, z: afloat ? z : (z0 + z1) / 2 - .05, rot: rot - Math.PI / 2, tilt: Math.atan2(z1 - z0, 12) }; S.put('boats', 'hull', 'hull', () => turn(hull()), at); S.put('boats', 'spar', 'rig', () => turn(rig()), at); if (afloat) { S.put('boats', 'spar', 'row', () => turn(row()), at); S.put('boats', 'linen', 'tunics', () => turn(men('tunic', 5)()), at); S.put('boats', 'bread', 'faces', () => turn(men('face', 5)()), at); S.put('boats', 'hull', 'hair', () => turn(men('hair', 5)()), at); } else S.put('boats', 'spar', 'oars', () => turn(oars()), at); S.put('boats', 'linen', 'sail', () => turn(sail()), at); }
  for (const [name, [x, y], [tx, ty]] of who) S.statue('boats', 'person', name, { x, y, z: Math.max(ground(x, y), level - .3) + .02, rot: Math.atan2(ty - y, tx - x) }, 60);
}
void inside; void lerp; void unit;
