// Hair and straw. A shape gets thousands of single strands that grow out of its skin, each with a tone of its own. They are worked
// out while a place opens, so a coat of hair or a thatched roof adds nothing to the download.
//   material: { …, strands: { n, long, wide, … } }       in a place's model.mjs: straw that runs down a roof
//   view.fur: { shape: { n, long, wide, … } }            in site.json: the coat of a sculpted animal (its head looks towards +x)
// n: strands to the square metre; long, wide: metres; lift: how far the tips stand off (0 flat, 1 upright); stray: how much they
// scatter; tone: [darkest, palest]; blunt: true for cut straw, which keeps its width to the end; mane: [darkness below which the
// skin carries a crest, how many times longer it is there]; clear: metres above the ground without hair (hooves); nose: no hair beyond this x.
import * as THREE from 'three';

export function comb(geometry, set, { matrix = null, less = 1 } = {}) {
  const { n: many, long, wide, lift = .3, stray = .25, tone = [.6, 1.35], blunt = false, mane = null, clear = -1e9, nose = 1e9, down = false } = set, A = geometry.attributes, P = A.position, N = A.normal, C = A.paint, I = geometry.index.array, n = P.count;
  let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, v = new THREE.Vector3(), M = matrix, Q = M && new THREE.Matrix3().getNormalMatrix(M), pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), dye = new Float32Array(n * 4);
  for (let i = 0; i < n; i++) { v.fromBufferAttribute(P, i); if (M) v.applyMatrix4(M); v.toArray(pos, i * 3); v.fromBufferAttribute(N, i); if (M) v.applyMatrix3(Q).normalize(); v.toArray(nor, i * 3); for (let k = 0; k < 4; k++) dye[i * 4 + k] = C ? C.getComponent(i, k) : k < 3 ? .82 : 1; }
  const T = I.length / 3, sum = new Float64Array(T); let area = 0; for (let t = 0; t < T; t++) { const [a, b, c] = [I[t * 3] * 3, I[t * 3 + 1] * 3, I[t * 3 + 2] * 3], u = [0, 1, 2].map(k => pos[b + k] - pos[a + k]), w = [0, 1, 2].map(k => pos[c + k] - pos[a + k]); area += Math.hypot(u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]) / 2; sum[t] = area; }
  const count = Math.round(area * many * less), S = [], SN = [], SC = [], SI = [], p = [0, 0, 0], m = [0, 0, 0], c = [0, 0, 0, 0], corners = blunt ? 4 : 3;
  for (let i = 0; i < count; i++) {
    const r = (i + rnd()) / count * area; let lo = 0, hi = T - 1; while (lo < hi) { const q = (lo + hi) >> 1; if (sum[q] < r) lo = q + 1; else hi = q; }
    let a = rnd(), b = rnd(); if (a + b > 1) { a = 1 - a; b = 1 - b; } const K = [1 - a - b, a, b], V = [I[lo * 3], I[lo * 3 + 1], I[lo * 3 + 2]]; p.fill(0); m.fill(0); c.fill(0); for (let j = 0; j < 3; j++) { for (let k = 0; k < 3; k++) { p[k] += K[j] * pos[V[j] * 3 + k]; m[k] += K[j] * nor[V[j] * 3 + k]; } for (let k = 0; k < 4; k++) c[k] += K[j] * dye[V[j] * 4 + k]; }
    if (p[1] < clear || p[0] > nose || (down && m[1] < -.2)) continue; const l = Math.hypot(...m) || 1; for (let k = 0; k < 3; k++) m[k] /= l;
    // which way it lies: down a roof, or back and down along a body; always along the skin
    let d = down ? [0, -1, 0] : [-.85, -.42, 0]; d = d.map(e => e + (rnd() - .5) * 2 * stray); const o = d[0] * m[0] + d[1] * m[1] + d[2] * m[2]; d = d.map((e, k) => e - o * m[k]); const D = Math.hypot(...d) || 1; d = d.map(e => e / D);
    let L = long * (.55 + .75 * rnd()), up = lift * (.5 + rnd()); if (mane && c[0] < mane[0] && m[1] > .1) { L *= mane[1]; up = Math.max(up, .55); }
    const s = [d[1] * m[2] - d[2] * m[1], d[2] * m[0] - d[0] * m[2], d[0] * m[1] - d[1] * m[0]], w = wide * (.6 + .8 * rnd()) * .5, tip = d.map((e, k) => p[k] + (e + m[k] * up) * L + (rnd() - .5) * stray * .2 * L), h = tone[0] + (tone[1] - tone[0]) * rnd(), root = blunt ? h * .8 : h * .62, at = n + S.length / 3, side = (rnd() - .5) * .9, q = m.map((e, k) => e + s[k] * side);
    const put = (x, sign, k, shade) => { S.push(x[0] + s[0] * w * sign * k, x[1] + s[1] * w * sign * k, x[2] + s[2] * w * sign * k); SN.push(q[0] + s[0] * sign * .35, q[1] + s[1] * sign * .35, q[2] + s[2] * sign * .35); SC.push(c[0] * shade, c[1] * shade, c[2] * shade, c[3]); };
    put(p, -1, 1, root); put(p, 1, 1, root); if (blunt) { put(tip, -1, .8, h); put(tip, 1, .8, h); SI.push(at, at + 1, at + 3, at, at + 3, at + 2); } else { put(tip, 0, 0, h * 1.12); SI.push(at, at + 1, at + 2); }
  }
  const join = (a, b) => { const o = new Float32Array(a.length + b.length); o.set(a); o.set(b, a.length); return o; }, g = new THREE.BufferGeometry(), J = new Uint32Array(I.length + SI.length); J.set(I); J.set(SI, I.length);
  g.setAttribute('position', new THREE.BufferAttribute(join(pos, S), 3)); g.setAttribute('normal', new THREE.BufferAttribute(join(nor, SN), 3)); g.setAttribute('paint', new THREE.BufferAttribute(join(dye, SC), 4)); g.setIndex(new THREE.BufferAttribute(J, 1)); g.computeBoundingSphere(); return g;
}
