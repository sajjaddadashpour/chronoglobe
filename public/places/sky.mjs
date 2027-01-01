// The clouds over every place. They were worked out beforehand, light walking through real thickness (tools/places/skies.py), for a few
// heights of the sun, and are kept as pictures of the whole sky with the sun in the middle. Here one is turned to where the sun stands and
// takes its colours from the sun and the sky of the place. So the graphics card reads one picture instead of working clouds out at every point.
import * as THREE from 'three';

export const SUNS = [8, 15, 24, 34, 45]; // heights of the sun, in degrees, for which each kind of sky exists
export const CLOUDS = `
uniform sampler2D tSky; uniform vec4 uSky; uniform vec3 uOverhead; // uSky: 1 when a sky has arrived, how much of its cloud to show, how bright, -1 to show it mirrored. uOverhead: the tint of the open sky in the clouds
vec4 cloudAt(vec3 d, float blur){ float up=asin(clamp(d.y,0.,1.)), az=atan(d.x*-uSun.z+d.z*uSun.x,d.x*uSun.x+d.z*uSun.z); vec2 p=vec2(az*uSky.w*.159155+.5,pow(up*.63662,.66667)); vec2 s=vec2(textureSize(tSky,0)); p.y=clamp(p.y,.5/s.y,1.-.5/s.y);
  vec4 t=textureLod(tSky,p,blur); float a=t.b*uSky.y; if(a<.002) return vec4(0.);
  vec3 c=t.r*t.r*4.*uSunCol*.27*uSky.z+t.g*(uHorizon*.42+uZenith*.50)*uOverhead*uSky.z; float air=exp(-up*13.)*.80; c=mix(c,skyBase(vec3(d.x,max(d.y,.02),d.z)),air); return vec4(c,a*smoothstep(.0,.035,up)); }`;

const kindOf = q => { const v = q.view || {}, s = v.sky; return s === false || (v.night && !s) || (v.snow && !s) ? null : { kind: 'fair', much: 1, bright: 1, tint: [1, 1, 1], ...(s || {}) }; };
export class Skies {
  // Left and right of the sun may change places without the light going wrong. So every other date of a place (`hours`) shows its clouds mirrored.
  constructor(touch, pixels, hours = []) { this.odd = q => hours.indexOf(q) % 2 === 0; this.touch = touch; this.pixels = pixels; this.have = new Map(); this.blank = new THREE.DataTexture(new Uint8Array(4), 1, 1); this.blank.needsUpdate = true; this.uniforms = { tSky: { value: this.blank }, uSky: { value: new THREE.Vector4(0, 1, 1, 1) }, uOverhead: { value: new THREE.Vector3(1, 1, 1) } }; }
  name(q) { const s = kindOf(q); if (!s) return null; const up = Math.asin(q.sun[2] / Math.hypot(...q.sun)) * 180 / Math.PI; return `${s.kind}-${SUNS.reduce((a, b) => Math.abs(b - up) < Math.abs(a - up) ? b : a)}`; }
  // Fetched together with the time it belongs to. A sky that does not come is no reason to keep a visitor out: the plain clouds of render.mjs stay.
  fetch(q) {
    const n = this.name(q); if (!n) return null; if (!this.have.has(n)) this.have.set(n, this.pixels(`/places/surfaces/skies/${this.touch ? 'small/' : ''}${n}.webp`).then(d => {
      const w = d.width, h = d.height / 3, o = new Uint8Array(w * h * 4), s = d.data; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4; for (let k = 0; k < 3; k++) o[i + k] = s[((k * h + y) * w + x) * 4]; o[i + 3] = 255; }
      const t = new THREE.DataTexture(o, w, h); t.wrapS = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t; }).catch(e => { this.have.delete(n); console.warn(e.message); return null; })); return this.have.get(n);
  }
  // Called when the hour changes. Returns at once; `then` runs when the picture is up, if it had to be waited for.
  turn(q, then) {
    const n = this.name(q), u = this.uniforms; if (n === this.now) { if (n) this.dress(q); return; } this.now = n; if (!n) { u.uSky.value.x = 0; this.drop(); return; }
    this.fetch(q).then(t => { if (this.now !== n) return; if (t) { u.tSky.value = t; this.dress(q); } else { u.uSky.value.x = 0; this.now = undefined; } this.drop(); then(); });
  }
  dress(q) { const s = kindOf(q); this.uniforms.uSky.value.set(1, s.much, s.bright, s.mirror ?? this.odd(q) ? -1 : 1); this.uniforms.uOverhead.value.set(...s.tint); }
  drop() { for (const [n, p] of this.have) if (n !== this.now) { this.have.delete(n); p.then(t => { if (t && this.uniforms.tSky.value !== t) t.dispose(); }); } if (!this.now) this.uniforms.tSky.value = this.blank; } // one sky at a time is kept
}
