// Living nature for any place: grass blade by blade, water that moves and shows its bed, mud with prints and puddles, solid wood.
// A place asks for it in site.json (view.nature) and gives a map of its ground, nature-<phase>.bin.gz, written by build.mjs from
// S.nature (tools/places/nature.mjs). Everything else is worked out by the graphics card, so it adds next to nothing to the download.
// How to use it, and what each setting does: docs/places.md, "Living nature".
import * as THREE from 'three';
import { WASH, WASH_POOL } from './cascades.mjs';

const G = THREE.GLSL3;
// The colours of the growth. Blades and the far ground ask the same function, so grass does not end in a line where the blades stop.
const TONE = `
uniform sampler2D tMask; uniform vec4 uMask; uniform vec3 uGreen, uStraw, uSedge;
vec4 maskAt(vec2 g){ vec2 k=(g-uMask.xy)*uMask.zw; vec2 o=max(max(-k,k-1.),0.); return mix(texture(tMask,k),vec4(0.,.15,.5,0.),smoothstep(0.,.02,max(o.x,o.y))); } // bare, wet, growth, shingle; beyond the map: plain heath
float dryAt(vec2 g, float wet){ return clamp(vnoise(g*.13+3.)*.62+vnoise(g*.41+9.)*.38+.10-.35*wet,0.,1.); }
vec3 toneAt(vec2 g, float wet, float dry){ vec3 c=mix(uGreen,uStraw,smoothstep(.38,.82,dry)*.72); return mix(c,uSedge,smoothstep(.42,.75,wet)*.8); }`;

// The ground: turf, trodden mud, peat and shingle, mixed by the map and by the height of their own grains. Goes into the ground's shader.
export const GROUND = `
${TONE}
uniform vec2 uLevel; uniform float uSea; uniform vec3 uSlope; uniform vec4 uPebble, uSoil, uSwept, uDug; // uDug: the colour of earth that is being dug and carried, with clods and gravel lying on it, and how much of it; uSoil: the tint of bare earth, and how plain the prints of shoes are. uSwept: the colour of a swept court of fine gravel, and how much of it (where the map says dry); uPebble: the layer of loose stones, the metres its picture covers, how pale the soil is, how white its crumbs
vec4 crumbs(vec2 g, float s, float many){ // loose clods or stones, one at most in each square of s metres: height, slope, and a number of its own
  vec4 o=vec4(0.); vec2 c=floor(g/s); g+=(vec2(vnoise(g*2.6/s),vnoise(g*2.6/s+9.))-.5)*s*.30; for(int y=-1;y<2;y++) for(int x=-1;x<2;x++){ vec2 k=c+vec2(x,y); float i=hash(k+s*71.); if(i>many) continue; float a=hash(k+13.1), b=hash(k+27.9), r=s*(.16+.34*b*b), q=.62+.38*hash(k+41.3); vec2 d=g-(k+.5+.56*(vec2(a,hash(k+5.7))-.5))*s; float u=a*6.283, m=cos(u), n=sin(u); d=vec2(d.x*m+d.y*n,(d.y*m-d.x*n)/q); float e=length(d)/r; if(e<1.4){ float h=smoothstep(1.,.62,e); vec2 v=d/r*smoothstep(1.06,.9,e); v=vec2(v.x*m-v.y*n/q,v.x*n+v.y*m/q); if(h>=o.x) o=vec4(h,-v,i/many+.001); if(o.x<=0.) o.x=min(o.x,-smoothstep(1.4,1.,e)); } } return o; }
float printAt(vec2 q){ // footprints of soft shoes without heels: one long hollow with a waist, half filled again, with a low rim
  float h=0.; q+=(vec2(vnoise(q*9.),vnoise(q*9.+7.))-.5)*.022; vec2 c=floor(q/.52); for(int y=-1;y<2;y++) for(int x=-1;x<2;x++){ vec2 k=c+vec2(x,y); float r=hash(k+3.1); if(r<.50) continue; vec2 o=(k+.2+.6*vec2(hash(k+7.3),hash(k+19.7)))*.52-q; float a=hash(floor(k*.34)+5.)*6.283+(r-.75)*2.4, s=sin(a), t=cos(a); o=vec2(o.x*t+o.y*s,o.y*t-o.x*s); o.x+=.012*sign(hash(k+2.)-.5)*cos(o.y*18.);
    float v=clamp(o.y/.118,-1.,1.), w=.030+.012*smoothstep(-.1,.6,v)-.007*exp(-v*v*14.+v*2.), e=length(vec2(o.x/w,max(abs(o.y)-.085,0.)/.034)); h+=(-.62*smoothstep(1.25,.45,e)+.20*smoothstep(2.1,1.35,e)*smoothstep(.9,1.35,e))*(.2+1.4*(r-.5)); } return h; }
float mudAt(vec2 q, float far){ float h=vnoise(q*2.3)*1.5+vnoise(q*6.1+4.)*.62; if(far<22.) h+=vnoise(q*17.+9.)*.22+vnoise(q*41.)*.08+(uSoil.w>0.?printAt(q)*uSoil.w:0.); return h; } // in units of about 3 cm
void living(inout Mat m, vec3 P, vec3 N, float far, inout float rough, inout float bumpK){
  vec2 g=vec2(P.x,-P.z); vec4 K=maskAt(g);
  #ifdef GROWN
    K=vec4(0.,.16,.62,0.); // turf that was laid and goes on growing: a roof, a bank, the ridge that is left of a house
  #endif
  float n1=fbm3(g*1.7), n2=fbm3(g*6.3+3.), rag=(n1-.5)*.62+(n2-.5)*.38, fadeN=smoothstep(90.,8.,far); vec3 U=vec3(1,0,0), W=vec3(0,0,-1);
  float above=P.y-uSea, bare=smoothstep(.34,.62,K.r+rag*.75), stone=smoothstep(.36,.62,K.a+rag*.7), wet=K.g;
  Mat a=Mat(vec3(0.),vec3(0.),0.), b=a, d=a; lay(g/2.3,8.,U,W,a,1.,fadeN,2.3); 
  // turf: old stalks and moss between the blades, green or dry as they are
  float dry=dryAt(g,wet);
  #ifdef GROWN
    dry-=.14;
  #endif
  float l=dot(a.c,vec3(.3,.5,.2))/uLevel.x; vec3 t=toneAt(g,wet,dry), under=mix(vec3(.070,.052,.028),t*.50,.30+.4*smoothstep(.4,.7,n2)); float grown=smoothstep(.02,.30,K.b); vec3 c=mix(vec3(.105,.074,.044)*uSoil.rgb,under,grown)*(.45+.55*l);
  c=mix(c,vec3(.120,.150,.030)*(.4+.6*l),.35*smoothstep(.52,.70,fbm3(g*.83+31.))*(1.-.6*dry)); // cushions of moss
  c=mix(c,t*(.80+.34*n1)*(.90+.10*l),smoothstep(uReach*.45,uReach*1.05,far)*grown*smoothstep(0.,.35,K.b)); m.h=a.h; m.n=a.n*.55;
  float slick=wet*wet*.55, pool=0.;
  if(bare>.004){ lay(g/1.55,7.,U,W,b,1.,fadeN,2.3); float lb=dot(b.c,vec3(.3,.5,.2))/uLevel.y, soak=clamp(wet*1.25+.30*(fbm3(g*.37+5.)-.42),0.,1.); vec3 k=mix(vec3(.180,.131,.090),vec3(.108,.078,.054),smoothstep(.35,.7,n1))*uSoil.rgb*(.50+.50*clamp(lb,.3,1.9)), n=b.n*.8; float h=1.5;
    if(far<46.){ float e=.013+far*.0009; h=mudAt(g,far); vec2 s=(vec2(mudAt(g+vec2(e,0.),far),mudAt(g+vec2(0.,e),far))-h)/e*.026*smoothstep(46.,14.,far)*(.35+.65*soak); n+=(U*(-s.x)+W*(-s.y))*.85; }
    if(uDug.w>0.){ float near_=smoothstep(60.,12.,far), fine_=smoothstep(20.,7.,far); vec3 e=uDug.rgb*mix(vec3(.60,.52,.50),vec3(1.24,1.28,1.32),clamp(fbm3(g*.23+11.)*1.5-.25+.9*(n1-.5),0.,1.))*(.62+.40*clamp(lb,.3,1.9)); e=mix(e,uDug.rgb*vec3(1.42,1.50,1.56),.42*smoothstep(.50,.72,fbm3(g*1.1+3.))); e*=.86+.28*mix(.5,vnoise(g*47.)*.6+vnoise(g*113.)*.4,fine_); // layers of fresh, dark earth and pale dust
      float lie=.20+.55*smoothstep(.38,.70,fbm3(g*.47+40.)); vec4 B_=near_>0.?crumbs(g,.21,lie*.8):vec4(0.), C_=fine_>0.?crumbs(g+3.7,.068,lie):vec4(0.);
      #define CRUMB(Z,f) { float on=smoothstep(.0,.25,Z.x)*f; vec3 s=Z.w<.20?vec3(.135,.072,.058):Z.w>.95?vec3(.40,.34,.29):uDug.rgb*(.72+.75*fract(Z.w*17.3)); e=mix(e,s*(.72+.5*vnoise(g*90.)),on*.92); e*=1.-.28*clamp(-Z.x,0.,1.)*f; n=mix(n,n*.4,on); n-=(U*Z.y+W*Z.z)*1.25*f; }
      CRUMB(C_,fine_) CRUMB(B_,near_) n+=(U*(-printAt(g+vec2(.014,0.))+printAt(g))+W*(-printAt(g+vec2(0.,.014))+printAt(g)))*1.9*fine_; k=mix(k,e,uDug.w*smoothstep(.58,.16,wet)); }
    if(uSwept.w>0.){ float q=uSwept.w*smoothstep(.10,.02,wet), fine=vnoise(g*83.)*.55+vnoise(g*37.+5.)*.45, near_=smoothstep(26.,4.,far); k=mix(k,uSwept.rgb*(.86+.18*lb/1.2+.10*(n1-.5)+.42*(fine-.5)*near_),q); n=mix(n,n*.30+(U*(vnoise(g*71.)-.5)+W*(vnoise(g*71.+9.)-.5))*.55*near_,q); h=mix(h,1.1,q); } // a court that is raked every morning
    float level=1.10*smoothstep(.50,1.,soak); pool=smoothstep(.0,.12,level-h*.62-.16+.10*(n2-.5))*smoothstep(.50,.72,soak); k*=mix(1.,.46,soak)*(.80+.20*clamp(h,0.,2.)); k=mix(k*uPebble.z,vec3(.052,.036,.022),pool*.8); if(uPebble.w>0.) k=mix(k,vec3(.62,.59,.52)*(.7+.5*vnoise(g*61.)),uPebble.w*smoothstep(.76,.86,vnoise(g*47.+3.)*.60+vnoise(g*103.)*.40)*(1.-pool)); n*=1.-pool; // crumbs of chalk trodden into the soil
    c=mix(c,k,bare); m.n=mix(m.n,n,bare); m.h=mix(m.h,mix(b.h*.7+.3,1.,pool),bare); slick=mix(slick,mix(soak*soak*.50,1.,pool),bare); pool*=bare; }
  if(stone>.004){ lay(g/uPebble.y,uPebble.x,U,W,d,1.,fadeN,2.3); Mat f=Mat(vec3(0.),vec3(0.),0.); lay(g.yx/(uPebble.y*.43)+3.,uPebble.x,W,U,f,1.,fadeN,2.3); float sand=smoothstep(.50,.66,fbm3(g*.21+8.)+.18*(n2-.5)), drop=smoothstep(.10,.55,above+.35*(n1-.5)); d.c=mix(d.c,f.c,.35+.4*sand); d.n=mix(d.n,f.n*.7,.35+.4*sand);
    vec3 k=d.c*mix(vec3(1.),vec3(.86,.90,.95),n1)*(.88+.24*fbm3(g*.33)); float wrack=smoothstep(.06,.0,abs(above-.55-.10*(vnoise(g*.31)-.5)-.05*(n1-.5))*2.6-.05*vnoise(g*2.9))*smoothstep(.50,.62,fbm3(vec2(g.x*7.+g.y*4.,g.y*23.-g.x*9.))); k=mix(k,vec3(.040,.030,.016)*(.6+.8*l),wrack*.85); // the line of weed the last tide left
    float soak=1.-drop; k*=mix(1.,.40,soak); float s=stone*smoothstep(-.15,.25,stone-.5+d.h*.5+.2); c=mix(c,k,s); m.n=mix(m.n,d.n,s); m.h=mix(m.h,d.h,s); slick=mix(slick,soak*.85,s); }
  if(above<.0){ c*=.8; } m.c=c; rough=mix(rough,.22,clamp(slick,0.,1.)); rough=mix(rough,.035,smoothstep(.75,1.,pool)); bumpK=1.-.9*pool; }`;

// Walls of cut turf. vT holds metres along the wall and courses up; uSods the length of a sod, how much still grows on it, and the height of a course.
// Each sod has its own earth and its own tilt; roots stick out of it, and the grass side of every sod hangs over the one below.
export const SODS = `
uniform vec3 uSods;
void sods(vec2 t, float far, vec3 N, vec3 raw, inout vec3 c, inout vec3 n, inout float h){
  float px=length(fwidth(t*vec2(1.,uSods.z))), L=uSods.x, y=t.y+.34*(vnoise(vec2(t.x*2.1,t.y*.5+3.))-.5)+.13*(vnoise(vec2(t.x*8.,t.y*1.3))-.5), row=floor(y), fy=y-row, s=t.x/L+hash(vec2(row,3.)); s+=.10*(vnoise(vec2(t.x*5.,y*2.))-.5); float i=floor(s), e=.5+.44*(hash(vec2(i,row))-.5), fx=s-i, id=fx<e?i-1.:i; fx-=e;
  float r=hash(vec2(id,row+7.)), r2=hash(vec2(id+31.,row)), lum=clamp(dot(raw,vec3(.3,.5,.2)),0.,2.), dt=1.-fy; vec3 U=normalize(vec3(N.z,0.,-N.x)+1e-5), W=vec3(0.,1.,0.);
  float jy=min(fy,dt)*uSods.z+.010*(vnoise(vec2(t.x*31.,row*5.+fy*3.))-.5), jx=abs(fx)*L+.016*(vnoise(vec2(row*9.,y*13.))-.5), gap=max(smoothstep(.014+px,.002,jy),.75*smoothstep(.013+px,.002,jx)*step(.25,r2)); gap*=smoothstep(.09,.02,px);
  vec3 peat=mix(vec3(.034,.024,.016),vec3(.074,.050,.031),smoothstep(.15,.85,r)); peat=mix(peat,vec3(.068,.056,.042),smoothstep(.70,.95,r2)*.7); // black peat, brown turf, the grey of sandy ground
  float fib=vnoise(vec2(t.x*38.+y*7.,y*24.+id*7.))*.5+vnoise(vec2(t.x*29.-y*9.,y*31.))*.5; fib=mix(fib,.5,smoothstep(.004,.02,px)); float crumb=vnoise(vec2(t.x*61.,y*8.3))*.5+vnoise(vec2(t.x*133.,y*17.))*.5; crumb=mix(crumb,.5,smoothstep(.003,.012,px));
  c=peat*(.45+.55*lum)*(.72+.56*crumb); c=mix(c,vec3(.150,.108,.062)*(.6+.6*r),smoothstep(.62,.80,fib)*.42); // roots
  float live=uSods.y, wide=vnoise(vec2(t.x*.7,t.y*.22))*.6+vnoise(vec2(t.x*2.3,t.y*.6+9.))*.4, foot=smoothstep(6.,1.,t.y), green=live*smoothstep(.50,.86,wide+.26*foot+.30*(r-.5));
  float strand=vnoise(vec2(t.x*95.+sin(fy*4.+t.x*9.)*2.2,row*11.+fy*1.5))*.7+vnoise(vec2(t.x*230.,row*7.+fy))*.3; strand=mix(strand,.55,smoothstep(.004,.016,px)); float len=(.22+1.15*(vnoise(vec2(t.x*17.,row*3.))*.35+vnoise(vec2(t.x*53.,row*3.7))*.65)*(.25+1.25*vnoise(vec2(t.x*2.7,row*1.7))))*mix(.35,.82,live), hang=smoothstep(len,len*.12,dt)*smoothstep(.36,.60,strand+.22*(1.-dt/len)*step(dt,len));
  vec3 dead=mix(vec3(.165,.126,.064),vec3(.088,.064,.034),r2), grass=mix(dead,vec3(.074,.094,.027)*(.6+.7*r),green)*(.55+.75*strand); c=mix(c,grass,hang*mix(.55,.92,live)); // the grass side
  c=mix(c,vec3(.058,.076,.018)*(.4+.9*crumb),green*.50*smoothstep(.42,.62,vnoise(vec2(t.x*5.3,y*.9)+4.)*.6+crumb*.4)); // moss and seedlings
  c*=1.-.62*gap; c*=mix(1.,.74,foot*live); h=(1.-.75*gap)*(.72+.28*crumb);
  float face=(fy-.5)*2., round_=face*abs(face)*abs(face); n=W*(round_*.62+(r-.5)*.20)+U*((r2-.5)*.26+sign(fx)*smoothstep(.10,.0,jx)*.0); n+=(W*(crumb-.5)*.55+U*(fib-.5)*.45)*smoothstep(12.,2.,far); n+=W*hang*.22*(strand-.5)*2.; n*=smoothstep(.10,.02,px)*.9+.1; }`;

// Solid wood: rings round a pith that lies somewhere in or beside the piece, so that the grain runs round every corner and shows as rings on the ends.
export const WOOD = `
in vec4 vG; uniform vec4 uWood; // how far the pith lies from the middle (m), how grey the weather made it, how deep the axe marks are, how wide the rings are (m)
vec3 solidWood(vec4 g, float px, vec3 tint, float open, out float h, out vec2 tilt){
  float id=g.w; vec2 pith=(vec2(hash(vec2(id,1.7)),hash(vec2(id,8.3)))-.5)*2.*uWood.x; float x=g.x+id*3.7; vec2 q=g.yz-pith+vec2(vnoise(vec2(x*1.1,id))-.5,vnoise(vec2(x*1.1,id+40.))-.5)*.030; float r=length(q), a=atan(q.y,q.x);
  float k=floor(x/.62), kx=(k+.2+.6*hash(vec2(k,id+3.)))*.62, ka=hash(vec2(k,id+9.))*6.283, da=mod(a-ka+3.1416,6.2832)-3.1416, has=step(.42,hash(vec2(k,id+21.))), size=.011+.010*hash(vec2(k,id+31.)); vec2 kq=vec2(x-kx,da*r); float kd=length(kq*vec2(.72,1.))/size; r+=has*.017*exp(-kd*kd*.24)*smoothstep(.0,.03,r); // branches push the rings aside
  float f=r/uWood.w+vnoise(vec2(r*210.,id))*.9, ring=fract(f), late=smoothstep(.35,.93,ring)*smoothstep(1.,.95,ring), blur=smoothstep(.25,1.1,px/uWood.w*2.2); late=mix(late,.36,blur);
  float fib=vnoise(vec2(x*7.,r*1500.+a*60.*r*20.))*.6+vnoise(vec2(x*19.,(q.x-q.y)*900.))*.4; fib=mix(fib,.5,smoothstep(.0009,.0035,px)); float wide=vnoise(vec2(x*.9,f*.17+id))*.6+vnoise(vec2(x*2.7,f*.55))*.4;
  vec3 c=mix(vec3(.72,.60,.46),vec3(.36,.24,.155),late*.78)*(.70+.60*wide)*(.84+.32*fib)*(.80+.40*mix(vnoise(vec2(x*1.6,r*95.+id)),.5,smoothstep(.006,.03,px)))*(.88+.24*hash(vec2(id,5.1))); float core=has*smoothstep(1.1,.7,kd), halo=has*smoothstep(1.75,1.0,kd); c=mix(c,vec3(.34,.21,.13),halo*.55); c=mix(c,vec3(.17,.095,.055)*(1.+.35*sin(kd*22.)),core*.85); c*=tint;
  float split=smoothstep(.55,.0,abs(vnoise(vec2(x*.55,a*4.+id))-.5)*60.)*smoothstep(.50,.62,vnoise(vec2(x*1.3+7.,id)))*smoothstep(.0045,.0008,px); c*=1.-.72*split; // drying cracks
  float grey=uWood.y*smoothstep(.25,.75,open)*(.55+.45*wide); vec3 old=vec3(dot(c,vec3(.3,.5,.2)))*vec3(1.05,1.02,.97); c=mix(c,old*(.80+.45*(1.-late)),grey);
  float cut=uWood.z*(sin(x*58.+vnoise(vec2(x*5.,id))*5.+g.y*14.)*.5+.5); h=1.-.5*split-.12*late; tilt=vec2(uWood.z*cos(x*58.+vnoise(vec2(x*5.,id))*5.+g.y*14.)*.34,(late-.36)*.20*(.4+uWood.y)*(1.-blur)+(fib-.5)*.16); c*=1.-.07*cut; return c; }`;

const GRASS_VERT = `
in vec4 stem; in vec2 cell; out vec3 vP, vN, vL; out vec4 vC; out float vDeep; flat out float vR; flat out vec2 vTurn; out vec2 vT;
uniform sampler2D tRise, tTop, tWide; uniform vec4 uTop, uWideMap; uniform vec3 uEye; uniform float uCell, uTime, uPix, uWide, uGust; uniform vec4 uRing; uniform vec3 uGrowth; uniform float uAway, uBeyond;
NOISE
TONE
vec4 rnd4(vec2 p){ vec4 q=fract(vec4(p.xyxy)*vec4(.1031,.1030,.0973,.1099)); q+=dot(q,q.wzxy+33.33); return fract((q.xxyz+q.yzzw)*q.zywx); }
void main(){
  vec2 c=floor(uEye.xy/uCell)+cell; vec4 r=rnd4(c+uRing.w*17.+2000.), s=rnd4(c*1.7+stem.w*91.+500.); float turn=r.z*6.283, ct=cos(turn), sn=sin(turn); vec2 g=(c+r.xy)*uCell+vec2(stem.x*ct-stem.y*sn,stem.x*sn+stem.y*ct)*uCell;
  vec4 K=maskAt(g); float d=length(g-uEye.xy), z; vec2 km=(g-uMask.xy)*uMask.zw; if(max(abs(km.x-.5),abs(km.y-.5))<.5) z=texture(tRise,km).r; else z=texture(tWide,(g-uWideMap.xy)*uWideMap.zw).r; /* beyond the map the edge of tRise would lift the blades off the land */ vec4 Q=texture(tTop,(g-uTop.xy)*uTop.zw); vec2 slope=vec2(0.); if(Q.y>.5){ z=Q.x; slope=Q.zw; K=vec4(0.,.20,.24+.36*vnoise(g*.8+50.),0.); } float near=smoothstep(uRing.x-uRing.z,uRing.x,d+(r.w-.5)*uRing.z), gone=1.-smoothstep(uRing.y-uRing.z,uRing.y,d+(r.w-.5)*uRing.z); if(uRing.x<.1) near=1.; gone*=1.-smoothstep(uAway*.55,uAway,uEye.z-z); // from high up a blade is far smaller than a point of the picture and only sparkles: the ground's own colour takes over
 
  float wet=K.g, dry=dryAt(g,wet)-.14*step(.5,Q.y), clump=vnoise(g*.95+21.), tuft=vnoise(g*2.7+5.), grow=K.b*(1.-smoothstep(.22,.5,K.r))*(1.-smoothstep(.55,.95,K.a)); grow*=smoothstep(.02,.12,grow); { vec2 o=abs((g-uMask.xy)*uMask.zw-.5); if(max(o.x,o.y)>.5) grow*=uBeyond; }
  float sedge=smoothstep(.40,.70,wet+.25*(clump-.5)), tall=smoothstep(.44,.72,clump*.62+tuft*.38+.18*(K.b-.5)); // tall stalks stand in clumps above the low turf
  float keep=step(s.x,mix(.93,.70,tall*(1.-sedge))*smoothstep(0.,.25,grow)), is=step(s.y,.16+.62*tall); float H=mix(uGrowth.x*(.55+.9*s.z),mix(uGrowth.y,uGrowth.z,sedge)*(.50+.62*s.z),is)*(.35+.65*smoothstep(0.,.8,grow))*(.86+.28*r.w);
  float t=position.y, a=s.w*6.283+stem.w*3.; vec2 dir=vec2(cos(a),sin(a)); float stalk=step(.80,s.x/.70)*is*(1.-sedge), cotton=step(.982,s.z)*step(.62,wet)*is, bend=mix(.28+.85*s.y,.12+.30*s.y,max(stalk,cotton))+.5*sedge*s.z;
  float gust=vnoise(g*.085-vec2(1.,.55)*uTime*.42)*.72+vnoise(g*.31-vec2(1.,.4)*uTime*.95)*.28; vec2 wind=normalize(vec2(1.,.42))*(gust-.18)*uGust*(.55+1.1*H)+dir.yx*sin(uTime*(3.1+2.*s.y)+s.x*30.)*.045*uGust*(.3+gust);
  vec2 lean=dir*bend+wind-slope*.55; float L=length(lean); lean*=min(1.,1.25/max(L,1e-3)); L=min(L,1.25); vec3 up=vec3(0.,1.,0.), f=vec3(lean.x,0.,-lean.y); float rise=1.-.30*L*L*t*t*.8; vec3 p=vec3(g.x,z-.015,-g.y)+up*(H*t*rise)+f*(H*t*t*.86); vec3 T=normalize(up*(1.-.9*.24*L*L*t*t)+f*(1.72*t)); vec3 side=normalize(cross(T,vec3(dir.x,.25,-dir.y)));
  vec3 e=cameraPosition-p; float D=length(e); e/=D; side=normalize(mix(side,normalize(cross(T,e)),.45)); // half turned to the eye, so that no blade vanishes edge-on
  float w=mix(.0027,.0036,sedge)*(.75+.6*s.y)*uWide*(1.-.35*is*(1.-sedge)), shape=mix(1.-t*t*t,.42+.58*(1.-t),max(stalk,cotton)*.8); float herb=step(.80,s.y)*(1.-is)*(1.-sedge)*step(.50,vnoise(g*1.9+77.)); shape=mix(shape,2.6*sqrt(max(t*(1.-t),0.))+.12*(1.-t),herb); w*=1.+1.9*herb; float ear=stalk*smoothstep(.66,.78,t)*smoothstep(1.02,.90,t); shape+=ear*1.5; float puff=cotton*smoothstep(.86,.92,t); shape=mix(shape,5.5,puff*step(t,.99)); w=max(w,D*uPix*.62)*shape*near*gone*keep;
  if(H<.012||keep<.5||near*gone<.02) p=vec3(0.,-1e4,0.); p+=side*position.x*w; vec3 n=normalize(cross(side,T)); if(dot(n,e)<0.) n=-n; n=normalize(n+side*position.x*.55); vN=normalize(mix(n,up,.45)); vP=p; vL=p; vT=vec2(position.x,t); vR=s.z; vTurn=vec2(1.,0.);
  vec3 k=toneAt(g,wet,clamp(dry+.34*(s.x-.5)+.20*tall*is,0.,1.)); k=mix(k,uStraw*1.1,smoothstep(.45,1.,t)*(.18+.62*dry)*(1.-.6*sedge)); k=mix(k,uStraw*vec3(1.05,.96,.80),max(stalk*(.55+.45*t),ear)); k=mix(k,uSedge*vec3(1.9,.95,.6),sedge*smoothstep(.6,1.,t)*step(.55,s.y)*.6); k=mix(k,vec3(.78,.76,.70),puff); k=mix(k,uGreen*vec3(.80,.92,.95),herb*.85); k*=.74+.52*s.z; float deep=smoothstep(0.,1.,min(1.,t*H/max(.045,uGrowth.x*.8*(.4+.6*grow)))); vC=vec4(k,mix(.26,1.,deep));
  vec4 q=viewMatrix*vec4(p,1.); vDeep=-q.z; gl_Position=projectionMatrix*q; }`;
const GRASS_FRAG = `
in float vDeep; uniform sampler2D tDepth; uniform vec2 uPx, uNF;
void main(){
  #ifdef LIVE
    { float d=texture(tDepth,gl_FragCoord.xy*uPx).r*2.-1., z=2.*uNF.x*uNF.y/(uNF.y+uNF.x-d*(uNF.y-uNF.x)); if(z<vDeep-.03) discard; }
  #endif
  vec3 N=normalize(vN), E=cameraPosition-vP; float far=length(E); E/=far; float vein=1.-.16*smoothstep(.35,.0,abs(vT.x)); vec3 c=vC.rgb*vein; float occ=vC.a;
  float sh=shadow(vP,vec3(0.,1.,0.)), l=dot(N,uSun), front=max(l,0.)*.62+.20, through=pow(max(dot(-E,uSun),0.),2.5); vec4 F=fall(vP,vec3(0.,1.,0.)); vec3 H=normalize(E+uSun); float gl=pow(max(dot(N,H),0.),24.)*.10;
  vec3 col=c*uSunCol*sh*front*mix(.5,1.,occ)+uSunCol*sh*gl*occ+c*vec3(1.25,1.15,.55)*uSunCol*sh*through*.62*occ+c*F.rgb*occ*1.04; oC=vec4(haze(col,cameraPosition,vP,clamp(F.a*2.2-.1,0.,1.)),1.); }`;

const WATER_VERT = `
out vec3 vP; out vec2 vT; out float vDeep; uniform float uLift; void main(){ vec4 p=modelMatrix*vec4(position,1.); p.y+=uLift; vP=p.xyz;
#ifdef FLOW
  vT=uv;
#else
  vT=vec2(0.);
#endif
  vec4 q=viewMatrix*p; vDeep=-q.z; gl_Position=projectionMatrix*q; }`;
const WATER_FRAG = `
precision highp float; precision highp sampler2DShadow; in vec3 vP; in vec2 vT; in float vDeep; out vec4 oC;
uniform sampler2D tDepth, tIn; uniform sampler2DShadow tFar; uniform mat4 uFar, uCam, uProj; uniform vec2 uPx, uNF, uJit; uniform float uTime, uSeen; uniform vec3 uSoak, uDeep, uGlowW; uniform vec4 uWave; uniform float uStill, uCalm, uLanes, uSmooth;
#ifdef COVER
precision highp sampler3D; uniform sampler3D tLight; uniform vec3 uBox0, uBox1, uGrid;
#endif
SKY
NOISE
#ifdef WASH
WASHES
#endif
// How far away the still picture is at a point. That picture was shifted by a part of a point to smooth it (uJit), another way each time: without allowing for it, shallow edges jump. The raw depth of a flat face runs evenly over the screen, so it may be mixed from four points.
float lin(vec2 p){ vec2 q=(p+uJit)/uPx-.5, f=fract(q); ivec2 a=ivec2(floor(q)), n=textureSize(tDepth,0)-1;
#define AT(x,y) texelFetch(tDepth,clamp(a+ivec2(x,y),ivec2(0),n),0).r
  float d=mix(mix(AT(0,0),AT(1,0),f.x),mix(AT(0,1),AT(1,1),f.x),f.y)*2.-1.; return 2.*uNF.x*uNF.y/(uNF.y+uNF.x-d*(uNF.y-uNF.x)); }
// Waves: sharp crests that ride on each other; x is the height, yz the slope. Each finer set is left out where it would be smaller than a point of the picture.
vec3 waves(vec2 p, float t, float px){ vec3 s=vec3(0.); float a=1., f=uWave.x, dir=.4, sum=0.; vec2 q=p+(vec2(vnoise(p*.23+3.),vnoise(p*.23+17.))-.5)*2.4; for(int i=0;i<WAVES;i++){ float vis=smoothstep(1.6,.35,px*f); if(vis<=0.) break; vec2 d=vec2(cos(dir),sin(dir)); float x=dot(d,q)*f+t*sqrt(f*9.8)*.62+float(i)*1.7, e=exp(sin(x)-1.), g=e*cos(x); s.x+=e*a*vis; s.yz+=d*g*f*a*vis; q-=d*g*a*.32/f*1.6; sum+=a; a*=.80; f*=1.235; dir+=2.399; } sum=max(sum,.001); return vec3(s.x/sum,s.yz/sum); }
float froth(vec2 p, float t){ float n=vnoise(p*3.1+vec2(t*.13,-t*.1))*.5+vnoise(p*8.3-vec2(t*.17,0.))*.3+vnoise(p*21.)*.2, h=vnoise(p*5.7+n*2.+t*.07); return smoothstep(.30,.62,n)*smoothstep(.72,.40,abs(h-.5)*2.2); }
void main(){
  vec2 u=gl_FragCoord.xy*uPx; vec3 E=cameraPosition-vP; float far=length(E); E/=far; float back=lin(u); if(back<vDeep-.04-.008*vDeep*step(40.,vDeep)) discard;
  float px=far*uPx.y*1.3; px*=mix(1.,1./sqrt(max(E.y,.004)),uCalm); float lost=uCalm*smoothstep(.05,1.6,px), open=smoothstep(uSeen*.94,uSeen,far); vec2 g=vec2(vP.x,-vP.z); float k=far/max(vDeep,1e-3), thick=mix((back-vDeep)*k,60.,open), deep=thick*max(E.y,.02); vec3 N; float foam=0.; float edge=1.;
  #ifdef FLOW
    vec2 p=vec2(vT.x,vT.y); float t=uTime; vec2 q=vec2(p.x-t*uWave.z,p.y*uWave.w); vec3 dx=dFdx(vP), dy=dFdy(vP); vec2 tx=dFdx(vT), ty=dFdy(vT); vec3 A=normalize((dx*ty.y-dy*tx.y)*sign(tx.x*ty.y-tx.y*ty.x)); A.y=0.; vec3 B=vec3(-A.z,0.,A.x); float e=.03, cx=max(abs(tx.x),abs(ty.x)), cy=max(abs(tx.y),abs(ty.y))*uWave.w, f1=smoothstep(.65,.20,max(cx*10.,cy*19.)), f2=smoothstep(.65,.20,max(cx*4.1,cy*9.7)), f3=smoothstep(.65,.20,max(cx*1.7,cy*4.6)); lost=max(lost,.9*(1.-(f1+f2+f3)/3.)); // how many ripples one point of the picture covers, set by set: a set finer than that would only sparkle
    #define RUN(v) (vnoise((v)*vec2(1.7,4.6))*.55*f3+vnoise((v)*vec2(4.1,9.7)+vec2(t*.6,3.))*.30*f2+vnoise((v)*vec2(10.,19.)+vec2(t*1.1,9.))*.15*f1)
    float h0=RUN(q); vec2 s=(vec2(RUN(q+vec2(e,0.)),RUN(q+vec2(0.,e)))-h0)/e*uWave.y*(1.+1.4*smoothstep(.35,.08,deep)); N=normalize(vec3(0.,1.,0.)-A*s.x-B*s.y); foam=smoothstep(.62,.80,h0)*smoothstep(.22,.05,deep)*.35;
  #else
    vec3 w=waves(g,uTime,px); float calm=uWave.y*mix(.32,1.,smoothstep(.05,1.6,deep)); N=normalize(vec3(-w.y*calm,1.,w.z*calm));
    if(open<1.){ float beat=vnoise(g*.11+4.)*6.283, run=sin(uTime*.72+beat)*.5+.5; float d=deep-uWave.w*(.25+.75*(1.-run))-uWave.w*.35*(vnoise(g*1.3)-.5); edge=smoothstep(.0,.018,d); if(uStill>.5) edge=1.; if(edge<=0.) discard; // the water's edge climbs the beach and slides back
      float line=smoothstep(.050+.05*run,.0,d)*(.35+.65*run), roll=fract(uTime*.115+beat*.16-deep*1.35), lace=smoothstep(.80,.97,roll)*smoothstep(1.,.985,roll)*smoothstep(.62,.18,deep); foam=max(line,lace*.9)*froth(g,uTime)+line*.22; }
    if(uStill>.5) foam=0.;
  #endif
  #ifdef WASH
WASH_POOL
  #endif
  if(dot(N,E)<.02) N=normalize(N+E*(.03-dot(N,E))); float nv=max(dot(N,E),0.), fr=.02+.98*pow(1.-min(1.,nv+lost*.10),5.); foam*=1.-.9*uCalm; // waves too small to be drawn still tilt the surface: far water is softer and mirrors less
  // the bed, seen bent through the surface, and what the water swallows of it
  vec2 v=u+(N.xz*mat2(uCam[0].x,uCam[0].z,uCam[1].x,uCam[1].z))*.085*min(thick,1.6)/max(vDeep,.6)*vec2(1.,1.); v=clamp(v,uPx,1.-uPx); float b2=lin(v), th2=(b2-vDeep)*k; if(b2<vDeep){ v=u; th2=thick; } th2=mix(max(th2,0.),60.,open); vec3 bed=textureLod(tIn,v,0.).rgb; vec4 S4=uFar*vec4(vP+vec3(0.,.15,0.),1.); vec3 sc=S4.xyz*.5+.5; float sh=any(lessThan(sc,vec3(0.)))||any(greaterThan(sc,vec3(1.)))?1.:textureLod(tFar,sc,0.);
  float roof=1.; vec3 dim=vec3(1.);
  #ifdef COVER
    { vec3 q=(vP+vec3(0.,.8,0.)-uBox0)/uBox1; float out_=max(max(-q.x,q.x-1.),max(-q.z,q.z-1.)); vec4 L=texture(tLight,((clamp(q,0.,1.)*(uGrid-1.)+.5)/uGrid).xzy); roof=mix(clamp(L.a*1.9-.12,0.,1.),1.,smoothstep(0.,.02,out_)); sh*=smoothstep(.05,.35,roof); dim=mix(L.rgb*L.rgb*L.rgb*L.rgb*1.6,vec3(1.),roof); } // under a rock or an arch: no open sky to mirror, and only the light that finds its way in
  #endif
  vec3 gone=exp(-uSoak*th2*1.25); vec3 lit=dim*(uSunCol*max(uSun.y,0.)*(.35+.65*sh)+mix(uHorizon,uZenith,.5)*.9); float web=0.; if(th2<4.&&far<26.){ vec2 cq=g+N.xz*.2; float c1=vnoise(cq*3.3+uTime*.35), c2=vnoise(cq*3.3-uTime*.29+7.); web=pow(1.-abs(c1-c2)*1.6,9.)*smoothstep(0.,.25,deep)*smoothstep(2.6,.4,deep)*smoothstep(26.,12.,far); } vec3 col=bed*gone*(1.+.9*web*sh)+uDeep*lit*(1.-gone);
  #ifdef WASH
    col=mix(col,lit*vec3(.30,.47,.44)*.62,churn*.55); // full of small bubbles: paler and thicker
  #endif
  float high=uLanes*smoothstep(60.,150.,far); if(high>0.){ vec2 w=vP.xz; float lane=smoothstep(.32,.72,vnoise(vec2(w.x*.011+w.y*.004,w.y*.031-w.x*.010)+uTime*.006)*.62+vnoise(w*.055+uTime*.02)*.38); col+=lit*mix(vec3(.002,.018,.026),vec3(.004,.042,.046),lane)*high; } // from high up: lanes of wind on clear water
  // the sky and whatever stands behind, mirrored
  vec3 R=reflect(-E,N); R.y=abs(R.y)+.01; R=normalize(R); vec3 sky=skyBase(normalize(R+vec3(0.,lost*.16,0.)))*mix(dim*.8,vec3(1.),roof); 
  #if MIRROR>0
    { vec3 o=vP, ray=normalize(vec3(R.x,max(R.y,.015),R.z)); float flat_=uSmooth*smoothstep(18.,55.,far); if(flat_>0.){ vec3 F=reflect(-E,normalize(mix(N,vec3(0.,1.,0.),.88*flat_))); ray=normalize(vec3(F.x,max(abs(F.y),.015),F.z)); } /* far ripples are finer than the picture: a far shore is mirrored faintly, not in torn bars */ float len=max(.35,far*.10); for(int i=0;i<MIRROR;i++){ o+=ray*len; len*=1.42; vec4 c=uProj*vec4(o,1.); if(c.w<=0.) break; vec2 m=c.xy/c.w*.5+.5; if(any(lessThan(m,vec2(0.)))||any(greaterThan(m,vec2(1.)))) break; float z=lin(m); if(z<c.w&&c.w-z<len*1.7+.5&&z>vDeep*.6&&mix(cameraPosition.y,o.y,z/c.w)>vP.y-.03){ /* only what stands above the water is mirrored in it, never its own bed */ vec2 rim=smoothstep(vec2(0.),vec2(.08),m)*smoothstep(vec2(1.),vec2(.92),m); sky=mix(sky,textureLod(tIn,m,0.).rgb,rim.x*rim.y*mix(.94,.62,uCalm)*(1.-.86*flat_)); break; } } }
  #endif
  col=mix(col,sky,fr); { vec3 H=normalize(E+uSun); float nh=max(dot(N,H),0.), al=mix(.0045,.030,smoothstep(8.,260.,far)), D=al/(3.14159*pow(nh*nh*(al-1.)+1.,2.)); col+=uSunCol*min(D*.055*(.02+.98*pow(1.-clamp(dot(H,E),0.,1.),5.)),9.)*sh; }
  if(high>0.){ float spot=max(length(dFdx(vP.xz)),length(dFdy(vP.xz))), lv=max(log2(max(spot*3.2,1.1)),0.), l0=floor(lv), g0=0.; for(int i=0;i<2;i++){ float z=exp2(l0+float(i)), much=i==0?1.-fract(lv):fract(lv); vec2 c=vP.xz/z, id=floor(c); float h=hash(id+l0+float(i)), t=.5+.5*sin(uTime*(.7+1.1*h)+h*61.); vec2 a=fract(c)-.5-.5*(vec2(hash(id+3.),hash(id+7.))-.5); g0+=much*smoothstep(.90,1.,h)*t*t*t*smoothstep(.36,.08,length(a*vec2(.7,1.5))); } vec3 H=normalize(E+uSun); col+=uSunCol*g0*pow(max(H.y,0.),4.)*1.5*high*sh*smoothstep(1100.,500.,far); } // sparks of sun that swell and fade, never smaller than three points of the picture
  col=mix(col,vec3(.80,.82,.82)*lit*.62,clamp(foam,0.,.92)); col=haze(col,cameraPosition,vP,roof); float a=edge*smoothstep(0.,.03,thick)*(1.-smoothstep(500.,1100.,far)); oC=vec4(col*a,a); }`;

const chosen = { swept: [0, 0, 0, 0], dug: [0, 0, 0, 0], gust: 1, reach: 0, thick: 1, beyond: 1, level: [.13, .075], green: [.098, .142, .034], straw: [.300, .238, .112], sedge: [.098, .108, .034], growth: [.11, .40, .34], sea: null, waves: [.62, .30, 0, .10], brook: [0, .05, .55, 2.2], pool: [2.4, .05, 0, 0], soak: [.62, .20, .17], deep: [.012, .055, .062], pebble: [5, 1.45, 1, 0], soil: [1, 1, 1, 1], slope: [1, 1, 1], peat: [2.6, 3.7, 5.4], peatdeep: [.020, .0125, .0065] };
export class Nature {
  // raw: the map of the ground (tools/places/nature.mjs); terrain: the heights the visitor walks on
  constructor(view, group, raw, terrain) {
    this.view = view; const own = group.userData.light?.box?.hour?.view?.nature ?? view.light.view.nature; this.set = { ...chosen, ...(own === true ? {} : own) }; const H = new DataView(raw.buffer, raw.byteOffset, 24), [x0, y0, step] = [0, 4, 8].map(o => H.getFloat32(o, true)), [w, h] = [12, 16].map(o => H.getUint32(o, true)), n = w * h, px = new Uint8Array(n * 4);
    for (let c = 0; c < 4; c++) { let p = 24 + c * n; for (let j = 0; j < h; j++) { let v = 0; for (let i = 0; i < w; i++) { v = v + raw[p++] & 255; px[(j * w + i) * 4 + c] = v; } } }
    const tex = (d, f, t) => { const q = new THREE.DataTexture(d, w, h, f, t); q.minFilter = q.magFilter = THREE.LinearFilter; q.needsUpdate = true; return q; }, rise = new Uint16Array(n), { xs, ys, h: Z } = terrain, find = (a, v, i) => { while (i < a.length - 2 && a[i + 1] <= v) i++; return i; };
    for (let j = 0, b = 0; j < h; j++) { const y = y0 + (j + .5) * step; b = find(ys, y, b); const v = Math.min(1, Math.max(0, (y - ys[b]) / (ys[b + 1] - ys[b]))); for (let i = 0, a = 0; i < w; i++) { const x = x0 + (i + .5) * step; a = find(xs, x, a); const u = Math.min(1, Math.max(0, (x - xs[a]) / (xs[a + 1] - xs[a]))); rise[j * w + i] = THREE.DataUtils.toHalfFloat((Z[b][a] * (1 - u) + Z[b][a + 1] * u) * (1 - v) + (Z[b + 1][a] * (1 - u) + Z[b + 1][a + 1] * u) * v); } }
    // the land round the map, coarser, as far as a visitor can walk: the blades beyond the map stand on it
    const W = 512, R = 1300, cx = x0 + w * step / 2, cy = y0 + h * step / 2, far = new Uint16Array(W * W), at = (a, v) => { let i = 0, k = a.length - 2; while (i < k) { const m = i + k + 1 >> 1; if (a[m] <= v) i = m; else k = m - 1; } return [i, Math.min(1, Math.max(0, (v - a[i]) / (a[i + 1] - a[i])))]; }, col = Array.from({ length: W }, (_, i) => at(xs, cx - R + (i + .5) * 2 * R / W));
    for (let j = 0; j < W; j++) { const [b, v] = at(ys, cy - R + (j + .5) * 2 * R / W); for (let i = 0; i < W; i++) { const [a, u] = col[i]; far[j * W + i] = THREE.DataUtils.toHalfFloat((Z[b][a] * (1 - u) + Z[b][a + 1] * u) * (1 - v) + (Z[b + 1][a] * (1 - u) + Z[b + 1][a + 1] * u) * v); } }
    const wide = new THREE.DataTexture(far, W, W, THREE.RedFormat, THREE.HalfFloatType); wide.minFilter = wide.magFilter = THREE.LinearFilter; wide.needsUpdate = true;
    const V = a => ({ value: new THREE.Vector3(...a) }), T = view.touch, s = this.set; this.rings = T ? [[0, 4.5, .17, 16, 3], [4.5, 13, .36, 18, 2], [13, 34, .85, 16, 1]] : [[0, 7, .115, 18, 4], [7, 21, .25, 26, 2], [21, 62, .60, 24, 1]]; if (T) for (const r of this.rings) r[2] /= Math.sqrt(s.thick);
    const U_ = this.uniforms = {}; Object.assign(U_, { uSwept: { value: new THREE.Vector4(...s.swept) }, uDug: { value: new THREE.Vector4(...s.dug) }, uLevel: { value: new THREE.Vector2(...s.level) }, uBeyond: { value: s.beyond }, tMask: { value: tex(px, THREE.RGBAFormat, THREE.UnsignedByteType) }, tRise: { value: tex(rise, THREE.RedFormat, THREE.HalfFloatType) }, uMask: { value: new THREE.Vector4(x0, y0, 1 / (w * step), 1 / (h * step)) }, tWide: { value: wide }, uWideMap: { value: new THREE.Vector4(cx - R, cy - R, .5 / R, .5 / R) }, uGreen: V(s.green), uStraw: V(s.straw), uSedge: V(s.sedge), uGrowth: V(s.growth), uSea: { value: s.sea ?? -1e4 }, uPebble: { value: new THREE.Vector4(...s.pebble) }, uSoil: { value: new THREE.Vector4(...s.soil) }, uSlope: { value: new THREE.Vector3(...s.slope) }, uReach: { value: this.rings[2][1] }, uGust: { value: s.gust }, uAway: { value: s.away ?? 1e5 }, uEye: { value: new THREE.Vector3() }, uPix: { value: .001 }, uTime: { value: 7 } });
    Object.assign(U_, crown(group.userData.parts)); this.group = group; this.live = new THREE.Scene(); this.rest = new THREE.Group(); this.rest.matrixAutoUpdate = false; this.beds = [];
  }
  // Called once the shared parts of the picture are known: makes the blades, and takes the water out of the still picture.
  plant(header, noise, sky) {
    this.planted = true;
    const view = this.view, T = view.touch, SECT = 12, U = this.uniforms, base = { ...view.shared, ...view.behind, ...U }; let seed = 5; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    const weave = s => s.replace('NOISE', noise).replace('TONE', TONE).replace('SKY', sky).replace('WASHES', () => WASH).replace('WASH_POOL', () => WASH_POOL);
    if (this.set.only !== 'water') this.rings.forEach(([a, b, cell, blades, seg], k) => {
      const P = [], S = [], I = []; for (let i = 0; i < blades; i++) { const at = P.length / 3, ang = i * 2.39996, r = Math.sqrt((i + .5) / blades) * .72, q = [Math.cos(ang) * r, Math.sin(ang) * r, 0, rnd()]; for (let j = 0; j < seg; j++) { const t = seg === 1 ? 0 : j / seg * (seg > 2 ? 1 : 1.1); P.push(-1, t, 0, 1, t, 0); S.push(...q, ...q); if (j) { const o = at + j * 2; I.push(o - 2, o - 1, o + 1, o - 2, o + 1, o); } } const o = at + seg * 2; P.push(0, 1, 0); S.push(...q); I.push(o - 2, o - 1, o); }
      const pos = new THREE.Float32BufferAttribute(P, 3), stem = new THREE.Float32BufferAttribute(S, 4), sectors = Array.from({ length: SECT }, () => []), R = Math.ceil(b / cell) + 1; for (let j = -R; j <= R; j++) for (let i = -R; i <= R; i++) { const d = Math.hypot(i + .5, j + .5) * cell; if (d > b + cell || d < a - cell * 2 - 2) continue; sectors[Math.floor((Math.atan2(i + .5, j + .5) / 6.28319 + 1) % 1 * SECT)].push(i, j); }
      const fade = [0, 1.6, 6][k], m = new THREE.ShaderMaterial({ glslVersion: G, vertexShader: weave(GRASS_VERT), fragmentShader: header + GRASS_FRAG, side: THREE.DoubleSide, defines: { SOFT: 3, LITE: 1, ...(k ? {} : { LIVE: 1 }) }, uniforms: { ...base, uCell: { value: cell }, uRing: { value: new THREE.Vector4(a, b, k ? fade : 1.6, k) }, uWide: { value: [1, 1.6, 3.2][k] * (T ? 1.35 : 1) } } });
      sectors.forEach((c, i) => { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', pos); g.setAttribute('stem', stem); g.setIndex(I); g.setAttribute('cell', new THREE.InstancedBufferAttribute(new Float32Array(c), 2)); g.instanceCount = c.length / 2; const q = new THREE.Mesh(g, m); q.frustumCulled = false; q.matrixAutoUpdate = false; q.raycast = () => {}; q.userData = { mid: (i + .5) / SECT * 6.28319, inner: a }; (k ? this.rest : this.live).add(q); });
    });
    for (const p of this.group.userData.parts) { const n = p.userData.material; if (n !== 'sea' && n !== 'water' && n !== 'pool') continue; const s = this.set, flow = n !== 'sea', V = a => ({ value: new THREE.Vector3(...a) });
      const m = new THREE.ShaderMaterial({ glslVersion: G, vertexShader: WATER_VERT, fragmentShader: weave(WATER_FRAG), transparent: true, depthWrite: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, defines: { WAVES: T ? 9 : 16, MIRROR: T ? 7 : 12, ...(flow && p.geometry.attributes.uv ? { FLOW: 1 } : {}), ...(s.cover ? { COVER: 1 } : {}), ...(this.group.userData.wash ? { WASH: 1 } : {}) }, uniforms: { ...base, tIn: { value: null }, uCam: { value: new THREE.Matrix4() }, uProj: { value: new THREE.Matrix4() }, uSeen: { value: flow ? 1e6 : s.reach || SEEN }, uLift: { value: flow ? 0 : s.waves[3] }, uStill: { value: n === 'pool' ? 1 : 0 }, uCalm: { value: s.calm || 0 }, uLanes: { value: s.lanes || 0 }, uSmooth: { value: s.smooth || 0 }, uSoak: V(flow ? s.peat : s.soak), uDeep: V(flow ? s.peatdeep : s.deep), uWave: { value: new THREE.Vector4(...(n === 'pool' ? s.pool : flow ? s.brook : s.waves)) } } });
      const q = new THREE.Mesh(p.geometry, m); q.matrixAutoUpdate = false; q.matrixWorld.copy(p.matrixWorld); q.matrix.copy(p.matrixWorld); q.frustumCulled = false; q.renderOrder = -1; this.live.add(q); this.beds.push([p, q]); if (flow) p.userData.drawn = false; }
  }
  // which blades can be in view, before the still picture is drawn
  aim(c) {
    const U = this.uniforms, d = c.getWorldDirection(new THREE.Vector3()), yaw = Math.atan2(d.x, -d.z), half = Math.atan(Math.tan(c.fov * Math.PI / 360) * c.aspect), flat = Math.min(1, Math.max(0, (Math.abs(d.y) - .45) * 3)); U.uEye.value.set(c.position.x, -c.position.z, c.position.y); U.uPix.value = 2 * Math.tan(c.fov * Math.PI / 360) / this.view.h; if (this.set.lofty) { const t = Math.max(0, Math.min(1, (this.up - 30) / (this.set.lofty - 30))); U.uPix.value *= (1 - t) ** 2; } /* `lofty`: seen from this height, single blades melt into the ground instead of lying on it as bright dots */
    for (const q of [...this.live.children, ...this.rest.children]) if (q.userData.mid !== undefined) { const t = Math.abs(((q.userData.mid - yaw) % 6.28319 + 9.42478) % 6.28319 - 3.14159); q.visible = !(this.set.lofty && this.up > this.set.lofty) && t < half + .30 + flat * 3.2 + (q.userData.inner ? 0 : .35); }
  }
  // the parts that move, over the finished view
  step(c, time, below) {
    this.uniforms.uTime.value = time; const v = this.view; let any = false; for (const [p, q] of this.beds) { const u = q.material.uniforms; q.visible = p.visible; any ||= q.visible; u.tIn.value = below; u.uCam.value.copy(c.matrixWorld); u.uProj.value.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); } return any || v.tier >= 0;
  }
}
// Roofs and banks that grow (`grows` in the material): their height and slope seen from above, so that the same blades can stand on them.
function crown(parts) {
  const L = parts.filter(p => !p.isInstancedMesh && p.userData.spec?.extras?.grows), none = { tTop: { value: Object.assign(new THREE.DataTexture(new Uint8Array(4), 1, 1), { needsUpdate: true }) }, uTop: { value: new THREE.Vector4(0, 0, 0, 0) } }; if (!L.length) return none;
  const v = new THREE.Vector3(), T = L.map(p => { const q = p.geometry.attributes.position, a = new Float32Array(q.count * 3); for (let i = 0; i < q.count; i++) { v.fromBufferAttribute(q, i).applyMatrix4(p.matrixWorld); a[i * 3] = v.x; a[i * 3 + 1] = -v.z; a[i * 3 + 2] = v.y; } return [a, p.geometry.index.array]; }); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const [a] of T) for (let i = 0; i < a.length; i += 3) { x0 = Math.min(x0, a[i]); x1 = Math.max(x1, a[i]); y0 = Math.min(y0, a[i + 1]); y1 = Math.max(y1, a[i + 1]); }
  x0 -= .6; y0 -= .6; const c = Math.max(.16, Math.sqrt((x1 + .6 - x0) * (y1 + .6 - y0) / 9e5)), w = Math.ceil((x1 + .6 - x0) / c), h = Math.ceil((y1 + .6 - y0) / c), Z = new Float32Array(w * h).fill(-1e4), on = new Uint8Array(w * h);
  for (const [a, I] of T) for (let t = 0; t < I.length; t += 3) { const [A, B, C] = [I[t] * 3, I[t + 1] * 3, I[t + 2] * 3], ax = (a[A] - x0) / c - .5, ay = (a[A + 1] - y0) / c - .5, bx = (a[B] - x0) / c - .5, by = (a[B + 1] - y0) / c - .5, cx = (a[C] - x0) / c - .5, cy = (a[C + 1] - y0) / c - .5, D = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay); if (D < 1e-6) continue;
    for (let j = Math.max(0, Math.ceil(Math.min(ay, by, cy))); j <= Math.min(h - 1, Math.max(ay, by, cy)); j++) for (let i = Math.max(0, Math.ceil(Math.min(ax, bx, cx))); i <= Math.min(w - 1, Math.max(ax, bx, cx)); i++) { const u = ((i - ax) * (cy - ay) - (cx - ax) * (j - ay)) / D, k = ((bx - ax) * (j - ay) - (i - ax) * (by - ay)) / D; if (u < -1e-3 || k < -1e-3 || u + k > 1.001) continue; const z = a[A + 2] * (1 - u - k) + a[B + 2] * u + a[C + 2] * k, o = j * w + i; if (z > Z[o]) { Z[o] = z; on[o] = 1; } } }
  const seen = on.slice(); for (let r = 0; r < 2; r++) { const old = seen.slice(); for (let j = 1; j < h - 1; j++) for (let i = 1; i < w - 1; i++) { const o = j * w + i; if (old[o]) continue; let s = 0, n = 0; for (const k of [o - 1, o + 1, o - w, o + w]) if (old[k]) { s += Z[k]; n++; } if (n) { Z[o] = s / n; seen[o] = 1; } } } // carried a little past the edge, so that the edge itself reads true
  const d = new Uint16Array(w * h * 4), H = THREE.DataUtils.toHalfFloat; for (let j = 1; j < h - 1; j++) for (let i = 1; i < w - 1; i++) { const o = j * w + i; if (!seen[o]) continue; const g = (p, q) => seen[p] && seen[q] ? Math.max(-2, Math.min(2, (Z[p] - Z[q]) / (2 * c))) : 0; d[o * 4] = H(Z[o]); d[o * 4 + 1] = H(on[o]); d[o * 4 + 2] = H(g(o + 1, o - 1)); d[o * 4 + 3] = H(g(o + w, o - w)); }
  const t = new THREE.DataTexture(d, w, h, THREE.RGBAFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return { tTop: { value: t }, uTop: { value: new THREE.Vector4(x0, y0, 1 / (w * c), 1 / (h * c)) } };
}
export const SEEN = 70; // metres: nearer than this the sea shows its bed, beyond it only its surface is drawn. For a pool or a river seen whole, give view.nature.reach (metres) so that the change lies out of sight

// Gives wood its own axes: every piece (corners joined by faces) is measured along, across and through, whatever way it lies. Worked out while a place opens.
export function grain(list) {
  for (const g of list) {
    const P = g.attributes.position, I = g.index?.array, n = P.count; if (!I || g.attributes._g) continue; const up = Int32Array.from({ length: n }, (_, i) => i), find = i => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; }, same = new Map();
    for (let i = 0; i < n; i++) { const k = Math.round(P.getX(i) * 1000) + ',' + Math.round(P.getY(i) * 1000) + ',' + Math.round(P.getZ(i) * 1000), o = same.get(k); if (o === undefined) same.set(k, i); else up[find(i)] = find(o); }
    for (let t = 0; t < I.length; t += 3) { const a = find(I[t]); up[find(I[t + 1])] = a; up[find(I[t + 2])] = find(a); }
    const parts = new Map(); for (let i = 0; i < n; i++) { const r = find(i); if (!parts.has(r)) parts.set(r, []); parts.get(r).push(i); } const out = new Float32Array(n * 4); let id = 0;
    for (const L of parts.values()) {
      const m = [0, 0, 0], C = new Float64Array(6); for (const i of L) { m[0] += P.getX(i); m[1] += P.getY(i); m[2] += P.getZ(i); } m.forEach((v, k) => { m[k] = v / L.length; }); for (const i of L) { const x = P.getX(i) - m[0], y = P.getY(i) - m[1], z = P.getZ(i) - m[2]; C[0] += x * x; C[1] += x * y; C[2] += x * z; C[3] += y * y; C[4] += y * z; C[5] += z * z; }
      let a = C[0] >= C[3] && C[0] >= C[5] ? [1, .01, .02] : C[3] >= C[5] ? [.01, 1, .02] : [.01, .02, 1]; for (let k = 0; k < 24; k++) { const b = [C[0] * a[0] + C[1] * a[1] + C[2] * a[2], C[1] * a[0] + C[3] * a[1] + C[4] * a[2], C[2] * a[0] + C[4] * a[1] + C[5] * a[2]], l = Math.hypot(...b) || 1; a = b.map(v => v / l); }
      const u = Math.abs(a[1]) > .8 ? [1, 0, 0] : [0, 1, 0], b = [a[1] * u[2] - a[2] * u[1], a[2] * u[0] - a[0] * u[2], a[0] * u[1] - a[1] * u[0]], l = Math.hypot(...b), B = b.map(v => v / l), D = [a[1] * B[2] - a[2] * B[1], a[2] * B[0] - a[0] * B[2], a[0] * B[1] - a[1] * B[0]]; id = (id + 1) % 251;
      for (const i of L) { const q = [P.getX(i) - m[0], P.getY(i) - m[1], P.getZ(i) - m[2]]; out.set([a, B, D].map(e => e[0] * q[0] + e[1] * q[1] + e[2] * q[2]), i * 4); out[i * 4 + 3] = id; }
    }
    g.setAttribute('grain', new THREE.BufferAttribute(out, 4));
  }
}
