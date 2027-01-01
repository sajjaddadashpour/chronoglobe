// The house as the diggers of 1922 saw it: walls worn down to a man's chest, sand blown into the corners, heaps of dug earth, the low
// ruins of its neighbours, and to the north-east the sculptor's workshop. Only the last date uses this file.
// The plan is that of the dig. How each wall is worn, every heap and every neighbour are ours.
import { Geo, random } from '../lib.mjs';
import { dunes, ease, level, mix, noise, stones, tuft } from './sand.mjs';

export const materials = of => ({
  oldbrick: of('a98f6c', 'mudbrick', { rough: .97, tile: 1.5 }), drift: of('d6bd93', 'earth', { rough: .97, tile: 3.4 }), spoil: of('b79c74', 'earth', { rough: .98, tile: 2.1 }), pebble: of('a8977c', 'limestone', { rough: .9, tile: 1.2 }), shard: of('9c6a48', 'limewash', { rough: .85, tile: .5 }), blueshard: of('6f8fae', 'limewash', { rough: .8, tile: .5 }),
  dry: { colour: 'b09c62', surface: 'cloth', rough: .95 }, scrub: { colour: '7d7f55', surface: 'cloth', rough: .95 }, newbrick: of('8c7152', 'plaster', { rough: .97, tile: .8 }), palmbasket: of('b08a4e', 'cloth', { rough: .95, tile: .25, bump: 2 }), iron: { colour: '55504c', surface: 'cloth', rough: .6, metal: .6 },
  crownblue: of('2f5f9c', 'limewash', { rough: .7 }), skin: of('b9835e', 'limewash', { rough: .6 }),
});
const rod = (g, ...a) => { let v = g.n.length, i = g.i.length; g.bar(...a); for (; v < g.n.length; v++) g.n[v] *= -1; for (; i < g.i.length; i += 3) [g.i[i + 1], g.i[i + 2]] = [g.i[i + 2], g.i[i + 1]]; return g; };
const away = (x, y, [a, b, c, d]) => Math.hypot(Math.max(a - x, 0, x - b), Math.max(c - y, 0, y - d)), into = (x, y, [a, b, c, d]) => Math.min(x - a, b - x, y - c, d - y); // how far outside a rectangle, and how deep inside it

// Worn mud-brick walls as one skin over the whole ruin. solid: rectangles of wall and rooms alike; free: rooms and doorways cut out of them.
// floor: height inside; top(x, y): how high the wall stands there above the floor.
function worn(S, el, mat, box, d, solid, free, floor, foot, top) {
  const nx = Math.round((box[1] - box[0]) / d), ny = Math.round((box[3] - box[2]) / d);
  const high = (x, y) => {
    const X = x + .035 * noise(x * 2.1, y * 2.1, 5), Y = y + .035 * noise(x * 2.1, y * 2.1, 9), inside = Math.max(...solid.map(r => into(X, Y, r))), open = Math.min(...free.map(r => away(X, Y, r)));
    if (inside <= 0) return foot;
    if (open <= 0) return floor - .03;
    const w = Math.min(inside, open), i = Math.floor(x / .36 + .5 * (Math.floor(y / .18) & 1)), j = Math.floor(y / .18), brick = Math.sin(i * 127.1 + j * 311.7) * 43758.5453, r = brick - Math.floor(brick); // single bricks gone from the edge of the wall
    let t = top(x, y) + .10 * (r - .5) + .03 * noise(x * 4, y * 4, 2); t = mix(t, Math.round(t / .1) * .1, .6);
    return mix(open < inside ? floor - .03 : foot, floor + t, ease(0, .11, w)) ;
  };
  // every small face has its own direction, so that upright ones show their bricks and not a smear; what lies level under floor and sand is left out
  const Z = Array.from({ length: ny + 1 }, (_, j) => Array.from({ length: nx + 1 }, (_, i) => high(box[0] + (box[1] - box[0]) * i / nx, box[2] + (box[3] - box[2]) * j / ny))), g = S.mesh(el, mat), low = Math.max(foot, floor - .03) + .002, P = (i, j) => [box[0] + (box[1] - box[0]) * i / nx, box[2] + (box[3] - box[2]) * j / ny, Z[j][i]];
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) if (Math.max(Z[j][i], Z[j][i + 1], Z[j + 1][i], Z[j + 1][i + 1]) > low) g.quad(P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1));
}

export function after(S, { rooms, house, porch, doors, PIC, F, land, box }) {
  S.nav.reach = 1500; const rnd = random(1922), po = [house[0], -6.1, house[3], 19.45], free = [...Object.entries(rooms).filter(([k]) => !['12', '23'].includes(k)).map(([, r]) => r), ...doors.map(([, d]) => d.slice(0, 4))];
  const top = (x, y) => 1.24 + .30 * noise(x * .16, y * .16, 11) + .13 * noise(x * .55, y * .55, 4);
  worn(S, 'walls', 'oldbrick', [-13.6, 13.4, -15.7, 20], .14, [house, po], free, F, -.12, top); S.meshes.get('walls|oldbrick|').asIs = true;
  // sand that has blown back into the corners
  const near = (x, y) => Math.min(...free.map(r => { const k = into(x, y, r); return k > 0 ? k : 9; }));
  S.mesh('walls', 'drift').sheet(150, 185, (u, v) => { const x = mix(-13, 12.9, u), y = mix(-15, 19.4, v), n = noise(x * .35, y * .35, 21) - 1.4 * ease(1.6, .5, Math.hypot(x + 8.9, y + 4.4)), k = near(x, y), out = Math.max(into(x, y, house), into(x, y, po)); return [x, y, out < .12 ? -.2 : F - .06 + (k > 8 ? .05 : (.30 * ease(1.25, 0, k) * ease(-.35, .55, n) + .09 * ease(.1, .6, n + .3 * noise(x * 1.3, y * 1.3, 2))))]; }); S.meshes.get('walls|drift|').asIs = true;

  // the piece of the door frame that still stood almost in its place, with the lower ends of the lines
  { const x = -6.05, y0 = 15.76, y1 = 16.12, g = S.mesh('porch', 'yellow'), h = [1.04, .96, 1.10, .90]; g.asIs = true; const ring = [[x - .14, y0], [x + .05, y0], [x + .05, y1], [x - .14, y1]]; ring.forEach((p, i) => { const q = ring[(i + 1) % 4]; g.quad([...p, F - .05], [...q, F - .05], [...q, F + h[(i + 1) % 4]], [...p, F + h[i]]); }); g.quad(...ring.map((p, i) => [...p, F + h[i]]));
    const c = S.mesh('porch', 'picture'); c.asIs = true; for (let i = 0; i < 3; i++) { const [u0, v0, u1, v1] = PIC[i % 2 ? 'favourite' : 'works'].uv, u = mix(u0, u1, .54), s = y0 + .065 + i * .115, k = .052, X = x + .056, t = F + .87; c.card([X, s - k, t], [X, s - k, F + .06], [X, s + k, F + .06], [X, s + k, t], [u, v0, u1, v1]); } S.solid(x - .2, x + .1, y0, y1, F, F + 1.2); }
  // the small jar set in the floor before the niche of the West Loggia: only its mouth shows
  { const [x, y] = [-8.9, -4.35], g = new Geo().sheet(26, 7, (u, v) => { const P = [[.085, -.02], [.092, .02], [.098, .038], [.092, .046], [.082, .038], [.072, 0], [.060, -.06], [0, -.09]][Math.round(v * 7)], a = u * 6.2832; return [Math.cos(a) * P[0], Math.sin(a) * P[0], P[1]]; }, true); S.mesh('west-loggia', 'shard').add(g, { x, y, z: F + .02 }).asIs = true; }

  // ---------- the land round it: heaps of dug earth, and the mounds of other houses ----------
  const heaps = [[24, 17, 2.1, 6.5], [30, 9, 1.5, 5], [-24, -22, 1.8, 7], [-20, 27, 1.2, 5]], others = [[-52, -30, 24, 20], [-50, 12, 22, 24], [48, -34, 22, 20], [52, 22, 24, 22], [-22, 52, 20, 18], [16, 56, 24, 18], [-18, -56, 22, 20], [20, -58, 20, 18]];
  const calm = (x, y) => ease(0, 14, away(x, y, [house[0] - 1, house[1] + 1, house[2] - 1, 21]));
  const at = dunes(S, 90, (x, y) => { let h = .26 * Math.exp(-away(x, y, x < po[1] ? po : house) / .7) * (.7 + .5 * noise(x * .8, y * .8, 3)) + Math.max(0, .16 + .30 * noise(x * .04, y * .04, 31) + .12 * noise(x * .12, y * .10, 32)) * calm(x, y); for (const [a, b, t, r] of heaps) { const q = Math.hypot(x - a, (y - b) * 1.25) / r; h += t * Math.max(0, 1 - q) ** 1.15 * (1 + .12 * noise(x * .8, y * .8, 7)); } for (const [a, b, w, d] of others) h += .85 * ease(6, -4, away(x, y, [a - w / 2, a + w / 2, b - d / 2, b + d / 2]) - 2 * noise(x * .2, y * .2, 3)); return h; });
  others.forEach(([x, y, w, d], i) => ruin(S, 'around', x, y, w, d, .85, 40 + i, -.62));
  stones(S, 'ground', 'pebble', 1500, 13, r => { const x = (r() - .5) * 172, y = (r() - .5) * 172; return away(x, y, [house[0], house[1], house[2], 20]) < .5 || noise(x * .07, y * .07, 8) < 0 ? null : [x, y, at(x, y)]; }, .16);
  for (let i = 0; i < 1500; i++) { const [a, b, , r] = heaps[i % 4], t = rnd() * 6.28, q = r * 1.5 * Math.sqrt(rnd()), x = a + Math.cos(t) * q, y = b + Math.sin(t) * q; if (away(x, y, [house[0], house[1], house[2], 20]) < .4) continue; S.put('digging', i % 7 ? 'shard' : 'blueshard', 'shard' + i % 4, shard(i % 4), { x, y, z: at(x, y) + .008, rot: rnd() * 6.28, s: .5 + rnd() * 1.2 }); }
  for (let i = 0; i < 140; i++) { const x = (rnd() - .5) * 172, y = (rnd() - .5) * 172; if (away(x, y, [house[0], house[1], house[2], 20]) < 3 || noise(x * .05 + 9, y * .05, 4) < .15) continue; const k = i % 4; S.put('ground', k ? 'dry' : 'scrub', 'tuft' + k, tuft(k + 3), { x, y, z: at(x, y) - .02, rot: rnd() * 6.28, s: .7 + rnd() * .9 }); }
  // baskets, hoes and a measuring staff left by the wall
  const basket = () => new Geo().sheet(26, 8, (u, v) => { const P = [[0, 0], [.11, .005], [.165, .08], [.19, .165], [.182, .165], [.155, .08], [.10, .025], [0, .02], [0, .02]][Math.round(v * 8)], a = u * 6.2832; return [Math.cos(a) * P[0], Math.sin(a) * P[0], P[1]]; }, true);
  for (const [x, y] of [[14.6, 8.2], [15.1, 7.7], [14.8, 7.1], [21.8, 12.6], [-14.9, 9.5]]) S.put('digging', 'palmbasket', 'basket', basket, { x, y, z: at(x, y) - .01, rot: x });
  for (const [x, y, t] of [[15.3, 9.2, .3], [15.4, 9.5, .1]]) { const z = at(x, y); S.put('digging', 'timber', 'hoe', () => rod(new Geo(), [[0, 0, .03], [.45, .01, .05], [.9, 0, .06]], [.017, .016, .019], 9), { x, y, z, rot: t }); S.put('digging', 'iron', 'hoeblade', () => new Geo().sheet(4, 4, (u, v) => [.88 - .20 * v + .02, (u - .5) * (.12 + .08 * v), .07 + .10 * Math.sin(v * 1.4)]).sheet(4, 4, (u, v) => [.88 - .20 * v + .02, (.5 - u) * (.12 + .08 * v), .066 + .10 * Math.sin(v * 1.4)]), { x, y, z, rot: t }); }
  { const g = S.mesh('digging', 'white'), r = S.mesh('digging', 'red'), x = 13.4, y = 3.4, z = at(x, y); for (let i = 0; i < 4; i++) (i % 2 ? r : g).box(x, x + .035, y, y + .035, z + i * .5 - .04, z + i * .5 + .46); g.asIs = r.asIs = true; } // a surveyor's staff, 2 m, leaning on nothing: driven into the sand
  workshop(S, land); S.rows = company(at);
  return at;
}

const shard = k => () => { const n = 5 + k, g = new Geo(), q = random(70 + k), P = Array.from({ length: n }, (_, i) => { const a = i / n * 6.2832, r = .03 + .025 * q(); return [Math.cos(a) * r, Math.sin(a) * r]; }); return g.prism(P, -.006, .005); };

// A house of the neighbourhood, or what is left of it: a square block of small rooms round a middle one, as in most houses here.
function ruin(S, el, cx, cy, w, d, base, seed, foot, tall = .55, keep = false) {
  const q = random(seed), a = [cx - w / 2 + 2, cx + w / 2 - 2, cy - d / 2 + 2, cy + d / 2 - 2], m = [mix(a[0], a[1], .30), mix(a[0], a[1], .68), mix(a[2], a[3], .32), mix(a[2], a[3], .66)], t = .35, X = [[a[0], m[0]], [m[0], m[1]], [m[1], a[1]]], Y = [[a[2], m[2]], [m[2], m[3]], [m[3], a[3]]], free = [];
  for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) { const r = [X[i][0] + t * (i ? .5 : 1), X[i][1] - t * (i < 2 ? .5 : 1), Y[j][0] + t * (j ? .5 : 1), Y[j][1] - t * (j < 2 ? .5 : 1)]; if (i !== 1 && q() > .45 && !(keep && i === 2 && j === 1)) { const s = mix(r[2], r[3], .45 + .15 * q()); free.push([r[0], r[1], r[2], s - .15], [r[0], r[1], s + .15, r[3]]); } else free.push(r); if (i < 2) { const y = mix(r[2], r[3], .3 + .4 * q()); free.push([r[1] - .1, r[1] + t + .1, y - .45, y + .45]); } if (j < 2) { const x = mix(r[0], r[1], .3 + .4 * q()); free.push([x - .45, x + .45, r[3] - .1, r[3] + t + .1]); } }
  free.push([mix(a[0], a[1], .5) - .5, mix(a[0], a[1], .5) + .5, a[2] - .3, a[2] + t + .1]);
  worn(S, el, 'oldbrick', [a[0] - 1.2, a[1] + 1.2, a[2] - 1.2, a[3] + 1.2], keep ? .15 : .24, [a], free, base, base + foot, (x, y) => Math.max(.12, tall + .38 * noise(x * .17, y * .17, seed) + .14 * noise(x * .6, y * .6, seed)));
  S.mesh(el, 'drift').sheet(60, 60, (u, v) => { const x = mix(a[0] + .2, a[1] - .2, u), y = mix(a[2] + .2, a[3] - .2, v); return [x, y, base + .02 + .22 * Math.max(0, noise(x * .3, y * .3, seed + 3)) + .10 * noise(x * .9, y * .9, 4)]; });
  return a;
}

// A doorway shut with a wall one brick thick when the house was given up, as at P.46.10. Seen in the house north of the lane.
export const SHUT = [-22, 45.17];
export function shut(S, at) { const g = S.mesh('around', 'newbrick'), [x, y] = SHUT, z = at(x, y) - .05, q = random(4); for (let r = 0; r < 9; r++) for (let i = 0; i < 4; i++) { const o = r % 2 ? .17 : 0, a = x - .66 + i * .335 + o; if (r === 8 && i > 1) continue; const s = .008 * (q() - .5); g.box(a, a + .33, y - .10 + s, y + .06 + s, z + r * .098, z + r * .098 + .087); } S.solid(x - 1, x + 1, y - .2, y + .2, z, z + 1); }

// ---------- the workshop of the sculptor Thutmose (P.47.2) ----------
export const SHOP = { at: [456, 1073], z: 3.9 }; // about 1 km east and 600 m north of the house, from the grid of the dig; right to about 200 m
export const BUST = [SHOP.at[0] + 9.75, SHOP.at[1] + 2.45];
function workshop(S, land) {
  const el = 'workshop', [x, y] = SHOP.at, z = SHOP.z; level(S, SHOP.at, z, 34, land, 80);
  ruin(S, el, x, y, 25, 24, z, 90, -.02, .95, true); ruin(S, el, x - 21, y - 6, 13, 15, z, 91, -.02, .6); ruin(S, el, x + 4, y - 26, 17, 13, z, 92, -.02, .5);
  // the great well of the court: a wide pit full of sand
  S.mesh('ground', 'drift').sheet(40, 10, (u, v) => { const a = u * 6.283185, r = 1 + v * 5.2, h = .55 * Math.exp(-(((v - .72) / .16) ** 2)); return [x - 9 + Math.cos(-a) * r, y - 21 + Math.sin(-a) * r, z + .01 + h - .0 * r + .04 * noise(a * 2, r, 3) * v]; }, true);
  // the back of a painted bust in the rubble of a small room, as Borchardt told it: first the neck with its red ribbons, above it the lower part of the bust, below it the back of the crown
  const [bx, by] = BUST, g = m => S.mesh(el, m), tilt = 1.95, c = Math.cos(tilt), s = Math.sin(tilt), P = (px, py, pz) => [bx - .2 + px * c + pz * s, by + py, z + .37 + pz * c - px * s];
  g('crownblue').sheet(40, 20, (u, v) => { const a = u * 6.2832, h = v < .85 ? v / .85 : 1, r = v < .85 ? mix(.074, .118, h ** .9) : .118 * (1 - (v - .85) / .15); return P(Math.cos(a) * r * 1.18 - .05 * h, Math.sin(a) * r, .30 + .20 * h + .028 * Math.cos(a) * h); }, true);
  for (const [m, z0, z1] of [['yellow', .378, .386], ['red', .386, .402], ['green', .402, .410], ['yellow', .410, .418]]) g(m).sheet(40, 3, (u, v) => { const a = u * 6.2832, q = mix(z0, z1, v), h = (q - .30) / .20, r = mix(.074, .118, h ** .9) + .0015; return P(Math.cos(a) * r * 1.18 - .05 * h, Math.sin(a) * r, q + .028 * Math.cos(a) * h); }, true);
  g('skin').sheet(32, 14, (u, v) => { const a = u * 6.2832, L = [[.150, -.02], [.155, .02], [.140, .05], [.105, .08], [.066, .11], [.055, .15], [.053, .20], [.058, .25], [.072, .29], [.078, .32], [.078, .33], [.05, .34], [.03, .34], [.01, .34], [0, .34]][Math.round(v * 14)]; const wide = v < .3 ? 1.35 : 1; return P(Math.cos(a) * L[0] * (v < .3 ? .72 : 1) - .012 * v, Math.sin(a) * L[0] * wide, L[1]); }, true);
  for (const k of [-1, 1]) for (const f of [1, -1]) g('red').sheet(2, 12, (u, v) => { const y = k * .018 + (u - .5) * .016 * f + k * .012 * v; return P(-.058 - .03 * ease(.25, 0, v) - .012 * ease(.6, 1, v) - .002 * (f > 0 ? 1 : 0), y, mix(.10, .31, v)); }); // two ribbons down the nape
  S.mesh('ground', 'drift').sheet(40, 14, (u, v) => { const a = -u * 6.2832, r = v * 1.15, X = bx + .10 + Math.cos(a) * r, Y = by + Math.sin(a) * r; return [X, Y, z + mix(.19, -.05, ease(.25, 1, v)) + .035 * noise(X * 3, Y * 3, 7)]; }, true);
  const rnd = random(1912); for (let i = 0; i < 260; i++) { const a = rnd() * 6.28, r = 16 * Math.sqrt(rnd()); S.put(el, i % 5 ? 'shard' : 'pebble', i % 5 ? 'shard' + i % 4 : 'chip' + i % 4, shard(i % 4), { x: x + Math.cos(a) * r, y: y + Math.sin(a) * r, z: z + .16, rot: rnd() * 6, s: .6 + rnd() }); }
}

// The people of the dig, as rows for `crews` in place.json: shape, x, y, z, turn. tests compare them.
export function company(at) {
  const r = q => q.map(v => typeof v === 'number' ? Math.round(v * 1000) / 1000 : v), who = (name, x, y, tx, ty) => r([name, x, y, at(x, y), Math.atan2(ty - y, tx - x)]);
  return [who('digger', 16.2, 6.6, 15.0, 4.6), who('digger', 15.7, -1.6, 14.4, -3.4), who('boy', 18.4, 8.6, 24, 17), who('girl', 19.7, 11.0, 24, 17), who('boy', 21.0, 7.2, 16, 4), who('girl', 17.4, 2.6, 24, 12), who('foreman', 18.6, 4.4, 15.6, 5.2)];
}
