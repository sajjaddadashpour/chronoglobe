// A clock inside a meteorite. The chart is computed: Patterson's 1956 measurements, constants and equation.
import { T, mesh } from '../ink.mjs';
import { INK, PENCIL, RED, BLUE, clamp, mix, ease, on, span, rand } from '../plate.mjs';
const L5 = .972, L8 = .1537, K = 137.8;                       // per billion years, and uranium-238 to 235 today, as used in 1956
export const ROCKS = [['Canyon Diablo', 9.46, 10.34], ['Henbury', 9.55, 10.38], ['Forest City', 19.27, 15.95], ['Modoc', 19.48, 15.76], ['Nuevo Laredo', 50.28, 34.86]];
const MUD = [19.0, 15.5], X0 = 9.46, Y0 = 10.34;
export const slope = age => (Math.exp(L5 * age) - 1) / (Math.exp(L8 * age) - 1) / K;
const lead = (mu, run, T0 = 4.55) => [X0 + mu * (Math.exp(L8 * T0) - Math.exp(L8 * (T0 - run))), Y0 + mu / K * (Math.exp(L5 * T0) - Math.exp(L5 * (T0 - run)))];
const MU = [0, 7, 15, 26, 40.3];

export function rock(S, o = {}) { // a lump with thumbprint hollows, like many iron meteorites
  const g = new T.IcosahedronGeometry(1, 24), p = g.attributes.position, r = rand(o.seed ?? 4), v = new T.Vector3(), pits = Array.from({ length: o.pits ?? 46 }, () => { const z = r() * 2 - 1, a = r() * 6.283, q = Math.sqrt(1 - z * z); return [new T.Vector3(q * Math.cos(a), z, q * Math.sin(a)), .16 + r() * .24, .05 + r() * .09]; }), bump = Array.from({ length: 9 }, () => [r() * 3, r() * 3, r() * 3, r() * 6.3]);
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).normalize(); let d = 1; for (const [a, b, c, e] of bump) d += .045 * Math.sin(a * v.x * 1.6 + b * v.y * 1.6 + c * v.z * 1.6 + e); for (const [q, w, h] of pits) { const s = v.distanceTo(q) / w; if (s < 1.5) d += (s < 1 ? -h * (1 - s * s) : 0) + h * .22 * Math.exp(-((s - 1.05) ** 2) * 30); } p.setXYZ(i, v.x * d * (o.x ?? 1.18), v.y * d * (o.y ?? .86), v.z * d * (o.z ?? .95)); }
  const key = new Map(), idx = [], pos = []; for (let i = 0; i < p.count; i++) { const k = [p.getX(i), p.getY(i), p.getZ(i)].map(n => n.toFixed(4)).join(); if (!key.has(k)) { key.set(k, pos.length / 3); pos.push(p.getX(i), p.getY(i), p.getZ(i)); } idx.push(key.get(k)); }
  const h = new T.BufferGeometry(); h.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); h.setIndex(idx); h.computeVertexNormals(); return mesh(h, S.ink.mat({ tone: o.tone ?? .2, shade: o.shade ?? 1 }), o.dir ?? [.25, 1, .15]);
}
export default {
  id: 'earth', earth: 'a-clock-inside-a-meteorite', plate: 'Plate 1', title: 'A clock inside a meteorite', place: 'Earth, and rocks from space', when: 'About 4.55 billion years ago',
  async load(S) {
    const s = this.s = { scene: new T.Scene() }; s.globe = mesh(new T.SphereGeometry(1, 96, 64), S.ink.mat({ map: await S.texture('../img/earth-blue-marble.jpg'), mapRange: [.1, .3], tone: .5, shade: .62 }), [0, 1, 0]); s.iron = rock(S); s.scene.add(s.globe, s.iron);
    this.photo = await S.image('earth/canyon-diablo.jpg');
  },
  hide() { this.s.globe.visible = this.s.iron.visible = false; },
  draw(t, S) {
    this.hide(); const A = S.at, cut = [A('melt') - .35, A('sky') - .4, A('trick') - .4, A('same') - .4, A('iron') - .4, A('five') - .4, A('now') - .4, A('turn') - .4];
    if (t < cut[0]) this.old(t, S, 0, cut[0]); else if (t < cut[1]) this.melt(t, S, cut[0], cut[1]); else if (t < cut[2]) this.sky(t, S, cut[1], cut[2]); else if (t < cut[3]) this.atoms(t, S, cut[2], cut[3]);
    else if (t < cut[4]) this.sim(t, S, cut[3], cut[4]); else if (t < cut[5]) this.iron(t, S, cut[4], cut[5]); else if (t < cut[6]) this.plot(t, S, cut[5], cut[6]); else if (t < cut[7]) this.now(t, S, cut[6], cut[7]);
    else { const q = t - cut[7]; this.try(S, 4.55 + .8 * Math.sin(clamp((q - .6) / 3.6) * Math.PI * 2) * (1 - clamp((q - .6) / 3.6) * .4), on(t, cut[7], .5)); }
  },
  globe(S, at, r, yaw, a) { const g = this.s.globe; g.visible = true; g.rotation.y = 0; S.place({ target: [0, 0, 0], at, scale: r, yaw, pitch: .32, size: 2 }); S.show(this.s.scene, a); g.visible = false; },
  old(t, S, a, b) {
    const { P } = S, W = P.wide, f = P.frame, out = 1 - on(t, b - .4, .4); this.s.globe.material.uniforms.uReveal.value = clamp(t / 1.8); this.globe(S, W ? [f.x + f.w * .7, f.y + f.h * .5] : [f.x + f.w * .5, f.y + f.h * .62], W ? 33 : 24, 1.9 - t * .09, out);
    const x = f.x + (W ? 9 : 5), y = f.y + (W ? 30 : 12); P.small('Plate 1', x, y, { a: span(t, .3, b) }); P.text('A clock inside a meteorite', x - .2, y + (W ? 9 : 6.8), { size: W ? 8.4 : 6.4, width: W ? 60 : 50, lead: 1.08, a: span(t, .5, b) });
  },
  melt(t, S, a, b) { // layered crust sliding down and coming apart
    const { P } = S, W = P.wide, f = P.frame, k = on(t, a, .5) * (1 - on(t, b - .4, .4)), run = (t - a) * 3.1, y0 = f.y + f.h * (W ? .4 : .42), xb = f.x + f.w * (W ? .46 : .42), R = W ? 30 : 22, n = 9, gap = W ? 1.5 : 1.35;
    P.clip(c => { const g = c.createLinearGradient(0, y0 + 10, 0, f.y + f.h); g.addColorStop(0, 'rgba(168,64,42,0)'); g.addColorStop(1, 'rgba(168,64,42,.42)'); c.globalAlpha = k; c.fillStyle = g; c.fillRect(f.x, y0, f.w, f.h);
      const path = (s, d) => { const L = xb - f.x + 4; if (s < L) return [f.x - 4 + s, y0 + d]; const q = (s - L) / R, m = 1.05; if (q < m) return [xb + Math.sin(q) * (R - d), y0 + R - Math.cos(q) * (R - d)]; const e = (q - m) * R; return [xb + Math.sin(m) * (R - d) + Math.cos(m) * e, y0 + R - Math.cos(m) * (R - d) + Math.sin(m) * e]; };
      for (let i = 0; i <= n; i++) { const pts = []; for (let s = 0; s < 150; s += 1.4) pts.push(path(s, i * gap)); const edge = i === 0 || i === n; for (let j = 0; j < pts.length - 1; j++) { const deep = clamp((pts[j][1] - y0 - (W ? 20 : 26)) / (W ? 24 : 26)), r = Math.sin(j * 12.9 + i * 78.2) * .5 + .5; if (r < deep * 1.25) continue; P.pen([pts[j], pts[j + 1]], { w: edge ? .3 : .15, a: k * (1 - deep * .5), color: deep > .45 ? RED : INK, shake: .1 }); } }
      for (let i = 0; i < 90; i++) { const s = ((i * 37.7 + run * 1.0) % 130), d = (i * 5.31) % (n * gap), q = path(s, d), deep = clamp((q[1] - y0 - (W ? 20 : 26)) / (W ? 24 : 26)); P.pen([q, path(s + 1.8, d)], { w: .22, a: k * (1 - deep), color: deep > .4 ? RED : INK, shake: 0 }); }
      const r = rand(5); for (let i = 0; i < 70; i++) { const px = xb + (W ? 22 : 14) + (r() - .1) * (W ? 70 : 34), py = f.y + f.h - ((r() * 30 + run * (1 + r())) % 34); P.dot(px, py, .16 + r() * .3, { color: RED, a: k * .55 * clamp((py - y0 - 16) / 12) }); }
      for (let x = xb + (W ? 14 : 10), i = 0; x < f.x + f.w + 4; x += 3.2, i++) P.pen([[x, y0 - 1.2 - Math.sin(i * 1.3) * .6], [x + 3.2, y0 - 1.2 - Math.sin((i + 1) * 1.3) * .6]], { w: .3, a: k }); });
    P.note('old crust, going down', W ? [f.x + f.w * .3, y0 - 13] : [f.x + f.w * .4, y0 - 13], [xb - (W ? 6 : 3), y0], { k: clamp((t - a - .8) / 1.2), a: k }); P.note('melted, then made into new rock', W ? [f.x + f.w * .74, f.y + f.h * .52] : [f.x + f.w * .52, f.y + f.h - 5], W ? [f.x + f.w * .7, f.y + f.h * .8] : [f.x + f.w * .72, f.y + f.h * .84], { k: clamp((t - a - 2.2) / 1.2), a: k, align: 'center' });
  },
  sky(t, S, a, b) {
    const { P } = S, W = P.wide, f = P.frame, k = on(t, a, .4) * (1 - on(t, b - .4, .4)), q = ease((t - a) / 1.7), g = this.s.iron, to = W ? [f.x + f.w * .66, f.y + f.h * .54] : [f.x + f.w * .5, f.y + f.h * .6], at = [mix(to[0] + 60, to[0], q), mix(to[1] - 62, to[1], q)];
    P.clip(() => { const r = rand(3); for (let i = 0; i < 16; i++) { const o = (r() - .5) * 34, L = 20 + r() * 50; P.pen([[at[0] + o * .7 + 8, at[1] + o * .7 - 8], [at[0] + o * .7 + 8 + L * .7, at[1] + o * .7 - 8 - L * .72]], { w: .12 + r() * .14, a: k * .7 * (1 - on(t, a + 1.5, 1.2) * .8), shake: .1 }); } });
    g.visible = true; g.material.uniforms.uReveal.value = 1; S.place({ target: [0, 0, 0], at, scale: W ? 21 : 17, yaw: t * .35, pitch: .3, size: 2.4 }); S.show(this.s.scene, k); const x = f.x + (W ? 9 : 5), y = f.y + (W ? 34 : 12);
    P.text('Clair Patterson', x, y, { size: W ? 6.6 : 5.6, a: k * on(t, a + 1.2) }); P.text('geochemist, 1956', x, y + 5.4, { size: 3.4, italic: true, a: k * on(t, a + 1.6) });
  },
  atoms(t, S, a, b) { // two grids of 200 atoms, decaying at their true rates
    const { P } = S, W = P.wide, f = P.frame, A = S.at, k = on(t, a, .5) * (1 - on(t, b - .4, .4)), run = 4.55 * ease((t - (A('trick') + 4.2)) / (A('fast') + 3.4 - A('trick') - 4.2)), nx = W ? 20 : 20, ny = 10, gw = W ? 60 : 47, d = gw / nx;
    [['Uranium-235, the fast kind', 'Lead-207', .98485, RED], ['Uranium-238, the slow kind', 'Lead-206', .155125, BLUE]].forEach(([u, pb, l, color], g) => {
      const x0 = W ? f.x + f.w * (g ? .75 : .25) - gw / 2 : f.x + f.w / 2 - gw / 2, y0 = W ? f.y + 25 : f.y + 13 + g * 35, r = rand(11 + g), left = Math.exp(-l * run), order = Array.from({ length: nx * ny }, (_, i) => i).sort((p, q) => Math.sin(p * 91.7 + g) - Math.sin(q * 91.7 + g)), gone = Math.round((1 - left) * nx * ny), z = on(t, a + .4 + g * .6, .8) * k;
      order.forEach((i, j) => { const x = x0 + (i % nx + .5) * d, y = y0 + (Math.floor(i / nx) + .5) * d; if (j < gone) { P.ring(x, y, d * .31, { w: .13, color: PENCIL, a: z * .9 }); } else P.dot(x, y, d * .34, { a: z, color }); });
      P.text(u, x0, y0 - 2, { size: 3.3, a: z, color }); const show = on(t, A('fast') - .4) * k, yy = y0 + d * ny + 4; P.text(`${Math.round(left * 100)}% left`, x0, yy, { size: 3.6, a: z }); P.text(`the rest is ${pb}`, x0 + gw, yy, { size: 2.9, italic: true, align: 'right', color: PENCIL, a: show });
    });
    const y = W ? f.y + f.h - 8 : f.y + f.h - 3.4, x0 = f.x + f.w * (W ? .3 : .12), x1 = f.x + f.w * (W ? .7 : .88), z = on(t, A('trick') + 3.4) * k; P.pen([[x0, y], [x1, y]], { w: .14, a: z }); P.dot(mix(x0, x1, run / 4.55), y, .9, { a: z, color: INK }); P.text(`${run.toFixed(1)} billion years`, W ? mix(x0, x1, run / 4.55) : (x0 + x1) / 2, y - 2, { size: 3, italic: true, align: 'center', a: z });
  },
  axes(S, k, o = {}) {
    const { P } = S, W = P.wide, f = P.frame, r = o.rect ?? (W ? [f.x + f.w * .42, f.y + 8, f.w * .53, f.h - 20] : [f.x + 8, f.y + f.h * .34, f.w - 12, f.h * .54]), X = v => r[0] + v / 55 * r[2], Y = v => r[1] + r[3] - v / 40 * r[3]; this.X = X; this.Y = Y; this.r = r;
    P.pen([[X(0), Y(0)], [X(55), Y(0)]], { k, w: .24, a: k }); P.pen([[X(0), Y(0)], [X(0), Y(40)]], { k, w: .24, a: k }); for (const v of [10, 20, 30, 40, 50]) { P.pen([[X(v), Y(0)], [X(v), Y(0) + .9]], { w: .16, a: k }); P.text(String(v), X(v), Y(0) + 3.4, { size: 2.3, align: 'center', a: k }); if (v < 40) { P.pen([[X(0) - .9, Y(v)], [X(0), Y(v)]], { w: .16, a: k }); P.text(String(v), X(0) - 1.6, Y(v) + .7, { size: 2.3, align: 'right', a: k }); } }
    P.text('slow lead (206 to 204)', X(55), Y(0) + (W ? 7 : 6.6), { size: 2.6, italic: true, align: 'right', color: BLUE, a: k }); P.text('fast lead (207 to 204)', X(0) + 1.4, Y(40) + 1, { size: 2.6, italic: true, color: RED, a: k });
  },
  line(S, m, o = {}) { const { P } = S, x = Math.min(55, X0 + (39.5 - Y0) / m); P.pen([[this.X(X0 - 4), this.Y(Y0 - 4 * m)], [this.X(x), this.Y(Y0 + (x - X0) * m)]], { w: .26, shake: .03, ...o }); },
  sim(t, S, a, b) {
    const { P } = S, W = P.wide, f = P.frame, A = S.at, k = on(t, a, .5) * (1 - on(t, b - .4, .4)), d0 = A('drift') - .2, d1 = A('tilt') - .4; let run = 4.55 * ease((t - d0) / (d1 - d0 - 1)); if (t > A('tilt')) { const q = clamp((t - A('tilt')) / 5); run = 4.55 - 3.4 * Math.sin(q * Math.PI) ** 2; }
    this.axes(S, on(t, a + .2, 1.2) * k); const pts = MU.map(m => lead(m, run)), ln = on(t, d0 + 2.6, 1.2) * k; if (run > .15) { const e = pts[4], m = (e[1] - Y0) / (e[0] - X0); this.line(S, m, { a: ln * .9, color: RED }); }
    MU.forEach((m, i) => { if (run > .05 && i) P.pen(Array.from({ length: 24 }, (_, j) => { const q = lead(m, run * j / 23); return [this.X(q[0]), this.Y(q[1])]; }), { w: .12, a: k * .55, color: PENCIL, dash: [.6, .5], shake: 0 }); const z = on(t, A('same') + .5 + i * .28, .3) * k, off = (1 - on(t, d0, 1)); P.dot(this.X(pts[i][0]) + off * Math.cos(i * 1.257) * 1.5, this.Y(pts[i][1]) + off * Math.sin(i * 1.257) * 1.5, 1.15, { a: z }); });
    P.note('all start here', [this.X(18), this.Y(4)], [this.X(X0) + .6, this.Y(Y0) + 1.8], { k: clamp((t - A('same') - 2.2) / 1), a: k * (1 - on(t, d0 + 3)) }); P.note('more uranium', W ? [this.X(42), this.Y(12)] : [this.X(38), this.Y(8)], [this.X(pts[4][0]), this.Y(pts[4][1]) + 1.6], { k: clamp((t - d0 - 1.4) / 1), a: k * (1 - on(t, A('drift') + 4.4)), align: 'center' });
    const x = f.x + (W ? 9 : 5), y = f.y + (W ? 34 : 11); P.text(`${run.toFixed(1)}`, x, y, { size: W ? 11 : 8, a: k * on(t, d0) }); P.text('billion years on the clock', x, y + 5.6, { size: 3.4, italic: true, a: k * on(t, d0) });
  },
  iron(t, S, a, b) {
    const { P } = S, W = P.wide, f = P.frame, k = on(t, a, .4) * (1 - on(t, b - .4, .4)), g = this.s.iron, c = W ? [f.x + f.w * .2, f.y + f.h * .42] : [f.x + f.w * .5, f.y + f.h * .125]; this.axes(S, k); const ph = this.photo ? on(t, S.at('iron') + 1.7, .8) : 0;
    g.visible = true; S.place({ target: [0, 0, 0], at: c, scale: W ? 17 : 9.5, yaw: t * .35, pitch: .3, size: 2.4 }); S.show(this.s.scene, k * (1 - ph)); if (ph) { const w = W ? 48 : 25, h = w * this.photo.height / this.photo.width; P.photo(this.photo, c[0] - w / 2, c[1] - h / 2, w, { a: k * ph }); if (W) P.text('Photo: Dave Pape, CC BY 2.0', c[0], c[1] + 20.4, { size: 2.2, italic: true, align: 'center', color: PENCIL, a: k * ph }); }
    if (!W) P.text('Photo: Dave Pape, CC BY 2.0', f.x + f.w - 3, f.y + f.h - 2, { size: 2, italic: true, align: 'right', color: PENCIL, a: k * ph }); P.text('Canyon Diablo, Arizona', c[0], c[1] + (W ? 27 : 13), { size: W ? 3.8 : 3.2, align: 'center', a: k * on(t, a + 1.4) }); P.text('almost no uranium', c[0], c[1] + (W ? 32 : 21), { size: 3, italic: true, align: 'center', color: RED, a: W ? k * on(t, S.at('iron') + 4) : 0 });
    const z = on(t, S.at('iron') + .6, .5) * k, x = this.X(X0), y = this.Y(Y0); P.dot(x, y, 1.3, { a: z, color: RED }); P.ring(x, y, 2.6, { k: on(t, S.at('iron') + .9, .9), a: k, color: RED, w: .22 }); P.note('the starting lead', [this.X(17), this.Y(4.5)], [x + 1.9, y + 1.9], { k: clamp((t - S.at('iron') - 1.5) / 1), a: k });
  },
  plot(t, S, a, b) {
    const { P } = S, W = P.wide, f = P.frame, A = S.at, k = on(t, a, .4) * (1 - on(t, b - .4, .4)), q = A('five') + .5, X = v => this.X(v), Y = v => this.Y(v); this.axes(S, k); const sweep = ease((t - A('age')) / 3.2), age = mix(3.4, 4.55, sweep), fin = t > A('age'); const drawn = on(t, q + 1.9, 1.3);
    if (!fin) this.line(S, slope(4.55), { k: drawn, a: k, color: RED }); else { if (sweep > .98) { const c = P.x, z = on(t, A('age') + 4.4, 1); c.save(); c.globalAlpha = .16 * z * k; c.fillStyle = RED; const x1 = 52, lo = slope(4.48), hi = slope(4.62); c.beginPath(); c.moveTo(X(X0), Y(Y0)); c.lineTo(X(x1), Y(Y0 + (x1 - X0) * lo)); c.lineTo(X(x1), Y(Y0 + (x1 - X0) * hi)); c.fill(); c.restore(); } this.line(S, slope(age), { a: k, color: RED, w: .34 }); }
    ROCKS.forEach(([n, x, y], i) => { const z = i === 0 ? 1 : on(t, q + i * .3, .3); P.dot(X(x), Y(y), 1.15, { a: z * k }); }); const nz = clamp((t - q - 1.2) / 1), na = k;
    P.note('Canyon Diablo, Henbury', [X(15), Y(4.5)], [X(X0) + .6, Y(Y0) + 1.6], { k: nz, a: na, size: 2.5 }); P.note('Forest City, Modoc', [X(26), Y(11.5)], [X(19.6) + .8, Y(15.6) + 1.4], { k: clamp((t - q - 1.5) / 1), a: na, size: 2.5 }); P.note('Nuevo Laredo', [X(43), Y(36.8)], [X(50.28) - 1.1, Y(34.86) - .7], { k: clamp((t - q - 1.8) / 1), a: na, size: 2.5 });
    const m = A('mud'), mz = on(t, m + 1.3, .5) * k, fall = 1 - ease((t - m - .8) / .9), my = Y(MUD[1]) - fall * 20; P.dot(X(MUD[0]), my, 1.5, { a: mz, color: BLUE }); P.ring(X(MUD[0]), Y(MUD[1]), 3, { k: on(t, m + 1.9, .8), a: k, color: BLUE, w: .26 }); P.note('ocean mud, from Earth', [X(W ? 16 : 20), Y(27)], [X(MUD[0]) - .6, Y(MUD[1]) - 2.9], { k: clamp((t - m - 2.4) / 1), a: k, color: BLUE, align: 'center', size: 3 });
    const x = f.x + (W ? 9 : 5), y = f.y + (W ? 34 : 11), z = on(t, A('age') - .1) * k; P.text(fin ? age.toFixed(2) : '', x, y, { size: W ? 13 : 9, color: RED, a: z }); P.text('billion years', x, y + (W ? 6.5 : 5), { size: 3.8, italic: true, a: z }); P.text('± 70 million', x, y + (W ? 12 : 9.6), { size: 3.4, italic: true, a: k * on(t, A('age') + 4.6) });
    const e = (1 - on(t, A('age') - .3, .4)) * k; P.text('Patterson, 1956', x, y, { size: W ? 5.2 : 5, a: e }); P.text('Five meteorites, one line', x, y + 5.4, { size: 3.2, italic: true, a: e * on(t, q + 1.6) });
  },
  now(t, S, a, b) {
    const { P } = S, W = P.wide, f = P.frame, A = S.at, k = on(t, a, .5) * (1 - on(t, b - .4, .4)); this.s.globe.material.uniforms.uReveal.value = 1; this.globe(S, W ? [f.x + f.w * .7, f.y + f.h * .5] : [f.x + f.w * .5, f.y + f.h * .68], W ? 33 : 21.5, 1.4 - t * .09 + 7, k);
    const x = f.x + (W ? 9 : 5), y = f.y + (W ? 32 : 11); P.text('1956', x, y, { size: 3.2, italic: true, a: k }); P.text('4.55 billion', x, y + (W ? 7 : 5.8), { size: W ? 6.6 : 5.4, color: PENCIL, a: k }); const z = on(t, A('now') + 1.7) * k; P.text('Today', x, y + (W ? 17 : 13), { size: 3.2, italic: true, a: z }); P.text('4.54 billion', x, y + (W ? 26 : 20), { size: W ? 9.4 : 7, color: RED, a: z }); P.text('uncertain by less than 1%', x, y + (W ? 31.6 : 24.4), { size: 3, italic: true, a: z });
  },
  try(S, v, a = 1) {
    const { P } = S, W = P.wide, f = P.frame; this.hide(); this.axes(S, a); const near = Math.abs(v - 4.55) < .075; this.line(S, slope(v), { color: RED, w: near ? .5 : .3, a }); for (const [, x, y] of ROCKS) P.dot(this.X(x), this.Y(y), 1.2, { a }); P.dot(this.X(MUD[0]), this.Y(MUD[1]), 1.2, { a, color: BLUE });
    const x = f.x + (W ? 9 : 5), y = f.y + (W ? 34 : 11), miss = Y0 + (50.28 - X0) * slope(v) - 34.86; P.text(v.toFixed(2), x, y, { size: W ? 13 : 9, color: RED, a }); P.text('billion years', x, y + (W ? 6.5 : 5), { size: 3.8, italic: true, a }); P.text(near ? 'All five rocks agree.' : miss < 0 ? 'Too young. The line runs under the rocks.' : 'Too old. The line runs over the rocks.', x, y + (W ? 13 : 10), { size: 3.4, a, width: W ? 44 : 50 });
  },
  play: { label: 'Turn the age', min: 3.4, max: 5.6, step: .01, value: 3.8, unit: v => `${(+v).toFixed(2)} billion years`, hint: 'Each age gives the line one tilt. Find the tilt that fits.' }
};
