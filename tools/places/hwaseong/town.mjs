import { field } from './hanok.mjs';
import { Rampart, EAST, WEST, laid, layer } from './wall.mjs';
import { DECK, HILL, clamp } from './land.mjs';
import { NG } from './north.mjs';
import { cheek } from './brickwork.mjs';
export function ramparts(S, land, { stage }) {
  const E = new Rampart(land, EAST, [[97, -45.5, 5.0], [90.6, -41.3, 4.9], [80, -27.5, 5.0], [73.9, -15.3, 5.3], [67.3, -11.1, 5.3], [62.4, -4.4, 5.3], [56.3, -7.1, 5.3], [50.2, -3.4, 4.6], [33.7, -2.7, 3.4], [34.3, -9.4, 2.9], [25.4, -10.1, DECK]]), W = new Rampart(land, WEST, [[11.2, -10.1, DECK], [3.2, -9.9, 2.9], [2, -1.1, 3.4], [-20.9, 12.8, 3.7], [-241.3, 164.4, 7.2], [-262, 151, 8.9]]);
  const at = (L, x, y) => L.s(x, y), e0 = at(E, 700, 24), dg0 = at(E, 93.75, -43.95), dg1 = at(E, 87.45, -37.25), p0 = at(E, 70, -13), p1 = at(E, 55.9, -7.4), g1 = at(E, 34.2, -8.2);
  E.face(S, 'wall', at(E, 183, -33.4), at(E, 134.7, -63.7), false); E.face(S, 'wall', at(E, 134.7, -63.7), dg0, true); E.face(S, 'wall', dg1, p0, true); E.face(S, 'wall', p1, g1, true);
  E.bank(S, 'wall', at(E, 183, -33.4), dg0); E.bank(S, 'wall', dg1, p0, { wide: 2.6 }); E.bank(S, 'wall', p1, g1, { wide: 2.6 });
  if (stage === 'done') { E.parapet(S, 'parapet', at(E, 183, -33.4), dg0); E.parapet(S, 'parapet', dg1, p0); E.parapet(S, 'parapet', p1, g1); } else for (const [a, b] of [[at(E, 183, -33.4), dg0], [dg1, p0], [p1, g1]]) E.barrier(S, a, b);
  const w0 = at(W, 3.2, -9.0), w1 = at(W, -30, 40), w2 = at(W, -268.6, 148), w3 = at(W, NG.x + Math.cos(NG.rot) * 28.4 - Math.sin(NG.rot) * 5, NG.y + Math.sin(NG.rot) * 28.4 + Math.cos(NG.rot) * 5); W.face(S, 'wall', w0, w1, true); W.face(S, 'wall', w1, w2, false); W.bank(S, 'wall', w0, w3); W.bank(S, 'wall', w3, w2, { wide: 2.6, run: .01 }); if (stage === 'done') W.parapet(S, 'parapet', w0, w2); else W.barrier(S, w0, w2);
  E.barrier(S, p0 - 16, p1, HILL.z + 2.6);
  for (const [L, q, e] of [[E, g1, [33.9, -10.2]], [W, w0, [3.4, -10.2]]]) { const a = L.spot(q); S.nav.bars.push({ l: [a[0], a[1], ...e, .35], z: -8, h: DECK + .3 }); } // where the wall meets the bridge
  for (const [L, box] of [[E, [[33, -70], [185, 0]]], [W, [[-262, -20], [6, 172]]]]) field(S, box, (x, y) => L.stand(x, y), .75, { s: 1 });
  // beside the dark gate the bank ends behind a wall of brick on each hand, which goes down with it
  for (const [s, k] of [[dg0 + .02, 1], [dg1 - .02, -1]]) { const q = dgEnd(E, s, land), a = E.spot(s, -2.5), b = E.spot(s, -q.o); const top = t => q.at(2.5 + t) + .32, foot = t => { const p = E.spot(s, -2.5 - t); return land.at(p[0], p[1]); }, l = q.o - 2.5; k < 0 ? cheek(S, 'dark-gate', b, a, t => foot(l - t), t => top(l - t), { seed: 97 }) : cheek(S, 'dark-gate', a, b, foot, top, { seed: 98 }); }
  // where the wall meets the bridge of the water gate it ends in a face of stones
  for (const [L, s, k] of [[E, g1, 1], [W, w0, -1]]) { const q = dgEnd(L, s - k * .1, land), l = q.o - .02, o = t => k > 0 ? -.02 - t : t - q.o, hi = t => o(t) > -2.5 ? L.z(s) - .03 : Math.min(L.z(s) - .03, q.at(-o(t)) + .05), lo = t => { const p = L.spot(s, o(t)); return Math.min(land.at(p[0], p[1]), DECK) - 1.2; }, lean = z => .08 * (L.z(s) - z) + .05 * Math.sin(clamp((L.z(s) - z) / 5) * 3.14), P = (t, z, e = 0) => L.spot(s + k * (.03 - e), o(t) + lean(z) * clamp(1 + o(t) / 2), z); // its outer edge leans with the wall's face
    laid(layer(S, 'wall'), (t, z) => P(t, z), 0, l, lo, hi, { seed: 101 + k, size: .7, rise: .45 }); const J = S.mesh('wall', 'joints'); for (let i = 0; i < 10; i++) { const a = l * i / 10, b = l * (i + 1) / 10, F = [P(a, lo(a), .05), P(b, lo(b), .05), P(b, hi(b), .05), P(a, hi(a), .05)]; J.quad(...F); J.quad(...F.reverse()); } }
  // behind the stair of the north gate there is no room for a bank: a wall of stones holds the earth, and the bank ends beside it
  { const l = w2 - w3, P = (u, z) => W.spot(w2 - u, -3.24, z), g = (u, o = -4.2) => { const p = W.spot(w2 - u, o); return land.at(p[0], p[1]); }; laid(layer(S, 'wall'), P, 0, l, u => g(u) - .4, u => W.z(w2 - u) - .02, { seed: 77, size: .8, rise: .48 }); const J = S.mesh('wall', 'joints'); for (let i = 0; i < 8; i++) { const a = l * i / 8, b = l * (i + 1) / 8, Q = (u, z) => W.spot(w2 - u, -3.19, z); J.quad(Q(a, g(a) - .4), Q(b, g(b) - .4), Q(b, W.z(w2 - b) - .03), Q(a, W.z(w2 - a) - .03)); }
    const s = w3 - .02, q = dgEnd(W, s - .1, land), a = W.spot(s, -3.2), b = W.spot(s, -q.o); cheek(S, 'wall', a, b, t => { const p = W.spot(s, -3.2 - t); return land.at(p[0], p[1]); }, t => q.at(3.2 + t) + .3, { seed: 99 }); }
  return { E, W };
}

const dgEnd = (L, s, land) => { let o = 2; const at = o => { const p = L.spot(s, -o), z = L.stand(...L.spot(s + (L.stand(...p) === null ? .1 : 0), -o)); return z ?? land.at(p[0], p[1]); }; while (o < 16 && at(o) > land.at(...L.spot(s, -o)) + .15) o += .25; return { o, at }; };
