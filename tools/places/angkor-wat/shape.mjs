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
export const ours = S => { S.mesh = (el, mat) => { const k = S.key(el, mat); if (!S.meshes.has(k)) S.meshes.set(k, new Geo()); return S.meshes.get(k); }; return S; };
