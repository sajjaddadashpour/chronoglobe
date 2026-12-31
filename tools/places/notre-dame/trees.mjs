// Trees of the island and the banks: shade trees, fruit trees and vines in the canons' gardens, willows on the water. Kinds and places are ours; for 'after'
// the rows of trees in the square and along the quays, about where they stand today. Grown by ../trees.mjs.
import { modern } from './when.mjs';
import { random } from '../lib.mjs';
import { planting } from '../plants.mjs';
import { boughs, grow, wood } from '../trees.mjs';
import { CITE, sd } from './land.mjs';
import { meets, box } from './town.mjs';

export const materials = { crown: { colour: '55702f', surface: 'cloth', rough: .6, leaf: 9, through: [.55, .75, .22] }, crownpale: { colour: '6d8238', surface: 'cloth', rough: .6, leaf: 9, through: [.6, .75, .25] }, treebark: { colour: '8d8478', surface: 'cedar', bark: [.03, .008, .35, 0], rough: .95 } };
const cache = new Map(), once = (k, f) => { if (!cache.has(k)) cache.set(k, f()); return cache.get(k); }; void boughs; void grow;
const round = g => { const t = g.t; for (let i = 0; i < t.length;) { const c = t[i + 2]; let n = 1; while (i + n * 2 < t.length && t[i + n * 2] > 1e-6) { t[i + n * 2] = n * c; n++; } if (i + n * 2 < t.length) t[i + n * 2] = n * c; i += (n + 1) * 2; } return g; };
const KIND = [{ seed: 15, height: 13, spread: 6.2, low: 3.2, bole: 2.5, trunk: .42, limbs: 9, marks: 520, step: .46, reach: 2.4, near: .84 }, { seed: 33, height: 5.4, spread: 2.7, low: 1.5, bole: 1.2, trunk: .13, limbs: 7, marks: 300, step: .29, reach: 1.6, near: .56 }], tree = k => once(k, () => wood(KIND[k], { sort: 1, size: [.40, .24][k], far: [300, 150][k], card: [1.7, .95][k] }));
export function trees(S, land, T) {
  const p = S.phase, rnd = random(1258), el = 'gardens', put = (x, y, k, s) => { const o = { x, y, z: land.at(x, y) - .05, rot: rnd() * 6.28, s: s * KIND[k].height * (k ? 1.15 : .84) }; S.put(el, k ? 'crownpale' : 'crown', 'tree' + k, () => tree(k).crown(), o, () => tree(k).crown(true), 45); S.put(el, 'treebark', 'tree' + k, () => round(tree(k).wood(.012)), o, () => round(tree(k).wood(.06)), 45); S.post(x, y, .4 * s, o.z - 1, o.z + 5); };
  const free = (x, y, r) => sd(CITE, x, y) < -2 && !T.kept.some(B => meets(box(x, y - r, 2 * r, 2 * r, 0), B)); if (modern(p)) { for (let i = 0; i < 7; i++) for (const s of [-1, 1]) if (s < 0 || i < 5) put(-178 + i * 9.5, s * 30 + (s < 0 ? -1 : 0), 0, .72); for (let i = 0; i < 22; i++) put(-64 + i * 8.2, -40 - 5 * (i % 2) + (i > 14 ? (i - 14) * 2.2 : 0), 0, .75 + .1 * rnd()); for (let i = 0; i < 34; i++) { const x = 76 + 120 * rnd(), y = -52 + 100 * rnd(); if (sd(CITE, x, y) < -8 && Math.hypot(x - 40, y) > 34) put(x, y, rnd() < .7 ? 0 : 1, .7 + .3 * rnd()); } return; }
  for (let i = 0, n = 0; i < 9000 && n < 210; i++) { const x = -420 + 640 * rnd(), y = -60 + 270 * rnd(), k = x > -45 && y > 28 ? (rnd() < .72 ? 1 : 0) : rnd() < .5 ? 1 : 0; if (x > -112 && x < 64 && y < 31 || x > -70 && x < 12 && y < 0 || !free(x, y, k ? 1.9 : 3.2)) continue; if (x < -110 && rnd() < .5) continue; put(x, y, k, .8 + .35 * rnd()); n++; }
  for (let x = 66; x < 226; x += 9 + 5 * rnd()) { const y = -40 - 12 * rnd(); if (sd(CITE, x, y) < -3 && land.shore(x, y) < 14) put(x, y, 0, .7 + .2 * rnd()); } void planting;
}
