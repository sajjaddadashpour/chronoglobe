// The day the city was founded, about 1347 BCE: bare sand, the king on his chariot, a great offering before the mountain, men who
// measure, and far to the north a stela being cut in the cliff. Only the first date uses this file, so the shapes of the lived-in house stay as they are.
// What the texts name: the chariot of electrum, the offering and the courtiers (boundary stelae K, M and X). Where each thing stood is ours.
import { Geo, random } from '../lib.mjs';
import { dunes, ease, level, mix, noise, stones, tuft } from './sand.mjs';

const C = Math.cos(.6283), Q = Math.sin(.6283); // true east in plan axes is (C, Q), true north (-Q, C)
export const CAMP = [40, 16], TURN = .6283 - .18; // the chariot looks a little south of the notch in the cliffs
const c0 = Math.cos(TURN), s0 = Math.sin(TURN);
export const inCamp = (u, v) => [CAMP[0] + u * c0 - v * s0, CAMP[1] + u * s0 + v * c0]; // u: ahead of the king, v: to his left
export const STELA = { at: [-1500, 5230], z: 3.6 }; // the foot of the northern cliffs. Which spot there is ours
const face = 150 * Math.PI / 180; export const OUT = [Math.sin(face) * C - Math.cos(face) * Q, Math.sin(face) * Q + Math.cos(face) * C]; // the way the rock face looks
export const atStela = (u, d) => [STELA.at[0] - OUT[1] * u + OUT[0] * d, STELA.at[1] + OUT[0] * u + OUT[1] * d]; // u: along the rock, d: out from it

export const materials = of => ({
  electrum: { colour: 'e8cf8a', surface: 'cloth', rough: .34, metal: 1, bump: .15 }, gold: { colour: 'e3b45a', surface: 'cloth', rough: .4, metal: 1, bump: .2 }, leather: of('7c3a2a', 'cloth', { rough: .7, tile: .5 }), chariotwood: of('8a6a48', 'cedar', { rough: .6 }),
  tablewood: of('a5865f', 'trunk', { rough: .8 }), rock: of('cfb48c', 'limestone', { rough: .95, tile: 2.3, bump: 1.4 }), pebble: of('a8977c', 'limestone', { rough: .9, tile: 1.2 }), dry: { colour: 'b09c62', surface: 'cloth', rough: .95 }, scrub: { colour: '7d7f55', surface: 'cloth', rough: .95 },
  bread: of('c08a4c', 'plaster', { rough: .85, tile: .6 }), crust: of('99612f', 'plaster', { rough: .8, tile: .5 }), fig: { colour: '5a2f45', surface: 'cloth', rough: .5 }, date: { colour: '7a3f22', surface: 'cloth', rough: .45 }, grape: { colour: '3c2a55', surface: 'cloth', rough: .3 }, melon: { colour: '6f8f45', surface: 'cloth', rough: .45 },
  leek: { colour: '6f9a4a', surface: 'cloth', rough: .7 }, lotus: { colour: '6f8fc9', surface: 'cloth', rough: .7 }, pale: { colour: 'e6e0cc', surface: 'cloth', rough: .7 }, reedmat: of('b7a57c', 'cloth', { rough: .97, tile: .16, bump: 2.2 }), redpaint: { colour: '9a3a28', surface: 'limewash', rough: .85 }, chips: of('d3bd94', 'limestone', { rough: .92, tile: 1.4 }),
});

const rod = (g, ...a) => { let v = g.n.length, i = g.i.length; g.bar(...a); for (; v < g.n.length; v++) g.n[v] *= -1; for (; i < g.i.length; i += 3) [g.i[i + 1], g.i[i + 2]] = [g.i[i + 2], g.i[i + 1]]; return g; };
const arc = (f, n) => Array.from({ length: n + 1 }, (_, i) => f(i / n));

// The chariot, looking along +x. Its floor lies .60 m high; the axle is under the back edge, as in the chariots of that time.
export const FLOOR = .6;
function chariot(put) {
  const W = .51, half = .80, g = { wood: new Geo(), el: new Geo(), gold: new Geo(), hide: new Geo(), red: new Geo() }, wheel = (y, s) => {
    const cy = y * s, P = (a, r, d = 0) => [Math.cos(a) * r, cy + d, W + Math.sin(a) * r];
    for (const [r, t, m] of [[.485, .024, 'wood'], [.507, .017, 'hide']]) rod(g[m], arc(a => P(a * 6.2832, r), 48), t, 10);
    for (const k of [0, 1, 2, 3, 4, 5]) { const a = k * Math.PI / 3 + .3; rod(g.wood, arc(q => P(a, mix(.05, .47, q)), 6), [.021, .017, .0135, .013, .014, .017, .022], 10); rod(g.gold, [P(a, .37), P(a, .41)], .0165, 10); }
    rod(g.gold, [P(0, 0, -.17), P(0, 0, -.15), P(0, 0, -.06), P(0, 0, 0), P(0, 0, .06), P(0, 0, .15), P(0, 0, .17)], [.034, .042, .046, .066, .046, .042, .034], 16); rod(g.wood, [P(0, 0, .17 * s), P(0, 0, .22 * s)], [.022, .018], 10);
  };
  wheel(half, 1); wheel(half, -1);
  rod(g.wood, [[0, -.98, W], [0, 0, W + .012], [0, .98, W]], [.026, .034, .026], 12);
  // the frame of the floor, a D open at the back, with a floor of plaited hide
  const D = (t, k = 1) => { const a = (t - .5) * Math.PI; return [.02 + .50 * Math.cos(a) ** .55 * k, .50 * Math.sign(a) * Math.abs(Math.sin(a)) ** .8 * k]; };
  rod(g.wood, [...arc(t => [...D(t), FLOOR - .02], 36), [.02, -.5, FLOOR - .02]], .024, 10);
  g.hide.sheet(26, 10, (u, v) => { const [x, y] = D(u, 1), k = 1 - v; return [mix(.03, x, k), y * k, FLOOR - .012 + .004 * Math.sin(u * 90) * Math.sin(v * 40)]; }); g.hide.sheet(26, 4, (u, v) => { const [x, y] = D(1 - u, 1), k = 1 - v; return [mix(.03, x, k), y * k, FLOOR - .03]; });
  // the body: a low curved wall. Its hammered and inlaid skin, with the disc of the sun, lies over it (royal.py)
  const top = t => FLOOR + .30 + .46 * ease(.02, .30, t) * ease(.98, .70, t), body = (off, f) => (u, v) => { const t = f ? 1 - u : u, [x, y] = D(t), n = [Math.cos((t - .5) * Math.PI), Math.sin((t - .5) * Math.PI)]; return [x + n[0] * off, y + n[1] * off, mix(FLOOR - .01, top(t), v)]; };
  g.el.sheet(60, 6, body(.009, 0)); g.red.sheet(40, 5, body(-.004, 1));
  rod(g.gold, arc(t => { const [x, y] = D(t); return [x, y, top(t)]; }, 60), .017, 10);
  // the pole: under the floor, then up to the yoke
  const pole = arc(t => [mix(.02, 2.55, t), 0, mix(W + .03, 1.43, ease(.18, 1.02, t))], 24); rod(g.wood, pole, arc(t => .036 - .012 * t, 24), 12); for (const k of [6, 8, 23]) rod(g.gold, [pole[k], pole[k + 1]], .033, 12);
  rod(g.wood, arc(t => { const y = mix(-.86, .86, t); return [2.55 - .10 * Math.abs(y) ** 2, y, 1.46 + .05 * Math.cos(y * 4.4)]; }, 30), arc(t => .026 - .010 * Math.abs(t * 2 - 1) ** 3, 30), 12); for (const s of [-1, 1]) rod(g.gold, [[2.48, s * .86, 1.42], [2.46, s * .90, 1.44], [2.46, s * .93, 1.49]], [.02, .024, .008], 10);
  // a bow case and a quiver on the sides
  for (const s of [-1, 1]) g.hide.sheet(16, 14, (u, v) => { const a = u * 6.2832, w = .5 + .5 * Math.sin(v * Math.PI) ** .7, x = mix(-.12, .52, v), z = mix(FLOOR + .02, FLOOR + .72, v); return [x + Math.cos(a) * .075 * w, s * .555 + Math.sin(a) * .026 * w * 1.1, z - Math.cos(a) * .06 * w]; }, true), rod(g.gold, [[-.10, s * .555, FLOOR + .04], [-.13, s * .555, FLOOR + .01]], [.042, .03], 10);
  put('chariotwood', g.wood); put('electrum', g.el); put('gold', g.gold); put('leather', g.hide); put('redpaint', g.red);
}

// Reins from the king's hands, through the ring at each saddle, to the bits. hands is in the frame of the chariot; RINGS holds, for each horse,
// the left and right ring of the saddle and of the bit in the frame of that horse (stallions.py, fastenings()).
export const HORSES = [[2.33, .50], [2.33, -.50]];
const RINGS = [[[.225, .171, 1.363], [.225, -.152, 1.382], [1.026, .177, 1.427], [1.048, .069, 1.426]], [[.225, .171, 1.363], [.225, -.152, 1.382], [1.092, -.007, 1.456], [1.081, -.116, 1.455]]];
function reins(put, hands) {
  const g = new Geo(); for (const [i, [hx, hy]] of HORSES.entries()) for (const s of [0, 1]) { const from = hands[i], at = q => [hx + q[0], hy + q[1], q[2]], ring = at(RINGS[i][s]), bit = at(RINGS[i][s + 2]), out = s ? -1 : 1;
    rod(g, arc(t => t < .7 ? from.map((v, k) => mix(v, ring[k], t / .7) - (k === 2 ? .09 * Math.sin(t / .7 * Math.PI) : 0)) : ring.map((v, k) => { const q = (t - .7) / .3; return mix(v, bit[k], q) + (k === 1 ? out * .085 * Math.max(0, Math.sin(q * Math.PI)) ** .8 : k === 2 ? -.05 * Math.sin(q * Math.PI) : 0); }), 40), .0058, 6); }
  for (const h of hands) rod(g, arc(t => [h[0] - .02 - .05 * t, h[1] * (1 + .1 * t), h[2] - .02 - .30 * t + .03 * Math.sin(t * 6)], 14), .0058, 6); // the loose ends
  put('leather', g);
}

// ---------- what lies on the offering tables ----------
const table = (g, x, y, l, w, h) => { g.box(x - l / 2, x + l / 2, y - w / 2, y + w / 2, h - .045, h); g.box(x - l / 2 + .03, x + l / 2 - .03, y - w / 2 + .03, y + w / 2 - .03, h - .12, h - .045); for (const a of [-1, 1]) for (const b of [-1, 1]) g.box(x + a * (l / 2 - .07) - .03, x + a * (l / 2 - .07) + .03, y + b * (w / 2 - .07) - .03, y + b * (w / 2 - .07) + .03, 0, h - .045); };
const lathe = (prof, n = 20) => () => new Geo().sheet(n, prof.length - 1, (u, v) => { const [r, z] = prof[Math.round(v * (prof.length - 1))], a = u * 6.2832; return [Math.cos(a) * r, Math.sin(a) * r, z]; }, true);
const loaf = kind => () => new Geo().sheet(18, 8, (u, v) => { const a = u * 6.2832, b = v * Math.PI / 2, r = Math.cos(b), cut = 1 - .09 * Math.exp(-((Math.sin(a * (kind ? 1 : 2)) / .16) ** 2)) * Math.sin(b * 2); return kind === 2 ? [Math.cos(a) * r * .065, Math.sin(a) * r * .065, Math.sin(b) ** .8 * .22] : [Math.cos(a) * r * (kind ? .155 : .12) * (1 + .03 * Math.sin(a * 5)), Math.sin(a) * r * (kind ? .085 : .12) * (1 + .03 * Math.sin(a * 5)), Math.sin(b) * (kind ? .07 : .045) * cut]; }, true);
const fruit = (r, s = 1) => () => new Geo().sheet(10, 7, (u, v) => { const a = u * 6.2832, b = (v - .5) * Math.PI; return [Math.cos(a) * Math.cos(b) * r, Math.sin(a) * Math.cos(b) * r, r * s + Math.sin(b) * r * s]; }, true);
const AMPHORA = [[0, 0], [.03, .01], [.075, .10], [.125, .28], [.145, .46], [.135, .58], [.10, .68], [.058, .74], [.050, .84], [.062, .87], [.060, .895], [.02, .90], [0, .90]], BEER = [[0, 0], [.05, .005], [.095, .06], [.115, .16], [.105, .26], [.07, .33], [.062, .37], [.075, .40], [.066, .405], [.04, .385], [0, .38]], STAND = [[.20, 0], [.19, .03], [.07, .14], [.05, .5], [.06, .80], [.17, .90], [.19, .95], [.165, .95], [.12, .915], [0, .90]];

function lotus(S, x, y, z, turn, rnd) { // a bunch laid down: long stalks, blue flowers, a bud or two
  const n = 6; for (let i = 0; i < n; i++) S.put('offering', i % 3 === 2 ? 'leek' : 'lotus', i % 3 === 2 ? 'bud' : 'flower', i % 3 === 2 ? () => new Geo().sheet(8, 6, (u, v) => { const a = u * 6.2832, r = .019 * Math.sin(v * Math.PI) ** .7; return [v * .085, Math.cos(a) * r, Math.sin(a) * r]; }, true) : () => { const g = new Geo(); for (let k = 0; k < 15; k++) { const a = k * 2.4, o = .25 + .5 * (k % 3) / 2; for (const f of [1, -1]) g.sheet(2, 4, (u, v) => { const w = (u - .5) * .026 * Math.sin(Math.min(1, v * 1.25 + .1) * Math.PI) * f, r = .010 + .05 * v * o * 1.5; return [.015 + .085 * v * (1 - .25 * o), Math.cos(a) * r - Math.sin(a) * w, Math.sin(a) * r + Math.cos(a) * w]; }); } return g; }, { x: x + Math.cos(turn) * .30 - Math.sin(turn) * (i - 2.5) * .05, y: y + Math.sin(turn) * .30 + Math.cos(turn) * (i - 2.5) * .05, z: z + .03 + .02 * (i % 2), rot: turn + (i - 2.5) * .12 }), S.put('offering', 'leek', 'stalk', () => rod(new Geo(), [[-.55, 0, 0], [-.2, .01, .012], [.02, 0, .005]], .0055, 6), { x: x + Math.cos(turn) * .30 - Math.sin(turn) * (i - 2.5) * .05, y: y + Math.sin(turn) * .30 + Math.cos(turn) * (i - 2.5) * .05, z: z + .03 + .02 * (i % 2), rot: turn + (i - 2.5) * .12 });
}

function offering(S, at) {
  const rnd = random(1347), el = 'offering', T = [[11.2, -4.6], [11.2, -2.3], [11.2, 0], [11.2, 2.3], [11.2, 4.6]], h = .74, L = 1.0, B = 1.9;
  const mats = S.mesh(el, 'reedmat'); { const f = (u, v) => { const [x, y] = inCamp(mix(9.7, 13.2, u), mix(-6.4, 6.4, v)); return [x, y, at(x, y) + .022 + .006 * Math.sin(u * 50)]; }; mats.sheet(20, 60, f); }
  for (const [k, [u, v]] of T.entries()) {
    const [x, y] = inCamp(u, v), z = at(x, y), top = z + h, P = (a, b) => { const X = u + a, Y = v + b; return inCamp(X, Y); }; S.put(el, 'tablewood', 'table', () => { const g = new Geo(); table(g, 0, 0, L, B, h); return g; }, { x, y, z, rot: TURN }); S.solid(x - .95, x + .95, y - .95, y + .95, z, z + 1);
    const put = (mat, name, make, a, b, up = 0, rot = rnd() * 6.28, s = .92 + rnd() * .16) => { const [X, Y] = P(a, b); S.put(el, mat, name, make, { x: X, y: Y, z: top + up, rot, s }); };
    if (k === 0) { for (let i = 0; i < 60; i++) { const q = i % 3, layer = i > 40 ? 2 : i > 24 ? 1 : 0; put(rnd() > .4 ? 'bread' : 'crust', 'loaf' + q, loaf(q), (rnd() - .5) * (.74 - layer * .2), (rnd() - .5) * (1.6 - layer * .45), layer * .055, TURN + (rnd() - .5) * 2); } } // bread
    else if (k === 1) { // beer: jars in a rack, with bread under their mouths
      for (let i = 0; i < 4; i++) for (let j = 0; j < 2; j++) put('clay', 'beer', lathe(BEER), -.2 + j * .4, -.68 + i * .45); for (let i = 0; i < 9; i++) put('bread', 'loaf0', loaf(0), (rnd() - .5) * .12, -.78 + i * .19);
    } else if (k === 2) { // fruit in baskets, heaped
      for (const [i, [m, r]] of [['grape', .016], ['fig', .026], ['date', .015], ['melon', .085], ['fig', .026], ['grape', .016]].entries()) { const a = i % 2 ? .23 : -.23, b = -.62 + Math.floor(i / 2) * .62; put('basket', 'tray', lathe([[.0, .0], [.15, .0], [.20, .035], [.225, .085], [.23, .10], [.215, .10], [.20, .07], [.14, .03], [0, .025]], 28), a, b, 0, 0, 1); const n = m === 'melon' ? 4 : 130; for (let q = 0; q < n; q++) { const rr = .175 * Math.sqrt(rnd()) * (m === 'melon' ? .55 : 1), t = rnd() * 6.28, up = .035 + .13 * (1 - (rr / .2) ** 2) * rnd() ** .4; put(m, 'fruit' + r, fruit(r, m === 'date' ? 1.7 : m === 'melon' ? .85 : 1), a + Math.cos(t) * rr, b + Math.sin(t) * rr, m === 'melon' ? .03 : up); } }
    } else if (k === 3) { // vegetables and flowers: "every sort of fresh plant"
      for (let i = 0; i < 5; i++) { const [X, Y] = P(-.12, -.74 + i * .16); for (let q = 0; q < 7; q++) S.put(el, q % 2 ? 'leek' : 'pale', q % 2 ? 'leaf' : 'root', q % 2 ? () => { const g = new Geo(); for (let w = 0; w < 5; w++) for (const f of [1, -1]) g.sheet(2, 5, (u, v) => [.10 + .42 * v, (u - .5) * .022 * (1 - v * .7) * f + (w - 2) * .022 * v, .018 + .05 * v * (1 - v) + (w % 2) * .01]); return g; } : () => new Geo().sheet(10, 6, (u, v) => { const a = u * 6.2832, r = v < .15 ? .016 : .011 - .002 * v; return [-.22 + .36 * v, Math.cos(a) * r, .016 + Math.sin(a) * r]; }, true), { x: X + (rnd() - .5) * .02, y: Y + (rnd() - .5) * .10, z: top + .01 * Math.floor(q / 3), rot: TURN + (rnd() - .5) * .14 }); }
      for (let i = 0; i < 4; i++) { const [X, Y] = P(-.02, .16 + i * .19); lotus(S, X, Y, top, TURN + Math.PI + (rnd() - .5) * .3, rnd); }
    } else { for (let i = 0; i < 6; i++) put('basket', 'tray', lathe([[0, 0], [.15, 0], [.20, .035], [.225, .085], [.23, .10], [.215, .10], [.20, .07], [.14, .03], [0, .025]], 28), i % 2 ? .23 : -.23, -.62 + (i % 3) * .62, 0, 0, 1); for (let q = 0; q < 80; q++) { const i = q % 6; put(q % 5 ? 'crust' : 'bread', 'cake', loaf(0), (i % 2 ? .23 : -.23) + (rnd() - .5) * .2, -.62 + (i % 3) * .62 + (rnd() - .5) * .2, .035 + .03 * Math.floor(q / 20), rnd() * 6, .42); } }
  }
  for (let i = 0; i < 14; i++) { const [x, y] = inCamp(12.55 + .34 * (i % 2), -5.4 + i * .82), z = at(x, y); S.put(el, 'clay', 'amphora', lathe(AMPHORA, 24), { x, y, z: z - .03, rot: rnd() * 6 }); S.put(el, 'gold', 'neckband', lathe([[.056, .80], [.0625, .805], [.0625, .83], [.056, .835]]), { x, y, z: z - .03 }); } // wine
  for (const v of [-6.0, 6.0]) { const [x, y] = inCamp(9.9, v), z = at(x, y); S.put(el, 'gold', 'stand', lathe(STAND, 28), { x, y, z }); S.post(x, y, .22, z, z + 1); S.put(el, 'coal', 'coals', fruit(.10, .4), { x, y, z: z + .89 }); S.put(el, 'ember', 'embers', fruit(.05, .4), { x, y, z: z + .945 }); }
}

// ---------- cords and pegs: the corner of a house measured out on the sand ----------
function measuring(S, at) {
  const el = 'measuring', M = [[-13.05, -15.14], [12.96, -15.14], [12.96, 13.86], [-6.1, 13.86], [-6.1, 19.45], [-13.05, 19.45]], g = S.mesh(el, 'rope');
  M.forEach(([x, y], i) => { const [a, b] = M[(i + 1) % M.length], n = Math.round(Math.hypot(a - x, b - y) * 3); S.put(el, 'timber', 'peg', () => { const p = new Geo(); rod(p, [[0, 0, -.12], [.004, .002, .2], [.012, .004, .42], [.013, .004, .425]], [.024, .023, .026, .01], 9); return p; }, { x, y, z: at(x, y), rot: i }); if (i > 2) return; rod(g, arc(t => { const X = mix(x, a, t), Y = mix(y, b, t); return [X, Y, Math.max(at(X, Y) + .008, mix(at(x, y), at(a, b), t) + .30 - .20 * Math.sin(t * Math.PI) ** .8)]; }, n), .0045, 6); });
}

// ---------- the cliff with the stela ----------
export const STAGE = 1.06; // height of the masons' platform
export const PANEL = { wide: 2.6, high: 3.9, foot: 1.15, deep: .55 }; // the sunk panel in the rock. crew-founding.glb holds the carved face
function stela(S, land) {
  const el = 'stela', { z } = STELA, W = 110, top = 24; level(S, atStela(0, 14), z, 34, land, 90);
  const g = S.mesh(el, 'rock'), edge = u => Math.sqrt(Math.max(0, 1 - Math.min(1, Math.abs(u) / (W / 2)) ** 3)), P = PANEL;
  const cut = (u, h) => ease(P.wide / 2 + .62, P.wide / 2 + .5, Math.abs(u)) * ease(P.foot - .55, P.foot - .42, h) * ease(P.foot + P.high + 1.0, P.foot + P.high + .86, h + Math.max(0, Math.abs(u) - .4) * .25); // where the masons cut the rock back
  const wall = (u, h) => { const bed = Math.sin(h * 1.15 + 1.4 * noise(u * .05, h * .2, 2)), rough = 1.5 * noise(u * .11, h * .10, 1) + .75 * noise(u * .33, h * .42, 5) + .26 * noise(u * 1.1, h * 1.5, 7) + .09 * noise(u * 3.4, h * 4.2, 9), ledge = .55 * Math.max(0, bed) ** 3, crack = -1.1 * Math.exp(-(((u - 13 + 1.8 * noise(h * .3, 1, 1)) / .35) ** 2)) - .8 * Math.exp(-(((u + 17 + 2.2 * noise(h * .25, 3, 1)) / .4) ** 2)), n = ease(5.5, 2.6, Math.hypot(u / 1.1, (h - 3) / 1.6)), d = mix(rough + ledge + crack, .25 + .05 * noise(u * 2.2, h * 2.6, 4), n) - h * .16 - (u / 34) ** 2 * 5; return mix(d, -P.deep - h * .0 + .012 * noise(u * 9, h * 9, 3) , cut(u, h)); };
  const ups = [...arc(t => t * 7.2, 110), ...arc(t => 7.2 + (top - 7.2) * t, 46).slice(1)], across = [...arc(t => -W / 2 + (W / 2 - 4.2) * t, 90).slice(0, -1), ...arc(t => -4.2 + 8.4 * t, 150), ...arc(t => 4.2 + (W / 2 - 4.2) * t, 90).slice(1)];
  const pt = (u, h) => { const k = edge(u), H = h * k; const [x, y] = atStela(u, wall(u, H)); return [x, y, z - .5 + H]; };
  g.sheet(across.length - 1, ups.length - 1, (a, b) => pt(across[Math.round(a * (across.length - 1))], ups[Math.round(b * (ups.length - 1))]));
  g.sheet(110, 26, (a, b) => { const u = across[Math.round(a * 110) * 3] ?? W / 2, [x, y, h] = pt(u, top), q = b ** 1.4 * 330, X = x - OUT[0] * q, Y = y - OUT[1] * q; return [X, Y, b ? mix(h + 5 * (1 - Math.exp(-q / 14)) * edge(u) + 1.3 * noise(X * .08, Y * .08, 2) * Math.min(1, q / 5), land(X, Y) - 1, ease(60, 330, q)) : h]; });
  const F = (u, d) => [...atStela(u, d), z]; for (let u = -44; u <= 44; u += 1.6) { const [x, y] = atStela(u, wall(u, .9) - .55); S.post(x, y, .95, z - 1, z + 4); }
  // a ladder of palm trunks and a platform to stand on; chips below, and a pot of red paint
  const w = S.mesh(el, 'upright'), beam = (a, b, r = .045) => rod(w, arc(t => a.map((v, i) => mix(v, b[i], t) + (i === 2 ? 0 : .012 * Math.sin(t * 9 + v))), 8), r, 9), at3 = (u, d, h) => [...atStela(u, d), z + h];
  const up = STAGE, ds = [.42, 1.12], us = [-1.35, 1.35];
  for (const u of us) { for (const d of ds) beam(at3(u, d, -.3), at3(u, d, up + .16), .05); beam(at3(u, -.50, up - .075), at3(u, 1.32, up - .075), .042); } for (const d of ds) beam(at3(-1.6, d, up - .16), at3(1.6, d, up - .16), .045); beam(at3(-1.35, 1.12, .1), at3(1.35, 1.12, up - .15), .035);
  const pl = S.mesh(el, 'timber'); for (let i = 0; i < 8; i++) { const d = -.46 + i * .215, a = at3(-1.62 + .05 * (i % 3), d, 0), b = at3(1.62 - .06 * (i % 2), d, 0), c = at3(1.62 - .06 * (i % 2), d + .2, 0), e = at3(-1.62 + .05 * (i % 3), d + .2, 0); pl.prism([a, b, c, e].map(q => q.slice(0, 2)), z + up - .034, z + up); }
  for (const u of [1.72, 2.12]) beam(at3(u, 1.75, -.1), at3(u, .72, up + .75), .032); for (let i = 0; i < 6; i++) { const t = .12 + i * .15; beam(at3(1.69, mix(1.75, .72, t), mix(-.1, up + .75, t)), at3(2.15, mix(1.75, .72, t), mix(-.1, up + .75, t)), .019); }
  for (const u of us) for (const d of ds) { const [x, y] = atStela(u, d); S.post(x, y, .1, z - 1, z + 1.9); }
  stones(S, el, 'chips', 900, 9, r => { const u = (r() - .5) * 5.5, d = .2 + 3.6 * r() ** 1.8; return [...atStela(u, d), z + .015]; }, .075); stones(S, el, 'pebble', 700, 10, r => { const u = (r() - .5) * 80, d = 1.5 + 34 * r(); return [...atStela(u, d + Math.abs(u) * .1), z + .03]; }, .5);
  for (const [u, d, m] of [[.95, .30, 'redpaint'], [.70, .45, 'chips']]) { const [x, y] = atStela(u, d); S.put(el, 'clay', 'pot', lathe([[0, 0], [.05, 0], [.075, .04], [.08, .075], [.072, .075], [.06, .05], [0, .05]]), { x, y, z: z + STAGE }); S.put(el, m, 'paint' + m, () => new Geo().cap(arc(t => [Math.cos(t * 6.2832) * .068, Math.sin(t * 6.2832) * .068], 14).slice(0, 14), .06), { x, y, z: z + STAGE }); }
}

// Who stands where, as rows for `crews` in place.json: shape, x, y, z, turn. tests compare them.
export function company(at) {
  const r = q => q.map(v => typeof v === 'number' ? Math.round(v * 1000) / 1000 : v), camp = (name, u, v, tu, tv, up = 0) => { const [x, y] = inCamp(u, v), [a, b] = inCamp(tu, tv); return r([name, x, y, at(x, y) + up, Math.atan2(b - y, a - x)]); }, [cx, cy] = CAMP, cz = at(cx, cy);
  const plain = (name, x, y, tx, ty) => r([name, x, y, at(x, y), Math.atan2(ty - y, tx - x)]), rock = (name, u, d, tu, td, up) => { const [x, y] = atStela(u, d), [a, b] = atStela(tu, td); return r([name, x, y, STELA.z + up, Math.atan2(b - y, a - x)]); };
  return {
    royal: [r(['king', ...inCamp(.16, 0), cz + FLOOR, TURN]), ...HORSES.map(([u, v], i) => r([['stallion', 'second'][i], ...inCamp(u, v), cz, TURN])), r(['cab', cx, cy, cz, TURN])],
    camp: [camp('courtier', 3.9, 3.7, .3, 0), camp('courtier', 2.0, 4.6, .3, 0), camp('bowing', 5.4, 4.5, .3, 0), camp('bowing', .4, 4.3, .3, 0), camp('scribe', -1.5, 2.9, .3, .3),
      camp('longhorn', 13.6, -9.6, 8, -5.5), camp('longhorn', 16.0, -8.6, 10, -4), camp('shorthorn', 11.2, -11.4, 7, -6), camp('shorthorn', 17.2, -11.4, 11, -7), ...[[8.9, 7.9, 0], [9.5, 8.6, 2], [8.5, 8.8, 4], [9.9, 7.7, 5], [9.1, 9.4, 1]].map(([u, v, t]) => camp('goose', u, v, u + Math.cos(t), v + Math.sin(t))),
      plain('measurer', 11.55, 14.35, -6, 13.86), plain('measurer', -4.6, 14.3, 13, 13.86)],
    cliff: [rock('upper', 0, -PANEL.deep + .035, 0, 9, PANEL.foot + PANEL.high / 2), rock('lower', 0, -PANEL.deep + .035, 0, 9, PANEL.foot), rock('carver', -.12, .085, -.12, -3, STAGE), rock('scribe', -1.9, 2.5, -.6, 0, 0)],
  };
}

export function before(S, land, hands) {
  S.nav.reach = 8000; const rnd = random(5);
  const calm = (x, y) => { const d = Math.hypot(x - CAMP[0] - 5, y - CAMP[1] - 3); return ease(8, 24, d) * .8 + .2; }, H = (x, y) => (.10 + .13 * noise(x * .045, y * .045, 1) + .10 * noise(x * .11 + 4, y * .09, 2) + .02 * noise(x * .6, y * .5, 3)) * calm(x, y) * (.35 + .65 * ease(2, 16, Math.hypot(Math.max(0, Math.abs(x) - 13), Math.max(0, Math.abs(y) - 16))));
  const at = dunes(S, 90, (x, y) => Math.max(0, H(x, y))), O = CAMP[0], [cx, cy] = CAMP, cz = at(cx, cy);
  const put = (mat, g) => S.mesh('chariot', mat).add(g, { x: cx, y: cy, z: cz, rot: TURN }); chariot(put); reins(put, hands); S.solid(cx - 1.1, cx + 1.1, cy - 1.1, cy + 1.1, cz, cz + 1.4); for (const [u, v] of HORSES) for (const d of [-.6, 0, .6, 1]) S.post(...inCamp(u + d, v), .4, cz, cz + 1.8);
  offering(S, at); measuring(S, at); stela(S, land);
  for (const [who, u, v, tu, tv] of [['baker', 9.35, -3.5, 11.2, -3.5], ['gardener', 9.3, 1.2, 11.2, 1.2], ['gardener', 9.9, -7.6, 13.4, -9.4], ['baker', 13.9, 3.4, 11.4, 3.4]]) { const [x, y] = inCamp(u, v), [a, b] = inCamp(tu, tv); S.statue('bearers', 'person', who, { x, y, z: at(x, y), rot: Math.atan2(b - y, a - x) }, 24); S.post(x, y, .24, at(x, y), at(x, y) + 1.7); }
  S.rows = company(at);
  // pebbles and dry tufts. The plain is desert: only what grows after a rare rain
  stones(S, 'ground', 'pebble', 2600, 3, r => { const x = (r() - .5) * 170, y = (r() - .5) * 170; return noise(x * .07, y * .07, 8) < -.05 ? null : [x, y, at(x, y)]; }, .2);
  for (let i = 0; i < 260; i++) { const x = (rnd() - .5) * 172, y = (rnd() - .5) * 172, [dx, dy] = [x - cx, y - cy]; if (noise(x * .05 + 9, y * .05, 4) < .12 || Math.hypot(dx - 5, dy - 3) < 15 || (Math.abs(x) < 16 && y > -18 && y < 22)) continue; const k = i % 4; S.put('ground', k ? 'dry' : 'scrub', 'tuft' + k, tuft(k + 3), { x, y, z: at(x, y) - .02, rot: rnd() * 6.28, s: .7 + rnd() * .9 }); }
  return at;
}
