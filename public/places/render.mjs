// Drawing for 3D places: sun with soft shadows, light traced beforehand (light-<phase>.bin.gz), surfaces drawn from
// photographic-style layers, carved reliefs, sky, haze, and a finish that sharpens while the visitor stands still.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const V3 = (x, y, z) => new THREE.Vector3(x, z, -y), G = THREE.GLSL3; // plan metres to three.js
const get = async (u, how) => { const r = await fetch(u); if (!r.ok) throw new Error(`${u}: ${r.status}`); return how ? r[how]() : r; };
const pixels = async (u, w, h) => { // decoded without colour conversion
  const b = await createImageBitmap(await get(u, 'blob'), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }), W = w || b.width, H = h || b.height, c = new OffscreenCanvas(W, H), x = c.getContext('2d', { willReadFrequently: true }); x.imageSmoothingQuality = 'high'; x.drawImage(b, 0, 0, W, H); b.close(); return x.getImageData(0, 0, W, H);
};

// Shared by the surface shader and the sky.
const SKY = `
uniform vec3 uSun, uSunCol, uZenith, uHorizon;
vec3 skyBase(vec3 d){ float u=pow(clamp(d.y,0.,1.),.55), s=max(dot(d,uSun),0.); vec3 c=mix(uHorizon,uZenith,u); c+=vec3(.55,.42,.25)*pow(s,6.)*(1.-.5*u); return c; }
vec3 haze(vec3 c, vec3 ro, vec3 p, float open){ vec3 v=p-ro; float L=length(v); vec3 d=v/max(L,1e-3); float a=.000052, b=.00011, k=.0022, h0=ro.y+12., dh=v.y; float f=abs(dh*k)>1e-3?(1.-exp(-dh*k))/(dh*k):1.; float t=1.-exp(-L*(a+b*exp(-max(h0,0.)*k)*f)); vec3 s=skyBase(normalize(vec3(d.x,max(d.y,.015),d.z))); return mix(c, s*vec3(.86,.9,.97), clamp(t,0.,1.)*open); }`;
const NOISE = `
float hash(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vnoise(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y); }
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }`;

const VERT = `
in vec4 paint; out vec3 vP, vN, vL; out vec2 vT; out vec4 vC; flat out float vR;
uniform float uTime;
void main(){
  vec4 p=vec4(position,1.); vec3 n=normal; vR=0.; vL=position;
  #ifdef USE_INSTANCING
    mat3 m=mat3(instanceMatrix); p=instanceMatrix*p; n=m*(n/vec3(dot(m[0],m[0]),dot(m[1],m[1]),dot(m[2],m[2]))); vR=fract(dot(instanceMatrix[3].xz,vec2(.7131,.4177))); vL=m*position;
  #endif
  vP=(modelMatrix*p).xyz; vN=normalize(n);
  #ifdef PICTURE
    vT=uv;
  #else
    vT=vec2(0.);
  #endif
  #ifdef PAINT
    vC=paint;
  #else
    vC=vec4(1.);
  #endif
  gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.);
}`;

const FRAG = `
precision highp float; precision highp sampler2DArray; precision highp sampler3D; precision highp sampler2DShadow;
in vec3 vP, vN, vL; in vec2 vT; in vec4 vC; flat in float vR; out vec4 oC;
uniform sampler2DArray tColour, tForm; uniform sampler2D tPic, tPicForm; uniform sampler3D tLight, tLean; uniform sampler2DShadow tFar, tNear;
uniform mat4 uFar, uNear; uniform vec4 uTexel; uniform vec3 uBox0, uBox1, uGrid; uniform float uScale, uSeed, uAge;
uniform vec3 uTint; uniform float uLayer, uSize, uRelief, uRough, uMetal, uPaint, uBumpPic, uBump; uniform vec4 uEvidence; uniform float uKind, uGlow, uLamp, uDim;
${SKY}${NOISE}
struct Mat { vec3 c; vec3 n; float h; };
vec4 form(vec2 uv, float layer){ return texture(tForm, vec3(uv,layer)); }
void lay(vec2 uv, float layer, vec3 U, vec3 W, vec3 N, inout Mat m, float w, float bump){
  vec4 f=form(uv,layer); vec2 s=(f.xy*2.-1.)*bump; m.c+=texture(tColour,vec3(uv,layer)).rgb*w; m.n-=(U*s.x+W*s.y)*w; m.h+=f.z*w; }
float shadowFar(vec3 p){ vec4 q=uFar*vec4(p,1.); vec3 s=q.xyz*.5+.5; if(any(lessThan(s,vec3(0.)))||any(greaterThan(s,vec3(1.)))) return 1.; float a=0.; float r0=ign(gl_FragCoord.xy+uSeed*5.588)*6.283; for(int i=0;i<4;i++){ float r=sqrt((float(i)+.5)/4.)*1.5*uTexel.x, t=r0+float(i)*2.4; a+=texture(tFar,vec3(s.xy+vec2(cos(t),sin(t))*r,s.z)); } return a*.25; }
float shadow(vec3 p, vec3 n){
  float d=dot(n,uSun); vec3 a=p+n*(.02+.05*(1.-max(d,0.))); vec4 q=uNear*vec4(a,1.); vec3 s=q.xyz*.5+.5; vec2 e=abs(q.xy); float edge=max(e.x,e.y);
  if(edge>.98||s.z>1.||s.z<0.) return shadowFar(p+n*(.06+.22*(1.-max(d,0.))));
  float v=0., r0=ign(gl_FragCoord.xy+uSeed*5.588)*6.283; for(int i=0;i<SOFT;i++){ float r=sqrt((float(i)+fract(uSeed*.618))/float(SOFT))*uTexel.z, t=r0+float(i)*2.39996; v+=texture(tNear,vec3(s.xy+vec2(cos(t),sin(t))*r,s.z)); } v/=float(SOFT);
  if(edge>.86) v=mix(v,shadowFar(p+n*(.06+.22*(1.-max(d,0.)))),(edge-.86)/.12); return v; }
vec4 fall(vec3 p, vec3 n){ // light from everywhere but the sun: rgb, and how much sky is in view
  vec3 q=((p+n*.95)-uBox0)/uBox1, k=(q*(uGrid-1.)+.5)/uGrid; float out_=max(max(-q.x,q.x-1.),max(-q.z,q.z-1.)); vec4 L=texture(tLight,k.xzy); vec3 a=(texture(tLean,k.xzy).xyz*2.-1.)*2.; vec3 pn=vec3(n.x,-n.z,n.y);
  vec3 e=L.rgb*L.rgb; e*=e*uScale; e=mix(vec3(dot(e,vec3(.3,.5,.2))),e,.7); e*=clamp(1.+dot(a,pn),.06,2.4); e*=1.+2.4*exp(-dot(e,vec3(.3,.5,.2))*14.); vec3 sky=mix(vec3(.40,.34,.27),mix(uHorizon,uZenith,.45)*1.05,n.y*.5+.5); return mix(vec4(e,L.a),vec4(sky,.9),clamp(max(out_*14.,(p.y-24.)*.2),0.,1.)); }
void main(){
  vec3 N=normalize(vN), N0, E=cameraPosition-vP; float far=length(E); E/=far;
  #ifdef TWOSIDED
    if(!gl_FrontFacing) N=-N;
  #endif
  N0=N; vec3 A=abs(N); Mat m=Mat(vec3(0.),vec3(0.),0.); vec3 P=vP; float occ=1., rough=uRough, bumpK=1.;
  #ifdef LOCAL
    P=vL+vR*7.3;
  #endif
  // the surface itself, projected along the main axis it faces
  #ifdef GROUND
    { float slope=1.-N.y, hill=smoothstep(.012,.075,slope+.05*(vnoise(P.xz*.021)-.5)+.02*(vnoise(P.xz*.11)-.5)), big=vnoise(P.xz*.0031)*.6+vnoise(P.xz*.013)*.4; vec2 g=P.xz; float fadeN=smoothstep(180.,12.,far);
      Mat a=Mat(vec3(0.),vec3(0.),0.), b=a; vec3 U=vec3(1,0,0),W=vec3(0,0,-1); lay(vec2(g.x,-g.y)/6.,8.,U,W,N,a,.62,fadeN); lay(vec2(g.x*.8+g.y*.6,g.x*.6-g.y*.8)/41.,8.,U,W,N,a,.38,.35);
      lay(vec2(g.x,-g.y)/7.,9.,U,W,N,b,.5,fadeN); lay(vec2(g.x*.7-g.y*.7,P.y*1.2+g.x*.3)/53.,9.,U,W,N,b,.5,1.); if(N.y<.72) { b.c=mix(b.c,texture(tColour,vec3(vec2(g.x+g.y,P.y*1.6)/19.,9.)).rgb,.5); }
      float fields=smoothstep(.0,.03,.05-slope)*smoothstep(340.,700.,length(g)); vec2 fc=floor(vec2(g.x*.91+g.y*.4,g.x*-.4+g.y*.91)/vec2(190.,120.)); float crop=hash(fc);
      m.c=mix(a.c,b.c,hill)*mix(vec3(.86,.84,.8),vec3(1.1,1.07,1.),big); m.c=mix(m.c,m.c*mix(vec3(1.12,1.,.78),vec3(.62,.78,.48),step(.55,crop)),fields*.75); m.n=mix(a.n,b.n,hill); m.h=.5; }
  #else
    { float sc=1./uSize; vec3 S=sign(N); vec2 uz=vec2(P.x*S.y,-P.z), ux=vec2(-P.z*S.x,P.y), uy=vec2(P.x*S.z,P.y); float fadeN=smoothstep(120.,15.,far);
      if(A.y>.75) lay(uz*sc,uLayer,vec3(S.y,0,0),vec3(0,0,-1),N,m,1.,fadeN); else { vec2 w=A.xz*A.xz; w=max(w-.12,0.); w/=w.x+w.y; if(w.x>.01) lay(ux*sc,uLayer,vec3(0,0,-S.x),vec3(0,1,0),N,m,w.x,fadeN); if(w.y>.01) lay(uy*sc,uLayer,vec3(S.z,0,0),vec3(0,1,0),N,m,w.y,fadeN); }
      if(uKind<.5&&far<14.&&uLayer<1.5) { vec2 q=(A.y>.75?uz:A.x>A.z?ux:uy)*sc*5.3; vec4 f=form(q,uLayer); m.n-=((A.y>.75?vec3(1,0,0):A.x>A.z?vec3(0,0,-S.x):vec3(S.z,0,0))*(f.x*2.-1.)+(A.y>.75?vec3(0,0,-1):vec3(0,1,0))*(f.y*2.-1.))*.35*smoothstep(14.,3.,far); }
      vec2 st=A.y>.5?P.xz:vec2(P.x+P.z,P.y*.35); float age=vnoise(st*.23)*.5+vnoise(st*.9)*.3+vnoise(st*3.7)*.2; m.c*=.84+.32*age; if(uLayer<.5||(uLayer>1.5&&uLayer<3.5)) m.c=mix(vec3(dot(m.c,vec3(.3,.5,.2)))*vec3(1.03,1.,.94),m.c,.5); } // slow change of tone, so repeats do not show
  #endif
  vec3 c=m.c*uTint; 
  #ifdef LOCAL
    #ifndef LEAF
    c*=.9+.2*vR;
    #endif
  #endif
  N=normalize(N+m.n*uBump);
  #ifdef PICTURE
    { vec2 dx=dFdx(vT), dy=dFdy(vT); vec4 pic=textureGrad(tPic,vT,dx,dy), f=textureGrad(tPicForm,vT,dx,dy); vec3 px=dFdx(vP), py=dFdy(vP); float det=dx.x*dy.y-dx.y*dy.x; vec3 T=normalize((px*dy.y-py*dx.y)*sign(det)), B=-normalize((py*dx.x-px*dy.x)*sign(det));
      #ifdef CARVED
        N=normalize(N-(T*(f.x*2.-1.)+B*(f.y*2.-1.))*uBumpPic); occ*=mix(1.,pic.a,.8); vec3 bare=c; vec3 pt=mix(vec3(dot(pic.rgb,vec3(.3,.5,.2))),pic.rgb,.86)*(.82+.36*vnoise(vec2(vP.x+vP.z,vP.y)*2.3)); c=mix(bare,pt*(.62+.38*bare/max(dot(bare,vec3(.33)),.02)),uPaint); rough=mix(rough,.72,uPaint);
      #else
        N=normalize(N-(T*(f.x*2.-1.)+B*(f.y*2.-1.))*uBumpPic*.7); c=pic.rgb*(.85+.3*m.h); if(uMetal>0.) { c=mix(c,vec3(.72,.48,.22),.35); rough=mix(.28,.5,m.h); }
      #endif
    }
  #endif
  #ifdef PAINT
    occ*=.3+.7*vC.a; { vec3 p=vC.rgb; float w=1.-min(p.r,min(p.g,p.b)); c=uKind>1.5?p*(.8+.4*m.h):mix(c,p*(.75+.5*m.h),uPaint*.9*smoothstep(.3,.5,w)); }
  #endif
  #ifdef LEAF
    c=uTint*(.55+.8*hash(floor(vL.xz*5.)+vR))*mix(vec3(1.),vec3(1.25,1.05,.7),vR*.5); N=normalize(mix(N,vec3(0,1,0),.2));
  #endif
  #ifdef WATER
    { vec2 w=vP.xz*2.; N=normalize(vec3(vnoise(w*2.+3.)-.5,18.,vnoise(w*2.+9.)-.5)); }
  #endif
  // dust on tops that face up, under the open sky
  float ndl=dot(N,uSun), sh=0.; 
  #ifdef LEAF
    ndl=.45+.35*ndl;
  #endif
  if(ndl>0.&&(dot(N0,uSun)>-.08
  #ifdef LEAF
    ||true
  #endif
  )) sh=shadow(vP,N0);
  #ifdef CARVED
    { // small shadows thrown by the carving itself
      if(sh>0.&&far<30.){ vec2 dx=dFdx(vT), dy=dFdy(vT); vec3 px=dFdx(vP), py=dFdy(vP); float det=dx.x*dy.y-dx.y*dy.x; vec3 gu=(px*dy.y-py*dx.y)/det, gv=(py*dx.x-px*dy.x)/det; vec2 L=vec2(dot(uSun,gu)/dot(gu,gu),dot(uSun,gv)/dot(gv,gv)); float up=max(dot(uSun,N0),.05), h=textureLod(tPicForm,vT,0.).z*.2, b=0., j=ign(gl_FragCoord.xy+uSeed*3.1); for(int i=0;i<6;i++){ float t=.012*(float(i)+j+.3); float q=textureLod(tPicForm,vT+L*t,0.).z*.2; b=max(b,(q-h-up*t)*220.); } sh*=1.-clamp(b,0.,.9)*smoothstep(30.,18.,far); } }
  #endif
  vec4 F=fall(vP,N0); vec3 e=F.rgb; { vec4 F2=fall(vP,N); e=mix(e,F2.rgb,.75); }
  vec3 dif=c*(1.-uMetal), f0=mix(vec3(.04),c,uMetal), H=normalize(E+uSun); float nh=max(dot(N,H),0.), nv=max(dot(N,E),.02), al=rough*rough, a2=al*al, D=a2/(3.14159*pow(nh*nh*(a2-1.)+1.,2.)), vis=.25/mix(max(ndl,.05)*nv*2.,max(ndl,.05)+nv,al)*2.; vec3 fr=f0+(1.-f0)*pow(1.-max(dot(H,E),0.),5.);
  vec3 col=uSunCol*max(ndl,0.)*sh*(dif+min(fr*D*vis*3.14159*.25,vec3(6.)));
  col+=dif*e*occ; vec3 R=reflect(-E,N); vec3 rs=mix(skyBase(normalize(vec3(R.x,abs(R.y)*.9+.05,R.z))),e*1.1,clamp(1.-F.a*1.2+rough*.55,0.,1.)); if(R.y<0.) rs=mix(rs,e*.6,clamp(-R.y*3.,0.,1.)); vec3 fe=f0+(max(vec3(1.-rough),f0)-f0)*pow(1.-nv,5.); col+=rs*fe*occ*(1.-.55*rough)*(1.+uMetal*1.5);
  #ifdef LEAF
    col+=c*uSunCol*sh*pow(max(dot(-E,uSun),0.),3.)*.5;
  #endif
  if(uGlow>0.) col=mix(vec3(1.,.16,.02)*.12,uTint,smoothstep(.05,.95,nv))*uGlow*uLamp;
  #ifdef WALL
    if(!gl_FrontFacing) col=c*uDim; // seen only through hairline gaps between faces
  #endif
  if(uEvidence.a>0.){ float g=dot(col,vec3(.3,.5,.2)); col=mix(col,(vec3(g)*.75+.12)*uEvidence.rgb*1.7,uEvidence.a); if(uKind>.9&&uKind<1.1){} }
  #ifdef SEETHROUGH
    { float s=fract(ign(gl_FragCoord.xy)+uSeed*.618); if(s>uAge) discard; }
  #endif
  #ifdef HATCH
    { float s=fract((vP.x+vP.y+vP.z)*.9); col=mix(col,vec3(.05,.035,.02),smoothstep(.86,.9,s)*(1.-smoothstep(.96,1.,s))*.8); }
  #endif
  oC=vec4(haze(col,cameraPosition,vP,clamp(F.a*2.2-.1,0.,1.)),1.);
  #ifdef SEETHROUGH
    oC.a=.5; // no ink lines on dotted parts
  #endif
}`;

const SKYFRAG = `
precision highp float; in vec3 vD; out vec4 oC; ${SKY}${NOISE}
float fbm(vec2 p){ float a=0.,w=.5; for(int i=0;i<6;i++){ a+=w*vnoise(p); p=mat2(1.62,1.18,-1.18,1.62)*p; w*=.5; } return a; }
void main(){ vec3 d=normalize(vD); vec3 c=skyBase(d); float s=max(dot(d,uSun),0.); c+=vec3(1.,.8,.5)*pow(s,350.)*2.5+uSunCol*smoothstep(.99994,.99998,s)*30.;
  if(d.y>.01){ vec2 p=d.xz/(d.y+.09); float hi=fbm(p*vec2(.55,1.5)+vec2(3.1,1.7)), w=fbm(p*vec2(1.7,4.6)+hi*2.); float k=smoothstep(.5,.86,hi*.68+w*.36)*smoothstep(.015,.22,d.y)*.62; c=mix(c,mix(vec3(.93,.92,.92),vec3(1.5,1.28,1.02),pow(s,3.))*1.05,k); }
  oC=vec4(c,1.); }`;

const QUAD = 'out vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.); }';
const FINISH = `
precision highp float; in vec2 u; out vec4 oC; uniform sampler2D tIn, tBloom, tDepth, tFlag; uniform vec2 uPx; uniform float uExp, uInk, uSeed; uniform vec2 uNF;
${NOISE}
float lin(vec2 p){ float z=texture(tDepth,p).r*2.-1.; return 2.*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x)); }
vec3 agx(vec3 v){ const mat3 A=mat3(.842479062253094,.0423282422610123,.0423756549057051,.0784335999999992,.878468636469772,.0784336,.0792237451477643,.0791661274605434,.879142973793104); v=A*v; v=clamp((log2(max(v,1e-10))+12.47393)/(4.026069+12.47393),0.,1.); vec3 x2=v*v,x4=x2*x2; v=15.5*x4*x2-40.14*x4*v+31.96*x4-6.868*x2*v+.4298*x2+.1191*v-.00232;
  float l=dot(v,vec3(.2126,.7152,.0722)); v=pow(max(v,0.),vec3(1.34)); v=l+1.38*(v-l); const mat3 B=mat3(1.19687900512017,-.0528968517574562,-.0529716355144438,-.0980208811401368,1.15190312990417,-.0980434501171241,-.0990297440797205,-.0989611768448433,1.15107367264116); return clamp(B*v,0.,1.); }
void main(){ vec3 c=texture(tIn,u).rgb; vec3 b=(texture(tIn,u+vec2(uPx.x,0.)).rgb+texture(tIn,u-vec2(uPx.x,0.)).rgb+texture(tIn,u+vec2(0.,uPx.y)).rgb+texture(tIn,u-vec2(0.,uPx.y)).rgb)*.25; vec3 sharp=c+clamp((c-b)*.35,-c*.25,c*.35+.02); c=mix(max(sharp,0.),texture(tBloom,u).rgb,.055); vec2 q=u-.5; c*=1.-.28*dot(q,q)*1.6; c=agx(c*uExp);
  if(uInk>0.){ float z=lin(u), e=0.; vec2 k=uPx*1.1; e=abs(lin(u+vec2(k.x,0.))+lin(u-vec2(k.x,0.))-2.*z)+abs(lin(u+vec2(0.,k.y))+lin(u-vec2(0.,k.y))-2.*z); e=smoothstep(.02,.07,e/z)*smoothstep(260.,60.,z); vec2 q=uPx*1.6; float f=min(min(texture(tFlag,u+q).a,texture(tFlag,u-q).a),min(texture(tFlag,u+vec2(q.x,-q.y)).a,texture(tFlag,u+vec2(-q.x,q.y)).a)); e*=smoothstep(.8,.98,min(f,texture(tFlag,u).a)); c=mix(c,vec3(.13,.09,.06),e*uInk); }
  c+=(hash(gl_FragCoord.xy+uSeed)-.5)/255.; oC=vec4(c,1.); }`;
const AO = `
precision highp float; in vec2 u; out vec4 oC; uniform sampler2D tDepth, tIn; uniform vec2 uPx, uNF, uTan; uniform float uSeed;
float lin(vec2 p){ float z=texture(tDepth,p).r*2.-1.; return 2.*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x)); }
vec3 at(vec2 p){ float z=lin(p); return vec3((p*2.-1.)*uTan*z,-z); }
void main(){ vec3 c=texture(tIn,u).rgb; vec3 p=at(u); if(-p.z>140.){ oC=vec4(c,1.); return; }
  vec3 a=at(u+vec2(uPx.x,0.))-p, a2=p-at(u-vec2(uPx.x,0.)), b=at(u+vec2(0.,uPx.y))-p, b2=p-at(u-vec2(0.,uPx.y)); vec3 n=normalize(cross(abs(a.z)<abs(a2.z)?a:a2,abs(b.z)<abs(b2.z)?b:b2)); float r=.75, s=min(r/(-p.z*uTan.y)*.5,.12), o=0., t0=fract(52.9829189*fract(dot(gl_FragCoord.xy+uSeed*5.588,vec2(.06711056,.00583715))))*6.283;
  for(int i=0;i<TAPS;i++){ float k=(float(i)+.5)/float(TAPS), t=t0+float(i)*2.39996; vec3 v=at(u+vec2(cos(t)*uTan.y/uTan.x,sin(t))*s*k)-p; float d=length(v); o+=max(dot(v,n)/max(d,1e-4)-.09,0.)*smoothstep(r*1.6,r*.3,d); }
  o=1.-clamp(o/float(TAPS)*2.1,0.,.85); float l=dot(c,vec3(.3,.5,.2)); oC=vec4(c*mix(o,1.,smoothstep(.7,2.4,l)*.7),1.); }`;
const DOWN = 'precision highp float; in vec2 u; out vec4 oC; uniform sampler2D tIn; uniform vec2 uPx; void main(){ vec3 c=vec3(0.); for(int x=0;x<4;x++) for(int y=0;y<4;y++) c+=min(texture(tIn,u+(vec2(x,y)-1.5)*uPx).rgb,vec3(14.)); oC=vec4(c/16.,1.); }';
const UP = 'precision highp float; in vec2 u; out vec4 oC; uniform sampler2D tIn, tLow; uniform vec2 uPx; void main(){ vec3 c=vec3(0.); for(int x=-1;x<2;x++) for(int y=-1;y<2;y++) c+=texture(tLow,u+vec2(x,y)*uPx).rgb*float((2-abs(x))*(2-abs(y)))/16.; oC=vec4(mix(texture(tIn,u).rgb,c,.62),1.); }';
const COPY = 'precision highp float; in vec2 u; out vec4 oC; uniform sampler2D tIn; uniform float uAlpha; void main(){ oC=vec4(texture(tIn,u).rgb,uAlpha); }';

const FULL = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
export class View {
  constructor(canvas, { touch, tier }) {
    this.gl = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', alpha: false }); this.gl.autoClear = false; this.gl.toneMapping = THREE.NoToneMapping; this.gl.outputColorSpace = THREE.LinearSRGBColorSpace; this.gl.shadowMap.enabled = false; this.gl.info.autoReset = false;
    this.touch = touch; this.tier = tier ?? (touch ? 1 : 2); this.ratio = 1; this.scene = new THREE.Scene(); this.scene.matrixWorldAutoUpdate = false; this.camera = new THREE.PerspectiveCamera(66, 1, .12, 42000); this.camera.rotation.order = 'YXZ';
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.quad.frustumCulled = false; this.flat = new THREE.Scene(); this.flat.add(this.quad); this.still = 0; this.expo = 0; this.key = ''; this.mats = new Map();
    const pass = (f, u, more = {}) => new THREE.ShaderMaterial({ glslVersion: G, vertexShader: QUAD, fragmentShader: f, uniforms: Object.fromEntries(Object.entries(u).map(([k, v]) => [k, { value: v }])), depthTest: false, depthWrite: false, ...more });
    const px = () => new THREE.Vector2(), taps = { TAPS: touch ? 8 : 14 };
    this.finish = pass(FINISH, { tIn: null, tBloom: null, tDepth: null, tFlag: null, uPx: px(), uExp: 1, uInk: 0, uSeed: 0, uNF: px() }); this.ao = pass(AO, { tDepth: null, tIn: null, uPx: px(), uNF: px(), uTan: px(), uSeed: 0 }, { defines: taps }); this.down = pass(DOWN, { tIn: null, uPx: px() }); this.up = pass(UP, { tIn: null, tLow: null, uPx: px() }); this.copy = pass(COPY, { tIn: null, uAlpha: 1 }, { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.ZeroFactor });
  }
  async load(base) {
    const g = this.gl, small = this.touch ? 2 : 1, aniso = Math.min(this.touch ? 4 : 8, g.capabilities.getMaxAnisotropy());
    const [info, light, carved, sculpt] = await Promise.all([get('/places/surfaces/surfaces.json', 'json'), get(base + 'light.json', 'json'), get(base + 'reliefs.json', 'json'), new GLTFLoader().loadAsync(base + 'sculptures.glb')]);
    this.light = light; this.layers = info.layers; const n = info.layers.length, s = info.px / small, [cw, ch] = carved.size.map(v => v / small);
    const [c, h, pc, pf] = await Promise.all([pixels('/places/surfaces/colour.webp', s, s * n), pixels('/places/surfaces/height.webp', s, s * n), pixels(base + 'relief-colour.webp', cw, ch), pixels(base + 'relief-form.webp', cw, ch * 3)]);
    // slopes from heights: x and y slope in units of 1 (45 degrees), then the height itself
    const f = new Uint8Array(s * s * n * 4); for (let l = 0; l < n; l++) { const k = info.layers[l].relief / 255 / (info.layers[l].size / s) / 8, H = (x, y) => h.data[((l * s + ((y + s) % s)) * s + ((x + s) % s)) * 4]; for (let y = 0; y < s; y++) for (let x = 0; x < s; x++) { const o = ((l * s + s - 1 - y) * s + x) * 4, tl = H(x - 1, y - 1), t = H(x, y - 1), tr = H(x + 1, y - 1), a = H(x - 1, y), b = H(x + 1, y), bl = H(x - 1, y + 1), d = H(x, y + 1), br = H(x + 1, y + 1); f[o] = Math.max(0, Math.min(255, 127.5 + 127.5 * k * (tr + 2 * b + br - tl - 2 * a - bl))); f[o + 1] = Math.max(0, Math.min(255, 127.5 + 127.5 * k * (tl + 2 * t + tr - bl - 2 * d - br))); f[o + 2] = H(x, y); f[o + 3] = 255; } }
    const flip = (img, w, H, count) => { const o = new Uint8Array(w * H * count * 4); for (let l = 0; l < count; l++) for (let y = 0; y < H; y++) o.set(img.subarray((l * H + H - 1 - y) * w * 4, (l * H + H - y) * w * 4), (l * H + y) * w * 4); return o; };
    const stack = (d, srgb) => { const t = new THREE.DataArrayTexture(d, s, s, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
    const F = new Uint8Array(cw * ch * 4); for (let i = 0; i < cw * ch; i++) { F[i * 4] = pf.data[i * 4]; F[i * 4 + 1] = pf.data[(i + cw * ch) * 4]; F[i * 4 + 2] = pf.data[(i + cw * ch * 2) * 4]; F[i * 4 + 3] = 255; }
    const flat = (d, srgb) => { const t = new THREE.DataTexture(d, cw, ch); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
    const S = new THREE.Vector3(light.sun[0], light.sun[2], -light.sun[1]).normalize(), col = v => new THREE.Vector3(...v), cube = (fmt) => { const t = new THREE.Data3DTexture(new Uint8Array(4), 1, 1, 1); t.format = THREE.RGBAFormat; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; };
    this.sky = { uSun: { value: S }, uSunCol: { value: col(light.sun_colour) }, uZenith: { value: col(light.zenith) }, uHorizon: { value: col(light.horizon) } };
    this.shared = { ...this.sky, tColour: { value: stack(flip(c.data, s, s, n), true) }, tForm: { value: stack(f) }, tPic: { value: flat(new Uint8Array(pc.data.buffer), true) }, tPicForm: { value: flat(F) }, tLight: { value: cube() }, tLean: { value: cube() }, tFar: { value: null }, tNear: { value: null }, uFar: { value: new THREE.Matrix4() }, uNear: { value: new THREE.Matrix4() }, uTexel: { value: new THREE.Vector4() }, uBox0: { value: new THREE.Vector3() }, uBox1: { value: new THREE.Vector3(1, 1, 1) }, uGrid: { value: new THREE.Vector3(1, 1, 1) }, uScale: { value: light.scale }, uLamp: { value: .05 }, uDim: { value: .2 }, uSeed: { value: 0 }, uTime: { value: 0 } };
    this.slope = carved.slope; this.shapes = {}; sculpt.scene.updateMatrixWorld(true); sculpt.scene.traverse(o => { if (o.isMesh) { const q = o.geometry; q.setAttribute('paint', q.attributes.color); this.shapes[o.name] = { geometry: q, matrix: o.matrixWorld.clone() }; } });
    const dome = new THREE.Mesh(new THREE.BoxGeometry(2, 2, 2), new THREE.ShaderMaterial({ glslVersion: G, uniforms: this.sky, side: THREE.BackSide, depthWrite: false, depthFunc: THREE.LessEqualDepth, vertexShader: 'out vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.); gl_Position=p.xyww; }', fragmentShader: SKYFRAG })); dome.frustumCulled = false; dome.renderOrder = 9; dome.raycast = () => {}; this.scene.add(dome); this.dome = dome;
    const shade = (size) => { const t = new THREE.WebGLRenderTarget(size, size, { colorSpace: THREE.NoColorSpace, format: THREE.RedFormat, type: THREE.UnsignedByteType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); t.depthTexture = new THREE.DepthTexture(size, size, THREE.UnsignedIntType); t.depthTexture.compareFunction = THREE.LessEqualCompare; t.depthTexture.minFilter = t.depthTexture.magFilter = THREE.LinearFilter; return t; };
    this.farMap = shade(Math.min(g.capabilities.maxTextureSize, this.touch ? 2048 : 4096)); this.nearMap = shade(this.touch ? 1024 : 2048); this.shared.tFar.value = this.farMap.depthTexture; this.shared.tNear.value = this.nearMap.depthTexture;
    const dv = 'void main(){ vec4 p=vec4(position,1.);\n#ifdef USE_INSTANCING\np=instanceMatrix*p;\n#endif\ngl_Position=projectionMatrix*viewMatrix*modelMatrix*p; }'; this.depth = new THREE.ShaderMaterial({ glslVersion: G, vertexShader: dv, fragmentShader: 'precision mediump float; out vec4 c; void main(){ c=vec4(1.); }', side: THREE.DoubleSide });
    this.blank = new THREE.ShaderMaterial({ glslVersion: G, vertexShader: dv, fragmentShader: 'precision mediump float; out vec4 c; void main(){ c=vec4(1.); }' });
  }
  // One phase: the model's nodes, the sculptures placed in it, and its traced light.
  async model(base, id) {
    const [gltf, zip] = await Promise.all([new GLTFLoader().loadAsync(`${base}model-${id}.glb`), get(`${base}light-${id}.bin.gz`)]), raw = new Uint8Array(await new Response(zip.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()), box = this.light.phases[id], [nx, ny, nz] = box.size, N = nx * ny * nz, root = gltf.scene, parts = [];
    const vol = planes => { const d = new Uint8Array(N * 4).fill(255); planes.forEach((o, k) => { for (let i = 0; i < N; i++) d[i * 4 + k] = raw[o + i]; }); const t = new THREE.Data3DTexture(d, nx, ny, nz); t.format = THREE.RGBAFormat; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; };
    const light = { a: vol([0, N, 2 * N, 3 * N]), b: vol([4 * N, 5 * N, 6 * N]), box }; const list = [], group = new THREE.Group(); root.updateMatrixWorld(true); root.traverse(o => { if (o.isMesh) list.push(o); });
    const spec = Object.fromEntries(gltf.parser.json.materials.map(m => [m.name, m]));
    const crowd = (geometry, all, ud, near, far) => { // many copies of one shape, thinned to what the camera can see
      const m = new THREE.InstancedMesh(geometry, this.blank, all.length); if (!geometry.boundingSphere) geometry.computeBoundingSphere(); const b = geometry.boundingSphere, S = new Float32Array(all.length * 4), p = new THREE.Vector3(); all.forEach((q, i) => { p.copy(b.center).applyMatrix4(q); S.set([p.x, p.y, p.z, b.radius * q.getMaxScaleOnAxis()], i * 4); }); const M = new Float32Array(all.length * 16); all.forEach((q, i) => q.toArray(M, i * 16)); m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.frustumCulled = false; m.userData = { ...ud, S, M, near, far, all: all.length }; m.matrixAutoUpdate = false; group.add(m); parts.push(m); };
    for (const m of list) { const u = m.userData, ud = { element: u.element, material: u.material, reading: u.reading, spec: spec[u.material], kind: m.name }; if (m.isInstancedMesh) { const all = Array.from({ length: m.count }, (_, i) => { const q = new THREE.Matrix4(); m.getMatrixAt(i, q); return q; }); crowd(m.geometry, all, ud, u.near, u.far); } else { const q = new THREE.Mesh(m.geometry, this.blank); q.userData = ud; q.matrixAutoUpdate = false; group.add(q); parts.push(q); } }
    const Y = new THREE.Vector3(0, 1, 0); for (const p of root.userData.props || []) for (const far of [false, true]) { const s = this.shapes[p.shape + (far ? '_far' : '')]; if (!s) throw new Error('no sculpture ' + p.shape); crowd(s.geometry, p.at.map(([x, y, z, r, k]) => new THREE.Matrix4().compose(V3(x, y, z), new THREE.Quaternion().setFromAxisAngle(Y, r), new THREE.Vector3(k, k, k)).multiply(s.matrix)), { element: p.element, material: p.material, reading: p.reading, spec: spec[p.material], painted: true, kind: p.shape }, far ? undefined : p.near, far ? p.near : undefined); }
    group.userData = { parts, light, props: root.userData.props }; return group;
  }
  // Dry grass and low scrub near the visitor, out on the open ground. height(x, y) gives null where none grows.
  meadow(height) {
    if (!this.grass) { const q = [], n = [], idx = []; let r = 7; const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647; for (let b = 0; b < 26; b++) { const a = rnd() * 6.283, l = .16 + rnd() * .3, d = rnd() * .13, x = Math.cos(a) * d, z = Math.sin(a) * d, lean = .1 + rnd() * .2, w = .006 + rnd() * .006, px = -Math.sin(a) * w, pz = Math.cos(a) * w, k = q.length / 3; q.push(x - px, -.02, z - pz, x + px, -.02, z + pz, x + Math.cos(a) * lean, l, z + Math.sin(a) * lean); for (let j = 0; j < 3; j++) n.push(Math.cos(a) * .4, .9, Math.sin(a) * .4); idx.push(k, k + 1, k + 2); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(q, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); g.setIndex(idx); const N = this.touch ? 1500 : 5200; this.grass = new THREE.InstancedMesh(g, null, N); this.grass.frustumCulled = false; this.grass.matrixAutoUpdate = false; this.grass.raycast = () => {}; const m = this.skin({ isInstancedMesh: true, geometry: g, userData: { spec: { name: 'grass', pbrMetallicRoughness: { baseColorFactor: [.42, .35, .17, 1], roughnessFactor: 1, metallicFactor: 0 }, extras: { surface: 'cloth', leaf: 1 } } } }, { paint: 1, seeThrough: 1 }); this.grass.material = m; this.scene.add(this.grass); }
    const c = this.camera.position, at = this.grassAt; if (at && Math.hypot(at.x - c.x, at.z - c.z) < 5) return; this.grassAt = c.clone(); const M = this.grass, cell = this.touch ? .95 : .78, R = Math.floor(Math.sqrt(M.instanceMatrix.count) / 2), I = Math.round(c.x / cell), J = Math.round(-c.z / cell), t = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), h2 = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); }; let k = 0;
    for (let j = J - R; j < J + R; j++) for (let i = I - R; i < I + R; i++) { const u = h2(i, j), v = h2(j + 9, i - 4), patch = h2(Math.floor(i / 7), Math.floor(j / 7)); if (u > .3 + patch * .6) continue; const x = (i + u) * cell, y = (j + v) * cell, d = Math.hypot(x - c.x, y + c.z) / (R * cell); if (d > 1) continue; const z = height(x, y); if (z === null) continue; const s = (.45 + v * .9) * Math.min(1, (1 - d) * 4); t.compose(V3(x, y, z), q.setFromAxisAngle(up, u * 40), new THREE.Vector3(s, s * (.7 + patch * .7), s)); M.setMatrixAt(k++, t); } M.count = k; M.instanceMatrix.needsUpdate = true;
  }
  // material for one part. look: { label colour, strength, seeThrough, hatch, paint }
  skin(m, look) {
    const s = m.userData.spec, x = s.extras, inst = m.isInstancedMesh, pic = !!m.geometry.attributes.uv && !!x.picture, key = [s.name, inst, pic, !!m.userData.painted, JSON.stringify(look)].join('|'); if (this.mats.has(key)) return this.mats.get(key);
    const layer = this.layers.findIndex(l => l.name === x.surface), L = this.layers[layer], d = { SOFT: this.touch ? 6 : 10 }, person = s.name === 'person'; if (pic) { d.PICTURE = 1; if (x.picture === 'carved') d.CARVED = 1; } if (inst) d.LOCAL = 1; if (s.name === 'ground') d.GROUND = 1; if (x.leaf) { d.LEAF = 1; d.TWOSIDED = 1; } if (s.name === 'textile' || (!inst && ['plaster', 'mudbrick', 'limestone', 'ashlar', 'terrace', 'cedar'].includes(s.name))) d.TWOSIDED = 1; if (d.TWOSIDED && !x.leaf && s.name !== 'textile') d.WALL = 1; if (s.name === 'water') d.WATER = 1; if (m.userData.painted) d.PAINT = 1; if (look.seeThrough < 1) d.SEETHROUGH = 1; if (look.hatch) d.HATCH = 1;
    const p = s.pbrMetallicRoughness, u = { ...this.shared, uTint: { value: new THREE.Vector3(...p.baseColorFactor.slice(0, 3)) }, uLayer: { value: layer }, uSize: { value: x.tile || L.size }, uRelief: { value: L.relief }, uRough: { value: p.roughnessFactor ?? 1 }, uMetal: { value: p.metallicFactor ?? 1 }, uPaint: { value: look.paint }, uBumpPic: { value: this.slope }, uBump: { value: x.bump ?? 1 }, uGlow: { value: x.glow || 0 }, uEvidence: { value: new THREE.Vector4(...(look.colour || [0, 0, 0]), look.strength || 0) }, uKind: { value: person ? 2 : 0 }, uAge: { value: look.seeThrough } };
    const o = new THREE.ShaderMaterial({ glslVersion: G, vertexShader: VERT, fragmentShader: FRAG, uniforms: u, defines: d, side: d.TWOSIDED ? THREE.DoubleSide : THREE.FrontSide, polygonOffset: pic, polygonOffsetFactor: -1, polygonOffsetUnits: -2 }); this.mats.set(key, o); return o;
  }
  show(group) {
    if (this.group) this.scene.remove(this.group); this.group = group; this.scene.add(group); const { light } = group.userData, st = this.light.step, u = this.shared, o = light.box.origin, n = light.box.size; u.tLight.value = light.a; u.tLean.value = light.b; u.uGrid.value.set(n[0], n[2], n[1]); this.raw = light;
    // the shader looks up with x east, y up, z towards plan north
    u.uBox0.value.set(o[0], o[2], -o[1]); u.uBox1.value.set((n[0] - 1) * st, (n[2] - 1) * st, -(n[1] - 1) * st); this.stale = true; this.nearAt = null; this.reset();
  }
  reset() { this.still = 0; }
  shadowCamera(c, r, size) { const S = this.sky.uSun.value, k = new THREE.OrthographicCamera(-r, r, r, -r, 1, 900); k.position.copy(c).addScaledVector(S, 450); k.lookAt(c); k.updateMatrixWorld(true); const v = c.clone().applyMatrix4(k.matrixWorldInverse), t = 2 * r / size; k.position.addScaledVector(new THREE.Vector3().setFromMatrixColumn(k.matrixWorld, 0), Math.round(v.x / t) * t - v.x).addScaledVector(new THREE.Vector3().setFromMatrixColumn(k.matrixWorld, 1), Math.round(v.y / t) * t - v.y); k.updateMatrixWorld(true); k.updateProjectionMatrix(); return k; }
  thin(test, near) { // choose which copies are drawn, and in which detail
    for (const m of this.group.userData.parts) { const u = m.userData; if (!m.isInstancedMesh || !m.visible) continue; const S = u.S, A = m.instanceMatrix.array; let n = 0; for (let i = 0; i < u.all; i++) { const k = test(S[i * 4], S[i * 4 + 1], S[i * 4 + 2], S[i * 4 + 3]); if (k === null) continue; if (u.near !== undefined && k >= u.near * near) continue; if (u.far !== undefined && k < u.far * near) continue; A.set(u.M.subarray(i * 16, i * 16 + 16), n * 16); n++; } m.count = n; m.instanceMatrix.clearUpdateRanges(); m.instanceMatrix.addUpdateRange(0, n * 16); m.instanceMatrix.needsUpdate = true; }
  }
  shadeInto(target, cam, u) { const parts = this.group.userData.parts, hid = []; for (const m of parts) if (m.visible && (m.userData.material === 'ash' || m.userData.solid === false)) { m.visible = false; hid.push(m); } this.dome.visible = false; if (this.grass) this.grass.visible = false; this.scene.overrideMaterial = this.depth; this.gl.setRenderTarget(target); this.gl.clear(); this.gl.render(this.scene, cam); this.gl.setRenderTarget(null); this.scene.overrideMaterial = null; this.dome.visible = true; if (this.grass) this.grass.visible = true; hid.forEach(m => { m.visible = true; }); u.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); }
  draw({ x, y, z, yaw, pitch, moving, ink = 0 }) {
    const g = this.gl, c = this.camera, w = this.w, h = this.h, u = this.shared; c.position.copy(V3(x, y, z)); c.rotation.set(pitch, -yaw, 0); c.clearViewOffset(); c.updateMatrixWorld(true); g.info.reset(); if (this.height) this.meadow(this.height);
    const key = [x, y, z, yaw, pitch].map(v => v.toFixed(4)).join() + ink; if (key !== this.key) { this.key = key; this.still = 0; }
    const N = moving ? 1 : this.touch ? 12 : 20; if (this.still >= N && !this.stale) return false;
    const detail = this.tier > 1 ? 1 : .6;
    if (this.stale) { this.stale = false; const R = 292, k = this.shadowCamera(V3(86, 0, 2), R, this.farMap.width); this.thin(() => 1e9, 1); this.shadeInto(this.farMap, k, u.uFar.value); this.nearAt = null; this.cut = null; }
    const ahead = V3(x + Math.sin(yaw) * 14, y + Math.cos(yaw) * 14, z - 1); if (!this.nearAt || this.nearAt.distanceTo(ahead) > 5) { this.nearAt = ahead.clone(); const R = 27, k = this.shadowCamera(ahead, R, this.nearMap.width), f = new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(k.projectionMatrix, k.matrixWorldInverse)), s = new THREE.Sphere(), e = c.position; this.thin((a, b, d, r) => { s.center.set(a, b, d); s.radius = r; return f.intersectsSphere(s) ? Math.hypot(a - e.x, b - e.y, d - e.z) * 1.6 : null; }, detail); this.shadeInto(this.nearMap, k, u.uNear.value); this.cut = null; }
    u.uTexel.value.set(1 / this.farMap.width, 0, 2.1 / this.nearMap.width, 0);
    const q = this.cut; if (!q || q.p.distanceTo(c.position) > 1.2 || q.d.dot(c.getWorldDirection(new THREE.Vector3())) < .992) { const wide = c.clone(); wide.fov = Math.min(120, c.fov + 16); wide.updateProjectionMatrix(); const f = new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(wide.projectionMatrix, c.matrixWorldInverse)), s = new THREE.Sphere(), e = c.position; this.thin((a, b, d, r) => { s.center.set(a, b, d); s.radius = r + 1.5; const D = Math.hypot(a - e.x, b - e.y, d - e.z); return D > r * 900 || !f.intersectsSphere(s) ? null : Math.max(0, D - r * .6); }, detail); this.cut = { p: c.position.clone(), d: c.getWorldDirection(new THREE.Vector3()) }; }
    const i = this.still, hal = (n, b) => { let f = 1, r = 0; while (n > 0) { f /= b; r += f * (n % b); n = Math.floor(n / b); } return r; }; u.uSeed.value = i; u.uDim.value = .3 / (this.expo || 1); if (i) c.setViewOffset(w, h, hal(i, 2) - .5, hal(i, 3) - .5, w, h);
    g.setRenderTarget(this.main); g.clear(); g.render(this.scene, c); this.calls = g.info.render.calls; this.tris = g.info.render.triangles;
    const nf = [c.near, c.far], tan = Math.tan(c.fov * Math.PI / 360); let img = this.main.texture; const run = (mat, set, to) => { for (const k in set) { const v = mat.uniforms[k]; Array.isArray(set[k]) ? v.value.fromArray(set[k]) : v.value = set[k]; } this.quad.material = mat; g.setRenderTarget(to); g.render(this.flat, FULL); };
    if (this.tier > 0) { run(this.ao, { tDepth: this.main.depthTexture, tIn: img, uPx: [1 / w, 1 / h], uNF: nf, uTan: [tan * c.aspect, tan], uSeed: i }, this.post); img = this.post.texture; }
    run(this.copy, { tIn: img, uAlpha: 1 / (i + 1) }, this.sum); img = this.sum.texture; this.still++; if (i === 0) this.meter(x, y, z, yaw, moving);
    if (i === 0 || i === 7 || i === N - 1) { let from = img; for (const b of this.blur) { run(this.down, { tIn: from, uPx: [.5 / b.width, .5 / b.height] }, b); from = b.texture; } for (let k = this.blur.length - 2; k >= 0; k--) { const b = this.blur[k]; run(this.up, { tIn: b.texture, tLow: this.blur[k + 1].texture === this.spare?.[k + 1]?.texture ? null : (k === this.blur.length - 2 ? this.blur[k + 1] : this.spare[k + 1]).texture, uPx: [1 / this.blur[k + 1].width, 1 / this.blur[k + 1].height] }, this.spare[k]); } }
    run(this.finish, { tIn: img, tBloom: this.spare[0].texture, tDepth: this.main.depthTexture, tFlag: this.main.texture, uPx: [1 / w, 1 / h], uExp: this.expo, uInk: ink, uSeed: i % 7, uNF: nf }, null); return true;
  }
  // The eye opens in the dark: light at the visitor and a few steps ahead sets the exposure.
  meter(x, y, z, yaw, moving) { const { light } = this.group.userData, o = light.box.origin, n = light.box.size, d = light.a.image.data, st = this.light.step; let s = 0, m = 0; for (const [k, w] of [[0, 1], [4, 1.4], [9, 1.4], [16, 1]]) { const i = Math.round((x + Math.sin(yaw) * k - o[0]) / st), j = Math.round((y + Math.cos(yaw) * k - o[1]) / st), l = Math.round((z - o[2]) / st); let v = .55; if (i >= 0 && j >= 0 && l >= 0 && i < n[0] && j < n[1] && l < n[2]) { const q = (i + n[0] * (j + n[1] * l)) * 4; v = ((d[q] / 255) ** 4 * .3 + (d[q + 1] / 255) ** 4 * .5 + (d[q + 2] / 255) ** 4 * .2) * this.light.scale; } v *= 1 + 2.4 * Math.exp(-v * 14); s += w * Math.log(v + .0015); m += w; } const goal = Math.min(24, (.64 / (Math.exp(s / m) + .006) ** .93)); if (moving && this.expo && Math.abs(goal / this.expo - 1) > .01) this.expo += (goal - this.expo) * .06; else if (!moving || !this.expo) this.expo = goal; }
  size(w, h, ratio) {
    this.w = Math.max(2, Math.round(w * ratio)); this.h = Math.max(2, Math.round(h * ratio)); this.gl.setPixelRatio(1); this.gl.setSize(this.w, this.h, false); this.camera.aspect = w / h; this.camera.fov = w < h ? 76 : 64; this.camera.updateProjectionMatrix(); for (const t of [this.main, this.post, this.sum, ...(this.blur || []), ...(this.spare || [])]) t?.dispose();
    const T = (a, b, more = {}) => new THREE.WebGLRenderTarget(a, b, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, ...more }); this.main = T(this.w, this.h, { depthBuffer: true, samples: this.tier > 0 ? 4 : 0 }); this.main.depthTexture = new THREE.DepthTexture(this.w, this.h, THREE.UnsignedIntType); this.post = T(this.w, this.h); this.sum = T(this.w, this.h, { type: THREE.HalfFloatType }); this.blur = []; this.spare = []; for (let k = 1; k < 7; k++) { this.blur.push(T(Math.max(2, this.w >> k), Math.max(2, this.h >> k))); this.spare.push(T(Math.max(2, this.w >> k), Math.max(2, this.h >> k))); } this.still = 0;
  }
}
