// Everyone in the king's court on the ninth night, where Paes puts them: the king in the hall, captains in the low verandahs, dancing-women by the gate, wrestlers, horses in rows, elephants that salute, and the women who carry the lamps.
import { random } from '../lib.mjs';
import { DAIS, TOP } from './court.mjs';

const PI = Math.PI, r3 = v => Math.round(v * 1000) / 1000, off = !!process.env.NOPEOPLE;
export function cast(S, at) {
  if (off) return 0;
  const rnd = random(1520); let n = 0;
  const lively = (who, x, y, face, idle = 1, z = null, s = null) => { const h = z ?? at(x, y); S.troupes.push({ path: [[x, y, h + .01], [x + Math.cos(face), y + Math.sin(face), h + .01]].map(v => v.map(r3)), speed: 0, idle, who: [s ? [who, 0, 0, s] : [who, 0, 0]] }); S.post(x, y, .28, h - .3, h + 1.8); n++; };
  const to = (x, y, tx, ty) => Math.atan2(ty - y, tx - x), still = (who, x, y, face, z = null) => { const h = z ?? at(x, y); S.statue('guests', 'person', who, { x, y, z: h + .01, rot: face, s: .96 + .07 * rnd() }, 16); S.post(x, y, .28, h - .3, h + 1.8); n++; };
  const pick = L => L[Math.floor(rnd() * L.length)];
  // in the hall: the king on his cushions, the old minister at his side, two Brahmans with horsetail fans, lords behind them
  S.statue('king', 'person', 'king', { x: DAIS.x, y: 0, z: DAIS.z + .02, rot: PI, s: 1 }, 60);
  lively('minister', DAIS.x - .2, 1.75, PI + .25, 1, TOP + .5); lively('fanner', DAIS.x + .75, -1.15, PI - .5, 3, TOP + .5); lively('fanner', DAIS.x + .75, 1.1, PI + .5, 3, TOP + .5);
  for (const [w, x, y] of [['noble', -9.6, -3.1], ['captain', -9.2, -4.3], ['noble', -9.3, 3.2], ['captain', -9.8, 4.5], ['shieldman', -10.4, -2.2], ['shieldman', -10.4, 2.2]]) lively(w, x, y, PI + .12 * Math.sign(y), 1, Math.abs(x) > 8.4 ? TOP + .5 : TOP + .5);
  // doorkeepers up the stair's foot, by the gate and along the verandahs
  for (const s of [-1, 1]) { lively('shieldman', -22.2, s * 2.7, PI, 1); lively('shieldman', -92.5, s * 2.9, 0, 1); lively('shieldman', -92.5, s * 5.2, 0, 1); for (const x of [-80, -66, -52, -38, -24]) lively('shieldman', x, s * 27.6, -s * PI / 2, 1); }
  // two rings of dancing-women, and the players who drive them on
  for (const s of [-1, 1]) { for (let i = 0; i < 8; i++) { const a = i / 8 * 2 * PI + .2, x = -45 + 2.15 * Math.cos(a), y = s * 12 + 2.15 * Math.sin(a); lively('dancer-' + 'abc'[i % 3], x, y, a + PI / 2 * s + .5, 4); }
    lively('dancer-c', -45, s * 12, PI - .4 * s, 4);
    lively('drummer', -40.4, s * 10.4, to(-40.4, s * 10.4, -45, s * 12), 3); lively('drummer', -40.2, s * 12.2, PI, 3); lively('hornblower', -40.5, s * 14.1, to(-40.5, s * 14.1, -45, s * 12), 3); }
  // wrestlers on a ring of soft sand, and the people round them
  for (const [x, y, a] of [[-61, 17.2, .3], [-63.5, 20.9, 2.2]]) { lively('wrestler-a', x - .62 * Math.cos(a), y - .62 * Math.sin(a), a, 2); lively('wrestler-b', x + .62 * Math.cos(a), y + .62 * Math.sin(a), a + PI, 2); }
  for (let i = 0; i < 22; i++) { const a = i / 22 * 2 * PI + .1 * rnd(), R = 5.6 + 1.1 * rnd(), x = -62 + R * Math.cos(a), y = 18.7 + R * .92 * Math.sin(a); if (y < 24.3 && !(y < 15 && Math.abs(x + 62) < 2.6)) still(pick(['guest', 'guest', 'captain', 'noble', 'lady', 'priest']), x, y, a + PI); }
  // the women with the lamps, two and two, from the gate to the king and round again
  const P = []; const arc = (cx, cy, r, a, b, k = 9) => { for (let i = 0; i <= k; i++) { const t = a + (b - a) * i / k; P.push([cx + r * Math.cos(t), cy + r * Math.sin(t)]); } };
  P.push([-90, -6.7]); for (let x = -87; x < -39; x += 3) P.push([x, -6.7]); arc(-37.6, -4.2, 2.5, -PI / 2, 0); P.push([-35.1, -2], [-35.1, 0], [-35.1, 2]); arc(-37.6, 4.2, 2.5, 0, PI / 2); for (let x = -40; x > -90; x -= 3) P.push([x, 6.7]); P.push([-90, 6.7]);
  const W = []; for (let i = 0; i < 30; i++) for (const s of [-1, 1]) W.push(['lamp-' + 'ab'[(i + (s > 0 ? 1 : 0)) % 2], r3(i * 1.55), r3(s * .48)]); S.troupes.push({ path: P.map(([x, y]) => [x, y, at(x, y) + .01].map(r3)), speed: .55, who: W }); n += W.length;
  // the king's horses in their silks, each with a groom, and the elephants on either side of the stair
  let h = 0; for (const s of [-1, 1]) for (const x of [-27, -31, -35]) for (const y of [13.5, 17.2, 20.9]) { if (x === -35 && y < 14) continue; S.statue('beasts', 'hide', h++ % 2 ? 'charger' : 'charger-bay', { x, y: s * y, z: at(x, s * y) + .01, rot: PI, s: 1 }, 34); S.post(x, s * y, .9, -1, 2); if (h % 2) lively(h % 4 === 1 ? 'guest' : 'shieldman', x - 1.5, s * y + .85, PI, 1); }
  let e = 0; for (const s of [-1, 1]) for (const [x, y, k] of [[-20.6, 6.3, 'tusker-salute'], [-20.6, 10.4, 'tusker'], [-20.6, 14.5, 'tusker-blue'], [-20.6, 18.6, 'tusker-salute']]) { S.statue('beasts', 'hide', s > 0 && k === 'tusker' ? 'tusker-blue' : k, { x, y: s * y, z: at(x, s * y) + .01, rot: PI + .06 * s, s: 1 + .03 * (e++ % 3) }, 40); S.post(x, s * y, 1.5, -1, 4); S.statue('beasts', 'person', 'mahout', { x: x - 1.02, y: s * y, z: at(x, s * y) + 2.34, rot: PI + .06 * s, s: 1 }, 16); } // the drivers sit behind the ears
  // lords and ladies in the low verandahs, and the people by the gate
  for (const s of [-1, 1]) for (let x = -82; x < -21; x += 1.55) { const v = 30.1 + 1.1 * rnd(); if (rnd() < .86) still(pick(['noble', 'captain', 'lady', 'guest', 'noble', 'lady']), x + .5 * rnd(), s * v, -s * PI / 2 + .5 * (rnd() - .5) + s * .35, .75); }
  for (const s of [-1, 1]) for (let i = 0; i < 46; i++) { const x = -90 + 34 * rnd(), y = s * (9.3 + 4.2 * rnd()); if (Math.hypot(x + 45, y - s * 12) < 7 || Math.hypot(x + 62, y - 18.7) < 7.6 || Math.abs(x + 62) < 1.6) continue; still(pick(['guest', 'lady', 'guest', 'noble', 'priest', 'woman' ].filter(w => w !== 'woman')), x, y, rnd() < .6 ? -s * PI / 2 + .5 * (rnd() - .5) : to(x, y, -45, s * 12)); }
  for (const s of [-1, 1]) for (let x = -52; x < -38; x += .95) still(pick(['guest', 'lady', 'captain', 'noble', 'lady']), x, s * (17.3 + 1.6 * rnd()), to(x, s * 18, -45, s * 12));
  return n;
}
