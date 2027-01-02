// Who is about in the town on this morning. Every person, animal and place is ours; the kinds of work are known from villages of this age nearby.
import { ground } from './land.mjs';
import { pot, oven, quern, loom } from './household.mjs';
import { bar, block } from './town.mjs';

const post = (S, x, y, r, z, h) => S.post(x, y, r, z - .3, z + h);
export const who = (S, name, x, y, tx, ty, z = ground(x, y)) => { if (process.env.NOPEOPLE) return; S.statue('people', 'person', name, { x, y, z: z + .03, rot: Math.atan2(ty - y, tx - x) }, 24); post(S, x, y, .26, z, 1.7); };
export const beast = (S, k, x, y, rot, s = 1, z = ground(x, y)) => { S.statue('herds', 'hide', k, { x, y, z, rot, s }, 26); post(S, x, y, .34, z, 1.1); };
// The yard before the house that the guide stops at: bread, flour and cloth.
export function court(S, H) {
  const c = Math.cos(H.rot), s = Math.sin(H.rot), out = (u, d) => [H.x + u * c + (H.b + d) * s, H.y + u * s - (H.b + d) * c], g = p => ground(...p), door = H.door - H.a, side = door > 0 ? -1 : 1, turn = H.rot;
  const L = out(side * (H.a * .42), .42); loom(S, ...L, g(L), turn); post(S, ...L, .5, g(L), 1.6);
  const Q = out(side * (H.a - .1), 2.0); quern(S, ...Q, g(Q), turn + (side > 0 ? Math.PI : 0), true); { const p = out(side * (H.a - .1) - side * -.62, 2.0); who(S, 'grinder', ...p, ...Q); }
  const O = out(-side * .35, .62); oven(S, ...O, g(O) - .02, 1); const G = out(-side * .25, 1.7); who(S, 'grandmother', ...G, ...out(side * H.a * .5, 2.6));
  for (const [k, u, d, z] of [['jar', door + side * .72, .30, 1], ['jar', door + side * 1.1, .34, .85], ['bowl', H.a * side * .7, 1.65, 1], ['basket', H.a * side * .75, 2.7, 1], ['cook', side * .35, .5, 1]]) { const p = out(u, d); pot(S, k, ...p, g(p) - .015, z, u * 3); }
  beast(S, 'dog', ...out(-side * 1.7, 3.3), turn + 2.4, .85); return { door, side, out };
}
export function people(S, pens) {
  who(S, 'reaper', 101.4, -507.2, 98, -509.6); who(S, 'drawer', 105.2, -503.4, 101, -507); who(S, 'reaper', 88.5, -552, 84, -549);
  who(S, 'guard', 12.9, -500.3, 40, -506); who(S, 'elder', 14.6, -506.6, 12.9, -500.3); who(S, 'watergirl', 33.5, -499.1, 14, -503); who(S, 'drawer', 57.4, -516.9, 55.2, -520.2); who(S, 'drawer', 25.75, -521.2, 23, -527, ground(27, -519.6) + .02); who(S, 'watergirl', 60.5, -507.5, 44, -498);
  who(S, 'watergirl', -20.5, -504.0, -40, -506); who(S, 'elder', -47.5, -506.9, -30, -505); who(S, 'shepherd', 69.5, -481, 78, -474);
  for (const [k, x, y, r, s] of [['goat', 74, -478.5, .4, 1], ['goat', 77.5, -474.6, 2.2, .95], ['goat', 72.6, -473.2, 5.2, .9], ['goat', 80.4, -479.4, 1.2, 1], ['goat', 78.2, -469.8, 3.8, .7], ['dog', 67.3, -478.2, .9, 1], ['donkey', 40.6, -496.6, 3.0, 1], ['donkey', 107.6, -508.8, 2.2, 1]]) beast(S, k, x, y, r, s);
  pens.forEach(([x, y, r], i) => { if (i % 3 === 0) beast(S, 'goat', x, y, r + i, .9); });
}
