// Drawing for 3D places: sun with soft shadows, light traced beforehand (light-<phase>.bin.gz), surfaces drawn from
// photographic-style layers, carved reliefs, sky, haze, and a finish that sharpens while the visitor stands still.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from '../vendor/three/libs/meshopt_decoder.mjs';
import { GAIT, Walkers } from './walkers.mjs';
import { soften } from './edges.mjs';
import { grain, GROUND, Nature, SEEN, SODS, WOOD } from './nature.mjs';
import { comb } from './strands.mjs';
import { Falls } from './falls.mjs';

const V3 = (x, y, z) => new THREE.Vector3(x, z, -y), G = THREE.GLSL3; // plan metres to three.js
// Files carry their version in the address, so that a browser keeps them for good and fetches only what changed.
export const stamp = u => { const v = globalThis.document?.body.dataset[u.startsWith('/places/surfaces/') ? 'surfaces' : 'files']; return v ? `${u}?v=${v}` : u; };
const shape = u => new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(stamp(u));
const get = async (u, how) => { const r = await fetch(stamp(u)); if (!r.ok) throw new Error(`${u}: ${r.status}`); return how ? r[how]() : r; };
const pixels = async (u, w, h) => { // decoded without colour conversion
  const b = await createImageBitmap(await get(u, 'blob'), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }), W = w || b.width, H = h || b.height, c = new OffscreenCanvas(W, H), x = c.getContext('2d', { willReadFrequently: true }); x.imageSmoothingQuality = 'high'; x.drawImage(b, 0, 0, W, H); b.close(); return x.getImageData(0, 0, W, H);
};

// Shared by the surface shader and the sky.
const SKY = `
uniform vec3 uSun, uSunCol, uZenith, uHorizon, uHalo; uniform float uAir;
vec3 skyBase(vec3 d){ float u=pow(clamp(d.y,0.,1.),.55), s=max(dot(d,uSun),0.); vec3 c=mix(uHorizon,uZenith,u); c+=uHalo*pow(s,6.)*(1.-.5*u); return c; }
vec3 haze(vec3 c, vec3 ro, vec3 p, float open){ vec3 v=p-ro; float L=length(v); vec3 d=v/max(L,1e-3); float a=.000052*uAir, b=.00011*uAir, k=.0022, h0=ro.y+12., dh=v.y; float f=abs(dh*k)>1e-3?(1.-exp(-dh*k))/(dh*k):1.; float t=1.-exp(-L*(a+b*exp(-max(h0,0.)*k)*f)); vec3 s=skyBase(normalize(vec3(d.x,max(d.y,.015),d.z))); return mix(c, s*vec3(.86,.9,.97), clamp(t,0.,1.)*open); }`;
// A point whose colour is no number at all (0/0, the root of less than nothing) must never leave a pass: blended into the picture that is kept, it stays black for good. The bits are read, because a phone's compiler may leave out isnan().
const SANE = 'vec3 sane(vec3 c, vec3 d){ uvec3 b=floatBitsToUint(c)&0x7f800000u; return any(equal(b,uvec3(0x7f800000u)))?d:clamp(c,0.,60000.); }';
const NOISE = `
float hash(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vnoise(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y); }
float canopy(vec2 p){ return vnoise(p*.105)+vnoise(p*.27+5.)*.55; } // a forest seen from afar
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }`;
// The mountains round a place, as its relief.webp holds them (view.relief): slope, sun and open sky near by and far off, the river, and a tile of tree crowns drawn at load.
const HILLS = `
uniform highp sampler2DArray tHill; uniform vec4 uHill, uHillBox, uMist; uniform float uTime;
float beyond(vec3 p){ return max(max(uHillBox.x-p.x,p.x-uHillBox.y),max(uHillBox.z+p.z,-p.z-uHillBox.w)); }
float within(vec3 p){ return smoothstep(uHill.x*.98,uHill.x*.86,max(abs(p.x),abs(p.z))); }
vec4 hills(vec3 p){ vec4 w=texture(tHill,vec3(p.xz/(2.*uHill.y)+.5,1.)), n=texture(tHill,vec3(p.xz/(2.*uHill.x)+.5,0.)); return mix(w,n,within(p)); }
float river(vec3 p){ return mix(texture(tHill,vec3(p.xz/(2.*uHill.y)+.5,2.)).g,texture(tHill,vec3(p.xz/(2.*uHill.x)+.5,2.)).r,within(p)); }
// Morning mist lies in the valleys: thick below a height, thinner above it, its top uneven and slowly drifting.
vec3 mist(vec3 c, vec3 ro, vec3 p, float lit){ if(uMist.x<=0.||min(ro.y,p.y)>uMist.y+uMist.w+5.*uMist.z) return c; vec2 q=p.xz*.0011+vec2(uTime*.0016,uTime*.0007); float n=vnoise(q)*.6+vnoise(q*2.7+3.)*.28+vnoise(q*7.1+9.)*.12, base=uMist.y+uMist.w*(n-.5)*2.; float H=uMist.z, a=exp(-max(ro.y-base,0.)/H), b=exp(-max(p.y-base,0.)/H), dy=ro.y-p.y, L=length(p-ro), k=abs(dy)>1.?abs(H*(b-a)/dy):b; k+=max(0.,min(base-p.y,abs(dy)))/max(abs(dy),1.)*step(p.y,base); float t=1.-exp(-uMist.x*L*k); vec3 d=(p-ro)/max(L,1e-3); vec3 m=mix(uHorizon,uZenith,.25)*.80+uSunCol*(.10+.22*pow(max(dot(d,uSun),0.),4.))*lit; return mix(c,m,t); }`;

// A forest from above, 150 m wide, that repeats without a seam: round crowns side by side. [lean x, lean y, height, tone of the tree]
const crowns = n => {
  let s = 1911; const rnd = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }, px = 150 / n, H = new Float32Array(n * n), T = new Uint8Array(n * n), out = new Uint8Array(n * n * 4), m = v => ((v % n) + n) % n;
  const G = 64, g = Float32Array.from({ length: G * G }, rnd), bump = (x, y) => { const u = x / n * G, v = y / n * G, i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, p = (i, j) => g[(((j % G) + G) % G) * G + (((i % G) + G) % G)]; return (p(i, j) * (1 - a) + p(i + 1, j) * a) * (1 - b) + (p(i, j + 1) * (1 - a) + p(i + 1, j + 1) * a) * b; };
  for (let k = 0; k < 620; k++) { const r = 3 + 5 * rnd() ** 1.8, cx = rnd() * n, cy = rnd() * n, up = 5 * rnd(), R = r / px, tone = 30 + 200 * rnd(), flat = .7 + .5 * rnd(), lob = 3 + Math.floor(rnd() * 4), ph = rnd() * 6.3; for (let y = Math.floor(cy - R); y <= cy + R; y++) for (let x = Math.floor(cx - R); x <= cx + R; x++) { const dx = (x - cx) / R, dy = (y - cy) / R, d = Math.hypot(dx, dy) * (1 + .13 * Math.sin(Math.atan2(dy, dx) * lob + ph)); if (d >= 1) continue; const h = up + r * flat * Math.sqrt(1 - d * d) + 1.5 * bump(x, y) + .8 * bump(x * 3.1, y * 2.9), o = m(y) * n + m(x); if (h > H[o]) { H[o] = h; T[o] = tone; } } }
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const o = y * n + x, a = (H[y * n + m(x + 1)] - H[y * n + m(x - 1)]) / (2 * px), b = (H[m(y + 1) * n + x] - H[m(y - 1) * n + x]) / (2 * px), l = Math.hypot(a, b, 1.1); out[o * 4] = 127.5 - 127.5 * a / l; out[o * 4 + 1] = 127.5 - 127.5 * b / l; out[o * 4 + 2] = Math.min(255, H[o] * 21); out[o * 4 + 3] = T[o]; }
  return out;
};

const VERT = `
in vec4 paint; out vec3 vP, vN, vL; out vec2 vT; out vec4 vC; flat out float vR; flat out vec2 vTurn;
#ifdef SPRAY
flat out float vCard; out float vHeight;
#endif
#ifdef FINE
in vec2 uv1; out vec2 vS;
#ifdef USE_INSTANCING
in vec2 spot;
#endif
#endif
#ifdef SWAP
in vec4 mid; in float swap; flat out vec2 vSwap; // where a copy stands, how big it is, and how far away its simple twin takes over (below nought: this is the twin)
#endif
#ifdef EDGE
in vec4 edge; out vec4 vE;
#endif
#ifdef WOOD
in vec4 grain; out vec4 vG;
#endif
uniform float uTime;
#ifdef WALK
${GAIT}
#endif
#ifdef CAST
uniform vec3 uSun;
#endif
void main(){
  vec4 p=vec4(position,1.); vec3 n=normal; vR=0.; vL=position; vTurn=vec2(1.,0.);
  #ifdef USE_INSTANCING
    mat3 m=mat3(instanceMatrix); p=instanceMatrix*p; n=m*(n/vec3(dot(m[0],m[0]),dot(m[1],m[1]),dot(m[2],m[2]))); vR=fract(dot(instanceMatrix[3].xz,vec2(.7131,.4177))); vL=m*position; vTurn=normalize(m[0].xz);
  #endif
  #ifdef WALK
    vR=gait.w; stride(p,n);
    #ifdef CAST
      { float up=max(p.y-seat.y,0.); p.xyz-=uSun*(up/max(uSun.y,.05)); p.y=seat.y+.02; } // the shadow, laid on the ground
    #endif
  #endif
  #ifdef EDGE
    vE=edge;
  #endif
  #ifdef WOOD
    vG=vec4(grain.xyz,grain.w+floor(vR*200.));
  #endif
  #ifdef FINE
    vS=uv1;
    #ifdef USE_INSTANCING
      vS+=spot;
    #endif
  #endif
  vP=(modelMatrix*p).xyz; vN=dot(n,n)>1e-12?normalize(n):vec3(0.,1.,0.); // a corner without a direction would come out as light below nothing, and the glow would spread it
  #ifdef SPRAY
    vCard=fract(dot(floor(normal*61.+.5),vec3(.3713,.7197,.1331))+vR); vHeight=vL.y; // the four corners of a card share one direction, and so one number
  #endif
  #if defined(PICTURE)||defined(SPRAY)||defined(COAT)||defined(PIECE)||defined(SODS)
    vT=uv;
  #else
    vT=vec2(0.);
  #endif
  #ifdef PAINT
    vC=paint;
  #else
    vC=vec4(1.);
  #endif
  #ifdef SWAP
    { float D=max(0.,distance(mid.xyz,cameraPosition)-mid.w)/abs(swap); vSwap=vec2(1.-smoothstep(.85,1.15,D),1.-smoothstep(.5,.85,D)); if(swap<0.) vSwap.x-=2.; }
  #endif
  gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.);
  #ifdef WALK
    vDeep=-(viewMatrix*vec4(vP,1.)).z;
  #endif
}`;

const FRAG = `
precision highp float; precision highp sampler2DArray; precision highp sampler3D; precision highp sampler2DShadow;
${SANE}
in vec3 vP, vN, vL; in vec2 vT; in vec4 vC; flat in float vR; flat in vec2 vTurn; out vec4 oC;
#ifdef SPRAY
flat in float vCard; in float vHeight;
#endif
uniform sampler2DArray tColour, tForm; uniform sampler2D tPic, tPicForm, tPeople, tPeopleForm; uniform sampler3D tLight, tLean; uniform sampler2DShadow tFar, tNear;
uniform mat4 uFar, uNear; uniform vec4 uTexel; uniform vec3 uBox0, uBox1, uGrid, uOpen; uniform float uScale, uSeed, uAge, uHalf; uniform vec4 uWorn; uniform vec3 uLand; uniform float uTurf; uniform vec4 uForest, uMount;
uniform vec3 uTint; uniform float uLayer, uSize, uRough, uMetal, uPaint, uBumpPic, uBump; uniform vec4 uEvidence; uniform vec4 uStone; uniform vec3 uLime; uniform float uKind, uGlow, uLamp, uDim;
${SKY}${NOISE}
#ifdef WALK
in float vFade, vDeep; uniform sampler2D tDepth; uniform vec2 uPx, uNF;
#endif
#ifdef EDGE
in vec4 vE;
#endif
#ifdef HAND
uniform vec3 uHand; // how round the edges are (metres), how much the faces lean this way and that, how much of the clay beneath shows at an edge
#endif
#ifdef FINE
in vec2 vS; uniform sampler2DArray tFine; uniform float uFine;
#endif
#ifdef PIECE
uniform sampler2D tOwn, tOwnForm, tOwnLight, tOwnPaint;
#endif
#ifdef BANDS
uniform vec4 uBands; // how strong the coloured bands are, how much dark crust the open rock carries, how bright its scan is, and 1 for loose sand
#endif
#ifdef SWAP
flat in vec2 vSwap;
#endif
vec3 tone(vec3 q){ float l=dot(q,vec3(.3,.5,.2)); return mix(vec3(l),q,mix(.72,.34,smoothstep(-.05,.45,(q.b-q.r)/max(l,1e-4)))); } // shade under a blue sky: the eye takes most of the blue away, as a camera set for the shade does
struct Mat { vec3 c; vec3 n; float h; };
#ifdef DEEP
// Stones that stand out from their joints: the look into the wall goes on, step by step, until it meets the stone ("deep" in surfaces.json: how far the joints lie behind the faces, in metres).
vec2 slip=vec2(0.); float ledge=1.;
float rise(vec2 uv, float layer, vec2 dx, vec2 dy){ return textureGrad(tForm,vec3(uv,layer),dx,dy).z; }
void sink(vec2 q, float layer, vec3 U, vec3 W, vec3 V, vec3 E, float far, float full){
  float k=smoothstep(22.,11.,far)*full*smoothstep(.04,.34,dot(E,V)); if(k<=0.) return; vec2 uv=q/uSize, dx=dFdx(uv), dy=dFdy(uv); float deep=DEEP*k/uSize, j=ign(gl_FragCoord.xy+uSeed*5.588);
  vec2 d=-vec2(dot(E,U),dot(E,W))*deep/max(dot(E,V),.22), a=uv; float h=rise(uv,layer,dx,dy), top=1., last=h, z=1.;
  for(int i=1;i<=DEEPER;i++){ float n=1.-(float(i)-.5+.5*j)/float(DEEPER); vec2 b=uv+d*(1.-n); float g=rise(b,layer,dx,dy); if(g>=n){ float o=last-z, u=g-n; z=mix(z,n,clamp(o/min(o-u,-1e-4),0.,1.)); break; } last=g; z=n; }
  slip=d*(1.-z); h=z;
  float up=dot(uSun,V); if(up>.02){ vec2 s=vec2(dot(uSun,U),dot(uSun,W))*deep/max(up,.12); float b=0.; for(int i=0;i<5;i++){ float t=(float(i)+j+.25)/5.*(1.02-h); b=max(b,rise(uv+slip+s*t,layer,dx,dy)-h-t-.03); } ledge=1.-smoothstep(0.,.10,b)*k; } }
#endif
// One layer of a surface. free > 0: its pieces are shifted about, so that the repeat of the scan does not show.
void lay(vec2 uv, float layer, vec3 U, vec3 W, inout Mat m, float w, float bump, float free){
  vec2 dx=dFdx(uv), dy=dFdy(uv); vec4 f; vec3 c;
  if(free>0.){ float k=vnoise(uv*free+layer*3.7)*8., i=floor(k), t=k-i; vec2 a=fract(sin(vec2(3.,7.)*(i+layer))*vec2(43.5,87.1)), b=fract(sin(vec2(3.,7.)*(i+1.+layer))*vec2(43.5,87.1)); vec3 c1=textureGrad(tColour,vec3(uv+a,layer),dx,dy).rgb, c2=textureGrad(tColour,vec3(uv+b,layer),dx,dy).rgb; t=smoothstep(.25,.75,t-.35*dot(c1-c2,vec3(1.))); c=mix(c1,c2,t); f=mix(textureGrad(tForm,vec3(uv+a,layer),dx,dy),textureGrad(tForm,vec3(uv+b,layer),dx,dy),t); }
  else {
    #ifdef DEEP
      uv+=slip; c=textureGrad(tColour,vec3(uv,layer),dx,dy).rgb; f=textureGrad(tForm,vec3(uv,layer),dx,dy);
    #else
      c=texture(tColour,vec3(uv,layer)).rgb; f=texture(tForm,vec3(uv,layer));
    #endif
  }
  if(layer>1.5&&layer<3.5){ vec2 q=floor(uv); int n=textureSize(tForm,0).x; float id=floor(texelFetch(tForm,ivec3(ivec2(fract(uv)*float(n)),int(layer)),0).a*255.+.5), part=mod(id,6.); q+=vec2(floor(part/3.)-1.,1.-mod(part,3.)); float a=hash(q*vec2(7.,13.)+floor(id/6.)*1.7), b=hash(q*vec2(5.,11.)+floor(id/6.)*2.3+40.); c*=(layer<2.5?mix(.80,1.17,a):mix(.91,1.08,a))*mix(vec3(1.),vec3(1.05,1.,.90),b); } // every stone its own tone, also where the tile repeats
  vec2 s=(f.xy*2.-1.)*bump; m.c+=c*w; m.n-=(U*s.x+W*s.y)*w; m.h+=f.z*w; }
#ifdef LITE
float fbm3(vec2 p){ return vnoise(p)*.64+vnoise(p*2.6+11.3)*.36; }
#else
float fbm3(vec2 p){ return vnoise(p)*.52+vnoise(p*2.07+11.3)*.29+vnoise(p*4.3+5.1)*.19; }
#endif
// Mineral paint on stone: ground pigments are duller than modern paint, go on in uneven coats, darken in the hollows and rub off where a hand or the rain reaches. up: how far a spot stands out from what is round it (-1 to 1).
vec3 pigment(vec3 k, vec3 stone, vec2 q, float up, float rub){ float l=dot(k,vec3(.3,.5,.2)); k=mix(vec3(l),k,.76)*(.74+.52*fbm3(q*vec2(1.7,1.1)+3.))*(1.+.16*up); k=mix(k,k*vec3(.80,.72,.60),.55*smoothstep(.50,.74,fbm3(q*vec2(2.6,.34)+17.))); float bald=smoothstep(.60,.76,fbm3(q*6.3+29.)*.64+fbm3(q*1.1+7.)*.38+.13*up); return mix(k,stone*1.12,rub*bald); }
#if defined(STONE)||defined(LIME)
// Limestone as at the Kuh-e Rahmat: cloudy beds, ochre stain, healed white cracks, streaks of rain. After the formulas of tools/places/film/surfaces.py.
float crack(vec2 p, float px){ vec2 i=floor(p), f=p-i, o=vec2(0.), r; float d=9., m=9.; for(int y=-1;y<2;y++) for(int x=-1;x<2;x++){ vec2 g=vec2(x,y), k=i+g; vec2 q=g+vec2(hash(k),hash(k+37.7))-f; float e=dot(q,q); if(e<d){ d=e; r=q; o=g; } } for(int y=-1;y<2;y++) for(int x=-1;x<2;x++){ vec2 g=o+vec2(x,y), k=i+g; vec2 q=g+vec2(hash(k),hash(k+37.7))-f, w=q-r; if(dot(w,w)>1e-5) m=min(m,dot(.5*(r+q),normalize(w))); } return m; }
void limestone(inout vec3 c, inout float h, vec2 q, float far){
  float g=dot(c,vec3(.3,.5,.2)), seat=uStone.y; vec2 b=q*vec2(.35,1.5)+seat*17.; float big=fbm3(b*.62), mid=fbm3(b*2.3+3.);
  vec3 s=mix(vec3(.216,.197,.171),vec3(.258,.235,.203),smoothstep(.30,.70,big)); s=mix(s,vec3(.226,.213,.194),.35*smoothstep(.45,.72,mid));
  float st=smoothstep(.56,.76,fbm3(b*vec2(.8,1.3)+vec2(vnoise(q*.7)*1.2,7.))); s=mix(s,vec3(.325,.225,.138),st*.24);
  s*=.94+.12*fbm3(q*vec2(6.,9.));
  #ifndef LITE
  s=mix(s,vec3(.32,.285,.235),.16*smoothstep(.54,.72,fbm3(q*13.+9.))*smoothstep(40.,8.,far));
  #endif
  s*=1.-.10*smoothstep(.52,.72,fbm3(q*vec2(5.1,.26)));
  s*=1.34*mix(1.,g/uStone.z,.5);
  if(far<34.){ float px=length(fwidth(q)); vec2 w=q+vec2(fbm3(q*1.7),fbm3(q*1.7+21.))*.62; float a=crack(w*vec2(.95,1.4),px), t=smoothstep(.009+px*.9,.001,a)*smoothstep(.45,.60,fbm3(q*.8+2.))/(1.+px*60.);
    #ifndef LITE
    float k=crack(w*vec2(3.1,4.4)+5.,px), t2=smoothstep(.014+px*2.8,.002,k)*smoothstep(.50,.66,fbm3(q*1.3+13.))/(1.+px*110.); t=max(t,t2*.6);
    #endif
    t*=smoothstep(34.,16.,far); s=mix(s,vec3(.42,.39,.345),t*.62); }
  c=mix(c,s,uStone.x);
}
// Large dressed blocks laid without mortar: joints as thin as a line, chipped here and there.
float joints(vec3 p, vec3 N, float tall, out float tone){ vec3 A=abs(N); tone=1.; if(A.y>.6) return 0.; float u=A.x>A.z?p.z:p.x, y=p.y/tall, r=floor(y), f=y-r, k=hash(vec2(r,3.7)), cut=(u+k*7.)/(tall*(1.35+.5*k)), n=floor(cut), x=cut-n; float dx=min(x,1.-x)*tall*(1.35+.5*k), dy=min(f,1.-f)*tall; float chip=.0035+.022*smoothstep(.62,.80,vnoise(vec2(u,p.y)*5.3)), px=max(fwidth(u),fwidth(p.y)); tone=.90+.20*hash(vec2(n,r)); return max(smoothstep(chip+px,chip*.3,dx),smoothstep(chip+px,chip*.3,dy))/(1.+px*45.); }
#endif
#ifdef COAT
const vec3 cBlue=vec3(.055,.150,.340), cSky=vec3(.150,.290,.440), cGreen=vec3(.075,.190,.095), cRed=vec3(.360,.050,.028), cGold=vec3(.560,.330,.070), cCream=vec3(.680,.600,.440);
// One upright leaf with a round tip: x across (-1..1), y from foot to tip. Gives 1 inside, and in e how near its edge is.
float leafAt(float x, float y, float wide, out float e){ float top=1.-max(0.,abs(x))*abs(x)*.30; e=min((wide-abs(x))*.8,(top-y)*2.4); return smoothstep(-.01,.01,e); }
// The painter: colours for carved leaves, scrolls and flutes, from the numbers the building code gave each leaf. w: how much of the stone is covered.
vec3 coat(vec2 t, out float w){ w=1.; vec3 c=cCream; float e, soft=clamp(fwidth(t.x)*1.5,0.,1.);
  #if COAT==1
    vec3 far=vec3(.23,.27,.25); for(int r=2;r>=0;r--){ float y=t.y*3.-float(r)*.93+.06, u=t.x+.5*mod(float(r),2.), id=floor(u), x=fract(u)*2.-1.; if(y>-.2&&y<1.1){ float in_=leafAt(x,y,.97,e); vec3 k=mod(id+float(r),3.)<.5?cBlue:mod(id+float(r),3.)<1.5?cGreen:cCream; c=mix(c,mix(cGold,k,smoothstep(.09,.13,e)),in_*step(y,1.)); } } if(t.y>.965) c=cRed; c=mix(c,far,soft);
  #elif COAT==2
    if(t.y<1.5){ float x=fract(t.x)*2.-1., in_=leafAt(x,t.y,.96,e); vec3 k=mod(floor(t.x),2.)<.5?cBlue:cGreen; c=mix(cRed,mix(cGold,k,smoothstep(.13,.17,e)),in_); c=mix(c,vec3(.12,.17,.17),soft); }
    else { float y=t.y-2., x=fract(t.x)*2.-1., in_=leafAt(x,y,.90,e), stem=smoothstep(.20,.16,abs(x))*step(y,.72), cup=smoothstep(.0,.04,.20+.55*max(0.,y-.60)*1.6-abs(x))*step(.60,y)*step(y,.84); c=mix(cCream*.9,mix(cGold,cCream,smoothstep(.08,.12,e)),in_); c=mix(c,cGreen,stem); c=mix(c,cGold,stem*step(.50,y)*step(y,.56)); c=mix(c,cRed,cup); if(y>.86) c=cGreen; c=mix(c,vec3(.34,.33,.22),soft); }
  #elif COAT==3
    if(t.x<39.){ float x=abs(fract(t.x)-.5)*2.; c=mix(cCream,cSky,smoothstep(.22,.30,x)); c=mix(c,cSky*1.15,soft); } else if(t.x<45.) c=cCream; else if(t.x<58.){ float x=abs(fract(t.x)-.5)*2.; c=mix(cCream,cSky,smoothstep(.20,.28,x)); }
    else if(t.x<65.){ vec2 q=vec2(t.x-60.,t.y); float r=length(q), a=atan(q.y,q.x), k=.34*(.80+.20*cos(a*8.)); c=mix(cGold,cBlue,smoothstep(k,k+.03,r)); c=mix(c,cRed,smoothstep(.12,.09,r)); } else c=cSky*1.1;
  #elif COAT==4
    c=vec3(.235,.040,.026);
  #elif COAT==5
    { float x=fract(t.x)*2.-1., m=mod(floor(t.x),4.), y=t.y/.66; float in_=smoothstep(.0,.03,min(.93-abs(x),min((y-.04)*3.-abs(x)*.55,(.99-y)*3.-abs(x)*.9))); vec3 k=m<.5?cRed:cSky; k=mix(k,k*1.35,smoothstep(.5,.0,abs(x))*.6); c=mix(cCream,k,in_); c=mix(c,mix(cCream,cSky,.62),soft*step(t.y,.66)); if(t.y>.72&&t.y<.90) c=cGold; }
  #endif
  return c; }
#endif
float shadowFar(vec3 p){ vec4 q=uFar*vec4(p,1.); vec3 s=q.xyz*.5+.5; if(any(lessThan(s,vec3(0.)))||any(greaterThan(s,vec3(1.)))) return 1.; float a=0.; float r0=ign(gl_FragCoord.xy+uSeed*5.588)*6.283; for(int i=0;i<4;i++){ float r=sqrt((float(i)+.5)/4.)*1.5*uTexel.x, t=r0+float(i)*2.4; a+=texture(tFar,vec3(s.xy+vec2(cos(t),sin(t))*r,s.z)); } return a*.25; }
float shadow(vec3 p, vec3 n){
  float d=dot(n,uSun);
  #ifdef LITE
    vec3 a=p+n*(.06+.12*(1.-max(d,0.))); // a phone's shadow picture is half as fine, so a level floor needs more room or it shades itself in stripes
  #else
    vec3 a=p+n*(.02+.05*(1.-max(d,0.)));
  #endif
  vec4 q=uNear*vec4(a,1.); vec3 s=q.xyz*.5+.5; vec2 e=abs(q.xy); float edge=max(e.x,e.y);
  if(edge>.98||s.z>1.||s.z<0.) return shadowFar(p+n*(.22+.25*(1.-max(d,0.))));
  float v=0., r0=ign(gl_FragCoord.xy+uSeed*5.588)*6.283; for(int i=0;i<SOFT;i++){ float r=sqrt((float(i)+fract(uSeed*.618))/float(SOFT))*uTexel.z, t=r0+float(i)*2.39996; v+=texture(tNear,vec3(s.xy+vec2(cos(t),sin(t))*r,s.z)); } v/=float(SOFT);
  if(edge>.86) v=mix(v,shadowFar(p+n*(.22+.25*(1.-max(d,0.)))),(edge-.86)/.12); return v; }
#ifdef RELIEF
${HILLS}
#endif
vec4 fall(vec3 p, vec3 n){ // light from everywhere but the sun: rgb, and how much sky is in view
  vec3 q=((p+n*uHalf)-uBox0)/uBox1, k=(q*(uGrid-1.)+.5)/uGrid; float out_=max(max(-q.x,q.x-1.),max(-q.z,q.z-1.)); vec4 L=texture(tLight,k.xzy); vec3 a=(texture(tLean,k.xzy).xyz*2.-1.)*2.; vec3 pn=vec3(n.x,-n.z,n.y);
  vec3 e=L.rgb*L.rgb; e*=e*uScale; e=tone(e); e*=clamp(1.+dot(a,pn),.06,2.4); e*=1.+2.4*exp(-dot(e,vec3(.3,.5,.2))*14.); vec3 sky=mix(vec3(.40,.34,.27),mix(uHorizon,uZenith,.45)*1.05,n.y*.5+.5)*uOpen; return mix(vec4(e,L.a),vec4(sky,.9),clamp(max(out_*14.,(p.y-uBox0.y-uBox1.y+4.)*.2),0.,1.)); }
#ifdef SPRAY
float leafy=1., heart=0.; vec3 leafN=vec3(0.,0.,1.); float shine=0.;
#if SPRAY==8
#define LEAFEND .55
#elif SPRAY==7
#define LEAFEND .75
#else
#define LEAFEND .85
#endif
// The outline of a twig drawn on a card: feathered for cypress, loose leaves for the rest.
bool twig(vec2 u, float id, float px){
  #if SPRAY==2
    float x=abs(u.x*2.-1.), y=u.y, w=.9*pow(1.-y,.55)*min(1.,y*7.+.15), k=abs(fract(y*9.-x*4.+id)-.5)*2.; leafy=.55+.6*k; return x<w*(.55+.45*k)&&(k>.30||x<.08);
  #elif SPRAY==3
    for(int l=0;l<3;l++){ vec2 c=vec2(.27,.30)+vec2(hash(vec2(id*17.,float(l))),hash(vec2(float(l)+4.,id*23.)))*vec2(.46,.42); vec2 q=u-c; float a=atan(q.y,q.x)+id*9.+float(l), r=length(q)/(.16+.09*hash(vec2(id,float(l)*3.))); for(int ring=0;ring<3;ring++){ float big=.40+.30*float(ring), b=a*.79577+float(ring)*.37, f=fract(b)-.5, i=floor(b), edge=big*(1.-.9*f*f-.10*smoothstep(.12,.0,abs(f))*float(ring)*.5); if(r<edge){ float in_=big-.30; leafy=mix(.62,1.12,smoothstep(in_,edge,r))*(.92+.16*hash(vec2(i,float(ring)+id)))*(1.-.22*smoothstep(.38,.5,abs(f))); heart=smoothstep(.26,.16,r+.05*sin(a*23.)); return true; } } } return false; // blossoms of five petals
  #elif SPRAY==4
    float x=abs(u.x*2.-1.), k=abs(fract(u.y*17.-x*2.6)-.5)*2.; leafy=.62+.6*k; return x<.05||(k>.42+.35*x&&x<pow(sin(min(1.,u.y*.93+.07)*3.1416),.45)); // leaflets of a palm frond
  #elif SPRAY==5
    vec2 q=vec2((u.x*2.-1.)*.9,u.y+.05); float a=atan(q.x,q.y), r=length(q), k=abs(fract(a*5.2+id*7.)-.5)*2.; leafy=.6+.55*k; return r<.72+.33*hash(vec2(floor(a*5.2+id*7.),id))&&k>.35+.4*r; // a tuft of needles
  #elif SPRAY==6
    float x=u.x*2.-1.; leafy=.7+.45*u.y; return abs(x)<.55*pow(1.-u.y,.6)*min(1.,u.y*4.+.5); // one blade
  #else
    // a shoot with leaves on both sides, the young ones at its tip on top. Each leaf has a midrib, two halves that rise from it, and its own tilt.
    #if SPRAY==7
      const int PAIRS=2; const float LONG=.46, WIDE=.27, OPEN=1.0; // roses: few, broad, with a toothed edge
    #elif SPRAY==8
      const int PAIRS=5; const float LONG=.27, WIDE=.25, OPEN=1.0; // box: small and blunt
    #else
      const int PAIRS=4; const float LONG=.42, WIDE=.175, OPEN=.90; // myrtle, laurel, olive: narrow and pointed
    #endif
    float x=u.x-.5+.05*sin(u.y*4.+id*6.28), side=x<0.?-1.:1.; bool in_=false;
    for(int k=0;k<=PAIRS;k++){ bool tip=k==PAIRS; float n=float(k)/float(PAIRS), h=hash(vec2(id*37.+float(k),side*2.+5.)), h2=hash(vec2(id*11.+float(k)*3.,side+9.)); vec2 at=vec2(0.,.03+(tip?.60:.62*n+.05*side*.5+.05*h)); float a=tip?(h-.5)*.5:side*(OPEN*(1.2-.45*n)+.35*(h-.5)), L=LONG*(1.-.25*n)*(.82+.3*h2); vec2 d=vec2(sin(a),cos(a)), q=vec2(x,u.y)-at; float t=dot(q,d)/L, w=(q.x*d.y-q.y*d.x)/L; if(t<=0.||t>=1.) continue;
      float e=WIDE*2.3*pow(t,.62)*pow(1.-t,LEAFEND);
      #if SPRAY==7
        e*=1.-.10*abs(fract(t*9.)-.5)*2.;
      #endif
      float cover=(e-abs(w))*L/max(px,1e-5)+.5; if(cover<ign(gl_FragCoord.xy+uSeed*5.588)) continue; in_=true;
      float rib=1.-smoothstep(.0,.028+px*.6/L,abs(w)), vein=.5+.5*sin((t-abs(w)*1.1)*44.); leafy=(.74+.46*h)*(1.-.10*vein*smoothstep(.012,.003,px))*mix(1.,1.28,rib*.6)*mix(.72,1.,smoothstep(0.,.35,t)); shine=.5+.5*h2;
      float cup=sign(w)*(-.55)*smoothstep(0.,.03,abs(w)), arch=(t-.35)*1.1; vec2 lean=(vec2(h,h2)-.5)*1.3; leafN=normalize(vec3(vec2(d.y,-d.x)*cup+d*arch+lean,1.)); }
    if(in_) return true;
    if(abs(x)<.010&&u.y<.70){ leafy=.55; return true; } return false; // the stem
  #endif
}
#endif
#ifdef BANDS
// Banded sandstone, as at Petra: iron and manganese stained the beds red, ochre, pale and purple, in waves that cut across the bedding.
vec3 banded(vec3 p, vec3 n, float far){
  float px=clamp(far*.0016,.0,1.), big=vnoise(p.xz*.027)*9.+vnoise(vec2(p.x*.09-p.z*.05,p.y*.05))*4.5, y=p.y+big+1.3*vnoise(vec2(p.x+p.z,p.y*.6)*.31)+.42*vnoise(vec2(p.x-p.z,p.y*1.4)*1.1);
  float a=vnoise(vec2(y*.17,2.7)), b=vnoise(vec2(y*.71,9.1+vnoise(p.xz*.05)*2.)), c=mix(vnoise(vec2(y*3.1,5.3+vnoise(p.xz*.11)*3.)),.5,smoothstep(.25,.8,px)), d=mix(vnoise(vec2(y*11.5,1.9)),.5,smoothstep(.05,.3,px));
  vec3 k=mix(vec3(.470,.250,.175),vec3(.625,.385,.270),a); k=mix(k,vec3(.680,.480,.315),.60*smoothstep(.56,.80,b)); k=mix(k,vec3(.400,.215,.190),.50*smoothstep(.36,.16,b)); k=mix(k,vec3(.745,.590,.480),.46*smoothstep(.60,.86,c)); k=mix(k,vec3(.350,.180,.145),.32*smoothstep(.40,.16,c)); k*=.90+.20*d;
  return k; }
#endif
#if defined(NATURE)&&(defined(GROUND)||defined(GROWN))
uniform float uReach;
${GROUND}
#endif
#ifdef SODS
${SODS}
#endif
#ifdef WOOD
${WOOD}
#endif
#ifdef VISTA
// The look from afar (view.vista): shadows of clouds that drift over the land, orchards and fields round the town, roofs that differ, light on the sea.
#ifndef RELIEF
uniform float uTime;
#endif
uniform vec4 uVista, uTown, uAloft; // uAloft (view.aloft): the lowest and the highest ground with fields, how green they are, how much life lies on roofs and open ground
float drift(vec2 q){ vec2 w=q*.0021+vec2(uTime*.0032,uTime*.0019); float n=vnoise(w)*.6+vnoise(w*2.3+7.)*.28+vnoise(w*5.1+3.)*.12; return smoothstep(.50,.66,n); }
vec3 orchards(vec3 c, vec2 g, float px, float low){ // gardens with hedges and fruit trees, as Appian tells of the quarter beside the town; smooth where a tree is smaller than a point
  vec2 o=max(vec2(uTown.x-g.x,uTown.z-g.y),vec2(g.x-uTown.y,g.y-uTown.w)); float out_=length(max(o,0.)), k=smoothstep(10.,130.,out_+60.*(vnoise(g*.012)-.5))*smoothstep(uAloft.x,uAloft.x+1.8,low+1.2*vnoise(g*.02))*smoothstep(uAloft.y,uAloft.y*.8,low); if(k<=0.) return c;
  vec2 q=mat2(.91,.41,-.41,.91)*g+18.*(vec2(vnoise(g*.006),vnoise(g*.006+9.))-.5), s=vec2(94.,62.), id=floor(q/s), r=(fract(q/s)-.5)*s; float h=hash(id), wild=smoothstep(.42,.66,vnoise(g*.0023+4.)), l=dot(c,vec3(.3,.5,.2)); vec3 crop=h<.34?vec3(.205,.225,.090):h<.58?vec3(.365,.300,.135):h<.80?vec3(.150,.190,.078):vec3(.330,.235,.140); crop=mix(crop,h<.34?vec3(.120,.185,.050):h<.58?vec3(.215,.215,.075):h<.80?vec3(.085,.150,.040):vec3(.180,.140,.085),uAloft.z); wild*=1.-.8*uAloft.z;
  crop*=.82+.36*vnoise(g*.05); float e=min(s.x*.5-abs(r.x),s.y*.5-abs(r.y)), hedge=1.-smoothstep(1.4,2.6+px,e); if(h<.34||(h>.58&&h<.80)){ vec2 t=q/7.4, a=fract(t)-.5+.22*(vec2(hash(floor(t)),hash(floor(t)+5.))-.5); float d=length(a)*7.4, soft=px*.7, tree=1.-smoothstep(2.0-soft,2.5+soft,d); crop=mix(crop,vec3(.062,.088,.036)*(.8+.5*hash(floor(t)+2.)),mix(tree,.34,smoothstep(2.,6.,px))); }
  crop=mix(crop,vec3(.070,.092,.040),hedge*.8/(1.+px*.25)); vec3 scrub=mix(vec3(.300,.265,.150),vec3(.140,.160,.078),smoothstep(.35,.7,vnoise(g*.03)*.6+vnoise(g*.13)*.4)); return mix(c,mix(crop,scrub,wild)*(.75+.5*clamp(l/.4,.5,1.5)),k*uVista.z); }
#ifdef TOPS
// What lies on flat roofs and on open ground in a town, seen from high up. Drawn, not modelled: each place says so under "assumed".
vec3 spread_(vec3 c, vec2 g, float px, float cell, float share, vec2 size, vec3 a, vec3 b, float seed){ // mats, cloths and heaps laid out by hand, each with its small shadow
  vec2 q=g/cell+seed, i=floor(q), f=(q-i-.5)*cell; float h=hash(i+seed*3.1); if(h>share) return c; float t=(hash(i+7.)-.5)*.7+(hash(i+3.)>.5?1.5708:0.), s=.7+.6*hash(i+11.); vec2 o=(vec2(hash(i+17.),hash(i+23.))-.5)*(cell-size.x*1.3); f-=o; vec2 r=vec2(cos(t)*f.x+sin(t)*f.y,cos(t)*f.y-sin(t)*f.x), d=abs(r)-size*s*.5; float e=max(d.x,d.y), w=max(px,.05), on=1.-smoothstep(-w,w,e), dark=1.-smoothstep(0.,.28+w,e);
  vec3 k=mix(a,b,hash(i+31.))*(.82+.3*step(.5,fract(r.x*3.2/size.x))*smoothstep(.12,.04,px)); return mix(c*(1.-.38*dark*(1.-on)),k,on); }
vec3 tops(vec3 c, vec2 g, float px, vec3 N0){
  float slow=vnoise(g*.045)*.6+vnoise(g*.21+5.)*.4, fine=vnoise(g*.9)*.6+vnoise(g*3.1)*.4*smoothstep(.6,.1,px);
  #if TOPS==1 // a flat roof: plaster laid in bays and mended, damp where water stood, mats, drying food, cloth, jars
    vec2 bay=floor(g/vec2(5.3,4.1)+.7*(vnoise(g*.05)-.5)); vec3 o=c*(.80+.36*slow)*(.92+.16*fine)*(.90+.20*hash(bay)); o=mix(o,o*vec3(.62,.60,.60),.55*smoothstep(.60,.80,vnoise(g*.27+9.)*.6+vnoise(g*.8+2.)*.4));
    o=spread_(o,g,px,4.6,.30,vec2(2.6,1.5),vec3(.52,.42,.22),vec3(.62,.54,.36),1.); o=spread_(o,g,px,7.3,.20,vec2(2.0,1.6),vec3(.46,.17,.07),vec3(.34,.33,.10),5.); o=spread_(o,g,px,9.1,.13,vec2(2.4,1.2),vec3(.74,.70,.60),vec3(.17,.22,.36),9.); return spread_(o,g,px,2.7,.16,vec2(.5,.5),vec3(.30,.16,.09),vec3(.42,.25,.14),13.);
  #elif TOPS==4 // painted slopes of a pyramid: laid in courses and mended, washed pale by rain, darker where water runs
    vec3 q=vP; vec2 e=vec2(abs(N0.x)>abs(N0.z)?q.z:q.x,q.y); float run=vnoise(vec2(e.x*.55,e.y*.045))*.6+vnoise(vec2(e.x*1.7,e.y*.09)+7.)*.4, wide=vnoise(e*vec2(.06,.11)+3.)*.6+vnoise(e*.31)*.4, w=max(px,.04), line=1.-smoothstep(.05,.10+w,abs(fract(e.y/2.4)-.5)*2.4*-1.+1.2); vec3 o=c*(.74+.50*wide)*(1.-.42*smoothstep(.52,.85,run)); o=mix(o,vec3(dot(o,vec3(.3,.5,.2)))*vec3(1.55,1.18,.98),.42*smoothstep(.55,.80,wide+.25*(run-.5))); return o*(1.-.20*line*smoothstep(1.2,.2,px));
  #elif TOPS==3 // a paved street with people on it, each with the long shadow the sun gives
    vec3 o=c*(.84+.28*slow)*(.92+.16*fine); o=mix(o,o*vec3(.72,.68,.64),.5*smoothstep(.55,.8,vnoise(g*.07+3.))); float lane=floor(g.x/1.9), h1=hash(vec2(lane,3.)), go=(h1>.5?1.:-1.)*(.7+.6*fract(h1*7.3)), along=g.y+go*uTime+h1*50., row=floor(along/6.5), h2=hash(vec2(lane,row)); vec2 f=vec2((fract(g.x/1.9)-.5)*1.9,(fract(along/6.5)-.5-.5*(fract(h2*9.7)-.5))*6.5);
    if(h2<.34){ float w=max(px,.05), fade=smoothstep(1.2,.35,px); vec2 toSun=vec2(uSun.x,-uSun.z)/max(uSun.y,.2), b=f; float t=clamp(dot(b,-toSun)/max(dot(toSun,toSun),1e-3),0.,1.); o*=1.-.5*fade*(1.-smoothstep(.16,.3+w,length(b+toSun*t))); o=mix(o,mix(vec3(.62,.55,.44),mix(vec3(.45,.13,.08),vec3(.12,.17,.24),step(.5,fract(h2*31.))),step(.45,fract(h2*17.))),fade*(1.-smoothstep(.2,.3+w,length(f)))); }
    return o;
  #elif TOPS==5 // a tiled roof: old and new tiles, soot, lichen, and mended strips
    vec3 o=c*(.66+.62*vnoise(g*.085+7.))*(.80+.40*fine); o=mix(o,vec3(dot(o,vec3(.34,.5,.16)))*vec3(1.12,1.02,.80),.62*smoothstep(.48,.78,vnoise(g*.13+21.)*.55+vnoise(g*.62+3.)*.45)); return mix(o,o*vec3(1.22,1.12,1.02),step(.80,hash(floor(g/vec2(3.1,2.3)))));
  #else // open ground: trodden ways, sweepings, damp and dust
    float way=1.-smoothstep(.0,.055,abs(vnoise(g*.017+3.)-.5)), way2=1.-smoothstep(.0,.05,abs(vnoise(g*.033+31.)-.5)); vec3 o=c*(.84+.30*slow)*(.94+.12*fine); o=mix(o,o*vec3(1.16,1.13,1.08),.6*max(way,way2*.7)); o=mix(o,o*vec3(.66,.62,.58),.6*smoothstep(.62,.82,vnoise(g*.11+13.)*.6+vnoise(g*.47)*.4)); return spread_(o,g,px,6.7,.10,vec2(1.3,1.),vec3(.30,.22,.13),vec3(.22,.17,.12),3.);
  #endif
}
#endif
#endif
void main(){
  #if defined(NATURE)&&defined(WATER)&&WATER==2
    if(distance(cameraPosition,vP)<${SEEN.toFixed(1)}) discard; // nearer than this the water is drawn by nature.mjs
  #endif
  #ifdef SWAP
    { float k=ign(gl_FragCoord.xy+uSeed*5.588); if(vSwap.x<-.5?vSwap.x+2.>k:vSwap.x<=k) discard; } // the two copies share the picture's points while one takes over from the other
  #endif
  #ifdef WALK
    { float d=texture(tDepth,gl_FragCoord.xy*uPx).r*2.-1., z=2.*uNF.x*uNF.y/(uNF.y+uNF.x-d*(uNF.y-uNF.x)); if(vFade<.99&&vFade<ign(gl_FragCoord.xy)) discard;
      #ifdef CAST
        if(abs(z-vDeep)>.12+.02*z) discard; float s=shadow(vP,vec3(0.,1.,0.)); if(s<.02) discard; vec3 sky=fall(vP,vec3(0.,1.,0.)).rgb; float a=dot(uSunCol,vec3(.3,.5,.2))*uSun.y; oC=vec4(0.,0.,0.,s*a/(a+dot(sky,vec3(.3,.5,.2)))); return;
      #else
        if(z<vDeep-.04) discard;
      #endif
    }
  #endif
  #ifdef SPRAY
    if(!twig(vT,vCard,length(fwidth(vT))*.7)) discard;
  #endif
  vec3 N=normalize(vN), N0, E=cameraPosition-vP; float far=length(E); E/=far;
  #ifdef TWOSIDED
    if(!gl_FrontFacing) N=-N;
  #endif
  #ifdef RELIEF
    vec4 hl=hills(vP); float hw=smoothstep(4.,45.,beyond(vP))*smoothstep(uHill.y*.985,uHill.y*.96,max(abs(vP.x),abs(vP.z)));
    #ifdef GROUND
      { vec2 hn=hl.xy*2.-1.; N=normalize(mix(N,vec3(hn.x,sqrt(max(1.-dot(hn,hn),.01)),-hn.y),hw)); }
    #endif
  #endif
  N0=N; vec3 A=abs(N); Mat m=Mat(vec3(0.),vec3(0.),0.); vec3 P=vP; float occ=1., rough=uRough, bumpK=1., worn=0.; vec3 over=vec3(0.);
  #ifdef LOCAL
    P=vL+vR*7.3;
  #endif
  // the surface itself, projected along the main axis it faces
  #if (defined(GROUND)||defined(GROWN))&&defined(NATURE)
    living(m,P,N0,far,rough,bumpK); m.c/=uTint;
    #ifdef GROUND
    if(1.-N.y>.12){ Mat d=Mat(vec3(0.),vec3(0.),0.); lay(vec2(P.x*.8-P.z*.6,P.y*1.1)/9.,9.,normalize(vec3(.8,.2,-.6)),vec3(0,1,0),d,1.,1.,1.7); float k=smoothstep(.20,.42,1.-N.y+.12*(vnoise(P.xz*.21)-.5)); m.c=mix(m.c,d.c*.8,k); m.n=mix(m.n,d.n,k); }
    #endif
  #elif defined(GROUND)
    { float slope=1.-N.y, wide=vnoise(P.xz*.0031)*.6+vnoise(P.xz*.013)*.4, patchy=vnoise(P.xz*.09)*.5+vnoise(P.xz*.31)*.3+vnoise(P.xz*1.3)*.2, hill=smoothstep(.02,.10,slope+.06*(vnoise(P.xz*.021)-.5)+.03*(vnoise(P.xz*.11)-.5)); vec2 g=vec2(P.x,-P.z); float fadeN=smoothstep(200.,10.,far); vec3 U=vec3(1,0,0), W=vec3(0,0,-1); Mat a=Mat(vec3(0.),vec3(0.),0.), b=a, d=a;
      lay(g/4.6,8.,U,W,a,1.,fadeN,2.3); lay(g/2.7,7.,U,W,b,1.,fadeN,2.3); float bare=smoothstep(.40,.60,patchy-uTurf+.35*(b.h-a.h)+.18*uWorn.w*(1.-smoothstep(uWorn.z*uLand.z,uWorn.z,length(vec2(P.x-uWorn.x,P.z+uWorn.y))))); // soil shows through the grass, most of all where people walk
      m.c=mix(a.c*mix(vec3(.80,.82,.74),vec3(1.02,.98,.90),smoothstep(.2,.7,wide)),b.c*vec3(.86,.83,.78),bare); m.n=mix(a.n,b.n,bare); m.h=mix(a.h,b.h,bare);
      if(hill>.01){ lay(vec2(g.x*.8+g.y*.6,P.y*1.1+g.x*.2)/9.,9.,normalize(vec3(.8,.2,-.6)),vec3(0,1,0),d,.5,fadeN,1.7); lay(vec2(g.x*.7-g.y*.7,P.y*1.2+g.x*.3)/61.,9.,normalize(vec3(.7,.3,.7)),vec3(0,1,0),d,.5,1.,0.); float r=clamp(hill*1.25-.35*smoothstep(.45,.7,vnoise(P.xz*.05)*.6+vnoise(P.xz*.23)*.4),0.,1.);
        #ifdef WOODED
          { float w=vnoise(P.xz*.16)*.5+vnoise(P.xz*.43)*.3+vnoise(P.xz*.021)*.4, k=smoothstep(.42,.66,w)*smoothstep(60.,260.,length(g)); d.c=mix(d.c,vec3(.115,.150,.062)*(.55+1.1*vnoise(P.xz*.7)),k*.86); d.h=mix(d.h,.6,k); r=max(r,k*hill); } // oak scrub and pine on the slopes
        #endif
        #ifdef BANDS
          d.c=banded(P,N,far)*(dot(d.c,vec3(.3,.5,.2))/.36)/uTint;
        #endif
        m.c=mix(m.c,d.c*vec3(.86,.83,.79),r); m.n=mix(m.n,d.n,r); m.h=mix(m.h,d.h,r); }
      #if defined(FOREST)&&defined(RELIEF)
        { vec2 q=P.xz; float off=max(smoothstep(uForest.z,uForest.z*1.35,length(q-uForest.xy)),.92*smoothstep(70.,190.,far)*smoothstep(.25,.75,hill+.5*(vnoise(q*.035)-.5))); if(off>.001){
          float big=vnoise(q*.0053+9.)*.6+vnoise(q*.017+4.)*.4, high=smoothstep(uForest.w,uForest.w*1.5,P.y+300.*(vnoise(q*.0017)-.5)+160.*(big-.5));
          vec3 w=A*A; w*=w; w/=w.x+w.y+w.z; vec2 fx=vec2(P.z*.055,P.y*.0085), fz=vec2(P.x*.055+7.,P.y*.0085);
          float streak=(vnoise(fx)*.5+vnoise(fx*vec2(3.1,2.3))*.3+vnoise(fx*vec2(8.3,5.))*.2)*w.x+(vnoise(fz)*.5+vnoise(fz*vec2(3.1,2.3))*.3+vnoise(fz*vec2(8.3,5.))*.2)*(1.-w.x), crack=vnoise(vec2((P.x+P.z)*.021,P.y*.075))*.6+vnoise(vec2((P.x-P.z)*.06,P.y*.19))*.4;
          // two forests, of larger and of smaller trees, in patches: so the tile's repeat does not show
          vec4 cr=vec4(0.); vec3 cn=vec3(0.); vec3 gx=dFdx(P), gy=dFdy(P); float pick=smoothstep(.44,.56,vnoise(q*.011+21.)*.7+vnoise(q*.047)*.3);
          #ifdef LITE
            w=w.y>=max(w.x,w.z)?vec3(0.,1.,0.):w.x>w.z?vec3(1.,0.,0.):vec3(0.,0.,1.); pick=step(.5,pick); // a phone looks each spot up once
          #endif
          for(int i=0;i<2;i++){ float ww=i==0?pick:1.-pick; if(ww<.02) continue; float sc=i==0?1./150.:1./97.; mat2 tw=i==0?mat2(1.,0.,0.,1.):mat2(.809,.588,-.588,.809);
            if(w.y>.06){ vec4 t=textureGrad(tHill,vec3(tw*P.xz*sc,3.),tw*gx.xz*sc,tw*gy.xz*sc); vec2 e=(t.xy*2.-1.)*tw; cr+=t*w.y*ww; cn+=vec3(e.x,0.,e.y)*w.y*ww; }
            if(w.x>.06){ vec4 t=textureGrad(tHill,vec3(tw*P.zy*sc+.31,3.),tw*gx.zy*sc,tw*gy.zy*sc); vec2 e=(t.xy*2.-1.)*tw; cr+=t*w.x*ww; cn+=vec3(0.,e.y,e.x)*w.x*ww; }
            if(w.z>.06){ vec4 t=textureGrad(tHill,vec3(tw*P.xy*sc+.57,3.),tw*gx.xy*sc,tw*gy.xy*sc); vec2 e=(t.xy*2.-1.)*tw; cr+=t*w.z*ww; cn+=vec3(e.x,e.y,0.)*w.z*ww; } }
          float cling=vnoise(vec2((P.x+P.z)*.028,P.y*.024))*.5+vnoise(vec2((P.x-P.z)*.075+3.,P.y*.062))*.3+vnoise(q*.19)*.2, cliff=smoothstep(.39,.50,slope+.30*(big-.5)+.18*(streak-.5)-.80*(cling-.42)+.10*(cr.b-.5)); // scrub and trees cling to every ledge
          float k=off*(1.-cliff*.93)*(1.-high)*smoothstep(.13,.24,big+.25*hill);
          vec3 leaves=mix(mix(vec3(.030,.058,.018),vec3(.078,.112,.030),cr.a),mix(vec3(.052,.078,.024),vec3(.120,.128,.042),cr.a),smoothstep(.45,.75,vnoise(q*.0071+2.)*.6+vnoise(q*.031+5.)*.4)); leaves*=mix(.30,1.22,smoothstep(.10,.85,cr.b));
          vec3 stone=mix(vec3(.335,.325,.300),vec3(.205,.205,.195),smoothstep(.42,.68,streak))*(.72+.5*crack)*(dot(d.c,vec3(.3,.5,.2))/.30*.45+.60); stone=mix(stone,vec3(.120,.125,.060),.55*smoothstep(.52,.72,vnoise(q*.043+3.)*.5+crack*.5));
          vec3 puna=mix(vec3(.215,.190,.095),vec3(.150,.150,.070),vnoise(q*.006))*(.75+.5*vnoise(q*.05)); puna=mix(puna,stone,smoothstep(.26,.40,slope+.2*(big-.5)));
          m.c=mix(m.c,puna,off*high); m.c=mix(m.c,stone,off*cliff*(1.-high)); m.c=mix(m.c,leaves,k); m.h=mix(m.h,.4+.5*cr.b,k); m.n=mix(m.n,cn*1.15,k); m.n+=off*cliff*(1.-k)*vec3(streak-.5,crack-.5,streak-.5)*.5;
          float rv=off*smoothstep(.30,.62,river(P)); if(rv>0.){ float foam=smoothstep(.52,.74,vnoise(q*.13)*.5+vnoise(q*.37)*.5); m.c=mix(m.c,mix(vec3(.105,.120,.090),vec3(.52,.54,.50),foam*.75),rv); m.n*=1.-rv; m.h=mix(m.h,.6,rv); rough=mix(rough,.30+.4*foam,rv); } } }
      #elif defined(FOREST)
        { vec2 q=P.xz; vec3 w=A*A*A; w/=w.x+w.y+w.z; float crown=canopy(P.xz)*w.y+canopy(P.xy+31.)*w.z+canopy(P.zy+57.)*w.x; vec3 P2=P+uSun*2.6; float shade=canopy(P2.xz)*w.y+canopy(P2.xy+31.)*w.z+canopy(P2.zy+57.)*w.x; float off=max(smoothstep(uForest.z,uForest.z*1.35,length(q-uForest.xy)),.92*smoothstep(70.,190.,far)*smoothstep(.25,.75,hill+.5*(vnoise(q*.035)-.5))); if(off>.001){ float high=smoothstep(uForest.w,uForest.w*1.6,P.y+220.*(vnoise(q*.0017)-.5)), gaps=vnoise(q*.017+4.)*.5+vnoise(q*.0053+9.)*.5;
          float cliff=smoothstep(.34,.50,slope+.26*(vnoise(vec2(q.x*.021+q.y*.017,P.y*.012))-.5)+.10*(vnoise(vec2((q.x-q.y)*.05,P.y*.03))-.5)), k=off*(1.-cliff)*(1.-high)*smoothstep(.16,.30,gaps+.25*hill), near=smoothstep(4200.,300.,far);
          vec3 leaves=mix(vec3(.020,.040,.012),vec3(.088,.125,.034),smoothstep(.35,1.25,crown))*(.72+.62*vnoise(q*.031+2.)); leaves*=clamp(1.+1.5*near*(crown-shade),.35,1.8); m.c=mix(m.c,leaves,k); m.h=mix(m.h,.45+.4*crown,k);
          vec3 stone=m.c*vec3(.80,.80,.78)*(.45+.55*vnoise(vec2((q.x+q.y)*.09,P.y*.016))+.45*vnoise(vec2((q.x-q.y)*.33,P.y*.11))); m.c=mix(m.c,stone,off*cliff); } } // cloud forest: crowns with shade between them, and bare streaked rock where it is too steep
      #endif
      #ifdef BANDS
        { float l=dot(m.c,vec3(.3,.5,.2)), sand=smoothstep(.62,.30,hill); vec3 k=mix(vec3(.440,.318,.232),vec3(.545,.412,.310),smoothstep(.3,.7,wide)); k=mix(k,vec3(.375,.250,.180),.5*smoothstep(.55,.8,patchy)); m.c=mix(m.c,k*mix(1.,clamp(l/uBands.z,.5,1.7),.6)/uTint,sand); } // sand washed down from these rocks
      #endif
      if(far<90.){ vec2 q=P.xz; float e=.12, h0=vnoise(q*.55)+.35*vnoise(q*1.9), hx=vnoise((q+vec2(e,0.))*.55)+.35*vnoise((q+vec2(e,0.))*1.9), hz=vnoise((q+vec2(0.,e))*.55)+.35*vnoise((q+vec2(0.,e))*1.9); m.n-=vec3(hx-h0,0.,hz-h0)/e*.30*smoothstep(90.,20.,far); m.c*=.90+.16*h0; } // small rises and hollows
      m.c*=.86+.28*vnoise(P.xz*.021+9.);
      float fields=smoothstep(.0,.03,.05-slope)*smoothstep(uLand.x,uLand.y,length(g));
        #ifdef TOPS
          fields*=1.-uAloft.w; // from high above, the fields of aloft take their place
        #endif
      vec2 fc=floor(vec2(g.x*.91-g.y*.4,g.x*-.4-g.y*.91)/vec2(190.,120.)); float crop=hash(fc);
      m.c=mix(m.c,m.c*mix(vec3(1.10,.98,.76),vec3(.52,.66,.40),step(.55,crop)),fields*.75);
      #ifdef MOUNT
        { vec2 q=g-uMount.xy; float d=length(q), on=smoothstep(uMount.z,uMount.z*.82,d); if(on>.001){ // a planted mountain: plots of vines below, woods above, a bare top, and gullies that run down
          float a=atan(q.y,q.x), wob=vnoise(P.xz*.0021)*.6+vnoise(P.xz*.0083)*.4, up=P.y+260.*(wob-.5), gully=vnoise(vec2(a*17.+3.*vnoise(P.xz*.0011),d*.00035))*.6+vnoise(vec2(a*43.+2.*wob,d*.0007+5.))*.4;
          vec2 pl=mat2(.92,.39,-.39,.92)*q/vec2(150.,95.)+wob*1.5, c0=floor(pl), f0=abs(fract(pl)-.5); float kind=hash(c0), hedge=smoothstep(.43,.49,max(f0.x,f0.y));
          vec3 vines=mix(mix(vec3(.150,.170,.062),vec3(.225,.205,.095),smoothstep(.35,.75,kind)),vec3(.090,.110,.048),step(.82,kind)); vines=mix(vines,vec3(.070,.090,.038),hedge*.7);
          vec3 woods=vec3(.058,.082,.034)*(.65+.8*vnoise(P.xz*.017)), top=vec3(.235,.205,.170)*(.8+.4*vnoise(P.xz*.009)), k=mix(vines,woods,smoothstep(uMount.w*.75,uMount.w*1.15,up)); k=mix(k,top,smoothstep(uMount.w*1.9,uMount.w*2.35,up));
          m.c=mix(m.c,k*(1.-.45*smoothstep(.52,.30,gully)),on*.92); } }
      #endif
      }
  #elif !defined(SPRAY)
    { float sc=1./uSize; vec3 S=sign(N); vec2 uz=vec2(P.x*S.y,-P.z), ux=vec2(-P.z*S.x,P.y), uy=vec2(P.x*S.z,P.y); float fadeN=smoothstep(120.,15.,far);
      #ifdef DEEP
        { vec3 V=A.y>.75?vec3(0,S.y,0):A.x>A.z?vec3(S.x,0,0):vec3(0,0,S.z); float square=max(max(A.x,A.z),A.y); if(square>.86) sink(A.y>.75?uz:A.x>A.z?ux:uy,uLayer,A.y>.75?vec3(S.y,0,0):A.x>A.z?vec3(0,0,-S.x):vec3(S.z,0,0),A.y>.75?vec3(0,0,-1):vec3(0,1,0),V,E,far,smoothstep(.86,.96,square)); }
      #endif
      float fr=uLayer<1.5||uLayer==4.||uLayer==7.?1.7:0.; if(A.y>.75) lay(uz*sc,uLayer,vec3(S.y,0,0),vec3(0,0,-1),m,1.,fadeN,fr); else { vec2 w=A.xz*A.xz; w=max(w-.12,0.); w/=w.x+w.y; if(w.x>.01) lay(ux*sc,uLayer,vec3(0,0,-S.x),vec3(0,1,0),m,w.x,fadeN,fr); if(w.y>.01) lay(uy*sc,uLayer,vec3(S.z,0,0),vec3(0,1,0),m,w.y,fadeN,fr); }
      if(uKind<.5&&far<16.&&uLayer<5.5) { vec2 q=A.y>.75?uz:A.x>A.z?ux:uy; vec3 U=A.y>.75?vec3(1,0,0):A.x>A.z?vec3(0,0,-S.x):vec3(S.z,0,0), W=A.y>.75?vec3(0,0,-1):vec3(0,1,0); Mat q1=Mat(vec3(0.),vec3(0.),0.); 
        #ifdef DEEP
          q+=slip*uSize; slip=vec2(0.);
        #endif
        lay(q*(uLayer<1.5?1.9:1.25),uLayer>3.5?7.:0.,U,W,q1,1.,1.,0.); float k=smoothstep(16.,4.,far)*(uLayer==1.?.25:1.); m.n+=q1.n*.5*k; m.c*=mix(1.,clamp(dot(q1.c,vec3(.3,.5,.2))/(uLayer>3.5?.44:.41),.55,1.5),.6*k); } // close up, a finer piece of the scan
      vec2 st=A.y>.5?P.xz:vec2(P.x+P.z,P.y*.35); float age=vnoise(st*.23)*.5+vnoise(st*.9)*.3+vnoise(st*3.7)*.2; m.c*=.86+.28*age; if(uLayer<.5||(uLayer>1.5&&uLayer<3.5)) m.c=mix(vec3(dot(m.c,vec3(.3,.5,.2)))*vec3(1.04,1.,.93),m.c,.62); } // slow change of tone, so repeats do not show
  #endif
  #if defined(BANDS) && !defined(GROUND)
    { float l=dot(m.c,vec3(.3,.5,.2))/uBands.z; vec3 k=mix(uTint*.85,banded(vP,N0,far),uBands.x); m.c=k*mix(1.,clamp(l,.45,1.6),.55);
      if(uBands.y>.01){ vec2 q=vec2(A.x>A.z?vP.z:vP.x,vP.y); float run=fbm3(q*vec2(.42,.022)+3.)*.65+fbm3(q*vec2(1.5,.05)+17.)*.35, open=smoothstep(.0,.35,fbm3(vP.xz*.045+vP.y*.02)-.28); m.c=mix(m.c,vec3(.150,.092,.072)*(.7+.6*l),uBands.y*.72*smoothstep(.50,.66,run)*open*(1.-.7*A.y)); m.c=mix(m.c,m.c*vec3(1.28,1.22,1.15)+.03,uBands.y*smoothstep(.45,.9,N0.y)); } } // rain leaves dark streaks on the walls; tops are bleached
  #endif
  #ifdef CLEAN
    { vec3 even=textureLod(tColour,vec3(.5,.5,uLayer),12.).rgb; m.c=mix(even*(dot(m.c,vec3(.33))/dot(even,vec3(.33))*.25+.75),m.c,.2); m.h=mix(.85,m.h,.25); } // fresh plaster and paint, without the stains of the scan
  #endif
  #ifdef SPRAY
    m.h=1.;
  #endif
  vec3 c=m.c*uTint;
  #ifdef VISTA
    #ifdef GROUND
      if(uVista.z>.001){ float px=max(length(dFdx(vP.xz)),length(dFdy(vP.xz))); c=orchards(c,vec2(vP.x,-vP.z),max(px,.001),vP.y); }
    #elif defined(LOCAL)
      if(N0.y>.75&&uLayer>3.5&&uLayer<5.5) c*=mix(vec3(1.),mix(vec3(.78,.68,.58),vec3(1.12,1.07,1.0),smoothstep(.15,.85,fract(vR*7.13))),uVista.w); // some roofs are fresh lime, others old clay
    #endif
    #ifdef TOPS
      if(uAloft.w>.001&&(N0.y>.75||TOPS==4)){ float px=max(length(dFdx(vP.xz)),length(dFdy(vP.xz))); vec2 g=vec2(vP.x,-vP.z); c=mix(c,tops(c,g+floor(vR*61.),px,N0),uAloft.w);
        #if TOPS==2&&!defined(GROUND)
          if(uVista.z>.001) c=orchards(c,g,max(px,.001),vP.y);
        #endif
      }
    #endif
  #endif
  #ifdef WOOD
    { float h; vec2 t; float px=length(fwidth(vG.xyz)); c=solidWood(vG,px,uTint,fall(vP,N0).a,h,t); m.h=h; m.n=vec3(0.); vec3 dx=dFdx(vP), dy=dFdy(vP); float ax=dFdx(vG.x), ay=dFdy(vG.x); vec3 al=dx*ax+dy*ay; al=length(al)>1e-7?normalize(al):vec3(0.); m.n=(al*t.x+cross(N0,al)*t.y)*smoothstep(14.,2.,far); }
  #endif
  #ifdef SODS
    sods(vT,far,N0,m.c/max(uLime,vec3(.01)),c,m.n,m.h); rough=1.;
  #endif
  #if defined(BANDS) && !defined(GROUND)
    c=m.c; // the bands bring their own colour; the material's colour is only what the traced light bounces with
  #endif
  if(uMetal>.5) c=uTint*(.86+.3*vnoise(P.xz*3.+P.y*4.)); else occ*=mix(.55,1.,m.h);
  #if defined(TURF)&&!defined(GROWN)
    c*=mix(vec3(.72,.80,.62),vec3(1.18,1.10,.95),vnoise(vP.xz*.35)*.6+vnoise(vP.xz*2.1)*.4);
  #endif
  #ifdef LOCAL
    #ifndef LEAF
    c*=.9+.2*vR;
    #endif
  #endif
  #ifdef LIME
    c=mix(uLime,c,.55); { vec2 q=vec2(A.x>A.z?P.z:P.x,P.y); if(A.y<.6){ c*=1.-.16*smoothstep(.50,.72,fbm3(q*vec2(2.4,.13))); c=mix(c,vec3(.50,.40,.29),.22*smoothstep(.52,.70,fbm3(q*vec2(.9,.7)+31.))); if(LIME<2&&far<26.){ float px=length(fwidth(q)); vec2 w=q+vec2(vnoise(q*2.2),vnoise(q*2.2+9.))*.6; c*=1.-.34*smoothstep(.0035+px,.0005,crack(w*.62,px))*smoothstep(.52,.62,fbm3(q*.5+4.))/(1.+px*50.); } } } // earth plaster: rain streaks, patches, a few cracks
  #endif
  #ifdef STONE
    { vec3 W=vL+(P-vL)*.13; vec2 q=A.y>.62?W.xz:A.x>A.z?vec2(W.z,W.y):vec2(W.x+W.z*.35,W.y); limestone(c,m.h,q,far);
      #ifdef COURSES
        float tone, j=joints(vP,N0,uStone.w,tone); c*=tone*(1.-.80*j); occ*=1.-.5*j;
      #endif
    }
  #endif
  #ifdef STREAK
    { float s=vP.x*.83+vP.z*.71, y=vP.y, w=vnoise(vec2(s*.55,y*.10+3.))*.55+vnoise(vec2(s*1.9+1.6*vnoise(vec2(s*.7,y*.5)),y*.16))*.45, fine=vnoise(vec2(s*9.,y*.7)), face=smoothstep(.85,.45,N0.y); float black=smoothstep(.52,.70,w+.16*(fine-.5))*face, rust=smoothstep(.50,.72,vnoise(vec2(s*.8+40.,y*.22))*.7+fine*.3)*face*(1.-black), crust=smoothstep(.55,.75,vnoise(vP.xz*.9+vP.y*.8)*.6+vnoise(vP.xz*3.7+vP.y*3.1)*.4)*(1.-.5*face); // rain draws black and rust-brown bands down bare granite; pale lichen sits on the rest
      c=mix(c,c*vec3(1.16,.92,.66),rust*.8*STREAK); c*=1.-.62*black*STREAK*(.75+.5*fine); c=mix(c,vec3(dot(c,vec3(.3,.5,.2)))*vec3(1.12,1.13,1.04),crust*.5*STREAK); }
  #endif
  #ifdef PIECE
    #ifdef COPIES
    { vec4 f=texture(tOwnForm,vT); vec3 q=f.xyz*2.-1.; q=vec3(q.x*vTurn.x-q.z*vTurn.y,q.y,q.x*vTurn.y+q.z*vTurn.x); c=mix(c,texture(tOwn,vT).rgb,.55); occ=f.w; N=normalize(mix(N0,q,.94)+m.n*uBump*.5*smoothstep(12.,3.,far)); } // one of many: carved in its own axes, turned with its column
    #else
    c=texture(tOwn,vT).rgb; m.h=.55; occ=1.; N=normalize(mix(N0,texture(tOwnForm,vT).xyz*2.-1.,.94)); // carved in Blender, in the axes of the place
    #endif
  #else
  #ifdef HAND
    #ifndef LOCAL
    if(uHand.y>0.&&A.y<.6){ vec2 q=A.x>A.z?vec2(vP.z,vP.y):vec2(vP.x,vP.y); vec3 U=A.x>A.z?vec3(0,0,1):vec3(1,0,0); // plaster laid on by hand: the wall swells and sinks a little
      #define LEAN(v) (vnoise((v)*.62+uLayer)+.30*vnoise((v)*1.9+7.))
      float h0=LEAN(q), hx=LEAN(q+vec2(.12,0.)), hy=LEAN(q+vec2(0.,.12)); N-=(U*(hx-h0)+vec3(0,1,0)*(hy-h0))/.12*uHand.y; }
    #endif
    #ifdef EDGE
    { vec3 a=A.x>.9?vec3(0,1,0):vec3(1,0,0), b=A.z>.9?vec3(0,1,0):vec3(0,0,1); vec2 q=vec2(dot(vP,a),dot(vP,b)); float px=length(fwidth(q)), rag=vnoise(q*2.7+3.)*.6+vnoise(q*9.+5.)*.4, r=uHand.x*(.45+.9*rag+1.3*smoothstep(.70,.86,vnoise(q*5.3+19.))), R=max(r,px*1.2);
      vec4 t=clamp(1.-vE/R,0.,1.)*min(1.,r/(px*.8)); vec3 lean=a*(t.y-t.x)+b*(t.w-t.z); worn=clamp(max(max(t.x,t.y),max(t.z,t.w)),0.,1.); N+=lean; if(worn>0.) over=normalize(lean+N0*.001); c=mix(c,vec3(.235,.170,.115)*(.7+.6*m.h),uHand.z*smoothstep(.15,.7,worn)*smoothstep(.45,.70,rag)); c*=1.+.10*worn*(1.-uHand.z); }
    #endif
  #endif
  N=normalize(N+m.n*uBump*bumpK);
  #endif
  #ifdef PERSON
    float skin=0.; { vec4 who=texture(tPeople,vT); skin=smoothstep(.97,.74,who.a); float eye=smoothstep(.60,.45,who.a); rough=mix(mix(rough,.50,skin),.10,eye); vec3 f=texture(tPeopleForm,vT).xyz*2.-1., q=vec3(f.x,f.z,-f.y); q=vec3(q.x*vTurn.x-q.z*vTurn.y,q.y,q.x*vTurn.y+q.z*vTurn.x); if(!gl_FrontFacing) q=-q; q=normalize(mix(N0,q,smoothstep(-.1,.45,dot(q,N0)))); vec3 weave=m.n*uBump*smoothstep(9.,2.,far)*(1.-skin); N=normalize(normalize(q)+weave*.5); c=who.rgb*(.92+.16*vR); c=mix(vec3(dot(c,vec3(.3,.5,.2))),c,.78+.06*skin)*(1.+.10*skin); skin*=1.-eye; occ=1.; }
  #elif defined(PICTURE)
    { vec2 dx=dFdx(vT), dy=dFdy(vT); vec4 pic=textureGrad(tPic,vT,dx,dy), f=textureGrad(tPicForm,vT,dx,dy); vec3 px=dFdx(vP), py=dFdy(vP); float det=dx.x*dy.y-dx.y*dy.x; vec3 T=normalize((px*dy.y-py*dx.y)*sign(det)), B=-normalize((py*dx.x-px*dy.x)*sign(det));
      #ifdef CARVED
        N=normalize(N-(T*(f.x*2.-1.)+B*(f.y*2.-1.))*uBumpPic*1.35); float up=clamp((f.z-textureGrad(tPicForm,vT,dx*9.+vec2(.0035,0.),dy*9.+vec2(0.,.0035)).z)*4.5,-1.,1.); occ*=mix(1.,pic.a,.95); vec3 bare=c*(1.+.22*up); c=mix(bare,pigment(pic.rgb,bare,vec2(vP.x+vP.z,vP.y),up,.62)*(.55+.45*clamp(dot(c,vec3(.3,.5,.2))/.22,.5,1.5)),uPaint*smoothstep(.05,.16,distance(pic.rgb,vec3(.617,.565,.456))+.3*(max(pic.r,max(pic.g,pic.b))-min(pic.r,min(pic.g,pic.b))-.16))); rough=mix(rough,.72,uPaint);
      #else
        N=normalize(N-(T*(f.x*2.-1.)+B*(f.y*2.-1.))*uBumpPic*.7); c=pic.rgb*(.85+.3*m.h); if(uMetal>0.) { c=mix(c,vec3(.72,.48,.22),.35); rough=mix(.28,.5,m.h); }
      #endif
    }
  #endif
  #ifdef COAT
    { float w; vec3 k=coat(vT,w); float wear=smoothstep(.16,.30,vnoise(P.xz*7.+P.y*5.)*.55+vnoise(vec2(P.x-P.z,P.y)*19.)*.45); k=pigment(k*(.80+.34*m.h),c,vec2(P.x+P.z*.7,P.y),(m.h-.5)*.8,.38); c=mix(c,k,uPaint*w*(.84+.16*wear)); rough=mix(rough,.62,uPaint); } // lime paint: a little uneven, thin where the stone is rubbed
  #endif
  #ifdef PAINT
    #ifdef STRANDS
    c*=vC.rgb*1.22; occ*=mix(.55,1.,smoothstep(.45,.85,vC.r));
    #else
    #ifdef COPIES
    vec4 dye=vec4(texture(tOwnPaint,vT).rgb,occ);
    #else
    vec4 dye=vC;
    #endif
    occ*=.3+.7*dye.a; { vec3 p=dye.rgb; float w=1.-min(p.r,min(p.g,p.b)); c=uKind>1.5?mix(vec3(dot(p*p,vec3(.3,.5,.2))),p*p,.72)*(.85+.4*m.h)*mix(.85,1.15,vnoise(vL.xy*9.+vL.z*7.)):mix(c,pigment(p*p*(.85+.5*m.h),c,vec2(vL.x+vL.z*.8,vL.y),(dye.a-.6)*1.2,.5),uPaint*.94*smoothstep(.3,.42,w)); }
    #endif
  #endif
  #ifdef LEAF
    #if defined(SPRAY) && SPRAY==3
    c=mix(uTint*(.8+.4*vCard),vec3(.80,.52,.10),heart);
    #else
    #ifdef SPRAY
    c=uTint*(.72+.5*vCard)*mix(vec3(1.),vec3(1.35,1.16,.72),smoothstep(.80,1.,fract(vCard*7.3)))*mix(.42,1.12,clamp(vL.y*4.,0.,1.))*mix(vec3(1.),vec3(1.12,1.03,.84),vR*.5);
    #else
    c=uTint*(.55+.8*hash(floor(vL.xz*5.)+vR))*mix(.42,1.12,clamp(vL.y*4.,0.,1.))*mix(vec3(1.),vec3(1.25,1.05,.7),vR*.5);
    #endif
    #endif
    N=normalize(mix(N,vec3(0,1,0),.2));
    #if defined(SPRAY)&&(SPRAY==1||SPRAY>6)
      { vec2 dx=dFdx(vT), dy=dFdy(vT); vec3 px=dFdx(vP), py=dFdy(vP); float det=dx.x*dy.y-dx.y*dy.x; vec3 T=normalize((px*dy.y-py*dx.y)*sign(det)), B=normalize((py*dx.x-px*dy.x)*sign(det)); vec3 G=normalize(T*leafN.x+B*leafN.y+N0*.9*sign(dot(cross(T,B),N0)+1e-4)*leafN.z*sign(dot(cross(T,B),N0)+1e-4)); N=normalize(mix(N,G,.55)); N=normalize(N+E*max(.22-dot(N,E),0.)); rough=mix(rough,rough*.7,shine); }
    #endif
    #ifdef SPRAY
      c*=leafy;
    #endif
    #if !defined(SPRAY) || SPRAY!=3
      c=mix(vec3(dot(c,vec3(.3,.5,.2))),c,.74)*mix(vec3(1.06,1.,.80),vec3(.86,.96,.90),vnoise(vP.xz*.6+vP.y)); // living green is duller than paint, and no two sprays agree
    #endif
  #endif
  #ifdef WATER
    #if WATER==2
    { vec2 w=vP.xz; float a=smoothstep(900.,20.,far), b=smoothstep(9000.,500.,far); vec2 s=(vec2(vnoise(w*.9+3.),vnoise(w*.9+31.))-.5)*a*.16+(vec2(vnoise(w*.11+7.),vnoise(w*.11+17.))-.5)*b*.12+(vec2(vnoise(w*.013+5.),vnoise(w*.013+11.))-.5)*.05; N=normalize(vec3(s.x,1.,s.y)); c*=.8+.4*vnoise(w*.0021); rough=mix(.16,.34,smoothstep(100.,6000.,far));
      #ifdef VISTA
        float lane=smoothstep(.35,.75,vnoise(vec2(w.x*.011+w.y*.004,w.y*.031-w.x*.010)+uTime*.006)*.65+vnoise(w*.055+uTime*.02)*.35), up=smoothstep(.12,.5,E.y); c=mix(c,mix(vec3(.010,.105,.135),vec3(.030,.235,.240),lane),uVista.y*mix(.55,.85,up)*smoothstep(70.,140.,far)); // lanes of wind on clear water
      #endif
    } // the open sea
    #else
    { vec2 w=vP.xz*2.; N=normalize(vec3(vnoise(w*2.+3.)-.5,18.,vnoise(w*2.+9.)-.5)); }
    #endif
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
  #ifdef EDGE
  else if(ndl>0.&&worn>0.) sh=shadow(vP+over*.06,normalize(N0+over))*worn; // the round of an edge catches the sun that the face behind it does not see
  #endif
  #ifdef DEEP
    sh*=ledge;
  #endif
  #ifdef VISTA
    if(far>60.&&uVista.x>.001) sh*=1.-.72*drift(vec2(vP.x,-vP.z))*uVista.x*smoothstep(60.,260.,far);
  #endif
  #ifdef CARVED
    { // small shadows thrown by the carving itself
      if(sh>0.&&far<30.){ vec2 dx=dFdx(vT), dy=dFdy(vT); vec3 px=dFdx(vP), py=dFdy(vP); float det=dx.x*dy.y-dx.y*dy.x; vec3 gu=(px*dy.y-py*dx.y)/det, gv=(py*dx.x-px*dy.x)/det; vec2 L=vec2(dot(uSun,gu)/dot(gu,gu),dot(uSun,gv)/dot(gv,gv)); float up=max(dot(uSun,N0),.05), h=textureLod(tPicForm,vT,0.).z*.2, b=0., j=ign(gl_FragCoord.xy+uSeed*3.1); for(int i=0;i<6;i++){ float t=.012*(float(i)+j+.3); float q=textureLod(tPicForm,vT+L*t,0.).z*.2; b=max(b,(q-h-up*t)*220.); } sh*=1.-clamp(b,0.,.9)*smoothstep(30.,18.,far); } }
  #endif
  #ifdef RELIEF
    sh*=mix(1.,hl.z,smoothstep(0.,25.,beyond(vP))); float open_=mix(1.,.12+1.05*hl.w,hw);
  #endif
  vec4 F=fall(vP,N0); vec3 e=F.rgb; { vec4 F2=fall(vP,N);
    #if defined(FINE)||(defined(PIECE)&&!defined(COPIES))
      {
        #ifdef PIECE
        vec3 q=texture(tOwnLight,vT).rgb; float uFine=1.;
        #else
        vec3 q=texture(tFine,vec3(fract(vS.x),vS.y,floor(vS.x))).rgb;
        #ifdef SWAP
        float full=uFine*vSwap.y; // the twin has only the grid's light, so the finer light leaves before it comes
        #define uFine full
        #endif
        #endif
        q*=q; q*=q*uScale; float l=dot(q,vec3(.3,.5,.2)); q=tone(q)*(1.+2.4*exp(-l*14.)); q*=clamp((dot(F2.rgb,vec3(1.))+.002)/(dot(e,vec3(1.))+.002),.4,1.8); e=mix(mix(e,F2.rgb,.75),q,uFine); } // stored for this very spot; the grid only tells how it leans
    #else
      e=mix(e,F2.rgb,.75);
    #endif
    #ifdef PERSON
      e=e*.8+fall(vP,-N).rgb*.3; // light from a room's other side reaches round a head
    #endif
  }
  #ifdef RELIEF
    e*=open_;
  #endif
  vec3 dif=c*(1.-uMetal), f0=mix(vec3(.04),c,uMetal), H=normalize(E+uSun); float nh=max(dot(N,H),0.), nv=max(dot(N,E),.02), al=rough*rough, a2=al*al, D=a2/(3.14159*pow(nh*nh*(a2-1.)+1.,2.)), vis=.25/mix(max(ndl,.05)*nv*2.,max(ndl,.05)+nv,al)*2.; vec3 fr=f0+(1.-f0)*pow(1.-clamp(dot(H,E),0.,1.),5.);
  vec3 col=uSunCol*max(ndl,0.)*sh*(dif+min(fr*D*vis*3.14159*.25,vec3(6.)));
  #ifdef PERSON
    col+=uSunCol*sh*dif*skin*(clamp((ndl+vec3(.32,.12,.06))/vec3(1.32,1.12,1.06),0.,1.)-max(ndl,0.)); col+=dif*e*skin*vec3(.07,.02,.01); // light goes a little way into skin and comes out red
  #endif
  col+=dif*e*occ; vec3 R=reflect(-E,N); vec3 rs=mix(skyBase(normalize(vec3(R.x,abs(R.y)*.9+.05,R.z))),e*1.1,clamp(1.-F.a*1.2+rough*.55,0.,1.)); if(R.y<0.) rs=mix(rs,e*.6,clamp(-R.y*3.,0.,1.)); if(uMetal>.5){ float az=atan(R.z,R.x)+vP.x*.07+vP.z*.05, wide=.62*exp(-pow(sin((az-.9)*.5)/.34,2.)-pow((R.y-.25)/.42,2.))+.34*exp(-pow(sin((az+1.5)*.5)/.22,2.)-pow((R.y-.15)/.5,2.)), k=clamp(wide+.42*smoothstep(.1,.95,R.y)+.22*smoothstep(-.1,-.7,R.y)+.10*vnoise(vec2(az*1.7,R.y*2.)),0.,1.); vec3 room=e*(.12+3.4*k*k); rs=mix(rs,room,clamp(1.-F.a*1.6,0.,1.)); if(R.y<0.) rs*=mix(vec3(1.),vec3(.75,.55,.38),clamp(-R.y*2.,0.,1.)); } vec3 fe=f0+(max(vec3(1.-rough),f0)-f0)*pow(max(1.-nv,0.),5.); col+=rs*fe*occ*(1.-.55*rough)*(1.+uMetal*.9);
  #ifdef LEAF
    col+=c*uSunCol*sh*pow(max(dot(-E,uSun),0.),3.)*.5;
  #endif
  if(uGlow>0.){ float g=vnoise(vP.xz*38.)*.6+vnoise(vP.xz*90.)*.4; col=mix(vec3(.05,.035,.03),mix(vec3(1.,.10,.008),uTint,smoothstep(.62,.85,g))*uGlow*uLamp,smoothstep(.40,.62,g)); }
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
  #ifdef RELIEF
    col=mist(col,cameraPosition,vP,mix(1.,.45+.55*hl.z,smoothstep(0.,60.,beyond(vP))));
  #endif
  oC=vec4(sane(haze(sane(col,c*.4),cameraPosition,vP,clamp(F.a*2.2-.1,0.,1.)),vec3(.02)),1.);
  #ifdef SEETHROUGH
    oC.a=.5; // no ink lines on dotted parts
  #endif
}`;

const SKYFRAG = `
precision highp float; in vec3 vD; out vec4 oC; uniform vec3 uCloud, uFrom; uniform float uAsh; ${SKY}${NOISE}
float fbm(vec2 p){ float a=0.,w=.5; for(int i=0;i<6;i++){ a+=w*vnoise(p); p=mat2(1.62,1.18,-1.18,1.62)*p; w*=.5; } return a; }
// Under the cloud of the volcano: dark, rolling, lit dull red over the mountain, with a strip of day far off.
vec3 pall(vec3 d){ vec3 c=skyBase(d); float y=max(d.y,0.); vec2 p=d.xz/(y+.22)*1.3, w=vec2(fbm(p*.9+3.),fbm(p*.9+11.)); float a=fbm(p+w*2.2), b=fbm(p*2.3+w*3.1+a), lit=smoothstep(.25,.75,a*.65+b*.45), m=max(dot(normalize(vec3(d.x,0.,d.z)),uFrom),0.);
  vec3 k=mix(vec3(.010,.009,.010),vec3(.075,.062,.056),lit*lit); k+=vec3(.55,.13,.030)*pow(m,26.)*exp(-y*4.5)*(.35+1.1*lit*b); k+=vec3(.16,.075,.04)*pow(m,5.)*exp(-y*3.)*lit*.5; c=mix(c*(.8+.4*a),k,smoothstep(.015,.20,y+.10*(a-.5)+.10*m)); return c; }
void main(){ vec3 d=normalize(vD); if(uAsh>.5){ oC=vec4(pall(d),1.); return; } vec3 c=skyBase(d); float s=max(dot(d,uSun),0.); c+=vec3(1.,.8,.5)*pow(s,350.)*2.5+uSunCol*smoothstep(.99994,.99998,s)*30.;
  if(d.y>.004){ vec2 p=d.xz/(d.y+.05); vec2 h=d.xz/(d.y+.16);
    float veil=fbm(h*vec2(.9,1.6)+fbm(h*2.1+4.)*1.2); veil=smoothstep(.52,.95,veil)*.32*smoothstep(.02,.3,d.y); c=mix(c,vec3(1.02,1.,.97),veil); // high thin cloud
    vec2 q=p*.62+vec2(5.2,1.3), w=vec2(fbm(q*1.7),fbm(q*1.7+7.)); float a=fbm(q+w*.9), cover=smoothstep(.56,.74,a+.10*(fbm(q*5.)-.5)); // small fair-weather clouds, lit from the side of the sun
    if(cover>0.){ vec2 L=normalize(uSun.xz)*.16; float b=fbm(q+L+w*.9), lit=clamp(.5+(a-b)*3.2,0.,1.), thick=smoothstep(.58,.86,a); vec3 k=mix(uCloud,vec3(1.42,1.32,1.18),lit)*(1.-.22*thick)+uSunCol*pow(s,24.)*.25*(1.-thick); c=mix(c,mix(k,uHorizon,.45*exp(-d.y*9.)),cover*.86*smoothstep(.01,.09,d.y)); } }
  oC=vec4(c,1.); }`;

const QUAD = 'out vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.); }';
const FINISH = `
precision highp float; in vec2 u; out vec4 oC; uniform sampler2D tIn, tBloom, tDepth, tFlag, tFire, tFolk; uniform vec2 uPx; uniform float uExp, uInk, uSeed; uniform vec2 uNF; uniform vec4 uMood;
${NOISE}
float lin(vec2 p){ float z=texture(tDepth,p).r*2.-1.; return 2.*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x)); }
vec3 agx(vec3 v){ const mat3 A=mat3(.842479062253094,.0423282422610123,.0423756549057051,.0784335999999992,.878468636469772,.0784336,.0792237451477643,.0791661274605434,.879142973793104); v=A*v; v=clamp((log2(max(v,1e-10))+12.47393)/(4.026069+12.47393),0.,1.); vec3 x2=v*v,x4=x2*x2; v=15.5*x4*x2-40.14*x4*v+31.96*x4-6.868*x2*v+.4298*x2+.1191*v-.00232;
  float l=dot(v,vec3(.2126,.7152,.0722)); v=pow(max(v,0.),vec3(uMood.y)); v=l+uMood.z*(v-l); const mat3 B=mat3(1.19687900512017,-.0528968517574562,-.0529716355144438,-.0980208811401368,1.15190312990417,-.0980434501171241,-.0990297440797205,-.0989611768448433,1.15107367264116); return clamp(B*v,0.,1.); }
void main(){ vec3 c=texture(tIn,u).rgb; vec3 b=(texture(tIn,u+vec2(uPx.x,0.)).rgb+texture(tIn,u-vec2(uPx.x,0.)).rgb+texture(tIn,u+vec2(0.,uPx.y)).rgb+texture(tIn,u-vec2(0.,uPx.y)).rgb)*.25; vec3 sharp=c+clamp((c-b)*.35,-c*.25,c*.35+.02); c=mix(max(sharp,0.),texture(tBloom,u).rgb,.055); { vec4 k=texture(tFolk,u); c=c*(1.-clamp(k.a,0.,1.))+k.rgb; } vec4 over=texture(tFire,u); c=c*(1.-clamp(over.a,0.,1.))+over.rgb; vec2 q=u-.5; c*=1.-.28*dot(q,q)*1.6; c=agx(c*uExp); { float l=dot(c,vec3(.2126,.7152,.0722)); c*=mix(vec3(1.),mix(vec3(.84,.96,1.18),vec3(1.04,1.,.92),smoothstep(.04,.55,l)),uMood.x); }
  if(uInk>0.){ float z=lin(u), e=0.; vec2 k=uPx*1.1; e=abs(lin(u+vec2(k.x,0.))+lin(u-vec2(k.x,0.))-2.*z)+abs(lin(u+vec2(0.,k.y))+lin(u-vec2(0.,k.y))-2.*z); e=smoothstep(.02,.07,e/z)*smoothstep(260.,60.,z); vec2 q=uPx*1.6; float f=min(min(texture(tFlag,u+q).a,texture(tFlag,u-q).a),min(texture(tFlag,u+vec2(q.x,-q.y)).a,texture(tFlag,u+vec2(-q.x,q.y)).a)); e*=smoothstep(.8,.98,min(f,texture(tFlag,u).a)); c=mix(c,vec3(.13,.09,.06),e*uInk); }
  c+=(hash(gl_FragCoord.xy+uSeed)-.5)*(1.+uMood.w)/255.; oC=vec4(c,1.); }`;
// The air seen from high above (view.aloft: `low` and `wisps`): morning haze that lies in the low places and glows toward the sun, and thin cloud that the view sinks through.
const VEIL = `
uniform vec4 uVeil, uVeilAt, uVeilOff; uniform vec3 uHorizon, uZenith; // uVeil: haze, how high it reaches, wisps, their height. uVeilAt: time, the ground's height, unused. uVeilOff: a spot kept clear, and how far round it
${NOISE}
float off(vec2 q){ return uVeilOff.z<=0.?1.:mix(.12,1.,smoothstep(uVeilOff.z*.55,uVeilOff.z*1.25,length(q-uVeilOff.xy)+uVeilOff.z*.5*(vnoise(q*.006)-.5))); }
float puff(vec2 q){ return vnoise(q)*.50+vnoise(q*2.3+4.1)*.27+vnoise(q*5.2+9.7)*.15+vnoise(q*11.3+1.9)*.08; }
vec3 veil(vec3 c, vec3 p){ vec3 a=uCam[3].xyz, w=(uCam*vec4(p,1.)).xyz, d=w-a; float L=length(d); d/=max(L,1e-3); float sun=max(dot(d,uSun),0.), t=uVeilAt.x; vec3 glow=uHorizon*.80+uSunCol*(.05+.30*pow(sun,4.)+.9*pow(sun,40.));
  if(uVeil.x>.001){ float H=uVeil.y, e=max(a.y-uVeilAt.y,0.)/H, g=max(w.y-uVeilAt.y,0.)/H, y=e-g, k=abs(y)>1e-3?(exp(-g)-exp(-e))/y:exp(-g); vec2 q=(a+d*min(L,2600.)).xz; float n=puff(q*.0031+vec2(t*.004,t*.0025)); c=mix(c,glow,(1.-exp(-min(L,9000.)*k*uVeil.x*.0011*(.25+1.7*smoothstep(.30,.72,n))))*.86*off(q)*smoothstep(120.,900.,L)); }
  if(uVeil.z>.001) for(int i=0;i<3;i++){ float h=uVeil.w*(1.-.10*float(i)), y=a.y-h, s=d.y<-1e-3?y/-d.y:-1.; if(y<=0.||s<=0.||s>L) continue; vec2 q=(a+d*s).xz; float n=puff(q*.0062+float(i)*3.7+vec2(t*.011,t*.006)), k=smoothstep(.50,.82,n)*uVeil.z*off((a+d*min(L,s*1.6)).xz)*smoothstep(0.,26.,y)*smoothstep(1900.,500.,s)*smoothstep(60.,420.,s); c=mix(c,(uHorizon*.55+uZenith*.25+uSunCol*(.13+.10*n+.25*pow(sun,6.))),k*.62); }
  return c; }`;
const AO = `
precision highp float; precision highp sampler3D; precision highp sampler2DShadow; in vec2 u; out vec4 oC; uniform sampler2D tDepth, tIn; uniform sampler2DShadow tFar; uniform sampler3D tLight; uniform mat4 uFar, uCam; uniform vec3 uBox0, uBox1, uGrid, uSun, uSunCol; uniform vec2 uPx, uNF, uTan; uniform float uSeed;
float lin(vec2 p){ float z=texture(tDepth,p).r*2.-1.; return 2.*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x)); }
vec3 at(vec2 p){ float z=lin(p); return vec3((p*2.-1.)*uTan*z,-z); }
// Dust in the halls: where the sun comes in through a door, its beam shows.
vec3 beams(vec3 p){ float L=min(length(p),34.); vec3 a=uCam[3].xyz, d=normalize((uCam*vec4(p,0.)).xyz); float s=0., j=fract(52.9829189*fract(dot(gl_FragCoord.xy+uSeed*3.17,vec2(.06711056,.00583715))));
  for(int i=0;i<BEAMS;i++){ vec3 w=a+d*L*(float(i)+j)/float(BEAMS), q=(w-uBox0)/uBox1; if(any(lessThan(q,vec3(0.)))||any(greaterThan(q,vec3(1.)))) continue; float open=textureLod(tLight,((q*(uGrid-1.)+.5)/uGrid).xzy,0.).a; if(open>.6) continue; vec4 k=uFar*vec4(w,1.); s+=textureLod(tFar,k.xyz*.5+.5,0.)*(1.-smoothstep(.12,.6,open)); }
  return uSunCol*s/float(BEAMS)*L*.0016*(1.+4.*pow(max(dot(d,uSun),0.),5.)); }
${SANE}
${VEIL}
void main(){ vec3 c=sane(texture(tIn,u).rgb,vec3(.02)); vec3 p=at(u); if(uVeil.x+uVeil.z>.001) c=veil(c,p); vec3 dust=sane(beams(p),vec3(0.)); if(-p.z>140.){ oC=vec4(c+dust,1.); return; }
  vec3 a=at(u+vec2(uPx.x,0.))-p, a2=p-at(u-vec2(uPx.x,0.)), b=at(u+vec2(0.,uPx.y))-p, b2=p-at(u-vec2(0.,uPx.y)); vec3 n=normalize(cross(abs(a.z)<abs(a2.z)?a:a2,abs(b.z)<abs(b2.z)?b:b2)); float r=.75, s=min(r/(-p.z*uTan.y)*.5,.12), o=0., t0=fract(52.9829189*fract(dot(gl_FragCoord.xy+uSeed*5.588,vec2(.06711056,.00583715))))*6.283;
  for(int i=0;i<TAPS;i++){ float k=(float(i)+.5)/float(TAPS), t=t0+float(i)*2.39996; vec3 v=at(u+vec2(cos(t)*uTan.y/uTan.x,sin(t))*s*k)-p; float d=length(v); o+=max(dot(v,n)/max(d,1e-4)-.09,0.)*smoothstep(r*1.6,r*.3,d); }
  o=mix(1.-clamp(o/float(TAPS)*2.1,0.,.85),1.,smoothstep(70.,138.,-p.z)); float l=dot(c,vec3(.3,.5,.2)); oC=vec4(c*mix(o,1.,smoothstep(.7,2.4,l)*.7)+dust,1.); oC.rgb=sane(oC.rgb,c); }`;
// Flames: upright pictures that turn to the visitor, drawn over the finished view so that they can move while all else rests.
const FIREV = 'uniform vec3 uEye; out vec2 q; flat out float r; out float z; void main(){ vec3 b=instanceMatrix[3].xyz; float k=length(instanceMatrix[0].xyz); vec3 t=uEye-b; t=normalize(vec3(t.z,0.,-t.x)); q=vec2(position.x*2.,position.y); r=fract(b.x*.37+b.z*.71); vec4 p=viewMatrix*vec4(b+vec3(0.,1.0+position.y*1.05*k,0.)+t*position.x*.95*k,1.); z=-p.z; gl_Position=projectionMatrix*p; }';
// Smoke over fires and out of roofs: `smoke` in the walking map, a list of [x, y, z, height, how thick]. One upright card each; the wind bends it.
const SMOKEV = 'in vec4 seat; in vec2 much; uniform vec3 uEye; uniform float uTime; out vec2 q; out float z; flat out vec3 id; void main(){ vec3 b=seat.xyz; vec3 t=uEye-b; float d=length(t.xz); t=normalize(vec3(t.z,0.,-t.x)); float v=position.y, w=seat.w*(.05+.22*v); q=vec2(position.x*2.,v); id=vec3(fract(b.x*.37+b.z*.71),much.x*smoothstep(1.2,3.4,d),seat.w); vec3 P=b+vec3(0.,v*seat.w,0.)+vec3(.55,0.,-.32)*seat.w*v*v*(.85+.15*sin(uTime*.13+b.x))+t*position.x*2.*w; vec4 p=viewMatrix*vec4(P,1.); z=-p.z; gl_Position=projectionMatrix*p; }';
const SMOKEF = `
precision highp float; in vec2 q; in float z; flat in vec3 id; out vec4 oC; uniform sampler2D tDepth; uniform vec2 uPx, uNF; uniform float uTime; uniform vec3 uSun, uSunCol, uHorizon, uZenith; uniform vec3 uEye;
${NOISE}
void main(){ float s=id.x*61., H=id.z, up=uTime*.62; vec2 p=vec2(q.x*H*(.05+.22*q.y),q.y*H-up); mat2 T=mat2(.80,.60,-.60,.80); // each finer cloud is turned against the one before, so that no layers show
  vec2 p1=T*p*.95+s, p2=T*p1*2.1+vec2(3.1,-up*.35), p3=T*p2*2.05+vec2(7.7,-up*.5), p4=T*p3*2.1+1.3; p1+=(vnoise(p2*.7)-.5)*.9; float n=vnoise(p1)*.46+vnoise(p2)*.28+vnoise(p3)*.17+vnoise(p4)*.09;
  float bend=(vnoise(vec2(s,q.y*H*.35-up*.45))-.5)*1.1*q.y, e=abs(q.x-bend), a=smoothstep(.95,.0,e+.35*(n-.5))*smoothstep(.22,.80,n+.16*(1.-e))*smoothstep(0.,.05,q.y)*pow(1.-q.y,1.25)*id.y;
  float D=texture(tDepth,gl_FragCoord.xy*uPx).r, far=uNF.x*uNF.y/(uNF.y-D*(uNF.y-uNF.x)); a*=smoothstep(0.,.8,far-z); if(a<.003) discard;
  vec3 c=mix(uHorizon,uZenith,.35)*.62+uSunCol*(.10+.07*n); a+=(hash(gl_FragCoord.xy+fract(uTime)*61.)-.5)*.012*smoothstep(0.,.05,a); oC=vec4(c*a,a); }`;
const FIREF = `
precision highp float; in vec2 q; flat in float r; in float z; out vec4 oC; uniform sampler2D tDepth; uniform vec2 uPx, uNF; uniform float uTime;
${NOISE}
float lin(vec2 p){ float d=texture(tDepth,p).r*2.-1.; return 2.*uNF.x*uNF.y/(uNF.y+uNF.x-d*(uNF.y-uNF.x)); }
float turb(vec2 p){ return vnoise(p)*.55+vnoise(p*2.1+7.)*.3+vnoise(p*4.3+3.)*.15; }
void main(){
  #ifdef HEARTH
    float open=smoothstep(-.34,.10,lin(gl_FragCoord.xy*uPx)-z);
  #else
    float open=smoothstep(-.05,.12,lin(gl_FragCoord.xy*uPx)-z+.12);
  #endif
  if(open<=0.) discard; float t=uTime*(1.+.15*r)+r*31., y=q.y;
  #ifdef HEARTH // a fire of logs on the ground: a round foot among the logs, long tongues that tear off
    float sway=(vnoise(vec2(t*.7,r*9.))-.5)*.55, x=q.x+(turb(vec2(q.x*1.7+r*5.,y*1.5-t*1.7))-.5)*(.12+1.25*y)-sway*y*y, tall=.60+.38*turb(vec2(q.x*2.1+r*17.,t*1.3)), w=.44*sqrt(smoothstep(-.02,.20,y))*pow(max(1.-y/tall,0.),.72), tongues=turb(vec2(x*3.6+r*3.,y*1.35-t*2.2));
    float d=smoothstep(0.,.30,w-abs(x)+.24*(tongues-.5)); d*=smoothstep(.10,.55,d+.95*(tongues-.30)-.50*y); float hot=clamp(d*(1.10-.95*y/tall)+.45*(tongues-.5),0.,1.);
  #else
  float sway=(vnoise(vec2(t*.9,r*9.))-.5)*.5, x=q.x+(turb(vec2(q.x*2.2+r*5.,y*2.6-t*2.3))-.5)*(.25+1.15*y)-sway*y*y; float tall=.50+.34*turb(vec2(q.x*3.1+r*17.,t*1.7)), w=.40*pow(max(1.-y/tall,0.),.62)*smoothstep(-.02,.10,y+.02); float tongues=turb(vec2(x*5.5,y*2.4-t*3.1));
  float d=smoothstep(0.,.24,w-abs(x)+.10*(tongues-.5)); d*=smoothstep(.02,.45,d+.75*(tongues-.18)-.35*y); float hot=clamp(d*(1.25-.8*y/tall)+.35*(tongues-.5),0.,1.);
  #endif
  vec3 c=mix(vec3(1.,.17,.018),mix(vec3(1.,.42,.075),vec3(1.,.72,.30),smoothstep(.55,1.,hot)),smoothstep(.12,.6,hot))*d*(1.2+5.2*hot*hot);
  vec2 e=vec2(q.x,(y-.22)*1.25); c+=vec3(1.,.36,.09)*.10*exp(-dot(e,e)*7.)*(.85+.3*vnoise(vec2(t*4.,r))); // glow in the air round it
  float s=0.; for(int i=0;i<3;i++){ float k=float(i)*7.3+r*50., a=fract(t*.31+hash(vec2(k,1.))), b=floor(t*.31+hash(vec2(k,1.))); vec2 g=vec2((hash(vec2(b,k))-.5)*.5+sin(a*9.+k)*.09,a*1.05); s+=smoothstep(.012,.002,length((q-g)*vec2(.5,1.)))*(1.-a)*step(.5,hash(vec2(b+3.,k))); } c+=vec3(1.,.42,.1)*s*5.;
  oC=vec4(c*open*smoothstep(1.,.8,y)*smoothstep(1.,.8,abs(q.x)),0.); }`;
// Doves in flight: two beating wings each, drawn over the finished view like the flames; alpha says how much of the view they hide.
const BIRDV = 'uniform float uTime; in vec4 seat; out float shade; out float z; void main(){ float i=float(gl_InstanceID), h=fract(sin(i*12.9898)*43758.5), k=fract(h*7.31), t=uTime*(.30+.05*k)*(mod(seat.w,2.)<1.?1.:-1.)+h*1.1+seat.w; float r=seat.w*(.7+.5*k)+1.5*sin(uTime*.23+h*9.); vec3 c=vec3(cos(t)*r,2.2*sin(t*1.7+h*4.)+3.*k,sin(t)*r*.8+4.*sin(uTime*.11+seat.w)); vec3 f=normalize(vec3(-sin(t),.12*cos(t*1.7),cos(t)*.8))*(mod(seat.w,2.)<1.?1.:-1.), s=normalize(cross(f,vec3(0.,1.,0.))); s=normalize(s+vec3(0.,.35,0.)*(mod(seat.w,2.)<1.?1.:-1.)); vec3 u=cross(s,f); float glide=smoothstep(.55,.75,sin(uTime*.8+h*20.)), flap=sin(uTime*(17.+4.*k)+h*30.)*mix(.95,.10,glide)+.18; vec3 p=seat.xyz+c+f*position.z+s*position.x+u*(abs(position.x)*flap); shade=.42+.35*(1.-abs(position.x)*2.)+.25*position.y; vec4 q=viewMatrix*vec4(p,1.); z=-q.z; gl_Position=projectionMatrix*q; }';
const BIRDF = 'precision highp float; in float shade; in float z; out vec4 oC; uniform sampler2D tDepth; uniform vec2 uPx, uNF; uniform float uExp; uniform vec4 uMood; ' + FINISH.slice(FINISH.indexOf('vec3 agx('), FINISH.indexOf('void main()')) + ' void main(){ float d=texture(tDepth,gl_FragCoord.xy*uPx).r*2.-1.; if(2.*uNF.x*uNF.y/(uNF.y+uNF.x-d*(uNF.y-uNF.x))<z) discard; float a=1.-smoothstep(60.,170.,z); oC=vec4(agx(vec3(.40,.42,.47)*shade*uExp)*a,a); }';
// Jets of water: drops that fly along the arc of a jet and rings where they land. A place lists them in its building code:
// S.jets.push([x, y, z of the mouth, x and y it travels, how high it rises, height of the water it falls into, width of the thread, width of the rings]).
const JETV = `
uniform float uTime; uniform vec3 uEye; in vec4 from, arc; in float ring; out vec2 q; out float z; flat out float how, dim;
float h1(float n){ return fract(sin(n)*43758.5453); }
void main(){ float i=float(gl_InstanceID%64), n=h1(from.w+from.x*3.1+from.z*7.7), rise=arc.z/100.; q=position.xy*2.; float T1=sqrt(2.*rise/9.8), T2=sqrt(2.*(rise+from.y-from.w)/9.8), T=T1+T2;
  if(i<56.){ float k=fract(i/56.+h1(i*3.3+n)*.012+uTime/T), t=k*T, w=arc.w*(.8+.9*h1(i*1.7+n)); vec2 v=arc.xy/T; vec3 p=from.xyz+vec3(v.x*t,9.8*T1*t-4.9*t*t,v.y*t); float loose=k*k; p+=loose*.035*(vec3(h1(i*5.1+floor(uTime/T-k)),h1(i*9.7),h1(i*2.3+floor(uTime/T-k)))-.5)*(.4+length(arc.xy)); vec3 d=vec3(v.x,9.8*(T1-t),v.y); float l=length(d); d/=max(l,.01);
    vec3 e=normalize(uEye-p), s=normalize(cross(d,e)); float far=length(uEye-p); w=max(w*mix(.75,1.15,k),far*.0008); p+=s*position.x*w*2.+d*position.y*(l*T/56.*mix(2.6,.55,k)+w); how=0.; dim=mix(.34,.30,k)*min(1.,arc.w*1.2/w+.2); vec4 c=viewMatrix*vec4(p,1.); z=-c.z; gl_Position=projectionMatrix*c; }
  else { float k=fract(uTime*.75+(i-56.)/8.), r=ring*(.12+.88*k); vec3 p=vec3(from.x+arc.x,from.w+.004,from.z+arc.y)+vec3(position.x,0.,position.y)*r*2.; how=1.; dim=(1.-k)*(1.-k)*smoothstep(0.,.15,k)*.13; vec4 c=viewMatrix*vec4(p,1.); z=-c.z-.01; gl_Position=projectionMatrix*c; } }`;
const JETF = 'precision highp float; in vec2 q; in float z; flat in float how, dim; out vec4 oC; uniform sampler2D tDepth; uniform vec2 uPx, uNF; uniform vec3 uCol; void main(){ float d=texture(tDepth,gl_FragCoord.xy*uPx).r*2.-1.; if(2.*uNF.x*uNF.y/(uNF.y+uNF.x-d*(uNF.y-uNF.x))<z) discard; float r=length(q), a=how>.5?exp(-pow((r-.86)*13.,2.))*dim:(1.-smoothstep(.15,1.,abs(q.x)))*(1.-smoothstep(.55,1.,abs(q.y)))*dim; a*=smoothstep(45.,25.,z); vec3 c=uCol*(how>.5?.9:.75+.55*smoothstep(.5,0.,abs(q.x+.25))); oC=vec4(c*a,a); }';
// Pumice and ash falling round the visitor, wherever the sky is open: a picture from above tells what lies under a roof.
const FALLV = `
uniform float uTime; uniform vec3 uEye; uniform mat4 uTop; uniform sampler2DShadow tTop; out vec2 q; out float z; flat out float dim;
float h1(float n){ return fract(sin(n)*43758.5453); }
void main(){ float i=float(gl_InstanceID), ash=step(.7,h1(i*3.1)), v=mix(7.5+3.5*h1(i*5.7),1.1+.7*h1(i*5.7),ash), R=mix(11.,6.,ash), H=15.;
  vec3 p=vec3(h1(i*1.37)*2.*R,h1(i*2.71)*H-uTime*v,h1(i*4.13)*2.*R); p.xz+=ash*vec2(sin(uTime*.7+i),cos(uTime*.5+i*2.))*.35; vec3 lo=uEye-vec3(R,5.,R); p=lo+mod(p-lo,vec3(2.*R,H,2.*R));
  vec4 k=uTop*vec4(p,1.); float open=texture(tTop,k.xyz*.5+.5); float size=mix(.007+.016*pow(h1(i*7.7),4.),.0045,ash), tall=mix(.11,size,ash);
  vec3 s=normalize(vec3(uEye.z-p.z,0.,p.x-uEye.x)); q=position.xy*2.; dim=(ash>.5?.55:.8)*(.6+.6*h1(i*9.1))*smoothstep(.5,1.6,length(p-uEye))*smoothstep(R,R*.7,length(p.xz-uEye.xz)); p+=s*position.x*size*2.+vec3(0.,position.y*(tall+size)*2.,0.);
  vec4 e=viewMatrix*vec4(p,1.); z=-e.z; gl_Position=open>.5?projectionMatrix*e:vec4(2.,2.,2.,1.); }`;
const FALLF = 'precision highp float; in vec2 q; in float z; flat in float dim; out vec4 oC; uniform sampler2D tDepth; uniform vec2 uPx, uNF; uniform vec3 uCol; void main(){ float d=texture(tDepth,gl_FragCoord.xy*uPx).r*2.-1.; if(2.*uNF.x*uNF.y/(uNF.y+uNF.x-d*(uNF.y-uNF.x))<z) discard; float a=(1.-smoothstep(.3,1.,abs(q.x)))*(1.-smoothstep(.2,1.,abs(q.y)))*dim; oC=vec4(uCol*a,a); }';
const DOWN = 'precision highp float; in vec2 u; out vec4 oC; uniform sampler2D tIn; uniform vec2 uPx; void main(){ vec3 c=vec3(0.); for(int x=0;x<4;x++) for(int y=0;y<4;y++) c+=clamp(texture(tIn,u+(vec2(x,y)-1.5)*uPx).rgb,vec3(0.),vec3(14.)); oC=vec4(c/16.,1.); }';
const UP = 'precision highp float; in vec2 u; out vec4 oC; uniform sampler2D tIn, tLow; uniform vec2 uPx; void main(){ vec3 c=vec3(0.); for(int x=-1;x<2;x++) for(int y=-1;y<2;y++) c+=texture(tLow,u+vec2(x,y)*uPx).rgb*float((2-abs(x))*(2-abs(y)))/16.; oC=vec4(mix(texture(tIn,u).rgb,c,.62),1.); }';
const COPY = 'precision highp float; in vec2 u; out vec4 oC; uniform sampler2D tIn; uniform float uAlpha; ' + SANE + ' void main(){ vec3 c=texture(tIn,u).rgb, n=vec3(-1.); if(sane(c,n).x<0.){ vec2 p=1./vec2(textureSize(tIn,0)); c=vec3(0.); float k=0.; for(int y=-2;y<3;y++) for(int x=-2;x<3;x++){ vec3 q=sane(texture(tIn,u+vec2(x,y)*p).rgb,n); if(q.x>=0.){ c+=q; k+=1.; } } c/=max(k,1.); } oC=vec4(sane(c,vec3(0.)),uAlpha); }';

// While the view glides (the flight at the start), one picture alone sparkles: leaves, thatch and joints are finer than its points. So each picture is laid over the last ones,
// moved to where the same spot stands now (its depth tells). Old light that no longer fits what is around a point is pulled back, or it would leave trails. uMelt: let it, for a while, so that a change of shadows melts in.
const GLIDE = `
precision highp float; in vec2 u; out vec4 oC; uniform sampler2D tIn, tOld, tDepth; uniform vec2 uPx; uniform mat4 uWas, uIs; uniform float uExp, uAlpha, uMelt;
${SANE}
vec3 soft(vec3 c){ c=sane(c,vec3(0.))*uExp; return c/(1.+dot(c,vec3(.25,.5,.25))); } vec3 hard(vec3 c){ return c/max(1.-dot(c,vec3(.25,.5,.25)),1e-3)/uExp; }
vec3 old(vec2 p){ vec2 s=p/uPx, c=floor(s-.5)+.5, f=s-c, w0=f*(-.5+f*(1.-.5*f)), w1=1.+f*f*(-2.5+1.5*f), w2=f*(.5+f*(2.-1.5*f)), w3=f*f*(-.5+.5*f), w=w1+w2, a=(c-1.)*uPx, b=(c+w2/w)*uPx, d=(c+2.)*uPx; // five looks that keep it sharp
  vec4 q=vec4(soft(texture(tOld,vec2(b.x,a.y)).rgb),1.)*w.x*w0.y+vec4(soft(texture(tOld,vec2(a.x,b.y)).rgb),1.)*w0.x*w.y+vec4(soft(texture(tOld,b).rgb),1.)*w.x*w.y+vec4(soft(texture(tOld,vec2(d.x,b.y)).rgb),1.)*w3.x*w.y+vec4(soft(texture(tOld,vec2(b.x,d.y)).rgb),1.)*w.x*w3.y; return max(q.rgb/q.a,0.); }
void main(){ vec3 c=vec3(0.), m=vec3(0.), v=vec3(0.); float z=1.; vec2 o=vec2(0.);
  for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){ vec2 k=vec2(float(i),float(j))*uPx; vec3 q=soft(texture(tIn,u+k).rgb); if(i==0&&j==0) c=q; m+=q; v+=q*q; float d=texture(tDepth,u+k).r; if(d<z){ z=d; o=k; } }
  m/=9.; v=sqrt(max(v/9.-m*m,0.)); vec4 q=vec4((u+o)*2.-1.,z*2.-1.,1.), a=uWas*q, b=uIs*q; vec2 p=u+(a.xy/a.w-b.xy/b.w)*.5;
  if(uAlpha>=1.||a.w<=0.||p.x<0.||p.y<0.||p.x>1.||p.y>1.){ oC=vec4(hard(c),1.); return; }
  vec3 h=sane(old(p),c), e=v*(1.25+8.*uMelt)+.002+.5*uMelt; vec3 g=(h-m)/e; float far=max(max(abs(g.x),abs(g.y)),abs(g.z)); if(far>1.) h=m+(h-m)/far; oC=vec4(sane(hard(mix(h,c,uAlpha)),vec3(0.)),1.); }`;

const FULL = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
// Pieces with film light: the picture holds the light that leaves the surface, so only air, evidence colours and the finish are added.
const FILMFRAG = `precision highp float; in vec3 vP; in vec2 vT; out vec4 oC; uniform sampler2D tFilm; uniform float uTop, uPaint, uAge, uSeed; uniform vec4 uFade, uEvidence; ${SKY} ${NOISE}
void main(){ vec3 col=texture(tFilm,vT).rgb*uTop; float l=dot(col,vec3(.3,.5,.2)); col*=1.+uLift*exp(-l*30.); // the eye opens in the shade, as on the surfaces around
  if(uPaint<.5) col=mix(vec3(l)*vec3(1.05,1.,.92),col,.25);
  if(uEvidence.a>0.) col=mix(col,(vec3(l)*.75+.12)*uEvidence.rgb*1.7,uEvidence.a);
  if(uAge<1.&&fract(ign(gl_FragCoord.xy)+uSeed*.618)>uAge) discard;
  float a=1.;
  #ifdef OVER
    a=smoothstep(uFade.x,uFade.x+uFade.z,-vP.z)*(1.-smoothstep(uFade.y-uFade.z,uFade.y,-vP.z))*(uFade.w<0.?1.-smoothstep(uFade.w-uFade.z,uFade.w,vP.x):1.); if(a<.004) discard;
  #endif
  oC=vec4(haze(col,cameraPosition,vP,.7),a); }`.replaceAll('uLift', '1.2');

export class View {
  constructor(canvas, { touch, tier }) {
    this.gl = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', alpha: false }); this.gl.autoClear = false; this.gl.toneMapping = THREE.NoToneMapping; this.gl.outputColorSpace = THREE.LinearSRGBColorSpace; this.gl.shadowMap.enabled = false; this.gl.info.autoReset = false;
    canvas.addEventListener('webglcontextrestored', () => { this.stale = true; this.nearAt = this.grassAt = this.cut = null; this.empty = false; this.reset(); }); // a phone short of memory takes the picture away for a moment; everything is sent again
    this.touch = touch; this.tier = tier ?? (touch ? 1 : 2); this.ratio = 1; this.scene = new THREE.Scene(); this.scene.matrixWorldAutoUpdate = false; this.camera = new THREE.PerspectiveCamera(66, 1, .12, 42000); this.camera.rotation.order = 'YXZ';
    this.behind = { uJit: { value: new THREE.Vector2() } /* how far the last picture was shifted to smooth it: what reads its depth must allow for that */, tDepth: { value: null }, uPx: { value: new THREE.Vector2() }, uNF: { value: new THREE.Vector2() } }; this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.quad.frustumCulled = false; this.flat = new THREE.Scene(); this.flat.add(this.quad); this.still = 0; this.expo = 0; this.key = ''; this.mats = new Map();
    const pass = (f, u, more = {}) => new THREE.ShaderMaterial({ glslVersion: G, vertexShader: QUAD, fragmentShader: f, uniforms: Object.fromEntries(Object.entries(u).map(([k, v]) => [k, { value: v }])), depthTest: false, depthWrite: false, ...more });
    const px = () => new THREE.Vector2(), taps = { TAPS: touch ? 8 : 14, BEAMS: touch ? 6 : 12 };
    this.finish = pass(FINISH, { tIn: null, tBloom: null, tDepth: null, tFlag: null, tFire: null, tFolk: null, uMood: new THREE.Vector4(0, 1.34, 1.38, 0), uPx: px(), uExp: 1, uInk: 0, uSeed: 0, uNF: px() }); this.ao = pass(AO, { uCam: new THREE.Matrix4(), tDepth: null, tIn: null, uPx: px(), uNF: px(), uTan: px(), uSeed: 0, uVeil: new THREE.Vector4(), uVeilAt: new THREE.Vector4(), uVeilOff: new THREE.Vector4() }, { defines: taps }); this.down = pass(DOWN, { tIn: null, uPx: px() }); this.up = pass(UP, { tIn: null, tLow: null, uPx: px() }); this.glider = pass(GLIDE, { tIn: null, tOld: null, tDepth: null, uPx: px(), uWas: new THREE.Matrix4(), uIs: new THREE.Matrix4(), uExp: 1, uAlpha: 1, uMelt: 0 }); this.copy = pass(COPY, { tIn: null, uAlpha: 1 }, { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.ZeroFactor });
  }
  async load(base) {
    const g = this.gl, small = this.touch ? 2 : 1, half = this.touch ? 'small/' : '', aniso = Math.min(this.touch ? 4 : 8, g.capabilities.getMaxAnisotropy());
    const lit = get(base + 'light.json', 'json'), stones = lit.then(l => l.view?.surfaces ? base + 'surfaces/' : '/places/surfaces/'); // a place may bring its own surfaces
    const [info, light, carved, sculpt, folk, from] = await Promise.all([stones.then(b => get(b + 'surfaces.json', 'json')), lit, get(base + 'reliefs.json', 'json'), shape(base + 'sculptures.glb'), shape(base + 'people.glb'), stones]);
    this.light = light; this.layers = info.layers; const n = info.layers.length, s = info.px / small, [cw, ch] = carved.size.map(v => v / small), [fw, fh] = (carved.form || carved.size).map(v => v / small); // flat paintings need only a small form
    const pw = 4096 / small, ph = 2048 / small, [c, sx, sy, ho, pc, pf, st, mc, mf] = await Promise.all([...['colour', 'slope-x', 'slope-y', 'hollow'].map(k => pixels(`${from}${half}${k}.webp`, s, s * n)), pixels(base + half + 'relief-colour.webp', cw, ch), pixels(base + half + 'relief-form.webp', fw, fh * 3), pixels(from + 'stones.webp'), pixels(base + half + 'people-colour.webp', pw, ph), pixels(base + half + 'people-form.webp', pw, ph)]);
    const f = new Uint8Array(s * s * n * 4); for (let l = 0; l < n; l++) for (let y = 0; y < s; y++) for (let x = 0; x < s; x++) { const o = ((l * s + s - 1 - y) * s + x) * 4, i = ((l * s + y) * s + x) * 4; f[o] = sx.data[i]; f[o + 1] = sy.data[i]; f[o + 2] = ho.data[i]; f[o + 3] = l === 2 || l === 3 ? st.data[(((l - 2) * info.px + y * small) * info.px + x * small) * 4] : 255; } // first row at the bottom
    const flip = (img, w, H, count) => { const o = new Uint8Array(w * H * count * 4); for (let l = 0; l < count; l++) for (let y = 0; y < H; y++) o.set(img.subarray((l * H + H - 1 - y) * w * 4, (l * H + H - y) * w * 4), (l * H + y) * w * 4); return o; };
    const stack = (d, srgb) => { const t = new THREE.DataArrayTexture(d, s, s, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
    const F = new Uint8Array(fw * fh * 4), one = fw * fh; for (let i = 0; i < one; i++) { F[i * 4] = pf.data[i * 4]; F[i * 4 + 1] = pf.data[(i + one) * 4]; F[i * 4 + 2] = pf.data[(i + one * 2) * 4]; F[i * 4 + 3] = 255; }
    const flat = (d, srgb, w = cw, h = ch) => { const t = new THREE.DataTexture(d, w, h); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
    const col = v => new THREE.Vector3(...v), cube = (fmt) => { const t = new THREE.Data3DTexture(new Uint8Array(4), 1, 1, 1); t.format = THREE.RGBAFormat; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; };
    this.sky = { uSun: { value: new THREE.Vector3() }, uSunCol: { value: new THREE.Vector3() }, uZenith: { value: new THREE.Vector3() }, uHorizon: { value: new THREE.Vector3() }, uAir: { value: 1 }, uOpen: { value: new THREE.Vector3(1, 1, 1) }, uHalo: { value: new THREE.Vector3() }, uCloud: { value: new THREE.Vector3() }, uAsh: { value: 0 }, uFrom: { value: new THREE.Vector3(0, 0, -1) } }; this.hand = light.view?.edges || null; const land = this.hour(light);
    this.shared = { ...this.sky, tColour: { value: stack(flip(c.data, s, s, n), true) }, tForm: { value: stack(f) }, tPic: { value: flat(new Uint8Array(pc.data.buffer), true) }, tPicForm: { value: flat(F, false, fw, fh) }, tPeople: { value: flat(new Uint8Array(mc.data.buffer), true, pw, ph) }, tPeopleForm: { value: flat(new Uint8Array(mf.data.buffer), false, pw, ph) }, tFine: { value: null }, uFine: { value: 0 }, tLight: { value: cube() }, tLean: { value: cube() }, tFar: { value: null }, tNear: { value: null }, uFar: { value: new THREE.Matrix4() }, uNear: { value: new THREE.Matrix4() }, uTexel: { value: new THREE.Vector4() }, uBox0: { value: new THREE.Vector3() }, uBox1: { value: new THREE.Vector3(1, 1, 1) }, uGrid: { value: new THREE.Vector3(1, 1, 1) }, uScale: { value: light.scale }, uHalf: { value: light.step * .475 }, uWorn: { value: new THREE.Vector4(...land.worn.slice(0, 4)) }, uLand: { value: new THREE.Vector3(...land.fields, land.worn[4] || 0) }, uTurf: { value: land.turf || 0 }, uForest: { value: new THREE.Vector4(...(land.forest || [0, 0, 0, 0])) }, uMount: { value: new THREE.Vector4(...(land.mountain || [0, 0, 0, 0])) }, uLamp: { value: .05 }, uDim: { value: .2 }, uSeed: { value: 0 }, uTime: { value: 0 }, tHill: { value: null }, uHill: { value: new THREE.Vector4(2048, 15360, 0, 0) }, uHillBox: { value: new THREE.Vector4() }, uMist: { value: new THREE.Vector4() }, uVista: { value: new THREE.Vector4() }, uTown: { value: new THREE.Vector4() }, uAloft: { value: new THREE.Vector4(1.6, 1e9, 0, 0) } }; if (light.view?.relief) this.shared.tHill.value = await this.hills(base + half + 'relief.webp', small, aniso); this.hour(light);
    this.slope = carved.slope; this.shapes = {}; for (const { scene } of [sculpt, folk]) { scene.updateMatrixWorld(true); scene.traverse(o => { if (o.isMesh) { const q = o.geometry; if (q.attributes.color) q.setAttribute('paint', q.attributes.color); this.shapes[o.name] = { geometry: q, matrix: o.matrixWorld.clone() }; } }); }
    for (const [name, set] of Object.entries(light.view?.fur || {})) for (const far of ['', '_far']) { const q = this.shapes[name + far]; if (q && !far) Object.assign(q, { geometry: comb(q.geometry, set, { matrix: q.matrix, less: this.touch ? .55 : 1 }), matrix: new THREE.Matrix4() }); }
    // in small pieces: a corner that lies exactly beside the eye smeared the whole sky
    const dome = new THREE.Mesh(new THREE.BoxGeometry(2, 2, 2, 6, 6, 6), new THREE.ShaderMaterial({ glslVersion: G, uniforms: this.sky, side: THREE.BackSide, depthWrite: false, depthFunc: THREE.LessEqualDepth, vertexShader: 'out vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.); gl_Position=p.xyww; }', fragmentShader: SKYFRAG })); dome.frustumCulled = false; dome.renderOrder = 9; dome.raycast = () => {}; this.scene.add(dome); this.dome = dome;
    const shade = this.shade = (size) => { const t = new THREE.WebGLRenderTarget(size, size, { colorSpace: THREE.NoColorSpace, format: THREE.RedFormat, type: THREE.UnsignedByteType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); t.depthTexture = new THREE.DepthTexture(size, size, THREE.UnsignedIntType); t.depthTexture.compareFunction = THREE.LessEqualCompare; t.depthTexture.minFilter = t.depthTexture.magFilter = THREE.LinearFilter; return t; };
    this.farMap = shade(Math.min(g.capabilities.maxTextureSize, this.touch ? 2048 : 4096)); for (const k of ['tFar', 'uFar', 'tLight', 'uBox0', 'uBox1', 'uGrid', 'uSun', 'uSunCol', 'uHorizon', 'uZenith']) this.ao.uniforms[k] = this.shared[k]; this.nearMap = shade(this.touch ? 1024 : 2048); this.shared.tFar.value = this.farMap.depthTexture; this.shared.tNear.value = this.nearMap.depthTexture;
    const dv = 'void main(){ vec4 p=vec4(position,1.);\n#ifdef USE_INSTANCING\np=instanceMatrix*p;\n#endif\ngl_Position=projectionMatrix*viewMatrix*modelMatrix*p; }'; this.depth = new THREE.ShaderMaterial({ glslVersion: G, vertexShader: dv, fragmentShader: 'precision mediump float; out vec4 c; void main(){ c=vec4(1.); }', side: THREE.DoubleSide });
    this.blank = new THREE.ShaderMaterial({ glslVersion: G, vertexShader: dv, fragmentShader: 'precision mediump float; out vec4 c; void main(){ c=vec4(1.); }' });
  }
  // relief.webp (see machu-picchu/relief.py), unpacked into layers: near by and far off [slope east, slope north, sun, open sky], the river [near by, far off], and tree crowns.
  async hills(url, small, aniso) {
    const n = 1024 / small, a = await pixels(url, n * 2, n * 3), out = new Uint8Array(n * n * 16), h = n >> 1, src = a.data, W = n * 2; const half = (tx, ty, x, y) => { const u = Math.min(h - 1.001, Math.max(0, (x - .5) / 2)), v = Math.min(h - 1.001, Math.max(0, (y - .5) / 2)), i = Math.floor(u), j = Math.floor(v), s = u - i, t = v - j, p = (i, j) => src[((ty + j) * W + tx + i) * 4]; return (p(i, j) * (1 - s) + p(i + 1, j) * s) * (1 - t) + (p(i, j + 1) * (1 - s) + p(i + 1, j + 1) * s) * t; };
    for (let l = 0; l < 2; l++) for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const o = ((l * n + y) * n + x) * 4, i = ((l * n + y) * W + x) * 4; out[o] = src[i]; out[o + 1] = src[i + n * 4]; out[o + 2] = half(l * n, 2 * n, x, y); out[o + 3] = half(l * n + h, 2 * n, x, y); out[(2 * n * n + y * n + x) * 4 + l] = half(l * h, 2 * n + h, x, y); }
    out.set(crowns(n), 3 * n * n * 4); const t = new THREE.DataArrayTexture(out, n, n, 4); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; t.needsUpdate = true; return t;
  }
  // The hour of the day: sun, sky, and what a place may set in light.json under view (or, for one phase that is seen at another hour, under phases, hour).
  // view: mood [split of cool shade and warm light, contrast, colour, grain], exposure, adapt (how far the eye opens in the dark), sight (true: light behind a wall does not count for the eye), steady (true: under an open sky a dark wall nearby does not open it), open (colour of the sky's light outside the light box, for a warm haze), nature (true, or the settings of nature.mjs), glow (round the sun), cloud (its shaded side), ash (1: the cloud of a volcano covers the sky and stones fall) and volcano ([x, y], where that cloud rises), ground { worn: [x, y, radius, strength, level part], fields: [from, to], wooded, forest [x, y, clear radius, height where trees stop] (cloud forest on the slopes), mountain [x, y, radius, height where vines give way to woods], bare, turf (how closely grass covers the soil: 0 for a steppe, .25 for pasture), tufts [[red, green, blue, height] of tall, low and watered grass] }, vista { clouds, sea, fields, roofs: how strong each is, 0 to 1, town: [x0, x1, y0, y1], horizon, zenith: the drawn sky, where it should be clearer than the one the light was traced with } (the look from afar: shadows of clouds, lanes of wind and sparks on the sea, orchards outside the town, roofs that differ), shadow { at, r, follow (true: it moves along with the visitor) }, far, air, flame (its size: 1 for a brazier, .13 for a lamp). Unset: as at Persepolis.
  hour(q) {
    const view = q.view || {}, land = this.land = { worn: [-72, 125.5, 60, 1, 0], fields: [340, 700], bare: [[-1e9, -40, 118.5, 132.5]], ...view.ground }, k = this.sky; this.now = q; this.sunbox = { at: [86, 2], r: 292, ...view.shadow }; if (view.far) { this.camera.far = view.far; this.camera.updateProjectionMatrix(); }
    k.uSun.value.set(q.sun[0], q.sun[2], -q.sun[1]).normalize(); k.uSunCol.value.set(...q.sun_colour); k.uZenith.value.set(...q.zenith); k.uHorizon.value.set(...q.horizon); k.uAir.value = view.air ?? 1; k.uOpen.value.set(...(view.open || [1, 1, 1])); k.uHalo.value.set(...(view.glow || [.55, .42, .25])); k.uCloud.value.set(...(view.cloud || [.62, .67, .76])); k.uAsh.value = view.ash || 0; if (view.volcano) k.uFrom.value.set(view.volcano[0], 0, -view.volcano[1]).normalize();
    this.finish.uniforms.uMood.value.set(...(view.mood || [0, 1.34, 1.38, 0])); this.adapt = view.adapt ?? .93; this.sighted = !!view.sight; this.steady = !!view.steady; this.flameSize = view.flame ?? 1; this.bright = .64 * (view.exposure ?? 1);
    this.vista = !!view.vista; if (view.vista?.horizon) { k.uHorizon.value.set(...view.vista.horizon); k.uZenith.value.set(...(view.vista.zenith || q.zenith)); }
    if (this.shared && view.vista) { const v = { clouds: 1, sea: 1, fields: 1, roofs: 1, town: [0, 0, 0, 0], ...view.vista }; this.shared.uVista.value.set(v.clouds, v.sea, v.fields, v.roofs); this.shared.uTown.value.set(...v.town); }
    this.aloft = view.aloft ? { clouds: .6, sea: 1, fields: 0, roofs: 0, green: 0, life: 1, town: [0, 0, 0, 0], land: [-1e6, 1e6], ...view.aloft } : null; this.high = 0;
    if (this.aloft) { const a = this.aloft, v = q => q.value.clone(); this.low = { zenith: v(k.uZenith), horizon: v(k.uHorizon), open: v(k.uOpen), cloud: v(k.uCloud), air: k.uAir.value, mood: this.finish.uniforms.uMood.value.clone(), bright: this.bright }; if (this.shared) { this.shared.uVista.value.set(0, 0, 0, 0); this.shared.uTown.value.set(...a.town); this.shared.uAloft.value.set(...a.land, a.green, 0); } }
    if (this.shared && view.relief) { this.shared.uHillBox.value.set(...view.relief.box); this.shared.uMist.value.set(...(view.relief.mist || [0, 0, 1, 0])); }
    if (this.shared) { this.shared.uHalf.value = q.step * .475; this.shared.uWorn.value.set(...land.worn.slice(0, 4)); this.shared.uLand.value.set(...land.fields, land.worn[4] || 0); this.shared.uTurf.value = land.turf || 0; this.shared.uForest.value.set(...(land.forest || [0, 0, 0, 0])); } return land;
  }
  // The look from high above (`aloft` under view in site.json): a clearer sky, shadows of clouds, life on the roofs, fields. k: 1 high up, 0 on the ground, where nothing of it is left:
  // the walk looks as it was made. clouds, sea, fields, roofs, town, horizon, zenith: as in `vista`. air, mood, exposure, cloud: what these are when high up. land: heights between which fields
  // lie. green: how lush they are. life: how much lies on roofs and open ground. tops: which materials carry it, { name: 1 for a flat roof, 2 for ground, 3 for a street with people, 4 for a tiled roof }. more: the times that have an afar-<time>.glb.
  raise(k) {
    const a = this.aloft, l = this.low, s = this.sky, u = this.shared; if (!a || this.high === k) return; this.high = k; const V = (q, from, to) => { if (to) q.value.copy(from).lerp(new THREE.Vector3(...to), k); };
    V(s.uZenith, l.zenith, a.zenith); V(s.uHorizon, l.horizon, a.horizon); V(s.uCloud, l.cloud, a.cloud); s.uAir.value = l.air + ((a.air ?? l.air) - l.air) * k; if (a.mood) this.finish.uniforms.uMood.value.copy(l.mood).lerp(new THREE.Vector4(...a.mood), k); this.bright = l.bright * (1 + ((a.exposure ?? 1) - 1) * k);
    const mean = (h, z, i) => h.getComponent(i) * .55 + z.getComponent(i) * .45; for (const i of [0, 1, 2]) s.uOpen.value.setComponent(i, l.open.getComponent(i) * mean(l.horizon, l.zenith, i) / mean(s.uHorizon.value, s.uZenith.value, i) * (1 + ((a.fill ?? 1) - 1) * k)); // a bluer sky is only drawn: the land beyond the stored light stays lit by the sky that light was traced with
    { const [thick = 0, high = 30, floor = 0] = a.low || [], [much = 0, at = 100] = a.wisps || []; this.ao.uniforms.uVeil.value.set(thick * k, high, much * k, at); this.ao.uniforms.uVeilAt.value.y = floor; const o = a.clear || [0, 0, 0]; this.ao.uniforms.uVeilOff.value.set(o[0], -o[1], o[2], 0); }
    u.uVista.value.set(a.clouds, a.sea, a.fields, a.roofs).multiplyScalar(k); u.uAloft.value.w = a.life * k;
  }
  // One phase: the model's nodes, the sculptures placed in it, and its traced light.
  async model(base, id) {
    const [gltf, zip, afar] = await Promise.all([shape(`${base}model-${id}.glb`), get(`${base}light-${id}.bin.gz`), this.light.view?.aloft?.more?.includes(id) ? shape(`${base}afar-${id}.glb`) : null]), raw = new Uint8Array(await new Response(zip.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()), box = this.light.phases[id], [nx, ny, nz] = box.size, N = nx * ny * nz, root = gltf.scene, parts = [];
    if (this.light.folded) { const F = nx * ny; for (let k = 0; k < 7; k++) for (let i = k * N + F, e = k * N + N; i < e; i++) raw[i] += raw[i - F]; for (let i = 0; i < N; i++) { raw[i] += raw[N + i]; raw[2 * N + i] += raw[N + i]; } } // see fold() in bake.py
    const vol = planes => { const d = new Uint8Array(N * 4).fill(255); planes.forEach((o, k) => { for (let i = 0; i < N; i++) d[i * 4 + k] = raw[o + i]; }); const t = new THREE.Data3DTexture(d, nx, ny, nz); t.format = THREE.RGBAFormat; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; };
    if (this.light.view?.nature) { const z = await get(`${base}nature-${id}.bin.gz`); root.userData.chart = new Uint8Array(await new Response(z.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()); }
    const light = { a: vol([0, N, 2 * N, 3 * N]), b: vol([4 * N, 5 * N, 6 * N]), box }; const list = [], group = new THREE.Group(); root.updateMatrixWorld(true); root.traverse(o => { if (o.isMesh) list.push(o); });
    if (afar) { afar.scene.updateMatrixWorld(true); afar.scene.traverse(o => { if (o.isMesh) { o.userData.afar = true; o.name += '|afar'; list.push(o); } }); } // what lies further off, drawn only while the view is high above the place
    const pages = root.userData.pages || 0, spec = Object.fromEntries([...(afar?.parser.json.materials || []), ...gltf.parser.json.materials].map(m => [m.name, m]));
    const straw = new Map(); for (const m of list) { const x = spec[m.userData.material]?.extras.strands; if (!x || m.userData.far !== undefined) continue; if (!straw.has(m.geometry)) straw.set(m.geometry, comb(m.geometry, x, { less: this.touch ? .5 : 1 })); m.geometry = straw.get(m.geometry); m.userData.strands = true; }
    const crowd = (geometry, all, ud, near, far, name) => { // many copies of one shape, thinned to what the camera can see
      const m = new THREE.InstancedMesh(geometry, this.blank, all.length); if (!geometry.boundingSphere) geometry.computeBoundingSphere(); const b = geometry.boundingSphere, S = new Float32Array(all.length * 4), p = new THREE.Vector3(); all.forEach((q, i) => { p.copy(b.center).applyMatrix4(q); S.set([p.x, p.y, p.z, b.radius * q.getMaxScaleOnAxis()], i * 4); }); const M = new Float32Array(all.length * 16); all.forEach((q, i) => q.toArray(M, i * 16)); m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.frustumCulled = false; m.name = name; m.userData = { ...ud, S, M, near, far, all: all.length }; const two = near !== undefined || far !== undefined; if (ud.spots || two) { const g = m.geometry = new THREE.BufferGeometry(); g.index = geometry.index; g.boundingSphere = geometry.boundingSphere; Object.assign(g.attributes, geometry.attributes); if (ud.spots) g.setAttribute('spot', new THREE.InstancedBufferAttribute(new Float32Array(all.length * 2), 2).setUsage(THREE.DynamicDrawUsage)); if (two) { g.setAttribute('mid', new THREE.InstancedBufferAttribute(new Float32Array(all.length * 4), 4).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('swap', new THREE.InstancedBufferAttribute(new Float32Array(all.length), 1).setUsage(THREE.DynamicDrawUsage)); } } m.matrixAutoUpdate = false; group.add(m); parts.push(m); };
    for (const m of list) { const u = m.userData, ud = { element: u.element, material: u.material, reading: u.reading, spec: spec[u.material], kind: m.name, painted: !!u.strands, fine: pages > 0 && !!m.geometry.attributes.uv1, spots: u.spots && new Float32Array(u.spots), ...(u.afar ? { afar: true } : {}) }; if (m.isInstancedMesh) { const all = Array.from({ length: m.count }, (_, i) => { const q = new THREE.Matrix4(); m.getMatrixAt(i, q); return q; }); crowd(m.geometry, all, ud, u.near, u.far, m.name.replace(/\W?far$/, '')); } else { const q = new THREE.Mesh(m.geometry, this.blank); q.userData = ud; q.matrixAutoUpdate = false; group.add(q); parts.push(q); } }
    if (this.hand) soften([...new Set(parts.filter(m => !m.isInstancedMesh && this.hand[m.userData.material] && !m.geometry.attributes.uv && m.geometry.index).map(m => m.geometry))]);
    if (this.light.view?.nature) grain([...new Set(parts.filter(m => m.userData.spec.extras.wood).map(m => m.geometry))]);
    const twins = new Map(parts.filter(m => m.userData.near !== undefined).map(m => [[m.name, m.userData.all].join('|'), m])); for (const m of parts) if (m.userData.far !== undefined) { const n = twins.get([m.name, m.userData.all].join('|')); if (n) { m.userData.mate = n; m.userData.S = n.userData.S; } }
    const lamps = parts.filter(m => m.userData.material === 'flame'), hot = [], blaze = []; for (const m of lamps) for (let i = 0; i < m.userData.all; i++) blaze.push(Math.hypot(...m.userData.M.slice(i * 16, i * 16 + 3))) && hot.push(...new THREE.Vector3().setFromMatrixPosition(new THREE.Matrix4().fromArray(m.userData.M, i * 16)));
    const Y = new THREE.Vector3(0, 1, 0); for (const p of root.userData.props || []) for (const far of [false, true]) { const s = this.shapes[p.shape + (far ? '_far' : '')]; if (!s) throw new Error('no sculpture ' + p.shape); crowd(s.geometry, p.at.map(([x, y, z, r, k]) => new THREE.Matrix4().compose(V3(x, y, z), new THREE.Quaternion().setFromAxisAngle(Y, r), new THREE.Vector3(k, k, k)).multiply(s.matrix)), { element: p.element, material: p.material, reading: p.reading, spec: spec[p.material], painted: !!s.geometry.attributes.paint, kind: p.shape }, far ? undefined : p.near, far ? p.near : undefined, [p.element, p.material, p.reading, p.shape].join('|')); }
    group.userData = { chart: root.userData.chart, parts, light, hot, blaze, props: root.userData.props, flocks: root.userData.flocks || [], troupes: root.userData.troupes || [], jets: root.userData.jets || [], spec, phase: id, pages, pieces: root.userData.pieces || [], crowd }; return group;
  }
  // Film light: a few pieces whose finished light was computed beforehand, for places where visitors stand close (docs/places.md).
  // They come after the rest of the model and then take the place of the plain pieces; without them the plain ones stay. False: none here.
  async film(base, id, group) {
    const name = this.light.view?.film?.[id]; if (!name) return false; const half = this.touch ? 'small/' : '', [info, gltf] = await Promise.all([get(`${base}${name}.json`, 'json'), shape(`${base}${name}.glb`)]), parts = group.userData.parts, meshes = {}; gltf.scene.updateMatrixWorld(true); gltf.scene.traverse(o => { if (o.isMesh) meshes[o.name] = o; });
    const pics = Object.fromEntries(await Promise.all([...new Set(info.parts.map(p => p.picture))].map(async f => { const t = new THREE.Texture(await createImageBitmap(await get(base + half + f, 'blob'), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' })); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = Math.min(this.touch ? 4 : 8, this.gl.capabilities.getMaxAnisotropy()); t.needsUpdate = true; return [f, t]; })));
    const gone = (x, y, z) => info.instead.some(b => x > b[0] && x < b[1] && y > b[2] && y < b[3] && z > b[4] && z < b[5]);
    for (const m of parts) { const u = m.userData; if (!u.M) continue; const keep = []; for (let i = 0; i < u.all; i++) if (!gone(u.M[i * 16 + 12], -u.M[i * 16 + 14], u.M[i * 16 + 13])) keep.push(i); if (keep.length === u.all) continue; const S = new Float32Array(keep.length * 4), M = new Float32Array(keep.length * 16); keep.forEach((k, i) => { S.set(u.S.subarray(k * 4, k * 4 + 4), i * 4); M.set(u.M.subarray(k * 16, k * 16 + 16), i * 16); }); Object.assign(u, { S, M, all: keep.length }); if (u.close) u.close = new Uint8Array(keep.length); }
    for (const p of info.parts) { const o = meshes[p.name], q = new THREE.Mesh(o.geometry, this.blank); q.applyMatrix4(o.matrixWorld); q.updateMatrixWorld(true); q.matrixAutoUpdate = false; q.userData = { element: p.element, material: 'film', kind: p.name, film: { picture: pics[p.picture], top: p.top, fade: p.fade } }; group.add(q); parts.push(q); }
    this.cut = this.nearAt = this.topAt = null; this.stale = true; return true;
  }
  filmSkin(m, look) {
    const f = m.userData.film, key = ['film', m.userData.kind, JSON.stringify(look)].join('|'); if (this.mats.has(key)) return this.mats.get(key); const over = !!f.fade;
    const o = new THREE.ShaderMaterial({ glslVersion: G, vertexShader: 'out vec3 vP; out vec2 vT; void main(){ vT=uv; vec4 p=modelMatrix*vec4(position,1.); vP=p.xyz; gl_Position=projectionMatrix*viewMatrix*p; }', fragmentShader: FILMFRAG, defines: over ? { OVER: 1 } : {},
      uniforms: { ...this.sky, tFilm: { value: f.picture }, uTop: { value: f.top }, uFade: { value: new THREE.Vector4(...(f.fade || [0, 0, 0, 0])) }, uEvidence: { value: new THREE.Vector4(...(look.colour || [0, 0, 0]), look.strength || 0) }, uPaint: { value: look.paint }, uAge: { value: look.seeThrough }, uSeed: this.shared.uSeed },
      transparent: over, blending: over ? THREE.CustomBlending : THREE.NoBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, polygonOffset: over, polygonOffsetFactor: -2, polygonOffsetUnits: -8 }); this.mats.set(key, o); return o;
  }
  // Dry grass in patches and loose stones near the visitor. at(x, y) gives [height, open ground or not], or null where nothing lies.
  meadow(at) {
    if (this.nature && this.nature.set.only !== 'water') { for (const m of this.grass || []) m.count = 0; return; }
    if (!this.grass) {
      let r = 7; const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647, make = (q, n, idx, name, colour, surface, more, count) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(q, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); g.setIndex(idx); const m = new THREE.InstancedMesh(g, null, count); m.frustumCulled = false; m.matrixAutoUpdate = false; m.raycast = () => {}; m.count = 0; m.material = this.skin({ isInstancedMesh: true, geometry: g, userData: { spec: { name, pbrMetallicRoughness: { baseColorFactor: [...colour, 1], roughnessFactor: 1, metallicFactor: 0 }, extras: { surface, ...more } } } }, { paint: 1, seeThrough: 1 }); this.scene.add(m); return m; };
      const tuft = (blades, spread, height, name, colour, count) => { const q = [], n = [], idx = []; for (let b = 0; b < blades; b++) { const a = rnd() * 6.283, l = height * (.45 + .75 * rnd()), d = Math.sqrt(rnd()) * spread, x = Math.cos(a) * d, z = Math.sin(a) * d, b2 = a + (rnd() - .5) * 1.6, lean = l * (.18 + rnd() * .55), w = .0022 + rnd() * .0026, px = -Math.sin(b2) * w, pz = Math.cos(b2) * w, k = q.length / 3, cx = Math.cos(b2), cz = Math.sin(b2); q.push(x - px, -.02, z - pz, x + px, -.02, z + pz, x + cx * lean * .3 - px * .8, l * .6, z + cz * lean * .3 - pz * .8, x + cx * lean * .3 + px * .8, l * .6, z + cz * lean * .3 + pz * .8, x + cx * lean, l * .96, z + cz * lean); for (let j = 0; j < 5; j++) n.push(cx * .45, .88, cz * .45); idx.push(k, k + 1, k + 3, k, k + 3, k + 2, k + 2, k + 3, k + 4); } return make(q, n, idx, name, colour, 'cloth', { leaf: 1 }, count); };
      const T = this.touch, [A, B, C] = this.land.tufts || [[.50, .40, .19, .42], [.40, .36, .15, .17], [.15, .24, .07, .15]], ball = new THREE.IcosahedronGeometry(1, 2), P = ball.attributes.position, seen = new Map(), q = [], idx = []; for (let i = 0; i < P.count; i++) { const v = new THREE.Vector3().fromBufferAttribute(P, i), k = v.toArray().map(e => e.toFixed(3)).join(); if (!seen.has(k)) { seen.set(k, q.length / 3); const d = Math.min(1, 1.25 - .55 * Math.max(v.x * .6 + v.y * .7 + v.z * .4, v.x * -.8 + v.y * .5 - v.z * .3, v.z * .9 - v.y * .3)) * (1 + .1 * Math.sin(v.x * 5 + v.z * 3) * Math.cos(v.y * 4 + v.z * 5)); q.push(v.x * d, v.y * d * .62, v.z * d * .8); } idx.push(seen.get(k)); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(q, 3)); g.setIndex(idx); g.computeVertexNormals();
      this.grass = [tuft(T ? 26 : 46, .16, A[3], 'grass', A.slice(0, 3), T ? 900 : 2600), tuft(T ? 18 : 34, .13, B[3], 'low-grass', B.slice(0, 3), T ? 900 : 2600), tuft(T ? 24 : 44, .19, C[3], 'green-grass', C.slice(0, 3), T ? 1100 : 3400), make(q, [...g.attributes.normal.array], idx, 'stones', [.80, .77, .71], 'rock', { tile: .9 }, T ? 900 : 3000)];
    }
    const p = this.bound || this.camera.position, old = this.grassAt, gone = old ? Math.hypot(old.x - p.x, old.z - p.z) : 1e9, now = gone > 5; // often and little, so that far blades grow in instead of popping up
    if (now || (!this.sowing && gone >= 1)) { if (!old || this.lain.size > 60000) this.lain = new Map(); this.grassAt = p.clone(); this.sowing = this.sow(at, this.grassAt); }
    if (this.sowing) { const end = now ? 1e12 : performance.now() + 2.5; let r; do r = this.sowing.next(); while (!r.done && performance.now() < end); if (r.done) { this.sowing = null; this.still = 0; } } // a little in each picture, all at once only after a jump: the whole work in one picture makes the walk stutter
  }
  // Sows round c, and stops for breath often. Nothing changes on the screen until all of it is done.
  *sow(at, c) {
    const lain = this.lain, rounds = this.rounds ||= {}, once = (k, i, j, make) => { const id = (i + 4096) * 16384 + (j + 4096) * 2 + k; let v = lain.get(id); if (v === undefined) lain.set(id, v = make()); return v; };
    const h2 = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); }, F = v => v - Math.floor(v), H = (x, y) => { let a = F(x * .1031), b = F(y * .1031), e = F(x * .1031); const d = a * (b + 33.33) + b * (e + 33.33) + e * (a + 33.33); a += d; b += d; e += d; return F((a + b) * e); }, vn = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u *= u * (3 - 2 * u); v *= v * (3 - 2 * v); return (H(i, j) * (1 - u) + H(i + 1, j) * u) * (1 - v) + (H(i, j + 1) * (1 - u) + H(i + 1, j + 1) * u) * v; }; // the same noise as in the ground's shader, so that grass stands where the ground is green
    const t = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), axis = new THREE.Vector3(), put = (m, x, y, z, s, sy, a, tip = 0) => { if (m.sown >= m.instanceMatrix.count) return; t.compose(V3(x, y, z), q.setFromAxisAngle(tip ? axis.set(Math.sin(a * 7) * tip, 1, Math.cos(a * 5) * tip).normalize() : up, a), new THREE.Vector3(s, sy, s)); m.setMatrixAt(m.sown++, t); };
    const [tall, low, green, stone] = this.grass; for (const m of this.grass) m.sown = 0; const spots = function* (cell, R, fn) { const I = Math.round(c.x / cell), J = Math.round(-c.z / cell), K = Math.ceil(R / cell), near = rounds[K] ||= Array.from({ length: (2 * K + 1) ** 2 }, (_, n) => [n % (2 * K + 1) - K, Math.floor(n / (2 * K + 1)) - K]).filter(([i, j]) => Math.hypot(i, j) < K + 2).sort((a, b) => Math.hypot(...a) - Math.hypot(...b)); /* the squares from near to far, sorted once and not at every step */ let n = 0; for (const [di, dj] of near) { if (!(++n & 255)) yield; const i = I + di, j = J + dj, x = (i + h2(i, j)) * cell, y = (j + h2(j + 9, i - 4)) * cell, d = Math.hypot(x - c.x, y + c.z); if (d < R) fn(d, x, y, i, j); } };
    const W = this.land.worn, R1 = this.touch ? 26 : 44; yield* spots(this.touch ? .62 : .5, R1, (d, x, y, i, j) => { const { bare, p } = once(0, i, j, () => { const X = x, Z = -y; return { p: at(x, y), bare: vn(X * .09, Z * .09) * .5 + vn(X * .31, Z * .31) * .3 + vn(X * 1.3, Z * 1.3) * .2 - (this.land.turf || 0) + .18 * W[3] * (1 - Math.min(1, Math.max(0, Math.hypot(X - W[0], Z + W[1]) / W[2] - W[4]) / (1 - W[4]))) }; }), k = h2(i * 3 + 1, j * 5); if (!p || !(p[1] || p[2])) return; const e = Math.min(1, (1 - d / R1) * 3.5), s = (.65 + .7 * h2(j, i)) * e; if (p[2]) return void put(green, x, y, p[0] + .04, s * 1.35, s * (.7 + .8 * bare), k * 40); if (bare > .37 + .2 * k) return; bare < .40 && k > .45 ? put(tall, x, y, p[0], s, s * (.6 + 1.6 * (.5 - bare)), k * 40) : put(low, x, y, p[0], s * 1.25, s, k * 40); });
    const R2 = this.touch ? 14 : 24; yield* spots(this.touch ? .5 : .42, R2, (d, x, y, i, j) => { const k = h2(i * 7 + 3, j * 3 + 1), p = k < .62 ? once(1, i, j, () => at(x, y)) : null; if (!p || p[2]) return; if (!p[1] && k > .16) return; const u = h2(j * 5, i * 2 + 7), s = (.007 + .016 * u + (u > .93 && p[1] ? .05 * h2(i, j + 5) : 0)) * (p[1] ? 1 : .6) * Math.min(1, (1 - d / R2) * 4); put(stone, x, y, p[0] + s * .12, s, s * (.7 + .5 * k), k * 60, .35); });
    for (const m of this.grass) { m.count = m.sown; m.instanceMatrix.needsUpdate = true; }
  }
  // material for one part. look: { label colour, strength, seeThrough, hatch, paint }
  skin(m, look) {
    if (m.userData.film) return this.filmSkin(m, look);
    const s = m.userData.spec, x = s.extras, inst = m.isInstancedMesh, pic = !!m.geometry.attributes.uv && !!x.picture, key = [s.name, inst, pic, !!m.userData.painted, m.userData.piece?.name, !!m.userData.fine, !!m.geometry.attributes.swap, !!m.geometry.attributes.edge, JSON.stringify(look), this.nature?.id].join('|'); if (this.mats.has(key)) return this.mats.get(key);
    const layer = this.layers.findIndex(l => l.name === x.surface), L = this.layers[layer], top = !m.userData.piece && this.aloft?.tops?.[s.name], d = { ...((this.vista || this.aloft) && !m.userData.piece ? { VISTA: 1 } : {}), ...(top ? { TOPS: top } : {}), SOFT: this.touch ? 6 : 10, ...(this.touch ? { LITE: 1 } : {}), ...(this.shared.tHill.value ? { RELIEF: 1 } : {}) }, person = s.name === 'person'; if (pic) { d.PICTURE = 1; if (x.picture === 'carved') d.CARVED = 1; } if (x.strands && m.userData.painted) d.STRANDS = 1; if (inst) d.LOCAL = 1; else if (L.deep && !pic && !m.userData.piece) { d.DEEP = L.deep.toFixed(4); d.DEEPER = this.touch ? 7 : 14; } if (m.geometry.attributes.swap) d.SWAP = 1; if (m.userData.fine) d.FINE = 1; const hand = this.hand?.[s.name]; if (hand && !pic && !m.userData.piece) { d.HAND = 1; if (m.geometry.attributes.edge) d.EDGE = 1; } if (s.name === 'ground') { d.GROUND = 1; if (this.land.wooded) d.WOODED = 1; if (this.land.mountain) d.MOUNT = 1; if (this.land.forest) d.FOREST = 1; } if (x.coat && (x.coat === 4 || m.geometry.attributes.uv)) d.COAT = x.coat; if (m.userData.piece) { d.PIECE = 1; if (m.userData.piece.paint) d.COPIES = 1; } else if (x.stone) { d.STONE = 1; if (x.courses) d.COURSES = 1; } if (x.lime && (!inst || x.lime > 1)) d.LIME = x.lime; if (x.clean) d.CLEAN = 1; if (x.clean) d.CLEAN = 1; if (x.streak) d.STREAK = x.streak.toFixed(2); if (x.bands) d.BANDS = 1; if (x.leaf) { d.LEAF = 1; d.TWOSIDED = 1; if (m.geometry.attributes.uv) d.SPRAY = x.leaf; } if (s.name === 'textile' || (!inst && ['plaster', 'mudbrick', 'limestone', 'ashlar', 'terrace', 'cedar'].includes(s.name))) d.TWOSIDED = 1; if (d.TWOSIDED && !x.leaf && s.name !== 'textile') d.WALL = 1; if (s.name === 'water' || x.water) d.WATER = x.water || 1; if (s.name === 'turf') d.TURF = 1; if (this.nature && (d.WATER || (d.GROUND && this.nature.set.only !== 'water'))) d.NATURE = 1; if (this.nature && x.grows) d.NATURE = d.GROWN = 1; if (x.sods && m.geometry.attributes.uv) d.SODS = 1; if (x.wood && m.geometry.attributes.grain) d.WOOD = 1; if (m.userData.painted) d.PAINT = 1; if (person) { d.PICTURE = 1; d.PERSON = 1; d.TWOSIDED = 1; } if (look.seeThrough < 1) d.SEETHROUGH = 1; if (look.hatch) d.HATCH = 1; if (look.walk) { d.WALK = 1; if (look.cast) d.CAST = 1; }
    const p = s.pbrMetallicRoughness, u = { ...this.shared, ...(d.NATURE ? this.nature.uniforms : {}), ...(d.WOOD ? { uWood: { value: new THREE.Vector4(...x.wood) } } : {}), uTint: { value: new THREE.Vector3(...p.baseColorFactor.slice(0, 3)) }, uLayer: { value: layer }, uSize: { value: x.tile || L.size }, uRough: { value: p.roughnessFactor ?? 1 }, uMetal: { value: p.metallicFactor ?? 1 }, uPaint: { value: look.paint }, uBumpPic: { value: this.slope }, uBump: { value: x.bump ?? 1 }, uGlow: { value: x.glow || 0 }, ...(x.bands ? { uBands: { value: new THREE.Vector4(...x.bands, 0) } } : {}), uEvidence: { value: new THREE.Vector4(...(look.colour || [0, 0, 0]), look.strength || 0) }, uKind: { value: person || s.name === 'hide' || x.dyed ? 2 : 0 }, uAge: { value: look.seeThrough }, ...(hand ? { uHand: { value: new THREE.Vector3(...hand) } } : {}), ...(m.userData.piece ? { tOwn: { value: m.userData.piece.colour }, tOwnForm: { value: m.userData.piece.form }, tOwnLight: { value: m.userData.piece.light || null }, tOwnPaint: { value: m.userData.piece.paint || null } } : {}), ...(d.SODS ? { uSods: { value: new THREE.Vector3(...x.sods, .13) }, uLime: { value: new THREE.Vector3(...L.mean) } } : {}), ...(x.lime ? { uLime: { value: new THREE.Vector3(...L.mean.map((v, i) => v * p.baseColorFactor[i])) } } : {}), ...(x.stone ? { uStone: { value: new THREE.Vector4(x.stone, x.seat || 0, L.mean[0] * .3 * p.baseColorFactor[0] + L.mean[1] * .5 * p.baseColorFactor[1] + L.mean[2] * .2 * p.baseColorFactor[2], x.courses || 1) } } : {}), ...(look.walk ? { uGait: { value: new THREE.Vector4(...look.walk.slice(0, 4)) }, uGait2: { value: new THREE.Vector2(...look.walk.slice(4)) }, ...this.behind } : {}) };
    if (look.walk) d.TWOSIDED = 1;
    if (look.folk) { u.tPeople = { value: m.userData.folk.colour }; u.tPeopleForm = { value: m.userData.folk.form }; } // a crew wears its own pictures
    const o = new THREE.ShaderMaterial({ glslVersion: G, vertexShader: VERT, fragmentShader: FRAG, uniforms: u, defines: d, side: d.TWOSIDED ? THREE.DoubleSide : THREE.FrontSide, polygonOffset: pic || !!x.over || s.name === 'water', polygonOffsetFactor: -1, polygonOffsetUnits: x.over ? -6 : s.name === 'water' ? -12 : -2 }); this.mats.set(key, o); return o;
  }
  // The light stored for every spot (fine.py) comes after the model, so that the visitor need not wait for it; until then the grid lights the walls.
  async fine(base, id, group) {
    this.here = { base, id }; if (!group.userData.pages) return; const n = group.userData.pages, small = this.touch, px = small ? 1024 : 2048; if (!group.userData.fine) { const d = await pixels(`${base}${small ? 'small/' : ''}fine-${id}.webp`, px, px * n), t = new THREE.DataArrayTexture(new Uint8Array(d.data.buffer), px, px, n); t.minFilter = t.magFilter = THREE.LinearFilter; t.generateMipmaps = false; t.needsUpdate = true; group.userData.fine = t; }
    if (this.group === group) this.lay(group);
  }
  // Showpieces (pieces.py): sculpted far finer than the rest, and fetched only when the visitor comes near. Until then our own statue stands there.
  approach(x, y) {
    const g = this.group, q = this.here; if (!q || (g.userData.pages && !g.userData.fine)) return; for (const p of g.userData.pieces) { if (p.copies) { this.finer(q, g, p, x, y); continue; } if (p.asked || Math.hypot(x - p.at[0], y - p.at[1]) > p.near) continue; p.asked = true; this.fetchPiece(q, g, p).catch(e => { console.warn(e.message); }); }
  }
  // The same for a shape that stands many times, such as a column capital: one model in two sizes and one set of pictures serve all the copies.
  finer({ base }, group, p, x, y) {
    if (p.done || (p.next || 0) > performance.now()) return; const all = group.userData.parts.filter(m => m.userData.kind === p.copies), close = all.some(({ userData: { S, all: n } }) => { for (let i = 0; i < n; i++) if (Math.hypot(S[i * 4] - x, S[i * 4 + 2] + y) < p.near) return true; }); p.next = performance.now() + 500; if (!close) return; p.done = true;
    const at = base + (this.touch ? 'small/' : ''), aniso = this.shared.tPic.value.anisotropy, name = p.groups[0], tex = (d, w, srgb) => { const t = new THREE.DataTexture(d, w, w); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
    this.copies ||= {}; const own = this.copies[base + name] ||= Promise.all([shape(`${base}piece-${p.name}.glb`), ...['colour', 'form', 'paint'].map(k => pixels(`${at}piece-${name}-${k}.webp`))]).then(([glb, c, f, k]) => { const w = f.width, F = new Uint8Array(w * w * 4); for (let i = 0; i < w * w; i++) for (let j = 0; j < 4; j++) F[i * 4 + j] = f.data[(i + w * w * j) * 4]; glb.scene.updateMatrixWorld(true); const [near, far] = ['', '-far'].map(k => glb.scene.getObjectByName(name + k)); return { near, far, piece: { name, colour: tex(new Uint8Array(c.data.buffer), c.width, true), form: tex(F, w), paint: tex(new Uint8Array(k.data.buffer), k.width) } }; });
    own.then(({ near, far, piece }) => {
      const q = new THREE.Matrix4();
      for (const m of all) { const u = m.userData, distant = u.near === undefined, { geometry, matrixWorld } = distant ? far : near, fit = new THREE.Matrix4().copy(this.shapes[p.copies + (distant ? '_far' : '')].matrix).invert().multiply(matrixWorld), g = new THREE.BufferGeometry(); g.index = geometry.index; g.boundingSphere = m.geometry.boundingSphere; Object.assign(g.attributes, geometry.attributes); for (const k of ['spot', 'mid', 'swap']) if (m.geometry.attributes[k]) g.setAttribute(k, m.geometry.attributes[k]); for (let i = 0; i < u.all; i++) q.fromArray(u.M, i * 16).multiply(fit).toArray(u.M, i * 16); m.geometry = g; u.piece = piece; }
      this.stale = true; this.nearAt = this.cut = null; this.dressed?.(); this.reset();
    }).catch(e => { delete this.copies[base + name]; console.warn(e.message); });
  }
  async fetchPiece({ base, id }, group, p) {
    const at = base + (this.touch ? 'small/' : ''), aniso = this.shared.tPic.value.anisotropy, tex = (d, w, h, srgb) => { const t = new THREE.DataTexture(d, w, h); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
    const [glb, ...own] = await Promise.all([shape(`${base}piece-${p.name}.glb`), ...p.groups.map(async n => { const [c, f, l] = await Promise.all([pixels(`${at}piece-${n}-colour.webp`), pixels(`${at}piece-${n}-form.webp`), pixels(`${at}piece-${n}-light-${id}.webp`)]), w = c.width, F = new Uint8Array(w * w * 4); for (let i = 0; i < w * w; i++) { F[i * 4] = f.data[i * 4]; F[i * 4 + 1] = f.data[(i + w * w) * 4]; F[i * 4 + 2] = f.data[(i + w * w * 2) * 4]; F[i * 4 + 3] = 255; } return { name: n, colour: tex(new Uint8Array(c.data.buffer), w, w, true), form: tex(F, w, w), light: tex(new Uint8Array(l.data.buffer), l.width, l.height) }; })]);
    glb.scene.updateMatrixWorld(true); const move = new THREE.Matrix4().makeTranslation(p.at[0], p.at[2], -p.at[1]); for (const o of own) { const s = glb.scene.getObjectByName(o.name), q = s.geometry; const m = new THREE.Mesh(q, this.blank); m.name = o.name; m.userData = { element: p.element, material: p.material, spec: group.userData.spec[p.material], kind: o.name, piece: o }; m.matrixAutoUpdate = false; m.matrix.multiplyMatrices(move, s.matrixWorld); m.matrixWorld.copy(m.matrix); group.add(m); group.userData.parts.push(m); }
    for (const m of group.userData.parts) if (m.userData.kind === p.instead && m.userData.element === p.element) m.userData.twin = true; this.dressed?.();
  }
  lay(group) { const t = group.userData.fine; this.shared.tFine.value = t || (this.blankPage ||= Object.assign(new THREE.DataArrayTexture(new Uint8Array(4), 1, 1, 1), { needsUpdate: true })); if (!t) this.shared.uFine.value = 0; this.reset(); }
  show(group) {
    if (this.nature) this.scene.remove(this.nature.rest); this.nature = group.userData.chart ? group.userData.nature ||= Object.assign(new Nature(this, group, group.userData.chart, group.userData.nav.terrain), { id: this.natures = (this.natures || 0) + 1 }) : null;
    if (this.nature) { if (!this.nature.planted) this.nature.plant(FRAG.slice(0, FRAG.indexOf('void main(){')), NOISE, SKY); this.scene.add(this.nature.rest); }
    this.falls = group.userData.nav?.falls?.length ? group.userData.falls ||= new Falls(this, group.userData.nav, FRAG.slice(0, FRAG.indexOf('void main(){')), NOISE) : null;
    this.lay(group); const hour = group.userData.light.box.hour || this.light; if (hour !== this.now) this.hour(hour);
    if (this.group) this.scene.remove(this.group); this.group = group; this.scene.add(group); const { light } = group.userData, st = this.now.step, u = this.shared, o = light.box.origin, n = light.box.size; u.tLight.value = light.a; u.tLean.value = light.b; u.uGrid.value.set(n[0], n[2], n[1]); this.raw = light;
    // the shader looks up with x east, y up, z towards plan north
    u.uBox0.value.set(o[0], o[2], -o[1]); u.uBox1.value.set((n[0] - 1) * st, (n[2] - 1) * st, -(n[1] - 1) * st); this.stale = true; this.nearAt = null; this.reset();
  }
  reset() { this.still = 0; }
  // Seen from high above, the shadow picture covers the whole place, r metres each way round a spot; null: round the visitor again.
  wideShade(at, r) { if (!at && !this.whole) return; if (at) { this.whole ||= this.sunbox; this.sunbox = { at: [at[0], at[1]], r, level: at[2] }; } else { this.sunbox = this.whole; this.whole = null; } this.stale = true; this.melt = 1; this.reset(); }
  // A company of figures that belongs to one building (`crews` in place.json), with a model and pictures of its own, fetched when the visitor comes near.
  company(x, y) {
    const g = this.group, q = this.here; if (!q || (g.userData.pages && !g.userData.fine)) return;
    for (const c of g.userData.crews || []) if (!c.asked && Math.hypot(x - c.at[0], y - c.at[1]) < c.near) { c.asked = true; this.fetchCrew(q, g, c).catch(e => { c.asked = false; console.warn(e.message); }); }
  }
  async fetchCrew({ base }, group, c) {
    const at = base + (this.touch ? 'small/' : ''), old = this.shared.tPeople.value, tex = (d, srgb) => { const t = new THREE.DataTexture(new Uint8Array(d.data.buffer), d.width, d.height); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = old.anisotropy; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
    const [glb, colour, form] = await Promise.all([shape(`${base}crew-${c.name}.glb`), ...['colour', 'form'].map(k => pixels(`${at}crew-${c.name}-${k}.webp`))]), folk = { name: c.name, colour: tex(colour, true), form: tex(form) }, Y = new THREE.Vector3(0, 1, 0); glb.scene.updateMatrixWorld(true);
    for (const kind of new Set(c.who.map(w => w[0]))) for (const far of [false, true]) {
      const s = glb.scene.getObjectByName(kind + (far ? '_far' : '')); if (!s) throw new Error('no figure ' + kind);
      group.userData.crowd(s.geometry, c.who.filter(w => w[0] === kind).map(([, x, y, z, turn = 0, size = 1]) => new THREE.Matrix4().compose(V3(x, y, z), new THREE.Quaternion().setFromAxisAngle(Y, turn), new THREE.Vector3(size, size, size)).multiply(s.matrixWorld)), { element: c.element, material: 'person', spec: group.userData.spec.person, kind, folk }, far ? undefined : 14, far ? 14 : undefined, `${c.name}|${kind}`);
    }
    const mine = group.userData.parts.filter(m => m.userData.folk === folk); for (const m of mine) if (m.userData.far !== undefined) { const n = mine.find(q => q.name === m.name && q.userData.near !== undefined); m.userData.mate = n; m.userData.S = n.userData.S; }
    c.here = true; this.stale = true; this.nearAt = this.cut = null; this.dressed?.(); this.reset();
  }
  // A longer lens for staged views: 1 is the plain view, 2 shows half as much.
  // The visitor's own width of view: 1 as made, more to see wider.
  widen(s) { this.span = s; if (this.wide) this.lens(this.zoom || 1); }
  lens(k) { this.zoom = k; this.camera.fov = Math.atan(Math.tan(this.wide * Math.PI / 360) * (this.span || 1) / k) * 360 / Math.PI; this.camera.updateProjectionMatrix(); this.still = 0; this.cut = null; }
  // Those who walk, over the finished view. Returns whether any is in view.
  folk(c, time) {
    const g = this.gl, o = this.group.userData, people = o.parts.find(m => m.userData.material === 'person'); const runs = this.falls?.step(c, time, this.sum.texture); if (!o.troupes.length && !this.nature && !runs) return this.clear(); if (o.troupes.length) o.walkers ||= new Walkers(this, this.group); const n = o.walkers && people && !people.material.uniforms.uEvidence.value.w ? o.walkers.step(time, c) : 0; if (!n && !this.nature && !runs) return this.clear();
    this.behind.tDepth.value = this.main.depthTexture; this.behind.uPx.value.set(1 / this.w, 1 / this.h); this.behind.uNF.value.set(c.near, c.far); this.wipe(this.stage); if (n) g.render(o.walkers.scene, c); if (this.nature) { this.nature.step(c, time, this.sum.texture); g.render(this.nature.live, c); } if (runs) g.render(this.falls.live, c); this.empty = false; return true;
  }
  // Empty a layer by drawing over all of it. Safer than the clear command alone, which never reaches a multisampled layer.
  wipe(target) { const g = this.gl; this.sponge ||= new THREE.ShaderMaterial({ glslVersion: G, vertexShader: 'void main(){ gl_Position=vec4(position.xy,1.,1.); }', fragmentShader: 'precision mediump float; out vec4 c; void main(){ c=vec4(0.); }', blending: THREE.NoBlending, depthFunc: THREE.AlwaysDepth }); this.quad.material = this.sponge; g.setRenderTarget(target); g.setClearColor(0, 0); g.clear(); g.setClearColor(0, 1); g.render(this.flat, FULL); }
  clear() { if (!this.empty) { this.wipe(this.stage); this.empty = true; } return false; }
  // Flames near the visitor. Returns whether any is in view.
  fire(c, time) {
    const { hot, blaze } = this.group.userData; if (!this.flames) { const N = 48, g = new THREE.PlaneGeometry(1, 1).translate(0, .5, 0); this.flames = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({ glslVersion: G, vertexShader: FIREV, fragmentShader: FIREF, defines: this.light.view?.hearth ? { HEARTH: 1 } : {}, uniforms: { uEye: { value: new THREE.Vector3() }, tDepth: { value: null }, uPx: { value: new THREE.Vector2() }, uNF: { value: new THREE.Vector2(c.near, c.far) }, uTime: { value: 0 } }, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, depthTest: false, depthWrite: false, side: THREE.DoubleSide }), N); this.flames.frustumCulled = false; this.hearth = new THREE.Scene(); this.hearth.add(this.flames); }
    const f = new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse)), s = new THREE.Sphere(new THREE.Vector3(), .8), near = []; for (let i = 0; i < hot.length; i += 3) { s.center.set(hot[i], hot[i + 1] + 1.4, hot[i + 2]); const d = s.center.distanceTo(c.position); if (d < 90 && f.intersectsSphere(s)) near.push([d, i]); }
    near.sort((a, b) => a[0] - b[0]); const M = this.flames, t = new THREE.Matrix4(), n = Math.min(near.length, 48); for (let k = 0; k < n; k++) { const i = near[k][1], F = this.flameSize, s = blaze[i / 3] * F; M.setMatrixAt(k, t.makeScale(s, s, s).setPosition(hot[i], hot[i + 1] + (1 - F) * .42, hot[i + 2])); } M.count = n; M.instanceMatrix.needsUpdate = true;
    const u = M.material.uniforms; u.uEye.value.copy(c.position); u.tDepth.value = this.main.depthTexture; u.uPx.value.set(1 / this.blaze.width, 1 / this.blaze.height); u.uTime.value = time; u.uNF.value.set(c.near, c.far); const birds = this.birds(c, time), hot_ = n > 0 || this.fall(c) | this.spray(c, f) | this.smoke(); if (hot_ || this.lit) this.wipe(this.blaze); if (hot_) this.gl.render(this.hearth, c); this.lit = hot_; this.finish.uniforms.tFire.value = hot_ ? this.blaze.texture : this.none(); return hot_ || !!birds;
  }
  none() { if (!this.blank0) { this.blank0 = new THREE.DataTexture(new Uint8Array(4), 1, 1); this.blank0.needsUpdate = true; } return this.blank0; }
  // Birds go straight onto the finished picture, which is new every time. No layer can then keep an old one.
  soar(c) { if (!this.wings?.visible) return; const u = this.wings.material.uniforms; u.tDepth.value = this.main.depthTexture; u.uPx.value.set(1 / this.w, 1 / this.h); u.uExp.value = this.finish.uniforms.uExp.value; u.uMood.value = this.finish.uniforms.uMood.value; this.gl.setRenderTarget(null); this.gl.render(this.sky2, c); }
  birds(c, time) {
    const list = this.group.userData.flocks; if (!this.wings) { const q = [], v = (x, y, z) => q.push(x, y, z); for (const s of [-1, 1]) { v(0, 1, .07); v(0, 0, -.07); v(s * .17, .6, .05); v(s * .17, .6, .05); v(0, 0, -.07); v(s * .19, .3, -.05); v(s * .17, .6, .05); v(s * .19, .3, -.05); v(s * .33, .2, -.06); } v(0, 1, .17); v(-.035, .7, 0); v(.035, .7, 0); v(-.035, .7, 0); v(.035, .7, 0); v(0, .2, -.13); v(0, .4, -.08); v(-.05, .2, -.2); v(.05, .2, -.2); const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(q, 3)); g.setAttribute('seat', new THREE.InstancedBufferAttribute(new Float32Array(400), 4)); this.wings = new THREE.Mesh(g, new THREE.ShaderMaterial({ glslVersion: G, vertexShader: BIRDV, fragmentShader: BIRDF, uniforms: { tDepth: { value: null }, uPx: { value: new THREE.Vector2() }, uNF: this.flames.material.uniforms.uNF, uTime: this.flames.material.uniforms.uTime, uExp: { value: 1 }, uMood: { value: null } }, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, depthTest: false, depthWrite: false, side: THREE.DoubleSide })); this.wings.frustumCulled = false; this.sky2 = new THREE.Scene(); this.sky2.add(this.wings); }
    const a = this.wings.geometry.attributes.seat; let k = 0; for (const [x, y, z, r, n] of list) if (Math.hypot(x - c.position.x, y + c.position.z) < 170) for (let i = 0; i < n && k < 100; i++) a.setXYZW(k++, x, z, -y, r); this.wings.geometry.instanceCount = k; this.wings.visible = k > 0; a.needsUpdate = true; return k > 0;
  }

  spray(c, f) { // the jets within sight; they share one shape, 64 pieces each
    const list = this.group.userData.jets, ball = new THREE.Sphere(new THREE.Vector3(), .9), seen = list.filter(j => { ball.center.set(j[0] + j[3] / 2, j[2], -j[1] - j[4] / 2); return ball.center.distanceTo(c.position) < 45 && f.intersectsSphere(ball); }); if (!seen.length) { if (this.water) this.water.visible = false; return false; }
    if (!this.water) { const g = new THREE.InstancedBufferGeometry().copy(new THREE.PlaneGeometry(1, 1)); for (const [k, n] of [['from', 4], ['arc', 4], ['ring', 1]]) g.setAttribute(k, new THREE.InstancedBufferAttribute(new Float32Array(64 * 24 * n), n)); this.water = new THREE.Mesh(g, new THREE.ShaderMaterial({ glslVersion: G, vertexShader: JETV, fragmentShader: JETF, uniforms: { ...this.flames.material.uniforms, uCol: { value: new THREE.Vector3() } }, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, depthTest: false, depthWrite: false, side: THREE.DoubleSide })); this.water.frustumCulled = false; this.hearth.add(this.water); }
    const key = seen.map(j => list.indexOf(j)).join() + this.group.userData.phase, g = this.water.geometry, { from, arc, ring } = g.attributes; if (this.wetKey !== key) { this.wetKey = key; seen.slice(0, 24).forEach(([x, y, z, dx, dy, up, end, w, r], n) => { for (let i = n * 64; i < n * 64 + 64; i++) { from.setXYZW(i, x, z, -y, end); arc.setXYZW(i, dx, -dy, Math.round(up * 100), w); ring.setX(i, r); } }); from.needsUpdate = arc.needsUpdate = ring.needsUpdate = true; g.instanceCount = Math.min(24, seen.length) * 64; }
    this.water.visible = true; this.water.material.uniforms.uCol.value.copy(this.sky.uHorizon.value).multiplyScalar(1.5).addScaledVector(this.sky.uSunCol?.value || this.sky.uHorizon.value, .12); return true;
  }
  fall(c) {
    const on = this.sky.uAsh.value > 0; if (!on) { if (this.rain) this.rain.visible = false; return false; }
    if (!this.rain) {
      const g = new THREE.InstancedBufferGeometry().copy(new THREE.PlaneGeometry(1, 1)); g.instanceCount = this.touch ? 2600 : 7000; this.topMap = this.shade(this.touch ? 512 : 1024); this.rain = new THREE.Mesh(g, new THREE.ShaderMaterial({ glslVersion: G, vertexShader: FALLV, fragmentShader: FALLF, uniforms: { ...this.flames.material.uniforms, uTop: { value: new THREE.Matrix4() }, tTop: { value: this.topMap.depthTexture }, uCol: { value: new THREE.Vector3() } }, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, depthTest: false, depthWrite: false, side: THREE.DoubleSide })); this.rain.frustumCulled = false; this.hearth.add(this.rain);
    }
    const u = this.rain.material.uniforms; this.rain.visible = true; u.uCol.value.copy(this.sky.uHorizon.value).multiplyScalar(1.15); const x = Math.round(c.position.x / 8) * 8, y = Math.round(c.position.z / 8) * 8, key = [x, y, this.group.userData.phase].join();
    if (this.topAt !== key) { this.topAt = key; const k = new THREE.OrthographicCamera(-22, 22, 22, -22, 1, 120); k.position.set(x, 60, y); k.up.set(0, 0, -1); k.lookAt(x, 0, y); k.updateMatrixWorld(true); k.updateProjectionMatrix(); this.thin((px, py, pz, r) => Math.hypot(px - x, pz - y) < 32 + r ? 1e9 : null, 1); this.shadeInto(this.topMap, k, u.uTop.value); this.cut = null; this.nearAt = null; }
    return true;
  }
  // Smoke of far hearths for the view from high up (`hearths`: how many, how high, how thick): over houses of afar-<time>.glb and of the model, spread evenly.
  hearths() {
    const G = this.group.userData; if (G.hearths) return G.hearths; const [n, high = 26, thick = .5] = this.aloft.hearths, all = []; for (const m of G.parts) if (m.isInstancedMesh && m.userData.element === 'neighbours' && this.aloft.tops?.[m.userData.material] === 1) { const { S } = m.userData; for (let i = 0; i < S.length; i += 4) all.push([S[i], S[i + 1], S[i + 2]]); }
    const mix = i => { const v = Math.sin(i * 12.9898 + 4.1) * 43758.5453; return v - Math.floor(v); }; all.sort((a, b) => mix(a[0] + a[2] * 1.7) - mix(b[0] + b[2] * 1.7)); const near = all.filter(q => Math.hypot(q[0], q[2]) < 1500 && Math.hypot(q[0], q[2]) > 90).slice(0, n); return G.hearths = near.map(([x, y, z], i) => [x, -z, y + 2, high * (.6 + .8 * mix(i)), thick]);
  }
  smoke() {
    const near = this.group.userData.nav?.smoke || [], list = this.group.userData.wide && this.aloft?.hearths ? this.hearths() : near; if (!this.plumes && list.length) { const g = new THREE.InstancedBufferGeometry(), q = [], idx = [], n = 8; for (let j = 0; j <= n; j++) for (const x of [-.5, .5]) q.push(x, j / n, 0); for (let j = 0; j < n; j++) { const a = j * 2; idx.push(a, a + 1, a + 3, a, a + 3, a + 2); } g.setAttribute('position', new THREE.Float32BufferAttribute(q, 3)); g.setIndex(idx); g.setAttribute('seat', new THREE.InstancedBufferAttribute(new Float32Array(1200), 4)); g.setAttribute('much', new THREE.InstancedBufferAttribute(new Float32Array(600), 2)); const k = this.sky; this.plumes = new THREE.Mesh(g, new THREE.ShaderMaterial({ glslVersion: G, vertexShader: SMOKEV, fragmentShader: SMOKEF, uniforms: { ...this.flames.material.uniforms, uSun: k.uSun, uSunCol: k.uSunCol, uHorizon: k.uHorizon, uZenith: k.uZenith }, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, depthTest: false, depthWrite: false, side: THREE.DoubleSide })); this.plumes.frustumCulled = false; this.plumes.renderOrder = -1; this.hearth.add(this.plumes); }
    if (!this.plumes) return false; const { seat, much } = this.plumes.geometry.attributes, n = Math.min(300, list.length); if (this.smoking !== list) { this.smoking = list; list.slice(0, n).forEach(([x, y, z, h, a], i) => { seat.setXYZW(i, x, z, -y, h); much.setXY(i, a, 0); }); seat.needsUpdate = much.needsUpdate = true; this.plumes.geometry.instanceCount = n; this.plumes.visible = n > 0; } return n > 0;
  }
  shadowCamera(c, r, size) { const S = this.sky.uSun.value, k = new THREE.OrthographicCamera(-r, r, r, -r, 1, 900); k.position.copy(c).addScaledVector(S, 450); k.lookAt(c); k.updateMatrixWorld(true); const v = c.clone().applyMatrix4(k.matrixWorldInverse), t = 2 * r / size; k.position.addScaledVector(new THREE.Vector3().setFromMatrixColumn(k.matrixWorld, 0), Math.round(v.x / t) * t - v.x).addScaledVector(new THREE.Vector3().setFromMatrixColumn(k.matrixWorld, 1), Math.round(v.y / t) * t - v.y); k.updateMatrixWorld(true); k.updateProjectionMatrix(); return k; }
  thin(test, near, keep, roam = 1.2) { // choose which copies are drawn, and in which detail. keep: for the visitor's own view, where both copies are drawn near the border and the shader lets one take over from the other
    for (const m of this.group.userData.parts) {
      const u = m.userData; if (!m.isInstancedMesh || !m.visible) continue; const S = u.S, A = m.instanceMatrix.array, a = m.geometry.attributes, edge = (u.near ?? u.far) * near, far = u.near === undefined; let n = 0;
      for (let i = 0; i < u.all; i++) {
        const k = test(S[i * 4], S[i * 4 + 1], S[i * 4 + 2], S[i * 4 + 3]); if (k === null) continue;
        if (a.swap) { if (keep ? (far ? k < edge * .85 - roam - .2 : k > edge * 1.15 + roam + .2) : far === k < edge) continue; a.mid.array.set(S.subarray(i * 4, i * 4 + 3), n * 4); a.mid.array[n * 4 + 3] = S[i * 4 + 3] * .6; a.swap.array[n] = far ? -edge : edge; }
        A.set(u.M.subarray(i * 16, i * 16 + 16), n * 16); if (u.spots) a.spot.array.set(u.spots.subarray(i * 2, i * 2 + 2), n * 2); n++;
      }
      for (const q of [a.spot, a.mid, a.swap]) if (q) q.needsUpdate = true; m.count = n; m.instanceMatrix.clearUpdateRanges(); m.instanceMatrix.addUpdateRange(0, n * 16); m.instanceMatrix.needsUpdate = true;
    }
  }
  shadeInto(target, cam, u) { const parts = this.group.userData.parts, hid = []; for (const m of parts) if (m.visible && (m.userData.material === 'ash' || m.userData.solid === false || (this.nature && ['sea', 'water', 'pool'].includes(m.userData.material)))) { m.visible = false; hid.push(m); } this.dome.visible = false; const rest = this.nature?.rest; if (rest) rest.visible = false; for (const m of this.grass || []) m.visible = false; this.scene.overrideMaterial = this.depth; this.gl.setRenderTarget(target); this.gl.clear(); this.gl.render(this.scene, cam); this.gl.setRenderTarget(null); this.scene.overrideMaterial = null; this.dome.visible = true; if (rest) rest.visible = true; for (const m of this.grass || []) m.visible = true; hid.forEach(m => { m.visible = true; }); u.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); }
  // glide: the view is on its way through the air. { up: metres above the ground, to: { x, y, z, yaw } where it will land }. What belongs to the landing place (near shadows, grass)
  // is made ready there at once and not again on the way.
  draw({ x, y, z, yaw, pitch, moving, ink = 0, time = 7, dt = 1 / 60, glide = null }) {
    { const near = glide ? Math.max(.12, Math.min(30, (glide.up - 10) * .2)) : .12; if (Math.abs(this.camera.near - near) > 1e-6) { this.camera.near = near; this.camera.updateProjectionMatrix(); } } // from high up, a near edge of 12 cm leaves too few steps of depth: roofs and ground would fight for the front
    if (this.aloft) { const t = glide ? Math.max(0, Math.min(1, (glide.up - 5) / 45)) : 0; this.raise(t * t * (3 - 2 * t)); }
    { const far = !!glide && glide.up > 3; if (far !== !!this.group.userData.wide) { this.group.userData.wide = far; for (const m of this.group.userData.parts) if (m.userData.afar) m.visible = far; this.cut = null; if (far) this.stale = true; } }
    this.bound = glide ? V3(glide.to.x, glide.to.y, glide.to.z) : null; if (glide) this.gliding = 45; const smooth = glide || this.gliding > 0, land = glide?.to || { x, y, z, yaw }, roam = glide ? Math.max(1.2, glide.up * .04) : 1.2;
    const g = this.gl, c = this.camera, w = this.w, h = this.h, u = this.shared; c.position.copy(V3(x, y, z)); c.rotation.set(pitch, -yaw, 0); c.clearViewOffset(); c.updateMatrixWorld(true); g.info.reset(); this.approach(x, y); this.company(x, y); if (this.height) this.meadow(this.height);
    if (this.group.userData.fine && u.uFine.value < 1) { u.uFine.value = Math.min(1, u.uFine.value + dt / 1.5); this.still = 0; } // the finer light grows in, so the walls do not jump when it arrives
    const key = [x, y, z, yaw, pitch].map(v => v.toFixed(4)).join() + ink; if (key !== this.key) { this.key = key; this.still = 0; } if (smooth) this.still = 0;
    const N = moving ? 1 : this.touch ? 12 : 20; if (this.still >= N && !this.stale) { const easing = this.adjust(dt); if (easing || (this.burning && Math.abs(time - this.burnt) > (this.touch ? .045 : .03))) { this.burnt = time; this.finish.uniforms.uExp.value = this.expo; this.folk(c, time); this.fire(c, time); this.quad.material = this.finish; g.setRenderTarget(null); g.render(this.flat, FULL); this.soar(c); this.over?.(g, c, this.main.depthTexture, this.stage.texture, w, h); } return easing; }
    const detail = this.tier > 1 ? 1 : .6;
    if (this.sunbox.follow && Math.hypot(x - this.sunbox.at[0], y - this.sunbox.at[1]) > this.sunbox.r * .3) { this.sunbox = { ...this.sunbox, at: [x, y] }; this.stale = true; } // a long place: the wide shadow picture moves along with the visitor
    if (this.stale) { this.stale = false; const { at, r } = this.sunbox, k = this.shadowCamera(V3(at[0], at[1], this.sunbox.level ?? (this.sunbox.follow ? this.camera.position.y : 2)), r, this.farMap.width); this.thin(() => 1e9, 1); this.shadeInto(this.farMap, k, u.uFar.value); this.nearAt = null; this.cut = null; }
    const ahead = V3(land.x + Math.sin(land.yaw) * 14, land.y + Math.cos(land.yaw) * 14, land.z - 1); if (!this.nearAt || this.nearAt.distanceTo(ahead) > 5) { this.nearAt = ahead.clone(); const R = 27, k = this.shadowCamera(ahead, R, this.nearMap.width), f = new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(k.projectionMatrix, k.matrixWorldInverse)), s = new THREE.Sphere(), e = this.bound || c.position; this.thin((a, b, d, r) => { s.center.set(a, b, d); s.radius = r; return f.intersectsSphere(s) ? Math.max(0, Math.hypot(a - e.x, b - e.y, d - e.z) - 7) : null; }, detail); this.shadeInto(this.nearMap, k, u.uNear.value); this.cut = null; }
    u.uTexel.value.set(1 / this.farMap.width, 0, 2.1 / this.nearMap.width, 0);
    const q = this.cut; if (!q || q.p.distanceTo(c.position) > Math.min(roam, q.roam) || q.d.dot(c.getWorldDirection(new THREE.Vector3())) < .992) { const wide = c.clone(), T = Math.tan(c.fov * Math.PI / 360), more = q => Math.tan(Math.min(1.4, Math.atan(q) + .19)); wide.fov = Math.atan(more(T)) * 360 / Math.PI; wide.aspect = more(T * c.aspect) / more(T); wide.updateProjectionMatrix(); /* room to turn 11 degrees each way, also on a narrow phone */ const f = new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(wide.projectionMatrix, c.matrixWorldInverse)), s = new THREE.Sphere(), e = c.position; this.thin((a, b, d, r) => { s.center.set(a, b, d); s.radius = r + roam + .3; const D = Math.hypot(a - e.x, b - e.y, d - e.z); return D > r * 900 || !f.intersectsSphere(s) ? null : Math.max(0, D - r * .6); }, detail, true, roam); this.cut = { roam, p: c.position.clone(), d: c.getWorldDirection(new THREE.Vector3()) }; }
    const i = this.still, hal = (n, b) => { let f = 1, r = 0; while (n > 0) { f /= b; r += f * (n % b); n = Math.floor(n / b); } return r; }; const turn = smooth ? this.turn = ((this.turn || 0) + 1) % 16 : i, j = smooth ? turn % 8 + 1 : i, was = this.was, is = smooth && new THREE.Matrix4().multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); u.uSeed.value = turn; u.uDim.value = .3 / (this.goal || 1); const jx = j ? hal(j, 2) - .5 : 0, jy = j ? hal(j, 3) - .5 : 0; this.behind.uJit.value.set(-jx / w, jy / h); if (j) c.setViewOffset(w, h, jx, jy, w, h);
    if (this.warm !== this.group) { this.warm = this.group; g.setRenderTarget(this.main); g.compile(this.scene, c); if (this.falls) { g.setRenderTarget(this.stage); g.compile(this.falls.live, c); } } // every surface of the place is made ready now; left to the first time it is seen, each would stop the walk for a moment
    const pools = this.nature ? this.nature.beds.filter(([p]) => p.userData.drawn === false && p.visible) : []; this.nature?.aim(c); pools.forEach(([p]) => { p.visible = false; }); g.setRenderTarget(this.main); g.clear(); g.render(this.scene, c); pools.forEach(([p]) => { p.visible = true; }); this.calls = g.info.render.calls; this.tris = g.info.render.triangles;
    const nf = [c.near, c.far], tan = Math.tan(c.fov * Math.PI / 360); let img = this.main.texture; const run = (mat, set, to) => { for (const k in set) { const v = mat.uniforms[k]; Array.isArray(set[k]) ? v.value.fromArray(set[k]) : v.value = set[k]; } this.quad.material = mat; g.setRenderTarget(to); g.render(this.flat, FULL); };
    if (this.tier > 0) { this.ao.uniforms.uVeilAt.value.x = time; this.ao.uniforms.uCam.value.copy(c.matrixWorld); run(this.ao, { tDepth: this.main.depthTexture, tIn: img, uPx: [1 / w, 1 / h], uNF: nf, uTan: [tan * c.aspect, tan], uSeed: turn }, this.post); img = this.post.texture; }
    if (smooth) {
      if (!this.trail) { this.trail = [this.hold(w, h), this.hold(w, h)]; this.was = null; } const [a, b] = this.trail, v = this.glider.uniforms, back = new THREE.Matrix4().multiplyMatrices(c.matrixWorld, c.projectionMatrixInverse), melt = this.melt || 0;
      v.uIs.value.multiplyMatrices(is, back); v.uWas.value.multiplyMatrices(was || is, back); const ease = glide || !moving ? .1 : Math.min(1, .1 + .9 * (1 - this.gliding / 45)); // walking off right after the landing: back to plain pictures little by little
      run(this.glider, { tIn: img, tOld: a.texture, tDepth: this.main.depthTexture, uPx: [1 / w, 1 / h], uExp: this.expo || 1, uAlpha: this.was ? ease * (1 - .5 * melt) : 1, uMelt: melt }, b); this.trail = [b, a]; this.was = is; this.melt = melt < .05 ? 0 : melt * .93; img = b.texture;
      if (!glide && --this.gliding <= 0) { this.copy.blending = THREE.NoBlending; run(this.copy, { tIn: img, uAlpha: 1 }, this.sum); img = this.sum.texture; this.still = 8; a.dispose(); b.dispose(); this.trail = null; } // the standing picture goes on from here
    } else { this.copy.blending = i ? THREE.CustomBlending : THREE.NoBlending; run(this.copy, { tIn: img, uAlpha: 1 / (i + 1) }, this.sum); img = this.sum.texture; this.still++; }
    if (i === 0) this.meter(x, y, z, yaw); this.adjust(dt);
    if (i === 0 || i === 7 || i === N - 1) { let from = img; for (const b of this.blur) { run(this.down, { tIn: from, uPx: [.5 / b.width, .5 / b.height] }, b); from = b.texture; } for (let k = this.blur.length - 2; k >= 0; k--) { const b = this.blur[k]; run(this.up, { tIn: b.texture, tLow: this.blur[k + 1].texture === this.spare?.[k + 1]?.texture ? null : (k === this.blur.length - 2 ? this.blur[k + 1] : this.spare[k + 1]).texture, uPx: [1 / this.blur[k + 1].width, 1 / this.blur[k + 1].height] }, this.spare[k]); } }
    c.clearViewOffset(); { const a = this.folk(c, time), b = this.fire(c, time); this.burning = a || b; } this.burnt = time;
    run(this.finish, { tFolk: this.empty ? this.none() : this.stage.texture, tIn: img, tBloom: this.spare[0].texture, tDepth: this.main.depthTexture, tFlag: this.main.texture, uPx: [1 / w, 1 / h], uExp: this.expo, uInk: ink, uSeed: turn % 7, uNF: nf }, null); this.soar(c); this.over?.(g, c, this.main.depthTexture, this.stage.texture, w, h); return true;
  }
  hold(w, h) { return new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }); }
  // How much open sky is above a spot, from 0 to 1.
  open(x, y, z) { const { light } = this.group.userData, o = light.box.origin, n = light.box.size, st = this.now.step, i = Math.round((x - o[0]) / st), j = Math.round((y - o[1]) / st), l = Math.round((z - o[2]) / st); return i < 0 || j < 0 || l < 0 || i >= n[0] || j >= n[1] || l >= n[2] ? 1 : Math.min(1, light.a.image.data[(i + n[0] * (j + n[1] * l)) * 4 + 3] / 255 * 1.6); }
  // The eye opens in the dark: light at the visitor and a few steps ahead sets the exposure.
  meter(x, y, z, yaw) {
    const { light } = this.group.userData, o = light.box.origin, n = light.box.size, d = light.a.image.data, st = this.now.step, lum = (i, j, l) => { if (i < 0 || j < 0 || l < 0 || i >= n[0] || j >= n[1] || l >= n[2]) return .55; const q = (i + n[0] * (j + n[1] * l)) * 4; return ((d[q] / 255) ** 4 * .3 + (d[q + 1] / 255) ** 4 * .5 + (d[q + 2] / 255) ** 4 * .2) * this.light.scale; };
    const at = (X, Y, Z) => { const a = (X - o[0]) / st, b = (Y - o[1]) / st, c = (Z - o[2]) / st, i = Math.floor(a), j = Math.floor(b), l = Math.floor(c), u = a - i, v = b - j, w = c - l; let s = 0; for (let k = 0; k < 8; k++) s += lum(i + (k & 1), j + (k >> 1 & 1), l + (k >> 2)) * (k & 1 ? u : 1 - u) * (k >> 1 & 1 ? v : 1 - v) * (k >> 2 ? w : 1 - w); return s; }; // between the grid's points, so that a step or a turn never jumps
    let s = 0, m = 0, top = 0; for (const [k, turn, w] of [[0, 0, 1.4], [5, -.45, .6], [5, .45, .6], [5, 0, .8], [11, -.3, .5], [11, .3, .5], [16, 0, .6]]) { const ux = Math.sin(yaw + turn), uy = Math.cos(yaw + turn), r = k && this.sighted && this.sight ? Math.max(0, Math.min(k, this.sight(x, y, z, ux, uy, k + 1) - 1)) : k; let v = at(x + ux * r, y + uy * r, z); v *= 1 + 2.4 * Math.exp(-v * 14); top = Math.max(top, v); s += w * Math.log(v + .0015); m += w; }
    const eye = v => this.bright / (v + .006) ** this.adapt; this.goal = Math.min(24, eye(Math.exp(s / m))); if (this.steady && this.open(x, y, z) > .9) this.goal = Math.min(this.goal, eye(top) * 1.12); // under an open sky a dark wall nearby does not open the eye
    if (!this.expo) this.expo = this.goal;
  }
  // Follows the meter by the clock, walking or standing. Returns whether it is still on its way.
  adjust(dt) { const k = Math.log(this.goal / this.expo); if (Math.abs(k) < .004) return false; this.expo *= Math.exp(k * (1 - Math.exp(-dt * 1.5))); return true; }
  size(w, h, ratio) {
    this.w = Math.max(2, Math.round(w * ratio)); this.h = Math.max(2, Math.round(h * ratio)); this.gl.setPixelRatio(1); this.gl.setSize(this.w, this.h, false); this.camera.aspect = w / h; this.wide = w < h ? 76 : 64; this.lens(this.zoom || 1); for (const t of [...(this.trail || []), this.main, this.post, this.sum, ...(this.blur || []), ...(this.spare || [])]) t?.dispose();
    const T = (a, b, more = {}) => new THREE.WebGLRenderTarget(a, b, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, ...more }); this.main = T(this.w, this.h, { depthBuffer: true, samples: this.tier > 0 ? 4 : 0 }); this.main.depthTexture = new THREE.DepthTexture(this.w, this.h, THREE.UnsignedIntType); this.post = T(this.w, this.h); this.sum = T(this.w, this.h, { type: THREE.HalfFloatType }); this.stage?.dispose(); this.stage = T(this.w, this.h, { depthBuffer: true, samples: this.tier > 1 ? 4 : this.tier > 0 ? 2 : 0 }); this.empty = false; this.blaze?.dispose(); this.blaze = T(Math.max(2, this.w >> 1), Math.max(2, this.h >> 1)); this.blur = []; this.spare = []; for (let k = 1; k < 7; k++) { this.blur.push(T(Math.max(2, this.w >> k), Math.max(2, this.h >> k))); this.spare.push(T(Math.max(2, this.w >> k), Math.max(2, this.h >> k))); } this.trail = null; this.still = 0;
  }
}
