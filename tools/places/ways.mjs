// Finds the corners of a guided path that has to go round things:  node tools/places/ways.mjs <slug> [--write]
// From stop to stop it looks for the shortest walk by the visitor's own rules (walk.mjs), a little away from the walls, and keeps only the
// corners that a straight line needs. --write puts them into place.json as `via`. A stop that can be walked to in a straight line gets none.
import { readFileSync, writeFileSync } from 'node:fs';
import { Walk, crews } from '../../public/places/walk.mjs';

const slug = process.argv[2], write = process.argv.includes('--write'), dir = new URL(`../../public/places/${slug}/`, import.meta.url), file = new URL('place.json', dir), place = JSON.parse(readFileSync(file)), G = .3;
let bad = 0;
for (const phase of place.phases) {
  const nav = JSON.parse(readFileSync(new URL(`walk-${phase.id}.json`, dir))); crews(place, phase.id, nav); const w = new Walk(nav);
  const go = (p, x, y) => { for (let n = 0; n < 4000; n++) { const d = Math.hypot(x - p.x, y - p.y); if (d < .06) return p; const k = Math.min(.12, d) / d, q = w.move(p, (x - p.x) * k, (y - p.y) * k); if (Math.hypot(q.x - p.x, q.y - p.y) < .5 * k * d) return null; p = q; } return null; };
  const tight = new Map(), near = (x, y, z) => { const k = [Math.round(x / G), Math.round(y / G), Math.round(z * 2)].join(); if (!tight.has(k)) { let n = 0; for (let a = 0; a < 8; a++) if (w.blocked(x + .5 * Math.cos(a * .785), y + .5 * Math.sin(a * .785), z)) n++; tight.set(k, n); } return tight.get(k); };
  const find = (p0, [tx, ty]) => {
    const key = p => [Math.round((p.x - tx) / G), Math.round((p.y - ty) / G), Math.round(p.z * 1.2)].join(), best = new Map(), heap = []; const push = n => { heap.push(n); let i = heap.length - 1; while (i) { const j = (i - 1) >> 1; if (heap[j].f <= heap[i].f) break; [heap[i], heap[j]] = [heap[j], heap[i]]; i = j; } }, pop = () => { const r = heap[0], l = heap.pop(); if (heap.length) { heap[0] = l; let i = 0; for (;;) { let c = 2 * i + 1; if (c >= heap.length) break; if (c + 1 < heap.length && heap[c + 1].f < heap[c].f) c++; if (heap[i].f <= heap[c].f) break; [heap[i], heap[c]] = [heap[c], heap[i]]; i = c; } } return r; };
    push({ p: p0, g: 0, f: 0, from: null }); best.set(key(p0), 0);
    for (let it = 0; heap.length && it < 200000; it++) { const n = pop(); if (n.g > (best.get(key(n.p)) ?? 1e9) + 1e-6) continue; if (Math.hypot(n.p.x - tx, n.p.y - ty) < .45) { const e = go(n.p, tx, ty); if (e) { const path = [e]; for (let m = n; m; m = m.from) path.push(m.p); return path.reverse(); } }
      for (let a = 0; a < 8; a++) { const X = tx + (Math.round((n.p.x - tx) / G) + [1, 1, 0, -1, -1, -1, 0, 1][a]) * G, Y = ty + (Math.round((n.p.y - ty) / G) + [0, 1, 1, 1, 0, -1, -1, -1][a]) * G, q = go(n.p, X, Y); if (!q) continue; const g = n.g + Math.hypot(X - n.p.x, Y - n.p.y) * (1 + .35 * near(X, Y, q.z)), k = key(q); if (g < (best.get(k) ?? 1e9) - 1e-6) { best.set(k, g); push({ p: q, g, f: g + Math.hypot(X - tx, Y - ty), from: n }); } } }
    return null; };
  let p = w.start(...phase.start.at);
  for (const s of place.path[phase.id] || []) {
    const straight = go(p, ...s.at); if (straight) { s.via = []; p = straight; continue; }
    const way = find(p, s.at); if (!way) { bad++; console.error(`${phase.id}: no way to "${s.title}"`); p = w.start(...s.at); continue; }
    s.via = []; let i = 0, at = p; while (i < way.length - 1) { let j = way.length - 1, e = null; for (; j > i; j--) { e = go(at, way[j].x, way[j].y); if (e && Math.abs(e.z - way[j].z) < .3) break; } if (j <= i) { j = i + 1; e = way[j]; } if (j < way.length - 1) s.via.push([+way[j].x.toFixed(2), +way[j].y.toFixed(2)]); at = e; i = j; } p = at;
    console.log(phase.id, s.title, JSON.stringify(s.via));
  }
}
if (write) writeFileSync(file, JSON.stringify(place, null, 1) + (readFileSync(file, 'utf8').endsWith('\n') ? '\n' : ''));
process.exit(bad ? 1 : 0);
