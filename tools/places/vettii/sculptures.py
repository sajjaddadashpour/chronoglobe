#!/usr/bin/env python3
"""The statuettes of the garden and the double busts, shaped after the descriptions in Mau 1896.

    python3 -m pip install numpy pillow scipy scikit-image fast-simplification embreex
    python3 tools/places/vettii/sculptures.py      # writes public/places/vettii/sculptures.glb

The poses follow the text; faces, hair and folds are ours. Every figure is clothed here, though most of the real ones are nude.
The bodies come from fresco.py, which also paints the walls, so statues and paintings belong together.
"""
import os
import sys

import fast_simplification
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import sculpt as K  # noqa: E402
from fresco import Figure, ball, cloth, normals, pot, solid, tunic, tube  # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'vettii', 'sculptures.glb')
WHITE = (255, 255, 255)
EASE = {'L': [(.10, .10, -1), (-.10, .03, -1)], 'R': [(0, -.06, -1), (-.02, 0, -1)]}  # one leg takes the weight
SHORT = tunic(WHITE, -.25, belt=1)


def loose(dist, at, turned=0, step=.006, size=.2):
    """An animal or a bag, built round its own middle and set at a joint."""
    def make(J):
        v, f, c, n = solid(dist, np.full(3, -size), np.full(3, size), step, WHITE)
        a = np.radians(turned)
        R = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
        p = J(at[0]) + np.array(at[1:], float)
        return v @ R.T + p, f, np.broadcast_to(np.array(WHITE, float), v.shape), n @ R.T
    return make


def hare(G):
    M = K.mirror(G)
    d = K.join(K.egg(G, (0, 0, 0), (.085, .045, .05)), K.egg(G, (.085, 0, .045), (.036, .026, .03)), .02)
    return np.minimum(d, K.chain(M, [(.07, .012, .07, .010), (.03, .022, .12, .009)]))


def kid(G):
    M = K.mirror(G)
    d = K.join(K.egg(G, (0, 0, 0), (.12, .045, .05)), K.chain(G, [(.10, 0, .03, .03), (.15, 0, .09, .024)]), .03)
    d = K.join(d, K.chain(G, [(.15, 0, .10, .026), (.20, 0, .075, .014)]), .01)
    for x in (.08, -.09):
        d = K.join(d, K.chain(M, [(x, .025, -.02, .016), (x + .01, .03, -.10, .010), (x + .03, .03, -.15, .009)]), .012)
    return np.minimum(d, K.chain(M, [(.145, .012, .12, .008), (.12, .03, .15, .004)]))


def duck(G):
    d = K.join(K.egg(G, (0, 0, 0), (.075, .042, .042)), K.chain(G, [(.055, 0, .02, .020), (.075, 0, .07, .014), (.085, 0, .085, .017)]), .02)
    return np.minimum(d, K.chain(G, [(.09, 0, .085, .010), (.122, 0, .078, .006)]))


def grapes(J):
    r = np.random.default_rng(2)
    p = J('finger2-1.R')
    V, F, k = [], [], 0
    for i in range(34):
        z = r.random()
        q = p + np.array([*(r.normal(size=2) * .020 * (1.1 - z)), -.01 - .11 * z])
        v, f = ball(q, .0125, 4)
        V.append(v)
        F.append(f + k)
        k += len(v)
    v, f = np.concatenate(V), np.concatenate(F)
    return v, f, np.broadcast_to(np.array(WHITE, float), v.shape), normals(v, f)


def skin(J):  # a wineskin on the shoulder
    dist = lambda G: K.join(K.egg(G, (0, 0, 0), (.13, .06, .065)), K.chain(G, [(.10, 0, .02, .03), (.17, 0, .0, .014)]), .03) - .003 * np.sin(G.x * 90 + 40 * G.z)
    return loose(dist, ('upperarm01.L', .05, .02, .075))(J)


def jar(J):
    return pot([(.0, 0), (.02, 0), (.05, .06), (.07, .14), (.055, .20), (.026, .235), (.03, .27), (.0, .27)], J('finger2-1.L') + [0.03, -.02, -.13], WHITE)


def stump(J):  # the tree trunk that holds marble figures up
    a = J('foot.R')
    return tube([(a[0] - .07, a[1] - .04, .0), (a[0] - .085, a[1] - .05, .14), (a[0] - .07, a[1] - .045, .27), (a[0] - .06, a[1] - .03, .33)], [.058, .046, .043, .030], WHITE, 14)


def plinth(J):
    z = min(J('foot.L')[2], J('foot.R')[2]) - .055
    c = (J('foot.L') + J('foot.R')) / 2 + [.04, 0, 0]
    return pot([(.0, z - .045), (.165, z - .045), (.17, z - .03), (.165, z + .006), (.0, z + .008)], [c[0], c[1], 0], WHITE, 28)


FIGURES = {
    'bacchus': lambda: Figure('youth', .62, 90, lean=(-2, 8), head=(6, -16), arms={'R': [(.30, -.30, -1), (1, -.15, .15)], 'L': [(.05, .6, -.7), (.35, .5, .75)]}, legs=EASE, wear=[tunic(WHITE, .1, belt=1)], style='long', crown=WHITE, extra=[stump, plinth, lambda J: tube([J('finger2-1.L') + [0, 0, -.52], J('finger2-1.L') + [0, 0, .20]], .010, WHITE, 8), lambda J: solid(lambda G: K.egg(G, (0, 0, 0), (.028, .028, .042)) - .003 * np.sin(G.z * 300), (-.05,) * 3, (.05,) * 3, .004, WHITE)[:1] and loose(lambda G: K.egg(G, (0, 0, 0), (.028, .028, .042)), ('finger2-1.L', 0, 0, .22), 0, .004, .06)(J), lambda J: pot([(.0, 0), (.02, .0), (.008, .02), (.034, .05), (.036, .075), (.0, .072)], J('finger2-1.R') + [.0, 0, -.01], WHITE)]),
    'satyr-skin': lambda: Figure('youth', .60, 90, lean=(-8, -6), head=(-8, 14), arms={'L': [(.5, .5, .15), (-.2, -.35, 1)], 'R': [(.3, -.35, -1), (.85, .2, .1)]}, legs={'L': [(.35, .12, -1), (-.25, .02, -1)], 'R': EASE['R']}, wear=[SHORT], extra=[skin, stump, plinth]),
    'satyr-jar': lambda: Figure('youth', .66, 90, lean=(4, 6), head=(12, 12), arms={'L': [(.45, .25, -.9), (.9, -.2, .15)], 'R': [(.3, -.35, -1), (.8, .55, -.1)]}, legs=EASE, wear=[SHORT, cloth(WHITE, [('upperarm01.L', -.03, 0, .03), ('spine02', -.12, .02, 0), ('upperleg01.R', -.10, -.06, 0)], [.045, .05, .035])], extra=[jar, stump, plinth]),
    'boy-hare': lambda: Figure('child', .56, 90, head=(8, 8), arms={'L': [(.35, .2, -1), (.85, -.55, .15)], 'R': [(.35, -.2, -1), (.85, .55, .05)]}, legs=EASE, wear=[SHORT], extra=[loose(hare, ('spine02', .16, .0, -.03), 70), stump, plinth]),
    'boy-bound': lambda: Figure('child', .56, 90, lean=(-4, 4), head=(-6, -22), arms={'L': [(-.55, .25, -1), (-.25, -.75, -.6)], 'R': [(-.55, -.25, -1), (-.25, .75, -.6)]}, legs={'L': [(.05, .04, -1), (0, 0, -1)], 'R': [(.25, .02, -1), (-.15, .10, -1)]}, wear=[SHORT], extra=[stump, plinth]),
    'youth-kid': lambda: Figure('youth', .68, 90, head=(4, -14), arms={'L': [(.4, .2, -1), (.85, -.45, .25)], 'R': [(.05, -.2, -1), (.35, -.05, -1)]}, legs=EASE, wear=[SHORT], extra=[loose(kid, ('spine02', .15, .03, -.02), 65), stump, plinth]),
    'boy-duck': lambda: Figure('child', .60, 90, lean=(0, 4), head=(-4, -18), arms={'L': [(.3, .25, -1), (.8, -.25, .25)], 'R': [(.45, -.5, .2), (.35, -.1, 1)]}, legs=EASE, wear=[SHORT], extra=[loose(duck, ('spine02', .13, .10, -.05), 25), grapes, plinth]),
}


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


def main():
    shapes = {}
    for name, make in FIGURES.items():
        b = make()
        parts = []
        low = min((v @ b.R.T)[np.unique(f), 2].min() for v, f, _, _ in b.parts if len(f))
        for v, f, c, n in b.parts:
            v = ((v @ b.R.T) - [0, 0, low]) * b.h
            v, f = weld(v, f)
            if len(f):
                parts.append((v, f, normals(v, f)))
        shapes[name], shapes[name + '_far'] = finish(parts, 9000, 700)
        print(name, len(shapes[name]['f']), len(shapes[name + '_far']['f']), shapes[name]['v'].min(0).round(2), shapes[name]['v'].max(0).round(2), flush=True)
    shapes['heads'], shapes['heads_far'] = finish(heads(), 9000, 600)
    print('heads', shapes['heads']['v'].min(0).round(2), shapes['heads']['v'].max(0).round(2))
    K.write(OUT, shapes, 'Chronoglobe, CC BY-SA 4.0. Bodies from MakeHuman (CC0).')


if __name__ == '__main__':
    main()
