// Things of daily life by the house. Rice husks and cotton seeds were found in the temple grounds; the tools were not. The mortar
// and the loom tied round the waist are named by Zhou Daguan in 1296. Every shape and position here is ours (see place.json).
import { random } from '../lib.mjs';
import { Geo } from './shape.mjs';
import { HOME } from './home.mjs';

export const workMaterials = {
  basket: { colour: 'f2ead8', surface: 'bamboo', rough: .85, tile: .3 }, rice: { colour: 'd9c795', surface: 'cloth', rough: .95 }, cotton: { colour: 'f3f1ec', surface: 'cloth', rough: 1 }, weave: { colour: '8a4a48', surface: 'cloth', rough: .95 }, straw: { colour: 'b7a27a', surface: 'cloth', rough: .95 },
};

const TAU = Math.PI * 2;
export const MORTAR = [-66.6, -178.2], LOOM = [HOME.house[0] + 2.5 - 1.95, (HOME.house[2] + HOME.house[3]) / 2]; // where a woman pounds rice, and where one weaves
// A basket woven of strips: rings that swell, with a rim. L is [radius, height].
const basket = L => () => { const g = new Geo(), n = 28, H = L[L.length - 1][1], r = z => { let i = 0; while (i < L.length - 2 && L[i + 1][1] < z) i++; const t = (z - L[i][1]) / (L[i + 1][1] - L[i][1]); return L[i][0] + (L[i + 1][0] - L[i][0]) * t; }; const m = Math.max(4, Math.round(H / .035)); g.sheet(n, m, (u, v) => { const a = u * TAU, z = v * H, k = r(z) + .006 * ((Math.round(u * n) + Math.round(v * m)) % 2 ? 1 : -1); return [Math.cos(a) * k, Math.sin(a) * k, z]; }, true); g.sheet(n, 3, (u, v) => { const a = -u * TAU, k = r(H - v * H * .3) - .015; return [Math.cos(a) * k, Math.sin(a) * k, H - v * H * .3]; }, true); return g.bar(Array.from({ length: n + 1 }, (_, i) => [Math.cos(i / n * TAU) * r(H), Math.sin(i / n * TAU) * r(H), H]), .014, 5); };
const heap = (r, h, seed) => () => { const q = random(seed), A = q() * 9; return new Geo().sheet(22, 7, (u, v) => { const a = u * TAU, k = r * (1 - v) * (1 + .06 * Math.sin(a * 3 + A)); return [Math.cos(a) * k, Math.sin(a) * k, h * Math.sin(v * Math.PI / 2) ** .8 * (1 + .05 * Math.sin(a * 5 + v * 7))]; }, true); };

export function housework(S, z) {
  if (!S.has('housework')) return; const el = 'housework', top = z + HOME.high + .02, rnd = random(12), wood = S.mesh(el, 'timber'), mat = (x, y, w, l, rot) => S.put(el, 'straw', `mat${w}`, () => { const g = new Geo(), n = Math.round(l / .06); for (let i = 0; i < n; i++) g.box(-w / 2, w / 2, -l / 2 + i * .06 + .004, -l / 2 + (i + 1) * .06, 0, .012 + .004 * (i % 2)); return g; }, { x, y, z: top, rot });

  // ---------- husking rice: a mortar cut from a log, a second pestle on the ground, a tray for winnowing ----------
  const [mx, my] = MORTAR; S.put(el, 'timber', 'mortar', () => new Geo().lathe([[.24, 0], [.25, .05], [.19, .18], [.17, .28], [.24, .42], [.27, .56], [.26, .6], [.21, .6], [.16, .46], [.08, .38], [0, .36]], 22), { x: mx, y: my, z: top }); S.post(mx, my, .3, top, top + .7);
  S.put(el, 'rice', 'grain', heap(.17, .05, 3), { x: mx, y: my, z: top + .42 }); const pestle = (A, B) => { const at = t => A.map((v, i) => v + (B[i] - v) * t); wood.bar([0, .001, .06, .3, .45, .55, .7, .94, .999, 1].map(at), [.001, .036, .045, .044, .024, .024, .044, .045, .036, .001], 10); }; pestle([mx + .55, my - .5, top + .045], [mx + 1.7, my + .2, top + .045]);
  mat(mx - 1.3, my + .5, 1.5, 1.1, .25); S.put(el, 'basket', 'tray', basket([[.3, 0], [.36, .06]]), { x: mx - 1.55, y: my + .45, z: top + .015 }); S.put(el, 'rice', 'husked', heap(.29, .07, 5), { x: mx - 1.55, y: my + .45, z: top + .03 }); S.put(el, 'rice', 'pile', heap(.42, .2, 7), { x: mx - .85, y: my + .62, z: top + .01 });
  S.put(el, 'basket', 'big', basket([[.2, 0], [.29, .14], [.31, .26], [.27, .38]]), { x: mx - 2.2, y: my + .1, z: top }); S.put(el, 'rice', 'full', heap(.27, .07, 9), { x: mx - 2.2, y: my + .1, z: top + .32 }); S.put(el, 'basket', 'small', basket([[.12, 0], [.17, .1], [.15, .2]]), { x: mx - 2.55, y: my + .55, z: top });

  // ---------- under the house, in the shade: cotton, and a cloth on a loom tied round the waist ----------
  const lx = -71.9, ly = -180.6; mat(lx, ly, 1.7, 1.2, 0); S.put(el, 'basket', 'small', basket([[.12, 0], [.17, .1], [.15, .2]]), { x: lx + .55, y: ly + .35, z: top + .015 });
  for (let i = 0; i < 46; i++) { const a = rnd() * TAU, d = .13 * Math.sqrt(rnd()), k = i < 30; S.put(el, 'cotton', 'tuft', () => { const g = new Geo(); for (const [a, b, c, r] of [[0, 0, 0, .035], [.03, .01, .008, .026], [-.02, .025, .004, .028], [.0, -.028, .006, .025]]) g.ball(a, b, c, r, r, r * .85, 8, 6); return g; }, { x: lx + (k ? .55 : -.45) + Math.cos(a) * d * (k ? 1 : 2), y: ly + (k ? .35 : .3) + Math.sin(a) * d, z: top + (k ? .2 + .03 * rnd() : .035), rot: a, s: .8 + rnd() * .5 }); }
  // the warp runs from a post of the house down to the bar that the weaver ties to the waist
  const px = HOME.house[0] + 2.5, py = (HOME.house[2] + HOME.house[3]) / 2, A = [px - .15, py, top + .78], B = [px - 1.55, py, top + .3], on = (t, w) => [A[0] + (B[0] - A[0]) * t, py + w, A[2] + (B[2] - A[2]) * t], cloth = S.mesh(el, 'weave');
  for (const [t, r, w] of [[0, .022, .42], [.42, .012, .36], [.5, .016, .4], [.6, .02, .42], [1, .024, .4]]) wood.bar([on(t, -w), on(t, w)], r, 7);
  const threads = S.mesh(el, 'cotton'); for (let i = 0; i < 34; i++) { const w = -.27 + i * .54 / 33; threads.bar([on(.01, w), on(.66, w)], .0024, 3); } const c = (t, w, o) => { const p = on(t, w); return [p[0], p[1], p[2] + o]; }; cloth.quad(c(.99, -.28, .012), c(.66, -.28, .012), c(.66, .28, .012), c(.99, .28, .012)).quad(c(.66, -.28, .006), c(.99, -.28, .006), c(.99, .28, .006), c(.66, .28, .006));
  for (const w of [-.42, .42]) wood.bar([on(0, w), [px, py + w * .5, top + 1.15]], .009, 4); S.post(px - .9, py, .55, top, top + .9); mat(px - 1.9, py, .9, 1.0, 0);
  for (const w of [-.4, .4]) cloth.bar([on(1, w), [B[0] - .2, py + w * .62, top + .36], [B[0] - .42, py + w * .42, top + .38]], .018, 5); // the band that ties the loom to her waist
}
