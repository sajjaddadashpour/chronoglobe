// Inca building in shapes: a wall that leans inwards, with openings and niches wider at the foot than at the head, steep gables with stone rings
// and pegs for the roof ropes, and a thick roof of ichu grass. Measures after Bingham (1913) and Kubicka (2017); see place.json.
import { Geo, random } from '../lib.mjs';
import { clamp, mix, noise } from './land.mjs';

export const outward = g => { for (let v = 0; v < g.n.length; v++) g.n[v] *= -1; for (let i = 0; i < g.i.length; i += 3) [g.i[i + 1], g.i[i + 2]] = [g.i[i + 2], g.i[i + 1]]; return g; };
export const bars = list => { const g = new Geo(); for (const [path, r, seg = 7] of list) g.add(outward(new Geo().bar(path, r, seg))); return g; };
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];

// One wall from A to B (plan points); its outside lies to the right. holes: { u: middle along the wall, w: width at the foot, t: at the head, z0, z1, deep }.
// Without `deep` a hole goes right through; with it, it is a niche of that depth in the inner side (or the outer one, with out: true).
// ztop(u) gives the height of the wall. joint: height of fitted courses whose faces swell a little (0: rough stones in clay).
export function wall({ A, B, z0 = 0, ztop, thick = .8, batter = .055, inner = .03, holes = [], step = .65, rise = .5, rough = .03, seed = 1, ends = false, joint = 0 }) {
  const L = Math.hypot(B[0] - A[0], B[1] - A[1]), U = [(B[0] - A[0]) / L, (B[1] - A[1]) / L], N = [-U[1], U[0]], face = new Geo(), core = new Geo(); // N points inwards
  const off = (out, z) => out ? batter * Math.max(0, z) : thick - inner * Math.max(0, z);
  const P = (out, u, z, more = 0) => { const o = off(out, z), lo = ends ? 0 : o, U_ = clamp(u, lo, L - lo), k = rough ? rough * (noise((A[0] + U_ * U[0]) / 1.3 + seed * 3.1, (A[1] + U_ * U[1]) / 1.3, z / .9 + (out ? 0 : 7)) + .5 * noise((A[0] + U_ * U[0]) / .5, (A[1] + U_ * U[1]) / .5 + seed, z / .45 + (out ? 0 : 7))) : 0, d = o + (out ? k : -k) + more; return [A[0] + U[0] * U_ + N[0] * d, A[1] + U[1] * U_ + N[1] * d, z]; };
  const wAt = (h, z) => mix(h.w, h.t ?? h.w, clamp((z - h.z0) / (h.z1 - h.z0))), over = holes.map((h, i) => holes.some((q, j) => j !== i && Math.abs(q.u - h.u) < (q.w + h.w) / 2 + .05));
  const make = out => {
    const H = holes.map((h, i) => ({ ...h, i })).filter(h => !h.deep || (h.out ? out : !out)), zs = new Set([z0, ...H.flatMap(h => [h.z0, h.z1])]); let hi = 0; for (let i = 0; i <= 40; i++) hi = Math.max(hi, ztop(L * i / 40)); zs.add(hi);
    let Z = [...zs].filter(z => z >= z0 && z <= hi + 1e-6).sort((a, b) => a - b).filter((z, i, a) => !i || z - a[i - 1] > 1e-4); Z = Z.flatMap((z, i) => { if (!i) return [z]; const a = Z[i - 1], n = Math.max(1, Math.round((z - a) / rise)); return Array.from({ length: n }, (_, k) => mix(a, z, (k + 1) / n)); });
    const edges = H.flatMap(h => [{ h, s: -1, u: h.u - h.w / 2 }, { h, s: 1, u: h.u + h.w / 2 }]).sort((a, b) => a.u - b.u), at = (e, z) => over[e.h.i] ? e.h.u + e.s * e.h.w / 2 : e.h.u + e.s * wAt(e.h, z) / 2;
    const col = [z => 0]; const key = [z => 0, ...edges.map(e => z => at(e, z)), z => L]; for (let i = 1; i < key.length; i++) { const a = key[i - 1], b = key[i], w = b(z0) - a(z0); if (w < 1e-3) { if (i === key.length - 1) col.push(b); continue; } const n = Math.max(1, Math.round(w / step)); for (let k = 1; k <= n; k++) col.push(k === n ? b : z => mix(a(z), b(z), k / n)); }
    const peak = Math.abs(ztop(L / 2) - ztop(0)) > .3 && !H.some(h => Math.abs(h.u - L / 2) < h.w / 2 + .01); if (peak) { let b = 0; for (let i = 1; i < col.length; i++) if (Math.abs(col[i](z0) - L / 2) < Math.abs(col[b](z0) - L / 2)) b = i; if (b && b < col.length - 1 && Math.abs(col[b](z0) - L / 2) < step) col[b] = () => L / 2; }
    const top = col.map(c => ztop(clamp(c(hi), 0, L))), id = new Map(), G = face, pts = [], v = (i, j) => { const k = i * 1000 + j; if (!id.has(k)) { const z = Math.min(Z[j], top[i]), u = col[i](z), p = P(out, u, z), e = .04, a = P(out, u - e, z), b = P(out, u + e, z), c = P(out, u, z - e), d = P(out, u, z + e), s = sub(b, a), t = sub(d, c); let n = [s[1] * t[2] - s[2] * t[1], s[2] * t[0] - s[0] * t[2], s[0] * t[1] - s[1] * t[0]]; let l = Math.hypot(...n); if (l < 1e-9) { n = [-N[0], -N[1], 0]; l = 1; } if (!out) l = -l; id.set(k, G.vert(...p, n[0] / l, n[1] / l, n[2] / l)); } return id.get(k); };
    const q = (a, b, c, d) => out ? G.i.push(a, b, c, a, c, d) : G.i.push(a, c, b, a, d, c), hole = (i, j) => { const z = (Z[j] + Z[j + 1]) / 2, u = (col[i](z) + col[i + 1](z)) / 2; return H.find(h => z > h.z0 && z < h.z1 && Math.abs(u - h.u) < wAt(over[h.i] ? { ...h, t: h.w } : h, z) / 2); };
    for (let i = 0; i + 1 < col.length; i++) for (let j = 0; j + 1 < Z.length; j++) { if (Z[j] >= Math.max(top[i], top[i + 1]) - 1e-6 || hole(i, j)) continue; const a = v(i, j), b = v(i + 1, j), c = v(i + 1, j + 1), d = v(i, j + 1); if (Z[j] >= top[i] - 1e-6) out ? G.i.push(a, b, c) : G.i.push(a, c, b); else if (Z[j] >= top[i + 1] - 1e-6) out ? G.i.push(a, b, d) : G.i.push(a, d, b); else q(a, b, c, d); }
    return { col, Z, top };
  };
  const O = make(true); make(false);
  for (let i = 0; i + 1 < O.col.length; i++) { const u0 = O.col[i](O.top[i]), u1 = O.col[i + 1](O.top[i + 1]); if (u1 - u0 < 1e-4) continue; core.quad(P(true, u0, O.top[i]), P(true, u1, O.top[i + 1]), P(false, u1, O.top[i + 1]), P(false, u0, O.top[i])); }
  if (ends) for (const u of [0, L]) { const n = 5, t = ztop(u); for (let k = 0; k < n; k++) { const a = mix(z0, t, k / n), b = mix(z0, t, (k + 1) / n), q = [P(true, u, a), P(false, u, a), P(false, u, b), P(true, u, b)]; u ? face.quad(...q) : face.quad(...q.reverse()); } }
  holes.forEach((h, i) => { // the sides, the sill and the head of each opening
    const wide = z => over[i] ? h.w : wAt(h, z), n = Math.max(1, Math.round((h.z1 - h.z0) / rise)), first = h.deep ? !!h.out : true, near = (u, z) => P(first, u, z), back = (u, z) => h.deep ? P(first, u, z, h.out ? h.deep : -h.deep) : P(false, u, z), rev = h.deep && !h.out, Q = (a, b, c, d) => rev ? face.quad(d, c, b, a) : face.quad(a, b, c, d);
    for (let k = 0; k < n; k++) { const a = mix(h.z0, h.z1, k / n), b = mix(h.z0, h.z1, (k + 1) / n), l0 = h.u - wide(a) / 2, l1 = h.u - wide(b) / 2, r0 = h.u + wide(a) / 2, r1 = h.u + wide(b) / 2; Q(near(l0, a), back(l0, a), back(l1, b), near(l1, b)); Q(back(r0, a), near(r0, a), near(r1, b), back(r1, b)); if (h.deep) Q(back(l0, a), back(r0, a), back(r1, b), back(l1, b)); }
    const l = h.u - wide(h.z0) / 2, r = h.u + wide(h.z0) / 2, s = h.u - wide(h.z1) / 2, t = h.u + wide(h.z1) / 2; if (h.z0 > z0 + .02) Q(near(l, h.z0), near(r, h.z0), back(r, h.z0), back(l, h.z0)); Q(near(t, h.z1), near(s, h.z1), back(s, h.z1), back(t, h.z1));
  });
  return face.add(core);
}

// A long stone with soft edges, for the heads of doors and windows, pegs and rings.
export function beam(l, w, h, seed = 1, r = .35) { const g = new Geo(), a = seed * 1.7, f = (t, p) => Math.sign(t) * Math.abs(t) ** p; g.sheet(16, 8, (u, v) => { const b = u * Math.PI * 2, c = (v - .5) * Math.PI, x = f(Math.cos(b), r) * f(Math.cos(c), r), y = f(Math.sin(b), r) * f(Math.cos(c), r), z = f(Math.sin(c), r), k = 1 + .05 * noise(x * 2 + a, y * 2, z * 2); return [x * l / 2 * k, y * w / 2 * k, z * h / 2 * k]; }, true); return g; }

// A roof of ichu over a room of long x wide (outer measures), eaves at z = high, ridge at high + up. One side only if `lean`.
export function thatch(long, wide, high, up, { over = .6, gable = .42, thick = .5, seed = 1, light = false, lean = false } = {}) {
  const g = new Geo(), pitch = up / (wide / 2), hx = long / 2 + gable, n = light ? 4 : Math.max(8, Math.round(long / .55)), m = light ? 3 : 14, rows = 6, wood = [];
  for (const s of lean ? [1] : [-1, 1]) {
    const at = (u, v, under) => { const e = (1 - v) * (wide / 2 + over), course = v * rows - Math.floor(v * rows + 1e-6), lip = light || under ? 0 : .13 * (1 - course), x = (u * 2 - 1) * hx, sag = -.10 * Math.sin(u * Math.PI) * v, rag = light || under ? 0 : .05 * noise(x / .35, v * 7 + seed, s) + .07 * noise(x / 1.6, v * 2.3 + seed, s + 4), fringe = v < .001 && !light ? -.10 * Math.abs(noise(x / .22, seed, s)) : 0, z = high + up + thick * .8 - e * pitch + sag + rag * .6 + lip + fringe + (v > .93 ? .06 * (v - .93) / .07 : 0) - (under ? thick * (1.1 + .25 * pitch) : 0); return [x + (light || under ? 0 : .06 * noise(v * 6, seed + s, u > .5 ? 1 : 3)) * (u < .01 || u > .99 ? 1 : 0), s * e, z]; };
    const top = new Geo().sheet(n, m, (u, v) => at(u, v)), low = new Geo().sheet(light ? 1 : Math.round(n / 3), 2, (u, v) => at(u, v, true)); if (s > 0) outward(top); else outward(low); g.add(top).add(low);
    for (let i = 0; i < n; i++) { const a = at(i / n, 0), b = at((i + 1) / n, 0), c = at((i + 1) / n, 0, true), d = at(i / n, 0, true); s > 0 ? g.quad(b, a, d, c) : g.quad(a, b, c, d); }
    for (const u of [0, 1]) for (let j = 0; j < m; j++) { const a = at(u, j / m), b = at(u, (j + 1) / m), c = at(u, (j + 1) / m, true), d = at(u, j / m, true); (s > 0) === (u > 0) ? g.quad(a, b, c, d) : g.quad(d, c, b, a); }
    if (!light) { const k = Math.max(3, Math.round(long / 1.3)); for (let i = 0; i <= k; i++) { const u = .06 + .88 * i / k, a = at(u, .10, true), b = at(u, .985, true); wood.push([[[a[0], a[1], a[2] - .06], [b[0], b[1], b[2] - .06]], [.065, .05], 5]); } for (const v of [.3, .55, .8]) { const a = at(.01, v, true), b = at(.99, v, true); wood.push([[[a[0], a[1], a[2] - .15], [b[0], b[1], b[2] - .15]], .05, 5]); } }
  }
  const rope = []; if (!light) for (let i = 0, k = Math.round(long / 1.1); i <= k; i++) { const x = (i / k * 2 - 1) * (hx - .15); rope.push([[[x, -.42, high + up + thick * .8 - .42 * pitch + .17], [x + .03, 0, high + up + thick * .8 + .13], [x, .42, high + up + thick * .8 - .42 * pitch + .17]], .022, 4]); }
  return { roof: g, wood: bars(wood), rope: bars(rope) };
}
