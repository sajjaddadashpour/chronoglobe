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
  for (const s of stops) { if (s.far || s.above) p = w.start(...s.at); // the visitor is set down there
    if (!s.far) // the way from stop to stop, walked just as the viewer walks it
    for (const a of [...s.via, s.at]) { const w1 = w.way(p, [a]), q = w1?.at(-1); if (!w1) say(`"${s.title}": the way is barred between ${p.x.toFixed(1)}, ${p.y.toFixed(1)}, ${p.z.toFixed(1)} and ${a}`); p = q ? { x: q[0], y: q[1], z: q[2] } : w1 ? p : w.start(...a, p.z + 1.5); }
    if (Math.hypot(p.x - s.at[0], p.y - s.at[1]) > .45) say(`"${s.title}": the walk ends beside the stop`); if (w.blocked(p.x, p.y, p.z)) say(`"${s.title}" is inside a wall`);
  }
  console.log(`${phase.id}: ${stops.length} stops`);
}
for (const road of place.roads || []) for (const s of [...road.lead, road.hub, ...road.ways.flatMap(w => w.stops)]) { // a road may take the visitor straight to a stop: it must be open ground there
  const w = new Walk(walls(s.phase || road.phase)), p = w.start(...s.at); if (p.z === null || w.blocked(p.x, p.y, p.z)) { bad++; console.error(`road ${road.id}: "${s.title}" is inside a wall`); }
}
process.exit(bad ? 1 : 0);
