// Running water that falls: jets from a spout, the basins they fill, the drops they throw up, the wet stone round them, and channels. A place names
// them in its walking map, `nav.falls`: [x, y, floor, direction it runs, how high the spout is, and, if it falls into open water with no basin of its own, how thick the jet is: 1 as from a spout, 2.4 as from a wide mouth] and `nav.rills`: lines of [x, y, z]. Everything is made
// here, so it costs no download; it is drawn over the finished view like living grass, and only while some of it is near and in sight.
import * as THREE from 'three';
const NEAR = 60, G = THREE.GLSL3;
const VERT = `
in vec4 seat; in vec3 more; out vec3 vP, vN, vL; out vec4 vC; out float vDeep; flat out float vR; flat out vec2 vTurn; out vec2 vT; uniform float uTime; uniform float uPix;
NOISE
vec3 put(vec3 l){ float c=cos(seat.w), s=sin(seat.w); return vec3(seat.x+l.x*c-l.y*s, seat.z+l.z, -(seat.y+l.x*s+l.y*c)); }
vec3 aim(vec3 l){ float c=cos(seat.w), s=sin(seat.w); return vec3(l.x*c-l.y*s, l.z, -(l.x*s+l.y*c)); }
#define LEVEL (more.z>0.?.0:.118)
#define THICK max(1.,more.z)
float ends(){ return sqrt(2.*(more.x-LEVEL)/9.8); }
float speed(){ return .56*sqrt(THICK)+.05*sin(more.y*7.)+.02*sin(uTime*1.3+more.y); }
void main(){
  vR=more.y; vTurn=vec2(1.,0.); vC=vec4(0.); vT=vec2(0.); vec3 p, n=vec3(0.,1.,0.);
  #if KIND==0
    // the jet: a flat tongue at the lip that draws together as it falls faster, twists, and begins to break. Its ripples travel with the water.
    float a=position.x*6.2832, t=position.y, T=ends()*t, born=uTime-T, sway=(vnoise(vec2(born*5.,vR))-.5)*.030*t; vec2 w=mix(vec2(.042,.012),vec2(.019,.017),smoothstep(0.,.42,t))*(1.+.30*(vnoise(vec2(born*13.,vR+9.))-.5)*smoothstep(.1,.7,t)*2.);
    w*=(1.+.9*smoothstep(.72,1.,t))*THICK; float bump=1.+(vnoise(vec2(born*31.,position.x*7.+vR*3.))-.5)*mix(.25,1.5,t*t); float tw=t*1.9+vR; vec2 o=vec2(cos(a)*w.y,sin(a)*w.x)*bump; o=mix(o,mat2(cos(tw),-sin(tw),sin(tw),cos(tw))*o,smoothstep(.15,.6,t));
    vec3 l=vec3(.055+speed()*T+o.x,sway+o.y,more.x+.010*THICK-4.9*T*T-.012*smoothstep(.06,0.,t)); p=put(l); n=aim(normalize(vec3(o.x/(w.y*w.y),o.y/(w.x*w.x),.0)+1e-5)); vT=vec2(position.x,t); vC=vec4(born,t,0.,0.);
  #elif KIND==1
    vec3 l=vec3(position.x*(more.z>0.?2.:1.),position.y,LEVEL+(more.z>0.?.02:0.)); p=put(l); vT=l.xy; float T=ends(); vC=vec4(.055+speed()*T,(vnoise(vec2((uTime-T)*5.,vR))-.5)*.030,seat.w,more.z);
  #elif KIND==2
    // drops: thrown up where the jet lands, each on a new way every time
    float id=position.z, r0=hash(vec2(id,vR)), cyc=uTime*(1.5+1.3*r0)+r0*9., k=floor(cyc), f=fract(cyc), T=ends(); vec2 q=vec2(hash(vec2(id+k*.37,vR+k)),hash(vec2(k+id*1.7,id+vR*2.))); float up=(.45+1.25*q.x*q.x)*min(1.,.45+more.x*.5), out_=(.12+.75*q.y)*sqrt(THICK), b=6.2832*hash(vec2(q.y*91.,q.x*57.)), t=f*(2.*up/9.8+.02);
    vec3 v=vec3(cos(b)*out_,sin(b)*out_,up), l=vec3(.055+speed()*T,0.,LEVEL)+vec3(cos(b),sin(b),0.)*.02+v*t-vec3(0.,0.,4.9*t*t); vec3 vel=aim(v-vec3(0.,0.,9.8*t)); p=put(l); vec3 e=cameraPosition-p; float D=length(e); e/=D; vec3 s=normalize(vel-e*dot(vel,e)), z=normalize(cross(s,e)); float size=max((.0016+.0040*THICK*pow(hash(vec2(id*3.,k)),3.))*(1.-.4*f),D*uPix*.42);
    p+=s*position.y*(size+length(vel)*.0035)+z*position.x*size; n=e; vT=position.xy; vC=vec4(l.z,smoothstep(15.,9.,D),0.,0.); if(D>15.||l.z<LEVEL) p=vec3(0.,-1e4,0.);
  #elif KIND==3
    // wet stone: the streak under the spout, and the rim of the basin
    vec3 l=position.z<.5?vec3(.030,position.x*(.10+.26*(1.-position.y))+.0,mix(.03,more.x+.015,position.y)):vec3(position.y,position.x,.186); p=put(l); n=position.z<.5?aim(vec3(1.,0.,0.)):vec3(0.,1.,0.); vT=position.xy; vC=vec4(l,position.z);
  #else
    p=vec3(position.x,position.z,-position.y); vT=more.xy;
  #endif
  vP=p; vL=p; vN=n; vec4 q_=viewMatrix*vec4(p,1.); vDeep=-q_.z; gl_Position=projectionMatrix*q_; }`;
const FRAG = `
in float vDeep; uniform sampler2D tDepth, tIn; uniform vec2 uPx, uNF; uniform float uTime;
float lin(vec2 p){ float d=textureLod(tDepth,p,0.).r*2.-1.; return 2.*uNF.x*uNF.y/(uNF.y+uNF.x-d*(uNF.y-uNF.x)); }
float glint(vec3 N, vec3 E, float a){ vec3 H=normalize(E+uSun); float h=max(dot(N,H),0.), d=h*h*(a-1.)+1.; return a/(3.1416*d*d)*(.02+.98*pow(1.-clamp(dot(H,E),0.,1.),5.)); }
void main(){
  vec2 u=gl_FragCoord.xy*uPx; float back=lin(u); if(back<vDeep-.012-.003*vDeep) discard; vec3 E=cameraPosition-vP; float far=length(E); E/=far; float px=far*uPx.y*1.3, sh=max(0.,shadow(vP,uSun)); vec4 F=fall(vP,vec3(0.,1.,0.)); vec3 sky=F.rgb, lit=uSunCol*sh*.55+sky; vec3 N=normalize(vN), col; float a=1.;
  #if KIND==0
    if(dot(N,E)<0.) N=-N; float q=vC.x*34., s=vT.x*9.; float n1=vnoise(vec2(s,q)), n2=vnoise(vec2(s*2.3+5.,q*2.1)); vec3 A=normalize(cross(N,vec3(0.,1.,0.))+1e-4); N=normalize(N+A*(n1-.5)*1.3+vec3(0.,1.,0.)*(n2-.5)*.9); float nv=max(dot(N,E),0.), fr=.03+.97*pow(max(1.-nv,0.),4.);
    vec2 v=clamp(u+vec2(dot(N,vec3(viewMatrix[0].x,viewMatrix[1].x,viewMatrix[2].x)),dot(N,vec3(viewMatrix[0].y,viewMatrix[1].y,viewMatrix[2].y)))*.035/max(vDeep,.5),uPx,1.-uPx); vec3 R=reflect(-E,N); col=textureLod(tIn,v,0.).rgb*vec3(.86,.93,.94); col=mix(col,mix(sky*1.1,skyBase(normalize(vec3(R.x,abs(R.y)+.05,R.z))),clamp(F.a*1.4,0.,1.)),fr*.8);
    float air=smoothstep(.30,1.05,vC.y+.55*(n2-.5)+.25*(n1-.5)); col=mix(col,vec3(.86,.91,.93)*lit*.62,air*.72); col+=uSunCol*sh*min(6.,glint(N,E,.012)*.35)+sky*pow(n1*n2*1.9,5.)*.9; a=smoothstep(0.,.10,nv+.05)*(1.-.35*air*step(.72,n2)*step(.5,vC.y));
  #elif KIND==2
    float r=length(vT*vec2(1.,1.)); if(r>1.) discard; a=(1.-r*r)*.75*vC.y; col=mix(vec3(.75,.84,.88)*lit*.8,uSunCol*sh,.35*step(r,.4));
  #elif KIND==3
    { float edge, k; if(vC.w<.5){ float y=vT.y, x=abs(vT.x), w=vnoise(vec2(vC.y*26.,vC.z*3.))*.6+vnoise(vec2(vC.y*70.,vC.z*9.))*.4; edge=smoothstep(1.,.45,x+.55*(w-.5)); k=edge*smoothstep(1.02,.93,y); float run=smoothstep(.55,.8,vnoise(vec2(vC.y*55.,vC.z*7.+uTime*2.6)))*edge*smoothstep(.9,.2,x); vec3 n=normalize(N+vec3(vnoise(vP.xy*90.)-.5,vnoise(vP.zy*90.+uTime*1.5)-.5,vnoise(vP.yz*70.)-.5)*.5); col=vec3(.040,.026,.012)*lit*k+(uSunCol*sh*min(4.,glint(n,E,.03)*.5)+sky*.10*run)*k; a=k*.66; }
      else { float w=vnoise(vC.xy*7.+vR)*.6+vnoise(vC.xy*23.)*.4; k=smoothstep(.34,.62,w+.22*(1.-abs(vC.y)))*.55; vec3 n=normalize(N+vec3(vnoise(vC.xy*60.)-.5,0.,vnoise(vC.yx*60.+4.)-.5)*.35); col=uSunCol*sh*min(4.,glint(n,E,.04)*.4)*k; a=k; } }
  #else
    float thick=max(0.,back-vDeep), deep=thick*max(E.y,.05), foam=0.; vec3 g; 
    #if KIND==1
      vec2 q=vT-vC.xy; float r=length(q)+1e-4; vec2 d=q/r; float w=0., ph=vnoise(vT*9.+uTime*.8)*2.2; g=vec3(0.); for(int i=0;i<4;i++){ float k=38.+23.*float(i), am=(.34-.05*float(i))*exp(-r*(2.2+1.1*float(i)))*smoothstep(2.4,.8,px*k); g.xy+=d*cos(k*r-uTime*(9.+4.*float(i))+ph*(1.+.3*float(i)))*am; }
      g.xy+=(vec2(vnoise(vT*13.+uTime*1.9),vnoise(vT*13.+31.-uTime*1.7))-.5)*mix(.16,.75,exp(-r*4.5)); float bub=vnoise(vT*58.+vec2(uTime*2.7,-uTime*2.1))*.55+vnoise(vT*121.-uTime*3.1)*.45, ring=vnoise(vec2(atan(q.y,q.x)*2.,uTime*3.))*.05; foam=smoothstep(.17+ring,.015,r)*smoothstep(.30,.62,bub)+.55*smoothstep(.34,.10,r)*smoothstep(.60,.78,bub); float cs=cos(vC.z), sn=sin(vC.z); g.xy=vec2(g.x*cs-g.y*sn,g.x*sn+g.y*cs); N=normalize(vec3(-g.x*.42,1.,g.y*.42));
    #else
      float t=uTime*1.15; vec2 q=vec2(vT.x-t*(1.-.35*vT.y*vT.y),vT.y*.35); float e=.02; 
      #define RUN(v) (vnoise((v)*vec2(9.,14.))*.6+vnoise((v)*vec2(23.,31.)+t)*.4)
      float h0=RUN(q); g=vec3((RUN(q+vec2(e,0.))-h0)/e,(RUN(q+vec2(0.,e))-h0)/e,0.)*.028*smoothstep(.03,.006,px); N=normalize(vec3(-g.x,1.,g.y)); foam=.45*smoothstep(.66,.82,h0)*smoothstep(.02,.006,px);
    #endif
    if(dot(N,E)<.03) N=normalize(N+E*.05); float nv=max(dot(N,E),0.), fr=.02+.98*pow(max(1.-nv,0.),5.); vec2 v=clamp(u+vec2(N.x,N.z)*.06*min(1.,thick*8.)/max(vDeep,.6),uPx,1.-uPx); if(lin(v)<vDeep) v=u; vec3 bed=textureLod(tIn,v,0.).rgb*mix(vec3(1.),vec3(.60,.72,.66),smoothstep(0.,.10,deep)); vec3 R=reflect(-E,N); R.y=abs(R.y)+.02; col=mix(bed,mix(sky*.9,skyBase(normalize(R)),clamp(F.a*1.3,0.,1.)),fr);
    col+=uSunCol*sh*min(7.,glint(N,E,.006)*.30); col=mix(col,vec3(.86,.90,.91)*lit*.66,clamp(foam,0.,.9)); a=smoothstep(0.,.012,thick);
    #if KIND==1
      if(vC.w>0.) a*=clamp(foam*1.2+.7*smoothstep(.62,.12,length(vT-vC.xy)),0.,1.)*smoothstep(.70,.40,length(vT-vC.xy)); // open water: the rings die away in it
    #endif
  #endif
  #if KIND==3
    oC=vec4(haze(max(col,0.),cameraPosition,vP,1.)*step(.001,a),a);
  #else
    oC=vec4(haze(max(col,0.),cameraPosition,vP,1.)*a,a);
  #endif
}`;
export class Falls {
  constructor(view, nav, header, noise) {
    this.view = view; this.list = nav.falls; this.live = new THREE.Scene(); this.uniforms = { uTime: { value: 7 }, uPix: { value: .001 }, tIn: { value: null } }; const T = view.touch, base = { ...view.shared, ...view.behind, ...this.uniforms };
    const mat = kind => new THREE.ShaderMaterial({ glslVersion: G, vertexShader: VERT.replace('NOISE', noise), fragmentShader: header + FRAG, defines: { KIND: kind, SOFT: 3, LITE: 1 }, uniforms: base, side: THREE.DoubleSide, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor });
    const many = (pos, idx, kind, order) => { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); const L = kind === 3 ? this.list.filter(f => !f[5]) : this.list; if (!L.length) return; g.setAttribute('seat', new THREE.InstancedBufferAttribute(new Float32Array(L.flatMap(f => f.slice(0, 4))), 4)); g.setAttribute('more', new THREE.InstancedBufferAttribute(new Float32Array(L.flatMap((f, i) => [f[4], i * 1.37 + .5, f[5] || 0])), 3)); g.instanceCount = L.length; const m = new THREE.Mesh(g, mat(kind)); m.frustumCulled = false; m.matrixAutoUpdate = false; m.renderOrder = order; this.live.add(m); };
    const grid = (nu, nv, at) => { const p = [], i = []; for (let b = 0; b <= nv; b++) for (let a = 0; a <= nu; a++) p.push(...at(a / nu, b / nv)); for (let b = 0; b < nv; b++) for (let a = 0; a < nu; a++) { const k = b * (nu + 1) + a; i.push(k, k + 1, k + nu + 2, k, k + nu + 2, k + nu + 1); } return [p, i]; };
    { const [p, i] = grid(2, 6, (a, b) => [a * 2 - 1, b, 0]), [q, j] = grid(8, 2, (a, b) => [(a * 2 - 1) * .82, .70 + .26 * b, 1]), n = p.length / 3; many([...p, ...q], [...i, ...j.map(v => v + n)], 3, 0); }
    many(...grid(1, 1, (a, b) => [-.03 + .76 * a, (b * 2 - 1) * .82, 0]), 1, 1); many(...grid(T ? 10 : 14, T ? 26 : 44, (a, b) => [a, b, 0]), 0, 3);
    { const p = [], i = [], N = T ? 26 : 60; for (let k = 0; k < N; k++) { const n = p.length / 3; p.push(-1, -1, k, 1, -1, k, 1, 1, k, -1, 1, k); i.push(n, n + 1, n + 2, n, n + 2, n + 3); } many(p, i, 2, 4); }
    if (nav.rills?.length) { const p = [], t = [], s = [], i = []; for (const L of nav.rills) { let run = 0; L.forEach((q, k) => { const a = L[Math.max(0, k - 1)], b = L[Math.min(L.length - 1, k + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / l * .078, ny = (b[0] - a[0]) / l * .078; if (k) run += Math.hypot(q[0] - L[k - 1][0], q[1] - L[k - 1][1], q[2] - L[k - 1][2]); const n = p.length / 3; for (const o of [-1, 1]) { p.push(q[0] + nx * o, q[1] + ny * o, q[2] + .012); t.push(run, o, 0); s.push(0, 0, 0, 0); } if (k) i.push(n - 2, n - 1, n + 1, n - 2, n + 1, n); }); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('more', new THREE.Float32BufferAttribute(t, 3)); g.setAttribute('seat', new THREE.Float32BufferAttribute(s, 4)); g.setIndex(i); const m = new THREE.Mesh(g, mat(4)); m.frustumCulled = false; m.matrixAutoUpdate = false; m.renderOrder = 2; this.live.add(m); }
  }
  // Sets the clock; returns whether any water is near and in sight, so that nothing is spent on it elsewhere.
  step(c, time, below) {
    const U = this.uniforms, f = new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse)), s = new THREE.Sphere(new THREE.Vector3(), 2.2); U.uTime.value = time; U.tIn.value = below; U.uPix.value = 2 * Math.tan(c.fov * Math.PI / 360) / this.view.h;
    return this.list.some(([x, y, z]) => { s.center.set(x, z + .6, -y); return s.center.distanceTo(c.position) < NEAR && f.intersectsSphere(s); });
  }
}
