// Who stands and walks where, animals, birds, smoke. That such people did such things here is known; who they were and on which spot is ours.
// King Jeongjo is not shown.
import { random } from '../lib.mjs';
import { GATE, POND, clamp, mix } from './land.mjs';
import { HOMES, LANE, MAIN, OUT, SHOPS } from './city.mjs';
import { NG } from './north.mjs';
import { WORKS } from './work.mjs';

export function height(S, land, x, y, top = 1e3) { // the floor one stands on, below `top`
  let z = land.at(x, y); for (const f of S.nav.fields) { const i = Math.round((x - f.x) / f.d), j = Math.round((y - f.y) / f.d); if (i >= 0 && j >= 0 && i < f.w && j * f.w + i < f.h.length) { const h = f.h[j * f.w + i]; if (h > 1 && f.z + h / 100 < top) z = Math.max(z, f.z + h / 100); } }
  for (const f of S.nav.floors) { const [a, b, c, d] = f.b; if (x >= a && x <= b && y >= c && y <= d && f.a === undefined && f.z < top) z = Math.max(z, f.z); } return z;
}
export function life(S, land) {
  const p = S.phase, q = random(1796), el = p === 'building' ? 'workers' : 'people', at = (x, y, z) => z ?? height(S, land, x, y);
  const who = (n, x, y, tx, ty, z) => { if (process.env.NOPEOPLE) return; const Z = at(x, y, z); S.statue(el, 'person', n, { x, y, z: Z + .01, rot: Math.atan2(ty - y, tx - x) }, 22); S.post(x, y, .27, Z - .3, Z + 1.7); };
  const beast = (n, x, y, rot, s = 1, z) => { const Z = at(x, y, z); S.statue('animals', 'hide', n, { x, y, z: Z, rot, s }, n.startsWith('ox') || n === 'cart' ? 26 : 14); if (n.startsWith('ox')) for (const d of [-.6, .4]) S.post(x + Math.cos(rot) * d, y + Math.sin(rot) * d, .45, Z - .3, Z + 1.5); };
  const way = (path, step = 4) => { const P = []; for (let i = 1; i < path.length; i++) { const [a, b] = [path[i - 1], path[i]], l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(l / step)); for (let k = i > 1 ? 1 : 0; k <= n; k++) { const x = mix(a[0], b[0], k / n), y = mix(a[1], b[1], k / n); P.push([x, y, Math.max(land.at(x, y), a[2] !== undefined ? height(S, land, x, y, a[2]) : -9) + .02]); } } return P; };
  const troupe = (path, speed, list) => { if (!process.env.NOPEOPLE) S.troupes.push({ path: way(path), speed, who: list }); };
  const ducks = (cx, cy, r, n, off, sp) => S.troupes.push({ path: Array.from({ length: 41 }, (_, i) => { const a = off + i / 40 * 6.2832, k = 1 + .10 * Math.sin(a * 3 + off); return [cx + Math.cos(a) * r * k, cy + Math.sin(a) * r * .92 * k, POND]; }), speed: sp, who: Array.from({ length: n }, (_, i) => [i ? 'duck' : 'drake', i * .75 + (i % 2) * .2, (i % 3 - 1) * .35]) });
  if (p === 'after') { ducks(88.5, 33, 13, 5, 1, .16); ducks(88.5, 34, 17, 3, 4, .14); magpies([[60, 24], [47, 21], [118, 60]]); S.flocks.push([80, 40, 14, 46, 8], [-100, 90, 22, 60, 9]); return; }
  function magpies(L) { for (const [x, y, z] of L) beast('magpie', x, y, q() * 6.28, 1, z); }

  if (p === 'building') {
    const W = WORKS, c = (h, u, v) => [h[0] + Math.cos(h[2]) * u - Math.sin(h[2]) * v, h[1] + Math.sin(h[2]) * u + Math.cos(h[2]) * v];
    for (const s of [-1, 1]) for (const [u, v] of [[3.95, .55], [3.95, -.55], [4.6, .1], [2.2, 1.55 * s]]) { const a = c(W.hoist, s * u, v), b = c(W.hoist, s * 2.9, v * .6); who('puller', ...a, ...b); }
    for (const v of [-1, 1]) for (const u of [-2.55, -1.75, -.95]) { const a = c(W.crane, u, v * (1.95 + (u > -2 && u < -1 ? .35 : 0))), b = c(W.crane, -1.57, v * 1.2); who(u < -2 ? 'puller' : u < -1 ? 'porter' : 'puller', ...a, ...b); }
    who('official', ...c(W.crane, 1.2, 3.1), ...c(W.crane, 3, 0)); W.masons.forEach(([x, y], i) => who('mason', x, y, W.dressed[i][0], W.dressed[i][1]));
    { const t = W.tents[0]; who('official', t[0] - .2, t[1] + .75, t[0], t[1], land.at(t[0], t[1]) + .05); who('scholar', t[0] + .95, t[1] + .1, t[0], t[1], land.at(t[0], t[1]) + .05); who('elder', t[0] - 1.5, t[1] - .5, t[0], t[1], land.at(t[0], t[1]) + .05); }
    { const b = W.bench; who('carpenter', ...c(b, -.9, .75), ...c(b, -.6, 0)); who('carpenter', ...c(b, 1.5, -.75), ...c(b, 1.2, 0)); who('carpenter', 87.4, -66, 84, -64); }
    W.child.forEach(h => { if (!h[3]) return; who('puller', ...c(h, 2.75, .3), ...c(h, 6, .3)); who('puller', ...c(h, 2.1, -.45), ...c(h, 6, -.4)); who('puller', ...c(h, -1.45, .3), ...c(h, 1, .3)); who('puller', ...c(h, -1.45, -.35), ...c(h, 1, -.3)); });
    for (const h of W.sled) for (const [u, v] of [[3.2, .35], [3.0, -.45], [4.1, .0]]) who('puller', ...c(h, u, v), ...c(h, 9, v)); who('guard', 46.5, -41.5, 60, -70); who('guard', 74.2, -89.6, 70, -120);
    const r = W.roll; for (const [u, v] of [[-1.9, .4], [-1.9, -.4]]) who('puller', ...c(r, u, v), ...c(r, 3, v));
    who('farmer', 63.6, -66, 58, -72); who('wife', 78.4, -80, 76, -84); who('seller', 76.2, -82.8, 78, -80); who('girl', 79.4, -81.6, 60, -72); // food and water for the workers
    troupe([[61, -49], [56, -57], [54.6, -66], [66, -74.5], [79, -78], [90, -58], [84, -40]], .7, [['porter', 0, 0], ['porter', 2.6, .4], ['porter', 14, -.2], ['porter', 25, .3], ['porter', 27.4, -.2], ['porter', 40, .1]]);
    troupe([[84, -42], [92, -60], [80.5, -79.5], [66, -76], [55.6, -67.6], [57, -57.6], [62, -48]], .85, [['farmer', 4, .2], ['puller', 9, -.2], ['puller', 22, .1], ['farmer', 37, 0]]);
    troupe([[66, -230], [60, -160], [55, -110], [53, -92], [46, -84], [38.5, -66], [37.5, -52]], .62, [['farmer', 0, 1.0], ['ox', 1.4, 0], ['cart', 3.9, 0], ['farmer', 25, 1.0], ['ox', 26.4, 0], ['cart', 28.9, 0], ['farmer', 52, 1.0], ['ox', 53.4, 0], ['cart', 55.9, 0]]);
    // "each cart drawn by more than forty oxen": twenty-two pairs before the big cart
    const B = W.big; for (let i = 0; i < 22; i++) for (const s of [-1, 1]) { const [x, y] = c(B, 7.6 + i * 2.75, s * .74); beast('ox', x, y, B[2] + (q() - .5) * .05, .97 + .06 * q()); if (s > 0 && i % 4 === 1) who('farmer', ...c(B, 7.6 + i * 2.75, 1.8), ...c(B, 20 + i * 2.75, 1.6)); } who('official', ...c(B, 8, 3.0), ...c(B, 14, 0));
    beast('dog', 80.4, -83, 2.2); magpies([[66.3, -69.8, land.at(66, -70) + 1.5], [85, -64.4], [59, -84]]); S.flocks.push([60, -30, 24, 46, 9], [-40, 30, 20, 60, 8]); smoke(40); return;
  }
  function smoke(n) { for (let i = 0; i < n && i < HOMES.length; i++) { const h = HOMES[Math.floor(i * HOMES.length / n)]; (S.nav.smoke ||= []).push([h[0], h[1], land.at(h[0], h[1]) + 4.2, 10 + q() * 7, .22 + q() * .16]); } }

  // ---- 1797: the pond
  who('scholar', 49.4, 27.6, 62, -10); who('scholar', 50.6, 28.9, 49.4, 27.6); who('elder', 56.6, 48.0, 88, 33); who('scholar', 58.6, 46.4, 56.6, 48); who('girl', 53.6, 55.4, 66, 57); who('wife', 52.4, 56.3, 53.6, 55.4); who('seller', 35.2, 8, 37, 20); who('farmer', 121, 49, 110, 40); beast('dog', 52.6, 27.2, 3.6);
  ducks(88.5, 33, 11, 5, 1, .16); ducks(88, 34, 16, 4, 3.4, .14); ducks(88.5, 33, 20, 2, 5, .13); magpies([[61.5, 30.5], [46.4, 40.2], [68, 66]]);
  // ---- the pavilion and the hill
  who('official', 59.1, -13.4, 62, 10, 7.62); who('scholar', 64.0, -9.8, 80, 30, 7.62); who('guard', 67.4, -17.6, 80, -30); who('guard', 93.2, -44.0, 98, -50); who('guard', 88.8, -37.0, 88, -30);
  // ---- the water gate, seen from the town side and on it
  who('guard', GATE.x0 + .9, -14.8, 40, -14.8); who('wife', 2.4, -24, 12, -26); who('girl', 1.4, -22.6, 14, -26); who('wife', 34.8, -31, 26, -31); who('seller', 37, -33.4, 34.8, -31); who('elder', -3.6, -16.6, 2.4, -24);
  // ---- the north gate: guards, the street of shops, those who come and go
  const G = NG, w = (u, v) => [G.x + Math.cos(G.rot) * u - Math.sin(G.rot) * v, G.y + Math.sin(G.rot) * u + Math.cos(G.rot) * v]; for (const s of [-1, 1]) { who('guard', ...w(s * 3.7, G.b + 1.2), ...w(s * 3.7, 30), G.z); who('guard', ...w(s * 3.9, -G.b - 1.1), ...w(s * 3.9, -30), G.z); who('guard', ...w(s * 12.4, 3.4), ...w(s * 12.4, 30), G.deck); } who('official', ...w(1.4, 1.6), ...w(0, 30), G.deck + .32);
  const buyers = ['wife', 'scholar', 'farmer', 'girl', 'elder', 'seller', 'porter', 'official', 'wife', 'puller']; let n = 0; SHOPS.forEach(({ fr, xs }, k) => { for (let i = 0; i < xs.length - 1; i++) { const u = (xs[i] + xs[i + 1]) / 2, [a, b] = fr.w(u + .5, -.72), [c, d] = fr.w(u - .3 + q() * .6, -3.1 - q() * .7), [e, f] = fr.w(u, 0); if (i % 2 === 0) who(['seller', 'elder', 'wife', 'farmer'][(i / 2 + k) % 4], a, b, c, d, fr.at.z + .28); if ((i + k) % 3 !== 2) who(buyers[n++ % buyers.length], c, d, e, f); } });
  const inn = [w(0, 60), w(0, 34), w(0, G.b + 2), w(0, -G.b - 2), ...MAIN.slice(1, 5)], side = (L, d) => L.map(([x, y], i) => { const a = L[Math.max(0, i - 1)], b = L[Math.min(L.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]); return [x - (b[1] - a[1]) / l * d, y + (b[0] - a[0]) / l * d]; });
  troupe(side(inn, 1.0), .72, [['farmer', 0, .9], ['ox', 1.6, 0], ['cart', 4.1, 0], ['scholar', 16, .3], ['porter', 24, 0], ['farmer', 27, -.3], ['seller', 38, .2], ['official', 52, 0], ['guard', 54, .6], ['farmer', 72, .8], ['ox', 73.6, 0], ['cart', 76.1, 0], ['elder', 92, 0], ['seller', 104, .3], ['porter', 112, 0]]);
  troupe(side([...inn].reverse(), 1.0), .8, [['scholar', 5, 0], ['scholar', 6.6, .7], ['porter', 20, 0], ['seller', 31, .3], ['puller', 44, 0], ['farmer', 58, 0], ['official', 80, .2], ['porter', 95, 0], ['seller', 117, 0]]);
  troupe(LANE.slice(0, 5), .75, [['seller', 0, 0], ['farmer', 12, .3], ['puller', 30, 0], ['scholar', 55, .2]]);
  // ---- hens, dogs, an ox at the fields
  let k = 0; for (const [x, y] of HOMES) { if (k > 26) break; if (Math.hypot(x + 60, y - 10) > 95 && Math.hypot(x + 250, y - 60) > 60) continue; const a = k * 2.4; for (let i = 0; i < 3; i++) beast(i ? 'hen' : 'cock', x + Math.cos(a + i * .3) * (5.4 + i * .5), y + Math.sin(a + i * .3) * (5.4 + i * .4), q() * 6.28, .95 + .1 * q()); if (k % 3 === 0) beast('dog', x + Math.cos(a + 1.5) * 5.6, y + Math.sin(a + 1.5) * 5.6, q() * 6.28); if (k % 5 === 2) beast('ox-free', x + Math.cos(a + 3) * 6.6, y + Math.sin(a + 3) * 6.6, q() * 6.28); k++; }
  S.flocks.push([80, 40, 14, 46, 9], [-100, 60, 26, 60, 11], [-280, 130, 30, 50, 9]); smoke(60);
}
