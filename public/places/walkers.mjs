// People and animals that walk along a line, drawn over the finished view so that they can move while all else rests.
// A place lists them in its building code: S.troupes.push({ path: [[x, y, z], …], speed, who: [[shape, metres behind the first, metres aside], …], stable }). Animals leave the line at `stable` metres: they do not come into the halls.
// People who stay where they are, and still are not stone: { path: [[x, y, z], [a step ahead]], speed: 0, idle: 1 … 4, who: [[shape, 0, 0]] }. 1: stands, looks about, shifts the weight.
// 2: treads a board, up and down with those beside. 3: works, bending again and again. 4: dances. No two move together, except those who tread.
// 5: paddles, and all who paddle keep one stroke, with the boat under them.
// A great boat: { long: half its length, reach: metres from which it is seen, crew: { shape, near, seats: { boat: [[along, across, height], …] } } }. Close by, real figures take the seats;
// farther off its `_far` shape has simple paddlers of its own. Its gait is `rowed`: what its sculptor marked as moving (ao 1) keeps the stroke. `view.finish` in site.json gives a shape a material of the place, such as gold.
// { cue: true } starts its clock when the visitor sets out, so that what must be seen at the first stop is there.
// The legs move in the vertex shader (GAIT): no moving figures have to be loaded.
import * as THREE from 'three';

// How a shape walks: hip height, swing, where the fore and hind legs hang, width over which the two legs blend, knee.
const STEP = { tunic: [.88, .31, 0, 0, .05, .75], robe: [.92, .25, 0, 0, .22, 0], horse: [.80, .30, .34, -.42, .05, .8], bull: [.76, .26, .34, -.42, .05, .7], ram: [.44, .30, .24, -.24, .04, .7], camel: [1.12, .26, .42, -.42, .05, .7], pig: [.42, .30, .28, -.36, .04, .8], dog: [.34, .34, .20, -.28, .03, .8], donkey: [.66, .28, .28, -.36, .05, .75], goat: [.42, .26, .18, -.24, .04, .7], llama: [.72, .28, .30, -.36, .05, .75], ox: [.80, .25, .52, -.70, .05, .7], still: [9, 0, 0, 0, 1, 0], rowed: [8, 0, 0, 0, 1, 0], seated: [.42, 0, 0, 0, .1, 0] };
const HOW = { guard: 'robe', guard2: 'robe', noble: 'robe', noble2: 'robe', horse: 'horse', bull: 'bull', ram: 'ram', camel: 'camel', pig: 'pig', 'pig-pale': 'pig', dog: 'dog', donkey: 'donkey', goat: 'goat', official: 'robe', lady: 'robe', peroz: 'robe', monk: 'robe', ox: 'bull', llama: 'llama', 'llama-brown': 'llama', 'llama-load': 'llama' };
const gaitOf = (view, name) => view.light.view?.gaits?.[name] || HOW[name] || 'tunic'; // a place may say so for its own shapes: `view.gaits` in site.json

export const GAIT = `
in vec4 seat, gait; uniform vec4 uGait; uniform vec2 uGait2; out float vFade; out float vDeep;
// seat: feet of the figure and its heading. gait: phase, how much is seen, height of the ground, a number of its own.
void turnAt(inout vec2 l, inout vec2 n, vec2 at, float a){ float c=cos(a), s=sin(a); vec2 d=l-at; l=at+vec2(d.x*c-d.y*s,d.x*s+d.y*c); n=vec2(n.x*c-n.y*s,n.x*s+n.y*c); }
void stride(inout vec4 p, inout vec3 n){
  #ifdef PAINT
  if(uGait.x>7.5&&uGait.x<8.5){ if(paint.a>.998){ vec3 q=p.xyz-seat.xyz, f=vec3(cos(seat.w),0.,-sin(seat.w)); float w=gait.x*2.9, out_=smoothstep(.75,1.15,abs(dot(q,vec3(-f.z,0.,f.x)))), up=max(0.,q.y-.45); p.xyz+=f*(.20*up*(1.-out_)-.26*out_)*sin(w); } vFade=gait.y; return; }
  #endif
  if(gait.x<-99.){ float kind=floor(-gait.x/1000.), t=-gait.x-kind*1000., H=uGait.x, o=gait.w*6.283; vec3 q=p.xyz-seat.xyz, f=vec3(cos(seat.w),0.,-sin(seat.w)), s=vec3(-f.z,0.,f.x); float up=smoothstep(H*.55,H*1.55,q.y), head=smoothstep(H*1.58,H*1.72,q.y), slow=sin(t*.43+o)+.6*sin(t*.71+o*2.7), look=smoothstep(.15,.75,sin(t*.23+o*1.9))-smoothstep(.15,.75,sin(t*.19+o*3.1)), yaw=.045*slow*up+.40*look*head, lean=.010*sin(t*1.5+o)*up, side=.016*slow*smoothstep(0.,H,q.y), rise=0.;
    if(kind>1.5&&kind<2.5){ float b=sin(t*2.1); rise=.03+.03*b*cos(o); yaw*=.3; lean=(.05+.05*b*cos(o))*up; side*=.4; } else if(kind>2.5&&kind<3.5){ float w=t*1.9+o, b=pow(.5+.5*sin(w),1.6)*smoothstep(-.35,.1,sin(t*.17+o)); lean=.20*b*up; yaw*=.35*(1.-b); } else if(kind>4.5){ yaw*=.15; side=0.; lean=(.04+.20*sin(t*2.9))*up; p.xyz-=f*.26*sin(t*2.9)*smoothstep(.34,.80,abs(dot(q,s)))*(1.-up); q=p.xyz-seat.xyz; } else if(kind>3.5){ yaw=.55*sin(t*.9+o)*smoothstep(0.,H*.5,q.y)+.18*slow*up; lean=.10*sin(t*1.8+o)*up; side=.055*sin(t*.9+o+1.)*smoothstep(0.,H,q.y); rise=.02*abs(sin(t*1.8+o)); }
    vec2 l=vec2(dot(q,f),q.y), m=vec2(dot(n,f),n.y); turnAt(l,m,vec2(0.,H),-lean); float z=dot(q,s)+side, nz=dot(n,s), c=cos(yaw), k=sin(yaw); vec2 e=vec2(l.x*c-z*k,l.x*k+z*c), g=vec2(m.x*c-nz*k,m.x*k+nz*c); p.xyz=seat.xyz+f*e.x+s*e.y+vec3(0.,l.y+rise,0.); n=normalize(f*g.x+s*g.y+vec3(0.,m.y,0.)); vFade=gait.y; return; }
  vec3 f=vec3(cos(seat.w),0.,-sin(seat.w)), s=vec3(-f.z,0.,f.x), q=p.xyz-seat.xyz; vec2 l=vec2(dot(q,f),q.y), m=vec2(dot(n,f),n.y); float z=dot(q,s), H=uGait.x, A=uGait.y, B=uGait2.x, k=uGait2.y, side=clamp(z/B,-1.,1.), four=step(.01,uGait.z), hind=step(l.x,(uGait.z+uGait.w)*.5)*four, hip=mix(uGait.z,uGait.w,hind)*step(.5,four);
  float ph=gait.x+hind*4.45, a=sin(ph)*side, c=cos(ph)*side, w=smoothstep(H*1.04,H*mix(.60,.86,four),l.y)*mix(1.,smoothstep(.34*H,.22*H,abs(l.x-hip)),four*step(H*.55,l.y));
  turnAt(l,m,vec2(hip,H*.52),-k*max(c,0.)*smoothstep(H*.60,H*.46,l.y)*w); turnAt(l,m,vec2(hip,H),A*a*w);
  float low=H*(1.-cos(A*sin(gait.x))); l.y-=mix(low,H*.5*(1.-cos(A)),four); l.x+=.012*sin(gait.x*2.)*smoothstep(H,H*1.8,l.y); z+=.018*sin(gait.x)*smoothstep(0.,H,l.y);
  p.xyz=seat.xyz+f*l.x+vec3(0.,l.y,0.)+s*z; n=normalize(f*m.x+vec3(0.,m.y,0.)+s*dot(n,s)); vFade=gait.y; }`;

// The same figure seen in a mirror (left and right changed), for those who paddle on the other side.
function mirrored(s) { const g = s.geometry.clone(), M = new THREE.Matrix4().makeScale(1, 1, -1); for (const k of ['position', 'normal']) { const a = g.attributes[k]; for (let i = 0; i < a.count; i++) a.setZ(i, -a.getZ(i)); } const I = g.index.array; for (let i = 0; i < I.length; i += 3) [I[i], I[i + 2]] = [I[i + 2], I[i]]; return { geometry: g, matrix: M.clone().multiply(s.matrix).multiply(M) }; }

export class Walkers {
  constructor(view, group) {
    this.view = view; this.group = group; this.scene = new THREE.Scene(); this.scene.matrixWorldAutoUpdate = false; this.sets = []; this.all = []; this.shown = 0; this.m = new THREE.Matrix4(); this.q = new THREE.Quaternion(); this.up = new THREE.Vector3(0, 1, 0);
    for (const t of group.userData.troupes) { const at = [0]; for (let i = 1; i < t.path.length; i++) at.push(at[i - 1] + Math.hypot(...t.path[i].map((v, k) => v - t.path[i - 1][k]))); t.at = at; t.length = at.at(-1); t.who.forEach(([shape, behind, aside = 0, own], i) => this.all.push({ t, shape, behind, aside, own: own ?? ((t.idle ? this.all.length : i) * .618) % 1, size: .97 + .06 * ((i * .37) % 1) })); }
    const N = {}; for (const w of this.all) N[w.shape] = (N[w.shape] || 0) + 1;
    for (const t of group.userData.troupes) if (t.crew) for (const k of [t.crew.shape, t.crew.shape + '~']) { N[k] = (N[k] || 0) + (this.view.touch ? 60 : 130); if (k.endsWith('~')) for (const far of ['', '_far']) view.shapes[k + far] ||= mirrored(view.shapes[t.crew.shape + far]); }
    for (const name in N) for (const far of [false, true]) {
      const s = view.shapes[name + (far ? '_far' : '')], person = !s.geometry.attributes.paint, spec = group.userData.spec[person ? 'person' : view.light.view?.finish?.[name] || 'hide'], g = s.geometry.clone(), n = N[name], [H, A, a, b, w, k] = STEP[gaitOf(view, name.replace('~', ''))], walk = [H, A, a, b, w, k];
      const seat = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4).setUsage(THREE.DynamicDrawUsage), gait = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute('seat', seat); g.setAttribute('gait', gait); let body;
      for (const cast of [true, false]) { if (cast && !far) continue; const m = new THREE.InstancedMesh(g, null, n); m.userData = { spec, painted: !person }; m.material = view.skin(m, { paint: 1, seeThrough: 1, walk, cast }); m.frustumCulled = false; m.matrixAutoUpdate = false; m.renderOrder = cast ? 0 : 1; this.scene.add(m); if (cast) this.lastCast = m; else body = m; if (cast) m.count = 0; (this.casts ||= []); if (cast) this.casts.push({ m, name, seat, gait }); }
      this.sets.push({ name, far, m: body, seat, gait, shape: s.matrix, H, A });
    }
    // the light far shape throws the shadow of near figures too, so its places are kept apart
    for (const c of this.casts) { const g = c.m.geometry.clone(), n = N[c.name]; c.seat = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4).setUsage(THREE.DynamicDrawUsage); c.gait = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute('seat', c.seat); g.setAttribute('gait', c.gait); c.m.geometry = g; }
  }
  place(t, s) { let i = 1; while (i < t.at.length - 1 && t.at[i] < s) i++; const a = t.path[i - 1], b = t.path[i], k = Math.max(0, Math.min(1, (s - t.at[i - 1]) / (t.at[i] - t.at[i - 1] || 1))); return a.map((v, j) => v + (b[j] - v) * k); }
  // The few nearest walkers, for the ear: how far, in which direction, and the count of their steps.
  heard(time, x, y, reach = 26) {
    const list = []; for (const w of this.all) { if (w.t.idle) continue; const { t } = w, s = (((time + 62) * t.speed - w.behind) % t.length + t.length) % t.length, p = this.place(t, s), d = Math.hypot(p[0] - x, p[1] - y); if (d > reach || (STEP[w.shape] && s > (t.stable ?? t.length))) continue; const [H, A] = STEP[gaitOf(this.view, w.shape)]; if (!A) continue; const hoof = H !== STEP.tunic[0] && H !== STEP.robe[0]; list.push({ id: w, kind: w.shape, d, bearing: Math.atan2(p[0] - x, p[1] - y), hoof, beat: s / (2 * H * Math.sin(A)) * (hoof ? 2 : 1) + w.own * 2 }); }
    return list.sort((a, b) => a.d - b.d).slice(0, 7);
  }
  // Where everyone is at this moment. Returns how many can be seen.
  step(time, camera) {
    const f = new THREE.Frustum().setFromProjectionMatrix(this.m.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)), ball = new THREE.Sphere(new THREE.Vector3(), 1.6), wide = new THREE.Sphere(new THREE.Vector3(), 5), near = this.view.touch ? 10 : 18; for (const s of this.sets) s.m.count = 0; for (const c of this.casts) c.m.count = 0; this.shown = 0; const M = new THREE.Matrix4(), one = new THREE.Vector3(), at = new THREE.Vector3(), sun = this.view.sky.uSun.value;
    if (!document.getElementById('intro')?.hidden) this.zero = undefined; else this.zero ??= time; this.now = time; const clock = time - (this.zero ?? 0);
    for (const w of this.all) { // those who come close step round the visitor, and fade before they would fill the view
      const { t } = w, s = ((((t.cue ? clock : time) + 62) * t.speed - w.behind) % t.length + t.length) % t.length, p = this.place(t, s), half = (t.long || 1.4) / 2, a = this.place(t, Math.max(0, s - half)), b = this.place(t, Math.min(t.length, s + half)), dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1, X = p[0] - dy / d * w.aside, Y = p[1] + dx / d * w.aside, ex = X - camera.position.x, ey = Y + camera.position.z, gap = Math.hypot(ex, ey) || .01, big = STEP[w.shape] ? 1.9 : 1.1, level = Math.abs(p[2] + 1.6 - camera.position.y) < 2.2, room = level && !t.idle ? big * Math.exp(-((gap / big) ** 2) * .5) : 0, x = X + ex / gap * room, y = Y + ey / gap * room; at.set(x, p[2], -y); const far = at.distanceTo(camera.position); if (far > (t.reach || 160) * (t.reach && this.view.touch ? .7 : 1) || (STEP[w.shape] && s > (t.stable ?? t.length))) continue;
      ball.radius = t.long || 1.6; wide.radius = (t.long || 0) + 5; ball.center.copy(at).y += 1; wide.center.copy(at).addScaledVector(sun, -4); const seen = f.intersectsSphere(ball); if (!seen && !f.intersectsSphere(wide)) continue; this.shown++;
      const turn = Math.atan2(dy, dx), fade = t.idle ? 1 : Math.min(1, s / 1.5, (t.length - s) / 1.5, STEP[w.shape] ? ((t.stable ?? t.length) - s) / 1.5 : 1, level ? Math.max(0, (gap - big * .35) / (big * .4)) : 1), plain = w.plain = far > (t.crew ? t.crew.near * (this.view.touch ? .6 : 1) : near) * (w.plain ? .85 : 1);
      const seats = seen && !plain && t.crew?.seats[w.shape]; if (seats) for (const [u, v, up] of seats) { const c = Math.cos(turn), k = Math.sin(turn), sx = x + c * u - k * v, sy = y + k * u + c * v, P = new THREE.Vector3(sx, p[2] + up, -sy), d = P.distanceTo(camera.position), q = this.sets.find(q => q.name === t.crew.shape + (v < 0 ? '~' : '') && q.far === d > near); if (!q || q.m.count >= q.m.instanceMatrix.count) continue; const i = q.m.count++; M.compose(P, this.q.setFromAxisAngle(this.up, turn), one.setScalar(1)).multiply(q.shape); q.m.setMatrixAt(i, M); q.seat.setXYZW(i, sx, p[2] + up, -sy, turn); q.gait.setXYZW(i, -(5000 + time % 900), fade, 0, (u * .37 + v + 9) % 1); }
      for (const q of [seen && this.sets.find(q => q.name === w.shape && q.far === plain), far < 90 && this.casts.find(c => c.name === w.shape)]) { if (!q) continue; const set = q.shape ? q : this.sets.find(k => k.name === w.shape), i = q.m.count++; M.compose(at, this.q.setFromAxisAngle(this.up, turn), one.setScalar(w.size)).multiply(set.shape); q.m.setMatrixAt(i, M); q.seat.setXYZW(i, x, p[2], -y, turn); q.gait.setXYZW(i, t.idle ? -(t.idle * 1000 + time % 900) : !set.A ? time % 900 : s * Math.PI / (2 * set.H * Math.sin(set.A)) + w.own * 6.283, fade, 0, w.own); }
    }
    for (const q of [...this.sets, ...this.casts]) { q.m.instanceMatrix.needsUpdate = q.seat.needsUpdate = q.gait.needsUpdate = true; q.m.visible = q.m.count > 0; } return this.shown;
  }
}
