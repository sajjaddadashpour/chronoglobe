// People and animals: who stands and walks where. All of it is illustration: that these things were done here is known, not by whom or on which spot.
import { random } from '../lib.mjs';
import { on, YARD, HOLES } from './circle.mjs';
import { fire, FIRES, HOME, MIDDEN, PEN, way } from './village.mjs';

const NAMES = ['herder', 'woman', 'elder', 'girl', 'traveller', 'cook', 'archer', 'mason'];
export function life(S, L) {
  if (S.phase === 'after') return;
  const at = (x, y) => L.at(x, y), who = (name, x, y, tx, ty, z = at(x, y)) => { S.statue('people', 'person', name, { x, y, z: z + .04, rot: Math.atan2(ty - y, tx - x) }, 22); S.post(x, y, .26, z - .3, z + 1.7); };
  const beast = (kind, x, y, rot, s = 1) => { S.statue('animals', 'hide', kind, { x, y, z: at(x, y) + .02, rot, s }, 26); S.post(x, y, kind === 'ox' ? .6 : .28, at(x, y) - .3, at(x, y) + 1.2); };
  const rnd = random(505), group = (c, r, names, a0 = rnd() * 6) => names.forEach((n, i) => { const a = a0 + i / names.length * 6.283 + (rnd() - .5) * .3, x = c[0] + Math.cos(a) * r, y = c[1] + Math.sin(a) * r; who(n, x, y, c[0] + rnd() - .5, c[1] + rnd() - .5); });
  const route = (path, speed, list) => { const P = []; for (let i = 1; i < path.length; i++) { const L_ = Math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]), n = Math.max(1, Math.round(L_ / 4)); for (let j = 0; j < n; j++) { const x = path[i - 1][0] + (path[i][0] - path[i - 1][0]) * j / n, y = path[i - 1][1] + (path[i][1] - path[i - 1][1]) * j / n; P.push([+x.toFixed(2), +y.toFixed(2), +(at(x, y) + .08).toFixed(2)]); } } S.troupes.push({ path: P, speed, who: list }); };
  if (S.phase === 'before') { // a family has come to bury somebody
    const [x, y] = [HOLES[3][0] * .95, HOLES[3][1] * .95]; who('elder', x - 1.2, y - .7, x, y); who('woman', x - 1.5, y + .5, x, y); who('herder', x - .3, y - 1.5, x, y); who('girl', x - 2.1, y - .2, x, y); return;
  }
  if (S.phase === 'complete') { // everybody looks where the sun goes down
    const look = (n, a, p, t = -7, q = 0) => who(n, ...on(a, p), ...on(t, q)); look('elder', 6.4, -1.9); look('woman', 7.2, -2.7); look('girl', 6.9, -3.5); look('traveller', 4.3, 3.6); look('herder', 5.2, 4.2);
    look('archer', 24, 4.4); look('mason', 25.2, 5.3); look('cook', 23.6, 6.2); look('woman', 27, -5.4); look('elder', 28, -6.4); look('herder', 38, 5.6); look('girl', 37.2, 6.6);
    const F = on(67, -10); fire(S, 'fires', L, ...F, 1.1); group(F, 2.5, ['traveller', 'cook', 'archer', 'woman', 'herder'], .4); for (let i = 0; i < 26; i++) { const a = 62 + rnd() * 22, p = (rnd() < .5 ? -1 : 1) * (8 + rnd() * 17); if (Math.hypot(...on(a, p).map((v, k) => v - F[k])) > 4) look(NAMES[Math.floor(rnd() * 8)], a, p); }
    const Y = YARD; who('mason', Y[0] + 2.2, Y[1] - 4, Y[0] + 1, Y[1] - 1.5); who('traveller', Y[0] + 5.6, Y[1] - 1.6, Y[0] + 1, Y[1] - 1.5);
    route([on(128, 4), on(100, 3), on(84, 5.6), on(66, 1.6), on(50, .4), on(30, .6), on(20, 0)], .75, [['herder', 0, .6], ['woman', 1.9, -.5], ['girl', 3.3, .5], ['elder', 14, -.4], ['traveller', 15.8, .6], ['cook', 31, .2], ['mason', 45, -.6], ['archer', 46.8, .5], ['woman', 62, 0]]); return;
  }
  // the village
  for (const [i, F] of FIRES.entries()) { const all = [['cook', 'herder', 'girl', 'elder'], ['archer', 'woman', 'traveller', 'cook', 'mason'], ['woman', 'mason', 'elder', 'girl'], ['traveller', 'cook', 'archer', 'herder', 'elder']][i]; group(F, 2.7, all, i === 0 ? 1.5 : undefined); }
  { const c = Math.cos(HOME.rot), s = Math.sin(HOME.rot), W = (a, b) => [HOME.x + a * c - b * s, HOME.y + a * s + b * c]; who('woman', ...W(1.2, 1.15), ...W(0, 0)); who('elder', ...W(-1.35, 1.25), ...W(0, 0)); who('girl', ...W(1.7, -3.7), ...W(3, -8)); beast('dog', ...W(2.9, -3.9), 1.2 + HOME.rot); }
  who('mason', ...way(28, 7.6), ...way(26, 0)); who('elder', ...way(29.5, -6.6), ...way(26, 0)); who('woman', ...way(23.6, -6.2), ...way(26, 0)); who('traveller', ...way(7, 3.4), ...way(40, 0)); who('herder', ...way(6.2, -2.8), ...way(40, 0)); who('cook', ...way(5.2, -3.7), ...way(40, 0));
  who('herder', ...way(58, 31.8), ...PEN); who('archer', ...way(76, 8.2), ...way(77, 6.4)); who('traveller', ...way(77.2, 6.4), ...way(76, 8.2)); beast('dog', ...way(66, 33.4), 2.6);
  for (let i = 0; i < 15; i++) { const a = rnd() * 6.283, d = 1 + 3.2 * Math.sqrt(rnd()), k = rnd(); beast(k < .32 ? 'pig-lie' : k < .72 ? 'pig' : 'pig-pale', PEN[0] + Math.cos(a) * d * 1.2, PEN[1] + Math.sin(a) * d * .85, rnd() * 6.283, .82 + .22 * rnd()); }
  beast('dog', MIDDEN[0] - 3.2, MIDDEN[1] + 5.2, 4); for (const [s, o, r] of [[104, -26, 1], [109, -29, 1.7], [112, -24, .4], [116, 28, 3], [120, 31, 2.3]]) beast('ox', ...way(s, o), r);
  for (const [s, o] of [[90, 11], [93, 34], [44, -34], [100, -20], [26, 30], [12, -34], [-30, 8], [-34, 12]]) { const [x, y] = way(s, o); who(NAMES[Math.floor(rnd() * 8)], x, y, ...way(s - 10, o + 5)); if (rnd() < .6) who(NAMES[Math.floor(rnd() * 8)], x + 1, y + .5, x, y); }
  // new guests come up from the river with their pigs
  route([way(160, 2), way(120, 3.6), way(80, 3.2), way(50, 4), way(34, 7.6), way(24, 24), way(0, 40), way(-40, 46)], .8, [['herder', 0, .5], ['pig', 2.6, -.4], ['pig-pale', 3.9, .7], ['pig', 5.1, -.2], ['pig', 6.6, .6], ['dog', 8.4, -1], ['traveller', 9.6, .3], ['girl', 26, -.4], ['woman', 27.6, .6], ['elder', 48, 0], ['cook', 66, .5], ['mason', 67.8, -.6], ['archer', 92, .3]]);
}
