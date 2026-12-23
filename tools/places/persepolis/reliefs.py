#!/usr/bin/env python3
"""Draw the carved reliefs and painted bands of the Persepolis model.

    python3 -m pip install numpy pillow scipy
    python3 tools/places/persepolis/reliefs.py      # writes reliefs.json, relief-colour.webp, relief-form.webp

Every figure is drawn here from outlines and rules, after the arrangement that Schmidt, Persepolis I (1953),
describes and measures: who stands where, what they wear, what they bring. They are drawings in the manner of the
carvings, not copies of them. relief-form.webp holds, one below the other, the slope across, the slope up and the
height of the carving; relief-colour.webp holds the paint, with the shadow that settles in the carving in its
fourth channel.
"""
import json
import os

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'places', 'persepolis')
W, H, SS, FINE = 4096, 2048, 2, 1.32
SKIN, HAIR, BLUE, RED, GOLD, WHITE, GREEN, PURPLE, OCHRE, BROWN, SKY = (198, 142, 104), (52, 78, 132), (44, 86, 156), (178, 52, 40), (216, 164, 62), (236, 228, 208), (70, 134, 98), (112, 52, 92), (204, 148, 72), (124, 76, 48), (96, 160, 176)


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
        f = lambda a: a.reshape(a.shape[0] // SS, SS, a.shape[1] // SS, SS, *a.shape[2:]).mean((1, 3))
        return f(z), f(self.c), f(sh), f(gx), f(-gy)


# ---------- people in profile, facing right; 1 unit = full height without the hat ----------
def head(P, hat, hair=HAIR, beard=True, y=.0, x=0.0):
    o = lambda *q: [(a + x, b + y, *c) for a, b, *c in q]
    P.limb(o((0, .8), (.004, .87)), .06, SKIN, .01)
    P.part(o((-.035, .955), (.02, .965), (.05, .95), (.057, .93), (.068, .908), (.06, .9), (.06, .885), (.054, .87), (.03, .85), (-.02, .86), (-.045, .9)), SKIN, .016, .03)
    P.oval(.036 + x, .921 + y, .011, .0045, WHITE, .003).oval(.037 + x, .921 + y, .004, .004, (30, 26, 30), .002)
    P.groove(o((.018, .936), (.036, .94), (.054, .933)), .004, -.003, (40, 36, 40))
    P.oval(.055 + x, .905 + y, .009, .007, SKIN, .003)
    if beard:
        P.curls(o((-.015, .915), (.012, .895), (.05, .893), (.062, .885), (.066, .85), (.062, .8), (.03, .785), (.005, .81), (-.01, .86)), hair, .0125, .012)
        P.groove(o((.045, .886), (.06, .887)), .003, .003, (150, 80, 70))
    P.curls(o((-.04, .955), (-.005, .94), (-.012, .9), (-.02, .855), (-.05, .83), (-.088, .845), (-.095, .88), (-.075, .925)), hair, .0145, .02)
    P.oval(-.004 + x, .912 + y, .008, .014, SKIN, .006)
    if hat == 'fluted':
        P.part(o((-.052, .945, 1), (.052, .952, 1), (.066, 1.045, 1), (-.062, 1.045, 1)), WHITE, .022, .012)
        for i in range(9):
            a = -.046 + i * .0118
            P.groove(o((a, .95), (a * 1.16, 1.036)), .0035, .005)
        P.part(o((-.066, 1.035, 1), (.069, 1.035, 1), (.069, 1.05, 1), (-.066, 1.05, 1)), GOLD, .004, .005)
    elif hat == 'dome':
        P.part(o((-.052, .935), (.056, .945), (.05, .99), (.015, 1.025), (-.035, 1.015), (-.06, .975)), OCHRE, .02, .03)
        P.limb(o((-.045, .95), (-.075, .9), (-.082, .84)), (.02, .016, .012), OCHRE, .012)
        P.groove(o((-.05, .95), (.055, .955)), .005, .004, RED)
    elif hat == 'pointed':
        P.part(o((-.055, .93), (.05, .95), (.04, .99), (.005, 1.06), (-.045, 1.14, 1), (-.04, 1.04), (-.062, .97)), OCHRE, .02, .03)
        P.limb(o((-.03, .92), (.0, .87), (.03, .84)), .018, OCHRE, .012)
    elif hat == 'turban':
        P.part(o((-.06, .935), (.052, .945), (.058, .975), (.03, 1.0), (-.03, 1.005), (-.065, .975)), RED, .022, .025)
        for i in range(4):
            P.groove(o((-.06, .945 + i * .014), (0, .955 + i * .014), (.055, .95 + i * .013)), .003, .004)
    elif hat == 'fillet':
        P.curls(o((-.05, .945), (.05, .948), (.04, .985), (0, 1.0), (-.045, .985)), hair, .0145, .018)
        P.groove(o((-.052, .95), (.052, .953)), .011, -.005, GOLD)


def feet(P, colour, x=0.0):
    for a in (-.085, .02):
        P.part([(a - .02 + x, .0, 1), (a + .105 + x, .0, 1), (a + .095 + x, .018), (a + .04 + x, .035), (a - .015 + x, .05, 1)], colour, .012, .012)


def robe(P, cloth, trim, hold=None, hat='fluted', spear=False):
    feet(P, (196, 156, 72))
    P.part([(-.1, .045, 1), (.0, .03), (.095, .055, 1), (.085, .3), (.075, .52, 1), (-.075, .52, 1), (-.09, .3)], cloth, .018, .035)
    for i in range(7):  # bundle of straight folds
        a = -.022 + i * .009
        P.groove([(a * .9, .5), (a, .3), (a * 1.1, .045)], .0035, .007)
    for s in (-1, 1):
        for i in range(5):
            P.groove([(s * .012, .49 - i * .02), (s * (.03 + i * .004), .33 - i * .05), (s * (.078 + .004 * i), .17 - i * .025)], .0035, .006)
    P.groove([(-.098, .06), (0, .043), (.093, .067)], .009, -.003, trim)
    P.part([(-.085, .5), (-.105, .66), (-.1, .765), (-.05, .805), (.045, .8), (.095, .755), (.1, .64), (.08, .5)], cloth, .024, .05)
    P.part([(-.078, .495, 1), (.078, .495, 1), (.078, .54, 1), (-.078, .54, 1)], trim, .006, .008)
    # wide sleeves fall in curved folds from both arms
    P.part([(-.1, .76), (-.045, .74), (.0, .66), (.06, .625), (.11, .635), (.1, .55), (.06, .47), (.0, .43), (-.055, .46), (-.09, .56)], cloth, .014, .03)
    for i in range(6):
        t = i / 5
        P.groove([(-.085 + .03 * t, .73 - .02 * t), (-.05 + .05 * t, .6 - .03 * t), (.02 + .06 * t, .49 + .055 * t)], .0035, .006)
    P.groove([(-.055, .462), (.0, .433), (.06, .472), (.1, .552), (.11, .632)], .008, -.003, trim)
    if spear:
        P.limb([(.155, .0), (.155, 1.1)], .013, BROWN, .012)
        P.part([(.147, 1.09, 1), (.155, 1.08), (.163, 1.09, 1), (.17, 1.115), (.155, 1.17, 1), (.14, 1.115)], (190, 190, 180), .014, .012)
        P.oval(.155, .012, .013, .013, GOLD, .014)
        P.limb([(.06, .655), (.115, .665), (.155, .69)], (.045, .036, .03), SKIN, .012).oval(.156, .69, .02, .016, SKIN, .012)
        P.limb([(.075, .6), (.12, .595), (.153, .6)], (.04, .034, .03), SKIN, .012).oval(.156, .6, .02, .016, SKIN, .012)
    else:
        P.limb([(.06, .64), (.11, .655), (.15, .71)], (.045, .036, .028), SKIN, .012).oval(.153, .72, .018, .02, SKIN, .012)
        if hold == 'flower':
            P.limb([(.155, .69), (.16, .76)], .007, GREEN, .008).oval(.163, .775, .014, .02, SKY, .012)
        if hold == 'staff':
            P.limb([(.15, .0), (.155, .98)], .012, BROWN, .012).oval(.155, .99, .016, .016, GOLD, .012)
    head(P, hat)


def tunic(P, coat, legs, hat='dome', spear=False, hold=None, sword=True, bare=False, long=False):
    if long:
        feet(P, BROWN)
        P.part([(-.085, .05, 1), (.09, .05, 1), (.085, .3), (.07, .52, 1), (-.07, .52, 1), (-.085, .3)], coat, .016, .035)
        for i in range(6):
            P.groove([(-.06 + i * .024, .5), (-.075 + i * .03, .06)], .0035, .005)
    else:
        for a, b in ((-.05, -.085), (.035, .02)):
            P.limb([(a, .42), (a + .012, .27), (b + .008, .16), (b + .01, .04)], (.1, .066, .062, .038), SKIN if bare else legs, .014)
        feet(P, (150, 96, 60))
        P.part([(-.105, .32, 1), (.0, .305), (.1, .325, 1), (.085, .43), (.075, .52, 1), (-.075, .52, 1), (-.09, .43)], coat, .02, .035)
        P.groove([(-.1, .335), (.0, .32), (.096, .34)], .007, -.003, OCHRE)
    P.part([(-.08, .5), (-.1, .66), (-.1, .765), (-.05, .805), (.045, .8), (.095, .755), (.095, .64), (.078, .5)], coat, .024, .05)
    P.part([(-.08, .495, 1), (.08, .495, 1), (.08, .525, 1), (-.08, .525, 1)], BROWN, .006, .008)
    if sword:
        P.part([(-.005, .53, 1), (.03, .55, 1), (.075, .36, 1), (.05, .335, 1), (.03, .35, 1)], GOLD, .012, .012).limb([(.01, .54), (-.005, .6)], .018, GOLD, .012)
    P.limb([(-.065, .74), (-.06, .63), (.02, .585), (.09, .6)], (.07, .058, .048, .036), coat, .016)
    if spear:
        P.limb([(.155, .0), (.155, 1.1)], .013, BROWN, .012)
        P.part([(.147, 1.09, 1), (.155, 1.08), (.163, 1.09, 1), (.17, 1.115), (.155, 1.17, 1), (.14, 1.115)], (190, 190, 180), .014, .012).oval(.155, .012, .013, .013, GOLD, .014)
        P.limb([(.075, .71), (.12, .68), (.153, .69)], (.05, .04, .03), coat, .013).oval(.156, .69, .02, .016, SKIN, .012).oval(.15, .605, .022, .016, SKIN, .012)
    elif hold == 'bowls':
        P.limb([(.07, .69), (.11, .65), (.15, .665)], (.05, .038, .028), coat, .013)
        for y in (.69, .61):
            P.part([(.115, y + .04, 1), (.215, y + .04, 1), (.2, y + .01), (.165, y - .008), (.13, y + .01)], GOLD, .016, .02).oval(.15, y - .004, .022, .012, SKIN, .012)
    elif hold == 'vase':
        P.limb([(.07, .69), (.11, .65), (.15, .665)], (.05, .038, .028), coat, .013)
        P.part([(.13, .76, 1), (.195, .76, 1), (.18, .73), (.205, .68), (.19, .63), (.163, .612), (.135, .63), (.12, .68), (.145, .73)], GOLD, .018, .025)
        P.groove([(.125, .69), (.2, .69)], .003, .004).groove([(.13, .665), (.198, .665)], .003, .004)
        P.limb([(.2, .75), (.228, .72), (.205, .675)], .008, GOLD, .01).oval(.15, .628, .024, .013, SKIN, .012)
    elif hold == 'cloth':
        P.limb([(.07, .69), (.11, .65), (.15, .665)], (.05, .038, .028), coat, .013)
        P.part([(.1, .66, 1), (.22, .67, 1), (.225, .56), (.21, .44, 1), (.12, .43, 1), (.105, .56)], RED, .016, .03)
        for i in range(5):
            P.groove([(.12 + i * .022, .655), (.125 + i * .021, .445)], .0035, .005)
    elif hold == 'rings':
        P.limb([(.07, .69), (.11, .65), (.15, .665)], (.05, .038, .028), coat, .013)
        for y in (.72, .61):
            P.oval(.175, y, .04, .04, GOLD, .012).oval(.175, y, .024, .024, BLUE, -.012).oval(.15, y - .035, .02, .014, SKIN, .012)
    elif hold == 'lead':
        P.limb([(.07, .7), (.13, .62), (.2, .6)], (.055, .04, .03), coat, .013).oval(.21, .6, .02, .016, SKIN, .012)
        P.limb([(-.08, .71), (-.13, .62), (-.19, .59)], (.055, .04, .03), coat, .013).oval(-.2, .588, .02, .016, SKIN, .012)
        P.limb([(.215, .1), (.205, .85)], .011, BROWN, .01)
    else:
        P.limb([(.07, .69), (.1, .62), (.05, .57)], (.055, .042, .03), coat, .013).oval(.04, .57, .02, .015, SKIN, .012)
    head(P, hat, hair=(60, 48, 46) if hat in ('pointed', 'turban') else HAIR)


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


def sphinx(P, s=1.0):  # seated, facing right, one paw raised
    P.part([(-.42, .05), (-.5, .28), (-.36, .52), (-.02, .66), (.18, .62), (.22, .36), (.05, .2), (-.12, .04)], OCHRE, .026, .12)
    P.limb([(-.4, .16), (-.14, .06), (.02, .035)], (.22, .1, .07), OCHRE, .02).limb([(.12, .5), (.2, .28), (.2, .04), (.29, .03)], (.18, .09, .07, .07), OCHRE, .02).limb([(.17, .52), (.32, .46), (.42, .6)], (.14, .08, .07), OCHRE, .02)
    P.limb([(-.46, .12), (-.62, .2), (-.6, .5), (-.7, .62)], (.05, .04, .04, .07), OCHRE, .014)
    for i in range(9):
        a = np.radians(168 - i * 8)
        L = .62 - i * .03
        P.limb([(.0, .5 + i * .012), (np.cos(a) * L * .7, .5 + np.sin(a) * L), (np.cos(a) * L * .8 + .06, .56 + np.sin(a) * L * 1.45)], (.06, .055, .03), (GREEN, RED, BLUE)[i // 3], .014)
    P.at(P.ox + P.f * .17 * P.s, P.oy + P.s * (-.35), P.s * 1.18)
    head(P, 'fluted')


def lion_and_bull(P):
    """The lion sinks its teeth into a rearing bull; about 4.6 m long, 2.3 m high, drawn at full size."""
    T, B = (206, 156, 84), (112, 128, 150)
    for k in ([(3.0, .95), (2.98, .62), (2.86, .38), (2.96, .1)], [(3.35, .95), (3.5, .62), (3.62, .4), (3.72, .1)]):  # bull hind legs
        P.limb(k, (.42, .24, .14, .12), B, .05)
        x = k[3][0]
        P.part([(x - .1, 0, 1), (x + .16, 0, 1), (x + .1, .13), (x - .06, .15)], (70, 74, 84), .045, .05)
    P.limb([(2.9, .92), (3.05, .62), (3.18, .34), (3.22, .06)], (.05, .05, .1, .09), (70, 78, 96), .04)
    P.part([(2.75, .85), (2.85, 1.15), (3.2, 1.35), (3.6, 1.55), (3.95, 1.62), (4.15, 1.42), (4.1, 1.15), (3.85, .95), (3.5, .82), (3.1, .7)], B, .08, .3)
    for i in range(6):
        P.groove([(3.42 + i * .085, 1.36 + i * .012), (3.5 + i * .085, 1.18 + i * .01), (3.46 + i * .085, 1.0 + i * .01)], .02, .014)
    P.curls([(3.2, .98), (3.7, .93), (4.02, 1.1), (3.98, 1.2), (3.66, 1.04), (3.24, 1.08)], HAIR, .055, .03)
    P.limb([(4.0, 1.25), (4.3, 1.32), (4.42, 1.02), (4.3, .8)], (.3, .19, .12, .1), B, .055).part([(4.2, .82), (4.36, .86), (4.36, .68, 1), (4.22, .64, 1)], (70, 74, 84), .045, .05)
    P.limb([(4.02, 1.45), (4.32, 1.6), (4.36, 1.92), (4.4, 2.1)], (.28, .16, .12, .1), B, .05)
    P.limb([(3.86, 1.42), (4.02, 1.78), (3.86, 2.06), (3.7, 2.1)], (.62, .5, .38, .3), B, .075)
    P.curls([(3.92, 2.2), (4.12, 2.08), (4.22, 1.8), (4.16, 1.52), (4.06, 1.54), (4.08, 1.82), (3.98, 2.02), (3.84, 2.1)], HAIR, .06, .035)
    P.curls([(3.62, 1.52), (3.86, 1.42), (3.98, 1.56), (3.9, 1.7), (3.72, 1.66)], HAIR, .06, .03)
    P.limb([(3.72, 2.14), (3.6, 1.94), (3.62, 1.68)], (.34, .26, .17), B, .075).oval(3.62, 1.62, .1, .075, B, .02).groove([(3.54, 1.6), (3.66, 1.575)], .012, .012)
    P.oval(3.6, 1.98, .05, .034, WHITE, .02).oval(3.6, 1.98, .02, .024, (30, 26, 28), .006).groove([(3.52, 2.02), (3.6, 2.05), (3.68, 2.01)], .014, -.01)
    P.part([(3.8, 2.12), (3.82, 2.32), (3.92, 2.36), (3.94, 2.14)], B, .05, .05)
    P.limb([(3.6, 2.2), (3.38, 2.16), (3.22, 2.2), (3.14, 2.32)], (.13, .11, .08, .02), GOLD, .05)
    P.groove([(3.12, 1.24), (3.3, 1.34), (3.52, 1.2), (3.56, .98)], .016, .014).groove([(3.7, 1.42), (3.72, 1.2), (3.86, 1.08), (4.06, 1.12)], .016, .014)
    # lion
    M, D = (164, 106, 56), (122, 78, 44)
    P.limb([(1.35, 1.12), (1.06, .98), (.96, .62), (.76, .3), (.5, .22), (.38, .36)], (.13, .1, .085, .08, .08, .07), T, .05)
    for t in (-.09, 0, .09):  # tuft of the tail
        P.limb([(.39, .32), (.36 + t * .6, .46), (.36 + t, .62)], (.07, .08, .008), D, .035)
    for n, k in enumerate(([(1.5, .98), (1.3, .66), (1.1, .42), (1.14, .1)], [(1.72, .92), (1.86, .6), (1.74, .38), (1.88, .1)])):
        c = T if n else (186, 138, 72)
        P.limb(k, (.42, .3, .14, .13), c, .05)
        x = k[3][0]
        P.part([(x - .1, .0, 1), (x + .3, .0, 1), (x + .31, .07), (x + .2, .14), (x + .06, .17), (x - .07, .15)], c, .045, .06)
        for i in range(3):
            P.oval(x + .1 + i * .075, .055, .045, .05, c, .018).limb([(x + .13 + i * .075, .05), (x + .16 + i * .075, .015)], (.022, .006), WHITE, .014)
        P.groove([(k[1][0] - .08, k[1][1] - .04), (k[2][0] - .01, k[2][1]), (k[2][0] - .02, .2)], .012, .012)
    P.part([(1.2, 1.12), (1.42, 1.29), (1.8, 1.28), (2.2, 1.36), (2.6, 1.6), (2.95, 1.6), (3.02, 1.2), (2.7, .92), (2.25, .9), (1.85, .86), (1.5, .84), (1.26, .92)], T, .085, .26)
    P.oval(1.5, 1.04, .27, .24, T, .016, rim=.23)  # haunch, ribs and shoulder
    P.groove([(1.62, 1.28), (1.78, 1.12), (1.74, .92), (1.6, .8)], .018, .016).groove([(1.36, 1.06), (1.5, 1.12), (1.62, 1.02)], .014, .01)
    for i in range(6):
        P.groove([(1.94 + i * .095, 1.24 + i * .022), (2.02 + i * .095, 1.1 + i * .012), (1.97 + i * .095, .98 + i * .008)], .014, .01)
    for i in range(9):
        P.limb([(1.86 + i * .09, .92 + i * .006), (1.83 + i * .09, .85 + i * .006), (1.78 + i * .09, .8 + i * .006)], (.075, .06, .008), M, .022)
    P.limb([(2.62, 1.26), (2.66, 1.02), (2.92, .9), (3.24, .95)], (.4, .32, .21, .17), T, .055).oval(2.63, 1.28, .22, .24, T, .03, 15, rim=.2)
    P.groove([(2.5, 1.12), (2.62, 1.02), (2.8, 1.04)], .016, .014).groove([(2.78, .98), (3.0, .9), (3.16, .9)], .012, .01)
    P.part([(3.12, .88), (3.2, 1.05), (3.36, 1.1), (3.48, 1.04), (3.46, .88), (3.3, .8)], T, .045, .07)
    for i in range(4):
        P.oval(3.42, 1.05 - i * .06, .055, .032, T, .02, -8).limb([(3.45, 1.05 - i * .06), (3.51, 1.045 - i * .063), (3.55, 1.015 - i * .066)], (.028, .02, .005), WHITE, .022)
    hx, hy = 3.1, 1.42
    for r, n, w, c in ((.62, 17, .15, D), (.5, 15, .14, M), (.38, 13, .13, D), (.29, 12, .12, M)):  # mane: rows of pointed locks swept back
        for i in range(n):
            a = np.radians(52 + i * (190 / (n - 1)))
            u, v = np.cos(a), np.sin(a)
            bend = .1 * r / .5
            P.limb([(hx + .16 * u, hy + .16 * v), (hx + r * .72 * u, hy + r * .72 * v * .82), (hx + r * u - bend * .7, hy + r * v * .8 - bend * .55)], (w * .8, w, .012), c, .03)
    P.oval(2.98, 1.66, .062, .075, T, .045, 24).oval(3.27, 1.63, .055, .07, T, .045, -28).oval(2.985, 1.665, .03, .042, D, -.006, 24).oval(3.268, 1.635, .026, .038, D, -.006, -28)
    P.part([(2.94, 1.56), (3.03, 1.62), (3.13, 1.625), (3.24, 1.6), (3.31, 1.52), (3.29, 1.4), (3.24, 1.27), (3.13, 1.2), (3.02, 1.24), (2.95, 1.35), (2.91, 1.47)], T, .06, .12)
    P.part([(2.99, 1.27), (3.12, 1.29), (3.25, 1.3), (3.27, 1.2), (3.2, 1.14), (3.06, 1.13)], (112, 38, 34), .004, .03)  # jaws in the flesh
    for i, x in enumerate((3.03, 3.08, 3.13, 3.18, 3.23)):
        P.limb([(x, 1.27), (x + .004, 1.21 - .025 * (i in (0, 4)))], (.034, .006), WHITE, .02)
    for q in (-1, 1):
        P.part([(3.115, 1.38), (3.115 + q * .09, 1.4), (3.115 + q * .165, 1.34), (3.115 + q * .15, 1.26), (3.115 + q * .06, 1.25), (3.115, 1.29)], T, .03, .05)
        for i in range(3):  # snarling folds beside the nose
            P.groove([(3.115 + q * .05, 1.44 + i * .022), (3.115 + q * .11, 1.425 + i * .024), (3.115 + q * .15, 1.385 + i * .028)], .009, .011)
            for w in range(3):
                P.oval(3.115 + q * (.065 + w * .032), 1.35 - i * .026, .006, .006, D, -.004)
        P.part([(3.115 + q * .045, 1.495), (3.115 + q * .09, 1.53), (3.115 + q * .16, 1.525), (3.115 + q * .1, 1.485)], (236, 214, 150), .012, .02).oval(3.115 + q * .095, 1.508, .017, .018, (30, 24, 22), .005)
        P.limb([(3.115 + q * .03, 1.525), (3.115 + q * .1, 1.57), (3.115 + q * .185, 1.54)], (.03, .035, .012), T, .024)
    P.part([(3.07, 1.54), (3.115, 1.57), (3.16, 1.54), (3.165, 1.4), (3.115, 1.36), (3.065, 1.4)], T, .028, .04).part([(3.05, 1.405), (3.18, 1.405), (3.115, 1.345)], (84, 46, 40), .014, .02)


def king(P):  # seated on a high throne, feet on a stool, staff and lotus in his hands
    for x in (-.3, .02):
        P.limb([(x, .06), (x, .62)], .04, BLUE, .014)
        for y in (.12, .2, .46, .54):
            P.oval(x, y, .034, .018, GOLD, .014)
        P.part([(x - .035, 0, 1), (x + .045, 0, 1), (x + .03, .07), (x - .025, .07)], GOLD, .014, .02)
    P.part([(-.34, .58, 1), (.06, .58, 1), (.06, .64, 1), (-.34, .64, 1)], RED, .016, .02).part([(-.36, .58, 1), (-.31, .58, 1), (-.33, 1.12), (-.39, 1.12)], RED, .014, .02)
    P.part([(.18, 0, 1), (.46, 0, 1), (.44, .13, 1), (.2, .13, 1)], GOLD, .014, .02)
    P.part([(-.26, .64), (-.1, .72), (.12, .7), (.24, .62), (.3, .4), (.34, .17, 1), (.2, .15, 1), (.14, .4), (-.02, .56), (-.24, .56)], PURPLE, .026, .06)
    for i in range(6):
        P.groove([(-.1 + i * .05, .68 - i * .01), (.12 + i * .025, .52), (.2 + i * .022, .19)], .006, .008)
    P.part([(.2, .13, 1), (.42, .13, 1), (.4, .16), (.3, .19), (.21, .2, 1)], BLUE, .014, .015)
    P.part([(-.24, .6), (-.26, .82), (-.2, .98), (-.08, 1.02), (.04, .96), (.06, .78), (.02, .62)], PURPLE, .03, .07)
    P.part([(-.22, .94), (-.08, .92), (.04, .84), (.16, .86), (.14, .74), (.02, .64), (-.14, .68)], PURPLE, .016, .04)
    P.limb([(.1, .84), (.22, .86), (.3, .92)], (.05, .04, .032), SKIN, .014).limb([(.32, .16), (.3, 1.3)], .016, GOLD, .014)
    P.limb([(-.02, .78), (.1, .72), (.2, .74)], (.06, .045, .034), SKIN, .014).limb([(.2, .7), (.21, .86)], .009, GREEN, .008).oval(.215, .89, .018, .028, SKY, .012)
    P.at(P.ox + P.f * P.s * -.06, P.oy + P.s * .0, P.s * 1.18)
    head(P, 'fluted', y=.045)


def hero(P):  # the royal hero stabs a rearing horned lion
    P.at(.62, .0, 1.62)
    robe(P, PURPLE, BLUE, None, 'fillet')
    P.at(.0, .0, 1.0)
    T = (206, 156, 84)
    for k in ([(1.75, .95), (1.98, .7), (1.84, .4), (2.0, .08)], [(1.6, .85), (1.62, .6), (1.44, .36), (1.52, .06)]):
        P.limb(k, (.42, .26, .15, .13), T, .04)
        P.part([(k[3][0] - .22, 0, 1), (k[3][0] + .08, 0, 1), (k[3][0] + .06, .13), (k[3][0] - .12, .12)], T, .034, .04)
    P.limb([(1.88, .82), (2.12, .7), (2.16, .3), (2.08, .16)], (.08, .07, .06, .1), T, .03)
    P.part([(1.42, .78), (1.4, 1.1), (1.36, 1.42), (1.52, 1.62), (1.78, 1.56), (1.94, 1.2), (2.0, .86), (1.8, .7)], T, .055, .2)
    P.limb([(1.46, 1.4), (1.2, 1.38), (1.02, 1.24)], (.24, .15, .12), T, .04).limb([(1.42, 1.0), (1.18, .94), (.98, .78)], (.24, .14, .12), T, .04)
    P.curls([(1.36, 1.5), (1.44, 1.84), (1.62, 1.96), (1.82, 1.8), (1.86, 1.48), (1.6, 1.4)], (150, 98, 54), .06, .035)
    P.part([(1.5, 1.92), (1.3, 1.94), (1.12, 1.86), (1.14, 1.78), (1.26, 1.76), (1.16, 1.68), (1.3, 1.62), (1.48, 1.68)], T, .04, .08).oval(1.36, 1.86, .03, .02, WHITE, .012)
    P.limb([(1.46, 1.94), (1.56, 2.08), (1.72, 2.06), (1.72, 1.94)], (.05, .05, .045, .02), GOLD, .03)
    for i in range(8):
        P.limb([(1.62, 1.42 - i * .02), (1.95 + .02 * i, 1.55 - i * .05), (2.16 - .01 * i, 1.72 - i * .1)], (.07, .06, .03), (GREEN, RED, BLUE)[i // 3], .02)
    P.limb([(.7, 1.22), (.98, 1.42), (1.24, 1.98)], (.1, .08, .06), PURPLE, .03).oval(1.26, 2.02, .045, .045, SKIN, .024)
    P.limb([(.72, 1.06), (.96, .98), (1.16, 1.08)], (.1, .08, .06), PURPLE, .03).oval(1.17, 1.09, .045, .04, SKIN, .024).limb([(1.18, 1.1), (1.46, 1.18)], .04, (200, 200, 196), .02)


def cuneiform(P, rows, seed=3, back=(74, 118, 150), ink=GOLD):
    rng = np.random.default_rng(seed)
    P.c[:] = back
    hh = P.h / rows
    for r in range(rows):
        P.groove([(0, r * hh), (P.w, r * hh)], .003, .003, smooth=False)
        x, y = .03, r * hh + hh * .5
        while x < P.w - .05:
            for _ in range(rng.integers(2, 6)):
                t, u, v = rng.integers(0, 3), x + rng.uniform(0, hh * .5), y + rng.uniform(-.26, .26) * hh
                L = hh * rng.uniform(.3, .6)
                if t == 0:
                    q = [(u, v + hh * .09, 1), (u, v - hh * .09, 1), (u + L, v, 1)]
                elif t == 1:
                    q = [(u - hh * .09, y + L * .6, 1), (u + hh * .09, y + L * .6, 1), (u, y - L * .6, 1)]
                else:
                    q = [(u, v, 1), (u + hh * .2, v + hh * .22, 1), (u + hh * .1, v, 1), (u + hh * .2, v - hh * .22, 1)]
                P.part(q, ink, -.008, hh * .06, smooth=False, base=0)
            x += hh * rng.uniform(.75, 1.1)


# ---------- the sheet ----------
def make():
    T = {}

    def fig(name, fn, *a, w=.5, h=1.06, s=.82, x=.23, back=BLUE, px=300, **k):
        P = Panel(w, h, px, back).at(x, .012, s)
        fn(P, *a, **k)
        T[name] = P

    fig('persian', robe, (206, 160, 84), PURPLE, spear=True, w=.44, x=.2)
    fig('mede', tunic, (110, 64, 80), (176, 136, 72), spear=True, w=.44, x=.2)
    fig('susian', robe, (226, 206, 160), GREEN, hat='fillet', spear=True, w=.44, x=.2)
    fig('lord', robe, RED, BLUE, 'flower', w=.44, x=.2)
    fig('lord2', tunic, (70, 110, 120), (176, 60, 46), w=.44, x=.2)
    fig('usher', tunic, (126, 82, 54), (90, 110, 130), hold='lead', w=.56, x=.27)
    fig('usher2', robe, (150, 60, 90), GOLD, 'staff', w=.5, x=.22)
    fig('bowls', tunic, (190, 150, 96), GREEN, 'turban', hold='bowls', sword=False, long=True)
    fig('vase', tunic, (170, 74, 54), (200, 180, 140), 'dome', hold='vase', sword=False)
    fig('cloth', tunic, (92, 124, 104), (150, 100, 60), 'pointed', hold='cloth')
    fig('rings', tunic, (196, 170, 112), (120, 60, 50), 'pointed', hold='rings')
    fig('bare', tunic, (222, 208, 176), SKIN, 'fillet', hold='bowls', sword=False, bare=True)
    fig('cypress', cypress, w=.32, x=.16, s=1.0)
    for n, c, k, w, x, s in (('horse', (150, 104, 74), 'horse', 1.42, .64, .69), ('bull', (150, 140, 128), 'bull', 1.42, .64, .69), ('camel', (190, 150, 100), 'camel', 1.6, .64, .72), ('ram', (222, 210, 186), 'ram', 1.24, .56, .66)):
        fig(n, beast, c, k, w=w, x=x, s=s)
    fig('chariot', chariot, w=1.1, x=.52, s=.86)

    def guard(name, fn, *a, sh=False, **k):  # the tall guards beside the inscription, 2 m
        P = Panel(.86, 2.14, 200, BLUE).at(.4, .02, 1.72)
        fn(P, *a, **k)
        if sh:
            P.at(.4, .02, 1.72)
            shield(P)
        T[name] = P
    guard('tall_persian', robe, (206, 160, 84), PURPLE, spear=True)
    guard('tall_mede', tunic, (110, 64, 80), (176, 136, 72), spear=True)
    guard('tall_shield', robe, (206, 160, 84), PURPLE, spear=True, sh=True)

    P = Panel(4.6, 2.5, 200, BLUE).at(0, .02)
    lion_and_bull(P)
    T['lionbull'] = P
    P = Panel(.36, 2.5, 200, BLUE).at(.18, .0)
    palm(P, 2.45)
    T['palm'] = P
    P = Panel(6.2, .95, 200, BLUE)
    P.at(0, 0)
    winged_disk(P, 3.1, .42, 2.9, .84)
    for f in (False, True):
        P.at(4.42 + .5 if f else 1.28, .02, .74, f)
        sphinx(P)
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
    P = Panel(2.0, 2.5, 200)
    cuneiform(P, 22)
    T['inscription'] = P
    P = Panel(2.0, 2.9, 170, BLUE).at(.82, .02, 1.9)
    king(P)
    for y, c in ((2.62, RED), (2.76, GOLD)):
        P.at(0, 0).part([(0, y, 1), (2, y, 1), (2, y + .1, 1), (0, y + .1, 1)], c, .03, .02, smooth=False)
    for i in range(20):
        P.limb([(.05 + i * .1, 2.62), (.05 + i * .1, 2.5)], (.02, .035), GOLD, .02)
    T['king'] = P
    P = Panel(2.4, 2.3, 190, BLUE)
    hero(P)
    T['hero'] = P
    P = Panel(2.7, 1.3, 170, BLUE)
    for i, (c, l, h) in enumerate((((190, 150, 96), GREEN, 'turban'), ((92, 124, 104), OCHRE, 'pointed'), (RED, (90, 110, 130), 'dome'), ((222, 208, 176), SKIN, 'fillet'), ((150, 60, 90), GOLD, 'dome'))):
        P.at(.3 + i * .53, .0, 1.02)
        tunic(P, c, l, h, sword=False)
        for s in (-1, 1):
            P.limb([(s * .085, .74), (s * .19, .82), (s * .22, 1.1)], (.06, .045, .034), c, .02)
    P.at(0, 0).part([(0, 1.14, 1), (2.7, 1.14, 1), (2.7, 1.28, 1), (0, 1.28, 1)], GOLD, .03, .02, smooth=False)
    T['bearers'] = P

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
    P = Panel(2.4, .8, 300, (112, 30, 44))  # border of the canopy over the throne: files of bulls and lions, rosettes, a net with tassels
    P.at(0, 0)
    for y in (.27, .73):
        P.part([(0, y - .045, 1), (2.4, y - .045, 1), (2.4, y + .045, 1), (0, y + .045, 1)], (46, 66, 116), .002, .01, smooth=False)
        for i in range(24):
            rosette(P, .05 + i * .1, y, .038, 8, (GOLD, WHITE))
    for i in range(6):
        P.at(.2 + i * .4, .345, .235)
        beast(P, GOLD if i % 2 else (226, 206, 160), 'bull')
        if i % 2:  # the lion has a round mane and no horn
            P.oval(.8, 1.1, .3, .32, (190, 120, 50), .02).oval(.9, 1.1, .17, .18, GOLD, .02)
    P.at(0, 0)
    for i in range(-2, 26):
        for d in (.1, -.1):
            P.groove([(i * .1, .21), (i * .1 + d, .1)], .009, -.004, GOLD, smooth=False)
    for i in range(24):
        P.limb([(i * .1 + .05, .1), (i * .1 + .05, .07), (i * .1 + .05, .0)], (.014, .03, .044), GOLD if i % 2 else (60, 90, 150), .008)
    T['canopy'] = P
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


REPEAT = {'field', 'rosettes', 'glaze', 'spiral', 'ceiling', 'textile', 'bronze', 'canopy'}


def main():
    from multiprocessing.pool import ThreadPool
    T = make()
    with ThreadPool(4) as pool:
        D = dict(zip(T, pool.map(lambda P: P.done(), T.values())))
    col, form = np.zeros((H, W, 4), np.uint8), np.full((3 * H, W), 128, np.uint8)
    pad, x, y, row, info = 6, 0, 0, 0, {}
    for n in sorted(D, key=lambda k: (-D[k][0].shape[0], -D[k][0].shape[1])):
        z, c, s, gx, gy = D[n]
        h, w = z.shape
        if x + w + 2 * pad > W:
            x, y, row = 0, y + row, 0
        if y + h + 2 * pad > H:
            raise SystemExit(f'the sheet is full at {n}')
        e = [(pad, pad), (pad, pad)]
        mode = 'wrap' if n in REPEAT else 'edge'
        r = (slice(y, y + h + 2 * pad), slice(x, x + w + 2 * pad))
        for i, a in enumerate((gx / 1.5 * 127.5 + 127.5, gy / 1.5 * 127.5 + 127.5, (z + .03) / .2 * 255)):
            form[slice(r[0].start + i * H, r[0].stop + i * H), r[1]] = np.pad(np.clip(a + .5, 0, 255), e, mode=mode)
        col[r] = np.pad(np.concatenate([c, s[..., None] * 255], 2) + .5, e + [(0, 0)], mode=mode)
        info[n] = {'uv': [(x + pad) / W, (y + pad) / H, (x + pad + w) / W, (y + pad + h) / H], 'm': [T[n].w, T[n].h]}
        x += w + 2 * pad
        row = max(row, h + 2 * pad)
    print('used', y + row, 'of', H)
    Image.fromarray(col).save(os.path.join(OUT, 'relief-colour.webp'), quality=84, alpha_quality=80, method=4, exact=True)
    Image.fromarray(form).save(os.path.join(OUT, 'relief-form.webp'), quality=82, method=4)
    with open(os.path.join(OUT, 'reliefs.json'), 'w', encoding='utf-8') as fh:
        json.dump({'_doc': 'Written by tools/places/persepolis/reliefs.py. Do not edit.', 'size': [W, H], 'slope': 1.5, 'low': -.03, 'span': .2, 'panels': {k: {'uv': [round(v, 6) for v in i['uv']], 'm': i['m']} for k, i in sorted(info.items())}}, fh, indent=1)
        fh.write('\n')


if __name__ == '__main__':
    main()
