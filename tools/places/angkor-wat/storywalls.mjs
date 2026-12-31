// More carved walls of the first gallery: heavens and hells, the Sea of Milk, two battles, and the two walls that stayed bare until 1546.
// Panels are carved in code (carvings.py). The order of the scenes and the length of each wall follow Glaize. A panel that stands in its own
// scene for the first time is 'story-wall'; where it stands again it is 'story-fill', sometimes turned round.
import { readFileSync } from 'node:fs';
import { caption, captionWide } from './captions.mjs';

const read = n => JSON.parse(readFileSync(new URL(`./walls-${n}.json`, import.meta.url))).panels;
export const storyMaterials = Object.fromEntries([['milk', 'milk'], ['hells', 'hells'], ['battle', 'battles'], ['later', 'later']].map(([k, sheet]) => [k, { colour: 'eef2fb', surface: 'plaster', rough: .62, picture: 'carved', sheet }]));
export const HIGH = 2.4;

// put: a function (u, v, z) -> plan point, u metres from the left end of a wall and v metres in front of it; long: the length of the wall.
export function storyWalls(S, { hell, sea, kuru, lanka }) {
  const M = read('milk'), T = read('hells'), B = read('battles'), seen = new Set();
  // One panel, or part of it: a and b cut it from the left, lo and hi from the foot, as shares.
  const hang = (wall, mat, R, n, u, w, z = 0, h = HIGH, { a = 0, b = 1, lo = 0, hi = 1, turned = false, fill = seen.has(n) } = {}) => {
    const [u0, v0, u1, v1] = R[n].uv, U = t => u0 + (u1 - u0) * t, V = t => v1 + (v0 - v1) * t; if (!fill) seen.add(n);
    S.mesh(fill ? 'story-fill' : 'story-wall', mat).card(wall.at(u, z), wall.at(u + w, z), wall.at(u + w, z + h), wall.at(u, z + h), turned ? [U(b), V(hi), U(a), V(lo)] : [U(a), V(hi), U(b), V(lo)]);
  };
  // A row of panels stretched a little to fill its length exactly. '-' before a name turns the panel round.
  const row = (wall, mat, R, names, from, to) => { const wide = names.map(n => R[n.replace(/^-/, '')].m[0]), k = (to - from) / wide.reduce((p, q) => p + q, 0); let u = from; names.forEach((n, i) => { hang(wall, mat, R, n.replace(/^-/, ''), u, wide[i] * k, 0, HIGH, { turned: n[0] === '-' }); u += wide[i] * k; }); return k; };

  // ---------- the Sea of Milk: demons at the head of the snake on the left, gods at its tail on the right, Vishnu in the middle ----------
  const mid = sea.long / 2, half = M.vishnu.m[0] / 2, m = .15;
  const k1 = row(sea, 'milk', M, ['ravana', 'asuras', 'asuras', 'asuras', 'many-heads', 'asuras', 'asuras', 'asuras', 'many-heads', 'asuras', 'asuras'], m, mid - half);
  hang(sea, 'milk', M, 'vishnu', mid - half, 2 * half);
  const k2 = row(sea, 'milk', M, ['devas', 'devas', 'devas', 'brahma', 'devas', 'devas', 'devas', 'devas', 'shiva', 'devas', 'devas', 'devas', 'hanuman'], mid + half, sea.long - m);

  // ---------- heavens and hells: three rows, then two ----------
  const x0 = hell.from, end = x0 + 60, three = ['two-roads', 'to-heaven', 'to-heaven', 'yama', 'to-heaven']; let u = x0; const yama = x0 + T['two-roads'].m[0] + 2 * T['to-heaven'].m[0];
  for (const n of three) { hang(hell, 'hells', T, n, u, T[n].m[0]); u += T[n].m[0]; }
  const W = T['heaven-hell'].m[0], hells = ['hell-stake', 'hell-net', 'hell-nails', 'raurava'], LOW = 1.04, two = u;
  hang(hell, 'hells', T, 'heaven-hell', u, W); u += W;
  const spot = {}; { // below: the hells, each once and then again; above: the row of heavens and the birds that carry it
    const order = ['hell-stake', 'raurava', 'hell-net', 'hell-nails', 'own', '-hell-net', '-hell-stake', 'hell-nails', '-own', 'raurava', 'hell-stake', '-hell-nails', 'own', 'hell-net', '-raurava', 'hell-stake', '-hell-net', '-raurava'];
    const wide = n => n.endsWith('own') ? W : T[n.replace(/^-/, '')].m[0], sum = order.reduce((s, n) => s + wide(n), 0), k = (end - u) / sum; let x = u;
    for (const n of order) { const w = wide(n) * k, turned = n[0] === '-', name = n.replace(/^-/, ''); if (name === 'own') hang(hell, 'hells', T, 'heaven-hell', x, w, 0, LOW, { hi: LOW / HIGH, turned }); else { spot[n] ??= x; hang(hell, 'hells', T, name, x, w, 0, LOW, { turned }); } x += w; }
    const L = (end - u), count = Math.round(L / W), w = L / count; for (let i = 0; i < count; i++) hang(hell, 'hells', T, 'heaven-hell', u + i * w, w, LOW, HIGH - LOW, { lo: LOW / HIGH, turned: i % 2 === 0 });
  }
  if (S.has('captions')) { // real words of K. 299; most of their places are ours
    const put = (n, u, z, s = .034) => { const [x, y, h] = hell.at(u, z, .019); caption(S, `299-${n}`, x, y, h, s); };
    put(1, x0 + 1.5, .1, .04); put(2, x0 + .25, 1.56, .04); put(3, yama + 1.9, 1.62, .045); put(4, yama + 1.3, .94, .036);
    put(14, spot['hell-stake'] + .05, LOW + .055, .031); put(36, spot.raurava + .04, LOW + .055, .031); put(29, spot['hell-net'] + .2, LOW + .055, .034); put(15, spot['hell-nails'] + .3, LOW + .055, .036); put(22, two + .5, LOW + .055, .034);
  }

  // ---------- two battles: the armies come from both ends and meet in the middle ----------
  row(kuru, 'battle', B, ['kuru-march', 'kuru-chariot', 'kuru-elephant', 'kuru-march', 'kuru-fight', 'kuru-chariot', 'kuru-fight', '-kuru-fight', '-kuru-elephant', 'kuru-fight', '-kuru-chariot', '-kuru-march', '-kuru-elephant', '-kuru-chariot', '-kuru-march'], m, kuru.long - m);
  row(lanka, 'battle', B, ['lanka-monkeys', '-lanka-fight', 'lanka-chariot', '-lanka-monkeys', 'lanka-fight', 'rama', 'lanka-monkeys', 'lanka-fight', 'ravana-chariot', '-lanka-chariot', 'lanka-monkeys', '-lanka-fight', '-lanka-monkeys'], m, lanka.long - m);
  const near = (sheet, w) => (S.pieces ||= []).push({ sheet, at: w.at(w.long / 2, 0).slice(0, 2).map(v => +v.toFixed(1)), near: w.near });
  near('milk', { ...sea, near: 46 }); near('hells', { ...hell, near: 62 }); near('battles', { ...kuru, near: 50 }); near('battles', { ...lanka, near: 50 });
  if (process.env.WALLS) console.log({ k1, k2, yama: hell.at(yama + 1.95, 1.5), two: hell.at(two, 1), spot: Object.fromEntries(Object.entries(spot).map(([n, u]) => [n, hell.at(u, 1)])), vishnu: sea.at(mid, 1.4), wide14: captionWide('299-14', .031) });
}

// The two walls in the north-east. Bare in the 1100s; an inscription says they were begun on 8 September 1546 and finished in 1564 (Kim).
export function laterWalls(S, { east, north }) {
  const L = read('later'), seen = new Set(), HIGH_ = HIGH;
  const row = (wall, names) => { const wide = names.map(n => L[n.replace(/^-/, '')].m[0]), k = (wall.long - .3) / wide.reduce((p, q) => p + q, 0); let u = .15; names.forEach((n, i) => {
    const back = n[0] === '-', id = n.replace(/^-/, ''), [u0, v0, u1, v1] = L[id].uv, w = wide[i] * k, own = !back && !seen.has(id); if (own) seen.add(id);
    S.mesh(own ? 'later-wall' : 'later-fill', 'later').card(wall.at(u, 0), wall.at(u + w, 0), wall.at(u + w, HIGH_), wall.at(u, HIGH_), back ? [u1, v0, u0, v1] : [u0, v0, u1, v1]); u += w; }); };
  row(east, ['demon-riders', 'demon-riders', 'demon-riders', 'demon-riders', 'demon-riders', 'demon-riders', 'garuda-vishnu', '-demon-riders', '-demon-riders', '-demon-riders', '-demon-riders', '-demon-riders', '-demon-riders', '-demon-riders']);
  row(north, ['-demon-riders', '-bana', '-demon-riders', '-bana', '-demon-riders', '-demon-riders', '-bana', '-demon-riders', '-demon-riders', 'bana', 'krishna', 'demon-riders', 'demon-riders', 'krishna', 'demon-riders', 'demon-riders', 'krishna', 'demon-riders', 'krishna', 'demon-riders', 'demon-riders', 'krishna']);
  for (const w of [east, north]) (S.pieces ||= []).push({ sheet: 'later', at: w.at(w.long / 2, 0).slice(0, 2).map(v => +v.toFixed(1)), near: w.long / 2 + 22 });
}
