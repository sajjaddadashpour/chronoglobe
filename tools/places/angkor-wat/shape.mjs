// Shapes for this place. bar() in lib.mjs draws round bars with the inside outwards; other places are built on that, so it is put right here.
import { Geo as Plain } from '../lib.mjs';

export class Geo extends Plain {
  bar(path, r, seg) {
    const v = this.n.length, k = this.i.length; super.bar(path, r, seg);
    for (let i = v; i < this.n.length; i++) this.n[i] *= -1; for (let i = k; i < this.i.length; i += 3) [this.i[i + 1], this.i[i + 2]] = [this.i[i + 2], this.i[i + 1]];
    return this;
  }
}
// Shapes that the scene makes for itself are of the same kind.
// A part that is absent at this date is simply not drawn. S.hush: while it is set, nothing is drawn and nothing stops a visitor. A date leaves out a part of the place in this way: when(S, 'precinct', () => ...).
export const ours = S => {
  const nav = S.nav, dumb = Object.fromEntries(Object.keys(nav).map(k => [k, []])); let hush = false;
  Object.defineProperty(S, 'hush', { get: () => hush, set: v => { hush = v; S.nav = v ? dumb : nav; } });
  const put = S.put.bind(S), statue = S.statue.bind(S); S.put = (...a) => { if (!hush && S.has(a[0])) put(...a); }; S.statue = (...a) => { if (!hush && S.has(a[0])) statue(...a); };
  S.mesh = (el, mat) => { if (hush || !S.has(el)) return new Geo(); const k = S.key(el, mat); if (!S.meshes.has(k)) S.meshes.set(k, new Geo()); return S.meshes.get(k); }; return S;
};
export const when = (S, el, f) => { const was = S.hush; S.hush = was || !S.has(el); try { return f(); } finally { S.hush = was; } };
