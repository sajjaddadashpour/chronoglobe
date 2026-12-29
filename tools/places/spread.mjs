// Lay the faces of a shape out flat, so that light worked out beforehand can be stored for every spot on them (fine.py).
// Faces in one plane that touch stay together, and so do the faces of a gentle curve: fewer cuts, fewer seams.
const PAGE = 2048, BEND = Math.cos(50 * Math.PI / 180);

// Charts of one shape. step: metres a picture point. Returns { charts: [{ w, h, tris: [k], at: tri corner -> [x, y] }], ... } in points.
export function charts(g, step, round) {
  if (round) return [turned(g, step)];
  const n = g.i.length / 3, F = [], P = k => [g.p[k * 3], g.p[k * 3 + 1], g.p[k * 3 + 2]], ids = new Map(), id = p => { const k = p.map(v => Math.round(v * 500)).join(); if (!ids.has(k)) ids.set(k, ids.size); return ids.get(k); };
  for (let k = 0; k < n; k++) {
    const c = [0, 1, 2].map(q => P(g.i[k * 3 + q])), u = [0, 1, 2].map(q => c[1][q] - c[0][q]), v = [0, 1, 2].map(q => c[2][q] - c[0][q]), N = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...N);
    F.push({ k, c, N: l > 1e-9 ? N.map(q => q / l) : null, area: l / 2, v: c.map(id) });
  }
  const root = F.map((_, k) => k), find = k => { while (root[k] !== k) k = root[k] = root[root[k]]; return k; }, join = (a, b) => { root[find(b)] = find(a); }, dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  // 1. faces in one plane whose outlines touch
  const planes = new Map(); for (const f of F) if (f.N) { const key = [...f.N.map(q => Math.round(q * 50)), Math.round(dot(f.N, f.c[0]) * 50)].join(); if (!planes.has(key)) planes.set(key, []); planes.get(key).push(f); }
  for (const list of planes.values()) {
    const a = list[0].N.map(Math.abs), up = a.indexOf(Math.max(...a)), [s, t] = [0, 1, 2].filter(q => q !== up); for (const f of list) f.b = [Math.min(...f.c.map(q => q[s])), Math.max(...f.c.map(q => q[s])), Math.min(...f.c.map(q => q[t])), Math.max(...f.c.map(q => q[t]))];
    const L = [...list].sort((p, q) => p.b[0] - q.b[0]); let open = []; for (const f of L) { open = open.filter(q => q.b[1] > f.b[0] - .01); for (const q of open) if (q.b[2] < f.b[3] + .01 && q.b[3] > f.b[2] - .01) join(q.k, f.k); open.push(f); }
  }
  // 2. gentle curves: from the largest piece outwards, over shared edges
  const parts = new Map(); for (const f of F) if (f.N) { const r = find(f.k); if (!parts.has(r)) parts.set(r, { faces: [], area: 0, N: f.N }); const p = parts.get(r); p.faces.push(f); p.area += f.area; f.part = p; }
  const edges = new Map(); for (const f of F) if (f.N) for (let q = 0; q < 3; q++) { const a = f.v[q], b = f.v[(q + 1) % 3], key = a < b ? a * 1e7 + b : b * 1e7 + a; if (!edges.has(key)) edges.set(key, []); edges.get(key).push(f.part); }
  const near = new Map(); for (const e of edges.values()) for (const a of e) for (const b of e) if (a !== b) { if (!near.has(a)) near.set(a, new Set()); near.get(a).add(b); }
  const done = new Set(), out = [];
  for (const seed of [...parts.values()].sort((a, b) => b.area - a.area)) {
    if (done.has(seed)) continue; done.add(seed); const all = [seed]; for (let i = 0; i < all.length; i++) for (const b of near.get(all[i]) || []) if (!done.has(b) && dot(b.N, seed.N) > BEND) { done.add(b); all.push(b); }
    // flat axes: level lines stay level, so that walls sit straight in the picture
    const N = seed.N, U = Math.abs(N[1]) > .9 ? [1, 0, 0] : [N[2], 0, -N[0]], l = Math.hypot(...U), u = U.map(q => q / l), v = [N[1] * u[2] - N[2] * u[1], N[2] * u[0] - N[0] * u[2], N[0] * u[1] - N[1] * u[0]], faces = all.flatMap(p => p.faces);
    let lo = [1e9, 1e9], hi = [-1e9, -1e9]; for (const f of faces) for (const c of f.c) { const x = dot(c, u), y = dot(c, v); lo = [Math.min(lo[0], x), Math.min(lo[1], y)]; hi = [Math.max(hi[0], x), Math.max(hi[1], y)]; }
    const fit = Math.max(1, (hi[0] - lo[0]) / step / (PAGE - 8), (hi[1] - lo[1]) / step / (PAGE - 8)) * step; // a very large piece is drawn coarser rather than cut
    const w = Math.max(1, Math.ceil((hi[0] - lo[0]) / fit)), h = Math.max(1, Math.ceil((hi[1] - lo[1]) / fit)), X = (hi[0] - lo[0]) / w || 1, Y = (hi[1] - lo[1]) / h || 1;
    const PAD = Math.min(w, h) > 16 ? 2 : 1; // room round each piece, so that neighbours never show
    out.push({ w: w + PAD * 2, h: h + PAD * 2, faces: faces.map(f => [f.k, f.c.map(c => [(dot(c, u) - lo[0]) / X + PAD, (dot(c, v) - lo[1]) / Y + PAD])]) });
  }
  return out;
}

// A column, which stands round its own middle line: unrolled in one piece, flutes and all.
function turned(g, step) {
  let wide = 0, lo = 1e9, hi = -1e9; for (let k = 0; k < g.p.length; k += 3) { wide = Math.max(wide, Math.hypot(g.p[k], g.p[k + 2])); lo = Math.min(lo, g.p[k + 1]); hi = Math.max(hi, g.p[k + 1]); }
  const w = Math.ceil(2 * Math.PI * wide / step), h = Math.ceil((hi - lo) / step), over = 3, faces = [];
  for (let k = 0; k < g.i.length / 3; k++) {
    const c = [0, 1, 2].map(q => { const v = g.i[k * 3 + q] * 3; return [g.p[v], g.p[v + 1], g.p[v + 2]]; }), mx = c[0][0] + c[1][0] + c[2][0], mz = c[0][2] + c[1][2] + c[2][2], a = Math.atan2(mz, mx);
    faces.push([k, c.map(([x, y, z]) => { let d = Math.hypot(x, z) < 1e-4 ? 0 : Math.atan2(z, x) - a; d -= Math.round(d / 2 / Math.PI) * 2 * Math.PI; return [Math.max(0, Math.min(w + over * 2, ((a + d) / 2 / Math.PI + .5) * w + over)), (y - lo) / (hi - lo) * h + 2]; })]);
  }
  return { w: w + over * 2, h: h + 4, faces };
}

// Rows of boxes, tallest first. Gives every box its place and says how much was filled.
function shelves(boxes, W, H) {
  let page = 0, x = 0, y = 0, row = 0; for (const b of [...boxes].sort((a, c) => c.h - a.h || c.w - a.w)) { if (x + b.w > W) { x = 0; y += row; row = 0; } if (y + b.h > H) { page++; x = y = row = 0; } b.x = x; b.y = y; b.page = page; x += b.w; row = Math.max(row, b.h); } return { pages: page + 1, height: y + row };
}

// items: [{ geo, step, copies, round }]. Adds to each: uv (x with the page in front of the point, y; one pair for each corner of each face) and,
// for a shape drawn many times, spots: where each copy's own piece of the picture starts. Returns the number of pages.
export function spread(items) {
  const boxes = [];
  for (const o of items) {
    o.charts = charts(o.geo, o.step, o.round); if (!o.copies) { boxes.push(...o.charts); continue; }
    const wide = Math.max(...o.charts.map(c => c.w), Math.ceil(Math.sqrt(o.charts.reduce((s, c) => s + c.w * c.h, 0)) * 1.1)), { pages, height } = shelves(o.charts, wide, PAGE); if (pages > 1) throw new Error('a repeated shape is too large for one page');
    o.tiles = Array.from({ length: o.copies }, () => ({ w: wide, h: height })); boxes.push(...o.tiles);
  }
  const { pages } = shelves(boxes, PAGE, PAGE);
  for (const o of items) {
    o.uv = new Float32Array(o.geo.i.length * 2).fill(-1); for (const c of o.charts) for (const [k, q] of c.faces) q.forEach(([x, y], i) => { o.uv[(k * 3 + i) * 2] = (o.copies ? 0 : c.page) + (c.x + x) / PAGE; o.uv[(k * 3 + i) * 2 + 1] = (c.y + y) / PAGE; });
    if (o.copies) o.spots = o.tiles.flatMap(t => [t.page + t.x / PAGE, t.y / PAGE].map(v => +v.toFixed(6)));
    // corners that lie in two pieces are doubled
    const g = o.geo, seen = new Map(), src = [], I = [], T = []; g.i.forEach((v, j) => { const a = o.uv[j * 2], b = o.uv[j * 2 + 1], key = v + '|' + a.toFixed(5) + '|' + b.toFixed(5); if (!seen.has(key)) { seen.set(key, src.length); src.push(v); T.push(Math.max(0, a), Math.max(0, b)); } I.push(seen.get(key)); });
    const pick = (a, w) => a && src.flatMap(v => a.slice(v * w, v * w + w)); o.geo = { p: pick(g.p, 3), n: pick(g.n, 3), t: pick(g.t, 2), i: I, f: T };
  }
  return pages;
}
