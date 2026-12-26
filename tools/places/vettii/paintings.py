#!/usr/bin/env python3
"""Paint the walls of the House of the Vettii: writes reliefs.json, relief-colour.webp, relief-form.webp.

    python3 -m pip install numpy pillow scipy scikit-image embreex fast-simplification
    python3 tools/places/vettii/paintings.py [--only NAME ...]   # --only writes single pictures to $PAINT_OUT for looking at

Sizes, subjects, colours, and who stands where follow August Mau's report of 1896, wall by wall. The main rooms, the
colonnade and the house shrine carry photographs of the walls themselves, straightened by photos.py. The rest is painted here
anew from Mau's words: where he gives no colour or place, the choice is ours, and figures the ancient painter showed naked
wear a little more cloth.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[0] = os.path.join(HERE, '..')
sys.path.append(HERE)
import fresco as R  # noqa: E402
import sculpt as K  # noqa: E402
from fresco import Figure, block, cloth, mantle, pot, shape, tube, tunic  # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'vettii')
SIZE = 4096
CINNABAR, BLACK, YELLOW, WHITE, PURPLE, OCHRE = (178, 46, 26), (30, 26, 27), (222, 164, 58), (236, 226, 202), (112, 34, 34), (190, 128, 44)
CREAM, GOLD, GREEN, BLUE, LILAC, SEA = (240, 226, 186), (228, 178, 72), (92, 122, 74), (84, 124, 150), (150, 110, 140), (120, 168, 164)
PANELS = {}
SEEN = []
FINER = 1.15  # the sheet has room for a little more than the sizes written below


def panel(w, h, px=230):
    def deco(fn):
        PANELS[fn.__name__.replace('_', '-')] = (w, h, px, fn)
        return fn
    return deco


def Scene(w, h, px):
    return R.Scene(w, h, px * FINER)


# ---------- drawing by the metre ----------
class Wall:
    """A flat painted field, w x h metres; y counts from the bottom."""
    def __init__(self, w, h, px, ground, over=2):
        px *= FINER
        self.w, self.h, self.k, self.over = w, h, px * over, over
        self.im = Image.new('RGB', (round(w * px) * over, round(h * px) * over), ground)
        self.d = ImageDraw.Draw(self.im)

    def P(self, pts):
        return [(x * self.k, (self.h - y) * self.k) for x, y in pts]

    def rect(self, x0, y0, x1, y1, c):
        (a, b), (e, f) = self.P([(x0, y1), (x1, y0)])
        if e - a >= .5 and f - b >= .5:
            self.d.rectangle([a, b, max(a, e - 1), max(b, f - 1)], fill=c)
        return self

    def poly(self, pts, c):
        self.d.polygon(self.P(pts), fill=c)
        return self

    def line(self, pts, w, c):
        self.d.line(self.P(pts), fill=c, width=max(1, round(w * self.k)), joint='curve')
        return self

    def dot(self, x, y, r, c, ry=None):
        (a, b), = self.P([(x, y)])
        q = r * self.k
        s = (ry or r) * self.k
        self.d.ellipse([a - q, b - s, a + q, b + s], fill=c)
        return self

    def frame(self, x0, y0, x1, y1, w, c):
        return self.rect(x0, y0, x1, y0 + w, c).rect(x0, y1 - w, x1, y1, c).rect(x0, y0, x0 + w, y1, c).rect(x1 - w, y0, x1, y1, c)

    def leaf(self, x, y, a, L, w, c):
        t = np.linspace(0, 1, 7)
        up = np.sin(t * np.pi) * w
        p = [(x + np.cos(a) * L * s - np.sin(a) * u, y + np.sin(a) * L * s + np.cos(a) * u) for s, u in zip(t, up)]
        p += [(x + np.cos(a) * L * s + np.sin(a) * u, y + np.sin(a) * L * s - np.cos(a) * u) for s, u in zip(t[::-1], up[::-1])]
        return self.poly(p, c)

    def paste(self, im, x, y):
        """Pixels already painted (numpy, final scale), lower left corner at x, y."""
        q = Image.fromarray(im).resize((im.shape[1] * self.over, im.shape[0] * self.over), Image.BICUBIC)
        self.im.paste(q, (round(x * self.k), self.im.size[1] - round(y * self.k) - q.size[1]))
        return self

    def done(self, r=2):
        return R.finish(np.asarray(self.im).astype(float), self.over, r)

    # ---- ornament ----
    def swag(self, x0, x1, y, drop, r=.014, flowers=True, seed=1):
        q = np.random.default_rng(seed)
        for t in np.linspace(0, 1, max(8, int(abs(x1 - x0) / r * 1.5))):
            x, yy = x0 + (x1 - x0) * t, y - drop * 4 * t * (1 - t)
            for _ in range(3):
                self.leaf(x, yy, q.random() * 6.28, r * 1.7, r * .42, tuple(int(v * (.7 + .6 * q.random())) for v in (96, 118, 58)))
            if flowers and q.random() < .35:
                self.dot(x, yy, r * .45, [(206, 70, 52), (236, 206, 140), (240, 232, 214)][q.integers(3)])
        for x in (x0, x1):
            self.line([(x, y), (x + .02, y - .07)], .004, CREAM).line([(x, y), (x - .02, y - .08)], .004, CREAM)
        return self

    def scroll(self, x0, x1, y, h, c, leaf=None, n=None):
        """A running vine scroll."""
        n = n or max(1, round((x1 - x0) / (h * 1.25)))
        s = (x1 - x0) / n
        for i in range(n):
            cx, up = x0 + (i + .5) * s, 1 if i % 2 else -1
            t = np.linspace(0, 4.6, 26)
            r = h * .40 * (1 - t / 6.2)
            self.line([(cx + np.cos(np.pi - q) * a * 1.05, y + up * np.sin(q) * a - up * h * .06) for q, a in zip(t, r)], h * .055, c)
            self.dot(cx + h * .02, y - up * h * .05, h * .085, leaf or c)
            for a, L in ((.7, .30), (2.4, .30), (-.9, .22)):
                self.leaf(cx - s * .5 + h * .05, y, a * up, h * L, h * .055, leaf or c)
        return self

    def tongues(self, x0, x1, y0, y1, a, b):
        n = max(1, round((x1 - x0) / ((y1 - y0) * .8)))
        s = (x1 - x0) / n
        self.rect(x0, y0, x1, y1, a)
        for i in range(n):
            x = x0 + (i + .5) * s
            self.dot(x, (y0 + y1) / 2 + (y1 - y0) * .1, s * .33, b, (y1 - y0) * .42)
            self.dot(x, (y0 + y1) / 2 + (y1 - y0) * .12, s * .16, a, (y1 - y0) * .26)
        return self

    def key(self, x0, x1, y0, y1, c):  # a meander
        h = y1 - y0
        n = max(1, round((x1 - x0) / (h * 1.2)))
        s = (x1 - x0) / n
        for i in range(n):
            x, w = x0 + i * s, h * .12
            self.line([(x, y0 + w), (x, y1 - w), (x + s * .8, y1 - w), (x + s * .8, y0 + h * .35), (x + s * .4, y0 + h * .35), (x + s * .4, y0 + h * .62)], w, c)
            self.line([(x, y0 + w * .6), (x + s, y0 + w * .6)], w, c)
        return self

    def slim(self, x, y0, y1, r, c, shade, cap=GOLD):
        """A thin painted column with base, bands of leaves and capital."""
        self.rect(x - r, y0, x + r, y1, c).rect(x + r * .25, y0, x + r, y1, shade).rect(x - r * .7, y0, x - r * .35, y1, tuple(min(255, v + 26) for v in c))
        for k in (.0, .33):
            y = y0 + (y1 - y0) * k
            self.rect(x - r * 1.5, y, x + r * 1.5, y + r * .9, cap).leaf(x - r * .4, y + r * .9, 1.9, r * 3.2, r * .7, GREEN).leaf(x + r * .4, y + r * .9, 1.2, r * 3.2, r * .7, GREEN)
        self.poly([(x - r, y1 - r * 3), (x + r, y1 - r * 3), (x + r * 2.2, y1), (x - r * 2.2, y1)], cap).rect(x - r * 2.5, y1, x + r * 2.5, y1 + r * .8, cap)
        return self

    def candelabrum(self, x, y0, y1, c=GOLD, c2=GREEN, s=1.):
        n = max(3, int((y1 - y0) / .26))
        self.rect(x - .006 * s, y0, x + .006 * s, y1, c)
        self.poly([(x - .05 * s, y0), (x + .05 * s, y0), (x + .012 * s, y0 + .07 * s), (x - .012 * s, y0 + .07 * s)], c)
        for i in range(1, n):
            y = y0 + (y1 - y0) * i / n
            self.dot(x, y, .018 * s, c, .011 * s).leaf(x, y, .5, .055 * s, .010 * s, c2).leaf(x, y, np.pi - .5, .055 * s, .010 * s, c2)
            if i % 2:
                self.poly([(x - .034 * s, y + .03 * s), (x + .034 * s, y + .03 * s), (x + .012 * s, y + .01 * s), (x - .012 * s, y + .01 * s)], c)
        return self

    def seen(self, name, crop, x0, x1, y0, y1, ground=None, edge=.012):
        """A painted building from a photograph of another wall of this house. crop: left, top, right, bottom, in shares; ground: the colour its white is turned to."""
        im = Image.open(os.path.join(HERE, 'photos', name + '.webp')).convert('RGB')
        im = im.crop([round(c * (im.width, im.height)[i % 2]) for i, c in enumerate(crop)])
        (a, b), (e, f) = [tuple(round(v) for v in p) for p in self.P([(x0, y1), (x1, y0)])]
        a_ = np.asarray(im.resize((e - a, f - b), Image.LANCZOS)).astype(float)
        if ground:
            a_ = a_ * np.clip(np.array(ground, float) / np.percentile(a_.reshape(-1, 3), 90, axis=0), .8, 1.3)
        w, h, k = e - a, f - b, max(1, edge * self.k)
        u, v = np.arange(w), np.arange(h)
        soft = np.clip(np.minimum(np.minimum(u, w - 1 - u)[None], np.minimum(v, h - 1 - v)[:, None]) / k, 0, 1)
        SEEN.append([v / self.over for v in (a, b, e, f)] + [a_, soft])  # laid on after our own paint has been aged: this one is old already
        return self

    def vista(self, x0, x1, y0, y1, sky, wall, trim, seed=1, deep=3):
        """A light building seen in depth: storeys of thin columns, gables, open doors, garlands, vases."""
        q, w, h = np.random.default_rng(seed), x1 - x0, y1 - y0
        self.rect(x0, y0, x1, y1, sky)
        m, sh = (x0 + x1) / 2, lambda c, k: tuple(int(min(255, v * k)) for v in c)
        for d in range(deep, 0, -1):
            k = .30 + .20 * (deep - d) + .06
            a, b, top = m - w * k * .92, m + w * k * .92, y0 + h * (.62 + .10 * d) * (.9 if d % 2 else 1.0)
            r = max(.007, .016 * (1.25 - .2 * d)) * min(1.2, w / .55)
            c = sh(wall, 1 - .10 * d)
            fl = y0 + h * .05 * d
            self.poly([(a - .02, top), (b + .02, top), (b + .02, top + .035), (a - .02, top + .035)], sh(trim, .9)).rect(a - .03, top + .035, b + .03, top + .05, c)
            if d % 2:
                self.poly([(a - .04, top + .05), (b + .04, top + .05), (m, top + .05 + h * .10)], sh(trim, .8)).poly([(a + .02, top + .058), (b - .02, top + .058), (m, top + .035 + h * .10)], sh(c, 1.05))
                self.dot(m, top + .05 + h * .035, h * .018, GOLD)
            else:
                t = np.linspace(0, np.pi, 18)
                self.poly([(m + np.cos(v) * (b - a) * .38, top + .05 + np.sin(v) * h * .085) for v in t], sh(trim, .8))
            for x in (a, b):
                self.slim(x, fl, top, r, c, sh(c, .72))
            # side pieces run away to the middle
            for s, x in ((1, a), (-1, b)):
                xi = x + s * w * .13
                self.poly([(x, top), (xi, top - h * .05), (xi, top - h * .05 + .028), (x, top + .035)], sh(trim, .7))
                self.line([(xi, fl + h * .04), (xi, top - h * .05)], r * 1.1, sh(c, .78))
            self.swag(a + r, b - r, top - .01, h * .07, max(.007, r * .7), True, int(q.integers(99)))
        self.rect(m - w * .11, y0 + h * .04, m + w * .11, y0 + h * .46, sh(sky, .82)).frame(m - w * .11, y0 + h * .04, m + w * .11, y0 + h * .46, .008, trim)
        self.rect(x0, y0, x1, y0 + h * .045, sh(wall, .7)).rect(x0, y0 + h * .045, x1, y0 + h * .058, trim)
        return self

    def plant(self, x, y, h, seed, c=(104, 138, 78)):
        q = np.random.default_rng(seed)
        kind = seed % 3
        for i in range(9 if kind else 7):
            a = np.pi / 2 + (i / (8 if kind else 6) - .5) * (1.5 if kind else 1.9)
            L = h * (.65 + .4 * q.random())
            t = np.linspace(0, 1, 9)
            p = [(x + np.cos(a) * L * s * (1 + .25 * s), y + np.sin(a) * L * s - (.18 * L * s * s if kind == 0 else 0)) for s in t]
            g = tuple(int(v * (.65 + .6 * q.random())) for v in c)
            if kind == 1:
                self.line(p, .004, g)
                for s in range(2, 9):
                    self.leaf(*p[s], a + 1, h * .12, h * .022, g).leaf(*p[s], a - 1, h * .12, h * .022, g)
            else:
                w = h * .035
                self.poly([(u - w * np.sin(np.pi * min(1, s * 1.1 + .1)), v) for (u, v), s in zip(p, t)] + [(u + w * np.sin(np.pi * min(1, s * 1.1 + .1)), v) for (u, v), s in zip(p[::-1], t[::-1])], g)
        if kind == 2:
            for i in range(4):
                self.dot(x + (q.random() - .5) * h * .8, y + h * (.55 + .4 * q.random()), h * .035, [(214, 84, 60), (238, 210, 150)][i % 2])
        return self

    def bird(self, x, y, s, c, face=1):
        dk = tuple(int(v * .62) for v in c)
        self.dot(x, y, .055 * s, c, .036 * s).dot(x + face * .055 * s, y + .035 * s, .021 * s, c)
        self.poly([(x - face * .03 * s, y + .015 * s), (x - face * .15 * s, y - .02 * s), (x - face * .04 * s, y - .02 * s)], dk)
        self.poly([(x + face * .073 * s, y + .042 * s), (x + face * .097 * s, y + .032 * s), (x + face * .073 * s, y + .026 * s)], GOLD)
        self.poly([(x + face * .02 * s, y + .02 * s), (x - face * .07 * s, y + .003 * s), (x - .0 * s, y - .02 * s)], dk).dot(x + face * .06 * s, y + .04 * s, .004 * s, (20, 14, 10))
        self.line([(x, y - .03 * s), (x, y - .065 * s)], .005 * s, (170, 90, 50)).line([(x + face * .018 * s, y - .03 * s), (x + face * .02 * s, y - .065 * s)], .005 * s, (170, 90, 50))
        return self


# ---------- animals and things ----------
def bull(col, k=1., head=(.0, .0), run=0.):
    def d(G):
        b = K.chain(G, [(-.42, 0, .62, .17), (-.05, 0, .60, .20), (.30, 0, .66, .21)], k=.1)
        h = (.62 + head[0], 0, .86 + head[1])
        b = K.join(b, K.chain(G, [(.32, 0, .72, .17), (.50 + head[0] * .5, 0, .82 + head[1] * .6, .13), (*h, .095), (h[0] + .20, 0, h[2] - .14, .062)], k=.06), .08)
        for x, y, s in ((-.44, .09, -1), (-.40, -.09, 1), (.34, .10, 1), (.30, -.10, -1)):
            f = run * s
            b = K.join(b, K.chain(G, [(x, y, .54, .10), (x + f * .5 + (.05 if x < 0 else 0), y, .30, .052), (x + f, y, .05, .040)], k=.04), .05)
        for y in (-1, 1):
            b = K.join(b, K.chain(G, [(h[0] - .02, y * .06, h[2] + .07, .022), (h[0] + .02, y * .15, h[2] + .12, .018), (h[0] + .08, y * .15, h[2] + .22, .006)], k=.02), .012)
            b = K.join(b, K.chain(G, [(h[0] - .05, y * .07, h[2] + .03, .022), (h[0] - .10, y * .15, h[2] + .01, .014)], k=.02), .015)
        return K.join(b, K.chain(G, [(-.58, 0, .72, .025), (-.68, 0, .45, .016), (-.66, 0, .25, .030)], k=.02), .03)
    return lambda turned, s: shape(d, (-.85, -.35, -.02), (1.15, .35, 1.25), .016, np.array(col, float), turned=turned, s=s * k)


def goat(col, horns=.16):
    def d(G):
        b = K.chain(G, [(-.22, 0, .46, .095), (.16, 0, .49, .10)], k=.05)
        b = K.join(b, K.chain(G, [(.18, 0, .54, .075), (.32, 0, .76, .048), (.36, 0, .82, .048), (.48, 0, .77, .026)], k=.03), .04)
        for x, y, f in ((-.24, .05, -.12), (-.20, -.05, .08), (.17, .05, .16), (.14, -.05, -.02)):
            b = K.join(b, K.chain(G, [(x, y, .42, .05), (x + f * .6, y, .22, .022), (x + f, y, .02, .018)], k=.02), .03)
        for y in (-1, 1):
            b = K.join(b, K.chain(G, [(.34, y * .025, .86, .014), (.30, y * .04, .86 + horns * .6, .011), (.22, y * .05, .86 + horns, .004)], k=.01), .008)
            b = K.join(b, K.chain(G, [(.33, y * .04, .84, .012), (.27, y * .10, .82, .008)], k=.01), .008)
        return b
    return lambda turned, s: shape(d, (-.45, -.16, 0), (.56, .16, 1.15), .011, np.array(col, float), turned=turned, s=s)


def bird3(col, spread=True):
    def d(G):
        b = K.chain(G, [(-.10, 0, .0, .03), (.02, 0, .04, .075), (.13, 0, .13, .035), (.17, 0, .15, .012)], k=.04)
        for y in (-1, 1):
            if spread:
                b = K.join(b, K.bone(G, (.02, y * .05, .07), (-.10, y * .36, .28), .035, .012, 1.), .03)
                b = K.join(b, K.bone(G, (.0, y * .10, .06), (-.14, y * .34, .16), .035, .010, 1.), .03)
        return K.join(b, K.bone(G, (-.09, 0, 0), (-.25, 0, -.07), .035, .03), .03)
    return lambda turned, s: shape(d, (-.32, -.42, -.14), (.24, .42, .34), .010, np.array(col, float), turned=turned, s=s)


def rock(seed, w=.4, h=.3, col=(150, 128, 104)):
    q = np.random.default_rng(seed)
    E = [((q.random() - .5) * w, (q.random() - .5) * .2, q.random() * h * .5, w * (.22 + .2 * q.random()), .14, h * (.3 + .3 * q.random())) for _ in range(7)]

    def d(G):
        b = None
        for e in E:
            a = K.box(G, e[:3], e[3:], .02)
            b = a if b is None else K.join(b, a, .03)
        return b + .010 * np.sin(G.x * 60 + G.z * 40 + seed) + .012 * np.sin(G.z * 90 - G.x * 25)
    v, f, c, n = R.solid(d, (-w, -.4, -.02), (w, .4, h * 1.3), .012, np.array(col, float))
    return v, f, c * (1 + .12 * R.noise(v, 14, seed))[:, None], n


def snake(pts, r, col=(70, 98, 70)):
    Q = R.curve(pts)
    s = np.linspace(0, 1, 60)
    return tube(Q, r * (np.sin(np.clip(s * 1.05 + .06, 0, 1) * np.pi) ** .4 * .8 + .2), col)


def thyrsus(a, b, r=.008):
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    v = [tube([a, b], r, (150, 104, 56)), tube([b - d * .02, b + d * .02, b + d * .06, b + d * .09], [r, r * 3.4, r * 2.4, r * .3], (120, 104, 48))]
    return v


def sky(top, bottom, y0=.3, hills=None, seed=1):
    def f(x, y):
        t = np.clip((y - y0) / (y.max() - y0), 0, 1)[..., None]
        c = np.array(bottom, float) * (1 - t) + np.array(top, float) * t
        c = c * (1 + .05 * R.noise(np.stack([x, y], -1), 9, seed))[..., None]
        if hills:
            for k, (b, a, col) in enumerate(hills):
                e = b + a * (R.noise(x[..., None], 3.1, seed + k) + .5 * R.noise(x[..., None], 9., seed + k + 5) + .2 * R.noise(x[..., None], 31., seed + k))
                m = (y < e)[..., None]
                c = np.where(m, np.array(col, float) * (1 + .13 * R.noise(np.stack([x, y * 2.2], -1), 16, seed + k))[..., None] * (.82 + .18 * np.clip((e - y) / .15, 0, 1))[..., None], c)
        return c
    return f


def room(wall, floor, y0, col=None):
    def f(x, y):
        n = R.noise(np.stack([x, y], -1), 7, 2)
        c = np.where((y > y0)[..., None], np.array(wall, float) * (1 + .05 * n)[..., None], np.array(floor, float) * (1 + .07 * n)[..., None])
        for a, b, k in col or ():
            m = (x > a) & (x < b) & (y > y0 - .01)
            s = np.clip((x - a) / (b - a), 0, 1)
            c = np.where(m[..., None], np.array(k, float) * (.72 + .42 * np.sin(np.clip(s * 1.15 + .02, 0, 1) * np.pi))[..., None], c)
        return c
    return f


SIT = {'L': [(1, .18, -.05), (.10, .02, -1)], 'R': [(1, -.18, -.12), (-.12, -.02, -1)]}
STRIDE = {'L': [(.62, .1, -1), (-.05, 0, -1)], 'R': [(-.35, -.1, -1), (-.62, 0, -1)]}
LUNGE = {'L': [(1.0, .15, -.75), (-.1, 0, -1)], 'R': [(-.65, -.15, -1), (-.85, -.05, -.8)]}
KNEEL = {'L': [(1, .3, -.12), (.0, 0, -1)], 'R': [(.1, -.3, -1), (-1, 0, -.12)]}


def bordered(im, px, w, h, c1=PURPLE, c2=CREAM, b=.022):
    """The painted frame round a picture."""
    W = Wall(w, h, px, c1)
    W.paste(im, 0, 0)
    W.frame(0, 0, w, h, b, c1).frame(b * .85, b * .85, w - b * .85, h - b * .85, .005, c2)
    return W.done(1)


# ---------- the great pictures ----------
@panel(.48, .60, 640)
def cyparissus():
    s = Scene(.48, .60, 640).back(sky((156, 188, 196), (216, 206, 170), .2, [(.30, .05, (136, 134, 104)), (.12, .01, (150, 126, 90))], 17))
    for x, h in ((.41, .50), (.36, .42)):
        s.put(pot([(.004, .08), (.030, .13), (.034, .22), (.020, .22 + h * .4), (.001, h)], (x, .4, 0), (62, 82, 48)))
    y = Figure('youth', .44, -14, lean=(6, 6), head=(16, -10), arms={'L': [(.2, .5, -.7), (.6, -.4, .8)], 'R': [(.3, -.3, -1), (.6, .2, -.2)]}, legs=SIT, wear=[mantle((150, 70, 96), .8, over=None)], hair=(112, 66, 32), crown=(70, 104, 50))
    s.put(rock(41, .16, .17), .22, .05, .3).put(y, .22, .05, .1).put(goat((184, 122, 72), .20)(80, .20), .11, .04, .0)
    s.put(tube([(.07, .1, .05), (.09, .1, .44)], .004, (150, 104, 56)))
    return bordered(s.render((90, 72, 52)), 640, .48, .60, PURPLE, b=.014)


@panel(.66, .70, 640)
def pan_eros():
    s = Scene(.66, .70, 640).back(sky((160, 190, 194), (218, 206, 168), .25, [(.40, .05, (140, 136, 104)), (.15, .01, (154, 128, 90))], 19))
    p = Figure('man', .44, 62, lean=(34, 0), head=(20, 0), arms={'L': [(-.5, .3, -.5), (-.3, -.7, .1)], 'R': [(-.4, -.3, -.6), (-.3, .7, .1)]}, legs=LUNGE, wear=[cloth((112, 84, 56), [('upperleg01.L', 0, .03, .03), ('upperleg01.R', 0, -.03, .03), ('lowerleg01.L', 0, 0, .08)], .09)], beard=True, hair=(70, 42, 26), skin=(170, 104, 66), crown=(80, 106, 50))
    e = Figure('child', .32, -60, lean=(26, 0), head=(14, 0), arms={'L': [(-.6, .3, -.3), (-.6, .2, .3)], 'R': [(.8, -.2, .1), (.9, .1, .2)]}, legs=LUNGE, wear=[tunic((214, 200, 168), -.4, belt=1)], wings=(226, 208, 168), hair=(156, 100, 46))
    s.put(p, .22, .05, .1).put(e, .44, .05, .05)
    d = Figure('youth', .50, 12, arms={'R': [(.2, -.6, -.2), (.2, .1, 1)], 'L': [(.3, .5, -.6), (1, .1, .2)]}, legs=SIT, wear=[mantle((144, 78, 112), 1, over='L')], crown=(74, 110, 54), style='long')
    s.put(block(.40, .60, .6, .8, .08, .30, (188, 168, 134))).put(d, .52, .16, .55)
    a = Figure('woman', .48, -10, wear=[tunic((232, 222, 196), 1, belt=1), mantle((100, 138, 160), 1, over='R')], style='bun')
    s.put(a, .33, .20, .8)
    o = Figure('old', .46, 20, arms={'R': [(.6, -.4, .2), (.8, .0, .5)]}, wear=[mantle((198, 150, 70), 1, over='L')], beard=True, hair=(160, 150, 136))
    s.put(o, .12, .20, .8)
    return bordered(s.render((90, 72, 52)), 640, .66, .70, PURPLE, b=.014)


@panel(.43, .50, 640)
def hero_leander():
    s = Scene(.43, .50, 640).back(sky((60, 82, 104), (84, 116, 128), .1, [(.44, .01, (92, 122, 134)), (.40, .003, (62, 98, 112))], 29))
    s.put(block(.30, .40, .5, .7, .14, .42, (176, 140, 100))).put(block(.285, .415, .48, .7, .42, .44, (206, 170, 120))).put(block(.33, .37, .49, .5, .33, .39, (236, 190, 90)))
    h = Figure('woman', .10, -40, arms={'R': [(.8, -.2, .5), (.4, 0, 1)]}, wear=[tunic((232, 214, 180), 1)], style='bun')
    s.put(h, .345, .44, .45).put(tube([(.31, .45, .52), (.305, .45, .54)], .005, (250, 200, 90)))
    l = Figure('youth', .30, 78, root=(72, 0), head=(-55, 0), arms={'L': [(.3, .2, 1), (.1, 0, 1)], 'R': [(.8, -.3, -.4), (.4, 0, -1)]}, legs={'L': [(-.1, .1, -1), (-.3, 0, -1)], 'R': [(.2, -.1, -1), (-.1, 0, -1)]}, wear=[cloth((212, 196, 166), [('upperleg01.L', 0, 0, .02), ('upperleg01.R', 0, 0, .02)], .085)], skin=(214, 160, 120))
    s.put(l, .12, .16, .2)
    for x, y in ((.08, .30), (.20, .34), (.12, .40)):
        s.put(tube([(x, .3, y), (x + .03, .3, y + .018), (x + .065, .3, y + .012), (x + .09, .3, y - .012)], [.004, .013, .010, .003], (156, 178, 184)))
    m = Figure('old', .17, 40, arms={'L': [(.4, .2, -.5), (.6, 0, .6)]}, legs=SIT, wear=[mantle((150, 90, 60), 1, over='L')])
    s.put(rock(61, .14, .08), .09, -.01, .1).put(m, .08, .05, .0)
    im = s.render((40, 60, 72))
    W = Wall(.43, .50, 640, BLUE).paste(im, 0, 0)
    for i in range(14):
        y = .05 + i * .024
        x = (i * .137) % .3
        W.line([(x, y), (x + .02, y + .004), (x + .05, y), (x + .08, y + .003)], .0022, (150, 182, 186))
    W.frame(0, 0, .43, .50, .014, PURPLE).frame(.012, .012, .418, .488, .004, CREAM)
    return W.done(1)


# ---------- the Cupids of the great room ----------
def cupid(h=.185, turn=60, col=None, **k):
    d = dict(hair=(156, 100, 46), wings=(228, 214, 178), legs=STRIDE)
    d.update(k)
    return Figure('child', h, turn, wear=[tunic(col or (214, 200, 170), -.35, belt=1, sleeve=False)] if col is not False else [], **d)


def psyche(h=.20, turn=60, col=(222, 210, 184), over=(92, 136, 150), **k):
    d = dict(hair=(130, 80, 38), wings=(196, 150, 170), style='bun')
    d.update(k)
    return Figure('girl', h, turn, wear=[tunic(col, 1, belt=1), mantle(over, 1, over=None)], **d)


def strip(w, h=.26, px=560):
    def back(x, y):
        c = np.where((y < .035)[..., None], np.array([74, 56, 44.]), np.array([30, 26, 27.]))
        return c * (1 + .06 * R.noise(np.stack([x, y], -1), 20, 4))[..., None]
    return Scene(w, h, px).back(back)


REACH = {'R': [(.9, -.2, .0), (1, .1, .3)], 'L': [(.3, .2, -.9), (1, 0, .1)]}
HAMMER = {'R': [(.3, -.4, .9), (.5, .2, .8)], 'L': [(.8, .1, -.2), (.9, -.2, .2)]}
Y0 = .030


@panel(1.15, .26, 560)
def cupids_flowers():
    s = strip(1.15)
    rose = lambda x, y, r=.03, n=14, z=-.02: [s.put(R.ball(np.array([x + (i % 5 - 2) * r * .45, z, y + (i // 5) * r * .4]), .0085, 5) + ((206, 66, 60) if i % 3 else (236, 150, 140), None)) for i in range(n)]
    put = s.put
    s.put = lambda f, *a: put((f[0], f[1], f[2], R.normals(f[0], f[1])) if isinstance(f, tuple) and f[3] is None else f, *a)
    s.put(cupid(.20, -68, (170, 120, 70), arms={'L': [(-.5, .2, -.6), (-.6, 0, .1)], 'R': [(.6, -.2, .2), (.6, .1, .9)]}, legs=LUNGE, skin=(186, 116, 74)), .90, Y0)
    s.put(goat((206, 190, 164), .10)(-88, .17), 1.02, Y0, .05)
    for x in (.985, 1.045):
        s.put(pot([(.016, 0), (.026, .035)], (x, -.02, .105), (180, 130, 74)))
        rose(x, .145, .022, 10, -.02)
    s.put(cupid(.15, -72, LILAC, lean=(14, 0), skin=(186, 116, 74), legs=LUNGE), 1.115, Y0, .1)
    s.put(block(.52, .74, -.02, .08, .112, .124, (226, 220, 206))).put(block(.55, .57, 0, .05, Y0, .112, (200, 192, 176))).put(block(.69, .71, 0, .05, Y0, .112, (200, 192, 176)))
    for x in (.56, .62, .68):
        rose(x, .131, .022, 9, -.03)
    s.put(cupid(.20, -40, (120, 150, 132), arms=REACH, legs=None), .68, Y0, .14)
    s.put(cupid(.20, 55, (176, 60, 44), arms=REACH, lean=(-6, 0), legs=None), .50, Y0, .04)
    s.put(psyche(.18, 60, arms={'R': [(.7, -.1, -.5), (1, 0, -.3)], 'L': [(.7, .1, -.5), (1, 0, -.3)]}, lean=(22, 0)), .38, Y0, .06).put(pot([(.022, 0), (.030, .05)], (.43, .0, Y0), (180, 130, 74)))
    for x in (.12, .28):
        s.put(block(x - .008, x + .008, .1, .12, Y0, .225, (92, 122, 74)))
    s.put(block(.09, .31, .1, .12, .218, .230, (106, 138, 84)))
    for x in (.14, .17, .20, .23, .26):
        s.put(tube([(x, .08, .218), (x - .006, .08, .19), (x + .004, .08, .165)], .006, (206, 72, 64)))
    s.put(psyche(.18, -60, over=GREEN, legs=SIT, arms=REACH), .30, Y0, .0).put(cupid(.17, 60, legs=SIT, arms=REACH), .20, Y0, .02)
    s.put(psyche(.20, 62, (226, 218, 196), GREEN, arms=REACH), .06, Y0, .0)
    return s.render(None)


@panel(1.25, .26, 560)
def cupids_oil():
    s = strip(1.25)
    for x in (1.02, 1.16):
        s.put(block(x - .010, x + .010, .06, .12, Y0 + .02, .205, (138, 88, 50)))
    s.put(block(1.0, 1.18, .05, .13, .195, .212, (150, 98, 56))).put(block(.99, 1.19, .03, .14, Y0, Y0 + .022, (226, 220, 206)))
    for i, y in enumerate((.075, .105, .135, .165)):
        s.put(block(1.025, 1.155, .07, .11, y, y + .013, (176, 118, 66))).put(block(1.05 + .03 * (i % 2), 1.075 + .03 * (i % 2), .05, .08, y + .013, y + .028, (206, 156, 92)))
    s.put(cupid(.20, 68, (200, 120, 60), arms=HAMMER, legs=LUNGE), .97, Y0, -.02).put(cupid(.20, -68, (110, 146, 150), arms=HAMMER, legs=LUNGE), 1.21, Y0, -.02)
    s.put(pot([(.012, 0), (.040, .022), (.043, .024)], (.90, .02, Y0), (230, 226, 214)))
    s.put(tube([(.80, 0, Y0), (.81, 0, .07)], .004, (110, 110, 112))).put(tube([(.86, 0, Y0), (.85, 0, .07)], .004, (110, 110, 112))).put(pot([(.012, 0), (.040, .022), (.043, .024)], (.83, 0, .07), (230, 226, 214))).put(block(.815, .845, -.005, .01, Y0, .05, (230, 110, 40)))
    s.put(psyche(.18, 62, over=(206, 170, 80), legs=SIT, lean=(12, 0), arms=REACH), .76, Y0, .0)
    s.put(pot([(.026, 0), (.036, .085), (.038, .088)], (.63, .02, Y0), (230, 226, 214)))
    for x, t in ((.585, 55), (.675, -55)):
        s.put(cupid(.20, t, (190, 150, 90), arms={'R': [(.8, -.1, -.1), (.6, .2, -.6)], 'L': [(.8, .1, .1), (.6, -.2, -.5)]}, legs=None), x, Y0, .05)
    s.put(block(.42, .52, .0, .06, .075, .115, (150, 94, 52))).put(block(.425, .435, 0, .05, Y0, .075, (130, 80, 44))).put(block(.505, .515, 0, .05, Y0, .075, (130, 80, 44)))
    s.put(cupid(.20, 40, (150, 60, 50), arms=REACH, legs=None), .47, Y0, .12)
    s.put(block(.315, .385, .04, .10, .05, .205, (146, 92, 52))).put(block(.322, .378, .035, .04, .058, .198, (64, 38, 26)))
    s.put(tube([(.31, .03, .205), (.35, .03, .232), (.39, .03, .205)], .005, (170, 112, 62)))
    for y in (.095, .13, .165):
        s.put(block(.32, .38, .03, .045, y, y + .004, (170, 112, 62)))
        for x in (.332, .35, .368):
            s.put(pot([(.006, 0), (.007, .012), (.003, .017), (.004, .022)], (x, .032, y + .004), (196, 210, 200)))
    s.put(cupid(.20, -62, (96, 132, 156), arms=REACH, legs=None), .25, Y0, .0).put(pot([(.008, 0), (.017, .02), (.007, .035), (.009, .04)], (.225, -.03, .10), (186, 96, 60)))
    s.put(psyche(.195, 58, (232, 224, 204), (72, 122, 146), legs=SIT, arms={'R': [(.7, 0, -.6), (.9, 0, .5)], 'L': [(.2, .2, -1), (.9, .1, 0)]}), .13, Y0, .0).put(block(.09, .155, .0, .05, Y0 + .055, Y0 + .07, (180, 56, 44)))
    s.put(psyche(.195, 60, GREEN, (214, 172, 76), wings=(120, 92, 82)), .045, Y0, .08)
    return s.render(None)


@panel(1.73, .26, 520)
def cupids_race():
    s = strip(1.73, px=520)
    for x in (.05, .10, .15, 1.58, 1.62, 1.66):
        s.put(tube([(x, .2, Y0), (x + .006, .2, .10)], .005, (104, 74, 46)))
        for i in range(5):
            s.put(R.ball(np.array([x + .006 + (i % 3 - 1) * .018, .2, .13 + (i // 2) * .022]), .021, 7) + (np.array((84, 104, 62.)) * (.8 + .1 * i), R.normals(*R.ball(np.zeros(3), .021, 7))))
    wheel = lambda x, y, r=.030: s.put(shape(lambda G: np.minimum(np.sqrt((np.sqrt(G.x ** 2 + G.z ** 2) - r) ** 2 + G.y ** 2) - .004, np.minimum(K.bone(G, (-r, 0, 0), (r, 0, 0), .002, .002), K.bone(G, (0, 0, -r), (0, 0, r), .002, .002))), (-r - .01, -.008, -r - .01), (r + .01, .008, r + .01), .0025, np.array(GOLD, float), turned=90), x, y, -.02)

    def team(x, col, lean, over=0., stop=False, wreck=False):
        for z in (.0, .05):
            s.put(goat((206, 150, 92), .16)(90, .165), x + .155 + z * .3, Y0 + (0 if wreck else .0), z)
        if not wreck:
            wheel(x, Y0 + .032)
            s.put(tube([(x - .01, 0, .085), (x + .035, 0, .09), (x + .045, 0, .13)], .007, (170, 60, 44))).put(tube([(x, 0, .07), (x + .14, 0, .10)], .003, (150, 100, 56)))
            s.put(cupid(.165, 80, col, lean=(lean, 0), head=(0, over), arms={'R': [(.7, -.3, .2 if stop else .8), (.6, 0, .7)], 'L': [(.8, .1, -.3), (1, 0, -.1)]}, legs=None), x + .005, Y0 + .055, .02)
        else:
            wheel(x - .08, Y0 + .031)
            s.put(cupid(.165, 70, col, root=(-46, 0), arms={'R': [(-.6, -.2, -.9), (-.3, 0, -1)], 'L': [(.5, .2, .9), (.3, 0, 1)]}, legs={'L': [(1, .2, .2), (.7, 0, -.7)], 'R': [(1, -.2, .0), (.8, 0, -.5)]}), x, Y0, .0)
    team(.24, (72, 116, 150), 22)
    team(.60, (232, 226, 210), -12, 70)
    team(.96, (178, 48, 36), 0, wreck=True)
    team(1.28, (84, 128, 74), 0, -70, True)
    s.put(tube([(1.27, .05, .15), (1.21, .05, .245)], .004, (110, 134, 66)))
    s.put(cupid(.19, -30, (214, 200, 170), arms={'R': [(.4, -.3, .9), (.2, 0, 1)]}, legs=None), 1.70, Y0, .0).put(cupid(.18, 70, (232, 226, 210), arms=REACH, legs=None), .02, Y0, .02)
    return s.render(None)


@panel(1.24, .26, 560)
def cupids_cloth():
    s = strip(1.24)
    for x, c in ((.09, (216, 160, 90)), (.24, (120, 150, 160))):
        s.put(pot([(.030, 0), (.042, .05), (.044, .053)], (x, .0, Y0), (180, 120, 76))).put(block(x - .055, x - .049, .02, .04, Y0, .14, (130, 84, 48))).put(block(x + .049, x + .055, .02, .04, Y0, .14, (130, 84, 48))).put(cupid(.175, 20, c, arms={'L': [(.2, .8, -.4), (.1, .3, -1)], 'R': [(.2, -.8, -.4), (.1, -.3, -1)]}, legs={'L': [(.4, .1, -1), (-.4, 0, -1)], 'R': [(.0, -.1, -1), (-.1, 0, -1)]}), x, Y0 + .02, .01)
    s.put(tube([(.36, .08, .215), (.58, .08, .215)], .004, (150, 100, 56)))
    w, f, c, n = shape(lambda G: K.box(G, (0, 0, 0), (.075, .006, .055), .004) + .003 * np.sin(G.x * 160), (-.09, -.015, -.065), (.09, .015, .065), .004, np.array((208, 80, 60.)), turned=90)
    s.put((w, f, c, n), .47, .160, .08).put(cupid(.19, 40, (230, 222, 200), arms={'R': [(.7, -.2, .6), (.8, .1, .4)], 'L': [(.4, .3, -.8), (.8, 0, .4)]}, legs=None), .41, Y0)
    s.put(psyche(.195, 50, legs=SIT, arms=REACH, over=(206, 170, 76)), .62, Y0).put(psyche(.18, -58, over=(150, 80, 110), arms=REACH), .73, Y0, .05)
    w2 = shape(lambda G: K.box(G, (0, 0, 0), (.055, .005, .05), .004) + .004 * np.sin(G.z * 120 + G.x * 40), (-.07, -.015, -.06), (.07, .015, .06), .004, np.array((236, 230, 214.)), turned=90)
    s.put(w2, .675, .125, -.03)
    s.put(cupid(.20, 62, (110, 144, 124), arms={'R': [(.7, -.1, .7), (.6, 0, .8)], 'L': [(.7, .1, .7), (.6, 0, .8)]}, legs=None), .87, Y0).put(shape(lambda G: K.box(G, (0, 0, 0), (.05, .005, .06), .004) + .004 * np.sin(G.x * 130), (-.07, -.015, -.07), (.07, .015, .07), .004, np.array((222, 190, 110.)), turned=90), .955, .145, -.02).put(cupid(.20, -62, (184, 66, 48), arms={'R': [(.7, -.1, .7), (.6, 0, .8)], 'L': [(.7, .1, .7), (.6, 0, .8)]}, legs=None), 1.04, Y0)
    s.put(block(1.11, 1.22, .0, .06, Y0, .05, (130, 84, 48)))
    for i, c in enumerate(((206, 80, 60), (232, 226, 206), (96, 132, 156), (216, 170, 80), (150, 84, 116))):
        s.put(block(1.12, 1.21, .0, .055, .05 + i * .014, .062 + i * .014, c))
    return s.render(None)


@panel(1.24, .26, 560)
def cupids_bacchus():
    s = strip(1.24)
    for z in (0, .05):
        s.put(goat((224, 214, 192), .12)(88, .19), .62 + z * .4, Y0, z)
    s.put(shape(lambda G: np.minimum(np.sqrt((np.sqrt(G.x ** 2 + G.z ** 2) - .040) ** 2 + G.y ** 2) - .005, np.minimum(K.bone(G, (-.04, 0, 0), (.04, 0, 0), .002, .002), K.bone(G, (0, 0, -.04), (0, 0, .04), .002, .002))), (-.05, -.01, -.05), (.05, .01, .05), .003, np.array(GOLD, float), turned=90), .39, Y0 + .043, -.02)
    s.put(block(.31, .47, .0, .06, .085, .10, (178, 120, 56))).put(tube([(.30, .02, .09), (.29, .02, .15), (.31, .02, .18)], .008, GOLD))
    b = Figure('youth', .20, 58, root=(-28, 0), arms={'R': [(.2, -.5, -.6), (.8, 0, .3)], 'L': [(.2, .5, .2), (.0, .1, 1)]}, legs={'L': [(1, .1, .3), (.6, 0, -.7)], 'R': [(1, -.1, .1), (.8, 0, -.4)]}, wear=[mantle((146, 74, 108), 1, over='L')], crown=(78, 116, 56), style='long')
    s.put(b, .37, .10, .02)
    for t in thyrsus((.33, .05, .10), (.31, .05, .22), .003):
        s.put(t)
    s.put(cupid(.19, 74, (206, 160, 76), legs=LUNGE, arms={'R': [(.6, -.4, .8), (.3, .2, 1)], 'L': [(.7, .3, .1), (1, 0, .2)]}), .80, Y0)
    s.put(cupid(.19, 30, (120, 150, 130), legs=LUNGE, lean=(-8, 6), arms={'R': [(.1, -.6, .9), (.2, .4, 1)], 'L': [(.2, .9, .1), (.2, .5, .8)]}), .17, Y0).put(pot([(.008, 0), (.026, .02), (.028, .04), (.012, .058), (.018, .066)], (.155, 0, .205), (190, 100, 62)))
    s.put(Figure('man', .20, 66, lean=(10, 0), arms={'R': [(.8, -.2, .2), (.5, .3, .6)], 'L': [(.8, .2, .2), (.5, -.3, .6)]}, legs=LUNGE, wear=[cloth((120, 88, 58), [('upperleg01.L', 0, .03, .03), ('upperleg01.R', 0, -.03, .03), ('lowerleg01.L', 0, 0, .1)], .09)], beard=True, crown=(78, 116, 56), skin=(176, 108, 70)), .96, Y0)
    s.put(tube([(1.0, -.03, .165), (1.06, -.03, .15)], .003, (214, 180, 110))).put(tube([(1.0, -.02, .168), (1.06, -.02, .175)], .003, (214, 180, 110)))
    s.put(psyche(.20, 70, (228, 216, 188), (176, 60, 46), arms={'R': [(.7, -.4, .6), (.4, .2, 1)], 'L': [(.7, .4, .6), (.4, -.2, 1)]}, legs=STRIDE), 1.13, Y0).put(cupid(.17, 80, (90, 128, 150)), .06, Y0)
    return s.render(None)


# ---------- single figures on plain fields ----------
def lone(w, h, px, ground, make, y=.05):
    n = lambda x, yy: np.array(ground, float) * (1 + .05 * R.noise(np.stack([x, yy], -1), 9, 3))[..., None]
    s = Scene(w, h, px).back(n)
    make(s, y)
    return s.render(tuple(int(v * .6) for v in ground))


# ---------- the great room, field by field ----------
@panel(1.30, 1.95, 230)
def red_field():
    """Cinnabar field with a broad black border; the Cupid frieze is laid over its lower edge."""
    W = Wall(1.30, 1.95, 230, BLACK)
    W.rect(.10, .30, 1.20, 1.74, CINNABAR).frame(.10, .30, 1.20, 1.74, .008, GOLD).frame(.125, .325, 1.175, 1.715, .004, (226, 120, 70))
    for x in (.05, 1.25):
        W.candelabrum(x, .30, 1.74, (206, 158, 70), (118, 142, 96), .55)
    y0, y1 = 1.76, 1.93  # griffins, birds and lyres turning into scrolls, gold and silver on black
    W.rect(0, 1.745, 1.30, 1.75, GOLD).scroll(.06, 1.24, (y0 + y1) / 2, .15, GOLD, (140, 170, 160), 8).rect(0, 1.94, 1.30, 1.95, GOLD)
    for x in (.24, .65, 1.06):
        W.poly([(x - .035, 1.80), (x + .035, 1.80), (x + .05, 1.90), (x + .02, 1.84), (x - .02, 1.84), (x - .05, 1.90)], (206, 214, 204)).dot(x, 1.865, .014, (174, 60, 40))
    W.swag(.16, 1.14, 1.69, .09, .012, True, 4)
    return W.done()


@panel(1.60, 1.10, 320)
def white_upper():
    W = Wall(1.60, 1.10, 320, WHITE)
    W.seen('p-up-e', (.268, .03, .420, .76), .02, .54, .06, 1.06, WHITE).seen('p-up-e', (.595, .03, .758, .76), 1.06, 1.58, .06, 1.06, WHITE)
    W.frame(.54, .08, 1.06, 1.02, .008, (176, 66, 44)).swag(.56, 1.04, .98, .12, .014, True, 5).bird(.80, .62, 1., (120, 150, 160), 1).swag(.62, .98, .42, .08, .012, True, 9)
    return W.rect(0, 0, 1.60, .035, (150, 48, 34)).tongues(0, 1.60, .035, .06, CREAM, (176, 110, 60)).rect(0, 1.06, 1.60, 1.10, (206, 160, 76)).done()


# ---------- the atrium ----------
def child_socle(i):
    def f():
        def go(s, y):
            a = [{'R': [(.6, -.3, .3), (.8, .1, .4)]}, {'L': [(.3, .6, .4), (.3, 0, 1)]}, {'R': [(.2, -.5, -.8), (.8, 0, .1)], 'L': [(.6, .3, .2), (.9, 0, .4)]}][i]
            s.put(Figure('child', .30, (28, -30, 10)[i], arms=a, wear=[tunic(((214, 196, 150), (120, 150, 150), (222, 170, 80))[i], -.1, belt=1)], hair=(120, 74, 36), crown=GREEN), .16, y, .1)
        W = Wall(1.10, .96, 230, YELLOW).rect(.10, .10, 1.0, .86, PURPLE).frame(.10, .10, 1.0, .86, .010, CREAM).frame(.14, .14, .96, .82, .005, (190, 96, 70))
        W.paste(lone(.32, .40, 230, PURPLE, go, .03), .39, .26).rect(.36, .255, .74, .275, (216, 190, 130)).swag(.18, .92, .79, .07, .012, True, i + 3)
        return W.rect(0, 0, 1.10, .035, (150, 96, 30)).rect(0, .93, 1.10, .96, (176, 116, 36)).done()
    return f


for _i in range(3):
    PANELS[f'atrium-socle-{_i}'] = (1.10, .96, 230, child_socle(_i))


@panel(1.10, .30, 420)
def atrium_frieze():
    s = strip(1.10, .22, 420)
    for i, x in enumerate((.10, .36, .62, .90)):
        s.put(goat(((206, 190, 164), (190, 130, 80))[i % 2], .10)(85, .13), x + .06, .02, .05).put(cupid(.13, 70, ((190, 60, 46), (96, 132, 156), (206, 170, 80), (120, 150, 110))[i], legs=SIT, arms=REACH), x + .05, .065, .0)
    return Wall(1.10, .30, 420, CINNABAR).paste(s.render(None), 0, .0).rect(0, .22, 1.10, .23, GOLD).rect(0, .29, 1.10, .30, CREAM).done(1)


def red_wall(centre):
    def f():
        W = Wall(1.40, 2.05, 300, CINNABAR)
        if centre:
            W.frame(.10, .10, 1.30, 1.95, .008, GOLD).frame(.14, .14, 1.26, 1.91, .004, (232, 130, 84)).swag(.20, 1.20, 1.86, .16, .016, True, 3)
            W.rect(.44, .86, .96, 1.24, (96, 130, 140)).frame(.44, .86, .96, 1.24, .014, PURPLE).frame(.454, .874, .946, 1.226, .005, CREAM)
            W.poly([(.46, .88), (.94, .88), (.94, 1.0), (.80, 1.05), (.66, .99), (.46, 1.02)], (150, 138, 96)).rect(.60, .98, .72, 1.12, (222, 206, 166)).poly([(.58, 1.12), (.74, 1.12), (.66, 1.17)], (182, 84, 54)).line([(.80, .95), (.81, 1.12)], .010, (100, 72, 46))
            for a in range(9):
                W.leaf(.81, 1.11, a * .7, .07, .018, (86, 112, 62))
            for x in (.50, .55):
                W.bird(x, .93, .5, (232, 224, 200), 1)
        else:
            W.frame(.27, .10, 1.13, .72, .008, GOLD).seen('p-vis-e', (.0, .03, 1., .70), .27, 1.13, .76, 1.99).candelabrum(.12, .08, 1.98, GOLD, GREEN, 1.1).candelabrum(1.28, .08, 1.98, GOLD, GREEN, 1.1)
        return W.rect(0, 0, 1.40, .02, BLACK).done()
    return f


PANELS['red-field-picture'] = (1.40, 2.05, 300, red_wall(True))
PANELS['red-field-vista'] = (1.40, 2.05, 300, red_wall(False))


@panel(1.40, 1.20, 310)
def red_upper():
    W = Wall(1.40, 1.20, 310, (232, 218, 188)).tongues(0, 1.40, 0, .06, CREAM, (176, 110, 60)).rect(0, .06, 1.40, .09, (150, 48, 34))
    W.seen('p-up-e', (.268, .03, .420, .76), .05, .63, .10, 1.18, (232, 218, 188)).frame(.70, .20, 1.32, 1.05, .010, (170, 62, 44)).swag(.72, 1.30, 1.0, .15, .016, True, 2).candelabrum(1.01, .24, .86, OCHRE, GREEN, 1.)
    return W.done()


# ---------- the peristyle: black fields and white views between them ----------
def black_field(i):
    def f():
        def go(s, y):
            [lambda: s.put(Figure('youth', .38, 25, legs=SIT, arms={'R': [(.4, -.3, -.8), (.8, .3, .4)], 'L': [(.3, .4, -.8), (.9, 0, .3)]}, wear=[mantle((230, 222, 200), 1, over='L')], crown=GREEN), .22, y, .1).put(block(.12, .30, .15, .3, .06, .20, (150, 104, 62))),
             lambda: s.put(Figure('woman', .42, -20, legs=STRIDE, arms={'L': [(.2, .8, .5), (.2, .2, 1)], 'R': [(.3, -.6, -.4), (.6, -.3, .4)]}, wear=[tunic((222, 178, 84), 1, belt=1), cloth((156, 90, 120), [('wrist.L', 0, 0, .02), ('neck01', -.16, 0, .14), ('upperleg01.R', -.24, -.2, .1)], [.02, .05, .03])], style='long', crown=GREEN), .22, y, .1),
             lambda: s.put(Figure('old', .40, 15, arms={'R': [(.3, -.3, -.8), (.8, .3, .4)], 'L': [(.2, .4, -.9), (.8, 0, .3)]}, wear=[mantle((206, 190, 150), 1, over='L')], beard=True, hair=(150, 140, 126)), .22, y, .1)][i]()
        W = Wall(1.75, 2.35, 200, BLACK).frame(0, 0, 1.75, 2.35, .13, (156, 42, 28)).frame(.13, .13, 1.62, 2.22, .010, GOLD).frame(.17, .17, 1.58, 2.18, .004, (150, 120, 70))
        W.paste(lone(.44, .56, 200, BLACK, go, .06), .655, .92).rect(.70, .955, 1.05, .975, (110, 138, 84)).swag(.26, 1.49, 2.10, .18, .018, True, i + 1)
        W.scroll(.05, 1.70, .065, .09, (232, 176, 100), (232, 176, 100), 14)
        return W.done()
    return f


PANELS['black-field-1'] = (1.75, 2.35, 200, black_field(1))


@panel(1.75, .80, 200)
def plant_socle():
    W = Wall(1.75, .80, 200, BLACK).rect(0, .74, 1.75, .80, (156, 42, 28)).rect(0, .73, 1.75, .737, GOLD).rect(0, 0, 1.75, .05, (74, 60, 50))
    for i, x in enumerate((.18, .52, .88, 1.24, 1.58)):
        W.plant(x, .05, .42 + .12 * (i % 2), i + 2)
    W.bird(.70, .115, .9, (190, 196, 176), 1)
    return W.done()


@panel(1.75, .95, 200)
def black_strip():
    W = Wall(1.75, .95, 200, BLACK).tongues(0, 1.75, 0, .07, CREAM, (176, 110, 60)).rect(0, .07, 1.75, .10, (156, 42, 28)).swag(.10, .84, .80, .22, .018, True, 6).swag(.92, 1.66, .80, .22, .018, True, 7).candelabrum(.88, .12, .90, GOLD, GREEN, 1.1)
    return W.rect(0, .90, 1.75, .95, GOLD).bird(.47, .30, 1.1, (206, 90, 70), 1).bird(1.29, .30, 1.1, (120, 160, 160), -1).done()


@panel(1.60, .30, 230)
def architrave():
    """The yellow beam over the columns, with a white scroll."""
    return Wall(1.60, .30, 230, (222, 160, 62)).scroll(0, 1.60, .15, .20, CREAM, CREAM, 7).rect(0, 0, 1.60, .012, CREAM).rect(0, .288, 1.60, .30, CREAM).done()


# ---------- the yellow room, the room of Ixion ----------
@panel(1.40, .80, 230)
def marble_socle():
    def back(x, y):
        c = np.zeros(x.shape + (3,)) + np.array((206, 192, 160.))
        for a, b, k, s in ((.04, .44, (150, 60, 52), 1), (.48, .92, (206, 170, 96), 2), (.96, 1.36, (108, 128, 96), 3)):
            m = (x > a) & (x < b) & (y > .10) & (y < .70)
            v = np.abs(np.sin(9 * x + 14 * y + 4 * R.noise(np.stack([x, y], -1), 7, s) + 3 * R.noise(np.stack([x, y], -1), 17, s))) ** .35
            c = np.where(m[..., None], np.array(k, float) * (1.28 - .34 * v)[..., None], c)
        return np.clip(c, 0, 255)
    im = Scene(1.40, .80, 230).back(back).render(None)
    W = Wall(1.40, .80, 230, CREAM).paste(im, 0, 0)
    for a, b in ((.04, .44), (.48, .92), (.96, 1.36)):
        W.frame(a, .10, b, .70, .008, (92, 58, 42))
    W.poly([(.70, .18), (.86, .40), (.70, .62), (.54, .40)], (150, 60, 52)).dot(.24, .40, .10, (222, 206, 160)).dot(1.16, .40, .10, (222, 206, 160))
    return W.rect(0, 0, 1.40, .05, (92, 58, 46)).rect(0, .74, 1.40, .80, (156, 60, 44)).rect(0, .735, 1.40, .742, CREAM).done()


@panel(1.60, 2.10, 230)
def yellow_field():
    W = Wall(1.60, 2.10, 230, YELLOW).frame(.02, .02, 1.58, 2.08, .012, (150, 52, 36)).frame(.07, .07, 1.53, 2.03, .005, (250, 220, 140)).scroll(.10, 1.50, .15, .10, (250, 226, 150), (156, 90, 34), 13)
    return W.swag(.16, 1.44, 1.96, .20, .018, True, 8).done()


@panel(.80, 2.10, 230)
def yellow_vista():
    return Wall(.80, 2.10, 230, WHITE).seen('court-vista', (.0, .0, 1., .64), .02, .78, .02, 2.08).frame(0, 0, .80, 2.10, .02, (150, 52, 36)).done()


@panel(1.60, 1.60, 280)
def yellow_upper():
    W = Wall(1.60, 1.60, 280, (228, 180, 86)).tongues(0, 1.60, 0, .06, CREAM, (176, 110, 60))
    return W.seen('n-vis-n', (.03, .14, .80, .77), .03, .77, .42, 1.50).seen('n-vis-e', (.05, .02, .99, .65), .83, 1.57, .42, 1.50).frame(.05, .10, .75, .36, .006, (150, 52, 36)).frame(.85, .10, 1.55, .36, .006, (150, 52, 36)).rect(0, 1.54, 1.60, 1.60, (150, 52, 36)).done()


# ---------- small rooms ----------
@panel(1.50, 1.56, 200)
def white_field():
    W = Wall(1.50, 1.56, 200, WHITE).frame(.06, .06, 1.44, 1.50, .012, (176, 60, 44)).frame(.12, .12, 1.38, 1.44, .004, (206, 160, 76)).swag(.18, 1.32, 1.38, .16, .015, True, 14)
    return W.candelabrum(.03, .02, 1.54, OCHRE, GREEN, .8).candelabrum(1.47, .02, 1.54, OCHRE, GREEN, .8).done()


@panel(1.50, 1.45, 300)
def white_high():
    W = Wall(1.50, 1.45, 300, (240, 232, 212)).tongues(0, 1.50, 0, .06, CREAM, (190, 170, 130)).seen('court-vista', (.0, .0, 1., .635), .02, .58, .07, 1.43, (240, 232, 212)).frame(.02, .07, .58, 1.43, .010, (164, 60, 44))
    return W.frame(.64, .22, 1.46, 1.24, .008, (164, 60, 44)).swag(.66, 1.44, 1.20, .18, .015, True, 15).bird(1.05, .55, 1.3, (196, 120, 80), -1).done()


@panel(1.50, .63, 200)
def yellow_socle():
    W = Wall(1.50, .63, 200, (216, 160, 62)).rect(0, .58, 1.50, .63, (150, 52, 36)).rect(0, 0, 1.50, .04, (120, 70, 30))
    for x in (.38, 1.12):
        W.plant(x, .04, .36, int(x * 10), (130, 96, 40))
    return W.frame(.04, .07, .72, .55, .006, (150, 90, 30)).frame(.78, .07, 1.46, .55, .006, (150, 90, 30)).done()


@panel(1.50, .75, 200)
def red_socle():
    return Wall(1.50, .75, 200, (142, 40, 30)).rect(0, .70, 1.50, .75, (230, 214, 176)).frame(.05, .08, .72, .64, .006, (196, 90, 62)).frame(.78, .08, 1.45, .64, .006, (196, 90, 62)).done()


@panel(1.30, 1.95, 230)
def ala_field():
    """Yellow field with a red border and a small picture of fighting cocks."""
    W = Wall(1.30, 1.95, 230, YELLOW).frame(0, 0, 1.30, 1.95, .10, (166, 44, 30)).frame(.10, .10, 1.20, 1.85, .010, CREAM).scroll(.04, 1.26, .05, .07, (232, 170, 90), (232, 170, 90), 13)
    W.rect(.38, .84, .92, 1.20, (112, 138, 132)).rect(.38, .84, .92, .94, (164, 140, 96)).frame(.38, .84, .92, 1.20, .014, PURPLE)
    for x, f, c in ((.53, 1, (188, 90, 50)), (.77, -1, (222, 206, 170))):
        W.bird(x, 1.02, 1.35, c, f).dot(x + f * .075, 1.09, .014, (206, 40, 30)).poly([(x - f * .06, 1.03), (x - f * .16, 1.13), (x - f * .17, 1.04), (x - f * .08, 1.0)], (54, 70, 62))
    return W.swag(.20, 1.10, 1.76, .14, .015, True, 16).done()


@panel(1.30, .55, 420)
def fish_frieze():
    W = Wall(1.30, .47 + .08, 420, (96, 142, 150))
    q = np.random.default_rng(6)
    for i in range(22):
        x, y = q.random() * 1.2, .06 + q.random() * .42
        W.line([(x, y), (x + .04, y + .006), (x + .09, y)], .003, (140, 180, 180))
    for i in range(9):
        x, y, L, f = .10 + i * .137, .13 + .10 * ((i * 7) % 4) / 1.2, .13 + .06 * q.random(), 1 if i % 3 else -1
        c = [(206, 196, 170), (186, 96, 70), (120, 122, 112), (214, 170, 96)][i % 4]
        d = tuple(int(v * .65) for v in c)
        t = np.linspace(0, 1, 14)
        u = np.sin(np.pi * t ** .8) * L * .20
        W.poly([(x + f * (a - .5) * L, y + b) for a, b in zip(t, u)] + [(x + f * (a - .5) * L, y - b * .8) for a, b in zip(t[::-1], u[::-1])], c)
        W.poly([(x + f * (a - .5) * L, y + b) for a, b in zip(t, u)] + [(x + f * (a - .5) * L, y + b * .25) for a, b in zip(t[::-1], u[::-1])], d)
        W.poly([(x - f * .46 * L, y), (x - f * .66 * L, y + L * .16), (x - f * .66 * L, y - L * .14)], d).dot(x + f * .36 * L, y + L * .04, .006, CREAM).dot(x + f * .36 * L, y + L * .04, .003, BLACK)
    W.line([(.60, .43), (.66, .46), (.74, .44), (.70, .40), (.80, .39)], .014, (176, 80, 56))
    return W.rect(0, .47, 1.30, .55, (228, 206, 150)).rect(0, .47, 1.30, .485, PURPLE).rect(0, 0, 1.30, .012, PURPLE).done(1)


@panel(1.10, 1.70, 230)
def passage_field():
    """The entrance passage: black fields with small pictures in yellow and brown."""
    W = Wall(1.10, 1.70, 230, BLACK).frame(.0, .0, 1.10, 1.70, .05, (156, 42, 28)).frame(.06, .06, 1.04, 1.64, .006, GOLD).rect(.34, .72, .76, 1.02, (206, 160, 78)).frame(.34, .72, .76, 1.02, .012, (120, 70, 30))
    W.dot(.47, .82, .055, (142, 90, 40), .035).dot(.53, .86, .020, (142, 90, 40)).dot(.63, .82, .05, (120, 74, 34), .034).dot(.57, .85, .018, (120, 74, 34)).rect(.36, .77, .74, .782, (142, 90, 40))
    return W.swag(.14, .96, 1.56, .14, .014, True, 17).done()


@panel(.42, .76, 420)
def priapus():
    """The god of plenty at the door, weighing a purse of money. What made the picture famous is left to the card's words."""
    s = Scene(.42, .76, 420).back(sky((206, 196, 160), (220, 206, 166), .1, [(.10, .004, (150, 120, 84))], 9))
    f = Figure('man', .60, -12, arms={'R': [(.35, -.4, -.8), (.9, .2, .35)], 'L': [(.15, .6, -.4), (.2, .4, .6)]}, wear=[tunic((214, 176, 84), -.05, belt=1), cloth((92, 124, 82), [('wrist.L', 0, 0, .06), ('shoulder01.L', -.08, .03, .05), ('spine02', -.14, 0, 0), ('lowerleg01.R', -.10, -.1, .1)], [.03, .06, .07, .05])], beard=True, style='cap', hair=(176, 60, 44), boots=(150, 96, 54), skin=(178, 110, 70))
    s.put(f, .22, .08, .1)
    s.put(tube([(.09, 0, .50), (.20, 0, .50)], .003, GOLD)).put(tube([(.10, 0, .50), (.10, 0, .40)], .0015, GOLD)).put(tube([(.19, 0, .50), (.19, 0, .42)], .0015, GOLD)).put(pot([(.002, 0), (.026, .010)], (.10, 0, .39), GOLD)).put(pot([(.004, 0), (.024, .012), (.020, .035), (.008, .048), (.014, .056)], (.19, 0, .36), (146, 84, 50)))
    s.put(pot([(.022, 0), (.045, .06), (.047, .064)], (.33, -.05, .06), (186, 136, 78)))
    for i in range(12):
        v, t = R.ball(np.array([.33 + (i % 4 - 1.5) * .020, -.06, .135 + (i // 4) * .016]), .014, 6)
        s.put((v, t, np.array([(206, 70, 50), (222, 170, 70), (110, 130, 60), (110, 50, 90)][i % 4], float), R.normals(v, t)))
    return bordered(s.render((130, 108, 78)), 420, .42, .76, PURPLE, b=.012)


@panel(1.40, 1.90, 200)
def black_room():
    return Wall(1.40, 1.90, 200, BLACK).frame(.06, .06, 1.34, 1.84, .012, (206, 158, 74)).frame(.11, .11, 1.29, 1.79, .004, (130, 104, 70)).swag(.18, 1.22, 1.70, .16, .016, True, 24).bird(.70, .92, 1.5, (206, 196, 170), 1).rect(.52, .81, .88, .825, GREEN).done()


# ---------- floors ----------
@panel(2.0, 2.0, 190)
def dark_floor():
    """Dark mortar floor set with rows of small coloured marble pieces."""
    W, q = Wall(2., 2., 190, (62, 52, 50)), np.random.default_rng(2)
    for i in range(16):
        for j in range(16):
            x, y, r, a = .0625 + i * .125 + .008 * (q.random() - .5), .0625 + j * .125 + .008 * (q.random() - .5), .013 + .012 * q.random(), q.random() * 6.28
            c = [(222, 214, 196), (206, 190, 160), (150, 90, 80), (120, 134, 116), (200, 170, 100)][q.integers(5)]
            W.poly([(x + np.cos(a + k * 1.5708) * r * (1 + .3 * q.random()), y + np.sin(a + k * 1.5708) * r) for k in range(4)], c)
    im = np.asarray(W.im).astype(float)
    h, w = im.shape[:2]
    im = im * (1 + .10 * R.grain(h, w, .30, 3) * (R.grain(h, w, .9, 6) > .1))[..., None]
    W.im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))
    return W.done(1)


@panel(2.0, 2.0, 190)
def white_floor():
    """White mosaic with a double black line: seen from above in small stones."""
    W = Wall(2., 2., 190, (224, 214, 190))
    im = np.asarray(W.im).astype(float)
    h, w = im.shape[:2]
    n = 200
    c = np.random.default_rng(5).random((n, n)) * .16 - .08
    y, x = np.mgrid[0:h, 0:w]
    u, v = x * n / w, y * n / h
    m = np.minimum(np.minimum(u % 1, 1 - u % 1), np.minimum(v % 1, 1 - v % 1))
    im = im * (1 + c[(v.astype(int)) % n, (u.astype(int)) % n])[..., None] * np.where(m < .08, .80, 1)[..., None]
    W.im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))
    return W.done(1)


def plaster(h, w, px, n):
    """The grain, hair cracks and worn spots of the real red wall of the great room, without its colour."""
    a = np.asarray(Image.open(os.path.join(HERE, 'photos', 'q-field.webp')).convert('L')).astype(float)
    a = a[int(a.shape[0] * .66):int(a.shape[0] * .97), int(a.shape[1] * .04):int(a.shape[1] * .96)]  # below its painted frame
    a = a / nd.gaussian_filter(a, 40) - 1
    k = px / 420
    a = np.asarray(Image.fromarray(a.astype(np.float32)).resize((max(8, round(a.shape[1] * k)), max(8, round(a.shape[0] * k))), Image.LANCZOS))
    q = np.random.default_rng(sum(map(ord, n)))
    a = a[::q.choice((-1, 1)), ::q.choice((-1, 1))]
    a = np.tile(np.block([[a, a[:, ::-1]], [a[::-1], a[::-1, ::-1]]]), (h // (2 * a.shape[0]) + 2, w // (2 * a.shape[1]) + 2))
    y, x = q.integers(0, a.shape[0] - h), q.integers(0, a.shape[1] - w)
    return a[y:y + h, x:x + w]


def aged(im, n):
    """Our own painting beside photographs of the real walls: quieter colours, stains, and the grain of the real plaster."""
    im, h, w = im.astype(float), *im.shape[:2]
    px = w / PANELS[n][0]
    soft = nd.gaussian_filter(im, (.7, .7, 0))
    q = np.random.default_rng(len(n) + 3)
    worn = nd.gaussian_filter(q.standard_normal((h, w)), .012 * px)
    worn = np.clip(worn / worn.std() - 1.2, 0, 1.2)[..., None]  # paint rubbed thin: the ground shows
    ground = np.median(im.reshape(-1, 3), axis=0)
    im = soft * (1 - .30 * worn) + (ground * .7 + 60) * .30 * worn
    grey = im.mean(2, keepdims=True)
    im = (grey + (im - grey) * .80) * np.array((.95, .925, .885))
    stain, cloud = R.grain(h, w, .55, len(n)), R.grain(h, w, .16, len(n) + 5)
    g = plaster(h, w, px, n)
    im = im * (1 + .09 * stain + .04 * cloud + (.34 if ground.sum() > 520 else .75) * g)[..., None] + np.array((9, 7, 5)) - np.array((0, 4, 9)) * np.clip(stain, 0, 1)[..., None]
    return np.clip(im, 0, 255).astype(np.uint8)


def photographs():
    """The walls straightened out of photographs by photos.py go on the same sheet."""
    import photos as F
    for n, (w, h, _, _) in F.MADE.items():
        PANELS[n] = (w, h, None, lambda n=n: np.asarray(Image.open(os.path.join(F.OUT, n + '.webp')).convert('RGB')))


def pack(items):
    """Shelves, tallest first."""
    at, x, y, row = {}, 4, 4, 0
    for n, (w, h) in sorted(items.items(), key=lambda q: (-q[1][1], q[0])):
        if x + w + 4 > SIZE:
            x, y, row = 4, y + row + 8, 0
        at[n] = (x, y)
        x += w + 8
        row = max(row, h)
    if y + row > SIZE:
        raise SystemExit(f'the pictures need {y + row} rows, the sheet has {SIZE}')
    print('sheet used to row', y + row)
    return at


def one(n):
    w, h, px, f = PANELS[n]
    SEEN.clear()
    im = f()
    if px and 'floor' not in n:
        im = aged(im, n).astype(float)
        for a, b, e, g, a_, soft in SEEN:
            a, b, e, g = (round(v) for v in (a, b, e, g))
            q, m = (np.asarray(Image.fromarray(v).resize((e - a, g - b), Image.LANCZOS)) for v in (np.clip(a_, 0, 255).astype(np.uint8), (soft * 255).astype(np.uint8)))
            m = m[..., None] / 255
            im[b:g, a:e] = im[b:g, a:e] * (1 - m) + q * m
        im = im.astype(np.uint8)
    print(n, im.shape, flush=True)
    return n, im


def main():
    photographs()
    import multiprocessing as mp
    a = sys.argv[1:]
    names = a[1:] if a[:1] == ['--only'] else list(PANELS)
    with mp.Pool(4) as p:
        made = dict(p.imap_unordered(one, names, chunksize=1))
    if a:
        d = os.environ.get('PAINT_OUT', '.')
        for n, im in made.items():
            Image.fromarray(im).save(f'{d}/{n}.png')
        return
    at = pack({n: im.shape[1::-1] for n, im in made.items()})
    sheet, info = np.zeros((SIZE, SIZE, 3), np.uint8), {}
    for n, im in made.items():
        h, w = im.shape[:2]
        x, y = at[n]
        pad = np.pad(im, ((4, 4), (4, 4), (0, 0)), mode='edge')  # so that the edges do not bleed at a distance
        sheet[y - 4:y + h + 4, x - 4:x + w + 4] = pad
        info[n] = {'uv': [round(v, 6) for v in ((x + .5) / SIZE, (y + .5) / SIZE, (x + w - .5) / SIZE, (y + h - .5) / SIZE)], 'm': list(PANELS[n][:2])}
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray(np.dstack([sheet, np.full((SIZE, SIZE), 255, np.uint8)])).convert('RGB').save(f'{OUT}/relief-colour.webp', quality=84, method=5)
    F = 256  # paint is flat: one small plain picture of the surface is enough
    f = np.full((F * 3, F, 3), 128, np.uint8)
    f[F * 2:] = 0
    Image.fromarray(f).save(f'{OUT}/relief-form.webp', lossless=True)
    with open(f'{OUT}/reliefs.json', 'w', encoding='utf-8') as fh:
        json.dump({'_doc': 'Written by tools/places/vettii/paintings.py. Do not edit.', 'size': [SIZE, SIZE], 'form': [F, F], 'slope': 1.0, 'low': 0, 'span': .2, 'panels': dict(sorted(info.items()))}, fh, indent=1)
        fh.write('\n')
    print(os.path.getsize(f'{OUT}/relief-colour.webp') / 1e6, 'MB')


if __name__ == '__main__':
    main()
