// Make a model small for the way to the visitor, and open it again for our own tools.
//   node tools/places/pack.mjs file.glb ...            packs each file in place (a packed file is left alone)
//   node tools/places/pack.mjs --open in.glb out.glb   the plain model again, for bake.py
// The shapes stay whole: nothing is left out or simplified. Positions are rounded to a millimetre, corners are put in an order
// that repeats itself, and meshoptimizer (MIT, tools/vendor and public/vendor/three/libs) stores what is left. Browsers open it
// through GLTFLoader (EXT_meshopt_compression). Every attribute, name and extra is kept.
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { MeshoptEncoder as E } from '../vendor/meshopt_encoder.mjs';
import { MeshoptDecoder as D } from '../../public/vendor/three/libs/meshopt_decoder.mjs';
await Promise.all([E.ready, D.ready]);

const KIND = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array }, WIDE = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }, EXT = 'EXT_meshopt_compression';
const parse = b => { const n = b.readUInt32LE(12); return [JSON.parse(b.subarray(20, 20 + n)), b.subarray(28 + n)]; };
const write = (j, chunks) => { let J = Buffer.from(JSON.stringify(j)); J = Buffer.concat([J, Buffer.alloc((4 - J.length % 4) % 4, 32)]); const B = Buffer.concat(chunks), h = Buffer.alloc(20), k = Buffer.alloc(8); h.write('glTF'); h.writeUInt32LE(2, 4); h.writeUInt32LE(28 + J.length + B.length, 8); h.writeUInt32LE(J.length, 12); h.write('JSON', 16); k.writeUInt32LE(B.length, 0); k.write('BIN\0', 4); return Buffer.concat([h, J, k, B]); };
// how finely decimals are kept: steps of 2^-n
const FINE = { POSITION: 10, TEXCOORD_0: 14, TEXCOORD_1: 15, TRANSLATION: 10, ROTATION: 14, SCALE: 12 };

export const packed = b => !!parse(b)[0].extensionsUsed?.includes(EXT);
export function pack(bytes) {
  const [j, B] = parse(bytes); if (j.extensionsUsed?.includes(EXT)) return bytes; const views = [], chunks = [], done = new Map(); let off = 0, plain = 0;
  const read = i => { const a = j.accessors[i], v = j.bufferViews[a.bufferView], T = KIND[a.componentType], w = WIDE[a.type], s = v.byteStride || T.BYTES_PER_ELEMENT * w, o = (v.byteOffset || 0) + (a.byteOffset || 0), out = new T(a.count * w), raw = new Uint8Array(out.buffer), n = T.BYTES_PER_ELEMENT * w; for (let k = 0; k < a.count; k++) raw.set(B.subarray(o + k * s, o + k * s + n), k * n); return out; };
  const keep = (data, stride, count, mode, filter) => { const pad = (4 - data.length % 4) % 4; chunks.push(Buffer.from(data), Buffer.alloc(pad)); const size = stride * count; views.push({ buffer: 1, byteOffset: plain, byteLength: size, ...(mode === 'ATTRIBUTES' && filter !== null ? { byteStride: stride } : {}), extensions: { [EXT]: { buffer: 0, byteOffset: off, byteLength: data.length, byteStride: stride, count, mode, ...(filter ? { filter } : {}) } } }); off += data.length + pad; plain += size + (4 - size % 4) % 4; return views.length - 1; };
  // one list of values, in a new order if the corners were renumbered
  const store = (i, name, map, count) => {
    const a = j.accessors[i], src = read(i), w = WIDE[a.type], T = KIND[a.componentType], n = count ?? a.count, wide = T === Float32Array ? w : Math.ceil(w * T.BYTES_PER_ELEMENT / 4) * 4 / T.BYTES_PER_ELEMENT, d = new T(n * wide); for (let k = 0; k < a.count; k++) { const r = map ? map[k] : k; if (r < n) for (let q = 0; q < w; q++) d[r * wide + q] = src[k * w + q]; }
    let bytes = new Uint8Array(d.buffer), filter; if (T === Float32Array) { const fine = FINE[name] ?? 14; let top = 0; for (const v of d) top = Math.max(top, Math.abs(v)); const bits = Math.ceil(Math.log2(Math.max(top, 1e-6) * 2 ** fine + 1)) + 1; if (bits <= 24 && n > 1) { bytes = E.encodeFilterExp(d, n, w * 4, Math.max(2, bits), 'SharedComponent'); filter = 'EXPONENTIAL'; } } // too far away for that: kept as it is
    a.count = n; a.bufferView = keep(E.encodeVertexBuffer(bytes, n, wide * T.BYTES_PER_ELEMENT), wide * T.BYTES_PER_ELEMENT, n, 'ATTRIBUTES', filter); delete a.byteOffset;
    if (a.min && T === Float32Array) { const back = new Uint8Array(bytes.length); D.decodeGltfBuffer(back, n, w * 4, E.encodeVertexBuffer(bytes, n, w * 4), 'ATTRIBUTES', filter || 'NONE'); const f = new Float32Array(back.buffer); a.min = a.min.map((_, q) => { let m = Infinity; for (let k = q; k < f.length; k += w) m = Math.min(m, f[k]); return m; }); a.max = a.max.map((_, q) => { let m = -Infinity; for (let k = q; k < f.length; k += w) m = Math.max(m, f[k]); return m; }); }
  };
  for (const { primitives } of j.meshes) for (const p of primitives) {
    if (done.has(p.indices)) continue; done.set(p.indices, 1); const I = Uint32Array.from(read(p.indices)), names = Object.entries(p.attributes), total = j.accessors[p.attributes.POSITION].count, [map, count] = E.reorderMesh(I, true, true); for (const [name, i] of names) store(i, name, map, count);
    const a = j.accessors[p.indices], size = count > 65535 ? 4 : 2, raw = size === 4 ? I : Uint16Array.from(I); a.componentType = size === 4 ? 5125 : 5123; delete a.byteOffset; a.bufferView = keep(E.encodeIndexBuffer(new Uint8Array(raw.buffer), I.length, size), size, I.length, 'TRIANGLES', null); if (total < count) throw new Error('corners appeared from nowhere');
  }
  const first = new Map(); // a tree is wood, leaves and fruit, near and far: each part names the same spots, so they are kept once
  for (const n of j.nodes) { const g = n.extensions?.EXT_mesh_gpu_instancing?.attributes; if (g) for (const [name, i] of Object.entries(g)) { if (done.has('i' + i)) continue; done.set('i' + i, 1); const d = read(i), key = name + createHash('sha1').update(new Uint8Array(d.buffer, d.byteOffset, d.byteLength)).digest('hex'), old = first.get(key); if (old !== undefined) { j.accessors[i] = { ...j.accessors[old] }; g[name] = old; continue; } first.set(key, i); store(i, name); const v = views[views.length - 1]; if (v.byteStride) delete v.byteStride; } }
  j.bufferViews = views; j.buffers = [{ byteLength: off }, { byteLength: plain, extensions: { [EXT]: { fallback: true } } }]; for (const k of ['extensionsUsed', 'extensionsRequired']) j[k] = [...new Set([...(j[k] || []), EXT])]; return write(j, chunks);
}
export function open(bytes) {
  const [j, B] = parse(bytes); if (!j.extensionsUsed?.includes(EXT)) return bytes; const chunks = []; let off = 0;
  j.bufferViews = j.bufferViews.map(v => { const e = v.extensions[EXT], out = new Uint8Array(Math.ceil(e.count * e.byteStride / 4) * 4); D.decodeGltfBuffer(out.subarray(0, e.count * e.byteStride), e.count, e.byteStride, B.subarray(e.byteOffset, e.byteOffset + e.byteLength), e.mode, e.filter || 'NONE'); chunks.push(Buffer.from(out)); const { extensions, ...rest } = v, r = { ...rest, buffer: 0, byteOffset: off }; off += out.length; return r; });
  j.buffers = [{ byteLength: off }]; for (const k of ['extensionsUsed', 'extensionsRequired']) { j[k] = j[k].filter(x => x !== EXT); if (!j[k].length) delete j[k]; } return write(j, chunks);
}

if (import.meta.url === pathToFileURL(process.argv[1] || '').href) {
  const a = process.argv.slice(2); if (!a.length) { console.error('usage: node tools/places/pack.mjs file.glb ... | --open in.glb out.glb'); process.exit(2); }
  if (a[0] === '--open') writeFileSync(a[2], open(readFileSync(a[1]))); else for (const f of a) { const b = readFileSync(f), c = pack(b); writeFileSync(f, c); console.log(f, `${(b.length / 1e6).toFixed(2)} MB`, '->', `${(c.length / 1e6).toFixed(2)} MB`); }
}
