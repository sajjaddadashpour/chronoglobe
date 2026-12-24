// Draws a three.js scene as an engraved plate: hatching that follows each form, thickened by shadow,
// with pen outlines. "ink" 1 is solid pen (found or measured), 0 is pencil (worked out or imagined).
import * as T from '../vendor/three/three.module.min.js';

export const PAPER = '#f1e6d2', INK = '#221b14', PENCIL = '#7d7568', RED = '#a8402a', BLUE = '#3f6476';
const col = c => new T.Color().setStyle(c, T.LinearSRGBColorSpace); // colours stay as written, no conversion

const VERT = `
in float hatch; out vec3 vN; out vec3 vP; out vec3 vV; out float vH; out vec2 vUv;
uniform vec3 uBend;
void main(){
  vUv = uv; vH = hatch; vP = position; vN = normalize(normalMatrix * normal);
  vec4 v = modelViewMatrix * vec4(position, 1.); vV = v.xyz; gl_Position = projectionMatrix * v;
}`;
const FRAG = `
precision highp float;
in vec3 vN; in vec3 vP; in vec3 vV; in float vH; in vec2 vUv;
layout(location=0) out vec4 oInk; layout(location=1) out vec4 oForm; layout(location=2) out vec4 oKind;
uniform vec3 uColor, uPencil, uLight; uniform float uInk, uFade, uTone, uWash, uEdge, uSpace, uReveal, uShade, uRelief, uFlat;
uniform vec2 uRange; uniform sampler2D uMap, uNorm; uniform float uHasMap, uHasNorm; uniform vec2 uMapRange;
float hash(vec3 p){ p = fract(p*.3183099+.1); p *= 17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float noise(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.-2.*f);
  return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z); }
// Lines at whole steps of h, about uSpace pixels apart at any zoom, dark in 0..1 as line weight.
float lines(float h, float dark, float space){
  float w = max(length(vec2(dFdx(h), dFdy(h))), 1e-7), l = log2(1./(w*space)), f = exp2(floor(l)), k = fract(l), px = 1./(f*w);
  float a = abs(fract(h*f+.5)-.5)*px, b = abs(fract(h*f)-.5)*px;
  float ha = dark*px*mix(.5,.25,k), hb = dark*px*.25*k;
  return max(smoothstep(ha+.75, ha-.75, a)*step(.04,dark), smoothstep(hb+.75, hb-.75, b)*smoothstep(.02,.3,hb));
}
void main(){
  float r = (vH-uRange.x)/(uRange.y-uRange.x) + (noise(vP*40./(uRange.y-uRange.x))-.5)*.08;
  float shown = smoothstep(r-.02, r+.02, uReveal*1.12-.06);
  if (shown*uFade < .004) discard;
  vec3 n = normalize(gl_FrontFacing ? vN : -vN); float albedo = 1.;
  if (uHasMap > .5) { albedo = clamp((texture(uMap, vUv).g-uMapRange.x)/(uMapRange.y-uMapRange.x), 0., 1.); }
  if (uHasNorm > .5) {
    vec3 q0 = dFdx(vV), q1 = dFdy(vV); vec2 s0 = dFdx(vUv), s1 = dFdy(vUv);
    vec3 a1 = cross(q1, n), a0 = cross(n, q0); vec3 t = a1*s0.x + a0*s1.x, b = a1*s0.y + a0*s1.y;
    float m = max(dot(t,t), dot(b,b)); float sc = m == 0. ? 0. : inversesqrt(m);
    vec3 mp = texture(uNorm, vUv).xyz*2.-1.; mp.xy *= uRelief; n = normalize(mat3(t*sc, b*sc, n)*mp);
  }
  float lit = dot(n, normalize(uLight)), rim = 1.-abs(dot(normalize(vN), normalize(-vV)));
  float d = smoothstep(.95, -.55, lit)*uShade + (1.-albedo)*uTone*(uHasMap>.5?1.:0.) + (uHasMap>.5?0.:uTone) + rim*rim*.12;
  d = clamp(mix(d, uTone, uFlat), 0., .97);
  float h = vH + (noise(vP*9./(uRange.y-uRange.x))-.5)*.006*(uRange.y-uRange.x);
  float pen = lines(h, smoothstep(.12,1.,d)*.92, uSpace);
  float deep = smoothstep(.6, .95, d); pen = max(pen, deep > 0. ? lines((gl_FragCoord.x+gl_FragCoord.y)*.7071, deep*.5, uSpace*1.15) : 0.);
  float grain = noise(vec3(gl_FragCoord.xy*.55, 1.))*.55+noise(vec3(gl_FragCoord.xy*.17, 7.))*.45;
  float lead = lines((gl_FragCoord.x*.94+gl_FragCoord.y*.34)+noise(vec3(gl_FragCoord.xy*.02,3.))*9., smoothstep(.1,1.1,d)*.75, uSpace*1.25)*smoothstep(.25,.62,grain)*.8;
  float v = uFade*shown;
  oInk = vec4(mix(uPencil, uColor, uInk), mix(lead, pen, uInk)*v);
  oForm = vec4(n, -vV.z);
  oKind = vec4(uWash*(uHasMap>.5 ? 1.-albedo : 1.), uEdge*mix(.72,1.,uInk), uInk, v);
}`;
const POST = `
precision highp float; in vec2 vUv; out vec4 o;
uniform sampler2D tInk, tForm, tKind; uniform vec2 uPx; uniform float uPen; uniform vec3 uPaper; uniform float uTime;
float hash(vec2 p){ return fract(sin(dot(p, vec2(41.3,289.1)))*43758.5453); }
float noise(vec2 x){ vec2 i=floor(x), f=fract(x); f=f*f*(3.-2.*f); return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y); }
void main(){
  vec2 px = gl_FragCoord.xy, wob = vec2(noise(px*.018),noise(px*.018+40.))-.5; vec2 uv = vUv + wob*uPx*1.6*uPen;
  vec4 f = texture(tForm, uv), k = texture(tKind, vUv), c = texture(tInk, vUv);
  float e = 0.; vec3 ec = c.rgb; float ek = k.y*k.w, ei = k.z; float dc = f.w > 0. ? f.w : 1e3;
  for (int i=0;i<4;i++){ vec2 q = (i==0?vec2(1,0):i==1?vec2(0,1):i==2?vec2(.7,.7):vec2(.7,-.7))*uPx*uPen*.85;
    vec4 a = texture(tForm, uv+q), b = texture(tForm, uv-q); vec4 ka = texture(tKind, uv+q), kb = texture(tKind, uv-q);
    float da = a.w>0.?a.w:1e3, db = b.w>0.?b.w:1e3, near = min(dc, min(da, db));
    float ln = smoothstep(.035, .12, abs(da+db-2.*dc)/near*4.)*step(near, 900.);
    float cr = (a.w>0.&&b.w>0.) ? smoothstep(.55, 1.25, length(a.xyz-b.xyz)) : 0.;
    float s = max(max(ka.y*ka.w, kb.y*kb.w), ek);
    if (max(ln, cr*.75)*s > e) { e = max(ln, cr*.75)*s; if (k.w < .01) { vec2 g = ka.w > kb.w ? uv+q : uv-q; ec = texture(tInk, g).rgb; ei = texture(tKind, g).z; } }
  }
  float grit = mix(smoothstep(.2,.65,noise(px*.8)*.6+noise(px*.21)*.4), 1., ei), press = .82+.18*noise(px*.05);
  float ink = max(c.a, e*grit)*press;
  vec3 fill = mix(uPaper, c.rgb, k.x); float fa = k.w*.82;
  float al = ink+(1.-ink)*fa; o = vec4((ec*ink+fill*(1.-ink)*fa)/max(al,1e-4), 1.); if (k.w < .01) o.rgb = ec;
  o = vec4(o.rgb*al, al);
}`;

export class Ink {
  constructor(size = 1) {
    this.canvas = document.createElement('canvas');
    this.r = new T.WebGLRenderer({ canvas: this.canvas, alpha: true, antialias: false, premultipliedAlpha: true, preserveDrawingBuffer: true });
    this.r.outputColorSpace = T.LinearSRGBColorSpace; this.r.setClearColor(0, 0);
    this.t = new T.WebGLRenderTarget(4, 4, { count: 3, type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter });
    this.post = new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: 'out vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: POST, depthTest: false, transparent: true, blending: T.NoBlending,
      uniforms: { tInk: { value: this.t.textures[0] }, tForm: { value: this.t.textures[1] }, tKind: { value: this.t.textures[2] }, uPx: { value: new T.Vector2() }, uPen: { value: 1 }, uPaper: { value: col('#fbf5e8') }, uTime: { value: 0 } } });
    this.quad = new T.Mesh(new T.PlaneGeometry(2, 2), this.post); this.qs = new T.Scene(); this.qs.add(this.quad); this.qc = new T.Camera(); this.mats = [];
  }
  size(w, h, pen) { if (w !== this.w || h !== this.h) { this.w = w; this.h = h; this.r.setSize(w, h, false); this.t.setSize(w, h); } this.pen = pen; }
  // o: ink, color, tone (evenness of dark), shade (strength of shadow), edge, wash, space (gap between lines), map, norm
  mat(o = {}) {
    const m = new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: VERT, fragmentShader: FRAG, side: o.side ?? T.DoubleSide, uniforms: {
      uBend: { value: new T.Vector3() }, uColor: { value: col(o.color ?? INK) }, uPencil: { value: col(o.pencil ?? PENCIL) }, uLight: { value: new T.Vector3(...(o.light ?? [-.55, .7, .62])) },
      uInk: { value: o.ink ?? 1 }, uFade: { value: o.fade ?? 1 }, uTone: { value: o.tone ?? 0 }, uWash: { value: o.wash ?? 0 }, uEdge: { value: o.edge ?? 1 }, uSpace: { value: 5 }, uReveal: { value: 1 },
      uShade: { value: o.shade ?? .95 }, uRelief: { value: o.relief ?? 1 }, uFlat: { value: o.flat ?? 0 }, uRange: { value: new T.Vector2(...(o.range ?? [0, 1])) },
      uMap: { value: o.map ?? null }, uNorm: { value: o.norm ?? null }, uHasMap: { value: o.map ? 1 : 0 }, uHasNorm: { value: o.norm ? 1 : 0 }, uMapRange: { value: new T.Vector2(...(o.mapRange ?? [0, 1])) } } });
    m.gap = o.space ?? 1; this.mats.push(m); return m;
  }
  render(scene, camera) {
    for (const m of this.mats) m.uniforms.uSpace.value = 4.6 * m.gap * this.pen;
    this.post.uniforms.uPx.value.set(1 / this.w, 1 / this.h); this.post.uniforms.uPen.value = this.pen;
    this.r.setRenderTarget(this.t); this.r.clear(); this.r.render(scene, camera);
    this.r.setRenderTarget(null); this.r.clear(); this.r.render(this.qs, this.qc); return this.canvas;
  }
}

// A mesh whose hatching runs across the given direction (or a function of x, y, z).
export function mesh(geo, mat, dir = [0, 1, 0]) {
  const p = geo.attributes.position, h = new Float32Array(p.count); let lo = 1e9, hi = -1e9;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); h[i] = typeof dir === 'function' ? dir(x, y, z, i) : x * dir[0] + y * dir[1] + z * dir[2]; lo = Math.min(lo, h[i]); hi = Math.max(hi, h[i]); }
  geo.setAttribute('hatch', new T.BufferAttribute(h, 1)); mat.uniforms.uRange.value.set(lo, hi);
  if (!geo.attributes.uv) geo.setAttribute('uv', new T.BufferAttribute(new Float32Array(p.count * 2), 2));
  return new T.Mesh(geo, mat);
}
export { T };
