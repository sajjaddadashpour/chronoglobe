#!/usr/bin/env python3
"""The statuettes of the garden, the double busts and the covers of the couches, light enough for every phase. film/ holds the fine ones they are thinned from.

    python3 -m pip install numpy pillow scipy scikit-image fast-simplification embreex
    python3 tools/places/vettii/sculptures.py WORK      # WORK: where film/statues.py, film/boy.py and couches.py wrote; writes public/places/vettii/sculptures.glb

Every figure is clothed here, though most of the real ones are nude. The two heads are shaped here, on bodies from fresco.py.
"""
import os
import sys

import fast_simplification
import numpy as np
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import sculpt as K  # noqa: E402
from fresco import Figure, normals, pot, tunic  # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'vettii', 'sculptures.glb')
WHITE = (255, 255, 255)
# name here: file from film/statues.py (boy: film/boy.py), and whether it is mirrored
FIGURES = {'bacchus': ('bacchus', 0), 'satyr-skin': ('satyr-skin', 0), 'satyr-jar': ('satyr-jar', 0), 'boy-hare': ('boy-hare', 0), 'youth-kid': ('youth-kid', 0),
           'boy-bound': ('boy', 0), 'boy-bound-twin': ('boy', 1), 'boy-duck': ('boy-duck', 0), 'boy-duck-twin': ('boy-duck', 1)}


def light(v, f, n, want):
    """Fewer triangles; each point takes the direction of the nearest old one."""
    if len(f) > want:
        q, g = fast_simplification.simplify(v.astype(np.float32), f.astype(np.int32), target_count=int(want), agg=6)
    else:
        q, g = v, f
    q, g = K.compact(np.asarray(q, np.float32), np.asarray(g, np.int32))
    m = normals(q.astype(float), g)
    lost = np.linalg.norm(m, axis=1) < .5  # a point without a direction would be drawn as a black spot
    m[lost] = (q - q.mean(0))[lost] + 1e-4
    return q, g, m / np.linalg.norm(m, axis=1, keepdims=True)


def finish(parts, near, far):
    """parts: (points, faces, normals). Returns the shape for close by and the one for far away."""
    total = sum(len(f) for _, f, _ in parts)
    V, Fa, k = [], [], 0
    for v, f, _ in parts:
        V.append(v)
        Fa.append(f + k)
        k += len(v)
    whole, faces = np.concatenate(V).astype(np.float32), np.concatenate(Fa).astype(np.int32)
    out = []
    for want in (near, far):
        Q, N, G, k = [], [], [], 0
        for v, f, n in parts:
            q, g, m = light(v, f, n, max(24, want * (len(f) / total) ** .8 * total ** 0 if len(parts) == 1 else want * len(f) / total))
            Q.append(q)
            N.append(m)
            G.append(g + k)
            k += len(q)
        q, n, g = np.concatenate(Q), np.concatenate(N).astype(np.float32), np.concatenate(G).astype(np.int32)
        ao = K.occlusion(whole, faces, q, n, .25)
        out.append({'v': q, 'n': n, 'f': g, 'ao': ao, 'rgb': np.full((len(q), 3), 255, np.uint8)})
    return out


def weld(v, f):
    """Points that share a place become one, so that thinning does not tear seams."""
    _, i, back = np.unique(np.round(v, 5), axis=0, return_index=True, return_inverse=True)
    f = back.reshape(-1)[f]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    v, f = K.compact(v[i].astype(np.float32), f.astype(np.int32))
    return v.astype(float), f


def heads():
    """Two bearded heads, back to back on one block, as on the ivy columns."""
    parts = []
    for turn, beard, style in ((90, True, 'short'), (270, False, 'long')):
        b = Figure('old' if beard else 'youth', 1.55, turn, beard=beard, style=style, crown=WHITE, wear=[tunic(WHITE, 0)])
        z = b.at('neck01')[2] - .10
        for v, f, c, n in b.parts:
            v = (v @ b.R.T - [0, 0, b.foot]) * b.h
            x = 1 if turn == 90 else -1
            v = v - [b.at('head')[0] - x * .075, b.at('head')[1], z]
            f = f[(v[f][:, :, 2].min(1) > 0) & ((np.abs(v[f][:, :, 1]) < .13).all(1))]
            if len(f):
                v, f = weld(v, f)
                parts.append((v, f, normals(v, f)))
    v, f, c, n = pot([(.0, -.05), (.12, -.05), (.12, .0), (.10, .03), (.0, .05)], [0, 0, .02], WHITE)
    return parts + [(v, f, n)]


def cloth(work, name):
    """The covers of a couch from couches.py: as laid close by, thinned with their colours for far away."""
    d = np.load(os.path.join(work, name + '.npz'))
    v, f, n, rgb = (d[k] for k in ('v', 'f', 'n', 'rgb'))
    out = []
    q, g = v, f
    for want in (None, 1500):
        if want:
            w, h = weld(v.astype(float), f)
            q, g, _ = light(w, h, None, want)
        i = cKDTree(v).query(q)[1] if want else slice(None)
        out.append({'v': q.astype(np.float32), 'n': n[i], 'f': g.astype(np.int32), 'ao': K.occlusion(v, f, q.astype(np.float32), n[i], .25), 'rgb': rgb[i]})
    return out


def main():
    shapes = {}
    for name in ('couch', 'couch-short'):
        shapes[name], shapes[name + '_far'] = cloth(sys.argv[1], name)
        print(name, len(shapes[name]['f']), len(shapes[name + '_far']['f']), flush=True)
    for name, (file, mirrored) in FIGURES.items():
        d = np.load(os.path.join(sys.argv[1], file + '.npz'))
        v, f = d['v'].astype(float), d['f']
        f = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]) if f.shape[1] == 4 else f
        if mirrored:
            v, f = v * [1, -1, 1], f[:, ::-1]
        v, f = fast_simplification.simplify(v.astype(np.float32), f.astype(np.int32), target_count=40000, agg=5)
        v, f = weld(v, f)
        shapes[name], shapes[name + '_far'] = finish([(v, f, normals(v, f))], 3600, 500)
        print(name, len(shapes[name]['f']), len(shapes[name + '_far']['f']), shapes[name]['v'].min(0).round(2), shapes[name]['v'].max(0).round(2), flush=True)
    shapes['heads'], shapes['heads_far'] = finish(heads(), 5000, 500)
    print('heads', shapes['heads']['v'].min(0).round(2), shapes['heads']['v'].max(0).round(2))
    K.write(OUT, shapes, 'Chronoglobe, CC BY-SA 4.0. Bodies from MakeHuman (CC0).')


if __name__ == '__main__':
    main()
