"""Figures and scenes for painted walls: bodies from MakeHuman (CC0, see body.py) are posed, dressed with cloth shaped from
distance functions (sculpt.py), looked at through a picture frame, and turned into paint: a few flat tones laid side by side, a warm
light, a cool shadow, and dark strokes on the side away from the light. Needs numpy, scipy, pillow, scikit-image and embreex.

    f = Figure('man', height=.7, turn=30, arms={'L': [(1, .2, .3), (.2, 0, 1)]}, legs={...}, wear=[tunic((190, 60, 40))])
    im = Scene(1.0, 1.05, 640).back(paint_function).put(f, x=.4, y=.1).render()

Directions are those of the figure: x forward, y to its left, z up. turn is seen from above: 0 looks at us, 90 to our right.
"""
import functools
import zlib

import numpy as np
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
from scipy import ndimage
from skimage.measure import marching_cubes

import sculpt as K
from body import Body, face_image, onto, turn

F = np.float32
SUN = np.array([-.55, -.62, .60]) / np.linalg.norm([-.55, -.62, .60])  # over the viewer's left shoulder; x right, y into the picture, z up
SKIN = {'man': (196, 128, 84), 'woman': (222, 176, 138), 'child': (224, 168, 126), 'old': (178, 116, 80), 'gold': (222, 172, 70), 'marble': (226, 220, 206)}


def noise(p, f, seed=1):
    """Smooth value noise at points p (n, k), -1..1."""
    q = np.asarray(p, float) * f + seed * 17.3
    i, t = np.floor(q).astype(np.int64), None
    t = q - i
    t = t * t * (3 - 2 * t)
    out = 0
    for c in range(1 << q.shape[-1]):
        w, h = 1, seed * 374761393
        for k in range(q.shape[-1]):
            b = c >> k & 1
            w = w * (t[..., k] if b else 1 - t[..., k])
            h = h + (i[..., k] + b) * (668265263, 2147483647, 1274126177)[k]
        h = (h ^ h >> 13) * 1274126177 & 0x7fffffff
        out = out + w * ((h ^ h >> 16) & 0xffff) / 32767.5
    return out - 1


def grain(h, w, f, seed=1):
    y, x = np.mgrid[0:h, 0:w]
    return noise(np.stack([x, y], -1), f, seed)


@functools.lru_cache(None)
def shape_of(kind):
    a = {'man': ('male', 'young', 'maxmuscle-averageweight', .75), 'youth': ('male', 'young', 'averagemuscle-averageweight', .6), 'old': ('male', 'old', 'averagemuscle-averageweight', .4),
         'woman': ('female', 'young', 'averagemuscle-averageweight', .7), 'nurse': ('female', 'old', 'averagemuscle-averageweight', .3), 'child': ('male', 'child', 'averagemuscle-maxweight', 0), 'girl': ('female', 'young', 'averagemuscle-minweight', .5)}[kind]
    q = f'{a[0]}-{a[1]}-{a[2]}'
    t = {f'macrodetails/caucasian-{a[0]}-{a[1]}': 1, f'macrodetails/universal-{q}': 1}
    if a[3]:
        t[f'macrodetails/proportions/{q}-idealproportions'] = a[3]
    if kind == 'man' or kind == 'youth':
        t['nose/nose-hump-decr'] = .5
    return Body(t)


@functools.lru_cache(None)
def skin_image(kind):
    name = {'woman': 'skin_young_caucasian_female.jpg', 'girl': 'skin_young_caucasian_female.jpg', 'nurse': 'skin_young_caucasian_female.jpg'}.get(kind, 'skin_young_caucasian_male.jpg')
    im = np.asarray(face_image(name).convert('RGB').resize((1024, 1024))).astype(float)
    return im / np.median(im.reshape(-1, 3), 0)


class Mesh:
    def __init__(self):
        self.v, self.f, self.c, self.n = [], [], [], []
        self.k = 0

    def add(self, v, f, c, n=None):
        v, f = np.asarray(v, float), np.asarray(f, np.int64)
        if n is None:
            n = normals(v, f)
        self.v.append(v)
        self.n.append(n)
        self.f.append(f + self.k)
        self.c.append(np.broadcast_to(np.asarray(c, float), (len(v), 3)))
        self.k += len(v)
        return self

    def get(self):
        return np.concatenate(self.v), np.concatenate(self.f), np.concatenate(self.c), np.concatenate(self.n)


def normals(v, f):
    q = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    n = np.zeros_like(v)
    for k in range(3):
        np.add.at(n, f[:, k], q)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def solid(dist, lo, hi, step, colour):
    """A shape from a distance function, as points, faces, colours and normals."""
    G = K.Grid(lo, hi, step)
    d = np.broadcast_to(dist(G), G.shape).astype(F)
    if d.min() > 0 or d.max() < 0:
        return None
    v, f, _, _ = marching_cubes(d, 0., spacing=(step,) * 3)
    v = v + np.array(lo)
    if K._outward(v, f) < 0:
        f = f[:, ::-1]
    c = colour(v) if callable(colour) else np.asarray(colour, float)
    return v, f, c, normals(v, f)


# ---- cloth. Each returns a function of the posed figure that gives a distance function, its box and its colour ----
def folds(G, down, side, deep=.012, wide=34., seed=3):
    """Ridges that run along `down` and wander."""
    d = np.asarray(down, F) / np.linalg.norm(down)
    s = np.asarray(side, F) / np.linalg.norm(side)
    t = np.cross(d, s)
    X = np.broadcast_arrays(G.x, G.y, G.z)
    u, a, b = (sum(X[k] * q[k] for k in range(3)) for q in (d, s, t))
    f = lambda q: 1 - 2 * np.abs(np.sin(q * .5)) ** .8  # narrow ridges, broad hollows
    w = f(a * wide * 1.25 + 1.6 * np.sin(u * 6 + seed) + .9 * np.sin(b * 11 + seed * 2)) + .6 * f(b * wide * 1.3 + a * 9 + 1.5 * np.sin(u * 5.1 + seed)) + .4 * f((a - b) * wide * 2.3 + 2.2 * np.sin(u * 8))
    return -deep * w * .75


def _legs(J, k, r, low, G, wide=1.):
    d = None
    for s in 'LR':
        h, n, a = J('upperleg01.' + s), J('lowerleg01.' + s), J('foot.' + s)
        if low < 1:
            a = n + (a - n) * max(low, .04)
            n = h + (n - h) * min(1, 1 + low)
            a = np.maximum(low, 0) * a + (1 - max(low, 0)) * (n + (n - h) * .04) if low < 0 else a
        e = K.chain(G, [(*h, .088 * r * k), (*n, .064 * r * k), (*a, .058 * r * wide * k)], k=.04 * k)
        d = e if d is None else K.join(d, e, .05 * k)
    hl, hr, nl, nr, al, ar = (J(q) for q in ('upperleg01.L', 'upperleg01.R', 'lowerleg01.L', 'lowerleg01.R', 'foot.L', 'foot.R'))
    for t in (.25, .5, .75):  # the cloth that spans from leg to leg
        a = al + (ar - al) * t
        n = nl + (nr - nl) * t
        h = hl + (hr - hl) * t
        n, a = (h + (n - h) * (1 + low), h + (n - h) * (1.04 + low)) if low < 0 else (n, n + (a - n) * min(1, max(low, .04)))
        d = K.join(d, K.chain(G, [(*(hl + (hr - hl) * t), .07 * k), (*n, .042 * k), (*a, .040 * wide * k)], k=.03 * k), .035 * k)
    return d


def _torso(J, k, r, G, one=False):
    p, c = (J('upperleg01.L') + J('upperleg01.R')) / 2, J('spine02')
    a, b = J('upperarm01.L'), J('upperarm01.R')
    d = K.join(K.bone(G, p, c, .098 * r * k, .100 * r * k), K.bone(G, a * .84 + b * .16, b * .84 + a * .16, .060 * r * k, .060 * r * k), .08 * k)
    return d


def tunic(col, low=0., r=1., belt=None, sleeve=True, edge=None):
    """Chiton or tunic. low: 0 ends at the knee, 1 at the ankle, below 0 above the knee."""
    def make(J, k):
        def dist(G):
            d = K.join(_torso(J, k, r, G), _legs(J, k, r * 1.02, low, G, 1.25), .08 * k)
            if sleeve:
                for s in 'LR':
                    a, e = J('upperarm01.' + s), J('lowerarm01.' + s)
                    d = K.join(d, K.bone(G, a, a + (e - a) * .55, .050 * k, .062 * k), .03 * k)
            p, c = (J('upperleg01.L') + J('upperleg01.R')) / 2, J('spine02')
            if belt:
                w = p + (c - p) * .42
                q = (c - p) / np.linalg.norm(c - p)
                h = (G.x - w[0]) * q[0] + (G.y - w[1]) * q[1] + (G.z - w[2]) * q[2]
                d = d + .016 * k * np.exp(-(h / (.018 * k)) ** 2)
            knee = (J('lowerleg01.L') + J('lowerleg01.R') + J('foot.L') + J('foot.R')) / 4
            d = d + folds(G, knee - c, J('upperarm01.L') - J('upperarm01.R'), .013 * k, 78 / k)
            n = J('neck01')
            return np.maximum(d, -(np.sqrt((G.x - n[0]) ** 2 + (G.y - n[1]) ** 2 + (G.z - n[2] - .03 * k) ** 2) - .085 * k))
        return dist, col, edge
    return make


def mantle(col, low=1., r=1.1, over='L', edge=None, up=0.):
    """A cloak round hips and legs, with its end thrown over a shoulder ('L', 'R' or None)."""
    def make(J, k):
        def dist(G):
            d = _legs(J, k, r, low, G, 1.15)
            p, c = (J('upperleg01.L') + J('upperleg01.R')) / 2, J('spine02')
            d = K.join(d, K.bone(G, p, p + (c - p) * (.35 + up), .108 * r * k, .108 * r * k), .05 * k)
            if over:
                s, o = J('upperarm01.' + over), J('upperleg01.' + ('R' if over == 'L' else 'L'))
                fr = J.front * .13 * k
                e = J('lowerarm01.' + over)
                d = K.join(d, K.chain(G, [(*(o + fr * .5), .045 * k), (*((o + s) / 2 + fr * .85), .040 * k), (*(s + fr * .25 + [0, 0, .015 * k]), .044 * k), (*(s - fr * .7), .045 * k), (*(p - fr * .7), .05 * k)], k=.035 * k), .02 * k)
                d = K.join(d, K.chain(G, [(*s, .046 * k), (*e, .046 * k), (*(e - [0, 0, .28 * k]), .034 * k)], k=.03 * k), .03 * k)
            knee = (J('lowerleg01.L') + J('lowerleg01.R')) / 2
            return d + folds(G, knee - p + (J('foot.L') - J('lowerleg01.L')) * .7 + J.left * .35 * k, J.left, .016 * k, 62 / k, 5)
        return dist, col, edge
    return make


def cloth(col, pts, r=.05, flat=None, deep=.014, edge=None):
    """A loose piece along points given as (joint or None, dx, dy, dz) in the figure's own directions."""
    def make(J, k):
        P = [(J(j) if j else np.zeros(3)) + (J.front * x + J.left * y + np.array([0, 0, z])) * k for j, x, y, z in pts]
        rr = r if isinstance(r, (list, tuple)) else [r] * len(P)

        def dist(G):
            d = K.chain(G, [(*p, q * k) for p, q in zip(P, rr)], k=.05 * k)
            return d + folds(G, P[-1] - P[0] + 1e-3, J.left + .2 * J.front, deep * k, 80 / k, 7)
        return dist, col, edge
    return make


class Figure:
    def __init__(self, kind='man', height=1., turn=0, lean=(0, 0), twist=0, root=(0, 0), arms=None, legs=None, head=(0, 0), wear=(), skin=None, hair=(70, 40, 24), style='short', wings=None, crown=None, beard=False, boots=None, fingers=.35, extra=()):
        """lean: spine forward and to its left, degrees; twist of the chest to its left; root: the whole body tipped forward and to its left."""
        b = shape_of(kind)
        self.b = b = _copy(b)
        k = 1 / b.v[np.unique(b.faces), 2].max()
        b.v, b.head, b.tail = b.v * k, b.head * k, b.tail * k
        rad = np.radians
        for i in ('spine04', 'spine03', 'spine02', 'spine01'):
            b.rotate(i, turnz(twist / 4) @ rot('y', lean[0] / 4) @ rot('x', -lean[1] / 4))
        for i, q in (('neck02', .5), ('head', .5)):
            b.rotate(i, turnz(head[1] * q) @ rot('y', head[0] * q))
        rest = {'L': (0, 1), 'R': (0, -1)}
        for s in 'LR':
            y = rest[s][1]
            u, l = (arms or {}).get(s) or [(.05, .22 * y, -1), (.25, .05 * y, -1)]
            for joint, end, d in (('upperarm01.', 'lowerarm01.', u), ('lowerarm01.', 'wrist.', l), ('wrist.', 'finger3-1.', l)):
                b.aim(joint + s, end + s, b.at(joint + s) + np.asarray(d, float))
            for q in ('2', '3', '4', '5'):
                for p in ('1', '2', '3'):
                    j = f'finger{q}-{p}.{s}'
                    ax = b.at('finger5-1.' + s) - b.at('finger2-1.' + s)
                    b.rotate(j, bend(ax * (1 if s == 'L' else -1) * -1, rad(fingers * 75)))
            u, l = (legs or {}).get(s) or [(0, .04 * y, -1), (-.02, 0, -1)]
            b.aim('upperleg01.' + s, 'lowerleg01.' + s, b.at('upperleg01.' + s) + np.asarray(u, float))
            b.aim('lowerleg01.' + s, 'foot.' + s, b.at('lowerleg01.' + s) + np.asarray(l, float))
            if abs(l[2]) > .5:
                b.aim('foot.' + s, 'toe2-1.' + s, b.at('foot.' + s) + np.array([.92, .16 * y, -.30]))
        R = turnz(-90 + turn) @ rot('x', -root[1]) @ rot('y', root[0])  # 0 looks out of the picture, that is along -y
        self.R, self.h = R, height
        P = b.posed()
        use = b.faces[(b.faces < 13380).all(1)]
        self.low = 0.
        self.mesh = m = Mesh()
        base = np.array(skin if isinstance(skin, tuple) else SKIN.get(skin or {'nurse': 'woman', 'girl': 'woman', 'youth': 'man'}.get(kind, kind)), float)
        im = skin_image(kind)
        uv = np.zeros((len(P), 2))
        uv[b.faces.reshape(-1)] = b.uv[b.fuv.reshape(-1)]
        c = im[np.clip(((1 - uv[:, 1]) * 1023).astype(int), 0, 1023), np.clip((uv[:, 0] * 1023).astype(int), 0, 1023)]
        c = np.clip(base * (1 + (c - 1) * .85), 0, 255)
        if boots is not None:
            z = np.minimum(np.linalg.norm(P - b.at('foot.L'), axis=1), np.linalg.norm(P - b.at('foot.R'), axis=1))
            c = np.where((z < .13)[:, None], np.array(boots, float), c)
        t = np.concatenate([use[:, [0, 1, 2]], use[:, [0, 2, 3]]])
        self.J = J = lambda n: b.at(n)
        J.front, J.left = np.array([1., 0, 0]), np.array([0, 1., 0])
        self.parts = [(P, t, c, normals(P, t))]
        self._eyes()
        self._hair(np.array(hair, float), style, crown, beard)
        for w in wear:
            dist, col, edge = w(J, 1.)
            near = np.asarray(dist(K.Points(P))).reshape(-1) < .030  # skin under the cloth is left out
            v, f, c, n = self.parts[0]
            self.parts[0] = (v, f[~near[f].all(1)], c, n)
            q = solid(dist, P.min(0) - .22, P.max(0) + .22, .0085, np.array(col, float))
            if q:
                v, f, c, n = q
                c = np.broadcast_to(c, v.shape).copy()
                if edge is not None:  # a coloured border along the lower hem
                    z = v[:, 2] - v[:, 2].min()
                    c[z < .035] = edge
                self.parts.append((v, f, c, n))
        if wings:
            self._wings(np.array(wings, float))
        for e in extra:
            self.parts.append(e(J))
        for v, f, c, n in self.parts:
            m.add(v @ R.T, f, c, n @ R.T)
        self.v, self.f, self.c, self.n = m.get()
        self.foot = self.v[np.unique(self.f), 2].min()  # the body model has loose points too

    def at(self, name, d=(0, 0, 0)):
        """Where a joint is in the picture's metres, when the figure's lowest point stands at 0."""
        p = self.R @ (self.J(name) + np.asarray(d, float))
        return (p - [0, 0, self.foot]) * self.h

    def _eyes(self):
        b = self.b
        c = {s: b.at('eye.' + s) for s in 'LR'}
        i = b.names.index('head')
        R, _ = b.world()
        f = R[i] @ [1, 0, 0]
        for s in 'LR':
            v, t = ball(c[s] + f * .0015, .0105, 10)
            d = (v - c[s]) @ f / .0105
            col = np.where(d[:, None] > .80, np.array([34, 20, 14.]), np.array([236, 226, 206.]))
            self.parts.append((v, t, col, normals(v, t)))

    def _hair(self, col, style, crown, beard):
        b = self.b
        R, _ = b.world()
        i = b.names.index('head')
        M = R[i]
        e = (b.at('eye.L') + b.at('eye.R')) / 2
        s = np.linalg.norm(b.at('neck01') - e) / .155
        o = e + M @ np.array([-.075, 0, .035]) * s

        def loc(G):
            X = [np.broadcast_arrays(G.x, G.y, G.z)[k] - o[k] for k in range(3)]
            g = K.Points.__new__(K.Points)
            g.x, g.y, g.z = (sum(X[k] * M[k, j] for k in range(3)) / s for j in range(3))
            return g

        def dist(G):
            g = loc(G)
            d = K.egg(g, (-.006, 0, .012), (.098, .083, .094))
            face = K.egg(g, (.095, 0, -.055), (.062, .072, .082))
            if style == 'long':
                d = K.join(d, K.chain(g, [(-.05, .062, -.03, .035), (-.045, .08, -.12, .03), (.0, .085, -.20, .018)], k=.03), .03)
                d = K.join(d, K.chain(g, [(-.05, -.062, -.03, .035), (-.045, -.08, -.12, .03), (.0, -.085, -.20, .018)], k=.03), .03)
            if style in ('bun', 'veil'):
                d = K.join(d, K.egg(g, (-.105, 0, .0), (.042, .042, .042)), .02)
                d = K.join(d, K.chain(g, [(.055, .045, .045, .018), (.0, .080, -.005, .018), (-.06, .06, -.02, .02)], k=.02), .012)
                d = K.join(d, K.chain(g, [(.055, -.045, .045, .018), (.0, -.080, -.005, .018), (-.06, -.06, -.02, .02)], k=.02), .012)
            if style == 'cap':  # the soft Phrygian cap
                d = K.join(K.egg(g, (-.008, 0, .02), (.108, .092, .098)), K.chain(g, [(-.02, 0, .09, .05), (.03, 0, .14, .03), (.065, 0, .13, .018)], k=.03), .04)
            d = K.cut(d, face, .012)
            if beard:
                d = np.minimum(d, K.cut(K.egg(g, (.052, 0, -.115), (.048, .052, .055)), K.egg(g, (.10, 0, -.082), (.034, .026, .018)), .01))
            w = .0045 if style != 'cap' else .002
            return (d - w * (np.sin(g.z * 190 + 40 * g.y) + np.sin(g.y * 170 + 60 * g.x)) * .8) * s
        lo, hi = o - .30 * s, o + .22 * s
        q = solid(dist, lo, hi, .0062 * s, col)
        if q:
            self.parts.append(q)
        if crown is not None:  # leaves round the head
            v, f, c = [], [], []
            r = np.random.default_rng(4)
            for a in np.linspace(0, 2 * np.pi, 34, endpoint=False):
                p = np.array([np.cos(a) * .102 - .004, np.sin(a) * .088, .055 + .022 * np.cos(a)])
                d = np.array([-np.sin(a), np.cos(a), .9 * (r.random() - .3)])
                u = np.cross(d, p)
                u /= np.linalg.norm(u)
                d = d / np.linalg.norm(d)
                q = [p, p + d * .022 + u * .010, p + d * .046, p + d * .022 - u * .010]
                k = len(v)
                v += [o + M @ (x * s) for x in q]
                f += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
                c += [np.array(crown, float) * (.75 + .5 * r.random())] * 4
            v, f = np.array(v), np.array(f)
            self.parts.append((v, f, np.array(c), normals(v, f)))

    def _wings(self, col):
        J = self.J
        for s, y in (('L', 1), ('R', -1)):
            a = J('upperarm01.' + s) * .55 + J('spine01') * .45 + np.array([-.075, 0, 0])
            v, f, c = [], [], []
            for r in range(3):
                n = 9 + r * 2
                for i in range(n):
                    t = i / (n - 1)
                    ang = np.radians(80 - 105 * t)
                    L = (.12 + .10 * r) * (1 - .30 * abs(t - .3))
                    d = np.array([-.55, y * np.cos(ang), np.sin(ang) + .12])
                    d /= np.linalg.norm(d)
                    p = a + d * (.02 + .02 * r) + np.array([-.006 * r - .001 * i, 0, 0])
                    w = np.cross(d, [1, 0, 0])
                    w = w / np.linalg.norm(w) * (.015 + .004 * r)
                    k = len(v)
                    v += [p - w * .5, p + w * .5, p + d * L * .7 + w, p + d * L, p + d * L * .7 - w]
                    f += [(k, k + 1, k + 2), (k, k + 2, k + 4), (k + 4, k + 2, k + 3)]
                    c += [col * (1.05 - .16 * r) * (.92 + .16 * (i % 2))] * 5
            v, f = np.array(v), np.array(f)
            self.parts.append((v, f, np.clip(np.array(c), 0, 255), normals(v, f)))


def bend(ax, a):  # turn(), for where that name is taken
    return turn(ax, a)


def turnz(d):
    return turn((0, 0, 1), np.radians(d))


def rot(ax, d):
    return turn({'x': (1, 0, 0), 'y': (0, 1, 0)}[ax], np.radians(d))


def _copy(b):
    import copy
    q = copy.copy(b)
    q.R = b.R.copy()
    q.v, q.head, q.tail = b.v.copy(), b.head.copy(), b.tail.copy()
    return q


def ball(c, r, n=12):
    u, w = np.meshgrid(np.linspace(0, 2 * np.pi, n * 2 + 1), np.linspace(-np.pi / 2, np.pi / 2, n + 1))
    v = np.stack([np.cos(w) * np.cos(u), np.cos(w) * np.sin(u), np.sin(w)], -1).reshape(-1, 3) * r + c
    m = n * 2 + 1
    f = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1) for j in range(n) for i in range(2 * n)] + [(j * m + i, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(n) for i in range(2 * n)]
    return v, np.array(f)


def curve(pts, n=60):
    """A smooth line through points (Catmull-Rom)."""
    P = np.asarray(pts, float)
    Q = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]])
    t = np.linspace(0, len(P) - 1, n)
    i = np.minimum(t.astype(int), len(P) - 2)
    u = (t - i)[:, None]
    a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
    return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)


def tube(pts, r, col, n=8):
    """A round bar through picture points, as a thing for a scene."""
    P = np.asarray(pts, float)
    r = np.broadcast_to(r, len(P))
    v = []
    for i, p in enumerate(P):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        d /= np.linalg.norm(d) + 1e-9
        a = np.cross(d, [0, 0, 1] if abs(d[2]) < .9 else [1, 0, 0])
        a /= np.linalg.norm(a)
        b = np.cross(d, a)
        v += [p + (a * np.cos(t) + b * np.sin(t)) * r[i] for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]
    f = [q for i in range(len(P) - 1) for j in range(n) for q in ((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))]
    v, f = np.array(v), np.array(f)
    n_ = normals(v, f)
    if ((v - P.mean(0)) * n_).sum() < 0:
        f, n_ = f[:, ::-1], -n_
    return v, f, np.array(col, float), n_


def block(x0, x1, y0, y1, z0, z1, col):
    v, f = [], []
    for q in ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)]):
        k = len(v)
        v += q
        f += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    v, f = np.array(v, float), np.array(f)
    return v, f, np.array(col, float), normals(v, f)


def pot(prof, at, col, n=24):
    """A turned vessel; prof is [radius, z]."""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    v = np.array([(r * np.cos(t), r * np.sin(t), z) for r, z in prof for t in a]) + at
    f = np.array([q for j in range(len(prof) - 1) for i in range(n) for q in ((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n), (j * n + i, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))])
    return v, f, np.array(col, float), normals(v, f)


def shape(dist, lo, hi, step, col, at=(0, 0, 0), turned=0, s=1.):
    """An animal or a rock from a distance function; x forward. turned as for figures."""
    v, f, c, n = solid(dist, np.array(lo), np.array(hi), step, col)
    R = turnz(-90 + turned)
    return v @ R.T * s + at, f, c, n @ R.T


class Scene:
    """A picture w x h metres at px pixels a metre. Pictures are drawn twice as large and brought down."""
    def __init__(self, w, h, px, over=2, tip=0.):
        self.w, self.h, self.W, self.H, self.over, self.tip = w, h, int(round(w * px)), int(round(h * px)), over, tip
        self.px = px
        self.things = []
        self.bg = np.full((self.H * over, self.W * over, 3), 128.)

    def back(self, paint):
        H, W = self.H * self.over, self.W * self.over
        y, x = np.mgrid[0:H, 0:W]
        im = paint((x + .5) / W * self.w, self.h - (y + .5) / H * self.h)
        self.bg = np.broadcast_to(np.asarray(im, float), (H, W, 3)).copy()
        return self

    def put(self, f, x=0, y=0, z=0):
        """A figure (its lowest point at height y) or a thing, at picture place x, y and depth z (larger is farther)."""
        if isinstance(f, Figure):
            v = (f.v - [0, 0, f.foot]) * f.h
            self.things.append((v + [x, z, y], f.f, f.c, f.n))
        else:
            v, t, c, n = f
            self.things.append((np.asarray(v, float) + [x, z, y], t, np.broadcast_to(c, (len(v), 3)), n))
        return self

    def render(self, ground=None, tone=1., flat=.0, line=.55, cast=True):
        """ground: colour of the paint under the figures' shadows; returns uint8 pixels."""
        H, W = self.H * self.over, self.W * self.over
        im = self.bg.copy()
        if self.things:
            m = Mesh()
            for t in self.things:
                m.add(*t)
            v, f, c, n = m.get()
            sc = rtcs.EmbreeScene()
            TriangleMesh(sc, v[f].astype(F))
            y, x = np.mgrid[0:H, 0:W]
            o = np.stack([(x + .5) / W * self.w, np.full((H, W), -5.), self.h - (y + .5) / H * self.h], -1).reshape(-1, 3).astype(F)
            r = sc.run(o, np.broadcast_to(np.array([0, 1, 0], F), o.shape).copy(), query='INTERSECT', output=1)
            p, u, w = r['primID'].reshape(-1), r['u'].reshape(-1), r['v'].reshape(-1)
            hit = p >= 0
            i = np.flatnonzero(hit)
            t = f[p[i]]
            b = np.stack([1 - u[i] - w[i], u[i], w[i]], 1)[..., None]
            N = (n[t] * b).sum(1)
            N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
            N = np.where((N[:, 1] > .15)[:, None], -N, N)
            C = (c[t] * b).sum(1)
            P = o[i] + np.array([0, 1, 0]) * r['tfar'].reshape(-1)[i][:, None]
            dif = N @ SUN
            q = (P + N * .004).astype(F)
            sh = np.ones(len(i))
            if cast:
                hs = sc.run(q, np.broadcast_to(SUN.astype(F), q.shape).copy(), dists=np.full(len(q), .5, F), query='OCCLUDED')
                sh = np.where(hs >= 0, 0., 1.)
            ao = np.zeros(len(i))
            for d in K.ico(18):
                d = d if d[1] < .3 else -d
                k = sc.run(q, np.broadcast_to(d.astype(F), q.shape).copy(), dists=np.full(len(q), .10, F), query='OCCLUDED') < 0
                ao += np.where(N @ d > 0, k, .6) / 18
            img = lambda a, z=0.: _lay(a, i, H, W, z)
            soft = ndimage.gaussian_filter(img(np.clip(dif, 0, 1) * (.25 + .75 * sh) + .22 * ao), .8 * self.over).reshape(-1)[i]
            j = noise(np.stack([P[:, 0], P[:, 2]], 1), 55, 3) * .035 + noise(np.stack([P[:, 0] * .5 + P[:, 2], P[:, 2] * .3], 1), 160, 5) * .025
            l = np.clip(soft * tone + j, 0, 1.2)
            step = lambda a, e, s: np.clip((s - a) / (e - a), 0, 1)
            # five flat tones, laid side by side with narrow joins
            dark, mid = C * [.40, .34, .36] + [14, 8, 16], C * [.68, .62, .60]
            light = np.minimum(C * 1.10 + 8, 255)
            high = C * .60 + np.array([255, 246, 222]) * .40
            q = dark + (mid - dark) * step(.10, .20, l)[:, None]
            q = q + (C - q) * step(.30, .40, l)[:, None]
            q = q + (light - q) * step(.55, .66, l)[:, None]
            q = q + (high - q) * step(.88, .97, l)[:, None] * .8
            q *= (.62 + .38 * np.clip(ao * 1.25, 0, 1))[:, None]
            rim = np.clip(1 + N[:, 1], 0, 1)  # near the outline
            side = np.clip(-(N[:, 0] * SUN[0] + N[:, 2] * SUN[2]) * 1.2 + .25, 0, 1)
            q = q * (1 - line * (step(.62, .95, rim) * side)[:, None]) + np.array([48, 22, 16]) * line * (step(.62, .95, rim) * side)[:, None]
            depth = img(r['tfar'].reshape(-1)[i], 9.)
            e = np.abs(ndimage.gaussian_filter(depth, .7) - ndimage.gaussian_filter(depth, 2.2))
            e = np.clip((e - .004) / .03, 0, 1).reshape(-1)[i][:, None]
            q = q * (1 - .45 * e) + np.array([44, 22, 18]) * .45 * e
            mask = img(np.ones(len(i)))
            out = _lay(q, i, H, W, 0.)
            if ground is not None:  # a loose shadow on what lies behind
                s = ndimage.shift(ndimage.gaussian_filter(mask, 3 * self.over), (4 * self.over, 7 * self.over))[..., None] * .42
                im = im * (1 - s) + np.array(ground, float) * s
            a = ndimage.gaussian_filter(mask, .5)[..., None]
            out = np.where(mask[..., None] > 0, out, ndimage.grey_dilation(out, (3, 3, 1)))
            im = im * (1 - a) + out * a
        return finish(im, self.over)


def _lay(a, i, H, W, z):
    out = np.full((H * W,) + a.shape[1:], z, float)
    out[i] = a
    return out.reshape(H, W, *a.shape[1:])


def oil(im, r=3):
    """Kuwahara's filter: every spot takes the calmest of the four squares round it, which leaves patches like brush marks."""
    im = im.astype(float)
    g = im @ [.3, .5, .2]
    n = r + 1
    m = [ndimage.uniform_filter(im[..., k], n) for k in range(3)]
    mg, m2 = ndimage.uniform_filter(g, n), ndimage.uniform_filter(g * g, n)
    var = m2 - mg * mg
    best, out = np.full(g.shape, 1e18), im.copy()
    h = r // 2 + r % 2
    for a, b in ((-h, -h), (-h, h), (h, -h), (h, h)):
        s = np.roll(var, (a, b), (0, 1))
        k = s < best
        best = np.where(k, s, best)
        for q in range(3):
            out[..., q] = np.where(k, np.roll(m[q], (a, b), (0, 1)), out[..., q])
    return out


def finish(im, over=2, r=3):
    """Paint on plaster: patches of the brush, a fine unevenness, then down to size."""
    im = oil(np.clip(im, 0, 255), r * over // 2 + 1)
    h, w = im.shape[:2]
    im = im * (1 + .030 * grain(h, w, .11 / over, 3) + .025 * grain(h, w, .9 / over, 5))[..., None]
    if over > 1:
        im = im[:h // over * over, :w // over * over].reshape(h // over, over, w // over, over, 3).mean((1, 3))
    return np.clip(im, 0, 255).astype(np.uint8)


def seed(name):
    return np.random.default_rng(zlib.crc32(name.encode()))


_ = onto
