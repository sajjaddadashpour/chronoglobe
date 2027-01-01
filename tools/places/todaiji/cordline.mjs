// The blue cord: from the brush before the face, out through the great door, down the steps and through the court. Who holds it is worked out first; the cord then runs through
// their very hands, from one to the next. That it was tied to the brush and held by many is recorded; three strands, their way and their holders are ours.
import { NARA } from './hall.mjs';

// Where the hollow of each hand is, on the figures of people.py: [ahead, to the left, up], left hand first.
export const HANDS = { 'monk-young': [[.355, .130, 1.045], [.335, -.095, 1.03]], 'monk-cord': [[.350, .135, 1.09], [.322, -.106, 1.08]], 'official-cord': [[.350, .117, 1.08], [.322, -.100, 1.065]], 'lady-cord': [[.345, .140, .998], [.318, -.108, .985]], girl: [[.300, .155, .842], [.284, -.122, .83]] };
const LINES = [ // from the first holder on the terrace outwards
  { n: 17, P: [[1.4, -27.4], [1.8, -31], [2.5, -37], [3.1, -43], [3.5, -48.6]] },
  { n: 17, P: [[-1.4, -27.4], [-1.8, -31], [-2.5, -37], [-3.1, -43], [-3.5, -48.6]] },
  { n: 26, P: [[-3.0, -27.4], [-3.9, -31], [-5.2, -36.4], [-8.0, -41.4], [-12.5, -45.2], [-18.6, -47.2], [-28.5, -47.8]] }];
const WHO = ['monk-cord', 'official-cord', 'monk-young', 'lady-cord', 'monk-cord', 'girl', 'monk-young', 'official-cord', 'lady-cord', 'monk-young'];

// Height of the feet on the terrace, on the steps in the middle of its south side (hall.mjs, platform) and in the court.
export function step(y, ground) { const h = NARA.base, b = -NARA.ys[0] + 5.6 + .2, n = Math.max(2, Math.round(h / .19)), s = -y - b; if (s <= 0) return h; const i = Math.floor(n - (s - .2) / .36); return i < 0 ? ground : Math.min(h, (Math.min(n - 1, i) + 1) * h / n); }
const along = P => { const S = []; for (let k = 0; k + 1 < P.length; k++) { const g = i => P[Math.max(0, Math.min(P.length - 1, i))], [a, b, c, d] = [g(k - 1), g(k), g(k + 1), g(k + 2)]; for (let i = 0; i < 24; i++) { const t = i / 24; S.push([0, 1].map(j => .5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3))); } } S.push(P.at(-1)); const L = [0]; for (let i = 1; i < S.length; i++) L.push(L[i - 1] + Math.hypot(S[i][0] - S[i - 1][0], S[i][1] - S[i - 1][1])); return t => { const s = t * L.at(-1); let i = 1; while (i < S.length - 1 && L[i] < s) i++; const u = (s - L[i - 1]) / (L[i] - L[i - 1]); return [0, 1].map(j => S[i - 1][j] + (S[i][j] - S[i - 1][j]) * u); }; };

// at(x, y): height of the court. Returns for each strand who stands where, and the points of the cord.
export function strands(at) {
  return LINES.map(({ n, P }, l) => { const f = along(P), who = [], cord = []; for (let i = 0; i < n; i++) { const t = i / (n - 1), [x, y] = f(t), a = f(Math.max(0, t - .01)), b = f(Math.min(1, t + .01)), k = Math.hypot(b[0] - a[0], b[1] - a[1]), dx = (b[0] - a[0]) / k, dy = (b[1] - a[1]) / k, side = (i + l) % 2 ? 1 : -1, name = WHO[(i * 3 + l * 4) % WHO.length], H = HANDS[name], px = x - dy * side * .335, py = y + dx * side * .335, z = step(py, at(px, py)), rot = Math.atan2(y - py, x - px), c = Math.cos(rot), s = Math.sin(rot);
    who.push({ name, x: px, y: py, z, rot }); const hands = H.map(([u, v, w]) => [px + c * u - s * v, py + s * u + c * v, z + .01 + w]).sort((p, q) => (p[0] - q[0]) * dx + (p[1] - q[1]) * dy); cord.push(hands); } return { who, cord }; });
}
