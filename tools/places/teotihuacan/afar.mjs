// What a visitor sees of Teotihuacan only from high above, on the flight at the start and from the top of the Pyramid of the Sun: the great street with its temples,
// the Pyramid of the Moon, the Ciudadela and the compounds of the city round them. build.mjs writes it to afar-<time>.glb, apart from the model, so the stored light does not depend on it.
// city.json holds what is known of the plan: where mapped platforms and houses stand (OpenStreetMap) and which squares of the city were built up (a survey map, to about 20 m).
// Heights, storeys, stairs, temples, colours, the way platforms face where no plaza tells it, and every plan of a compound are guesses; place.json says so.
import { readFileSync } from 'node:fs';
import { Geo, random } from '../lib.mjs';
import { settle } from './sun.mjs';
import { house, KINDS, kit, place, platform, stair, storey } from './houses.mjs';
const city = JSON.parse(readFileSync(new URL('./city.json', import.meta.url)));
const land = settle(JSON.parse(readFileSync(new URL('./terrain.json', import.meta.url))));
const height = (x, y) => { const f = v => { let i = 0; while (i < land.xs.length - 2 && land.xs[i + 1] <= v) i++; return [i, (v - land.xs[i]) / (land.xs[i + 1] - land.xs[i])]; }, [c, u] = f(x), [r, v] = f(y), h = land.h; return (h[r][c] * (1 - u) + h[r][c + 1] * u) * (1 - v) + (h[r + 1][c] * (1 - u) + h[r + 1][c + 1] * u) * v; };
export const materials = { street: { colour: 'ddd2bd', surface: 'plaster', rough: .9 }, crown: { colour: '5d7439', surface: 'cloth', rough: .85, crown: [0, 0] }, crop: { colour: '66723a', surface: 'cloth', rough: .9 }, agave: { colour: '768871', surface: 'cloth', rough: .85 } };
const STREET = -767, WIDE = 24, EAST = 0, NORTH = 1, WEST = 2, SOUTH = 3;
// Three-temple groups away from the street: each temple faces the court they share.
const FACE = { 1073687061: EAST, 1073687062: NORTH, 1073687063: SOUTH, 1073687064: SOUTH, 1073687065: WEST, 1073687067: NORTH, 1073687068: SOUTH, 1073687066: EAST, 1073687069: NORTH, 1073687070: SOUTH };
const TALL = { 1073687061: 14, 1073687062: 11, 1073687063: 11, 1073687065: 12, 1073687066: 12 }; // the large mounds of these groups

export function build(S) {
  if (S.phase !== 'complete') return;
  const rnd = random(150), between = (a, b) => a + (b - a) * rnd(), taken = [], free = (x, y, a, b, gap = 2) => !taken.some(q => Math.abs(x - q[0]) < a + q[2] + gap && Math.abs(y - q[1]) < b + q[3] + gap), take = (x, y, a, b) => taken.push([x, y, a, b]);
  const low = (x, y, a, b) => Math.min(...[-1, 0, 1].flatMap(u => [-1, 0, 1].map(v => height(x + u * a, y + v * b)))), built = (x, y) => city.built[Math.floor((y - city.y0) / city.step)]?.[Math.floor((x - city.x0) / city.step)] || '.';
  const set = (el, x, y, z, turn, a, b, H, n, o) => { const T = kit(), q = turn % 2 ? [b, a] : [a, b]; platform(T, ...q, H, n, o); place(S, el, T, { x, y, z, rot: turn * Math.PI / 2 }); };
  take(-518.7, -292.4, 217, 189); take(0, 0, 60, 60);

  { // The Pyramid of the Moon: five sloping stages, a front platform of four storeys, and one long line of stairs towards the street.
    const x = -778, y = 465, z = height(x, y) - 1, T = kit(), H = 44, n = 5, lean = 8.4, ledge = 2.6, tall = H / n; let a = 65, b = 72; // a: half its depth, b: half its width
    for (let k = 0; k < n; k++) { const z0 = k * tall, z1 = z0 + tall, zm = z1 - 1.9, m = (zm - z0) / tall * lean, lo = [[-a, -b], [a, -b], [a, b], [-a, b]], up = [[m - a, m - b], [a - m, m - b], [a - m, b - m], [m - a, b - m]];
      for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; T.red.quad([...lo[i], z0], [...lo[j], z0], [...up[j], zm], [...up[i], zm]); }
      const q = [m - a + .4, a - m - .4, m - b + .4, b - m - .4]; storey(T, q, zm - .5, z1, 2); if (k) stair(T, q[1] + .1, a + 1.2, z0, z1, 11 - k * 1.1, 1.5, 0, z0 - 2);
      a = q[1] - ledge; b = q[3] - ledge; }
    place(S, 'moon-pyramid', T, { x, y, z, rot: -Math.PI / 2 }); take(x, y, 74, 67);
    set('moon-pyramid', x, 396, z, SOUTH, 23, 25, 17.5, 4, { top: false, discs: 1.5, wide: .38 }); take(x, 390, 24, 26);
    set('moon-pyramid', x, y + 1, z + H, SOUTH, b * .8, a * .82, 1.6, 1, {});
  }
  { // The great street: a floor of plaster, with cross platforms and stairs where the ground falls away to the south.
    const g = S.mesh('great-street', 'street'), pale = S.mesh('great-street', 'plaster'); for (let i = 0; i < 68; i++) { const y0 = 200 - i * 31, y1 = y0 - 31, z0 = height(STREET, y0) + .35, z1 = height(STREET, y1) + .35; g.quad([STREET - WIDE, y1, z1], [STREET + WIDE, y1, z1], [STREET + WIDE, y0, z0], [STREET - WIDE, y0, z0]); }
    const z = height(-778, 280) + .6; pale.box(-838, -716, 200, 376, z - 3, z);
    for (const y of [-558, -654, -782, -878, -1015]) { const T = kit(), B = kit(), H = 2.6, at = { x: STREET, y, z: height(STREET, y) + .3 }; storey(T, [-4.5, 4.5, -WIDE, WIDE], 0, H, 0); for (const q of [T, B]) stair(q, 4.4, 9, 0, H, 13, 1.2); place(S, 'great-street', T, { ...at, rot: Math.PI / 2 }); place(S, 'great-street', B, { ...at, rot: -Math.PI / 2 }); }
  }
  // Mapped platforms. Their storeys follow their size.
  const inside = (x, y) => x > -735 && x < -325 && y > -1700 && y < -1270;
  for (const [id, x, y, a, b] of city.platforms) { if (inside(x, y)) continue;
    const m = Math.min(a, b), long = Math.max(a, b) / m, turn = FACE[id] ?? (x < STREET ? EAST : WEST), z = low(x, y, a, b) - .3; take(x, y, a, b);
    if (Math.abs(x - STREET) < 14) { set('great-street', x, y, z + .5, SOUTH, a * .8, b * .8, 2.6, 1, { top: false }); continue; } // altars in the middle of the way
    if (m < 5 || long > 2.6) { const T = kit(); storey(T, [-a, a, -b, b], 0, 2.4, 0); T.red.box(-a, a, -b, b, -3, .02); place(S, 'great-street', T, { x, y, z }); continue; }
    const moon = y > 180 && y < 380 && x > -880 && x < -680, H = TALL[id] || (moon ? 10.5 : Math.min(8.5, 1.4 + m * .42)) * (.93 + .14 * rnd()), n = TALL[id] || moon ? 4 : H > 6 ? 3 : H > 3.6 ? 2 : 1;
    set('great-street', x, y, z, turn, a, b, H, n, { look: moon ? 0 : [0, 0, 2, 1][Math.floor(rnd() * 4)], discs: Math.abs(y) < 420 || moon ? 1.5 : 0 }); }
  // Between them, where nothing is mapped, lower platforms close the line of the street.
  for (let y = 190; y > -1240; y -= 9) for (const s of [-1, 1]) { const a = between(10, 12.5), b = between(9, 12.5), x = STREET + s * (WIDE + a + 1); if (!free(x, y, a, b, 3)) continue; take(x, y, a, b); const H = between(2.6, 4.6); set('great-street', x, y, low(x, y, a, b) - .3, s < 0 ? EAST : WEST, a, b, H, H > 3.6 ? 2 : 1, { look: Math.floor(rnd() * 3), top: rnd() < .75 }); }
  // Mapped houses and palaces, cut into parts of about 55 m where they are larger.
  const homes = (x, y, a, b, z) => { const nx = Math.max(1, Math.round(a / 30)), ny = Math.max(1, Math.round(b / 30)); for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) { const px = x - a + a * (2 * i + 1) / nx, py = y - b + b * (2 * j + 1) / ny, k = Math.floor(rnd() * KINDS), turn = Math.floor(rnd() * 2) * 2; house(S, 'neighbours', k, { x: px, y: py, z: z ?? low(px, py, a / nx, b / ny), rot: turn * Math.PI / 2, s: [a / nx / 28, b / ny / 28, 1] }); } };
  for (const [, x, y, a, b] of city.houses) { take(x, y, a, b); homes(x, y, a, b); }

  { // The Ciudadela: four broad platforms round a court, fifteen temples on them, the pyramid of the Feathered Serpent with its front platform, and two compounds beside it.
    const el = 'ciudadela', x0 = -722, x1 = -330, y0 = -1688, y1 = -1284, h = 6, z = low(-525, -1486, 150, 150) - .3, T = kit(); take((x0 + x1) / 2, (y0 + y1) / 2, 200, 206);
    for (const q of [[x0, x0 + 30, y0, y1], [x1 - 50, x1, y0, y1], [x0 + 27, x1 - 47, y0, y0 + 48], [x0 + 27, x1 - 47, y1 - 48, y1]]) { storey(T, q, 0, h / 2, 0); storey(T, [q[0] + .9, q[1] - .9, q[2] + .9, q[3] - .9], h / 2, h, 0); T.red.box(...q, -6, .02); }
    place(S, el, T, { x: 0, y: 0, z }); S.mesh(el, 'street').quad([x0 + 25, y0 + 40, z + .1], [x1 - 45, y0 + 40, z + .1], [x1 - 45, y1 - 40, z + .1], [x0 + 25, y1 - 40, z + .1]);
    for (const [turn, x] of [[WEST, x0 - 4], [EAST, x0 + 34]]) { const F = kit(); stair(F, -5, 5, 0, h, 15, 1.6); place(S, el, F, { x, y: -1486, z, rot: turn * Math.PI / 2 }); }
    for (const [, x, y, a, b] of city.platforms) if (inside(x, y) && Math.hypot(x + 603, y + 1487) > 20) set(el, x, y, z + h, y > -1330 ? SOUTH : y < -1640 ? NORTH : x < -680 ? EAST : WEST, a, b, 5.4, 2, { discs: 1.5 });
    set(el, -603, -1487, z, EAST, 11, 11, 2.6, 1, { top: false });
    // its stone heads, on the sides that the front platform left free; there is no temple on the top
    const heads = (q, a, b) => { const [u0, u1, v0, v1] = q, zh = (a + (b - a) * .42 + b) / 2, spots = []; for (let u = u0 + 2; u < u1 - 1; u += 3.1) spots.push([u, v0, 3], [u, v1, 1]); for (let v = v0 + 2; v < v1 - 1; v += 3.1) spots.push([u0, v, 2]);
      spots.forEach(([u, v, turn], k) => { for (const [m, make] of [['plaster', snout], ['jade', ruff]]) S.put(el, m, 'head' + k % 2, () => make(k % 2), { x: -462 - u, y: -1486 - v, z: z + zh, rot: Math.PI + turn * Math.PI / 2 }, () => new Geo().box(-.1, .9, -.5, .5, -.4, .4), 260); }); };
    const P = kit(); platform(P, 34, 32.5, 19.4, 7, { top: false, wide: .22, heads }); place(S, el, P, { x: -462, y: -1486, z, rot: Math.PI }); set(el, -512, -1486, z, WEST, 21, 25, 9.5, 4, { top: false });
    for (const s of [-1, 1]) homes(-455, -1486 + s * 78, 38, 36, z + .1);
  }
  // The two wide wings of the Great Compound, across the street from the Ciudadela.
  for (const [y0, y1] of [[-1352, -1168], [-1790, -1606]]) { const T = kit(), q = [-1176, -808, y0, y1], z = low(-990, (y0 + y1) / 2, 180, 90) - .3; storey(T, q, 0, 3.4, 0); T.red.box(...q, -6, .02); place(S, 'neighbours', T, { x: 0, y: 0, z }); take(-992, (y0 + y1) / 2, 186, 94); homes(-992, (y0 + y1) / 2, 172, 82, z + 3.4); }
  // Compounds: on the same regular grid as near the house, but only where the survey shows buildings.
  for (let i = -56; i <= 49; i++) for (let j = -56; j <= 42; j++) {
    const x = 5.4 + i * 60.5, y = .5 + j * 60.5, c = built(x, y), a = rnd(), b = rnd(), e = rnd(), k = Math.floor(b * KINDS), rot = Math.floor(e * 4) * Math.PI / 2; if (Math.abs(i) <= 4 && Math.abs(j) <= 5) continue;
    if (c === '.' && !(a < .5 && Math.abs(x - STREET) < 190 && y > -1240 && y < 330)) continue; const part = c === '#' ? .98 : between(.55, .9), s = [part, c === '#' ? part : between(.55, .9)];
    let done = false; for (const dx of [0, 14, -14, 28, -28]) for (const f of [1, .62]) { const r = 28 * Math.max(...s) * f; if (done || !free(x + dx, y, r, r, 3)) continue; take(x + dx, y, r, r); house(S, 'neighbours', k, { x: x + dx, y, z: low(x + dx, y, r, r), rot, s: [s[0] * f, s[1] * f, f < 1 ? .92 : 1] }); done = true; }
  }
  // Gardens on the open ground between them: rows of maize and of agave, both found at the city; where they lay is our guess.
  const rows = (n, w, h, gap, parts = 4) => () => { const g = new Geo(); for (let k = 0; k < n; k++) { const y = (k - (n - 1) / 2) * gap; for (let q = 0; q < parts; q++) { const x = -10 + q * 5 + (k * 7 + q * 3) % 5 * .12, z = h * (.85 + ((k * 5 + q * 3) % 7) * .05); g.slab([[y - w, 0], [y + w, 0], [y + w * .5, z], [y - w * .5, z]], 'y', -x - 20 / parts + .3, -x); } } return g; };
  for (let i = 0; i < 2600; i++) { const x = between(-1700, 700), y = between(-1900, 900), agave = rnd() < .35, s = between(.8, 1.25), field = Math.sin(x * .011 + 1) + Math.sin(y * .013 - x * .004); if (field < -.7 || Math.hypot(x - STREET, 0) < 60 || Math.abs(x) < 275 && Math.abs(y) < 335 || !free(x, y, 11 * s, 9 * s, 2)) continue; take(x, y, 11 * s, 9 * s); const at = { x, y, z: height(x, y) - .1, rot: rnd() < .5 ? Math.PI : 0, s }; agave ? S.put('neighbours', 'agave', 'agave', rows(6, .75, .9, 2.6), at, rows(6, .75, .9, 2.6, 1), 260) : S.put('neighbours', 'crop', 'maize', rows(12, .42, 1.7, 1.25), at, rows(12, .42, 1.7, 1.25, 1), 260); }
  const tree = () => { const g = new Geo(); for (const [x, y, z, a] of [[0, 0, 4.3, 2.2], [1.7, .7, 3.4, 1.7], [-1.3, 1.1, 3.6, 1.6], [-.3, -1.6, 3.2, 1.6]]) g.ball(x, y, z, a * 1.12, a * 1.12, a * .85, 8, 5); return g.bar([[0, 0, -1], [0, 0, 3]], [.3, .2], 3); };
  for (let i = 0; i < 7000; i++) { const x = between(-2900, 1900), y = between(-2900, 1500), grove = Math.sin(x * .009 + y * .004) + Math.sin(y * .011 - x * .003), town = built(x, y) !== '.'; if (grove < (town ? -.8 : .1) || Math.abs(x - STREET) < 50 || !free(x, y, 1.5, 1.5, 0) || Math.hypot(x, y) < 330) continue; S.put('neighbours', 'crown', 'far-tree', tree, { x, y, z: height(x, y), rot: rnd() * 6.28, s: between(.6, 1.25) }); }
}
// A head for the Feathered Serpent's pyramid, seen from hundreds of metres: a snout in a ring of feathers, or a square mask with two rings.
const snout = kind => { const g = new Geo(); if (kind) { g.box(0, .75, -.62, .62, -.55, .55); g.box(.75, .95, -.5, .5, -.5, -.2); } else { g.box(0, 1.15, -.4, .4, -.3, .22); g.box(.2, .8, -.46, .46, .22, .5); g.box(0, 1, -.34, .34, -.55, -.38); } return g; };
const ruff = kind => { const g = new Geo(); if (kind) for (const y of [-.32, .32]) for (let k = 0; k < 8; k++) { const a = k * .7854, b = a + .7854, r = .24; g.tri([.78, y, .16], [.78, y + Math.cos(a) * r, .16 + Math.sin(a) * r], [.78, y + Math.cos(b) * r, .16 + Math.sin(b) * r]); } else for (let k = 0; k < 10; k++) { const a = k * .6283, b = a + .6283; g.tri([.12, 0, 0], [.04, Math.cos(a) * .95, Math.sin(a) * .8], [.04, Math.cos(b) * .95, Math.sin(b) * .8]); } return g; };
