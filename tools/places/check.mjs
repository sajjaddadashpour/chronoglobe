// Walk every guided path on foot with the visitor's own rules:  node tools/places/check.mjs persepolis
// Fails if a path runs into a wall, up a ledge or off an edge, so a visitor can always reach each stop.
import { readFileSync } from 'node:fs';
import { Walk, crews } from '../../public/places/walk.mjs';

const slug = process.argv[2], dir = new URL(`../../public/places/${slug}/`, import.meta.url), read = f => JSON.parse(readFileSync(new URL(f, dir))), place = read('place.json'), walls = id => { const nav = read(`walk-${id}.json`); crews(place, id, nav); return nav; };
let bad = 0;
for (const phase of place.phases) {
  const w = new Walk(walls(phase.id)), stops = place.path[phase.id] || [];
  let p = w.start(...phase.start.at); const say = m => { bad++; console.error(`${phase.id}: ${m}`); };
  if (p.z === null || w.blocked(p.x, p.y, p.z)) say('the start is inside a wall');
  for (const s of stops) for (const [x, y] of [...s.via, s.at]) {
    for (let n = 0; Math.hypot(x - p.x, y - p.y) > .06; n++) {
      const d = Math.hypot(x - p.x, y - p.y), k = Math.min(.12, d) / d, q = w.move(p, (x - p.x) * k, (y - p.y) * k);
      if (n > 9000 || (q.x === p.x && q.y === p.y)) { say(`"${s.title}": stuck at ${p.x.toFixed(1)}, ${p.y.toFixed(1)}, ${p.z.toFixed(1)} on the way to ${x}, ${y}`); p = w.start(x, y); break; } p = q;
    }
  }
  console.log(`${phase.id}: ${stops.length} stops`);
}
for (const road of place.roads || []) for (const s of [...road.lead, road.hub, ...road.ways.flatMap(w => w.stops)]) { // a road may take the visitor straight to a stop: it must be open ground there
  const w = new Walk(walls(s.phase || road.phase)), p = w.start(...s.at); if (p.z === null || w.blocked(p.x, p.y, p.z)) { bad++; console.error(`road ${road.id}: "${s.title}" is inside a wall`); }
}
process.exit(bad ? 1 : 0);
