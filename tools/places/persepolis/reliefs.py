#!/usr/bin/env python3
"""Draw the carved reliefs and painted bands of the Persepolis model.

    python3 -m pip install numpy pillow scipy scikit-image fast-simplification embreex
    python3.13 tools/places/persepolis/relief_people.py   # once: the people, as 3D figures (Blender)
    python3.13 tools/places/persepolis/relief_court.py    # once: the king and his court (Blender)
    python3 tools/places/persepolis/reliefs.py            # writes reliefs.json, relief-colour.webp, relief-form.webp

People and animals are full 3D figures, seen from the side and pressed flat (press.py); ornaments are drawn from
outlines and rules. All follow the arrangement that Schmidt, Persepolis I (1953), describes and measures: who stands
where, what they wear, what they bring. They are made in the manner of the carvings and are not copies of them. relief-form.webp holds, one below the other, the slope across, the slope up and the
height of the carving; relief-colour.webp holds the paint, with the shadow that settles in the carving in its
fourth channel.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from skimage.measure import marching_cubes

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..')]
from press import point_normals, press, side  # noqa: E402
from relief_beasts import GROUPS  # noqa: E402
from relief_furniture import FLOOR, SHAPES as FURNITURE  # noqa: E402
from sculpt import Grid, Points  # noqa: E402
from sculptures import SHAPES, Shape  # noqa: E402

CAST = os.path.join(os.environ.get('PEOPLE_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people'), '..', 'relief-people')

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'places', 'persepolis')
W, SS, FINE = 4096, 2, 1.32
BLUE, RED, GOLD, WHITE, GREEN, OCHRE, BROWN, SKY = (70, 100, 134), (164, 56, 42), (216, 164, 62), (236, 228, 208), (76, 116, 82), (204, 148, 72), (124, 76, 48), (96, 160, 176)
BARE = (206, 198, 182)  # no paint was found on the ground of the door carvings of the Hundred Column Hall
MAN = 1.72  # height of the 3D figures


def curve(pts, closed=True, n=10):
    """Smooth line through points. A point written (x, y, 1) stays a corner."""
    P = [p[:2] for p in pts]
    C = [len(p) > 2 for p in pts]
    m = len(P)
    out = []
    for i in range(m if closed else m - 1):
        a, b, c, d = (np.array(P[j % m] if closed else P[min(max(j, 0), m - 1)], float) for j in (i - 1, i, i + 1, i + 2))
        t1 = (c - a) / 2 if not C[i] else (c - b) * .6
        t2 = (d - b) / 2 if not C[(i + 1) % m] else (c - b) * .6
        for t in np.linspace(0, 1, n, endpoint=False):
            h = (2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t, -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2)
            out.append(h[0] * b + h[1] * t1 + h[2] * c + h[3] * t2)
    if not closed:
        out.append(np.array(P[-1], float))
    return np.array(out)


class Panel:
    """A piece of carving w by h metres. x runs right from the left edge, y up from the foot."""
    worn = 0

    def __init__(self, w, h, px, ground=BLUE, lift=0.0):
        px = px * FINE
        self.w, self.h, self.k = w, h, px * SS
        self.n = (int(round(h * px)) * SS, int(round(w * px)) * SS)
        self.z = np.full(self.n, lift, np.float32)
        self.c = np.ones(self.n + (3,), np.float32) * np.array(ground, np.float32)
        self.ox = self.oy = 0.0
        self.s, self.f = 1.0, 1

    def at(self, x, y, s=1.0, flip=False):
        self.ox, self.oy, self.s, self.f = x, y, s, -1 if flip else 1
        return self

    def _px(self, p):
        p = np.asarray(p, float)
        return np.stack([(self.ox + self.f * self.s * p[:, 0]) * self.k, self.n[0] - (self.oy + self.s * p[:, 1]) * self.k], 1)

    def _mask(self, p, line=None):
        q = self._px(p)
        pad = 6 + (line or 0)
        x0, y0 = np.maximum(np.floor(q.min(0) - pad), 0).astype(int)
        x1, y1 = np.minimum(np.ceil(q.max(0) + pad), [self.n[1], self.n[0]]).astype(int)
        if x1 <= x0 or y1 <= y0:
            return None, None
        im = Image.new('L', (x1 - x0, y1 - y0))
        d = ImageDraw.Draw(im)
        t = [tuple(v) for v in q - [x0, y0]]
        d.line(t, 255, max(1, int(round(line))), 'curve') if line else d.polygon(t, 255)
        return (slice(y0, y1), slice(x0, x1)), np.asarray(im) > 127

    def part(self, pts, colour, up=.018, rim=.03, base=None, smooth=True, bulge=1.0):
        """A rounded, raised shape. up: height in metres; rim: how far in from the edge it keeps rising."""
        r, m = self._mask(curve(pts) if smooth else np.array(pts, float))
        if r is None:
            return self
        d = nd.distance_transform_edt(m) / (self.k * self.s)
        t = np.clip(d / rim, 0, 1)
        prof = np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)) ** bulge
        under = float(np.median(self.z[r][m])) if base is None and m.any() else (base or 0)
        z = under + up * self.s ** .5 * (.35 + .65 * prof)
        self.z[r] = np.where(m, z, self.z[r])
        if colour:
            self.c[r][m] = colour
        return self

    def oval(self, x, y, a, b, colour, up=.015, turn=0, rim=None, **k):
        t = np.linspace(0, 2 * np.pi, 40, endpoint=False)
        c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
        X, Y = a * np.cos(t), b * np.sin(t)
        return self.part(np.stack([x + X * c - Y * s, y + X * s + Y * c], 1), colour, up, rim or min(a, b), smooth=False, **k)

    def groove(self, pts, w=.004, deep=.004, colour=None, smooth=True, closed=False):
        p = curve(pts, closed) if smooth else np.array(pts, float)
        r, m = self._mask(p, max(1.4, w * self.k * self.s))
        if r is not None:
            soft = nd.gaussian_filter(m.astype(np.float32), .8)
            self.z[r] -= deep * self.s ** .5 * soft
            if colour:
                self.c[r][m] = colour
        return self

    def limb(self, pts, w, colour, up=.014, **k):
        """Tapered limb along points; w is one width or one per point."""
        p = np.array([q[:2] for q in pts], float)
        w = np.broadcast_to(np.array(w, float), (len(p),))
        q = curve(pts, False)
        ws = np.interp(np.linspace(0, len(p) - 1, len(q)), range(len(p)), w) / 2
        t = np.gradient(q, axis=0)
        n = np.stack([-t[:, 1], t[:, 0]], 1) / (np.hypot(*t.T)[:, None] + 1e-9)
        return self.part(np.vstack([q + n * ws[:, None], (q - n * ws[:, None])[::-1]]), colour, up, float(ws.max()), smooth=False, **k)

    def curls(self, pts, colour, s=.016, up=.012, smooth=True):
        """An area covered by rows of small curls."""
        r, m = self._mask(curve(pts) if smooth else np.array(pts, float))
        if r is None:
            return self
        under = float(np.median(self.z[r][m])) if m.any() else 0
        yy, xx = np.mgrid[r[0], r[1]].astype(np.float32) / self.k
        s = s * self.s
        q = yy / s
        u = xx / s + .5 * (np.floor(q) % 2)
        d = np.hypot(u % 1 - .5, q % 1 - .5)
        a = np.arctan2(q % 1 - .5, u % 1 - .5)
        z = under + up * self.s ** .5 * (.55 + .45 * np.clip(1 - (d / .55) ** 4, 0, 1) * (.75 + .25 * np.cos(d * 17 - a)))
        self.z[r] = np.where(m, z, self.z[r])
        self.c[r][m] = colour
        return self

    def done(self):
        """Height, paint and shadow at the final size."""
        z = nd.gaussian_filter(self.z, .7)
        sh = np.ones_like(z)
        for r, k in ((.006, .5), (.02, .6), (.05, .5)):
            g = nd.gaussian_filter(z, r * self.k)
            sh *= np.clip(1 - k * np.clip((g - z) / (r * .55 + .004), 0, 1), .15, 1)
        gy, gx = np.gradient(z, 1 / self.k)
        # paint is lighter on worn ridges, where the stone shows through, and deeper in the folds
        ridge = z - nd.gaussian_filter(z, .008 * self.k)
        rng = np.random.default_rng(7)
        patch = nd.gaussian_filter(rng.standard_normal(z.shape), .012 * self.k, mode='wrap') * .012 * self.k * 3.5
        bare = (np.clip(ridge / .003, 0, 1) * .34 + .10 * np.clip(patch, 0, 1))[..., None] * self.worn
        self.c = (self.c * (1 + .30 * np.clip(ridge / .004, -1, .5))[..., None]) * (1 - bare) + np.array(BARE) * bare
        f = lambda a: a.reshape(a.shape[0] // SS, SS, a.shape[1] // SS, SS, *a.shape[2:]).mean((1, 3))
        return f(z), f(self.c), f(sh), f(gx), f(-gy)


# ---------- full figures, pressed flat ----------
def solid(name):
    """Points, triangles, corner colours, point directions and the box (x0, z0, width, height) of a figure."""
    if name == 'enthroned':
        return enthroned()
    if name in FURNITURE:
        v, t, c = FURNITURE[name]()
        lo, hi = v.min(0) - .02, v.max(0) + .02
        return v, t, c, point_normals(v, t), (lo[0], lo[2], hi[0] - lo[0], hi[2] - lo[2])
    if name in GROUPS or name in SHAPES:
        fn, lo, hi, st = (GROUPS.get(name) or SHAPES[name])[:4]
        G, S = Grid(lo, hi, st * (1 if name in GROUPS else .75)), Shape(fn)
        v, t, _, _ = marching_cubes(np.broadcast_to(S.dist(G), G.shape).astype(np.float32), 0, spacing=(G.step,) * 3)
        v, n = v + G.lo, point_normals(v, t)
        n = n if ((v - v.mean(0)) * n).sum() > 0 else -n
        c = np.clip(S.paint(Points(v), None), 0, 255)
        return v, t, c[t], n, (lo[0], lo[2], hi[0] - lo[0], hi[2] - lo[2])
    q = np.load(os.path.join(CAST, name + '.npz'))
    v, t = q['v'], q['t']
    return v, t, q['c'].astype(float), q['n'].astype(float) if 'n' in q else point_normals(v, t), (-.75, -.01, 1.75, max(2.12, float(v[:, 2].max()) + .04))


def enthroned():
    """The seated king turned a little towards us, on his throne, which stands square."""
    v, t, c, n, _ = solid('king_sits')
    a = np.radians(-9)
    R = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    out = [(v @ R.T, t, c, n @ R.T)]
    for name in ('throne', 'footstool'):
        q, u, k = FURNITURE[name]()
        out.append((q, u, k, point_normals(q, u)))
    at = np.cumsum([0] + [len(o[0]) for o in out[:-1]])
    return np.vstack([o[0] for o in out]), np.vstack([o[1] + i for o, i in zip(out, at)]), np.concatenate([o[2] for o in out]), np.vstack([o[3] for o in out]), (-.45, FLOOR, 1.35, 1.62)


SOLID = {}


def stamp(P, name, x, y, s, flip=False, yaw=-25, deep=.03, edge=.009, soft=.55, reach=.06, under=.5):
    """Carve a figure into a panel: its zero point at (x, y) metres, s times its own size. under: how much of what
    is already there shows through."""
    v, t, c, n, (x0, z0, w, h) = SOLID[name] if name in SOLID else SOLID.setdefault(name, solid(name))
    k = P.k
    d, gx, gy, col, m = side(v, t, c, n, k * s, (x0, z0, w, h), yaw)
    z = nd.gaussian_filter(press(d * s, gx, gy, m, k, deep, soft, edge, reach), .8)
    if flip:
        z, col, m, x0 = z[:, ::-1], col[:, ::-1], m[:, ::-1], -(x0 + w)
    a, b = int(round((x + x0 * s) * k)), P.n[0] - int(round((y + (z0 + h) * s) * k))
    H1, W1 = m.shape
    r = slice(max(0, b), min(P.n[0], b + H1)), slice(max(0, a), min(P.n[1], a + W1))
    q = slice(r[0].start - b, r[0].stop - b), slice(r[1].start - a, r[1].stop - a)
    P.z[r] = np.where(m[q], np.maximum(P.z[r] * under, 0) + z[q], P.z[r])
    P.c[r] = np.where(m[q][..., None], col[q] * .97 + 6, P.c[r])
    return P


def shield(P):
    P.oval(.03, .56, .105, .185, OCHRE, .02, rim=.03).oval(.03, .56, .09, .168, RED, .003, rim=.02).oval(.03, .56, .026, .04, GOLD, .014)
    for y in (.63, .49):
        P.oval(.03, y, .016, .02, BLUE, -.012)


# ---------- animals and plants ----------
def beast(P, colour, kind):
    """Walking animal facing right, about 1 unit high at the back. kind: horse, bull, camel, ram"""
    dark = tuple(int(c * .55) for c in colour)
    for x, far in ((-.62, 1), (.42, 1), (-.45, 0), (.6, 0)):
        hind = x < 0
        c = tuple(int(v * .82) for v in colour) if far else colour
        k = [(x, .62), (x - .06, .4), (x - .1, .24), (x - .04, .05)] if hind else [(x - .06, .6), (x, .38), (x + .01, .22), (x + .02, .05)]
        P.limb(k, (.24, .13, .075, .06), c, .016)
        P.part([(k[3][0] - .04, .0, 1), (k[3][0] + .075, .0, 1), (k[3][0] + .035, .07), (k[3][0] - .03, .07)], dark, .014, .02)
    P.part([(-.72, .82), (-.55, .96), (-.15, .93), (.25, .96), (.55, .98), (.72, .8), (.6, .55), (.2, .46), (-.2, .47), (-.52, .52), (-.74, .62)], colour, .036, .16)
    for i in range(5):
        P.groove([(.02 + i * .07, .82), (.05 + i * .07, .7), (.02 + i * .07, .57)], .01, .006)
    P.limb([(-.7, .85), (-.82, .7), (-.8, .4), (-.76, .2)], (.05, .06, .07, .04), dark, .018)
    if kind == 'camel':
        for x in (-.28, .16):
            P.part([(x - .17, .9), (x - .05, 1.16), (x + .05, 1.18), (x + .16, .9)], colour, .03, .08)
        P.limb([(.62, .8), (.82, .68), (.95, .86), (.96, 1.14)], (.26, .2, .16, .13), colour, .028)
        P.limb([(.92, 1.2), (1.05, 1.17), (1.18, 1.1)], (.15, .13, .09), colour, .028).oval(1.0, 1.21, .02, .013, WHITE, .008)
        return
    if kind == 'bull':
        P.part([(.3, .93), (.42, 1.14), (.58, 1.12), (.64, .92)], colour, .03, .08)
    nk = [(.55, .8), (.74, .98), (.86, 1.16)] if kind != 'ram' else [(.55, .8), (.7, .92), (.8, 1.02)]
    P.limb(nk, (.42, .3, .2), colour, .034)
    x, y = nk[-1]
    P.limb([(x - .03, y + .04), (x + .1, y - .02), (x + .22, y - .14)], (.2, .16, .1), colour, .034)
    P.oval(x + .06, y + .05, .024, .017, WHITE, .008).oval(x + .062, y + .05, .01, .012, (30, 26, 28), .003).groove([(x + .2, y - .185), (x + .245, y - .14)], .008, .006)
    P.limb([(x - .06, y + .1), (x - .075, y + .2)], (.045, .015), colour, .02)
    if kind == 'horse':
        P.curls([(.42, .94), (.6, 1.12), (.78, 1.3), (.86, 1.28), (.74, 1.08), (.6, .92)], dark, .05, .02)
        P.groove([(x, y + .1), (x + .13, y - .06), (x + .1, y - .13)], .012, -.006, RED).groove([(-.05, .95), (.0, .7), (-.02, .48)], .03, -.006, RED)
    elif kind == 'bull':
        P.limb([(x + .0, y + .13), (x + .1, y + .2), (x + .08, y + .31)], (.055, .045, .012), GOLD, .02)
        P.curls([(.5, .95), (.7, 1.1), (.82, 1.24), (.9, 1.08), (.78, .86), (.64, .68), (.52, .75)], dark, .055, .018)
    else:
        P.limb([(x - .02, y + .1), (x - .13, y + .1), (x - .13, y - .02), (x - .04, y - .03)], (.06, .055, .045, .02), GOLD, .024)
        P.curls([(-.7, .8), (-.5, .93), (0, .9), (.5, .95), (.6, .75), (.4, .52), (-.1, .5), (-.5, .55)], colour, .075, .016)


def chariot(P):
    P.at(P.ox, P.oy, P.s)
    P.part([(-.42, .42, 1), (.12, .42, 1), (.14, .85, 1), (-.02, .9), (-.42, .82, 1)], RED, .02, .03)
    for i in range(4):
        P.groove([(-.4, .47 + i * .1), (.12, .5 + i * .1)], .012, .006, GOLD)
    P.limb([(.12, .5), (.6, .62), (1.1, .8)], .05, BROWN, .014)
    P.oval(-.12, .36, .36, .36, BROWN, .02, rim=.04).oval(-.12, .36, .29, .29, BLUE, -.02, rim=.02)
    for i in range(12):
        a = i * np.pi / 6
        P.limb([(-.12, .36), (-.12 + .3 * np.cos(a), .36 + .3 * np.sin(a))], .024, BROWN, .014)
    P.oval(-.12, .36, .06, .06, GOLD, .024)


def cypress(P, h=1.0, w=.17):
    P.limb([(0, 0), (0, .1 * h)], .03, BROWN, .014)
    P.part([(-.02, .05 * h), (-w * .8, .16 * h), (-w, .32 * h), (-w * .72, .6 * h), (-w * .3, .88 * h), (0, h), (w * .3, .88 * h), (w * .72, .6 * h), (w, .32 * h), (w * .8, .16 * h), (.02, .05 * h)], GREEN, .022, .06)
    for j in range(13):
        y = (.1 + j * .066) * h
        for i in range(-5, 6):
            x = (i + .5 * (j % 2)) * .032
            if abs(x) < np.interp(y / h, [.08, .32, .6, .88, 1], [.75, 1, .72, .3, 0]) * w * .9:
                P.part([(x - .013, y), (x, y + .055), (x + .013, y), (x, y - .008)], (60, 118, 84), .006, .01)


def palm(P, h=1.0):  # the stylised date palm between lions, a stack of drooping leaves
    P.limb([(0, 0), (0, h)], .06, BROWN, .016)
    n = int(h / .09)
    for j in range(n):
        y = .06 + j * (h - .06) / n
        for s in (-1, 1):
            P.part([(0, y, 1), (s * .05, y + .055), (s * .12, y + .05), (s * .155, y - .005, 1), (s * .1, y + .012), (s * .04, y + .0)], GREEN, .016, .015)


def rosette(P, x, y, r, petals=12, c=(WHITE, GOLD), back=None):
    if back:
        P.oval(x, y, r * 1.12, r * 1.12, back, .003)
    for i in range(petals):
        a = 2 * np.pi * i / petals
        u, v = np.cos(a), np.sin(a)
        P.oval(x + .64 * r * u, y + .64 * r * v, .36 * r, .175 * r, c[0], .009, np.degrees(a), base=.004)
    P.oval(x, y, .3 * r, .3 * r, c[1], .012).oval(x, y, .14 * r, .14 * r, c[0], .003)


def palmette(P, x, y, s, c=(RED, GOLD, GREEN)):
    for q in (-1, 1):
        P.limb([(x, y), (x + q * .3 * s, y + .05 * s), (x + q * .36 * s, y + .3 * s), (x + q * .2 * s, y + .28 * s)], (.09 * s, .08 * s, .07 * s, .05 * s), c[2], .01)
    for i in range(7):
        a = np.radians(90 + (i - 3) * 27)
        L = (.62 - .035 * abs(i - 3)) * s
        P.oval(x + np.cos(a) * L * .62, y + .28 * s + np.sin(a) * L * .55, L * .42, .075 * s, c[i % 2], .011, np.degrees(a))
    P.oval(x, y + .27 * s, .12 * s, .1 * s, c[1], .014)


def wingspan(P, x, y, w, h):
    """One wing to the right of (x, y): three rows of feathers, coloured as on the Hundred Column Hall fragment."""
    for row, (a, b, n, col) in enumerate(((.0, 1.0, 26, GREEN), (.0, .68, 18, RED), (.0, .4, 13, BLUE))):
        for i in range(n):
            t = (i + .5) / n
            X = x + w * (a + (b - a) * t)
            top, L = y + h * (.42 - .16 * t), h * (.92 - .3 * row) * (1 - .3 * t * (row == 0))
            lean = .35 * w * .1 * t
            P.part([(X - w * b / n * .5, top), (X + w * b / n * .5, top), (X + w * b / n * .5 + lean, top - L * .85), (X + lean, top - L), (X - w * b / n * .5 + lean, top - L * .85)], col, .009, w * b / n * .45, base=.004 + .005 * row)
            if row < 2:
                P.oval(X + lean, top - L * .84, w * b / n * .22, L * .06, SKY if row == 0 else BLUE, .002)
    P.limb([(x, y + h * .4), (x + w * .5, y + h * .42), (x + w * .99, y + h * .2)], (.13 * h, .11 * h, .06 * h), GOLD, .02)


def winged_disk(P, x, y, w, h, ring=True):
    for f in (False, True):
        ox, k = P.ox, P.f
        P.ox, P.f = P.ox + x, -1 if f else 1
        wingspan(P, .05 * h, y, w / 2, h)
        P.ox, P.f = ox, k
    for i in range(9):  # tail
        a = (i - 4) * .055 * h
        P.part([(x + a - .025 * h, y - .2 * h), (x + a + .025 * h, y - .2 * h), (x + a * 1.9 + .03 * h, y - .85 * h), (x + a * 1.9 - .03 * h, y - .85 * h)], (RED, GREEN)[i % 2], .01, .02 * h)
    P.oval(x, y + .12 * h, .3 * h, .3 * h, GOLD, .026, rim=.05 * h)
    if ring:
        P.oval(x, y + .12 * h, .215 * h, .215 * h, BLUE, -.014, rim=.03 * h).oval(x, y + .12 * h, .13 * h, .13 * h, GOLD, .014)


# Xerxes' text on the stairs of the Apadana (XPb), sign by sign. One sign to a syllable; ':' is the wedge between words.
# The words follow Livius and Schmidt; they are spelled out by the usual rules of the script, and the lines break where ours are full.
XPB = """b-g : v-z-r-k : a-u-r-m-z-d-a : h-y : i-m-a-m : b-u-mi-i-m : a-d-a : h-y : a-v-m : a-s-m-a-n-m : a-d-a : h-y : m-r-t-i-y-m : a-d-a :
h-y : š-i-y-a-t-i-m : a-d-a : m-r-t-i-y-h-y-a : h-y : x-š-y-a-r-š-a-m : x-š-a-y-θ-i-y-m : a-ku-u-n-u-š : a-i-v-m : p-ru-u-v-n-a-m :
x-š-a-y-θ-i-y-m : a-i-v-m : p-ru-u-v-n-a-m : f-r-m-a-t-a-r-m : a-d-m : x-š-y-a-r-š-a : x-š-a-y-θ-i-y : v-z-r-k : x-š-a-y-θ-i-y :
x-š-a-y-θ-i-y-a-n-a-m : x-š-a-y-θ-i-y : d-h-y-u-n-a-m : p-ru-u-v : z-n-a-n-a-m : x-š-a-y-θ-i-y : a-h-y-a-y-a : b-u-mi-i-y-a :
v-z-r-k-a-y-a : du-u-r-i-y : a-p-i-y : d-a-r-y-v-h-u-š : x-š-a-y-θ-i-y-h-y-a : p-u-ç : h-x-a-m-n-i-š-i-y : θ-a-t-i-y : x-š-y-a-r-š-a :
x-š-a-y-θ-i-y : v-z-r-k : t-y : m-n-a : k-r-t-m : i-d-a : u-t-a : t-y-m-i-y : a-p-t-r-m : k-r-t-m : a-v : vi-i-s-m : v-š-n-a :
a-u-r-m-z-d-a-h : a-ku-u-n-v-m : m-a-m : a-u-r-m-z-d-a : p-a-tu-u-v : h-d-a : b-g-i-b-i-š : u-t-a-m-i-y : x-š-ç-m : u-t-a : t-y-m-i-y : k-r-t-m"""
SIGNS = {k: chr(0x103A0 + i) for i, k in enumerate('a i u k ku g gu x c j ji t tu d di du θ p b f n nu m mi mu y v vi r ru l s z š ç h'.split())} | {':': chr(0x103D0)}


def inscription(rows=28, w=2.28, h=1.43, px=296):
    """The carved text as two panels, upper and lower half: wedges cut into the stone and filled with blue."""
    from PIL import ImageFont
    text = [SIGNS[q] for word in XPB.replace('\n', ' ').split(' : ') for q in [*word.split('-'), ':']][:-1]
    A, B = Panel(w, h, px, BARE), Panel(w, h, px, BARE)
    high, wide = A.n[0] * 2, A.n[1]
    side, step = int(.035 * A.k), high / (rows + .6)
    font = ImageFont.truetype(os.path.join(HERE, 'old-persian.ttf'), int(step * .92))  # Noto Sans Old Persian, SIL Open Font License 1.1
    size = [font.getlength(q) for q in text]
    room, total = wide - 2 * side, sum(size)
    im = Image.new('L', (wide, high))
    d = ImageDraw.Draw(im)
    i = 0
    for r in range(rows):  # equal lines, each stretched to the full width
        line, goal = [], total * (r + 1) / rows
        while i < len(text) and (sum(size[:i]) + size[i] / 2 <= goal or r == rows - 1):
            line.append(i)
            i += 1
        gap, x = (room - sum(size[j] for j in line)) / max(1, len(line) - 1), side
        for j in line:
            d.text((x, step * (r + .8)), text[j], 255, font, anchor='lm')
            x += size[j] + gap
    cut = np.asarray(im, np.float32) / 255
    for P, part in ((A, cut[:high // 2]), (B, cut[high // 2:])):
        P.z -= .006 * nd.gaussian_filter(part, 1.2)
        P.c += (np.array((38, 74, 140), np.float32) - P.c) * np.clip(part * 1.3, 0, 1)[..., None]
        for r in range(rows + 1):
            y = int(step * (r + .3)) - (high // 2 if P is B else 0)
            if 0 <= y < P.n[0] - 2:
                P.z[y:y + 2] -= .003
    print('XPb:', len(text), 'signs')
    return A, B


COATS = {'horse': (128, 78, 48), 'bull': (134, 122, 108), 'camel': (196, 150, 92), 'ram': (222, 212, 188), 'donkey': (142, 128, 112), 'lionbull': (206, 158, 88)}


def carved(P, name):
    """An animal of the great stairs, from its height picture (stairs/note.json: 16-bit grey, white stands 3 cm out). The paint is ours."""
    q = Image.fromarray(np.asarray(Image.open(os.path.join(HERE, 'stairs', name + '-height.png')), np.float32) / 65535 * .03)
    z = np.asarray(q.resize(P.n[::-1], Image.BICUBIC))
    P.z += np.maximum(z, 0)
    m = np.clip((nd.gaussian_filter(z, 1) - .0012) / .0012, 0, 1)[..., None]
    y = (P.n[0] - np.arange(P.n[0])[:, None]) / P.k
    c = np.ones(P.n + (3,), np.float32) * np.array(COATS[name], np.float32)
    c *= (.80 + .20 * np.clip(y / .45, 0, 1))[..., None] * np.clip(1 + (z - nd.gaussian_filter(z, .008 * P.k)) * 55, .6, 1.25)[..., None]  # darker towards the feet and in the folds
    c = np.where((y < .042)[..., None], np.array((58, 48, 42), np.float32), c)
    if name == 'bull':
        c = np.where((y > .845)[..., None], np.array((214, 190, 146), np.float32), c)  # the horns
    if name == 'lionbull':  # the lion is tawny, the bull it tears at slate grey
        X = np.arange(P.n[1])[None] / P.k * 1366 / 4.6
        Y = (2.5 - y) * 1366 / 4.6
        oval = lambda x0, y0, a, b: ((X - x0) / a) ** 2 + ((Y - y0) / b) ** 2 < 1
        lion = (X < 640) | (X < 815) & (Y < 502) | oval(899, 318, 113, 113) | (X < 960) & (Y > 150) & (Y < 320) | (X < 1000) & (Y > 429) & (Y < 505) | oval(1000, 472, 73, 41) | oval(1022, 304, 45, 40)
        c = np.where(lion[..., None], c, c * np.array((.56, .78, 1.36), np.float32))
    P.c += (np.minimum(c, 214) - P.c) * m
    return P


# ---------- the king and his court ----------
SMALL = .775  # how much smaller the attendants are than people; the king is 1.15


def eye(P, x, y, s, flip=False):
    """A long eye and a brow, drawn from the front in a face seen from the side, as all Persian sculptors did."""
    P.at(x, y, s, flip)
    P.part([(-.016, .0015, 1), (-.004, .0075), (.010, .0055), (.014, .0, 1), (.004, -.0055), (-.006, -.0045)], (240, 234, 220), .0016, .006)
    P.oval(.003, .001, .0052, .0058, (34, 26, 24), .0010, rim=.004)
    P.groove([(-.017, .0015), (-.004, .0085), (.010, .0066), (.015, .0)], .0022, -.0018, (40, 44, 60)).groove([(-.014, -.0005), (-.004, -.0056), (.006, -.0062), (.014, -.0005)], .0016, -.0014, (90, 60, 48))
    P.groove([(-.022, .0145), (-.006, .0215), (.012, .0190)], .0048, -.0022, (34, 46, 78))
    P.at(0, 0)


def king_on_throne(P, x, y=.03, s=1.15):
    stamp(P, 'enthroned', x, y - FLOOR * s, s, yaw=0, deep=.055, edge=.012, reach=.08, under=0)
    P.at(x, y - FLOOR * s, s)
    for i in range(7):  # the pleats that fan from the lap to the hem
        a, b = np.array((.285 + i * .017, .80)), np.array((.360 + i * .041, .497))
        c = (a + b) / 2 + (.012, .012)
        P.groove([a, c, b], .013, .0026, smooth=False).groove([a, c, b], .004, .0014, smooth=False)
    eye(P, x + .118 * s, y + (1.590 - FLOOR) * s, s)
    return P


def audience():
    """The king receives a report (Schmidt I, pp. 132-34, pls. 96-99). The canopy over it is a panel of its own."""
    P = Panel(3.4, 1.95, 400, BARE)
    for x in (.35, 2.95):
        stamp(P, 'pole', x, .02, .96, yaw=0, deep=.03, edge=.008, reach=.05, under=0)
    f = lambda who, x, flip=False, yaw=-18, s=SMALL: stamp(P, who, x, .03, s, flip, yaw, deep=.045, edge=.010, reach=.07, under=0)
    f('persian', .15)
    f('weapons', .50)
    f('whisk', 1.02, yaw=-10)
    king_on_throne(P, 1.50)
    for x in (2.47, 2.62):
        stamp(P, 'censer', x, .03, .98, yaw=0, deep=.035, edge=.008, reach=.05, under=0)
    f('pail', 3.18, True)
    f('bows', 2.86, True, -8)
    return P


def walking():
    """The king goes out under his parasol, as in the doorways of the Council Hall and the palaces (Schmidt I, p. 116, pls. 75-76, 138-41, 178-80)."""
    P = Panel(1.78, 2.2, 370, BARE)
    stamp(P, 'whisk', .30, .03, .80, yaw=-10, deep=.045, edge=.010, reach=.07, under=0)
    stamp(P, 'parasol', .70, .03, .80, yaw=-14, deep=.045, edge=.010, reach=.07, under=0)
    return stamp(P, 'king_walks', 1.22, .03, .95, yaw=-12, deep=.055, edge=.012, reach=.08, under=0)


def baldachin():
    """The cloth canopy over the throne: bands of rosettes, a file of bulls and a file of lions that meet at winged disks, and a net
    with tassels (Schmidt I, pp. 133-34 and 167, pls. 98, 105)."""
    P = Panel(2.7, .95, 340, (112, 30, 44))
    for y in (.215, .535, .885):
        P.at(0, 0).part([(0, y - .055, 1), (2.7, y - .055, 1), (2.7, y + .055, 1), (0, y + .055, 1)], (46, 66, 116), .006, .006, smooth=False)
        for i in range(27):
            rosette(P, .05 + i * .1, y, .043, 12, (GOLD, WHITE))
    for y, who, k, z in ((.600, 'bull', .112, .0), (.279, 'lion', .142, .0)):
        P.at(0, 0)
        winged_disk(P, 1.35, y + .128, .50, .165)
        for i in range(3):
            for flip in (False, True):
                x = .19 + i * .35
                stamp(P, who, 2.7 - x if flip else x, y + z, k, flip, yaw=0, deep=.022, edge=.006, reach=.03)
    P.at(0, 0)
    for i in range(-2, 28):
        for d in (.1, -.1):
            P.groove([(i * .1, .155), (i * .1 + d, .075)], .008, -.005, GOLD, smooth=False)
    for i in range(27):
        x, c = i * .1 + .05, GOLD if i % 2 else (60, 90, 150)
        P.limb([(x, .085), (x, .060)], (.012, .020), GOLD, .012).limb([(x, .058), (x, .0)], (.022, .040), c, .012)
        for q in (-.008, 0, .008):
            P.groove([(x + q * .6, .05), (x + q * 1.5, .0)], .003, .003)
    return P


# ---------- the sheet ----------
def make():
    T = {}

    def fig(name, who=None, w=.37, x=.145, s=.87 / MAN, px=480, ground=BLUE, **k):
        T[name] = stamp(Panel(w, 1.06, px, ground), who or name, x, .012, s, **k)

    for n in ('persian', 'mede', 'susian', 'lord2'):
        fig(n, w=.33, x=.155)
        if n != 'lord2':
            fig(n + '_bare', n, w=.33, x=.155, px=420, ground=BARE)  # in the doorways of the Hundred Column Hall
    P = T['shield_bare'] = stamp(Panel(.33, 1.06, 420, BARE), 'persian', .155, .012, .87 / MAN)  # a guard behind his shield
    shield(P.at(.155, .012, .87))
    for n in ('lord', 'usher2', 'bowls', 'vase', 'cloth', 'rings', 'saka'):
        fig(n)
    fig('baskets', w=.52, x=.29, px=380)
    T['donkey'] = carved(Panel(.92, 1.06, 380), 'donkey')
    fig('usher', w=.44, x=.225)
    for n, w in (('horse', 1.2), ('bull', 1.18), ('camel', 1.34), ('ram', .8)):
        T[n] = carved(Panel(w, 1.06, 480), n)
    P = T['cypress'] = Panel(.32, 1.06, 400).at(.16, .012, 1)
    cypress(P)
    P = T['chariot'] = Panel(1.1, 1.06, 400).at(.52, .012, .86)
    chariot(P)
    for n, who in (('tall_persian', 'persian'), ('tall_mede', 'mede'), ('tall_shield', 'susian')):  # the tall guards beside the inscription, 2 m
        P = T[n] = stamp(Panel(.69, 2.14, 330), who, .33, .02, 1.0, deep=.045, edge=.014)
        if n == 'tall_shield':
            shield(P.at(.33, .02, 1.72))
    T['lionbull'] = carved(Panel(4.6, 2.5, 300), 'lionbull')
    P = Panel(.36, 2.5, 200, BLUE).at(.18, .0)
    palm(P, 2.45)
    T['palm'] = P
    P = Panel(6.2, .95, 260, BLUE)
    P.at(0, 0)
    winged_disk(P, 3.1, .42, 2.9, .84)
    for f in (False, True):
        stamp(P, 'sphinx', 4.92 if f else 1.28, .02, .76, f, yaw=0, deep=.045, edge=.012, reach=.08)
        P.at(0, 0)
        for i in range(4):
            x = .2 + i * .2
            for y in (.05, .33, .61):
                palmette(P, 6.2 - x if f else x, y, .3)
    T['disk'] = P
    T['field'] = Panel(.6, .6, 200, BLUE)
    P = Panel(1.44, .18, 200, (72, 104, 150), .006)
    for i in range(8):
        rosette(P, .09 + i * .18, .09, .074)
    T['rosettes'] = P
    T['xpb_top'], T['xpb_foot'] = inscription()
    T['audience'], T['walking'], T['baldachin'] = audience(), walking(), baldachin()
    P = stamp(Panel(2.4, 2.3, 300, BARE), 'griffin', .13, .02, .95, yaw=0, deep=.055, edge=.018, reach=.10)
    T['hero'] = stamp(P, 'hero', .50, .02, .96, deep=.045, edge=.014)
    P = Panel(2.7, 1.3, 280, BARE)
    for i in range(5):
        stamp(P, 'atlas', .29 + i * .53, .0, 1.12 / 1.83, i % 2 == 1, yaw=-62, deep=.034)
    P.at(0, 0).part([(0, 1.14, 1), (2.7, 1.14, 1), (2.7, 1.28, 1), (0, 1.28, 1)], GOLD, .03, .02, smooth=False)
    T['bearers'] = P

    for P in T.values():  # carved stone; what follows is brick, cloth, wood and bronze
        P.worn = 1
    T['baldachin'].worn = .25  # it also hangs over the throne in the hall, as cloth
    # flat colour: glazed brick, painted plaster and textiles
    P = Panel(1.6, .8, 200, (72, 150, 158))
    P.at(0, 0)
    for i in range(8):
        x = .1 + i * .2
        for y, u, c in ((.02, .13, (GOLD, GREEN)), (.67, .11, (GREEN, GOLD))):
            P.part([(x - .1, y, 1), (x + .1, y, 1), (x, y + u, 1)], c[i % 2], .004, .01, smooth=False)
        P.oval(x, .19, .045, .02, WHITE, .004)
    for i in range(4):
        rosette(P, .2 + i * .4, .42, .125, c=(WHITE, GOLD), back=(40, 74, 130))
        palmette(P, .4 * i, .29, .27, (WHITE, GOLD, GREEN))
        palmette(P, .4 * i + 1.6 * (i == 0), .29, .27, (WHITE, GOLD, GREEN))
    T['glaze'] = P
    P = Panel(1.2, 1.2, 200, RED)  # wooden columns of the Treasury: plastered, painted red, white and blue
    P.at(0, 0)
    for j in range(-6, 7):
        for d, c in ((0, WHITE), (.07, BLUE)):
            P.part([(-.1, j * .2 + d, 1), (1.3, j * .2 + d + .4666 * 3 / 1, 1), (1.3, j * .2 + d + 1.4 + .05, 1), (-.1, j * .2 + d + .05, 1)], c, .001, .01, smooth=False)
    T['spiral'] = P
    P = Panel(1.2, 1.2, 200, (98, 50, 34))  # ceiling panel between beams
    P.at(0, 0).part([(.06, .06, 1), (1.14, .06, 1), (1.14, 1.14, 1), (.06, 1.14, 1)], GOLD, .004, .01, smooth=False).part([(.09, .09, 1), (1.11, .09, 1), (1.11, 1.11, 1), (.09, 1.11, 1)], (38, 70, 126), .002, .01, smooth=False)
    rosette(P, .6, .6, .36, 16, (GOLD, WHITE), (150, 46, 38))
    for x in (.2, 1.0):
        for y in (.2, 1.0):
            rosette(P, x, y, .08, 8, (WHITE, GOLD))
    T['ceiling'] = P
    P = Panel(1.6, 1.6, 200, (126, 30, 34))  # woven hanging and carpet
    P.at(0, 0)
    for i in range(4):
        for j in range(4):
            rosette(P, .2 + i * .4, .2 + j * .4, .11, 8, (GOLD, WHITE), (46, 66, 116) if (i + j) % 2 else (150, 58, 40))
    for i in range(16):
        for y in (.0, 1.56):
            P.part([(i * .1, y, 1), (i * .1 + .1, y, 1), (i * .1 + .05, y + .04, 1)], GOLD, .003, .01, smooth=False)
    T['textile'] = P
    P = Panel(1.2, 1.2, 200, (96, 66, 34))  # bronze door sheets with twelve-petalled rosettes and gold-capped nails
    P.c[:] = (150, 104, 48)
    P.at(0, 0)
    for i in range(3):
        for j in range(3):
            rosette(P, .2 + i * .4, .2 + j * .4, .13, 12, ((190, 140, 66), (232, 190, 96)))
    for i in range(6):
        for j in range(6):
            if (i % 2 == 0) and (j % 2 == 0):
                P.oval(i * .2, j * .2, .022, .022, (240, 200, 110), .012)
    T['bronze'] = P
    return T


REPEAT = {'field', 'rosettes', 'glaze', 'spiral', 'ceiling', 'textile', 'bronze', 'baldachin'}


def pack(sizes, w, h):
    """Places for rectangles on a sheet of w by h: each goes where it leaves the least room beside it. None if they do not fit."""
    free, out = [(0, 0, w, h)], {}
    for n, (a, b) in sorted(sizes.items(), key=lambda q: (-max(q[1]), -min(q[1]))):
        fits = [(min(c - a, d - b), y, x) for x, y, c, d in free if a <= c and b <= d]
        if not fits:
            return None
        _, y, x = min(fits)
        out[n] = (x, y)
        rest = []
        for X, Y, C, D in free:
            if x >= X + C or x + a <= X or y >= Y + D or y + b <= Y:
                rest.append((X, Y, C, D))
                continue
            rest += [q for q in ((X, Y, x - X, D), (x + a, Y, X + C - x - a, D), (X, Y, C, y - Y), (X, y + b, C, Y + D - y - b)) if q[2] > 0 and q[3] > 0]
        rest = list(dict.fromkeys(rest))
        free = [p for p in rest if not any(q != p and q[0] <= p[0] and q[1] <= p[1] and q[0] + q[2] >= p[0] + p[2] and q[1] + q[3] >= p[1] + p[3] for q in rest)]
    return out


def main():
    from multiprocessing.pool import ThreadPool
    T = make()
    with ThreadPool(4) as pool:
        D = dict(zip(T, pool.map(lambda P: P.done(), T.values())))
    pad, info = 12, {}
    sizes = {n: (d[0].shape[1] + 2 * pad, d[0].shape[0] + 2 * pad) for n, d in D.items()}
    # no higher than 5120: a phone draws the half-size sheet, three high, on one canvas of at most 16.7 million points
    H, at = next(((h, q) for h in range(4096, 5121, 64) if (q := pack(sizes, W, h))), (0, None))
    if not at:
        raise SystemExit('the sheet is full')
    col, form = np.zeros((H, W, 4), np.uint8), np.full((3 * H, W), 128, np.uint8)
    for n, (x, y) in at.items():
        z, c, s, gx, gy = D[n]
        h, w = z.shape
        e = [(pad, pad), (pad, pad)]
        mode = 'wrap' if n in REPEAT else 'edge'
        r = (slice(y, y + h + 2 * pad), slice(x, x + w + 2 * pad))
        for i, a in enumerate((gx / 1.5 * 127.5 + 127.5, gy / 1.5 * 127.5 + 127.5, (z + .03) / .2 * 255)):
            form[slice(r[0].start + i * H, r[0].stop + i * H), r[1]] = np.pad(np.clip(a + .5, 0, 255), e, mode=mode)
        col[r] = np.pad(np.concatenate([c, nd.gaussian_filter(s, .9)[..., None] * 255], 2) + .5, e + [(0, 0)], mode=mode)
        info[n] = {'uv': [(x + pad) / W, (y + pad) / H, (x + pad + w) / W, (y + pad + h) / H], 'm': [T[n].w, T[n].h]}
    print('sheet', W, H, 'filled', round(sum(a * b for a, b in sizes.values()) / W / H, 3))
    Image.fromarray(col).save(os.path.join(OUT, 'relief-colour.webp'), quality=66, alpha_quality=35, method=6, exact=True)
    Image.fromarray(form).save(os.path.join(OUT, 'relief-form.webp'), quality=74, method=6)
    with open(os.path.join(OUT, 'reliefs.json'), 'w', encoding='utf-8') as fh:
        json.dump({'_doc': 'Written by tools/places/persepolis/reliefs.py. Do not edit.', 'size': [W, H], 'slope': 1.5, 'low': -.03, 'span': .2, 'panels': {k: {'uv': [round(v, 6) for v in i['uv']], 'm': i['m']} for k, i in sorted(info.items())}}, fh, indent=1)
        fh.write('\n')


if __name__ == '__main__':
    main()
