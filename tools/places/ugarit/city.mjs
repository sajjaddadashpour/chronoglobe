// The town round the temple, in kind and not wall by wall. The edge of the hill, the palace and the way the walls run in
// each quarter are measured from the plan (city.json). Blocks, houses, yards and storeys are laid out by rules with the
// sizes that Gilibert (2021) gives: winding lanes 1.5 to 3 m wide, houses of about 50 to 140 square metres on the
// ground floor round small courts, flat roofs, many with an upper floor.
import { Geo, random } from '../lib.mjs';
import { inPoly } from '../../../public/places/walk.mjs';

const lerp = (a, b, t) => a + (b - a) * t;
const area = p => p.reduce((s, a, i) => { const b = p[(i + 1) % p.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0) / 2;
const mid = p => [p.reduce((s, a) => s + a[0], 0) / p.length, p.reduce((s, a) => s + a[1], 0) / p.length];
// The part of a convex shape (counter-clockwise) where n . q <= d.
const clip = (p, n, d) => { const o = []; p.forEach((a, i) => { const b = p[(i + 1) % p.length], u = a[0] * n[0] + a[1] * n[1] - d, v = b[0] * n[0] + b[1] * n[1] - d; if (u <= 0) o.push(a); if (u * v < 0) { const t = u / (u - v); o.push([lerp(a[0], b[0], t), lerp(a[1], b[1], t)]); } }); return o.filter((a, i) => { const b = o[(i + 1) % o.length]; return Math.hypot(a[0] - b[0], a[1] - b[1]) > .05; }); };
const shrink = (p, by) => { let q = p; for (let i = 0; i < p.length && q.length > 2; i++) { const a = p[i], b = p[(i + 1) % p.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = [(b[1] - a[1]) / l, -(b[0] - a[0]) / l]; q = clip(q, n, n[0] * a[0] + n[1] * a[1] - by); } return q; };
// The same shape with every side moved in, corner for corner.
const inset = (p, by) => p.map((b, i) => { const a = p[(i + p.length - 1) % p.length], c = p[(i + 1) % p.length], u = [b[0] - a[0], b[1] - a[1]], v = [c[0] - b[0], c[1] - b[1]], lu = Math.hypot(...u), lv = Math.hypot(...v), n = [-u[1] / lu, u[0] / lu], m = [-v[1] / lv, v[0] / lv], k = Math.max(.35, 1 + n[0] * m[0] + n[1] * m[1]); return [b[0] + (n[0] + m[0]) / k * by, b[1] + (n[1] + m[1]) / k * by]; });
// Is what is left inside still the same shape? A room too thin for its walls is drawn as a solid block.
const fits = (p, q) => p.every((a, i) => { const j = (i + 1) % p.length; return (p[j][0] - a[0]) * (q[j][0] - q[i][0]) + (p[j][1] - a[1]) * (q[j][1] - q[i][1]) > .02; });
const split = (p, dir, rnd, max) => { // cut across the longer side until the pieces are small enough
  if (area(p) <= max * (.75 + .5 * rnd())) return [p]; const s = [dir, dir + Math.PI / 2].map(a => { const u = [Math.cos(a), Math.sin(a)], q = p.map(v => v[0] * u[0] + v[1] * u[1]); return { u, a: Math.min(...q), b: Math.max(...q) }; }).sort((a, b) => b.b - b.a - (a.b - a.a))[0], d = lerp(s.a, s.b, .4 + .2 * rnd());
  return [clip(p, s.u, d), clip(p, s.u.map(v => -v), -d)].filter(q => q.length > 2 && area(q) > 4).flatMap(q => split(q, dir, rnd, max)); };

export function layout(city, seed) { // blocks of houses: the same in every phase
  const rnd = random(seed), E = city.edge, turn = (x, y) => { let s = 0, c = 0; for (const [a, b, t, k] of city.turn) { const d = (a - x) ** 2 + (b - y) ** 2; if (d < 2500) { const w = k / (d + 60); s += Math.sin(t * 4) * w; c += Math.cos(t * 4) * w; } } return s || c ? Math.atan2(s, c) / 4 : .3; };
  const D = 26, seeds = []; for (let j = -18; j < 6; j++) for (let i = -16; i < 9; i++) { const x = (i + .5 * (j & 1) + (rnd() - .5) * .62) * D, y = (j + (rnd() - .5) * .62) * D; seeds.push([x, y]); }
  const blocks = []; for (const s of seeds) {
    if (!inPoly(E, ...s)) continue; let p = [[-60, -60], [60, -60], [60, 60], [-60, 60]].map(q => [q[0] + s[0], q[1] + s[1]]);
    for (const q of seeds) { const dx = q[0] - s[0], dy = q[1] - s[1], l = Math.hypot(dx, dy); if (!l || l > 100) continue; const n = [dx / l, dy / l]; p = clip(p, n, n[0] * (s[0] + q[0]) / 2 + n[1] * (s[1] + q[1]) / 2 - (.85 + .5 * ((Math.abs(Math.round(dx * 7 + dy * 3)) % 10) / 10))); }
    if (p.length < 3 || area(p) < 60 || p.some(q => !inPoly(E, ...q))) continue; const t = turn(...s); blocks.push({ p, t, at: s });
  } return blocks;
}

export function town(S, { city, at, el = 'houses', free, near, done, plants, rnd }) {
  const ruin = S.state(el) === 'ruin', box = (q, [a, b, c, d]) => { const xs = q.map(v => v[0]), ys = q.map(v => v[1]); return Math.max(...xs) > a && Math.min(...xs) < b && Math.max(...ys) > c && Math.min(...ys) < d && shrink2(q, a, b, c, d); };
  const shrink2 = (q, a, b, c, d) => { let p = q; for (const [n, k] of [[[1, 0], b], [[-1, 0], -a], [[0, 1], d], [[0, -1], -c]]) { p = clip(p, n, k); if (p.length < 3) return false; } return area(p) > .3; };
  const tones = ['wallsand', 'wallclay', 'wallpale', 'wallstone'], wall = (p, z0, top, floor, roof, mat, thick = .42) => { // a room or yard: walls outside, their crest, and inside down to the roof or the ground
    const g = S.mesh(el, mat), q = inset(p, thick); if (!fits(p, q)) { p.forEach((a, i) => { const b = p[(i + 1) % p.length]; g.quad([...a, z0], [...b, z0], [...b, floor], [...a, floor]); }); g.cap(p, floor); return null; } p.forEach((a, i) => { const b = p[(i + 1) % p.length], c = q[(i + 1) % p.length], d = q[i]; g.quad([...a, z0], [...b, z0], [...b, top], [...a, top]); g.quad([...a, top], [...b, top], [...c, top], [...d, top]); g.quad([...c, floor], [...d, floor], [...d, top], [...c, top]); }); S.mesh(el, roof ? 'roof' : 'court').cap(q, floor); return q; };
  const reedRoof = () => { const g = new Geo(), f = (x, y) => [x, y, 2.16 + .05 * Math.sin(x * 3) + .04 * Math.sin(y * 3 + 1)]; g.sheet(8, 6, (u, v) => f(lerp(-1.6, 1.6, u), lerp(-1.3, 1.3, v))); return g.sheet(8, 6, (u, v) => f(lerp(1.6, -1.6, u), lerp(-1.3, 1.3, v))); };
  const doors = { door: () => new Geo().box(-.62, -.5, -.05, .03, 0, 1.98).box(.5, .62, -.05, .03, 0, 1.98).box(-.72, .72, -.06, .03, 1.98, 2.14).box(-.5, .5, -.012, .02, 0, 1.98).box(-.44, .44, -.03, -.012, .35, .45).box(-.44, .44, -.03, -.012, 1.45, 1.55), window: () => new Geo().box(-.42, .42, -.05, .02, -.06, 0).box(-.42, .42, -.05, .02, .62, .74).box(-.03, .03, -.03, .02, 0, .62).box(-.2, -.15, -.03, .02, 0, .62).box(.15, .2, -.03, .02, 0, .62), hole: () => new Geo().quad([-.36, -.008, 0], [.36, -.008, 0], [.36, -.008, .62], [-.36, -.008, .62]), beam: () => { const g = new Geo(); g.bar([[0, .1, 0], [0, -.24, 0]], .075, 7); for (let i = 0; i < 7; i++) { const p = k => [Math.cos(-k * .8976) * .075, -.24, Math.sin(-k * .8976) * .075]; g.tri([0, -.24, 0], p(i), p(i + 1)); } return g; } };
  const roofs = {
    shade: ['cedar', () => { const g = new Geo(); for (const x of [-1.3, 1.3]) for (const y of [-1, 1]) g.box(x - .05, x + .05, y - .05, y + .05, 0, 2.05); for (const x of [-1.3, 0, 1.3]) g.box(x - .04, x + .04, -1.25, 1.25, 2.05, 2.13); return g; }], reed: ['reed', reedRoof],
    jars: ['clay', () => { const g = new Geo(); for (const [x, y, s] of [[0, 0, 1], [.42, .1, .8], [.12, .45, .9], [-.4, .25, .7]]) g.add(jar(14), { x, y, s }); return g; }], mat: ['reed', () => new Geo().box(-1, 1, -.7, .7, 0, .03)], dry: ['fruit', () => { const q = random(4), g = new Geo(); for (let i = 0; i < 90; i++) g.ball(-.9 + q() * 1.8, -.6 + q() * 1.2, .05, .045, .045, .025, 5, 3); return g; }],
    line: ['cedar', () => new Geo().box(-1.7, -1.64, -.03, .03, 0, 1.9).box(1.64, 1.7, -.03, .03, 0, 1.9).bar([[-1.67, 0, 1.85], [0, 0, 1.76], [1.67, 0, 1.85]], .008, 4)], cloths: ['washing', () => { const g = new Geo(); for (const [a, b, h] of [[-1.45, -.7, 1.0], [-.5, .5, .75], [.72, 1.45, 1.15]]) for (const [p, q] of [[a, b], [b, a]]) g.sheet(8, 6, (u, v) => { const x = lerp(p, q, u); return [x, .03 * Math.sin(x * 14) * (1 - v), 1.79 - h * (1 - v)]; }); return g; }],
  };
  const blocks = layout(city, 1185); let houses = 0, stones = 0;
  for (const B of blocks) {
    const [bx, by] = mid(B.p), far = near(bx, by), close = far < 95; if (inPoly(city.palace, bx, by)) continue; let whole = true; const kept = [], plan = split(B.p, B.t, rnd, 118).map(H => split(H, B.t, rnd, 34)), rest = plan.flat().filter(R => R.length > 2 && area(R) >= 5 && !free.some(f => box(R, f))), outside = (m, u) => !rest.some(R => inPoly(R, m[0] + u[1] * .35, m[1] - u[0] * .35));
    for (const rooms of plan) {
      houses++; const tone = tones[[0, 0, 1, 1, 2, 3][Math.floor(rnd() * 6)]], tall = rnd() < .52, court = rooms.length > 2 ? Math.floor(rnd() * rooms.length) : -1; let door = false;
      rooms.forEach((R, k) => {
        const seed = rnd(), up = tall && k !== court && (rnd() < .72), yard = k === court; if (free.some(f => box(R, f))) { whole = false; return; } if (R.length < 3 || area(R) < 5) return; const c = mid(R), low = Math.min(...R.map(q => at(...q))), g0 = at(...c), z0 = low - .7;
        if (ruin) { const h = seed < .25 ? 0 : .25 + 1.5 * seed * seed; if (h) { const g = S.mesh(el, 'rubble'), q = inset(R, Math.min(.55, Math.sqrt(area(R)) * .16)), v = R.map((_, i) => g0 + h * (.45 + .9 * ((Math.sin(i * 7.3 + seed * 40) + 1) / 2))); R.forEach((a, i) => { const j = (i + 1) % R.length, b = R[j]; g.quad([...a, z0], [...b, z0], [...b, v[j]], [...a, v[i]]); g.quad([...a, v[i]], [...b, v[j]], [...q[j], v[j]], [...q[i], v[i]]); g.quad([...q[j], g0 - .5], [...q[i], g0 - .5], [...q[i], v[i]], [...q[j], v[j]]); }); stones++; } kept.push(R); return; }
        const floor = yard ? g0 + .04 : g0 + (up ? 5.9 : 3.0) + .25 * (seed - .5), top = yard ? g0 + 2.3 : floor + .22 + .3 * seed, q = wall(R, z0, top, floor, !yard, tone); kept.push(R); if (!q) return;
        // what faces the lane
        if (close) R.forEach((a, i) => { const b = R[(i + 1) % R.length], m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], l = Math.hypot(b[0] - a[0], b[1] - a[1]); const u = [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; if (l < 1.7 || !outside(m, u)) return;
          const rot = Math.atan2(u[1], u[0]), on = (t, z) => ({ x: a[0] + u[0] * t, y: a[1] + u[1] * t, z, rot }), gz = t => at(a[0] + u[0] * t + u[1] * .4, a[1] + u[1] * t - u[0] * .4);
          { const o = [u[1] * .05, -u[0] * .05], p = [a[0] + o[0], a[1] + o[1]], q = [b[0] + o[0], b[1] + o[1]], k = g0 + .55 + .35 * seed, g = S.mesh(el, 'rubble'); g.quad([...p, z0], [...q, z0], [...q, k], [...p, k]); g.quad([...p, k], [...q, k], [...b, k + .03], [...a, k + .03]); } // rough stone at the foot of the wall
          if (!door && l > 2.2) { door = true; const t = l * (.35 + .3 * rnd()); S.put(el, 'cedar', 'door', doors.door, on(t, gz(t) - .02), null); S.mesh(el, 'limestone').add(new Geo().box(-.7, .7, -.32, .02, -.5, .06), { ...on(t, gz(t)) }); }
          else if (!yard && rnd() < .55) { const t = l * (.3 + .4 * rnd()), z = gz(t) + 1.95; S.put(el, 'cedar', 'window', doors.window, on(t, z)); S.put(el, 'dark', 'hole', doors.hole, on(t, z)); }
          if (up && rnd() < .8) { const t = l * (.3 + .4 * rnd()), z = floor - 1.7; S.put(el, 'cedar', 'window', doors.window, on(t, z)); S.put(el, 'dark', 'hole', doors.hole, on(t, z)); }
          if (!yard && far < 70 && seed < .7) for (let t = .45; t < l - .3; t += .62) S.put(el, 'cedar', 'beam', doors.beam, on(t, floor - .22)); });
        if (far < 130 && !yard && area(q) > 14) { const o = { x: c[0], y: c[1], z: floor, rot: B.t + Math.PI / 2 * Math.floor(rnd() * 4) }, k = rnd(); for (const n of k < .16 ? ['shade', 'reed'] : k < .32 ? ['jars'] : k < .44 ? ['mat', 'dry'] : k < .52 ? ['line', 'cloths'] : []) S.put(el, roofs[n][0], n, roofs[n][1], o); }
        if (yard && done && far < 260 && area(q) > 12) { const k = rnd(); if (k < .62) plants.put('town-trees', k < .16 ? 'fig' : k < .28 ? 'pomegranate' : k < .5 ? 'trellis' : k < .56 ? 'olive' : 'almond', c[0], c[1], g0, k < .5 && k > .28 ? .8 + .2 * rnd() : .72 + .25 * rnd(), false); }
      });
    }
    const bars = p => p.forEach((a, i) => { const b = p[(i + 1) % p.length], z = Math.min(at(...a), at(...b)); S.nav.bars.push(S.tag({ l: [a[0], a[1], b[0], b[1], .02], z: z - 1, h: z + 6 })); });
    if (!ruin) whole ? bars(B.p) : kept.forEach(bars); else if (far < 60) kept.forEach(bars);
  }
  return { blocks: blocks.length, houses };
}

export const jar = (seg = 20) => new Geo().lathe([[.03, 0], [.11, .10], [.20, .30], [.235, .46], [.20, .56], [.10, .63], [.075, .68], [.095, .72], [.07, .72], [.05, .66]], seg);

// The palace: large rooms round open courts, two storeys high, on the ground its excavated outline covers.
export function palace(S, { city, at, rnd }) {
  const el = 'palace', ruin = S.state(el) === 'ruin', P = city.palace[0][0] !== undefined && area(city.palace) < 0 ? [...city.palace].reverse() : city.palace, dir = Math.atan2(P[1][1] - P[0][1], P[1][0] - P[0][0]), xs = P.map(p => p[0]), ys = P.map(p => p[1]);
  const big = [[Math.min(...xs), Math.min(...ys)], [Math.max(...xs), Math.min(...ys)], [Math.max(...xs), Math.max(...ys)], [Math.min(...xs), Math.max(...ys)]];
  for (const R of split(big, dir, rnd, 95)) { const c = mid(R); if (!inPoly(P, ...c)) continue; const g0 = at(...c), z0 = Math.min(...R.map(q => at(...q))) - .8, open = rnd() < .24, seed = rnd(), h = ruin ? .4 + 2 * seed : open ? 0 : seed < .6 ? 7.6 : 4.2;
    if (!h) { S.mesh(el, 'paving').cap(R, g0 + .12); continue; } const q = inset(R, .8); if (!fits(R, q)) continue; const g = S.mesh(el, 'ashlar'), top = g0 + h + (ruin ? 0 : .7), floor = ruin ? g0 - .4 : g0 + h; R.forEach((a, i) => { const b = R[(i + 1) % R.length], e = q[(i + 1) % R.length], d = q[i]; g.quad([...a, z0], [...b, z0], [...b, top], [...a, top]); g.quad([...a, top], [...b, top], [...e, top], [...d, top]); g.quad([...e, floor], [...d, floor], [...d, top], [...e, top]); }); if (!ruin) S.mesh(el, 'roof').cap(q, floor); }
  P.forEach((a, i) => { const b = P[(i + 1) % P.length], z = at(...a); S.nav.bars.push({ l: [a[0], a[1], b[0], b[1], .3], z: z - 2, h: z + 6 }); });
}

// The town wall along the edge of the hill, on its sloping bank.
export function rampart(S, { city, at, rnd }) {
  const el = 'rampart', ruin = S.state(el) === 'ruin', g = S.mesh(el, ruin ? 'rubble' : 'wallstone'), E = city.edge, pts = []; E.forEach((a, i) => { const b = E[(i + 1) % E.length], n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 9); for (let k = 0; k < n; k++) pts.push([lerp(a[0], b[0], k / n), lerp(a[1], b[1], k / n)]); });
  const m = pts.length, c = mid(E), row = pts.map((p, i) => { const a = pts[(i + m - 1) % m], b = pts[(i + 1) % m], l = Math.hypot(b[0] - a[0], b[1] - a[1]); let n = [(b[1] - a[1]) / l, -(b[0] - a[0]) / l]; if (n[0] * (p[0] - c[0]) + n[1] * (p[1] - c[1]) < 0) n = n.map(v => -v); const z = at(p[0] - n[0] * 3, p[1] - n[1] * 3), h = ruin ? .3 + 1.4 * rnd() : 4.6; return [[p[0] + n[0] * 1.6, p[1] + n[1] * 1.6, Math.min(z, at(p[0] + n[0] * 2, p[1] + n[1] * 2)) - 1.5], [p[0] + n[0] * 1.3, p[1] + n[1] * 1.3, z + h], [p[0] - n[0] * 1.3, p[1] - n[1] * 1.3, z + h], [p[0] - n[0] * 1.4, p[1] - n[1] * 1.4, z - 1.5]]; });
  const flip = area(E) < 0; for (let i = 0; i < m; i++) { const j = (i + 1) % m, A = row[i], B = row[j]; for (let k = 0; k < 3; k++) flip ? g.quad(B[k], A[k], A[k + 1], B[k + 1]) : g.quad(A[k], B[k], B[k + 1], A[k + 1]); if (!ruin) S.nav.bars.push({ l: [...pts[i], ...pts[j], 1.4], z: -40, h: A[1][2] }); }
}
