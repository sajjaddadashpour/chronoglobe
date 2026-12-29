// Lines on the ground: which buildings stood exactly here, and which are an educated guess. place.json gives them:
//   marks: [{ name, elements: [...], found: true, phases: [...], outline: [[x, y], ...] }]     (plan metres, any direction)
// found true: remains were dug up or stand in this spot (an unbroken line). found false: the spot is worked out, not dug
// (a broken line). No mark: an educated guess, drawn in kind only (list such elements under "guessed"). Drawn over the finished picture from its depth, so that a line
// follows steps and slopes, is hidden by whatever stands in front, and adds nothing to download.
import * as THREE from 'three';

const REACH = 2.2, PIECE = 5;
const VERT = `
in vec4 seg, side; in vec3 low; flat out vec4 vS, vN; flat out vec3 vL; uniform float uReach;
void main(){ vec2 a=seg.xy, b=seg.zw, d=normalize(b-a), n=vec2(-d.y,d.x); vec2 q=mix(a,b,position.x)+d*(position.x*2.-1.)*uReach+n*position.z*uReach; vS=seg; vN=side; vL=low;
  gl_Position=projectionMatrix*viewMatrix*vec4(q.x,mix(min(low.x,low.y)-1.,max(low.x,low.y)+1.,position.y),q.y,1.); }`;
const FRAG = `
precision highp float; flat in vec4 vS, vN; flat in vec3 vL; out vec4 oC; uniform sampler2D tDepth, tCover; uniform vec2 uPx; uniform mat4 uBack; uniform vec3 uEye; uniform float uReach, uShow, uGlow;
float seg(vec2 p, vec2 a, vec2 b){ vec2 d=b-a; return length(p-a-d*clamp(dot(p-a,d)/dot(d,d),0.,1.)); }
vec3 at(vec2 u){ vec4 q=uBack*vec4(u*2.-1.,texture(tDepth,u).r*2.-1.,1.); return q.xyz/q.w; }
void main(){ vec2 u=gl_FragCoord.xy*uPx; if(texture(tDepth,u).r>=1.) discard; vec3 p=at(u); vec2 a=vS.xy, b=vS.zw, d=b-a, g=p.xz; float L=length(d), t=dot(g-a,d)/(L*L), k=clamp(t,0.,1.), D=length(g-a-d*k);
  if(D>uReach) discard; if(D>seg(g,vN.xy,a)+2e-4||D>=seg(g,b,vN.zw)-2e-4) discard; // the next piece draws it
  vec3 px=at(u+vec2(uPx.x,0.))-p, mx=p-at(u-vec2(uPx.x,0.)), py=at(u+vec2(0.,uPx.y))-p, my=p-at(u-vec2(0.,uPx.y)); vec3 n=normalize(cross(dot(px,px)<dot(mx,mx)?px:mx,dot(py,py)<dot(my,my)?py:my)); // the nearer neighbours, so that edges do not smear
  float flat_=smoothstep(.55,.8,abs(n.y))*(1.-smoothstep(.35,.7,abs(p.y-mix(vL.x,vL.y,k)))); if(flat_<=0.) discard;
  float far=length(p-uEye), out_=sign(d.x*(g.y-a.y)-d.y*(g.x-a.x)), foot=far*uPx.y*1.3, up=max(.12,abs(dot(normalize(p-uEye),n))), w=max(mix(.004,.08,uGlow),foot*mix(.9,1.5,uGlow)), soft=foot/mix(1.,up,.5)+.012;
  float s=vL.z<0.?1.:smoothstep(-.06,.06,abs(fract((vL.z+k*L)/1.6)-.5)-.19), core=(1.-smoothstep(w,w+soft,D))*s, edge=(1.-smoothstep(w*1.9,w*1.9+soft*1.5,D))*s; float glow=pow(1.-D/uReach,1.7)*(out_>0.?1.:.4)*(vL.z<0.?.72:.38)*uGlow;
  float seen=uShow*(1.-smoothstep(140.,420.,far)); vec3 warm=vec3(1.,.62,.08), ink=vec3(.45,.20,.03); vec3 c=mix(mix(warm,ink,edge*.85),vec3(1.,.95,.78),core); float o=max(max(core*mix(.42,.96,uGlow),edge*mix(.18,.62,uGlow)),glow)*flat_*seen*(1.-clamp(texture(tCover,u).a,0.,1.)); oC=vec4(c,o); }`;

export class Marks {
  // glow: how strongly the ground beside the line is tinted, and how bold the line itself is
  constructor() { this.scene = new THREE.Scene(); this.show = this.glow = 1; this.mesh = null; }
  // list: the place's marks in this phase. ground(x, y): height of the ground there.
  set(list, ground) {
    if (this.mesh) { this.scene.remove(this.mesh); this.mesh.geometry.dispose(); this.mesh.material.dispose(); this.mesh = null; } const S = [], N = [], L = [];
    for (const m of list) {
      const area = m.outline.reduce((s, a, i) => { const b = m.outline[(i + 1) % m.outline.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0), P = area > 0 ? m.outline : [...m.outline].reverse(), q = [];
      P.forEach((a, i) => { const b = P[(i + 1) % P.length], n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / PIECE)); for (let k = 0; k < n; k++) q.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n]); });
      let run = 0; q.forEach((a, i) => { const n = q.length, b = q[(i + 1) % n], c = q[(i + 2) % n], o = q[(i + n - 1) % n], l = Math.hypot(b[0] - a[0], b[1] - a[1]), e = .02, h = (p, r) => ground(p[0] + (r[0] - p[0]) * e, p[1] + (r[1] - p[1]) * e);
        S.push(a[0], -a[1], b[0], -b[1]); N.push(o[0], -o[1], c[0], -c[1]); L.push(h(a, b), h(b, a), m.found ? -1 : run); run += l; });
    }
    if (!S.length) return; const g = new THREE.InstancedBufferGeometry(), box = new THREE.BoxGeometry(1, 1, 2).translate(.5, .5, 0); g.setIndex(box.index); g.setAttribute('position', box.attributes.position);
    g.setAttribute('seg', new THREE.InstancedBufferAttribute(new Float32Array(S), 4)); g.setAttribute('side', new THREE.InstancedBufferAttribute(new Float32Array(N), 4)); g.setAttribute('low', new THREE.InstancedBufferAttribute(new Float32Array(L), 3)); g.instanceCount = S.length / 4;
    this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VERT, fragmentShader: FRAG, uniforms: { tDepth: { value: null }, tCover: { value: null }, uPx: { value: new THREE.Vector2() }, uBack: { value: new THREE.Matrix4() }, uEye: { value: new THREE.Vector3() }, uReach: { value: REACH }, uShow: { value: 1 }, uGlow: { value: 1 } }, transparent: true, depthTest: false, depthWrite: false, side: THREE.BackSide })); // the far sides, so that it also works from inside the box
    this.mesh.frustumCulled = false; this.scene.add(this.mesh);
  }
  // After the finished picture is on the screen. depth: the depth it was drawn with; cover: walkers drawn on top of it; w by h.
  draw(gl, camera, depth, cover, w, h) {
    if (!this.mesh || !this.show) return; const u = this.mesh.material.uniforms; u.tDepth.value = depth; u.tCover.value = cover; u.uPx.value.set(1 / w, 1 / h); u.uBack.value.multiplyMatrices(camera.matrixWorld, camera.projectionMatrixInverse); u.uEye.value.copy(camera.position); u.uShow.value = this.show; u.uGlow.value = this.glow; gl.setRenderTarget(null); gl.render(this.scene, camera);
  }
}
