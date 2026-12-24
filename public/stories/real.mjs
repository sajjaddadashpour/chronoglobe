// The film shots: realistic light, drawn live. Planets, molten rock, the sea floor and the young Solar System are
// computed; photographs get a slow camera move with real depth. Every shot leaves through one lens: bloom, tone and grain.
import { T } from './ink.mjs';

const NOISE = `
float hash(vec3 p){ p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return fract((p.x+p.y)*p.z); }
float hash2(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec2 hash22(vec2 p){ vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); q+=dot(q,q.yzx+33.33); return fract((q.xx+q.yz)*q.zy); }
float noise(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.-2.*f);
  return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z); }
float noise2(vec2 x){ vec2 i=floor(x), f=fract(x); f=f*f*(3.-2.*f); return mix(mix(hash2(i),hash2(i+vec2(1,0)),f.x),mix(hash2(i+vec2(0,1)),hash2(i+vec2(1,1)),f.x),f.y); }
const mat3 TURN=mat3(0.,.8,.6,-.8,.36,-.48,-.6,-.48,.64);
float fbm(vec3 p,int n){ float a=.5,s=0.; for(int i=0;i<n;i++){ s+=a*noise(p); p=TURN*p*2.03+1.7; a*=.5; } return s; }
float fbm2(vec2 p,int n){ float a=.5,s=0.; for(int i=0;i<n;i++){ s+=a*noise2(p); p=mat2(.8,.6,-.6,.8)*p*2.03+3.1; a*=.5; } return s; }
vec3 lin(vec3 c){ return pow(c,vec3(2.2)); }
vec3 heat(float h){ h=max(h,0.); return vec3(1.,.13,.012)*h*h*1.5+vec3(1.,.42,.06)*h*h*h*h*1.7; } // black, red, orange, yellow
vec3 stars(vec3 d,float px){ vec3 c=vec3(0); for(int k=0;k<2;k++){ float s=k==0?90.:190.; vec3 q=d*s, i=floor(q), f=fract(q)-.5; float h=hash(i+float(k)*7.); if(h>.965){ vec3 o=(vec3(hash(i+1.),hash(i+2.),hash(i+3.))-.5)*.6; float r=length(f-o); float m=pow(hash(i+4.),7.)*2.6+.1; c+=mix(vec3(1.,.8,.6),vec3(.7,.85,1.),hash(i+5.))*m*smoothstep(.13,.02,r); } } return c; }`;
const HEAD = `precision highp float; precision highp int; in vec2 vUv; out vec4 o; uniform vec2 uRes, uShift; uniform float uT, uFov; uniform vec3 uEye, uLook;
${NOISE}
vec3 ray(){ vec2 p=(gl_FragCoord.xy*2.-uRes)/min(uRes.x,uRes.y)-uShift; vec3 f=normalize(uLook-uEye), r=normalize(cross(f,vec3(0,1,0))), u=cross(r,f); return normalize(f+(p.x*r+p.y*u)*uFov); }
vec2 ball(vec3 e,vec3 d,float R){ float b=dot(e,d), c=dot(e,e)-R*R, h=b*b-c; if(h<0.) return vec2(1e5,-1e5); h=sqrt(h); return vec2(-b-h,-b+h); }
vec2 globe(vec3 n){ return vec2(atan(-n.z,n.x)/6.2831853+.5, asin(clamp(n.y,-1.,1.))/3.14159265+.5); }
vec4 tex(sampler2D s,vec2 u){ vec2 a=dFdx(u), b=dFdy(u); a.x-=floor(a.x+.5); b.x-=floor(b.x+.5); return textureGrad(s,u,a,b); }
// Molten ground: dark skin torn open over bright rock. x is heat, y is the height of the skin.
vec2 molten(vec3 n,float s,float t){ vec3 q=n*s; q+=1.3*vec3(fbm(q+vec3(t*.05,0,3),4),fbm(q+vec3(5,t*.04,1),4),fbm(q+vec3(9,2,-t*.05),4)); float a=fbm(q*1.6,6), b=1.-abs(fbm(q*2.7+4.,5)*2.-1.); float h=smoothstep(.50,.74,a)*.75+pow(smoothstep(.72,1.,b),3.)*.95; return vec2(h+.05*smoothstep(.35,.6,a),a); }`;

const SHOT = {
// The Earth from space. uYoung turns it back into a molten world.
earth: `uniform sampler2D uDay,uNight,uMix; uniform vec3 uSun; uniform float uSpin,uYoung,uHits;
vec3 air(vec3 e,vec3 d,float a,float b){ vec3 s=vec3(0); float st=(b-a)/14.; vec3 k=vec3(.16,.42,1.); float od=0.; for(int i=0;i<14;i++){ vec3 p=e+d*(a+st*(float(i)+.5)); float r=length(p), h=exp(-(r-1.)/.012); float m=dot(p/r,uSun); float sun=exp(-h*(2.6*exp(-max(m,-.05)*9.)+.35)*3.*k.x*0.)*smoothstep(-.16,.14,m); vec3 red=exp(-k*h*7.*exp(-max(m+.02,0.)*11.)); od+=h*st; s+=h*sun*red*exp(-k*od*9.)*st; } float mu=dot(d,uSun); return s*k*(16.*(1.+mu*mu)*.75+mix(vec3(0),vec3(7.),pow(max(mu,0.),24.))); }
void main(){ vec3 d=ray(), e=uEye; vec2 A=ball(e,d,1.075), S=ball(e,d,1.); vec3 c=stars(d,1.)*.8; float g=max(dot(d,uSun),0.); vec3 sun=vec3(1.,.86,.66)*(pow(g,5200.)*60.+pow(g,300.)*.5+pow(g,30.)*.05); c+=sun*(S.x>0.&&S.x<1e4?0.:1.);
  if(S.x>0.&&S.x<1e4){ vec3 p=e+d*S.x, n=normalize(p); float cs=cos(uSpin), sn=sin(uSpin); mat3 R=mat3(cs,0,sn,0,1,0,-sn,0,cs); vec3 m=R*n, sl=R*uSun; vec2 u=globe(m); vec3 k=tex(uMix,u).rgb; float w=.0009; 
    float hx=tex(uMix,u+vec2(w,0)).r-tex(uMix,u-vec2(w,0)).r, hy=tex(uMix,u+vec2(0,w*2.)).r-tex(uMix,u-vec2(0,w*2.)).r; vec3 ex=normalize(vec3(-m.z,0,m.x)*-1.+1e-5), ey=cross(m,ex); vec3 bn=normalize(m-(ex*hx+ey*hy)*1.6);
    float nl=dot(m,sl), bl=dot(bn,sl), day=smoothstep(-.06,.16,nl); vec3 land=lin(tex(uDay,u).rgb); land=mix(vec3(dot(land,vec3(.3,.6,.1))),land,1.18)*1.25; float sea=smoothstep(.45,.2,k.g); land=mix(land,land*vec3(.55,.75,1.1)*.8,sea);
    float cl=smoothstep(.16,.9,k.b), sh=smoothstep(.2,.9,tex(uMix,u+vec2(dot(sl,ex),-dot(sl,ey)*-2.)*.0016).b); vec3 warm=mix(vec3(1.,.42,.16),vec3(1.,.97,.92),smoothstep(-.02,.32,nl)); vec3 H=normalize(sl-R*d); float sp=(pow(max(dot(m,H),0.),420.)*1.2+pow(max(dot(m,H),0.),50.)*.16)*sea*(1.-cl);
    vec3 s=land*max(mix(nl,bl,.8),0.)*(1.-sh*.55)+sp*vec3(1.,.82,.6)*1.3*max(nl,0.); s=mix(s,vec3(.95)*(max(nl,0.)*.95+.02*day),cl); s*=warm*1.7*day; vec3 lights=lin(tex(uNight,u).rgb); s+=lights*vec3(1.,.72,.4)*3.*(1.-smoothstep(-.12,.03,nl))*(1.-cl*.7);
    if(uYoung>0.){ vec2 q=molten(m,2.6,uT); float edge=fbm(m*3.+7.,5)*.7+.15, z=smoothstep(edge-.05,edge+.05,uYoung*1.1); vec3 ro=vec3(.045,.032,.028)*(.4+q.y*1.6)*(max(nl,0.)*1.6+.05); float ht=q.x; for(int i=0;i<4;i++){ float f=float(i); vec3 at=normalize(vec3(sin(f*2.4+.6)*.8,cos(f*1.7)*.55,1.)); float tt=uHits-f*.9, r=length(m-R*at); if(tt>0.){ ht+=exp(-r*r*60./(1.+tt*2.))*3.*exp(-tt*.8)+exp(-pow((r-tt*.16)*26.,2.))*exp(-tt*1.3)*1.2; } }
      vec3 y=ro+heat(ht)*1.5; s=mix(s,y,z)+heat(exp(-pow((edge-uYoung*1.1)*16.,2.))*1.5)*step(.001,uYoung)*step(uYoung,.999); }
    c=s; }
  if(A.y>0.&&A.x<1e4){ float a=max(A.x,0.), b=(S.x>0.&&S.x<1e4)?S.x:A.y; vec3 at=air(e,d,a,b); float th=1.-uYoung; c=c*mix(vec3(1.),exp(-vec3(.1,.25,.6)*(b-a)*2.2),th)+at*th; if(uYoung>0.){ float r=length(cross(e,d)), h=exp(-abs(r-1.)*34.); c+=vec3(1.,.33,.08)*h*.75*uYoung+vec3(1.,.5,.2)*exp(-(b-a)*0.)*pow(clamp(r,0.,1.),14.)*.25*uYoung*step(r,1.); } }
  o=vec4(c,1.); }`,
// The Moon. uMare hides or shows the dark plains, uMelt turns it molten, uCut opens it up.
moon: `uniform sampler2D uMap,uNorm; uniform vec3 uSun; uniform float uSpin,uMelt,uCut,uMare,uHits,uGlow;
const vec4 SITE[5]=vec4[5](vec4(.70,.545,.46,.36),vec4(.83,.47,-.30,.23),vec4(.50,.29,-.815,.17),vec4(.86,.13,-.49,.24),vec4(.55,.31,.77,.42));
void main(){ vec3 d=ray(), e=uEye; vec3 c=stars(d,1.)*.7; vec2 S=ball(e,d,1.); float cs=cos(uSpin), sn=sin(uSpin); mat3 R=mat3(cs,0,sn,0,1,0,-sn,0,cs);
  if(S.x<1e4){ float t=S.x; vec3 p=e+d*t; bool in_=false; vec3 face=vec3(0);
    vec3 f0=normalize(uEye), r0=normalize(cross(vec3(0,1,0),f0)); 
    if(uCut>0.){ vec3 u0=cross(r0,f0)*-1.; vec3 ax[3]; for(int i=0;i<3;i++){ float q=float(i)*2.0944+.35; ax[i]=normalize(f0*.62+(r0*sin(q)+u0*cos(q))*.80); } float K=(1.-uCut)*.62; if(dot(p,ax[0])>K&&dot(p,ax[1])>K&&dot(p,ax[2])>K){ float bt=1e5; for(int i=0;i<3;i++){ float q=(K-dot(e,ax[i]))/dot(d,ax[i]); vec3 pq=e+d*q; if(q>t&&length(pq)<1.&&dot(pq,ax[(i+1)%3])>=K-1e-3&&dot(pq,ax[(i+2)%3])>=K-1e-3&&q<bt){ bt=q; face=ax[i]; } } if(bt<1e4){ p=e+d*bt; in_=true; } else { o=vec4(c,1.); return; } } }
    vec3 n=normalize(p), m=R*n; 
    if(in_){ float r=length(p); vec3 q=R*p; float melt=smoothstep(.535,.55,r); float w=fbm(q*5.+vec3(0,uT*.05,0)+fbm(q*7.,4)*1.5,5); vec3 rock=vec3(.10,.075,.06)*(.35+fbm(q*14.,5)*1.3)*(1.+.7*smoothstep(.3,.54,r)); vec3 hot=heat(.45+w*.95+smoothstep(.98,.6,r)*.10); c=mix(rock+heat(.5)*exp(-(.54-r)*26.)*.5,hot,melt); c+=heat(1.)*exp(-abs(r-.545)*90.)*.25; c*=(1.-.35*smoothstep(.985,1.,r))*(.72+.4*max(dot(face,normalize(f0+r0*.8+vec3(0,.6,0))),0.)); }
    else { vec2 u=globe(m); vec3 tx=lin(tex(uMap,u).rgb); vec3 nm=tex(uNorm,u).xyz*2.-1.; vec3 ex=normalize(vec3(m.z,0,-m.x)+1e-5), ey=cross(m,ex); ex=-ex; float rel=1.6; vec3 bn=normalize(m*nm.z+ex*nm.x*rel+ey*-nm.y*rel*-1.); vec3 sl=R*uSun; float nl=dot(m,sl), bl=max(mix(nl,dot(bn,sl),.9),0.)*smoothstep(-.03,.08,nl);
      float soft=textureLod(uMap,u,4.5).g; vec3 hi=tx*clamp(.47/pow(soft,2.2),1.,2.4); float dark=smoothstep(.60,.52,textureLod(uMap,u,3.5).g+(noise(m*30.)-.5)*.03)*smoothstep(-.2,.15,m.x); vec3 al=mix(tx,hi,(1.-uMare)); al=mix(vec3(dot(al,vec3(.33))),al,.6)*vec3(1.,.965,.92);
      vec3 s=pow(al*1.7,vec3(1.45))*bl*1.25+al*vec3(.012,.015,.022); float ht=0.;
      if(uHits>0.) for(int i=0;i<5;i++){ float tt=uHits-float(i)*.42, r=length(m-SITE[i].xyz/length(SITE[i].xyz)), z=SITE[i].w; if(tt>0.){ float rr=r+(noise(m*22.)-.5)*.05; ht+=exp(-rr*rr/(z*z*.4))*1.5*exp(-tt*1.6)+exp(-pow((rr-min(tt*1.1,1.)*z)*20.,2.))*exp(-tt*.9)*.8+exp(-pow((r-tt*.55)*12.,2.))*exp(-tt*2.2)*.5; ht=max(ht,smoothstep(.02,.4,tt)*dark*smoothstep(z*1.7,z*.9,rr)*uGlow*(.25+.75*fbm(m*18.+uT*.05,4))); s+=vec3(1.,.85,.6)*exp(-r*r*300.)*exp(-tt*5.)*20.; } }
      if(uMelt>0.){ vec2 q=molten(m,2.9,uT); vec3 y=vec3(.05,.036,.03)*(.4+q.y*1.6)*(max(nl,0.)*1.5+.06)+heat(q.x*1.05+.03)*1.4; float edge=fbm(m*3.+2.,5)*.7+.15; s=mix(s,y,smoothstep(edge-.06,edge+.06,uMelt*1.12)); }
      c=s+heat(ht); } }
  if(uMelt>0.){ float r=length(cross(e,d)); c+=vec3(1.,.36,.09)*exp(-max(r-1.,0.)*22.)*.55*uMelt*step(1.,r)+vec3(1.,.4,.12)*pow(clamp(r,0.,1.),12.)*.2*uMelt*step(r,1.); }
  o=vec4(c,1.); }`,
// How the Moon may have begun: a second world strikes the young Earth. uHit is seconds since the blow, uMoon a place and a size.
birth: `uniform vec3 uSun,uBody; uniform vec4 uMoon; uniform float uHit;
vec3 skin(vec3 n,float s,float hot,float seed){ vec2 q=molten(n+seed,s,uT); float nl=max(dot(n,uSun),0.); return vec3(.075,.055,.045)*(.35+q.y*1.7)*(nl*1.9+.05)+heat(q.x*mix(.62,1.05,hot)+hot*.22)*1.35; }
void main(){ vec3 d=ray(), e=uEye; vec3 c=stars(d,1.)*.7; float far=1e4, h=max(uHit,0.), after=step(0.,uHit); vec3 C=normalize(uBody*sign(uHit<1.5?1.:-1.));
  vec2 E=ball(e,d,1.); if(E.x>0.&&E.x<1e4){ far=E.x; vec3 n=normalize(e+d*E.x); float r=length(n-C); float hot=after*max(exp(-r*r*.9)*exp(-h*.10),.75*smoothstep(0.,2.5,h-r*.8)*exp(-max(h-4.,0.)*.06)); c=skin(n,2.4,hot,0.); c+=after*(heat(1.25)*exp(-r*r*7./(1.+h*1.6))*exp(-h*.55)*2.2+heat(1.1)*exp(-pow((r-h*.75)*7.,2.))*exp(-h*.7)); }
  if(uHit<1.6){ vec3 o_=e-uBody; vec2 B=ball(o_,d,.50); if(B.x>0.&&B.x<far){ far=B.x; vec3 n=normalize(o_+d*B.x); c=skin(n,1.7,after*.8+.35*exp(uHit*1.2)*(1.-after),5.); } }
  if(uMoon.w>.001){ vec3 o_=e-uMoon.xyz; vec2 B=ball(o_,d,uMoon.w); if(B.x>0.&&B.x<far){ far=B.x; vec3 n=normalize(o_+d*B.x); c=skin(n,2.2,.75,9.); } float g=length(cross(o_,d)); c+=vec3(1.,.38,.10)*exp(-max(g-uMoon.w,0.)*9.)*.32*smoothstep(0.,.2,uMoon.w)*step(dot(-o_,d),far+1.); }
  { float g=length(cross(e,d)); if(far>1e3) c+=vec3(1.,.33,.08)*exp(-abs(g-1.)*mix(26.,7.,after*exp(-h*.25)))*mix(.35,.9,after)*step(0.,-dot(e,d)); }
  if(uHit>0.){ vec2 O=ball(e,d,4.6); float a=max(O.x,0.), b=min(O.y,far); if(b>a){ float st=(b-a)/40., j=hash2(gl_FragCoord.xy+fract(uT)*91.); vec3 s=vec3(0); float tr=1.; for(int i=0;i<40;i++){ vec3 p=e+d*(a+st*(float(i)+j)); float r=length(p.xz), R=1.05+min(h*.85,2.9), v=0., t0=0.;
      if(r>1.02&&r<R+.3){ float A=atan(p.z,p.x)-uT*.9/pow(r,1.5); vec2 k=vec2(cos(A),sin(A)); float w=.035+.05*r*exp(-h*.22)+.018*r, y=p.y/w; if(abs(y)<3.){ float nz=noise(vec3(k*r*3.2,r*7.))*.6+noise(vec3(k*r*9.,r*17.+3.))*.4; float gap=1.-.8*exp(-pow((r-length(uMoon.xyz))*5.5,2.))*smoothstep(0.,.25,uMoon.w); v=exp(-y*y)*smoothstep(1.02,1.35,r)*smoothstep(R+.3,R-.5,r)*pow(nz,2.6)*6.*smoothstep(.4,2.8,h)*gap; t0=mix(1.02,.62,clamp(h/7.,0.,1.))-.09*(r-1.); } }
      vec3 q=p-C; float l=length(q), sh=exp(-h*.75); if(sh>.02&&length(p)>1.){ vec3 u=q/l; float f=noise(u*7.+3.)*.6+noise(u*19.)*.4; float w=pow(f,5.)*26.*smoothstep(h*1.75+.15,h*1.2*f+.02,l)*smoothstep(-.3,.6,dot(u,C)+.35)/(1.+h*1.3); v+=w*sh*1.6; t0=max(t0,1.12-l*.16-h*.05); }
      if(v>.001){ float k=1.-exp(-v*st*2.6); s+=tr*k*(heat(t0)*1.25+vec3(.05,.035,.03)*.5); tr*=1.-k*.75; } } c=c*tr+s; } 
    float g=length(cross(e-C,d)); c+=mix(vec3(1.,.82,.58),vec3(1.,.36,.08),min(h*1.4,1.))*(exp(-h*1.6)*.9/(g*g*7.+.05)+exp(-h*5.)*2.); }
  o=vec4(c,1.); }`,
// The young Solar System: a disc of dust and rock around a new Sun.
disc: `void main(){ vec3 d=ray(), e=uEye; vec3 c=stars(d,1.)*.5; float g=length(cross(e,d)), ahead=step(0.,-dot(e,d)); c+=vec3(1.,.72,.38)*(.012/(g*g+.004)*.35+.05/(g+.05))*ahead; 
  float T0=(.16-e.y)/d.y, T1=(-.16-e.y)/d.y; if(T0>T1){ float q=T0;T0=T1;T1=q; } T0=max(T0,0.); T1=min(T1,14.); float tr=1.; vec3 s=vec3(0); if(T1>T0){ float st=(T1-T0)/18., j=hash2(gl_FragCoord.xy+fract(uT)*91.); for(int i=0;i<18;i++){ vec3 p=e+d*(T0+st*(float(i)+j)); float r=length(p.xz); if(r<.22||r>5.6) continue; float a=atan(p.z,p.x)+uT*.16/pow(r+.25,1.5); vec2 q=vec2(cos(a),sin(a))*r; float ring=.55+.45*sin(r*9.+sin(r*3.7)*2.)*smoothstep(.4,1.2,r); float gap=(1.-.85*exp(-pow((r-1.55)*9.,2.)))*(1.-.9*exp(-pow((r-2.75)*6.,2.))); float f=fbm(vec3(q*3.4+log(r)*vec2(2.),p.y*7.),4); f=smoothstep(.3,.75,f+.12)*1.5; f*=.45+1.1*noise(vec3(q*26.,p.y*20.)); float den=f*ring*gap*exp(-abs(p.y)/(.018+.025*r))*smoothstep(.2,.5,r)*smoothstep(5.6,3.2,r); float lit=.62/(r*r*.42+.12)+.03; vec3 col=mix(vec3(1.,.50,.18),vec3(.62,.33,.24),smoothstep(.5,3.4,r)); float ab=1.-exp(-den*st*15.); s+=tr*ab*col*col*1.6*lit*(1.+1.3*pow(max(dot(d,normalize(-p)),0.),6.)); tr*=1.-ab*.8; } }
  c=c*tr+s; c+=vec3(1.,.9,.7)*smoothstep(.115,.07,g)*14.*ahead*mix(tr,1.,.6);
  for(int i=0;i<9;i++){ float f=float(i), r=.9+f*.36, a=f*2.4+uT*.10/pow(r,1.5)*3.; vec3 p=vec3(cos(a)*r,sin(f*3.)*.02,sin(a)*r); float R=.012+.016*hash(vec3(f)); vec2 h=ball(e-p,d,R); if(h.x>0.&&h.x<1e4){ vec3 n=normalize(e+d*h.x-p); float l=max(dot(n,normalize(-p)),0.); c=vec3(.75,.55,.42)*(.25+fbm(n*3.+f,3))*l*2.4/(r*.6+.3)+vec3(1.,.35,.1)*.05; } }
  o=vec4(c,1.); }`,
// Looking down on the first crust from just above it.
crust: `uniform float uCool;
vec3 cell(vec2 p){ vec2 i=floor(p), f=p-i; vec2 mg,mr; float md=8.,id=0.; for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){ vec2 g=vec2(x,y), h=hash22(i+g); vec2 r=g+.15+.7*h-f; float q=dot(r,r); if(q<md){ md=q; mr=r; mg=g; id=hash2(i+g+9.); } } md=8.; for(int y=-2;y<=2;y++)for(int x=-2;x<=2;x++){ vec2 g=mg+vec2(x,y), h=hash22(i+g); vec2 r=g+.15+.7*h-f; if(dot(mr-r,mr-r)>1e-5) md=min(md,dot(.5*(mr+r),normalize(r-mr))); } return vec3(md,id,0.); }
float land(vec2 p,out float gap,out float id){ vec2 w=p+vec2(fbm2(p*1.7,3),fbm2(p*1.7+9.,3))*.34+vec2(fbm2(p*7.,3),fbm2(p*7.+4.,3))*.13; vec3 a=cell(w*.9), b=cell(w*2.7+4.); float wide=mix(.36,.016,uCool), w2=mix(.24,.004,uCool); gap=min(a.x-wide*(.6+.8*a.y),(b.x-w2*(.4+b.y))*.5);id=a.y*.6+b.y*.4; float up=smoothstep(0.,.11,gap); return up*(.045+.03*id+.030*fbm2(p*7.,3)+.05*pow(fbm2(p*2.2+id*5.,3),2.)+exp(-gap*26.)*.022); }
void main(){ vec3 d=ray(), e=uEye; vec3 c=stars(d,1.)*.8; if(d.y<0.){ float t=(e.y-.16)/-d.y; float g,id,h=0.; vec2 p; float t0=t, dt=(.17/-d.y)/16.; for(int i=0;i<16;i++){ p=e.xz+d.xz*t; h=land(p,g,id); if(e.y+d.y*t<h) break; t0=t; t+=dt; } for(int i=0;i<5;i++){ float q=(t0+t)*.5; p=e.xz+d.xz*q; if(e.y+d.y*q<land(p,g,id)) t=q; else t0=q; } p=e.xz+d.xz*t; h=land(p,g,id); float ep=max(.004,.0022*t), g2,i2; vec3 n=normalize(vec3(h-land(p+vec2(ep,0),g2,i2),ep,h-land(p+vec2(0,ep),g2,i2))); vec3 L=normalize(vec3(-.75,.33,-.55)); float up=smoothstep(0.,.02,g);
    float grain=fbm2(p*30.,3); vec3 al=mix(vec3(.62,.57,.52),vec3(.82,.79,.75),id)*(.62+.6*grain); vec3 lit=al*(max(dot(n,L),0.)*1.5+.035); float near=exp(-max(g,0.)*mix(9.,34.,uCool)); lit+=al*vec3(1.,.27,.05)*near*mix(1.8,.75,uCool)*(.35+.65*max(1.-n.y,0.)*3.); float fl=fbm(vec3(p*3.,uT*.12),5); vec3 lava=heat(mix(1.0,.86,uCool)*(.10+fl*1.45)); c=mix(lava,lit,up); float fog=1.-exp(-t*.055); c=mix(c,vec3(.30,.075,.02)*mix(1.,.35,uCool),fog); } else c+=vec3(.7,.17,.04)*exp(-d.y*mix(9.,16.,uCool))*mix(.55,.2,uCool); o=vec4(c,1.); }`,
// Going down to the floor of the deep ocean, by the light of a lamp.
deep: `uniform float uDown;
float ground(vec2 p){ return fbm2(p*.7,3)*.55+fbm2(p*3.,3)*.07+.02*fbm2(p*14.,2); }
void main(){ vec3 d=ray(), e=uEye; vec3 water=mix(vec3(.002,.012,.022),vec3(.004,.05,.085),smoothstep(-.4,.9,d.y))*mix(1.6,.8,uDown); vec3 c=water; float t=.3, y; bool hit=false; for(int i=0;i<44;i++){ vec3 p=e+d*t; y=p.y-ground(p.xz); if(y<.003*t){ hit=true; break; } if(t>9.) break; t+=max(y*.6,.01); }
  vec3 lamp=e+vec3(.35,.45,0.), aim=normalize(vec3(uLook-uEye)+vec3(-.02,-.03,0.)); float tr=exp(-t*.36); if(hit){ vec3 p=e+d*t; float q=.012+.004*t; vec3 n=normalize(vec3(ground(p.xz)-ground(p.xz+vec2(q,0)),q,ground(p.xz)-ground(p.xz+vec2(0,q)))); vec3 L=lamp-p; float r=length(L); L/=r; float cone=smoothstep(.80,.97,dot(-L,aim)); vec3 mud=mix(vec3(.34,.27,.19),vec3(.48,.41,.32),fbm2(p.xz*5.,4))*(.75+.5*noise2(p.xz*70.)); float bur=smoothstep(.08,.03,length(fract(p.xz*2.3+hash22(floor(p.xz*2.3))*.0)-.2-.6*hash22(floor(p.xz*2.3)))); mud*=1.-.75*bur*step(.6,hash2(floor(p.xz*2.3)+3.)); c=mud*(max(dot(n,L),0.)*cone*9./(1.+r*r*.55)*exp(-r*vec3(.34,.12,.1))+vec3(.01,.03,.045)); c=mix(water,c,tr); }
  float beam=0.; for(int i=0;i<8;i++){ vec3 p=e+d*(float(i)+.5)*.5; vec3 L=p-lamp; float r=length(L); beam+=smoothstep(.86,.98,dot(L/r,aim))/(1.+r*r*1.4)*step(float(i)*.5,t); } c+=vec3(.10,.22,.26)*beam*.11;
  for(int k=0;k<4;k++){ float z=.5+float(k)*.55; if(z>t) break; vec2 q=(e+d*z).xy*vec2(1.)*(6.-float(k)*.6)+vec2((e+d*z).z*2.,uT*.35+uDown*6.+float(k)*3.); vec2 i=floor(q), f=fract(q)-.5; float h=hash2(i+float(k)*13.); vec2 of=(hash22(i+2.)-.5)*.7; float s=smoothstep(.09*h+.01,0.,length(f-of)); c+=vec3(.6,.75,.75)*s*step(.55,h)*.5*(.25+smoothstep(.75,.97,dot(d,aim)))/(z+.3); }
  o=vec4(c,1.); }`,
// An empty dark room with a faint glow, for objects.
room: `uniform vec3 uTone; void main(){ vec3 d=ray(); float n=fbm(d*3.+vec3(0,uT*.03,0),4); o=vec4(uTone*(.25+n)*(.6+.6*max(d.y+.3,0.)),1.); }`,
// Under the surface of a sea of molten rock.
melt: `uniform float uCool; void main(){ vec3 d=ray(), e=uEye; float n=fbm(vec3(d.xy*vec2(2.2,3.)+vec2(0,-uT*.03),uT*.05+3.),5), m=fbm(vec3(d.xy*7.+n*3.,uT*.08),4); float h=.36+.30*smoothstep(-.5,.5,d.y)+(n-.5)*.75+(m-.5)*.25; vec3 c=heat(h*mix(1.,.72,uCool)); if(d.y>.01){ float t=(3.4-e.y)/d.y; vec2 p=e.xz+d.xz*t; float w=fbm(vec3(p*.5,uT*.15),5); float rip=pow(1.-abs(w*2.-1.),6.); c=mix(c,heat(mix(.9,.7,uCool)*(.75+rip*.6)),exp(-t*.055)*.9); } o=vec4(c,1.); }`,
// A picture with depth: the camera drifts, near things move more than far ones.
photo: `uniform sampler2D uPic,uDeep; uniform vec4 uBox; uniform vec2 uMove; uniform float uHasDeep,uDust,uMid,uGain,uFire,uSway; uniform vec2 uSize; uniform vec3 uTint; uniform sampler2D uSprite; uniform vec4 uSpot; uniform vec2 uCell; uniform float uFrame;
void main(){ vec2 q=vUv; q.y=1.-q.y; vec2 u=uBox.xy+q*uBox.zw; vec2 b=u; if(uHasDeep>.5) for(int i=0;i<7;i++){ float z=texture(uDeep,b).r; b=u+uMove*(z-uMid); }
  if(uSway>0.){ float z=texture(uDeep,b).r; b.x+=sin(uT*1.1+b.y*9.+b.x*6.)*.0022*uSway*smoothstep(.55,1.,z)*(1.-b.y); }
  b=clamp(b,.0015,.9985); vec3 c=lin(texture(uPic,b).rgb)*uTint;
  if(uSpot.w>0.){ vec2 s=(b-uSpot.xy)/uSpot.zw; if(s.x>0.&&s.x<1.&&s.y>0.&&s.y<1.){ float k=mod(uFrame,uCell.x*uCell.y); vec2 g=vec2(mod(k,uCell.x),floor(k/uCell.x)); vec2 sp=(g+s)/uCell; float a=texture(uSprite,sp).r; a=smoothstep(.25,.7,a); vec3 sil=vec3(.020,.0095,.006)+vec3(.10,.038,.010)*smoothstep(.25,.6,texture(uSprite,sp).r)*(1.-smoothstep(.6,.98,texture(uSprite,sp).r)); c=mix(c,sil,a); } }
  c*=uGain;
  if(uFire>-1.){ float f=uFire, as=uSize.x/uSize.y; vec2 p=vec2(u.x*as,u.y), a=vec2(.98*as,-.10), z=vec2(.60*as,.735), h=mix(a,z,clamp(f,0.,1.)), dir=normalize(z-a); float al=dot(p-h,dir), ac=dot(p-h,vec2(-dir.y,dir.x)); float on_=step(f,1.); float tail=step(al,0.)*exp(min(al,0.)*mix(3.2,5.,f))*exp(-ac*ac/(.000012+.00016*max(-al,0.))); float nz=.55+.9*fbm2(vec2(al*16.+uT*7.,ac*60.),4); c+=on_*step(0.,f)*(vec3(1.,.55,.22)*tail*nz*3.4+vec3(1.,.9,.72)*exp(-dot(p-h,p-h)*9000.)*40.+vec3(1.,.7,.4)*.0009/(dot(p-h,p-h)+.0011)); float gr=smoothstep(.70,.80,u.y); c+=c*vec3(1.,.72,.45)*on_*step(0.,f)*5.*f*f*exp(-length((p-h)*vec2(1.,1.))*2.); float fl=f-1.; if(fl>0.){ float r=length((p-z)*vec2(1.,1.5)); c+=vec3(1.,.78,.5)*(exp(-fl*2.4)*.028/(r*r+.012)+exp(-pow((r-fl*.55)*9.,2.))*exp(-fl*3.)*.5); c+=c*vec3(1.,.6,.3)*3.*exp(-fl*1.8); } }
  if(uDust>0.){ vec2 p=(q-.5)*vec2(uRes.x/uRes.y,1.)-uMove*3.; for(int k=0;k<3;k++){ float s=5.+float(k)*4.; vec2 g=p*s+vec2(uT*.13*(1.+float(k)*.3),-uT*.07)+float(k)*17.; vec2 i=floor(g), f=fract(g)-.5; float h=hash2(i); vec2 of=(hash22(i+5.)-.5)*.6+vec2(sin(uT*.7+h*40.),cos(uT*.5+h*70.))*.12; float r=.018+.035*h; c+=vec3(1.,.8,.5)*smoothstep(r,r*.2,length(f-of))*step(.72,h)*uDust*.35*(.5+.5*sin(uT*1.3+h*90.)); } }
  o=vec4(c,1.); }`
};
const POST = { // the lens
down: `precision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uSrc; uniform vec2 uPx; uniform float uCut; void main(){ vec3 c=vec3(0); for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++) c+=min(texture(uSrc,vUv+vec2(x,y)*uPx).rgb,vec3(30.))*(x==0?2.:1.)*(y==0?2.:1.); c/=16.; if(uCut>0.){ float l=max(c.r,max(c.g,c.b)); c*=smoothstep(uCut*.6,uCut*1.8,l); } o=vec4(c,1.); }`,
up: `precision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uSrc,uAdd; uniform vec2 uPx; uniform float uMixing; void main(){ vec3 c=vec3(0); for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++) c+=texture(uSrc,vUv+vec2(x,y)*uPx).rgb*(x==0?2.:1.)*(y==0?2.:1.); o=vec4(texture(uAdd,vUv).rgb+c/16.*uMixing,1.); }`,
lens: `precision highp float; in vec2 vUv; out vec4 o; uniform sampler2D uSrc,uBloom; uniform float uAces,uGlow,uExpose,uVig,uSeed,uReveal,uFade,uGrain; uniform vec2 uRes;
${NOISE}
vec3 aces(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
void main(){ vec3 c=(texture(uSrc,vUv).rgb+texture(uBloom,vUv).rgb*uGlow)*uExpose; vec2 q=(vUv-.5)*vec2(min(1.,uRes.x/uRes.y),min(1.,uRes.y/uRes.x)*1.15); c*=1.-uVig*smoothstep(.16,.62,dot(q,q)*2.6); float top=max(c.r,max(c.g,c.b)); vec3 soft=c; if(top>1.) soft=mix(c/top,vec3(1),1.-exp(-(top-1.)*.8)); c=mix(soft,aces(c*.85),uAces); c=pow(c,vec3(1./2.2)); float g=hash2(gl_FragCoord.xy+uSeed*137.)-.5; c+=g*uGrain*(1.-c*.6);
  float a=1.; if(uReveal<1.){ vec2 p=vUv*vec2(uRes.x/uRes.y,1.); float n=fbm2(p*2.4+3.,5)*.62+fbm2(p*14.,3)*.13+length(vUv-.5)*.32; float k=uReveal*1.12-.06; a=smoothstep(n-.0,n-.10,1.-k)<.5?1.:0.; a=smoothstep(-.02,.05,k-n+.06); float e=exp(-pow((k-n+.02)*22.,2.)); c=mix(c,vec3(.13,.10,.075),e*.75*step(uReveal,.999)); } a*=uFade; o=vec4(c*a,a); }`
};
const quadVert = 'out vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,1.,1.); }';
const wrap = v => Array.isArray(v) ? new [0, 0, T.Vector2, T.Vector3, T.Vector4][v.length](...v) : v;

export class Real {
  constructor() {
    this.canvas = document.createElement('canvas'); const r = this.r = new T.WebGLRenderer({ canvas: this.canvas, alpha: true, antialias: false, premultipliedAlpha: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); r.outputColorSpace = T.LinearSRGBColorSpace; r.autoClear = false; r.setClearColor(0, 0);
    this.cam = new T.PerspectiveCamera(); this.flat = new T.Camera(); this.quad = new T.Mesh(new T.PlaneGeometry(2, 2)); this.quad.frustumCulled = false; this.page = new T.Scene(); this.page.add(this.quad); this.mats = {}; this.blank = new T.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); this.blank.needsUpdate = true;
  }
  texture(img, o = {}) { const t = new T.Texture(img); t.colorSpace = T.NoColorSpace; t.flipY = o.flip ?? true; t.wrapS = o.wrap ? T.RepeatWrapping : T.ClampToEdgeWrapping; t.anisotropy = o.wrap ? 8 : 1; t.minFilter = T.LinearMipmapLinearFilter; t.needsUpdate = true; return t; }
  size(w, h) {
    if (w === this.w && h === this.h) return; this.w = w; this.h = h; this.r.setSize(w, h, false); this.main?.dispose(); this.chain?.forEach(p => p.forEach(t => t.dispose())); const o = { type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter };
    this.main = new T.WebGLRenderTarget(w, h, { ...o, samples: 4 }); this.plain = new T.WebGLRenderTarget(w, h, { ...o, depthBuffer: false }); this.chain = []; for (let i = 1, a = w, b = h; i < 7; i++) { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); this.chain.push([0, 1].map(() => new T.WebGLRenderTarget(a, b, { ...o, depthBuffer: false }))); }
  }
  pass(name, code, u, target) { const m = this.mats[name] ??= new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: quadVert, fragmentShader: code, depthTest: false, depthWrite: false, blending: T.NoBlending, uniforms: Object.fromEntries(Object.entries(u).map(([k, v]) => [k, { value: wrap(v) }])) }); for (const k in u) { const q = m.uniforms[k]; if (Array.isArray(u[k])) q.value.set(...u[k]); else q.value = u[k]; } this.quad.material = m; this.r.setRenderTarget(target); this.r.render(this.page, this.flat); }
  // name: which shot. u: its settings, with eye, look, fov and shift for the camera. o: lens settings; o.scene adds 3D objects.
  shot(name, u, o = {}) {
    const { w, h, r } = this, t = u.uT ?? 0, eye = u.uEye ?? [0, 0, 3], look = u.uLook ?? [0, 0, 0], fov = u.uFov ?? .5, shift = u.uShift ?? [0, 0], out = o.scene ? this.main : this.plain;
    this.pass(name, HEAD + SHOT[name], { uRes: [w, h], uShift: shift, uT: t, uFov: fov, uEye: eye, uLook: look, ...Object.fromEntries(Object.entries(u).filter(([k]) => !['uT', 'uFov', 'uEye', 'uLook', 'uShift'].includes(k))) }, out);
    { const c = this.cam, s = Math.min(w, h); c.position.set(...eye); c.up.set(0, 1, 0); c.lookAt(...look); const n = .1, k = n * fov, l = (-w / s - shift[0]) * k, rr = (w / s - shift[0]) * k, b = (-h / s - shift[1]) * k, tt = (h / s - shift[1]) * k; c.projectionMatrix.makePerspective(l, rr, tt, b, n, 200); c.projectionMatrixInverse.copy(c.projectionMatrix).invert(); c.updateMatrixWorld(true); if (o.scene) { r.clearDepth(); r.render(o.scene, c); } }
    let src = out.texture, px = [1 / w, 1 / h]; const C = this.chain; C.forEach((p, i) => { this.pass('down', POST.down, { uSrc: src, uPx: px, uCut: i ? 0 : o.cut ?? .8 }, p[0]); src = p[0].texture; px = [1 / p[0].width, 1 / p[0].height]; });
    for (let i = C.length - 2; i >= 0; i--) { const s = i === C.length - 2 ? C[i + 1][0] : C[i + 1][1]; this.pass('up', POST.up, { uSrc: s.texture, uAdd: C[i][0].texture, uPx: [1 / s.width, 1 / s.height], uMixing: .85 }, C[i][1]); }
    r.setRenderTarget(null); r.clear(); this.pass('lens', POST.lens, { uSrc: out.texture, uBloom: C[0][1].texture, uAces: o.aces ?? 1, uGlow: o.glow ?? .055, uExpose: o.expose ?? 1, uVig: o.vig ?? .55, uSeed: (Math.floor(t * 24) % 97) / 97, uReveal: o.reveal ?? 1, uFade: o.fade ?? 1, uGrain: o.grain ?? .045, uRes: [w, h] }, null); return this.canvas;
  }
  // A picture filling the frame. at: the point to keep in view (0 to 1), zoom: 1 just fills, move: camera drift.
  photo(p, o = {}) {
    const a = this.w / this.h, b = p.w / p.h, z = o.zoom ?? 1, sw = (a > b ? 1 : a / b) / z, sh = (a > b ? b / a : 1) / z, at = o.at ?? [.5, .5], cx = Math.min(1 - sw / 2, Math.max(sw / 2, at[0])), cy = Math.min(1 - sh / 2, Math.max(sh / 2, at[1]));
    return this.shot('photo', { uT: o.t ?? 0, uPic: p.pic, uDeep: p.deep ?? this.blank, uHasDeep: p.deep ? 1 : 0, uBox: [cx - sw / 2, cy - sh / 2, sw, sh], uMove: o.move ?? [0, 0], uMid: o.mid ?? .4, uDust: o.dust ?? 0, uGain: o.gain ?? 1, uTint: o.tint ?? [1, 1, 1], uFire: o.fire ?? -2, uSway: o.sway ?? 0, uSize: [p.w, p.h], uSprite: o.sprite ?? this.blank, uSpot: o.spot ?? [0, 0, 0, 0], uCell: o.cell ?? [1, 1], uFrame: o.frame ?? 0 }, { aces: 0, glow: .02, cut: 1, vig: .35, grain: .03, ...o });
  }
}

// Solid things in a film shot: many copies of one shape, each with its own place, lit by what glows around them.
const SOLID_V = `in vec4 aTint; in float aGlow; out vec3 vN; out vec3 vP; out vec3 vO; out vec4 vTint; out float vGlow; void main(){ mat4 m=modelMatrix*instanceMatrix; vec4 p=m*vec4(position,1.); vP=p.xyz; vO=position; vN=normalize(mat3(m)*normal); vTint=aTint; vGlow=aGlow; gl_Position=projectionMatrix*viewMatrix*p; }`;
const SOLID_F = `precision highp float; in vec3 vN; in vec3 vP; in vec3 vO; in vec4 vTint; in float vGlow; out vec4 o; uniform float uKind,uCool,uT,uFade; uniform vec3 uFog;
${NOISE}
void main(){ vec3 n=normalize(vN), v=normalize(cameraPosition-vP); float dist=length(cameraPosition-vP), fr=pow(1.-max(dot(n,v),0.),3.); vec3 c;
  if(uKind<.5){ float g=noise(vO*9.+vTint.w*31.), s=noise(vO*7.+vTint.w*11.); n=normalize(n+(vec3(g,s,noise(vO*14.))-.5)*.28); float up=.5+.5*n.y; vec3 L=normalize(vec3(-.35,.8,.5)); float pale=step(.5,vTint.r); vec3 hot=mix(heat(mix(.62,.42,uCool)),vec3(1.,.60,.34)*mix(.62,.5,uCool),pale); vec3 al=vTint.rgb*(.75+.5*g); vec3 sp=heat(.95)*pow(max(dot(reflect(-v,n),L),0.),22.)*(vTint.r>.5?.9:.55); c=al*(hot*(.45+.8*up)+mix(vec3(1.,.55,.28),vec3(1.,.80,.58),pale)*max(dot(n,L),0.)*1.35)+hot*fr*.7+sp; c+=al*hot*pow(max(dot(-v,L),0.),2.)*.4; if(pale>.5){ vec3 gn=normalize(normalize(vN)+(vec3(noise(vO*5.+vTint.w*31.),noise(vO*4.+9.),noise(vO*6.+4.))-.5)*.10+vec3(0.,sin(vO.z*95.+vTint.w*60.)*.045,0.)), rd=refract(-v,gn,.66), rl=reflect(-v,gn); float inner=fbm(rd*3.+vO*2.2+vTint.w*20.,4), feather=smoothstep(.52,.75,noise(vO*vec3(4.,4.,16.)+vTint.w*40.)); float fw=pow(1.-max(dot(gn,v),0.),4.); vec3 white=vec3(.93,.90,.86); float k=max(dot(gn,L),0.);
      c=mix(heat(mix(.62,.46,uCool)*(.75+inner*.6)),white*(.22+.62*k+.22*up),.62+.22*feather); c+=heat(mix(.70,.5,uCool)*(.8+.5*rl.y))*fw*.9+white*pow(max(dot(rl,L),0.),46.)*1.5+white*pow(max(dot(rl,normalize(vec3(.6,.5,.6))),0.),160.)*1.3; }
    vec3 f=heat(mix(.60,.42,uCool)*(.8+.35*smoothstep(-5.,3.5,vP.y))); c=mix(f,c,exp(-max(dist-3.,0.)*.12)); }
  else { vec3 L=normalize(vec3(.4,.9,.6)); float df=max(dot(n,L),0.); vec3 lead=vec3(.13,.14,.16)*(df*.9+.12)+vec3(.5,.55,.6)*pow(max(dot(reflect(-v,n),L),0.),40.)*.5+vec3(.2,.24,.3)*fr*.5; vec3 u=vTint.rgb*(.16+.55*df+.35*pow(max(dot(n,v),0.),3.))+vTint.rgb*fr*.9+vec3(1.)*pow(max(dot(reflect(-v,n),L),0.),30.)*.35; c=mix(lead,u,clamp(vGlow,0.,1.))+vec3(1.,.9,.75)*max(vGlow-1.,0.)*3.5; c=mix(uFog,c,exp(-max(dist-6.,0.)*.055)); }
  o=vec4(c*uFade,1.); }`;
export function solids(geo, n, kind) {
  const m = new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: SOLID_V, fragmentShader: SOLID_F, uniforms: { uKind: { value: kind }, uCool: { value: 0 }, uT: { value: 0 }, uFade: { value: 1 }, uFog: { value: new T.Vector3(.004, .006, .010) } } }), g = geo.clone(); g.setAttribute('aTint', new T.InstancedBufferAttribute(new Float32Array(n * 4), 4)); g.setAttribute('aGlow', new T.InstancedBufferAttribute(new Float32Array(n), 1)); const o = new T.InstancedMesh(g, m, n); o.frustumCulled = false; o.u = m.uniforms; o.tint = g.attributes.aTint; o.glow = g.attributes.aGlow; return o;
}
// A crystal: a box with its corners cut, long sides along x and z, and leaning if asked.
export function crystal(x, y, z, cut, lean = 0) { const s = new T.Shape(); s.moveTo(-x + cut, -y); s.lineTo(x - cut * 1.6, -y); s.lineTo(x, -y + cut * 1.2); s.lineTo(x - cut * .4, y - cut); s.lineTo(x - cut * 1.6, y); s.lineTo(-x + cut * .6, y); s.lineTo(-x, y - cut * 1.4); s.lineTo(-x, -y + cut); const g = new T.ExtrudeGeometry(s, { depth: z * 2, bevelEnabled: true, bevelThickness: cut * .5, bevelSize: cut * .35, bevelSegments: 1 }); g.translate(0, 0, -z); if (lean) { const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setX(i, p.getX(i) + p.getY(i) * lean + p.getZ(i) * lean * .5); g.computeVertexNormals(); } return g.index ? g.toNonIndexed() : g; }
