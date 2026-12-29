// People and animals of one June morning. That these things were done here is known; by whom, and on which spot, is not.
import { Geo, random } from '../lib.mjs';
import { ground, land, mix, toCut, toWay, ways } from './land.mjs';
import { bars } from './masonry.mjs';
import { CONDOR, FOUNTAINS, PLAZA, TOWER, block, boulder } from './temples.mjs';
import { SHAPES } from './houses.mjs';

export const flame = () => new Geo().lathe([[.0001, 1.31], [.15, 1.30], [.13, 1.335], [.06, 1.36], [.0001, 1.365]], 14);
export function hearth(S, el, x, y, z, s = 1) { for (let i = 0; i < 7; i++) { const a = i / 7 * 6.283; S.put(el, 'granite', 'hearthstone', () => boulder(.34, .26, .24, 400, { nu: 12, nv: 7 }), { x: x + Math.cos(a) * .42 * s, y: y + Math.sin(a) * .42 * s, z, rot: a, s }, null, 30); } S.put(el, 'charred', 'logs', () => bars(Array.from({ length: 7 }, (_, i) => { const a = i * .9, c = Math.cos(a), t = Math.sin(a); return [[[c * .4, t * .4, .04], [-c * .08, -t * .08, .2]], [.04, .03], 6]; })), { x, y, z, s }); for (const [a, b, c] of [[0, 0, .05], [.1, -.06, 0], [-.08, .1, -.02]]) S.put(el, 'flame', 'flame', flame, { x: x + a * s, y: y + b * s, z: z - 1.12 + c, s: 1 }); S.post(x, y, .4 * s, z - .5, z + 1.3); }
export function life(S, F) {
  if (process.env.NOPEOPLE) { const s = S.statue.bind(S); S.statue = (e, m, ...r) => e === 'people' || s(e, m, ...r); }
  const rnd = random(1911), put = (name, x, y, tx, ty, z = ground(x, y)) => { S.statue('people', 'person', name, { x, y, z: z + .04, rot: Math.atan2(ty - y, tx - x) }, 22); S.post(x, y, .24, z - .3, z + 1.7); }, beast = (kind, x, y, rot, s = 1) => { S.statue('animals', 'hide', kind, { x, y, z: ground(x, y) + .02, rot, s }, 26); S.post(x, y, .42, ground(x, y) - .3, ground(x, y) + 1.2); };
  const wayOf = n => land.ways.find(w => w.n === n).p.map(p => [p[0], p[1], p[2] + .07]), join = (...L) => { const out = []; for (const [n, back] of L) { const p = wayOf(n); out.push(...(back ? p.reverse() : p)); } const O = [out[0]]; for (const q of out) if (Math.hypot(q[0] - O.at(-1)[0], q[1] - O.at(-1)[1]) > 2.5) O.push(q); return O.map(q => q.map(v => +v.toFixed(2))); };
  // a train of llamas comes down from the pass to the storehouses; people cross the town
  if (!process.env.NOPEOPLE) S.troupes.push({ path: join([46, 0], [24, 0], [21, 0], [17, 0], [18, 0]), speed: .72, who: [['farmer', 0, 0], ['llama-load', 3.0, .3], ['llama-load', 5.4, -.3], ['llama-brown', 7.7, .25], ['llama-load', 10.1, -.2], ['farmer', 12.6, .2], ['weaver', 58, .2], ['girl', 59.6, -.3], ['steward', 120, 0]] });
  if (!process.env.NOPEOPLE) S.troupes.push({ path: join([33, 1], [20, 1]), speed: .8, who: [['mason', 0, .2], ['farmer', 1.8, -.3], ['weaver', 24, .2], ['mother', 50, 0]] });
  // the main square: a herd at rest
  const herd = [[34, 62], [37, 66], [31, 67], [40, 60], [28, 74], [35, 72], [43, 68], [24, 80], [30, 83], [46, 55], [39, 78], [8, 118], [12, 124], [4, 128]]; herd.forEach(([x, y], i) => beast(['llama', 'llama-brown', 'llama-rest', 'llama-dark'][i % 4], x + rnd(), y + rnd(), rnd() * 6.28, .92 + .14 * rnd())); put('girl', 33.2, 57.6, 34, 66); put('farmer', 27.4, 64.4, 34, 68);
  F.people(put, beast);
}
