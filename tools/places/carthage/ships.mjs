// The ships: war galleys, round merchant ships, small boats with a horse's head. No Punic galley survives above its lowest planks.
// Their sizes follow the ship sheds that held them and the Punic hull found off Marsala (about 35 m long, 4.8 m wide): place.json.
// x runs from stern to bow, y to the left, z up from the keel.
import { Geo } from '../lib.mjs';
import { clamp, ease, mix } from './land.mjs';
import { jar, noise, outward, pole, poles, twin } from './shapes.mjs';

// A hull as a smooth skin. t: 0 at the stern, 1 at the bow; v: 0 at the keel, 1 at the rail.
function form({ L, B, D, stern = 1, bow = 1, full = 2.6, flat = 1.7, rise = [1.5, .5] }) {
  const half = t => B / 2 * Math.max(0, 1 - Math.abs(2 * t - 1) ** full) ** .62 * (t < .5 ? stern : bow), keel = t => rise[0] * ease(.16, 0, t) ** 1.6 + rise[1] * ease(.93, 1, t) ** 2, rail = t => D + rise[0] * .75 * ease(.24, 0, t) ** 1.5 + rise[1] * .9 * ease(.82, 1, t) ** 1.6;
  const at = (t, v) => { const b = half(t), k = keel(t), s = rail(t), e = Math.abs(2 * t - 1) ** 3; return [mix(-L / 2, L / 2, t), b * (1 - (1 - v) ** mix(flat * 1.6, 1.25, e)) ** mix(.62, .95, e), mix(k, s, v ** mix(1.25, 1, e))]; };
  return { at, half, keel, rail, L };
}
const both = (g, nu, nv, f) => { for (const s of [-1, 1]) g.sheet(nu, nv, (u, v) => { const p = f(s > 0 ? 1 - u : u, v); return [p[0], s * p[1], p[2]]; }); return g; };
const wale = (H, v, r, n = 40, a = .01, b = .99) => [-1, 1].map(s => pole(Array.from({ length: n + 1 }, (_, i) => { const p = H.at(mix(a, b, i / n), v); return [p[0], s * (p[1] + r * .3), p[2]]; }), r, 6));

// ---------- the war galley: three rows of oars a side ----------
const G = { L: 35, B: 4.3, D: 2.55 }, H3 = form({ ...G, rise: [2.1, .7], full: 4.2 });
export const GALLEY = G;
export function galley(light = false) {
  const H = H3, M = { hull: new Geo(), paint: new Geo(), white: new Geo(), wood: new Geo(), bronze: new Geo(), dark: new Geo() }, nu = light ? 14 : 72, lead = .44;
  both(M.dark, nu, light ? 2 : 7, (u, v) => H.at(mix(0, 1, u), v * lead)); both(M.hull, nu, light ? 2 : 8, (u, v) => H.at(mix(0, 1, u), mix(lead, 1, v))); // lead and pitch below the water line, wood above
  // the box that carries the upper oars, standing out along both sides, with its painted band
  const out = t => .40 * ease(.13, .20, t) * ease(.91, .85, t), zb = t => H.rail(t) - .10, top = .62; const T = u => mix(.13, .91, u);
  both(M.paint, light ? 8 : 60, 1, (u, v) => { const t = T(u), p = H.at(t, 1); return [p[0], p[1] + out(t), zb(t) + v * top]; });
  for (const s of [-1, 1]) { M.wood.sheet(light ? 8 : 60, 1, (u, v) => { const t = T(s > 0 ? u : 1 - u), p = H.at(t, 1); return [p[0], s * (p[1] + out(t) * v), zb(t)]; }); M.wood.sheet(light ? 8 : 60, 1, (u, v) => { const t = T(s > 0 ? 1 - u : u), p = H.at(t, 1); return [p[0], s * mix(p[1] - .55, p[1] + out(t) + .05, v), zb(t) + top]; }); }
  M.paint = twin(M.paint);
  // the deck, and the raised ends
  M.wood.sheet(light ? 10 : 50, 2, (u, v) => { const t = mix(.02, .975, u), b = Math.max(.02, H.half(t) - .08); return [mix(-G.L / 2, G.L / 2, t), mix(-b, b, v), H.rail(t) - .16 + (t > .13 && t < .91 ? .62 : .0)]; });
  if (!light) {
    for (const [v, r] of [[.46, .055], [.70, .05], [.985, .07]]) for (const p of wale(H, v, r, 64)) M.wood.add(p);
    for (const s of [-1, 1]) for (const [w, r, m] of [[.0, .045, 'white'], [top, .05, 'white']]) M[m].add(pole(Array.from({ length: 61 }, (_, i) => { const t = T(i / 60), p = H.at(t, 1); return [p[0], s * (p[1] + out(t) + .01), zb(t) + w]; }), r, 5));
    // openings for the oars, in three rows, with their leather sleeves
    const n = 27; for (const s of [-1, 1]) for (let i = 0; i < n; i++) for (const [row, v, dt] of [[0, .60, 0], [1, .80, .011], [2, 0, .022]]) { const t = mix(.20, .845, i / (n - 1)) + dt - .011, p = H.at(t, row === 2 ? 1 : v), y = p[1] + (row === 2 ? out(t) : 0), z = row === 2 ? zb(t) + .30 : p[2], q = new Geo(); q.sheet(12, 2, (a, b) => { const A = -a * Math.PI * 2, r = [.115, .10, .001][Math.round(b * 2)]; return [Math.cos(A) * r, Math.sin(A) * r * .85, [.0, .05, -.02][Math.round(b * 2)]]; }, true); const m = new Geo(); for (let j = 0; j < q.p.length; j += 3) m.vert(p[0] + q.p[j], s * (y + q.p[j + 1]), z - q.p[j + 2], q.n[j], s * q.n[j + 1], -q.n[j + 2]); for (let j = 0; j < q.i.length; j += 3) s > 0 ? m.i.push(q.i[j], q.i[j + 1], q.i[j + 2]) : m.i.push(q.i[j], q.i[j + 2], q.i[j + 1]); M.dark.add(m); }
    // posts and a rail along the deck, a gangway plank, the crutches for the lowered mast
    for (const s of [-1, 1]) { for (let i = 0; i <= 22; i++) { const t = mix(.14, .90, i / 22), y = H.half(t) - .05; M.wood.add(pole([[mix(-G.L / 2, G.L / 2, t), s * y, H.rail(t) + .4], [mix(-G.L / 2, G.L / 2, t), s * y, H.rail(t) + .98]], .028, 5)); } M.wood.add(pole(Array.from({ length: 41 }, (_, i) => { const t = mix(.14, .90, i / 40); return [mix(-G.L / 2, G.L / 2, t), s * (H.half(t) - .05), H.rail(t) + .98]; }), .035, 6)); }
    M.wood.add(poles([[[[-6, 0, 3.55], [8.5, 0, 3.62]], [.13, .10], 10], [[[-6.6, .35, 3.52], [6, .35, 3.58]], [.07, .06], 8]]));
  }
  // the ram: a bronze beak with three fins, and the smaller beak above it
  const X = G.L / 2, ram = (g, x0, x1, z, h, w) => { for (const s of [-1, 1]) g.sheet(light ? 3 : 10, light ? 2 : 8, (u, v) => { const q = s > 0 ? 1 - u : u, x = mix(x0, x1, q), k = mix(1.25, .92, q ** .6), zz = z + (v - .5) * h * k, fin = .42 + .58 * Math.abs(Math.cos((v - .5) * Math.PI * 3)) ** 3; return [x, s * w * mix(1.5, fin, ease(.35, .8, q)) * mix(1, .72, q), zz]; }); g.sheet(light ? 1 : 4, light ? 2 : 8, (u, v) => { const zz = z + (v - .5) * h * .92, fin = .42 + .58 * Math.abs(Math.cos((v - .5) * Math.PI * 3)) ** 3; return [x1, (u * 2 - 1) * w * fin * .72, zz]; }); g.sheet(4, 1, (u, v) => { const q = v; return [mix(x0, x1, q), (.5 - u) * 2 * w * mix(1.5, .72, q), z + h * .5 * mix(1.25, .92, q ** .6)]; }); };
  ram(M.bronze, X - 1.5, X + 1.15, .62, .56, .17); ram(M.bronze, X - .7, X + .35, 1.75, .20, .10);
  M.wood.add(poles([[[[X - 3.2, 0, .02], [X - 1.4, 0, .30], [X - .6, 0, .60]], [.12, .15, .16], 8], [[[X - .9, 0, .7], [X - .28, 0, 1.6], [X - .02, 0, 2.6], [X + .10, 0, 3.6], [X - .22, 0, 4.35], [X - .62, 0, 4.62]], [.13, .14, .13, .12, .10, .05], light ? 5 : 9]]));
  // the stern: planks that sweep up and curl over like a fan, and the disc and crescent on a pole, as Punic coins and stones show it
  const X0 = -X, fan = []; for (let i = -2; i <= 2; i++) fan.push([Array.from({ length: 9 }, (_, j) => { const t = j / 8; return [X0 + .25 - 1.35 * Math.sin(t * 1.9) * (1 + .05 * i) + 1.5 * t ** 2.4, i * .075 * (1 + t * 2.4), 3.7 + 3.0 * Math.sin(t * 1.55) + i * .10 * t]; }), Array.from({ length: 9 }, (_, j) => mix(.11, .035, j / 8)), light ? 4 : 7]); M.wood.add(poles(fan));
  M.wood.add(poles([[Array.from({ length: 10 }, (_, i) => { const t = i / 9 * .3; return [mix(-X, X, t), 0, H.keel(t) - .02]; }), .11, 6], [[[X0 + 3.4, 0, 3.0], [X0 + 3.4, 0, 6.0]], .035, 6]]));
  if (!light) { const d = new Geo(); for (const s of [-1, 1]) d.sheet(20, 1, (u, v) => { const a = -u * 2 * Math.PI * s; return [X0 + 3.4 + Math.cos(a) * .16 * v, s * .02, 6.05 + .16 + Math.sin(a) * .16 * v]; }, true); d.add(pole(Array.from({ length: 13 }, (_, i) => { const a = Math.PI + i / 12 * Math.PI; return [X0 + 3.4 + Math.cos(a) * .27, 0, 6.42 + Math.sin(a) * .27 + .12]; }), Array.from({ length: 13 }, (_, i) => .012 + .028 * Math.sin(i / 12 * Math.PI)), 6)); M.bronze.add(d);
    // steering oars, a helmsman's seat, the painted eye
    for (const s of [-1, 1]) { M.wood.add(pole([[X0 + 5.4, s * 1.75, 4.5], [X0 + 3.2, s * 2.0, 1.6]], .06, 7)); const b = new Geo(); b.sheet(1, 6, (u, v) => { const w = .22 * Math.sin(Math.min(1, .25 + v) * Math.PI * .62); return [X0 + 3.25 - 1.3 * v + (u - .5) * 2 * w, s * 2.02, 1.7 - 1.7 * v]; }); M.wood.add(twin(b)); }
    for (const s of [-1, 1]) eye(M, H, s, .945, .80, .24); }
  return M;
}
function eye(M, H, s, t, v, r) { // an eye on the bow, white with a dark ring
  const c = H.at(t, v), a = H.at(t + .012, v), b = H.at(t, v + .1), U = [a[0] - c[0], a[1] - c[1], a[2] - c[2]], V = [b[0] - c[0], b[1] - c[1], b[2] - c[2]], n = q => { const l = Math.hypot(...q); return q.map(w => w / l); }, u = n(U), w = n(V), N = n([u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]).map(q => q * (u[0] * w[2] - u[2] * w[0] > 0 ? -1 : 1));
  const disc = (g, rx, rz, o, dx = 0) => g.sheet(18, 1, (p, q) => { const A = p * 2 * Math.PI * (s > 0 ? 1 : -1), x = Math.cos(A) * rx * q + dx, z = Math.sin(A) * rz * q * (1 - .35 * Math.abs(Math.cos(A)) ** 3), P = [0, 1, 2].map(k => c[k] + u[k] * x + w[k] * z + N[k] * o); return [P[0], s * P[1], P[2]]; }, true);
  disc(M.dark, r * 1.25, r * .82, .03); disc(M.white, r * 1.08, r * .66, .045); disc(M.paint, r * .50, r * .50, .058); disc(M.dark, r * .27, r * .27, .068);
}

// A galley on the stocks: keel, ribs, and as many planks as are done. Letters on the ribs told the builders which piece goes where.
export function frame(done = .4) {
  const H = H3, M = { wood: new Geo(), hull: new Geo() }; const n = 34;
  M.wood.add(pole(Array.from({ length: 24 }, (_, i) => { const t = i / 23; return [mix(-G.L / 2, G.L / 2, t), 0, H.keel(t) - .05]; }), .13, 7)); const X = G.L / 2; M.wood.add(poles([[[[X - .5, 0, .6], [X - .05, 0, 2.6], [X - .05, 0, 3.8]], .11, 7], [[[-X + .3, 0, 2.2], [-X - .4, 0, 3.6], [-X - .2, 0, 5.0]], [.12, .10, .06], 7]]));
  for (let i = 0; i < n; i++) { const t = mix(.06, .95, i / (n - 1)), hi = .94 + .06 * noise(i, 3, 1); for (const s of [-1, 1]) M.wood.add(pole(Array.from({ length: 9 }, (_, j) => { const p = H.at(t, hi * j / 8); return [p[0], s * Math.max(0, p[1] - .06), p[2] + .05]; }), .055, 5)); }
  for (const s of [-1, 1]) M.hull.sheet(60, 6, (u, v) => { const t = s > 0 ? 1 - u : u, p = H.at(mix(.005, .995, t), v * done * (1 + .03 * Math.sin(t * 40))); return [p[0], s * p[1], p[2]]; }); outward(M.hull.add(new Geo())); outward(M.hull); { const a = new Geo(); for (const s of [-1, 1]) a.sheet(60, 6, (u, v) => { const t = s > 0 ? u : 1 - u, p = H.at(mix(.005, .995, t), v * done * (1 + .03 * Math.sin(t * 40))); return [p[0], s * Math.max(0, p[1] - .05), p[2] + .02]; }); M.hull.add(a); }
  for (const p of wale(H, .5, .05, 40)) M.wood.add(p); for (const s of [-1, 1]) for (let i = 0; i < 9; i++) { const t = .1 + i * .1, p = H.at(t, .8); M.wood.add(pole([[p[0], s * (p[1] + 1.5), -.3], [p[0], s * p[1], p[2]]], .05, 5)); } // props
  return M;
}

// ---------- the round merchant ship ----------
const C = { L: 21, B: 6.6, D: 3.3 }, HC = form({ ...C, full: 2.5, rise: [2.0, 1.3], flat: 2 });
export function trader(light = false, furled = true) {
  const H = HC, M = { hull: new Geo(), dark: new Geo(), wood: new Geo(), sail: new Geo(), paint: new Geo(), white: new Geo(), rope: new Geo(), clay: new Geo() }, nu = light ? 12 : 48, X = C.L / 2;
  both(M.dark, nu, light ? 2 : 5, (u, v) => H.at(u, v * .42)); both(M.hull, nu, light ? 2 : 7, (u, v) => H.at(u, mix(.42, 1, v))); for (const s of [-1, 1]) M.wood.sheet(nu, 1, (u, v) => { const t = s > 0 ? 1 - u : u, p = H.at(t, 1); return [p[0], s * Math.max(0, p[1] - .12), p[2] - .75 * v]; });
  M.wood.sheet(light ? 8 : 30, 2, (u, v) => { const t = mix(.02, .98, u), b = Math.max(.02, H.half(t) - .1); return [mix(-X, X, t), mix(-b, b, v), H.rail(t) - .75]; });
  M.wood.add(poles([[[[X - .3, 0, 1.4], [X + .1, 0, 3.2], [X + .5, 0, 4.9], [X + .25, 0, 5.7]], [.13, .13, .11, .07], light ? 5 : 8], [[[-X + .3, 0, 2.2], [-X - .1, 0, 3.8], [-X - .3, 0, 5.4], [-X + .35, 0, 6.5], [-X + 1.1, 0, 6.6], [-X + 1.45, 0, 6.15]], [.14, .15, .14, .12, .11, .05], light ? 5 : 9], [[[.8, 0, 1], [.8, 0, 13.6]], [.19, .10], light ? 5 : 10]]));
  const yard = 11.6; M.wood.add(pole([[.62, -6.2, yard - .25], [.62, 0, yard], [.62, 6.2, yard - .25]], [.05, .11, .05], light ? 4 : 8));
  if (furled) M.sail.add(pole(Array.from({ length: light ? 5 : 25 }, (_, i, a) => { const u = i / (light ? 4 : 24); return [.70, mix(-5.8, 5.8, u), yard - .32 - .18 * Math.abs(Math.sin(u * Math.PI * 6))]; }), Array.from({ length: light ? 5 : 25 }, (_, i) => light ? .22 : .17 + .09 * Math.abs(Math.sin(i / 24 * Math.PI * 6))), light ? 5 : 9));
  else for (const s of [0, 1]) M.sail.sheet(light ? 4 : 20, light ? 4 : 14, (u, v) => { const q = s ? u : 1 - u; return [.75 + 1.7 * Math.sin(q * Math.PI) ** .7 * Math.sin((.12 + v * .88) * Math.PI * .92) + s * -.02, mix(-5.7, 5.7, q) * (1 - .06 * v), yard - .2 - v * 7.6]; });
  if (!light) {
    for (const [v, r] of [[.62, .08], [.80, .075], [.985, .09]]) for (const p of wale(H, v, r, 40)) M.wood.add(p); both(M.paint, 48, 1, (u, v) => { const p = H.at(mix(.04, .96, u), mix(.885, .965, v)); return [p[0], p[1] + .025, p[2]]; });
    for (const [a, b] of [[[.8, 0, 13.3], [X + .1, 0, 5.2]], [[.8, 0, 13.3], [-X + .4, 0, 5.5]], ...[-1, 1].flatMap(s => [-1.6, 0, 1.6].map(d => [[.8, 0, 12.9], [.8 + d, s * 3.0, 3.4]]))]) M.rope.add(pole([a, b.map((v, i) => (v + a[i]) / 2 - (i === 2 ? .12 : 0)), b], .018, 4)); for (const s of [-1, 1]) M.rope.add(pole([[.62, s * 6.1, yard - .25], [-1.6, s * 4.4, 7], [-4.4, s * 2.8, 3.9]], .015, 4));
    for (const s of [-1, 1]) { M.wood.add(pole([[-X + 4.0, s * 2.1, 5.0], [-X + 1.9, s * 2.5, .9]], .075, 7)); for (const o of [0, 1]) { const b = new Geo().sheet(1, 5, (u, v) => [-X + 1.95 - .8 * v + (o ? 1 - u : u) * .75 - .37, s * 2.52 + .02 * o, 1.7 - 2.2 * v]); M.wood.add(o ? outward(b) : b); } eye(M, H, s, .90, .82, .27); }
    M.wood.box(-X + 2.0, -X + 5.0, -1.4, 1.4, 2.7, 4.5); M.wood.box(-X + 1.8, -X + 5.2, -1.55, 1.55, 4.5, 4.6); M.dark.box(1.8, 4.6, -1.3, 1.3, 2.4, 2.66); const j = jar(0); for (let a = 0; a < 6; a++) for (let b = 0; b < 5; b++) M.clay.add(j, { x: -4.2 + a * .42, y: -.85 + b * .42, z: 2.52, rot: a * 2 + b }); }
  return M;
}

// ---------- a small boat with a horse's head at the bow ----------
const B = { L: 7.2, B: 1.9, D: .82 }, HB = form({ ...B, full: 2.3, rise: [.55, .6] });
export function skiff(light = false) {
  const H = HB, M = { hull: new Geo(), wood: new Geo(), paint: new Geo(), white: new Geo(), dark: new Geo() }, nu = light ? 10 : 34, X = B.L / 2; both(M.hull, nu, light ? 3 : 8, (u, v) => H.at(u, v)); for (const s of [-1, 1]) M.wood.sheet(nu, light ? 2 : 6, (u, v) => { const t = s > 0 ? u : 1 - u, p = H.at(t, v); return [p[0] * .985, s * Math.max(0, p[1] - .035), p[2] + .05 * (1 - v)]; });
  if (light) { M.wood.add(poles([[[[X - .1, 0, .8], [X + .1, 0, 1.9], [X + .45, 0, 2.05]], .09, 5]])); return M; }
  for (const p of wale(H, .985, .04, 30)) M.wood.add(p); both(M.paint, 30, 1, (u, v) => { const p = H.at(mix(.05, .95, u), mix(.80, .93, v)); return [p[0], p[1] + .012, p[2]]; });
  for (const x of [-2.1, -.8, .5, 1.8]) { const t = x / B.L + .5, y = H.half(t) - .06; M.wood.box(x - .11, x + .11, -y, y, .52, .56); }
  // the head: neck, cheek, muzzle, ears, mane
  M.wood.add(poles([[[[X - .45, 0, .75], [X - .05, 0, 1.15], [X + .08, 0, 1.62], [X + .02, 0, 1.98]], [.12, .15, .13, .10], 10], [[[X - .02, 0, 2.02], [X + .22, 0, 1.96], [X + .45, 0, 1.78], [X + .52, 0, 1.70]], [.115, .115, .075, .062], 10], ...[-1, 1].map(s => [[[X - .02, s * .05, 2.08], [X - .06, s * .065, 2.26]], [.035, .008], 6]), [[[-X + .15, 0, .9], [-X - .15, 0, 1.4], [-X + .02, 0, 1.75], [-X + .22, 0, 1.72]], [.08, .07, .055, .03], 8]]));
  const mane = []; for (let i = 0; i < 9; i++) { const t = i / 8; mane.push([[[X - .16 + .08 * Math.sin(t * 2), 0, 2.10 - t * .95], [X - .30 + .08 * Math.sin(t * 2), 0, 2.02 - t * .95]], [.035, .016], 5]); } M.paint.add(poles(mane)); for (const s of [-1, 1]) { M.white.ball(X + .16, s * .098, 2.0, .035, .02, .026, 8, 5); M.dark.ball(X + .165, s * .112, 2.0, .015, .012, .016, 6, 4); }
  M.wood.add(poles([-1, 1].map(s => [[[-1.9, s * .38, .60], [1.7, s * .46, .66]], [.026, .02], 6]))); return M;
}
// A raft of logs, for work on the water. A single oar, 4.4 m.
export const oar = () => { const g = pole([[-2.2, 0, 0], [1.4, 0, 0]], .032, 6); g.sheet(2, 4, (u, v) => [1.35 + v * .85, (u - .5) * .17 * Math.sin(Math.min(1, .3 + v) * 2), .012]); g.sheet(2, 4, (u, v) => [1.35 + (1 - v) * .85, (u - .5) * .17 * Math.sin(Math.min(1, 1.3 - v) * 2), -.012]); return g; };

// Put a ship: every material is a shape of its own, near and far.
const kinds = { galley: [galley, 90], trader: [trader, 80], sailing: [l => trader(l, false), 80], skiff: [skiff, 45] }, made = new Map();
const get = (k, light) => { const q = k + light; if (!made.has(q)) made.set(q, kinds[k][0](light)); return made.get(q); };
const MAT = { hull: 'hull', dark: 'pitch', wood: 'hullwood', paint: 'redpaint', white: 'whitepaint', bronze: 'bronze', sail: 'sail', rope: 'rope', clay: 'jarclay' };
export function moor(S, el, kind, x, y, z, rot, s = 1) { const M = get(kind, false), F = get(kind, true); for (const [k, g] of Object.entries(M)) if (g.i.length) S.put(el, MAT[k], kind + k, () => g, { x, y, z, rot, s }, F[k]?.i.length ? () => F[k] : () => new Geo().tri([0, 0, 1], [.01, 0, 1], [0, .01, 1]), kinds[kind][1]); }
export function stocks(S, el, x, y, z, rot, done) { const M = frame(done), k = 'frame' + Math.round(done * 100); for (const [q, m] of [['wood', 'newwood'], ['hull', 'newplank']]) S.put(el, m, k + q, () => M[q], { x, y, z, rot }); }
export { clamp };
