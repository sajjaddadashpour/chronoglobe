// Build the 3D models of a place:  node tools/places/build.mjs persepolis   (Node 18+, no packages, no network)
// Reads public/places/<slug>/place.json and tools/places/<slug>/model.mjs; writes, beside place.json,
// model-<phase>.glb, walk-<phase>.json (floors and walls for walking) and build.json (what was built from what).
import { createHash } from 'node:crypto';
import { existsSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { Scene, glb } from './lib.mjs';
import { written } from './nature.mjs';
import { pack } from './pack.mjs';
import { both, solid } from './solid.mjs';

const slug = process.argv[2];
if (!/^[a-z0-9-]+$/.test(slug || '')) { console.error('usage: node tools/places/build.mjs <slug>'); process.exit(2); }
const root = new URL('../../', import.meta.url), out = new URL(`public/places/${slug}/`, root);
const inputs = [`public/places/${slug}/place.json`, 'tools/places/lib.mjs', 'tools/places/spread.mjs', `tools/places/${slug}/model.mjs`, `tools/places/${slug}/garden.mjs`, `tools/places/${slug}/terrain.json`, `public/places/${slug}/reliefs.json`].filter(f => existsSync(new URL(f, root)));
const code = readFileSync(new URL(`tools/places/${slug}/model.mjs`, root), 'utf8'); if (code.includes("'../nature.mjs'")) inputs.push('tools/places/nature.mjs'); if (code.includes("'../plants.mjs'")) inputs.push('tools/places/plants.mjs'); // shared shapes
for (const f of readdirSync(new URL(`tools/places/${slug}/`, root)).sort()) { const p = `tools/places/${slug}/${f}`; if (/\.(mjs|json)$/.test(f) && f !== 'site.json' && !inputs.includes(p)) inputs.push(p); }
if (inputs.some(f => f.endsWith('.mjs') && readFileSync(new URL(f, root), 'utf8').includes("'../trees.mjs'"))) inputs.push('tools/places/trees.mjs'); // great trees
if (inputs.some(f => f.endsWith('.mjs') && readFileSync(new URL(f, root), 'utf8').includes("'../waterside.mjs'"))) inputs.push('tools/places/waterside.mjs'); // plants, landings and palm roofs at the water
const place = JSON.parse(readFileSync(new URL(inputs[0], root)));
const { build, materials, added, fine } = await import(`./${slug}/model.mjs`);
const afar = existsSync(new URL(`./${slug}/afar.mjs`, import.meta.url)) ? await import(`./${slug}/afar.mjs`) : null; // what is seen only on the flight from above: its own file, outside the stored light
const sha = f => createHash('sha256').update(readFileSync(new URL(f, root))).digest('hex');
const report = { _doc: 'Written by tools/places/build.mjs. Do not edit.', inputs: Object.fromEntries(inputs.map(f => [f, sha(f)])), phases: {} };
const round = v => typeof v === 'number' ? Math.round(v * 1000) / 1000 : Array.isArray(v) ? v.map(round) : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, round(x)])) : v;
const site = existsSync(new URL(`tools/places/${slug}/site.json`, root)) ? JSON.parse(readFileSync(new URL(`tools/places/${slug}/site.json`, root))) : {}; if (site.solid) inputs.push('tools/places/solid.mjs'), report.inputs['tools/places/solid.mjs'] = sha('tools/places/solid.mjs');
let bad = 0;
for (const { id } of place.phases) {
  const S = new Scene(place, id, { ...materials, ...added?.[id] }); build(S, place); if (fine) S.fine = fine(id); if (site.solid) for (const g of [...S.meshes.values(), ...[...S.inst.values()].map(v => v.geo)]) solid(g); if (site.both) for (const [k, g] of [...S.meshes, ...[...S.inst].map(([k, v]) => [k, v.geo])]) if (site.both.some(b => k.startsWith(b))) both(g); // sticks right side out, with ends
  for (const [k, g] of [...S.meshes, ...[...S.inst].flatMap(([k, v]) => [[k, v.geo], [k + ' from afar', v.far]].filter(q => q[1]))]) if (g.p.some(v => !Number.isFinite(v))) { bad++; console.error(`${id}: ${k} has corners that are not a number, so it is not drawn`); }
  const m = glb(S, { place: slug, phase: id, element_records: 'place.json' });
  const Y = afar && new Scene(place, id, { ...materials, ...afar.materials }); if (afar) afar.build(Y, place); const y = Y && (Y.meshes.size || Y.inst.size) ? glb(Y, { place: slug, phase: id, element_records: 'place.json' }) : null;
  for (const e of place.elements) if (e.afar && e.phases[id] !== 'absent' && !y?.elements.includes(e.id)) { bad++; console.error(`${id}: no shape from afar for ${e.id}`); }
  if (y) writeFileSync(new URL(`afar-${id}.glb`, out), pack(y.bytes)); else rmSync(new URL(`afar-${id}.glb`, out), { force: true });
  const want = place.elements.filter(e => e.phases[id] !== 'absent' && !e.afar && !e.shared && ![...place.voices || [], ...[].concat(place.music || []), ...place.crews || []].some(v => v?.element === e.id)).map(e => e.id).sort(), missing = want.filter(e => !m.elements.includes(e));
  if (missing.length) { bad++; console.error(`${id}: no shape for ${missing.join(', ')}`); }
  const small = pack(m.bytes); writeFileSync(new URL(`model-${id}.glb`, out), small); writeFileSync(new URL(`walk-${id}.json`, out), JSON.stringify(round(S.nav)) + '\n');
  if (S.nature) writeFileSync(new URL(`nature-${id}.bin.gz`, out), written(S.nature)); // how bare, wet, grown and stony the ground is (nature.mjs)
  report.phases[id] = { elements: m.elements, triangles: m.triangles, bytes: small.length, shape: createHash('sha256').update(m.bytes).digest('hex'), files: Object.fromEntries([`model-${id}.glb`, `walk-${id}.json`, ...(y ? [`afar-${id}.glb`] : []), ...(S.nature ? [`nature-${id}.bin.gz`] : [])].map(f => [f, sha(`public/places/${slug}/${f}`)])) };
  if (y) console.log(id.padEnd(9), `from afar: ${y.triangles} triangles`);
  console.log(id.padEnd(9), `${m.elements.length} elements`, `${m.triangles} triangles`, `${(small.length / 1e6).toFixed(2)} MB`);
}
writeFileSync(new URL('build.json', out), JSON.stringify(report, null, 1) + '\n');
process.exit(bad ? 1 : 0);
