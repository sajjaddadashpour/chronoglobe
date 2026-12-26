// The Old Khmer captions, cut into the wall beside the figures. Words and lines: the edition of K. 298 (captions.py). The letter
// shapes are a present-day typeface, and which chief has which text is ours, except for the king and the Syam Kuk.
import { readFileSync } from 'node:fs';

export const captionMaterials = { cut: { colour: '85847f', surface: 'limestone', rough: .95, bump: .4 } };
const TEXTS = JSON.parse(readFileSync(new URL('./captions.json', import.meta.url)));
const area = r => r.reduce((s, [x, y], i) => { const [p, q] = r[(i + 1) % r.length]; return s + x * q - p * y; }, 0) / 2;
const inside = ([x, y], r) => { let k = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if (r[i][1] > y !== r[j][1] > y && x < (r[j][0] - r[i][0]) * (y - r[i][1]) / (r[j][1] - r[i][1]) + r[i][0]) k = !k; return k; };

// Triangles that fill an outline (anticlockwise) with holes (clockwise): each hole is joined to the outline by a cut, then ears come off.
function fill(outline, holes) {
  const P = [...outline], ring = P.map((_, i) => i), cross = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
  const meet = (a, b, c, d) => cross(a, b, c) * cross(a, b, d) < 0 && cross(c, d, a) * cross(c, d, b) < 0;
  const loops = holes.map(h => h.map(p => P.push(p) - 1)).sort((a, b) => Math.max(...b.map(i => P[i][0])) - Math.max(...a.map(i => P[i][0])));
  for (const h of loops) {
    const k = h.reduce((m, i, q) => P[i][0] > P[h[m]][0] ? q : m, 0), H = P[h[k]], order = ring.map((_, q) => q).sort((a, b) => Math.hypot(P[ring[a]][0] - H[0], P[ring[a]][1] - H[1]) - Math.hypot(P[ring[b]][0] - H[0], P[ring[b]][1] - H[1]));
    const free = q => { const A = P[ring[q]]; if (ring.some((i, n) => meet(A, H, P[i], P[ring[(n + 1) % ring.length]]))) return false; if (loops.some(l => l.some((i, n) => meet(A, H, P[i], P[l[(n + 1) % l.length]])))) return false; const a = P[ring[(q + ring.length - 1) % ring.length]], b = P[ring[(q + 1) % ring.length]]; return cross(a, A, b) >= 0 ? cross(a, A, H) >= 0 && cross(A, b, H) >= 0 : !(cross(A, a, H) >= 0 && cross(b, A, H) >= 0); };
    const at = order.find(free) ?? order[0]; ring.splice(at + 1, 0, ...h.slice(k), ...h.slice(0, k + 1), ring[at]);
  }
  const out = [], r = [...ring];
  while (r.length > 3) {
    let cut = -1; for (let i = 0; i < r.length && cut < 0; i++) { const a = P[r[(i + r.length - 1) % r.length]], b = P[r[i]], c = P[r[(i + 1) % r.length]]; if (cross(a, b, c) <= 1e-12) continue; if (r.every(j => { const p = P[j]; return p === a || p === b || p === c || (p[0] === a[0] && p[1] === a[1]) || (p[0] === c[0] && p[1] === c[1]) || !(cross(a, b, p) >= 0 && cross(b, c, p) >= 0 && cross(c, a, p) >= 0); })) cut = i; }
    if (cut < 0) { cut = r.findIndex((_, i) => Math.abs(cross(P[r[(i + r.length - 1) % r.length]], P[r[i]], P[r[(i + 1) % r.length]])) <= 1e-12); if (cut < 0) cut = 0; r.splice(cut, 1); continue; } // a point on a straight line
    out.push([r[(cut + r.length - 1) % r.length], r[cut], r[(cut + 1) % r.length]]); r.splice(cut, 1);
  }
  if (r.length === 3) out.push(r); return out;
}

// One text with its top left corner at x, z on the wall face y. size: metres to the em; the round body of a letter is about .55 of it.
export function caption(S, n, x, y, z, size) {
  const g = S.mesh('captions', 'cut');
  TEXTS[n].rows.forEach((row, line) => {
    const rings = row.rings.map(r => ({ r, a: area(r) })).filter(q => Math.abs(q.a) > 1e-5), way = Math.sign(rings.reduce((m, q) => Math.abs(q.a) > Math.abs(m) ? q.a : m, 0));
    const outer = rings.filter(q => Math.sign(q.a) === way).map(q => ({ ...q, holes: [] })).sort((p, q) => Math.abs(p.a) - Math.abs(q.a));
    for (const h of rings) if (Math.sign(h.a) !== way) outer.find(o => Math.abs(o.a) > Math.abs(h.a) && inside(h.r[0], o.r))?.holes.push(h.r);
    const base = z - size * 1.1 - line * size * 1.75;
    for (const o of outer) {
      const a = o.a > 0 ? o.r : [...o.r].reverse(), H = o.holes.map(r => area(r) < 0 ? r : [...r].reverse()), at = [a, ...H].flat().map(p => g.vert(x + p[0] * size, y, base + p[1] * size, 0, -1, 0));
      for (const t of fill(a, H)) g.i.push(...t.map(k => at[k]));
    }
  });
}
export const captionWide = (n, size) => Math.max(...TEXTS[n].rows.map(r => r.wide)) * size;
