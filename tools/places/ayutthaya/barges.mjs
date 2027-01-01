// The boats of the King's procession, for sculptures.py: node tools/places/ayutthaya/barges.mjs > barges.json
// Each boat is two shapes that travel together: what is wood, cloth and skin, and what is gold. sculptures.py seats simple paddlers in `_far`; close by, real figures sit in the boat (life.mjs, `crew`).
import { balon } from './boats.mjs';
import { mix } from './thai.mjs';
const { abs } = Math;
export const FLEET = { 'run-king': { L: 36, seats: 40, roof: 'king', skin: 'gilt' }, 'run-state': { L: 30, seats: 30, roof: 'seat', skin: 'lacquerred' }, 'run-guard': { L: 33, seats: 38, roof: null, skin: 'stencil' } };
// where the paddlers sit: along the boat, across it, height
export const seatsOf = name => { const { L, seats, roof } = FLEET[name], out = []; for (let i = 0; i < seats; i++) { const s = mix(-.80, .80, i / (seats - 1)), u = s * L / 2; if (roof && abs(u) < (roof === 'king' ? 3 : 2)) continue; for (const v of [-1, 1]) out.push([+(u - .1).toFixed(3), +(v * .62 * (1 - abs(s) ** 3.4) ** .5).toFixed(3), +(.42 + .9 * abs(s) ** 6).toFixed(3)]); } return out; };
const INK = { lacquerred: [176, 40, 28], boatin: [112, 82, 58], stencil: [214, 122, 44], clothred: [176, 38, 34], clothgold: [214, 156, 60], clothwhite: [226, 220, 206], white: [236, 232, 222] };
const out = {}; for (const name in FLEET) for (const far of [false, true]) {
  const K = balon(!far, FLEET[name]), parts = K.m;
  for (const [tag, keep] of [['', m => m !== 'gilt'], ['-gold', m => m === 'gilt']]) { const P = [], I = [], C = []; for (const [m, g] of Object.entries(parts)) { if (!keep(m) || !g.i.length) continue; const n = P.length / 3; for (const x of g.p) P.push(+x.toFixed(4)); for (const i of g.i) I.push(i + n); for (let i = 0; i < g.p.length / 3; i++) C.push(...(m === 'gilt' ? [255, 255, 255] : INK[m])); } out[name + tag + (far ? '_far' : '')] = { p: P, i: I, c: C, seats: far ? seatsOf(name) : [] }; } }
if (process.argv[1]?.endsWith('barges.mjs')) { process.stdout.write(JSON.stringify(out)); for (const k in out) console.error(k, out[k].i.length / 3); }
