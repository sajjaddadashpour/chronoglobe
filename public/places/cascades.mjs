// Waterfalls: broad sheets that leave a lip clear and green, tear as they gather speed and strike white, with foam that spreads on the pool, drops and
// drifting mist. A place names them in its walking map, `nav.cascades`: [x, y, z of the lip, z of the water below, direction, width, speed at the lip],
// and, where a stone stands in the fall, how far below the lip, how far across, half its width and how far it throws the water out.
// Small spouts and their basins are in falls.mjs. Nothing is downloaded, and only falls that are near enough and in sight are drawn, far ones first.
// The pattern belongs to the water, not to the place: every point remembers when it left the lip, so streaks stretch as they fall, as real ones do.
import * as THREE from 'three';
const G = THREE.GLSL3;
// What falling and rushing water does to the things around it: rock near a fall is dark, slick and mossy, its pool is torn, white and full of air at the foot
// and rings run out from there; round stones the foam gathers. `nav.washes` ([x, y, z of the water, direction, width, force]) names rushing water without a fall.
// One small picture says for every spot which fall is the nearest (W by W), and two more rows hold their measures.
const W = 256;
export const WASH = `
uniform highp sampler2D tWash; uniform vec4 uWashBox; uniform float uWashT;
bool washAt(vec2 p, out vec4 A, out vec4 B){ vec2 q=(p-uWashBox.xy)*uWashBox.zw; if(any(lessThan(q,vec2(0.)))||any(greaterThanEqual(q,vec2(1.)))) return false; int i=int(texelFetch(tWash,ivec2(q*${W}.),0).r+.5); if(i<0) return false; A=texelFetch(tWash,ivec2(i,${W}),0); B=texelFetch(tWash,ivec2(i,${W + 1}),0); return true; }`;
// A: x, z in the world, the pool, the lip. B: direction, half the width, how far the water is thrown.
export const WASH_ROCK = `
    { vec4 A, B; if(far<260.&&washAt(vP.xz,A,B)){ vec2 r=vP.xz-A.xy; float al=dot(r,B.xy), ac=max(abs(dot(r,vec2(-B.y,B.x)))-B.z,0.), H=A.w-A.z, y=vP.y-A.z, n1=vnoise(vec2(vP.x+vP.z*.5+vP.y*.2,vP.y*.6+vP.z*.8-vP.x*.4)*1.7), n2=vnoise(vec2(vP.x*.8-vP.z*.6,vP.y+vP.x*.6+vP.z*.8)*4.3+7.), out_=max(al-B.w,0.), d=length(vec2(ac,out_));
      float veil=smoothstep(1.5+.12*H,.1,ac+1.7*(n1-.5)+.5*(n2-.5)+max(-al-1.6,0.)*2.+out_*.8)*smoothstep(H+.30,H-.05,y), spray=smoothstep(2.4+.7*H,.6,d+1.8*(n1-.5))*smoothstep(.5+.55*H,.05,y+.5*(n2-.5)), line=smoothstep(16.,6.,d)*smoothstep(.46,.12,y+.34*(n1-.5)), wet=clamp(max(max(veil,spray),line),0.,1.)*smoothstep(-.45,-.05,y);
      if(wet>.003){ float edge=smoothstep(.10,.55,wet)*smoothstep(1.,.70,wet*(.55+.75*n1)), green=clamp(edge*1.1+.35*veil*smoothstep(.45,.75,n2),0.,1.)*smoothstep(.30,.60,n1*.6+n2*.4)*smoothstep(-.2,.35,N0.y+.35); c*=mix(1.,.40,wet); c=mix(c,vec3(.050,.066,.020)*(.6+.9*n2),green*.72); rough=mix(rough,.20,wet*.92);
        float k=smoothstep(30.,8.,far)*wet*smoothstep(.75,.45,abs(N0.y)); if(k>.01){ vec3 T=normalize(vec3(-N0.z,0.,N0.x)+1e-4); vec2 q=vec2(dot(vP,T)*7.,vP.y*1.5+uWashT*2.1); float f0=vnoise(q)*.6+vnoise(q*2.7)*.4; N=normalize(N+T*(vnoise(q+vec2(.35,0.))-vnoise(q-vec2(.35,0.)))*.55*k+vec3(0.,1.,0.)*(f0-.5)*.25*k); } } } }`;
export const WASH_POOL = `
  float churn=0.; { vec4 A, B; if(far<420.&&washAt(vP.xz,A,B)&&abs(vP.y-A.z)<1.2){ vec2 r=vP.xz-A.xy, side=vec2(-B.y,B.x); float al=dot(r,B.xy)-B.w, sc=dot(r,side), ac=abs(sc)-B.z, H=max(A.w-A.z,.2), go=min(1.,.25+H*.33); vec2 q=vec2(al,sign(sc)*max(ac,0.)); float d=length(q)+1e-3, D=d*(al<0.?1.7:1.), reach=1.6+.75*H+.45*B.z; vec2 w=(B.xy*q.x+side*q.y)/d;
      mat2 tw=mat2(.80,.60,-.60,.80); vec2 g1=tw*g; vec2 wob=vec2(vnoise(g1*.43+uWashT*.12)+vnoise(tw*g1*.97),vnoise(g1*.43+9.-uWashT*.10)+vnoise(tw*g1*.97+5.))*.5-.5; float over=smoothstep(3.4*reach,1.2*reach,D); float e=d+1.5*wob.x, fine=smoothstep(.55,.12,px), ring=(cos(e*4.6-uWashT*5.2)*.55*smoothstep(.40,.12,px)+cos(e*2.3-uWashT*3.6+wob.y*5.)*.45*fine), amp=.34*go*exp(-D/(reach*1.5))*smoothstep(0.,.5,d)*over; vec2 t1=vec2(0.); { float fq=1.9, dr_=.7, am=.5; for(int i=0;i<6;i++){ vec2 k_=vec2(cos(dr_),sin(dr_)); float x_=dot(k_,g+wob*1.3)*fq-uWashT*sqrt(fq)*2.1+float(i)*2.3; t1+=k_*cos(x_+.6*sin(x_*.37+wob.y*4.))*am*smoothstep(1.4,.3,px*fq); fq*=1.62; am*=.72; dr_+=2.399; } t1*=.34; } vec2 push=w*ring*amp+t1*1.2*go*exp(-D/reach)*fine*over; N=normalize(N+vec3(push.x,0.,push.y)); lost=min(1.,lost+.5*exp(-D/reach)*(1.-fine));
      // foam: it boils at the foot, leaves in rags that the current carries off, and hangs round every stone
      float ph=uWashT*.32, p1=fract(ph), p2=fract(ph+.5); vec2 f=g+wob*.6; vec2 dr=vec2(w.x,-w.y)*(.5+1.1*go);
      #define RAG(o) (1.-smoothstep(.02,.32,abs(vnoise((f-dr*(o)*2.4)*1.25+3.)*.52+vnoise((f-dr*(o)*2.4)*3.4+uWashT*.12)*.30+vnoise((f-dr*(o)*2.4)*9.)*.18-.5)*2.1))
      float rag=mix(RAG(p1),RAG(p2),abs(p1*2.-1.)); float boil=vnoise(g*4.3+vec2(uWashT*1.9,-uWashT*1.5))*.55+vnoise(g*11.-uWashT*2.7)*.45, close=exp(-D*1.15/(.5+.45*H)), touch=smoothstep(.55,.02,deep+.45*(boil-.45))*exp(-max(d-1.,0.)/(reach*2.2)); churn=clamp(go*exp(-D/(reach*.8)),0.,1.);
      foam=max(foam,max(max(smoothstep(.30,.62,boil*.6+close*.75)*close*1.1,rag*smoothstep(.10,.75,churn)*.66),touch*(.35+.65*boil)*(.45+.55*go))); foam=clamp(foam,0.,1.); } }`;
// The picture for one place and time.
export function washes(nav) {
  const L = [...(nav.cascades || []).map(f => [f[0], f[1], f[3], f[2], f[4], f[5] / 2, f[6] * Math.sqrt(2 * Math.max(.05, f[2] - f[3]) / 9.8)]), ...(nav.washes || []).map(f => [f[0], f[1], f[2], f[2] + f[5], f[3], f[4] / 2, 0])], M = 26, xs = L.map(f => f[0]), zs = L.map(f => -f[1]), x0 = Math.min(...xs) - M, z0 = Math.min(...zs) - M, w = Math.max(...xs) + M - x0, h = Math.max(...zs) + M - z0, D = new Float32Array(W * (W + 2) * 4);
  for (let j = 0; j < W; j++) for (let i = 0; i < W; i++) { const x = x0 + (i + .5) / W * w, z = z0 + (j + .5) / W * h; let best = 40, k = -1; L.forEach((f, n) => { const c = Math.cos(f[4]), s = -Math.sin(f[4]), dx = x - f[0], dz = z + f[1], d = Math.hypot(Math.max(0, Math.abs(-dx * s + dz * c) - f[5]), dx * c + dz * s); if (d < best) { best = d; k = n; } }); D[(j * W + i) * 4] = k; }
  L.forEach((f, n) => { D.set([f[0], -f[1], f[2], f[3]], (W * W + n) * 4); D.set([Math.cos(f[4]), -Math.sin(f[4]), f[5], f[6]], (W * (W + 1) + n) * 4); });
  const t = new THREE.DataTexture(D, W, W + 2, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; return { t, box: [x0, z0, 1 / w, 1 / h] };
}
const VERT = `
in vec4 seat; in vec4 more; in vec4 rock; flat out vec4 vK; out vec3 vP, vN, vL; out vec4 vC; out float vDeep; flat out float vR; flat out vec2 vTurn; out vec2 vT; flat out vec4 vF; uniform float uTime, uPix;
NOISE
vec3 put(vec3 l){ float c=cos(seat.w), s=sin(seat.w); return vec3(seat.x+l.x*c-l.y*s, seat.z+l.z, -(seat.y+l.x*s+l.y*c)); }
vec3 aim(vec3 l){ float c=cos(seat.w), s=sin(seat.w); return vec3(l.x*c-l.y*s, l.z, -(l.x*s+l.y*c)); }
void main(){
  float H=max(.2,seat.z-more.x), W=more.y, V=more.z, T=sqrt(2.*H/9.8); vR=more.w; vTurn=vec2(1.,0.); vT=vec2(0.); vC=vec4(0.); vF=vec4(H,W,V,T); vK=rock; vec3 p, n=vec3(0.,1.,0.);
  #if KIND==0
    // the sheet, twice: a torn veil in front and the body of the water behind it
    float u=position.x*2.-1., t=position.y, lay=position.z, s=max(0.,(t-.10)/.90), Q=T*s*(1.+.03*lay), run=t<.10?(t/.10-1.)*.7:V*Q, born=uTime-(t<.10?run/V:Q)+lay*3.7, side=u*W*.5;
    float open=1.-.10*smoothstep(0.,.3,s)+.20*s*s, w1=vnoise(vec2(side*1.1+vR*7.,born*1.7)), w2=vnoise(vec2(side*2.9+vR*3.,born*4.3)); float lump=((w1-.45)*.55+(w2-.5)*.32)*smoothstep(0.,.45,s)*min(1.,H*.34);
    float drop=4.9*Q*Q, kick=0., part=0.;
    if(rock.z>0.){ float du=(side-rock.y)/rock.z, dz=drop-rock.x; kick=exp(-du*du*1.6)*rock.w*(dz<0.?smoothstep(-.55,.05,dz):exp(-dz*.55)); part=du*exp(-du*du*.9)*rock.z*.55*(dz<0.?0.:1.-exp(-dz*2.2)); } // a stone stands in the way: the water leaps over it and goes round it
    { float g=(vnoise(vec2(side*.55+vR*5.,2.))-.3)*H*.5+H*.25, dz=drop-g; kick+=.16*smoothstep(-.10,.08,dz)*exp(-max(dz,0.)*1.1)*step(1.4,H); } // an edge of the rock behind throws it out a little
    vec3 l=vec3(run+lump+kick+(lay<.5?.05:-.07)*smoothstep(0.,.3,s),side*open+part+(vnoise(vec2(born*2.1,vR+lay))-.5)*.22*s,-4.9*Q*Q-(1.-lay)*0.-.07*u*u*(1.-s)-lay*.05*(1.-s)); p=put(l); n=aim(normalize(vec3(1.,u*.35,V/max(.6,9.8*Q)))); if(t<.10) n=vec3(0.,1.,0.); vT=vec2(side,s); vC=vec4(born,u,lay,min(1.,t/.10));
  #elif KIND==1
    float R=.9+W*.62+.20*H; vec3 l=vec3(V*T+position.x*R*1.15+R*.12,position.y*(R*.55+W*.5),-H+.035); p=put(l); vT=vec2(l.x-V*T,l.y); vC=vec4(R,0.,0.,0.);
  #elif KIND==2
    // drops thrown up where the sheet strikes
    float id=position.z, r0=hash(vec2(id,vR)), cyc=uTime*(1.1+.9*r0)+r0*9., k=floor(cyc), f=fract(cyc); vec2 q=vec2(hash(vec2(id+k*.37,vR+k)),hash(vec2(k+id*1.7,id+vR*2.))); float up=(.8+2.2*q.x*q.x)*min(1.5,.35+H*.28), out_=.3+1.6*q.y*q.y, b=6.2832*hash(vec2(q.y*91.,q.x*57.)), t=f*(2.*up/9.8+.03);
    vec3 v=vec3(cos(b)*out_+.4,sin(b)*out_,up), l=vec3(V*T+(q.x-.5)*.3,(hash(vec2(q.x*77.,id))-.5)*W*1.05,-H)+v*t-vec3(0.,0.,4.9*t*t); vec3 vel=aim(v-vec3(0.,0.,9.8*t)); p=put(l); vec3 e=cameraPosition-p; float D=length(e); e/=D; vec3 s=normalize(vel-e*dot(vel,e)), z=normalize(cross(s,e)); float size=max((.003+.012*pow(hash(vec2(id*3.,k)),3.))*(1.-.4*f),D*uPix*.40);
    p+=s*position.y*(size+length(vel)*.006)+z*position.x*size; n=e; vT=position.xy; vC=vec4(0.,smoothstep(42.,20.,D),0.,0.); if(D>42.) p=vec3(0.,-1e4,0.);
  #else
    // mist: soft puffs that swell, climb and drift away
    float id=position.z, r0=hash(vec2(id*1.3,vR)), cyc=uTime*(.16+.14*r0)+r0*7., k=floor(cyc), f=fract(cyc); vec2 q=vec2(hash(vec2(id+k*.7,vR+3.)),hash(vec2(k*1.3+id,vR*5.))); float big=min(1.6,.42+.16*H)*(.65+.35*min(2.,W*.6)), size=big*(.45+1.25*sqrt(f)); vec3 l=vec3(V*T+.1+(.5+1.3*q.y)*f*big*1.5,(q.x-.5)*(W*1.1+f*big),-H+size*.30+f*big*(.5+1.1*q.x)); p=put(l); p.x+=f*f*big*.7;
    vec3 e=normalize(cameraPosition-p), s=normalize(cross(vec3(0.,1.,0.),e)), z=cross(e,s); float a=q.y*6.28+f*.5; p+=(s*(position.x*cos(a)-position.y*sin(a))+z*(position.x*sin(a)+position.y*cos(a)))*size; n=e; vT=position.xy; vC=vec4(q*9.,f,min(1.,.30+H*.20)*smoothstep(0.,.12,f)*(1.-f)*(1.-f));
  #endif
  vP=p; vL=p; vN=n; vec4 q_=viewMatrix*vec4(p,1.); vDeep=-q_.z; gl_Position=projectionMatrix*q_; }`;
const FRAG = `
in float vDeep; flat in vec4 vF, vK; uniform sampler2D tDepth, tIn; uniform vec2 uPx, uNF; uniform float uTime;
float lin(vec2 p){ float d=textureLod(tDepth,p,0.).r*2.-1.; return 2.*uNF.x*uNF.y/(uNF.y+uNF.x-d*(uNF.y-uNF.x)); }
float glint(vec3 N, vec3 E, float a){ vec3 H=normalize(E+uSun); float h=max(dot(N,H),0.), d=h*h*(a-1.)+1.; return a/(3.1416*d*d)*(.02+.98*pow(max(1.-dot(H,E),0.),5.)); }
void main(){
  vec2 u=gl_FragCoord.xy*uPx; float back=lin(u); if(back<vDeep-.03-.004*vDeep) discard; vec3 E=cameraPosition-vP; float far=length(E); E/=far; float px=far*uPx.y*1.3, sh=max(0.,shadow(vP,uSun)); vec4 F=fall(vP,vec3(0.,1.,0.)); vec3 sky=F.rgb, N=normalize(vN), col; float a=1.;
  #if KIND==0
    if(dot(N,E)<0.) N=-N; float s=vT.y, x=vT.x+vR*5., b=vC.x, body=vC.z, f2=smoothstep(.14,.03,px), f3=smoothstep(.05,.012,px);
    float tear=(vnoise(vec2(x*2.3,b*2.2))-.5)*.5; x+=tear*(.35+s*.5); b+=(vnoise(vec2(x*3.7+11.,b*3.1))-.5)*.12; float n1=vnoise(vec2(x*2.6,b*4.2)), n2=mix(.5,vnoise(vec2(x*7.5+3.,b*11.)),f2), n3=mix(.5,vnoise(vec2(x*21.,b*23.)),f3), soft=smoothstep(.02,.9,s*vF.x), D=.5+(n1*.46+n2*.32+n3*.22-.5)*mix(.25,1.,soft);
    float gx=mix(.5,vnoise(vec2(x*7.5+3.35,b*11.)),f2)-n2, gy=mix(.5,vnoise(vec2(x*7.5+3.,b*11.+.4)),f2)-n2; vec3 A=normalize(cross(vec3(0.,1.,0.),N)+1e-4); N=normalize(N-A*gx*(.35+2.2*soft)+vec3(0.,1.,0.)*gy*(.2+1.3*soft));
    float drop=s*s*vF.x, air=smoothstep(.10,1.15,drop+1.1*(D-.5)+.5*(n1-.5)), rim=1.-abs(vC.y), hole=mix(-.2,.46+.10*body*0.,smoothstep(.25,3.2,drop)); a=smoothstep(hole-.10,hole+.16,D+.18*body)*smoothstep(0.,.10+.10*s,rim+(n2-.5)*.30*smoothstep(0.,.2,s)); a*=mix(.96,.80,body*air);
    if(vK.z>0.){ float du=(vT.x-vK.y)/vK.z, q=s*s*vF.x-vK.x; float shade=smoothstep(1.,.35,abs(du)+.35*(n2-.5))*smoothstep(-.02,.18,q)*smoothstep(1.5+vK.z,.25,q+.6*(n1-.5)); a*=1.-.93*shade; air=max(air,smoothstep(.45,.0,abs(q+.10))*smoothstep(1.5,.6,abs(du))*(.5+.6*n2)); }
    a*=smoothstep(0.,.9,vC.w)*mix(smoothstep(0.,.35,rim*vF.y*.5),1.,smoothstep(0.,.1,s)); a*=smoothstep(.0,.16+.35*s,rim*vF.y*.5+(n1-.5)*1.1*s+.10); // the sides fray a*=smoothstep(1.03,.97,s+.05*(n2-.5));
    float nv=max(dot(N,E),0.), fr=.03+.42*pow(max(1.-nv,0.),5.); vec2 v=clamp(u+N.xy*.03/max(vDeep,1.),uPx,1.-uPx); vec3 R=reflect(-E,N), deep=uSunCol*vec3(.018,.075,.062)*(.25+.75*sh)+sky*vec3(.05,.17,.145); vec3 clear=mix(textureLod(tIn,v,0.).rgb*vec3(.55,.74,.70),deep,mix(.10,.55,smoothstep(.0,.5,drop))); clear=mix(clear,mix(sky,skyBase(normalize(vec3(R.x,abs(R.y)+.05,R.z))),clamp(F.a*1.4,0.,1.)),fr*.85)+uSunCol*sh*min(5.,glint(N,E,.02)*.4);
    float wrap=clamp(dot(N,uSun)*.62+.38,0.,1.), thru=pow(max(dot(-E,uSun),0.),3.)*.5, core=mix(.40,1.,smoothstep(.22,.72,D)); vec3 white=vec3(.88,.93,.95)*(uSunCol*sh*(wrap+thru)*.40*mix(.55,1.05,core)+sky*.82*mix(.60,1.,core)); white=mix(white,white*vec3(.74,.92,.92),(1.-core)*.7); col=mix(clear,white,air);
  #elif KIND==1
    float R=vC.x, r=length(vT*vec2(1.,.92/(.55+.5*vF.y/R)))/R, cr=abs(vT.y)-vF.y*.42; vec2 near=vec2(vT.x,vT.y-clamp(vT.y,-vF.y*.42,vF.y*.42)); float d=length(near)+1e-3; vec2 w=near/d; float ph=uTime*.42+vR, f1=fract(ph), f2=fract(ph+.5); 
    #define LACE(o) (1.-smoothstep(.0,.30,abs(vnoise((vT-w*(o)*1.5)*2.1+vR)*.55+vnoise((vT-w*(o)*1.5)*5.3+uTime*.25)*.30+vnoise((vT-w*(o)*1.5)*13.)*.15-.5)*2.4))
    float lace=mix(LACE(f1),LACE(f2),abs(f1*2.-1.)), boil=vnoise(vT*4.+vec2(uTime*2.1,-uTime*1.7))*.55+vnoise(vT*11.-uTime*2.9)*.45, reach=.55*R, close=smoothstep(.55+.10*vF.x,.05,d+.35*(boil-.5)); float foam=max(close*smoothstep(.18,.55,boil+.30*close),lace*smoothstep(R*.95,R*.12,d)*.75); a=foam*smoothstep(1.,.82,max(abs(vT.x-R*.12)/(R*1.15),abs(vT.y)/(R*.55+vF.y*.5)));
    vec3 g=normalize(vec3(boil-.5+w.x*.2,1.3,lace-.5)); col=vec3(.86,.91,.92)*(uSunCol*sh*(.30+.30*max(dot(g,uSun),0.))+sky*.85)*(.72+.34*boil); a*=.94;
  #elif KIND==2
    float r=length(vT); if(r>1.) discard; a=(1.-r*r)*.8*vC.y; col=vec3(.86,.93,.95)*(uSunCol*sh*.42+sky*.9);
  #else
    float r=length(vT); if(r>1.) discard; float n=vnoise(vT*1.7+vC.xy+uTime*.10)*.6+vnoise(vT*4.1+vC.yx-uTime*.16)*.4; a=pow(max(1.-r*r,0.),1.6)*smoothstep(.22,.80,n+.18*(1.-r))*vC.w*.30; a*=smoothstep(0.,.9,back-vDeep)*smoothstep(.4,2.2,vDeep); float ph=.36+.55*pow(max(dot(-E,uSun),0.),4.); col=vec3(.93,.96,.98)*(uSunCol*sh*ph+sky*.92);
  #endif
  if(a<.004) discard; oC=vec4(haze(max(col,0.),cameraPosition,vP,1.)*a,a); }`;
export class Cascades {
  constructor(view, nav, header, noise) {
    this.view = view; this.list = nav.cascades.map((f, i) => ({ f, seed: i * 1.37 % 17 + .5, c: new THREE.Vector3(f[0] + Math.cos(f[4]) * .5, (f[2] + f[3]) / 2, -(f[1] + Math.sin(f[4]) * .5)), r: Math.hypot(f[2] - f[3], f[5]) / 2 + 2.5 })); this.live = new THREE.Scene(); this.uniforms = { uTime: { value: 7 }, uPix: { value: .001 }, tIn: { value: null } }; const T = view.touch, base = { ...view.shared, ...view.behind, ...this.uniforms }, N = this.list.length;
    const mat = kind => new THREE.ShaderMaterial({ glslVersion: G, vertexShader: VERT.replace('NOISE', noise), fragmentShader: header + FRAG, defines: { KIND: kind, SOFT: 3, LITE: 1 }, uniforms: base, side: THREE.DoubleSide, transparent: true, depthWrite: false, depthTest: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor });
    this.sets = []; const many = (pos, idx, kind, order, reach) => { const g = new THREE.InstancedBufferGeometry(), seat = new THREE.InstancedBufferAttribute(new Float32Array(N * 4), 4), more = new THREE.InstancedBufferAttribute(new Float32Array(N * 4), 4), rock = new THREE.InstancedBufferAttribute(new Float32Array(N * 4), 4); for (const q of [seat, more, rock]) q.setUsage(THREE.DynamicDrawUsage); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.setAttribute('seat', seat); g.setAttribute('more', more); g.setAttribute('rock', rock); g.instanceCount = 0; const m = new THREE.Mesh(g, mat(kind)); m.frustumCulled = false; m.matrixAutoUpdate = false; m.renderOrder = order; this.live.add(m); this.sets.push({ g, seat, more, rock, reach }); };
    const grid = (nu, nv, at, p = [], i = []) => { const k0 = p.length / 3; for (let b = 0; b <= nv; b++) for (let a = 0; a <= nu; a++) p.push(...at(a / nu, b / nv)); for (let b = 0; b < nv; b++) for (let a = 0; a < nu; a++) { const k = k0 + b * (nu + 1) + a; i.push(k, k + 1, k + nu + 2, k, k + nu + 2, k + nu + 1); } return [p, i]; };
    const cards = n => { const p = [], i = []; for (let k = 0; k < n; k++) { const q = p.length / 3; p.push(-1, -1, k, 1, -1, k, 1, 1, k, -1, 1, k); i.push(q, q + 1, q + 2, q, q + 2, q + 3); } return [p, i]; };
    many(...grid(1, 1, (a, b) => [a * 2 - 1, b * 2 - 1, 0]), 1, 0, 160); { const [nu, nv] = T ? [10, 18] : [18, 32], A = grid(nu, nv, (a, b) => [a, b, 1]); many(...grid(nu, nv, (a, b) => [a, b, 0], ...A), 0, 1, 420); } many(...cards(T ? 34 : 90), 2, 2, 42); many(...cards(T ? 6 : 13), 3, 3, 200);
  }
  // Sets the clock and picks the falls to draw; returns whether there are any.
  step(c, time, below) {
    const U = this.uniforms, f = new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse)), s = new THREE.Sphere(); U.uTime.value = time; U.tIn.value = below; U.uPix.value = 2 * Math.tan(c.fov * Math.PI / 360) / this.view.h;
    const seen = this.list.map(q => ({ q, d: q.c.distanceTo(c.position) })).filter(({ q, d }) => d < 420 && f.intersectsSphere(s.set(q.c, q.r))).sort((a, b) => b.d - a.d);
    for (const { g, seat, more, rock, reach } of this.sets) { let n = 0; for (const { q, d } of seen) if (d < reach) { const [x, y, z, to, dir, w, v, down = 0, u = 0, half = 0, out = 0] = q.f; rock.setXYZW(n, down, u, half, out); seat.setXYZW(n, x, y, z, dir); more.setXYZW(n++, to, w, v, q.seed); } g.instanceCount = n; seat.needsUpdate = more.needsUpdate = rock.needsUpdate = true; } return seen.length > 0;
  }
}
