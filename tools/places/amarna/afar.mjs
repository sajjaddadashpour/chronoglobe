// What a visitor sees of Amarna only from high above, on the flight at the start: the Nile, palms and boats on it, and the rest of the
// city along it. build.mjs writes it to afar-<time>.glb, apart from the model, so the stored light does not depend on it.
// River: river.json (river.py). Land: terrain.json. Where each house, tree and boat lies is a guess; place.json says so.
import { readFileSync } from 'node:fs';
import { Geo, carve, random } from '../lib.mjs';
const read = f => JSON.parse(readFileSync(new URL(f, import.meta.url))), terrain = read('./terrain.json'), { banks } = read('./river.json');

export const materials = {
  river: { colour: '3d5f55', surface: 'cloth', rough: .16, water: 2 }, mast: { colour: 'c9b48c', surface: 'cloth', rough: .9 }, frond: { colour: '6f8a45', surface: 'cloth', rough: .8 }, hut: { colour: 'a3937a', surface: 'plaster', rough: .95 },
};
const find = (a, v) => { let i = 0; while (i < a.length - 2 && a[i + 1] <= v) i++; return [i, (v - a[i]) / (a[i + 1] - a[i])]; };
const height = (x, y) => { const [c, u] = find(terrain.xs, x), [r, v] = find(terrain.ys, y), h = terrain.h; return (h[r][c] * (1 - u) + h[r][c + 1] * u) * (1 - v) + (h[r + 1][c] * (1 - u) + h[r + 1][c + 1] * u) * v; };
const bank = (y, k) => { const Y = banks.map(b => b[0]), [i, v] = find(Y, y); return banks[i][k] * (1 - v) + banks[i + 1][k] * v; };

export function build(S) {
  const rnd = random(1340), between = (a, b) => a + (b - a) * rnd();
  // ---------- the river: its two banks, laid just above the land so that the coarse height grid does not cut through ----------
  const lie = banks.map(([y, a, b]) => { let z = -20; for (let i = 0; i <= 8; i++) z = Math.max(z, height(a + (b - a) * i / 8, y)); return z + .3; }), level = lie.map((_, i) => { let s = 0, n = 0; for (let k = -4; k <= 4; k++) if (lie[i + k] !== undefined) { s += Math.max(...lie.slice(Math.max(0, i + k - 1), i + k + 2)); n++; } return s / n; });
  if (S.has('nile')) {
    const g = S.mesh('nile', 'river'), n = 6, id = banks.map(([y, a, b], r) => Array.from({ length: n + 1 }, (_, i) => g.vert(b + (a - b) * i / n, y, level[r], 0, 0, 1))); for (let r = 0; r + 1 < banks.length; r++) for (let i = 0; i < n; i++) g.i.push(id[r][i], id[r][i + 1], id[r + 1][i + 1], id[r][i], id[r + 1][i + 1], id[r + 1][i]);
    if (S.phase === 'complete') { // boats with one square sail, going up and down the river
      const hull = () => { const g = new Geo(); g.sheet(10, 6, (u, v) => { const a = (u - .5) * 2, w = 1.9 * (1 - a * a) ** .6, t = (v - .5) * Math.PI; return [a * 9, Math.sin(t) * w, .9 + 2.2 * a ** 4 - Math.cos(t) * .9 * (1 - a * a * .5)]; }); return g.box(-2.2, 1.6, -1.1, 1.1, .7, 2.5); }, sail = () => { const g = new Geo(); for (const s of [0, 1]) g.sheet(5, 5, (u, v) => { const a = s ? 1 - u : u, y = (a - .5) * 8.4; return [3.4 + 1.1 * Math.sin(v * Math.PI) * Math.cos((a - .5) * 2.4) + s * .06, y, 2.6 + v * 7.4]; }); return g; };
      for (let i = 0; i < 26; i++) { const y = -2600 + i * 215 + between(-70, 70), a = bank(y, 1), b = bank(y, 2), x = b + (a - b) * between(.15, .85), k = Math.round((y + 6000) / 100), up = rnd() < .5, rot = Math.PI / 2 + (up ? 0 : Math.PI) + between(-.2, .2) + Math.atan2(bank(y - 100, 1) - bank(y + 100, 1), 200), at = { x, y, z: level[k] - .1, rot, s: between(.9, 1.7) }; S.put('nile', 'mast', 'hull', hull, at); if (up || i % 3 === 0) S.put('nile', 'white', 'sail', sail, at); }
    }
  }
  // ---------- palms and small trees along the banks and among the fields of the west side ----------
  const palm = () => { const g = new Geo().bar([[0, 0, 0], [.2, .05, 4.5], [.3, .1, 9]], [.26, .2, .16], 4); for (let i = 0; i < 9; i++) { const a = i * 2.399, c = Math.cos(a), s = Math.sin(a), l = 2.9 + .5 * (i % 3), up = .9 - .16 * (i % 4); for (const f of [1, -1]) g.sheet(1, 3, (u, v) => { const w = (u - .5) * f * 1.05 * (1 - .8 * v) * (.5 + 1.6 * v * (1 - v)); return [.3 + c * l * v - s * w, .1 + s * l * v + c * w, 9 + up * 3 * v - 3.4 * v * v]; }); } return g; }, bush = () => new Geo().ball(0, 0, 2, 2.6, 2.2, 1.9, 7, 5);
  for (let i = 0; i < 1500; i++) { const y = between(-3200, 3800), a = bank(y, 1), out = rnd() ** 1.7, east = rnd() < .4, x = east ? a + 12 + out * 90 : bank(y, 2) - 14 - out * 1200; if ( Math.sin(x * .011 + y * .007) + Math.sin(y * .013 - x * .004) < -.1 + 1.1 * out || (east && S.phase === 'before')) continue; const at = { x, y, z: height(x, y) - .15, rot: rnd() * 6.28, s: between(.8, 1.35) }; rnd() < .72 ? S.put('riverside', 'frond', 'far-palm', palm, at) : S.put('riverside', 'frond', 'far-bush', bush, at); }
  if (S.phase !== 'complete') return; // the desert side was green only in the city's gardens, and again along the water long after it
  for (let i = 0; i < 1100; i++) { const x = between(-1500, 330), y = between(-1450, 2800); if (Math.sin(x * .013 + 2) + Math.sin(y * .009 + x * .002) < .35 || Math.hypot(x, y) < 300 || x < bank(y, 1) + 30) continue; const at = { x, y, z: height(x, y) - .15, rot: rnd() * 6.28, s: between(.6, 1.1) }; rnd() < .55 ? S.put('riverside', 'frond', 'far-palm', palm, at) : S.put('riverside', 'frond', 'far-bush', bush, at); }
  // ---------- the city along the river: houses in quarters with lanes between, thinner towards the desert ----------
  const plain = (w, d, h) => () => carve([[-w / 2, w / 2, -d / 2, d / 2, -1.5, h]], [[-w / 2 + .35, w / 2 - .35, -d / 2 + .35, d / 2 - .35, h - .45, h + 1]]).geo, high = () => carve([[-6, 6, -5.5, 5.5, -1.5, 3.4], [0, 6, -5.5, .5, 3, 5.9]], [[-5.65, 0, -5.15, 5.15, 2.95, 4], [0, 5.65, .5, 5.15, 2.95, 4], [.35, 5.65, -5.15, .15, 5.5, 7]]).geo;
  const villa = () => carve([[-9, 9, -8.5, 8.5, -1.5, 3.9], [-4, 4, -4, 4, 3.5, 5.9]], [[-8.6, -4, -8.1, 8.1, 3.4, 5], [4, 8.6, -8.1, 8.1, 3.4, 5], [-4, 4, 4, 8.1, 3.4, 5], [-4, 4, -8.1, -4, 3.4, 5], [-3.65, 3.65, -3.65, 3.65, 5.4, 7]]).geo, wall = () => { const g = new Geo(), a = 21, b = 17, h = 2.6; for (const q of [[-a, a, -b, -b + .6], [-a, a, b - .6, b], [-a, -a + .6, -b, b], [a - .6, a, -b, b]]) g.box(...q, -1.5, h); return g; };
  const lump = (x, y) => Math.sin(x * .0061 + 1.3) * Math.sin(y * .0047 + .6) + .5 * Math.sin(x * .017 - y * .011), city = (x, y) => { const west = bank(y, 1) + 70; return x > west && x < 260 + 120 * Math.sin(y * .003) && y > -1500 && y < 2900 ? .66 + .40 * lump(x, y) - .35 * Math.max(0, (x + 60) / 320) - .25 * Math.max(0, (-x - 700) / 500) : 0; };
  for (let y = -1500; y < 2900; y += 17.5) for (let x = -1640; x < 420; x += 18.5) {
    const px = x + between(-2.5, 2.5) + 5 * Math.sin(y * .02), py = y + between(-2, 2), street = Math.abs((py + 40 * Math.sin(px * .004)) % 148) < 7 || [-205, -520, -860].some(w => Math.abs(px - w + 24 * Math.sin(py * .003)) < 9), u = rnd(), v = rnd(), w = rnd(), t = rnd(); if (street || Math.max(Math.abs(px), Math.abs(py)) < 292 || v > city(px, py)) continue;
    const at = { x: px, y: py, z: Math.min(height(px - 6, py - 6), height(px + 6, py + 6)), rot: Math.floor(t * 4) * Math.PI / 2 + (w - .5) * .12, s: .8 + .3 * w }, mat = u > .86 ? 'white' : u > .5 ? 'hut' : 'mud';
    if (u > .985) { S.put('neighbours', 'white', 'far-villa', villa, { ...at, s: 1 }); S.put('neighbours', 'mud', 'far-wall', wall, { ...at, s: 1 }); } else if (t > .72) S.put('neighbours', mat, 'far-high', high, at); else if (t > .4) S.put('neighbours', mat, 'far-long', plain(14, 9, 3.1), at); else S.put('neighbours', mat, 'far-low', plain(10, 10, 2.8), at);
  }
}
