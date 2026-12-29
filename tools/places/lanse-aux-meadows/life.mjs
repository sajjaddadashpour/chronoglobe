// People and gulls. What work was done where follows the finds; who did it, their faces, dress and poses are illustration.
import { ground } from './land.mjs';
import { frame } from './turf.mjs';

export function life(S, H) {
  const who = (name, [x, y], [tx, ty]) => { const z = ground(x, y) + .035; S.statue('people', 'person', name, { x, y, z, rot: Math.atan2(ty - y, tx - x) }, 22); S.post(x, y, .26, z - .3, z + 1.7); };
  const F = frame(H.F.rooms[2]), shed = frame(H.F.rooms[4]), D = frame(H.D.rooms[0]), smithy = frame(H.A.rooms[1]);
  // the shore: two men look out over the bay, one works at the boat
  who('leader', [-65.6, 67.4], [-150, 88]); who('hunter', [-64.6, 66.3], [-150, 88]); who('youth', [-69.2, 73.6], [-73, 72]);
  who('hunter', [-18.3, 50.7], [-20, 49]); who('cook', [-21.5, 49.7], [-20, 49]); // the fire out of doors
  who('mender', shed.at(-.9, 1.22), shed.at(.3, .1));
  who('cook', F.at(2.2, .78), F.at(1.4, 0)); who('youth', F.at(-1.4, -.55), F.at(1, 0)); who('spinner', F.at(4.4, .85), F.at(-6, 0));
  who('leader', D.at(-1.35, .72), D.at(4.4, -.4)); who('spinner', D.at(-1.75, -.75), D.at(4.4, .2)); who('cook', D.at(2.35, .80), D.at(.8, .1));
  who('carpenter', [2.46, -2.02], [1.9, -1.8]); who('youth', [4.6, 12.2], [-3, 10]); who('hunter', [-2.3, -21.6], [-2, -40]);
  { const a = smithy.at(1.0, .25), l = Math.hypot(a[0] + 10.3, a[1] + 51.4), u = [(a[0] + 10.3) / l, (a[1] + 51.4) / l]; who('smith', [a[0] + u[1] * .60 + u[0] * .12, a[1] - u[0] * .60 + u[1] * .12], a); } // seen from the side by whoever comes in
  who('youth', smithy.at(-.35, 1.0), smithy.at(1.5, 1.45));
  who('smith', [-78.75, -45.0], [-79.7, -44.55]); who('youth', [-78.62, -43.72], [-79.6, -44.0]); // the furnace: one at the bellows
  S.flocks.push([-84, 84, 5, 20, 14], [-70, 20, 7, 24, 9], [-30, 40, 13, 30, 7]);
}
