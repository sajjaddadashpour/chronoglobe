// Drawing for 3D places: sun with soft shadows, light traced beforehand (light-<phase>.bin.gz), surfaces drawn from
// photographic-style layers, carved reliefs, sky, haze, and a finish that sharpens while the visitor stands still.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from '../vendor/three/libs/meshopt_decoder.mjs';
import { GAIT, Walkers } from './walkers.mjs';
import { STIR, Stirring } from './stirring.mjs';
import { soften } from './edges.mjs';
import { lie, weather } from './weather.mjs';
import { grain, GROUND, Nature, SEEN, SODS, WOOD } from './nature.mjs';
import { comb } from './strands.mjs';
import { Falls } from './falls.mjs';
import { CLOUDS, Skies } from './sky.mjs';
import { Cascades, WASH, WASH_ROCK, washes } from './cascades.mjs';

const V3 = (x, y, z) => new THREE.Vector3(x, z, -y), G = THREE.GLSL3; // plan metres to three.js
// Files carry their version in the address, so that a browser keeps them for good and fetches only what changed.
export const stamp = u => { const v = globalThis.document?.body.dataset[u.startsWith('/places/surfaces/') ? 'surfaces' : 'files']; return v ? `${u}?v=${v}` : u; };
const shape = u => soon(u) || new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(stamp(u));
const ahead = new Map(), soon = u => { const p = ahead.get(u); ahead.delete(u); return p; }; // files asked for before their turn
const get = async (u, how) => { const p = soon(u); if (p) return p; const r = await fetch(stamp(u)); if (!r.ok) throw new Error(`${u}: ${r.status}`); return how ? r[how]() : r; };
let turn = Promise.resolve(); const pixels = async (u, w, h) => { const f = await get(u, 'blob'); if (!matchMedia('(pointer:coarse)').matches) return unpack(f, w, h); const p = turn.then(() => unpack(f, w, h)); turn = p.catch(() => {}); return p; }; // on a phone one at a time: a picture takes many times its size while it is unpacked
const unpack = async (f, w, h) => { // decoded without colour conversion
  const b = await createImageBitmap(f, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }), W = w || b.width, H = h || b.height, c = new OffscreenCanvas(W, H), x = c.getContext('2d', { willReadFrequently: true }); x.imageSmoothingQuality = 'high'; x.drawImage(b, 0, 0, W, H); b.close(); const d = x.getImageData(0, 0, W, H); c.width = c.height = 1; return d; // the drawing board is let go at once: phones allow only so much of it
};
const again = async f => { for (let i = 0; ; i++) try { await f(); return true; } catch (e) { console.warn(e.message); if (i > 3) return false; await new Promise(r => setTimeout(r, 2000 * 2 ** i)); } }; // a lost connection must not leave a place without its people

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
// The mountains round a place, as its relief.webp holds them (view.relief): slope, sun and open sky in three squares, each wider and coarser; the river; hollows and ribs; and a tile of tree crowns drawn at load.
const HILLS = `
uniform highp sampler2DArray tHill; uniform vec4 uHill, uHillBox, uMist; uniform float uTime;
float beyond(vec3 p){ return max(max(uHillBox.x-p.x,p.x-uHillBox.y),max(uHillBox.z+p.z,-p.z-uHillBox.w)); }
vec2 within(vec3 p){ float m=max(abs(p.x),abs(p.z)); return smoothstep(uHill.xy*.985,uHill.xy*.86,vec2(m)); }
vec2 spot(vec3 p, float r){ return p.xz/(2.*r)+.5; }
vec4 hills(vec3 p){ vec2 k=within(p); return mix(mix(texture(tHill,vec3(spot(p,uHill.z),2.)),texture(tHill,vec3(spot(p,uHill.y),1.)),k.y),texture(tHill,vec3(spot(p,uHill.x),0.)),k.x); }
// [river, how hollow the land is: above .5 a hollow, below it a rib]
vec2 wet(vec3 p){ vec2 k=within(p), a=texture(tHill,vec3(spot(p,uHill.x),3.)).rb, b=texture(tHill,vec3(spot(p,uHill.y),3.)).ga; return mix(mix(vec2(0.,.5),b,k.y),a,k.x); }
float river(vec3 p){ return wet(p).x; }
// Morning mist lies in the valleys: thick below a height, thinner above it, its top uneven and slowly drifting.
float billow(vec2 q){ return vnoise(q)*.52+vnoise(q*2.3+3.)*.27+vnoise(q*5.9+9.)*.14+vnoise(q*13.+1.)*.07; }
vec3 mist(vec3 c, vec3 ro, vec3 p, float lit){ if(uMist.x<=0.) return c; float H=uMist.z, L=length(p-ro); vec3 d=(p-ro)/max(L,1e-3); vec2 drift_=vec2(uTime*.0016,uTime*.0007), s2=normalize(uSun.xz)*.075;
  vec3 veil=mix(uHorizon,uZenith,.18)*.86+uSunCol*(.19+.24*pow(max(dot(d,uSun),0.),4.))*lit;
  if(min(ro.y,p.y)>uMist.y+uMist.w+5.*H) return c;
  float dy=ro.y-p.y; vec3 top=ro.y>uMist.y&&p.y<uMist.y?mix(ro,p,(ro.y-uMist.y)/dy):p; vec2 q=top.xz*.0011+drift_; float n=billow(q), base=uMist.y+uMist.w*(n-.5)*2.4; // where the eye meets the top of the mist, not where it meets the ground
  float a=exp(-max(ro.y-base,0.)/H), b=exp(-max(p.y-base,0.)/H), k=abs(dy)>1.?abs(H*(b-a)/dy):b; k+=max(0.,min(base-p.y,abs(dy)))/max(abs(dy),1.)*step(p.y,base); float t=1.-exp(-uMist.x*L*k);
  float swell=clamp((n-billow(q+s2))*3.2,-.5,.5)*smoothstep(-.02,-.25,d.y); veil*=1.+swell*vec3(1.,.93,.82); // the sun models the top of the mist
  return mix(c,veil,t); }`;

// The mountains themselves (hills.glb): ribbed rock with scrub in its cracks and on its ledges, forest seen from above, high grassland, snow. After photographs of the Urubamba gorge.
const HILLSIDE = `
#ifdef LITE
#define TURNS 2
#else
#define TURNS 3
#endif
// one coat laid on from three sides, like cloth: value and slope of tForm, stretched downhill
vec4 rock(vec3 P, vec3 w, float sc, float tall, out vec3 n){ vec4 r=vec4(0.); n=vec3(0.); vec3 gx=dFdx(P), gy=dFdy(P); const vec3 Y=vec3(.3,.5,.2);
  if(w.x>.04){ vec3 q=vec3(P.z*sc,P.y*sc*tall,9.); vec2 a=vec2(gx.z,gx.y*tall)*sc, b=vec2(gy.z,gy.y*tall)*sc; vec4 t=textureGrad(tForm,q,a,b); r+=vec4(t.rgb,dot(textureGrad(tColour,q,a,b).rgb,Y))*w.x; n+=vec3(0.,(t.y*2.-1.)*tall,t.x*2.-1.)*w.x; }
  if(w.y>.04){ vec3 q=vec3(P.xz*sc,9.); vec2 a=gx.xz*sc, b=gy.xz*sc; vec4 t=textureGrad(tForm,q,a,b); r+=vec4(t.rgb,dot(textureGrad(tColour,q,a,b).rgb,Y))*w.y; n+=vec3(t.x*2.-1.,0.,t.y*2.-1.)*w.y; }
  if(w.z>.04){ vec3 q=vec3(P.x*sc+.37,P.y*sc*tall,9.); vec2 a=vec2(gx.x,gx.y*tall)*sc, b=vec2(gy.x,gy.y*tall)*sc; vec4 t=textureGrad(tForm,q,a,b); r+=vec4(t.rgb,dot(textureGrad(tColour,q,a,b).rgb,Y))*w.z; n+=vec3(t.x*2.-1.,(t.y*2.-1.)*tall,0.)*w.z; }
  r.a=clamp(r.a/max(dot(textureLod(tColour,vec3(.5,.5,9.),12.).rgb,Y),.02),.3,1.9); return r; }
vec4 trees(vec3 P, vec3 w, float sc, mat2 tw, vec3 gx, vec3 gy, inout vec3 cn, float k){ vec4 r=vec4(0.);
  if(w.y>.05){ vec4 t=textureGrad(tHill,vec3(tw*P.xz*sc,4.),tw*gx.xz*sc,tw*gy.xz*sc); vec2 e=(t.xy*2.-1.)*tw; r+=t*w.y; cn+=vec3(e.x,0.,e.y)*w.y*k; }
  if(w.x>.05){ vec4 t=textureGrad(tHill,vec3(tw*P.zy*sc+.31,4.),tw*gx.zy*sc,tw*gy.zy*sc); vec2 e=(t.xy*2.-1.)*tw; r+=t*w.x; cn+=vec3(0.,e.y,e.x)*w.x*k; }
  if(w.z>.05){ vec4 t=textureGrad(tHill,vec3(tw*P.xy*sc+.57,4.),tw*gx.xy*sc,tw*gy.xy*sc); vec2 e=(t.xy*2.-1.)*tw; r+=t*w.z; cn+=vec3(e.x,e.y,0.)*w.z*k; } return r*k; }
void hillside(inout Mat m, vec3 P, vec3 N, float far, vec4 hl, float hk, inout float rough){
  vec2 q=P.xz, wt=wet(P); float slope=1.-N.y, rib=.5-wt.y, big=vnoise(q*.0053+9.)*.6+vnoise(q*.017+4.)*.4, wide=vnoise(q*.0013+2.);
  vec3 A=abs(N), w=A*A; w*=w; w/=w.x+w.y+w.z; vec3 side=vec3(A.x*A.x,0.,A.z*A.z); side/=max(side.x+side.z,1e-4);
  // the rock: long vertical ribs and chimneys, broken by joints
  vec2 fx=vec2(P.z*.045,P.y*.0075), fz=vec2(P.x*.045+7.,P.y*.0075); float bend=vnoise(vec2((P.x+P.z)*.011,P.y*.013))*1.6; fx.x+=bend; fz.x+=bend;
  float streak=(vnoise(fx)*.5+vnoise(fx*vec2(2.9,2.3))*.3+vnoise(fx*vec2(7.7,4.))*.2)*side.x+(vnoise(fz)*.5+vnoise(fz*vec2(2.9,2.3))*.3+vnoise(fz*vec2(7.7,4.))*.2)*side.z;
  float chim=1.-smoothstep(.0,.085,abs((vnoise(fx*vec2(1.7,.8)+11.)*side.x+vnoise(fz*vec2(1.7,.8)+11.)*side.z)-.5)), joint=(1.-smoothstep(.0,.05,abs(vnoise(vec2((P.x-P.z)*.031+bend*2.,P.y*.047+bend*1.7))-.5)))*smoothstep(.45,.6,vnoise(vec2((P.x+P.z)*.021+5.,P.y*.018)));
  vec3 rn, rn2; vec4 r1=rock(P,w,1./58.,.55,rn), r2=rock(P,w,1./17.,.7,rn2);
  float cling=vnoise(vec2((P.x+P.z)*.028,P.y*.024))*.45+vnoise(vec2((P.x-P.z)*.075+3.,P.y*.062))*.33+vnoise(q*.19+P.y*.07)*.22;
  float cliff=smoothstep(.445,.555,slope+.60*rib+.30*(streak-.5)-.85*(cling-.46)-.20*chim-.08*joint+.12*(r1.b-.5)-.12*(wide-.5)-.07*smoothstep(900.,3000.,far));
  // plants
  vec3 cn=vec3(0.), gx=dFdx(P), gy=dFdy(P); float pick=smoothstep(.44,.56,vnoise(q*.011+21.)*.7+vnoise(q*.047)*.3);
  #ifdef LITE
    vec3 tw3=w.y>=max(w.x,w.z)?vec3(0.,1.,0.):w.x>w.z?vec3(1.,0.,0.):vec3(0.,0.,1.); vec4 cr=pick>.5?trees(P,tw3,1./150.,mat2(1.,0.,0.,1.),gx,gy,cn,1.):trees(P,tw3,1./97.,mat2(.809,.588,-.588,.809),gx,gy,cn,1.);
  #else
    vec4 cr=vec4(0.); if(pick>.02) cr+=trees(P,w,1./150.,mat2(1.,0.,0.,1.),gx,gy,cn,pick); if(pick<.98) cr+=trees(P,w,1./97.,mat2(.809,.588,-.588,.809),gx,gy,cn,1.-pick);
  #endif
  float high=smoothstep(uForest.w,uForest.w*1.5,P.y+420.*(vnoise(q*.0017)-.5)+220.*(big-.5)-200.*rib);
  float wood=smoothstep(.40,.62,big*.7+wide*.3+.9*(wt.y-.5)+.38*(.42-slope)+.10*(cr.b-.5)+.12); // forest fills the hollows and the gentler slopes, scrub and grass keep the ribs
  vec3 leaves=mix(mix(vec3(.026,.052,.016),vec3(.070,.104,.028),cr.a),mix(vec3(.048,.072,.022),vec3(.112,.122,.038),cr.a),smoothstep(.45,.75,vnoise(q*.0071+2.)*.6+vnoise(q*.031+5.)*.4)); leaves*=mix(.18,1.12,smoothstep(.10,.85,cr.b)); leaves=mix(leaves,vec3(.165,.160,.115),.55*step(.93,cr.a)*smoothstep(.5,.8,cr.b)); // here and there a silver tree
  float tuft=vnoise(q*.31)*.5+vnoise(q*.83+P.y*.4)*.5; vec3 scrub=mix(mix(vec3(.058,.074,.026),vec3(.118,.124,.044),tuft),vec3(.185,.160,.075),.60*smoothstep(.45,.70,vnoise(q*.013+P.y*.006+5.)*.6+vnoise(q*.06)*.4)); scrub*=.62+.65*tuft;
  vec3 green=mix(scrub,leaves,wood);
  vec3 stone=mix(vec3(.350,.335,.295),vec3(.190,.188,.172),smoothstep(.36,.66,streak)); stone=mix(stone,vec3(.40,.335,.255),.45*smoothstep(.55,.75,vnoise(vec2((P.x+P.z)*.013,P.y*.021)+3.)))*(.25+.75*r1.a)*(.30+.70*r2.a)*(.62+.6*r1.b); stone*=1.-.25*smoothstep(1200.,5000.,far); stone*=(1.-.5*chim*smoothstep(.35,.6,cling+.1))*(1.-.28*joint); stone=mix(stone,vec3(.080,.100,.038)*(.6+.8*r2.b),.80*smoothstep(.44,.58,cling+.22*chim+.2*joint-.25*rib));
  vec3 puna=mix(vec3(.225,.195,.095),vec3(.150,.150,.070),vnoise(q*.006))*(.70+.55*vnoise(q*.05)); puna=mix(puna,stone,smoothstep(.20,.34,slope+.35*rib+.2*(big-.5)));
  vec3 c=mix(green,puna,high); float rock_=cliff*(1.-high); c=mix(c,stone,rock_);
  float snow=smoothstep(2330.,2620.,P.y+380.*(vnoise(q*.0011+4.)-.5)+160.*(vnoise(q*.006)-.5)-520.*smoothstep(.22,.5,slope)); c=mix(c,vec3(.78,.81,.86),snow);
  float k=(1.-rock_)*(1.-high)*(1.-snow); vec3 n=cn*1.25*wood*k; n+=(rn*1.6+rn2*1.15*smoothstep(2600.,500.,far))*max(rock_,high*.4)*(1.-snow); n+=vec3(streak-.5,0.,streak-.5)*rock_*.9;
  n+=vec3(vnoise(q*.31+.4)-vnoise(q*.31-.4),0.,vnoise(q.yx*.31+.4)-vnoise(q.yx*.31-.4))*.8*(1.-wood)*k*smoothstep(900.,120.,far);
  float ro=.95, h=mix(.5,.4+.5*cr.b,wood*k), rv=smoothstep(.30,.62,wt.x); if(rv>0.){ float foam=smoothstep(.52,.74,vnoise(q*.13)*.5+vnoise(q*.37)*.5); c=mix(c,mix(vec3(.105,.120,.090),vec3(.52,.54,.50),foam*.75),rv); n*=1.-rv; ro=mix(ro,.30+.4*foam,rv); }
  c*=.55+.9*wt.y; // little light finds its way into a hollow; a rib stands clear of it
  m.c=mix(m.c,c,hk); m.n=mix(m.n,n,hk); m.h=mix(m.h,h,hk); rough=mix(rough,ro,hk); }`;

// A forest from above, 150 m wide, that repeats without a seam: round crowns side by side. [lean x, lean y, height, tone of the tree]
const crowns = n => {
  let s = 1911; const rnd = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }, px = 150 / n, H = new Float32Array(n * n), T = new Uint8Array(n * n), out = new Uint8Array(n * n * 4), m = v => ((v % n) + n) % n;
  const G = 64, g = Float32Array.from({ length: G * G }, rnd), bump = (x, y) => { const u = x / n * G, v = y / n * G, i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, p = (i, j) => g[(((j % G) + G) % G) * G + (((i % G) + G) % G)]; return (p(i, j) * (1 - a) + p(i + 1, j) * a) * (1 - b) + (p(i, j + 1) * (1 - a) + p(i + 1, j + 1) * a) * b; };
  for (let k = 0; k < 620; k++) { const r = 3 + 5 * rnd() ** 1.8, cx = rnd() * n, cy = rnd() * n, up = 5 * rnd(), R = r / px, tone = 30 + 200 * rnd(), flat = .7 + .5 * rnd(), lob = 3 + Math.floor(rnd() * 4), ph = rnd() * 6.3; for (let y = Math.floor(cy - R); y <= cy + R; y++) for (let x = Math.floor(cx - R); x <= cx + R; x++) { const dx = (x - cx) / R, dy = (y - cy) / R, d = Math.hypot(dx, dy) * (1 + .13 * Math.sin(Math.atan2(dy, dx) * lob + ph)); if (d >= 1) continue; const h = up + r * flat * Math.sqrt(1 - d * d) + 1.5 * bump(x, y) + .8 * bump(x * 3.1, y * 2.9), o = m(y) * n + m(x); if (h > H[o]) { H[o] = h; T[o] = tone; } } }
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const o = y * n + x, a = (H[y * n + m(x + 1)] - H[y * n + m(x - 1)]) / (2 * px), b = (H[m(y + 1) * n + x] - H[m(y - 1) * n + x]) / (2 * px), l = Math.hypot(a, b, 1.1); out[o * 4] = 127.5 - 127.5 * a / l; out[o * 4 + 1] = 127.5 - 127.5 * b / l; out[o * 4 + 2] = Math.min(255, H[o] * 21); out[o * 4 + 3] = T[o]; }
  return out;
};

const STOOD = `#ifdef PICK
uniform highp sampler2D tStock; in float pick; // which copy this is: where all the copies stand lies in one picture that is sent once (stock)
mat4 stood(){ int k=int(pick+.5); ivec2 a=ivec2((k&255)*5,k>>8); vec4 p=texelFetch(tStock,a,0), q=texelFetch(tStock,a+ivec2(1,0),0), r=texelFetch(tStock,a+ivec2(2,0),0); return mat4(p.x,q.x,r.x,0.,p.y,q.y,r.y,0.,p.z,q.z,r.z,0.,p.w,q.w,r.w,1.); }
#endif
`;
const VERT = `
in vec4 paint; out vec3 vP, vN, vL; out vec2 vT; out vec4 vC; flat out float vR; flat out vec2 vTurn;
#ifdef FINE
in vec2 uv1; out vec2 vS;
#endif
${STOOD}#ifdef SWAP
uniform float uSwap; flat out vec2 vSwap; // mid and swap: where a copy stands, how big it is, and how far away its simple twin takes over (below nought: this is the twin)
#endif
#ifdef EDGE
in vec4 edge; out vec4 vE;
#endif
#ifdef WEATHER
in vec2 rise; out vec2 vW;
#endif
#ifdef WOOD
in vec4 grain; out vec4 vG;
#endif
uniform float uTime;
#ifdef STIR
${STIR}
#elif defined(WALK)
${GAIT}
#endif
#ifdef CAST
uniform vec3 uSun;
#endif
void main(){
  vec4 p=vec4(position,1.); vec3 n=normal; vR=0.; vL=position; vTurn=vec2(1.,0.);
  #ifdef PICK
    mat4 stand=stood(); vec4 mid=texelFetch(tStock,ivec2((int(pick+.5)&255)*5+3,int(pick+.5)>>8),0), more=texelFetch(tStock,ivec2((int(pick+.5)&255)*5+4,int(pick+.5)>>8),0); vec2 spot=more.xy;
  #elif defined(USE_INSTANCING)
    mat4 stand=instanceMatrix;
  #endif
  #ifdef USE_INSTANCING
    mat3 m=mat3(stand); p=stand*p; n=m*(n/vec3(dot(m[0],m[0]),dot(m[1],m[1]),dot(m[2],m[2]))); vR=fract(dot(stand[3].xz,vec2(.7131,.4177))); vL=m*position; vTurn=normalize(m[0].xz);
    #if defined(SWAP)&&defined(SPRAY)
    #if SPRAY==9
      p.xyz=mid.xyz+(p.xyz-mid.xyz)*clamp(distance(mid.xyz,cameraPosition)*.0026/max(mid.w,.02),1.,2.2); // a sprig smaller than a point of the picture is drawn larger, or a great crown looks bare from far away
    #endif
    #endif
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
  #ifdef WEATHER
    vW=rise;
  #endif
  #ifdef WOOD
    vG=vec4(grain.xyz,grain.w+floor(vR*200.));
  #endif
  #ifdef FINE
    vS=uv1;
    #ifdef PICK
      vS+=spot;
    #endif
  #endif
  vP=(modelMatrix*p).xyz; vN=dot(n,n)>1e-12?normalize(n):vec3(0.,1.,0.); // a corner without a direction would come out as light below nothing, and the glow would spread it
  #if defined(PICTURE)||defined(SPRAY)||defined(COAT)||defined(PIECE)||defined(SODS)||defined(BARK)||defined(REED)||defined(MIRROR)||defined(BANKS)||defined(STAINED)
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
    { float swap=more.z, D=max(0.,distance(mid.xyz,cameraPosition)-mid.w)/(abs(swap)*uSwap); vSwap=vec2(1.-smoothstep(.85,1.15,D),1.-smoothstep(.5,.85,D)); if(swap<0.) vSwap.x-=2.; }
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
uniform sampler2DArray tColour, tForm; uniform sampler2D tPic, tPicForm, tPeople, tPeopleForm; uniform sampler3D tLight, tLean; uniform sampler2DShadow tFar, tNear;
uniform mat4 uFar, uNear; uniform vec4 uTexel; uniform vec3 uBox0, uBox1, uGrid, uOpen; uniform float uScale, uSeed, uAge, uHalf; uniform vec4 uWorn; uniform vec3 uLand; uniform float uTurf; uniform vec4 uForest;
#ifdef SNOWED
uniform vec2 uSnow;
#endif

uniform vec3 uTint; uniform float uLayer, uSize, uRough, uMetal, uPaint, uBumpPic, uBump; uniform vec4 uEvidence; uniform vec4 uStone; uniform vec3 uLime; uniform float uKind, uGlow, uLamp, uDim;
${SKY}${NOISE}
#ifdef WATER
${CLOUDS}
#endif
#ifdef WALK
in float vFade, vDeep; uniform sampler2D tDepth; uniform vec2 uPx, uNF;
#endif
#ifdef EDGE
in vec4 vE;
#endif
#ifdef WASH
${WASH}
#endif
#ifdef TRODDEN
uniform vec4 uWear, uOver; uniform vec3 uOverTint;
#endif
#ifdef WEATHER
in vec2 vW; uniform vec4 uWear, uOver; uniform vec3 uOverTint; // weather.mjs: metres above the ground and below the top
#endif
#ifdef HAND
uniform vec3 uHand; // how round the edges are (metres), how much the faces lean this way and that, how much of the clay beneath shows at an edge
#endif
#ifdef FINE
in vec2 vS; uniform sampler2DArray tFine; uniform float uFine;
#endif
#ifdef PIECE
uniform sampler2D tOwn, tOwnForm, tOwnLight, tOwnPaint; uniform float uGrain;
#endif
#ifdef BANDS
uniform vec4 uBands; // how strong the coloured bands are, how much dark crust the open rock carries, how bright its scan is, and 1 for loose sand
#endif
#ifndef FLAT
#define FLAT .75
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
#define GRITS 2
float fbm3(vec2 p){ return vnoise(p)*.64+vnoise(p*2.6+11.3)*.36; }
#else
#define GRITS 4
float fbm3(vec2 p){ return vnoise(p)*.52+vnoise(p*2.07+11.3)*.29+vnoise(p*4.3+5.1)*.19; }
#endif
// A meadow farther off than single blades: tufts with shade between them, drier and lusher patches. Only where the ground is green.
void sward(inout vec3 own, vec2 at, float far, float up){ float lush=smoothstep(.0,.05,own.g-own.r)*smoothstep(9.,26.,far)*smoothstep(.55,.85,up); if(lush>.01){ vec2 q=mat2(.87,.49,-.49,.87)*at; float px=max(length(dFdx(q)),length(dFdy(q))), a=(vnoise(q*3.7)-.5)*smoothstep(.30,.10,px), b=(vnoise(q*1.45+4.)-.5)*smoothstep(.8,.26,px), c=(vnoise(q*.47+8.)-.5)*smoothstep(2.4,.8,px), d=vnoise(q*.12+1.)*.6+vnoise(q*.043+6.)*.4, t=a*.62+b*.62+c*.42; own*=1.+lush*(t-.06); own=mix(own,own*mix(vec3(1.34,1.10,.66),vec3(.74,.86,.80),smoothstep(.32,.66,d+.35*t)),lush*.62); } }
// What lies on trodden earth, for the last few metres before the feet: pebbles, grit and bits of straw, each with its own tone, a round back and a little shade on the side away from the sun.
void grit(inout Mat m, vec2 g, vec3 N, float far, float much){
  much*=smoothstep(.72,.94,N.y); if(far>19.||much<.01) return; float heap=smoothstep(.40,.70,vnoise(g*.61+3.)*.55+vnoise(g*2.9)*.45), lum=dot(m.c,vec3(.3,.5,.2)); vec2 s=vec2(uSun.x,-uSun.z)/max(uSun.y,.35);
  for(int l=0;l<GRITS;l++){
    float z=l==0?.062:l==1?.145:l==2?.030:.105; vec2 q=mat2(.83,.56,-.56,.83)*g/z+float(l)*17.3, c; q.x+=7.*hash(vec2(floor(q.y),float(l)+.5)); c=floor(q); float px=max(length(dFdx(g)),length(dFdy(g)))/z, k=much*smoothstep(.55,.16,px); if(k<.01) continue;
    float a=hash(c+float(l)*3.1), full=l==1?.02+.13*heap:l==3?.07+.13*(1.-heap):l==2?.03+.34*heap*heap:.05+.30*heap; if(a>full) continue; vec2 mid=c+.5+(vec2(hash(c+5.7),hash(c+9.3))-.5)*.52-q; float b=hash(c+2.9), t=a*97., sn=sin(t), cs=cos(t), big=(l==3?.030:.115)+.115*b*(l==3?.15:1.);
    vec2 lie=vec2(l==3?.13:1.,mix(.66,1.,hash(c+1.3))), e=vec2(mid.x*cs+mid.y*sn,mid.y*cs-mid.x*sn)*lie; float ang=atan(e.y,e.x), d=length(e)/(big*(1.+(l==3?0.:.13*sin(ang*3.+b*9.)+.07*sin(ang*5.+a*40.))));
    vec2 f=mid+s*big*.55; f=vec2(f.x*cs+f.y*sn,f.y*cs-f.x*sn)*lie; float body=smoothstep(1.,.86,d)*k, under=max(smoothstep(1.35,.55,length(f)/big)*.62,smoothstep(1.45,.95,d)*.30)*k*(l==3?.45:1.);
    m.c*=1.-under*(1.-body); float w=hash(c+12.1); vec3 own=l==3?mix(m.c,vec3(lum)*vec3(1.34,1.16,.74),.8)*(1.05+.5*w):mix(vec3(lum)*mix(vec3(1.04,1.,.93),vec3(.95,1.,1.04),b),m.c,.35)*mix(.58,1.62,w*w); m.c=mix(m.c,own,body); m.n=mix(m.n,-(vec3(1,0,0)*(mat2(.83,-.56,.56,.83)*mid).x+vec3(0,0,-1)*(mat2(.83,-.56,.56,.83)*mid).y)/big*.95*min(d,1.),body*.9); m.h=mix(m.h,.7,body); } }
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
#if defined(STAINED)||defined(STAINS)
// Stained glass (docs/places.md, "Gothic buildings"): what light a pane lets through. k picks the colour: deep blue and ruby most of all, then white, yellow, green, purple.
vec3 dye(float k){ return k<.40?vec3(.020,.085,.60):k<.68?vec3(.62,.022,.018):k<.78?vec3(.62,.66,.52):k<.88?vec3(.80,.47,.045):k<.95?vec3(.05,.34,.13):vec3(.26,.05,.24); }
#endif
#ifdef STAINED
uniform float uStainLit;
vec3 cells2(vec2 p, float px){ vec2 n=floor(p), f=p-n; float a=9., b=9.; vec2 id=vec2(0.); for(int j=-1;j<2;j++) for(int i=-1;i<2;i++){ vec2 g=vec2(i,j), o=g+.15+.7*vec2(hash(n+g),hash(n+g+17.3))-f; float d=dot(o,o); if(d<a){ b=a; a=d; id=n+g; } else if(d<b) b=d; } return vec3(sqrt(b)-sqrt(a),hash(id+3.1),hash(id+9.7)); }
// uv: across a light from -1 to 1 and up it, in half widths; w: half a width in metres. Returns colour, and how much of it is lead.
vec4 window(vec2 uv, float id, float w){
  float px=length(fwidth(uv))*.75, lead=0., L=.011/w; vec3 c; float a=abs(uv.x), sd=hash(vec2(id,4.1));
  #define LEAD(d) lead=max(lead,smoothstep(L+px,L*.5,abs(d))/(1.+px*9./L*.05))
  float edge=1.-min(.17,.075/w);
  if(a>edge){ float q=(a-edge)/(1.-edge), y=uv.y*w/.085, r=floor(y); c=q>.62?dye(mod(r,2.)<.5?.1:.75)*.9:(length(vec2(fract(y)-.5,(q-.31)*1.3))<.36?dye(.72):dye(.5)); LEAD(a-edge); LEAD((q-.62)*(1.-edge)); LEAD((fract(y+.5)-.5)*.085/w); }
  else { float P=1.62+.3*sd, n=floor(uv.y/P), k=hash(vec2(id,n)); vec2 m=vec2(uv.x,(fract(uv.y/P)-.5)*P); float kind=floor(sd*2.99), R=.70*edge/.9, d=kind<.5?length(m)-R:kind<1.5?(abs(m.x)+abs(m.y))*.76-R*.86:min(length(vec2(m.x,abs(m.y)-R*.42))-R*.60,length(vec2(abs(m.x)-R*.42,m.y))-R*.60);
    if(d<0.){ vec3 v=cells2(uv*w/.115+id*7.,px); float man=smoothstep(.02,-.02,abs(m.x+.12*sin(m.y*5.+k*6.))-.24*(1.-.5*smoothstep(.1,.5,m.y))+.08*sin(m.y*14.))*step(abs(m.y),R*.74); float head=step(length(m-vec2(.12*sin(-2.2+k*6.)*-1.,R*.55)),.12);
      c=mix(dye(v.y*.30),dye(.40+v.y*.58),man); c=mix(c,vec3(.78,.60,.44),head*man); lead=max(lead,smoothstep(.17+px*w*8.,.05,v.x)/(1.+px*w*26.)); if(d>-.10*R/.7){ c=v.z>.5?dye(.72):dye(.5); LEAD(d+.10*R/.7); } }
    else { vec2 g=mat2(.707,-.707,.707,.707)*uv*w/.105, i=floor(g), f=abs(fract(g)-.5); float e=max(f.x,f.y); c=mod(i.x+i.y,2.)<.5?dye(.1):dye(.5); if(length(fract(g)-vec2(.5))<.15) c=dye(.72)*.9; lead=max(lead,smoothstep(.43-px*w*5.,.49,e)/(1.+px*w*30.)); }
    LEAD(d); }
  c*=.72+.56*vnoise(uv*w*9.+id*3.)*(.7+.6*vnoise(uv*w*41.)); // hand-blown: streaks and bubbles, no two panes alike
  { float b=abs(fract(uv.y*w/.82+.5)-.5)*.82; lead=max(lead,smoothstep(.022+px*w,.012,b)/(1.+px*w*12.)); } // iron bars that carry the panels
  return vec4(c,clamp(lead,0.,1.)); }
#endif
#ifdef STAINS
uniform vec4 uPane[STAINS]; uniform vec2 uPaneTo[STAINS]; uniform vec4 uPaneIn; // windows the sun comes through: axis (0: a plane across x, 1: across the depth) with the side the room lies on as its sign, where the plane stands, lowest and highest glass; uPaneTo: from where to where along it
vec3 stains(vec3 p){ bool open=p.x<uPaneIn.x||p.x>uPaneIn.y||-p.z<uPaneIn.z||-p.z>uPaneIn.w; vec3 t=vec3(1.); for(int i=0;i<STAINS;i++){ vec4 w=uPane[i]; bool X=abs(w.x)<1.5; float s=sign(w.x), h=X?p.x:p.z, v=X?uSun.x:uSun.z, k=(w.y-h)/(abs(v)<1e-4?1e-4:v); if((h-w.y)*s<.02||k<0.) continue; vec3 q=p+uSun*k; if(q.y<w.z||q.y>w.w) continue; { float al=X?-q.z:q.x; if(al<uPaneTo[i].x||al>uPaneTo[i].y) continue; } if(open) return vec3(.02); vec2 u=vec2(X?q.z:q.x,q.y); // out of doors on the far side of the building: light that has gone through two windows is as good as gone. Each spot of light is as wide as the sun makes it over that distance
    float soft=clamp(k*.0045,.02,.16), a=vnoise(u/.27+w.y*3.), b=vnoise(u/.21+31.+w.y); vec3 c=mix(dye(.1),dye(.5),smoothstep(.40,.60,a)); c=mix(c,dye(.72),smoothstep(.62,.74,b)*.75); c=mix(c,dye(.82),smoothstep(.30,.20,b)*.8); t*=c*1.75+.05; } return t; }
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
#ifdef HILL
${HILLSIDE}
#endif
#endif
vec4 fall(vec3 p, vec3 n){ // light from everywhere but the sun: rgb, and how much sky is in view
  vec3 q=((p+n*uHalf)-uBox0)/uBox1, k=(q*(uGrid-1.)+.5)/uGrid; float out_=max(max(-q.x,q.x-1.),max(-q.z,q.z-1.)); vec4 L=texture(tLight,k.xzy); vec3 a=(texture(tLean,k.xzy).xyz*2.-1.)*2.; vec3 pn=vec3(n.x,-n.z,n.y);
  vec3 e=L.rgb*L.rgb; e*=e*uScale; e=tone(e); e*=clamp(1.+dot(a,pn),.06,2.4); e*=1.+2.4*exp(-dot(e,vec3(.3,.5,.2))*14.); vec3 sky=mix(vec3(.40,.34,.27),mix(uHorizon,uZenith,.45)*1.05,n.y*.5+.5)*uOpen; return mix(vec4(e,L.a),vec4(sky,.9),clamp(max(out_*14.,(p.y-uBox0.y-uBox1.y+4.)*.2),0.,1.)); }
#ifdef SPRAY
#if SPRAY==9
uniform vec3 uLeafGlow;
#endif
float leafy=1., veins=0.;
// The outline of a twig drawn on a card: feathered for cypress, loose leaves for the rest.
bool twig(vec2 u, float id){
  #if SPRAY==2
    float x=abs(u.x*2.-1.), y=u.y, w=.9*pow(max(1.-y,0.),.55)*min(1.,y*7.+.15), k=abs(fract(y*9.-x*4.+id)-.5)*2.; leafy=.55+.6*k; return x<w*(.55+.45*k)&&(k>.30||x<.08);
  #elif SPRAY==3
    for(int l=0;l<3;l++){ vec2 c=vec2(.27,.30)+vec2(hash(vec2(id*17.,float(l))),hash(vec2(float(l)+4.,id*23.)))*vec2(.46,.42); vec2 q=u-c; float a=atan(q.y,q.x)+id*9.+float(l), r=length(q)/(.16+.09*hash(vec2(id,float(l)*3.))); if(r<.72+.28*abs(cos(a*2.5))){ leafy=r<.24?.62:.86+.4*r; return true; } } return false; // blossoms of five petals
  #elif SPRAY==4
    float x=abs(u.x*2.-1.), k=abs(fract(u.y*17.-x*2.6)-.5)*2.; leafy=.62+.6*k; return x<.05||(k>.42+.35*x&&x<pow(sin(min(1.,u.y*.93+.07)*3.1416),.45)); // leaflets of a palm frond
  #elif SPRAY==5
    vec2 q=vec2((u.x*2.-1.)*.9,u.y+.05); float a=atan(q.x,q.y), r=length(q), k=abs(fract(a*5.2+id*7.)-.5)*2.; leafy=.6+.55*k; return r<.72+.33*hash(vec2(floor(a*5.2+id*7.),id))&&k>.35+.4*r; // a tuft of needles
  #elif SPRAY==9
    float sort=floor(u.x*.005); if(sort>.5){ // other leaves than the oak's: 1 pointed and toothed (birch, pear, elm), 2 round with five lobes (mallow), 3 a whole spray of small leaves for the distance
      float n=floor(u.x*.5), x=(mod(u.x,2.)-.5)*2., a=abs(x), y=u.y, id=n*.137; leafy=.76+.5*fract(n*.618);
      if(sort<1.5){ if(y<.12) return a<.04; float t=(y-.12)/.88, w=.98*pow(sin(3.1416*pow(t,.72)),.9)*(1.-.25*t)*(1.-.10*fract(t*13.+a*2.)); veins=smoothstep(.03,.008,a)+.45*smoothstep(.08,.02,abs(fract(t*7.-a*1.5)-.5))*step(a,w*.9); return a<w; }
      if(sort<2.5){ vec2 d=vec2(x,(y-.42)*1.9); float g=atan(d.x,d.y), r=length(d), w=.80+.17*cos(g*5.)+.035*cos(g*31.); if(abs(g)>2.85) w*=.45; veins=smoothstep(.035,.01,abs(sin(g*2.5))*r)*smoothstep(.95,.3,r)*step(abs(g),2.7); leafy*=.92+.2*r; return r<w; }
      for(int l=0;l<3;l++){ vec2 q=vec2(x*.5+.5,y)*vec2(4.,4.)+vec2(l)*.37, c=floor(q), f=fract(q)-.5; float h=hash(c+id*31.+float(l)*9.); if(length(vec2(x,y*2.-1.))>.62+.5*h) continue; h*=6.283; f=mat2(cos(h),-sin(h),sin(h),cos(h))*f; if(length(vec2(f.x/.50,f.y/(.25*(1.-f.x*.7))))<1.){ leafy=.66+.62*hash(c*3.+id*17.+float(l)); return true; } } return false; }
    float n=mod(floor(u.x*.5),14.), x=(mod(u.x,2.)-.5)*2., a=abs(x), y=u.y, t=clamp((y-.08)/.92,0.,1.); if(y<.10){ leafy=.9; return a<.05; } // the oak leaf: a short stalk, four or five round lobes a side, widest above the middle (trees.mjs folds it and gives it a number)
    float env=.94*pow(sin(3.1416*pow(t,1.30)),.72)+.03, lobe=abs(sin(3.1416*(t*4.6-a*.75+.13*sin(n*2.1)+.10*sign(x)))), w=env*(.56+.44*pow(lobe,.5)); if(a>w||t>.995) return false;
    float side=abs(fract(t*4.6-a*.95+.10*sign(x)+.5+.13*sin(n*2.1))-.5), rib=smoothstep(.030,.008,a)+.55*smoothstep(.07,.02,side)*smoothstep(w,w*.55,a); veins=rib; leafy=(.74+.52*fract(n*.618))*(1.+.10*sin(a*40.+y*90.)*.4); return true;
  #elif SPRAY==7
    float s=abs(u.x-.5); if(s<.012*(1.2-u.y)&&u.y<.86){ leafy=.42; return true; } // a sprig: a thin stalk, and whole pointed leaves with a pale rib that no edge of the card cuts off
    for(int l=0;l<3;l++){ vec2 q=u*4.+vec2(float(l)*.37,float(l)*.61), c=floor(q), f=fract(q)-.5, m=(c+.5-vec2(float(l)*.37,float(l)*.61))/4.; float h=hash(c+id*31.+float(l)*9.); if(max(abs(m.x-.5),abs(m.y-.5))>.375||length((m-.5)*vec2(1.,.9))>.26+.17*h) continue;
      float a=atan(m.y-.30,m.x-.5)+(h-.5)*1.9; f=mat2(cos(a),-sin(a),sin(a),cos(a))*f; float t=clamp(f.x+.5,0.,1.), w=.23*pow(sin(3.1416*pow(t,.80)),.85); if(t>.01&&t<.99&&abs(f.y)<w){ float r=smoothstep(.030,.008,abs(f.y)); leafy=(.66+.56*fract(h*7.3))*(1.+.35*r)*(1.+.22*sign(f.y)*(1.-r)*(fract(h*3.7)-.3)); return true; } } return false;
  #elif SPRAY==6
    float x=u.x*2.-1.; leafy=.7+.45*u.y; return abs(x)<.55*pow(1.-u.y,.6)*min(1.,u.y*4.+.5); // one blade
  #else
    for(int l=0;l<2;l++){ vec2 q=u*vec2(3.,4.)+vec2(l)*.5, c=floor(q), f=fract(q)-.5; float a=hash(c+id*31.+float(l)*9.)*6.283; f=mat2(cos(a),-sin(a),sin(a),cos(a))*f; float e=length(vec2(f.x/.50,f.y/(.24*(1.-f.x*.7)))); if(e<1.){ leafy=.72+.5*hash(c*3.+id*17.+float(l))-.25*smoothstep(.12,.0,abs(f.y)/.24); return true; } } return false;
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
#ifdef STRATA
// Bedded sandstone (strata: 1, or 2 for rock that stands in water). The beds are those that cliff() cuts (crag, shushtar/shapes.mjs), so colour, seams and shape belong together.
float beds(vec3 p){ float y=p.y+2.2*vnoise(p.xz*.031+7.)+.6*vnoise(p.xz*.16); return (y+.30*sin(2.1*y))/1.35; }
void strata(vec3 p, vec3 A, float far, inout Mat m, inout float occ){
  float l=dot(m.c,vec3(.3,.5,.2)), mean=dot(textureLod(tColour,vec3(.5,.5,uLayer),12.).rgb,vec3(.3,.5,.2)), px=clamp(far*.0014,0.,1.), y=beds(p), i=floor(y), f=y-i, hard=hash(vec2(i,3.7)), face=smoothstep(.80,.50,A.y), s=A.x>A.z?p.z:p.x;
  float big=vnoise(p.xz*.043+p.y*.06), y2=y*4.6+1.4*vnoise(vec2(s*.22,y*1.1)), j=floor(y2), g=y2-j, leaf_=hash(vec2(j,9.1)), near=smoothstep(.16,.03,px);
  vec3 k=mix(vec3(.385,.262,.155),vec3(.535,.395,.250),smoothstep(.45,.90,hard)); k=mix(k,vec3(.245,.160,.096),.75*smoothstep(.36,.10,hard)); k=mix(k,vec3(.320,.262,.194),.55*smoothstep(.42,.70,big)); k=mix(k,vec3(.375,.215,.120),.40*smoothstep(.62,.80,vnoise(vec2(s*.09+i*3.,y*.8)))); k*=mix(1.,.80+.40*leaf_,.35+.65*near);
  float w=1.1+2.4*hash(vec2(i,17.3)), u=(s+hash(vec2(i,5.9))*9.)/w+.16*vnoise(vec2(y*4.,i)), b=floor(u), e=min(u-b,1.-u+b)*w, block=hash(vec2(b,i)); k*=mix(1.,.84+.32*block,face*.9);
  float seam=smoothstep(.13+px*.5,.0,f)*(.55+.45*vnoise(vec2(s*.5,i*7.))), thin=smoothstep(.22,.0,g)*step(.38,leaf_)*near*smoothstep(.35,.6,vnoise(vec2(s*.8,j*3.1))), cleft=smoothstep(.060+px*.3,.0,e)*step(.30,hash(vec2(b,i+31.)))*(1.-.6*smoothstep(.05,.3,px));
  float run=vnoise(vec2(s*.62,p.y*.045+3.))*.55+vnoise(vec2(s*2.3+1.5*vnoise(vec2(s*.6,p.y*.4)),p.y*.11))*.45; k=mix(k,vec3(.120,.098,.078),.62*face*smoothstep(.52,.74,run)); // dark crust where rain runs down
  k*=mix(vec3(1.),vec3(.46,.42,.40),clamp(max(seam,max(thin*.55,cleft*.8)),0.,1.)*face);
  k=mix(k,vec3(.455,.345,.222),.72*smoothstep(.55,.90,A.y)); // dust and earth lie on every ledge
  #if STRATA==2
    { float damp=smoothstep(3.2,.2,p.y+1.6*vnoise(vec2(s*.45,3.))), moss=smoothstep(.50,.70,vnoise(vec2(s*.5,p.y*.5))*.6+vnoise(vec2(s*2.1,p.y*1.7))*.4)*(.35+.65*damp); k*=mix(.86,.52,damp); k=mix(k,vec3(.085,.115,.040),.62*moss); }
  #endif
  m.c=k*mix(1.,clamp(l/mean,.35,1.75),.44); float t=smoothstep(.72,1.,f)-smoothstep(.30,.0,f), t2=(smoothstep(.70,1.,g)-smoothstep(.30,.0,g))*near; m.n=m.n*.55+vec3(0.,1.,0.)*(t*.55+t2*.28)*face; m.n+=(A.x>A.z?vec3(0.,0.,1.):vec3(1.,0.,0.))*sign(fract(u)-.5)*smoothstep(.16,.0,e)*.45*face*(1.-px); occ*=1.-.55*seam*face; }
#endif
#if defined(NATURE)&&(defined(GROUND)||defined(GROWN))
uniform float uReach;
${GROUND}
#endif
#ifdef SODS
${SODS}
#endif
#ifdef BARK
// Furrowed bark in metres round (x) and along (y) the limb (trees.mjs): long plates, deep cracks between them, lichen on the plates, moss where rain stays. uBark: width of a plate, depth, moss.
uniform vec4 uBark;
vec3 barked(vec2 q, vec3 tint, vec3 n, vec3 P, float far, out float h, out float moss){
  #ifdef SCARS // the stem of a date palm: rows of cut frond feet, each a broad lip over a dark hollow, grey and fibrous
  { float w=uBark.x; vec2 p=q/vec2(w,w*.62); p+=.55*(vec2(vnoise(q*7.),vnoise(q*7.+7.))-.5)+.16*(vec2(vnoise(q*31.),vnoise(q*31.+9.))-.5); float row=floor(p.y); p.x+=.5*mod(row,2.)+.3*hash(vec2(row,3.)); vec2 f=fract(p); float t=hash(vec2(floor(p.x),row)), e=abs(f.x-.5)*2., lip=f.y-(.20+.34*t)*e*e-.14*hash(vec2(row,floor(p.x)+5.)), fib=vnoise(q*vec2(260.,26.)+t*9.), gr=vnoise(q*vec2(900.,500.));
    h=smoothstep(.0,.14,lip)*(1.-smoothstep(.45,1.02,lip+.25*t))*(1.-.5*smoothstep(.78,1.,e)); h=clamp(h*(.72+.3*fib)+.10*t,0.,1.); moss=0.; vec3 k=mix(vec3(.30,.25,.21),vec3(1.16,1.10,1.00),smoothstep(.05,.8,h))*tint; k=mix(k,tint*vec3(1.25,1.3,1.35),.35*t*h); return k*(.72+.36*fib+.2*gr); }
  #endif
  float w=uBark.x, near=smoothstep(14.,2.,far); vec2 p=q/vec2(w,w*5.2); p.x+=1.5*(vnoise(q*vec2(3.,1.6)/(w*18.))-.5)+.95*(vnoise(q*vec2(.75,.26)/w+3.)-.5)+.55*(vnoise(q*vec2(2.3,.8)/w+13.)-.5)+.22*(vnoise(q*vec2(7.,3.)/w+53.)-.5); p.y+=.7*(vnoise(q/w*vec2(.6,.25)+9.)-.5);
  vec2 c=floor(p), f=fract(p); float a=9., b=9.; vec2 id=vec2(0.); for(int j=-1;j<2;j++) for(int i=-1;i<2;i++){ vec2 g=vec2(i,j), k=c+g; vec2 o=vec2(hash(k),hash(k+17.3))*.9+.05, d=g+o-f; float l=dot(d,d); if(l<a){ b=a; a=l; id=k; } else if(l<b) b=l; }
  float gap=sqrt(b)-sqrt(a), t=hash(id+5.), fine=vnoise(q/w*vec2(4.2,.9)+t*9.), fin2=vnoise(q/w*vec2(11.,2.4)+40.), grit=vnoise(q*vec2(420.,170.)), split=smoothstep(.0,.16,abs(fine-.5)); // plates, each split again along its length
  h=smoothstep(.0,.34+.22*t,gap); h=clamp(h*(.52+.24*split+.24*t)+.26*(fin2-.4)*h+.10*(fine-.5),0.,1.);
  vec3 k=mix(vec3(.50,.42,.35),vec3(1.10,1.05,.98),smoothstep(.0,.78,h))*tint; k*=.86+.24*t; k=mix(k,tint*vec3(1.30,.95,.68),.34*smoothstep(.45,.9,vnoise(q*vec2(3.,.8)+21.))); k*=.80+.40*grit;
  float L=smoothstep(.60,.78,vnoise(P.xz*2.7+P.y*1.9)*.6+vnoise(q*31.)*.4)*smoothstep(.35,.7,h); k=mix(k,vec3(.330,.345,.265)*(.8+.4*grit),L*.62); // pale lichen, only on the plates
  float m=uBark.z*(.55*n.y+.35*max(-n.z,0.)*1.+.75*smoothstep(1.7,.0,P.y-uBark.w)-.10); m+=.55*(vnoise(P.xz*1.6+P.y*1.1)-.5)+.40*(fine-.5); moss=smoothstep(.22,.55,m)*step(.001,uBark.z); k=mix(k,mix(vec3(.050,.082,.018),vec3(.125,.160,.036),vnoise(q*95.)*.6+.4*fine)*(.7+.5*h),moss); h=mix(h,.55+.45*vnoise(q*110.),moss*.75); return k; }
#endif
#ifdef WOOD
${WOOD}
#endif
#ifdef GROVES
uniform vec4 uWoods;
#endif
#ifdef BANKS
uniform vec4 uBanks; // height of the water, how far the trees have turned (0 summer, 1 autumn, 2 bare), from which distance (m) this cover takes over, how much snow lies on the ground nearer by (docs/places.md, "A river and its far bank")
// The land beyond the first field: steppe grass, scrub and woods with shade between the crowns, granite where it is steep, sand and wet stone by the water, trodden ground between houses. t: how wooded, how built-up.
void banks(inout vec3 c, inout vec3 n, inout float h, vec3 P, vec3 N, vec2 t, float far){
  vec2 q=vec2(P.x,-P.z); float r=length(q), k=smoothstep(uBanks.z,uBanks.z*1.45,r); if(k<=0.) return; float up=P.y+r*r*6.828e-8-uBanks.x, slope=1.-N.y, px=max(length(dFdx(P.xz)),length(dFdy(P.xz)));
  float a=vnoise(q*.0065+3.), b=vnoise(q*.021+7.), d=vnoise(q*.083), e=mix(vnoise(q*.33),.5,smoothstep(1.,4.,px)), f=mix(vnoise(q*1.3),.5,smoothstep(.3,1.2,px)), turn_=clamp(uBanks.y,0.,1.), bareT=clamp(uBanks.y-1.,0.,1.);
  vec3 straw=mix(vec3(.235,.185,.092),vec3(.300,.245,.130),b), green=mix(vec3(.095,.125,.040),vec3(.135,.150,.055),d); float dry=clamp(.30+.35*turn_+.9*(a-.5)+.5*(b-.5)-.5*smoothstep(12.,2.,up),0.,1.); vec3 g=mix(green,straw,dry)*(.72+.34*d+.24*e); g=mix(g,g*vec3(.80,.74,.70),bareT*.7);
  // woods and scrub: crowns with shade between them
  float cr=canopy(P.xz)/1.55, sh=canopy(P.xz+uSun.xz/max(uSun.y,.25)*3.2)/1.55; cr=mix(cr,.5,smoothstep(7.,22.,px)); sh=mix(sh,.5,smoothstep(7.,22.,px)); float grove=smoothstep(.30,.52,t.x+.30*(d-.5)+.22*(b-.5)+.10*(e-.5));
  vec3 leaf=mix(vec3(.045,.066,.020),vec3(.095,.118,.036),cr), gold=mix(vec3(.150,.095,.026),vec3(.260,.170,.040),cr); leaf=mix(leaf,gold,turn_*smoothstep(.35,.7,vnoise(q*.047+21.)*.6+vnoise(q*.15)*.4)); leaf=mix(leaf,vec3(.105,.090,.075)*(.6+.7*cr),bareT); leaf*=clamp(.62+.85*(cr-sh)+.75*cr,.28,1.35);
  // yards, roads and gardens between houses
  vec3 yard=mix(vec3(.190,.180,.165),vec3(.115,.125,.062),smoothstep(.35,.60,b*.4+d*.6))*(.75+.4*e); c=mix(c,mix(mix(g,yard,t.y*.8),leaf,grove*mix(1.,.55,t.y)),k);
  // granite: broken in blocks, streaked by water, with lichen, grass on its ledges
  float crack=vnoise(vec2((q.x+q.y)*.16,P.y*.55))*.5+vnoise(vec2((q.x-q.y)*.37+3.,P.y*1.1))*.3+vnoise(vec2(q.x*.9+q.y*.4,P.y*2.7))*.2, streak=vnoise(vec2((q.x-q.y)*.21,P.y*.05))*.6+vnoise(vec2((q.x+q.y)*.63,P.y*.12))*.4;
  float rock=smoothstep(.10,.24,slope+.20*(crack-.5)+.12*(d-.5)+.06*(e-.5)); vec3 stone=mix(vec3(.330,.285,.255),vec3(.175,.165,.158),smoothstep(.40,.66,streak))*(.45+1.05*crack); stone=mix(stone,vec3(.215,.205,.120),.45*smoothstep(.55,.72,vnoise(q*.11+P.y*.2))); stone=mix(stone,g*.9,smoothstep(.56,.74,d*.5+crack*.5)*.6); rock*=k*(1.-.35*t.x); c=mix(c,stone,rock);
  // the edge of the water: sand and pebbles, dark where wet, a line of reeds
  float low=smoothstep(2.2,.7,up+1.6*(d-.5)+.8*(e-.5))*(1.-rock); vec3 sand=mix(vec3(.420,.360,.265),vec3(.300,.262,.205),b*.6+f*.4); sand*=mix(1.,.45,smoothstep(.55,.05,up)); c=mix(c,sand,low*k); float reed=smoothstep(.52,.62,b*.6+d*.4)*smoothstep(.1,.5,up)*smoothstep(1.7,.9,up)*(1.-rock); c=mix(c,mix(vec3(.120,.130,.045),vec3(.270,.215,.110),max(turn_,bareT))*(.6+.8*e),reed*k*.85);
  c=mix(c,vec3(.50,.52,.56),k*bareT*smoothstep(.46,.60,a*.4+b*.35+d*.25)*smoothstep(.45,.15,slope)*(1.-.6*grove)*smoothstep(1.2,3.,up)*.8); // old snow in the winter picture
  h=mix(h,mix(.75,.35+.65*cr,grove*(1.-rock)),k); n=mix(n,vec3(crack-.5,0.,streak-.5)*1.3*rock*smoothstep(900.,200.,far),k); }
// Snow on the open ground outside the modelled snow of the fort (ruin.mjs: 100 m to the west, 72 to the east, 92 to the north and south), thinner toward the water.
void snowed(inout vec3 c, inout vec3 n, vec3 P, vec3 N){ vec2 q=vec2(P.x,-P.z), e=max(vec2(-100.,-92.)-q,q-vec2(72.,92.)); float out_=smoothstep(-.6,.4,max(e.x,e.y)), r=length(q), a=vnoise(q*.045+11.), b=vnoise(q*.17+5.), d=vnoise(q*.62), f=vnoise(q*2.3);
  float k=out_*uBanks.w*smoothstep(-.10,.10,.56-1.0*smoothstep(130.,330.,r)+.75*(a-.5)+.55*(b-.5)+.34*(d-.5)+.20*(f-.5))*smoothstep(.40,.16,1.-N.y)*smoothstep(.6,2.2,P.y-uBanks.x); c=mix(c,vec3(.785,.780,.775)*(.88+.10*b+.08*d),k*.94); n*=1.-.8*k; }
#endif
#ifdef CROWN
uniform vec2 uCrown; // how bare the crown is (0 full of leaves, 1 twigs), -
#endif
#ifdef FACADE
uniform vec2 uFacade; // height of a floor, width of a bay (m)
#endif
#ifdef MIRROR
uniform vec3 uMirror; // colour of the bank that the water mirrors
#endif
#ifdef FRAY
uniform vec4 uFray; // a stain that thins out: how far it reaches (1: to the ellipse), half axes (m), how soft
#endif
#ifdef CHIPS
uniform vec4 uChips;
#endif
#ifdef REED
uniform vec4 uReed; // height of a course (m), depth of the relief (m), how much moss, - (docs/places.md, "Reed roofs")
vec3 reeds(vec2 q, vec3 P, vec3 n, vec3 tint, float far, float px, out float h){
  float c=q.y/uReed.x, f=fract(c), id=floor(c), cut=step(q.y,-.01), lean=q.x+.10*(vnoise(vec2(q.x*2.1,id*5.3))-.5)*q.y+.03*(vnoise(vec2(q.x*7.,q.y*2.+id))-.5);
  float a=vnoise(vec2(lean*62.,q.y*3.1+id*7.)), b=vnoise(vec2(lean*190.,q.y*7.+id*3.)), tuft=vnoise(vec2(lean*11.,q.y*1.9+id*4.)), old=vnoise(q*vec2(.55,.9)+20.); b=mix(b,.5,smoothstep(.0025,.008,px)); a=mix(a,.5,smoothstep(.008,.03,px));
  if(cut>.5){ vec2 e=vec2(q.x*105.,(q.y)*105.+P.y*60.); a=vnoise(e); b=vnoise(e*2.1); a=mix(a,.5,smoothstep(.004,.014,px)); b=mix(b,.5,smoothstep(.002,.007,px)); tuft=vnoise(e*.16)*.6+vnoise(e*.45)*.4; a=clamp(a+.9*(vnoise(e*.33)-.5),0.,1.); } // the cut edge: a wall of straw ends
  h=clamp(.10+.50*a+.32*b+.22*(tuft-.5),0.,1.); vec3 k=mix(vec3(.17,.135,.098),vec3(.56,.485,.375),smoothstep(.12,.85,h))*mix(.72,1.18,tuft); k=mix(k,k*vec3(.80,.83,.86)*.82,smoothstep(.35,.75,old)); k*=mix(1.,mix(.80,1.03,smoothstep(.0,.10,1.-f+.10*(a-.5))),1.-cut); k*=mix(1.,.62,cut);
  float m=uReed.z*smoothstep(.58,.80,vnoise(P.xz*.9+P.y)*.62+vnoise(P.xz*4.1+7.)*.38)*(1.-cut); k=mix(k,vec3(.085,.105,.036)*(.6+.9*h),m*.7); return k*tint*1.35; }
#endif
#ifdef AGED
uniform vec4 uAged; // how weathered, how unlike each other the boards are, how strong the grain shows from afar, how dark and wet the foot (docs/places.md, "Old boards")
vec3 weathered(vec3 c, vec4 g, float px, vec3 P, vec3 n, vec3 tint, float open, inout float h){
  float a=hash(vec2(g.w,3.3)), b=hash(vec2(g.w,11.9)), up=1.-smoothstep(.25,.7,abs(n.y)); c*=mix(1.,.62+.72*a,uAged.y); c=mix(c,c*vec3(1.16,.92,.74),uAged.y*b*.8);
  float t=g.y*1.3+g.z, e=vnoise(vec2(g.x*.55+g.w,t*62.))*.6+vnoise(vec2(g.x*1.3+g.w,t*150.))*.4; e=mix(e,.5,smoothstep(.006,.022,px)); c*=1.+uAged.z*(e-.5)*1.5; // the year rings of a sawn board, as long stripes
  if(uAged.w<0.){ // indoors no rain runs down: old sap reddens the wood round each knot, and a grey film lies along the board
    float q=g.y+g.z, near=smoothstep(.02,.004,px); for(int i=0;i<2;i++){ float w=float(i)*.5+.5, k=floor(g.x*1.7*w+g.w*7.+float(i)*.37), r1=hash(vec2(k,g.w+float(i)*5.)), r2=hash(vec2(k+9.,g.w*3.+1.)), r3=hash(vec2(k*2.+4.,g.w+8.)); if(r3<.30) continue; vec2 d=vec2(((k+.2+.6*r1-g.w*7.-float(i)*.37)/(1.7*w)-g.x),(r2-.5)*.17-q); float z=(.5+.9*r3)*(1.+.5*(vnoise(vec2(g.x*23.,q*60.)+k)-.5)), m=length(d/vec2(.028,.019))/z, sap=exp(-length(d/vec2(.17,.030))/z*1.15); c=mix(c,c*vec3(.90,.62,.42),clamp(sap*1.1,0.,.7)); c*=1.-.62*smoothstep(1.15,.75,m)*(.75+.25*sin(m*16.)*near); }
    float film=smoothstep(.42,.72,vnoise(vec2(g.x*.5+g.w*3.,q*9.+b*9.))*.65+vnoise(vec2(g.x*2.3+g.w,q*34.))*.35)*uAged.x; c=mix(c,vec3(dot(c,vec3(.3,.5,.2)))*vec3(.80,.74,.68),film); h=mix(h,h*.8,film); return c; }
  float lie=step(1.,uAged.w), s=dot(P.xz,normalize(vec2(-n.z,n.x)+1e-5))*mix(1.,.09,lie), y=P.y*mix(1.,24.,lie), far1=smoothstep(.10,.02,px), run=vnoise(vec2(s*8.5,y*.21+b*3.))*.46+vnoise(vec2(s*29.,y*.55))*mix(0.,.24,far1)+vnoise(vec2(s*1.15,y*.33+7.))*.42;
  float w=smoothstep(.20,.60,run+.42*(open-.55)+.12*(b-.5))*uAged.x; w=mix(uAged.x*smoothstep(.2,.8,open)*(.6+.4*e),w,up); float l=dot(c,vec3(.3,.5,.2)); // rain, sun and mould turn the open side of a board grey-brown in long runs
  vec3 grey=mix(vec3(l)*vec3(.55,.475,.40),vec3(l*.92+.012)*vec3(1.02,1.,.96),smoothstep(.35,.8,vnoise(vec2(s*3.1+a*9.,y*.4+31.)))*.75+.25*e*step(up,.5)); c=mix(c,grey,w); float foot=(uAged.w-lie)*exp(-max(P.y-.6,0.)*1.1)*up*(.55+.6*vnoise(vec2(s*2.3,y*1.7))); c*=1.-.55*foot; h=mix(h,h*(.72+.5*e),w); return c; }
#endif
#ifdef VISTA
// The look from afar (view.vista): shadows of clouds that drift over the land, orchards and fields round the town, roofs that differ, light on the sea.
#ifndef RELIEF
uniform float uTime;
#endif
uniform vec4 uVista, uTown, uAloft; // uAloft (view.aloft): the lowest and the highest ground with fields, how green they are, how much life lies on roofs and open ground
float drift(vec2 q){ vec2 w=q*.0021+vec2(uTime*.0032,uTime*.0019); float n=vnoise(w)*.6+vnoise(w*2.3+7.)*.28+vnoise(w*5.1+3.)*.12; return smoothstep(.50,.66,n); }
vec3 orchards(vec3 c, vec2 g, float px, float low){ // gardens with hedges and fruit trees, as Appian tells of the quarter beside the town; smooth where a tree is smaller than a point
  vec2 o=max(vec2(uTown.x-g.x,uTown.z-g.y),vec2(g.x-uTown.y,g.y-uTown.w)); float out_=length(max(o,0.)), k=smoothstep(10.,130.,out_+60.*(vnoise(g*.012)-.5))*smoothstep(uAloft.x,uAloft.x+1.8,low+1.2*vnoise(g*.02))*smoothstep(uAloft.y,uAloft.y-.2*abs(uAloft.y),low); if(k<=0.) return c;
  vec2 q=mat2(.91,.41,-.41,.91)*g+18.*(vec2(vnoise(g*.006),vnoise(g*.006+9.))-.5), s=vec2(94.,62.), id=floor(q/s), r=(fract(q/s)-.5)*s; float h=hash(id), wild=smoothstep(.42,.66,vnoise(g*.0023+4.)), l=dot(c,vec3(.3,.5,.2)); vec3 crop=h<.34?vec3(.205,.225,.090):h<.58?vec3(.365,.300,.135):h<.80?vec3(.150,.190,.078):vec3(.330,.235,.140); crop=mix(crop,h<.34?vec3(.120,.185,.050):h<.58?vec3(.215,.215,.075):h<.80?vec3(.085,.150,.040):vec3(.180,.140,.085),uAloft.z); wild*=1.-.8*uAloft.z;
  crop*=.82+.36*vnoise(g*.05); float e=min(s.x*.5-abs(r.x),s.y*.5-abs(r.y)), hedge=1.-smoothstep(1.4,2.6+px,e); if(h<.34||(h>.58&&h<.80)){ vec2 t=q/7.4, a=fract(t)-.5+.22*(vec2(hash(floor(t)),hash(floor(t)+5.))-.5); float d=length(a)*7.4, soft=px*.7, tree=1.-smoothstep(2.0-soft,2.5+soft,d); crop=mix(crop,vec3(.062,.088,.036)*(.8+.5*hash(floor(t)+2.)),mix(tree,.34,smoothstep(2.,6.,px))); }
  crop=mix(crop,vec3(.070,.092,.040),hedge*.8/(1.+px*.25)); vec3 scrub=mix(vec3(.300,.265,.150),vec3(.140,.160,.078),smoothstep(.35,.7,vnoise(g*.03)*.6+vnoise(g*.13)*.4)); return mix(c,mix(crop,scrub,wild)*(.75+.5*clamp(l/.4,.5,1.5)),k*uVista.z); }
#ifdef FARMS
// Fields of a watered plain (aloft.farms): quarters that a ditch with a green verge and a track run round, cut into long strips of many crops with banks between them, furrows, damp ground,
// orchards, and rough pasture where the water does not reach. flat_: how level the ground lies.
vec3 farms(vec3 c, vec2 g, float px, float low, float flat_){
  float k=smoothstep(uAloft.x,uAloft.x+1.6,low+1.1*vnoise(g*.03))*smoothstep(uAloft.y,uAloft.y-.2*abs(uAloft.y),low); 
  #if FARMS>1
    float bed=1.-smoothstep(uAloft.x,uAloft.x+1.6,low+1.1*vnoise(g*.03)); { vec2 m=max(vec2(uTown.x-g.x,uTown.z-g.y),vec2(g.x-uTown.y,g.y-uTown.w)); bed*=smoothstep(0.,40.,length(max(m,0.))); }
    if(bed>0.){ vec2 b=g*mat2(.94,.34,-.34,.94); b+=26.*(vec2(vnoise(g*.011),vnoise(g*.011+5.))-.5); float bar=vnoise(b*vec2(.011,.045))*.6+vnoise(b*vec2(.031,.12)+3.)*.4, fi=vnoise(g*.7)*.5+vnoise(g*2.1)*.3+vnoise(g*5.7)*.2*smoothstep(.7,.1,px), thread=abs(vnoise(b*vec2(.0085,.030)+9.)-.5), lu=clamp(dot(c,vec3(.3,.5,.2))/.34,.6,1.35);
      vec3 sand=mix(vec3(.385,.310,.205),vec3(.300,.236,.155),smoothstep(.3,.7,vnoise(g*.06))), shingle=mix(vec3(.330,.300,.255),vec3(.225,.205,.180),fi)*(.72+.56*fi), v=mix(sand*(.88+.24*fi),shingle,smoothstep(.44,.56,bar+.10*(fi-.5))); // bars of shingle between tongues of sand
      v=mix(v,vec3(.165,.125,.085)*(.8+.4*fi),.8*smoothstep(.055,.020,thread+.02*(fi-.5))); v=mix(v,vec3(.120,.175,.180),.9*smoothstep(.013,.009,thread+.010*(fi-.5))*smoothstep(.45,.60,vnoise(g*.021+7.))); // damp threads and puddles where the river last ran
      vec2 it=floor(g/3.7), q0=g-(it+.5+.7*(vec2(hash(it),hash(it+9.))-.5))*3.7; float on=step(.72,hash(it+13.)), sz=.35+.8*hash(it+2.)*hash(it+4.); v=mix(v,vec3(.115,.140,.060)*(.7+.6*fi),on*smoothstep(1.8,.4,px)*(1.-smoothstep(sz*.6,sz+px*.6,length(q0)+.5*(fi-.5)))*smoothstep(.40,.55,vnoise(g*.017+2.))); c=mix(c,v*lu,uVista.z*bed); } // tamarisk seedlings
  #endif
  if(k<=0.) return c; vec2 o=max(vec2(uTown.x-g.x,uTown.z-g.y),vec2(g.x-uTown.y,g.y-uTown.w)); k*=smoothstep(-4.,22.,length(max(o,0.))+min(max(o.x,o.y),0.)+26.*(vnoise(g*.03)-.5));
  float slow=vnoise(g*.012), mid=vnoise(g*.07+3.), fine=vnoise(g*.6)*.6+vnoise(g*2.3)*.4*smoothstep(.8,.15,px), l=clamp(dot(c,vec3(.3,.5,.2))/.32,.6,1.4);
  vec2 w=g+34.*(vec2(vnoise(g*.0052+2.),vnoise(g*.0052+11.))-.5)+7.*(vec2(vnoise(g*.021),vnoise(g*.021+7.))-.5), D=vec2(318.,236.); float r0=floor(w.y/D.y); w.x+=hash(vec2(r0,4.))*D.x; vec2 di=vec2(floor(w.x/D.x),r0), dr=(fract(w/D)-.5)*D; float h0=hash(di), a=(h0-.5)*1.5, E_=min(D.x*.5-abs(dr.x),D.y*.5-abs(dr.y));
  vec2 q=mat2(cos(a),-sin(a),sin(a),cos(a))*dr+700.; float sw=mix(15.,34.,hash(di+3.)), sl=mix(64.,150.,hash(di+8.)), row=floor(q.y/sl); q.x+=hash(vec2(row,h0*91.))*sw; vec2 id=vec2(floor(q.x/sw),row)+di*37., f=vec2(fract(q.x/sw)*sw,fract(q.y/sl)*sl); float e=min(min(f.x,sw-f.x),min(f.y,sl-f.y)), h=hash(id), h2=hash(id+51.);
  float gr=uAloft.z; vec3 crop; float line=sin(f.x*7.4)*.5+.5, near=smoothstep(.55,.12,px);
  if(h<.20+.22*gr){ crop=mix(vec3(.105,.170,.036),vec3(.165,.215,.060),h2); crop*=.90+.20*mix(.5,line,near); } // young wheat and barley in drills
  else if(h<.56){ crop=mix(vec3(.060,.112,.030),vec3(.095,.140,.044),h2); } // beans, clover, green fodder
  else if(h<.72){ crop=mix(vec3(.205,.140,.085),vec3(.265,.190,.118),h2); crop*=mix(.92,.70+.50*line,near); } // fresh from the plough
  else if(h<.83){ crop=mix(vec3(.330,.262,.150),vec3(.375,.310,.190),h2); crop=mix(crop,vec3(.150,.170,.070),.55*smoothstep(.45,.75,mid*.6+fine*.4)); } // lying fallow, with weeds
  else if(h<.91){ crop=vec3(.400,.320,.165)*(.9+.2*h2); } // stubble
  else { crop=vec3(.210,.175,.095); float on_=smoothstep(1.7,.7,px); vec2 S=vec2(uSun.x,-uSun.z)/max(uSun.y,.25); S=mat2(cos(a),-sin(a),sin(a),cos(a))*S; crop=mix(crop,vec3(.105,.120,.052),.45+.3*fine); vec2 S1=S/max(length(S),1e-3); float dk=0., cr=0., lit_=0.; for(int j=-1;j<2;j++) for(int i=-1;i<2;i++){ vec2 it=floor(q/5.8)+vec2(i,j); float z=hash(it+2.), rr=z>.10?1.9+1.3*hash(it+6.):-3.; vec2 b=q-(it+.5+.34*(vec2(hash(it),hash(it+5.))-.5))*5.8; float n_=.75*(vnoise(b*1.3+it*7.)-.5)+.5*(vnoise(b*3.1+it)-.5), d=length(b)+n_, ds=length(b+S*1.5)+n_; dk=max(dk,1.-smoothstep(rr-.7,rr+.4,ds)); float in_=1.-smoothstep(rr-.15-px*.6,rr+px*.6,d); if(in_>cr){ cr=in_; lit_=(.55+.55*z)*(1.+.55*dot(b,S1)/max(rr,.5))*(.75+.5*vnoise(b*2.7+it*3.)); } } crop*=1.-.6*dk*on_; crop=mix(crop,vec3(.066,.104,.034)*mix(.9,lit_,on_),mix(.55,cr,on_)); } // fruit trees
  crop*=.80+.40*mid*.7+.12*fine; crop=mix(crop,crop*vec3(.62,.64,.66),.6*smoothstep(.60,.82,vnoise(g*.035+21.)*.7+mid*.3)); // damp where the water stood last
  float bank=1.-smoothstep(.35,.9+px,e); crop=mix(crop,mix(vec3(.330,.270,.165),vec3(.130,.160,.060),smoothstep(.35,.6,vnoise(g*.09+5.))),bank*.75/(1.+px*.5));
  float full=smoothstep(.55,.95,k), rag_=E_+1.1*(vnoise(g*.9)-.5)+.5*(vnoise(g*2.7)-.5), verge=1.-smoothstep(2.8,3.9+px,rag_), way=1.-smoothstep(1.0,1.8+px,abs(rag_-5.)), side_=1.-smoothstep(1.2,1.7+px*.6,E_+.4*(fine-.5)), ditch=1.-smoothstep(.55,.72+px*.5,E_+.25*(fine-.5)); crop=mix(crop,mix(vec3(.105,.150,.045),vec3(.215,.205,.095),smoothstep(.35,.7,vnoise(g*.31)*.6+fine*.4))*(.7+.6*fine),verge*.9);
  crop=mix(crop,vec3(.400,.325,.215)*(.86+.28*fine),way*.85/(1.+px*.22)); crop=mix(crop,vec3(.150,.110,.070)*(.8+.4*fine),side_*full*.9/(1.+px*.2)); crop=mix(crop,vec3(.115,.165,.170),ditch*full*.9/(1.+px*.35)); // a ditch: water that shows the sky between two damp banks, grass on both sides, a path
  { vec2 S=vec2(uSun.x,-uSun.z)/max(uSun.y,.25), S1=S/max(length(S),1e-3); float dk=0., cr=0., lit_=0., near_=smoothstep(3.6,1.5,px); if(near_>0.&&E_<34.) for(int j=-1;j<2;j++) for(int i=-1;i<2;i++){ vec2 it=floor(g/10.)+vec2(i,j), c0=(it+.5+.6*(vec2(hash(it),hash(it+9.))-.5))*10., b=g-c0; float z=hash(it+3.), rr=(1.5+1.7*hash(it+6.)), n_=.9*(vnoise(b*1.2+it*7.)-.5)+.6*(vnoise(b*2.9+it)-.5), e_=E_-0.; if(z<.55) continue; float at_=smoothstep(15.,8.,e_); if(at_<=0.) continue; float d=length(b)+n_, ds=length(b+S*2.)+n_; dk=max(dk,at_*(1.-smoothstep(rr-.8,rr+.5,ds))); float in_=at_*(1.-smoothstep(rr-.15-px*.6,rr+px*.6,d)); if(in_>cr){ cr=in_; lit_=(.55+.5*z)*(1.+.55*dot(b,S1)/rr)*(.7+.6*vnoise(b*2.7+it*3.)); } } crop*=1.-.6*dk*near_; crop=mix(crop,vec3(.070,.106,.036)*lit_,cr*near_); } // trees along the ditches, each with a lit side and a shadow
  float dry=smoothstep(.55,.70,vnoise(g*.00105+4.)*.75+slow*.25+.55*(1.-flat_)); vec3 rough_=mix(vec3(.300,.240,.145),vec3(.165,.172,.072),smoothstep(.40,.66,slow*.35+vnoise(g*.045+1.)*.45+fine*.2)); float path=1.-smoothstep(.0,.022+px*.004,abs(vnoise(g*.0065+3.)-.5)); rough_=mix(rough_*(.86+.28*mid),vec3(.390,.320,.215),.6*path);
  { vec2 t=g/6.; vec2 it=floor(t), b=g-(it+.5+.7*(vec2(hash(it),hash(it+9.))-.5))*6.; float on=step(.80,hash(it+13.)), s=.5+.9*hash(it+2.); rough_*=1.-.55*on*smoothstep(2.4,.5,px)*(1.-smoothstep(s*.7-px*.4,s+px*.6,length(b))); } // thorn bushes
  return mix(c,mix(crop,rough_,dry)*l,k*uVista.z); }
#endif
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
  #else // open ground: trodden ways, sweepings, damp and dust
    float way=1.-smoothstep(.0,.055,abs(vnoise(g*.017+3.)-.5)), way2=1.-smoothstep(.0,.05,abs(vnoise(g*.033+31.)-.5)); vec3 o=c*(.84+.30*slow)*(.94+.12*fine); o=mix(o,o*vec3(1.16,1.13,1.08),.6*max(way,way2*.7)); o=mix(o,o*vec3(.66,.62,.58),.6*smoothstep(.62,.82,vnoise(g*.11+13.)*.6+vnoise(g*.47)*.4)); return spread_(o,g,px,6.7,.10,vec2(1.3,1.),vec3(.30,.22,.13),vec3(.22,.17,.12),3.);
  #endif
}
#endif
#endif
void main(){
  #if defined(NATURE)&&defined(WATER)&&WATER==2&&!defined(MIRROR)
    if(distance(cameraPosition,vP)<REACH) discard; // nearer than this the water is drawn by nature.mjs
  #endif
  #ifdef SWAP
    { float k=ign(gl_FragCoord.xy+uSeed*5.588); if(vSwap.x<-.5?vSwap.x+2.>k:vSwap.x<=k) discard; } // the two copies share the picture's points while one takes over from the other
  #endif
  #ifdef FRAY
    { vec2 q=vP.xz; float e=uFray.x-length(q/uFray.yz)+.30*(vnoise(q*.42+3.)-.5)+.26*(vnoise(q*1.5+9.)-.5)+.22*(vnoise(q*4.7)-.5)+.16*(vnoise(q*15.)-.5)+.10*(vnoise(q*47.)-.5); if(e<uFray.w*(ign(gl_FragCoord.xy+uSeed*5.588)-.5)) discard; } // a stain on the ground that thins out in flakes and specks
  #endif
  #ifdef WALK
    { float d=texture(tDepth,gl_FragCoord.xy*uPx).r*2.-1., z=2.*uNF.x*uNF.y/(uNF.y+uNF.x-d*(uNF.y-uNF.x)); 
      #ifdef STIR
        if(vFade<.99&&vFade<ign(gl_FragCoord.xy+vR*173.)) discard;
      #else
        if(vFade<.99&&vFade<ign(gl_FragCoord.xy)) discard;
      #endif
      #ifdef CAST
        if(abs(z-vDeep)>.12+.02*z) discard; float s=shadow(vP,vec3(0.,1.,0.)); if(s<.02) discard; vec3 sky=fall(vP,vec3(0.,1.,0.)).rgb; float a=dot(uSunCol,vec3(.3,.5,.2))*uSun.y; oC=vec4(0.,0.,0.,s*a/(a+dot(sky,vec3(.3,.5,.2)))); return;
      #else
        if(z<vDeep-.04) discard;
      #endif
    }
  #endif
  #ifdef SPRAY
    if(!twig(vT,fract(dot(floor(vL*1.7),vec3(.37,.71,.13)))+vR)) discard;
  #endif
  vec3 N=normalize(vN), N0, E=cameraPosition-vP; float far=length(E); E/=far;
  #ifdef WOODS
    { float e=abs(dot(N,E)), k=vnoise(vL.xy*2.3+vR*31.)*.5+vnoise(vL.zy*2.9+vR*17.)*.5, k2=vnoise((vL.xz+vL.yy)*7.+vR*9.); if(e<.62*smoothstep(1500.,500.,far)*(.45*k+.75*k2)) discard; } // the outline of a crown is ragged: twigs with sky between them
  #endif
  #if defined(LEAF)||defined(PARTS)
    if(far<2.&&smoothstep(.9,2.,far)<=ign(gl_FragCoord.xy+uSeed*5.588)) discard; // leaves and stalks give way before they would fill the view
  #endif
  #ifdef TWOSIDED
    if(!gl_FrontFacing) N=-N;
  #endif
  #ifdef RELIEF
    vec4 hl=hills(vP);
    #if defined(HILL)&&!defined(RIM)
      float hw=smoothstep(-3.,3.,beyond(vP));
    #else
      float hw=smoothstep(4.,45.,beyond(vP));
    #endif
    hw*=smoothstep(uHill.z*.995,uHill.z*.98,max(abs(vP.x),abs(vP.z)));
    #ifdef GROUND
      { vec2 hn=hl.xy*2.-1.; N=normalize(mix(N,vec3(hn.x,sqrt(max(1.-dot(hn,hn),.01)),-hn.y),hw)); }
    #endif
  #endif
  N0=N; vec3 A=abs(N); Mat m=Mat(vec3(0.),vec3(0.),0.); vec3 P=vP; float occ=1., rough=uRough, bumpK=1., worn=0.; vec3 over=vec3(0.);
  #ifdef LOCAL
    P=vL+vR*7.3;
  #endif
  #ifdef HILL
    #ifdef NATURE
      float hk=smoothstep(-26.,-8.,beyond(vP)+9.*(vnoise(vP.xz*.045)-.5+.5*(vnoise(vP.xz*.17)-.5))+60.*min(1.-N.y-.12,.2)); hk=max(hk,.80*smoothstep(90.,300.,distance(cameraPosition,vP))); if(hk<1.) { // before anyone cleared the ridge, the forest came up to the brow
    #else
    float hk=smoothstep(uHill.w,uHill.w*2.2,beyond(vP)+uHill.w*(vnoise(vP.xz*.045)-.5+.5*(vnoise(vP.xz*.17)-.5))); if(hk<1.) {
    #endif
  #endif
  // the surface itself, projected along the main axis it faces
  #if (defined(GROUND)||defined(GROWN))&&defined(NATURE)
    living(m,P,N0,far,rough,bumpK); sward(m.c,P.xz,far,N0.y); m.c/=uTint;
    #if defined(GROVES)&&defined(GROUND)
      { float e=length(P.xz-uWoods.xy), k=smoothstep(uWoods.z,uWoods.z*1.5,e+60.*(vnoise(P.xz*.018)-.5))*smoothstep(uWoods.w,uWoods.w+14.,P.y+9.*(vnoise(P.xz*.03+5.)-.5)); if(k>.003){ vec2 q=P.xz, q2=vec2(q.x*.8-q.y*.6,q.x*.6+q.y*.8); float b=vnoise(q*.16)*.5+vnoise(q2*.37+7.)*.33+vnoise(q*.9)*.17, s=smoothstep(.25,.75,b), kind=smoothstep(.35,.65,vnoise(q*.031+3.)*.6+vnoise(q2*.11)*.4);
        vec3 w=mix(vec3(.030,.052,.020),vec3(.062,.085,.026),kind)*mix(.42,1.45,s); vec2 d=vec2(vnoise(q*.16+vec2(.35,0.))-vnoise(q*.16),vnoise(q*.16+vec2(0.,.35))-vnoise(q*.16))+.6*vec2(vnoise(q2*.37+vec2(7.4,7.))-vnoise(q2*.37+7.),vnoise(q2*.37+vec2(7.,7.4))-vnoise(q2*.37+7.)); m.c=mix(m.c,w/uTint,k); m.n=mix(m.n,vec3(-d.x,0.,-d.y)*1.5*smoothstep(1800.,300.,far),k); m.h=mix(m.h,.3+.6*s,k); } } // a wood seen from outside: crowns with dark between them
    #endif
    #if defined(BANKS)&&defined(GROUND)
      { vec3 k=m.c*uTint; banks(k,m.n,m.h,P,N0,vT,far); if(uBanks.w>0.) snowed(k,m.n,P,N0); m.c=k/uTint; }
    #endif
    #ifdef GROUND
    if(1.-N.y>.12
    #ifdef BANKS
      &&length(P.xz)<230.
    #endif
    ){ Mat d=Mat(vec3(0.),vec3(0.),0.); lay(vec2(P.x*.8-P.z*.6,P.y*1.1)/9.,9.,normalize(vec3(.8,.2,-.6)),vec3(0,1,0),d,1.,1.,1.7); float k=smoothstep(.20,.42,1.-N.y+.12*(vnoise(P.xz*.21)-.5)); m.c=mix(m.c,d.c*.8*uSlope,k); m.n=mix(m.n,d.n,k); }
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
            if(w.y>.06){ vec4 t=textureGrad(tHill,vec3(tw*P.xz*sc,4.),tw*gx.xz*sc,tw*gy.xz*sc); vec2 e=(t.xy*2.-1.)*tw; cr+=t*w.y*ww; cn+=vec3(e.x,0.,e.y)*w.y*ww; }
            if(w.x>.06){ vec4 t=textureGrad(tHill,vec3(tw*P.zy*sc+.31,4.),tw*gx.zy*sc,tw*gy.zy*sc); vec2 e=(t.xy*2.-1.)*tw; cr+=t*w.x*ww; cn+=vec3(0.,e.y,e.x)*w.x*ww; }
            if(w.z>.06){ vec4 t=textureGrad(tHill,vec3(tw*P.xy*sc+.57,4.),tw*gx.xy*sc,tw*gy.xy*sc); vec2 e=(t.xy*2.-1.)*tw; cr+=t*w.z*ww; cn+=vec3(e.x,e.y,0.)*w.z*ww; } }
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
{ vec3 own=m.c*uTint; sward(own,P.xz,far,N.y); m.c=own/uTint; }
      grit(m,g,N,far,(.35+.65*bare)*(1.-.6*smoothstep(.0,.03,.05-slope)*smoothstep(uLand.x,uLand.y,length(g))));
      float fields=smoothstep(.0,.03,.05-slope)*smoothstep(uLand.x,uLand.y,length(g));
        #ifdef TOPS
          fields*=1.-uAloft.w; // from high above, the fields of aloft take their place
        #endif
      vec2 fc=floor(vec2(g.x*.91-g.y*.4,g.x*-.4-g.y*.91)/vec2(190.,120.)); float crop=hash(fc);
      m.c=mix(m.c,m.c*mix(vec3(1.10,.98,.76),vec3(.52,.66,.40),step(.55,crop)),fields*.75); }
  #else
    { float sc=1./uSize; vec3 S=sign(N); vec2 uz=vec2(P.x*S.y,-P.z), ux=vec2(-P.z*S.x,P.y), uy=vec2(P.x*S.z,P.y); float fadeN=smoothstep(120.,15.,far);
      #ifdef DEEP
        { vec3 V=A.y>.75?vec3(0,S.y,0):A.x>A.z?vec3(S.x,0,0):vec3(0,0,S.z); float square=max(max(A.x,A.z),A.y); if(square>.86) sink(A.y>.75?uz:A.x>A.z?ux:uy,uLayer,A.y>.75?vec3(S.y,0,0):A.x>A.z?vec3(0,0,-S.x):vec3(S.z,0,0),A.y>.75?vec3(0,0,-1):vec3(0,1,0),V,E,far,smoothstep(.86,.96,square)); }
      #endif
      float fr=uLayer<1.5||uLayer==4.||uLayer==7.?1.7:0.; if(A.y>FLAT) lay(uz*sc,uLayer,vec3(S.y,0,0),vec3(0,0,-1),m,1.,fadeN,fr); else { vec2 w=A.xz*A.xz; w=max(w-.12,0.); w/=w.x+w.y; if(w.x>.01) lay(ux*sc,uLayer,vec3(0,0,-S.x),vec3(0,1,0),m,w.x,fadeN,fr); if(w.y>.01) lay(uy*sc,uLayer,vec3(S.z,0,0),vec3(0,1,0),m,w.y,fadeN,fr); }
      if(uKind<.5&&far<16.&&uLayer<5.5) { vec2 q=A.y>.75?uz:A.x>A.z?ux:uy; vec3 U=A.y>.75?vec3(1,0,0):A.x>A.z?vec3(0,0,-S.x):vec3(S.z,0,0), W=A.y>.75?vec3(0,0,-1):vec3(0,1,0); Mat q1=Mat(vec3(0.),vec3(0.),0.); 
        #ifdef DEEP
          q+=slip*uSize; slip=vec2(0.);
        #endif
        lay(q*(uLayer<1.5?1.9:1.25),uLayer>3.5?7.:0.,U,W,q1,1.,1.,0.); float k=smoothstep(16.,4.,far)*(uLayer==1.?.25:1.); m.n+=q1.n*.5*k; m.c*=mix(1.,clamp(dot(q1.c,vec3(.3,.5,.2))/(uLayer>3.5?.44:.41),.55,1.5),.6*k); } // close up, a finer piece of the scan
      vec2 st=A.y>.5?P.xz:vec2(P.x+P.z,P.y*.35); float age=vnoise(st*.23)*.5+vnoise(st*.9)*.3+vnoise(st*3.7)*.2; m.c*=.86+.28*age; if(uLayer<.5||(uLayer>1.5&&uLayer<3.5)) m.c=mix(vec3(dot(m.c,vec3(.3,.5,.2)))*vec3(1.04,1.,.93),m.c,.62);
      #if !defined(LOCAL)&&!defined(WEATHER)&&!defined(CLEAN)&&!defined(PICTURE)
      if(uLayer<5.5&&uKind<.5&&uMetal<.5&&A.y<.6&&far<160.){ float open_=smoothstep(.30,.75,fall(vP,N0).a); if(open_>.01){ float along=A.x>A.z?P.z:P.x, lean=(vnoise(vec2(along*1.1,P.y*.5))-.5)*.5, run=vnoise(vec2((along+lean)*1.7,P.y*.13+3.))*.55+vnoise(vec2((along+lean*.5)*6.1,P.y*.30))*.45, soot=vnoise(vec2(along*.33+7.,P.y*.27))*.6+vnoise(vec2(along*1.3,P.y*1.1+2.))*.4; m.c*=1.-open_*(.34*smoothstep(.50,.80,run)+.20*smoothstep(.48,.78,soot)); m.c*=mix(vec3(1.),vec3(1.05,1.01,.92),open_*smoothstep(.50,.25,soot)*.7); } } // walls under the open sky: rain has run down them, and dust stays where it does not
      #endif
      #ifndef LOCAL
      #ifdef CRUMBS
        const float crumbs_=.7;
      #else
        float crumbs_=uLayer==7.?.8:0.;
      #endif
      if(crumbs_>0.&&uKind<.5&&N.y>.72) grit(m,vec2(P.x,-P.z),N,far,crumbs_*smoothstep(.25,.6,fall(vP,N0).a));
      #endif
    } // slow change of tone, so repeats do not show
  #endif
  #ifdef WOODS
    { float a=vR, b=fract(vR*7.31), f=vnoise(vL.xz*1.7+vR*40.)*.5+vnoise(vL.xy*2.9+vR*20.)*.3+vnoise(vL.zy*6.)*.2, up=smoothstep(-.4,.9,N0.y); m.c=mix(mix(vec3(.030,.060,.018),vec3(.082,.118,.030),a),mix(vec3(.062,.086,.026),vec3(.130,.134,.044),a),smoothstep(.55,.9,b)); if(b>.95) m.c=vec3(.170,.168,.125); m.c*=(.26+.80*up)*(.30+1.25*f)/uTint; m.n=vec3(f-.5,f-.4,vnoise(vL.zy*3.1+vR*9.)-.5)*2.2; m.h=.6; rough=.95; }
  #endif
  #ifdef HILL
    } if(hk>0.) hillside(m,P,N0,far,hl,hk,rough);
  #endif
  #if defined(BANDS) && !defined(GROUND)
    { float l=dot(m.c,vec3(.3,.5,.2))/uBands.z; vec3 k=mix(uTint*.85,banded(vP,N0,far),uBands.x); m.c=k*mix(1.,clamp(l,.45,1.6),.55);
      if(uBands.y>.01){ vec2 q=vec2(A.x>A.z?vP.z:vP.x,vP.y); float run=fbm3(q*vec2(.42,.022)+3.)*.65+fbm3(q*vec2(1.5,.05)+17.)*.35, open=smoothstep(.0,.35,fbm3(vP.xz*.045+vP.y*.02)-.28); m.c=mix(m.c,vec3(.150,.092,.072)*(.7+.6*l),uBands.y*.72*smoothstep(.50,.66,run)*open*(1.-.7*A.y)); m.c=mix(m.c,m.c*vec3(1.28,1.22,1.15)+.03,uBands.y*smoothstep(.45,.9,N0.y)); } } // rain leaves dark streaks on the walls; tops are bleached
  #endif
  #ifdef STRATA
    strata(vP,A,far,m,occ);
  #endif
  #ifdef CLEAN
    { vec3 even=textureLod(tColour,vec3(.5,.5,uLayer),12.).rgb; m.c=mix(even*(dot(m.c,vec3(.33))/dot(even,vec3(.33))*.25+.75),m.c,.2); m.h=mix(.85,m.h,.25); } // fresh plaster and paint, without the stains of the scan
  #endif
  vec3 c=m.c*uTint;
  #ifdef CROWN
    { vec3 q=vL*.62+vR*31.; float a=vnoise(q.xz+q.y*.7), b=vnoise(vec2(q.x+q.z*.6,q.y)*2.3+9.), d=vnoise(vec2(q.z-q.x*.5,q.y)*5.1+3.), px=length(fwidth(vL)), clump=a*.45+b*.35+mix(d,.5,smoothstep(.3,1.,px))*.2; float edge=dot(N0,normalize(E)); if(edge<.62*clump*(1.+uCrown.x)||(uCrown.x>0.&&clump<.34+.22*uCrown.x*step(ign(gl_FragCoord.xy+uSeed*5.588),.9))) discard; // the outline is made of leaves, not of a ball
      c*=mix(.38,1.55,smoothstep(.22,.78,clump))*mix(.55,1.12,smoothstep(-.7,.6,N0.y))*(.82+.36*fract(vR*17.3)); c=mix(c,c*vec3(1.12,.96,.72),.6*fract(vR*5.7)); m.n=(vec3(a,b,d)-.5)*1.5; m.h=.35+.65*clump; }
  #endif
  #ifdef FACADE
    { vec3 F=abs(N0); float px=length(fwidth(vL)), tone_=fract(vR*13.7); c*=mix(.80,1.14,tone_)*mix(vec3(1.),vec3(1.08,.96,.86),step(.62,fract(vR*7.9))); if(F.y<.5){ vec3 S=normalize(vec3(-N0.z,0.,N0.x)); float s=dot(vL,S), y=vL.y-1.7, bay=s/uFacade.y, fl=y/uFacade.x; vec2 id=floor(vec2(bay,fl)), u=vec2(fract(bay),fract(fl)); float w=smoothstep(.20-px*.3,.24+px*.3,u.x)*smoothstep(.80+px*.3,.76-px*.3,u.x)*smoothstep(.28-px*.3,.32+px*.3,u.y)*smoothstep(.86+px*.3,.82-px*.3,u.y); w=mix(w,.42*smoothstep(.12,.5,u.y)*smoothstep(1.,.7,u.y)+.10,smoothstep(1.4,3.2,px)); w=mix(w,.34,smoothstep(3.2,7.,px))*step(0.,y)*(1.-.75*smoothstep(.33,.40,abs(fract(s/14.7+vR*3.)-.5))); float r=hash(id+vR*91.), bal=step(.55,hash(vec2(id.x,floor(vR*77.))))*smoothstep(.34,.28,u.y)*step(1.,id.y); vec3 glass=mix(vec3(.045,.055,.065),vec3(.20,.24,.28),r*r); c=mix(c*(.93+.10*hash(id*1.7+3.)),glass,w*.9); c*=1.-.16*smoothstep(.05+px*.2,.0,min(u.y,1.-u.y))*smoothstep(3.,.8,px); c=mix(c,c*vec3(.82,.88,.94),bal*.7*smoothstep(3.,1.,px)); c*=.80+.20*smoothstep(-1.,6.,y); } else c=mix(c,vec3(.17,.165,.16),.75); }
  #endif
  #ifdef VISTA
    #ifdef GROUND
      if(uVista.z>.001){ float px=max(length(dFdx(vP.xz)),length(dFdy(vP.xz))); 
        #ifdef FARMS
          c=farms(c,vec2(vP.x,-vP.z),max(px,.001),vP.y,smoothstep(.90,.985,N0.y)); }
        #else
          c=orchards(c,vec2(vP.x,-vP.z),max(px,.001),vP.y); }
        #endif
    #elif defined(LOCAL)
      if(N0.y>.75&&uLayer>3.5&&uLayer<5.5) c*=mix(vec3(1.),mix(vec3(.78,.68,.58),vec3(1.12,1.07,1.0),smoothstep(.15,.85,fract(vR*7.13))),uVista.w); // some roofs are fresh lime, others old clay
    #endif
    #ifdef TOPS
      if(uAloft.w>.001&&(N0.y>.75||TOPS==4)){ float px=max(length(dFdx(vP.xz)),length(dFdy(vP.xz))); vec2 g=vec2(vP.x,-vP.z); c=mix(c,tops(c,g+floor(vR*61.),px,N0),uAloft.w*smoothstep(20.,70.,far));
        #if TOPS==2&&!defined(GROUND)
          if(uVista.z>.001) c=orchards(c,g,max(px,.001),vP.y);
        #endif
      }
    #endif
  #endif
  #ifdef WOOD
    { float h; vec2 t; float px=length(fwidth(vG.xyz)); 
      #ifdef COATED
        c=solidWood(vG,px,vec3(1.),0.,h,t); { float l=clamp(dot(c,vec3(.3,.5,.2))/.36,.25,1.8), worn_=smoothstep(.60,.86,vnoise(vG.xy*vec2(.7,5.)+vG.w*3.)*.6+vnoise(vG.xz*vec2(3.,31.)+7.)*.4)*smoothstep(30.,6.,far); c=mix(uTint*(.70+.14*vnoise(vP.xz*.35+vP.y*.21))*mix(1.,l,COATED),c*vec3(.95,.85,.76),.22*worn_); t*=.62; } // thin paint: the grain stands through it, and on edges and weather sides it is rubbed to the wood
      #else
        c=solidWood(vG,px,uTint,fall(vP,N0).a,h,t);
      #endif
      m.h=h; m.n=vec3(0.); vec3 dx=dFdx(vP), dy=dFdy(vP); float ax=dFdx(vG.x), ay=dFdy(vG.x); vec3 al=dx*ax+dy*ay; al=length(al)>1e-7?normalize(al):vec3(0.); m.n=(al*t.x+cross(N0,al)*t.y)*smoothstep(14.,2.,far);
      #ifdef AGED
        c=weathered(c,vG,px,vP,N0,uTint,fall(vP,N0).a,m.h); rough=mix(rough,.95,.5*uAged.x);
      #endif
    }
  #endif
  #ifdef BARK
    { float h, moss; c=barked(vT,uTint,N0,vP,far,h,moss); { float l=dot(m.c,vec3(.3,.5,.2))/.105; c*=mix(1.,clamp(l,.45,1.7),.45); } m.h=h; m.n=vec3(0.); rough=mix(.95,.99,moss); vec3 dx=dFdx(vP), dy=dFdy(vP), a=cross(dy,N0), b=cross(N0,dx); float det=dot(dx,a), H=h*uBark.y; vec3 g=(dFdx(H)*a+dFdy(H)*b)*sign(det)/max(abs(det),1e-9); float l=length(g); g*=min(1.,1.6/max(l,1e-4)); m.n=-g*smoothstep(22.,3.,far); }
  #endif
  #ifdef REED
    { float h, px=length(fwidth(vT)); c=reeds(vT,vP,N0,uTint,far,px,h); m.h=.25+.75*h; m.n=vec3(0.); rough=1.; vec3 dx=dFdx(vP), dy=dFdy(vP), a=cross(dy,N0), b=cross(N0,dx); float det=dot(dx,a), H=h*uReed.y; vec3 g=(dFdx(H)*a+dFdy(H)*b)*sign(det)/max(abs(det),1e-9); float l=length(g); g*=min(1.,1.1/max(l,1e-4)); m.n=-g*smoothstep(16.,3.,far); }
  #endif
  #ifdef CHIPS
    { vec2 q=vec2(A.x>A.z?vP.z:vP.x,vP.y); float low=exp(-max(q.y-.35,0.)*1.5), k=vnoise(q*vec2(2.1,1.7))*.45+vnoise(q*6.3+5.)*.33+vnoise(q*21.+9.)*.22, t=.80-.30*low*uChips.x-.05*uChips.x, off=smoothstep(t,t+.018,k)*step(A.y,.6), rim=smoothstep(t-.03,t,k)*(1.-off)*step(A.y,.6); c=mix(c,vec3(.33,.27,.20)*(.72+.5*vnoise(q*33.)),off); c*=1.-.22*rim; m.h=mix(m.h,.35,off); c*=1.-.30*low*smoothstep(.35,.7,vnoise(q*vec2(1.3,3.)+31.)); c*=.93+.10*vnoise(q*vec2(.8,5.)+3.); } // lime wash flakes off the clay, most of all where rain splashes
  #endif
  #ifdef SODS
    sods(vT,far,N0,m.c/max(uLime,vec3(.01)),c,m.n,m.h); rough=1.;
  #endif
  #if defined(BANDS) && !defined(GROUND)
    c=m.c; // the bands bring their own colour; the material's colour is only what the traced light bounces with
  #endif
  #ifdef STRATA
    c=m.c;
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
    c=mix(uLime,c,.55); { vec2 q=vec2(A.x>A.z?P.z:P.x,P.y); if(A.y<.6){ c*=1.-.16*smoothstep(.50,.72,fbm3(q*vec2(2.4,.13))); c=mix(c,vec3(.50,.40,.29),.22*smoothstep(.52,.70,fbm3(q*vec2(.9,.7)+31.))); if(far<26.){ float px=length(fwidth(q)); vec2 w=q+vec2(vnoise(q*2.2),vnoise(q*2.2+9.))*.6; c*=1.-.45*smoothstep(.010+px,.001,crack(w*.62,px))*smoothstep(.52,.62,fbm3(q*.5+4.))/(1.+px*50.); } } } // earth plaster: rain streaks, patches, a few cracks
  #endif
  #ifdef STONE
    { vec3 W=vL+(P-vL)*.13; vec2 q=A.y>.62?W.xz:A.x>A.z?vec2(W.z,W.y):vec2(W.x+W.z*.35,W.y); limestone(c,m.h,q,far);
      #ifdef COURSES
        float tone, j=joints(vP,N0,uStone.w,tone); c*=tone*(1.-.80*j); occ*=1.-.5*j;
      #endif
    }
  #endif
  #ifdef ASHLAR
    { // walls of squared blocks laid in lime mortar, ASHLAR metres high: each has its own tone and lies a hair out of true; the joints are fine, paler than their own shade (docs/places.md, "Gothic buildings")
      vec2 q=A.y>.55?vec2(vP.x,vP.z):A.x>A.z?vec2(vP.z,vP.y):vec2(vP.x,vP.y); float side=A.y>.55?0.:A.x>A.z?1.:2., y=q.y/ASHLAR+.13*sin(floor(q.y/ASHLAR/7.)*2.4), r=floor(y), k=hash(vec2(r,3.7+side)), w=ASHLAR*(1.45+.55*k), cut=q.x/w+k*7., n=floor(cut), x=cut-n; float at=.28*(hash(vec2(n,r+9.))-.5), at2=.28*(hash(vec2(n+1.,r+9.))-.5); if(x<at) { n-=1.; x+=1.; at2=at; at=.28*(hash(vec2(n,r+9.))-.5); } else if(x>1.+at2){ n+=1.; x-=1.; at=at2; at2=.28*(hash(vec2(n+1.,r+9.))-.5); }
      float dx=min(x-at,1.+at2-x)*w, dy=min(y-r,1.-(y-r))*ASHLAR, px=max(length(fwidth(q)),1e-4), rag=.0022*vnoise(q*31.), d=min(dx,dy)+rag, j=smoothstep(.0055+px*.7,.0025,d)/(1.+px*38.), rim=smoothstep(.030+px,.006,d)*smoothstep(14.,5.,far), h0=hash(vec2(n,r)+side*13.), h1=hash(vec2(n+5.3,r)), h2=hash(vec2(n,r+7.7)), near=smoothstep(60.,8.,far);
      c*=mix(1.,.86+.26*h0,.92); c*=1.+(h1-.5)*vec3(.05,.0,-.13); if(h2>.93) c*=vec3(.86,.85,.84); c=mix(c,vec3(dot(c,vec3(.3,.5,.2)))*vec3(1.12,1.02,.84)*1.02,j*.55); c*=1.-.34*j-.10*rim; occ*=1.-.30*j;
      vec3 U=side==1.?vec3(0,0,1):vec3(1,0,0), V=side==0.?vec3(0,0,1):vec3(0,1,0); m.n+=(U*(h1-.5)+V*(h2-.5))*.085*near; m.n+=(U*(x-at<1.+at2-x?-1.:1.)*step(dx,dy)+V*(y-r<.5?-1.:1.)*step(dy,dx))*rim*.16; }
  #endif
  #ifdef TRODDEN
    { // a paved or earthen floor out of doors: earth blown into the joints first and then over the stones, darker where water stood, paler where feet go
      vec2 q=vec2(vP.x,-vP.z); float big=fbm3(q*.21+5.), n=vnoise(q*1.7)*.55+vnoise(q*6.1)*.45, k=smoothstep(.0,.10,big*.60+n*.22+(1.-m.h)*.42-uOver.z); Mat b=Mat(vec3(0.),vec3(0.),0.); lay(q/uOver.y,uOver.x,vec3(1.,0.,0.),vec3(0.,0.,-1.),b,1.,smoothstep(90.,12.,far),0.);
      c*=.80+.38*vnoise(q*.45+9.); c=mix(c,c*vec3(.70,.66,.62),smoothstep(.55,.78,vnoise(q*.83+31.)*.7+n*.3)*.8); c=mix(c,b.c*uOverTint*(.86+.24*n),k); m.n=mix(m.n,b.n+(m.n)*.25,k); m.h=mix(m.h,b.h,k); }
  #endif
  #ifdef WEATHER
    { float up=vW.x, down=vW.y, wall=smoothstep(.75,.45,N0.y); vec2 q=vec2(A.x>A.z?vP.z:vP.x,vP.y); q.x+=vR*61.+(A.x>A.z?17.:0.); float big=fbm3(q*.31+3.), mid=vnoise(q*1.7), fine=vnoise(q*6.3+5.);
      #ifdef OVER
        { // a second skin: clay plaster fallen from the bricks, or left on them
          #define SKIN(v) (fbm3((v)*.47+31.)*.72+vnoise((v)*2.3)*.20+vnoise((v)*8.)*.08)
          float f=SKIN(q)-uOver.z+uOver.w*(.16*exp(-max(up,0.)/.45)+.10*exp(-max(down,0.)/.30)); f*=wall; float px=length(fwidth(q)), k=smoothstep(-.004-px*.1,.004+px*.1,f)*wall; vec3 U=A.x>A.z?vec3(0.,0.,-sign(N0.x)):vec3(sign(N0.z),0.,0.);
          if(k>0.){ Mat b=Mat(vec3(0.),vec3(0.),0.); vec2 w=A.x>A.z?vec2(-vP.z*sign(N0.x),vP.y):vec2(vP.x*sign(N0.z),vP.y); lay(w/uOver.y,uOver.x,U,vec3(0.,1.,0.),b,1.,smoothstep(120.,15.,far),0.); c=mix(c,b.c*uOverTint,k); m.n=mix(m.n,b.n,k); m.h=mix(m.h,b.h,k); }
          if(far<40.){ float e=.015, f0=SKIN(q), gx=(SKIN(q+vec2(e,0.))-f0)/e, gy=(SKIN(q+vec2(0.,e))-f0)/e, rim=exp(-f*f/.00022)*wall*smoothstep(40.,12.,far); vec2 g=vec2(gx,gy); g/=max(length(g),.05); m.n+=(U*(A.x>A.z?-sign(N0.x):sign(N0.z))*g.x+vec3(0.,1.,0.)*g.y)*rim*uOver.w*1.1; float low=uOver.w>0.?smoothstep(-.002,.004,f)*smoothstep(.040,.006,f):smoothstep(.002,-.004,f)*smoothstep(-.040,-.006,f); c*=1.-.36*low*wall; } }
      #endif
      c*=.80+.40*big; c=mix(c,c*vec3(1.09,.98,.86),smoothstep(.45,.75,mid*.6+big*.5)); c*=.94+.12*fine;
      float h=.22+.95*big*big*1.6+.22*mid, wet=smoothstep(h,h*.30,up)*wall*uWear.x, tide=exp(-(up-h)*(up-h)*156.)*wall*uWear.x; c*=mix(vec3(1.),vec3(.60,.57,.55),wet); c=mix(c,vec3(.56,.51,.43),.20*tide*fine);
      c=mix(c,vec3(.270,.195,.125)*(.8+.4*fine),.58*smoothstep(.34,.0,up+.30*mid*fine)*wall*uWear.x);
      float run=vnoise(vec2(q.x*2.3+1.1*vnoise(q*.6),q.y*.11))*.55+vnoise(vec2(q.x*7.7,q.y*.23))*.45, reach=.7+3.2*vnoise(vec2(q.x*.8+9.,1.)); c*=1.-.46*smoothstep(.47,.76,run)*smoothstep(reach,reach*.1,down)*wall*uWear.y;
      c*=1.+.16*smoothstep(.30,.0,down+.2*mid)*uWear.y; }
  #endif
  #ifdef STREAK
    { float s=vP.x*.83+vP.z*.71, y=vP.y, w=vnoise(vec2(s*.55,y*.10+3.))*.55+vnoise(vec2(s*1.9+1.6*vnoise(vec2(s*.7,y*.5)),y*.16))*.45, fine=vnoise(vec2(s*9.,y*.7)), face=smoothstep(.85,.45,N0.y); float black=smoothstep(.52,.70,w+.16*(fine-.5))*face, rust=smoothstep(.50,.72,vnoise(vec2(s*.8+40.,y*.22))*.7+fine*.3)*face*(1.-black), crust=smoothstep(.55,.75,vnoise(vP.xz*.9+vP.y*.8)*.6+vnoise(vP.xz*3.7+vP.y*3.1)*.4)*(1.-.5*face); // rain draws black and rust-brown bands down bare granite; pale lichen sits on the rest
      c=mix(c,c*vec3(1.16,.92,.66),rust*.8*STREAK); c*=1.-.62*black*STREAK*(.75+.5*fine); c=mix(c,vec3(dot(c,vec3(.3,.5,.2)))*vec3(1.12,1.13,1.04),crust*.5*STREAK); }
  #endif
  #ifdef PIECE
    #ifdef COPIES
    { vec4 f=texture(tOwnForm,vT); vec3 q=f.xyz*2.-1.; q=vec3(q.x*vTurn.x-q.z*vTurn.y,q.y,q.x*vTurn.y+q.z*vTurn.x); c=mix(c,texture(tOwn,vT).rgb,.55); occ=f.w; N=normalize(mix(N0,q,.94)+m.n*uBump*.5*smoothstep(12.,3.,far)); } // one of many: carved in its own axes, turned with its column
    #else
    { vec4 f=texture(tOwnForm,vT); c=texture(tOwn,vT).rgb; m.h=.55; occ=1.; N=mix(N0,f.xyz*2.-1.,.94);
      #ifdef GRAIN
        float near=smoothstep(14.,1.5,far)*GRAIN; c*=mix(1.,clamp(dot(m.c,vec3(.3,.5,.2))/uGrain,.55,1.5),near); N+=m.n*uBump*.45*near; rough=mix(rough,.16,1.-f.w); // the scanned grain of the stone, too fine for its own pictures; and water on it
      #endif
      N=normalize(N); } // carved in Blender, in the axes of the place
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
  float metal=uMetal;
  #ifdef PERSON
    float skin=0.; { vec4 who=texture(tPeople,vT); skin=smoothstep(.97,.74,who.a); float eye=smoothstep(.60,.45,who.a); rough=mix(mix(rough,.50,skin),.10,eye); vec3 f=texture(tPeopleForm,vT).xyz*2.-1., q=vec3(f.x,f.z,-f.y); q=vec3(q.x*vTurn.x-q.z*vTurn.y,q.y,q.x*vTurn.y+q.z*vTurn.x); if(!gl_FrontFacing) q=-q; q=normalize(mix(N0,q,smoothstep(-.1,.45,dot(q,N0)))); vec3 weave=m.n*uBump*smoothstep(9.,2.,far)*(1.-skin); N=normalize(normalize(q)+weave*.5); c=who.rgb*(.92+.16*vR); c=mix(vec3(dot(c,vec3(.3,.5,.2))),c,.78+.06*skin)*(1.+.10*skin); skin*=1.-eye; occ=1.; metal=smoothstep(.34,.22,who.a); skin*=1.-metal; rough=mix(rough,.33,metal); }
  #elif defined(PICTURE)
    { vec2 dx=dFdx(vT), dy=dFdy(vT); vec4 pic=textureGrad(tPic,vT,dx,dy), f=textureGrad(tPicForm,vT,dx,dy); vec3 px=dFdx(vP), py=dFdy(vP); float det=dx.x*dy.y-dx.y*dy.x; vec3 T=normalize((px*dy.y-py*dx.y)*sign(det)), B=-normalize((py*dx.x-px*dy.x)*sign(det));
      #ifdef CARVED
        N=normalize(N-(T*(f.x*2.-1.)+B*(f.y*2.-1.))*uBumpPic*1.35); float up=clamp((f.z-textureGrad(tPicForm,vT,dx*9.+vec2(.0035,0.),dy*9.+vec2(0.,.0035)).z)*4.5,-1.,1.); occ*=mix(1.,pic.a,.95); vec3 bare=c*(1.+.22*up); c=mix(bare,pigment(pic.rgb,bare,vec2(vP.x+vP.z,vP.y),up,.62)*(.55+.45*clamp(dot(c,vec3(.3,.5,.2))/.22,.5,1.5)),uPaint*smoothstep(.05,.16,distance(pic.rgb,vec3(.617,.565,.456))+.3*(max(pic.r,max(pic.g,pic.b))-min(pic.r,min(pic.g,pic.b))-.16))); rough=mix(rough,.72,uPaint);
      #else
        N=normalize(N-(T*(f.x*2.-1.)+B*(f.y*2.-1.))*uBumpPic*.7); c=pic.rgb*(.85+.3*m.h); 
        #ifdef DULL
        { vec3 k=vec3(.3,.5,.2); float q=(dot(pic.rgb,k)+.004)/(dot(textureGrad(tPic,vT,dx*24.,dy*24.).rgb,k)+.004); c*=clamp(q*q,.22,1.8); } // cut lines hold the dark, or on old bronze the light
        #else
        if(uMetal>0.) { c=mix(c,vec3(.72,.48,.22),.35); rough=mix(.28,.5,m.h); }
        #endif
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
    #if defined(SPRAY) && SPRAY==9
    { float k=fract(vR*7.31+floor(vT.x*.5)*.618), g=vnoise(vP.xz*.55+vP.y*.4); c=uTint*(.78+.44*k)*mix(vec3(.86,.98,.92),vec3(1.16,1.05,.72),g); c=mix(c,c*vec3(1.25,1.22,1.1)+.006,veins*.5); rough=.52; float veil=smoothstep(22.,110.,far); if(veil>0.) c*=mix(1.,.24+.74*smoothstep(.22,.78,vnoise(vP.xz*.62+vP.y*.71)*.62+vnoise(vec2(vP.x-vP.z,vP.y)*1.35)*.38),veil); } // each leaf its own tone; ribs are paler
    #elif defined(SPRAY) && SPRAY==3
    c=uTint*(.8+.4*hash(floor(vL.xz*9.)+vR));
    #else
    c=uTint*(.55+.8*hash(floor(vL.xz*5.)+vR))*mix(.42,1.12,clamp(vL.y*4.,0.,1.))*mix(vec3(1.),vec3(1.25,1.05,.7),vR*.5); { float veil=smoothstep(60.,220.,far); if(veil>0.) c*=mix(1.,.18+.60*smoothstep(.22,.78,vnoise(vP.xz*.34+vP.y*.41)*.6+vnoise(vec2(vP.x-vP.z,vP.y)*.83)*.4),veil); } // far crowns: dark hollows between lit tufts
    #endif
    #if !defined(SPRAY) || SPRAY!=9
    N=normalize(mix(N,vec3(0,1,0),.2));
    #endif
    #ifdef SPRAY
      c*=leafy;
      #if SPRAY==7&&defined(LOCAL)
        c*=mix(.85,1.75,smoothstep(2.5,8.,vL.y))*mix(vec3(1.),vec3(1.10,1.04,.80),smoothstep(5.,9.,vL.y)); // young leaves on top of the crown, old ones below
      #endif
    #endif
    #if !defined(SPRAY) || (SPRAY!=3&&SPRAY!=9)
      c=mix(vec3(dot(c,vec3(.3,.5,.2))),c,.74)*mix(vec3(1.06,1.,.80),vec3(.86,.96,.90),vnoise(vP.xz*.6+vP.y)); // living green is duller than paint, and no two sprays agree
    #endif
  #endif
  #ifdef WATER
    #if WATER==2
    { vec2 w=vP.xz; float a=smoothstep(900.,20.,far), b=smoothstep(9000.,500.,far); vec2 s=(vec2(vnoise(w*.9+3.),vnoise(w*.9+31.))-.5)*a*.16+(vec2(vnoise(w*.11+7.),vnoise(w*.11+17.))-.5)*b*.12+(vec2(vnoise(w*.013+5.),vnoise(w*.013+11.))-.5)*.05; N=normalize(vec3(s.x,1.,s.y)); c*=.8+.4*vnoise(w*.0021); rough=mix(.16,.34,smoothstep(100.,6000.,far));
      #ifdef MIRROR
        { float slow=vnoise(vec2(w.x*.011+w.y*.004,w.y*.031-w.x*.010))*.65+vnoise(w*.055)*.35, eddy=vnoise(w*.021+vnoise(w*.043)*2.4); { vec2 v=N.xz*mix(.10,.62,slow*slow); v*=E.y/(E.y+length(v)*2.6); N=normalize(vec3(v.x,1.,v.y)); } rough=mix(.22,.62,smoothstep(80.,700.,far)); c=mix(vec3(.150,.140,.085),c*(.80+.35*eddy),smoothstep(.0,.55,vT.y)); c=mix(c,vec3(.42,.44,.42),.55*smoothstep(.05,.0,vT.y)*smoothstep(.45,.7,vnoise(w*.31))); } // lanes of calm and of wind, a brown bed in the shallows, a pale line at the shore
      #endif
      #ifdef VISTA
        float lane=smoothstep(.35,.75,vnoise(vec2(w.x*.011+w.y*.004,w.y*.031-w.x*.010)+uTime*.006)*.65+vnoise(w*.055+uTime*.02)*.35), up=smoothstep(.12,.5,E.y); c=mix(c,mix(vec3(.010,.105,.135),vec3(.030,.235,.240),lane),uVista.y*mix(.55,.85,up)*smoothstep(70.,140.,far)); // lanes of wind on clear water
      #endif
    } // the open sea
    #else
    { vec2 w=vP.xz*2.; N=normalize(vec3(vnoise(w*2.+3.)-.5,18.,vnoise(w*2.+9.)-.5)); }
    #endif
  #endif
  #if defined(WASH)&&!defined(PERSON)&&!defined(LEAF)&&!defined(WATER)
${WASH_ROCK}
  #endif
  #ifdef SNOWED
    { float a=vnoise(vP.xz*1.7+vP.y)*.45+vnoise(vP.xz*6.1+3.)*.33+vnoise(vP.xz*23.+7.)*.22, up=N.y*.65+N0.y*.35, k=smoothstep(.30,.62,up+uSnow.x*.55-.55+.42*(a-.5)*smoothstep(-.05,.45,up));
    #ifdef GROUND
      k=max(k,.0)*mix(1.,smoothstep(.30,.52,a+uSnow.y),.9);
    #endif
    #ifdef PERSON
      k*=.34*smoothstep(.55,.95,up);
    #endif
    #ifdef LEAF
      k*=.55;
    #endif
      c=mix(c,vec3(.66,.70,.76)*(.93+.14*a),k); rough=mix(rough,.85,k); metal*=1.-k; } // fresh snow on whatever faces up (view.snow)
  #endif
  // dust on tops that face up, under the open sky
  float ndl=dot(N,uSun), sh=0.; 
  #if defined(SPRAY)&&SPRAY==9
    float through=max(-ndl,0.); ndl=max(ndl,0.); // a leaf lit from behind glows; from the front it is a plain, slightly glossy surface
  #elif defined(LEAF)
    float away=max(-ndl,0.); ndl=.28+.60*max(ndl,0.)+.06*away; // the side toward the sun is bright, the other lives from light that comes through (below)
  #endif
  if((ndl>0.
  #if defined(SPRAY)&&SPRAY==9
    ||true
  #endif
  )&&(dot(N0,uSun)>-.08
  #ifdef LEAF
    ||true
  #endif
  ))
  #ifdef PERSON
    sh=shadow(vP+uSun*.035,N0); // a round body under a low sun shades itself in dots without this
  #else
    sh=shadow(vP,N0);
  #endif
  #ifdef EDGE
  else if(ndl>0.&&worn>0.) sh=shadow(vP+over*.06,normalize(N0+over))*worn; // the round of an edge catches the sun that the face behind it does not see
  #ifdef SHELTER
    if(sh>0.) sh*=smoothstep(.02,.10,fall(vP,N0).a); // far under the rock no sun arrives, whatever the picture of the shadows says
  #endif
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
    #if (defined(HILL)&&!defined(RIM))||defined(WOODS)
      e=e*1.25+uSunCol*vec3(.052,.056,.036)*hl.w*hw; // the sunlit side of the gorge lights the shaded one
    #endif
  #endif
  vec3 dif=c*(1.-metal), f0=mix(vec3(.04),c,metal), H=normalize(E+uSun); float nh=max(dot(N,H),0.), nv=max(dot(N,E),.02), al=rough*rough, a2=al*al, D=a2/(3.14159*pow(nh*nh*(a2-1.)+1.,2.)), vis=.25/mix(max(ndl,.05)*nv*2.,max(ndl,.05)+nv,al)*2.; vec3 fr=f0+(1.-f0)*pow(1.-clamp(dot(H,E),0.,1.),5.);
  
  #ifdef MIRROR
    fr*=.35;
  #endif
  #ifdef STAINS
  vec3 sunny=sh>0.?uSunCol*stains(vP):uSunCol;
  #define uSunHere sunny
  #else
  #define uSunHere uSunCol
  #endif
  vec3 col=uSunHere*max(ndl,0.)*sh*(dif+min(fr*D*vis*3.14159*.25,vec3(6.)));
  #ifdef PERSON
    col+=uSunHere*sh*dif*skin*(clamp((ndl+vec3(.22,.12,.08))/vec3(1.22,1.12,1.08),0.,1.)-max(ndl,0.)); col+=dif*e*skin*vec3(.07,.02,.01); // light goes a little way into skin and comes out red
  #endif
  col+=dif*e*occ; vec3 R=reflect(-E,N), up_=skyBase(normalize(vec3(R.x,abs(R.y)*.9+.05,R.z)));
  #ifdef WATER
    if(uSky.x>.5){ vec4 k=cloudAt(normalize(vec3(R.x,abs(R.y)*.9+.05,R.z)),2.); up_=mix(up_,k.rgb,k.a); }
  #endif
  vec3 rs=mix(up_,e*1.1,clamp(1.-F.a*1.2+rough*.55,0.,1.)); if(R.y<0.) rs=mix(rs,e*.6,clamp(-R.y*3.,0.,1.)); if(metal>.5){ float g=vnoise(vec2(atan(R.z,R.x)*2.6+vP.x*.11,R.y*3.4+vP.z*.09)), k=smoothstep(.2,.95,g*.75+.35*R.y); vec3 room=e*(.12+3.4*k*k);
  #ifdef DULL
  { float q=smoothstep(-.45,.95,R.y+.5*(vnoise(vec2(atan(R.z,R.x)*1.6,R.y*2.))-.5)); room=mix(room,e*(.20+3.4*q*q*q),smoothstep(.2,.5,rough)); } // a large cast figure is dull: it mirrors the room softly, not as patches
  #endif
   rs=mix(rs,room,clamp(1.-F.a*1.6,0.,1.)); if(R.y<0.) rs*=mix(vec3(1.),vec3(.75,.55,.38),clamp(-R.y*2.,0.,1.)); } 
  #ifdef MIRROR
    { vec3 L=normalize(vec3(R.x,abs(R.y)*.75+.20,R.z)); rs=skyBase(L)*vec3(.70,.84,1.); float t=R.y/max(length(R.xz),1e-3), az=atan(R.z,R.x), top=vT.x*(.82+.36*vnoise(vec2(az*46.,vT.x*3.))+.18*(vnoise(vec2(az*170.,1.))-.5)), k=smoothstep(top*1.12+.004,top*.72,t)*step(.0005,vT.x); vec3 bankc=uMirror*mix(.55,1.35,vnoise(vec2(az*70.,t*30.)))*(e*1.1+uSunCol*.16); rs=mix(rs,bankc,k*.92); }
  #endif
  #ifdef CLOTH
    col+=dif*uSunCol*CLOTH*(max(-ndl,0.)+.35); // the sun on the other side of a woven sheet shines through, and scatters in the space behind it
  #endif
  #ifdef MATTE
    float edge_=.08; // a crown made of small sprays: its rounded normals must not shine at the rim
  #else
    float edge_=1.;
  #endif
  vec3 fe=f0+(max(vec3(1.-rough),f0)-f0)*pow(max(1.-nv,0.),5.)*edge_; col+=rs*fe*occ*(1.-.55*rough)*(1.+metal*.9);
  #if defined(SPRAY)&&SPRAY==9
    { vec3 t=pow(c,vec3(.72))*uLeafGlow*(1.-.45*veins); col+=t*uSunCol*sh*(through*.85+.10); col+=t*mix(e,vec3(dot(e,vec3(.33))),.75)*.55; col.b=min(col.b,col.g*.55); } // sun and sky that come through the blade
  #elif defined(LEAF)
    { vec3 t=pow(c,vec3(.74)); float back=max(dot(-E,uSun),0.); col+=t*uSunCol*sh*(.30*away+.42*back*back*back); col+=t*e*.16; } // sun behind a crown makes its leaves glow
  #endif
  if(uGlow<0.) col+=uTint*-uGlow*uLamp*(.75+.5*pow(max(dot(N,E),0.),2.)); // a glow without flecks: a lantern of paper or silk, a small flame (a value below nought)
  else if(uGlow>0.){ float g=vnoise(vP.xz*38.)*.6+vnoise(vP.xz*90.)*.4; col=mix(vec3(.05,.035,.03),mix(vec3(1.,.10,.008),uTint,smoothstep(.62,.85,g))*uGlow*uLamp,smoothstep(.40,.62,g)); }
  #ifdef WALL
    if(!gl_FrontFacing) col=c*uDim; // seen only through hairline gaps between faces
  #endif
  #ifdef STAINED
    { float id=floor((vT.x+2.)/4.), in_=dot(vN,E); vec4 w=window(vec2((vT.x-id*4.)/.98,vT.y),id,STAINED); // vN looks out of the building
      if(in_<0.){ vec3 L=skyBase(normalize(vec3(-E.x,abs(E.y)*.6+.12,-E.z)))*.75+uSunCol*(max(dot(vN,uSun),0.)*.55+.9*pow(max(dot(-E,uSun),0.),8.)); col=mix(w.rgb*L*uStainLit,vec3(.004)+e*.02,w.a); } // from inside: day behind it
      else { float t=.55+.9*vnoise(vP.xy*2.3+vP.z*2.); col=(w.rgb*.05+.018)*(e*.8+uSunCol*sh*max(ndl,0.)*.35); col=mix(col,vec3(.05)*(e+uSunCol*sh*max(ndl,0.)*.5),w.a*.8); col+=skyBase(normalize(vec3(R.x,abs(R.y)*.8+.1,R.z)))*(.03+.22*pow(1.-nv,4.))*t; } } // from outside: dark, with a sheen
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
precision highp float; in vec3 vD; out vec4 oC; uniform vec3 uCloud, uDusk; uniform float uNight; ${SKY}${NOISE}${CLOUDS}
float fbm(vec2 p){ float a=0.,w=.5; for(int i=0;i<6;i++){ a+=w*vnoise(p); p=mat2(1.62,1.18,-1.18,1.62)*p; w*=.5; } return a; }
void main(){ vec3 d=normalize(vD); vec3 c=skyBase(d); float s=max(dot(d,uSun),0.); if(uNight<.5) c+=vec3(1.,.8,.5)*pow(s,350.)*2.5+uSunCol*smoothstep(.99994,.99998,s)*30.;
  else { // view.night: the lamp in the sky is the full moon, with its grey seas and a pale ring in the thin air, and behind it the stars, fewer near the moon and near the horizon
    vec3 a=normalize(cross(uSun,vec3(0.,1.,0.))), b=cross(a,uSun); vec2 m=vec2(dot(d,a),dot(d,b))/.0062; float r=length(m), disc=s>0.?smoothstep(1.,.93,r):0., seas=smoothstep(.42,.62,vnoise(m*1.7+3.)*.65+vnoise(m*4.+9.)*.35);
    c+=vec3(.50,.58,.72)*(.10*exp(-r*.16)+.035*exp(-r*.030))*step(0.,s); vec3 g=abs(d); vec2 q; float f=0.; if(g.x>g.y&&g.x>g.z){ q=d.yz/g.x; f=d.x>0.?1.:2.; } else if(g.y>g.z){ q=d.xz/g.y; f=3.; } else { q=d.xy/g.z; f=d.z>0.?4.:5.; }
    for(int i=0;i<2;i++){ float n=i==0?70.:150.; vec2 w=q*n, id=floor(w); float h=hash(id+f*37.+float(i)*91.); if(h>.80){ vec2 at=.2+.6*vec2(hash(id+3.1+f),hash(id+7.7+f)); float k=length(fract(w)-at), size=i==0?.085:.11, mag=pow((h-.80)*5.,3.); c+=mix(vec3(.75,.85,1.),vec3(1.,.86,.68),hash(id+5.))*smoothstep(size,0.,k)*(.10+1.1*mag)*(i==0?1.:.4)*smoothstep(.02,.25,d.y)*(1.-.85*exp(-r*.02)); } }
    c=mix(c,vec3(2.6,2.55,2.35)*(1.-.34*seas)*(.82+.18*sqrt(max(0.,1.-r*r))),disc); }
  if(uSky.x>.5){ float high=smoothstep(.16,.55,d.y); vec3 e=d; float torn=0.; // overhead a cloud is large in view: its rim is frayed and thin there, or it looks cut out
    if(high>0.){ vec2 h=d.xz/(d.y+.30); float n=fbm(h*16.), m=fbm(h*16.+31.); torn=fbm(h*24.+7.); e=normalize(d+vec3(n-.5,0.,m-.5)*.13*high); }
    vec4 k=cloudAt(e,high*1.6); if(high>0.){ vec4 wide=cloudAt(e,5.); float t=smoothstep(.30,.68,torn), rim=k.a-wide.a; k.rgb=mix(wide.rgb,k.rgb,smoothstep(.0,.25,k.a)); k.a=clamp(k.a+high*(rim>0.?-rim*1.5*t:-rim*.75*t),0.,1.); } /* near the rim: holes inside, wisps outside; thin veils stay */ k.rgb*=uDusk; c=mix(c,k.rgb,k.a); } // worked out beforehand (sky.mjs)
  else if(d.y>.004){ vec2 p=d.xz/(d.y+.05); vec2 h=d.xz/(d.y+.16);
    float veil=fbm(h*vec2(.9,1.6)+fbm(h*2.1+4.)*1.2); veil=smoothstep(.52,.95,veil)*.32*smoothstep(.02,.3,d.y); c=mix(c,mix(vec3(1.02,1.,.97)*uDusk,uCloud*(1.+3.*pow(s,20.)),uNight),veil); // high thin cloud
    vec2 q=p*.62+vec2(5.2,1.3), w=vec2(fbm(q*1.7),fbm(q*1.7+7.)); float a=fbm(q+w*.9), cover=smoothstep(.56,.74,a+.10*(fbm(q*5.)-.5)); // small fair-weather clouds, lit from the side of the sun
    if(cover>0.){ vec2 L=normalize(uSun.xz)*.16; float b=fbm(q+L+w*.9), lit=clamp(.5+(a-b)*3.2,0.,1.), thick=smoothstep(.58,.86,a); vec3 k=mix(uCloud,mix(vec3(1.42,1.32,1.18)*uDusk,uCloud*2.2,uNight),lit)*(1.-.22*thick)+uSunCol*pow(s,24.)*.25*(1.-thick); c=mix(c,mix(k,uHorizon,.45*exp(-d.y*9.)),cover*.86*smoothstep(.01,.09,d.y)); } }
  oC=vec4(c,1.); }`;

const QUAD = 'out vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.); }';
const FINISH = `
precision highp float; in vec2 u; out vec4 oC; uniform sampler2D tIn, tBloom, tDepth, tFlag, tFire, tFolk; uniform vec2 uPx; uniform float uExp, uInk, uSeed; uniform vec2 uNF; uniform vec4 uMood;
${NOISE}
float lin(vec2 p){ float z=texture(tDepth,p).r*2.-1.; return 2.*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x)); }
vec3 agx(vec3 v){ const mat3 A=mat3(.842479062253094,.0423282422610123,.0423756549057051,.0784335999999992,.878468636469772,.0784336,.0792237451477643,.0791661274605434,.879142973793104); v=A*v; v=clamp((log2(max(v,1e-10))+12.47393)/(4.026069+12.47393),0.,1.); vec3 x2=v*v,x4=x2*x2; v=15.5*x4*x2-40.14*x4*v+31.96*x4-6.868*x2*v+.4298*x2+.1191*v-.00232;
  float l=dot(v,vec3(.2126,.7152,.0722)); v=pow(max(v,0.),vec3(uMood.y)); v=l+uMood.z*(v-l); const mat3 B=mat3(1.19687900512017,-.0528968517574562,-.0529716355144438,-.0980208811401368,1.15190312990417,-.0980434501171241,-.0990297440797205,-.0989611768448433,1.15107367264116); return clamp(B*v,0.,1.); }
void main(){ vec3 c=texture(tIn,u).rgb; vec3 b=(texture(tIn,u+vec2(uPx.x,0.)).rgb+texture(tIn,u-vec2(uPx.x,0.)).rgb+texture(tIn,u+vec2(0.,uPx.y)).rgb+texture(tIn,u-vec2(0.,uPx.y)).rgb)*.25; vec3 sharp=c+clamp((c-b)*.35,-c*.25,c*.35+.02); vec3 wide=texture(tBloom,u).rgb; { const vec3 Y=vec3(.3,.5,.2); float k=(dot(c,Y)+.02)/(dot(wide,Y)+.02); sharp*=clamp(pow(k,.17),.84,1.20); } /* what stands out from its surroundings stands out a little more: shapes read clearly without a harder picture */ c=mix(max(sharp,0.),wide,.055); { vec4 k=texture(tFolk,u); c=c*(1.-clamp(k.a,0.,1.))+k.rgb; } vec4 over=texture(tFire,u); c=c*(1.-clamp(over.a,0.,1.))+over.rgb; vec2 q=u-.5; c*=1.-.28*dot(q,q)*1.6; c=agx(c*uExp); { float l=dot(c,vec3(.2126,.7152,.0722)); c*=mix(vec3(1.),mix(vec3(.84,.96,1.18),vec3(1.04,1.,.92),smoothstep(.04,.55,l)),uMood.x); }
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
uniform float uDusty; vec3 beams(vec3 p){ float L=min(length(p),34.); vec3 a=uCam[3].xyz, d=normalize((uCam*vec4(p,0.)).xyz); float s=0., j=fract(52.9829189*fract(dot(gl_FragCoord.xy+uSeed*3.17,vec2(.06711056,.00583715))));
  for(int i=0;i<BEAMS;i++){ vec3 w=a+d*L*(float(i)+j)/float(BEAMS), q=(w-uBox0)/uBox1; if(any(lessThan(q,vec3(0.)))||any(greaterThan(q,vec3(1.)))) continue; float open=textureLod(tLight,((q*(uGrid-1.)+.5)/uGrid).xzy,0.).a; if(open>.6) continue; vec4 k=uFar*vec4(w,1.); if(any(greaterThan(abs(k.xyz),vec3(1.)))) continue; /* no picture of the shadows there */ s+=textureLod(tFar,k.xyz*.5+.5,0.)*(1.-smoothstep(.12,.6,open)); }
  return uSunCol*s/float(BEAMS)*L*.0016*uDusty*(1.+4.*pow(max(dot(d,uSun),0.),5.)); }
${SANE}
${VEIL}
void main(){ vec3 c=sane(texture(tIn,u).rgb,vec3(.02)); vec3 p=at(u); if(uVeil.x+uVeil.z>.001) c=veil(c,p); vec3 dust=sane(beams(p),vec3(0.)); if(-p.z>140.){ oC=vec4(c+dust,1.); return; }
  vec3 pr=at(u+vec2(uPx.x,0.)), pl=at(u-vec2(uPx.x,0.)), pu=at(u+vec2(0.,uPx.y)), pd=at(u-vec2(0.,uPx.y)), a=pr-p, a2=p-pl, b=pu-p, b2=p-pd; vec3 n=normalize(cross(abs(a.z)<abs(a2.z)?a:a2,abs(b.z)<abs(b2.z)?b:b2)); float o=0., w=0., g0=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))), t0=fract(g0+uSeed*.618034)*6.283, k0=fract(g0*7.+uSeed*.754878); // each picture turns the ring and moves it out or in, so that a hand before a chest leaves no weave of dots
  float near_=.5/(-p.z*uTan.y), s1=min(.55*near_,.10), s2=min(2.6*near_,.30); // two rings by turns: a hand's breadth round a foot or a pot, and the room-wide shade under eaves, tables and trees
  for(int i=0;i<TAPS;i++){ bool far_=(i&1)==1; float r=far_?2.6:.55, k=(float(i)+k0)/float(TAPS), t=t0+float(i)*2.39996; if(far_) k*=k; vec3 v=at(u+vec2(cos(t)*uTan.y/uTan.x,sin(t))*(far_?s2:s1)*max(k,.06))-p; float d=length(v), h=max(dot(v,n)/max(d,1e-4)-.09,0.)*smoothstep(r*1.6,r*.3,d); if(far_) w+=h; else o+=h; }
  o=(1.-clamp(o/float(TAPS)*3.4,0.,.78))*(1.-clamp(w/float(TAPS)*2.3,0.,.50)); o=mix(o,1.,smoothstep(70.,138.,-p.z));
  // worn edges catch a little light, grooves hold dust: how the surface bends from one point of the picture to the next
  float q=uTan.y*-p.z*2.*uPx.y, step_=max(q,1e-4), bend=0.; vec2 e=uPx*clamp(.012/step_,1.,5.); { vec3 v0=at(u+vec2(e.x,0.))-p, v1=at(u-vec2(e.x,0.))-p, v2=at(u+vec2(0.,e.y))-p, v3=at(u-vec2(0.,e.y))-p; float R=.10+step_*6.; if(max(max(abs(v0.z),abs(v1.z)),max(abs(v2.z),abs(v3.z)))<R) bend=(dot(v0+v1,n)+dot(v2+v3,n))/(length(v0)+length(v1)+length(v2)+length(v3)+1e-4); }
  float fine=smoothstep(26.,5.,-p.z), groove=clamp(bend*1.3,0.,.24)*fine, ridge=clamp(-bend*1.3-.02,0.,.20)*fine;
  float l=dot(c,vec3(.3,.5,.2)); vec3 tint=mix(vec3(o),pow(vec3(o),vec3(.90,1.,1.10)),.6); // shade that light has bounced into is a little warmer
  oC=vec4(c*mix(tint,vec3(1.),smoothstep(.7,2.4,l)*.7)*(1.-groove)*(1.+ridge)+dust,1.); oC.rgb=sane(oC.rgb,c); }`;
// Flames: upright pictures that turn to the visitor, drawn over the finished view so that they can move while all else rests.
// Trees made without bark of their own (plants.mjs: a smooth grey stem) get it here, while they load: metres round and along every limb, and the brown of wood. Palms get the scars of cut fronds.
const RIND = { bark: [[.262, .207, .152], [.035, .010, .10, 0]], palm: [[.285, .215, .145], [.13, .022, 0, 0]] };
function rind(m, was) {
  const g = m.geometry; if (was.extras.surface === 'bark' /* a place with a picture of bark */ || !m.isInstancedMesh || g.attributes.uv || !g.index) return null;
  const palm = /\|palm\b/.test(m.name), t = new THREE.Matrix4(), s = new THREE.Vector3(); m.getMatrixAt(0, t); s.setFromMatrixScale(t);
  const P = g.attributes.position, N = g.attributes.normal, I = Array.from(g.index.array), n = P.count; g.computeBoundingBox(); const B = g.boundingBox, low = B.min.y + .25 * (B.max.y - B.min.y); // packed shapes are measured in their own units: s makes metres of them
  let cx = 0, cz = 0, r = 0, k = 0; for (let i = 0; i < n; i++) if (P.getY(i) < low) { cx += P.getX(i); cz += P.getZ(i); k++; } cx /= k || 1; cz /= k || 1; for (let i = 0; i < n; i++) if (P.getY(i) < low) r += Math.hypot(P.getX(i) - cx, P.getZ(i) - cz) * s.x; r = Math.min(.45, Math.max(.03, r / (k || 1)));
  const fine = palm ? 1 : Math.min(3, Math.max(1, .2 / r)), C = 6.2832 * r * fine, at = [], uv = []; for (let i = 0; i < n; i++) { at.push(i); uv.push([(Math.atan2(N.getZ(i), N.getX(i)) / 6.2832 + .5) * C, (P.getY(i) - B.min.y + (palm ? 0 : .6 * Math.hypot(P.getX(i) - cx, P.getZ(i) - cz))) * s.y * fine]); }
  for (let i = 0; i < I.length; i += 3) { const u = [0, 1, 2].map(j => uv[I[i + j]][0]), top = Math.max(...u); if (top - Math.min(...u) > C * .5) for (let j = 0; j < 3; j++) if (u[j] < top - C * .5) { uv.push([u[j] + C, uv[I[i + j]][1]]); at.push(at[I[i + j]]); I[i + j] = uv.length - 1; } } // the seam, where the round closes
  const more = (a, T) => { const o = new T(at.length * 3); at.forEach((i, j) => { o[j * 3] = a.getX(i); o[j * 3 + 1] = a.getY(i); o[j * 3 + 2] = a.getZ(i); }); return new THREE.BufferAttribute(o, 3); };
  g.setAttribute('position', more(P, Float32Array)); g.setAttribute('normal', more(N, Float32Array)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(uv.flat()), 2)); g.setIndex(I); g.boundingBox = null;
  const [c, bark] = RIND[palm ? 'palm' : 'bark']; return { name: palm ? 'palm rind' : 'rind', pbrMetallicRoughness: { baseColorFactor: [...c, 1], roughnessFactor: .95, metallicFactor: 0 }, extras: { surface: was.extras.surface, bark, ...(palm ? { scars: 1 } : {}) } };
}
const FIREV = 'uniform vec3 uEye; out vec2 q; flat out float r; out float z; void main(){ vec3 b=instanceMatrix[3].xyz; float k=length(instanceMatrix[0].xyz); vec3 t=uEye-b; t=normalize(vec3(t.z,0.,-t.x)); q=vec2(position.x*2.,position.y); r=fract(b.x*.37+b.z*.71); vec4 p=viewMatrix*vec4(b+vec3(0.,1.0+(1.-k)*.42+position.y*1.05*k,0.)+t*position.x*.95*k,1.); z=-p.z; gl_Position=projectionMatrix*p; }';
// Smoke over fires and out of roofs: `smoke` in the walking map, a list of [x, y, z, height, how thick]. One upright card each; the wind bends it.
const SMOKEV = 'in vec4 seat; in vec2 much; uniform vec3 uEye; uniform float uTime; out vec2 q; out float z; flat out vec3 id; flat out float lit; void main(){ lit=much.y; vec3 b=seat.xyz; vec3 t=uEye-b; float d=length(t.xz); t=normalize(vec3(t.z,0.,-t.x)); float v=position.y, w=seat.w*(.05+.22*v); q=vec2(position.x*2.,v); id=vec3(fract(b.x*.37+b.z*.71),much.x*smoothstep(1.2,3.4,d),seat.w); vec3 P=b+vec3(0.,v*seat.w,0.)+vec3(.55,0.,-.32)*seat.w*v*v*(.85+.15*sin(uTime*.13+b.x))+t*position.x*2.*w; vec4 p=viewMatrix*vec4(P,1.); z=-p.z; gl_Position=projectionMatrix*p; }';
const SMOKEF = `
precision highp float; in vec2 q; in float z; flat in vec3 id; flat in float lit; out vec4 oC; uniform sampler2D tDepth; uniform vec2 uPx, uNF; uniform float uTime; uniform vec3 uSun, uSunCol, uHorizon, uZenith; uniform vec3 uEye;
${NOISE}
void main(){ float s=id.x*61., H=id.z, up=uTime*.62; vec2 p=vec2(q.x*H*(.05+.22*q.y),q.y*H-up); if(lit>0.) p=vec2(p.x,q.y*H-up*4.)*.15; /* a great fire rolls in great billows */ mat2 T=mat2(.80,.60,-.60,.80); // each finer cloud is turned against the one before, so that no layers show
  vec2 p1=T*p*.95+s, p2=T*p1*2.1+vec2(3.1,-up*.35), p3=T*p2*2.05+vec2(7.7,-up*.5), p4=T*p3*2.1+1.3; p1+=(vnoise(p2*.7)-.5)*.9; float n=vnoise(p1)*.46+vnoise(p2)*.28+vnoise(p3)*.17+vnoise(p4)*.09;
  float bend=(vnoise(vec2(s,q.y*H*(lit>0.?.06:.35)-up*.45))-.5)*1.1*q.y, e=abs(q.x-bend), a=smoothstep(.95,.0,e+.35*(n-.5))*smoothstep(.22,.80,n+.16*(1.-e))*smoothstep(0.,.05,q.y)*pow(1.-q.y,1.25)*id.y;
  float D=texture(tDepth,gl_FragCoord.xy*uPx).r, far=uNF.x*uNF.y/(uNF.y-D*(uNF.y-uNF.x)); a*=smoothstep(0.,.8,far-z); if(a<.003) discard;
  vec3 c=mix(uHorizon,uZenith,.35)*.62+uSunCol*(.10+.07*n); if(lit>0.){ c=c*vec3(.42,.36,.33)*(.55+.9*n)+vec3(1.,.30,.06)*lit*(.03+1.1*n*n*n)*pow(1.-q.y,3.6); a=1.-pow(1.-a,3.6); } /* the thick brown smoke of a great fire, lit from below */ a+=(hash(gl_FragCoord.xy+fract(uTime)*61.)-.5)*.012*smoothstep(0.,.05,a); oC=vec4(c*a,a); }`;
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
// Flakes of snow, or petals that turn as they fall.
const DRIFTV = `uniform float uTime; uniform vec3 uMid, uHalf3; uniform vec4 uSort; out float shade; out float z; out vec2 at; out float who; void main(){ float i=float(gl_InstanceID); vec4 h=fract(sin(vec4(i*12.9898,i*78.233,i*37.719,i*93.989))*43758.5453); who=h.w; float v=uSort.y*(.7+.6*h.w), t=uTime; vec3 p=h.xyz*2.*uHalf3; p.y-=v*t; p.x+=uSort.w*t+.35*sin(t*(.6+h.x)+h.y*20.); p.z+=.6*uSort.w*t+.35*cos(t*(.5+h.z)+h.x*20.);
  p=mod(p-uMid+uHalf3,2.*uHalf3)-uHalf3+uMid; float s=uSort.z*(.6+.8*h.z); vec4 q=viewMatrix*vec4(p,1.); at=position.xy; shade=1.; if(uSort.x>.5){ float a=t*(1.1+1.7*h.x)+h.y*30., b=t*(.7+1.3*h.z)+h.z*30.; vec2 e=vec2(position.x*cos(a),position.y*(.35+.65*abs(cos(b)))); float w=h.w*6.283+.6*sin(b); e=mat2(cos(w),sin(w),-sin(w),cos(w))*e; q.xy+=e*s; shade=.72+.28*abs(cos(a)); } else q.xy+=position.xy*s; z=-q.z; gl_Position=projectionMatrix*q; }`;
const DRIFTF = 'precision highp float; in float shade; in float z; in vec2 at; in float who; out vec4 oC; uniform sampler2D tDepth; uniform vec2 uPx, uNF; uniform float uExp; uniform vec4 uMood, uSort; uniform vec3 uTone; ' + FINISH.slice(FINISH.indexOf('vec3 agx('), FINISH.indexOf('void main()')) + ' void main(){ float d=texture(tDepth,gl_FragCoord.xy*uPx).r*2.-1.; if(z<.35||2.*uNF.x*uNF.y/(uNF.y+uNF.x-d*(uNF.y-uNF.x))<z) discard; vec2 q=at; float a; if(uSort.x>.5){ q.x*=1.45+.5*q.y; a=smoothstep(1.,.82,length(q))*smoothstep(-.02,.10,length(vec2(q.x*1.3,q.y-1.02))-.16); } else a=smoothstep(1.,.1,length(q))*.85; a*=smoothstep(.35,1.2,z)*(1.-smoothstep(14.,30.,z)); vec3 c=uTone; if(uSort.x>.5) c=mix(c,vec3(1.05,.92,.80),step(.72,who))*(.86+.14*q.y); oC=vec4(agx(c*shade*uExp)*a,a); }';
const DOWN = 'precision highp float; in vec2 u; out vec4 oC; uniform sampler2D tIn; uniform vec2 uPx; void main(){ vec3 c=vec3(0.); for(int x=0;x<4;x++) for(int y=0;y<4;y++) c+=clamp(texture(tIn,u+(vec2(x,y)-1.5)*uPx).rgb,vec3(0.),vec3(14.)); oC=vec4(c/16.,1.); }';
const UP = 'precision highp float; in vec2 u; out vec4 oC; uniform sampler2D tIn, tLow; uniform vec2 uPx; void main(){ vec3 c=vec3(0.); for(int x=-1;x<2;x++) for(int y=-1;y<2;y++) c+=texture(tLow,u+vec2(x,y)*uPx).rgb*float((2-abs(x))*(2-abs(y)))/16.; oC=vec4(mix(texture(tIn,u).rgb,c,.62),1.); }';
const COPY = 'precision highp float; in vec2 u; out vec4 oC; uniform sampler2D tIn; uniform float uAlpha; ' + SANE + ' void main(){ vec3 c=texture(tIn,u).rgb, n=vec3(-1.); if(sane(c,n).x<0.){ vec2 p=1./vec2(textureSize(tIn,0)); c=vec3(0.); float k=0.; for(int y=-2;y<3;y++) for(int x=-2;x<3;x++){ vec3 q=sane(texture(tIn,u+vec2(x,y)*p).rgb,n); if(q.x>=0.){ c+=q; k+=1.; } } c/=max(k,1.); } oC=vec4(sane(c,vec3(0.)),uAlpha); }';

// While the view glides (the flight at the start), one picture alone sparkles: leaves, thatch and joints are finer than its points. So each picture is laid over the last ones,
// moved to where the same spot stands now (its depth tells). Old light that no longer fits what is around a point is pulled back, or it would leave trails. uMelt: let it, for a while, so that a change of shadows melts in;
// but only where the last picture showed the same thing. Its fourth value keeps how far off each spot was: behind a beast or a mast that has moved aside, nothing old may stay.
const GLIDE = `
precision highp float; in vec2 u; out vec4 oC; uniform sampler2D tIn, tOld, tDepth; uniform vec2 uPx; uniform mat4 uWas, uIs; uniform float uExp, uAlpha, uMelt; uniform vec2 uNF;
${SANE}
float away(float z){ return 2.*uNF.x*uNF.y/(uNF.y+uNF.x-(z*2.-1.)*(uNF.y-uNF.x)); }
vec3 soft(vec3 c){ c=sane(c,vec3(0.))*uExp; return c/(1.+dot(c,vec3(.25,.5,.25))); } vec3 hard(vec3 c){ return c/max(1.-dot(c,vec3(.25,.5,.25)),1e-3)/uExp; }
vec3 old(vec2 p){ vec2 s=p/uPx, c=floor(s-.5)+.5, f=s-c, w0=f*(-.5+f*(1.-.5*f)), w1=1.+f*f*(-2.5+1.5*f), w2=f*(.5+f*(2.-1.5*f)), w3=f*f*(-.5+.5*f), w=w1+w2, a=(c-1.)*uPx, b=(c+w2/w)*uPx, d=(c+2.)*uPx; // five looks that keep it sharp
  vec4 q=vec4(soft(texture(tOld,vec2(b.x,a.y)).rgb),1.)*w.x*w0.y+vec4(soft(texture(tOld,vec2(a.x,b.y)).rgb),1.)*w0.x*w.y+vec4(soft(texture(tOld,b).rgb),1.)*w.x*w.y+vec4(soft(texture(tOld,vec2(d.x,b.y)).rgb),1.)*w3.x*w.y+vec4(soft(texture(tOld,vec2(b.x,d.y)).rgb),1.)*w.x*w3.y; return max(q.rgb/q.a,0.); }
void main(){ vec3 c=vec3(0.), m=vec3(0.), v=vec3(0.); float z=1.; vec2 o=vec2(0.);
  for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){ vec2 k=vec2(float(i),float(j))*uPx; vec3 q=soft(texture(tIn,u+k).rgb); if(i==0&&j==0) c=q; m+=q; v+=q*q; float d=texture(tDepth,u+k).r; if(d<z){ z=d; o=k; } }
  m/=9.; v=sqrt(max(v/9.-m*m,0.)); vec4 q=vec4((u+o)*2.-1.,z*2.-1.,1.), a=uWas*q, b=uIs*q; vec2 p=u+(a.xy/a.w-b.xy/b.w)*.5;
  float d=away(z), here=log2(1.+d);
  if(uAlpha>=1.||a.w<=0.||p.x<0.||p.y<0.||p.x>1.||p.y>1.){ oC=vec4(hard(c),here); return; }
  float same=1.-smoothstep(.06,.16,abs(texture(tOld,p).a-log2(1.+d*a.w/b.w))), melt=uMelt*same;
  vec3 h=sane(old(p),c), e=v*(1.25+8.*melt)+.002+.5*melt; vec3 g=(h-m)/e; float far=max(max(abs(g.x),abs(g.y)),abs(g.z)); if(far>1.) h=m+(h-m)/far; oC=vec4(sane(hard(mix(h,c,uAlpha)),vec3(0.)),here); }`;

const LAST = .75, REST = .3; // seconds after a landing, and after a step or a turn, in which pictures are still laid over each other
const FULL = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
export class View {
  constructor(canvas, { touch, tier }) {
    this.gl = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', alpha: false }); this.gl.autoClear = false; this.gl.toneMapping = THREE.NoToneMapping; this.gl.outputColorSpace = THREE.LinearSRGBColorSpace; this.gl.shadowMap.enabled = false; this.gl.info.autoReset = false;
    canvas.addEventListener('webglcontextrestored', () => { this.stale = true; this.nearAt = this.grassAt = this.cut = null; this.empty = false; this.reset(); }); // a phone short of memory takes the picture away for a moment; everything is sent again
    this.touch = touch; this.tier = tier ?? (touch ? 1 : 2); this.ratio = 1; this.scene = new THREE.Scene(); this.scene.matrixWorldAutoUpdate = false; this.camera = new THREE.PerspectiveCamera(66, 1, .12, 42000); this.camera.rotation.order = 'YXZ';
    this.behind = { uJit: { value: new THREE.Vector2() } /* how far the last picture was shifted to smooth it: what reads its depth must allow for that */, tDepth: { value: null }, uPx: { value: new THREE.Vector2() }, uNF: { value: new THREE.Vector2() } }; this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.quad.frustumCulled = false; this.flat = new THREE.Scene(); this.flat.add(this.quad); this.still = 0; this.expo = 0; this.key = ''; this.mats = new Map();
    const pass = (f, u, more = {}) => new THREE.ShaderMaterial({ glslVersion: G, vertexShader: QUAD, fragmentShader: f, uniforms: Object.fromEntries(Object.entries(u).map(([k, v]) => [k, { value: v }])), depthTest: false, depthWrite: false, ...more });
    const px = () => new THREE.Vector2(), taps = { TAPS: touch ? 8 : 14, BEAMS: touch ? 6 : 12 };
    this.finish = pass(FINISH, { tIn: null, tBloom: null, tDepth: null, tFlag: null, tFire: null, tFolk: null, uMood: new THREE.Vector4(0, 1.34, 1.38, 0), uPx: px(), uExp: 1, uInk: 0, uSeed: 0, uNF: px() }); this.ao = pass(AO, { uCam: new THREE.Matrix4(), tDepth: null, tIn: null, uPx: px(), uNF: px(), uTan: px(), uSeed: 0, uVeil: new THREE.Vector4(), uVeilAt: new THREE.Vector4(), uVeilOff: new THREE.Vector4(), uDusty: 1 }, { defines: taps }); this.down = pass(DOWN, { tIn: null, uPx: px() }); this.up = pass(UP, { tIn: null, tLow: null, uPx: px() }); this.glider = pass(GLIDE, { tIn: null, tOld: null, tDepth: null, uPx: px(), uWas: new THREE.Matrix4(), uIs: new THREE.Matrix4(), uExp: 1, uAlpha: 1, uMelt: 0, uNF: px() }); this.copy = pass(COPY, { tIn: null, uAlpha: 1 }, { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.ZeroFactor });
  }
  // Only what the first view needs. id: the time that opens, whose model comes at the same moment as the rest. The people and the finer grain of the surfaces come after it: see rest().
  async load(base, id) {
    for (const [u, f] of id ? [[`${base}model-${id}.glb`, shape], [`${base}light-${id}.bin.gz`, u => get(u, 'blob')]] : []) { const p = f(u); p.catch(() => {}); ahead.set(u, p); }
    const g = this.gl, small = this.touch ? 2 : 1, half = this.touch ? 'small/' : '', aniso = Math.min(this.touch ? 4 : 8, g.capabilities.getMaxAnisotropy());
    const lit = get(base + 'light.json', 'json'), stones = lit.then(l => l.view?.surfaces ? base + 'surfaces/' : '/places/surfaces/'); // a place may bring its own surfaces
    const [info, light, carved, sculpt, from] = await Promise.all([stones.then(b => get(b + 'surfaces.json', 'json')), lit, get(base + 'reliefs.json', 'json'), shape(base + 'sculptures.glb'), stones]);
    this.light = light; this.layers = info.layers; const n = info.layers.length, s = info.px / small, [cw, ch] = carved.size.map(v => v / small);
    const first = info.first || n, squares = async k => { const a = await pixels(`${from}${half}${k}.webp`, s, s * first); if (first === n) return a.data; const b = await pixels(`${from}${half}more-${k}.webp`, s, s * (n - first)), o = new Uint8ClampedArray(s * s * n * 4); o.set(a.data); o.set(b.data, a.data.length); return o; }; // a picture file ends at 16,383 dots: a place with more surfaces than fifteen keeps the others in files of their own
    const pw = 4096 / small, ph = 2048 / small, [c, pc, pf] = await Promise.all([squares('colour'), pixels(base + half + 'relief-colour.webp', cw, ch), pixels(base + half + 'relief-form.webp', cw, ch * 3)]);
    const flip = (img, w, H, count) => { const o = new Uint8Array(w * H * count * 4); for (let l = 0; l < count; l++) for (let y = 0; y < H; y++) o.set(img.subarray((l * H + H - 1 - y) * w * 4, (l * H + H - y) * w * 4), (l * H + y) * w * 4); return o; };
    const stack = (d, srgb, w = s, count = n) => { const t = new THREE.DataArrayTexture(d, w, w, count); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
    const F = new Uint8Array(cw * ch * 4); for (let i = 0; i < cw * ch; i++) { F[i * 4] = pf.data[i * 4]; F[i * 4 + 1] = pf.data[(i + cw * ch) * 4]; F[i * 4 + 2] = pf.data[(i + cw * ch * 2) * 4]; F[i * 4 + 3] = 255; }
    const flat = (d, srgb, w = cw, h = ch) => { const t = new THREE.DataTexture(d, w, h); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
    const col = v => new THREE.Vector3(...v), cube = (fmt) => { const t = new THREE.Data3DTexture(new Uint8Array(4), 1, 1, 1); t.format = THREE.RGBAFormat; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; };
    this.skies = new Skies(this.touch, pixels, Object.values(light.phases || {}).map(p => p.hour).filter(Boolean)); this.first = id && light.phases?.[id]?.hour || light; await this.skies.fetch(this.first); this.sky = { uSun: { value: new THREE.Vector3() }, uSunCol: { value: new THREE.Vector3() }, uZenith: { value: new THREE.Vector3() }, uHorizon: { value: new THREE.Vector3() }, uAir: { value: 1 }, uOpen: { value: new THREE.Vector3(1, 1, 1) }, uHalo: { value: new THREE.Vector3() }, uCloud: { value: new THREE.Vector3() }, uDusk: { value: new THREE.Vector3(1, 1, 1) }, uNight: { value: 0 } }; this.hand = light.view?.edges || null; this.wear = light.view?.weather || null; { const n = Math.max(0, ...[light, ...Object.values(light.phases || {}).map(p => p.hour)].map(q => q?.view?.stain?.length || 0)); this.panes = { uPane: { value: Array.from({ length: n }, () => new THREE.Vector4()) }, uPaneTo: { value: Array.from({ length: n }, () => new THREE.Vector2()) }, uPaneIn: { value: new THREE.Vector4() } }; } const land = this.hour(light);
    this.shared = { ...this.sky, ...this.skies.uniforms, tStock: this.tStock = { value: null }, uSwap: { value: 1 }, tColour: { value: stack(flip(c, s, s, n), true) }, tForm: { value: stack(new Uint8Array([128, 128, 185, 255]), false, 1, 1) /* smooth, until rest() */ }, tPic: { value: flat(new Uint8Array(pc.data.buffer), true) }, tPicForm: { value: flat(F) }, tPeople: { value: flat(new Uint8Array(4), true, 1, 1) }, tPeopleForm: { value: flat(new Uint8Array(4), false, 1, 1) }, tWash: { value: null }, uWashBox: { value: new THREE.Vector4() }, uWashT: { value: 7 }, tFine: { value: null }, uFine: { value: 0 }, tLight: { value: cube() }, tLean: { value: cube() }, tFar: { value: null }, tNear: { value: null }, uFar: { value: new THREE.Matrix4() }, uNear: { value: new THREE.Matrix4() }, uTexel: { value: new THREE.Vector4() }, uBox0: { value: new THREE.Vector3() }, uBox1: { value: new THREE.Vector3(1, 1, 1) }, uGrid: { value: new THREE.Vector3(1, 1, 1) }, uScale: { value: light.scale }, uHalf: { value: light.step * .475 }, uWorn: { value: new THREE.Vector4(...land.worn.slice(0, 4)) }, uLand: { value: new THREE.Vector3(...land.fields, land.worn[4] || 0) }, uTurf: { value: land.turf || 0 }, uForest: { value: new THREE.Vector4(...(land.forest || [0, 0, 0, 0])) }, uLamp: { value: .05 }, uDim: { value: .2 }, uSeed: { value: 0 }, uTime: { value: 0 }, tHill: { value: null }, uHill: { value: new THREE.Vector4(1536, 6144, 30720, 8) }, uHillBox: { value: new THREE.Vector4() }, uMist: { value: new THREE.Vector4() }, uVista: { value: new THREE.Vector4() }, uTown: { value: new THREE.Vector4() }, uAloft: { value: new THREE.Vector4(1.6, 1e9, 0, 0) } }; if (light.view?.relief) this.shared.tHill.value = await this.hills(base + half + 'relief.webp', small, aniso); this.hour(light); this.first = null;
    this.slope = carved.slope; this.shapes = {}; const take = scene => { const mine = {}; scene.updateMatrixWorld(true); scene.traverse(o => { if (o.isMesh) { const q = o.geometry; if (q.attributes.color) q.setAttribute('paint', q.attributes.color); mine[o.name] = { geometry: q, matrix: o.matrixWorld.clone() }; } });
      for (const [name, set] of Object.entries(light.view?.fur || {})) { const q = mine[name]; if (q) Object.assign(q, { geometry: comb(q.geometry, set, { matrix: q.matrix, less: this.touch ? .55 : 1 }), matrix: new THREE.Matrix4() }); } Object.assign(this.shapes, mine); };
    take(sculpt.scene); this.waiting = []; const put = (k, t) => { this.shared[k].value.dispose(); this.shared[k].value = t; };
    // What comes after the place has opened: the people with their pictures, and the grain of the surfaces, which are smooth until then.
    this.rest = () => this.late ||= Promise.all([
      again(async () => { const [folk, mc, mf] = await Promise.all([shape(base + 'people.glb'), pixels(base + half + 'people-colour.webp', pw, ph), pixels(base + half + 'people-form.webp', pw, ph)]); put('tPeople', flat(new Uint8Array(mc.data.buffer), true, pw, ph)); put('tPeopleForm', flat(new Uint8Array(mf.data.buffer), false, pw, ph)); take(folk.scene); this.peopled = true; for (const f of this.waiting.splice(0)) f(); this.stale = true; this.nearAt = this.cut = null; this.dressed?.(); this.reset(); }),
      again(async () => { const [sx, sy, ho, st] = await Promise.all([...['slope-x', 'slope-y', 'hollow'].map(squares), pixels(from + 'stones.webp')]);
        const f = new Uint8Array(s * s * n * 4); for (let l = 0; l < n; l++) for (let y = 0; y < s; y++) for (let x = 0; x < s; x++) { const o = ((l * s + s - 1 - y) * s + x) * 4, i = ((l * s + y) * s + x) * 4; f[o] = sx[i]; f[o + 1] = sy[i]; f[o + 2] = ho[i]; f[o + 3] = l === 2 || l === 3 ? st.data[(((l - 2) * info.px + y * small) * info.px + x * small) * 4] : 255; } // first row at the bottom
        put('tForm', stack(f)); this.reset(); })]).then(ok => ok.every(Boolean));
    // in small pieces: a corner that lies exactly beside the eye smeared the whole sky
    const dome = new THREE.Mesh(new THREE.BoxGeometry(2, 2, 2, 6, 6, 6), new THREE.ShaderMaterial({ glslVersion: G, uniforms: { ...this.sky, ...this.skies.uniforms }, side: THREE.BackSide, depthWrite: false, depthFunc: THREE.LessEqualDepth, vertexShader: 'out vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.); gl_Position=p.xyww; }', fragmentShader: SKYFRAG })); dome.frustumCulled = false; dome.renderOrder = 9; dome.raycast = () => {}; this.scene.add(dome); this.dome = dome;
    const shade = (size) => { const t = new THREE.WebGLRenderTarget(size, size, { colorSpace: THREE.NoColorSpace, format: THREE.RedFormat, type: THREE.UnsignedByteType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); t.depthTexture = new THREE.DepthTexture(size, size, THREE.UnsignedIntType); t.depthTexture.compareFunction = THREE.LessEqualCompare; t.depthTexture.minFilter = t.depthTexture.magFilter = THREE.LinearFilter; return t; };
    this.farMap = shade(Math.min(g.capabilities.maxTextureSize, this.touch ? 2048 : 4096)); for (const k of ['tFar', 'uFar', 'tLight', 'uBox0', 'uBox1', 'uGrid', 'uSun', 'uSunCol', 'uHorizon', 'uZenith']) this.ao.uniforms[k] = this.shared[k]; this.nearMap = shade(this.touch ? 1024 : 2048); this.shared.tFar.value = this.farMap.depthTexture; this.shared.tNear.value = this.nearMap.depthTexture;
    const uniforms = { tStock: this.tStock }, defines = { PICK: 1 }, dv = '#ifdef USE_INSTANCING\n' + STOOD + '#endif\nvoid main(){ vec4 p=vec4(position,1.);\n#ifdef USE_INSTANCING\np=stood()*p;\n#endif\ngl_Position=projectionMatrix*viewMatrix*modelMatrix*p; }'; this.depth = new THREE.ShaderMaterial({ glslVersion: G, uniforms, defines, vertexShader: dv, fragmentShader: 'precision mediump float; out vec4 c; void main(){ c=vec4(1.); }', side: THREE.DoubleSide });
    this.blank = new THREE.ShaderMaterial({ glslVersion: G, uniforms, defines, vertexShader: dv, fragmentShader: 'precision mediump float; out vec4 c; void main(){ c=vec4(1.); }' });
  }
  // relief.webp (see machu-picchu/relief.py), unpacked into layers: three squares of [slope east, slope north, sun, open sky], then [river near by, river further off, hollows near by, hollows further off], and tree crowns.
  async hills(url, small, aniso) {
    const n = 1536 / small, a = await pixels(url, n * 3, n * 3), Q = n * n * 4, out = new Uint8Array(Q * 5), h = n >> 1, src = a.data, W = n * 3;
    const half = (tx, ty, to) => { for (let y = 0; y < n; y++) { const v = Math.min(h - 1.001, Math.max(0, (y - .5) / 2)), j = Math.floor(v), t = v - j; for (let x = 0; x < n; x++) { const u = Math.min(h - 1.001, Math.max(0, (x - .5) / 2)), i = Math.floor(u), s = u - i, o = ((ty + j) * W + tx + i) * 4, b = o + W * 4; out[to + (y * n + x) * 4] = (src[o] * (1 - s) + src[o + 4] * s) * (1 - t) + (src[b] * (1 - s) + src[b + 4] * s) * t; } } };
    for (let l = 0; l < 3; l++) { for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const o = l * Q + (y * n + x) * 4, i = ((l * n + y) * W + x) * 4; out[o] = src[i]; out[o + 1] = src[i + n * 4]; } half(2 * n, l * n, l * Q + 2); half(2 * n, l * n + h, l * Q + 3); if (l < 2) { half(2 * n + h, l * n, 3 * Q + l); half(2 * n + h, l * n + h, 3 * Q + 2 + l); } await 0; }
    out.set(crowns(n), 4 * Q); const t = new THREE.DataArrayTexture(out, n, n, 5); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; t.needsUpdate = true; return t;
  }
  // Trees that stand on the mountains further off, so that a ridge ends in crowns and not in a line: where, from the land itself. No two times differ in them.
  woods(g, n, keep) {
    let s = 77; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647, p = g.attributes.position.array, I = g.index.array, N = I.length / 3, sum = new Float64Array(N + 1), out = [], a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), q = new THREE.Vector3(), t = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), box = this.shared.uHillBox.value, wave = (x, y) => Math.sin(x * .013 + Math.sin(y * .009) * 2) * Math.sin(y * .015 + Math.sin(x * .007) * 2.3);
    for (let i = 0; i < N; i++) { const [A, B, C] = [I[i * 3] * 3, I[i * 3 + 1] * 3, I[i * 3 + 2] * 3], w = Math.abs((p[B] - p[A]) * (p[C + 2] - p[A + 2]) - (p[C] - p[A]) * (p[B + 2] - p[A + 2])), d = Math.hypot((p[A] + p[B] + p[C]) / 3, (p[A + 2] + p[B + 2] + p[C + 2]) / 3); sum[i + 1] = sum[i] + (d < 1450 ? w * Math.min(1, 420 / (d + 40)) : 0); }
    for (let k = 0; k < n * 8 && out.length < n; k++) {
      const r = rnd() * sum[N]; let lo = 0, hi = N; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (sum[m] <= r) lo = m; else hi = m; } a.fromArray(p, I[lo * 3] * 3); b.fromArray(p, I[lo * 3 + 1] * 3); c.fromArray(p, I[lo * 3 + 2] * 3); let u = rnd(), v = rnd(); if (u + v > 1) { u = 1 - u; v = 1 - v; } b.sub(a); c.sub(a); q.copy(a).addScaledVector(b, u).addScaledVector(c, v); const slope = 1 - Math.abs(b.cross(c).normalize().y);
      const off = Math.max(box.x - q.x, q.x - box.y, box.z + q.z, -q.z - box.w); if (off < keep || q.y < -300 || slope > .40 + .12 * rnd() || wave(q.x, q.z) < -.25 + .5 * rnd()) continue;
      const k2 = (1.9 + 3.2 * rnd() ** 1.8) * (1 - .9 * slope); q.y += k2 * .25; out.push(new THREE.Matrix4().compose(q, t.setFromAxisAngle(Y, rnd() * 6.283), new THREE.Vector3(k2, k2 * (.75 + .5 * rnd()), k2)));
    } return out;
  }
  crown(fine) { // one round, uneven crown
    const g = new THREE.IcosahedronGeometry(1, fine), P = g.attributes.position, v = new THREE.Vector3(), seen = new Map(), q = [], idx = [], bump = v => { let d = 0; for (const [x, y, z, r] of [[.6, .5, .3, .5], [-.5, .55, .45, .45], [.1, .8, -.5, .5], [-.55, .2, -.55, .5], [.65, 0, -.45, .42], [0, .1, .85, .45], [-.1, .95, .1, .4]]) d = Math.max(d, 1 - (v.x - x) ** 2 / r - (v.y - y) ** 2 / r - (v.z - z) ** 2 / r); return .66 + .42 * Math.max(0, d); };
    for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i); const k = v.toArray().map(e => e.toFixed(3)).join(); if (!seen.has(k)) { seen.set(k, q.length / 3); const d = bump(v); q.push(v.x * d, Math.max(v.y, -.55) * d, v.z * d); } idx.push(seen.get(k)); } const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.Float32BufferAttribute(q, 3)); o.setIndex(idx); o.computeVertexNormals(); return o;
  }
  // hills.glb: the mountains as triangles, one land for all the times of a place.
  async mountains(url) {
    const { scene } = await shape(url), out = []; scene.updateMatrixWorld(true); scene.traverse(o => { if (!o.isMesh) return; const a = o.geometry.attributes.position, p = new Float32Array(a.count * 3), v = new THREE.Vector3(); for (let i = 0; i < a.count; i++) v.fromBufferAttribute(a, i).applyMatrix4(o.matrixWorld).toArray(p, i * 3); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setIndex(o.geometry.index); g.computeVertexNormals(); g.computeBoundingSphere(); out.push(g); }); return out;
  }
  // The hour of the day: sun, sky, and what a place may set in light.json under view (or, for one phase that is seen at another hour, under phases, hour).
  // view: mood [split of cool shade and warm light, contrast, colour, grain], exposure, adapt (how far the eye opens in the dark), sight (true: light behind a wall does not count for the eye), steady (true: under an open sky a dark wall nearby does not open it), open (colour of the sky's light outside the light box, for a warm haze), nature (true, or the settings of nature.mjs), glow (round the sun), night (true: the light in the sky is the full moon, among stars), cloud (its shaded side), dusk (colour that the sunlit side is multiplied with, once the sun is down), ground { worn: [x, y, radius, strength, level part], fields: [from, to], wooded, woods [x, y, clear radius, height where they begin] (round crowns painted on the hills, for a place with nature), forest [x, y, clear radius, height where trees stop] (cloud forest on the slopes), bare, turf (how closely grass covers the soil: 0 for a steppe, .25 for pasture), tufts [[red, green, blue, height] of tall, low and watered grass] }, vista { clouds, sea, fields, roofs: how strong each is, 0 to 1, town: [x0, x1, y0, y1], horizon, zenith: the drawn sky, where it should be clearer than the one the light was traced with } (the look from afar: shadows of clouds, lanes of wind and sparks on the sea, orchards outside the town, roofs that differ), shadow { at, r, follow (true: it moves along with the visitor) }, far, air, flame (its size: 1 for a brazier, .13 for a lamp). Unset: as at Persepolis.
  hour(q) {
    const view = q.view || {}, land = this.land = { worn: [-72, 125.5, 60, 1, 0], fields: [340, 700], bare: [[-1e9, -40, 118.5, 132.5]], ...view.ground }, k = this.sky; this.now = q; this.sunbox = { at: [86, 2], r: 292, ...view.shadow }; if (view.far) { this.camera.far = view.far; this.camera.updateProjectionMatrix(); }
    k.uSun.value.set(q.sun[0], q.sun[2], -q.sun[1]).normalize(); k.uSunCol.value.set(...q.sun_colour); k.uZenith.value.set(...q.zenith); k.uHorizon.value.set(...q.horizon); k.uAir.value = view.air ?? 1; k.uOpen.value.set(...(view.open || [1, 1, 1])); k.uHalo.value.set(...(view.glow || [.55, .42, .25])); k.uCloud.value.set(...(view.cloud || [.62, .67, .76])); k.uNight.value = view.night ? 1 : 0; k.uDusk.value.set(...(view.dusk || [1, 1, 1]));
    this.panes.uPane.value.forEach((v, i) => { const w = view.stain?.[i] || [-2, 1e6, 1, 0, 1, 0]; v.set(...w.slice(0, 4)); this.panes.uPaneTo.value[i].set(w[4], w[5]); }); this.panes.uPaneIn.value.set(...(view.within || [-1e5, 1e5, -1e5, 1e5])); // stained windows: each date has its own
    this.finish.uniforms.uMood.value.set(...(view.mood || [0, 1.34, 1.38, 0])); this.adapt = view.adapt ?? .93; this.sighted = !!view.sight; this.steady = !!view.steady; this.snow = view.snow || null; this.drifting = view.drift || null; this.flameSize = e => view.flames?.[e] ?? view.flame ?? 1; this.bright = .64 * (view.exposure ?? 1);
    this.vista = !!view.vista; if (view.vista?.horizon) { k.uHorizon.value.set(...view.vista.horizon); k.uZenith.value.set(...(view.vista.zenith || q.zenith)); }
    if (this.shared && view.vista) { const v = { clouds: 1, sea: 1, fields: 1, roofs: 1, town: [0, 0, 0, 0], ...view.vista }; this.shared.uVista.value.set(v.clouds, v.sea, v.fields, v.roofs); this.shared.uTown.value.set(...v.town); }
    this.aloft = view.aloft ? { clouds: .6, sea: 1, fields: 0, roofs: 0, green: 0, life: 1, town: [0, 0, 0, 0], land: [-1e6, 1e6], ...view.aloft } : null; this.high = 0;
    this.skies.turn(this.first || q /* while a place opens: the sky of the time it opens at, not two */, () => this.cutTo());
    if (this.aloft) { const a = this.aloft, v = q => q.value.clone(); this.low = { zenith: v(k.uZenith), horizon: v(k.uHorizon), open: v(k.uOpen), cloud: v(k.uCloud), air: k.uAir.value, mood: this.finish.uniforms.uMood.value.clone(), bright: this.bright }; if (this.shared) { this.shared.uVista.value.set(0, 0, 0, 0); this.shared.uTown.value.set(...a.town); this.shared.uAloft.value.set(...a.land, a.green, 0); } }
    if (this.shared && view.relief) { this.shared.uHillBox.value.set(...view.relief.box); this.shared.uMist.value.set(...(view.relief.mist || [0, 0, 1, 0])); }
    if (this.shared) { this.shared.uHalf.value = q.step * .475; this.shared.uWorn.value.set(...land.worn.slice(0, 4)); this.shared.uLand.value.set(...land.fields, land.worn[4] || 0); this.shared.uTurf.value = land.turf || 0; this.shared.uForest.value.set(...(land.forest || [0, 0, 0, 0])); } return land;
  }
  // The look from high above (`aloft` under view in site.json): a clearer sky, shadows of clouds, life on the roofs, fields. k: 1 high up, 0 on the ground, where nothing of it is left:
  // the walk looks as it was made. clouds, sea, fields, roofs, town, horizon, zenith: as in `vista`. air, mood, exposure, cloud: what these are when high up. land: heights between which fields
  // lie. green: how lush they are. life: how much lies on roofs and open ground. tops: which materials carry it, { name: 1 for a roof, 2 for ground, 3 for a street with people }. more: the times that have an afar-<time>.glb.
  raise(k) {
    const a = this.aloft, l = this.low, s = this.sky, u = this.shared; if (!a || this.high === k) return; this.high = k; const V = (q, from, to) => { if (to) q.value.copy(from).lerp(new THREE.Vector3(...to), k); };
    V(s.uZenith, l.zenith, a.zenith); V(s.uHorizon, l.horizon, a.horizon); V(s.uCloud, l.cloud, a.cloud); s.uAir.value = l.air + ((a.air ?? l.air) - l.air) * k; if (a.mood) this.finish.uniforms.uMood.value.copy(l.mood).lerp(new THREE.Vector4(...a.mood), k); this.bright = l.bright * (1 + ((a.exposure ?? 1) - 1) * k);
    const mean = (h, z, i) => h.getComponent(i) * .55 + z.getComponent(i) * .45; for (const i of [0, 1, 2]) s.uOpen.value.setComponent(i, l.open.getComponent(i) * mean(l.horizon, l.zenith, i) / mean(s.uHorizon.value, s.uZenith.value, i) * (1 + ((a.fill ?? 1) - 1) * k)); // a bluer sky is only drawn: the land beyond the stored light stays lit by the sky that light was traced with
    { const [thick = 0, high = 30, floor = 0] = a.low || [], [much = 0, at = 100] = a.wisps || []; this.ao.uniforms.uVeil.value.set(thick * k, high, much * k, at); this.ao.uniforms.uVeilAt.value.y = floor; const o = a.clear || [0, 0, 0]; this.ao.uniforms.uVeilOff.value.set(o[0], -o[1], o[2], 0); }
    u.uVista.value.set(a.clouds, a.sea, a.fields, a.roofs).multiplyScalar(k); u.uAloft.value.w = a.life * k;
  }
  // The files of a time, fetched but not yet unpacked, so that the time before it can be let go first.
  async ready(base, id) {
    const a = `${base}model-${id}.glb`, b = `${base}light-${id}.bin.gz`; for (const u of this.readied || []) ahead.delete(u); const [m, l] = await Promise.all([get(a, 'arrayBuffer'), get(b, 'blob')]); this.readied = [a, b];
    ahead.set(b, Promise.resolve(l)); ahead.set(a, { then: (f, r) => new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(m, '').then(f, r) });
  }
  // Nothing is shown any more; free() can then let go of what was.
  leave() { const g = this.group; if (!g) return; this.scene.remove(g); if (this.nature) this.scene.remove(this.nature.rest); this.group = this.nature = this.falls = this.cascades = this.raw = null; for (const k of ['tFine', 'tLight', 'tLean', 'tStock', 'tWash']) this.shared[k].value = null; this.shared.uFine.value = 0; }
  // One phase: the model's nodes, the sculptures placed in it, and its traced light.
  async model(base, id) {
    const [gltf, zip, afar] = await Promise.all([shape(`${base}model-${id}.glb`), get(`${base}light-${id}.bin.gz`, 'blob'), this.light.view?.aloft?.more?.includes(id) ? shape(`${base}afar-${id}.glb`) : null]), raw = new Uint8Array(await new Response(zip.stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()), box = this.light.phases[id], [nx, ny, nz] = box.size, N = nx * ny * nz, root = gltf.scene, parts = [];
    if (this.light.folded) { const F = nx * ny; for (let k = 0; k < 7; k++) for (let i = k * N + F, e = k * N + N; i < e; i++) raw[i] += raw[i - F]; for (let i = 0; i < N; i++) { raw[i] += raw[N + i]; raw[2 * N + i] += raw[N + i]; } } // see fold() in bake.py
    const vol = planes => { const d = new Uint8Array(N * 4).fill(255); planes.forEach((o, k) => { for (let i = 0; i < N; i++) d[i * 4 + k] = raw[o + i]; }); const t = new THREE.Data3DTexture(d, nx, ny, nz); t.format = THREE.RGBAFormat; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; };
    const sky = this.skies.fetch(this.light.phases?.[id]?.hour || this.light); if ((this.light.phases?.[id]?.hour || this.light).view?.nature) { const z = await get(`${base}nature-${id}.bin.gz`); root.userData.chart = new Uint8Array(await new Response(z.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()); } await sky;
    const light = { a: vol([0, N, 2 * N, 3 * N]), b: vol([4 * N, 5 * N, 6 * N]), box }; const list = [], group = new THREE.Group(); root.updateMatrixWorld(true); root.traverse(o => { if (o.isMesh) list.push(o); });
    if (afar) { afar.scene.updateMatrixWorld(true); afar.scene.traverse(o => { if (o.isMesh) { o.userData.afar = true; o.name += '|afar'; list.push(o); } }); } // what lies further off, drawn only while the view is high above the place
    const pages = root.userData.pages || 0, spec = Object.fromEntries([...(afar?.parser.json.materials || []), ...gltf.parser.json.materials].map(m => [m.name, m]));
    const straw = new Map(); for (const m of list) { const x = spec[m.userData.material]?.extras.strands; if (!x || m.userData.far !== undefined) continue; if (!straw.has(m.geometry)) straw.set(m.geometry, comb(m.geometry, x, { less: this.touch ? .5 : 1 })); m.geometry = straw.get(m.geometry); m.userData.strands = true; }
    const crowd = (geometry, all, ud, near, far, name) => { // many copies of one shape, thinned to what the camera can see
      const m = new THREE.InstancedMesh(geometry, this.blank, 1); if (!geometry.boundingSphere) geometry.computeBoundingSphere(); const b = geometry.boundingSphere, S = new Float32Array(all.length * 4), p = new THREE.Vector3(); all.forEach((q, i) => { p.copy(b.center).applyMatrix4(q); S.set([p.x, p.y, p.z, b.radius * q.getMaxScaleOnAxis()], i * 4); }); const M = new Float32Array(all.length * 16); all.forEach((q, i) => q.toArray(M, i * 16)); m.frustumCulled = false; m.name = name; const u = m.userData = { ...ud, S, M, near, far, all: all.length, two: near !== undefined || far !== undefined }, g = m.geometry = new THREE.BufferGeometry(); g.index = geometry.index; g.boundingSphere = geometry.boundingSphere; Object.assign(g.attributes, geometry.attributes); group.userData.restock = true; m.boundingSphere = new THREE.Sphere(new THREE.Vector3(), Infinity); m.getMatrixAt = (i, q) => { q.fromArray(M, (group.userData.stock.ids.array[u.base + i] - u.base) * 16); }; m.matrixAutoUpdate = false; group.add(m); parts.push(m); };
    for (const m of list) { const u = m.userData, ud = { element: u.element, material: u.material, reading: u.reading, spec: u.material === 'bark' && rind(m, spec.bark) || spec[u.material], kind: m.name, painted: !!u.strands, fine: pages > 0 && !!m.geometry.attributes.uv1, spots: u.spots && new Float32Array(u.spots), ...(u.afar ? { afar: true } : {}) }; if (m.isInstancedMesh) { const all = Array.from({ length: m.count }, (_, i) => { const q = new THREE.Matrix4(); m.getMatrixAt(i, q); return q; }); crowd(m.geometry, all, ud, u.near, u.far, m.name.replace(/\W?far$/, '')); } else { const q = new THREE.Mesh(m.geometry, this.blank); q.userData = ud; q.matrixAutoUpdate = false; group.add(q); parts.push(q); } }
    if (this.hand) soften([...new Set(parts.filter(m => !m.isInstancedMesh && this.hand[m.userData.material] && !m.geometry.attributes.uv && m.geometry.index).map(m => m.geometry))]);
    if ((this.light.phases?.[id]?.hour || this.light).view?.nature) grain([...new Set(parts.filter(m => m.userData.spec.extras.wood).map(m => m.geometry))]);
    if (this.light.view?.relief) { const all = await (this.high_ ||= this.mountains(`${base}${this.touch ? 'small/' : ''}hills.glb`)), T = this.touch, w = this.wood_ ||= { at: this.woods(all[0], T ? 7000 : 24000, 14), near: this.crown(T ? 1 : 2), far: this.crown(T ? 0 : 1) }, ud = { element: 'mountains', material: 'crowns', spec: { name: 'crowns', pbrMetallicRoughness: { baseColorFactor: [.085, .118, .036, 1], roughnessFactor: 1, metallicFactor: 0 }, extras: { surface: 'cloth', forest: 1 } }, painted: false, fine: false, hill: true }; crowd(w.near, w.at, { ...ud, kind: 'crowns' }, 420, undefined, 'crowns'); crowd(w.far, w.at, { ...ud, kind: 'crowns' }, undefined, 420, 'crowns');
    for (const g of all) { const q = new THREE.Mesh(g, this.blank); q.userData = { element: 'mountains', material: 'ground', spec: { ...spec.ground, extras: { ...spec.ground.extras, hill: 1 } }, kind: 'hills', painted: false, fine: false, hill: true }; q.matrixAutoUpdate = false; group.add(q); parts.push(q); } }
    const twins = new Map(parts.filter(m => m.userData.near !== undefined).map(m => [[m.name, m.userData.all].join('|'), m])); for (const m of parts) if (m.userData.far !== undefined) { const n = twins.get([m.name, m.userData.all].join('|')); if (n) { m.userData.mate = n; m.userData.S = n.userData.S; } }
    const lamps = parts.filter(m => m.userData.material === 'flame'), hot = []; hot.of = []; for (const m of lamps) for (let i = 0; i < m.userData.all; i++) hot.of.push(m) && hot.push(...new THREE.Vector3().setFromMatrixPosition(new THREE.Matrix4().fromArray(m.userData.M, i * 16)));
    const Y = new THREE.Vector3(0, 1, 0); const stand = (p, far) => { const s = this.shapes[p.shape + (far ? '_far' : '')]; if (!s) { if (this.peopled) throw new Error('no sculpture ' + p.shape); return this.waiting.push(() => stand(p, far)); } crowd(s.geometry, p.at.map(([x, y, z, r, k]) => new THREE.Matrix4().compose(V3(x, y, z), new THREE.Quaternion().setFromAxisAngle(Y, r), new THREE.Vector3(k, k, k)).multiply(s.matrix)), { element: p.element, material: p.material, reading: p.reading, spec: spec[p.material], painted: !!s.geometry.attributes.paint, kind: p.shape }, far ? undefined : p.near, far ? p.near : undefined, [p.element, p.material, p.reading, p.shape].join('|')); }; for (const p of root.userData.props || []) for (const far of [false, true]) stand(p, far);
    group.userData = { restock: true, chart: root.userData.chart, parts, light, hot, props: root.userData.props, flocks: root.userData.flocks || [], troupes: root.userData.troupes || [], spec, pages, pieces: root.userData.pieces || [], crowd }; return group;
  }
  // Where a reading takes a building away, the light stored inside it goes too: the cells in `boxes` [x0, x1, y0, y1] get the light of the open spot `like` [x, y, z].
  unroof(group, list) {
    const { light } = group.userData, key = JSON.stringify(list), { origin: o, size: [nx, ny, nz] } = light.box, st = this.now.step; if ((light.key || '[]') === key) return; light.key = key;
    for (const t of [light.a, light.b]) { const d = t.image.data; t.was ||= d.slice(); d.set(t.was); for (const { boxes, like } of list) { const c = like.map((v, i) => Math.round((v - o[i]) / st)), at = 4 * (c[0] + nx * (c[1] + ny * c[2])), v = t.was.slice(at, at + 4); for (const [x0, x1, y0, y1] of boxes) for (let k = 0; k < nz; k++) for (let j = Math.max(0, Math.ceil((y0 - o[1]) / st)); j < ny && o[1] + j * st <= y1; j++) for (let i = Math.max(0, Math.ceil((x0 - o[0]) / st)); i < nx && o[0] + i * st <= x1; i++) d.set(v, 4 * (i + nx * (j + ny * k))); } t.needsUpdate = true; }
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
    for (const m of this.grass) { m.count = m.sown; if (!m.sown) continue; m.instanceMatrix.clearUpdateRanges(); m.instanceMatrix.addUpdateRange(0, m.sown * 16); m.instanceMatrix.needsUpdate = true; }
  }
  // material for one part. look: { label colour, strength, seeThrough, hatch, paint }
  skin(m, look) {
    const s = m.userData.spec, x = s.extras, inst = m.isInstancedMesh, field = inst && m.userData.element === 'fields', pic = !!m.geometry.attributes.uv && !!x.picture, key = [s.name, x.hill, !!x.bare, inst, field, pic, !!m.userData.painted, m.userData.piece?.name, !!m.userData.fine, !!m.userData.M, !!m.userData.two, !!m.geometry.attributes.edge, !!m.geometry.attributes.rise, JSON.stringify(look), this.nature?.id, !!this.snow].join('|'); if (this.mats.has(key)) return this.mats.get(key);
    const layer = this.layers.findIndex(l => l.name === x.surface), L = this.layers[layer], top = !m.userData.piece && this.aloft?.tops?.[s.name], d = { REACH: (this.light.view?.nature?.reach || SEEN).toFixed(1), ...((this.vista || this.aloft) && !m.userData.piece ? { VISTA: 1 } : {}), ...(top ? { TOPS: top } : {}), ...(this.aloft?.farms ? { FARMS: this.aloft.farms } : {}), ...(this.light.view?.nature?.cover ? { SHELTER: 1 } : {}), ...(this.group?.userData.wash ? { WASH: 1 } : {}), SOFT: this.touch ? 6 : 10, ...(x.matte ? { MATTE: 1 } : {}), ...(this.snow && !m.userData.under ? { SNOWED: 1 } : {}), ...(this.touch ? { LITE: 1 } : {}), ...(this.shared.tHill.value ? { RELIEF: 1 } : {}) }, person = s.name === 'person'; if (pic) { d.PICTURE = 1; if (x.picture === 'carved') d.CARVED = 1; } if (x.dull) d.DULL = 1; if (x.grit ?? s.name === 'mud') d.CRUMBS = 1; if (x.stained && m.geometry.attributes.uv) { d.STAINED = (+x.stained).toFixed(2); d.TWOSIDED = 1; } if (this.light.view?.stain && !this.touch) d.STAINS = this.panes.uPane.value.length; if (x.ashlar && !m.userData.piece) d.ASHLAR = x.ashlar.toFixed(3); if (x.strands && m.userData.painted) d.STRANDS = 1; if (m.userData.M) d.PICK = 1; if (inst) d.LOCAL = 1; else if (L.deep && !pic && !m.userData.piece) { d.DEEP = L.deep.toFixed(4); d.DEEPER = this.touch ? 7 : 14; } if (m.userData.two) d.SWAP = 1; if (m.userData.fine) d.FINE = 1; const hand = this.hand?.[s.name]; if (hand && !pic && !m.userData.piece) { d.HAND = 1; if (m.geometry.attributes.edge) d.EDGE = 1; } if (x.hill) d.HILL = 1; else if (s.name === 'ground' && d.RELIEF && this.nature) d.HILL = d.RIM = 1; if (x.forest) d.WOODS = 1; if (s.name === 'ground') { d.GROUND = 1; if (this.land.wooded) d.WOODED = 1; if (this.land.forest) d.FOREST = 1; if (this.land.woods) d.GROVES = 1; } if (x.coat && (x.coat === 4 || m.geometry.attributes.uv)) d.COAT = x.coat; if (m.userData.piece) { d.PIECE = 1; if (m.userData.piece.paint) d.COPIES = 1; else if (m.userData.piece.grain) d.GRAIN = m.userData.piece.grain.toFixed(2); } else if (x.stone) { d.STONE = 1; if (x.courses) d.COURSES = 1; } if (x.lime && !inst) d.LIME = 1; if (x.clean) d.CLEAN = 1; const wear = m.geometry.attributes.rise && !pic && !m.userData.piece && this.wear?.[s.name], over = wear?.over && this.layers.findIndex(l => l.name === wear.over[0]); if (wear) { d[wear.floor ? 'TRODDEN' : 'WEATHER'] = 1; if (over >= 0) d.OVER = 1; } if (x.streak) d.STREAK = x.streak.toFixed(2); if (x.bands) d.BANDS = 1; if (x.bark && m.geometry.attributes.uv) { d.BARK = 1; if (x.scars) d.SCARS = 1; } if (x.reed && m.geometry.attributes.uv) d.REED = 1; if (x.fray) d.FRAY = 1; if (x.crown && inst) d.CROWN = d.TWOSIDED = 1; if (x.facade && inst) d.FACADE = 1; if (x.mirror && m.geometry.attributes.uv) d.MIRROR = 1; if (d.GROUND && this.land.banks && m.geometry.attributes.uv) d.BANKS = 1; if (x.chips) d.CHIPS = 1; if (x.strata) d.STRATA = x.strata; if (x.level) d.FLAT = x.level.toFixed(2); if (x.thin) d.TWOSIDED = 1; if (x.thin > 0 && x.thin !== true) d.CLOTH = x.thin.toFixed(2); if (field) d.PARTS = 1; if (x.leaf) { d.LEAF = 1; d.TWOSIDED = 1; if (m.geometry.attributes.uv) d.SPRAY = x.leaf; } if (s.name === 'textile' || (!inst && ['plaster', 'mudbrick', 'limestone', 'ashlar', 'terrace', 'cedar'].includes(s.name))) d.TWOSIDED = 1; if (d.TWOSIDED && !x.leaf && s.name !== 'textile') d.WALL = 1; if (s.name === 'water' || x.water) d.WATER = x.water || 1; if (s.name === 'turf') d.TURF = 1; if (this.nature && (d.WATER || (d.GROUND && this.nature.set.only !== 'water'))) d.NATURE = 1; if (this.nature && x.grows) d.NATURE = d.GROWN = 1; if (x.sods && m.geometry.attributes.uv) d.SODS = 1; if (x.wood && m.geometry.attributes.grain) { d.WOOD = 1; if (x.aged) d.AGED = 1; if (x.paint) d.COATED = x.paint.toFixed(2); } if (m.userData.painted) d.PAINT = 1; if (person) { d.PICTURE = 1; d.PERSON = 1; d.TWOSIDED = 1; } if (look.seeThrough < 1) d.SEETHROUGH = 1; if (look.hatch) d.HATCH = 1; if (look.walk) { d.WALK = 1; if (look.cast) d.CAST = 1; if (look.stir) d.STIR = 1; }
    const p = s.pbrMetallicRoughness, u = { ...this.shared, ...(d.NATURE ? this.nature.uniforms : {}), ...(d.SNOWED ? { uSnow: { value: new THREE.Vector2(...this.snow) } } : {}), ...(d.WOOD ? { uWood: { value: new THREE.Vector4(...x.wood) } } : {}), ...(d.REED ? { uReed: { value: new THREE.Vector4(...x.reed) } } : {}), ...(d.CROWN ? { uCrown: { value: new THREE.Vector2(...x.crown) } } : {}), ...(d.FACADE ? { uFacade: { value: new THREE.Vector2(...x.facade) } } : {}), ...(d.MIRROR ? { uMirror: { value: new THREE.Vector3(...x.mirror) } } : {}), ...(d.GROVES ? { uWoods: { value: new THREE.Vector4(this.land.woods[0], -this.land.woods[1], this.land.woods[2], this.land.woods[3]) } } : {}), ...(d.BANKS ? { uBanks: { value: new THREE.Vector4(...this.land.banks) } } : {}), ...(d.FRAY ? { uFray: { value: new THREE.Vector4(...x.fray) } } : {}), ...(d.CHIPS ? { uChips: { value: new THREE.Vector4(...x.chips) } } : {}), ...(d.AGED ? { uAged: { value: new THREE.Vector4(...x.aged) } } : {}), uTint: { value: new THREE.Vector3(...p.baseColorFactor.slice(0, 3)) }, uLayer: { value: layer }, uSize: { value: x.tile || L.size }, uRough: { value: p.roughnessFactor ?? 1 }, uMetal: { value: p.metallicFactor ?? 1 }, uPaint: { value: x.bare ? 0 : look.paint }, uBumpPic: { value: this.slope }, uBump: { value: x.bump ?? 1 }, uGlow: { value: x.glow || 0 }, ...(d.STAINED ? { uStainLit: { value: this.light.view.stained ?? .5 } } : {}), ...(d.STAINS ? this.panes : {}), ...(x.bands ? { uBands: { value: new THREE.Vector4(...x.bands, 0) } } : {}), uEvidence: { value: new THREE.Vector4(...(look.colour || [0, 0, 0]), look.strength || 0) }, uKind: { value: person || s.name === 'hide' || x.dyed ? 2 : 0 }, uAge: { value: look.seeThrough }, ...(wear ? { uWear: { value: new THREE.Vector4(wear.foot ?? 1, wear.rain ?? 1, 0, 0) }, uOver: { value: new THREE.Vector4(over >= 0 ? over : 0, over >= 0 ? this.layers[over].size : 1, wear.over?.[1] ?? 1, wear.over?.[2] ?? 1) }, uOverTint: { value: new THREE.Vector3(...(wear.over?.[3] || [1, 1, 1])) } } : {}), ...(hand ? { uHand: { value: new THREE.Vector3(...hand) } } : {}), ...(m.userData.piece ? { tOwn: { value: m.userData.piece.colour }, tOwnForm: { value: m.userData.piece.form }, tOwnLight: { value: m.userData.piece.light || null }, tOwnPaint: { value: m.userData.piece.paint || null }, uGrain: { value: L.mean[0] * .3 + L.mean[1] * .5 + L.mean[2] * .2 } } : {}), ...(d.BARK ? { uBark: { value: new THREE.Vector4(...x.bark) } } : {}), ...(x.leaf === 9 ? { uLeafGlow: { value: new THREE.Vector3(...(x.through || [.62, .74, .20])) } } : {}), ...(d.SODS ? { uSods: { value: new THREE.Vector3(...x.sods, .13) }, uLime: { value: new THREE.Vector3(...L.mean) } } : {}), ...(x.lime ? { uLime: { value: new THREE.Vector3(...L.mean.map((v, i) => v * p.baseColorFactor[i])) } } : {}), ...(x.stone ? { uStone: { value: new THREE.Vector4(x.stone, x.seat || 0, L.mean[0] * .3 * p.baseColorFactor[0] + L.mean[1] * .5 * p.baseColorFactor[1] + L.mean[2] * .2 * p.baseColorFactor[2], x.courses || 1) } } : {}), ...(look.walk ? { uGait: { value: new THREE.Vector4(...look.walk.slice(0, 4)) }, uGait2: { value: new THREE.Vector2(...look.walk.slice(4)) }, ...this.behind } : {}) };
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
    const g = this.group, q = this.here; if (!q || (g.userData.pages && !g.userData.fine)) return; for (const p of g.userData.pieces) { if (p.copies) { this.finer(q, g, p, x, y); continue; } if (p.asked || Math.hypot(x - p.at[0], y - p.at[1]) > p.near) continue; p.asked = true; this.fetchPiece(q, g, p).then(() => { p.here = true; }, e => { p.failed = true; console.warn(e.message); }); }
  }
  // The same for a shape that stands many times, such as a column capital: one model in two sizes and one set of pictures serve all the copies.
  finer({ base }, group, p, x, y) {
    if (p.done || (p.next || 0) > performance.now()) return; const all = group.userData.parts.filter(m => m.userData.kind === p.copies), close = all.some(({ userData: { S, all: n } }) => { for (let i = 0; i < n; i++) if (Math.hypot(S[i * 4] - x, S[i * 4 + 2] + y) < p.near) return true; }); p.next = performance.now() + 500; if (!close) return; p.done = true;
    const at = base + (this.touch ? 'small/' : ''), aniso = this.shared.tPic.value.anisotropy, name = p.groups[0], tex = (d, w, srgb) => { const t = new THREE.DataTexture(d, w, w); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
    this.copies ||= {}; const own = this.copies[base + name] ||= Promise.all([shape(`${base}piece-${p.name}.glb`), ...['colour', 'form', 'paint'].map(k => pixels(`${at}piece-${name}-${k}.webp`))]).then(([glb, c, f, k]) => { const w = f.width, F = new Uint8Array(w * w * 4); for (let i = 0; i < w * w; i++) for (let j = 0; j < 4; j++) F[i * 4 + j] = f.data[(i + w * w * j) * 4]; glb.scene.updateMatrixWorld(true); const [near, far] = ['', '-far'].map(k => glb.scene.getObjectByName(name + k)); return { near, far, piece: { name, colour: tex(new Uint8Array(c.data.buffer), c.width, true), form: tex(F, w), paint: tex(new Uint8Array(k.data.buffer), k.width) } }; });
    own.then(({ near, far, piece }) => {
      const q = new THREE.Matrix4();
      for (const m of all) { const u = m.userData, distant = u.near === undefined, { geometry, matrixWorld } = distant ? far : near, fit = new THREE.Matrix4().copy(this.shapes[p.copies + (distant ? '_far' : '')].matrix).invert().multiply(matrixWorld), g = new THREE.BufferGeometry(); g.index = geometry.index; g.boundingSphere = m.geometry.boundingSphere; Object.assign(g.attributes, geometry.attributes); for (let i = 0; i < u.all; i++) q.fromArray(u.M, i * 16).multiply(fit).toArray(u.M, i * 16); m.geometry = g; u.piece = piece; } group.userData.restock = true;
      this.stale = true; this.nearAt = this.cut = null; this.dressed?.(); this.reset();
    }).catch(e => { delete this.copies[base + name]; console.warn(e.message); });
  }
  async fetchPiece({ base, id }, group, p) {
    const at = base + (this.touch ? 'small/' : ''), aniso = this.shared.tPic.value.anisotropy, tex = (d, w, h, srgb) => { const t = new THREE.DataTexture(d, w, h); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
    const [glb, ...own] = await Promise.all([shape(`${p.light ? at : base}piece-${p.name}.glb`), ...p.groups.map(async n => { const [c, f, l] = await Promise.all([pixels(`${at}piece-${n}-colour.webp`), pixels(`${at}piece-${n}-form.webp`), pixels(`${at}piece-${n}-light-${id}.webp`)]), w = f.width, F = new Uint8Array(w * w * 4); for (let i = 0; i < w * w; i++) { F[i * 4] = f.data[i * 4]; F[i * 4 + 1] = f.data[(i + w * w) * 4]; F[i * 4 + 2] = f.data[(i + w * w * 2) * 4]; F[i * 4 + 3] = f.height > w * 3 ? f.data[(i + w * w * 3) * 4] : 255; } return { name: n, grain: p.grain || 0, colour: tex(new Uint8Array(c.data.buffer), c.width, c.width, true), form: tex(F, w, w), light: tex(new Uint8Array(l.data.buffer), l.width, l.height) }; })]);
    glb.scene.updateMatrixWorld(true); const move = new THREE.Matrix4().makeTranslation(p.at[0], p.at[2], -p.at[1]); for (const o of own) { const s = glb.scene.getObjectByName(o.name), q = s.geometry; const m = new THREE.Mesh(q, this.blank); m.name = o.name; m.userData = { element: p.element, material: p.material, spec: group.userData.spec[p.material], kind: o.name, piece: o, plain: p.plain }; m.matrixAutoUpdate = false; m.matrix.multiplyMatrices(move, s.matrixWorld); m.matrixWorld.copy(m.matrix); group.add(m); group.userData.parts.push(m); }
    for (const m of group.userData.parts) if (m.userData.kind?.split('|').pop() === p.instead && m.userData.element === p.element) { m.userData.twin = true; m.userData.gone = p.plain; } this.dressed?.(); if (this.group === group) { const e = this.expo; this.cutTo(); this.expo = e; } // or the simple figure stays as blotches in the fine one
  }
  lay(group) { const t = group.userData.fine; this.shared.tFine.value = t || (this.blankPage ||= Object.assign(new THREE.DataArrayTexture(new Uint8Array(4), 1, 1, 1), { needsUpdate: true })); if (!t) this.shared.uFine.value = 0; this.reset(); }
  // The next picture owes nothing to the last one: the eyes are set down somewhere else, or in another time. Without this, pieces of the old view smear across the new one.
  cutTo() { this.was = null; this.melt = 0; this.expo = 0; this.reset(); }
  show(group) {
    if (group !== this.group) this.cutTo();
    if (this.wear && !group.userData.weathered && group.userData.nav?.terrain) { group.userData.weathered = true; weather(group.userData.parts.filter(m => this.wear[m.userData.material] && !m.userData.piece), lie(group.userData.nav.terrain)); }
    if (this.nature) this.scene.remove(this.nature.rest); this.nature = group.userData.chart ? group.userData.nature ||= Object.assign(new Nature(this, group, group.userData.chart, group.userData.nav.terrain), { id: this.natures = (this.natures || 0) + 1 }) : null;
    if (group.userData.nav?.cascades?.length || group.userData.nav?.washes?.length) { const q = group.userData.wash ||= washes(group.userData.nav); this.shared.tWash.value = q.t; this.shared.uWashBox.value.set(...q.box); }
    if (this.nature) { if (!this.nature.planted) this.nature.plant(FRAG.slice(0, FRAG.indexOf('void main(){')), NOISE, SKY, CLOUDS); this.scene.add(this.nature.rest); }
    this.falls = group.userData.nav?.falls?.length ? group.userData.falls ||= new Falls(this, group.userData.nav, FRAG.slice(0, FRAG.indexOf('void main(){')), NOISE) : null;
    this.cascades = group.userData.nav?.cascades?.length ? group.userData.cascades ||= new Cascades(this, group.userData.nav, FRAG.slice(0, FRAG.indexOf('void main(){')), NOISE) : null;
    this.lay(group); const hour = group.userData.light.box.hour || this.light; if (hour !== this.now) this.hour(hour);
    if (this.group) this.scene.remove(this.group); this.group = group; this.scene.add(group); const { light } = group.userData, st = this.now.step, u = this.shared, o = light.box.origin, n = light.box.size; u.tLight.value = light.a; u.tLean.value = light.b; u.uGrid.value.set(n[0], n[2], n[1]); this.raw = light;
    // the shader looks up with x east, y up, z towards plan north
    u.uBox0.value.set(o[0], o[2], -o[1]); u.uBox1.value.set((n[0] - 1) * st, (n[2] - 1) * st, -(n[1] - 1) * st); this.stale = true; this.nearAt = null; this.reset();
  }
  reset() { this.still = 0; }
  // A time the visitor has left: its shapes, its stored light and its pictures go out of memory. What it shares with the time now shown is sent again by itself.
  free(group) {
    if (group === this.group) return; const { light, fine, nature, falls, parts } = group.userData, folk = new Set(parts.map(m => m.userData.folk).filter(Boolean)), used = new Set();
    for (const m of parts) { m.geometry.dispose(); if (m.isInstancedMesh) m.dispose(); } for (const [k, c] of Object.entries(this.copies || {})) { const own = parts.find(m => m.userData.piece?.paint && k.endsWith('/' + m.userData.piece.name)); if (own) { delete this.copies[k]; const q = own.userData.piece; for (const t of [q.colour, q.form, q.paint]) t.dispose(); } } for (const m of parts) if (m.userData.piece && !m.userData.piece.paint) for (const k of ['colour', 'form', 'light']) m.userData.piece[k]?.dispose(); for (const t of [group.userData.stock?.t, group.userData.wash?.t, light.a, light.b, fine, ...[...folk].flatMap(f => [f.colour, f.form])]) t?.dispose();
    for (const own of [nature, falls]) if (own) { for (const o of [own.live, own.rest]) o?.traverse(m => { if (m.isMesh) { m.geometry.dispose(); m.material.dispose(); } }); for (const k of ['tMask', 'tRise', 'tTop']) own.uniforms[k]?.value?.dispose(); }
    this.scene.traverse(m => { if (m.material) used.add(m.material); }); for (const [k, m] of this.mats) if (!used.has(m)) { m.dispose(); this.mats.delete(k); }
  }
  // Seen from high above, the shadow picture covers the whole place, r metres each way round a spot; null: round the visitor again.
  wideShade(at, r) { if (!at && !this.whole) return; if (at) { this.whole ||= this.sunbox; this.sunbox = { at: [at[0], at[1]], r, level: at[2] }; } else { this.sunbox = this.whole; this.whole = null; } this.stale = true; this.melt = 1; this.reset(); }
  // A company of figures that belongs to one building (`crews` in place.json), with a model and pictures of its own, fetched when the visitor comes near.
  company(x, y) {
    const g = this.group, q = this.here; if (!q || (g.userData.pages && !g.userData.fine)) return;
    for (const c of g.userData.crews || []) if (!c.asked && Math.hypot(x - c.at[0], y - c.at[1]) < c.near) { c.asked = true; this.fetchCrew(q, g, c).catch(e => { c.asked = false; console.warn(e.message); }); }
  }
  async fetchCrew({ base }, group, c) {
    const at = base + (this.touch ? 'small/' : ''), old = this.shared.tPeople.value, tex = (d, srgb) => { const t = new THREE.DataTexture(new Uint8Array(d.data.buffer), d.width, d.height); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = old.anisotropy; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
    const [glb, colour, form] = await Promise.all([shape(`${base}crew-${c.name}.glb`), ...['colour', 'form'].map(k => pixels(`${at}crew-${c.name}-${k}.webp`))]), folk = { name: c.name, colour: tex(colour, true), form: tex(form) }, Y = new THREE.Vector3(0, 1, 0); glb.scene.updateMatrixWorld(true); const alive = c.stir || {};
    for (const kind of new Set(c.who.map(w => w[0]))) for (const far of [false, true]) {
      const s = glb.scene.getObjectByName(kind + (far ? '_far' : '')); if (!s) throw new Error('no figure ' + kind);
      group.userData.crowd(s.geometry, c.who.filter(w => w[0] === kind).map(([, x, y, z, turn = 0, size = 1]) => new THREE.Matrix4().compose(V3(x, y, z), new THREE.Quaternion().setFromAxisAngle(Y, turn), new THREE.Vector3(size, size, size)).multiply(s.matrixWorld)), { element: c.element, material: 'person', reading: c.reading, spec: group.userData.spec.person, kind, folk, ...(alive[kind] ? { stirs: true } : {}) }, far ? undefined : 14, far ? 14 : undefined, `${c.name}|${kind}`);
    }
    const mine = group.userData.parts.filter(m => m.userData.folk === folk); for (const m of mine) if (m.userData.far !== undefined) { const n = mine.find(q => q.name === m.name && q.userData.near !== undefined); m.userData.mate = n; m.userData.S = n.userData.S; }
    for (const kind in alive) { const s = ['', '_far'].map(k => glb.scene.getObjectByName(kind + k)); (group.userData.stirring ||= new Stirring(this)).add(...s, c.who.filter(w => w[0] === kind).map(w => w.slice(1)), alive[kind], group.userData.spec.person, folk); } // these move, so they are drawn over the finished view; their resting shapes only show where the evidence is coloured in
    c.here = true; this.stale = true; this.nearAt = this.cut = null; this.dressed?.(); this.reset();
  }
  // A longer lens for staged views: 1 is the plain view, 2 shows half as much.
  // The visitor's own width of view: 1 as made, more to see wider.
  widen(s) { this.span = s; if (this.wide) this.lens(this.zoom || 1); }
  lens(k) { this.zoom = k; this.camera.fov = Math.atan(Math.tan(this.wide * Math.PI / 360) * (this.span || 1) / k) * 360 / Math.PI; this.camera.updateProjectionMatrix(); this.still = 0; this.cut = null; }
  // Those who walk, over the finished view. Returns whether any is in view.
  folk(c, time) {
    const g = this.gl, o = this.group.userData, people = o.parts.find(m => m.userData.material === 'person'); this.shared.uWashT.value = time; const runs = this.falls?.step(c, time, this.shown || this.sum.texture), pours = this.cascades?.step(c, time, this.shown || this.sum.texture); const troop = this.peopled && o.troupes.length, told = !!people?.material.uniforms?.uEvidence?.value.w; if (o.stirring && o.told !== told) { o.told = told; for (const m of o.parts) if (m.userData.stirs) m.visible = told; this.still = 0; } const alive = o.stirring && !told ? o.stirring.step(time, c) : 0; if (!troop && !this.nature && !runs && !pours && !alive) return this.clear(); if (troop) o.walkers ||= new Walkers(this, this.group); const n = o.walkers && people && !people.material.uniforms.uEvidence.value.w ? o.walkers.step(time, c) : 0; if (!n && !this.nature && !runs && !pours && !alive) return this.clear();
    this.behind.tDepth.value = this.main.depthTexture; this.behind.uPx.value.set(1 / this.w, 1 / this.h); this.behind.uNF.value.set(c.near, c.far); this.wipe(this.stage); if (n) g.render(o.walkers.scene, c); if (alive) g.render(o.stirring.scene, c); if (this.nature) { this.nature.step(c, time, this.shown || this.sum.texture); g.render(this.nature.live, c); } if (runs) g.render(this.falls.live, c); if (pours) g.render(this.cascades.live, c); this.empty = false; return true;
  }
  // Empty a layer by drawing over all of it. Safer than the clear command alone, which never reaches a multisampled layer.
  wipe(target) { const g = this.gl; this.sponge ||= new THREE.ShaderMaterial({ glslVersion: G, vertexShader: 'void main(){ gl_Position=vec4(position.xy,1.,1.); }', fragmentShader: 'precision mediump float; out vec4 c; void main(){ c=vec4(0.); }', blending: THREE.NoBlending, depthFunc: THREE.AlwaysDepth }); this.quad.material = this.sponge; g.setRenderTarget(target); g.setClearColor(0, 0); g.clear(); g.setClearColor(0, 1); g.render(this.flat, FULL); }
  clear() { if (!this.empty) { this.wipe(this.stage); this.empty = true; } return false; }
  // Flames near the visitor. Returns whether any is in view.
  fire(c, time) {
    const { hot } = this.group.userData; if (!this.flames) { const N = 160, g = new THREE.PlaneGeometry(1, 1).translate(0, .5, 0); this.flames = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({ glslVersion: G, vertexShader: FIREV, fragmentShader: FIREF, defines: this.light.view?.hearth ? { HEARTH: 1 } : {}, uniforms: { uEye: { value: new THREE.Vector3() }, tDepth: { value: null }, uPx: { value: new THREE.Vector2() }, uNF: { value: new THREE.Vector2(c.near, c.far) }, uTime: { value: 0 } }, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, depthTest: false, depthWrite: false, side: THREE.DoubleSide }), N); this.flames.frustumCulled = false; this.hearth = new THREE.Scene(); this.hearth.add(this.flames); }
    const f = new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse)), s = new THREE.Sphere(new THREE.Vector3(), .8), near = []; for (let i = 0; i < hot.length; i += 3) { if (hot.of[i / 3].userData.reading && !hot.of[i / 3].visible) continue; /* a fire that belongs to a reading that is not shown */ s.center.set(hot[i], hot[i + 1] + 1.4, hot[i + 2]); const d = s.center.distanceTo(c.position); if (d < 90 && f.intersectsSphere(s)) near.push([d, i]); }
    near.sort((a, b) => a[0] - b[0]); const M = this.flames, t = new THREE.Matrix4(), great = this.group.userData.nav?.blaze || []; let n = Math.min(near.length, 48); for (let k = 0; k < n; k++) M.setMatrixAt(k, t.makeScale(...Array(3).fill(this.flameSize(hot.of[near[k][1] / 3].userData.element))).setPosition(hot[near[k][1]], hot[near[k][1] + 1], hot[near[k][1] + 2])); for (const [x, y, z, h] of great) if (n < 160) M.setMatrixAt(n++, t.makeScale(h, h, h).setPosition(x, z - 1 - (1 - h) * .42, -y)); /* a building on fire: seen from any distance */ M.count = n; M.instanceMatrix.needsUpdate = true;
    const u = M.material.uniforms; u.uEye.value.copy(c.position); u.tDepth.value = this.main.depthTexture; u.uPx.value.set(1 / this.blaze.width, 1 / this.blaze.height); u.uTime.value = time; u.uNF.value.set(c.near, c.far); const birds = [this.birds(c, time), this.drift(c, time)].some(Boolean), smoky = this.smoke(), hot_ = n > 0 || smoky; if (hot_ || this.lit) this.wipe(this.blaze); if (hot_) this.gl.render(this.hearth, c); this.lit = hot_; this.finish.uniforms.tFire.value = hot_ ? this.blaze.texture : this.none(); return hot_ || birds;
  }
  none() { if (!this.blank0) { this.blank0 = new THREE.DataTexture(new Uint8Array(4), 1, 1); this.blank0.needsUpdate = true; } return this.blank0; }
  // Birds go straight onto the finished picture, which is new every time. No layer can then keep an old one.
  soar(c) { if (!this.wings?.visible && !this.flakes?.visible) return; const u = this.wings.material.uniforms; u.tDepth.value = this.main.depthTexture; u.uPx.value.set(1 / this.w, 1 / this.h); u.uExp.value = this.finish.uniforms.uExp.value; u.uMood.value = this.finish.uniforms.uMood.value; this.gl.setRenderTarget(null); this.gl.render(this.sky2, c); }
  // Snow or petals in the air (view.drift): n pieces in a box that goes with the visitor, or stays over one spot (at: [x, y, half width, half depth, floor, ceiling]).
  drift(c, time) {
    const q = this.drifting, near = q && (!q.at || Math.hypot(q.at[0] - c.position.x, q.at[1] + c.position.z) < 60); if (this.flakes) this.flakes.visible = !!near; if (!near || !this.sky2) return false;
    if (!this.flakes) { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); const b = this.wings.material; this.flakes = new THREE.Mesh(g, new THREE.ShaderMaterial({ glslVersion: G, vertexShader: DRIFTV, fragmentShader: DRIFTF, uniforms: { ...b.uniforms, uMid: { value: new THREE.Vector3() }, uHalf3: { value: new THREE.Vector3() }, uSort: { value: new THREE.Vector4() }, uTone: { value: new THREE.Vector3() } }, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, depthTest: false, depthWrite: false, side: THREE.DoubleSide })); this.flakes.frustumCulled = false; this.sky2.add(this.flakes); }
    const u = this.flakes.material.uniforms, a = q.at; this.flakes.geometry.instanceCount = Math.round((q.n || 900) * (this.touch ? .6 : 1)); a ? (u.uMid.value.set(a[0], (a[4] + a[5]) / 2, -a[1]), u.uHalf3.value.set(a[2], (a[5] - a[4]) / 2, a[3])) : (u.uMid.value.copy(c.position), u.uHalf3.value.set(...(q.box || [13, 8, 13]))); u.uSort.value.set(q.petals ? 1 : 0, q.speed || (q.petals ? .55 : .9), q.size || (q.petals ? .045 : .014), q.wind || .25); u.uTone.value.set(...(q.tone || [1.1, 1.15, 1.25])); return true;
  }
  birds(c, time) {
    const list = this.group.userData.flocks; if (!this.wings) { const q = [], v = (x, y, z) => q.push(x, y, z); for (const s of [-1, 1]) { v(0, 1, .07); v(0, 0, -.07); v(s * .17, .6, .05); v(s * .17, .6, .05); v(0, 0, -.07); v(s * .19, .3, -.05); v(s * .17, .6, .05); v(s * .19, .3, -.05); v(s * .33, .2, -.06); } v(0, 1, .17); v(-.035, .7, 0); v(.035, .7, 0); v(-.035, .7, 0); v(.035, .7, 0); v(0, .2, -.13); v(0, .4, -.08); v(-.05, .2, -.2); v(.05, .2, -.2); const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(q, 3)); g.setAttribute('seat', new THREE.InstancedBufferAttribute(new Float32Array(400), 4)); this.wings = new THREE.Mesh(g, new THREE.ShaderMaterial({ glslVersion: G, vertexShader: BIRDV, fragmentShader: BIRDF, uniforms: { tDepth: { value: null }, uPx: { value: new THREE.Vector2() }, uNF: this.flames.material.uniforms.uNF, uTime: this.flames.material.uniforms.uTime, uExp: { value: 1 }, uMood: { value: null } }, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, depthTest: false, depthWrite: false, side: THREE.DoubleSide })); this.wings.frustumCulled = false; this.sky2 = new THREE.Scene(); this.sky2.add(this.wings); }
    const a = this.wings.geometry.attributes.seat; let k = 0; for (const [x, y, z, r, n] of list) if (Math.hypot(x - c.position.x, y + c.position.z) < 170) for (let i = 0; i < n && k < 100; i++) a.setXYZW(k++, x, z, -y, r); this.wings.geometry.instanceCount = k; this.wings.visible = k > 0; a.needsUpdate = true; return k > 0;
  }
  // Smoke of far hearths for the view from high up (`hearths`: how many, how high, how thick): over houses of afar-<time>.glb and of the model, spread evenly.
  hearths() {
    const G = this.group.userData; if (G.hearths) return G.hearths; const [n, high = 26, thick = .5] = this.aloft.hearths, all = []; for (const m of G.parts) if (m.isInstancedMesh && m.userData.element === 'neighbours' && this.aloft.tops?.[m.userData.material] === 1) { const { S } = m.userData; for (let i = 0; i < S.length; i += 4) all.push([S[i], S[i + 1], S[i + 2]]); }
    const mix = i => { const v = Math.sin(i * 12.9898 + 4.1) * 43758.5453; return v - Math.floor(v); }; all.sort((a, b) => mix(a[0] + a[2] * 1.7) - mix(b[0] + b[2] * 1.7)); const near = all.filter(q => Math.hypot(q[0], q[2]) < 1500 && Math.hypot(q[0], q[2]) > 90).slice(0, n); return G.hearths = near.map(([x, y, z], i) => [x, -z, y + 2, high * (.6 + .8 * mix(i)), thick]);
  }
  smoke() {
    const near = this.group.userData.nav?.smoke || [], list = this.group.userData.wide && this.aloft?.hearths ? this.group.userData.reeks ||= [...near.filter(q => q[5]), ...this.hearths()] : near; if (!this.plumes && list.length) { const g = new THREE.InstancedBufferGeometry(), q = [], idx = [], n = 8; for (let j = 0; j <= n; j++) for (const x of [-.5, .5]) q.push(x, j / n, 0); for (let j = 0; j < n; j++) { const a = j * 2; idx.push(a, a + 1, a + 3, a, a + 3, a + 2); } g.setAttribute('position', new THREE.Float32BufferAttribute(q, 3)); g.setIndex(idx); g.setAttribute('seat', new THREE.InstancedBufferAttribute(new Float32Array(1200), 4)); g.setAttribute('much', new THREE.InstancedBufferAttribute(new Float32Array(600), 2)); const k = this.sky; this.plumes = new THREE.Mesh(g, new THREE.ShaderMaterial({ glslVersion: G, vertexShader: SMOKEV, fragmentShader: SMOKEF, uniforms: { ...this.flames.material.uniforms, uSun: k.uSun, uSunCol: k.uSunCol, uHorizon: k.uHorizon, uZenith: k.uZenith }, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, depthTest: false, depthWrite: false, side: THREE.DoubleSide })); this.plumes.frustumCulled = false; this.plumes.renderOrder = -1; this.hearth.add(this.plumes); }
    if (!this.plumes) return false; const { seat, much } = this.plumes.geometry.attributes, n = Math.min(300, list.length); if (this.smoking !== list) { this.smoking = list; list.slice(0, n).forEach(([x, y, z, h, a, lit = 0], i) => { seat.setXYZW(i, x, z, -y, h); much.setXY(i, a, lit); }); seat.needsUpdate = much.needsUpdate = true; this.plumes.geometry.instanceCount = n; this.plumes.visible = n > 0; } return n > 0;
  }
  shadowCamera(c, r, size) { const S = this.sky.uSun.value, D = Math.max(450, r * 1.3), k = new THREE.OrthographicCamera(-r, r, r, -r, 1, 2 * D); k.position.copy(c).addScaledVector(S, D); k.lookAt(c); k.updateMatrixWorld(true); const v = c.clone().applyMatrix4(k.matrixWorldInverse), t = 2 * r / size; k.position.addScaledVector(new THREE.Vector3().setFromMatrixColumn(k.matrixWorld, 0), Math.round(v.x / t) * t - v.x).addScaledVector(new THREE.Vector3().setFromMatrixColumn(k.matrixWorld, 1), Math.round(v.y / t) * t - v.y); k.updateMatrixWorld(true); k.updateProjectionMatrix(); return k; }
  // Where every copy of every shape stands goes to the graphics card once, as a picture: 5 dots for each copy [its matrix in three rows; middle and size; place in the stored light, and how far away
  // its twin takes over]. What changes as the view moves is only `ids`, the numbers of the copies to draw: one short list for all shapes, each with a stretch of its own (u.base). Sending the
  // places themselves again took 400 calls and 1.5 megabytes for every picture of a flight, and closed the page on a phone.
  stock(group) {
    const G = group.userData; if (G.restock) {
      G.restock = false; const L = G.parts.filter(m => m.userData.M), N = L.reduce((n, m) => n + m.userData.all, 0); let s = G.stock, at = 0;
      if (!s || s.room < N) { s?.t.dispose(); const rows = Math.ceil((N + 1024) / 256), t = new THREE.DataTexture(new Float32Array(rows * 5120), 1280, rows, THREE.RGBAFormat, THREE.FloatType); s = G.stock = { room: rows * 256, t, ids: new THREE.InstancedInterleavedBuffer(new Float32Array(rows * 256), 1).setUsage(THREE.DynamicDrawUsage) }; }
      const d = s.t.image.data; for (const m of L) {
        const u = m.userData, { M, S, spots } = u, far = u.near === undefined; u.base = at; for (let i = 0; i < u.all; i++, at++) { const o = at * 20, k = i * 16; for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) d[o + r * 4 + c] = M[k + c * 4 + r]; d.set(S.subarray(i * 4, i * 4 + 3), o + 12); d[o + 15] = S[i * 4 + 3] * .6; if (spots) { d[o + 16] = spots[i * 2]; d[o + 17] = spots[i * 2 + 1]; } d[o + 18] = u.two ? far ? -u.far : u.near : 1; }
        const p = m.geometry.attributes.pick; if (p?.data !== s.ids || p.offset !== u.base) m.geometry.setAttribute('pick', new THREE.InterleavedBufferAttribute(s.ids, 1, u.base));
      } s.t.needsUpdate = true;
    } this.tStock.value = G.stock.t;
  }
  thin(test, near, keep, roam = 1.2) { // choose which copies are drawn, and in which detail. keep: for the visitor's own view, where both copies are drawn near the border and the shader lets one take over from the other
    this.stock(this.group); const { ids } = this.group.userData.stock, P = ids.array; let lo = Infinity, hi = -1; if (keep) this.shared.uSwap.value = near;
    for (const m of this.group.userData.parts) {
      const u = m.userData; if (!u.M || !m.visible) continue; const { S, base } = u, edge = (u.near ?? u.far) * near, far = u.near === undefined; let n = 0;
      for (let i = 0; i < u.all; i++) {
        const k = test(S[i * 4], S[i * 4 + 1], S[i * 4 + 2], S[i * 4 + 3]); if (k === null) continue;
        if (u.two && (keep ? (far ? k < edge * .85 - roam - .2 : k > edge * 1.15 + roam + .2) : far === k < edge)) continue;
        const at = base + n++; if (P[at] !== base + i) { P[at] = base + i; if (at < lo) lo = at; if (at > hi) hi = at; }
      }
      m.count = n;
    }
    if (hi >= 0) { ids.addUpdateRange(lo, hi - lo + 1); ids.needsUpdate = true; } // nothing changed: the graphics card has these very copies already
  }
  shadeInto(target, cam, u) { const parts = this.group.userData.parts, hid = []; for (const m of parts) if (m.visible && (m.userData.material === 'ash' || m.userData.spec?.extras?.stained || m.userData.solid === false || m.userData.hill || (this.nature && ['sea', 'water', 'pool'].includes(m.userData.material)))) { m.visible = false; hid.push(m); } this.dome.visible = false; const rest = this.nature?.rest; if (rest) rest.visible = false; for (const m of this.grass || []) m.visible = false; this.scene.overrideMaterial = this.depth; this.gl.setRenderTarget(target); this.gl.clear(); this.gl.render(this.scene, cam); this.gl.setRenderTarget(null); this.scene.overrideMaterial = null; this.dome.visible = true; if (rest) rest.visible = true; for (const m of this.grass || []) m.visible = true; hid.forEach(m => { m.visible = true; }); u.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); }
  // glide: the view is on its way through the air. { up: metres above the ground, to: { x, y, z, yaw } where it will land }. What belongs to the landing place (near shadows, grass)
  // is made ready there at once and not again on the way.
  draw({ x, y, z, yaw, pitch, moving, ink = 0, time = 7, dt = 1 / 60, real = dt, glide = null }) {
    { const near = glide ? Math.max(.12, Math.min(glide.near ?? 30, (glide.up - 10) * .2, (glide.by ?? 1e9) * .2)) : this.zoom > 1.5 ? .12 * this.zoom ** 2 : .12; /* by: how far the nearest place where one stands is. On top of a pyramid the land lies far below, yet the floor is close */ if (Math.abs(this.camera.near - near) > 1e-6) { this.camera.near = near; this.camera.updateProjectionMatrix(); } } // from high up, a near edge of 12 cm leaves too few steps of depth: roofs and ground would fight for the front; the same holds for a long lens
    if (this.aloft) { const t = glide ? Math.max(0, Math.min(1, (glide.up - 5) / 45)) : 0; this.raise(t * t * (3 - 2 * t)); const s = this.aloft.seen, up = s && Math.hypot(x - s[0], y - s[1]) < s[2] ? Math.max(0, Math.min(1, (z - 10) / 30)) : 0; if (up) { const q = this.shared, a = this.aloft; q.uAloft.value.w = Math.max(q.uAloft.value.w, a.life * up); q.uVista.value.z = Math.max(q.uVista.value.z, a.fields * up); q.uVista.value.w = Math.max(q.uVista.value.w, a.roofs * up); this.high = null; } } // a visitor on a high place inside `seen` keeps the detail of the city below
    { const seen = this.aloft?.seen, far = !!glide && glide.up > 3 || !!seen && Math.hypot(x - seen[0], y - seen[1]) < seen[2]; if (far !== !!this.group.userData.wide) { this.group.userData.wide = far; for (const m of this.group.userData.parts) if (m.userData.afar) m.visible = far; this.cut = null; if (far) this.stale = true; } }
    this.bound = glide ? V3(glide.to.x, glide.to.y, glide.to.z) : null; const key = [x, y, z, yaw, pitch].map(v => v.toFixed(4)).join() + ink, seen = this.seen, turned = seen ? Math.abs(Math.atan2(Math.sin(yaw - seen[3]), Math.cos(yaw - seen[3]))) + Math.abs(pitch - seen[4]) : 9, jump = !glide && (!seen || Math.hypot(x - seen[0], y - seen[1], z - seen[2]) > 2.5 || turned > .7); this.seen = [x, y, z, yaw, pitch];
    if (jump) { this.gliding = 0; this.was = null; } else if (glide) this.gliding = LAST; else if (key !== this.key && (moving || turned > 0)) this.gliding = Math.max(this.gliding, REST); // walking and looking round are drawn like the flight: one picture alone sparkles
    const smooth = glide || this.gliding > 0, land = glide?.to || { x, y, z, yaw }, roam = glide ? Math.max(3, glide.up * .08) : 1.2;
    const g = this.gl, c = this.camera, w = this.w, h = this.h, u = this.shared; c.position.copy(V3(x, y, z)); c.rotation.set(pitch, -yaw, 0); c.clearViewOffset(); c.updateMatrixWorld(true); g.info.reset(); this.approach(x, y); this.company(x, y); if (this.height) this.meadow(this.height); if (this.nature) this.nature.up = glide?.up || 0;
    if (this.group.userData.fine && u.uFine.value < 1) { u.uFine.value = Math.min(1, u.uFine.value + dt / 1.5); this.still = 0; this.gliding = Math.max(this.gliding, REST); } // the finer light grows in, so the walls do not jump when it arrives
    const rested = this.still; if (key !== this.key) { this.key = key; this.still = 0; } if (smooth) this.still = 0;
    const N = moving ? 1 : this.touch ? 12 : 20; if (this.still >= N && !this.stale) { const easing = this.adjust(dt); if (easing || (this.burning && Math.abs(time - this.burnt) > (this.touch ? .045 : .03))) { this.burnt = time; this.finish.uniforms.uExp.value = this.expo; this.folk(c, time); this.fire(c, time); this.quad.material = this.finish; g.setRenderTarget(null); g.render(this.flat, FULL); this.soar(c); this.over?.(g, c, this.main.depthTexture, this.stage.texture, w, h); } return easing; }
    const detail = (this.tier > 1 ? 1 : .6) * (this.lean ? .6 : 1);
    if (this.sunbox.follow && Math.hypot(x - this.sunbox.at[0], y - this.sunbox.at[1]) > this.sunbox.r * .3) { this.sunbox = { ...this.sunbox, at: [x, y] }; this.stale = true; } // a long place: the wide shadow picture moves along with the visitor
    if (this.stale) { this.stale = false; const { at, r } = this.sunbox, k = this.shadowCamera(V3(at[0], at[1], this.sunbox.level ?? (this.sunbox.follow ? this.camera.position.y : 2)), r, this.farMap.width), f = new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(k.projectionMatrix, k.matrixWorldInverse)), s = new THREE.Sphere(), dot = 2 * r / this.farMap.width; this.thin((a, b, d, r) => { s.center.set(a, b, d); s.radius = r; return r < dot || !f.intersectsSphere(s) ? null : 1e9; }, 1); /* only what stands in this picture, and nothing smaller than one of its dots: drawing the whole land here, on every long walk, was 36 million faces at once and closed the page on a phone */ this.shadeInto(this.farMap, k, u.uFar.value); if (r > 400) u.uFar.value.multiply(new THREE.Matrix4().makeTranslation(this.sky.uSun.value.clone().multiplyScalar(r / 520))); /* a wide picture is coarse: ground that leans a little would shade itself in stripes */ this.nearAt = null; this.cut = null; }
    const ahead = V3(land.x, land.y, land.z - 1); /* round the visitor, not before them: whoever looks round needs no new shadows, and drawing them again costs a jolt */ if (!this.nearAt || this.nearAt.distanceTo(ahead) > 6) { if (smooth && this.nearAt) this.melt = Math.max(this.melt || 0, .6); this.nearAt = ahead.clone(); const R = 32, k = this.shadowCamera(ahead, R, this.nearMap.width), f = new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(k.projectionMatrix, k.matrixWorldInverse)), s = new THREE.Sphere(), e = this.bound || c.position; this.thin((a, b, d, r) => { s.center.set(a, b, d); s.radius = r; return f.intersectsSphere(s) ? Math.max(0, Math.hypot(a - e.x, b - e.y, d - e.z) - 7) : null; }, detail); this.shadeInto(this.nearMap, k, u.uNear.value); this.cut = null; }
    u.uTexel.value.set(1 / this.farMap.width, 0, 2.1 / this.nearMap.width, 0);
    const q = this.cut; if (!q || q.p.distanceTo(c.position) > Math.min(roam, q.roam) || q.d.dot(c.getWorldDirection(new THREE.Vector3())) < (this.touch ? .968 : .992)) { const wide = c.clone(), T = Math.tan(c.fov * Math.PI / 360), more = q => Math.tan(Math.min(1.4, Math.atan(q) + (this.touch ? .30 : .19))); wide.fov = Math.atan(more(T)) * 360 / Math.PI; wide.aspect = more(T * c.aspect) / more(T); wide.updateProjectionMatrix(); /* room to turn 11 degrees each way, 17 on a phone: choosing anew sends megabytes to the graphics card, and a phone closes the page when too much is on its way */ const f = new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(wide.projectionMatrix, c.matrixWorldInverse)), s = new THREE.Sphere(), e = c.position; this.thin((a, b, d, r) => { s.center.set(a, b, d); s.radius = r + roam + .3; const D = Math.hypot(a - e.x, b - e.y, d - e.z); return D > r * 900 || !f.intersectsSphere(s) ? null : Math.max(0, D - r * .6); }, detail, true, roam); this.cut = { roam, p: c.position.clone(), d: c.getWorldDirection(new THREE.Vector3()) }; }
    const i = this.still, hal = (n, b) => { let f = 1, r = 0; while (n > 0) { f /= b; r += f * (n % b); n = Math.floor(n / b); } return r; }; const turn = smooth ? this.turn = ((this.turn || 0) + 1) % 16 : i, j = smooth ? turn % 8 + 1 : i, was = this.was, is = new THREE.Matrix4().multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); u.uSeed.value = turn; u.uDim.value = .3 / (this.goal || 1); const jx = j ? hal(j, 2) - .5 : 0, jy = j ? hal(j, 3) - .5 : 0; this.behind.uJit.value.set(-jx / w, jy / h); if (j) c.setViewOffset(w, h, jx, jy, w, h);
    if (this.warm !== this.group) { this.warm = this.group; g.setRenderTarget(this.main); g.compile(this.scene, c); if (this.falls) { g.setRenderTarget(this.stage); g.compile(this.falls.live, c); } if (this.cascades) { g.setRenderTarget(this.stage); g.compile(this.cascades.live, c); } } // every surface of the place is made ready now; left to the first time it is seen, each would stop the walk for a moment
    const pools = this.nature ? this.nature.beds.filter(([p]) => p.userData.drawn === false && p.visible) : []; this.nature?.aim(c); pools.forEach(([p]) => { p.visible = false; }); g.setRenderTarget(this.main); g.clear(); g.render(this.scene, c); pools.forEach(([p]) => { p.visible = true; }); this.calls = g.info.render.calls; this.tris = g.info.render.triangles;
    const nf = [c.near, c.far], tan = Math.tan(c.fov * Math.PI / 360); let img = this.main.texture; const run = (mat, set, to) => { for (const k in set) { const v = mat.uniforms[k]; Array.isArray(set[k]) ? v.value.fromArray(set[k]) : v.value = set[k]; } this.quad.material = mat; g.setRenderTarget(to); g.render(this.flat, FULL); };
    if (this.tier > 0) { this.ao.uniforms.uDusty.value = this.light.view?.dusty ?? 1; this.ao.uniforms.uVeilAt.value.x = time; this.ao.uniforms.uCam.value.copy(c.matrixWorld); run(this.ao, { tDepth: this.main.depthTexture, tIn: img, uPx: [1 / w, 1 / h], uNF: nf, uTan: [tan * c.aspect, tan], uSeed: turn }, this.post); img = this.post.texture; }
    if (smooth) {
      if (!this.trail) { this.trail = [this.hold(w, h), this.hold(w, h)]; if (rested > 1 && this.was) { this.copy.blending = THREE.NoBlending; run(this.copy, { tIn: this.sum.texture, uAlpha: 1 }, this.trail[0]); } else this.was = null; } /* the first step or turn goes on from the finished picture, so nothing jumps */ const [a, b] = this.trail, v = this.glider.uniforms, back = new THREE.Matrix4().multiplyMatrices(c.matrixWorld, c.projectionMatrixInverse), melt = this.melt || 0;
      v.uIs.value.multiplyMatrices(is, back); v.uWas.value.multiplyMatrices(was || is, back); const beats = Math.min(12, real * 60), ease = 1 - (glide ? .9 : .86) ** beats; // by the clock, not by the count of pictures: on a slow device the old ones would hang in the air for many seconds
      run(this.glider, { tIn: img, tOld: a.texture, tDepth: this.main.depthTexture, uPx: [1 / w, 1 / h], uExp: this.expo || 1, uAlpha: this.was ? ease * (1 - .5 * melt) : 1, uMelt: melt, uNF: nf }, b); this.trail = [b, a]; this.was = is; this.melt = melt < .05 ? 0 : melt * .93 ** beats; img = b.texture;
      if (!glide && (this.gliding -= real) <= 0) { this.copy.blending = THREE.NoBlending; run(this.copy, { tIn: img, uAlpha: 1 }, this.sum); img = this.sum.texture; this.still = real < .045 ? 8 : 1; a.dispose(); b.dispose(); this.trail = null; } // the standing picture goes on from here
    } else { this.copy.blending = i ? THREE.CustomBlending : THREE.NoBlending; run(this.copy, { tIn: img, uAlpha: 1 / (i + 1) }, this.sum); img = this.sum.texture; this.still++; this.was = is; }
    if (i === 0) this.meter(x, y, z, yaw); this.adjust(dt);
    if (i === 0 || i === 7 || i === N - 1) { let from = img; for (const b of this.blur) { run(this.down, { tIn: from, uPx: [.5 / b.width, .5 / b.height] }, b); from = b.texture; } for (let k = this.blur.length - 2; k >= 0; k--) { const b = this.blur[k]; run(this.up, { tIn: b.texture, tLow: this.blur[k + 1].texture === this.spare?.[k + 1]?.texture ? null : (k === this.blur.length - 2 ? this.blur[k + 1] : this.spare[k + 1]).texture, uPx: [1 / this.blur[k + 1].width, 1 / this.blur[k + 1].height] }, this.spare[k]); } }
    c.clearViewOffset(); this.shown = img; /* what water looks through: while the view glides, this is not yet this.sum */ { const a = this.folk(c, time), b = this.fire(c, time); this.burning = a || b; } this.burnt = time;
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
    const eye = v => this.bright / (v + .006) ** this.adapt; this.goal = Math.min(this.light.view?.pupil ?? 24, eye(Math.exp(s / m))); if (this.steady && this.open(x, y, z) > .9) this.goal = Math.min(this.goal, eye(top) * 1.12); // under an open sky a dark wall nearby does not open the eye
    this.goal *= this.eye || 1; if (!this.expo) this.expo = this.goal;
  }
  // Follows the meter by the clock, walking or standing. Returns whether it is still on its way.
  adjust(dt) { const k = Math.log(this.goal / this.expo); if (Math.abs(k) < .004) return false; this.expo *= Math.exp(k * (1 - Math.exp(-dt * 1.5))); return true; }
  size(w, h, ratio) {
    this.w = Math.max(2, Math.round(w * ratio)); this.h = Math.max(2, Math.round(h * ratio)); this.gl.setPixelRatio(1); this.gl.setSize(this.w, this.h, false); this.camera.aspect = w / h; this.wide = w < h ? 76 : 64; this.lens(this.zoom || 1); for (const t of [...(this.trail || []), this.main, this.post, this.sum, ...(this.blur || []), ...(this.spare || [])]) t?.dispose();
    const T = (a, b, more = {}) => new THREE.WebGLRenderTarget(a, b, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, ...more }); this.main = T(this.w, this.h, { depthBuffer: true, samples: this.tier > 0 ? this.touch ? 2 : (this.lean ? 2 : 4) : 0 }); this.main.depthTexture = new THREE.DepthTexture(this.w, this.h, THREE.UnsignedIntType); this.post = T(this.w, this.h); this.sum = T(this.w, this.h, { type: THREE.HalfFloatType }); this.stage?.dispose(); this.stage = T(this.w, this.h, { depthBuffer: true, samples: this.tier > 1 ? 4 : this.tier > 0 ? 2 : 0 }); this.empty = false; this.blaze?.dispose(); this.blaze = T(Math.max(2, this.w >> 1), Math.max(2, this.h >> 1)); this.blur = []; this.spare = []; for (let k = 1; k < 7; k++) { this.blur.push(T(Math.max(2, this.w >> k), Math.max(2, this.h >> k))); this.spare.push(T(Math.max(2, this.w >> k), Math.max(2, this.h >> k))); } this.trail = null; this.still = 0;
  }
}
