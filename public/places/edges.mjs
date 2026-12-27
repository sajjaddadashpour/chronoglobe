// Soft edges for walls that are stored as plain boxes. Nothing made by hand ends in a line without width: plaster is rounded by the
// palm, and even fine stone has a worn arris. Instead of storing thousands of narrow faces, each corner of a wall face is told how far
// it lies from the face's four sides, and the picture bends the light near a side that stands free (see EDGE in render.mjs).
// Worked out while a place opens, so it adds nothing to the download. A place asks for it in site.json, view.edges.
import { BufferAttribute, DataUtils } from 'three';

const NONE = 1000, GRID = 500, LEAST = .03; // metres for a side that does not stand free; places are compared to 2 mm; no stretch shorter than this
const OTHER = [[1, 2], [0, 2], [0, 1]]; // the two axes that lie in a face across x, y or z

const joined = (list, t0, t1) => { const out = []; if (list) for (const [a, b] of list.map(([a, b]) => [Math.max(a, t0), Math.min(b, t1)]).filter(([a, b]) => b - a > 1e-3).sort((p, q) => p[0] - q[0])) { const l = out[out.length - 1]; if (l && a <= l[1] + .004) l[1] = Math.max(l[1], b); else out.push([a, b]); } return out; };
const without = (list, holes) => { for (const [a, b] of holes) list = list.flatMap(([p, q]) => b <= p || a >= q ? [[p, q]] : [[p, a], [b, q]]); return list.filter(([p, q]) => q - p > LEAST); };

// Gives every geometry in the list that has free sides the attribute `edge`: metres to the low and high side along the first axis, then the second.
export function soften(list) {
  const lines = new Map(), jobs = [], name = (along, p, q, face, look) => `${along},${Math.round(p * GRID)},${Math.round(q * GRID)},${face},${look}`;
  for (const g of list) {
    const P = g.attributes.position.array, N = g.attributes.normal, I = g.index.array, F = new Array(I.length / 3), seen = new Map(); if (g.attributes.position.isInterleavedBufferAttribute) continue;
    for (let t = 0; t < F.length; t++) {
      const v = [I[t * 3], I[t * 3 + 1], I[t * 3 + 2]], n = [N.getX(v[0]), N.getY(v[0]), N.getZ(v[0])], k = n.findIndex(q => Math.abs(q) > .999); if (k < 0) continue;
      const [a, b] = OTHER[k], A = v.map(i => P[i * 3 + a]), B = v.map(i => P[i * 3 + b]), a0 = Math.min(...A), a1 = Math.max(...A), b0 = Math.min(...B), b1 = Math.max(...B), turn = (A[1] - A[0]) * (B[2] - B[0]) - (A[2] - A[0]) * (B[1] - B[0]);
      if (a1 - a0 < .02 || b1 - b0 < .02 || Math.abs(Math.abs(turn) - (a1 - a0) * (b1 - b0)) > .02 * Math.abs(turn)) continue; // not half of an upright rectangle
      const c = P[v[0] * 3 + k], sign = Math.sign(n[k]), id = [k, sign, ...[c, a0, a1, b0, b1].map(q => Math.round(q * GRID))].join(); let f = seen.get(id);
      if (!f) seen.set(id, f = { k, a, b, c, sign, turn: Math.sign(turn), box: [a0, a1, b0, b1], own: [], corner: [], free: null });
      f.own.push(t); v.forEach((i, q) => { f.corner[(A[q] - a0 > a1 - A[q] ? 1 : 0) + (B[q] - b0 > b1 - B[q] ? 2 : 0)] = i; });
    }
    const faces = [...seen.values()].filter(f => f.own.length === 2 && [0, 1, 2, 3].every(q => f.corner[q] !== undefined)); jobs.push({ g, faces });
    for (const f of faces) for (let s = 0; s < 4; s++) { const [key, , t0, t1] = side(f, s); let L = lines.get(key); if (!L) lines.set(key, L = []); L.push([t0, t1]); }
  }
  // The side s of a face: its own line, the line of a face that goes round the corner there, and the line of a face that simply goes on.
  function side(f, s) {
    const [along, m, t0, t1] = s < 2 ? [f.b, f.a, f.box[2], f.box[3]] : [f.a, f.b, f.box[0], f.box[1]], look = (m + 1) * (s % 2 ? 1 : -1), face = (f.k + 1) * f.sign, q = f.box[s], [p1, p2] = f.k < m ? [f.c, q] : [q, f.c];
    return [name(along, p1, p2, face, look), [name(along, p1, p2, look, face), name(along, p1, p2, face, -look)], t0, t1];
  }
  for (const { g, faces } of jobs) {
    const soft = faces.filter(f => { f.free = [0, 1, 2, 3].map(s => { const [, [round, on], t0, t1] = side(f, s); return without(joined(lines.get(round), t0, t1), joined(lines.get(on), t0, t1)); }); return f.free.some(l => l.length); }); if (!soft.length) continue;
    // Each of these faces is laid again in pieces, cut where a side stops standing free, so that no soft edge runs on across a flat wall.
    const I = g.index.array, gone = new Uint8Array(I.length / 3), names = Object.keys(g.attributes), out = {}, count = g.attributes.position.count; for (const f of soft) for (const t of f.own) gone[t] = 1;
    const J = []; for (let t = 0; t < gone.length; t++) if (!gone[t]) J.push(I[t * 3], I[t * 3 + 1], I[t * 3 + 2]);
    const cuts = (lists, lo, hi) => { const c = [lo, hi]; for (const [a, b] of lists.flat()) for (const v of [a, b]) if (c.every(e => Math.abs(e - v) > .004)) c.push(v); return c.sort((p, q) => p - q); };
    const put = [], D = []; for (const f of soft) { const [a0, a1, b0, b1] = f.box, us = cuts([f.free[2], f.free[3]], a0, a1), vs = cuts([f.free[0], f.free[1]], b0, b1), here = (l, m) => l.some(([p, q]) => m > p && m < q);
      for (let i = 1; i < us.length; i++) for (let j = 1; j < vs.length; j++) { const mu = (us[i] + us[i - 1]) / 2, mv = (vs[j] + vs[j - 1]) / 2, on = [here(f.free[0], mv), here(f.free[1], mv), here(f.free[2], mu), here(f.free[3], mu)], n = count + put.length;
        for (const [u, v] of [[us[i - 1], vs[j - 1]], [us[i], vs[j - 1]], [us[i - 1], vs[j]], [us[i], vs[j]]]) { put.push([f.corner, (u - a0) / (a1 - a0), (v - b0) / (b1 - b0)]); [u - a0, a1 - u, v - b0, b1 - v].forEach((d, s) => D.push(on[s] ? d : NONE)); }
        J.push(...(f.turn > 0 ? [n, n + 1, n + 3, n, n + 3, n + 2] : [n, n + 3, n + 1, n, n + 2, n + 3])); } }
    for (const key of names) { const o = g.attributes[key], w = o.itemSize, T = o.array.constructor, d = new T((count + put.length) * w), get = o.isInterleavedBufferAttribute ? (i, q) => o.data.array[i * o.data.stride + o.offset + q] : (i, q) => o.array[i * w + q];
      for (let i = 0; i < count; i++) for (let q = 0; q < w; q++) d[i * w + q] = get(i, q); put.forEach(([c, u, v], n) => { for (let q = 0; q < w; q++) { const e = (get(c[0], q) * (1 - u) + get(c[1], q) * u) * (1 - v) + (get(c[2], q) * (1 - u) + get(c[3], q) * u) * v; d[(count + n) * w + q] = T === Float32Array ? e : Math.round(e); } }); out[key] = new BufferAttribute(d, w, o.normalized); }
    for (const key of names) g.setAttribute(key, out[key]); const H = new Uint16Array((count + put.length) * 4).fill(DataUtils.toHalfFloat(NONE)); D.forEach((v, i) => { H[count * 4 + i] = DataUtils.toHalfFloat(v); }); const e = new BufferAttribute(H, 4); e.isFloat16BufferAttribute = true; g.setAttribute('edge', e);
    g.setIndex(new BufferAttribute(count + put.length > 65535 ? Uint32Array.from(J) : Uint16Array.from(J), 1));
  }
}
