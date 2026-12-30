// The town about 1780 BCE in plan metres (x east, y north; the same axes as the hill). Found: the wall on the eastern slope (about 30 m of it), the two
// walls down to the spring (24 m), the pool cut in the rock. Their places are read off small printed plans, so they may be some metres out. All the rest of the ring, the lanes and the houses are ours.
const ease = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export const RING = [[-12, -432], [2, -462], [9.5, -494], [9.5, -522], [5, -541], [-6, -566], [-16, -600], [-26, -640], [-38, -680], [-50, -718], [-70, -748], [-104, -756], [-134, -738], [-148, -690], [-153, -640], [-153, -580], [-148, -520], [-128, -466], [-84, -434]];
export const GATE = { x: 9.5, y: -503, wide: 2.6 }; // in the eastern wall, a few steps north of the way down to the spring
export const POOL = { x0: 13, x1: 29, y0: -532.2, y1: -522.2, floor: -102.6, water: -101.25 }; // cut into the rock south of the passage
export const inPool = (x, y, m = .9) => x > POOL.x0 - m && x < POOL.x1 + m && y > POOL.y0 - m && y < POOL.y1 + m; // the ground is left open here
export const PASS = { y: -516.6, x0: 9, x1: 37, wide: 2.3, thick: 3.5 }; // the passage between two walls
export const TOWER = { x0: 36, x1: 53, y0: -528, y1: -512, top: -92.4 };
// lanes: up the slope as stairs, and one street along the back of the ridge
export const LANES = [[[8, -503], [-6, -503.5], [-30, -505], [-52, -507], [-72, -508]], [[-4, -561], [-24, -559], [-48, -556], [-76, -552]], [[-17, -616], [-40, -613], [-62, -610], [-84, -606]], [[-34, -668], [-52, -664], [-70, -660], [-90, -656]], [[-76, -508], [-112, -512], [-146, -514]], [[-84, -606], [-118, -604], [-151, -602]]];
export const STREET = [[-52, -438], [-62, -462], [-73, -508], [-77, -552], [-84, -606], [-90, -656], [-96, -700], [-100, -750]];
export const WAYOUT = [[60, -500], [44, -497.5], [28, -500], [14, -503], [8, -503]]; // from the valley up to the gate
export const span = (P, x, y) => { let d = 1e9; for (let i = 1; i < P.length; i++) { const a = P[i - 1], b = P[i], ux = b[0] - a[0], uy = b[1] - a[1], t = Math.max(0, Math.min(1, ((x - a[0]) * ux + (y - a[1]) * uy) / (ux * ux + uy * uy))); d = Math.min(d, Math.hypot(x - a[0] - ux * t, y - a[1] - uy * t)); } return d; };
const CLOSED = [...RING, RING[0]];
export const within = (x, y) => { let k = false; for (let i = 0, j = RING.length - 1; i < RING.length; j = i++) { const [a, b] = RING[i], [c, d] = RING[j]; if ((b > y) !== (d > y) && x < (c - a) * (y - b) / (d - b) + a) k = !k; } return (k ? 1 : -1) * span(CLOSED, x, y); }; // metres inside the ring; less than 0 outside
export const toLane = (x, y) => Math.min(span(STREET, x, y) - .6, ...LANES.map(l => span(l, x, y)));
export const RISE = 3.0; // one house terrace to the next
// smooth: the hill without its small steps. rough: the bare ground. Gives the ground of the town.
export const level = (x, y, rough, smooth) => {
  let z = rough; const k = within(x, y);
  if (k > -3) { const u = smooth / RISE, f = u - Math.floor(u), step = (Math.floor(u) + ease(.84, .99, f)) * RISE + .05 * (rough - smooth), lane = ease(2.6, 1.5, toLane(x, y)), flat = step + (smooth - step) * lane; z = z + (flat - z) * ease(1.2, 4.5, k); }
  { const d = span(WAYOUT, x, y); z += (smooth - z) * ease(4.5, 1.4, d) * ease(-3, -.5, -k + 2); }
  if (x > PASS.x0 - 3 && x < TOWER.x1 + 3 && y > PASS.y - 6.5 && y < PASS.y + 6.5) z += (smooth - z) * ease(TOWER.x0 + 1, TOWER.x0 - 1, x) * ease(6.4, 5, Math.abs(y - PASS.y));
  const px = Math.max(POOL.x0 - x, x - POOL.x1), py = Math.max(POOL.y0 - y, y - POOL.y1), p = Math.max(px, py); if (p < .9) z = POOL.floor; // straight sides: the rock face in town.mjs hides this step
  return z;
};
// About 1350 BCE the ruler's house stands on the back of the ridge, on ground made level for it. Its place is ours.
export const RULER = { x: -92, y: -482.6, a: 11.2, b: 11.4, z: -58.35 };
export const inRuler = (x, y, m = 0) => Math.abs(x - RULER.x) < RULER.a + m && Math.abs(y - RULER.y) < RULER.b + m;
export const courtyard = (x, y, z) => { const d = Math.max(Math.abs(x - RULER.x) - RULER.a, Math.abs(y - RULER.y) - RULER.b), e = Math.hypot(x - PRESS.x, y - PRESS.y); return z + (RULER.z - z) * ease(4.5, .8, d) + (PRESS.floor - z) * ease(8, 5, e); };
export const PRESS = { x: 70, y: -548, rot: .35, floor: -105.0 }; // the wine press beside the vines

// About 1000 BCE. Found: the stepped stones, large walls on the ridge above them, the ditch to the north. Their places are read off small plans and sit on our
// ground, so they are some metres out. Ours: the plan of the great house, the way out to the north, the bank at the eastern end of the ditch, the threshing floor.
export const NORTH = { x: -52, y: -434 }; // a small way out in the northern wall
export const BIG = { x: -26.5, y: -447, a: 7.4, b: 11.2, z: -53.7 }; // a: half its width from north to south, b: half its depth
export const inBig = (x, y, m = 0) => Math.abs(x - BIG.x) < BIG.b + m && Math.abs(y - BIG.y) < BIG.a + m;
export const MANTLE = { x: 1.4, y: -459.5, u: [.36, -.933], n: [.933, .36], half: 20, from: .9, to: 44 }; // the stepped stones: u runs along the wall, n down the slope
export const onMantle = (x, y) => { const M = MANTLE, dx = x - M.x, dy = y - M.y; return [dx * M.u[0] + dy * M.u[1], dx * M.n[0] + dy * M.n[1]]; };
export const inMantle = (x, y, m = 0) => { const [u, d] = onMantle(x, y); return Math.abs(u) < MANTLE.half + m && d > MANTLE.from - m && d < MANTLE.to + m; };
export const DITCH = { x0: -98, x1: -7, y0: -402, y1: -372, floor: x => -54 + .046 * (x + 7) };
export const inDitch = (x, y) => { const D = DITCH, w = .7 * Math.sin(x * .31) + .5 * Math.sin(x * .83 + 2); return Math.min(y - D.y0 - w, D.y1 - w - y, D.x1 - x + .8 * Math.sin(y * .7), x - D.x0); }; // metres inside its edge
export const FLOOR = { x: -1.6, y: -21.0, r: 6.6, z: -1.90 }; // where they thresh, beside the rock
export const cuts = (x, y, z) => { const d = Math.max(Math.abs(x - BIG.x) - BIG.b, Math.abs(y - BIG.y) - BIG.a); z += (BIG.z - z) * ease(4, .9, d); const k = inDitch(x, y); if (k > 0) z += (Math.min(z, DITCH.floor(x)) - z) * ease(0, 1.3, k); return z + (FLOOR.z - z) * ease(FLOOR.r + 2.6, FLOOR.r - .4, Math.hypot(x - FLOOR.x, y - FLOOR.y)); };
