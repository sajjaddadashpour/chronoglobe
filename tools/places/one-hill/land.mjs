// The hill, its valleys and the spring. Heights: the rock map of Warren and today's land beyond it (terrain.py). What is made here: the shape of
// single beds of limestone on the slopes, the hollow and the bed of the brook, and the ground round the top of the rock.
import { readFileSync } from 'node:fs';
import { Geo } from '../lib.mjs';
import { chart } from '../nature.mjs';
import { cityCuts, cuts, returnCuts, isReturn, inCity, isHerod, inPool, level, courtyard, setRing } from './townplan.mjs';

const late2 = phase => phase === 'mamluk' || phase === 'rain';
export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), mix = (a, b, t) => a + (b - a) * t, ease = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const hash = (x, y, z) => { let h = Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(z, 2147483647 - 58) | 0; h = Math.imul(h ^ h >>> 13, 1274126177); h = Math.imul(h ^ h >>> 16, 2246822519); return ((h ^ h >>> 13) >>> 0) / 2147483648 - 1; };
export const noise = (x, y, z = 0) => { const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z), f = t => t * t * (3 - 2 * t), u = f(x - X), v = f(y - Y), w = f(z - Z), q = (a, b, c) => hash(X + a, Y + b, Z + c); return mix(mix(mix(q(0, 0, 0), q(1, 0, 0), u), mix(q(0, 1, 0), q(1, 1, 0), u), v), mix(mix(q(0, 0, 1), q(1, 0, 1), u), mix(q(0, 1, 1), q(1, 1, 1), u), v), w); }; // -1 to 1

const raw = JSON.parse(readFileSync(new URL('./terrain.json', import.meta.url))), cell = (a, v) => { let lo = 0, hi = a.length - 2; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (a[m] <= v) lo = m; else hi = m - 1; } return [lo, clamp((v - a[lo]) / (a[lo + 1] - a[lo]))]; };
const look = (xs, ys, h) => (x, y) => { const [i, u] = cell(xs, x), [j, v] = cell(ys, y); return mix(mix(h[j][i], h[j][i + 1], u), mix(h[j + 1][i], h[j + 1][i + 1], u), v); };
export const plain = look(raw.xs, raw.ys, raw.h); // as mapped
const finer = (a, zones) => { const out = [a[0]]; for (let i = 1; i < a.length; i++) { const p = a[i - 1], q = a[i], z = zones.find(([lo, hi]) => p >= lo - .01 && q <= hi + .01), n = z ? Math.round((q - p) / z[2]) : 1; for (let k = 1; k <= n; k++) out.push(+(p + (q - p) * k / n).toFixed(2)); } return out; };

// ---------- the spring: a cave at the foot of the slope, and its brook down the Kidron ----------
export const MOUTH = { x: 45, y: -520, floor: -101.4, turn: -.30 }; // turn: the way the water comes out, from the plan's x axis
const c = Math.cos(MOUTH.turn), s = Math.sin(MOUTH.turn);
export const outOf = (d, a) => [MOUTH.x + c * d - s * a, MOUTH.y + s * d + c * a], intoCave = (x, y) => [(x - MOUTH.x) * c + (y - MOUTH.y) * s, -(x - MOUTH.x) * s + (y - MOUTH.y) * c]; // metres out of the mouth, metres to its left
export const brook = (() => { // it runs where the ground falls, then along the valley's floor
  const L = [outOf(-4.6, .1), outOf(-3, -.12), outOf(-1.4, .15), outOf(.4, -.05), outOf(2.4, .3), outOf(5, .2)].map(p => [...p]); let [x, y] = L.at(-1), vx = c, vy = s; const smooth = (x, y) => { let q = 0; for (const [a, b] of [[0, 0], [5, 0], [-5, 0], [0, 5], [0, -5]]) q += plain(x + a, y + b); return q / 5; };
  while (y > -660 && L.length < 400) { const e = 4, gx = -(smooth(x + e, y) - smooth(x - e, y)), gy = -(smooth(x, y + e) - smooth(x, y - e)), g = Math.hypot(gx, gy) || 1, w = .9 * noise(x * .11, y * .11, 4); vx = .84 * vx + .16 * (gx / g - w * gy / g); vy = .84 * vy + .16 * (gy / g + w * gx / g); const v = Math.hypot(vx, vy); vx /= v; vy /= v; x += vx * .9; y += vy * .9; L.push([x, y]); }
  let z = MOUTH.floor - .12; return L.map(([a, b], i) => { if (i > 5) z = Math.min(z - .012, Math.max(z - .16, plain(a, b) - .75)); else z -= .015; return [a, b, z]; });
})();
export const toBrook = (x, y, reach = 30) => { let d = reach, z = 0; for (let i = 1; i < brook.length; i++) { const a = brook[i - 1], b = brook[i]; if (Math.abs(a[0] - x) > reach || Math.abs(a[1] - y) > reach) continue; const ux = b[0] - a[0], uy = b[1] - a[1], t = clamp(((x - a[0]) * ux + (y - a[1]) * uy) / (ux * ux + uy * uy || 1)), q = Math.hypot(x - a[0] - ux * t, y - a[1] - uy * t); if (q < d) { d = q; z = mix(a[2], b[2], t); } } return [d, z]; };
const line = P => (x, y) => { let d = 1e9; for (let i = 1; i < P.length; i++) { const a = P[i - 1], b = P[i], ux = b[0] - a[0], uy = b[1] - a[1], t = clamp(((x - a[0]) * ux + (y - a[1]) * uy) / (ux * ux + uy * uy || 1)); d = Math.min(d, Math.hypot(x - a[0] - ux * t, y - a[1] - uy * t)); } return d; };
export const toKidron = line([[330, 60], [322, -60], [296, -180], [262, -293], [228, -345], [170, -400], [136, -440], [104, -478], [70, -512], [58, -540]]), toLine = line; // the dry upper bed: it runs only after rain

let xs = finer(raw.xs, [[-16, 16, 1], [32, 76, 1]]), ys = finer(raw.ys, [[-620, -500, 1], [-16, 16, 1]]);
const beds = (x, y, h) => { // hard and soft beds of limestone lie almost level: where the slope cuts them, it goes down in low steps
  const near = 1 - ease(500, 900, Math.hypot(x - 120, y + 230)); if (!near) return h; const T = 3.1, u = h / T + .8 * noise(x / 46, y / 46, 2) + .3 * noise(x / 17, y / 17, 4), f = u - Math.floor(u), k = (ease(.30, .74, f) - f) * .50 * (.55 + .45 * noise(x / 26, y / 26, 9)) * ease(-.5, .35, noise(x / 60, y / 60, 14)); return h + (k * T + .16 * noise(x / 9, y / 9, 1) + .30 * noise(x / 26, y / 26, 5)) * near; };
const heights = level => ys.map(y => xs.map(x => {
  let z = beds(x, y, plain(x, y)); const r = Math.hypot(x / 1.0, y / 1.15); if (r < 30) z = mix(Math.min(z, -1.25 - .035 * r + .12 * noise(x / 5, y / 5, 8)), z, ease(15, 30, r));
  const k = toKidron(x, y); if (k < 12) z = mix(plain(x, y) - .5 + .12 * noise(x * .5, y * .5, 3), z, ease(1.5, 11, k));
  const [d, w] = toBrook(x, y); if (d < 14) { z = d < 1.9 ? w + mix(-.30, .36, ease(.25, 1.75, d + .28 * noise(x * .8, y * .8, 13))) : mix(w + .30 + .10 * noise(x * .7, y * .7, 7), z, ease(1.9, 11, d)); }
  const [o, a] = intoCave(x, y); if (o > -6.4 && o < 3 && Math.abs(a) < 6) { const floor = MOUTH.floor + .06 * Math.abs(a) - .015 * o; z = mix(d < 1.6 ? Math.min(z, floor) : floor, z, Math.max(ease(1.7, 2.7, Math.abs(a)), ease(-5.3, -6.3, o))); }
  return level ? level(x, y, z) : z; }));
let h = heights();
export let ground = look(xs, ys, h);
export const slope = (x, y, e = 2) => Math.hypot(ground(x + e, y) - ground(x - e, y), ground(x, y + e) - ground(x, y - e)) / (2 * e), downhill = (x, y, e = 3) => Math.atan2(ground(x, y - e) - ground(x, y + e), ground(x - e, y) - ground(x + e, y));

// The hill's soft form, without its small steps: the mean of the mapped heights round a spot.
const soft = new Map(); export const smooth = (x, y) => { const k = x + ',' + y; if (!soft.has(k)) { let z = 0, w = 0; for (let a = -9; a <= 9; a += 3) for (let b = -9; b <= 9; b += 3) { const g = Math.exp(-(a * a + b * b) / 50); z += g * plain(x + a, y + b); w += g; } soft.set(k, z / w); } return soft.get(k); };
let CHART = [-70, -625, 450, 70], age = 'hill', shaped = null; export const shape = f => { shaped = f; }; // herod.mjs says how its platform changes the ground
export function setAge(phase) { // each age lies on the same rock; the town has cut terraces, lanes and a pool into it
  if (phase === age) return; age = phase; setRing(phase); if (isHerod(phase)) { const after = phase === 'ashes', umar = phase === 'umar' || phase === 'dome' || phase === 'traveller' || (phase === 'ransom' || late2(phase)), late = umar || phase === 'feast', rome = late || phase === 'aelia'; xs = finer(raw.xs, [...(umar ? [[-904, -567, late2(phase) ? 7.5 : 5]] : []), ...(late ? [...((phase === 'ransom' || late2(phase)) || phase === 'traveller' ? [[-580, -366, 3.2]] : [[-580, -410, 3], [-410, -366, 3.5]]), [-366, -126, late2(phase) ? 4 : 6]] : rome ? [[-620, -440, 9], [-440, -126, 5]] : []), ...(after ? [[-222, -126, 2]] : []), [-126, -98, 1.4], [-98, 60, 3], ...(phase === 'rain' ? [[126, 172, 3]] : []), [172, 198, 2], [198, 330, 5]]); ys = finer(raw.ys, [[-470, -330, 5], [-330, -244, 1.5], ...(umar ? [[-244, -212, 3], [-212, -184, .8], [-184, -160, 3]] : [[-244, -160, 3]]), [226, 244, 2], ...(rome ? [[-160, -104, 4], [-104, -56, 2.5], ...(late ? [[-56, 88, 6], [88, 168, 3], [168, 226, 5]] : [[-56, 226, 6]]), ...(phase === 'rain' ? [[244, 312, 3.5], [312, 540, 7]] : [[244, 540, 6]])] : [[-160, 226, 8]])]); if (umar) xs = [...xs.filter(x => x < -839 || x > -822), ...Array.from({ length: 21 }, (_, i) => +(-838.6 + .8 * i).toFixed(2))].sort((a, b) => a - b); h = heights((x, y, z) => shaped(x, y, z, phase)); ground = look(xs, ys, h); CHART = umar ? [-880, -330, 840, 860] : late ? [-600, -330, 840, 860] : rome ? [-460, -330, 700, 860] : [after ? -225 : -165, -480, 700, 250]; return; } const town = phase !== 'hill', pad = phase === 'letters', city = inCity(phase) || isReturn(phase), kings = phase === 'threshing' || phase === 'temple' || city;
  xs = finer(raw.xs, town ? [[8, 60, 1], [-66, 8, 1.5], [-156, -66, 2.5]] : [[-16, 16, 1], [32, 76, 1]]); ys = finer(raw.ys, town ? [[-545, -490, 1], [-690, -545, 1.5], [-490, -430, 1.5], [-760, -690, 4], ...(kings ? [[-430, -365, 1.5], ...(city ? [[-365, -330, 2]] : []), [-26, -16, 1]] : []), [-16, 16, 1]] : [[-620, -500, 1], [-16, 16, 1]]);
  h = heights(kings ? (x, y, z) => x < -170 || x > 80 || y < -775 || y > -5 ? z : (isReturn(phase) ? returnCuts : city ? cityCuts : cuts)(x, y, y > -415 ? z : level(x, y, z, smooth(x, y))) : town && ((x, y, z) => x < -170 || x > 80 || y < -775 || y > -415 ? z : pad ? courtyard(x, y, level(x, y, z, smooth(x, y))) : level(x, y, z, smooth(x, y)))); ground = look(xs, ys, h); CHART = town ? [-165, -770, 450, 70] : [-70, -625, 450, 70];
}

// Another piece of land in place of the hill's: the two oldest dates with people lie a little way off (early.py). `zones`: where the grid is finer; `cut` changes the heights.
export function setLand(name, zx, zy, cut) { const r = JSON.parse(readFileSync(new URL(`./early-${name}.json`, import.meta.url))), at = look(r.xs, r.ys, r.h); age = name; xs = finer(r.xs, zx); ys = finer(r.ys, zy); h = ys.map(y => xs.map(x => cut(x, y, at(x, y)))); ground = look(xs, ys, h); return { xs, ys, h, hill: r.hill }; }

export function draw(S) {
  const nx = xs.length, ny = ys.length, g = new Geo(), k = (i, j) => j * nx + i;
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = Math.max(0, i - 1), b = Math.min(nx - 1, i + 1), e = Math.max(0, j - 1), d = Math.min(ny - 1, j + 1), dx = (h[j][b] - h[j][a]) / (xs[b] - xs[a]), dy = (h[d][i] - h[e][i]) / (ys[d] - ys[e]), l = Math.hypot(dx, dy, 1); g.vert(xs[i], ys[j], h[j][i], -dx / l, -dy / l, 1 / l); }
  for (let j = 0; j + 1 < ny; j++) for (let i = 0; i + 1 < nx; i++) { if (age !== 'hill' && !isHerod(age) && [0, 1].some(e => [0, 1].some(f => inPool(xs[i + e], ys[j + f])))) continue; const a = k(i, j), b = a + 1, e = a + nx + 1, d = a + nx; (i + j) % 2 ? g.i.push(a, b, e, a, e, d) : g.i.push(a, b, d, b, e, d); }
  S.mesh('hill', 'ground').add(g); S.nav.terrain = { xs, ys, h: h.map(r => r.map(v => inCity(age) || isReturn(age) || isHerod(age) ? Math.round(v * 25) / 25 : age !== 'hill' ? Math.round(v * 50) / 50 : Math.round(v * 100) / 100)) };
}
export function water(S) {
  const g = new Geo(), n = brook.length - 1, m = 2; g.t = []; let run = 0; const at = brook.map((p, i) => i ? run += Math.hypot(p[0] - brook[i - 1][0], p[1] - brook[i - 1][1]) : 0); for (let j = 0; j <= m; j++) for (let i = 0; i <= n; i++) g.t.push(at[i], j / m * 2 - 1);
  g.sheet(n, m, (u, v) => { const i = Math.round(u * n), a = brook[Math.max(0, i - 1)], b = brook[Math.min(n, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]), o = (v * 2 - 1) * 1.7; return [brook[i][0] - (b[1] - a[1]) / l * o, brook[i][1] + (b[0] - a[0]) / l * o, brook[i][2] + .07]; }); S.mesh('spring', 'water').add(g);
  S.nav.brooks = brook.filter((p, i) => i > 3 && i % 9 === 0).map(([x, y, z], i) => [x, y, z, 0, i ? .3 : .8]); S.nav.wet.push([MOUTH.x - 4, MOUTH.x + 6, MOUTH.y - 3, MOUTH.y + 3]);
}

// ---------- how bare, wet, grown and stony the ground is ----------
export function cover(S, trail, trees, built = () => 0) { // built: how trodden a spot is, from 0 to 1
  const cells = new Map(), key = (x, y) => Math.floor(x / 8) * 9999 + Math.floor(y / 8); for (const t of trees) for (const a of [-8, 0, 8]) for (const b of [-8, 0, 8]) { const k = key(t[0] + a, t[1] + b); if (!cells.has(k)) cells.set(k, []); cells.get(k).push(t); }
  S.nature = chart(CHART, 1, (x, y) => {
    const n = .6 * noise(x / 7, y / 7, 11) + .4 * noise(x / 2.3, y / 2.3, 12), sl = slope(x, y, 1.5), [b] = toBrook(x, y, 12), k = toKidron(x, y), t = trail(x, y); let shade = 0; for (const [a, c_, r] of cells.get(key(x, y)) || []) shade = Math.max(shade, 1 - Math.hypot(a - x, c_ - y) / r);
    const stone = clamp(ease(.34, .72, sl + .22 * n) * .62 + ease(5.5, 1.5, k + 2 * n) * .75 + ease(2.6, 1.1, b) * .7), bare = clamp(.12 * ease(.7, .1, t + .5 * n) + .34 * ease(.25, 1, shade + .5 * n) + .14 * ease(.5, 1, n)), wet = clamp(.16 + .5 * ease(5, 1.2, b) + .10 * ease(26, 4, k));
    const w = built(x, y); if (w > .02) return [clamp(bare + w), wet * (1 - .6 * w), clamp((.72 + .3 * n) * (1 - 1.15 * w)), clamp(stone * (1 - w) + .45 * w * (.5 + n))];
    const [o, q] = intoCave(x, y); if (o < .6 && o > -7 && Math.abs(q) < 3.4) return [0, .5, 0, 1]; const top = ease(16, 40, Math.hypot(x + 6, y - 4)); return [bare, wet, b < 1.1 ? 0 : (.72 + .28 * top) * clamp(.60 + .30 * n - .14 * ease(.8, .2, t) - .5 * stone), stone]; });
}
