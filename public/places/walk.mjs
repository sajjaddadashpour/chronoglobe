// Where a visitor can stand. Shared by the viewer and by tools/places/check.mjs, which walks the guided path.
// Plan metres: x east, y north, z up. A step up of STEP or less is climbed; a drop of more than that is refused.
export const STEP = 0.65, RADIUS = 0.32, TALL = 1.75;

const inPoly = (p, x, y) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > y) !== (p[j][1] > y) && x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; };

export class Walk {
  constructor(nav, readings = {}) { this.nav = nav; this.set(readings); }
  // readings: element id -> chosen reading. Parts drawn only under another reading do not block or carry.
  set(readings) { const on = o => !o.r || Object.values(readings).includes(o.r); this.floors = this.nav.floors.filter(on); this.solids = this.nav.solids.filter(on); this.posts = this.nav.posts.filter(on); }
  ground(x, y) {
    const { xs, ys, h } = this.nav.terrain, at = (a, v) => { let i = 0; while (i < a.length - 2 && a[i + 1] <= v) i++; return [i, Math.max(0, Math.min(1, (v - a[i]) / (a[i + 1] - a[i])))]; };
    const [i, u] = at(xs, x), [j, v] = at(ys, y); return (h[j][i] * (1 - u) + h[j][i + 1] * u) * (1 - v) + (h[j + 1][i] * (1 - u) + h[j + 1][i + 1] * u) * v;
  }
  // Highest floor within reach of feet at height z, or null.
  floor(x, y, z) {
    let best = null; const take = f => { if (f <= z + STEP && (best === null || f > best)) best = f; };
    take(this.ground(x, y)); const c = this.nav.court; if (c && inPoly(c.poly, x, y)) take(c.z);
    for (const f of this.floors) { const [a, b, d, e] = f.b; if (x < a || x > b || y < d || y > e) continue; take(f.a ? f.z + (f.z2 - f.z) * (f.a === 'x' ? (x - a) / (b - a) : (y - d) / (e - d)) : f.z); }
    return best;
  }
  blocked(x, y, z) {
    const lo = z + STEP, hi = z + TALL, c = this.nav.court;
    for (const s of this.solids) { if (s.h <= lo || s.z >= hi) continue; const [a, b, d, e] = s.b, dx = Math.max(a - x, 0, x - b), dy = Math.max(d - y, 0, y - e); if (dx * dx + dy * dy < RADIUS * RADIUS) return true; }
    for (const p of this.posts) { if (p.h <= lo || p.z >= hi) continue; const r = p.c[2] + RADIUS; if ((x - p.c[0]) ** 2 + (y - p.c[1]) ** 2 < r * r) return true; }
    return !!c && c.z > lo && inPoly(c.poly, x, y) && !this.floors.some(f => x >= f.b[0] && x <= f.b[1] && y >= f.b[2] && y <= f.b[3]);
  }
  // Try to move; slides along walls. Returns the new place, or the old one.
  move(p, dx, dy) {
    for (const [mx, my] of [[dx, dy], [dx, 0], [0, dy]]) {
      if (!mx && !my) continue; const x = p.x + mx, y = p.y + my; if (Math.abs(x) > 1100 || Math.abs(y) > 1100) continue;
      const z = this.floor(x, y, p.z); if (z === null || p.z - z > STEP || this.blocked(x, y, z)) continue; return { x, y, z };
    }
    return p;
  }
  start(x, y, z = 1e6) { return { x, y, z: this.floor(x, y, z) }; } // without z: the highest floor here
}
