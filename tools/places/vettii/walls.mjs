// The painted walls of the House of the Vettii: which picture goes where. The pictures are made by paintings.py.
// A wall is laid in rows from the floor up. Each row repeats its panels between the openings, stretched a little to fit.
import { readFileSync } from 'node:fs';

const sheet = JSON.parse(readFileSync(new URL('../../../public/places/vettii/reliefs.json', import.meta.url))).panels, lerp = (a, b, t) => a + (b - a) * t;
const plain = { red: ['red-field', [.3, .45, .7, .8]], black: ['black-field-1', [.18, .7, .82, .86]], yellow: ['yellow-field', [.2, .4, .8, .8]], white: ['white-field', [.2, .4, .8, .8]], black2: ['black-room', [.2, .6, .8, .9]] };

// Paints walls. list: rooms and openings as in plan.mjs. cap: nothing is painted above this height (broken walls).
export function painter(S, holes, { cap = 99, mat = 'fresco' } = {}) {
  // One picture on a wall. side: the way the wall looks (n, s, e, w); f: where its face stands; a..b along it, as plan numbers; cuts: openings [a, b, foot, top].
  function lay(el, side, f, name, a, b, z0, z1, { cuts = [], crop = [0, 0, 1, 1], off = .012, material = mat } = {}) {
    if (plain[name]) [name, crop] = plain[name]; const P = sheet[name]; if (!P) throw new Error('no picture ' + name);
    const [U0, V0, U1, V1] = P.uv, u0 = lerp(U0, U1, crop[0]), u1 = lerp(U0, U1, crop[2]), v0 = lerp(V0, V1, crop[1]), v1 = lerp(V0, V1, crop[3]), flip = side === 'n' || side === 'w', out = side === 'n' || side === 'e' ? off : -off;
    let parts = [[a, b, z0, Math.min(z1, cap)]]; for (const [p, q, lo, hi] of cuts) parts = parts.flatMap(([s, t, l, h]) => p >= t || q <= s || lo >= h || hi <= l ? [[s, t, l, h]] : [[s, p, l, h], [q, t, l, h], [Math.max(s, p), Math.min(t, q), l, lo], [Math.max(s, p), Math.min(t, q), hi, h]].filter(r => r[1] - r[0] > .004 && r[3] - r[2] > .004));
    const g = S.mesh(el, material), at = (u, z) => side === 'n' || side === 's' ? [u, f + out, z] : [f + out, u, z], U = u => { const k = (u - a) / (b - a); return lerp(u0, u1, flip ? 1 - k : k); }, V = z => lerp(v1, v0, (z - z0) / (z1 - z0));
    for (const [s, t, l, h] of parts) { if (h <= l) continue; const [p, q] = flip ? [t, s] : [s, t]; g.card(at(p, l), at(q, l), at(q, h), at(p, h), [U(p), V(h), U(q), V(l)]); }
  }
  // Openings in one side of a room, found from the plan.
  const openings = ([x0, x1, y0, y1], side) => { const o = .06, [X0, X1, Y0, Y1] = { n: [x0, x1, y0 - o - .02, y0 - o], s: [x0, x1, y1 + o, y1 + o + .02], e: [x0 - o - .02, x0 - o, y0, y1], w: [x1 + o, x1 + o + .02, y0, y1] }[side]; return holes.filter(h => h[0] < X1 && h[1] > X0 && h[2] < Y1 && h[3] > Y0).map(h => side === 'n' || side === 's' ? [h[0], h[1], h[4], h[5]] : [h[2], h[3], h[4], h[5]]); };
  // Panels that together come closest to the length: the pattern starts and ends with the same panel.
  function fit(seq, len, H) {
    const list = Array.isArray(seq) ? seq : [seq], w = n => { const p = sheet[plain[n]?.[0] || n]; return plain[n] ? 1.2 : p.m[0] * H / p.m[1]; }; let best = null;
    for (let n = 1; n <= 60; n += list.length > 1 && !list.whole ? 2 : 1) { const L = Array.from({ length: n }, (_, i) => list[i % list.length]), sum = L.reduce((s, q) => s + w(q), 0), k = Math.abs(Math.log(sum / len)); if (!best || k < best.k) best = { k, L, sum }; if (sum > len * 2) break; }
    let u = 0; return best.L.map(n => { const v = u + w(n) / best.sum; const r = [n, u, v]; u = v; return r; });
  }
  // rows: { z: [from, to], seq: panel or list of panels, over: what fills the wall above a door, on(name, i, n, side): a picture laid on a panel as [name, width, height, middle] }
  function room(el, box, rows, { sides = 'nsew', pictures = {}, extra = {} } = {}) {
    const [x0, x1, y0, y1] = box, seen = {};
    for (const side of sides) {
      const [a, b, f] = { n: [x0, x1, y0], s: [x0, x1, y1], e: [y0, y1, x0], w: [y0, y1, x1] }[side], flip = side === 'n' || side === 'w', open = [...openings(box, side), ...(extra[side] || [])];
      rows.forEach((row, r) => {
        const [z0, z1] = row.z; if (z0 >= cap) return; const cuts = open.map(([p, q, t, foot = -1]) => [p, q, foot, t]), hit = cuts.filter(c => c[3] > z0 + .02 && c[2] < z1 - .02).sort((p, q) => p[0] - q[0]);
        if (row.through) hit.length = 0; let u = a; const free = []; for (const c of hit) { if (c[0] - u > .06) free.push([u, c[0]]); u = Math.max(u, c[1]); } if (b - u > .06) free.push([u, b]);
        free.forEach(([p, q], i) => { let L = fit(row.seq, q - p, z1 - z0); if (flip) L = L.map(([n, s, t]) => [n, 1 - t, 1 - s]); L.forEach(([n, s, t], j) => { const A = lerp(p, q, s), B = lerp(p, q, t); lay(el, side, f, n, A, B, z0, z1, { cuts: row.through ? cuts : [] }); const o = row.on?.(n, flip ? L.length - 1 - j : j, L.length, side); if (o && B - A > o[1] + .1 && z0 + o[3] + o[2] / 2 < cap) lay(el, side, f, o[0], (A + B) / 2 - o[1] / 2, (A + B) / 2 + o[1] / 2, z0 + o[3] - o[2] / 2, z0 + o[3] + o[2] / 2, { off: .018 }); }); });
        for (const c of hit) { if (row.over && c[3] < z1) lay(el, side, f, row.over, Math.max(a, c[0]), Math.min(b, c[1]), Math.max(z0, c[3]), z1); if (row.over && c[2] > z0) lay(el, side, f, row.over, Math.max(a, c[0]), Math.min(b, c[1]), z0, c[2]); }
      });
      for (const [name, u, z, w, h] of pictures[side] || []) if (z + h / 2 < cap) { lay(el, side, f, name, u - w / 2, u + w / 2, z - h / 2, z + h / 2, { off: .022 }); seen[name] = 1; }
    }
    return seen;
  }
  // A floor of repeating pictures, about two metres each.
  function floor(el, [x0, x1, y0, y1], z, name, { size = 2, cut } = {}) {
    const P = sheet[name].uv, g = S.mesh(el, mat), nx = Math.max(1, Math.round((x1 - x0) / size)), ny = Math.max(1, Math.round((y1 - y0) / size)), dx = (x1 - x0) / nx, dy = (y1 - y0) / ny;
    for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) { let parts = [[x0 + i * dx, x0 + (i + 1) * dx, y0 + j * dy, y0 + (j + 1) * dy]]; if (cut) parts = parts.flatMap(([a, b, c, d]) => { const [p, q, r, s] = cut; if (p >= b || q <= a || r >= d || s <= c) return [[a, b, c, d]]; return [[a, p, c, d], [q, b, c, d], [Math.max(a, p), Math.min(b, q), c, r], [Math.max(a, p), Math.min(b, q), s, d]].filter(e => e[1] - e[0] > .004 && e[3] - e[2] > .004); });
      for (const [a, b, c, d] of parts) { const U = v => lerp(P[0], P[2], (v - x0 - i * dx) / dx), V = v => lerp(P[3], P[1], (v - y0 - j * dy) / dy); g.card([a, c, z], [b, c, z], [b, d, z], [a, d, z], [U(a), V(d), U(b), V(c)]); } }
  }
  return { lay, room, floor };
}

const cupids = ['cupids-flowers', 'cupids-oil', 'cupids-race', 'cupids-gold', 'cupids-cloth', 'cupids-wine', 'cupids-bacchus']; cupids.whole = true;
const white = (h, socle = 'yellow-socle', s = .63) => [{ z: [0, s], seq: socle }, { z: [s, 2.35], seq: 'white-field', over: 'white' }, { z: [2.35, h], seq: 'white-high', over: 'white' }];

// Every painted room, after Mau's description wall by wall. H: rooms and courts of the plan.
export function paint(P, R, K, ruin) {
  const { room, floor, lay } = P;
  // the atrium: children on purple, a black strip of Cupids, cinnabar above
  room('atrium-paintings', R.c, [{ z: [0, .96], seq: ['atrium-socle-0', 'atrium-socle-1', 'atrium-socle-2'] }, { z: [.96, 1.26], seq: 'atrium-frieze' }, { z: [1.26, 3.35], seq: ['red-field-vista', 'red-field-picture'], over: 'red' }, { z: [3.35, 4.8], seq: 'red-upper', over: 'white' }, { z: [4.8, 6.25], seq: 'white-high', over: 'white' }]);
  room('atrium-paintings', R.b, [{ z: [0, .75], seq: 'black' }, { z: [.75, 2.75], seq: 'passage-field', over: 'black' }, { z: [2.75, 4.2], seq: 'white-high', over: 'white' }]);
  room('atrium-paintings', R.a, [{ z: [0, .75], seq: 'red-socle' }, { z: [.75, 2.55], seq: 'white-field', over: 'white' }, { z: [2.55, 4.2], seq: 'white-high', over: 'white' }], { pictures: { n: [], s: [['priapus', 9.15, 1.62, .42, .76]] } });
  for (const k of ['h', 'i']) room('alae', R[k], [{ z: [0, .7], seq: 'plant-socle' }, { z: [.7, 2.75], seq: 'ala-field', over: 'yellow' }, { z: [2.75, 5], seq: 'white-high', over: 'white' }]);
  // small rooms round the atrium
  room('front-rooms', R.d, [{ z: [0, .6], seq: 'yellow-socle' }, { z: [.6, 2.6], seq: ['yellow-field', 'yellow-vista'], over: 'yellow' }, { z: [2.6, 3.07], seq: 'fish-frieze', over: 'white' }, { z: [3.07, 4.2], seq: 'white-high', over: 'white' }], { pictures: { n: [['ariadne-shore', 8.35, 1.72, .45, .49]], s: [['hero-leander', 8.35, 1.72, .43, .5]] } });
  room('front-rooms', R.k, white(4.2, 'red-socle', .75));
  room('room-e', R.e, white(3.95), { pictures: { w: [['cyparissus', -10, 1.5, .48, .6]], n: [['pan-eros', 7.1, 1.5, .66, .7]] } });
  for (const k of ['f', 'g', 'o', 'k']) if (k !== 'k') room('front-rooms', R[k], white(R[k][4], 'red-socle', .75));
  // the yellow room of Pentheus
  room('room-pentheus', R.n, [{ z: [0, .8], seq: 'marble-socle' }, { z: [.8, 2.9], seq: ['yellow-vista', 'yellow-field'], over: 'yellow' }, { z: [2.9, 4.5], seq: 'yellow-upper', over: 'yellow' }], { pictures: { n: [['hercules', -2.1, 1.98, .97, .97]], w: [['pentheus', -13.06, 1.98, .93, .98]], s: [['dirce', -2.1, 1.98, .97, 1.05]] } });
  // the room of Ixion
  room('room-ixion', R.p, [{ z: [0, .8], seq: 'marble-socle' }, { z: [.8, 2.9], seq: ['blue-vista', 'red-picture-field'], over: 'red' }, { z: [2.9, 5.47], seq: 'yellow-upper', over: 'white' }], { pictures: { s: [['daedalus', -.95, 2.0, 1.07, 1.18]], w: [['ixion', 7.29, 2.0, 1.06, 1.14]], n: [['ariadne', -.95, 2.0, .97, 1.08]] } });
  // the great room of the Cupids
  const flying = (n, i, m) => n === 'red-field' ? (Math.floor(m / 2) === i ? null : [i % 4 ? 'flying-a' : 'flying-b', .62, .66, 1.08]) : null, foot = ['black-socle', 'priestess-a', 'black-socle', 'amazon-a', 'black-socle', 'priestess-b', 'black-socle', 'amazon-b', 'black-socle', 'maenad', 'black-socle', 'satyr'];
  room('great-room', R.q, [{ z: [0, .66], seq: foot }, { z: [.66, .885], seq: ['psyches', 'orestes'] }, { z: [.885, 2.835], seq: ['red-field', 'black-cone'], over: 'red', on: flying }, { z: [2.835, 4.1], seq: 'white-upper', over: 'white' }, { z: [4.1, 5.6], seq: 'white-upper', over: 'white' }]);
  room('cupids', R.q, [{ z: [.895, 1.155], seq: cupids }]);
  room('room-r', R.r, [{ z: [0, .75], seq: 'red-socle' }, { z: [.75, 2.55], seq: 'white-field', over: 'white' }, { z: [2.55, 5], seq: 'white-high', over: 'white' }]);
  room('room-r', R.t, [{ z: [0, .7], seq: 'plant-socle' }, { z: [.7, 2.6], seq: 'black-room', over: 'black2' }, { z: [2.6, 3.6], seq: 'white-high', over: 'white' }]); room('room-r', R.u, white(3.4, 'red-socle', .75));
  // the colonnade
  room('peristyle-paintings', K.l, [{ z: [0, .8], seq: 'plant-socle' }, { z: [.8, 3.15], seq: ['white-vista', 'black-field-0', 'white-vista', 'black-field-1', 'white-vista', 'black-field-2'], over: 'black' }, { z: [3.15, 4.1], seq: 'black-strip', over: 'black' }, { z: [4.1, 4.9], seq: 'red-upper', over: 'white' }]);
  // floors
  const F = 'floors'; floor(F, R.c, .004, 'dark-floor', { cut: [-.55, 2.75, -4.3, -1.3] }); for (const k of ['h', 'i', 'b', 'a']) floor(F, R[k], .004, 'dark-floor'); for (const k of ['d', 'e', 'f', 'g', 'k', 'n', 'o', 'p', 'q', 'r', 't', 'u']) floor(F, R[k], .004, 'white-floor');
  floor(F, [K.l[0], K.l[1], K.l[2], K.l[3]], .004, 'dark-floor', { cut: [-19.25, -8.6, -14.75, 5.25] });
  // the shrine of the house gods, on the west wall of the side court
  lay('lararium', 'e', 2.43 + .24, 'lararium', 5.05, 6.35, 1.5, 3.0, { off: .02 });
}
