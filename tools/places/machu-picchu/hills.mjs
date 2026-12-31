// The mountains as triangles: hills.glb, one land that all three times of Machu Picchu share, and small/hills.glb for phones. relief.py runs this.
//   node hills.mjs <folder with heights> <half widths and steps> <box of the town> <where to write>
// Three squares, each inside the next wider and coarser one. What nobody can see is left out, and so is every corner that no eye would miss
// (meshoptimizer). Only places are kept: slope and light are in relief.webp, which is finer than the triangles.
import { readFileSync, writeFileSync } from 'node:fs';
import { MeshoptSimplifier as S } from '../../vendor/meshopt_simplifier.mjs';
import { pack } from '../pack.mjs';

const [dir, levels, box, out] = [process.argv[2], JSON.parse(process.argv[3]), JSON.parse(process.argv[4]), process.argv[5]], [x0, x1, y0, y1] = box;
await S.ready;
const pad = (b, v = 0) => Buffer.concat([b, Buffer.alloc((4 - b.length % 4) % 4, v)]);
for (const [name, near, far, faults] of [['hills.glb', 12, 60, [1.1, 4.5, 24]], ['small/hills.glb', 12, 60, [2.6, 10, 45]]]) {
  const j = { asset: { version: '2.0', generator: 'hills.mjs' }, scene: 0, scenes: [{ nodes: [] }], nodes: [], meshes: [], accessors: [], bufferViews: [], buffers: [], extensionsUsed: ['KHR_mesh_quantization'], extensionsRequired: ['KHR_mesh_quantization'] }, bin = []; let off = 0, sum = 0;
  const put = (a, target) => { const b = pad(Buffer.from(a.buffer, a.byteOffset, a.byteLength)); j.bufferViews.push({ buffer: 0, byteOffset: off, byteLength: a.byteLength, target, ...(target === 34962 ? { byteStride: 8 } : {}) }); bin.push(b); off += b.length; return j.bufferViews.length - 1; };
  levels.forEach(([r, st], k) => {
    const n = 2 * r / st + 1, H = new Float32Array(readFileSync(`${dir}/h${k}`).buffer.slice(0)), V = new Uint8Array(readFileSync(`${dir}/s${k}`)), P = new Float32Array(n * n * 3), lock = new Uint8Array(n * n), inner = k ? levels[k - 1][0] : 0;
    for (let b = 0; b < n; b++) for (let a = 0; a < n; a++) {
      const i = b * n + a, x = -r + a * st, y = -r + b * st, core = Math.max(x0 - x, x - x1, y0 - y, y - y1), m = Math.max(Math.abs(x), Math.abs(y));
      let z = H[i]; if (!k && core < -.5) z -= 1.2; if (k && m < inner - st) z -= Math.min(1, (inner - st - m) / (3 * st)) * st * .9; // under the finer land lies the coarser one, out of sight
      if (!k && core < near) lock[i] = 1; P.set([x, z, -y], i * 3);
    }
    const I = []; for (let b = 0; b < n - 1; b++) for (let a = 0; a < n - 1; a++) {
      const x = -r + a * st, y = -r + b * st, p = b * n + a, q = p + 1, s = p + n, t = s + 1; if (!(V[p] | V[q] | V[s] | V[t])) continue;
      if (k ? Math.max(Math.abs(x + st / 2), Math.abs(y + st / 2)) < inner * .93 - st : x > x0 + 4 && x + st < x1 - 4 && y > y0 + 4 && y + st < y1 - 4) continue;
      Math.abs(H[p] - H[t]) < Math.abs(H[q] - H[s]) ? I.push(p, q, t, p, t, s) : I.push(p, q, s, q, t, s);
    }
    const [J] = S.simplifyWithAttributes(Uint32Array.from(I), P, 3, new Float32Array(n * n), 1, [0], lock, 3, faults[k], ['ErrorAbsolute', 'Prune']);
    const map = new Map(), L = J.map(i => { if (!map.has(i)) map.set(i, map.size); return map.get(i); }), Q = new Int16Array(map.size * 4), unit = (r + 1) / 32767; for (const [i, o] of map) for (let c = 0; c < 3; c++) Q[o * 4 + c] = Math.round(P[i * 3 + c] / unit);
    const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < Q.length; i += 4) for (let c = 0; c < 3; c++) { lo[c] = Math.min(lo[c], Q[i + c]); hi[c] = Math.max(hi[c], Q[i + c]); }
    const v = put(Q, 34962), w = put(L, 34963), A = j.accessors.length; j.accessors.push({ bufferView: v, componentType: 5122, count: map.size, type: 'VEC3', min: lo, max: hi }, { bufferView: w, componentType: 5125, count: L.length, type: 'SCALAR' });
    j.meshes.push({ primitives: [{ attributes: { POSITION: A }, indices: A + 1 }] }); j.scenes[0].nodes.push(k); j.nodes.push({ mesh: k, name: 'hills' + k, scale: [unit, unit, unit] }); sum += L.length / 3; console.log(name, r, map.size, 'corners', L.length / 3, 'triangles');
  });
  j.buffers = [{ byteLength: off }]; const J = pad(Buffer.from(JSON.stringify(j)), 32), B = Buffer.concat(bin), h = Buffer.alloc(20), t = Buffer.alloc(8); h.write('glTF'); h.writeUInt32LE(2, 4); h.writeUInt32LE(28 + J.length + B.length, 8); h.writeUInt32LE(J.length, 12); h.write('JSON', 16); t.writeUInt32LE(B.length, 0); t.write('BIN\0', 4);
  writeFileSync(`${out}/${name}`, pack(Buffer.concat([h, J, t, B])));
}
