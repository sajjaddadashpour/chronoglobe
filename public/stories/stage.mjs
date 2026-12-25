// Plays a story: keeps drawing, narration and captions on one clock, and hands over to the viewer at the end.
import { Ink, T } from './ink.mjs';
import { Plate, clamp, on } from './plate.mjs';
import { Real } from './real.mjs';
const base = new URL('./', import.meta.url);
export class Stage {
  constructor(canvas, story, film = true) { this.whole = film; this.P = new Plate(canvas); this.ink = new Ink(); this.real = film ? new Real() : null; this.story = story; this.cam = new T.OrthographicCamera(-1, 1, 1, -1, .01, 100); this.spin = { yaw: 0, pitch: 0 }; this.clock = 0; this.captions = true; this.json = p => fetch(new URL(p, base)).then(r => { if (!r.ok) throw Error(p + ' ' + r.status); return r.json(); }); this.bytes = p => fetch(new URL(p, base)).then(r => { if (!r.ok) throw Error(p + ' ' + r.status); return r.arrayBuffer(); }); this.at = id => this.line[id].start; this.end = id => this.line[id].end; }
  async load() {
    const f = ['normal', 'italic'].map(s => new FontFace('EB Garamond', `url(${new URL(`fonts/eb-garamond-latin-wght-${s}.woff2`, base)})`, { style: s, weight: '400 800' })); await Promise.all(f.map(x => x.load().then(y => document.fonts.add(y)).catch(() => { })));
    this.talk = await this.json(`${this.story.id}/words.json`); this.duration = this.talk.duration; this.line = Object.fromEntries(this.talk.lines.map(l => [l.id, l])); await this.story.load(this);
    if (!this.whole) return this; // the page only needs the hands-on part: the film itself is a video
    // Draw a tiny run-through first, so that every shot is compiled and every picture uploaded before anyone presses play.
    for (let t = 1; t < this.duration; t += 1.5) { this.frame(t, 96, 54); await new Promise(r => setTimeout(r)); } return this;
  }
  image(p) { return new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(Error(p)); i.src = new URL(p, base); }); }
  // A picture for a film shot, with its depth if there is one (white is near).
  async picture(p, deep = true, turn = false) {
    if (!this.whole) return null;
    const on_side = i => { if (!turn) return i; const c = document.createElement('canvas'); c.width = i.naturalHeight; c.height = i.naturalWidth; const x = c.getContext('2d'); x.translate(0, c.height); x.rotate(-Math.PI / 2); x.drawImage(i, 0, 0); return c; };
    const [a, b] = (await Promise.all([this.image(p), deep ? this.image(p.replace(/\.jpg$/, '-depth.jpg')) : null])).map(i => i && on_side(i)), o = { flip: false }; return { pic: this.real.texture(a, o), deep: b && this.real.texture(b, o), w: a.naturalWidth ?? a.width, h: a.naturalHeight ?? a.height };
  }
  async map(p) { return this.whole && this.real.texture(await this.image(p), { wrap: true }); }
  // Film shots: light instead of ink. reveal (0 to 1) lets the shot eat its way through what is under it.
  film(name, u, o = {}) { this.lens(); this.P.film(this.real.shot(name, u, o), Math.min(o.reveal ?? 1, o.fade ?? 1)); }
  still(p, o = {}) { this.lens(); this.P.film(this.real.photo(p, o), Math.min(o.reveal ?? 1, o.fade ?? 1)); }
  // A piece filmed inside a walk (tools/stories/walk.cjs), kept as numbered pictures in both shapes. Frames load as they are
  // needed: the film maker draws again once those in `wanted` have arrived. s: seconds into the piece.
  async reel(p) { return this.whole ? { path: p, count: (await this.json('persepolis/shots/shots.json'))[p.split('/').pop()] } : null; }
  roll(c, s, o = {}) {
    const d = this.P.wide ? 'wide' : 'tall', r = c[d] ??= { i: -1 }, i = clamp(Math.floor(s * 24 + .01), 0, c.count[d] - 1), at = n => `${c.path}-${d}/${n}.jpg`;
    if (r.i !== i) (this.wanted ??= []).push((async () => { const [a, b] = await Promise.all([this.image(at(String(i).padStart(4, '0'))), r.deep ? null : this.image(at('depth'))]); if (b) Object.assign(r, { deep: this.real.texture(b, { flip: false }), pic: this.real.texture(a, { flip: false }), w: a.naturalWidth, h: a.naturalHeight }); r.pic.image = a; r.pic.needsUpdate = true; r.i = i; })());
    if (r.pic) this.still(r, o);
  }
  lens() { const k = this.shots ?? 1; this.real.size(Math.round(this.P.W * k), Math.round(this.P.H * k)); }
  spot(v) { const q = v.clone().project(this.real.cam); return [(q.x + 1) / 2 * this.P.vw, (1 - q.y) / 2 * this.P.vh]; }
  async texture(p) { const t = new T.Texture(await this.image(p)); t.needsUpdate = true; t.wrapS = T.RepeatWrapping; t.anisotropy = 8; t.colorSpace = T.NoColorSpace; return t; }
  // Puts a point of the 3D scene at a point on the page, at a number of page units per scene unit.
  place(o) {
    const { P, cam } = this, [ax, ay] = o.at, s = o.scale, d = (o.size ?? 1) * 4, y = (o.yaw ?? 0) + this.spin.yaw * (o.free ?? 1), p = clamp((o.pitch ?? 0) + this.spin.pitch * (o.free ?? 1), -1.5, 1.5); cam.left = -ax / s; cam.right = (P.vw - ax) / s; cam.top = ay / s; cam.bottom = -(P.vh - ay) / s; cam.near = d * .05; cam.far = d * 4;
    const t = new T.Vector3(...o.target); cam.position.set(Math.sin(y) * Math.cos(p) * d, Math.sin(p) * d, Math.cos(y) * Math.cos(p) * d).add(t); cam.up.set(0, 1, 0); cam.lookAt(t); if (o.roll) cam.rotateZ(o.roll); cam.updateProjectionMatrix(); cam.updateMatrixWorld(true);
  }
  xy(v) { const q = v.clone().project(this.cam); return [(q.x + 1) / 2 * this.P.vw, (1 - q.y) / 2 * this.P.vh]; }
  show(scene, a = 1) { if (a < .004) return; const k = this.detail ?? 1, w = Math.round(this.P.W * k), h = Math.round(this.P.H * k); this.ink.size(w, h, Math.max(.8, this.P.u * k / 10.5 * (this.P.wide ? 1 : .72))); this.P.art(this.ink.render(scene, this.cam), a); }
  // Draws the shot for this moment. Each shot is [end, draw(t, a, b), true if it fills the frame with film]. While one film
  // shot eats its way in over another, the old one stays underneath, so no paper flashes between them.
  run(t, shots) { let i = shots.findIndex(s => t < s[0]); if (i < 0) i = shots.length - 1; const from = i ? shots[i - 1][0] : 0, draw = (j, a) => shots[j][1](t, a, shots[j][0]); if (i && t < from + 1.2 && shots[i][2] && shots[i - 1][2]) draw(i - 1, i > 1 ? shots[i - 2][0] : 0); draw(i, from); }
  caption(t) { const l = this.talk.lines.find(l => t >= l.start - .15 && t < l.end + .35); if (l) this.P.caption(l.text, Math.min(on(t, l.start - .15, .2), 1 - on(t, l.end + .1, .25))); }
  frame(t, w, h) {
    this.P.begin(w, h); if (this.playing) this.story.try(this, this.value, 1); else { this.clock = t; this.story.draw(clamp(t, 0, this.duration), this); }
    if (this.captions && !this.playing) this.caption(t);
    if (this.playing && this.hint !== false) this.P.caption(this.story.play.hint);
  }
}
