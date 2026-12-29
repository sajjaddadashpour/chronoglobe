// People. Nobody here is a portrait: faces, dress and poses are illustration (people.py).
import { FLOOR, K } from './church.mjs';
import { ground, OAK } from './land.mjs';

export function life(S, { kurin }) {
  const who = (name, [x, y], [tx, ty], z = ground(x, y) + .03) => {if (process.env.NOPEOPLE) return; S.statue('people', 'person', name, { x, y, z, rot: Math.atan2(ty - y, tx - x) }, 22); S.post(x, y, .26, z - .3, z + 1.7); }, IN = FLOOR + .002, east = [4.4, 0];
  // in the church, after the service of the feast
  who('priest', [.9, -.95], [-3, .3], IN); who('soldier', [.95, 1.75], [.4, 1.0], IN); who('woman', [-.75, 2.6], [0, 5], IN); who('elder', [-2.6, -2.2], east, IN); who('girl', [-1.35, 3.0], [0, 5], IN);
  // the square: guests of the feast, and Cossacks of the show
  who('cossack', [-9.6, -13.2], [-6, -16]); who('cossack2', [-7.2, -14.6], [-9.6, -13.2]); who('woman', [6.8, -9.2], [2.5, -12.8]); who('elder', [7.9, -9.8], [2.5, -12.8]); who('girl', [6.2, -10.1], [2.5, -12.8]); who('cossack', [21.6, -22.6], [17, -14]); who('cossack2', [43.6, -52.8], [48, -66]); who('elder', [-13.4, 3.2], [0, 0]); who('elder', [-14.2, 11.6], [-2, 4]); who('soldier', [9.6, 13.4], [3, 12]); who('woman', [-57.4, 58.6], [-52, 64]); who('cossack2', [-70.3, 60.8], [-76, 66]);
  { const s = kurin.front === 'n' ? 1 : -1, z = kurin.z + .205, at = (u, v) => kurin.at(u, v * s).slice(0, 2); who('cossack', at(-1.2, -.6), at(-6, .9), z); who('elder', at(1.35, .2), at(-3, 0), z); }
  S.flocks.push([4, 0, 22, 26, 12], [-30, 30, 12, 20, 8]); void K;
}
export function mourners(S) { const who = (name, [x, y], [tx, ty]) => {if (process.env.NOPEOPLE) return; const z = ground(x, y) + .02; S.statue('people', 'person', name, { x, y, z, rot: Math.atan2(ty - y, tx - x) }, 22); S.post(x, y, .26, z - .3, z + 1.7); }; who('firefighter', [-11.6, 7.4], [-5, 2]); who('firefighter', [-13.2, 5.6], [-6, 0]); who('firefighter', [11.8, -8.2], [5, -2]); who('priest', [7.9, 14.8], [2, 4]); }
export const travellers = S => { void S; void OAK; };
