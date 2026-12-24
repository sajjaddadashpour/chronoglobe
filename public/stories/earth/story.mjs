// A clock inside a meteorite. The chart is computed: Patterson's 1956 measurements, constants and equation.
import { T } from '../ink.mjs';
import { solids } from '../real.mjs';
import { INK, PENCIL, RED, BLUE, CREAM, GOLD, clamp, mix, ease, on, span, rand } from '../plate.mjs';
const L5 = .972, L8 = .1537, K = 137.8;                       // per billion years, and uranium-238 to 235 today, as used in 1956
export const ROCKS = [['Canyon Diablo', 9.46, 10.34], ['Henbury', 9.55, 10.38], ['Forest City', 19.27, 15.95], ['Modoc', 19.48, 15.76], ['Nuevo Laredo', 50.28, 34.86]];
const MUD = [19.0, 15.5], X0 = 9.46, Y0 = 10.34;
export const slope = age => (Math.exp(L5 * age) - 1) / (Math.exp(L8 * age) - 1) / K;
const lead = (mu, run, T0 = 4.55) => [X0 + mu * (Math.exp(L8 * T0) - Math.exp(L8 * (T0 - run))), Y0 + mu / K * (Math.exp(L5 * T0) - Math.exp(L5 * (T0 - run)))];
const MU = [0, 7, 15, 26, 40.3];

const norm = (...v) => { const l = Math.hypot(...v); return v.map(x => x / l); };
export default {
  id: 'earth', earth: 'a-clock-inside-a-meteorite', plate: 'Plate 1', title: 'A clock inside a meteorite', place: 'Earth, and rocks from space', when: 'About 4.55 billion years ago',
  async load(S) {
    const [day, night, mix_, sky, crater, iron] = await Promise.all([S.map('earth/day.jpg'), S.map('earth/night.jpg'), S.map('earth/relief.jpg'), S.picture('earth/arizona.jpg'), S.picture('earth/crater.jpg'), S.picture('earth/canyon-diablo.jpg')]); this.maps = { uDay: day, uNight: night, uMix: mix_ }; this.pics = { sky, crater, iron };
    // Two blocks of 200 atoms, 10 by 5 by 4. The order they decay in is fixed, so the count is exact at every moment.
    const s = this.s = { scene: new T.Scene() }; s.atoms = [[[1, .30, .07], .98485], [[.10, .42, 1], .155125]].map(([c, l], g) => { const o = solids(new T.SphereGeometry(.145, 24, 16), 200, 1), m = new T.Matrix4(), order = Array.from({ length: 200 }, (_, i) => i).sort((p, q) => Math.sin(p * 91.7 + g) - Math.sin(q * 91.7 + g)); o.when = []; order.forEach((i, j) => { m.makeTranslation((i % 10 - 4.5) * .5, (Math.floor(i / 10) % 5 - 2) * .5, (Math.floor(i / 50) - 1.5) * .5); o.setMatrixAt(i, m); o.tint.setXYZW(i, ...c, i / 200); o.when[i] = -Math.log(1 - (j + .5) / 200) / l; }); o.rate = l; s.scene.add(o); return o; });
  },
  draw(t, S) {
    const A = S.at, cut = [A('melt') - .35, A('sky') - .4, A('trick') - .4, A('same') - .4, A('iron') - .4, A('five') - .4, A('now') - .4, A('turn') - .4];
    if (t < cut[1]) this.old(t, S, 0, cut[1]); else if (t < cut[2]) this.sky(t, S, cut[1], cut[2]); else if (t < cut[3]) this.atoms(t, S, cut[2], cut[3]);
    else if (t < cut[4]) this.sim(t, S, cut[3], cut[4]); else if (t < cut[5]) this.iron(t, S, cut[4], cut[5]); else if (t < cut[6]) this.plot(t, S, cut[5], cut[6]); else if (t < cut[7]) this.now(t, S, cut[6], cut[7]);
    else { const q = t - cut[7]; this.try(S, 4.55 + .8 * Math.sin(clamp((q - .6) / 3.6) * Math.PI * 2) * (1 - clamp((q - .6) / 3.6) * .4), on(t, cut[7], .5)); }
  },
  old(t, S, a, b) { // one long shot: the Earth of today, then the same globe burning back to its molten youth
    const { P } = S, W = P.wide, f = P.frame, A = S.at, y = ease((t - A('melt') - .1) / 2.2), q = ease(t / b), z = mix(2.75, 2.05, q); if (t < .5) P.dim('left', 0);
    S.film('earth', { ...this.maps, uT: t, uEye: [0, z * .13, z], uFov: W ? .46 : .5, uShift: W ? [.62, -.02] : [0, -.12], uSun: norm(mix(.55, .95, q), .32, mix(-.25, .55, q)), uSpin: -.75 - t * .035, uYoung: y, uHits: t - A('melt') - 1.7 }, { reveal: on(t, 0, .01), expose: ease(t / 1.2) });
    const x = f.x + (W ? 9 : 5), yy = f.y + (W ? 32 : 12), k = span(t, .5, A('melt') + .4), n = on(t, A('melt') + 1); P.small('Story 1', x, yy, { a: k, color: GOLD, soft: 1 }); P.text('A clock inside a meteorite', x - .2, yy + (W ? 9 : 6.8), { size: W ? 8.8 : 6.4, width: W ? 62 : 50, lead: 1.06, a: k, color: CREAM, soft: 1 });
    P.text('Its first rocks', x, yy + (W ? 4 : 0), { size: W ? 8 : 6.4, color: CREAM, soft: 1, a: n }); P.text('are gone', x, yy + (W ? 12 : 6.8), { size: W ? 8 : 6.4, color: CREAM, soft: 1, a: on(t, A('melt') + 1.5) }); P.tag('The young Earth, imagined', n);
  },
  sky(t, S, a, b) { // a piece of space arrives over Arizona
    const { P } = S, W = P.wide, f = P.frame, q = t - a, fire = (q - .35) / 1.55; S.still(this.pics.sky, { t, reveal: on(t, a, .35), at: [W ? .5 : .66, .5], zoom: 1.06 + q * .018, move: [.004 * q, 0], mid: .1, fire, expose: 1, glow: .05, cut: .9 });
    const x = f.x + (W ? 9 : 5), y = f.y + (W ? 26 : 12), k = on(t, a + 1.5, .5); P.text('Clair Patterson', x, y, { size: W ? 8 : 6, a: k, color: CREAM, soft: 1 }); P.text('geochemist, 1956', x, y + (W ? 6.4 : 5), { size: W ? 3.8 : 3.4, italic: true, a: k, color: CREAM, soft: 1 }); P.tag('Arizona, about 50,000 years ago, imagined', on(t, a + .5));
  },
  atoms(t, S, a, b) { // inside the rock: two blocks of 200 atoms, decaying at their true rates
    const { P } = S, W = P.wide, f = P.frame, A = S.at, run = 4.55 * ease((t - (A('trick') + 4.2)) / (A('fast') + 3.4 - A('trick') - 4.2)), s = this.s, q = t - a, far = W ? 10.6 : 11.5;
    s.atoms.forEach((o, g) => { const z = on(t, a + .2 + g * .7, 1.1); o.position.set(W ? (g ? 3.05 : -3.05) : 0, W ? .25 : (g ? -2.75 : 3.6), 0); o.rotation.set(.22 + S.spin.pitch, -.5 + q * .055 + S.spin.yaw, 0); o.scale.setScalar(mix(.7, 1, z)); o.u.uFade.value = z; o.visible = z > .01; for (let i = 0; i < 200; i++) { const w = run - o.when[i]; o.glow.setX(i, w < 0 ? 1 : 1.9 * Math.exp(-w * 9)); } o.glow.needsUpdate = true; });
    S.film('room', { uT: t, uEye: [0, 0, far], uFov: W ? .36 : .42, uTone: [.010, .013, .022] }, { scene: s.scene, reveal: on(t, a, .4), glow: .05, cut: .55, vig: .7 });
    [['Uranium-235', 'the fast kind', 'lead-207', GOLD], ['Uranium-238', 'the slow kind', 'lead-206', '#9cc8ff']].forEach(([u, kind, pb, color], g) => {
      const left = Math.exp(-s.atoms[g].rate * run), z = on(t, a + .5 + g * .7, .8), c = S.spot(new T.Vector3(W ? (g ? 3.05 : -3.05) : 0, 0, 0))[0], py = g ? -2.75 : 3.6, at = y => S.spot(new T.Vector3(0, y, 0))[1], y0 = W ? f.y + 10 : at(py + 1.5) - 5.4, y1 = W ? f.y + f.h - 13 : at(py - 1.6) + (g ? 5 : 3.6), show = on(t, A('fast') - .4), al = { soft: 1, align: 'center' };
      P.text(u, c, y0, { size: W ? 5.2 : 4.4, a: z, color, ...al }); P.text(kind, c, y0 + (W ? 4.6 : 3.8), { size: W ? 3.4 : 3, italic: true, a: z, color: CREAM, ...al }); P.text(`${Math.round(left * 100)}% left`, c, y1, { size: W ? 7.4 : 5, a: z * on(t, A('trick') + 3.8), color, ...al }); P.text(`the rest is ${pb}`, c, y1 + (W ? 4.6 : 3.6), { size: W ? 3.2 : 2.8, italic: true, color: CREAM, a: show, ...al });
    });
    P.text(`${run.toFixed(1)} billion years`, W ? P.vw / 2 : f.x + f.w / 2, W ? f.y + 12 : f.y + 7.5, { size: W ? 4.4 : 3.4, italic: true, align: 'center', color: CREAM, a: on(t, A('trick') + 3.4), soft: 1 }); P.tag('A model, 200 atoms of each kind', on(t, a + .6));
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
  iron(t, S, a, b) { // the hole it left, then the thing itself
    const { P } = S, W = P.wide, f = P.frame, A = S.at, q = t - a, c = A('iron') + 2.7, r = t - c, x = f.x + (W ? 9 : 5), y = f.y + (W ? 14 : 9);
    if (r < .7) S.still(this.pics.crater, { t, reveal: on(t, a, .5), zoom: 1.02 + q * .035, at: [.5, W ? .66 : .62], move: [-.012 + .008 * q, .010 - .004 * q], mid: .5 });
    if (r > 0) S.still(this.pics.iron, { t, reveal: on(t, c, .7), zoom: W ? 1.04 + r * .02 : 1.02 + r * .03, at: [W ? .5 : .55 - r * .02, .5], move: [.014 - .007 * r, .004], mid: .5, vig: .8, gain: .95 });
    if (!W) P.dim('top', .55, .26); const u = on(t, a + .5) * (1 - on(t, c - .1, .4)), v = on(t, c + .5); P.text('Meteor Crater, Arizona', x, y, { size: W ? 6 : 4.8, color: CREAM, soft: 1, a: u }); P.text('an iron meteorite did this', x, y + 5, { size: 3.4, italic: true, color: CREAM, soft: 1, a: u }); P.tag('Photo: USGS, D. Roddy', u);
    P.text('Canyon Diablo', x, y, { size: W ? 6 : 4.8, color: CREAM, soft: 1, a: v }); P.text('almost no uranium inside', x, y + 5, { size: 3.4, italic: true, color: CREAM, soft: 1, a: on(t, A('iron') + 4) }); P.tag('Photo: Dave Pape, CC BY 2.0', v);
  },
  plot(t, S, a, b) {
    const { P } = S, W = P.wide, f = P.frame, A = S.at, k = on(t, a, .4) * (1 - on(t, b - .4, .4)), q = A('five') + .5, X = v => this.X(v), Y = v => this.Y(v); this.axes(S, k); const sweep = ease((t - A('age')) / 2), age = mix(3.4, 4.55, sweep), fin = t > A('age'); const drawn = on(t, q + 1.9, 1.3);
    if (!fin) this.line(S, slope(4.55), { k: drawn, a: k, color: RED }); else { if (sweep > .98) { const c = P.x, z = on(t, A('age') + 1.9, .6); c.save(); c.globalAlpha = .16 * z * k; c.fillStyle = RED; const x1 = 52, lo = slope(4.48), hi = slope(4.62); c.beginPath(); c.moveTo(X(X0), Y(Y0)); c.lineTo(X(x1), Y(Y0 + (x1 - X0) * lo)); c.lineTo(X(x1), Y(Y0 + (x1 - X0) * hi)); c.fill(); c.restore(); } this.line(S, slope(age), { a: k, color: RED, w: .34 }); }
    ROCKS.forEach(([n, x, y], i) => { const z = i === 0 ? 1 : on(t, q + i * .3, .3); P.dot(X(x), Y(y), 1.15, { a: z * k }); }); const nz = clamp((t - q - 1.2) / 1), na = k;
    P.note('Canyon Diablo, Henbury', [X(15), Y(4.5)], [X(X0) + .6, Y(Y0) + 1.6], { k: nz, a: na, size: 2.5 }); P.note('Forest City, Modoc', [X(26), Y(11.5)], [X(19.6) + .8, Y(15.6) + 1.4], { k: clamp((t - q - 1.5) / 1), a: na, size: 2.5 }); P.note('Nuevo Laredo', [X(43), Y(36.8)], [X(50.28) - 1.1, Y(34.86) - .7], { k: clamp((t - q - 1.8) / 1), a: na, size: 2.5 });
    const m = A('mud') + 2.3, mz = on(t, m + .9, .5) * k, fall = 1 - ease((t - m - .8) / .9), my = Y(MUD[1]) - fall * 20; P.dot(X(MUD[0]), my, 1.5, { a: mz, color: BLUE }); P.ring(X(MUD[0]), Y(MUD[1]), 3, { k: on(t, m + 1.9, .8), a: k, color: BLUE, w: .26 }); P.note('ocean mud, from Earth', [X(W ? 16 : 20), Y(27)], [X(MUD[0]) - .6, Y(MUD[1]) - 2.9], { k: clamp((t - m - 2.4) / 1), a: k, color: BLUE, align: 'center', size: 3 });
    const x = f.x + (W ? 9 : 5), y = f.y + (W ? 34 : 11), z = on(t, A('age') - .1) * k; P.text(fin ? age.toFixed(2) : '', x, y, { size: W ? 13 : 9, color: RED, a: z }); P.text('billion years', x, y + (W ? 6.5 : 5), { size: 3.8, italic: true, a: z }); P.text('± 70 million', x, y + (W ? 12 : 9.6), { size: 3.4, italic: true, a: k * on(t, A('age') + 4.6) });
    const d0 = A('mud') - .35, d1 = A('mud') + 2.75; if (t > d0 && t < d1 + .6) { const q = (t - d0) / 3.6, h = mix(3.4, 1.0, ease(q * 1.05)); S.film('deep', { uT: t, uEye: [0, h, 0], uLook: [.1 * q, h - .62, -1.35], uFov: .62, uDown: q }, { reveal: Math.min(on(t, d0, .5), 1 - on(t, d1, .6)), vig: .7 }); const w = span(t, d0 + .4, d1 + .3, .5, .4), X_ = f.x + (W ? 9 : 5), Y_ = f.y + (W ? 14 : 9); P.text('Mud from the ocean floor', X_, Y_, { size: W ? 6 : 4.6, color: CREAM, soft: 1, a: w }); P.tag('Imagined', w); }
    const s0 = A('age') + 2.5; if (t > s0) { const q = t - s0; S.film('disc', { uT: t * 1.6, uEye: [Math.sin(.3 + q * .05) * 4.6, 1.5 - q * .09, Math.cos(.3 + q * .05) * 4.6], uFov: W ? .52 : .62, uShift: W ? [.34, -.06] : [0, -.1] }, { reveal: on(t, s0, .9), fade: 1 }); const w = on(t, s0 + .3, .5), X_ = f.x + (W ? 9 : 5), Y_ = f.y + (W ? 26 : 13); P.text('4.55', X_, Y_, { size: W ? 17 : 12, color: GOLD, soft: 1, a: w }); P.text('billion years ago', X_, Y_ + (W ? 8 : 6), { size: W ? 5.4 : 4.2, color: CREAM, soft: 1, a: w }); P.text('give or take 70 million', X_, Y_ + (W ? 14 : 10.8), { size: W ? 3.8 : 3.2, italic: true, color: CREAM, soft: 1, a: on(t, A('age') + 4.4) }); P.tag('The young Solar System, imagined', w); }
    const e = (1 - on(t, A('age') - .3, .4)) * (1 - (P.lit > .5 ? 1 : 0)) * k; P.text('Patterson, 1956', x, y, { size: W ? 5.2 : 5, a: e }); P.text('Five meteorites, one line', x, y + 5.4, { size: 3.2, italic: true, a: e * on(t, q + 1.6) });
  },
  now(t, S, a, b) { // sunrise from orbit
    const { P } = S, W = P.wide, f = P.frame, A = S.at, q = (t - a) / (b - a), e = 1.36; S.film('earth', { ...this.maps, uT: t, uEye: [0, .92, e - .28], uLook: [0, .98, -.6], uFov: W ? .5 : .56, uShift: W ? [.1, 0] : [0, -.1], uSun: norm(.42, mix(.20, .40, ease(q * 1.1)), -.95), uSpin: -2.0 - q * .10, uYoung: 0, uHits: 0 }, { reveal: on(t, a, .6), fade: 1 - on(t, b - .4, .4), expose: 1.15 });
    const o = 1 - on(t, b - .4, .4), x = f.x + (W ? 9 : 5), y = f.y + (W ? 12 : 9), z = on(t, A('now') + 1.7) * o, c = { color: CREAM, soft: 1 }; P.text('1956', x, y, { size: 3.4, italic: true, a: on(t, a + .3) * o, ...c }); P.text('4.55 billion', x, y + (W ? 6.6 : 5.6), { size: W ? 6 : 5, a: on(t, a + .3) * o, ...c }); P.text('Today', x, y + (W ? 15 : 12.6), { size: 3.4, italic: true, a: z, ...c }); P.text('4.54 billion', x, y + (W ? 25 : 20.4), { size: W ? 11 : 8, a: z, ...c, color: GOLD }); P.text('uncertain by less than 1%', x, y + (W ? 30.6 : 24.6), { size: 3.2, italic: true, a: z, ...c });
  },
  try(S, v, a = 1) {
    const { P } = S, W = P.wide, f = P.frame; this.axes(S, a); const near = Math.abs(v - 4.55) < .075; this.line(S, slope(v), { color: RED, w: near ? .5 : .3, a }); for (const [, x, y] of ROCKS) P.dot(this.X(x), this.Y(y), 1.2, { a }); P.dot(this.X(MUD[0]), this.Y(MUD[1]), 1.2, { a, color: BLUE });
    const x = f.x + (W ? 9 : 5), y = f.y + (W ? 34 : 11), miss = Y0 + (50.28 - X0) * slope(v) - 34.86; P.text(v.toFixed(2), x, y, { size: W ? 13 : 9, color: RED, a }); P.text('billion years', x, y + (W ? 6.5 : 5), { size: 3.8, italic: true, a }); P.text(near ? 'All five rocks agree.' : miss < 0 ? 'Too young. The line runs under the rocks.' : 'Too old. The line runs over the rocks.', x, y + (W ? 13 : 10), { size: 3.4, a, width: W ? 44 : 50 });
  },
  play: { label: 'Turn the age', min: 3.4, max: 5.6, step: .01, value: 3.8, unit: v => `${(+v).toFixed(2)} billion years`, hint: 'Each age gives the line one tilt. Find the tilt that fits.' }
};
