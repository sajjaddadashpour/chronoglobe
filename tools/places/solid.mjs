// Poles, trunks and rods stand right side out, and their ends are closed. bar() in lib.mjs and pole() in plain.mjs draw round sticks with
// their faces turned inwards and without ends: seen from near, such a stick is an open gutter. A place that sets "solid": true in its
// site.json has them turned here, after its model is built; the other places keep their stored light.
// A shape is told by its corners: faces that share a corner belong together. Long shapes with a small open edge are sticks; those whose
// room inside counts as less than nothing are inside out.
const key = (p, i) => `${Math.round(p[i * 3] * 2e4)},${Math.round(p[i * 3 + 1] * 2e4)},${Math.round(p[i * 3 + 2] * 2e4)}`;
export function solid(g, ends = true) {
  const P = g.p, I = g.i, seen = new Map(), at = new Int32Array(P.length / 3); for (let i = 0; i < at.length; i++) { const k = key(P, i); let v = seen.get(k); if (v === undefined) seen.set(k, v = seen.size); at[i] = v; }
  const up = Int32Array.from({ length: seen.size }, (_, i) => i), find = i => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; };
  for (let i = 0; i < I.length; i += 3) { const a = find(at[I[i]]); up[find(at[I[i + 1]])] = a; up[find(at[I[i + 2]])] = find(a); }
  const parts = new Map(); for (let i = 0; i < I.length; i += 3) { const k = find(at[I[i]]); parts.has(k) ? parts.get(k).push(i) : parts.set(k, [i]); }
  let turned = 0, closed = 0; const pt = i => [P[i * 3], P[i * 3 + 1], P[i * 3 + 2]];
  for (const T of parts.values()) {
    if (T.length < 6) continue; const o = pt(I[T[0]]), edges = new Map(); let vol = 0, area = 0;
    for (const t of T) { const [a, b, c] = [0, 1, 2].map(k => pt(I[t + k]).map((v, d) => v - o[d])), u = b.map((v, d) => v - a[d]), w = c.map((v, d) => v - a[d]), n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]; area += Math.hypot(...n) / 2; vol += (a[0] * n[0] + a[1] * n[1] + a[2] * n[2]) / 6;
      if (Math.hypot(...n) < 1e-10) continue; for (let k = 0; k < 3; k++) { const i = I[t + k], j = I[t + (k + 1) % 3], e = at[i], f = at[j]; if (e === f) continue; const q = Math.min(e, f) + '_' + Math.max(e, f), v = edges.get(q); v ? v.n++ : edges.set(q, { n: 1, i, j }); } }
    const open = [...edges.values()].filter(e => e.n === 1), long = open.reduce((s, e) => s + Math.hypot(...pt(e.i).map((v, d) => v - P[e.j * 3 + d])), 0); if (long * long > 9 * area || Math.abs(vol) < 1e-7) continue;
    // the room inside, measured from the middle of its open ends, so that an open end adds nothing false
    const loops = [], next = new Map(open.map(e => [at[e.i], e])); while (next.size) { const L = [], [k0] = next.keys(); let k = k0; while (next.has(k)) { const e = next.get(k); next.delete(k); L.push(e); k = at[e.j]; } loops.push({ L, whole: k === k0 && L.length > 2 }); }
    for (const { L, whole } of loops) if (whole) { const c = L.map(e => pt(e.i)).reduce((s, p) => s.map((v, d) => v + p[d] / L.length), [0, 0, 0]).map((v, d) => v - o[d]); for (const e of L) { const a = pt(e.j).map((v, d) => v - o[d]), b = pt(e.i).map((v, d) => v - o[d]), n = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; vol += (c[0] * n[0] + c[1] * n[1] + c[2] * n[2]) / 6; } }
    if (loops.some(l => !l.whole)) continue; const flip = vol < 0;
    if (flip) { turned++; const own = new Set(); for (const t of T) { [I[t + 1], I[t + 2]] = [I[t + 2], I[t + 1]]; for (let k = 0; k < 3; k++) own.add(I[t + k]); } for (const v of own) for (let d = 0; d < 3; d++) g.n[v * 3 + d] *= -1; }
    if (ends && !g.t) for (const { L } of loops) { if (L.length > 24) continue; const R = L.map(e => pt(e.i)); if (!flip) R.reverse(); // the end is wound against the edge it closes
      const c = R.reduce((s, p) => s.map((v, d) => v + p[d] / R.length), [0, 0, 0]), n = [0, 0, 0]; for (let i = 0; i < R.length; i++) { const a = R[i].map((v, d) => v - c[d]), b = R[(i + 1) % R.length].map((v, d) => v - c[d]); n[0] += a[1] * b[2] - a[2] * b[1]; n[1] += a[2] * b[0] - a[0] * b[2]; n[2] += a[0] * b[1] - a[1] * b[0]; }
      const l = Math.hypot(...n); if (l < 4e-4) continue; const k = P.length / 3; for (const p of R) { P.push(...p); g.n.push(n[0] / l, n[1] / l, n[2] / l); } for (let i = 1; i + 1 < R.length; i++) I.push(k, k + i, k + i + 1); closed++; }
  }
  return [turned, closed];
}
// Thin things that are seen from both sides (hanging silk, a mat roof, the plaster of a gable) get a second face. "both" in site.json names them, as the beginning of element|material.
export function both(g) { const n = g.p.length / 3, m = g.i.length; for (let i = 0; i < n * 3; i++) { g.p.push(g.p[i]); g.n.push(-g.n[i]); } if (g.t) g.t.push(...g.t); for (let i = 0; i < m; i += 3) g.i.push(g.i[i] + n, g.i[i + 2] + n, g.i[i + 1] + n); }
