// The page the drawing sits on: paper, frame, lettering, pen lines and small charts, all on one 2D canvas.
import { PAPER, INK, PENCIL, RED, BLUE } from './ink.mjs';
export { PAPER, INK, PENCIL, RED, BLUE };
export const CREAM = '#fff6e4', GOLD = '#ffc98a';                                 // lettering on film shots
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, k) => a + (b - a) * k;
export const ease = x => { x = clamp(x); return x * x * (3 - 2 * x); };
export const on = (t, a, len = .6) => ease((t - a) / len);                 // 0 before a, 1 after a+len
export const span = (t, a, b, i = .6, o = .6) => on(t, a, i) * (1 - on(t, b - o, o)); // shown from a to b
export const go = (t, a, b, len) => clamp((t - a) / (b - a)) * len;           // from 0 to len between a and b, however long the shot is
export const rand = s => { let a = s >>> 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };

let grain;
function paperTile() {
  if (grain) return grain; const n = 320, c = grain = document.createElement('canvas'); c.width = c.height = n; const x = c.getContext('2d'), d = x.createImageData(n, n), r = rand(7);
  const low = Array.from({ length: 1024 }, () => r()), at = (i, j) => low[(j & 31) * 32 + (i & 31)];
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const a = i / 10, b = j / 10, u = a | 0, v = b | 0, f = a - u, g = b - v, s = (at(u, v) * (1 - f) + at(u + 1, v) * f) * (1 - g) + (at(u, v + 1) * (1 - f) + at(u + 1, v + 1) * f) * g; const k = (r() - .5) * 9 + (s - .5) * 7, q = (j * n + i) * 4; d.data[q] = 120 + k * 6; d.data[q + 1] = 95 + k * 5; d.data[q + 2] = 60 + k * 4; d.data[q + 3] = 9 + Math.abs(k); }
  x.putImageData(d, 0, 0); return c;
}
export class Plate {
  constructor(canvas) { this.c = canvas; this.x = canvas.getContext('2d'); }
  begin(w, h, bandU = 0) { this.lit = 0;
    if (this.c.width !== w || this.c.height !== h) { this.c.width = w; this.c.height = h; this.bg = null; }
    this.W = w; this.H = h; this.wide = w / h > 1.05; const u = this.u = this.wide ? Math.min(h / 100, w / 170) : Math.min(w / 62, h / 98);
    this.vw = w / u; this.vh = h / u; const m = this.wide ? 4 : 3; this.m = m; this.band = this.wide ? 13 : 17; // caption band under the frame
    this.frame = { x: m, y: m, w: this.vw - 2 * m, h: this.vh - m - this.band };
    if (!this.bg) { const b = this.bg = document.createElement('canvas'); b.width = w; b.height = h; const x = b.getContext('2d'); x.fillStyle = PAPER; x.fillRect(0, 0, w, h); x.fillStyle = x.createPattern(paperTile(), 'repeat'); x.fillRect(0, 0, w, h);
      const g = x.createRadialGradient(w / 2, h * .45, Math.min(w, h) * .3, w / 2, h / 2, Math.hypot(w, h) * .6); g.addColorStop(0, 'rgba(255,250,236,.35)'); g.addColorStop(1, 'rgba(120,84,40,.2)'); x.fillStyle = g; x.fillRect(0, 0, w, h);
      x.strokeStyle = INK; const f = this.frame; x.globalAlpha = .75; x.lineWidth = .22 * u; x.strokeRect(f.x * u, f.y * u, f.w * u, f.h * u); x.lineWidth = .07 * u; x.strokeRect((f.x + .7) * u, (f.y + .7) * u, (f.w - 1.4) * u, (f.h - 1.4) * u); }
    const x = this.x; x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1; x.drawImage(this.bg, 0, 0); x.setTransform(u, 0, 0, u, 0, 0); x.lineCap = x.lineJoin = 'round';
  }
  art(canvas, alpha = 1) { const x = this.x, f = this.frame; x.save(); x.beginPath(); x.rect(f.x + .8, f.y + .8, f.w - 1.6, f.h - 1.6); x.clip(); x.globalAlpha = alpha; x.setTransform(1, 0, 0, 1, 0, 0); x.drawImage(canvas, 0, 0, this.W, this.H); x.restore(); }
  // A film shot over the whole page, edge to edge. Captions turn light while it shows.
  film(canvas, seen = 1) { const x = this.x; x.save(); x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1; x.drawImage(canvas, 0, 0, this.W, this.H); x.restore(); this.lit = seen + this.lit * (1 - seen); }
  // Darkens one side of a film shot so that lettering reads: 'left', 'top' or 'bottom'.
  dim(side, a = .6, size = .5) { if (a < .004) return; const x = this.x, w = this.vw, h = this.vh, g = side === 'left' ? x.createLinearGradient(0, 0, w * size, 0) : side === 'top' ? x.createLinearGradient(0, 0, 0, h * size) : x.createLinearGradient(0, h, 0, h * (1 - size)); for (let i = 0; i <= 6; i++) { const k = i / 6; g.addColorStop(k, `rgba(8,5,3,${(1 - k * k * (3 - 2 * k)).toFixed(3)})`); } x.save(); x.globalAlpha = a; x.fillStyle = g; x.fillRect(0, 0, w, h); x.restore(); }
  // Says what a film shot is: a photograph and whose, or something imagined.
  tag(s, a = 1) { this.text(s, this.vw - this.m - 1, this.wide ? 6.6 : 5.6, { size: this.wide ? 2.5 : 2.3, italic: true, align: 'right', color: CREAM, a: a * .92, soft: 1 }); }
  clip(fn) { const x = this.x, f = this.frame; x.save(); x.beginPath(); x.rect(f.x + .8, f.y + .8, f.w - 1.6, f.h - 1.6); x.clip(); fn(x); x.restore(); }
  font(size, o = {}) { this.x.font = `${o.italic ? 'italic ' : ''}${o.weight ?? 450} ${size}px "EB Garamond",Georgia,serif`; this.x.letterSpacing = `${(o.track ?? 0) * size}px`; }
  text(s, x, y, o = {}) {
    const a = o.a ?? 1; if (a < .004) return 0; const c = this.x, size = o.size ?? 3.2; c.save(); c.globalAlpha = a; this.font(size, o); c.fillStyle = o.color ?? INK; c.textAlign = o.align ?? 'left'; c.textBaseline = 'alphabetic';
    const lines = o.width ? this.wrap(s, o.width) : [s], lh = (o.lead ?? 1.18) * size; if (o.soft) { c.shadowColor = 'rgba(0,0,0,.75)'; c.shadowBlur = size * .5 * this.u; } if (o.halo) { c.strokeStyle = PAPER; c.lineWidth = size * .28; lines.forEach((l, i) => c.strokeText(l, x, y + i * lh)); }
    lines.forEach((l, i) => c.fillText(l, x, y + i * lh)); c.restore(); return lines.length * lh;
  }
  wrap(s, w) { const out = []; let l = ''; for (const q of s.split(' ')) { const n = l ? l + ' ' + q : q; if (l && this.x.measureText(n).width > w) { out.push(l); l = q; } else l = n; } out.push(l); return out; }
  small(s, x, y, o = {}) { return this.text(s.toUpperCase(), x, y, { size: 1.75, track: .16, weight: 550, color: RED, ...o }); }
  // A pen line through points, drawn up to k of its length, with a slight tremor.
  pen(pts, o = {}) {
    const k = o.k ?? 1, a = o.a ?? 1; if (k <= 0 || a < .004) return null; const c = this.x; let L = 0; const seg = []; for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(d); L += d; }
    c.save(); c.globalAlpha = a; c.strokeStyle = o.color ?? INK; c.lineWidth = o.w ?? .2; if (o.dash) c.setLineDash(o.dash); c.beginPath(); c.moveTo(...pts[0]); let left = L * k, end = pts[0]; const tr = o.shake ?? .05;
    for (let i = 0; i < seg.length && left > 0; i++) { const f = Math.min(1, left / seg[i]), n = Math.max(1, Math.ceil(seg[i] * f / 1.5)), nx = -(pts[i + 1][1] - pts[i][1]) / seg[i], ny = (pts[i + 1][0] - pts[i][0]) / seg[i];
      for (let j = 1; j <= n; j++) { const q = f * j / n, s = Math.sin((pts[i][0] + pts[i][1]) * 3.1 + q * seg[i] * .9) * tr * (j === n && f === 1 ? 0 : 1); end = [mix(pts[i][0], pts[i + 1][0], q) + nx * s, mix(pts[i][1], pts[i + 1][1], q) + ny * s]; c.lineTo(...end); } left -= seg[i]; }
    c.stroke(); c.restore(); return end;
  }
  ring(x, y, r, o = {}) { const n = 40, k = o.k ?? 1; this.pen(Array.from({ length: n + 3 }, (_, i) => { const a = -1.9 + i / n * Math.PI * 2; return [x + Math.cos(a) * r * (1 + i * .0008), y + Math.sin(a) * r]; }), { ...o, k, shake: r * .01 }); }
  dot(x, y, r, o = {}) { const c = this.x; c.save(); c.globalAlpha = o.a ?? 1; c.fillStyle = o.color ?? INK; c.beginPath(); c.arc(x, y, Math.max(0, r), 0, 7); c.fill(); c.restore(); }
  // A note tied to a point by a pen line.
  note(s, from, to, o = {}) { const k = o.k ?? 1; if (k <= 0) return; this.pen([to, from], { k: on(k, 0, .6), w: .13, color: o.color, a: o.a }); this.dot(to[0], to[1], .32, { a: k * (o.a ?? 1), color: o.color }); const al = o.align ?? (from[0] < to[0] ? 'right' : 'left'); this.text(s, from[0] + (al === 'right' ? -.7 : al === 'left' ? .7 : 0), from[1] + (al === 'center' ? (from[1] > to[1] ? 2.4 : -.8) : .85), { size: 2.7, italic: true, a: on(k, .4, .6) * (o.a ?? 1), ...o, align: al }); }
  caption(s, a = 1) { if (!s) return; const size = this.wide ? 3.5 : 3.25, w = this.wide ? Math.min(130, this.vw - 12) : this.vw - 6; this.font(size, {}); const n = this.wrap(s, w).length; let bw = w; while (n > 1 && bw > 20 && this.wrap(s, bw - 1).length === n) bw--; const lh = size * 1.22, y = this.vh - this.band + this.band / 2 - (n * lh) / 2 + size * .86, lit = this.lit > .5; if (lit) this.dim('bottom', a * .72, this.wide ? .34 : .3); this.text(s, this.vw / 2, y, { size, width: bw, align: 'center', a, lead: 1.22, ...(lit ? { color: CREAM, soft: 1 } : {}) }); }
  photo(img, x, y, w, o = {}) { // a print tipped onto the page
    const h = w * (o.crop ? o.crop[3] * img.height / (o.crop[2] * img.width) : img.height / img.width), c = this.x, a = o.a ?? 1; if (a < .004) return h; c.save(); c.globalAlpha = a; c.translate(x + w / 2, y + h / 2); c.rotate(o.turn ?? -.012); c.shadowColor = 'rgba(60,40,15,.35)'; c.shadowBlur = 1.6 * this.u; c.shadowOffsetY = .5 * this.u; c.fillStyle = '#fffaf0'; c.fillRect(-w / 2 - .8, -h / 2 - .8, w + 1.6, h + 1.6); c.shadowColor = 'transparent';
    const q = o.crop ?? [0, 0, 1, 1]; c.drawImage(img, q[0] * img.width, q[1] * img.height, q[2] * img.width, q[3] * img.height, -w / 2, -h / 2, w, h); c.restore(); return h;
  }
}
