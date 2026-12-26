// The painted walls of the House of the Vettii: which picture goes where. The pictures are made by paintings.py.
// A wall is laid in rows from the floor up. Each row repeats its panels between the openings, stretched a little to fit.
import { readFileSync } from 'node:fs';

const sheet = JSON.parse(readFileSync(new URL('../../../public/places/vettii/reliefs.json', import.meta.url))).panels, lerp = (a, b, t) => a + (b - a) * t;
const plain = { red: ['red-field', [.3, .45, .7, .8]], black: ['black-field-1', [.18, .7, .82, .86]], yellow: ['yellow-field', [.2, .4, .8, .8]], white: ['white-field', [.2, .4, .8, .8]], black2: ['black-room', [.2, .6, .8, .9]] };

// Paints walls. list: rooms and openings as in plan.mjs. cap: nothing is painted above this height (broken walls).
export function painter(S, holes, { cap = 99, mat = 'fresco' } = {}) {
  // One picture on a wall. side: the way the wall looks (n, s, e, w); f: where its face stands; a..b along it, as plan numbers; cuts: openings [a, b, foot, top].
  function lay(el, side, f, name, a, b, z0, z1, { cuts = [], crop = [0, 0, 1, 1], off = .012, material = mat } = {}) {
    if (plain[name]) [name, crop] = plain[name]; const turned = name[0] === '~'; if (turned) name = name.slice(1); const P = sheet[name]; if (!P) throw new Error('no picture ' + name);
    const [U0, V0, U1, V1] = P.uv, u0 = lerp(U0, U1, crop[0]), u1 = lerp(U0, U1, crop[2]), v0 = lerp(V0, V1, crop[1]), v1 = lerp(V0, V1, crop[3]), mirror = side === 'n' || side === 'w', out = side === 'n' || side === 'e' ? off : -off;
    let parts = [[a, b, z0, Math.min(z1, cap)]]; for (const [p, q, lo, hi] of cuts) parts = parts.flatMap(([s, t, l, h]) => p >= t || q <= s || lo >= h || hi <= l ? [[s, t, l, h]] : [[s, p, l, h], [q, t, l, h], [Math.max(s, p), Math.min(t, q), l, lo], [Math.max(s, p), Math.min(t, q), hi, h]].filter(r => r[1] - r[0] > .004 && r[3] - r[2] > .004));
    const g = S.mesh(el, material), at = (u, z) => side === 'n' || side === 's' ? [u, f + out, z] : [f + out, u, z], U = u => { const k = (u - a) / (b - a); return lerp(u0, u1, mirror !== turned ? 1 - k : k); }, V = z => lerp(v1, v0, (z - z0) / (z1 - z0));
    for (const [s, t, l, h] of parts) { if (h <= l) continue; const [p, q] = mirror ? [t, s] : [s, t]; g.card(at(p, l), at(q, l), at(q, h), at(p, h), [U(p), V(h), U(q), V(l)]); }
  }
  // Openings in one side of a room, found from the plan.
  const openings = ([x0, x1, y0, y1], side) => { const o = .06, [X0, X1, Y0, Y1] = { n: [x0, x1, y0 - o - .02, y0 - o], s: [x0, x1, y1 + o, y1 + o + .02], e: [x0 - o - .02, x0 - o, y0, y1], w: [x1 + o, x1 + o + .02, y0, y1] }[side]; return holes.filter(h => h[0] < X1 && h[1] > X0 && h[2] < Y1 && h[3] > Y0).map(h => side === 'n' || side === 's' ? [h[0], h[1], h[4], h[5]] : [h[2], h[3], h[4], h[5]]); };
  const size = n => { const [m, k = 1] = n.split('*'), p = sheet[m.replace('~', '')]; if (!p) throw new Error('no picture ' + n); return [p.m[0] * k, p.m[1]]; };
  // Panels that together come closest to the length: the pattern starts and ends with the same panel.
  function fit(seq, len, H) {
    const list = Array.isArray(seq) ? seq : [seq], w = n => { if (plain[n]) return 1.2; const [a, b] = size(n); return a * H / b; }; let best = null; if (list.all) { const sum = list.reduce((s, q) => s + w(q), 0); let u = 0; return list.map(n => { const v = u + w(n) / sum, r = [n.split('*')[0], u, v]; u = v; return r; }); }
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
        const own = row.by?.[side] && Object.assign([...row.by[side]], { all: true }), through = row.through || own; if (through) hit.length = 0; let u = a; const free = []; for (const c of hit) { if (c[0] - u > .06) free.push([u, c[0]]); u = Math.max(u, c[1]); } if (b - u > .06) free.push([u, b]);
        free.forEach(([p, q], i) => { let L = fit(own || row.seq, q - p, z1 - z0); if (flip) L = L.map(([n, s, t]) => [n, 1 - t, 1 - s]); L.forEach(([n, s, t], j) => { const A = lerp(p, q, s), B = lerp(p, q, t); lay(el, side, f, n, A, B, z0, z1, { cuts: through ? cuts : [] }); let o = row.on?.(n, flip ? L.length - 1 - j : j, L.length, side); if (o && sheet[n]) { const m = sheet[n].m; o = [o[0], o[1] * (B - A) * m[1] / m[0] / (z1 - z0), o[2], o[3]]; } if (o && B - A > o[1] + .1 && z0 + o[3] + o[2] / 2 < cap) lay(el, side, f, o[0], (A + B) / 2 - o[1] / 2, (A + B) / 2 + o[1] / 2, z0 + o[3] - o[2] / 2, z0 + o[3] + o[2] / 2, { off: .018 }); }); });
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
  room('front-rooms', R.d, [{ z: [0, .6], seq: 'yellow-socle' }, { z: [.6, 2.6], seq: ['yellow-field', 'yellow-vista'], over: 'yellow' }, { z: [2.6, 3.07], seq: 'fish-frieze', over: 'white' }, { z: [3.07, 4.2], seq: 'white-high', over: 'white' }], { pictures: { s: [['ariadne-shore', 8.35, 1.72, .45, .5]], n: [['hero-leander', 8.35, 1.72, .43, .5]] } });
  room('front-rooms', R.k, white(4.2, 'red-socle', .75));
  room('room-e', R.e, white(3.95), { pictures: { s: [['cyparissus', 8.05, 1.5, .48, .6]], n: [['pan-eros', 7.1, 1.5, .66, .7]] } });
  for (const k of ['f', 'g', 'o', 'k']) if (k !== 'k') room('front-rooms', R[k], white(R[k][4], 'red-socle', .75));
  // The three great rooms and the colonnade are laid with photographs of the walls themselves (photos.py). by: the panels of one wall, from left to right for someone who looks at it; ~ is a mirror image, * makes a panel wider.
  const wide = l => ({ n: l, s: l }), nEnds = ['~n-vis-n', 'n-mid-n', 'n-vis-n'], pSide = ['p-float', '~p-vis-n', 'p-mid-n', 'p-vis-n', 'p-float'];
  // the yellow room of Pentheus: Hercules on the north wall, Pentheus facing the door, Dirce on the south wall
  room('room-pentheus', R.n, [{ z: [0, .14], seq: 'black' }, { z: [.14, .76], seq: 'n-socv-e', over: 'red', by: { ...wide(['~n-socv-n', 'n-soc-n', 'n-socv-n']), w: ['n-socv-e', 'n-soc-e', '~n-socv-e'] } }, { z: [.76, 2.92], seq: 'n-vis-e', over: 'yellow', by: { ...wide(nEnds), w: ['n-vis-e', 'n-mid-e', '~n-vis-e'] } }, { z: [2.92, 4.5], seq: 'yellow-upper', over: 'yellow' }], { pictures: { w: [['pentheus', -13.075, 2.004, 1.03, 1.17]], n: [['dirce', -2.125, 1.85, 1, 1.03]] } });
  // the room of Ixion: Daedalus on the north wall, Ixion facing the door, Ariadne on the south wall
  room('room-ixion', R.p, [{ z: [0, .8], seq: 'marble-socle' }, { z: [.8, 3], seq: 'p-vis-e', over: 'red', by: { w: ['p-vis-e', 'p-mid-e', '~p-vis-e'], s: pSide, n: pSide.map(n => n === 'p-mid-n' ? 'p-mid-s' : n) } }, { z: [3, 4.27], seq: 'p-up-e', over: 'white' }, { z: [4.27, 5.47], seq: 'yellow-upper', over: 'white' }], { pictures: { s: [['daedalus', -.955, 1.9, 1.09, 1.12]], w: [['ixion', 7.31, 1.948, 1.11, 1.1]], n: [['ariadne', -.982, 1.957, 1.04, 1.13]] } });
  // The great room of the Cupids. East wall, from the left: fullers, goldsmiths, chariot race, perfume makers, garland makers. North: the triumph of Bacchus. West: the wine sellers. The other strips are lost, or we have no picture of them.
  const five = (a, b) => [a, b, a, b, a + '*1.38', b, a, b, a], strips = (l, b) => l.flatMap((c, i) => i ? [b, c] : [c]), C = 'cupids-', no = C + 'plain', foot = 'q-cand-foot', by5 = (a, b) => ({ w: five(a, b) });
  room('great-room', R.q, [{ z: [0, .64], seq: ['q-soc', 'q-soc-muse', 'q-soc', 'q-soc-priestess'], by: by5('q-soc', 'q-soc-muse') }, { z: [.64, .86], seq: ['q-strip', 'q-scene', 'q-strip', 'q-scene-flowers'], by: by5('q-strip', 'q-scene') }, { z: [1.14, 2.89], seq: ['q-field', 'q-cand'], over: 'red', by: { w: five('q-field', 'q-cand') }, on: (n, i, m, side) => side === 'w' && i === m - 1 ? ['q-pair', .92, .86, 1.165] : null }, { z: [2.89, 4.1], seq: 'white-upper', over: 'white' }, { z: [4.1, 5.6], seq: 'white-upper', over: 'white' }]);
  room('cupids', R.q, [{ z: [.86, 1.14], seq: [no, foot], by: { w: strips([C + 'cloth', C + 'gold', C + 'race', C + 'oil', C + 'flowers'], foot), s: strips([C + 'bacchus', no, no], foot), e: strips([no, no, no, C + 'wine', no], foot) } }]);
  room('room-r', R.r, [{ z: [0, .75], seq: 'red-socle' }, { z: [.75, 2.55], seq: 'white-field', over: 'white' }, { z: [2.55, 5], seq: 'white-high', over: 'white' }]);
  room('room-r', R.t, [{ z: [0, .7], seq: 'plant-socle' }, { z: [.7, 2.6], seq: 'black-room', over: 'black2' }, { z: [2.6, 3.6], seq: 'white-high', over: 'white' }]); room('room-r', R.u, white(3.4, 'red-socle', .75));
  // the colonnade
  room('peristyle-paintings', K.l, [{ z: [0, .8], seq: 'plant-socle' }, { z: [.8, 3.15], seq: ['court-vista', 'court-panel'], over: 'black', on: (n, i, m, side) => n === 'court-panel' ? [['court-offering', .56, .44, 1.2], ['court-victory', .64, .7, 1.316], ['court-figure', .44, .64, 1.316]][(i >> 1) % 3] : null }, { z: [3.15, 4.1], seq: 'black-strip', over: 'black' }, { z: [4.1, 4.9], seq: 'red-upper', over: 'white' }]);
  // floors
  const F = 'floors'; floor(F, R.c, .004, 'dark-floor', { cut: [-.55, 2.75, -4.3, -1.3] }); for (const k of ['h', 'i', 'b', 'a']) floor(F, R[k], .004, 'dark-floor'); for (const k of ['d', 'e', 'f', 'g', 'k', 'n', 'o', 'p', 'q', 'r', 't', 'u']) floor(F, R[k], .004, 'white-floor');
  floor(F, [K.l[0], K.l[1], K.l[2], K.l[3]], .004, 'dark-floor', { cut: [-19.25, -8.6, -14.75, 5.25] });
  // the shrine of the house gods, on the west wall of the side court
  lay('lararium', 'e', 2.43 + .24, 'lararium', 5.05, 6.35, 1.5, 3, { off: .02 });
}
