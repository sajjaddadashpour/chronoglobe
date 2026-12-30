// A lighter crowd: fewer triangles in the near shapes of a packed file of figures, which keep their pictures, normals and outline.
//   node tools/places/slim.mjs public/places/<slug>/people.glb .75 [in place; .75 = the part of the triangles that stays; at most 4 mm off]
// Shapes called *_far are left alone. Run it once, on a file just made: on a file slimmed before, it slims again.
import { readFileSync, writeFileSync } from 'node:fs';
import { MeshoptEncoder as E } from '../vendor/meshopt_encoder.mjs';
import { MeshoptSimplifier as S } from '../vendor/meshopt_simplifier.mjs';
import { MeshoptDecoder as D } from '../../public/vendor/three/libs/meshopt_decoder.mjs';
await Promise.all([E.ready, D.ready, S.ready]);
const [file, part = .75, most = .004] = process.argv.slice(2), b = readFileSync(file), n = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + n)), B = b.subarray(28 + n), X = 'EXT_meshopt_compression';
const KIND = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array }, WIDE = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };
const users = new Map(); for (const a of j.accessors) users.set(a.bufferView, (users.get(a.bufferView) || 0) + 1);
const raw = i => { const v = j.bufferViews[i], e = v.extensions?.[X]; if (!e) throw new Error('not a packed file'); const o = new Uint8Array(e.count * e.byteStride); D.decodeGltfBuffer(o, e.count, e.byteStride, B.subarray(e.byteOffset, e.byteOffset + e.byteLength), e.mode, e.filter || 'NONE'); return o; };
const fresh = new Map(); let was = 0, now = 0;
for (const m of j.meshes) for (const p of m.primitives) {
  const ia = j.accessors[p.indices]; if (m.name.endsWith('_far')) continue; const views = [p.indices, ...Object.values(p.attributes)].map(i => j.accessors[i].bufferView); if (views.some(v => users.get(v) > 1) || Object.values(p.attributes).some(i => j.accessors[i].byteOffset)) throw new Error(`${m.name}: shares its lists`);
  const I = Uint32Array.from(new KIND[ia.componentType](raw(ia.bufferView).buffer, 0, ia.count)), pa = j.accessors[p.attributes.POSITION], pr = raw(pa.bufferView), st = j.bufferViews[pa.bufferView].extensions[X].byteStride, T = KIND[pa.componentType], k = st / T.BYTES_PER_ELEMENT, Q = new T(pr.buffer), P = new Float32Array(pa.count * 3), node = j.nodes.find(d => j.meshes[d.mesh] === m), one = pa.normalized ? 32767 : 1, sc = node?.scale?.[0] ?? 1;
  for (let i = 0; i < pa.count; i++) for (let q = 0; q < 3; q++) P[i * 3 + q] = Q[i * k + q] / one * sc;
  const na = j.accessors[p.attributes.NORMAL], nr = new Int8Array(raw(na.bufferView).buffer), ns = j.bufferViews[na.bufferView].extensions[X].byteStride, W = new Float32Array(pa.count * 3); for (let i = 0; i < pa.count; i++) for (let q = 0; q < 3; q++) W[i * 3 + q] = nr[i * ns + q] / 127;
  const [out, off] = S.simplifyWithAttributes(I, P, 3, W, 3, [.25, .25, .25], null, Math.floor(I.length * part / 3) * 3, +most / S.getScale(P, 3)), index = Uint32Array.from(out), [map, count] = E.reorderMesh(index, true, true);
  was += I.length / 3; now += index.length / 3; console.log(m.name, I.length / 3, '->', index.length / 3, `${(off * S.getScale(P, 3) * 1000).toFixed(1)} mm`);
  for (const i of Object.values(p.attributes)) { const a = j.accessors[i], v = j.bufferViews[a.bufferView], e = v.extensions[X], s = e.byteStride, r = raw(a.bufferView), o = new Uint8Array(count * s); for (let c = 0; c < a.count; c++) if (map[c] < count) o.set(r.subarray(c * s, c * s + s), map[c] * s); fresh.set(a.bufferView, [E.encodeVertexBuffer(o, count, s), count, s]); a.count = count; delete e.filter; }
  const s = count > 65535 ? 4 : 2, o = s === 4 ? index : Uint16Array.from(index); ia.componentType = s === 4 ? 5125 : 5123; ia.count = index.length; fresh.set(ia.bufferView, [E.encodeIndexBuffer(new Uint8Array(o.buffer), index.length, s), index.length, s]);
}
let off = 0, plain = 0; const chunks = []; j.bufferViews.forEach((v, i) => { const e = v.extensions[X], f = fresh.get(i), d = Buffer.from(f ? f[0] : B.subarray(e.byteOffset, e.byteOffset + e.byteLength)); if (f) { e.count = f[1]; e.byteStride = f[2]; v.byteLength = f[1] * f[2]; } e.byteOffset = off; e.byteLength = d.length; v.byteOffset = plain; plain += Math.ceil(v.byteLength / 4) * 4; const pad = (4 - d.length % 4) % 4; chunks.push(d, Buffer.alloc(pad)); off += d.length + pad; });
j.buffers[0].byteLength = off; if (j.buffers[1]) j.buffers[1].byteLength = plain;
let J = Buffer.from(JSON.stringify(j)); J = Buffer.concat([J, Buffer.alloc((4 - J.length % 4) % 4, 32)]); const body = Buffer.concat(chunks), h = Buffer.alloc(20), t = Buffer.alloc(8); h.write('glTF'); h.writeUInt32LE(2, 4); h.writeUInt32LE(28 + J.length + body.length, 8); h.writeUInt32LE(J.length, 12); h.write('JSON', 16); t.writeUInt32LE(body.length, 0); t.write('BIN\0', 4);
writeFileSync(file, Buffer.concat([h, J, t, body])); console.log(`${was} triangles -> ${now}, ${(b.length / 1e6).toFixed(2)} MB -> ${((28 + J.length + body.length) / 1e6).toFixed(2)} MB`);
