// The sound of a place, made in the browser as it plays: wind, leaves, birds, animals, water, fire and footsteps. The only recordings are voices, if the place lists any.
// It is off until the visitor turns it on. What is heard follows what stands near: open sky, pools, trees, flames, animals, walkers.
const R = Math.random, near = (d, r) => Math.max(0, 1 - d / r) ** 2;
// how loud each animal calls; the same call serves shapes of other names
export const CALLS = { camel: .34, horse: .16, ram: .13, goat: .12, bull: .34, ox: .34, donkey: .17, donkey_bare: .17, duck: .07 };
const SAME = { ox: 'bull', donkey_bare: 'donkey' };

export class Sound {
  constructor() {
    const c = this.c = new (window.AudioContext || window.webkitAudioContext)(); this.out = c.createGain(); this.out.gain.value = 0; const press = c.createDynamicsCompressor(); press.threshold.value = -14; press.ratio.value = 4; this.out.connect(press); press.connect(c.destination);
    const noise = (s, brown) => { const b = c.createBuffer(1, c.sampleRate * s, c.sampleRate), d = b.getChannelData(0); let l = 0; for (let i = 0; i < d.length; i++) { const w = R() * 2 - 1; l = (l + .02 * w) / 1.02; d[i] = brown ? l * 3.5 : w; } const k = Math.min(4000, d.length >> 2); for (let i = 0; i < k; i++) d[i] = d[i] * i / k + d[d.length - k + i] * (1 - i / k); b.end = (d.length - k) / c.sampleRate; return b; };
    this.white = noise(4); this.brown = noise(9, true); this.dry = c.createGain(); this.dry.connect(this.out);
    // the ring of a large stone hall, about two and a half seconds
    const room = c.createBuffer(2, c.sampleRate * 2.6, c.sampleRate); for (let k = 0; k < 2; k++) { const d = room.getChannelData(k); let l = 0; for (let i = 0; i < d.length; i++) { const t = i / c.sampleRate, a = .75 - .55 * Math.min(1, t); l += ((R() * 2 - 1) - l) * a; d[i] = l * Math.exp(-t * 2.7) * (t < .012 ? 0 : 1); } }
    this.hall = c.createConvolver(); this.hall.buffer = room; this.wet = c.createGain(); this.wet.gain.value = 0; this.dry.connect(this.hall); this.hall.connect(this.wet); this.wet.connect(this.out);
    const bed = (buffer, type, f, q) => { const s = c.createBufferSource(), k = c.createBiquadFilter(), g = c.createGain(), p = this.pan(); s.buffer = buffer; s.loop = true; s.loopEnd = buffer.end; k.type = type; k.frequency.value = f; k.Q.value = q; g.gain.value = 0; s.connect(k); k.connect(g); g.connect(p); p.connect(this.dry); s.start(0, R() * 3); return { g: g.gain, f: k.frequency, p: p.pan, on: 0 }; };
    this.low = bed(this.brown, 'lowpass', 320, .4); this.high = bed(this.white, 'bandpass', 620, .8); this.leaf = bed(this.white, 'highpass', 2600, .3); this.pool = bed(this.white, 'bandpass', 1300, .5); this.fire = bed(this.brown, 'lowpass', 520, .5); this.next = { bird: 0, coo: 3, drop: 0, snap: 0, beast: 2, sigh: 0 }; this.feet = new Map(); this.said = new Map(); this.tunes = new Map(); this.gone = 0;
  }
  pan(v = 0) { const p = this.c.createStereoPanner(); p.pan.value = v; return p; }
  set(on) { this.on = on; try { if (navigator.audioSession) navigator.audioSession.type = on ? 'playback' : 'auto'; } catch {} if (on) this.c.resume(); this.out.gain.cancelScheduledValues(this.c.currentTime); this.out.gain.setTargetAtTime(on ? 1.6 : 0, this.c.currentTime, on ? .6 : .12); if (!on) setTimeout(() => this.on || this.c.suspend(), 700); }
  // one short piece of noise: a step, a spark, a hoof
  tap(vol, pan, type, f, q, len, buffer = this.white) { if (vol < .002) return; const c = this.c, t = c.currentTime + .01, s = c.createBufferSource(), k = c.createBiquadFilter(), g = c.createGain(), p = this.pan(pan); s.buffer = buffer; k.type = type; k.frequency.value = f; k.Q.value = q; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + len * .08); g.gain.exponentialRampToValueAtTime(.0001, t + len); s.connect(k).connect(g).connect(p).connect(this.dry); s.start(t, R() * 3, len + .05); }
  // one short tone that slides from f0 to f1
  tone(vol, pan, f0, f1, at, len) { if (vol < .001) return; const c = this.c, t = c.currentTime + .02 + at, o = c.createOscillator(), g = c.createGain(), p = this.pan(pan); o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + len); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + len * .25); g.gain.linearRampToValueAtTime(0, t + len); o.connect(g).connect(p).connect(this.dry); o.start(t); o.stop(t + len + .02); }
  step(vol, pan, stone) { this.tap(vol * (.8 + .4 * R()), pan, 'lowpass', stone ? 1500 + 500 * R() : 620 + 200 * R(), .7, stone ? .07 : .11); this.tone(vol * .5, pan, 105, 58, 0, .07); }
  // an animal's call: a rough tone pushed through the shape of a mouth. shape: seconds, pitch at start, middle and end, mouth [Hz, how much], flutter [Hz, depth], breath
  cry(kind, vol, pan) {
    kind = SAME[kind] || kind;
    const K = { camel: [2.3, 78, 128, 66, [[330, 1], [760, .6], [1900, .16]], [17, .55], .30], horse: [1.7, 640, 940, 380, [[950, 1], [2100, .55], [3300, .2]], [11, .35], .12], ram: [.95, 245, 262, 218, [[620, 1], [1500, .7], [2700, .25]], [8.5, .6], .10], bull: [2.1, 92, 146, 100, [[290, 1], [620, .5], [1250, .12]], [5, .08], .10], goat: [.75, 330, 372, 300, [[780, 1], [1750, .7], [3000, .25]], [10, .65], .10], donkey: [.62, 560, 640, 210, [[700, 1], [1450, .7], [2600, .3]], [26, .45], .25], duck: [.13, 250, 235, 190, [[1150, 1], [2300, .7]], [30, .3], .2] }[kind]; if (!K || vol < .003) return;
    if (kind === 'horse' && R() < .75) { for (let i = 0; i < 9; i++) setTimeout(() => this.on && this.tap(vol * 1.5 * (1 - i / 11), pan, 'lowpass', 900, .8, .05, this.brown), i * 46 + R() * 8); return; } // mostly it only snorts
    const c = this.c, size = .9 + R() * .2, [len, a, b, z, mouth, [f, deep], breath] = K, times = kind === 'duck' ? 2 + Math.floor(R() * 3) : kind === 'donkey' ? 4 + Math.floor(R() * 3) : 1, L = len * (.8 + R() * .4), out = c.createGain(), p = this.pan(pan), o = c.createOscillator(), n = c.createBufferSource(), ng = c.createGain(), wob = c.createOscillator(), depth = c.createGain(), shake = c.createGain(); out.gain.value = 0;
    for (let k = 0, t = c.currentTime + .02; k < times; k++, t += L + .09) { o.frequency.setValueAtTime(a * size, t); o.frequency.exponentialRampToValueAtTime(b * size, t + L * .3); o.frequency.exponentialRampToValueAtTime(z * size, t + L); out.gain.setValueAtTime(0, t); out.gain.linearRampToValueAtTime(vol, t + L * .16); out.gain.setValueAtTime(vol, t + L * .55); out.gain.linearRampToValueAtTime(0, t + L); }
    const end = c.currentTime + .1 + (L + .09) * times; o.type = 'sawtooth'; n.buffer = this.white; n.loop = true; ng.gain.value = breath; wob.frequency.value = f; depth.gain.value = deep * .5; shake.gain.value = 1 - deep * .5; wob.connect(depth).connect(shake.gain); const sway = c.createGain(); sway.gain.value = a * deep * .16; wob.connect(sway).connect(o.frequency); o.connect(shake); n.connect(ng).connect(shake);
    for (const [hz, g] of mouth) { const m = c.createBiquadFilter(), v = c.createGain(); m.type = 'bandpass'; m.frequency.value = hz * size; m.Q.value = 5; v.gain.value = g * 4; shake.connect(m).connect(v).connect(out); }
    out.connect(p).connect(this.dry); for (const q of [o, n, wob]) { q.start(); q.stop(end); }
  }
  // music under everything, softer while a clear voice speaks. A piece may belong indoors or outdoors only; one gives way to the other at the door
  play(m, share, quiet) {
    let a = this.tunes.get(m.file); if (!a) { if (share < .02) return; const g = this.c.createGain(); g.gain.value = 0; g.connect(this.out); this.tunes.set(m.file, a = { g }); fetch(m.file).then(r => { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); }).then(b => this.c.decodeAudioData(b)).then(b => { const s = this.c.createBufferSource(); s.buffer = b; s.loop = true; s.connect(g); s.start(); }).catch(() => {}); }
    a.g.gain.setTargetAtTime((m.volume ?? .1) * share * (quiet ? .25 : 1), this.c.currentTime, 1.2);
  }
  // a recorded voice, fetched the first time the visitor comes within its reach and then repeated after a pause
  speak(v, dt, side) {
    let a = this.said.get(v.file); if (!a) { if (v.d > v.reach) return; const p = this.pan(), g = this.c.createGain(); g.gain.value = 0; g.connect(p).connect(this.dry); this.said.set(v.file, a = { g, p, wait: 0 }); fetch(v.file).then(r => { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); }).then(b => this.c.decodeAudioData(b)).then(b => { a.clip = b; }).catch(() => {}); }
    const t = this.c.currentTime; a.g.gain.setTargetAtTime((v.volume ?? .5) * near(v.d, v.reach), t, .3); a.p.pan.setTargetAtTime(side(v.bearing), t, .3); a.wait -= dt;
    if (v.inside) { if (v.d) { a.wait = 1; if (a.now && (a.left = (a.left || 0) + dt) > 1.5) { a.now.stop(); a.now = null; } } else a.left = 0; } // it begins afresh each time the visitor steps in
    if (a.clip && a.wait < 0 && v.d < v.reach) { a.wait = a.clip.duration + (v.pause ?? 12); const s = a.now = this.c.createBufferSource(); s.buffer = a.clip; s.connect(a.g); s.start(); }
  }
  // now: { dt, time, open (0 indoors to 1), yaw, x, y, walked (metres), stone, ash (1: stones fall from the sky and the mountain rumbles), water, trees, flame: [distance, bearing], beasts: [{ kind, d, bearing }], walkers: [{ d, bearing, beat, hoof }], voices: [{ file, d, bearing, reach, volume, pause, inside }], music: [{ file, volume, on, where }] }
  update(now) {
    if (!this.on) return; const t = this.c.currentTime, to = (p, v, s = .4) => p.setTargetAtTime(v, t, s), side = a => Math.sin(a - now.yaw) * .8, gust = .5 + .32 * Math.sin(now.time * .19) + .22 * Math.sin(now.time * .47 + 1), out = now.open, n = this.next;
    const wet = near(now.water[0], 18), hot = near(now.flame[0], 11), leafy = near(now.trees[0], 60), roof = Math.min(1, Math.max(0, (out - .10) / .40)), shut = roof * roof * (3 - 2 * roof); // under a roof the wind, the leaves, the animals and the crowd fall silent; steps, flames and the ring of the hall stay
    if ((n.sigh -= now.dt) < 0) { n.sigh = 1.2 + R() * 2.4; const v = near(now.trees[0], 34) * shut * (.25 + gust); to(this.leaf.g, .12 * v * (.35 + R()), .7); to(this.leaf.f, 1900 + 1700 * R(), .9); to(this.leaf.p, side(now.trees[1])); } // the leaves stir in breaths of wind
    to(this.low.g, .012 + .35 * shut * (.3 + .7 * gust)); to(this.high.g, .06 * shut * gust * gust); to(this.high.f, 480 + 420 * gust); to(this.wet.gain, .55 * (1 - out) ** 1.5); to(this.pool.g, .05 * near(now.water[0], 22) * shut); to(this.pool.p, side(now.water[1])); to(this.fire.g, .5 * near(now.flame[0], 12)); to(this.fire.p, side(now.flame[1]));
    if (now.ash) { n.bird = n.coo = 9; to(this.high.g, .05 * now.ash * (.25 + .75 * shut)); to(this.high.f, 2100 + 500 * gust); to(this.low.g, .22 + .5 * now.ash * (.35 + .65 * Math.max(0, Math.sin(now.time * .11) * Math.sin(now.time * .053 + 2))), 1.5); // birds are silent; a steady hiss, and a far roar that swells and sinks
      for (let i = 0; i < 3; i++) if (R() < .75) this.tap(.10 * now.ash * R() * R() * (.35 + .65 * shut), R() * 1.8 - .9, 'bandpass', shut > .5 ? 1500 + 2600 * R() : 420 + 700 * R(), 1.6, .02 + R() * .03); } // single stones on tiles and pavement, duller under a roof
    for (const k in n) if (k !== 'sigh') n[k] -= now.dt;
    if (n.drop < 0) { n.drop = .03 + R() * .09; const f = 380 + 900 * R(); if (wet * shut > .02) this.tone(.05 * wet * shut * R(), side(now.water[1]) + R() * .3 - .15, f, f * (1.3 + R() * .5), 0, .03 + R() * .04); }
    if (n.snap < 0) { n.snap = R() < .3 ? .03 : .12 + R() * .5; if (hot > .02) this.tap(.22 * hot * R(), side(now.flame[1]), 'highpass', 1400 + 2200 * R(), .8, .012 + R() * .02); }
    if (n.bird < 0) { n.bird = (1.4 + R() * 6) / (.4 + 1.6 * leafy); const v = (.016 + .034 * leafy) * shut * (.4 + R()), p = R() * 1.6 - .8, f = 2900 + 1900 * R(), k = 2 + Math.floor(R() * 5), g = .09 + R() * .07, up = R() < .5; for (let i = 0; i < k; i++) this.tone(v, p, f * (up ? .82 : 1.16), f * (up ? 1.12 : .86), i * g + R() * .02, .045 + R() * .03); }
    if (n.coo < 0) { n.coo = 7 + R() * 16; const v = .030 * shut * (.5 + .7 * R()), p = R() * 1.4 - .7, f = 440 + 70 * R(); [[0, .16, 1], [.26, .16, 1.1], [.5, .34, 1.02], [.92, .2, .94], [1.18, .2, .9]].forEach(([a, l, k]) => this.tone(v, p, f * k, f * k * .95, a, l)); }
    if (n.beast < 0) { const l = now.beasts.filter(b => b.d < 48), b = l[Math.floor(R() * l.length)]; n.beast = b ? (2.5 + R() * 8) / Math.min(2, .6 + l.length * .2) : .5; if (b) this.cry(b.kind, (CALLS[b.kind] || 0) * near(b.d, 52) * shut, side(b.bearing)); }
    for (const v of now.voices || []) this.speak(v.inside ? v : { ...v, volume: (v.volume ?? .5) * shut }, now.dt, side);
    for (const m of now.music) this.play(m, !m.on ? 0 : m.where === 'indoors' ? 1 - shut : m.where === 'outdoors' ? shut : 1, (now.voices || []).some(v => v.inside && !v.d));
    this.gone += now.walked; if (this.gone > .74) { this.gone = 0; this.step(.16, R() * .2 - .1, now.stone); }
    for (const w of now.walkers) { const b = Math.floor(w.beat), old = this.feet.get(w.id); this.feet.set(w.id, b); if (old === undefined || old === b) continue; const v = near(w.d, 26); if (w.hoof) this.tap(.26 * v, side(w.bearing), 'bandpass', 780 + 420 * R(), 2.4, .05); else this.step(.09 * v, side(w.bearing), now.stone); }
  }
}
