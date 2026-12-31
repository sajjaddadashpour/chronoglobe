// What came to the temple after its builders: the Buddhas of the covered walks, the court of July 1577 in the top gallery, the monks'
// hall, and what a visitor finds today. What is known and what is ours is said for each element in place.json.
import { random } from '../lib.mjs';
import { basket, pole } from '../plain.mjs';
import { hoist, mason, scaffold } from './building.mjs';
import { Geo, when } from './shape.mjs';

export const laterMaterials = {
  idol: { colour: 'b9b3a6', surface: 'limestone', rough: .8 }, idoldark: { colour: '8b8276', surface: 'limestone', rough: .7 }, gold: { colour: 'e0a848', surface: 'polished', rough: .34, metal: .9 },
  lacquer: { colour: '6e2a20', surface: 'polished', rough: .32 }, saffron: { colour: 'e39a2c', surface: 'cloth', rough: .85 }, white: { colour: 'f4f0e6', surface: 'cloth', rough: .9 }, crimson: { colour: '9c2f2c', surface: 'cloth', rough: .85 },
  hide: { colour: 'ffffff', surface: 'cloth', rough: .92 }, tile: { colour: 'b8694a', surface: 'masonry', rough: .9, bump: .5 }, brass: { colour: 'c79a4c', surface: 'polished', rough: .3, metal: .85 }, steel: { colour: '9aa0a4', surface: 'polished', rough: .45, metal: .6 },
  number: { colour: 'c23b2c', surface: 'cloth', rough: .9 }, wick: { colour: 'ffb45a', surface: 'cloth', rough: 1, glow: -90 },
};
const H2 = Math.PI / 2, BASE = { vishnu: .30, reach: .30, seat: .26, stand: .16 };
export const statue = (S, el, mat, name, x, y, z, rot, s = 1, near = 9) => S.statue(el, mat, name, { x, y, z: z + (BASE[name] || 0) * s, rot, s }, near);

const cushion = () => new Geo().lathe([[0, 0], [.30, 0], [.34, .05], [.30, .10], [0, .11]], 18), candle = () => new Geo().lathe([[0, 0], [.012, 0], [.012, .16], [0, .17]], 7), flame = () => new Geo().ball(0, 0, 0, .008, .008, .022, 6, 5);
const bowl = (r, h) => () => new Geo().lathe([[0, .01], [r * .5, 0], [r * .55, h * .12], [r * .92, h * .6], [r, h], [r * .93, h], [r * .8, h * .62], [0, h * .5]], 20);
const stickOf = () => new Geo().bar([[0, 0, 0], [.012, .004, .30]], .0024, 5);

// Offerings before an image: a bowl of sand with incense sticks, candles, lotus buds and a tray of fruit.
function offerings(S, el, x, y, z, rot, q, wide = 1) {
  const c = Math.cos(rot), s = Math.sin(rot), at = (u, v, h = 0) => ({ x: x + u * c - v * s, y: y + u * s + v * c, z: z + h, rot });
  S.put(el, 'brass', 'sandbowl', bowl(.17, .16), at(0, 0)); S.mesh(el, 'sandy').disc?.(x, y, z + .12, .14);
  for (let i = 0; i < 16; i++) { const a = q() * 6.3, r = .11 * Math.sqrt(q()); S.put(el, 'number', 'incense', stickOf, { ...at(Math.cos(a) * r, Math.sin(a) * r, .08), rot: a }, null, 12); }
  for (const v of [-.42 * wide, .42 * wide]) { S.put(el, 'brass', 'tray', bowl(.16, .07), at(.02, v)); for (let i = 0; i < 6; i++) S.put(el, i % 2 ? 'petal' : 'fruit', i % 2 ? 'bud' : 'mango', i % 2 ? () => new Geo().ball(0, 0, .05, .025, .025, .055, 8, 6) : () => new Geo().ball(0, 0, .04, .045, .035, .035, 9, 6), at(.02 + Math.cos(i * 1.05) * .08, v + Math.sin(i * 1.05) * .08, .05)); }
  for (let i = 0; i < 6; i++) { const v = (i - 2.5) * .13 * wide; S.put(el, 'white', 'candle', candle, at(-.22, v)); S.put(el, 'wick', 'flame', flame, at(-.22, v, .19)); }
}

// A tiered parasol of cloth on a pole, as set over images and kings.
const parasol = (n, r) => () => { const g = new Geo(); for (let k = 0; k < n; k++) { const R = r * (1 - k * .24), z = k * r * .62; g.lathe([[R, z - .16], [R, z], [R * .97, z + .02], [R * .4, z + r * .24], [.03, z + r * .33], [0, z + r * .33]], 28); g.lathe([[0, z + r * .30], [R * .38, z + r * .21], [R * .95, z], [R * .985, z - .16]], 28); } return g; };

export function later(S, z, { P, HIGH3, wallFace }) {
  const q = random(1577), CX = -74.5, WALK = -.2;

  // ---------- 1150: the god of the middle chamber ----------
  when(S, 'vishnu', () => { statue(S, 'vishnu', 'idol', 'vishnu', 14.1, 0, HIGH3 + 1.08, Math.PI, .98, 14); offerings(S, 'vishnu', 12.85, 0, HIGH3, Math.PI, q, .9); });

  // ---------- the images of the covered walks ----------
  when(S, 'buddhas', () => {
    const now = S.phase === 'after', put = (x, y, rot, k) => { const s = .42 + .75 * q() ** 1.5, up = k ?? q(), name = up < .45 ? 'stand' : 'seat', m = q(), mat = now ? (m < .75 ? 'idol' : 'idoldark') : m < .30 ? 'gold' : m < .55 ? 'lacquer' : m < .85 ? 'idol' : 'idoldark'; statue(S, 'buddhas', mat, name, x, y, P + .30, rot + (q() - .5) * .12, s, 7); };
    for (const s of [-1, 1]) { // along both side aisles of the middle walk
      const y = WALK + s * 2.55; S.mesh('buddhas', 'smooth').box(-97.4, -84.6, y - .42, y + .42, P, P + .30); S.solid(-97.4, -84.6, y - .46, y + .46, P, P + 1.6); for (let x = -96.8, i = 0; x < -85; x += 1.02, i++) if (!now || (i * 7 + (s > 0 ? 3 : 0)) % 5 < 2) put(x, y, -s * H2);
      const x0 = CX + s * 2.55; S.mesh('buddhas', 'smooth').box(x0 - .42, x0 + .42, -19.6, -5.2, P, P + .30); S.solid(x0 - .46, x0 + .46, -19.6, -5.2, P, P + 1.6); for (let y1 = -19, i = 0; y1 < -5.6; y1 += 1.02, i++) if (!now || (i * 3 + (s > 0 ? 1 : 0)) % 5 < 2) put(x0, y1, s > 0 ? Math.PI : 0);
    }
    if (now) { for (const [x, y, r] of [[-88.4, WALK + 2.1, -H2]]) offerings(S, 'buddhas', x, y - .35, P, r, q); } else { offerings(S, 'buddhas', -90.6, WALK - 1.75, P, -H2, q); offerings(S, 'buddhas', -90.6, WALK + 1.75, P, H2, q); }
    for (const [x, y] of [[-91.8, WALK - 1.2], [-91.8, WALK + 1.2]]) S.mesh('buddhas', 'mat').box(x - .8, x + .8, y - .45, y + .45, P, P + .012);
  });

  // ---------- the pillar with the queen mother's words, in the top gallery west of the middle tower ----------
  when(S, 'words', () => {
    const x = 14.1 - 8 * 64 / 28, y = 1.35 - .18, g = S.mesh('words', 'cut'), w = .135; // the rows only show where and how small the writing is: these are strokes, not her letters
    for (let r = 0; r < 34; r++) { const h = HIGH3 + 2.12 - r * .036; for (let u = -w; u < w - .006; ) { const l = .006 + q() * .009, t = h + (q() - .5) * .004, k = q(); const box = (a, b, c, d) => g.quad([a, y - .002, c], [b, y - .002, c], [b, y - .002, d], [a, y - .002, d]); box(x + u, x + u + l, t, t + .0035); if (k < .75) box(x + u, x + u + .003, t, t + .016); if (k > .3) box(x + u + l - .003, x + u + l, t, t + .012 + .006 * q()); if (k > .8) box(x + u, x + u + l, t + .018, t + .021); u += l + .005; } }
  });
  when(S, 'offering', () => { // the new image, half gilded; pots of lacquer; the box with the hair
    const x = -7.3, y = 1.05; S.mesh('offering', 'mat').box(x - 1.3, x + 2.6, y - 1.9, y + .5, HIGH3, HIGH3 + .012); S.mesh('offering', 'timber').box(x - .55, x + .55, y - .55, y + .5, HIGH3 + .01, HIGH3 + .30); S.solid(x - .55, x + .55, y - .55, y + .5, HIGH3, HIGH3 + 1.4);
    statue(S, 'offering', 'lacquer', 'seat', x, y, HIGH3 + .30, -H2, .92, 12); S.put('offering', 'gold', 'parasol3', parasol(3, .55), { x, y: y + .1, z: HIGH3 + 2.25 }); S.mesh('offering', 'gold').add(pole([x, y + .52, HIGH3], [x, y + .52, HIGH3 + 2.3], .018, { seg: 8, bend: 0 }));
    for (const [u, v, m, r] of [[.85, -.55, 'clay', .10], [1.1, -.42, 'char', .08], [.95, -.85, 'gold', .06]]) S.put('offering', m, 'pot' + r, bowl(r, r * 1.1), { x: x + u, y: y + v, z: HIGH3 + .012 });
    offerings(S, 'offering', x - .1, y - 1.0, HIGH3 + .012, H2, q, .8);
    for (const [u, v] of [[-1.0, -1.9], [.1, -2.0], [1.1, -2.0]]) S.put('offering', 'crimson', 'cushion', cushion, { x: x + u, y: y + v, z: HIGH3 });
    statue(S, 'offering', 'gold', 'seat', 14.1, 0, HIGH3 + 1.08, Math.PI, 1.1, 14); // an image on the old base of the middle chamber
  });

  // ---------- the monks' hall north of the stone terrace: posts, a raised floor, roofs of tile in three steps ----------
  when(S, 'monastery', () => {
    const el = 'monastery', cx = -150, cy = 46, g0 = 0, f = 1.35, L = 10, W = 5.6, t = S.mesh(el, 'timber'), wood = S.mesh(el, 'wood'), tile = S.mesh(el, 'tile'), gold = S.mesh(el, 'gold');
    for (let i = 0; i <= 5; i++) for (const v of [-W, -2.7, 2.7, W]) { const x = cx - L + i * L * .4, tall = Math.abs(v) > 3 ? 3.0 : 5.2; t.add(pole([x, cy + v, -.2], [x, cy + v, f + tall], .17, { thin: .93, seg: 12, seed: i + v })); S.post(x, cy + v, .2, g0, f + 3); S.put(el, 'smooth', 'foot', () => new Geo().box(-.3, .3, -.3, .3, 0, .18), { x, y: cy + v, z: g0 }); }
    for (let i = 0; i < 46; i++) wood.box(cx - L - .7, cx + L + .7, cy - W - .7 + i * (2 * W + 1.4) / 46, cy - W - .7 + (i + .96) * (2 * W + 1.4) / 46, f - .07, f); for (const v of [-W, -2.7, 2.7, W]) t.box(cx - L - .8, cx + L + .8, cy + v - .1, cy + v + .1, f - .32, f - .07); S.floor(cx - L - .7, cx + L + .7, cy - W - .7, cy + W + .7, f); S.solid(cx - L - .7, cx + L + .7, cy - W - .7, cy + W + .7, g0, f - .4);
    for (const v of [-W, -2.7, 2.7, W]) t.box(cx - L - .5, cx + L + .5, cy + v - .11, cy + v + .11, f + (Math.abs(v) > 3 ? 2.9 : 5.1), f + (Math.abs(v) > 3 ? 3.15 : 5.35)); for (let i = 0; i <= 5; i++) { const x = cx - L + i * L * .4; t.box(x - .1, x + .1, cy - 2.8, cy + 2.8, f + 4.9, f + 5.1); for (const s of [-1, 1]) t.box(x - .08, x + .08, cy + (s > 0 ? 2.7 : -W), cy + (s > 0 ? W : -2.7), f + 2.75, f + 2.92); }
    const roof = (x0, x1, half, z0, z1) => { const n = 44, sweep = u => u ** 1.35; for (const s of [-1, 1]) { const at = (u, r) => [x0 + (x1 - x0) * u, cy + s * half * (1 - r), z0 + (z1 - z0) * sweep(r) + .22 * (2 * u - 1) ** 4 + (Math.round(r * 44) % 2 ? .0 : .045)]; for (const lift of [0, -.12]) (lift ? t : tile).sheet(s > 0 === !lift ? 14 : n, s > 0 === !lift ? n : 14, (a, b) => { const [u, r] = s > 0 === !lift ? [a, b] : [b, a], p = at(u, r); return [p[0], p[1], p[2] + lift]; }); }
      for (let i = 0; i < 22; i++) for (const s of [-1, 1]) { const x = x0 + .3 + i * (x1 - x0 - .6) / 21; t.bar([0, .25, .5, .75, .97].map(r => [x, cy + s * half * (1 - r), z0 + (z1 - z0) * sweep(r) - .17 + .22 * (2 * (x - x0) / (x1 - x0) - 1) ** 4]), .045, 5); }
      for (const [x, d] of [[x0, -1], [x1, 1]]) { for (const s of [-1, 1]) { const p = []; for (let i = 0; i <= 8; i++) p.push([x + d * .06, cy + s * half * 1.02 * (1 - i / 8), z0 + (z1 - z0) * sweep(i / 8) + .30]); gold.bar(p, .085, 6); gold.bar([[x + d * .06, cy + s * half * 1.02, z0 + .30], [x + d * .10, cy + s * (half * 1.02 + .28), z0 + .42], [x + d * .10, cy + s * (half * 1.02 + .34), z0 + .74]], .06, 6); } gold.bar([[x + d * .06, cy, z1 + .30], [x + d * .28, cy, z1 + .85], [x + d * .16, cy, z1 + 1.6]], .07, 6); wood.quad(...(d > 0 ? [[x - .3, cy - half * .8, z0 + .25], [x - .3, cy + half * .8, z0 + .25], [x - .3, cy, z1], [x - .3, cy, z1]] : [[x + .3, cy + half * .8, z0 + .25], [x + .3, cy - half * .8, z0 + .25], [x + .3, cy, z1], [x + .3, cy, z1]])); } };
    roof(cx - L - 1.5, cx + L + 1.5, W + 1.3, f + 2.7, f + 5.0); roof(cx - L - .9, cx + L + .9, 3.6, f + 4.9, f + 7.6); roof(cx - L * .55, cx + L * .55, 3.0, f + 5.7, f + 8.5);
    statue(S, el, 'gold', 'seat', cx - 7.4, cy, f + .9, 0, 1.5, 20); S.mesh(el, 'smooth').box(cx - 8.6, cx - 6.2, cy - 1.4, cy + 1.4, f, f + .9); S.solid(cx - 8.6, cx - 6.2, cy - 1.4, cy + 1.4, f, f + 3); offerings(S, el, cx - 5.7, cy, f, Math.PI, q, 1.4); for (let i = 0; i < 3; i++) S.mesh(el, 'mat').box(cx - 4 + i * 2.6, cx - 1.9 + i * 2.6, cy - 2.2, cy + 2.2, f, f + .012);
    for (let i = 0; i < 5; i++) t.box(cx + L + .7 + i * .34, cx + L + 1.08 + i * .34, cy - 1.1, cy + 1.1, g0, f - .02 - (i + 1) * .22); S.ramp(cx + L + .7, cx + L + 2.6, cy - 1.1, cy + 1.1, 'x', f, g0);
  });
  when(S, 'banners', () => { // long white flags on bamboo along the entrance road
    for (let i = 0; i < 9; i++) for (const s of [-1, 1]) { const x = -186 - i * 11.4, y = WALK - .6 + s * 8.4; if (i > 7) continue; S.mesh('banners', 'bamboo').add(pole([x, y, z - .3], [x + .1, y, z + 6.4], .045, { seg: 7, thin: .5, bend: .003, seed: i * 2 + s })); const u = q() * 6; for (const k of [0, 1]) S.mesh('banners', i % 3 === 1 ? 'saffron' : 'white').sheet(k ? 16 : 3, k ? 3 : 16, (a, b) => { const [w, h] = k ? [b, a] : [a, b], sway = .5 * h ** 1.6; return [x + .12 + w * .42 + sway * .8, y + sway * .3 + .07 * Math.sin(h * 9 + u) * h, z + 6.1 - h * 4.1]; }); }
  });

  // ---------- today: the closed doors of the middle chamber, and the ink on a pillar ----------
  when(S, 'closed', () => { const cx = 14.1, d = 2.9; for (const [x, y, r] of [[cx - d, 0, Math.PI], [cx + d, 0, 0], [cx, -d, -H2], [cx, d, H2]]) { const side = Math.abs(Math.sin(r)) > .5, a = side ? 2.45 : .28, b = side ? .28 : 2.45, m = S.mesh('closed', 'sandstone'); m.box(x - a, x + a, y - b, y + b, HIGH3, HIGH3 + 3.4); S.solid(x - a, x + a, y - b, y + b, HIGH3, HIGH3 + 3.4); statue(S, 'closed', 'smooth', 'stand', x + Math.cos(r) * .48, y + Math.sin(r) * .48, HIGH3 + .02, r, 1.38, 16); for (const s of [-1, 1]) { const u = side ? s * .86 : 0, v = side ? 0 : s * .86; S.mesh('closed', 'smooth').box(x + u + Math.cos(r) * .33 - .11, x + u + Math.cos(r) * .33 + .11, y + v + Math.sin(r) * .33 - .11, y + v + Math.sin(r) * .33 + .11, HIGH3, HIGH3 + 2.9); } } offerings(S, 'closed', cx - d - 1.35, 0, HIGH3, Math.PI, q, .8); });
  when(S, 'ink', () => { const x = -72.93, y0 = -.6 - 4 * 59 / 26, g = S.mesh('ink', 'char'); for (let c = 0; c < 8; c++) for (let h = P + 2.02 - (c > 5 ? .3 : 0), n = 0; n < 11 + (c * 5) % 5; n++, h -= .058) for (let k = 0; k < 5; k++) { const y = y0 + .125 - c * .035 + (q() - .5) * .012, z = h + (q() - .5) * .034, flat = q() < .55, l = .007 + q() * .010, a = flat ? l : .0017, b = flat ? .0017 : l; g.quad([x - .002, y + a, z - b], [x - .002, y - a, z - b], [x - .002, y - a, z + b], [x - .002, y + a, z + b]); } });
  // ---------- today: Ta Reach in the west gate ----------
  when(S, 'reach', () => {
    const f = z + 1.1, x = -539.4, y = -33, s = 1.52, el = 'reach'; S.mesh(el, 'smooth').box(x - 1.0, x + 1.0, y - 1.0, y + 1.0, f, f + .28); statue(S, el, 'idoldark', 'reach', x, y, f + .28, Math.PI, s, 26); S.statue(el, 'saffron', 'reach-cloth', { x, y, z: f + .28 + .30 * s, rot: Math.PI, s }, 26); S.solid(x - 1.05, x + 1.05, y - 1.05, y + 1.05, f, f + 3.4);
    const a = S.mesh(el, 'crimson'); a.box(x - 2.1, x - 1.35, y - 1.0, y + 1.0, f, f + .62); S.solid(x - 2.1, x - 1.35, y - 1.0, y + 1.0, f, f + .7); S.mesh(el, 'saffron').box(x - 2.12, x - 1.33, y - 1.02, y + 1.02, f + .50, f + .625); offerings(S, el, x - 1.72, y, f + .625, Math.PI, q, 1.3); 
    for (const v of [-1.55, 1.55]) { S.put(el, 'gold', 'parasol5', parasol(3, .48), { x: x - .5, y: y + v, z: f + 2.35 }); S.mesh(el, 'brass').add(pole([x - .5, y + v, f], [x - .5, y + v, f + 2.4], .02, { seg: 8, thin: 1, bend: 0 })); S.post(x - .5, y + v, .15, f, f + 2); } S.mesh(el, 'mat').box(x - 4.4, x - 2.95, y - 1.2, y + 1.2, f, f + .012);
  });

  // ---------- today: the workshop of the restorers beside an eastern stair ----------
  when(S, 'repair', () => {
    const el = 'repair', M = mason(S, el, 91), t = S.mesh(el, 'timber'); let n = 0;
    for (let r = 0; r < 4; r++) for (let c = 0; c < 6; c++) { const x = 122 + r * 1.9, y = 34 + c * 1.75; M.block(x, y, .33 + (n % 5) * .012, 1.15 + .15 * q(), .7, .42, (q() - .5) * .05, { holes: true }); S.mesh(el, 'number').add(digit(1 + n++ % 24), { x: x - .13, y: y - .364, z: .30, rot: 0 }); if (!c) for (const u of [-.35, .35]) t.box(x + u - .06, x + u + .06, 33.3, 43.4, .0, .12); }
    S.solid(121.2, 128.6, 33.4, 43.4, 0, .9); scaffold(S, el, 118.6, 19.6, 0, H2, 7.6, 4.2, { mat: 'steel', seed: 4, deep: 1.2 }); S.solid(116.6, 119.2, 19.4, 27.4, 0, 2); const l = hoist(S, el, 122.5, 28.4, 0, H2, 4.4, { lift: 1.0, pull: [-3, .4, 1.2], mat: 'steel' }); M.block(...l.stone, 1.2, .7, .5, .3);
    for (const [x, y] of [[124.6, 31.2], [120.6, 30.6]]) S.put(el, 'basket', 'load', () => basket(.24, .26, 3), { x, y, z: 0, rot: x }); t.box(125, 127.4, 24, 25.0, .72, .78); for (const [x, y] of [[125.1, 24.1], [127.3, 24.1], [125.1, 24.9], [127.3, 24.9]]) t.box(x - .04, x + .04, y - .04, y + .04, 0, .72); S.mesh(el, 'white').box(125.3, 126.4, 24.15, 24.85, .78, .784); S.solid(125, 127.4, 24, 25, 0, .8);
  });
}
// A number painted on a stone, 12 cm high, in seven strokes.
function digit(n) {
  const g = new Geo(), on = ['abcdef', 'bc', 'abged', 'abgcd', 'fgbc', 'afgcd', 'afgedc', 'abc', 'abcdefg', 'abcdfg'], w = .055, h = .06, k = .012, S = { a: [0, w, 2 * h, 2 * h + k], b: [w, w + k, h, 2 * h], c: [w, w + k, 0, h], d: [0, w, 0, k], e: [0, k, 0, h], f: [0, k, h, 2 * h], g: [0, w, h, h + k] };
  String(n).split('').forEach((c, i) => { for (const s of on[+c]) { const [a, b, u, v] = S[s]; g.quad([a + i * .10, 0, u], [b + i * .10, 0, u], [b + i * .10, 0, v], [a + i * .10, 0, v]); } }); return g;
}
