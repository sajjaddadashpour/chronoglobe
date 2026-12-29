import { field } from './hanok.mjs';
import { Rampart, EAST, WEST } from './wall.mjs';
import { DECK, HILL } from './land.mjs';
export function ramparts(S, land, { stage }) {
  const E = new Rampart(land, EAST, [[97, -45.5, 5.0], [90.6, -41.3, 4.9], [80, -27.5, 5.0], [73.9, -15.3, 5.3], [67.3, -11.1, 5.3], [62.4, -4.4, 5.3], [56.3, -7.1, 5.3], [50.2, -3.4, 4.6], [33.7, -2.7, 3.4], [34.3, -9.4, 2.9], [25.4, -10.1, DECK]]), W = new Rampart(land, WEST, [[11.2, -10.1, DECK], [3.2, -9.9, 2.9], [2, -1.1, 3.4], [-20.9, 12.8, 3.7], [-241.3, 164.4, 7.2], [-262, 151, 8.9]]);
  const at = (L, x, y) => L.s(x, y), e0 = at(E, 700, 24), dg0 = at(E, 95.3, -46), dg1 = at(E, 88.2, -36.6), p0 = at(E, 70, -13), p1 = at(E, 55.9, -7.4), g1 = at(E, 34.2, -8.2);
  E.face(S, 'wall', at(E, 183, -33.4), at(E, 134.7, -63.7), false); E.face(S, 'wall', at(E, 134.7, -63.7), dg0, true); E.face(S, 'wall', dg1, p0, true); E.face(S, 'wall', p1, g1, true);
  E.bank(S, 'wall', at(E, 183, -33.4), dg0); E.bank(S, 'wall', dg1, p0, { wide: 2.6 }); E.bank(S, 'wall', p1, g1, { wide: 2.6 });
  if (stage === 'done') { E.parapet(S, 'parapet', at(E, 183, -33.4), dg0); E.parapet(S, 'parapet', dg1, p0); E.parapet(S, 'parapet', p1, g1); } else for (const [a, b] of [[at(E, 183, -33.4), dg0], [dg1, p0], [p1, g1]]) E.barrier(S, a, b);
  const w0 = at(W, 3.2, -9.0), w1 = at(W, -30, 40), w2 = at(W, -268.6, 148); W.face(S, 'wall', w0, w1, true); W.face(S, 'wall', w1, w2, false); W.bank(S, 'wall', w0, w2); if (stage === 'done') W.parapet(S, 'parapet', w0, w2); else W.barrier(S, w0, w2);
  E.barrier(S, p0 - 16, p1, HILL.z + 2.6);
  for (const [L, q, e] of [[E, g1, [33.9, -10.2]], [W, w0, [3.4, -10.2]]]) { const a = L.spot(q); S.nav.bars.push({ l: [a[0], a[1], ...e, .35], z: -8, h: DECK + .3 }); } // where the wall meets the bridge
  for (const [L, box] of [[E, [[33, -70], [185, 0]]], [W, [[-262, -20], [6, 172]]]]) field(S, box, (x, y) => L.stand(x, y), .75);
  return { E, W };
}
