// Small animals of a crew that stay in one place and are still alive: birds that bow, look round and lift their wings, and a hummingbird that hangs before one flower after another.
// place.json names them: "stir": { "cock": { "how": "bow", "hip": [x, height], "neck": [x, height] }, "trainbearer": { "how": "hover", "wing": [from the middle, height], "visits": [[x, y, z, turn], …] } }.
// They are drawn over the finished view, like those who walk (walkers.mjs), so that all else can rest. Their bodies bend in the vertex shader: nothing has to be loaded.
import * as THREE from 'three';

export const STIR = `
in vec4 seat, gait, stir; uniform vec4 uGait; uniform vec2 uGait2; out float vFade; out float vDeep;
// seat: feet and heading. gait: size, how solid the wings are, whether it is in the air, a number of its own. stir: bow of the body, turn of the head, wings, breath.
void bend(inout vec2 l, inout vec2 n, vec2 at, float a){ float c=cos(a), s=sin(a); vec2 d=l-at; l=at+vec2(d.x*c-d.y*s,d.x*s+d.y*c); n=vec2(n.x*c-n.y*s,n.x*s+n.y*c); }
void stride(inout vec4 p, inout vec3 n){
  vec3 f=vec3(cos(seat.w),0.,-sin(seat.w)), s=vec3(-f.z,0.,f.x), q=(p.xyz-seat.xyz)/gait.x; vec2 l=vec2(dot(q,f),q.y), m=vec2(dot(n,f),n.y); float z=dot(q,s), k=dot(n,s), o=z<0.?-1.:1.; vFade=1.;
  if(gait.z>.5){ // in the air: each wing turns about its shoulder, the long tail swings behind
    vec2 w=vec2(z*o,l.y), t=vec2(k*o,m.y); if(w.x>uGait2.x&&l.y>0.){ float far=smoothstep(uGait2.x,uGait2.x+.012,w.x); bend(w,t,uGait2,stir.z*far); z=w.x*o; l.y=w.y; k=t.x*o; m.y=t.y; vFade=mix(1.,gait.y,far); }
    float d=max(0.,-.03-l.y); z+=stir.w*d*d*18.; l.x-=stir.x*d*d*10.; bend(l,m,vec2(0.),stir.x);
  } else {
    vec2 hip=uGait.xy, neck=uGait.zw, d=neck-hip; float t=dot(l-hip,d)/dot(d,d), h=smoothstep(.66,1.02,t), up=smoothstep(hip.y-.022,hip.y+.022,l.y);
    float side=smoothstep(.028,.048,abs(z))*(1.-h)*up; z+=o*stir.z*side*(.012+.35*max(0.,hip.x-l.x+.05)); l.y+=stir.z*side*.10*max(0.,hip.x-l.x+.05);
    z*=1.+stir.w*(1.-h)*up; vec2 g=vec2(l.x,z), e=vec2(m.x,k); bend(g,e,vec2(neck.x-.012,0.),stir.y*h); l.x=g.x; z=g.y; m.x=e.x; k=e.y; bend(l,m,hip,-stir.x*up);
  }
  p.xyz=seat.xyz+(f*l.x+vec3(0.,l.y,0.)+s*z)*gait.x; n=normalize(f*m.x+vec3(0.,m.y,0.)+s*k); }`;

const mix = (i, own) => { const v = Math.sin(i * 12.9898 + own * 78.233) * 43758.5453; return v - Math.floor(v); }, ease = t => t * t * (3 - 2 * t);
// A bird holds still, then moves in a snap: a new aim every `span` seconds, reached within a tenth of a second.
const snap = (t, span, own, quick = .12) => { const i = Math.floor(t / span), k = Math.min(1, (t - i * span) / quick); return mix(i - 1, own) * (1 - ease(k)) + mix(i, own) * ease(k); };
// Bowing and showing off: three deep bows with lifted wings, then a rest. Those who only look round leave this out.
const show = (t, own) => { const T = 7.5 + 3 * own, u = (t + own * T) % T; return u < 3.3 ? Math.sin(Math.PI * Math.min(1, u % 1.1 / .75)) ** 2 : 0; };
const GHOSTS = 5; // a hummingbird beats its wings more often than a picture changes: the eye sees several places of the wing at once

export class Stirring {
  constructor(view) { this.view = view; this.scene = new THREE.Scene(); this.scene.matrixWorldAutoUpdate = false; this.sets = []; this.f = new THREE.Frustum(); this.m = new THREE.Matrix4(); this.ball = new THREE.Sphere(new THREE.Vector3(), .4); this.up = new THREE.Vector3(0, 1, 0); }
  // near, far: the two shapes of one kind; who: its places [x, y, z, turn, size]; how: its line in `stir`
  add(near, far, who, how, spec, folk) {
    const fly = how.how === 'hover', n = who.length * (fly ? GHOSTS : 1), walk = [...(how.hip || [0, 0]), ...(how.neck || [0, 0]), ...(how.wing || [0, 0])];
    const lod = [near, far].map(s => { const g = s.geometry.clone(), a = ['seat', 'gait', 'stir'].map(k => { const b = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, b); return b; }), m = new THREE.InstancedMesh(g, null, n); m.userData = { spec, folk }; m.material = this.view.skin(m, { paint: 1, seeThrough: 1, walk, stir: true, folk }); m.frustumCulled = false; m.matrixAutoUpdate = false; m.count = 0; this.scene.add(m); return { m, a, shape: s.matrixWorld.clone() }; });
    this.sets.push({ lod, who, how, fly });
  }
  // Where the hummingbird is: it hangs before a flower, backs off, and darts to the next.
  flight(how, t, own) {
    const V = how.visits, T = 3.4, i = Math.floor(t / T), u = (t - i * T) / T, a = V[Math.floor(mix(i, own) * V.length)], b = V[Math.floor(mix(i + 1, own) * V.length)], k = ease(Math.max(0, Math.min(1, (u - .84) / .16))), back = .05 * ease(Math.max(0, Math.min(1, (u - .70) / .12))), arc = Math.sin(k * Math.PI), dip = .010 * Math.sin(t * 5.2) * (1 - k);
    const p = [0, 1, 2].map(j => a[j] + (b[j] - a[j]) * k), turn = a[3] + Math.atan2(Math.sin(b[3] - a[3]), Math.cos(b[3] - a[3])) * k; return { x: p[0] - Math.cos(turn) * (back * (1 - k) + dip + .10 * arc) + .006 * Math.sin(t * 2.3), y: p[1] - Math.sin(turn) * (back * (1 - k) + dip + .10 * arc) + .006 * Math.cos(t * 1.9), z: p[2] + .008 * Math.sin(t * 3.1) + .06 * arc, turn, pitch: -.10 + .12 * Math.sin(t * 4.1) * (1 - k) - .35 * arc, sway: Math.sin(t * 2.7) * (.35 + arc) };
  }
  step(time, camera) {
    this.f.setFromProjectionMatrix(this.m.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)); const M = new THREE.Matrix4(), q = new THREE.Quaternion(), at = new THREE.Vector3(), one = new THREE.Vector3(); let shown = 0;
    for (const s of this.sets) {
      for (const l of s.lod) l.m.count = 0;
      s.who.forEach(([x, y, z, turn = 0, size = 1], i) => {
        const own = (i * .618 + .21) % 1, t = time + own * 37; let bow = 0, look = 0, wing = 0, sway = 0;
        if (s.fly) { const p = this.flight(s.how, t, own); ({ x, y, z, turn } = p); bow = p.pitch; sway = p.sway; }
        else { const d = s.how.how === 'bow' ? show(t, own) : 0; bow = .50 * d + .05 * (snap(t, 2.3, own + .3) - .5); wing = d * (.8 + .2 * Math.sin(t * 34)); look = 1.5 * (snap(t, 1.3 + .9 * own, own) - .5) * (1 - d); sway = .012 * Math.sin(t * 5.5) + .05 * d; }
        this.ball.center.set(x, z + .1, -y); if (!this.f.intersectsSphere(this.ball) || this.ball.center.distanceTo(camera.position) > 60) return; const l = s.lod[this.ball.center.distanceTo(camera.position) < 12 ? 0 : 1]; shown++;
        M.compose(at.set(x, z, -y), q.setFromAxisAngle(this.up, turn), one.setScalar(size)).multiply(l.shape);
        for (let k = 0; k < (s.fly ? GHOSTS : 1); k++) { const n = l.m.count++, [seat, gait, stir] = l.a; l.m.setMatrixAt(n, M); seat.setXYZW(n, x, z, -y, turn); gait.setXYZW(n, size, .34, s.fly ? 1 : 0, s.fly ? k / GHOSTS : own); stir.setXYZW(n, bow, look, s.fly ? -.55 + 1.55 * (.5 - .5 * Math.cos(Math.PI * (k + .5) / GHOSTS)) + .1 * Math.sin(time * 61) : wing, sway); }
      });
      for (const l of s.lod) { l.m.visible = l.m.count > 0; l.m.instanceMatrix.needsUpdate = true; for (const a of l.a) a.needsUpdate = true; }
    }
    return shown;
  }
}
