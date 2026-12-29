// Geometry helpers for 3D places: plan measurements in, glTF binary and a walking map out. No dependencies.
// Plan axes: x = plan east, y = plan north, z = up, in metres. glTF is y-up, so (x, y, z) is written as (x, z, -y).

import { createHash } from 'node:crypto';
import { spread } from './spread.mjs';

export class Geo {
  constructor() { this.p = []; this.n = []; this.i = []; this.t = null; }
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
  // Flat picture: corners from the lower left, counter-clockwise as seen; uv is [left, top, right, bottom] of a panel.
  card(a, b, c, d, [u0, v0, u1, v1]) { this.t ||= []; if (this.t.length * 1.5 !== this.p.length) throw new Error('cards and plain shapes do not mix'); this.quad(a, b, c, d); this.t.push(u0, v1, u1, v1, u1, v0, u0, v0); return this; }
  // Smooth sheet: at(u, v) gives a point for u, v in 0..1; the outside is the side where u to v turns left.
  sheet(nu, nv, at, close = false) {
    const k = this.p.length / 3, P = []; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) P.push(at(i / nu, j / nv)); const g = (i, j) => P[Math.max(0, Math.min(nv, j)) * (nu + 1) + (close ? (i + nu) % nu : Math.max(0, Math.min(nu, i)))];
    for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const a = g(i - 1, j), b = g(i + 1, j), c = g(i, j - 1), d = g(i, j + 1), u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [d[0] - c[0], d[1] - c[1], d[2] - c[2]], n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...n) || 1; this.vert(...P[j * (nu + 1) + i], n[0] / l, n[1] / l, n[2] / l); }
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = k + j * (nu + 1) + i, b = a + 1, c = a + nu + 2, d = a + nu + 1; this.i.push(a, b, c, a, c, d); } return this;
  }
  // Round bar along a path of points; r is one radius or one for each point.
  bar(path, r, seg = 8) {
    const F = path.map((p, i) => { const a = path[Math.max(0, i - 1)], b = path[Math.min(path.length - 1, i + 1)], t = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(...t) || 1, T = t.map(v => v / l), U = Math.abs(T[2]) > .9 ? [1, 0, 0] : [0, 0, 1]; let s = [T[1] * U[2] - T[2] * U[1], T[2] * U[0] - T[0] * U[2], T[0] * U[1] - T[1] * U[0]]; const m = Math.hypot(...s); s = s.map(v => v / m); return [p, s, [s[1] * T[2] - s[2] * T[1], s[2] * T[0] - s[0] * T[2], s[0] * T[1] - s[1] * T[0]], Array.isArray(r) ? r[i] : r]; });
    return this.sheet(seg, path.length - 1, (u, v) => { const [p, s, q, R] = F[Math.round(v * (path.length - 1))], a = u * Math.PI * 2, c = Math.cos(a) * R, k = Math.sin(a) * R; return [p[0] + s[0] * c + q[0] * k, p[1] + s[1] * c + q[1] * k, p[2] + s[2] * c + q[2] * k]; }, true);
  }
  cap(poly, z) { const area = poly.reduce((s, a, i) => { const b = poly[(i + 1) % poly.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0); for (const [a, b, c] of earcut(area < 0 ? [...poly].reverse() : poly)) this.tri([...a, z], [...b, z], [...c, z]); return this; }
  ring(poly, z0, z1) { const area = poly.reduce((s, a, i) => { const b = poly[(i + 1) % poly.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0), q = area < 0 ? [...poly].reverse() : poly; q.forEach((a, i) => { const b = q[(i + 1) % q.length]; this.quad([...a, z0], [...b, z0], [...b, z1], [...a, z1]); }); return this; }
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
    if (g.t) { this.t ||= []; this.t.push(...g.t); } const at = this.p.length / 3, c = Math.cos(rot), k = Math.sin(rot), m = mirror ? -1 : 1;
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

// Boxes joined and cut: solids and holes are [x0, x1, y0, y1, z0, z1]. Only faces that can be seen are drawn, and
// neighbours merge. Also returns the plan rectangles that stop a visitor between z = lo and hi.
export function carve(solids, holes, { lo = 0, hi = 2, base = true } = {}) {
  const R = v => Math.round(v * 1000) / 1000, cuts = k => [...new Set([...solids, ...holes].flatMap(b => [R(b[k]), R(b[k + 1])]))].sort((a, b) => a - b), X = cuts(0), Y = cuts(2), nx = X.length - 1, ny = Y.length - 1, cell = Array.from({ length: nx * ny }, () => []);
  const ix = new Map(X.map((v, i) => [v, i])), iy = new Map(Y.map((v, i) => [v, i])), each = (b, f) => { for (let j = iy.get(R(b[2])); j < iy.get(R(b[3])); j++) for (let i = ix.get(R(b[0])); i < ix.get(R(b[1])); i++) f(j * nx + i); };
  const minus = (L, a, b) => L.flatMap(([p, q]) => q <= a || p >= b ? [[p, q]] : [[p, a], [b, q]].filter(([u, v]) => v - u > 1e-4)), union = L => { const s = [...L].sort((a, b) => a[0] - b[0]), o = []; for (const [a, b] of s) { const l = o[o.length - 1]; if (l && a <= l[1] + 1e-4) l[1] = Math.max(l[1], b); else o.push([a, b]); } return o; };
  for (const b of solids) each(b, k => cell[k].push([b[4], b[5]])); for (const k in cell) cell[k] = union(cell[k]); for (const b of holes) each(b, k => { cell[k] = minus(cell[k], b[4], b[5]); });
  const at = (i, j) => i < 0 || j < 0 || i >= nx || j >= ny ? [] : cell[j * nx + i], g = new Geo(), side = (A, B) => B.reduce((L, [a, b]) => minus(L, a, b), A), key = L => L.map(q => q.map(v => v.toFixed(3)).join()).join(';');
  const run = (n, m, get, put) => { for (let a = 0; a < m; a++) { let s = 0, k = null, L = []; for (let i = 0; i <= n; i++) { const F = i < n ? get(i, a) : [], q = key(F); if (q !== k) { for (const [z0, z1] of L) put(s, i, a, z0, z1); s = i; k = q; L = F; } } } };
  for (let e = 0; e < 2; e++) {
    run(nx, ny, (i, j) => side(at(i, j), at(i, j + (e ? 1 : -1))), (s, i, j, z0, z1) => { const y = Y[e ? j + 1 : j], a = X[s], b = X[i]; e ? g.quad([b, y, z0], [a, y, z0], [a, y, z1], [b, y, z1]) : g.quad([a, y, z0], [b, y, z0], [b, y, z1], [a, y, z1]); });
    run(ny, nx, (j, i) => side(at(i, j), at(i + (e ? 1 : -1), j)), (s, j, i, z0, z1) => { const x = X[e ? i + 1 : i], a = Y[s], b = Y[j]; e ? g.quad([x, a, z0], [x, b, z0], [x, b, z1], [x, a, z1]) : g.quad([x, b, z0], [x, a, z0], [x, a, z1], [x, b, z1]); });
  }
  const plates = (get, put) => { // merge equal cells into rectangles
    const used = new Uint8Array(nx * ny); for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { if (used[j * nx + i] || !get(i, j)) continue; let w = 1, h = 1; const ok = (a, b) => a < nx && b < ny && !used[b * nx + a] && get(a, b); while (ok(i + w, j)) w++; for (; j + h < ny; h++) { let all = true; for (let a = 0; a < w && all; a++) all = ok(i + a, j + h); if (!all) break; } for (let b = 0; b < h; b++) for (let a = 0; a < w; a++) used[(j + b) * nx + i + a] = 1; put(X[i], X[i + w], Y[j], Y[j + h]); } };
  const tops = new Set(cell.flatMap(L => L.map(q => q[1]))), feet = new Set(cell.flatMap(L => L.map(q => q[0]))), low = Math.min(...feet);
  for (const z of tops) plates((i, j) => at(i, j).some(q => q[1] === z), (a, b, c, d) => g.quad([a, c, z], [b, c, z], [b, d, z], [a, d, z])); for (const z of feet) if (!base || z > low) plates((i, j) => at(i, j).some(q => q[0] === z), (a, b, c, d) => g.quad([a, d, z], [b, d, z], [b, c, z], [a, c, z]));
  const stops = []; plates((i, j) => at(i, j).some(q => q[0] < hi && q[1] > lo), (a, b, c, d) => stops.push([a, b, c, d])); return { geo: g, stops };
}

export function random(seed) { let a = seed >>> 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

// One phase of a place: shapes by element, material and reading, and the walking map that goes with them.
export class Scene {
  constructor(place, phase, materials) {
    this.place = place; this.phase = phase; this.materials = materials; this.meshes = new Map(); this.inst = new Map();
    this.nav = { floors: [], solids: [], posts: [], courts: [], fields: [], lawns: [], wet: [] }; this.flocks = []; this.troupes = []; this.jets = []; this.props = new Map(); this.reading = null; this.states = Object.fromEntries(place.elements.map(e => [e.id, e.phases[phase]]));
  }
  state(id) { const s = this.states[id]; if (!s) throw new Error(`${id} is not an element of ${this.place.slug}`); return s; }
  has(id) { return this.state(id) !== 'absent'; }
  key(el, mat) { if (!this.has(el)) throw new Error(`${el} is absent in ${this.phase}`); if (!this.materials[mat]) throw new Error(`no material ${mat}`); return [el, mat, this.reading || ''].join('|'); }
  mesh(el, mat) { const k = this.key(el, mat); if (!this.meshes.has(k)) this.meshes.set(k, new Geo()); return this.meshes.get(k); }
  // One shape drawn many times. at.tilt lifts its far side (y), before it is turned. far: a lighter shape used beyond `near` metres.
  put(el, mat, kind, make, at, far = null, near = 40) { const k = this.key(el, mat) + '|' + kind; if (!this.inst.has(k)) this.inst.set(k, { geo: make(), far: far && far(), near, at: [] }); this.inst.get(k).at.push(at); }
  // A shape from sculptures.glb.
  statue(el, mat, name, at, near = 30) { const k = this.key(el, mat) + '|' + name; if (!this.props.has(k)) this.props.set(k, { element: el, material: mat, ...(this.reading ? { reading: this.reading } : {}), shape: name, near, at: [] }); const r = v => Math.round(v * 1000) / 1000; this.props.get(k).at.push([at.x, at.y, at.z, at.rot || 0, at.s || 1].map(r)); }
  tag(o) { return this.reading ? { ...o, r: this.reading } : o; }
  floor(x0, x1, y0, y1, z) { this.nav.floors.push(this.tag({ b: [Math.min(x0, x1), Math.max(x0, x1), Math.min(y0, y1), Math.max(y0, y1)], z })); }
  ramp(x0, x1, y0, y1, axis, za, zb) { this.nav.floors.push(this.tag({ b: [x0, x1, y0, y1], a: axis, z: za, z2: zb })); }
  solid(x0, x1, y0, y1, z0, z1) { this.nav.solids.push(this.tag({ b: [x0, x1, y0, y1], z: z0, h: z1 })); }
  post(x, y, r, z0, z1) { this.nav.posts.push(this.tag({ c: [x, y, r], z: z0, h: z1 })); }
}

export function glb(scene, extras) {
  const same = new Map(), chunks = [], views = [], acc = [], meshes = [], nodes = [], mats = Object.keys(scene.materials), used = new Set(); let off = 0;
  const push = (arr, target) => { const b = Buffer.from(arr.buffer, arr.byteOffset, arr.byteLength), pad = (4 - b.length % 4) % 4; chunks.push(b, Buffer.alloc(pad)); views.push({ buffer: 0, byteOffset: off, byteLength: b.length, ...(target ? { target } : {}) }); off += b.length + pad; return views.length - 1; };
  const accessor = o => { acc.push(o); return acc.length - 1; };
  const emit = (key, g, at, lod) => {
    const [el, mat, reading] = key.split('|'), n = g.p.length / 3; if (!n) return;
    const P = new Float32Array(g.p), N = new Int8Array(n * 4), lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    for (let j = 0; j < n; j++) for (let k = 0; k < 3; k++) { N[j * 4 + k] = Math.round(Math.max(-1, Math.min(1, g.n[j * 3 + k])) * 127); lo[k] = Math.min(lo[k], P[j * 3 + k]); hi[k] = Math.max(hi[k], P[j * 3 + k]); }
    const I = n > 65535 ? new Uint32Array(g.i) : new Uint16Array(g.i), t = g.t && new Float32Array(g.t), f = g.f && new Float32Array(g.f), id = createHash('sha1').update(mat); for (const a of [P, N, I, t, f]) if (a) id.update(Buffer.from(a.buffer)); const twin = id.digest('hex');
    if (!same.has(twin)) { // a shape used by several elements is stored once
      const nv = push(N, 34962); views[nv].byteStride = 4;
      same.set(twin, { material: mats.indexOf(mat), attributes: {
        POSITION: accessor({ bufferView: push(P, 34962), componentType: 5126, count: n, type: 'VEC3', min: lo, max: hi }),
        NORMAL: accessor({ bufferView: nv, componentType: 5120, normalized: true, count: n, type: 'VEC3' }),
        ...(t ? { TEXCOORD_0: accessor({ bufferView: push(t, 34962), componentType: 5126, count: n, type: 'VEC2' }) } : {}),
        ...(f ? { TEXCOORD_1: accessor({ bufferView: push(f, 34962), componentType: 5126, count: n, type: 'VEC2' }) } : {}) }, // place in the picture of stored light
        indices: accessor({ bufferView: push(I, 34963), componentType: n > 65535 ? 5125 : 5123, count: g.i.length, type: 'SCALAR' }) });
    }
    meshes.push({ name: key, primitives: [same.get(twin)] });
    const node = { name: key, mesh: meshes.length - 1, extras: { element: el, material: mat, ...(reading ? { reading } : {}), ...lod } };
    if (at) {
      const T = new Float32Array(at.length * 3), R = new Float32Array(at.length * 4), S = new Float32Array(at.length * 3);
      at.forEach((a, j) => { T.set([a.x, a.z, -a.y], j * 3); const h = (a.rot || 0) / 2, t = (a.tilt || 0) / 2; R.set(t ? [Math.cos(h) * Math.sin(t), Math.sin(h) * Math.cos(t), -Math.sin(h) * Math.sin(t), Math.cos(h) * Math.cos(t)] : [0, Math.sin(h), 0, Math.cos(h)], j * 4); const s = a.s || 1; S.set(Array.isArray(s) ? [s[0], s[2], s[1]] : [s, s, s], j * 3); });
      const A = (arr, type) => accessor({ bufferView: push(arr), componentType: 5126, count: at.length, type });
      node.extensions = { EXT_mesh_gpu_instancing: { attributes: { TRANSLATION: A(T, 'VEC3'), ROTATION: A(R, 'VEC4'), SCALE: A(S, 'VEC3') } } };
    }
    nodes.push(node); used.add(el);
  };
  // Stored light: how fine it is for each part, in metres a point (fine in model.mjs). Without it, a part is lit from the grid alone.
  const fine = new Map(), items = []; if (scene.fine) { for (const [k, geo] of scene.meshes) { const step = geo.i.length && scene.fine(...k.split('|').slice(0, 2), 0); if (step) items.push({ k, geo, step }); } for (const [k, v] of scene.inst) { const step = scene.fine(...k.split('|').slice(0, 2), v.at.length); if (step) items.push({ k, geo: v.geo, step, copies: v.at.length, round: /^(shaft|base)/.test(k.split('|')[3]) }); } for (const o of items) fine.set(o.k, o); }
  const pages = items.length ? spread(items) : 0;
  for (const [k, g] of scene.meshes) emit(k, fine.get(k)?.geo || g);
  for (const [k, v] of scene.inst) { const o = fine.get(k); emit(k, o?.geo || v.geo, v.at, { ...(v.far ? { near: v.near } : {}), ...(o ? { spots: o.spots } : {}) }); if (v.far) emit(k + '|far', v.far, v.at, { far: v.near }); }
  for (const p of scene.props.values()) used.add(p.element);
  const lin = c => { c /= 255; return +(c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4).toFixed(4); };
  const json = { asset: { version: '2.0', generator: 'Chronoglobe tools/places', copyright: 'Chronoglobe, CC BY-SA 4.0; terrain from Copernicus DEM', extras },
    extensionsUsed: ['EXT_mesh_gpu_instancing', 'KHR_mesh_quantization'], extensionsRequired: ['EXT_mesh_gpu_instancing', 'KHR_mesh_quantization'], scene: 0, scenes: [{ name: `${scene.place.slug} ${scene.phase}`, extras: { ...(pages ? { pages } : {}), props: [...scene.props.values()], ...(scene.pieces?.length ? { pieces: scene.pieces } : {}), ...(scene.flocks.length ? { flocks: scene.flocks } : {}), ...(scene.troupes.length ? { troupes: scene.troupes } : {}), ...(scene.jets.length ? { jets: scene.jets } : {}) }, nodes: nodes.map((_, i) => i) }], nodes, meshes,
    materials: mats.map(m => { const { colour, rough = .9, metal = 0, ...extras } = scene.materials[m]; return { name: m, pbrMetallicRoughness: { baseColorFactor: [...colour.match(/\w\w/g).map(h => lin(parseInt(h, 16))), 1], metallicFactor: metal, roughnessFactor: rough }, extras }; }),
    accessors: acc, bufferViews: views, buffers: [{ byteLength: off }] };
  let J = Buffer.from(JSON.stringify(json)); J = Buffer.concat([J, Buffer.alloc((4 - J.length % 4) % 4, 32)]);
  const B = Buffer.concat(chunks), H = Buffer.alloc(12), h1 = Buffer.alloc(8), h2 = Buffer.alloc(8);
  H.write('glTF'); H.writeUInt32LE(2, 4); H.writeUInt32LE(28 + J.length + B.length, 8); h1.writeUInt32LE(J.length, 0); h1.write('JSON', 4); h2.writeUInt32LE(B.length, 0); h2.write('BIN\0', 4);
  return { bytes: Buffer.concat([H, h1, J, h2, B]), elements: [...used].sort(), triangles: [...scene.meshes.values()].reduce((s, g) => s + g.i.length / 3, 0) + [...scene.inst.values()].reduce((s, v) => s + v.geo.i.length / 3 * v.at.length, 0) };
}
