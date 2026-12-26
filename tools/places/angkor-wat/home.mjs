// Angkor Wat: one family home in the temple grounds. No house plan is known here. Posts, flat stones, pots, the mound and the
// pond to the north-east come from excavation and laser survey; every size and position below is ours (see "assumed" in place.json).
import { Geo } from '../lib.mjs';

export const homeMaterials = {
  timber: { colour: '8f8878', surface: 'cedar', rough: .8 }, thatch: { colour: 'e2dcd2', surface: 'thatch', rough: .97 }, mat: { colour: 'efe9df', surface: 'bamboo', rough: .8 },
  clay: { colour: 'd9a088', surface: 'earth', rough: .85, bump: .4 }, pool: { colour: '3f5248', surface: 'polished', rough: .08 }, char: { colour: '3b332d', surface: 'earth', rough: .95 },
};
export const HOME = { mound: [-84, -60, -190, -169], high: 1, slope: 3, pond: [-51, -37, -163, -150], house: [-76, -68.5, -184.5, -179], floor: 1.9 };

export function home(S, z) {
  const [px0, px1, py0, py1] = HOME.pond, g = S.mesh('ground', 'ground'), top = z + HOME.high;

  // ---------- the ground, with a hollow for the pond ----------
  for (const [a, b, c, d] of [[-190, px0, -290, -140], [px1, 130, -290, -140], [px0, px1, -290, py0], [px0, px1, py1, -140]]) { g.box(a, b, c, d, z - .4, z); S.floor(a, b, c, d, z); }
  // The edge of the pond wanders a little; between it and the square hole in the ground lies flat ground.
  const cx = (px0 + px1) / 2, cy = (py0 + py1) / 2, hw = (px1 - px0) / 2, hh = (py1 - py0) / 2, turn = [...new Set([...Array.from({ length: 72 }, (_, i) => i / 72 * Math.PI * 2 - Math.PI), ...[[1, 1], [1, -1], [-1, 1], [-1, -1]].map(([a, b]) => Math.atan2(b * hh, a * hw))])].sort((a, b) => a - b), n = turn.length;
  const rim = a => { const c = Math.cos(a), s = Math.sin(a), k = 1 / Math.max(Math.abs(c) / hw, Math.abs(s) / hh); return [cx + c * k, cy + s * k]; }, shore = a => { const c = Math.cos(a), s = Math.sin(a), k = (Math.abs(c / hw) ** 3.2 + Math.abs(s / hh) ** 3.2) ** (-1 / 3.2) * (.91 + .03 * Math.sin(a * 3 + 1) + .02 * Math.sin(a * 7) + .012 * Math.sin(a * 13 + 2)); return [c * k, s * k]; }, ang = u => turn[Math.round(u * n) % n];
  g.sheet(n, 1, (u, v) => { const a = ang(u), [x, y] = rim(a), [p, q] = shore(a); return v < .5 ? [x, y, z] : [cx + p, cy + q, z]; }, true);
  S.mesh('pond', 'earth').sheet(n, 9, (u, v) => { const a = ang(u), [p, q] = shore(a), t = v * 4.2 / Math.hypot(p, q), drop = 1.75 * (3 * v * v - 2 * v * v * v) + .05 * Math.sin(a * 9 + v * 5) * Math.sin(v * Math.PI); return [cx + p * (1 - t), cy + q * (1 - t), z - drop]; }, true).box(px0 + 3, px1 - 3, py0 + 3, py1 - 3, z - 1.9, z - 1.72);
  S.mesh('pond', 'pool').quad([px0 + .8, py0 + .8, z - .75], [px1 - .8, py0 + .8, z - .75], [px1 - .8, py1 - .8, z - .75], [px0 + .8, py1 - .8, z - .75]); S.solid(px0 + .2, px1 - .2, py0 + .2, py1 - .2, z - 2, z + 1.2); S.nav.wet.push([px0, px1, py0, py1]);

  // ---------- the mound ----------
  const [a, b, c, d] = HOME.mound, s = HOME.slope, m = S.mesh('mound', 'earth'), L = b - a + 2 * s + 1, M = d - c + 2 * s + 1;
  m.sheet(Math.round(L / .5), Math.round(M / .5), (u, v) => { // top and slopes run into each other, and the ground is trodden uneven
    const x = a - s - .5 + u * L, y = c - s - .5 + v * M, k = Math.hypot(Math.max(a - x, 0, x - b), Math.max(c - y, 0, y - d)), w = Math.sin(x * 1.3 + 2) * Math.sin(y * 1.1) + .6 * Math.sin(x * 2.9) * Math.sin(y * 2.3 + 1), soft = (q, r) => q > r ? q : q < -r ? 0 : (q + r) ** 2 / (4 * r);
    return [x, y, top - soft(k - .25 + .22 * w, .6) * HOME.high / (s - .1) + .018 * w - (k > s + .2 ? .12 : 0)];
  });
  S.floor(a, b, c, d, top); S.ramp(a - s, a, c, d, 'x', z, top); S.ramp(b, b + s, c, d, 'x', top, z); S.ramp(a, b, c - s, c, 'y', z, top); S.ramp(a, b, d, d + s, 'y', top, z);

  // ---------- the house on posts ----------
  const [x0, x1, y0, y1] = HOME.house, f = top + HOME.floor, eave = f + 1.9, ridge = f + 4.3, my = (y0 + y1) / 2, t = S.mesh('house', 'timber');
  const post = (x, y, h) => { S.put('house', 'timber', 'post' + h.toFixed(1), () => new Geo().lathe([[.12, 0], [.11, h], [0, h]], 9), { x, y, z: top }); S.post(x, y, .16, top, top + h); };
  for (let i = 0; i <= 3; i++) {
    const x = x0 + (x1 - x0) * i / 3; for (const y of [y0, y1]) post(x, y, eave - top); post(x, my, HOME.floor);
    t.box(x - .07, x + .07, y0 - .3, y1 + .3, f - .3, f - .14);
    for (const y of [y0, y1]) t.bar([[x, y + (y === y0 ? -.55 : .55), eave - .25], [x, my, ridge - .1]], .06, 6);
  }
  for (const y of [y0, y1]) t.box(x0 - .5, x1 + .5, y - .07, y + .07, eave - .12, eave);
  t.bar([[x0 - .7, my, ridge - .08], [x1 + .7, my, ridge - .08]], .08, 7);
  for (let x = x0 - .3; x < x1 + .3; x += .16) t.box(x, x + .145, y0 - .35, y1 + .35, f - .14, f - .1); // floor of split bamboo
  S.solid(x0 - .3, x1 + .3, y0 - .3, y1 + .3, f - .3, f);
  const w = S.mesh('house', 'mat'), door = [x0 + 2.4, x0 + 3.5], hi = eave - .1;
  w.box(x0, x1, y0 - .03, y0 + .03, f, hi); w.box(x0, x0 + .06, y0, y1, f, hi); w.box(x1 - .06, x1, y0, y1, f, hi); w.box(x0, door[0], y1 - .03, y1 + .03, f, hi); w.box(door[1], x1, y1 - .03, y1 + .03, f, hi);
  for (const x of [x0 + .03, x1 - .03]) w.slab([[y0, hi], [y1, hi], [my, ridge - .3]], 'y', -x - .03, -x + .03);
  const r = S.mesh('house', 'thatch');
  for (const k of [-1, 1]) { const e = (k < 0 ? y0 : y1) + k * .9, p = (o, u) => [e + (my - e) * u, eave - .55 + (ridge - eave + .55) * u + o]; r.slab([p(0, 0), p(0, 1), p(.24, 1), p(.2, 0)], 'y', -x1 - .9, -x0 + .9); }
  r.bar([[x0 - .95, my, ridge + .14], [x1 + .95, my, ridge + .14]], .19, 8);
  const lx = (door[0] + door[1]) / 2, rung = i => [y1 + 1.5 - 1.2 * i / 7, top + (HOME.floor + .1) * i / 7];
  for (const k of [-.32, .32]) t.bar([[lx + k, ...rung(0)], [lx + k, ...rung(7)]], .05, 6);
  for (let i = 1; i < 7; i++) t.bar([[lx - .36, ...rung(i)], [lx + .36, ...rung(i)]], .035, 6);

  // ---------- the cooking place: three stones, a pot for rice and a pot for soup, and a water jar ----------
  const hx = -65.5, hy = -174.5, pot = k => () => new Geo().lathe([[0, 0], [.1, .01], [.17, .09], [.18, .15], [.13, .23], [.1, .26], [.14, .3], [.12, .3], [.08, .26]].map(q => q.map(v => v * k)), 18);
  for (let i = 0; i < 3; i++) { const q = i / 3 * Math.PI * 2 + .4; S.put('hearth', 'smooth', 'stone', () => new Geo().ball(0, 0, .06, .11, .09, .1, 9, 6), { x: hx + Math.cos(q) * .2, y: hy + Math.sin(q) * .2, z: top, rot: q }); }
  S.mesh('hearth', 'char').ball(hx, hy, top, .42, .38, .03, 16, 6);
  S.put('hearth', 'clay', 'pot', pot(1), { x: hx, y: hy, z: top + .13 }); S.put('hearth', 'clay', 'pot', pot(1), { x: hx + .1, y: hy + .85, z: top });
  S.put('hearth', 'clay', 'jar', pot(1.9), { x: hx + .5, y: hy - .9, z: top }); S.post(hx, hy, .4, top, top + .6);
}
