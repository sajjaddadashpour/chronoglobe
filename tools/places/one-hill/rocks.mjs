// Limestone: the bare summit, ledges and boulders on the slopes, and the mouth of the spring. All shapes are ours; the summit keeps to the size
// of the rock that lies under the Dome of the Rock today.
import { Geo, random } from '../lib.mjs';
import { MOUTH, clamp, downhill, ease, ground, mix, noise, outOf, plain, slope, toBrook, toKidron } from './land.mjs';

const pw = (v, p) => Math.sign(v) * Math.abs(v) ** p;
// A lump of limestone L long, D deep, H high: level beds with worn joints between them, runnels down its sides, hollows on top.
const lump = (L, D, H, seed, nu, nv, beds = 3) => () => { const q = random(seed), A = q() * 9, joint = Array.from({ length: beds - 1 }, (_, i) => (i + 1) / beds + (q() - .5) * .16), step = joint.map(() => .05 + .16 * q()), side = joint.map(() => q() * 6.283);
  return new Geo().sheet(nu, nv, (u, v) => { const a = u * 6.283, b = (v - .5) * Math.PI, w = Math.max(.02, Math.cos(b)) ** .42, ca = pw(Math.cos(a), .72), sa = pw(Math.sin(a), .72), t = .5 + .5 * pw(Math.sin(b), .62), x0 = ca * w, y0 = sa * w; let r = 1 + .20 * noise(x0 * 1.3 + A, y0 * 1.3, t * 1.1 + seed) + .09 * noise(x0 * 3.4 + A, y0 * 3.4, t * 3 + seed);
    joint.forEach((z, i) => { r -= .085 * Math.exp(-(((t - z) / .030) ** 2)); if (t > z) r -= step[i] * (.5 + .5 * Math.cos(a - side[i])); }); r -= .055 * Math.max(0, noise(a * 5.5 + A, t * .9, seed)) * Math.min(1, w * 2) * (t < .93 ? 1 : 0);
    const hollow = t > .9 ? .09 * noise(x0 * 3 + A, y0 * 3, 3) - .11 * Math.max(0, noise(x0 * 5 + A, y0 * 5, 8)) : 0; return [x0 * r * L / 2, y0 * r * D / 2, (t - .34) * H + hollow * H * .8 + .10 * H * noise(x0 * 1.7 + A, y0 * 1.7, 5)]; }, true); };
const KINDS = { ledge: [[4.6, 1.9, 1.15, 3], [5.6, 1.7, .95, 2], [3.7, 2.1, 1.35, 3]], slab: [[2.9, 2.1, .62, 2], [2.3, 1.7, .55, 2], [3.3, 1.9, .70, 2]], boulder: [[1.6, 1.25, 1.10, 2], [1.35, 1.15, .85, 2], [2.0, 1.5, 1.35, 3]], stone: [[.62, .48, .36, 2], [.48, .42, .30, 2], [.8, .55, .42, 2]] };
const FINE = { ledge: [56, 26, 14, 7, 34], slab: [44, 18, 12, 5, 26], boulder: [36, 20, 11, 6, 24], stone: [18, 10, 7, 4, 12] };
export function rock(S, el, kind, n, at, mat = 'karst') { const [L, D, H, beds] = KINDS[kind][n], sink = Math.min(.62 * H, .42 * D * slope(at.x, at.y, 1)) * at.s; at = { ...at, z: at.z - sink }; const [nu, nv, fu, fv, near] = FINE[kind], seed = n * 7 + kind.length * 31; S.put(el, mat, kind + n, lump(L, D, H, seed, nu, nv, beds), at, lump(L, D, H, seed, fu, fv, beds), near); }

// ---------- the summit ----------
// About 18 m from north to south and 13 m across, a low dome, higher and steeper on the west. Its beds dip gently to the east. No cuts, steps or holes: people made those later.
export const SUMMIT = { rx: 6.7, ry: 9.0 };
const summitAt = (x, y) => { const a = Math.atan2(y / SUMMIT.ry, x / SUMMIT.rx), R = Math.hypot(x / SUMMIT.rx, y / SUMMIT.ry) / (1 + .10 * noise(Math.cos(a) * 1.4 + 3, Math.sin(a) * 1.4, 1) + .05 * noise(Math.cos(a) * 4, Math.sin(a) * 4, 2)); const west = ease(3, -6, x), edge = ease(1.06, mix(.62, .86, west), R);
  let z = mix(-1.55, mix(-.52, -.02, ease(5.5, -4, x)) - .10 * (y / 9) ** 2, edge); const b = z / .47 + .55 * noise(x * .21, y * .21, 6) + .16 * noise(x * .8, y * .8, 16), f = b - Math.floor(b); z += (ease(.30, .70, f) - f) * .27 * (.35 + .65 * ease(-.5, .4, noise(x * .16 + 5, y * .16, 12))) * (R < 1.02 ? 1 : 0); // beds, one above the other
  const crack = (k, c, w) => { const u = x * Math.cos(k) + y * Math.sin(k) + .7 * noise(x * .32, y * .32, c) - c; return Math.exp(-((u / w) ** 2)); }; z -= .34 * crack(.32, -2.3, .10) + .30 * crack(.40, 2.1, .09) + .18 * crack(1.72, 3.4, .10) + .16 * crack(1.62, -4.4, .08); // joints that rain has opened
  z += .07 * noise(x * .9, y * .9, 3) + .035 * noise(x * 2.6, y * 2.6, 4) - .10 * Math.max(0, noise(x * 1.3, y * 1.3, 15) - .25) ; return R > 1.12 ? -2.4 : z; };
export function summit(S) {
  const g = new Geo(), W = 8.2, H = 10.8; g.sheet(124, 162, (u, v) => { const x = (u * 2 - 1) * W, y = (v * 2 - 1) * H, z = summitAt(x, y), lo = ground(x, y) - .35; return [x, y, Math.max(z, lo)]; }); S.mesh('summit', 'sakhra').add(g);
  const d = .4, w = Math.floor(2 * W / d) + 1, n = Math.floor(2 * H / d) + 1, h = []; for (let j = 0; j < n; j++) for (let i = 0; i < w; i++) h.push(Math.max(0, Math.round((summitAt(-W + i * d, -H + j * d) + 3) * 100))); S.nav.fields.push({ x: -W, y: -H, d, w, h, z: -3 });
}

// ---------- the mouth of the spring ----------
export function spring(S) {
  const R = 1.55, T = 1.85, put = (d, a, z) => { const [x, y] = outOf(d, a); return [x, y, z]; };
  const inside = new Geo().sheet(44, 30, (u, v) => { const th = (1 - u) * (Math.PI + .5) - .25, t = v, d = -t * 7, k = 1 - .80 * t ** 1.6, n = 1 + .15 * noise(Math.cos(th) * 1.6 + 5, Math.sin(th) * 1.6, d * .8) + .07 * noise(Math.cos(th) * 4, Math.sin(th) * 4, d * 2.1); return put(d, Math.cos(th) * R * k * n + .25 * Math.sin(d * .7), MOUTH.floor - .12 + Math.sin(th) * T * k * n); }); S.mesh('spring', 'grotto').add(inside);
  const outside = new Geo().sheet(72, 46, (w, v) => { const u = 1 - w, th = u * (Math.PI + .5) - .25, co = Math.cos(th), si = Math.sin(th), n = 1 + .15 * noise(co * 1.6 + 5, si * 1.6, 0) + .07 * noise(co * 4, si * 4, 0); let d, r, z; if (v < .45) { const t = v / .45; r = mix(1, 2.45, t); d = .55 * Math.sin(t * 2.2) - 1.7 * t * t; const a = co * R * n * mix(1, r, 1), bury = 2.6 * ease(.86, 1, Math.abs(co)) * t, up = MOUTH.floor - .12 + si * T * n * mix(1, 1.75, t); const bed = up / .7 + .3 * noise(a * .4, up * .4, 2), f = bed - Math.floor(bed), out = .30 * (ease(.35, .65, f) - f) * Math.min(1, t * 3), rough = Math.min(1, t * 2.5) * (.30 * noise(a * .8, up * .9, 4) + .12 * noise(a * 2.3, up * 2.4, 6)); return put(d + out + rough - bury, a, up); }
    const t = (v - .45) / .55; d = -1.15 - 8 * t - 2.6 * ease(.86, 1, Math.abs(co)); const a = co * R * 2.45 * (1 + .55 * t), top = MOUTH.floor - .12 + si * T * 1.75, [x, y] = outOf(d, a); return put(d + .22 * noise(a, d, 3), a, mix(top, plain(x, y) - .7, ease(.05, 1, t)) + .28 * Math.sin(t * Math.PI) * (.6 + noise(a * .7, d * .7, 9))); }); S.mesh('spring', 'karstrock').add(outside);
  for (const [d, a] of [[-6.2, 0], [-5, 1.6], [-5, -1.6], [-3.6, 1.9], [-3.6, -1.9], [-2.2, 2.1], [-2.2, -2.1], [-.9, 2.5], [-.9, -2.5], [-.6, 3.4], [-.6, -3.4], [-1.6, 4.2], [-1.6, -4.2]]) { const [x, y] = outOf(d, a); S.post(x, y, .62, MOUTH.floor - 1, MOUTH.floor + 6); }
  const q = random(77); for (let i = 0; i < 46; i++) { const d = -.4 + q() * 9, side = q() < .5 ? 1 : -1, a = side * (1.5 + q() * 2.4), [x, y] = outOf(d, a); if (toBrook(x, y)[0] < 1.05) continue; rock(S, 'spring', q() < .25 ? 'boulder' : 'stone', Math.floor(q() * 3), { x, y, z: ground(x, y) - .06, rot: q() * 6.28, s: .55 + .5 * q() }); }
}

// ---------- outcrops: where the slope cuts a hard bed, it stands out in ledges that follow the hill ----------
export function outcrops(S, clear) {
  const q = random(1884); let n = 0; const tone = ['karst', 'karst', 'karstwarm'];
  for (let t = 0; t < 60000 && n < 2900; t++) { const far = t % 5 === 0, x = far ? -380 + 1100 * q() : -90 + 520 * q(), y = far ? -760 + 1060 * q() : -600 + 680 * q(), sl = slope(x, y, 2.5), hard = noise(x / 34, y / 34, 21) + .5 * noise(x / 11, y / 11, 22), k = toKidron(x, y); if (sl + .28 * hard < (far ? .56 : .50) || Math.hypot(x, y) < 14) continue; const c = clear(x, y); if (c < 1.6 || toBrook(x, y, 9)[0] < 2.4 || Math.hypot(x - MOUTH.x, y - MOUTH.y) < 9) continue;
    const z = ground(x, y), kind = c < 3.4 || q() < .30 ? (q() < .5 ? 'slab' : 'boulder') : q() < .62 ? 'ledge' : 'slab', rot = downhill(x, y) + Math.PI / 2 + (q() - .5) * .5, s = (far ? 1.5 : .8) * (.75 + .6 * q()); n++; rock(S, 'rocks', kind, Math.floor(q() * 3), { x, y, z: z - (kind === 'ledge' ? .16 : .06) * s, rot, s }, tone[Math.floor(q() * 3)]); if (!far || Math.hypot(x - 150, y + 250) < 420) S.post(x, y, (kind === 'ledge' ? 1.0 : kind === 'slab' ? .8 : .55) * s, z - 1, z + (kind === 'slab' ? .45 : 1) * s);
    for (let i = 0; i < 2; i++) if (q() < .55) { const a = downhill(x, y) + (q() - .5) * 1.6, d = (1.2 + 2.6 * q()) * s, X = x + Math.cos(a) * d, Y = y + Math.sin(a) * d; if (clear(X, Y) > .8 && toBrook(X, Y, 6)[0] > 1.2) rock(S, 'rocks', 'stone', Math.floor(q() * 3), { x: X, y: Y, z: ground(X, Y) - .04, rot: q() * 6.28, s: .6 + .9 * q() }, tone[Math.floor(q() * 3)]); } }
  for (let t = 0, m = 0; t < 30000 && m < 1100; t++) { const a = q() * 6.283, r = 420 + 1900 * q() ** 1.2, x = 100 + Math.cos(a) * r, y = -230 + Math.sin(a) * r, sl = slope(x, y, 12); if (sl + .5 * noise(x / 90, y / 90, 21) + .25 * noise(x / 30, y / 30, 22) < .42 || (x > -120 && x < 480 && y > -660 && y < 140)) continue; m++; const s = 1.5 + 1.6 * q(); S.put('rocks', tone[m % 3], 'farledge' + m % 3, lump(...KINDS.ledge[m % 3].slice(0, 3), m % 3 + 5, 12, 6, 2), { x, y, z: ground(x, y) - .2 * s, rot: downhill(x, y, 12) + Math.PI / 2 + (q() - .5) * .4, s }); }
  for (let t = 0; t < 420; t++) { const y = 20 - 520 * q(), x = 150 + 190 * q(); if (toKidron(x, y) > 4.5 || clear(x, y) < .75) continue; rock(S, 'rocks', q() < .2 ? 'boulder' : 'stone', Math.floor(q() * 3), { x, y, z: ground(x, y) - .05, rot: q() * 6.28, s: .5 + .7 * q() }); }
}

// ---------- a hard bed that the slope has laid bare: the stone the guide speaks of. `at` is the middle of its foot, `way` the direction it looks ----------
export const LEDGE = { x: 27, y: -462, long: 15, high: 3.5 };
export function ledge(S) {
  const { x: X, y: Y, long, high } = LEDGE, way = downhill(X, Y, 5), co = Math.cos(way), si = Math.sin(way), put = (s, d) => [X + co * d - si * s, Y + si * d + co * s]; // s along the ledge, d out of it
  const seams = [.0, .20, .29, .56, .66, 1.0], face = (s, t) => { // how far a point of the face stands out: beds of different hardness, joints from top to bottom, hollows where soft beds wash out
    let k = 0; while (k < seams.length - 2 && t > seams[k + 1]) k++; const u = (t - seams[k]) / (seams[k + 1] - seams[k]), soft = k === 1 || k === 3, w = .55 * noise(s * .22, k * 7, 3) + .22 * noise(s * .9, k * 5, 4), round_ = -.13 * (2 * u - 1) ** 4; let out = -.50 * t + (soft ? -.42 : .0) + w * (soft ? .5 : 1) + round_;
    const wide = [1.9, 1.1, 2.6, 1.3, 2.2][k], q = s / wide + .31 * k + .18 * noise(s * .5, k * 3, 8), f = q - Math.floor(q), id = Math.floor(q); out += .20 * noise(id * 3.7, k * 2.9, 5) - .26 * Math.exp(-((Math.min(f, 1 - f) * wide / .055) ** 2)); return out + .05 * noise(s * 2.6, t * 7, 6) + .022 * noise(s * 8, t * 19, 7); };
  const g = new Geo().sheet(230, 76, (u, v) => { const s = (u - .5) * long, end = 1 - ease(.72, 1, Math.abs(u * 2 - 1)), tall = high * (.30 + .70 * end) * (.88 + .16 * noise(s * .3, 1, 9)); if (v < .68) { const t = v / .68, [x, y] = put(s, .9 + face(s, t) * (.4 + .6 * end)); return [x, y, ground(...put(s, .9)) - .4 + t * (tall + .4)]; }
    const t = (v - .68) / .32, d = .9 + face(s, 1) * (.4 + .6 * end) - 3.3 * t, [x, y] = put(s, d), top = ground(...put(s, .9)) + tall + .05 * Math.sin(Math.min(1, t * 9) * 3.14); return [x, y, mix(top + .05 * noise(s * 1.1, d * 1.1, 4) + .02 * noise(s * 4, d * 4, 5), ground(x, y) - .35, ease(.25, 1, t))]; }); S.mesh('rocks', 'karstrock').add(g);
  for (let s = -long / 2 + .8; s < long / 2 - .5; s += 1.1) { const [x, y] = put(s, -.35); S.post(x, y, .95, ground(x, y) - 2, ground(x, y) + 4); }
  const q = random(90); for (let i = 0; i < 26; i++) { const s = (q() - .5) * long * 1.1, d = 1.5 + 3.4 * q() ** 1.6, [x, y] = put(s, d); if (Math.abs(s - 1) < 1.2 && d > 2.6) continue; rock(S, 'rocks', q() < .25 ? 'boulder' : 'stone', Math.floor(q() * 3), { x, y, z: ground(x, y) - .07, rot: q() * 6.28, s: .45 + .6 * q() }); }
}
