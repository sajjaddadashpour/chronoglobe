// What rain, splashing mud, sun and hands do to a plain wall. A wall drawn from boxes looks new and the same all over, because its surface repeats and
// knows nothing of the ground or of the sky. Here every corner of a wall learns, while a place opens, how high it lies above the ground and how far
// below the top of its own building. The picture then lays damp and mud along the foot, rain marks under the edge, bleached tops, fallen plaster and slow
// changes of tone (WEATHER in render.mjs). Nothing is added to the download. A place asks for it in site.json: view.weather, material by material.
import { BufferAttribute, DataUtils, Matrix4, Vector3 } from 'three';

const CELL = 1.6, half = v => DataUtils.toHalfFloat(Math.max(-60, Math.min(60, v)));

// The height of the drawn ground at a spot (x to the east, y to the north), or null outside its map.
export function lie({ xs, ys, h }) {
  const find = (a, v) => { let i = 0, j = a.length - 1; if (v < a[0] || v > a[j]) return -1; while (j - i > 1) { const m = (i + j) >> 1; a[m] <= v ? i = m : j = m; } return i; };
  return (x, y) => { const i = find(xs, x), j = find(ys, y); if (i < 0 || j < 0) return null; const u = (x - xs[i]) / (xs[i + 1] - xs[i]), v = (y - ys[j]) / (ys[j + 1] - ys[j]), n = xs.length, q = (a, b) => Array.isArray(h[b]) ? h[b][a] : h[b * n + a]; return (q(i, j) * (1 - u) + q(i + 1, j) * u) * (1 - v) + (q(i, j + 1) * (1 - u) + q(i + 1, j + 1) * u) * v; };
}

// parts: the meshes to weather. ground(x, y): see lie(). Gives each geometry `rise`: metres above the ground, metres below the top.
export function weather(parts, ground) {
  const tops = new Map(), key = (x, z) => Math.floor(x / CELL) * 73856093 ^ Math.floor(z / CELL) * 19349663, single = parts.filter(m => !m.isInstancedMesh);
  for (const m of single) { const P = m.geometry.attributes.position; for (let i = 0; i < P.count; i++) { const k = key(P.getX(i), P.getZ(i)), y = P.getY(i); if (!(tops.get(k) >= y)) tops.set(k, y); } }
  const give = (g, at) => { if (g.attributes.rise) return; const P = g.attributes.position, H = new Uint16Array(P.count * 2); for (let i = 0; i < P.count; i++) { const [up, down] = at(P.getX(i), P.getY(i), P.getZ(i)); H[i * 2] = half(up); H[i * 2 + 1] = half(down); } const a = new BufferAttribute(H, 2); a.isFloat16BufferAttribute = true; g.setAttribute('rise', a); };
  for (const m of single) give(m.geometry, (x, y, z) => { let top = y; for (const [a, b] of [[0, 0], [CELL, 0], [-CELL, 0], [0, CELL], [0, -CELL]]) { const t = tops.get(key(x + a, z + b)); if (t > top && t - y < 40) top = t; } const h = ground(x, -z); return [h === null ? 50 : y - h, top - y]; });
  // copies of one shape share their corners: how they stand in the ground is measured at the first copy
  for (const m of parts) if (m.isInstancedMesh) { const g = m.geometry; if (g.attributes.rise) continue; g.computeBoundingBox(); const M = new Matrix4().fromArray(m.userData.M || m.instanceMatrix.array), p = new Vector3().setFromMatrixPosition(M), s = new Vector3().setFromMatrixScale(M).y, h = ground(p.x, -p.z), off = h === null ? 0 : p.y - h, top = g.boundingBox.max.y; give(g, (x, y) => [y * s + off, (top - y) * s]); }
}
