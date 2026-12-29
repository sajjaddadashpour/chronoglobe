// The map of the ground that public/places/nature.mjs reads: how bare, how wet, how grown and how stony every spot is.
//   S.nature = chart([x0, y0, x1, y1], step, (x, y) => [bare, wet, growth, shingle])      each from 0 to 1, in a place's model.mjs
// build.mjs writes it as nature-<phase>.bin.gz. bare: trodden or open soil. wet: .3 is damp, above .5 puddles stand in the mud and
// sedge replaces grass. growth: how high it grows, 0 where nothing may grow (houses, floors, water). shingle: beach stones.
import { gzipSync } from 'node:zlib';

export const chart = ([x0, y0, x1, y1], step, at) => ({ x0, y0, step, w: Math.round((x1 - x0) / step), h: Math.round((y1 - y0) / step), at });
export function written({ x0, y0, step, w, h, at }) {
  const n = w * h, b = Buffer.alloc(24 + n * 4); [x0, y0, step].forEach((v, i) => b.writeFloatLE(v, i * 4)); b.writeUInt32LE(w, 12); b.writeUInt32LE(h, 16);
  for (let j = 0; j < h; j++) { const last = [0, 0, 0, 0]; for (let i = 0; i < w; i++) at(x0 + (i + .5) * step, y0 + (j + .5) * step).forEach((v, c) => { const q = Math.round(Math.max(0, Math.min(1, v)) * 63) * 4; b[24 + c * n + j * w + i] = q - last[c] & 255; last[c] = q; }); } // 64 steps are enough: the viewer breaks every border with noise
  return gzipSync(b, { level: 9 });
}
