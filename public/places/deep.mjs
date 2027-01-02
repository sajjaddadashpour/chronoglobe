// Under water, and the animals that live there. A visitor who walks down a shore goes on along the bottom: the light turns blue-green, falls in moving nets and shafts, and the
// surface is seen from below. A place asks for it in its building code, and only then is this file fetched:
//   S.nav.deep = { level, clear: [r, g, b], far: [r, g, b], near: [r, g, b], swims: [{ kind, n, at: [x, y, z], r, speed, size, spread, turn }, …], walks: [{ kind, path: [[x, y, z], …], speed, size, rest }] }
// level: height of the sea in metres. clear: how much of red, green and blue a metre of it swallows. far, near: its own colour looking down and looking up.
// Kinds: fish, bigfish, snake (with two small hind legs), coil (an ammonite), strider (a dinosaur on two legs). Their bodies are made here from a few numbers: nothing is downloaded.
import * as THREE from 'three';

const G = THREE.GLSL3, { sin, cos, PI, hypot, max, min, abs } = Math, mix = (a, b, t) => a + (b - a) * t, ease = (a, b, x) => { const t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

// ---------- the water ----------
const WATER = `
uniform float uTime, uLevel; uniform vec3 uClear, uFarC, uNearC; uniform vec3 uSun, uSunCol, uZenith, uHorizon;
float h21(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
vec3 sunIn(){ return normalize(vec3(uSun.x*.72,sqrt(1.-.5184*(1.-uSun.y*uSun.y)),uSun.z*.72)); } // the sun's rays are bent steeper by the surface
float net(vec2 p, float t){ // the net of light that waves throw on the bottom
  vec2 q=p*1.15, i=q; float c=1.; for(int n=0;n<4;n++){ float a=t*(1.-3.5/float(n+1)); i=q+vec2(cos(a-i.x)+sin(a+i.y),sin(a-i.y)+cos(a+i.x)); c+=1./length(vec2(q.x/(sin(i.x+a)/.006),q.y/(cos(i.y+a)/.006))); } c/=4.; c=1.17-pow(c,1.4); return pow(abs(c),8.); }
float nets(vec3 P, float t){ vec3 s=sunIn(); vec2 at=P.xz+s.xz/s.y*(uLevel-P.y); vec2 w=mod(at*1.02,6.2832)-250.; float deep=clamp((uLevel-P.y)/9.,0.,1.); return mix(net(w,t*.62),net(mod(at*.57+1.7,6.2832)-250.,t*.5),.35+.3*deep); }
vec3 own(vec3 d){ float up=d.y*.5+.5; vec3 c=mix(uFarC,uNearC,smoothstep(.15,1.,up)); return c*(.72+.5*pow(max(dot(d,sunIn()),0.),5.)); } // the colour of water without end, in this direction
// light that came down to P and goes on to the eye at O
vec3 sunk(vec3 c, vec3 O, vec3 P, float lit){ float L=length(P-O), down=max(uLevel-P.y,0.); vec3 d=(P-O)/max(L,1e-3); c*=exp(-uClear*down*.55)*(.66+lit); vec3 T=exp(-uClear*L*1.0); float veil=exp(-L*.062); return mix(own(d)*(.35+.65*exp(-max(uLevel-O.y,0.)*.05)),c*T,veil*.55+.45*T.g*veil+.0); }`;
const SHEET = `
precision highp float; in vec2 u; out vec4 oC; uniform sampler2D tIn, tDepth; uniform vec2 uPx, uNF; uniform mat4 uBack; uniform vec3 uEye;
${WATER}
vec3 spot(vec2 p, out float z){ z=texture(tDepth,p).r; vec4 q=uBack*vec4(vec3(p,z)*2.-1.,1.); return q.xyz/q.w; }
void main(){ float z; vec3 P=spot(u,z), d=P-uEye; float L=length(d); d/=L; float t=uTime; bool sky=z>.999999; if(sky) L=400.;
  float top=d.y>1e-3?(uLevel-uEye.y)/d.y:1e6; vec3 c;
  if(top<L){ // the surface from below: a round window to the sky, and round it a mirror of the deep
    L=top; P=uEye+d*L; vec2 w=P.xz; float e=.07+.01*L, k=smoothstep(60.,4.,L);
    #define H(q) (vn((q)*.55+t*vec2(.31,.22))*.9+vn((q)*1.5-t*vec2(.38,-.27))*.38+vn((q)*3.9+t*vec2(.5,.7))*.13)
    float h=H(w); vec2 s=vec2(H(w+vec2(e,0.))-h,H(w+vec2(0.,e))-h)/e*(.16+.14*k); vec3 N=normalize(vec3(s.x,-1.,s.y)); float ci=-dot(d,N), s2=1.777*(1.-ci*ci); vec3 R=reflect(d,N), mir=own(vec3(R.x,-abs(R.y),R.z))*1.05;
    if(s2<1.){ vec3 O=normalize(1.333*d+(1.333*ci-sqrt(1.-s2))*N); float fr=.03+.97*pow(s2,7.); float v=pow(clamp(O.y,0.,1.),.55), sd=max(dot(O,uSun),0.); vec3 a=mix(uHorizon,uZenith,v)*1.25+uSunCol*(pow(sd,420.)*9.+pow(sd,26.)*.55); c=mix(a*vec3(.72,.96,.98),mir,fr); } else c=mir;
    c*=.93+.5*(h-.7); vec3 T=exp(-uClear*L*.8); c=mix(own(d)*(.35+.65*exp(-max(uLevel-uEye.y,0.)*.05)),c*T,exp(-L*.040)); }
  else if(sky) c=own(d)*(.35+.65*exp(-max(uLevel-uEye.y,0.)*.05));
  else { vec3 N=normalize(cross(dFdx(P),dFdy(P))); if(dot(N,d)>0.) N=-N; float up=clamp(dot(N,sunIn())*1.15+.1,0.,1.); float n=nets(P,t)*up; c=sunk(texture(tIn,u).rgb,uEye,P,n*2.6*smoothstep(0.,.5,uLevel-P.y)*exp(-(uLevel-P.y)*.05)); }
  // shafts of light that hang in the water
  float S=0., j=h21(gl_FragCoord.xy+fract(t)*17.), far=min(L,26.); for(int i=0;i<STEPS;i++){ float q=(float(i)+j)/float(STEPS); q*=q; vec3 o=uEye+d*far*q; if(o.y>uLevel) break; vec3 s=sunIn(); vec2 at=o.xz+s.xz/s.y*(uLevel-o.y); float r=vn(at*.85+t*vec2(.10,.07))*.6+vn(at*2.3-t*.12)*.4; S+=smoothstep(.50,.86,r)*q*exp(-far*q*.07)*exp(-(uLevel-o.y)*.10); }
  c+=uSunCol*vec3(.52,.95,.86)*S/float(STEPS)*.33*(.35+1.3*pow(max(dot(d,sunIn()),0.),2.));
  oC=vec4(c,1.); }`;

// ---------- bodies ----------
// A skin round a line of rings [x, y, z, half width, half height, colour above, colour below]. `part` tells the shader what it belongs to.
class Body {
  constructor() { this.p = []; this.c = []; this.w = []; this.i = []; }
  tube(R, n, part = [0, 0], tint = null) {
    const k = this.p.length / 3; R.forEach(([x, y, z, a, b, up, lo, tilt = 0], r) => { const q = R[Math.min(R.length - 1, r + 1)], o = R[max(0, r - 1)], tx = q[0] - o[0], tz = q[2] - o[2], ty = q[1] - o[1], l = hypot(tx, tz, ty) || 1, U = [-tz / l, 0, tx / l], m = hypot(...U) || 1; U[0] /= m; U[2] /= m; const V = [-(ty * U[2]) / l, 1, ty * U[0] / l]; // U: up across the line, V: to the left
      for (let i = 0; i < n; i++) { const t = i / n * 2 * PI, s = sin(t), e = cos(t); this.p.push(x + U[0] * s * b + V[0] * e * a, y + V[1] * e * a + (tx * s * b * tilt), z + U[2] * s * b + V[2] * e * a); const g = ease(-.55, .35, s), C = lo.map((v, j) => mix(v, up[j], g)); this.c.push(...(tint ? tint(r / (R.length - 1), s, C) : C)); this.w.push(...part); } });
    for (let r = 0; r + 1 < R.length; r++) for (let i = 0; i < n; i++) { const a = k + r * n + i, b = k + r * n + (i + 1) % n, c = b + n, d = a + n; this.i.push(a, b, c, a, c, d); } return this;
  }
  // a thin fin: points along its root, points along its edge; seen from both sides
  fin(A, B, col, edge, part = [0, 0], m = 5) { for (const side of [0, 1]) { const k = this.p.length / 3, n = A.length; for (let j = 0; j <= m; j++) for (let i = 0; i < n; i++) { const t = j / m; this.p.push(...A[i].map((v, c) => mix(v, B[i][c], t))); this.c.push(...col.map((v, c) => mix(v, edge[c], t) * (i % 2 ? .82 : 1.06))); this.w.push(...part); } for (let j = 0; j < m; j++) for (let i = 0; i + 1 < n; i++) { const a = k + j * n + i, b = a + 1, c = b + n, d = a + n; side ? this.i.push(a, c, b, a, d, c) : this.i.push(a, b, c, a, c, d); } } return this; }
  ball(x, y, z, r, col, part = [0, 0]) { const k = this.p.length / 3, n = 10, m = 6; for (let j = 0; j <= m; j++) for (let i = 0; i < n; i++) { const a = i / n * 2 * PI, b = (j / m - .5) * PI; this.p.push(x + r * cos(b) * cos(a), y + r * sin(b), z + r * cos(b) * sin(a)); this.c.push(...col); this.w.push(...part); } for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { const a = k + j * n + i, b = k + j * n + (i + 1) % n; this.i.push(a, a + n, b + n, a, b + n, b); } return this; }
  done() { const g = new THREE.BufferGeometry(), P = new Float32Array(this.p.length); for (let i = 0; i < P.length; i += 3) { P[i] = this.p[i]; P[i + 1] = this.p[i + 2]; P[i + 2] = -this.p[i + 1]; } g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('tone', new THREE.Float32BufferAttribute(this.c, 3)); g.setAttribute('part', new THREE.Float32BufferAttribute(this.w, 2)); g.setIndex(this.i); g.computeVertexNormals(); return g; }
}
const curve = (T, x) => { let i = 0; while (i < T.length - 2 && T[i + 1][0] < x) i++; const [a, b] = [T[i], T[i + 1]], t = ease(a[0], b[0], x); return a.slice(1).map((v, j) => mix(v, b[j + 1], t)); };
// x runs from the tail to the nose, y to the left, z up. Length 1 for all but the strider, which is given in metres.
function fish(big) {
  const b = new Body(), D = big ? [[-.5, .024, .030], [-.36, .034, .046], [-.18, .058, .080], [.05, .074, .104], [.25, .072, .098], [.38, .060, .076], [.46, .040, .046], [.5, .012, .012]] : [[-.5, .010, .022], [-.38, .018, .040], [-.18, .042, .098], [.05, .058, .138], [.24, .056, .128], [.37, .044, .092], [.46, .024, .046], [.5, .006, .012]], n = big ? 40 : 26, R = [];
  const up = big ? [.17, .17, .10] : [.10, .20, .26], lo = big ? [.60, .55, .40] : [.80, .86, .84];
  for (let i = 0; i <= n; i++) { const x = -.5 + i / n, [a, h] = curve(D, x); R.push([x, 0, big ? 0 : .004, a, h, up, lo]); } b.tube(R, big ? 20 : 16, [0, 0], (t, s, c) => big ? c.map(v => v * (.80 + .36 * (sin(t * 55 + s * 2) > .2 ? 1 : 0) * ease(-.2, .6, s))) : s > -.1 && s < .22 ? c.map(v => v * 1.35) : c);
  const f = big ? [.20, .18, .11] : [.44, .50, .48], e = big ? [.42, .36, .22] : [.66, .70, .66], row = (x0, x1, m, z0, z1) => { const A = [], B = []; for (let i = 0; i <= m; i++) { const t = i / m, x = mix(x0, x1, t); A.push([x, 0, z0(t)]); B.push([x - .05 - .05 * t, 0, z1(t)]); } return [A, B]; };
  if (big) { const [A, B] = row(-.34, .22, 14, t => curve(D, mix(-.34, .22, t))[1] * .92, t => curve(D, mix(-.34, .22, t))[1] + .062 * sin(PI * min(1, t * 1.08 + .05)) ** .5); b.fin(A, B, f, e); const C = [], E = []; for (let i = 0; i <= 10; i++) { const a = mix(-1.15, 1.15, i / 10); C.push([-.485, 0, sin(a) * .030]); E.push([-.485 - .135 * cos(a) ** .7, 0, sin(a) * .105]); } b.fin(C, E, f, e); }
  else { { const [A, B] = row(-.10, .12, 7, t => .118, t => .118 + .09 * sin(PI * (.25 + .7 * t))); b.fin(A, B, f, e); } for (const s of [1, -1]) { const C = [], E = []; for (let i = 0; i <= 6; i++) { const t = i / 6; C.push([-.49, 0, s * .019 * t]); E.push([-.55 - .11 * t ** .8, 0, s * mix(.02, .155, t)]); } b.fin(C, E, f, e); } { const [A, B] = row(-.30, -.14, 5, () => -.062, t => -.062 - .05 * (.4 + t * .6)); b.fin(A, B, f, e); } }
  for (const s of [1, -1]) { const y = s * (big ? .068 : .050), A = [], B = []; for (let i = 0; i <= 5; i++) { const t = i / 5; A.push([.26 - .03 * t, y, -.03 - .03 * t]); B.push([.13 - .04 * t, y * 2.3, -.05 - .075 * t]); } b.fin(A, B, f, e, [s, 3]); b.ball(big ? .425 : .405, s * (big ? .046 : .034), big ? .022 : .020, big ? .010 : .017, [.02, .02, .02]); b.ball(big ? .425 : .405, s * (big ? .043 : .031), big ? .022 : .020, big ? .0135 : .0225, [.62, .52, .22]); }
  return b.done();
}
function snake() {
  const b = new Body(), n = 110, R = [], up = [.17, .15, .085], lo = [.60, .54, .36]; for (let i = 0; i <= n; i++) { const t = i / n, x = -.5 + t, head = ease(.955, .972, t), a = (t < .28 ? mix(.0035, .0135, ease(0, .28, t)) : t < .93 ? mix(.0135, .0165, sin((t - .28) / .65 * PI)) * mix(1, .62, ease(.72, .93, t)) : mix(.0085, .0115, ease(.935, .965, t))) * (t > .975 ? mix(1, .42, ease(.975, 1, t)) : 1), tail = ease(.20, .04, t); R.push([x, 0, 0, a * (1 - .55 * tail) , a * (1 + .75 * tail) * (1 - .18 * head), up, lo]); }
  b.tube(R, 12, [0, 0], (t, s, c) => { const k = sin(t * 190) * .5 + .5; return c.map(v => v * (.72 + .55 * ease(.35, .65, k) * ease(-.6, .3, s) + .15)); });
  for (const s of [1, -1]) { const H = [-.235, s * .010, -.004], K = [-.222, s * .026, -.010], F = [-.246, s * .036, -.012], col = [.20, .17, .10], leg = (A, B, a, c) => b.tube([0, .5, 1].map(t => [...A.map((v, i) => mix(v, B[i], t)), mix(a, c, t), mix(a, c, t), col, lo]), 7, [s, 2]); leg(H, K, .0042, .0032); leg(K, F, .0032, .0022); for (let i = -2; i < 3; i++) leg(F, [F[0] - .014, F[1] + s * .005 + i * .0026, F[2]], .0011, .0005); b.ball(.474, s * .0068, .0052, .0022, [.02, .02, .02]); }
  return b.done();
}
function coil() { // the shell of an ammonite with its arms. Its soft parts are known only from relatives
  const b = new Body(), R = [], turns = 3.1, n = 150, up = [.64, .46, .30], lo = [.64, .46, .30]; for (let i = 0; i <= n; i++) { const t = i / n, a = t * turns * 2 * PI - .5, r = .40 * Math.exp((t - 1) * 2.05), w = r * .40, rib = 1 + .055 * max(0, sin(a * 15)) * (t > .18 ? 1 : 0); R.push([cos(a) * r, 0, sin(a) * r, w * .62 * rib, w * rib, up, lo]); }
  b.tube(R, 16, [0, 0], (t, s, c) => { const q = sin(t * turns * 2 * PI * 15 - 7.5), stripe = .74 + .38 * ease(-.3, .5, sin(t * 64 + s * .8)); return c.map((v, j) => v * stripe * (1 + .10 * q) * (j === 2 ? .92 : 1)); });
  const E = R.at(-1), O = R.at(-3), d = [E[0] - O[0], 0, E[2] - O[2]], l = hypot(...d); d[0] /= l; d[2] /= l; const m = [E[0], 0, E[2]], skin = [.66, .36, .26], pale = [.80, .58, .46];
  b.tube([0, .05, .10, .145, .17].map((t, i) => [m[0] + d[0] * t, 0, m[2] + d[2] * t, [.085, .098, .092, .070, .02][i], [.13, .125, .105, .075, .02][i], skin, pale]), 14, [0, 4]);
  for (const s of [1, -1]) { b.ball(m[0] + d[0] * .075, s * .092, m[2] + d[2] * .075 + .02, .030, [.80, .70, .42], [0, 4]); b.ball(m[0] + d[0] * .078, s * .112, m[2] + d[2] * .078 + .02, .014, [.02, .02, .02], [0, 4]); }
  for (let i = 0; i < 10; i++) { const a = i / 10 * 2 * PI, y = cos(a) * .050, z = sin(a) * .055, P = []; for (let j = 0; j <= 9; j++) { const t = j / 9, r = .0135 * (1 - t * .88); P.push([m[0] + d[0] * (.14 + t * .34) - d[2] * z * (1 + t * 1.6), y * (1 + 1.9 * t), m[2] + d[2] * (.14 + t * .34) + d[0] * z * (1 + t * 1.6) - .05 * t * t, r, r, skin, pale]); } b.tube(P, 7, [i + 1, 5]); }
  return b.done();
}
// A slender dinosaur on two legs, about as long as its three-toed prints of 30 cm ask for: hips 1.25 m above the ground. In metres.
export const HIP = 1.25, KNEE = [.24, .84], ANKLE = [-.17, .43];
function strider() {
  const b = new Body(), up = [.25, .175, .11], lo = [.62, .53, .40], dark = [.085, .065, .05], bar = (t, s, c) => { const k = ease(.35, .75, sin(t * 74 + s * 1.3) * .5 + .5) * ease(-.1, .5, s); return c.map((v, j) => mix(v, dark[j], .62 * k)); };
  const S = [[-2.45, 1.42, .008, .010], [-2.0, 1.38, .022, .028], [-1.5, 1.33, .045, .058], [-1.0, 1.29, .080, .105], [-.55, 1.27, .125, .175], [-.20, 1.26, .175, .250], [.10, 1.22, .200, .285], [.38, 1.21, .190, .270], [.60, 1.28, .145, .200], [.76, 1.42, .095, .125], [.86, 1.60, .070, .085], [.92, 1.80, .058, .068], [.985, 1.98, .056, .062], [1.07, 2.09, .060, .064], [1.16, 2.115, .058, .066], [1.26, 2.095, .044, .050], [1.37, 2.065, .026, .030], [1.45, 2.045, .008, .010]];
  const R = []; for (let i = 0; i + 1 < S.length; i++) for (let k = 0; k < 7; k++) { const t = k / 7, p = [S[max(0, i - 1)], S[i], S[i + 1], S[min(S.length - 1, i + 2)]], q = j => .5 * (2 * p[1][j] + (p[2][j] - p[0][j]) * t + (2 * p[0][j] - 5 * p[1][j] + 4 * p[2][j] - p[3][j]) * t * t + (3 * p[1][j] - p[0][j] - 3 * p[2][j] + p[3][j]) * t ** 3); R.push([q(0), 0, q(1), max(.006, q(2)), max(.008, q(3)), up, lo]); } b.tube(R, 24, [0, 0], bar);
  for (const s of [1, -1]) { const y = s * .15, L = (P, n, part, col = null) => b.tube(P.map(([x, z, a, h, o = 0]) => [x, y + o * s, z, a, h, up, lo]), n, part, col);
    L([[-.02, 1.34, .045, .10], [.0, 1.24, .095, .20], [.07, 1.10, .098, .165], [.15, .98, .078, .115], [.22, .87, .056, .066], [KNEE[0], KNEE[1], .050, .054]], 16, [s, 1]);
    L([[KNEE[0], KNEE[1] + .03, .046, .052], [.18, .76, .060, .078], [.05, .63, .046, .056], [-.08, .51, .029, .034], [ANKLE[0], ANKLE[1], .029, .033]], 14, [s, 1]); L([[ANKLE[0], ANKLE[1] + .02, .028, .032], [-.12, .30, .020, .023], [-.06, .15, .021, .023], [-.02, .055, .030, .026]], 12, [s, 1]);
    for (const [k, l] of [[0, .235], [.50, .185], [-.50, .185]]) { const c = cos(k), q = sin(k); b.tube([[0, .034], [.35, .030], [.62, .026], [.84, .018], [.90, .013], [1.0, .003]].map(([t, r]) => [-.03 + c * l * t, y + q * l * t, r * .95 + .002 + (t > .86 ? -.006 : 0), r, r * .9, t > .86 ? dark : [.22, .17, .12], [.34, .28, .20]]), 9, [s, 1]); }
    b.tube([[.44, 1.16, .034, .040], [.47, 1.02, .026, .030], [.40, .92, .019, .022], [.50, .85, .015, .016], [.57, .82, .006, .006]].map(([x, z, a, h]) => [x, s * .155, z, a, h, up, lo]), 9, [s, 6]); b.ball(1.165, s * .050, 2.135, .0205, [.66, .46, .10]); b.ball(1.168, s * .0595, 2.136, .0125, [.01, .01, .01]); }
  return b.done();
}
const KINDS = { fish: [() => fish(false), 0, .9], bigfish: [() => fish(true), 0, .55], snake: [snake, 1, .5], coil: [coil, 2, .5], strider: [strider, 3, .35] };
const VERT = `
in vec3 tone; in vec2 part; in vec4 seat, gait; uniform float uKind, uTime; out vec3 vC, vP, vN, vL; flat out float vO;
// seat: where, and the heading. gait: size, phase, climb, a number of its own
void turn(inout vec2 l, inout vec2 n, vec2 at, float a){ float c=cos(a), s=sin(a); vec2 d=l-at; l=at+vec2(d.x*c-d.y*s,d.x*s+d.y*c); n=vec2(n.x*c-n.y*s,n.x*s+n.y*c); }
void main(){ vec3 p=position, n=normal; vL=p; vC=tone; vO=gait.w; float t=gait.y;
  if(uKind<.5){ float k=.5-p.x, A=.008+.085*k*k, w=sin(t-k*5.2)*A, dw=-(cos(t-k*5.2)*-5.2*A*-1.+sin(t-k*5.2)*.17*k*-1.); if(part.y>2.5) p.y+=.03*sin(t*.5+part.x)*part.x; p.z+=w; n=normalize(vec3(n.x-dw*n.z,n.y,n.z)); }
  else if(uKind<1.5){ float k=.5-p.x, A=.010+.055*smoothstep(0.,.5,k), a=t-k*17., w=sin(a)*A+.02*sin(t*.31+k*4.), dw=cos(a)*17.*A; p.z+=w; n=normalize(vec3(n.x-dw*n.z*.9,n.y,n.z)); float c=1./sqrt(1.+dw*dw*.55); p.x=mix(p.x,.5-k*.86,1.); if(part.y>1.5) p.y-=.002*sin(t*.7)*part.x; }
  else if(uKind<2.5){ if(part.y>4.5){ float q=clamp(length(p-vec3(0.))-.42,0.,.6); p.y+=q*.16*sin(t*1.3+part.x*1.9-q*7.); p.z+=q*.18*sin(t*1.1+part.x*2.7-q*6.); } }
  else { vec2 l=vec2(p.x,p.y), m=vec2(n.x,n.y); float s=part.x; if(part.y>.5&&part.y<1.5){ float ph=t+(s>0.?0.:3.14159), a=.46*sin(ph), lift=max(0.,cos(ph)), lo=step(l.y,.845), foot=step(l.y,.455), toe=smoothstep(.075,.05,l.y);
      vec2 K=vec2(${KNEE}), Q=vec2(${ANKLE}), B=vec2(-.02,.05); float k=-.62*lift, h=.52*lift+.10*sin(ph); // knee, then ankle, then toes: the lowest joint turns first
      if(toe>0.) turn(l,m,B,-(a+k+h)*toe*.9); if(l.y<.455||toe>0.) turn(l,m,Q,h); if(lo>.5||toe>0.) turn(l,m,K,k); turn(l,m,vec2(0.,${HIP}),a); }
    else if(part.y>5.5) turn(l,m,vec2(.44,1.16),.10*sin(t*2.)); float up=smoothstep(1.2,2.1,l.y)*smoothstep(.3,1.,l.x), tail=smoothstep(.1,-2.4,l.x); p.z+=.10*tail*tail*sin(t-1.2)+.012*sin(t); l.x+=.030*up*sin(t*2.+.6); l.y+=-.030+.026*cos(t*2.); p.xy=l; n.xy=m; }
  float c=cos(seat.w), s=sin(seat.w), e=sin(gait.z), f=cos(gait.z); p.xy=mat2(f,e,-e,f)*p.xy; n.xy=mat2(f,e,-e,f)*n.xy; p*=gait.x; p=vec3(p.x*c+p.z*s,p.y,-p.x*s+p.z*c); n=vec3(n.x*c+n.z*s,n.y,-n.x*s+n.z*c); vP=seat.xyz+p; vN=n; gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }`;
const FRAG = `
precision highp float; in vec3 vC, vP, vN, vL; flat in float vO; out vec4 oC; uniform float uKind, uUnder, uGrain; uniform sampler2D tDepth; uniform vec2 uPx, uNF, uJit; uniform vec3 uEye; uniform mat4 uSee;
${WATER}
void main(){ vec2 u=gl_FragCoord.xy*uPx+uJit; float z=texture(tDepth,u).r*2.-1., back=2.*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x)); vec4 v=uSee*vec4(vP,1.); if(back<-v.z-.03-.004*-v.z) discard;
  vec3 N=normalize(vN), E=uEye-vP; float far=length(E); E/=far; if(dot(N,E)<0.) N=-N; vec3 c=vC; float fine=smoothstep(7.,1.5,far*uGrain), sh=0.;
  if(uKind<.5){ vec2 q=vec2(vL.x*62.,vL.y*70.+vL.z*18.); q.x+=step(1.,mod(q.y,2.))*.5; vec2 f=fract(q)-.5; float s=smoothstep(.62,.20,length(f+vec2(.16,0.))); c*=mix(1.,.72+.42*s,fine*step(abs(vL.x),.40)); sh=.9; N=normalize(N+(s-.5)*.16*fine*vec3(.5,.6,.2)); c*=.86+.28*fract(vO*7.3); }
  else if(uKind<1.5){ float s=vn(vec2(vL.x*420.,atan(vL.z,vL.y)*9.)); c*=mix(1.,.70+.6*s,fine); sh=.45; }
  else if(uKind<2.5){ float s=vn(vL.xy*34.); c*=.86+.3*s; sh=.55; }
  else { float s=vn(vec2(vL.x*46.+vL.y*12.,vL.y*130.-vL.x*26.+vL.z*40.))*.6+vn(vec2(vL.x*120.,vL.y*300.+vL.z*90.))*.4; c*=mix(1.,.52+.96*s,fine*smoothstep(.10,.30,vL.y)); N=normalize(N+(s-.5)*.34*fine*vec3(.3,1.,.3)); } // short, hair-like down; bare feet
  vec3 S=uUnder>.5?sunIn():uSun; float nl=max(dot(N,S),0.), wrap=max(dot(N,S)*.6+.4,0.), up=N.y*.5+.5; vec3 sky=mix(uHorizon*vec3(.52,.50,.44),mix(uHorizon,uZenith,.45),up)*.85; vec3 H=normalize(S+E);
  vec3 col=c*(uSunCol*mix(nl,wrap*wrap,.25)+sky); float gl=pow(max(dot(N,H),0.),uKind<.5?46.:22.)*sh; col+=uSunCol*gl*.38*mix(vec3(1.),vC*1.6,.5); col+=sky*sh*.20*pow(1.-max(dot(N,E),0.),3.);
  if(uUnder>.5) col=sunk(col,uEye,vP,nets(vP,uTime)*max(N.y,0.)*1.5*smoothstep(0.,.5,uLevel-vP.y)); else if(vP.y<uLevel-.02) discard; // from above the water hides them
  oC=vec4(max(col,0.),1.); }`;

export class Deep {
  constructor(view, set) {
    this.view = view; this.set = set; this.scene = new THREE.Scene(); this.scene.matrixWorldAutoUpdate = false; const V = a => ({ value: new THREE.Vector3(...a) }), k = view.sky;
    const all = this.all = { uTime: { value: 0 }, uLevel: { value: set.level }, uClear: V(set.clear || [.30, .060, .052]), uFarC: V(set.far || [.016, .150, .200]), uNearC: V(set.near || [.16, .60, .62]), uSun: k.uSun, uSunCol: k.uSunCol, uZenith: k.uZenith, uHorizon: k.uHorizon, uEye: { value: new THREE.Vector3() }, uUnder: { value: 0 }, tDepth: view.behind.tDepth, uPx: view.behind.uPx, uNF: view.behind.uNF, uJit: view.behind.uJit, uSee: { value: new THREE.Matrix4() } };
    this.sheet = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ glslVersion: G, defines: { STEPS: view.touch ? 7 : 14 }, vertexShader: 'out vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,1.,1.); }', fragmentShader: SHEET, depthTest: false, depthWrite: false, uniforms: { ...all, tIn: { value: null }, uBack: { value: new THREE.Matrix4() } } })); this.sheet.frustumCulled = false; this.sheet.renderOrder = -9; this.scene.add(this.sheet);
    this.herd = []; for (const s of set.swims || []) for (let i = 0; i < s.n; i++) this.herd.push({ s, i, own: this.rnd(i + s.at[0], s.at[1]) }); for (const s of set.walks || []) { const at = [0]; for (let i = 1; i < s.path.length; i++) at.push(at[i - 1] + hypot(s.path[i][0] - s.path[i - 1][0], s.path[i][1] - s.path[i - 1][1])); this.herd.push({ s, at, own: .5 }); }
    this.sets = {}; for (const kind of new Set(this.herd.map(h => h.s.kind))) { const [make, no, far] = KINDS[kind], n = this.herd.filter(h => h.s.kind === kind).length, g = make(), a = () => new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4).setUsage(THREE.DynamicDrawUsage), q = new THREE.InstancedBufferGeometry(); q.index = g.index; Object.assign(q.attributes, g.attributes); q.setAttribute('seat', a()); q.setAttribute('gait', a()); const m = new THREE.Mesh(q, new THREE.ShaderMaterial({ glslVersion: G, vertexShader: VERT, fragmentShader: FRAG, side: THREE.DoubleSide, uniforms: { ...all, uKind: { value: no }, uGrain: { value: far } } })); m.frustumCulled = false; this.scene.add(m); this.sets[kind] = { m, q, no }; }
  }
  rnd(a, b) { const v = sin(a * 12.9898 + b * 78.233) * 43758.5453; return v - Math.floor(v); }
  // Where one of them is at a moment: [x, y, z, heading, climb, phase].
  place(h, t) {
    const { s, i, own } = h; if (s.path) { const L = h.at.at(-1), rest = s.rest || 0, T = L / s.speed + rest, k = ((t + (s.from || 0)) % (2 * T) + 2 * T) % (2 * T), back = k > T, u = min(L, (back ? k - T : k) * s.speed), d = back ? L - u : u; let j = 1; while (j < h.at.length - 1 && h.at[j] < d) j++; const a = s.path[j - 1], b = s.path[j], q = (d - h.at[j - 1]) / (h.at[j] - h.at[j - 1] || 1), e = back ? PI : 0; return [...a.map((v, c) => mix(v, b[c], q)), Math.atan2(b[1] - a[1], b[0] - a[0]) + e, 0, u / (s.stride || 1.5) * 2 * PI]; }
    const way = s.turn < 0 ? -1 : 1, v = s.speed / s.r, lag = s.spread ? (own - .5) * s.spread / s.r : i / s.n * 2 * PI, a = way * (t * v) + lag + (s.start || 0), w = s.wide || 1, at = q => { const o = 1 + .16 * sin(q * 2 + s.at[1]) + .07 * sin(q * 3 + 1.3); return [s.at[0] + cos(q) * s.r * o * w, s.at[1] + sin(q) * s.r * o, s.at[2] + (s.rise ?? .5) * sin(q * 1.5 + s.at[0])]; }, p = at(a), e = at(a + way * .05), side = s.spread ? [this.rnd(i, 3) - .5, this.rnd(i, 7) - .5] : [0, 0], k = s.thick || 1.2, f = Math.atan2(e[1] - p[1], e[0] - p[0]), D = hypot(e[0] - p[0], e[1] - p[1]);
    const wob = sin(t * (.5 + own) + own * 40) * .06; return [p[0] - sin(f) * side[0] * k, p[1] + cos(f) * side[0] * k, p[2] + side[1] * k * .8 + wob, f + .12 * sin(t * .9 + own * 30), Math.atan2(e[2] - p[2], D) * .8, t * s.speed / (s.size || 1) * (s.beat || 4.2) + own * 6.28];
  }
  step(c, time, below) { // returns whether the eye is under water
    const A = this.all, under = c.position.y < this.set.level - .02, v = this.sheet.material.uniforms; A.uTime.value = time; A.uEye.value.copy(c.position); A.uUnder.value = +under; A.uSee.value.copy(c.matrixWorldInverse); this.sheet.visible = under; v.tIn.value = below; v.uBack.value.multiplyMatrices(c.matrixWorld, c.projectionMatrixInverse);
    for (const k in this.sets) this.sets[k].n = 0; for (const h of this.herd) { const S = this.sets[h.s.kind], [x, y, z, a, up, ph] = this.place(h, time), i = S.n++; const size = (h.s.size || 1) * (h.s.path ? 1 : .86 + .28 * h.own); S.q.attributes.seat.setXYZW(i, x, z, -y, a); S.q.attributes.gait.setXYZW(i, size, ph, up, h.own); } for (const k in this.sets) { const S = this.sets[k]; S.q.attributes.seat.needsUpdate = S.q.attributes.gait.needsUpdate = true; S.q.instanceCount = S.n; } return under;
  }
}
