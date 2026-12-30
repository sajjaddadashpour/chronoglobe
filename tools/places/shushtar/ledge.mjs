// The northern ledge as numbers, for corner.py: how far each spot lies behind its edge, how high the ground is there, and how far the nearest canal is.
import { CANALS, NORTH, NORTHFRONT } from './gorge.mjs';
import { curve, ease, mix, noise, toEdge, toLine } from './land.mjs';

const x0 = -25, y0 = -91, step = .1, nx = 441, ny = 141, inside = [], top = [], canal = [], R = v => Math.round(v * 1000) / 1000;
for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
  const x = x0 + i * step, y = y0 + j * step, e = toEdge(NORTH, x, y); let z = 3.4 + .10 * noise(x / 2.3, y / 2.3, 5), near = 9;
  for (const [name, P] of Object.entries(CANALS)) { if (!name.startsWith('north')) continue; const q = toLine(P, x, y), deep = mix(.10, .75, ease(.3, 1.6, e)); near = Math.min(near, q.d - q.v[0]); if (q.d < q.v[0] + 1.3) z = Math.min(z, mix(q.v[1] - deep, z, ease(q.v[0] - .1, q.v[0] + .75, q.d))); }
  inside.push(R(e)); top.push(R(z)); canal.push(R(near));
}
console.log(JSON.stringify({ x0, y0, step, nx, ny, inside, top, canal, line: curve(NORTHFRONT, .5).map(p => p.slice(0, 2).map(R)) }));
