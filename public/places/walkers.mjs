// People and animals that walk along a line, drawn over the finished view so that they can move while all else rests.
// A place lists them in its building code: S.troupes.push({ path: [[x, y, z], …], speed, who: [[shape, metres behind the first, metres aside], …], stable }). Animals leave the line at `stable` metres: they do not come into the halls.
// Someone who stays in one place is a troupe with one point: { path: [[x, y, z]], face: angle, bow: 0 to stand and shift, up to 1 to bend and work, who: [[shape, 0]] }.
// The legs move in the vertex shader (GAIT): no moving figures have to be loaded.
import * as THREE from 'three';

// How a shape walks: hip height, swing, where the fore and hind legs hang, width over which the two legs blend, knee.
const STEP = { tunic: [.88, .31, 0, 0, .05, .75], robe: [.92, .25, 0, 0, .22, 0], horse: [.80, .30, .34, -.42, .05, .8], bull: [.76, .26, .34, -.42, .05, .7], ram: [.44, .30, .24, -.24, .04, .7], camel: [1.12, .26, .42, -.42, .05, .7], pig: [.42, .30, .28, -.36, .04, .8], dog: [.34, .34, .20, -.28, .03, .8], donkey: [.66, .28, .28, -.36, .05, .75], goat: [.42, .26, .18, -.24, .04, .7], llama: [.72, .28, .30, -.36, .05, .75] };
const HOW = { guard: 'robe', guard2: 'robe', noble: 'robe', noble2: 'robe', horse: 'horse', bull: 'bull', ram: 'ram', camel: 'camel', priest: 'robe', official: 'robe', woman: 'robe', woman2: 'robe', matron: 'robe', maid: 'robe', pig: 'pig', 'pig-pale': 'pig', dog: 'dog', donkey: 'donkey', goat: 'goat', llama: 'llama', 'llama-brown': 'llama', 'llama-load': 'llama' };

export const GAIT = `
in vec4 seat, gait; uniform vec4 uGait; uniform vec2 uGait2; out float vFade; out float vDeep;
// seat: feet of the figure and its heading. gait: phase, how much is seen, 0 for a walker or 1 + bow for someone who stays, a number of its own.
void turnAt(inout vec2 l, inout vec2 n, vec2 at, float a){ float c=cos(a), s=sin(a); vec2 d=l-at; l=at+vec2(d.x*c-d.y*s,d.x*s+d.y*c); n=vec2(n.x*c-n.y*s,n.x*s+n.y*c); }
void stride(inout vec4 p, inout vec3 n){
  vec3 f=vec3(cos(seat.w),0.,-sin(seat.w)), s=vec3(-f.z,0.,f.x), q=p.xyz-seat.xyz; vec2 l=vec2(dot(q,f),q.y), m=vec2(dot(n,f),n.y); float z=dot(q,s), stay=step(.5,gait.z), bow=(gait.z-1.)*stay, H=uGait.x, A=uGait.y*(1.-stay), B=uGait2.x, k=uGait2.y*(1.-stay), side=clamp(z/B,-1.,1.), four=step(.01,uGait.z), hind=step(l.x,(uGait.z+uGait.w)*.5)*four, hip=mix(uGait.z,uGait.w,hind)*step(.5,four);
  float ph=gait.x+hind*4.45, a=sin(ph)*side, c=cos(ph)*side, w=smoothstep(H*1.04,H*mix(.60,.86,four),l.y)*mix(1.,smoothstep(.34*H,.22*H,abs(l.x-hip)),four*step(H*.55,l.y));
  turnAt(l,m,vec2(hip,H*.52),-k*max(c,0.)*smoothstep(H*.60,H*.46,l.y)*w); turnAt(l,m,vec2(hip,H),A*a*w);
  if(stay>.5){ float up=smoothstep(H*.86,H*1.3,l.y); turnAt(l,m,vec2(0.,H*.96),-up*(.016*sin(gait.x)+bow*(.42+.26*sin(gait.x*1.6)))); z+=.016*sin(gait.x*.43+gait.w*9.)*smoothstep(0.,H,l.y); l.x-=bow*.10*smoothstep(H*.3,H,l.y); }
  float low=H*(1.-cos(A*sin(gait.x))); l.y-=mix(low,H*.5*(1.-cos(A)),four); l.x+=(1.-stay)*.012*sin(gait.x*2.)*smoothstep(H,H*1.8,l.y); z+=(1.-stay)*.018*sin(gait.x)*smoothstep(0.,H,l.y);
  p.xyz=seat.xyz+f*l.x+vec3(0.,l.y,0.)+s*z; n=normalize(f*m.x+vec3(0.,m.y,0.)+s*dot(n,s)); vFade=gait.y; }`;

export class Walkers {
  constructor(view, group) {
    this.view = view; this.group = group; this.scene = new THREE.Scene(); this.scene.matrixWorldAutoUpdate = false; this.sets = []; this.all = []; this.shown = 0; this.m = new THREE.Matrix4(); this.q = new THREE.Quaternion(); this.up = new THREE.Vector3(0, 1, 0);
    for (const t of group.userData.troupes) { const at = [0]; for (let i = 1; i < t.path.length; i++) at.push(at[i - 1] + Math.hypot(...t.path[i].map((v, k) => v - t.path[i - 1][k]))); t.stay = t.path.length < 2; t.at = at; t.length = at.at(-1) || 1; t.who.forEach(([shape, behind, aside = 0], i) => this.all.push({ t, shape, behind, aside, own: (i * .618) % 1, size: .97 + .06 * ((i * .37) % 1) })); }
    const N = {}; for (const w of this.all) N[w.shape] = (N[w.shape] || 0) + 1;
    for (const name in N) for (const far of [false, true]) {
      const s = view.shapes[name + (far ? '_far' : '')], person = !s.geometry.attributes.paint, spec = group.userData.spec[person ? 'person' : 'hide'], g = s.geometry.clone(), n = N[name], [H, A, a, b, w, k] = STEP[HOW[name] || 'tunic'], walk = [H, A, a, b, w, k];
      const seat = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4).setUsage(THREE.DynamicDrawUsage), gait = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute('seat', seat); g.setAttribute('gait', gait); let body;
      for (const cast of [true, false]) { if (cast && !far) continue; const m = new THREE.InstancedMesh(g, null, n); m.userData = { spec, painted: !person }; m.material = view.skin(m, { paint: 1, seeThrough: 1, walk, cast }); m.frustumCulled = false; m.matrixAutoUpdate = false; m.renderOrder = cast ? 0 : 1; this.scene.add(m); if (cast) this.lastCast = m; else body = m; if (cast) m.count = 0; (this.casts ||= []); if (cast) this.casts.push({ m, name, seat, gait }); }
      this.sets.push({ name, far, m: body, seat, gait, shape: s.matrix, H, A });
    }
    // the light far shape throws the shadow of near figures too, so its places are kept apart
    for (const c of this.casts) { const g = c.m.geometry.clone(), n = N[c.name]; c.seat = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4).setUsage(THREE.DynamicDrawUsage); c.gait = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute('seat', c.seat); g.setAttribute('gait', c.gait); c.m.geometry = g; }
  }
  place(t, s) { if (t.stay) return t.path[0]; let i = 1; while (i < t.at.length - 1 && t.at[i] < s) i++; const a = t.path[i - 1], b = t.path[i], k = Math.max(0, Math.min(1, (s - t.at[i - 1]) / (t.at[i] - t.at[i - 1] || 1))); return a.map((v, j) => v + (b[j] - v) * k); }
  phase(w, time) { return time * 1.15 + w.own * 40; } // of someone who stays: about five seconds a breath
  // The few nearest walkers, for the ear: how far, in which direction, and the count of their steps.
  heard(time, x, y, reach = 26) {
    const list = []; for (const w of this.all) { const { t } = w, s = t.stay ? 0 : (((time + 62) * t.speed - w.behind) % t.length + t.length) % t.length, p = this.place(t, s), d = Math.hypot(p[0] - x, p[1] - y); if (d > reach || (t.stay && !t.bow) || (STEP[w.shape] && s > (t.stable ?? t.length))) continue; const [H, A] = STEP[HOW[w.shape] || 'tunic'], hoof = H !== STEP.tunic[0] && H !== STEP.robe[0]; list.push(t.stay ? { id: w, kind: w.shape, d, bearing: Math.atan2(p[0] - x, p[1] - y), work: true, beat: this.phase(w, time) * 1.6 / 6.283 + .25 } : { id: w, kind: w.shape, d, bearing: Math.atan2(p[0] - x, p[1] - y), hoof, beat: s / (2 * H * Math.sin(A)) * (hoof ? 2 : 1) + w.own * 2 }); }
    return list.sort((a, b) => a.d - b.d).slice(0, 7);
  }
  // Where everyone is at this moment. Returns how many can be seen.
  step(time, camera) {
    const f = new THREE.Frustum().setFromProjectionMatrix(this.m.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)), ball = new THREE.Sphere(new THREE.Vector3(), 1.6), wide = new THREE.Sphere(new THREE.Vector3(), 5), near = this.view.touch ? 10 : 18; for (const s of this.sets) s.m.count = 0; for (const c of this.casts) c.m.count = 0; this.shown = 0; const M = new THREE.Matrix4(), one = new THREE.Vector3(), at = new THREE.Vector3(), sun = this.view.sky.uSun.value;
    for (const w of this.all) { // those who come close step round the visitor, and fade before they would fill the view
      const { t } = w, s = t.stay ? 0 : (((time + 62) * t.speed - w.behind) % t.length + t.length) % t.length, p = this.place(t, s), a = this.place(t, Math.max(0, s - .7)), b = this.place(t, Math.min(t.length, s + .7)), dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1, X = p[0] - dy / d * w.aside, Y = p[1] + dx / d * w.aside, ex = X - camera.position.x, ey = Y + camera.position.z, gap = Math.hypot(ex, ey) || .01, big = STEP[w.shape] ? 1.9 : 1.1, level = Math.abs(p[2] + 1.6 - camera.position.y) < 2.2, room = level && !t.stay ? big * Math.exp(-((gap / big) ** 2) * .5) : 0, x = X + ex / gap * room, y = Y + ey / gap * room; at.set(x, p[2], -y); const far = at.distanceTo(camera.position); if (far > 160 || (STEP[w.shape] && s > (t.stable ?? t.length))) continue;
      ball.center.copy(at).y += 1; wide.center.copy(at).addScaledVector(sun, -4); const seen = f.intersectsSphere(ball); if (!seen && !f.intersectsSphere(wide)) continue; this.shown++;
      const turn = t.stay ? t.face : Math.atan2(dy, dx), fade = Math.min(1, t.stay ? 1 : s / 1.5, t.stay ? 1 : (t.length - s) / 1.5, STEP[w.shape] ? ((t.stable ?? t.length) - s) / 1.5 : 1, level ? Math.max(0, (gap - big * .35) / (big * .4)) : 1), plain = w.plain = far > near * (w.plain ? .85 : 1);
      for (const q of [seen && this.sets.find(q => q.name === w.shape && q.far === plain), far < 90 && this.casts.find(c => c.name === w.shape)]) { if (!q) continue; const set = q.shape ? q : this.sets.find(k => k.name === w.shape), i = q.m.count++; M.compose(at, this.q.setFromAxisAngle(this.up, turn), one.setScalar(w.size)).multiply(set.shape); q.m.setMatrixAt(i, M); q.seat.setXYZW(i, x, p[2], -y, turn); q.gait.setXYZW(i, t.stay ? this.phase(w, time) : s * Math.PI / (2 * set.H * Math.sin(set.A)) + w.own * 6.283, fade, t.stay ? 1 + (t.bow || 0) : 0, w.own); }
    }
    for (const q of [...this.sets, ...this.casts]) { q.m.instanceMatrix.needsUpdate = q.seat.needsUpdate = q.gait.needsUpdate = true; q.m.visible = q.m.count > 0; } return this.shown;
  }
}
