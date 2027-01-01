#!/usr/bin/env python3
"""The engraved lines of the lotus petals: our own drawing of the World of the Lotus Treasury (a Buddha teaching among bodhisattvas, below him the heavens one above the
other, and below them worlds with their mountain, sun, moon and sea). It follows descriptions, not a rubbing or a photograph.

    python3 tools/places/todaiji/paint.py [look.jpg]    # writes relief-colour.webp, relief-form.webp, reliefs.json
"""
import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'todaiji')
N, W, H, K, GAP = 2048, 1360, 984, 2, 8


class Lines:
    def __init__(self):
        self.im = Image.new('L', (W * K, H * K), 0)
        self.d = ImageDraw.Draw(self.im)

    def line(self, P, w=2.0, close=False):
        P = [(x * K, y * K) for x, y in P]
        self.d.line(P + P[:1] * close, fill=255, width=max(1, round(w * K)), joint='curve')

    @staticmethod
    def soft(P, close=False, times=3):
        """The same line with its corners cut off, again and again: a curve."""
        for _ in range(times):
            Q = [] if close else [P[0]]
            for a, b in zip(P, P[1:] + P[:1] * close):
                Q += [(a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75)]
            P = Q if close else Q + [P[-1]]
        return P

    def clear(self, P):
        self.d.polygon([(x * K, y * K) for x, y in P], fill=0)

    def oval(self, x, y, a, b, w=2.0, blank=True, r0=0, r1=360, n=48):
        P = [(x + a * math.cos(math.radians(r0 + (r1 - r0) * i / n)), y + b * math.sin(math.radians(r0 + (r1 - r0) * i / n))) for i in range(n + 1)]
        if blank and r1 - r0 >= 360:
            self.clear(P)
        self.line(P, w)

    def lotus(self, x, y, r, w=1.6, n=7):
        """Two rows of petals on a seat; the outer ones lean outwards."""
        for row, k in ((1, 1.0), (0, .78)):
            m = n + row
            for i in sorted(range(m), key=lambda i: -abs(i + .5 - m / 2)):
                t = (i + .5) / m * 2 - 1
                cx, half, h = x + t * r * .86, r / m * 1.02, r * .30 * k * (1 - .25 * t * t)
                lean = t * r * .16
                side = lambda e: self.soft([(cx, y), (cx + e * half * .9, y - h * .10), (cx + e * half * 1.05 + lean * .5, y - h * .60), (cx + e * half * .30 + lean, y - h * .86), (cx + lean, y - h)])
                a, b = side(-1), side(1)
                self.clear(a + b[::-1])
                self.line(a, w)
                self.line(b, w)
                self.line(self.soft([(cx, y - h * .1), (cx + lean * .4, y - h * .5), (cx + lean * .85, y - h * .8)]), w * .5)

    def figure(self, x, y, s, halo=True, robe=0, turn=0):
        """A seated figure, s high from the seat to the top of the head."""
        P = lambda *q: [(x + a * s, y - b * s) for a, b in q]
        if halo:
            self.oval(x, y - s * .80, s * .24, s * .24, 1.6)
            self.oval(x, y - s * .80, s * .20, s * .20, 1.1)
        legs = self.soft(P((0, -.005), (-.36, 0), (-.50, .06), (-.42, .17), (-.20, .22), (0, .20), (.20, .22), (.42, .17), (.50, .06), (.36, 0)), True)
        self.clear(legs)
        self.line(legs, 2, True)
        trunk = self.soft(P((-.21, .19), (-.20, .38), (-.27, .50), (-.13, .585), (-.05, .60), (.05, .60), (.13, .585), (.27, .50), (.20, .38), (.21, .19)))
        self.clear(trunk)
        self.line(trunk, 1.9)
        self.line(self.soft(P((-.055, .64), (-.055, .60), (-.09, .585))), 1.5)
        self.line(self.soft(P((.055, .64), (.055, .60), (.09, .585))), 1.5)
        self.line(self.soft(P((-.12, .58), (-.10, .40), (.02, .29), (.17, .25))), 1.6)  # the edge of the robe, open on the chest
        self.line(self.soft(P((.12, .58), (.10, .44), (.06, .34), (.02, .29))), 1.6)
        for i in range(4):  # folds over the left arm and the legs
            self.line(self.soft(P((.15 + .025 * i, .555 - .02 * i), (.13 + .03 * i, .42 - .03 * i), (.10 + .035 * i, .30 - .02 * i))), 1.0)
            self.line(self.soft(P((-.40 + .06 * i, .04 + .036 * i), (-.12, .015 + .040 * i), (.12, .015 + .040 * i), (.40 - .06 * i, .04 + .036 * i))), 1.1)
        arm = self.soft(P((-.24, .50), (-.33, .38), (-.30, .25), (-.16, .30), (-.11, .42), (-.07, .47)))  # the right hand is raised
        self.line(arm, 1.6)
        self.line(self.soft(P((-.17, .46), (-.21, .37), (-.15, .36), (-.12, .43))), 1.3)
        for k in range(4):
            self.line(P((-.115 + .015 * k, .43), (-.105 + .017 * k, .49 - .004 * k)), 1.0)
        self.line(self.soft(P((.26, .48), (.33, .34), (.26, .22), (.10, .205), (.04, .235), (.12, .25))), 1.5)
        h = self.soft(P((0, .60), (-.075, .625), (-.108, .70), (-.105, .80), (0, .845), (.105, .80), (.108, .70), (.075, .625)), True)
        self.clear(h)
        self.line(h, 1.9, True)
        self.oval(x, y - s * .865, s * .058, s * .048, 1.7)
        self.line(self.soft(P((-.100, .775), (-.05, .800), (0, .785), (.05, .800), (.100, .775))), 1.3)
        c = turn * .012
        for e in (-1, 1):
            self.line(self.soft(P((e * .045 - .028 + c, .722), (e * .045 + c, .712), (e * .045 + .028 + c, .722))), 1.2)
            self.line(self.soft(P((e * .045 - .032 + c, .748), (e * .045 + c, .762), (e * .045 + .032 + c, .748))), 1.0)
            self.line(self.soft(P((e * .104, .76), (e * .135, .72), (e * .118, .635), (e * .100, .67))), 1.3)
        self.line(self.soft(P((c, .74), (.012 + c, .695), (-.008 + c, .690))), 1.0)
        self.line(self.soft(P((-.028 + c, .663), (c, .658), (.028 + c, .663))), 1.2)

    def cloud(self, x, y, r, turn=1):
        for a, b, k in ((-.9, .05, .42), (-.35, -.22, .55), (.3, -.10, .50), (.85, .10, .38)):
            P = []
            for i in range(26):
                t = i / 25
                q, w = r * k * (1 - .75 * t), t * 5.4
                P.append((x + a * r * turn + math.cos(w) * q * turn, y + b * r - math.sin(w) * q * .8))
            self.line(P, 1.4)

    def mountain(self, x, y, s):
        """Sumeru: narrow in the middle, wide above, on a sea with rings of lower hills."""
        P = [(x - s * .34, y), (x - s * .20, y - s * .10), (x - s * .07, y - s * .36), (x - s * .10, y - s * .52), (x - s * .26, y - s * .66), (x + s * .26, y - s * .66), (x + s * .10, y - s * .52), (x + s * .07, y - s * .36), (x + s * .20, y - s * .10), (x + s * .34, y)]
        P = self.soft(P[:5]) + self.soft(P[5:])
        self.clear(P)
        self.line(P, 1.8, True)
        for t in (.12, .26, .45, .58):
            half = np.interp(t, [0, .18, .36, .52, .66], [.30, .20, .07, .10, .26]) * s
            self.line([(x - half, y - s * t), (x, y - s * (t - .03)), (x + half, y - s * t)], 1.1)
        for e in (-1, 1):
            for i, h in enumerate((.10, .07)):
                c = x + e * s * (.42 + .16 * i)
                self.line([(c - s * .10, y), (c - s * .03, y - s * h), (c + s * .04, y - s * h * 1.3), (c + s * .10, y)], 1.2)
            self.oval(x + e * s * .40, y - s * .50, s * .055, s * .055, 1.4)
        for i in range(3):
            self.line([(x + s * (-.72 + 1.44 * k / 24), y + s * (.04 + .045 * i) + s * .012 * math.sin(k * 1.6 + i)) for k in range(25)], 1.0)


def world(seed):
    L, r = Lines(), random.Random(seed)
    # the lowest part: a great lotus on the sea of scent, and seven worlds on it
    for i in range(5):
        L.line([(k * W / 60, H - 14 - i * 11 + 3 * math.sin(k * .9 + i * 1.3)) for k in range(61)], 1.1)
    L.lotus(W / 2, H - 62, 470, 1.9, 13)
    for i in range(7):
        t = i - 3
        L.mountain(W / 2 + t * 128, H - 168 + 5 * t * t, 118)
    # the heavens, one above the other
    y0, y1 = H - 292, 470
    for i in range(13):
        y = y0 + (y1 - y0) * (i / 12) ** .92
        half = 500 - 5 * i
        L.line([(W / 2 - half, y), (W / 2 + half, y)], 1.7)
        L.line([(W / 2 - half + 6, y + 5), (W / 2 + half - 6, y + 5)], 1.0)
        for k in range(9):
            x = W / 2 + (k - 4) * (half / 4.7) + (i % 2) * 22 - 11
            if (k + i) % 3 == 0:  # a small palace
                L.line([(x - 13, y - 1), (x - 13, y - 8), (x + 13, y - 8), (x + 13, y - 1)], 1.1)
                L.line([(x - 19, y - 7), (x - 9, y - 14), (x + 9, y - 14), (x + 19, y - 7)], 1.2)
            elif (k + i) % 3 == 1:
                L.figure(x, y - 1, 15, False)
            else:
                L.cloud(x, y - 6, 12, 1 if k % 2 else -1)
    # above: the Buddha who teaches, and twenty-two bodhisattvas
    seats = []
    for e in (-1, 1):
        for row, (n, y, s) in enumerate(((5, 440, 112), (4, 338, 100), (2, 240, 88))):
            for i in range(n):
                seats.append((y, W / 2 + e * (205 + i * (86 - row * 3) + row * 16), s, e))
    for y, x, s, e in sorted(seats):
        L.figure(x, y - 16, s, True, turn=-e)
        L.lotus(x, y, s * .44, 1.3, 6)
    for k, a in ((1.0, 1.9), (.93, 1.2), (.80, 1.6), (.74, 1.1)):
        L.oval(W / 2, 246, 176 * k, 214 * k, a, k == 1.0)
    for i in range(44):
        a = i / 44 * 2 * math.pi
        L.line([(W / 2 + math.cos(a) * 176 * .81, 246 + math.sin(a) * 214 * .81), (W / 2 + math.cos(a + .05) * 176 * .92, 246 + math.sin(a + .05) * 214 * .92)], 1.1)
    L.figure(W / 2, 404, 292)
    for ring in range(3):
        L.oval(W / 2, 404 - 292 * .72 - 33 + ring * 9, 27 - ring, 9, 1.0, False, 180, 360)
    L.lotus(W / 2, 446, 168, 2.0, 9)
    free = lambda x, y, m: ((x - W / 2) / (190 + m)) ** 2 + ((y - 246) / (228 + m)) ** 2 > 1 and all(abs(x - b) > q * .3 + m or y > c + m or y < c - q * 1.1 - m for c, b, q, _ in seats)
    for i in range(70):
        x = 110 + r.random() * (W - 220)
        y = 34 + r.random() * 300
        if free(x, y, 30):
            seats.append((y + 40, x, 80, 0))
            L.cloud(x, y, 24 + r.random() * 12, r.choice((-1, 1)))
    for i in range(160):  # flowers that fall
        x, y = 100 + r.random() * (W - 200), 24 + r.random() * 330
        if not free(x, y, 9):
            continue
        seats.append((y + 8, x, 14, 0))
        for a in range(5):
            q = a / 5 * 2 * math.pi
            L.oval(x + math.cos(q) * 4, y + math.sin(q) * 4, 2.6, 2.6, 1, False, n=10)
    a = np.asarray(L.im.resize((W, H), Image.LANCZOS), np.float32) / 255
    return a


def cloudy(shape, step, rng):
    h, w = shape
    s = rng.random((max(2, h // step + 2), max(2, w // step + 2))).astype(np.float32)
    return np.asarray(Image.fromarray(s).resize((w, h), Image.BICUBIC), np.float32) * 2 - 1


def metal(a, old, seed):
    g = np.random.default_rng(seed)
    n = cloudy(a.shape, 180, g) * .6 + cloudy(a.shape, 52, g) * .3 + cloudy(a.shape, 9, g) * .12
    if old:  # dark, green in the hollows, the lines caught by dust and light
        c = np.array([104, 96, 76], np.float32) * (1 + .20 * n)[..., None]
        green = np.clip(cloudy(a.shape, 130, g) * 1.3, 0, 1)[..., None]
        c = c * (1 - .4 * green) + np.array([98, 118, 100], np.float32) * .4 * green
        worn = np.clip(1 - .55 * np.clip(cloudy(a.shape, 230, g) + .1, 0, 1), 0, 1)
        k = (a * worn * .80)[..., None]
        return c * (1 - k) + np.array([176, 166, 134], np.float32) * k, a * worn
    c = np.array([208, 146, 84], np.float32) * (1 + .09 * n)[..., None]
    k = (a * .82)[..., None]
    return c * (1 - k) + np.array([84, 48, 28], np.float32) * k, a


def main():
    a = world(752)
    sheet, form = np.full((N, N, 3), 120, np.float32), np.zeros((3, N, N), np.float32)
    form[:2] = 128
    panels, y = {}, 0
    for name, old in (('world', 0), ('worldold', 1)):
        c, h = metal(a, old, 5 + old)
        soft = np.asarray(Image.fromarray((h * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.9)), np.float32) / 255
        dy, dx = np.gradient(-soft)
        box = (slice(y + GAP, y + GAP + H), slice(GAP, GAP + W))
        sheet[y:y + H + 2 * GAP, :W + 2 * GAP] = np.pad(c, ((GAP, GAP), (GAP, GAP), (0, 0)), 'edge')
        form[0][box] = 128 - 127 * np.clip(dx * 1.5, -1, 1)
        form[1][box] = 128 + 127 * np.clip(dy * 1.5, -1, 1)
        panels[name] = {'uv': [round(v / N, 6) for v in (GAP, y + GAP, GAP + W, y + GAP + H)]}
        y += H + 2 * GAP
    im = Image.fromarray(np.clip(sheet, 0, 255).astype(np.uint8))
    im.save(os.path.join(OUT, 'relief-colour.webp'), quality=84, method=6)
    Image.fromarray(np.clip(np.concatenate(list(form)), 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'relief-form.webp'), quality=60, method=6)
    with open(os.path.join(OUT, 'reliefs.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'_doc': 'Written by tools/places/todaiji/paint.py. Do not edit.', 'size': [N, N], 'slope': 1.0, 'low': 0, 'span': 0.2, 'panels': panels}, fh, indent=1)
        fh.write('\n')
    if len(sys.argv) > 1:
        im.crop((0, 0, W + 16, H + 16)).save(sys.argv[1], quality=88)


if __name__ == '__main__':
    main()
