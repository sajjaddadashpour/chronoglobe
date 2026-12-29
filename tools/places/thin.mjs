// Fewer triangles for a shape whose fine detail is in its pictures:  node tools/places/thin.mjs corners.f32 triangles.u32 9000 out.u32
// (used by pieces.py; plain binary files). Corners keep their numbers and their places in the pictures; only the triangles between them change.
import { readFileSync, writeFileSync } from 'node:fs';
import { MeshoptSimplifier as S } from '../vendor/meshopt_simplifier.mjs';
const [corners, triangles, most, out, least = .04] = process.argv.slice(2), whole = f => { const b = readFileSync(f); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength); };
await S.ready; const p = new Float32Array(whole(corners)), t = new Uint32Array(whole(triangles)), [index, off] = S.simplify(t, p, 3, Math.min(+most * 3, t.length), +least / S.getScale(p, 3)); // never more than 4 cm off (or the last number given, in metres), even if more triangles stay
writeFileSync(out, new Uint8Array(index.buffer, index.byteOffset, index.byteLength)); console.log(`${t.length / 3} triangles -> ${index.length / 3}, at most ${(off * S.getScale(p, 3) * 1000).toFixed(0)} mm off`);
