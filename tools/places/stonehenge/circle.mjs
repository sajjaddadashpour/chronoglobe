// Stonehenge: ditch and bank, the sarsens, the bluestones, and the ruin of today. Stone numbers are the ones archaeologists use.
import { Geo, random } from '../lib.mjs';
import { ease, soil } from './land.mjs';
import { bars, block, lintel, lying, noise, stone } from './shapes.mjs';

const RAD = Math.PI / 180;
export const AXIS = 49.9; // degrees east of north: midsummer sunrise one way, midwinter sunset the other
const A = [Math.sin(AXIS * RAD), Math.cos(AXIS * RAD)], P = [A[1], -A[0]]; // along the axis to the north-east; across it to the south-east
export const on = (a, p) => [A[0] * a + P[0] * p, A[1] * a + P[1] * p];
const polar = (az, r) => [Math.sin(az * RAD) * r, Math.cos(az * RAD) * r], away = az => -az * RAD; // turns a shape so that its +y points outwards
export const RING = 15.35, HIGH = 4.11, SPOT = n => AXIS + 6 + (n - 1) * 12;

// ---------- ditch and bank ----------
const gap = (x, y) => { const az = (Math.atan2(x, y) / RAD + 360) % 360, r = Math.hypot(x, y), d = (c, w) => { const e = Math.abs((az - c + 540) % 360 - 180) * RAD * r; return ease(w, w + 1.6, e); }; return Math.min(d(AXIS - 1, 5.35), d(176, 2.2)); };
const AGE = { before: [1.75, 1.45, .45], complete: [.85, .75, .25], after: [.32, .42, .12] }; // height of the bank, depth of the ditch, height of the outer bank
export const works = phase => (x, y, h) => { const r = Math.hypot(x, y), [b, d, c] = AGE[phase], q = gap(x, y), wob = .22 * noise(x / 4, y / 4, 1), bump = (m, w) => Math.max(0, 1 - ((r - m + wob) / w) ** 2); return r > 64 ? h : h + q * (b * bump(48.3, 3.1) ** .8 - d * bump(53.2, 2.7) ** .55 + c * bump(58, 1.8)) * (1 + .18 * noise(x / 6, y / 6, 7)); };
function earthwork(S, L, phase) {
  const g = new Geo(), n = 900, m = 34, white = phase === 'before', el = 'earthwork'; g.sheet(n, m, (u, v) => { const a = u * 360, r = 44.6 + v * 15.4, [x, y] = polar(a, r), e = Math.min(1, v * 9, (1 - v) * 9); return [x, y, L.at(x, y) + (white ? .22 : .035) * e - .09 * (1 - e) - (gap(x, y) < .1 ? .12 : 0) + (white ? .05 * noise(x * 1.1, y * 1.1, 3) * e : .02)]; }, true);
  if (white) S.mesh(el, 'chalk').add(g); else { // grass has grown over it; a lighter line of grass marks the bottom of the ditch
    const h = new Geo(); h.sheet(n, 4, (u, v) => { const a = u * 360, r = 52.5 + v * 1.4 + .25 * noise(u * 90, 0, 4), [x, y] = polar(a, r); return [x, y, L.at(x, y) + (phase === 'after' ? -.1 : .05 * noise(x * .6, y * .6, 9)) - (gap(x, y) < .9 ? .2 : 0)]; }, true); S.mesh(el, 'ditchgrass').add(h); }
}

// ---------- the Aubrey Holes and the dead ----------
export const HOLES = Array.from({ length: 56 }, (_, i) => polar(AXIS + 3.2 + i * 360 / 56, 43.4));
function aubrey(S, L, phase) {
  HOLES.forEach(([x, y], i) => { const z = L.at(x, y); S.put('aubrey', phase === 'before' ? 'chalk' : 'chalkworn', 'hole', () => new Geo().lathe([[.62, .015], [.5, .03], [.0001, .02]], 22), { x, y, z: z + (phase === 'before' ? .02 : -.004), rot: i, s: .9 + .2 * ((i * 7) % 5) / 5 }); });
  if (phase !== 'before') return;
  // bluestones once stood in these holes, or posts: the finds do not decide it
  const rnd = random(8); HOLES.forEach(([x, y], i) => { const z = L.at(x, y), k = i % 7; S.reading = 'stones'; S.put('early-ring', 'bluestone', 'early' + k, () => stone({ w: .95 + .1 * (k % 3), t: .62, h: 1.7 + .09 * k, seed: 60 + k, rough: .75, step: .19, taper: .78, round: .18 }), { x, y, z, rot: away(AXIS + 3.2 + i * 360 / 56) + (rnd() - .5) * .3 }); S.reading = 'posts'; S.put('early-ring', 'timber', 'earlypost', () => new Geo().sheet(14, 6, (u, v) => { const a = u * 6.283, r = .27 * (1 + .06 * Math.sin(a * 5)) * (1 - .08 * v); return [Math.cos(a) * r, Math.sin(a) * r, -.3 + 3.1 * v]; }, true).cap(Array.from({ length: 14 }, (_, q) => [Math.cos(q / 14 * 6.283) * .25, Math.sin(q / 14 * 6.283) * .25]), 2.79), { x, y, z, rot: rnd() * 6 }); S.reading = null; S.post(x, y, .4, z, z + 2.4); });
}
// A burial: burnt bone in a leather bag, set beside a hole.
function graves(S, L) { const bag = () => new Geo().sheet(18, 12, (u, v) => { const a = u * 6.283, r = .15 * Math.sin(Math.min(1, v * 1.15) * Math.PI) ** .6 * (1 + .07 * Math.sin(a * 7) * v) + (v > .86 ? .035 : 0); return [Math.cos(a) * r, Math.sin(a) * r, .26 * v]; }, true); for (const i of [3, 4, 9, 14, 22, 33, 41, 50]) { const [x, y] = HOLES[i], k = 1.05 / 43.4, X = x * (1 - k), Y = y * (1 - k); S.put('burials', 'chalk', 'pit', () => new Geo().lathe([[.42, .02], [.33, .07], [.30, .06], [.0001, .02]], 20), { x: X, y: Y, z: L.at(X, Y) }); S.put('burials', 'leather', 'bag', bag, { x: X, y: Y, z: L.at(X, Y) + .03, rot: i }); } }

// ---------- the sarsens ----------
const WIDTH = n => n === 11 ? 1.25 : 1.98 + .22 * ((n * 37) % 11) / 11;
const TRI = [ // a: along the axis, p: across it, out: degrees from the axis to which its back turns, h: up to the lintel, w, t: one upright, gap
  { no: [51, 52], a: 2.5, p: 7.1, out: 82, h: 5.15, w: 2.2, t: 1.2, gap: .33 }, { no: [53, 54], a: -3.3, p: 6.6, out: 118, h: 5.6, w: 2.3, t: 1.25, gap: .34 }, { no: [55, 56], a: -7.4, p: 0, out: 180, h: 6.7, w: 2.25, t: 1.25, gap: .86 }, { no: [57, 58], a: -3.3, p: -6.6, out: 242, h: 5.6, w: 2.3, t: 1.25, gap: .34 }, { no: [59, 60], a: 2.5, p: -7.1, out: 278, h: 5.15, w: 2.2, t: 1.2, gap: .33 }];
const NOW = { up: [1, 2, 3, 4, 5, 6, 7, 10, 11, 16, 21, 22, 23, 27, 28, 29, 30], over: [30, 1, 2, 4, 21, 29], tri: { 51: 1, 52: 1, 53: 1, 54: 1, 56: 1, 57: 1, 58: 1, 60: 1 }, caps: [0, 1, 3] }; // over: the lintel between stone n and the next
const local = (g, x, y, z, rot) => new Geo().add(g, { x, y, z, rot });

function sarsens(S, L, ruin) {
  const up = [...Array(30)].map((_, i) => i + 1), foot = (x, y) => L.at(x, y);
  for (const n of up) { if (ruin && !NOW.up.includes(n)) continue; const az = SPOT(n), [x, y] = polar(az, RING), w = WIDTH(n), h = n === 11 ? 3.3 : HIGH - foot(x, y), out = n >= 27 || n <= 3, half = 3.21 / 2; // the north-east side was dressed with most care
    S.mesh('ring', out ? 'sarsen' : 'sarsenwild').add(stone({ w, t: n === 11 ? .75 : 1.0 + .1 * ((n * 13) % 7) / 7, h, seed: n, rough: ruin ? .5 : out ? .16 : .34, step: .105, tenon: n === 11 ? 0 : [-w * .27, w * .27] }), { x, y, z: foot(x, y), rot: away(az) }); S.solid(...box(x, y, away(az), w, 1.1), foot(x, y) - 1, foot(x, y) + 4.1); wall(S, x, y, away(az), w, 1.0, foot(x, y)); }
  for (const n of up) { if (ruin ? !NOW.over.includes(n) : n === 11 || n === 10) { if (ruin) continue; } const az = SPOT(n) + 6, [x, y] = polar(az, RING); if (!ruin && (n === 10 || n === 11)) { S.mesh('lintels', 'sarsen').add(lintel({ l: 3.19, d: 1.0, h: .78, seed: 100 + n, R: RING }), { x, y, z: HIGH + .39, rot: away(az) }); continue; } S.mesh('lintels', 'sarsen').add(lintel({ l: 3.19, d: 1.0, h: .78, seed: 100 + n, R: RING }), { x, y, z: HIGH + .39, rot: away(az) }); }
  if (!ruin) { const [x, y] = polar(SPOT(11), RING); S.mesh('ring', 'timber').add(new Geo().box(-.55, .55, -.35, .35, 3.2, HIGH + .01), { x, y, z: 0, rot: away(SPOT(11)) }); }
  TRI.forEach((q, k) => { const [cx, cy] = on(q.a, q.p), rot = away(AXIS + q.out), el = k === 2 ? 'great' : 'trilithons', z0 = foot(cx, cy); for (const s of [-1, 1]) { const no = q.no[s < 0 ? 0 : 1]; if (ruin && !NOW.tri[no]) continue; const o = s * (q.gap + q.w) / 2, x = cx + Math.cos(rot) * o, y = cy + Math.sin(rot) * o; S.mesh(el, 'sarsen').add(stone({ w: q.w, t: q.t, h: q.h, seed: no, rough: ruin ? .42 : k === 2 ? .08 : .15, step: .10, taper: .86, thin: .8, tenon: 0, lean: ruin && no === 56 ? .03 : 0 }), { x, y, z: z0, rot }); S.mesh(el, 'sarsen').add(block(.44, .44, .3, .16, .08, p => p), { x, y, z: z0 + q.h + .05, rot }); wall(S, x, y, rot, q.w, q.t, z0); }
    if (!ruin || NOW.caps.includes(k)) S.mesh(el, 'sarsen').add(lintel({ l: q.w * 2 + q.gap + .1, d: q.t * .98, h: k === 2 ? .92 : .86, seed: 150 + k, flare: .045 }), { x: cx, y: cy, z: z0 + q.h + .44, rot }); });
}
const box = (x, y, rot, w, t) => { const c = Math.abs(Math.cos(rot)), s = Math.abs(Math.sin(rot)), a = (w * c + t * s) / 2 * .55, b = (w * s + t * c) / 2 * .55; return [x - a, x + a, y - b, y + b]; };
const wall = (S, x, y, rot, w, t, z) => { const o = Math.max(0, w / 2 - t / 2) , c = Math.cos(rot) * o, s = Math.sin(rot) * o; (S.nav.bars ||= []).push({ l: [x - c, y - s, x + c, y + s, t / 2 * .9], z: z - 1, h: z + 5 }); };

// ---------- the bluestones ----------
export const BLUE = (() => { const L = []; for (let k = 0; k < 25; k++) { const az = AXIS - 118 + k * 9.6; if (Math.abs(az - AXIS) < 4.5) continue; for (const [j, r] of [[0, 13.0], [1, 11.2]]) L.push({ az, r, k: (k * 5 + j * 3) % 9 }); } return L; })();
const blue = k => () => stone({ w: 1.05 + .06 * (k % 4), t: .68 + .04 * (k % 3), h: 1.75 + .07 * k, seed: 30 + k, rough: .62, step: .16, taper: .76, round: .16, top: .1 * (k % 3 - 1) });
function bluestones(S, L, ruin) {
  const put = (x, y, rot, k, s = 1) => { const z = L.at(x, y); S.put('bluestones', 'bluestone', 'blue' + k, blue(k), { x, y, z, rot, s }, null); S.post(x, y, .42 * s, z - 1, z + 1.8); };
  if (!ruin) return BLUE.forEach(({ az, r, k }) => put(...polar(az, r), away(az) + .1 * (k - 4) / 4, k));
  const rnd = random(5); for (let i = 0; i < 26; i++) { const az = AXIS - 128 + i * 9.4 + rnd() * 3; if (i % 9 === 4 || Math.abs(az - AXIS) < 4) continue; put(...polar(az, 11.7), away(az) + rnd() * .3, i % 9, .62 + .4 * rnd()); } for (const [a, p, s] of [[-1.6, 5.1, 1.1], [-3.4, 4.2, 1.15], [-4.9, 2.6, 1.2], [-4.9, -2.7, 1.15], [-3.3, -4.3, 1.1], [.6, 5.3, 1]]) { const [x, y] = on(a, p); put(x, y, away(Math.atan2(x, y) / RAD), Math.floor(rnd() * 9), s); }
}

// ---------- the stones that stand alone ----------
const alone = (S, L, el, mat, x, y, az, o) => { const z = L.at(x, y); S.mesh(el, mat).add(stone({ step: .16, ...o }), { x, y, z, rot: away(az) }); wall(S, x, y, away(az), o.w, o.t, z); };
const down = (S, L, el, mat, x, y, az, o) => { const z = L.at(x, y); S.mesh(el, mat).add(lying(o), { x, y, z: z + o.t * (o.up ?? .18), rot: away(az) }); wall(S, x, y, away(az), o.h, o.w, z); };
export const HEEL = on(77.4, 1.7);
function single(S, L, phase) {
  const ruin = phase === 'after';
  alone(S, L, 'heel', 'sarsenrough', ...HEEL, AXIS + 180, { w: 2.5, t: 2.1, h: 4.75, seed: 96, rough: 1, taper: .72, thin: .62, round: .5, lean: ruin ? .20 : .05 });
  if (phase === 'before') return;
  const st = { 91: on(16.5, 40), 92: on(-16.5, 40), 93: on(-16.5, -40), 94: on(16.5, -40) };
  for (const [n, h] of [[91, 2.7], [92, 2.4], [93, 1.3], [94, 2.4]]) { if (ruin && (n === 92 || n === 94)) continue; const [x, y] = st[n], az = Math.atan2(x, y) / RAD; ruin && n === 91 ? down(S, L, 'station', 'sarsenrough', x + 1.4, y + .6, az, { w: 1.2, t: .8, h: 2.7, seed: n, rough: .9 }) : alone(S, L, 'station', 'sarsenrough', x, y, az, { w: 1.25, t: .8, h, seed: n, rough: .8, taper: .72, round: .25 }); }
  if (ruin) { const [x, y] = on(39.5, 3.2); down(S, L, 'portal', 'sarsenrough', x, y, AXIS + 82, { w: 2.1, t: .8, h: 6.4, seed: 95, rough: .6, up: -.05 }); } else for (const [p, h, s] of [[3.3, 4.6, 95], [-3.3, 4.2, 97], [-7.0, 3.9, 98]]) alone(S, L, 'portal', 'sarsenwild', ...on(46.4, p), AXIS + 180, { w: 2.05, t: .95, h, seed: s, rough: .5, taper: .8, round: .2 });
  { const [x, y] = on(-4.5, 0); down(S, L, 'altar', 'altarstone', x, y, AXIS + 180, { w: 1.02, t: .5, h: 4.9, seed: 80, rough: .12, up: ruin ? -.15 : .42 }); }
  if (!ruin) return; // where the fallen ones lie: seen on plans, drawn here by eye
  for (const [a, p, az, w, t, h, el] of [[-5.9, 1.2, 62, 2.2, .95, 4.4, 'great'], [-3.1, 1.9, 58, 2.1, .9, 3.0, 'great'], [1.6, -5.0, 8, 2.1, .95, 2.6, 'trilithons'], [3.2, -4.6, 30, 2.0, .9, 2.4, 'trilithons'], [.6, -6.9, 80, 1.9, .9, 2.2, 'trilithons']]) { const [x, y] = on(a, p); down(S, L, el, 'sarsenwild', x, y, az, { w, t, h, seed: 200 + Math.round(a * 10), rough: .6 }); }
  for (const [n, o, d, h] of [[8, -2.0, 8, 3.4], [9, -.8, 80, 2.6], [12, -2.4, 4, 4.0], [14, -2.2, 9, 4.1], [15, -1.6, 60, 2.2], [19, -.6, 30, 2.3], [25, -2.1, 12, 3.8], [26, -.7, 70, 2.4]]) { const [x, y] = polar(SPOT(n), RING + o); down(S, L, 'ring', 'sarsenwild', x, y, SPOT(n) + 90 + d, { w: 1.9, t: .9, h, seed: n, rough: .65, up: .05 }); }
}
// ---------- where the stones were dressed: hammerstones, flakes, sledges and ropes, in the field to the north ----------
export const YARD = polar(352, 37);
function yard(S, L) {
  const [X, Y] = YARD, rnd = random(17), el = 'yard'; for (let i = 0; i < 260; i++) { const a = rnd() * 6.283, d = 9 * Math.sqrt(rnd()), x = X + Math.cos(a) * d, y = Y + Math.sin(a) * d * .7, big = i < 26; S.put(el, big ? 'sarsenrough' : 'sarsen', big ? 'maul' : 'chip', big ? () => new Geo().sheet(12, 8, (u, v) => { const b = u * 6.283, c = (v - .5) * Math.PI, k = .11 * (1 + .18 * noise(Math.cos(b) * 2, Math.sin(b) * 2, v * 4)); return [Math.cos(b) * Math.cos(c) * k, Math.sin(b) * Math.cos(c) * k, Math.sin(c) * k + .07]; }, true) : () => new Geo().sheet(7, 4, (u, v) => { const b = u * 6.283, c = (v - .5) * Math.PI; return [Math.cos(b) * Math.cos(c) * .06, Math.sin(b) * Math.cos(c) * .04, Math.sin(c) * .014 + .012]; }, true), { x, y, z: L.at(x, y), rot: rnd() * 6.283, s: big ? .6 + rnd() * 1.4 : .5 + rnd() * 1.2 }); }
  // one stone still on its sledge, half dressed
  const s = { x: X + 1, y: Y - 1.5, z: L.at(X + 1, Y - 1.5), rot: .5 }; S.mesh(el, 'timber').add(bars([...[-.75, .75].map(y => [[[-3.6, y, .16], [0, y, .15], [2.9, y, .16], [3.7, y, .5]], [.15, .16, .16, .1], 9]), ...[-2.4, -.8, .8, 2.4].map(x => [[[x, -1.0, .36], [x, 1.0, .36]], .09, 7])]), s); S.mesh(el, 'sarsenrough').add(lying({ w: 1.7, t: .9, h: 4.6, seed: 71, rough: .8 }), { ...s, z: s.z + .9 }); wall(S, s.x, s.y, s.rot, 7, 1.9, s.z);
  S.mesh(el, 'rope').add(bars([[Array.from({ length: 60 }, (_, i) => { const a = i * .42, r = .75 - i * .007; return [4.6 + Math.cos(a) * r, -1.8 + Math.sin(a) * r, .04 + .012 * (i % 15)]; }), .03, 6], ...[-1.6, 0, 1.6].map(x => [Array.from({ length: 21 }, (_, i) => { const a = i / 20 * Math.PI; return [x, -1.0 * Math.cos(a), .35 + 1.12 * Math.sin(a) ** .45]; }), .028, 6]), [Array.from({ length: 40 }, (_, i) => [3.6 + i * .16, .75 + .25 * Math.sin(i * .5), .06 + .4 * Math.exp(-i * .5)]), .03, 6]]), s);
}
// Trodden ground: the way in along the axis, inside the circle, round each stone; the ditch keeps longer, wetter grass.
function ground(S, phase) {
  const spots = [], ways = [], done = phase === 'complete', B = phase === 'before';
  if (B) { for (const [x, y] of HOLES) spots.push([x, y, 1.0, .8]); ways.push([[on(78, 0), on(50, 0), on(41, 6), on(26, 32)], 1.0, .6]); }
  else { ways.push([[on(150, 2), on(100, 3), on(66, 1.6), on(46, 0), on(17, 0), on(4, 0)], done ? 1.7 : .8, done ? .74 : .3]); for (let n = 1; n <= 30; n++) { const [x, y] = polar(SPOT(n), RING); if (done || NOW.up.includes(n)) spots.push([x, y, done ? 1.5 : 1.3, done ? .8 : .5]); } for (const q of TRI) spots.push([...on(q.a, q.p), 2.4, done ? .85 : .45]); }
  if (done) { spots.push([...on(0, 0), 5.5, .62], [...YARD, 7.5, .95], [YARD[0] + 5, YARD[1] - 3, 4, .8], [...on(67, -10), 3.2, .95], [...on(46.4, 0), 4.5, .75]); ways.push([[YARD, on(20, -22), on(17, -3)], 1.1, .7]); for (const { az, r } of BLUE) spots.push([...polar(az, r), .8, .6]); }
  S.nature = soil({ box: [-130, -130, 130, 130], spots, ways, damp: (x, y) => { const r = Math.hypot(x, y); return .20 + (B ? 0 : .22 * Math.max(0, 1 - ((r - 53.2) / 2.4) ** 2) * gap(x, y)); }, high: (x, y) => { const r = Math.hypot(x, y); return B && r > 44.8 && r < 60 && gap(x, y) > .1 ? 0 : (phase === 'after' ? .42 : .60) + .28 * Math.max(0, 1 - ((r - 53.2) / 2.6) ** 2) - .16 * ease(26, 14, r); } });
}
export function henge(S, L, phase) { ground(S, phase); earthwork(S, L, phase); aubrey(S, L, phase); if (phase === 'before') return void (graves(S, L), single(S, L, phase)); const ruin = phase === 'after'; sarsens(S, L, ruin); bluestones(S, L, ruin); single(S, L, phase); if (!ruin) yard(S, L); }
