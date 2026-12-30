// Where a visitor can stand near the guide's stops, with the true height of the floor:  node tools/places/stand.mjs <place> <phase> [ways from each stop]
// It walks the guided path by the viewer's own rules and strolls from every stop in many directions. Used by backs.py.
import { readFileSync } from 'node:fs';
import { Walk, crews } from '../../public/places/walk.mjs';

const [slug, id, ways = 14] = process.argv.slice(2), read = f => JSON.parse(readFileSync(new URL(`../../public/places/${slug}/${f}`, import.meta.url))), place = read('place.json'), nav = read(`walk-${id}.json`);
crews(place, id, nav); const w = new Walk(nav), out = []; let p = w.start(...place.phases.find(q => q.id === id).start.at), seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
for (const s of place.path[id] || []) {
  if (s.far || s.above) p = w.start(...s.at); else for (const a of [...s.via, s.at]) { const steps = w.way(p, [a]), q = steps?.at(-1); p = q ? { x: q[0], y: q[1], z: q[2] } : steps ? p : w.start(...a, p.z + 1.5); }
  out.push([p.x, p.y, p.z]);
  for (let n = 0; n < +ways; n++) { let q = p; const a = (n + rnd()) / ways * 2 * Math.PI, far = 3 + rnd() * 19; for (let d = 0; d < far; d += .12) { const r = w.move(q, Math.cos(a) * .12, Math.sin(a) * .12); if (r === q) break; q = r; } if (Math.hypot(q.x - p.x, q.y - p.y) > .5) out.push([q.x, q.y, q.z]); }
}
console.log(JSON.stringify(out));
