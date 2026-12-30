// Shared by the two dates without a city (before.mjs, after.mjs): blown sand that visitors can walk on, stones, and level ground at a far stop.
import { Geo, random } from '../lib.mjs';
import { noise } from './hand.mjs';

export const mix = (a, b, t) => a + (b - a) * t, ease = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

// The level patch round the house as low hummocks of sand. high(x, y): metres above 0; it has to fall to 0 at the rim, where the wide land begins.
export function dunes(S, mid, high, step = 1) {
  const n = Math.round(mid * 2 / step), at = (x, y) => high(x, y) * ease(mid, mid - 12, Math.max(Math.abs(x), Math.abs(y)));
  S.mesh('ground', 'sand').sheet(n, n, (u, v) => { const x = mix(-mid, mid, u), y = mix(-mid, mid, v); return [x, y, at(x, y)]; });
  const h = []; for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) h.push(Math.max(0, Math.round(at(-mid + i * step, -mid + j * step) * 100)));
  S.nav.fields.push({ x: -mid, y: -mid, d: step, w: n + 1, z: 0, h }); return at;
}

const pebble = seed => () => { const q = random(seed), cuts = Array.from({ length: 7 }, () => { const a = q() * 6.283, z = q() * 1.8 - .9, r = Math.sqrt(1 - z * z); return [Math.cos(a) * r, Math.sin(a) * r, z, .6 + .3 * q()]; }), sx = 1 + .6 * q(), sz = .5 + .3 * q();
  return new Geo().sheet(12, 7, (u, v) => { const a = u * 6.2832, b = (v - .5) * Math.PI, d = [Math.cos(a) * Math.cos(b), Math.sin(a) * Math.cos(b), Math.sin(b)]; let r = 1; for (const [x, y, z, k] of cuts) { const c = d[0] * x + d[1] * y + d[2] * z; if (c > .01) r = Math.min(r, k / c); } return [d[0] * r * sx, d[1] * r, d[2] * r * sz]; }, true); };
export function stones(S, el, mat, n, seed, spot, big = .16) { const rnd = random(seed); for (let i = 0; i < n; i++) { const p = spot(rnd); if (!p) continue; const k = Math.floor(rnd() * 5), s = .012 + big * rnd() ** 5; S.put(el, mat, 'pebble' + k, pebble(60 + k), { x: p[0], y: p[1], z: p[2] + s * .12, rot: rnd() * 6.28, s }); } }

// Tufts of dry desert grass and low thorn.
export const tuft = seed => () => { const q = random(seed), g = new Geo(); for (let i = 0; i < 26; i++) { const a = q() * 6.28, l = .16 + .24 * q(), o = .5 + .8 * q(), r = .05 * q(), c = Math.cos(a), s = Math.sin(a), P = t => [c * (r + o * l * t * t), s * (r + o * l * t * t), l * t * (1.25 - .45 * t)]; for (const f of [1, -1]) g.sheet(1, 3, (u, v) => { const [x, y, z] = P(v), w = (u - .5) * .007 * (1 - v * .85) * f; return [x - s * w, y + c * w, z]; }); } return g; };

// Level ground at a stop far out: flat within r, then blending into the land. land(x, y) is the height of the wide land there.
export function level(S, [x, y], z, r, land, wide = r * 1.9) {
  S.mesh('ground', 'sand').sheet(48, 26, (u, v) => { const a = u * 6.283185, d = v * wide, k = ease(r, wide, d), X = x + Math.cos(-a) * d, Y = y + Math.sin(-a) * d; return [X, Y, mix(z + .05 * noise(X * .5, Y * .5, 3), land(X, Y) - .5, k)]; }, true);
  S.nav.courts.push({ poly: Array.from({ length: 24 }, (_, i) => [x + Math.cos(i * .2618) * r * 1.25, y + Math.sin(i * .2618) * r * 1.25]), z });
}
export { noise };
