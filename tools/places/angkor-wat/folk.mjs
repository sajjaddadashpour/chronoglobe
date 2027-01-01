// The people: a family at home, two carvers at the wall and two visitors in the gallery (shapes: people.py). Who they are and where
// they stand is ours. That work on the wall was still going on is a guess from the unfinished stretches of the temple.
import { HOME } from './home.mjs';
import { LOOM, MORTAR } from './housework.mjs';

export const folkMaterials = { person: { colour: 'ffffff', surface: 'cloth', rough: .9 } };

export function folk(S, z, floor, wallFace) {
  if (!S.has('people')) return; const top = z + HOME.high + .02, half = Math.PI / 2;
  const stand = (name, x, y, h, rot, tall = 1.5, r = .3) => { S.statue('people', 'person', name, { x, y, z: h, rot, s: 1 }, 24); S.post(x, y, r, h, h + tall); };
  stand('pounder', MORTAR[0] + .34, MORTAR[1], top, Math.PI, 1.5, .25);
  stand('weaver', LOOM[0], LOOM[1], top + .015, 0, 1, .35);
  stand('cook', -65.5 + .62, -174.5 + .28, top, Math.PI + .42, 1, .3);
  stand('farmer', -60.2, -173.4, top, 2.4);
  stand('carver', -23.4, wallFace - .5, floor, half);
  stand('carver2', -21.6, wallFace - .52, floor, half, 1, .3);
  stand('noble', -47.6, wallFace - .72, floor, half - .25);
  stand('lady', -46.7, wallFace - .66, floor, half + .2);
}
