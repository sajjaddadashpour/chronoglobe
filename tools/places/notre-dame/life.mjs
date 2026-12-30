// Who stands and walks where, animals, birds, smoke. That such people did such things here is known; who they were and on which spot is ours. No named person
// is shown.
import { random } from '../lib.mjs';
import { APSE, CHAP, FL, NAVE, OUT, PIER } from './church.mjs';
import { SOUTH } from './front.mjs';
import { mix } from './land.mjs';
import { FOUNTAIN, STALLS } from './market.mjs';
import { BOATS, CRANE, LODGE, PIT } from './works.mjs';

export const materials = { person: { colour: 'ffffff', surface: 'cloth', rough: .9 }, hide: { colour: 'ffffff', surface: 'cloth', rough: .88 } };
export function life(S, land) {
  const p = S.phase, q = random(1258), old = p === 'choir', inside = (x, y) => Math.abs(y) < (Math.abs(x) < 6.6 && y > 0 ? 25 : Math.abs(x) < 6.6 && old ? 20.7 : old ? OUT : CHAP) && x > (old ? -7.3 : -65.5) && x < APSE + 18, floor = (x, y) => inside(x, y) ? FL : old && x > -51 && x <= -7.3 && Math.abs(y) < 19.4 ? FL - .12 : land.at(x, y);
  const put = (el, n, x, y, tx, ty, z) => { if (process.env.NOPEOPLE) return; const Z = z ?? floor(x, y); S.statue(el, 'person', n, { x, y, z: Z + .01, rot: Math.atan2(ty - y, tx - x) }, 20); S.post(x, y, .27, Z - .3, Z + 1.7); };
  const beast = (n, x, y, rot, s = 1, z) => { const Z = z ?? floor(x, y); S.statue('animals', 'hide', n, { x, y, z: Z, rot, s }, 13); };
  const way = (P, step = 3) => { const R = []; for (let i = 1; i < P.length; i++) { const [a, b] = [P[i - 1], P[i]], n = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / step)); for (let k = i > 1 ? 1 : 0; k <= n; k++) { const x = mix(a[0], b[0], k / n), y = mix(a[1], b[1], k / n); R.push([x, y, floor(x, y) + .02]); } } return R; };
  const troupe = (path, speed, list) => { if (!process.env.NOPEOPLE) S.troupes.push({ path: way(path), speed, who: list }); };
  S.troupes ||= []; S.flocks ||= []; if (p === 'after') { S.flocks.push([-60, 0, 60, 36, 12], [-90, -40, 26, 40, 9]); return; }
  S.flocks.push(old ? [10, 0, 52, 34, 9] : [-60, 0, 74, 34, 12], [-20, -90, 18, 50, 8]);

  // the canons in their stalls, the singers at the lectern
  for (const s of [-1, 1]) { for (const i of [1, 3, 4, 6, 9, 11, 12]) if (!old || i % 2) put('clergy', 'canon', 11.9 + (i + .5) * .68, s * 5.24, 11.9 + (i + .5) * .68, 0, FL + .50); for (const i of [2, 5, 7, 10]) if (!old || i > 5) put('clergy', i % 2 ? 'singer' : 'canon', 12.24 + (i + .5) * .68, s * 3.74, 14, 0, FL + .15); }
  if (!old) { put('clergy', 'singer', 15.35, .62, 16.6, .1); put('clergy', 'singer', 15.2, -.1, 16.6, 0); put('clergy', 'singer', 15.4, -.78, 16.6, -.1); for (const [x, y] of [[14.4, .75], [14.3, .1], [14.45, -.6]]) put('clergy', 'choirboy', x, y, 16.6, 0); }
  if (old) { // 19 May 1182: a procession goes round the choir that is being hallowed
    const r = (PIER + 13.5) / 2, P = [[-1, -r], [APSE, -r]]; for (let i = 1; i < 12; i++) { const a = -Math.PI / 2 + i / 12 * Math.PI; P.push([APSE + Math.cos(a) * r, Math.sin(a) * r]); } P.push([APSE, r], [-1, r], [-1, -r]);
    const list = [['choirboy', 0, -.4], ['choirboy', .1, .4], ['choirboy', 1.5, -.4], ['choirboy', 1.6, .4]]; for (let i = 0; i < 7; i++) for (const s of [-.42, .42]) list.push([i % 3 === 1 ? 'singer' : 'canon', 3.4 + i * 1.5 + (s > 0 ? .15 : 0), s]); troupe(P, .55, list);
    for (const [x, y, a, b, n] of [[-28.6, -5.2, -26.2, -4, 'mortarman'], [-32.9, 4.0, -32.5, 2.9, 'mason'], [-31.9, 4.1, -31.6, 2.9, 'apprentice'], [-40.6, -2.2, -41, -3.2, 'mason'], [-46.2, 9.5, -46, 10.4, 'mason'], [-38.2, -9.4, -39, -10.5, 'mason'], [-45, -8, -36, -7, 'warden'], [-21.3, 9.4, -21.5, 10.2, 'apprentice'], [-12, 2.6, -8, 0, 'warden'], [-10.4, -3.6, -8, 0, 'oldman'], [-11.1, -2.7, -8, 0, 'townswoman'], [-9.8, 3.8, -8, .5, 'sister']]) put('workers', n, x, y, a, b);
    for (const s of [-1, 1]) for (const i of [4, 5]) put('workers', i > 4 ? 'mason' : 'apprentice', NAVE[i] - 1.1, s * PIER + s * .7, NAVE[i], s * PIER, FL + 4.72 - .12);
    troupe([[-49, 1.6], [-34, .9], [-22, .5], [-14, 1.4], [-13, -1.6], [-24, -1.4], [-38, -.7], [-49, -.4], [-49, 1.6]], .62, [['carrier', 0, 0], ['carrier', 6, .2], ['mortarman', 17, 0], ['carrier', 26, -.2], ['puller', 41, 0], ['puller', 42.2, .2]]);
    for (const [x, y, a, b, n] of [[-81.6, -7.4, -79, -9.4, 'puller'], [-77.6, -6.5, -79, -9.4, 'carrier'], [-93, 8.2, -95.5, 9.6, 'puller'], [-104, .5, -80, 0, 'oldman'], [-103.4, 1.6, -80, 0, 'townswoman'], [-102.9, -1.2, -104, .5, 'student']]) put('workers', n, x, y, a, b); beast('dog', -101.6, 2.2, 3); beast('pig', -98, -17.6, .8); beast('pig-pale', -96.7, -18.2, 1.9); return; }

  // ---- the square: those who sell, and those who look, haggle and hope
  const by = (k, u, v) => { const [x, y, r] = STALLS[k], c = Math.cos(r), s = Math.sin(r); return [x + c * u - s * v, y + s * u + c * v]; }, sell = (k, n, u = 0) => put('people', n, ...by(k, u, .95), ...by(k, u, -2)), buy = (k, n, u, v = -1.05) => put('people', n, ...by(k, u, v), ...by(k, u * .6, 0));
  sell('book', 'bookseller', -.3); buy('book', 'student', .5); buy('book', 'canon', -.8, -1.15); sell('egg', 'eggwife', .2); buy('egg', 'townswoman', -.4); sell('bread', 'baker'); buy('bread', 'oldman', .7); buy('bread', 'apprentice', -.5, -1.2); sell('poultry', 'eggwife', .4); buy('poultry', 'sister', 1.35, -1.15); sell('wafer', 'baker', .3); buy('wafer', 'student', -.4); buy('wafer', 'townswoman', .7, -1.2); sell('rush', 'townswoman', -.3); buy('rush', 'sister', .4);
  { const [x, y] = FOUNTAIN; put('people', 'townswoman', x - 2.7, y + 1.0, x, y); put('people', 'carrier', x + .4, y + 2.95, x, y); } put('people', 'oldman', -72.6, 4.9, -90, 3); put('people', 'warden', -73.2, -5.6, -90, -2); put('people', 'canon', -88.6, 6.2, -87.4, 5.2); put('people', 'canon', -87.3, 4.9, -88.6, 6.2); put('people', 'student', -94.4, -3.2, -67, 0); put('people', 'student', -95.4, -2.1, -94.4, -3.2);
  beast('pig', -101.4, 9.2, .4); beast('pig-pale', -102.6, 8.6, 2.0); beast('dog', -82.3, 15.9, 1.3); beast('dog', -93.7, -7.2, 4); { const [x, y] = by('poultry', -2.1, -1.4); beast('hen', x, y, 1); beast('hen', x + .5, y - .4, 4); beast('cock', x - .3, y - .8, 2.4); } for (let i = 0; i < 16; i++) beast('pigeon', -84 + (q() - .5) * 9, 3 + (q() - .5) * 8, q() * 6.28);
  troupe([[-150, 1.4], [-112, 1.6], [-96, 2.6], [-80, 1.2], [-76, -7.5], [-88, -8.2], [-104, -4], [-114, -.6], [-150, -.6]], .8, [['student', 0, 0], ['student', 1.1, .5], ['townswoman', 11, 0], ['carrier', 23, .2], ['sister', 38, 0], ['sister', 39, .55], ['oldman', 52, 0], ['canon', 66, .1], ['puller', 88, 0], ['donkey', 90, .1], ['baker', 108, 0]]);

  // ---- in the church
  for (const [n, x, y, a, b] of [['townswoman', -9.8, 3.8, -8.7, 4.6], ['oldman', -9.4, 5.6, -8.7, 4.6], ['sister', 3.6, -4.3, 5.6, -5.45], ['townswoman', 3.9, -5.6, 5.6, -5.45], ['warden', 6.6, 1.7, -10, 0], ['student', -30.5, -2.0, -67, 0], ['mason', -31.6, -1.2, -30.5, -2], ['canon', -20.4, 12.6, -18, 20], ['townswoman', -40.2, 20.0, -38, 22], ['oldman', -26.4, -20.2, -24, -22]]) put('people', n, x, y, a, b);

  // ---- the yard
  const L = (u, v) => [LODGE.x + u, LODGE.y + v], C = (u, v) => [CRANE.x + Math.cos(CRANE.rot) * u - Math.sin(CRANE.rot) * v, CRANE.y + Math.sin(CRANE.rot) * u + Math.cos(CRANE.rot) * v], W = (n, x, y, a, b, z) => put('workers', n, x, y, a, b, z);
  for (const [n, u, v, a, b] of [['mason', -7.2, 1.85, -7.2, 1], ['mason', -5, -.62, -5, .2], ['apprentice', -2.9, 2.05, -2.9, 1.2], ['mason', -.9, .95, -.9, .1], ['mason', -6.9, -2.1, -6.1, -1.7], ['warden', 1.35, 2.1, 5, 0], ['mason', 1.3, -.9, 5, 0]]) W(n, ...L(u, v), ...L(a, b));
  for (const [u, v] of [[-3.1, .28], [-2.3, -.28]]) { const [x, y] = C(u, v), [a, b] = C(9, v); W('puller', x, y, a, b, land.at(CRANE.x, CRANE.y) + .44); } W('puller', ...C(6.6, 2.6), ...C(5.7, 0)); W('mason', ...C(4.4, -1.9), ...C(5.7, 0));
  W('mortarman', PIT[0] - 3.0, PIT[1] + 1.25, PIT[0] - 2.9, PIT[1] - .2); W('mortarman', PIT[0] - .2, PIT[1] + 2.6, PIT[0], PIT[1]); W('carrier', PIT[0] + 2.0, PIT[1] + 1.4, PIT[0] + 3.3, PIT[1]);
  W('mason', 5.6, SOUTH - 2.2, 5.6, SOUTH, 4.11); W('mason', -5.6, SOUTH - 2.2, -5.4, SOUTH, 2.16); W('apprentice', -4.0, SOUTH - 2.9, -5, SOUTH, 2.16); W('mason', 7.6, SOUTH - 1.0 - 1.2, 8, SOUTH, 4.11); W('canon', 3.4, SOUTH - 5.4, 2.4, SOUTH); W('warden', 4.5, SOUTH - 5.6, 3.4, SOUTH - 5.4);
  troupe([[-22.5, -68], [-23.5, -56], [-14, -46], [-8.4, -36], [-6.4, -33.2], [-10.2, -38], [-16.6, -47.5], [-26.8, -57], [-27.6, -68], [-22.5, -68]], .66, [['carrier', 0, 0], ['carrier', 5, .2], ['puller', 16, 0], ['puller', 17.2, .1], ['carrier', 33, 0], ['mortarman', 47, 0], ['carrier', 61, .1]]);
  for (const [i, u, v] of [[0, 1.6, .9], [0, -4.4, -.7], [1, 3.0, -.4], [2, 4.6, .2]]) { const [x, y, r] = BOATS[i]; W('puller', x + Math.cos(r) * u - v * Math.sin(r), y + Math.sin(r) * u + v * Math.cos(r), x, y + 9, -5 - .33 + .24); } W('puller', -21.4, -70.6, -26, -79); W('warden', -30.2, -69.4, -26, -79); beast('dog', -19.7, -44.4, 2);
  for (const [n, x, y, a, b] of [['sister', -116.5, -69.5, -118, -74], ['sister', -114.8, -70.2, -116, -75], ['canon', -40, 27.2, -30, 28], ['student', -38.8, 28.2, -40, 27.2]]) put('people', n, x, y, a, b); for (const [n, x, y, a, b] of [['sister', -77.1, -50.0, -74, -50], ['sister', -77.0, -51.4, -74, -51.6], ['townswoman', -74.7, -50.3, -77, -50.2], ['oldman', -74.4, -51.5, -77, -51.3], ['apprentice', -73.7, -50.8, -76, -50.8], ['oldman', -72.8, -49.9, -76, -50.5], ['townswoman', -72.1, -50.9, -76, -50.6], ['student', -71.2, -50.2, -76, -50.4], ['sister', -77.2, -46.2, -75, -45.6], ['oldman', -76.1, -45.5, -78.5, -46.6]]) put('people', n, x, y, a, b);
  for (const [n, x, y, a, b] of [['carrier', -30.0, 35.4, -28.4, 34.6], ['oldman', -29.5, 34.2, -28.2, 34.7], ['canon', -28.1, 34.9, -29.8, 34.8], ['warden', -26.6, 36.4, -28, 34], ['townswoman', -21.5, 33.0, -22.6, 33.6]]) put('people', n, x, y, a, b); beast('hen', -33.6, 30.6, 1); beast('hen', -33, 31.2, 3); beast('cock', -34.2, 31.6, 5);
}
export function smoke(S, houses, land) { const q = random(77), n = houses.length; if (S.phase === 'after') return; for (let i = 0; i < 46; i++) { const h = houses[Math.floor(i * n / 46)], B = h.B, x = B.reduce((s, c) => s + c[0], 0) / B.length, y = B.reduce((s, c) => s + c[1], 0) / B.length; (S.nav.smoke ||= []).push([x, y, land.at(x, y) + 10, 12 + q() * 9, .20 + q() * .16]); } }
