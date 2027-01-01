// Finds the way round for a leg of the guide that check.mjs calls barred: node tools/places/route.mjs <place> <phase> <x,y of the last stop> <x,y of the next>
// Searches the ground of the walk in steps of half a metre and prints as few turning points as it can, for `via` in place.json. Doors and lanes count as open where the visitor fits.
import { readFileSync } from 'node:fs';
import { Walk, crews } from '../../public/places/walk.mjs';
const [slug, phase, from, to] = process.argv.slice(2), dir = new URL(`../../public/places/${slug}/`, import.meta.url), read = f => JSON.parse(readFileSync(new URL(f, dir)));
const nav = read(`walk-${phase}.json`), a = from.split(',').map(Number), b = to.split(',').map(Number), S = .5;
crews(read('place.json'), nav, phase);
const w = new Walk(nav), s = w.start(...a), key = (i, j) => `${i},${j}`, seen = new Map([[key(0, 0), { p: s, i: 0, j: 0, g: 0, last: null }]]), open = [seen.get(key(0, 0))];
const go = (p, x, y) => { const r = w.way(p, [[x, y]])?.at(-1); return r && Math.hypot(r[0] - x, r[1] - y) < .3 ? { x: r[0], y: r[1], z: r[2] } : null; };
let end = null, near = open[0];
const far = n => Math.hypot(n.p.x - b[0], n.p.y - b[1]);
while (open.length && !end && seen.size < 60000) {
  let k = 0; for (let i = 1; i < open.length; i++) if (open[i].g + far(open[i]) < open[k].g + far(open[k])) k = i;
  const n = open.splice(k, 1)[0]; if (n.shut) continue; n.shut = true;
  if (far(n) < far(near)) near = n;
  if (far(n) < 1.2 && go(n.p, ...b)) { end = n; break; }
  for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) {
    const i = n.i + di, j = n.j + dj, o = seen.get(key(i, j)), g = n.g + S * Math.hypot(di, dj);
    if (o && (o.shut || o.g <= g)) continue;
    const p = go(n.p, a[0] + i * S, a[1] + j * S); if (!p) continue;
    const m = { p, i, j, g, last: n }; seen.set(key(i, j), m); open.push(m);
  }
}
if (!end) { console.log(`no way; the nearest point reached is ${near.p.x.toFixed(1)}, ${near.p.y.toFixed(1)} (${seen.size} looked at)`); process.exit(1); }
const line = []; for (let n = end; n; n = n.last) line.unshift(n.p);
line.push({ x: b[0], y: b[1] });
const via = []; let p = line[0], i = 0;
while (i < line.length - 1) { let j = line.length - 1; while (j > i + 1 && !go(p, line[j].x, line[j].y)) j--; const q = go(p, line[j].x, line[j].y) || line[j]; if (j < line.length - 1) via.push([+line[j].x.toFixed(1), +line[j].y.toFixed(1)]); p = q; i = j; }
console.log(JSON.stringify(via), `${end.g.toFixed(0)} m`);
