// Machu Picchu about 1450: a king's estate on a ridge, with the city, its terraces and the mountains round it; and the ruin of today.
// The plan is mapped (plan.json), the heights are worked out in terrain.py. Sources, labels and guesses are in place.json.
import { materials as plants } from '../plants.mjs';
import { draw, faces, land, natural, paving, plan, toCut, toWay } from './land.mjs';
import { byNumber, goods, house } from './houses.mjs';
import { grow } from './plants.mjs';
import { setClear, temples } from './temples.mjs';
import { life } from './life.mjs';
import { before, materials as older } from './before.mjs';
import { rooms } from './rooms.mjs';

const leaf = plants.leaf, stone = (surface, colour, more = {}) => ({ colour, surface, rough: .9, ...more });
export const materials = {
  ground: { colour: 'ffffff', surface: 'earth', rough: .97 },
  livingrock: stone('granite', 'f0efec', { bump: 1.5, streak: 1 }), granite: stone('granite', 'ffffff', { tile: 2.0, bump: 1.1 }), granitegrey: stone('granite', 'e4e5e6', { tile: 1.7, bump: 1.2 }), granitewarm: stone('granite', 'f6f0e6', { tile: 2.3, bump: 1.1 }), ashlar: stone('ashlar', 'ffffff', { rough: .82, bump: 1.2 }), fieldstone: stone('pirka', 'ffffff', { rough: .95, bump: 1.15 }), terracewall: stone('terrace', 'f4f3ee', { rough: .95, bump: 1.15 }), paving: stone('paving', 'f0ece4', { rough: .95, bump: 1.2 }),
  clayfloor: stone('clayfloor', 'c4c8cc', { rough: .95 }), sand: stone('clayfloor', 'f0f4fa', { rough: .96 }), plaster: stone('plaster', 'ffffff', { rough: .94 }),
  thatch: { colour: 'ffffff', surface: 'ichu', rough: .96, bump: 1.4 }, timber: { colour: '9aa4a8', surface: 'timber', tile: .7, rough: .9 }, rope: { colour: 'c0a878', surface: 'ichu', tile: .2, rough: .95 }, mat: { colour: 'd8c490', surface: 'ichu', tile: .5, rough: .95 }, basket: { colour: 'c8a870', surface: 'ichu', tile: .24, rough: .92 }, charred: { colour: '2c241e', surface: 'bark', tile: .5, rough: .95 }, dye: { colour: 'a83a2c', surface: 'cloth', rough: .95 }, wool: { colour: 'e8dcc4', surface: 'cloth', tile: .3, rough: .95 },
  pottery: { colour: 'b06a42', surface: 'clayfloor', tile: .9, rough: .62, bump: .3 }, bronze: { colour: '8a6a3a', surface: 'cloth', rough: .4, metal: 1 },
  water: { colour: '51645c', surface: 'cloth', rough: .06 }, fall: { colour: 'cfdcdc', surface: 'cloth', rough: .15 },
  leafgreen: { ...leaf, colour: '56742f', leaf: 7 }, leafdark: { ...leaf, colour: '42602e', leaf: 7 }, leaf, bark: { colour: 'c8c0b0', surface: 'bark', rough: .95 }, maize: { colour: 'c8a860', surface: 'ichu', tile: .5, rough: .9 }, quinoared: { colour: 'a04a3c', surface: 'hide', tile: .25, rough: .95 }, quinoagold: { colour: 'c89a48', surface: 'hide', tile: .25, rough: .95 },
  person: { colour: 'ffffff', surface: 'cloth', rough: .9 }, hide: { colour: 'ffffff', surface: 'hide', rough: .92 }, flame: { colour: 'ffb060', surface: 'cloth', rough: 1, glow: 3 },
};

// The ordinary houses by quarter. The numbers are those of plan.json. 159 and 160 are the tower and its yard; 88 is the Condor; 31 the Sacred Rock.
export const QUARTERS = {
  upper: [140, 141, 142, 143, 144, 145, 146, 147, 148, 149, 150, 151, 152, 153, 154, 155, 156, 157, 163, 164, 165, 166, 167, 168, 169, 170, 171, 172],
  doors: [35, 36, 37, 38, 47, 48, 49, 51, 52, 53, 58, 59, 60, 61, 62, 63, 75, 76], north: [33, 34, 39, 40, 41, 42, 43, 44, 45, 46, 50, 54, 55, 56, 57], craft: [64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74], lower: [82, 83, 84, 89, 90, 91, 92, 93, 94, 95, 96, 97, 158, 162], stores: [133, 134, 135, 136, 137, 138, 139],
};
export const added = { before: older };
export function build(S) {
  /* swallows hunt over the ridge and the terraces */ S.flocks.push(...(S.phase === 'before' ? [[112, -140, 62, 45, 12], [20, 10, 28, 55, 11]] : [[-10, 40, 24, 60, 13], [70, 170, 12, 50, 9], [-80, 120, 2, 45, 8]]));
  natural(S.phase === 'before'); if (S.phase === 'before') { before(S); return; }
  const ruin = S.phase === 'after'; draw(S); faces(S, ruin); paving(S); setClear((x, y) => Math.min(toWay(x, y), ...plan.houses.map(h => Math.hypot(h.x - x, h.y - y) - h.long / 2 - 1), Math.hypot(x - 28, y + 47) - 3.4)); const F = temples(S), built = {};
  for (const [el, L] of Object.entries(QUARTERS)) for (const n of L) { const h = byNumber.get(n); if (!h) throw new Error(`no house ${n}`); built[n] = house(S, h, { el, ...(rooms.shape[n] || {}) }); if (!ruin && !rooms.shape[n]?.own) goods(S, 'household', built[n], n); }
  S.nav.mask = mask(); grow(S); if (!ruin) life(S, rooms.fill(S, built, F));
  for (const g of [...S.meshes.values(), ...[...S.inst.values()].flatMap(k => [k.geo, k.far].filter(Boolean))]) mend(g);
}
// Where a sheet shrinks to a point it gives no direction: such a corner takes that of its faces, or the light on it could not be worked out.
function mend({ p, n, i }) {
  const flat = new Map(); for (let v = 0; v < n.length; v += 3) if (Math.hypot(n[v], n[v + 1], n[v + 2]) < .5) flat.set(v / 3, [0, 0, 0]); if (!flat.size) return;
  for (let k = 0; k < i.length; k += 3) { const T = [i[k], i[k + 1], i[k + 2]]; if (!T.some(v => flat.has(v))) continue; const [a, b, c] = T.map(v => p.slice(v * 3, v * 3 + 3)), u = b.map((q, m) => q - a[m]), w = c.map((q, m) => q - a[m]), N = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]; for (const v of T) flat.get(v)?.forEach((q, m, f) => { f[m] = q + N[m]; }); }
  for (const [v, f] of flat) { const l = Math.hypot(...f); (l > 1e-9 ? f.map(q => q / l) : [0, 1, 0]).forEach((q, m) => { n[v * 3 + m] = q; }); }
}
// Where no grass grows: indoors, on ways and stairs, along walls. One bit a point, four to a letter, for the viewer.
function mask() {
  const step = .8, x0 = land.xs[0], y0 = land.ys[0], nx = Math.floor((land.xs.at(-1) - x0) / step), ny = Math.floor((land.ys.at(-1) - y0) / step), on = new Uint8Array(nx * ny);
  for (const { outline: P } of plan.houses) { const xs = P.map(p => p[0]), ys = P.map(p => p[1]); for (let j = Math.floor((Math.min(...ys) - y0) / step); j <= (Math.max(...ys) - y0) / step + 1; j++) for (let i = Math.floor((Math.min(...xs) - x0) / step); i <= (Math.max(...xs) - x0) / step + 1; i++) { const x = x0 + i * step, y = y0 + j * step; let c = false; for (let a = 0, b = P.length - 1; a < P.length; b = a++) { if ((P[a][1] > y) !== (P[b][1] > y) && x < (P[b][0] - P[a][0]) * (y - P[a][1]) / (P[b][1] - P[a][1]) + P[a][0]) c = !c; } if (c && j >= 0 && i >= 0 && i < nx && j < ny) on[j * nx + i] = 1; } }
  for (const [cx, cy, r] of [[12.6, 12.6, 5], [14.2, 10, 4], [103.5, 13, 6], [87.3, -39.2, 4.2]]) for (let j = Math.floor((cy - r - y0) / step); j < (cy + r - y0) / step; j++) for (let i = Math.floor((cx - r - x0) / step); i < (cx + r - x0) / step; i++) if (Math.hypot(x0 + i * step - cx, y0 + j * step - cy) < r) on[j * nx + i] = 1;
  const rows = []; for (let j = 0; j < ny; j++) { let r = ''; for (let i = 0; i < nx; i += 4) { let v = 0; for (let k = 0; k < 4 && i + k < nx; k++) { const x = x0 + (i + k) * step, y = y0 + j * step; if (on[j * nx + i + k] || toCut(x, y, 1) < .42 || toWay(x, y) < .5) v |= 1 << k; } r += v.toString(16); } rows.push(r.replace(/0+$/, '')); }
  return { x0, y0, step, rows };
}
// How fine the stored light is, in metres a point.
export const fine = () => (el, mat, copies) => ({ ashlar: .22, plaster: .22, livingrock: copies ? 0 : .28, fieldstone: .42, clayfloor: .5, sand: .3, thatch: copies ? 0 : .75, paving: .9, terracewall: .9 }[mat] || 0);
// What may not run into what (tools/places/overlaps.mjs).
const STONES = ['ashlar', 'fieldstone', 'terracewall', 'granite', 'granitegrey', 'granitewarm', 'livingrock', 'paving'];
export const apart = [[['timber'], [...STONES, 'thatch', 'clayfloor']], [['rope'], [...STONES, 'timber', 'thatch', 'clayfloor']], [['thatch'], STONES]];
// Set there on purpose: the bed of grass is packed round the poles that carry it and on the heads of its own walls; a front beam lies in the gables.
export const allowed = ({ a, b }) => a.mat === 'timber' && a.el === b.el && (b.kind === 'mesh' && b.mat === 'thatch' || a.kind === 'mesh' && ['wayronas', 'watch', 'windows'].includes(a.el)) || a.mat === 'thatch' && a.kind === 'mesh' && a.el === b.el;
