// Geometry helpers for 3D places: plan measurements in, glTF binary and a walking map out. No dependencies.
// Plan axes: x = plan east, y = plan north, z = up, in metres. glTF is y-up, so (x, y, z) is written as (x, z, -y).

export class Geo {
  constructor() { this.p = []; this.n = []; this.i = []; }
  vert(x, y, z, nx, ny, nz) { this.p.push(x, z, -y); this.n.push(nx, nz, -ny); return this.p.length / 3 - 1; }
  tri(a, b, c) {
    const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
    const n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...n) || 1;
    const k = [a, b, c].map(q => this.vert(...q, n[0] / l, n[1] / l, n[2] / l)); this.i.push(...k); return this;
  }
  quad(a, b, c, d) {
    const u = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], v = [d[0] - b[0], d[1] - b[1], d[2] - b[2]];
    const n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...n) || 1;
    const k = [a, b, c, d].map(q => this.vert(...q, n[0] / l, n[1] / l, n[2] / l)); this.i.push(k[0], k[1], k[2], k[0], k[2], k[3]); return this;
  }
  box(x0, x1, y0, y1, z0, z1) {
    if (x1 - x0 < 1e-4 || y1 - y0 < 1e-4 || z1 - z0 < 1e-4) return this;
    const P = (x, y, z) => [x, y, z];
    this.quad(P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1));
    this.quad(P(x0, y1, z0), P(x1, y1, z0), P(x1, y0, z0), P(x0, y0, z0));
    this.quad(P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1));
    this.quad(P(x1, y1, z0), P(x0, y1, z0), P(x0, y1, z1), P(x1, y1, z1));
    this.quad(P(x0, y1, z0), P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1));
    this.quad(P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1));
    return this;
  }
  // Upright prism over a plan polygon (any winding).
  prism(poly, z0, z1) {
    const area = poly.reduce((s, a, i) => { const b = poly[(i + 1) % poly.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0);
    const q = area < 0 ? [...poly].reverse() : poly;
    q.forEach((a, i) => { const b = q[(i + 1) % q.length]; this.quad([...a, z0], [...b, z0], [...b, z1], [...a, z1]); });
    for (const [a, b, c] of earcut(q)) this.tri([...a, z1], [...b, z1], [...c, z1]);
    return this;
  }
  // Shape in (u, z) extruded along the third axis: axis 'x' draws u along x and gives it depth in y.
  slab(shape, axis, d0, d1) {
    const area = shape.reduce((s, a, i) => { const b = shape[(i + 1) % shape.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0);
    const q = area < 0 ? [...shape].reverse() : shape, f = axis === 'x' ? (u, z, d) => [u, d, z] : (u, z, d) => [-d, u, z];
    const T = earcut(q);
    for (const [a, b, c] of T) { this.tri(f(...a, d0), f(...b, d0), f(...c, d0)); this.tri(f(...c, d1), f(...b, d1), f(...a, d1)); }
    q.forEach((a, i) => { const b = q[(i + 1) % q.length]; this.quad(f(...b, d0), f(...a, d0), f(...a, d1), f(...b, d1)); });
    return this;
  }
  // Turned shape: profile is [radius, z] from bottom to top. wave(angle) scales the radius (for flutes).
  lathe(profile, seg, wave) {
    const ring = profile.map(([r, z]) => Array.from({ length: seg }, (_, s) => { const a = s / seg * Math.PI * 2, k = r * (wave ? wave(s) : 1); return [Math.cos(a) * k, Math.sin(a) * k, z]; }));
    for (let r = 0; r + 1 < ring.length; r++) for (let s = 0; s < seg; s++) {
      const t = (s + 1) % seg, a = ring[r][s], b = ring[r][t], c = ring[r + 1][t], d = ring[r + 1][s];
      if (wave) { this.quad(a, b, c, d); continue; }
      const dz = profile[r + 1][1] - profile[r][1], dr = profile[r + 1][0] - profile[r][0], l = Math.hypot(dz, dr) || 1;
      const N = q => { const h = Math.hypot(q[0], q[1]) || 1; return [q[0] / h * dz / l, q[1] / h * dz / l, -dr / l]; };
      const A = profile[r][0] > 1e-6 ? a : d, k = [this.vert(...a, ...N(A)), this.vert(...b, ...N(profile[r][0] > 1e-6 ? b : c)), this.vert(...c, ...N(profile[r + 1][0] > 1e-6 ? c : b)), this.vert(...d, ...N(profile[r + 1][0] > 1e-6 ? d : a))];
      this.i.push(k[0], k[1], k[2], k[0], k[2], k[3]);
    }
    return this;
  }
  ball(cx, cy, cz, rx, ry, rz, seg = 10, rings = 6, tilt = 0) { // tilt turns the shape in the x-z plane
    const c = Math.cos(tilt), s = Math.sin(tilt), at = this.p.length / 3;
    for (let r = 0; r <= rings; r++) for (let q = 0; q <= seg; q++) {
      const b = -Math.PI / 2 + r / rings * Math.PI, a = q / seg * Math.PI * 2;
      const u = [Math.cos(b) * Math.cos(a), Math.cos(b) * Math.sin(a), Math.sin(b)], x = u[0] * rx, z = u[2] * rz, n = [u[0] / rx, u[1] / ry, u[2] / rz], l = Math.hypot(...n);
      this.vert(cx + x * c - z * s, cy + u[1] * ry, cz + x * s + z * c, (n[0] * c - n[2] * s) / l, n[1] / l, (n[0] * s + n[2] * c) / l);
    }
    for (let r = 0; r < rings; r++) for (let q = 0; q < seg; q++) { const a = at + r * (seg + 1) + q, b = a + 1, d = a + seg + 1, e = d + 1; this.i.push(a, b, e, a, e, d); }
    return this;
  }
  // Copy of another shape, turned about z by rot, scaled, mirrored in x if asked, and moved.
  add(g, { x = 0, y = 0, z = 0, rot = 0, s = 1, mirror = false } = {}) {
    const at = this.p.length / 3, c = Math.cos(rot), k = Math.sin(rot), m = mirror ? -1 : 1;
    for (let j = 0; j < g.p.length; j += 3) {
      const X = g.p[j] * m * s, Y = -g.p[j + 2] * s, Z = g.p[j + 1] * s, nx = g.n[j] * m, ny = -g.n[j + 2];
      this.vert(X * c - Y * k + x, X * k + Y * c + y, Z + z, nx * c - ny * k, nx * k + ny * c, g.n[j + 1]);
    }
    for (let j = 0; j < g.i.length; j += 3) mirror ? this.i.push(at + g.i[j], at + g.i[j + 2], at + g.i[j + 1]) : this.i.push(at + g.i[j], at + g.i[j + 1], at + g.i[j + 2]);
    return this;
  }
}

function earcut(poly) { // ear clipping for small counter-clockwise polygons
  const v = [...poly], out = [], cr = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
  while (v.length > 3) {
    let cut = -1;
    for (let i = 0; i < v.length && cut < 0; i++) {
      const a = v[(i + v.length - 1) % v.length], b = v[i], c = v[(i + 1) % v.length];
      if (cr(a, b, c) <= 1e-9) continue;
      if (v.every(p => p === a || p === b || p === c || !(cr(a, b, p) >= 0 && cr(b, c, p) >= 0 && cr(c, a, p) >= 0))) cut = i;
    }
    if (cut < 0) cut = v.findIndex((b, i) => Math.abs(cr(v[(i + v.length - 1) % v.length], b, v[(i + 1) % v.length])) <= 1e-9);
    if (cut < 0) throw new Error('polygon cannot be cut into triangles');
    out.push([v[(cut + v.length - 1) % v.length], v[cut], v[(cut + 1) % v.length]]); v.splice(cut, 1);
  }
  out.push(v); return out;
}

export function random(seed) { let a = seed >>> 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

// One phase of a place: shapes by element, material and reading, and the walking map that goes with them.
export class Scene {
  constructor(place, phase, materials) {
    this.place = place; this.phase = phase; this.materials = materials; this.meshes = new Map(); this.inst = new Map();
    this.nav = { floors: [], solids: [], posts: [] }; this.reading = null; this.states = Object.fromEntries(place.elements.map(e => [e.id, e.phases[phase]]));
  }
  state(id) { const s = this.states[id]; if (!s) throw new Error(`${id} is not an element of ${this.place.slug}`); return s; }
  has(id) { return this.state(id) !== 'absent'; }
  key(el, mat) { if (!this.has(el)) throw new Error(`${el} is absent in ${this.phase}`); if (!this.materials[mat]) throw new Error(`no material ${mat}`); return [el, mat, this.reading || ''].join('|'); }
  mesh(el, mat) { const k = this.key(el, mat); if (!this.meshes.has(k)) this.meshes.set(k, new Geo()); return this.meshes.get(k); }
  put(el, mat, kind, make, at) { const k = this.key(el, mat) + '|' + kind; if (!this.inst.has(k)) this.inst.set(k, { geo: make(), at: [] }); this.inst.get(k).at.push(at); }
  tag(o) { return this.reading ? { ...o, r: this.reading } : o; }
  floor(x0, x1, y0, y1, z) { this.nav.floors.push(this.tag({ b: [x0, x1, y0, y1], z })); }
  ramp(x0, x1, y0, y1, axis, za, zb) { this.nav.floors.push(this.tag({ b: [x0, x1, y0, y1], a: axis, z: za, z2: zb })); }
  solid(x0, x1, y0, y1, z0, z1) { this.nav.solids.push(this.tag({ b: [x0, x1, y0, y1], z: z0, h: z1 })); }
  post(x, y, r, z0, z1) { this.nav.posts.push(this.tag({ c: [x, y, r], z: z0, h: z1 })); }
}

export function glb(scene, extras) {
  const chunks = [], views = [], acc = [], meshes = [], nodes = [], mats = Object.keys(scene.materials), used = new Set(); let off = 0;
  const push = (arr, target) => { const b = Buffer.from(arr.buffer, arr.byteOffset, arr.byteLength), pad = (4 - b.length % 4) % 4; chunks.push(b, Buffer.alloc(pad)); views.push({ buffer: 0, byteOffset: off, byteLength: b.length, ...(target ? { target } : {}) }); off += b.length + pad; return views.length - 1; };
  const accessor = o => { acc.push(o); return acc.length - 1; };
  const emit = (key, g, at) => {
    const [el, mat, reading] = key.split('|'), n = g.p.length / 3; if (!n) return;
    const P = new Float32Array(g.p), N = new Int8Array(n * 4), lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    for (let j = 0; j < n; j++) for (let k = 0; k < 3; k++) { N[j * 4 + k] = Math.round(Math.max(-1, Math.min(1, g.n[j * 3 + k])) * 127); lo[k] = Math.min(lo[k], P[j * 3 + k]); hi[k] = Math.max(hi[k], P[j * 3 + k]); }
    const nv = push(N, 34962); views[nv].byteStride = 4;
    const I = n > 65535 ? new Uint32Array(g.i) : new Uint16Array(g.i);
    meshes.push({ name: key, primitives: [{ material: mats.indexOf(mat), attributes: {
      POSITION: accessor({ bufferView: push(P, 34962), componentType: 5126, count: n, type: 'VEC3', min: lo, max: hi }),
      NORMAL: accessor({ bufferView: nv, componentType: 5120, normalized: true, count: n, type: 'VEC3' }) },
      indices: accessor({ bufferView: push(I, 34963), componentType: n > 65535 ? 5125 : 5123, count: g.i.length, type: 'SCALAR' }) }] });
    const node = { name: key, mesh: meshes.length - 1, extras: { element: el, material: mat, ...(reading ? { reading } : {}) } };
    if (at) {
      const T = new Float32Array(at.length * 3), R = new Float32Array(at.length * 4), S = new Float32Array(at.length * 3);
      at.forEach((a, j) => { T.set([a.x, a.z, -a.y], j * 3); const h = (a.rot || 0) / 2; R.set([0, Math.sin(h), 0, Math.cos(h)], j * 4); const s = a.s || 1; S.set(Array.isArray(s) ? [s[0], s[2], s[1]] : [s, s, s], j * 3); });
      const A = (arr, type) => accessor({ bufferView: push(arr), componentType: 5126, count: at.length, type });
      node.extensions = { EXT_mesh_gpu_instancing: { attributes: { TRANSLATION: A(T, 'VEC3'), ROTATION: A(R, 'VEC4'), SCALE: A(S, 'VEC3') } } };
    }
    nodes.push(node); used.add(el);
  };
  for (const [k, g] of scene.meshes) emit(k, g);
  for (const [k, v] of scene.inst) emit(k, v.geo, v.at);
  const lin = c => { c /= 255; return +(c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4).toFixed(4); };
  const json = { asset: { version: '2.0', generator: 'Chronoglobe tools/places', copyright: 'Chronoglobe, CC BY-SA 4.0; building outlines (c) OpenStreetMap contributors, ODbL; terrain from Copernicus DEM', extras },
    extensionsUsed: ['EXT_mesh_gpu_instancing', 'KHR_mesh_quantization'], extensionsRequired: ['EXT_mesh_gpu_instancing', 'KHR_mesh_quantization'], scene: 0, scenes: [{ name: `${scene.place.slug} ${scene.phase}`, nodes: nodes.map((_, i) => i) }], nodes, meshes,
    materials: mats.map(m => ({ name: m, pbrMetallicRoughness: { baseColorFactor: [...scene.materials[m].match(/\w\w/g).map(h => lin(parseInt(h, 16))), 1], metallicFactor: 0, roughnessFactor: .9 } })),
    accessors: acc, bufferViews: views, buffers: [{ byteLength: off }] };
  let J = Buffer.from(JSON.stringify(json)); J = Buffer.concat([J, Buffer.alloc((4 - J.length % 4) % 4, 32)]);
  const B = Buffer.concat(chunks), H = Buffer.alloc(12), h1 = Buffer.alloc(8), h2 = Buffer.alloc(8);
  H.write('glTF'); H.writeUInt32LE(2, 4); H.writeUInt32LE(28 + J.length + B.length, 8); h1.writeUInt32LE(J.length, 0); h1.write('JSON', 4); h2.writeUInt32LE(B.length, 0); h2.write('BIN\0', 4);
  return { bytes: Buffer.concat([H, h1, J, h2, B]), elements: [...used].sort(), triangles: [...scene.meshes.values()].reduce((s, g) => s + g.i.length / 3, 0) + [...scene.inst.values()].reduce((s, v) => s + v.geo.i.length / 3 * v.at.length, 0) };
}
