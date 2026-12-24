// How Lucy walked. Film shots for her world, ink on paper for the explaining. Bones are a modern human set, rescaled to Lucy's proportions; ink marks the parts that were found.
import { T, mesh } from '../ink.mjs';
import { INK, PENCIL, RED, BLUE, CREAM, GOLD, clamp, mix, ease, on, span, go } from '../plate.mjs';

// Simplified from the finds: a bone is inked whole where a substantial part of it was recovered.
const FOUND = ['jaw', 'ulna_r', 'humerus_r', 'humerus_l', 'ulna_l', 'sacrum', 'hip_l', 'femur_l', 'tibia_r', 'lumbar3', 'thoracic6', 'thoracic7', 'thoracic8', 'thoracic10', 'thoracic11'];
const PARENT = { chest: 'pelvis', head: 'chest', arm_r: 'chest', arm_l: 'chest', fore_r: 'arm_r', fore_l: 'arm_l', thigh_r: 'pelvis', thigh_l: 'pelvis', shank_r: 'thigh_r', shank_l: 'thigh_l', foot_r: 'shank_r', foot_l: 'shank_l' };
const SHAPE = {
  human: {},
  lucy: { pelvis: [.93, .66, .7], chest: [.72, .6, .72], head: [.8, .8, .8], arm: [.78, .76, .78], fore: [.76, .77, .76], thigh: [.72, .65, .72], shank: [.7, .61, .7], foot: [.72, .72, .7] },
  chimp: { pelvis: [.8, 1, .75], thigh: [.76, .68, .76], shank: [.72, .6, .72], foot: [.8, .75, .78] } };
const NATURAL = 6; // lean, in degrees, of the thigh-bone shaft in the original set

function geometry(d, buf, p, kind) {
  const q = new Uint16Array(buf, p.off, p.nv * 3), f = new Uint16Array(buf, p.off + p.nv * 6, p.nf * 3), v = new Float32Array(p.nv * 3);
  for (let i = 0; i < p.nv * 3; i++) { const a = i % 3; v[i] = p.lo[a] + q[i] / 65535 * (p.hi[a] - p.lo[a]); }
  for (let i = 0; i < v.length; i += 3) {
    let x = v[i], y = v[i + 1], z = v[i + 2];
    if (kind === 'lucy' && /^hip/.test(p.name) && y > 0) x += Math.sign(x) * y * .5 * clamp((Math.abs(x) - .045) / .07);                       // flared blades
    if (kind === 'chimp' && /^hip/.test(p.name) && y > 0) { y *= 1.45; x *= 1 - y * .9; }                  // tall, narrow blades
    if (kind === 'chimp' && p.name === 'sacrum') { x *= .7; y *= 1.1; }
    if (kind === 'lucy' && p.name === 'skull') { const top = clamp((y - .13) / .08), front = clamp((z - .1) / .07); y -= top * (y - .13) * .42; x *= 1 - top * .16; z += front * (1 - top) * .035; if (z < .05) z += (.05 - z) * .25; }
    if (kind === 'lucy' && p.name === 'jaw') z += clamp((z - .06) / .08) * .03;
    v[i] = x; v[i + 1] = y; v[i + 2] = z;
  }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(v, 3)); g.setIndex(new T.BufferAttribute(f, 1)); g.computeVertexNormals(); return g;
}
class Figure {
  constructor(S, d, buf, kind, only) {
    this.root = new T.Group(); this.j = {}; this.m = {}; this.kind = kind; this.shape = SHAPE[kind]; const pv = d.pivots;
    const sc = n => this.shape[n.replace(/_[rl]$/, '')] ?? [1, 1, 1];
    for (const n of ['pelvis', ...Object.keys(PARENT)]) { const g = this.j[n] = new T.Group(), par = PARENT[n]; if (par) { const s = sc(par), a = pv[n], b = pv[par]; g.position.set((a[0] - b[0]) * s[0], (a[1] - b[1]) * s[1], (a[2] - b[2]) * s[2]); this.j[par].add(g); } else this.root.add(g); g.base = g.position.clone(); }
    for (const p of d.parts) { if (only && !only(p.name)) continue; const mt = S.ink.mat({ tone: .04, ink: 1, shade: .9, space: /hand|foot|ribs|thor|lumb|neck/.test(p.name) ? .8 : 1 }), o = mesh(geometry(d, buf, p, kind), mt, p.name === 'skull' || p.name === 'jaw' ? [0, 1, .15] : p.axis); o.scale.set(...sc(p.group)); this.j[p.group].add(o); this.m[p.name] = o; o.u = mt.uniforms; }
    this.neutral();
  }
  each(fn) { for (const n in this.m) fn(n, this.m[n].u, this.m[n]); }
  neutral() { for (const n in this.j) { this.j[n].rotation.set(0, 0, 0); this.j[n].position.copy(this.j[n].base); } }
  lean(deg) { const a = (deg - NATURAL) * Math.PI / 180; this.j.thigh_r.rotation.z = a; this.j.shank_r.rotation.z = -a; this.j.thigh_l.rotation.z = -a; this.j.shank_l.rotation.z = a; return this; }
  // Side-on walking: a plain cycle, kept simple on purpose. Lucy's exact gait is not known.
  walk(ph, k = 1) {
    for (const [s, o] of [['r', 0], ['l', Math.PI]]) { const a = ph + o, hip = .40 * Math.sin(a), knee = .10 + .75 * Math.pow(clamp(Math.sin(a - .95 + Math.PI / 2 - .55) * .5 + .5), 3) ; this.j['thigh_' + s].rotation.x = -hip * k - .06; this.j['shank_' + s].rotation.x = knee * k; this.j['foot_' + s].rotation.x = (hip * .45 - knee * .55 + .08) * k; this.j['arm_' + s].rotation.x = hip * .75 * k + .05; this.j['fore_' + s].rotation.x = -.35 * k - .1; }
    this.j.chest.rotation.x = .05; this.ground(); return this;
  }
  ground() { this.root.position.y = 0; this.root.updateMatrixWorld(true); let y = 1e9; const v = new T.Vector3(); for (const s of 'rl') for (const z of [-.03, .17]) { v.set(0, -.062 * (this.shape.foot?.[1] ?? 1), z * (this.shape.foot?.[2] ?? 1)); this.j['foot_' + s].localToWorld(v); y = Math.min(y, v.y); } this.root.position.y = -y; this.root.updateMatrixWorld(true); }
  at(n, x = 0, y = 0, z = 0) { return this.j[n].localToWorld(new T.Vector3(x, y, z)); }
}
export default {
  id: 'lucy', earth: 'lucys-two-ways-of-moving', plate: 'Plate 17', title: 'How Lucy walked', place: 'Hadar, Ethiopia', when: 'About 3.2 million years ago',
  async load(S) {
    const d = await S.json('lucy/bones.json'), buf = await S.bytes('lucy/bones.bin'), legs = n => /hip|sacrum|femur|patella|tibia|fibula|foot/.test(n);
    const s = this.s = { scene: new T.Scene() }; s.lucy = new Figure(S, d, buf, 'lucy'); s.trio = ['chimp', 'human', 'lucy'].map(k => new Figure(S, d, buf, k, legs));
    const [bone, found, dawn, sunset, face, hand, valley, pelvis, camp, prints] = await Promise.all(['bone', 'found', 'dawn', 'sunset', 'face', 'hand', 'valley', 'pelvis', 'camp', 'prints'].map(n => S.picture(`lucy/${n}.jpg`))); this.pics = { bone, found, dawn, sunset, face, hand, valley, pelvis, camp, prints }; this.pics.foundWide = await S.picture('lucy/found.jpg', true, true); this.pics.afar = await S.picture('lucy/afar.jpg', false); this.walker = (await S.picture('lucy/walker.jpg', false))?.pic;
    s.scene.add(s.lucy.root, ...s.trio.map(f => f.root));
  },
  hide() { const s = this.s; for (const o of [s.lucy, ...s.trio]) { o.root.visible = false; o.root.position.set(0, 0, 0); o.root.rotation.set(0, 0, 0); o.each((n, u, m) => { m.visible = true; u.uFade.value = 1; u.uReveal.value = 1; u.uInk.value = FOUND.includes(n) ? 1 : 0; u.uColor.value.setStyle(INK, T.LinearSRGBColorSpace); }); } },
  draw(t, S) {
    const { P } = S, s = this.s, A = S.at, f = P.frame, W = P.wide, cx = f.x + f.w / 2; this.hide();
    const cut = [A('pencil') - .4, A('ask') - .4, A('chimp') - .4, A('pelvis') - .4, A('prints') - .5, A('climb') - .4, A('turn') - .4], sum = A('between') - 1.8, tread = A('arm') - .4;
    const shot = (name, end, film) => [end, (t, a, b) => this[name](t, S, a, b), film], last = t => this.try(S, mix(2, 12, ease((t - cut[6] - .8) / 3)), on(t, cut[6], .5));
    S.run(t, [shot('first', cut[0], true), shot('whole', cut[1]), [cut[2], (t, a, b) => this.stroll(t, S, a, b, 0), true], shot('three', cut[3]), shot('hips', cut[4], true), shot('tracks', tread, true), shot('hand', sum, true), shot('arms', cut[5]), shot('both', cut[6], true), [1e9, last]]);
  },
  say(S, big, small, k, o = {}) { const { P } = S, W = P.wide, f = P.frame; if (!W && (o.y ?? 9) < 20) P.dim('top', k * .5, .26); const x = f.x + (W ? 9 : 5), y = f.y + (o.y ?? (W ? 14 : 9)), s = o.size ?? (W ? 6.4 : 5); P.text(big, x, y, { size: s, italic: o.italic, color: o.color ?? CREAM, soft: 1, a: k }); if (small) P.text(small, x, y + (W ? 5.6 : 4.8), { size: W ? 3.6 : 3.2, italic: true, color: CREAM, soft: 1, a: o.k2 ?? k }); },
  first(t, S, b) { // the bone, the place, the find, the world she lived in
    const { P } = S, W = P.wide, f = P.frame, A = S.at, p = this.pics, c1 = A('found') - .35, c2 = A('walk') + 4.7, c3 = A('name') - .5, c5 = A('forty') - .4, c4 = A('lived') - .45, x = f.x + (W ? 9 : 5), y = f.y + (W ? 26 : 11);
    if (t < c1 + 1) { const q = go(t, 0, c1 + 1, 4); S.still(p.bone, { t, zoom: 1.28 - q * .02, at: [W ? .5 - q * .006 : .61, .52], move: [-.03 + q * .014, .012 - q * .005], mid: .45, gain: ease(t / 2), vig: .6 }); const k = span(t, .8, c1 + .1, 1); P.small('Story 17', x, y, { a: k, color: GOLD, soft: 1 }); P.text('How Lucy walked', x - .2, y + (W ? 9 : 7), { size: W ? 9.4 : 6.6, a: span(t, 1.1, c1 + .1, 1), color: CREAM, soft: 1 }); P.tag('A model, not the fossil itself', k); }
    if (t > c1 && t < c2 + 1) { const q = go(t, c1, c2 + 1, 4); S.still(p.afar, { t, reveal: on(t, c1, .9), zoom: 1.05 + q * .10, at: W ? [.42, .52] : [.45, .62], vig: .5 }); this.say(S, 'Hadar, Ethiopia', 'the Afar region, from orbit', on(t, c1 + .7) * (1 - on(t, c2, .4))); P.tag('Photo: NASA', on(t, c1 + .4)); }
    if (t > c2 && t < c3 + 1) { const q = go(t, c2, c3 + 1, 4.4); S.still(p.bone, { t, reveal: on(t, c2, .9), zoom: 1.02 + q * .05, at: [W ? .5 : .61, .5], move: [.024 - q * .011, -.008 + q * .004], mid: .45, vig: .5 }); this.say(S, 'November 24, 1974', null, on(t, c2 + .8) * (1 - on(t, c3, .4))); P.tag('A model, not the fossil itself', on(t, c2 + .4)); }
    if (t > c3 && t < c5 + 1) { const q = go(t, c3, c5 + 1, 1), k = span(t, A('name') + 4.6, c5 + .2); S.still(p.camp, { t, reveal: on(t, c3, .9), zoom: 1.04 + q * .12, at: W ? [.52, mix(.52, .60, q)] : [.40, .5], move: [-.010 + q * .020, 0], mid: .4, vig: .5, gain: 1.15 }); P.text('“Lucy”', x, f.y + (W ? 20 : 14), { size: W ? 13 : 9, italic: true, color: CREAM, soft: 1, a: k }); P.tag('The camp at night, imagined', on(t, c3 + .6)); }
    if (t > c5 && t < c4 + 1) { const q = go(t, c5, c4 + 1, 1), X = f.x + f.w - (W ? 9 : 4), al = { align: 'right', soft: 1 }, n = A('dink'); S.still(W ? p.foundWide : p.found, { t, reveal: on(t, c5, .9), zoom: mix(1.42, 1.06, ease(q * 1.2)), at: W ? [mix(.33, .5, ease(q * 1.2)), .5] : [.5, mix(.33, .5, ease(q * 1.2))], move: [.02 - q * .04, .01], mid: .6, vig: .8, gain: 1.15 }); P.text('about 40%', X, f.y + (W ? 16 : 12), { size: W ? 9 : 6, color: GOLD, a: on(t, A('forty') + 3), ...al }); P.text('of one skeleton', X, f.y + (W ? 21.6 : 16.6), { size: W ? 3.6 : 3.2, italic: true, color: CREAM, a: on(t, A('forty') + 3.4), ...al }); P.text('Dinknesh', X, f.y + f.h * (W ? .80 : .86), { size: W ? 10 : 7, italic: true, color: CREAM, a: on(t, n + 1.9), ...al }); P.text('“you are marvelous”', X, f.y + f.h * (W ? .80 : .86) + (W ? 6 : 5), { size: W ? 4 : 3.4, italic: true, color: GOLD, a: on(t, n + 3.2), ...al }); P.tag('Modern bones, reshaped to stand in for hers', on(t, c5 + .5)); }
    if (t > c4) { const q = go(t, c4, b, 4); S.still(p.dawn, { t, reveal: Math.min(on(t, c4, .9), 1 - on(t, b - .35, .35)), zoom: 1.10 - q * .02, at: W ? [.53, .5] : [.76, .5], move: [-.018 + q * .010, 0], mid: .35, dust: .8, sway: 1, vig: .5 }); const e = 1 - on(t, b - .4, .4), Y = W ? 24 : 38; this.say(S, '3.2 million', 'years ago', on(t, A('lived') + .8) * e, { size: W ? 13 : 9, y: Y, color: GOLD }); P.text('about 1 meter tall', x, f.y + Y + (W ? 14 : 12), { size: W ? 4.6 : 3.8, color: CREAM, soft: 1, a: on(t, A('tall') + .8) * e }); P.tag('Imagined', on(t, c4 + .4)); }
  },
  whole(t, S, a, b) { // ink for what was found, pencil for the rest
    const { P } = S, L = this.s.lucy, W = P.wide, f = P.frame, A = S.at, k = on(t, a - .2, .3), out = 1 - on(t, b - .3, .4), pen = A('rest') + .3; L.root.visible = true;
    let i = 0; L.each((n, u) => { const fnd = FOUND.includes(n); u.uFade.value = fnd ? 1 : on(t, pen + (i++ % 11) * .06, .7) * .95; u.uReveal.value = fnd ? clamp((t - a + .1 - FOUND.indexOf(n) * .04) / .8) : 1; }); L.walk(0, 0); L.lean(NATURAL + 2);
    S.place({ target: [-.025 * .7, .54, 0], at: W ? [f.x + f.w * .64, f.y + f.h * .515] : [f.x + f.w * .5, f.y + f.h * .54], scale: W ? 66 : 60, yaw: -.28 + go(t, a, b, .55), pitch: .03, size: 1 }); S.show(this.s.scene, k * out); this.floor(S, W ? f.x + f.w * .46 : f.x + 9, W ? f.x + f.w * .82 : f.x + f.w - 9, k * out);
    const x = f.x + (W ? 9 : 5), y = f.y + (W ? 34 : 9.5), n = (s, u, w, c) => P.text(s, W ? x : x + (c === INK ? 0 : 27), W ? y + (c === INK ? 0 : 13) : y, { size: W ? 6 : 4, color: c, a: span(t, u, b) }); n('Ink: found', a + .4, 0, INK); n('Pencil: filled in', pen, 0, PENCIL);
  },
  // Her silhouette walking through the sunset. The steps repeat every 72 frames of the shot they came from.
  stroll(t, S, a, b, from, look = {}) {
    const { P } = S, W = P.wide, q = t - a, p = this.pics.sunset, px = 1440, py = 612, x = 330 + from + q * 24 * 3.73, mid = (x + 61) / px; S.still(p, { t, reveal: on(t, a, .7), fade: 1 - on(t, b - .35, .35), zoom: W ? 1.16 : 1.1, at: W ? [mix(.40, .58, q / 8), .5] : [mid + .03, .5], move: [-.006 + q * .0015, 0], mid: 0, dust: .9, sway: 0, vig: .12, tint: [1.03, .975, .97], sprite: this.walker, spot: [(x + 61 - 92) / px, 188 / py, 184 / px, 280 / py], cell: [6, 6], frame: Math.floor(((q * 24) % 72) / 2), ...look });
    P.tag('Imagined', on(t, a + .4));
  },
  floor(S, x0, x1, a = 1, y) { const { P } = S; const g = y ?? S.xy(new T.Vector3(0, 0, 0))[1] + .2; P.pen([[x0, g], [x1, g]], { w: .16, a: a * .8 }); return g; },
  three(t, S, a, b) {
    const { P } = S, W = P.wide, f = P.frame, A = S.at, s = this.s, out = 1 - on(t, b - .4, .4); const q = [A('chimp') + .1, A('human') - .2, A('hers') - .2], deg = [2, 9.5, 12], name = ['Chimpanzee', 'You', 'Lucy'], num = ['about 1 to 4°', '8 to 11°', '12°'];
    const hot = i => (t > q[i] && (i === 2 || t < q[i + 1])) ? 1 : 0;
    for (let i = 0; i < 3; i++) {
      const F = s.trio[i], k = on(t, q[i], .7) * out; if (k < .01) continue; const sw = i === 0 ? Math.sin((t - A('sway') - 1.2) * 2.3) * on(t, A('sway') + 1.2, .8) * (1 - on(t, q[1] + .4, .6)) : i === 1 ? Math.sin((t - q[1] - 3) * 2.3) * on(t, q[1] + 3, .6) * (1 - on(t, q[2], .5)) : Math.sin((t - q[2] - 2.6) * 2.3) * on(t, q[2] + 2.6, .5);
      this.pair(S, F, i || 1 - ease((t - q[1] + .5) / .9), 3, deg[i], k, sw, { name: name[i], num: num[i], mark: on(t, q[i] + 1.0, .8) * out, foot: on(t, q[i] + (i ? 1.6 : 3.6), .7) * out });
    }
    P.small('Seen from the front', f.x + (W ? 6 : 4), f.y + (W ? 7 : 6), { a: on(t, a, .5) * out });
  },
  pair(S, F, i, n, deg, k, sway, o = {}) {
    const { P } = S, W = P.wide, f = P.frame, slot = W ? 44 : 17.4, cx = f.x + f.w / 2 + (i - (n - 1) / 2) * slot, tall = { human: 1.0, chimp: .78, lucy: .66 }[F.kind], sc = (o.high ?? (W ? 55 : 28.5)) / tall, base = f.y + f.h * (o.base ?? (W ? .83 : .72));
    for (const g of [...this.s.trio, this.s.lucy]) g.root.visible = false; F.root.visible = true; F.neutral(); F.root.position.set(0, 0, 0); F.root.rotation.set(0, 0, 0); F.lean(deg); const up = Math.abs(sway), side = sway > 0 ? 'l' : 'r', other = sway > 0 ? 'r' : 'l';
    F.j['thigh_' + other].rotation.x = -.55 * up; F.j['shank_' + other].rotation.x = 1.0 * up; F.root.updateMatrixWorld(true); const foot = F.at('foot_' + side), mid = F.at('pelvis'), dx = (foot.x - mid.x) * up * .85, high = foot.y - .06 * (F.shape.foot?.[1] ?? 1);
    F.root.position.set(0, -high, 0);
    // tip the whole body over the standing foot
    const g = this.s.scene; F.root.position.x = 0; F.root.updateMatrixWorld(true); const pv = F.at('foot_' + side); F.root.position.sub(pv); const ang = Math.asin(clamp(dx / Math.max(.2, mid.y - foot.y), -.6, .6)), c = Math.cos(ang), sn = Math.sin(ang), px = F.root.position.x, py = F.root.position.y; F.root.rotation.z = -ang; F.root.position.x = px * c + py * sn + pv.x; F.root.position.y = -px * sn + py * c + pv.y; F.root.updateMatrixWorld(true);
    F.each((q, u) => { u.uFade.value = k; u.uInk.value = F.kind === 'lucy' ? (FOUND.includes(q) ? 1 : 0) : F.kind === 'human' ? .75 : .35; if (/femur/.test(q)) { u.uColor.value.setStyle(RED, T.LinearSRGBColorSpace); u.uInk.value = Math.max(u.uInk.value, (o.mark ?? 0)); } });
    S.place({ target: [-.025, 0, -.15], at: [cx, base], scale: sc, yaw: 0, pitch: 0, size: 1 }); S.show(g, 1);
    this.floor(S, cx - slot * .42, cx + slot * .42, k, base);
    const m = o.mark ?? 0, x = 'l', h = S.xy(F.at('thigh_' + x)), kn = S.xy(F.at('shank_' + x)), lx = kn[0], ly = kn[1]; if (m > 0) { const L = (ly - h[1]) * 1.02, r = deg * Math.PI / 180; P.pen([[lx, ly], [lx, ly - L]], { w: .13, k: m, a: k * (1 - up * .8), dash: [.7, .6] }); P.pen([[lx, ly], [lx + Math.tan(r) * L, ly - L]], { w: .32, k: m, a: k * (1 - up * .8), color: RED }); }
    const a = S.xy(F.at('foot_r')), b = S.xy(F.at('foot_l')), z = o.foot ?? 0; if (z > 0 && up < .98) { const yy = base + 2.6; P.pen([[a[0], yy], [b[0], yy]], { w: .3, color: RED, k: z, a: k * (1 - up) }); for (const e of [a, b]) P.pen([[e[0], yy - .8], [e[0], yy + .8]], { w: .25, color: RED, a: z * k * (1 - up) }); }
    if (up > .05) { const p = S.xy(F.at('pelvis', 0, .1, 0)); P.pen([[p[0], p[1] - 5], [p[0], base]], { w: .18, color: BLUE, a: up * k, dash: [.9, .6] }); }
    const ny = base + (W ? 7.8 : 7.6); P.text(o.name ?? '', cx, ny, { size: W ? 4 : 3.3, align: 'center', a: k }); P.text(o.num ?? '', cx, ny + (W ? 4.6 : 4), { size: W ? 3.3 : 2.7, italic: true, align: 'center', color: RED, a: k * m });
  },
  hips(t, S, a, b) {
    const { P } = S, W = P.wide, A = S.at, q = go(t, a, b, 5.4), k = 1 - on(t, b - .4, .4); S.still(this.pics.pelvis, { t, reveal: on(t, a, .9), zoom: 1.02 + q * .014, at: W ? [.5, .41] : [.62, .5], move: [-.026 + q * .010, .006 - q * .002], mid: .55, vig: .8, gain: 1.1 }); this.say(S, 'Short and broad', 'a shape that helps hold a body upright', k * on(t, A('pelvis') + 2), { y: W ? 60 : 9, k2: k * on(t, A('pelvis') + 3.4) }); P.tag('Modern bones, reshaped to stand in for hers', on(t, a + .5));
  },
  tracks(t, S, a, b) { // the footprints, the ash that kept them, and the footprints again, closer
    const { P } = S, W = P.wide, A = S.at, p = this.pics.prints, c1 = A('ash') - .5, c2 = A('still') - .6, out = 1 - on(t, b - .4, .4);
    if (t < c1 + 1) { const q = go(t, a, c1 + 1, 1); S.still(p, { t, reveal: on(t, a, .9), zoom: 1.24 - q * .10, at: W ? [.5, mix(.66, .56, q)] : [.5, .5], move: [-.010 + q * .02, .004], mid: .5, vig: .7 }); P.tag('Imagined, after the Laetoli trail', on(t, a + .6)); }
    if (t > c1 && t < c2 + 1) { this.stroll(t, S, c1, c2 + 3, 20, { tint: [.62, .66, .74], gain: .95, dust: 3.4 }); this.say(S, 'Wet volcanic ash', 'Laetoli, Tanzania', span(t, c1 + 1, c2)); }
    if (t > c2) { const q = go(t, c2, b, 1); S.still(p, { t, reveal: on(t, c2, .9), zoom: (W ? 1.9 : 1.35) - q * (W ? .45 : .22), at: W ? [mix(.36, .46, q), mix(.80, .66, q)] : [mix(.38, .46, q), .5], move: [.012 - q * .024, 0], mid: .5, vig: .7 }); this.say(S, '3.6 million years', 'and still there', on(t, c2 + 1.2) * out, { color: GOLD }); P.tag('Imagined, after the Laetoli trail', on(t, c2 + .6)); }
  },
  hand(t, S, a, b, at = null) { const { P } = S, W = P.wide, q = go(t, a, b, 3); S.still(this.pics.hand, { t, reveal: Math.min(on(t, a, .8), at ? 1 : 1 - on(t, b - .4, .4)), zoom: (at ? 1.22 : 1.05) + q * .03, at: at ?? (W ? [.52, .5] : [.72, .5]), move: [.014 - q * .009, .004], mid: .5, dust: .8, vig: .5 }); if (!at) this.say(S, 'Strong arms', null, on(t, a + 1.4) * (1 - on(t, b - .4, .4))); P.tag('Imagined', on(t, a + .4)); },
  arms(t, S, a, b) {
    const { P } = S, L = this.s.lucy, W = P.wide, f = P.frame, k = on(t, a - .3, .3) * (1 - on(t, b - .4, .4)), hot = 1; L.neutral(); L.lean(12); L.j.arm_l.rotation.z = .16; L.j.arm_r.rotation.z = -.16; L.ground(); L.root.visible = true; L.each((n, u) => { if (/humerus|ulna|radius|hand/.test(n)) { u.uColor.value.setStyle(hot > .5 ? RED : INK, T.LinearSRGBColorSpace); } else { u.uFade.value = 1 - .45 * hot; } });
    S.place({ target: [-.02, .62, 0], at: W ? [f.x + f.w * .27, f.y + f.h * .455] : [f.x + f.w * .5, f.y + f.h * .34], scale: W ? 66 : Math.min(50, f.h * .52), yaw: -.2 + go(t, a, b, .35), pitch: .03, size: 1 }); S.show(this.s.scene, k);
    const q = a + .5, x0 = W ? f.x + f.w * .52 : f.x + 8, x1 = W ? f.x + f.w - 12 : f.x + f.w - 8, y = W ? f.y + f.h * .52 : f.y + f.h * .84, z = on(t, q, .9) * k; P.text('Arm strength next to leg strength', (x0 + x1) / 2, y - (W ? 14 : 11), { size: W ? 3.8 : 3, italic: true, align: 'center', a: z });
    P.pen([[x0, y], [x1, y]], { w: .22, k: on(t, q, .9), a: k }); const at = [.86, .2, .29]; [['modern people', at[0], INK], ['chimpanzees', .12, INK], ['Lucy', .36, RED]].forEach(([n, u, c], i) => { const o = on(t, q + .3 + i * .5, .5) * k, x = mix(x0, x1, u), up = n === 'Lucy'; P.dot(x, y, up ? 1.25 : .9, { a: o, color: c }); P.text(n, x, y + (up ? -3 : 5), { size: up ? 4.4 : 3, italic: !up, align: 'center', color: c, a: o }); });
    P.text('stronger arms', x0, y + 10, { size: 2.5, italic: true, a: z * .8 }); P.text('stronger legs', x1, y + 10, { size: 2.5, italic: true, align: 'right', a: z * .8 });
  },
  both(t, S, a, b) { // up in the tree, on the ground, and the question that is left
    const { P } = S, W = P.wide, A = S.at, p = this.pics, c1 = A('both') - .4, c2 = A('both') + 2.9, c3 = A('often') - .5, c4 = A('first') - .5, low = { size: W ? 5.4 : 3.8, y: W ? 68 : 9 };
    if (t < c1 + 1) { const q = go(t, a, c1 + 1, 3); S.still(p.valley, { t, reveal: on(t, a, .9), zoom: 1.06 + q * .02, at: W ? [.46, .5] : [.29, .5], move: [.024 - q * .013, 0], mid: .3, dust: .6, vig: .5 }); P.tag('Imagined', on(t, a + .4)); }
    if (t > c1 && t < c2 + 1) this.stroll(t, S, c1, c2 + 3, 60);
    if (t > c2 && t < c3 + 1) this.hand(t, S, c2, c3 + 1, W ? [.46, .42] : [.66, .45]);
    if (t > c3 && t < c4 + 1) { const q = go(t, c3, c4 + 1, 5); S.still(p.face, { t, reveal: on(t, c3, .9), zoom: 1.04 + q * .03, at: W ? [.56, .42] : [.57, .5], move: [-.016 + q * .007, .003], mid: .5, dust: .5, vig: .6 }); this.say(S, 'On the ground, and in the trees', 'how often is still being worked out', span(t, c3 + .8, A('brain') - .2), low); this.say(S, 'A small brain', 'about the size of a chimpanzee’s', span(t, A('brain') + .7, c4 + .1), low); P.tag('Artist’s reconstruction', on(t, c3 + .4)); }
    if (t > c4) { const q = go(t, c4, b, 4), k = 1 - on(t, b - .5, .5); S.still(p.dawn, { t, reveal: Math.min(on(t, c4, .9), k), zoom: 1.22 - q * .03, at: W ? [.60, .5] : [.80, .5], move: [.016 - q * .009, 0], mid: .35, dust: .8, sway: 1, vig: .5 }); this.say(S, 'Walking came first', 'big brains came much later', on(t, c4 + .9) * k, { size: W ? 8.6 : 5.6, y: W ? 26 : 40, color: GOLD, k2: on(t, A('first') + 2) * k }); P.tag('Imagined', on(t, c4 + .4)); }
  },
  try(S, v, a = 1) {
    const { P } = S, W = P.wide, f = P.frame, F = this.s.trio[2], near = v < 5 ? 'like a chimpanzee' : v < 8 ? 'in between' : v < 11.2 ? 'like yours' : 'Lucy, 12°'; this.hide(); const sw = S.playing ? Math.sin(S.clock * 2.7) * .92 : Math.sin(S.clock * 2.7) * .0;
    this.pair(S, F, 0, 1, v, a, sw, { name: '', num: '', mark: 1, foot: 1, high: W ? 58 : f.h < 1.45 * f.w ? 43 : 50, base: W ? .87 : .82 }); const x = f.x + (W ? 9 : 5), y = f.y + (W ? 24 : 10);
    P.text(`${Math.round(v)}°`, x, y, { size: W ? 10 : 8, color: RED, a }); P.text(near, x, y + 6, { size: 4, italic: true, a });
  },
  play: { label: 'Tilt the thigh bone', min: 0, max: 15, step: .5, value: 12, unit: v => `${v} degrees`, hint: 'The blue line shows how far the body must lean to stay over one foot.' }
};
