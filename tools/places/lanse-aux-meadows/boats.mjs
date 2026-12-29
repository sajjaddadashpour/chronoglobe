// Clinker-built boats: a keel, two curved stems and overlapping strakes riveted with iron. Shapes after the Skuldelev finds in
// Denmark (the seagoing cargo ship of about 16 m, and small rowing boats); no boat was found here, only what repairs left behind.
import { Geo, random } from '../lib.mjs';
import { mix } from './land.mjs';
import { block, pole } from './turf.mjs';

// L length, B width, D depth amidships, n strakes a side. Bow and stern alike. missing: strakes left off on one side (a boat being mended).
export function hull(L, B, D, n, { sheer = .42, fine = 1.6, missing = [], thick = .03, ribs = 0, seats = 0, keel = .07 } = {}) {
  const at = (u, t) => { // u along -1..1, t from keel (0) to gunwale (1)
    const e = Math.abs(u), w = (1 - e ** (fine + 1.2)) ** .85, flat = mix(.55, 1.35, e), x = u * L / 2 * mix(.90, 1, t ** .7), y = B / 2 * w * Math.sin(Math.min(1, t ** flat) * Math.PI / 2 * .98) * (1 - .06 * t), z = D * t ** mix(1.7, 1.05, e) + D * sheer * e ** 2.6 * (.25 + .75 * t) * 1.3; return [x, y, z]; };
  const skin = new Geo(), wood = new Geo(), N = 30;
  for (const s of [-1, 1]) for (let k = 0; k < n; k++) {
    if (s > 0 && missing.includes(k)) continue; const a = k / n - (k ? .22 / n : 0), b = (k + 1) / n, off = v => thick * (1 - v) * .95;
    const f = (u, v, d) => { const p = at(mix(-1, 1, u), mix(a, b, v)); return [p[0], s * (p[1] + off(v) + d), p[2] - (off(v) + d) * .35]; };
    const put = (g, h) => g.sheet(N, 2, (u, v) => s > 0 ? h(1 - u, v) : h(u, v)); put(skin, (u, v) => f(u, v, thick * .5)); skin.sheet(N, 2, (u, v) => s > 0 ? f(u, v, -thick * .3) : f(1 - u, v, -thick * .3));
    skin.sheet(N, 1, (u, v) => { const U = s > 0 ? u : 1 - u; return f(U, 0, v ? thick * .5 : -thick * .3); }); // the lower edge that shows as a line of shade
  }
  const stem = s => Array.from({ length: 9 }, (_, i) => { const t = i / 8 * 1.12, p = at(s, Math.min(1, t)); return [p[0] + s * (.02 + Math.max(0, t - 1) * .5), 0, p[2] + Math.max(0, t - 1) * D * 1.6 - .02]; });
  for (const s of [-1, 1]) wood.add(pole(stem(s), keel * .75, 6)); wood.add(pole(Array.from({ length: 13 }, (_, i) => { const p = at(mix(-1, 1, i / 12), 0); return [p[0], 0, p[2] - .03]; }), keel, 6));
  for (const s of [-1, 1]) wood.add(pole(Array.from({ length: 21 }, (_, i) => { const p = at(mix(-.97, .97, i / 20), 1); return [p[0], s * p[1], p[2]]; }), keel * .5, 5));
  for (let i = 0; i < ribs; i++) { const u = mix(-.78, .78, i / (ribs - 1)); wood.add(pole(Array.from({ length: 13 }, (_, j) => { const t = (j - 6) / 6, p = at(u, Math.max(.02, Math.abs(t)) * .97); return [p[0], Math.sign(t) * (p[1] - thick), p[2] + thick]; }), keel * .55, 5)); }
  for (let i = 0; i < seats; i++) { const u = mix(-.5, .5, seats > 1 ? i / (seats - 1) : .5), p = at(u, .68); wood.box(p[0] - .11, p[0] + .11, -p[1] + .03, p[1] - .03, p[2] - .015, p[2] + .015); }
  return { skin, wood, at };
}
const lines = new Map();
const once = (S, el, mat, kind, make, at) => S.put(el, mat, kind, make, at);
export function rowboat(S, el, x, y, z, rot, { mend = false, L = 6.4 } = {}) {
  const k = 'boat' + L + mend, h = () => { if (!lines.has(k)) lines.set(k, hull(L, 1.55, .58, 5, { missing: mend ? [3, 4] : [], thick: .022, ribs: 7, seats: mend ? 0 : 3, keel: .055 })); return lines.get(k); };
  once(S, el, mend ? 'hullnew' : 'hull', k, () => h().skin, { x, y, z, rot }); once(S, el, 'hullwood', k + 'wood', () => h().wood, { x, y, z, rot }); for (const u of [-.72, -.4, 0, .4, .72]) S.post(x + Math.cos(rot) * u * L / 2, y + Math.sin(rot) * u * L / 2, .74 * (1 - u * u * .7), z - 1, z + .9);
}
export function ship(S, el, x, y, z, rot) { // at anchor, the yard lowered along the deck and the sail furled on it
  const k = 'ship', h = () => { if (!lines.has(k)) lines.set(k, hull(16, 4.7, 2.1, 11, { sheer: .5, fine: 1.5, thick: .045, ribs: 15, keel: .13 })); return lines.get(k); }, P = { x, y, z, rot };
  once(S, el, 'hull', 'ship', () => h().skin, P); once(S, el, 'hullwood', 'shipwood', () => { const g = new Geo().add(h().wood); for (const s of [-1, 1]) for (let i = 0; i < 9; i++) g.box(s * 3.2 + (i - 4.5) * .26 * 1.6, s * 3.2 + (i - 3.55) * .26 * 1.6, -1.7 * (1 - (Math.abs(s * 3.2 + (i - 4) * .416) / 8) ** 2), 1.7 * (1 - (Math.abs(s * 3.2 + (i - 4) * .416) / 8) ** 2), 1.12, 1.17); block(g, [0, 0, .5], [1.4, 0, 0], [0, .18, 0], [0, 0, .16]); return g; }, P);
  once(S, el, 'spar', 'mast', () => { const g = pole([[0, 0, .4], [0, 0, 6], [0, 0, 11.2]], [.15, .13, .08], 10); g.add(pole([[-1.2, -4.2, 2.9], [.1, 0, 3.15], [1.3, 4.2, 2.9]], [.06, .10, .06], 8)); g.add(pole([[-7.0, 1.55, 3.0], [-6.7, 1.95, 1.4], [-6.5, 2.05, -.3]], [.05, .07, .12], 7)); return g; }, P);
  once(S, el, 'sail', 'furled', () => { const g = new Geo(); return g.sheet(14, 40, (u, v) => { const a = u * 6.2832, t = v * 2 - 1, r = .21 * (1 - Math.abs(t) ** 6) * (1 + .16 * Math.sin(t * 34) + .1 * Math.sin(a * 3 + t * 20)) + .02; return [1.25 * t + Math.cos(a) * -r, 4.0 * t + .3 * Math.cos(a) * r, 3.0 - .22 * t * t + Math.sin(a) * r - .12]; }, true); }, P);
  once(S, el, 'rope', 'rigging', () => { const g = new Geo(), top = [0, 0, 10.6]; for (const q of [[7.9, 0, 3.0], [-7.7, .3, 2.9], [-.7, 2.3, 2.05], [-.7, -2.3, 2.05], [-1.5, 2.25, 2.05], [-1.5, -2.25, 2.05]]) g.add(pole([q, top], .018, 4)); g.add(pole([[8.0, 0, 2.9], [12, .4, .9], [16.5, .8, -.8]], .025, 4)); return g; }, P);
  once(S, el, 'woolbrown', 'cargo', () => { const g = new Geo(), q = random(3); return g.sheet(16, 12, (u, v) => { const X = (u - .5) * 3.2, Y = (v - .5) * 3.0, e = Math.min(1, 5 * Math.min(u, 1 - u, v, 1 - v)); return [X - .2, Y, 1.0 + .75 * e + .10 * Math.sin(X * 3) * e + .08 * Math.cos(Y * 4 + X) * e]; }); }, P);
}
