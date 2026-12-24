// How Lucy walked. Bones are a modern human set, rescaled to Lucy's proportions; ink marks the parts that were found.
import { T, mesh } from '../ink.mjs';
import { INK, PENCIL, RED, BLUE, clamp, mix, ease, on, span } from '../plate.mjs';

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
function trunk(S) { // a tree in pencil: a trunk with one long branch
  const g = new T.Group(), m = S.ink.mat({ ink: 0, tone: .16 }), limb = (pts, r0, r1) => { const c = new T.CatmullRomCurve3(pts.map(p => new T.Vector3(...p))), geo = new T.TubeGeometry(c, 40, 1, 18), p = geo.attributes.position, n = new T.Vector3(); for (let i = 0; i <= 40; i++) { const o = c.getPointAt(i / 40), r = mix(r0, r1, i / 40); for (let j = 0; j <= 18; j++) { const k = i * 19 + j; n.fromBufferAttribute(p, k).sub(o); const w = r * (1 + .12 * Math.sin(j / 18 * Math.PI * 10 + i * .25) + .06 * Math.sin(i * .9)); n.multiplyScalar(w).add(o); p.setXYZ(k, n.x, n.y, n.z); } } geo.computeVertexNormals(); g.add(mesh(geo, m, (x, y, z, i) => Math.floor(i / 19) * .02 + .1 * Math.sin((i % 19) / 18 * 6.28))); };
  limb([[0, -.05, 0], [.03, .6, 0], [-.02, 1.3, 0], [.05, 2.2, 0], [.1, 2.9, 0]], .15, .09); limb([[0, 1.32, 0], [-.35, 1.5, .02], [-.8, 1.56, .03], [-1.35, 1.72, 0]], .075, .028); limb([[.04, 1.9, 0], [.4, 2.2, -.05], [.8, 2.65, -.1]], .06, .02); g.u = m.uniforms; return g;
}
export default {
  id: 'lucy', earth: 'lucys-two-ways-of-moving', plate: 'Plate 17', title: 'How Lucy walked', place: 'Hadar, Ethiopia', when: 'About 3.2 million years ago',
  async load(S) {
    const d = await S.json('lucy/bones.json'), buf = await S.bytes('lucy/bones.bin'), legs = n => /hip|sacrum|femur|patella|tibia|fibula|foot/.test(n);
    const s = this.s = { scene: new T.Scene() }; s.lucy = new Figure(S, d, buf, 'lucy'); s.trio = ['chimp', 'human', 'lucy'].map(k => new Figure(S, d, buf, k, legs)); s.tree = trunk(S); s.climb = new Figure(S, d, buf, 'lucy');
    s.scene.add(s.lucy.root, ...s.trio.map(f => f.root), s.tree, s.climb.root);
  },
  hide() { const s = this.s; for (const o of [s.lucy, s.climb, ...s.trio]) { o.root.visible = false; o.root.position.set(0, 0, 0); o.root.rotation.set(0, 0, 0); o.each((n, u, m) => { m.visible = true; u.uFade.value = 1; u.uReveal.value = 1; u.uInk.value = FOUND.includes(n) ? 1 : 0; u.uColor.value.setStyle(INK, T.LinearSRGBColorSpace); }); } s.tree.visible = false; },
  draw(t, S) {
    const { P } = S, s = this.s, A = S.at, f = P.frame, W = P.wide, cx = f.x + f.w / 2; this.hide();
    const cut = [A('forty') - .35, A('chimp') - .4, A('pelvis') - .4, A('arm') - .4, A('climb') - .4, A('turn') - .4];
    if (t < cut[0]) this.first(t, S, cut[0]);
    else if (t < cut[1]) this.whole(t, S, cut[0], cut[1]);
    else if (t < cut[2]) this.three(t, S, cut[1], cut[2]);
    else if (t < cut[3]) this.hips(t, S, cut[2], cut[3]);
    else if (t < cut[4]) this.arms(t, S, cut[3], cut[4]);
    else if (t < cut[5]) this.both(t, S, cut[4], cut[5]);
    else { const k = (t - cut[5]); this.try(S, mix(2, 12, ease((k - .8) / 3)) , on(t, cut[5], .5)); }
  },
  first(t, S, b) {
    const { P } = S, L = this.s.lucy, W = P.wide, f = P.frame, A = S.at, out = 1 - on(t, b - .45, .45); L.root.visible = true; L.each((n, u, m) => { m.visible = n === 'ulna_r'; u.uReveal.value = clamp((t - .5) / 2.1); });
    L.j.fore_r.rotation.set(0, 0, 0); L.root.updateMatrixWorld(true); const c = L.at('fore_r', -.02, -.118, .0), sc = W ? 262 : 178;
    S.place({ target: [c.x, c.y, c.z], at: W ? [f.x + f.w * .66, f.y + f.h * .5] : [f.x + f.w * .5, f.y + f.h * .58], scale: sc, yaw: .5 + t * .16, pitch: .1, roll: W ? -.5 : -.3, size: .3 }); S.show(this.s.scene, out);
    const x = f.x + (W ? 9 : 5), y = f.y + (W ? 30 : 12); P.small('Plate 17', x, y, { a: span(t, .3, b) }); P.text('How Lucy walked', x - .2, y + (W ? 8.5 : 6.5), { size: W ? 8.4 : 6.4, a: span(t, .5, b) });
    const q = A('found'); P.text('Hadar, Ethiopia', x, y + (W ? 17 : 12.5), { size: 3.8, italic: true, a: span(t, q + 3, b) }); P.text('24 November 1974', x, y + (W ? 22 : 17), { size: 3.8, italic: true, a: span(t, q + 5, b) });
    const e = S.xy(L.at('fore_r', -.012, -.02, 0)); P.note('Right ulna, a forearm bone', W ? [f.x + f.w * .76, f.y + 20] : [f.x + f.w * .52, f.y + f.h - 6], [e[0], e[1]], { k: clamp((t - 2.2) / .9), a: out, align: W ? 'left' : 'center' });
  },
  whole(t, S, a, b) {
    const { P } = S, L = this.s.lucy, W = P.wide, f = P.frame, A = S.at, k = on(t, a, .5), out = 1 - on(t, b - .4, .4), pen = A('pencil') + 3.2, ask = A('ask'); L.root.visible = true; const walk = on(t, ask - .3, 1.2);
    let i = 0; L.each((n, u) => { const fnd = FOUND.includes(n); u.uFade.value = fnd ? on(t, a + .25 + (FOUND.indexOf(n)) * .16, .5) : on(t, pen + (i++ % 11) * .12, .9) * .95; u.uReveal.value = fnd ? clamp((t - a - .25 - FOUND.indexOf(n) * .16) / 1.1) : 1; });
    L.walk((t - ask) * 4.2, walk); L.lean(NATURAL + 2);
    const sc = W ? 66 : 60, yaw = mix(-.28 + .1 * (t - a) / 12, 1.25, walk); S.place({ target: [-.025 * .7, .54, 0], at: W ? [f.x + f.w * .64, f.y + f.h * .515] : [f.x + f.w * .5, f.y + f.h * .54], scale: sc, yaw, pitch: .03, size: 1 }); S.show(this.s.scene, k * out);
    this.floor(S, W ? f.x + f.w * .46 : f.x + 9, W ? f.x + f.w * .82 : f.x + f.w - 9, k * out);
    const x = f.x + (W ? 9 : 5), y = f.y + (W ? 26 : 9.5); P.text('“Lucy”', x - .2, y, { size: W ? 8.4 : 6.4, italic: true, a: span(t, a + 3.4, b) }); P.text(W ? 'Australopithecus afarensis' : 'A. afarensis', x, y + 5.4, { size: 3.4, italic: true, a: span(t, a + 3.8, b) });
    const p = A('pencil') + 3, ky = W ? y + 21 : f.y + f.h - 3.6, kx = x; for (const [j, name, ink] of [[0, 'in ink: found', 1], [1, 'in pencil: filled in', 0]]) { const q = span(t, p + j * 1.8, b), xx = W ? kx : kx - 1.5 + j * 22, yy = W ? ky + j * 6 : ky; P.pen([[xx, yy - .9], [xx + (W ? 6 : 4), yy - .9]], { w: ink ? .65 : .4, color: ink ? INK : PENCIL, k: q, a: q, dash: ink ? null : [.5, .45] }); P.text(name, xx + (W ? 7.4 : 5), yy, { size: W ? 3.2 : 2.6, a: q }); }
  },
  floor(S, x0, x1, a = 1, y) { const { P } = S; const g = y ?? S.xy(new T.Vector3(0, 0, 0))[1] + .2; P.pen([[x0, g], [x1, g]], { w: .16, a: a * .8 }); return g; },
  three(t, S, a, b) {
    const { P } = S, W = P.wide, f = P.frame, A = S.at, s = this.s, out = 1 - on(t, b - .4, .4); const q = [A('chimp') + .1, A('human') - .2, A('hers') - .2], deg = [2, 9.5, 12], name = ['Chimpanzee', 'You', 'Lucy'], num = ['about 1 to 4°', '8 to 11°', '12°'];
    const hot = i => (t > q[i] && (i === 2 || t < q[i + 1])) ? 1 : 0;
    for (let i = 0; i < 3; i++) {
      const F = s.trio[i], k = on(t, q[i], .7) * out; if (k < .01) continue; const sw = i === 0 ? Math.sin((t - q[0] - 5.0) * 2.7) * on(t, q[0] + 5.0, .8) * (1 - on(t, q[1] + .4, .6)) : i === 1 ? Math.sin((t - q[1] - 2.6) * 2.7) * on(t, q[1] + 2.6, .6) * (1 - on(t, q[2], .5)) : Math.sin((t - q[2] - .9) * 2.7) * on(t, q[2] + .9, .5);
      this.pair(S, F, i || 1 - ease((t - q[1] + .5) / .9), 3, deg[i], k, sw, { name: name[i], num: num[i], mark: on(t, q[i] + 1.0, .8) * out, foot: on(t, q[i] + (i ? 1.4 : 2.6), .7) * out });
    }
    P.small('Seen from the front', f.x + (W ? 6 : 4), f.y + (W ? 7 : 6), { a: on(t, a, .5) * out });
  },
  pair(S, F, i, n, deg, k, sway, o = {}) {
    const { P } = S, W = P.wide, f = P.frame, slot = W ? 44 : 18.2, cx = f.x + f.w / 2 + (i - (n - 1) / 2) * slot, tall = { human: 1.0, chimp: .78, lucy: .66 }[F.kind], sc = (o.high ?? (W ? 55 : 31.5)) / tall, base = f.y + f.h * (o.base ?? (W ? .83 : .72));
    for (const g of [...this.s.trio, this.s.lucy, this.s.climb]) g.root.visible = false; F.root.visible = true; F.neutral(); F.root.position.set(0, 0, 0); F.root.rotation.set(0, 0, 0); F.lean(deg); const up = Math.abs(sway), side = sway > 0 ? 'l' : 'r', other = sway > 0 ? 'r' : 'l';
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
    const { P } = S, L = this.s.lucy, W = P.wide, f = P.frame, k = on(t, a, .5) * (1 - on(t, b - .4, .4)); L.neutral(); L.lean(12); L.root.visible = true; L.each((n, u, m) => { m.visible = /hip|sacrum|femur|lumbar[345]/.test(n); u.uReveal.value = clamp((t - a) / 1.2 + .1); }); L.root.updateMatrixWorld(true); const c = L.at('pelvis', 0, .03, 0), sc = W ? 215 : 138;
    S.place({ target: [c.x, c.y, c.z], at: [f.x + f.w * (W ? .6 : .5), f.y + f.h * (W ? .5 : .5)], scale: sc, yaw: -.55 + (t - a) * .16, pitch: .16, size: .3 }); S.show(this.s.scene, k);
    const x = f.x + (W ? 9 : 5), y = f.y + (W ? 26 : 11); P.text('Short and broad', x, y, { size: W ? 6.6 : 5.6, a: k * on(t, a + 1.4) }); P.text('Left half and center found; right half mirrored from it', x, y + (W ? 6 : 5), { size: 3, italic: true, a: k * on(t, a + 2), width: W ? 36 : 46 });
  },
  arms(t, S, a, b) {
    const { P } = S, L = this.s.lucy, W = P.wide, f = P.frame, k = on(t, a, .5) * (1 - on(t, b - .4, .4)), hot = on(t, a + 1.2, .8); L.neutral(); L.lean(12); L.j.arm_l.rotation.z = .16; L.j.arm_r.rotation.z = -.16; L.ground(); L.root.visible = true; L.each((n, u) => { if (/humerus|ulna|radius|hand/.test(n)) { u.uColor.value.setStyle(hot > .5 ? RED : INK, T.LinearSRGBColorSpace); } else { u.uFade.value = 1 - .45 * hot; } });
    S.place({ target: [-.02, .62, 0], at: W ? [f.x + f.w * .27, f.y + f.h * .455] : [f.x + f.w * .5, f.y + f.h * .34], scale: W ? 66 : 50, yaw: -.2 + (t - a) * .06, pitch: .03, size: 1 }); S.show(this.s.scene, k);
    const q = S.at('arm') + 2.9, x0 = W ? f.x + f.w * .52 : f.x + 8, x1 = W ? f.x + f.w - 12 : f.x + f.w - 8, y = W ? f.y + f.h * .52 : f.y + f.h * .84, z = on(t, q, .9) * k; P.text('Arm strength next to leg strength', (x0 + x1) / 2, y - (W ? 14 : 11), { size: W ? 3.8 : 3, italic: true, align: 'center', a: z });
    P.pen([[x0, y], [x1, y]], { w: .22, k: on(t, q, .9), a: k }); const at = [.86, .2, .29]; [['modern people', at[0], INK], ['chimpanzees', .12, INK], ['Lucy', .36, RED]].forEach(([n, u, c], i) => { const o = on(t, q + .6 + i * .5, .5) * k, x = mix(x0, x1, u), up = n === 'Lucy'; P.dot(x, y, up ? 1.25 : .9, { a: o, color: c }); P.text(n, x, y + (up ? -3 : 5), { size: up ? 4.4 : 3, italic: !up, align: 'center', color: c, a: o }); });
    P.text('stronger arms', x0, y + 10, { size: 2.5, italic: true, a: z * .8 }); P.text('stronger legs', x1, y + 10, { size: 2.5, italic: true, align: 'right', a: z * .8 });
  },
  both(t, S, a, b) {
    const { P } = S, s = this.s, C = s.climb, L = s.lucy, W = P.wide, f = P.frame, A = S.at, k = on(t, a, .5) * (1 - on(t, b - .4, .4)); s.tree.visible = true; s.tree.u.uFade.value = k; s.tree.u.uReveal.value = clamp((t - a) / 1.8 + .1); s.tree.position.set(.62, 0, -.1); s.tree.rotation.y = 0;
    const kw = on(t, A('both') - .2, .8), c = (t - a) * 1.5; C.neutral(); C.root.visible = true; const st = Math.sin(c); // hand over hand up the trunk
    C.j.arm_r.rotation.set(-2.5 + .35 * st, 0, .1); C.j.fore_r.rotation.x = -.55 - .35 * st; C.j.arm_l.rotation.set(-2.5 - .35 * st, 0, -.1); C.j.fore_l.rotation.x = -.55 + .35 * st; C.j.thigh_r.rotation.x = -1.15 - .35 * st; C.j.shank_r.rotation.x = 1.45 + .3 * st; C.j.thigh_l.rotation.x = -1.15 + .35 * st; C.j.shank_l.rotation.x = 1.45 - .3 * st; C.j.foot_r.rotation.x = -.35; C.j.foot_l.rotation.x = -.35; C.root.rotation.y = Math.PI / 2; C.j.head.rotation.x = -.35; C.root.position.set(.385, .22 + .05 * (t - a), -.12);
    L.root.visible = kw > .01; L.neutral(); L.walk((t - A('both')) * 4.2, 1); const y = L.root.position.y; L.lean(NATURAL); L.root.rotation.y = -Math.PI / 2 ; L.root.position.set(mix(.0, -1.5, clamp((t - A('both') + .3) / 8.6)) - .05, y, .35); L.each((n, u) => { u.uFade.value = kw; });
    if (!W) { L.root.position.x = mix(.12, -.75, clamp((t - A('both') + .3) / 8.6)); s.tree.position.x = .45; C.root.position.x = .215; }
    S.place({ target: W ? [-.35, 1, 0] : [-.08, .95, 0], at: W ? [f.x + f.w * .5, f.y + f.h * .46] : [f.x + f.w * .5, f.y + f.h * .5], scale: W ? 41 : 46, yaw: 0, pitch: 0, size: 2 }); S.show(s.scene, k);
    this.floor(S, f.x + 6, f.x + f.w - 6, k, S.xy(new T.Vector3(0, 0, .3))[1]); P.text('How she moved is imagined here', f.x + (W ? 7 : 5), f.y + (W ? 9 : 7), { size: 2.8, italic: true, a: k * on(t, a + 1) });
  },
  try(S, v, a = 1) {
    const { P } = S, W = P.wide, f = P.frame, F = this.s.trio[2], near = v < 5 ? 'like a chimpanzee' : v < 8 ? 'in between' : v < 11.2 ? 'like yours' : 'Lucy, 12°'; this.hide(); const sw = S.playing ? Math.sin(S.clock * 2.7) * .92 : Math.sin(S.clock * 2.7) * .0;
    this.pair(S, F, 0, 1, v, a, sw, { name: '', num: '', mark: 1, foot: 1, high: W ? 58 : 50, base: W ? .87 : .82 }); const x = f.x + (W ? 9 : 5), y = f.y + (W ? 24 : 10);
    P.text(`${Math.round(v)}°`, x, y, { size: W ? 10 : 8, color: RED, a }); P.text(near, x, y + 6, { size: 4, italic: true, a });
  },
  play: { label: 'Tilt the thigh bone', min: 0, max: 15, step: .5, value: 12, unit: v => `${v} degrees`, hint: 'The blue line shows how far the body must lean to stay over one foot.' }
};
