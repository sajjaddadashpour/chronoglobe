// The night of the festival, about 1520, in the king's court. Paes stood here and wrote down what he saw; place.json says what is his and what is ours.
import { random } from '../lib.mjs';
import { chart } from '../nature.mjs';
import { BEACONS, cars, dibba, gate, hall, kolam, torches, towers, verandahs, walls } from './court.mjs';
import { cast } from './cast.mjs';
import { axis, ground, ease, Land, natural, noise, slope } from './court_land.mjs';

export function scene(S) {
  S.nav.bars ||= []; S.lamps = []; S.fires = [];
  const xs = axis(-100, 44, 3.2, 20, 3200, 36000, 1.13), ys = axis(-52, 52, 3.2, 20, 3200, 36000, 1.13), L = new Land(xs, ys, ground); L.natural = natural;
  dibba(S); hall(S); verandahs(S); walls(S); gate(S); towers(S); cars(S); kolam(S, L.at); torches(S); cast(S, L.at); L.draw(S, 'hills');
  S.nature = chart([-320, -260, 260, 260], 2.4, (x, y) => { const e = Math.max(Math.max(-200 - x, x - 60, 0), Math.max(-80 - y, y - 80, 0)), n = .5 + .5 * noise(x / 9, y / 9, 3), out = ease(0, 60, e - 20 * n); return [1 - .75 * out, 0, .5 * out * n, .15 * slope(x, y)]; });
  if (process.env.TELL) console.log(BEACONS.length, 'beacons'); return { L, posts: S.nav.posts };
}
void random;
