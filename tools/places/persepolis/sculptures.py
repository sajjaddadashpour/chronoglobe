#!/usr/bin/env python3
"""The statues, animal capitals and people of the Persepolis model, sculpted in code.

    python3 -m pip install numpy scikit-image fast-simplification embreex
    python3 tools/places/persepolis/sculptures.py [name ...]     # writes public/places/persepolis/sculptures.glb

Overall sizes follow Schmidt, Persepolis I (1953): guardians 5.05 m high on their pedestals, capitals 3.75 m long
and 2.05 m high. Poses, curls, crowns and dress follow the surviving carvings as described there. Every
surface is our own drawing: nothing is scanned or copied from a photograph.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from sculpt import Grid, both, bone, box, carve, chain, curls, cut, egg, join, mirror, moved, near, ridges, tube, turned, write  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'places', 'persepolis', 'sculptures.glb')
STONE, BLUE, RED, GOLD, WHITE, BLACK, GREEN = (255, 255, 255), (58, 98, 158), (176, 58, 42), (214, 160, 62), (240, 234, 220), (46, 42, 44), (74, 132, 98)


class Shape:
    """Parts are (distance, colour, softness), joined in order; paint takes the colour of the nearest part."""
    def __init__(self, parts):
        self.parts = parts

    def dist(self, G):
        d = None
        for p in self.parts(G):
            d = p[0] if d is None else join(d, p[0], p[2])
        return d

    def paint(self, G, n):
        P = self.parts(G)
        shape = np.broadcast_shapes(*[np.shape(p[0]) for p in P])
        D = np.stack([np.broadcast_to(p[0], shape) + (p[3] if len(p) > 3 else 0) for p in P])
        return np.array([p[1] for p in P], float)[D.argmin(0)]


def side(G):  # sideways angle around the animal, for curls that wrap over the body
    return np.arctan2(G.y, .9)


# ---------- the guardians of the gate ----------
def bull_body(G, M):
    """Body, legs and tail of a standing colossal bull; M is the same grid folded at the middle plane."""
    trunk = join(egg(G, (-.2, 0, 2.75), (.98, .8, 1.02)), egg(G, (-1.65, 0, 2.72), (1.75, .72, .8)), .25)
    trunk = join(trunk, egg(G, (-2.75, 0, 2.95), (.86, .74, .86)), .25)
    ribs = .022 * near(np.abs(G.x + 1.55) - .75, .3) * near(np.abs(G.z - 2.75) - .45, .3) * np.cos((G.x + .25 * G.z) * 30)
    trunk = trunk - ribs
    fore = chain(M, [(-.1, .4, 2.75, .46), (.05, .42, 2.1, .33), (.12, .42, 1.62, .235), (.17, .42, 1.3, .215), (.12, .42, 1.05, .165), (.1, .42, .55, .15), (.16, .42, .36, .185)], k=.08)
    fore = join(fore, box(moved(M, (.17, .42, .15), pitch=-6), (0, 0, 0), (.25, .2, .16), .09), .05)
    fore = join(fore, egg(M, (.26, .42, 1.33), (.12, .16, .15)), .06)  # knee cap
    hind = chain(M, [(-2.75, .36, 2.75, .62), (-2.62, .4, 2.05, .4), (-3.05, .42, 1.5, .235), (-3.22, .42, 1.22, .2), (-3.1, .42, .9, .15), (-2.98, .42, .5, .15), (-2.9, .42, .34, .18)], k=.1)
    hind = join(hind, box(moved(M, (-2.86, .42, .15), pitch=-6), (0, 0, 0), (.25, .2, .16), .09), .05)
    sinew = .02 * near(np.abs(M.y - .5) - .12, .1) * near(np.abs(G.z - 1.9) - .5, .3) * np.cos(G.x * 34 + G.z * 7)
    tail = chain(G, [(-3.4, .3, 3.35, .15), (-3.68, .34, 2.8, .11), (-3.72, .36, 1.9, .1), (-3.66, .38, 1.35, .13), (-3.6, .38, .85, .2), (-3.6, .38, .42, .12)], k=.05)
    tail = tail - .035 * near(np.abs(G.z - .85) - .45, .1) * curls(np.arctan2(G.y - .38, G.x + 3.62) * .2, G.z, .13)
    return trunk, join(fore, hind, .02) - sinew, tail


def body_curls(G, d):
    """Bands of curls: chest and shoulders, along the back, under the belly and behind the thigh."""
    s = .15
    top = near(3.32 - G.z, .1) * near(G.x - .35, .1) * near(np.abs(G.y) - .3, .05)
    belly = near(G.z - 2.13, .08) * near(np.abs(G.x + 1.45) - 1.0, .1) * near(1.7 - G.z, .1)
    chest = near(.32 - G.x, .12) * near(np.abs(G.z - 2.75) - .8, .1) * near(np.abs(G.y) - .42, .1)
    a = .05 * curls(G.x, G.y, s) * top + .05 * curls(G.x, np.abs(G.y) * .9, s) * belly + .06 * curls(G.y, G.z, s) * chest
    return d - a


def guardian_bull(G):
    M = mirror(G)
    trunk, legs, tail = bull_body(G, M)
    neck = join(bone(G, (-.05, 0, 3.05), (.42, 0, 4.0), .8, .56, .86), egg(G, (.4, 0, 3.35), (.46, .5, .8)), .2)
    trunk = body_curls(G, join(trunk, neck, .22))
    mane = near(np.abs(G.z - 3.75) - .62, .1) * near(np.abs(G.y) - .56, .08)
    trunk = trunk - .055 * mane * curls(np.arctan2(G.y, G.x + .4) * .75, G.z, .15)
    H = moved(M, (.62, 0, 4.36), pitch=-46)
    head = join(egg(H, (0, 0, 0), (.42, .34, .36)), bone(H, (.1, 0, 0), (.72, 0, -.02), .29, .2, .95), .1)
    head = join(head, egg(H, (.78, 0, -.02), (.19, .215, .19)), .06)
    head = join(head, bone(H, (.02, .2, .19), (.26, .25, .12), .075, .05), .05)  # brow
    head = cut(head, egg(H, (.9, .1, .06), (.05, .045, .035)), .02)
    head = cut(head, box(H, (.86, 0, -.1), (.2, .3, .012)), .02)
    fore = near(np.abs(G.z - 4.66) - .24, .06) * near(.55 - G.x, .1) * near(np.abs(G.y) - .27, .05)
    head = head - .045 * fore * curls(G.y, G.z, .11)
    eye = egg(H, (.17, .285, .1), (.085, .06, .065))
    ear = cut(egg(moved(M, (.5, .56, 4.58), yaw=78, pitch=-8), (0, 0, 0), (.3, .07, .125)), egg(moved(M, (.56, .57, 4.58), yaw=78, pitch=-8), (.03, .0, 0), (.22, .05, .07)), .02)
    horn = chain(M, [(.52, .24, 4.7, .115), (.55, .44, 4.76, .1), (.64, .56, 4.88, .075), (.74, .52, 5.03, .03)], k=.02)
    return [(trunk, STONE, .1), (legs, STONE, .1), (tail, (70, 78, 96), .05), (head, STONE, .08), (ear, STONE, .04), (horn, GOLD, .03), (eye, WHITE, .015)]


def man_head(G, M, at, s, crown=.8):
    """Bearded, crowned head looking along x. at: centre of the skull, s: scale (1 = 0.36 m from chin to brow)."""
    g, m = moved(G, at), moved(M, at)
    for q in (g, m):
        q.x, q.y, q.z = q.x / s, q.y / s, q.z / s
    skull = egg(g, (0, 0, .02), (.29, .25, .32))
    face = join(skull, egg(g, (.12, 0, -.08), (.19, .19, .25)), .06)
    face = join(face, chain(g, [(.29, 0, .08, .03), (.345, 0, -.05, .045), (.3, 0, -.075, .05)]), .03)  # nose
    face = join(face, egg(m, (.2, .115, -.07), (.09, .07, .07)), .04)  # cheek
    face = cut(face, egg(m, (.285, .105, .035), (.06, .062, .035)), .025)
    brow = chain(m, [(.285, .02, .085, .022), (.275, .11, .115, .024), (.2, .21, .085, .018)], k=.01)
    eye = egg(m, (.25, .105, .035), (.04, .058, .03))
    lip = join(egg(g, (.285, 0, -.155), (.04, .07, .016)), egg(g, (.28, 0, -.18), (.04, .055, .017)), .008)
    ear = egg(m, (-.02, .262, -.01), (.05, .03, .08))
    beard = box(g, (.17, 0, -.47), (.135, .2, .31), .09)
    beard = join(beard, egg(m, (.15, .16, -.17), (.15, .075, .14)), .06)
    beard = join(beard, chain(m, [(.31, .02, -.125, .028), (.29, .1, -.14, .028), (.24, .17, -.2, .03)]), .015)
    beard = beard - .02 * curls(np.arctan2(g.y, g.x + .05) * .3, g.z, .075) * near(g.z + .2, .02)
    hair = egg(m, (-.13, .25, -.23), (.17, .13, .19))
    hair = join(hair, egg(g, (-.17, 0, -.05), (.21, .28, .3)), .05)
    hair = hair - .022 * curls(np.arctan2(g.y, g.x) * .3, g.z, .08)
    parts = [(face, (222, 178, 142), .02), (brow, BLACK, .008), (eye, WHITE, .006), (lip, (170, 84, 70), .006), (ear, (222, 178, 142), .01), (hair, BLUE, .015), (beard, BLUE, .015)]
    if crown:
        a = np.arctan2(g.y, g.x)
        hat = turned(g, [(.16, .3), (.24, .315), (.27, .3), (.27 + crown * .7, .345), (.29 + crown * .72, .375), (.16 + crown, .385)], sx=1.02, sy=.94)
        flute = .014 * np.cos(a * 22) * near(np.abs(g.z - (.2 + crown * .55)) - crown * .38, .03)
        hat = hat - flute
        horn = chain(m, [(-.1, .36, .3, .022), (.12, .345, .3, .035), (.3, .18, .33, .035), (.345, .045, .42, .018)], k=.01)
        horn = join(horn, chain(m, [(-.1, .37, .42, .02), (.12, .35, .42, .033), (.3, .185, .45, .033), (.35, .045, .54, .016)], k=.01), .005)
        parts += [(hat, WHITE, .01)] + ([(horn, GOLD, .01)] if crown > .7 else [])
    return [(p[0] * s, p[1], p[2] * s) for p in parts]


def along(x, z, pts, n=60):
    """Nearest place on a smooth curve through pts: how far along (0..1) and how far to the side."""
    p = np.array(pts, float)
    t = np.linspace(0, len(p) - 1, n)
    ext = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    i = np.minimum(t.astype(int), len(p) - 2)
    u = (t - i)[:, None]
    a, b, c, d = (ext[i + k] for k in range(4))
    q = .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)
    best = np.full(np.broadcast_shapes(x.shape, z.shape), 1e9, np.float32)
    T, S = np.zeros_like(best), np.zeros_like(best)
    for k in range(n - 1):
        e = q[k + 1] - q[k]
        L = np.hypot(*e)
        h = np.clip(((x - q[k, 0]) * e[0] + (z - q[k, 1]) * e[1]) / L ** 2, 0, 1)
        dx, dz = x - q[k, 0] - h * e[0], z - q[k, 1] - h * e[1]
        dd = np.hypot(dx, dz)
        m = dd < best
        best = np.where(m, dd, best)
        T = np.where(m, (k + h) / (n - 1), T)
        S = np.where(m, (dz * e[0] - dx * e[1]) / L, S)
    return T, S


def wing(G, M, y0):
    """Upswept wing against the wall: small scale feathers at the shoulder, then two rows of long ones."""
    t, s = along(G.x, G.z, [(.1, 2.75), (-.75, 3.2), (-1.45, 3.95), (-1.72, 4.85), (-1.5, 5.6)])
    lo, hi = -.62 + .3 * t ** 3, .42 - .02 * t
    w = (s - lo) / (hi - lo)
    edge = np.maximum(np.maximum(lo - s, s - hi), np.maximum((.02 - t) * 3, (t - .985 + .05 * np.abs(np.sin(w * np.pi * 7))) * 3))
    scale = .5 + .5 * np.cos((t * 34 + .5 * np.floor(w * 9)) * 2 * np.pi)
    row1, row2 = near(t - .3, .02), near(.3 - t, .02) * near(t - .6, .02)
    vane = ridges(w, 1 / 7, .5)
    h = row1 * (.05 + .03 * scale * ridges(w, 1 / 9)) + row2 * (.035 + .05 * vane) + near(.6 - t, .02) * (.01 + .055 * vane)
    h = h + .008 * np.cos((t * 90 - np.abs(((w * 7) % 1) - .5) * 9)) * near(.3 - t, .02)
    return both(edge * .7, np.abs(M.y - y0) - .06 - h), t


def guardian_man(G):
    M = mirror(G)
    trunk, legs, tail = bull_body(G, M)
    neck = bone(G, (-.05, 0, 3.05), (.3, 0, 4.1), .8, .46, .9)
    trunk = body_curls(G, join(trunk, neck, .2))
    w, t = wing(G, M, .76)
    head = man_head(G, M, (.52, 0, 4.42), 1.24, .84)
    return [(trunk, STONE, .1), (legs, STONE, .1), (tail, (70, 78, 96), .05), (w, (120, 150, 176), .03)] + head


# ---------- capitals: two foreparts back to back ----------
def cap_body(G, M, paws=False):
    trunk = box(G, (0, 0, .64), (1.05, .5, .62), .2)
    trunk = join(trunk, egg(G, (1.05, 0, .72), (.5, .52, .66)), .12)
    if paws:
        leg = chain(M, [(1.0, .36, .62, .25), (1.28, .37, .3, .16), (1.7, .37, .16, .13)], k=.05)
        leg = join(leg, egg(M, (1.8, .37, .12), (.2, .16, .13)), .04) - .02 * near(1.72 - M.x, .04) * np.cos((M.y - .37) * 42)
    else:
        leg = chain(M, [(1.0, .36, .66, .27), (1.45, .37, .42, .18), (1.72, .37, .3, .145)], k=.05)
        leg = join(leg, chain(M, [(1.72, .37, .28, .14), (1.45, .37, .13, .1), (1.12, .37, .12, .1)], k=.03), .02)
        leg = join(leg, box(M, (1.02, .37, .12), (.13, .11, .1), .05), .03)
    return trunk, leg


def twin(fn):
    def parts(G):
        g = Points_like(np.abs(G.x), G.y, G.z)
        return fn(g, mirror(g))
    return parts


class Points_like:
    def __init__(self, x, y, z):
        self.x, self.y, self.z = x, y, z


@twin
def cap_bull(G, M):
    trunk, leg = cap_body(G, M)
    neck = join(bone(G, (.9, 0, .85), (1.12, 0, 1.55), .5, .29, .82), egg(G, (1.2, 0, 1.0), (.33, .33, .48)), .12)
    trunk = join(trunk, neck, .1)
    ruff = near(np.abs(G.z - .98) - .34, .05) * near(1.12 - G.x, .06) * near(np.abs(G.y) - .33, .05)
    trunk = trunk - .035 * ruff * curls(np.arctan2(G.y, G.x - .8) * .42, G.z, .095) - .03 * near(1.05 - G.z, .05) * near(G.x - .95, .05) * near(np.abs(G.y) - .3, .04) * curls(G.x, G.y, .1)
    band = np.abs(np.hypot(G.x - .72, G.z - .1) - .98)
    trunk = trunk - .02 * near(band - .06, .02) * ridges(np.arctan2(G.z, G.x - .72), .09)
    H = moved(M, (1.3, 0, 1.63), pitch=-40)
    head = join(egg(H, (0, 0, 0), (.27, .22, .23)), bone(H, (.05, 0, 0), (.44, 0, -.01), .185, .125, .95), .06)
    head = join(head, egg(H, (.48, 0, -.01), (.11, .135, .115)), .04)
    head = join(head, bone(H, (0, .13, .12), (.17, .16, .08), .05, .03), .03)
    head = cut(head, egg(H, (.555, .06, .035), (.035, .03, .022)), .01)
    head = cut(head, box(H, (.53, 0, -.065), (.1, .2, .008)), .01)
    head = head - .028 * near(1.72 - G.z, .03) * near(np.abs(G.y) - .15, .03) * near(1.2 - G.x, .05) * curls(G.y, G.z, .075)
    eye = egg(H, (.11, .185, .065), (.055, .04, .042))
    ear = egg(moved(M, (1.14, .34, 1.72), yaw=80, pitch=-5), (0, 0, 0), (.19, .045, .08))
    horn = chain(M, [(1.18, .14, 1.82, .07), (1.2, .28, 1.86, .06), (1.28, .35, 1.94, .042), (1.38, .32, 2.05, .018)], k=.01)
    return [(trunk, STONE, .06), (leg, STONE, .06), (head, STONE, .05), (ear, STONE, .03), (horn, GOLD, .02), (eye, WHITE, .008)]


@twin
def cap_man(G, M):
    trunk, leg = cap_body(G, M)
    trunk = join(trunk, bone(G, (.95, 0, .85), (1.05, 0, 1.35), .5, .3, .85), .1)
    trunk = trunk - .03 * near(np.abs(G.z - .85) - .4, .05) * near(1.2 - G.x, .06) * near(np.abs(G.y) - .32, .05) * curls(G.y, G.z, .095)
    return [(trunk, STONE, .06), (leg, STONE, .06)] + man_head(G, M, (1.24, 0, 1.5), .8, .5)


@twin
def cap_lion(G, M):  # the horned lion of the east portico
    trunk, leg = cap_body(G, M, True)
    neck = join(bone(G, (.92, 0, .85), (1.14, 0, 1.48), .52, .4, .9), egg(G, (1.2, 0, 1.0), (.36, .38, .5)), .12)
    trunk = join(trunk, neck, .1)
    q = G.z * 7
    lock = near(np.abs(G.z - 1.15) - .5, .05) * near(.85 - G.x, .08)
    trunk = trunk - .04 * lock * np.clip(1 - np.hypot((np.arctan2(G.y, G.x - .75) * 4.2 + .5 * np.mod(np.floor(q), 2)) % 1 - .5, (q % 1 - .3) * .9) * 1.8, 0, 1)
    H = moved(M, (1.2, 0, 1.62), pitch=-8)
    head = join(egg(H, (0, 0, 0), (.3, .27, .25)), box(H, (.3, 0, .02), (.17, .14, .1), .06), .07)
    jaw = box(moved(H, (.12, 0, -.12), pitch=-26), (.14, 0, -.03), (.2, .125, .045), .035)
    head = join(head, jaw, .05)
    head = cut(head, box(H, (.33, 0, -.1), (.16, .1, .035), .02), .02)
    head = join(head, egg(H, (.46, 0, .09), (.05, .06, .045)), .02)
    head = join(head, bone(H, (.08, .13, .17), (.26, .17, .12), .05, .035), .02)
    fang = chain(M, [(1.62, .09, 1.6, .02), (1.63, .09, 1.51, .008)])
    eye = egg(H, (.19, .175, .09), (.05, .045, .045))
    tongue = box(moved(H, (.14, 0, -.13), pitch=-14), (.15, 0, .0), (.16, .06, .014), .01)
    ear = egg(moved(M, (1.06, .27, 1.86), roll=-20), (0, 0, 0), (.05, .07, .13))
    horn = chain(M, [(1.2, .13, 1.85, .06), (1.05, .16, 1.98, .055), (.86, .18, 2.02, .048), (.76, .19, 1.9, .036), (.84, .19, 1.83, .02)], k=.01)
    horn = horn - .008 * np.cos(np.arctan2(G.z - 1.8, G.x - 1.0) * 34)
    return [(trunk, STONE, .06), (leg, STONE, .06), (head, STONE, .05), (ear, STONE, .02), (horn, GOLD, .015), (fang, WHITE, .006), (tongue, RED, .004), (eye, WHITE, .008)]


# ---------- seated animals of the Apadana towers ----------
def mastiff(G):
    M = mirror(G)
    trunk = chain(G, [(-.34, 0, .3, .27), (-.05, 0, .62, .25), (.12, 0, .88, .19)], .85, k=.08)
    leg = chain(M, [(.1, .14, .72, .13), (.2, .15, .4, .075), (.2, .15, .1, .06), (.28, .15, .05, .065)], k=.03)
    hind = join(egg(M, (-.3, .2, .27), (.27, .12, .24)), chain(M, [(-.25, .22, .08, .07), (.05, .22, .055, .06)]), .04)
    neck = bone(G, (.08, 0, .85), (.2, 0, 1.12), .19, .15, .9)
    head = join(egg(G, (.24, 0, 1.2), (.18, .15, .15)), box(G, (.42, 0, 1.15), (.12, .085, .075), .05), .05)
    head = cut(head, box(G, (.45, 0, 1.11), (.12, .12, .006)), .01)
    ear = egg(moved(M, (.17, .14, 1.23), roll=24), (0, 0, 0), (.06, .025, .1))
    collar = np.maximum(np.abs(neck) - .02, np.abs((G.x - .15) * .4 + (G.z - .99) * .92) - .035)
    tail = chain(G, [(-.55, 0, .12, .05), (-.7, .12, .06, .04), (-.62, .3, .05, .03)])
    return [(trunk, STONE, .05), (leg, STONE, .04), (hind, STONE, .04), (neck, STONE, .05), (head, STONE, .03), (ear, STONE, .015), (tail, STONE, .02), (collar, GOLD, .005)]


# ---------- people, 1.70 m ----------
SKIN = (196, 146, 108)


def person_head(G, M, z, hat, hair=BLACK):
    g, m = moved(G, (.02, 0, z)), moved(M, (.02, 0, z))
    skull = egg(g, (0, 0, .02), (.098, .078, .115))
    face = join(skull, egg(g, (.035, 0, -.04), (.065, .058, .075)), .02)
    face = join(face, chain(g, [(.092, 0, .02, .01), (.112, 0, -.018, .014)]), .012)
    face = cut(face, egg(m, (.095, .032, .012), (.02, .02, .011)), .01)
    eye = egg(m, (.082, .032, .012), (.012, .017, .008))
    neck = tube(g, (-.01, 0, -.13), .052, .08)
    beard = join(egg(g, (.06, 0, -.1), (.055, .058, .075)), chain(m, [(.035, .062, -.02, .018), (.06, .045, -.07, .03)]), .015) - .004 * np.cos(g.z * 190) * np.cos(g.y * 170)
    curl = egg(g, (-.06, 0, -.035), (.075, .092, .085)) - .006 * curls(np.arctan2(g.y, g.x) * .09, g.z, .024)
    out = [(face, SKIN, .01), (neck, SKIN, .015), (eye, (40, 32, 30), .002), (beard, hair, .006), (curl, hair, .006)]
    a = np.arctan2(g.y, g.x)
    if hat == 'fluted':
        out.append((turned(g, [(.035, .1), (.06, .104), (.2, .118), (.215, .122)], sx=1.03, sy=.9) - .004 * np.cos(a * 24), (222, 208, 176), .004))
    elif hat == 'dome':
        out.append((join(egg(g, (-.01, 0, .07), (.112, .093, .12)), bone(g, (-.1, 0, .03), (-.14, 0, -.12), .035, .02), .02), (206, 176, 128), .004))
        out.append((both(np.abs(g.z - .045) - .008, egg(g, (-.005, 0, .06), (.122, .102, .13))), RED, .002))
    elif hat == 'fillet':
        out.append((both(np.abs(g.z - .055) - .013, egg(g, (0, 0, .03), (.108, .092, .125))), GOLD, .003))
        out.append((egg(g, (-.012, 0, .05), (.104, .09, .095)) - .005 * curls(a * .09, g.z, .024), hair, .004))
    return out


def persian(robe, trim, hat='fluted', spear=True):
    """Court robe: a pleated skirt with a bundle of folds in front and wide sleeves falling from the arms."""
    def parts(G):
        M = mirror(G)
        a = np.arctan2(G.y, G.x)
        skirt = turned(G, [(.045, .235), (.3, .22), (.7, .185), (.95, .165), (1.05, .15)], sx=.92, sy=1.0)
        front = near(np.abs(G.y) - .05, .02) * near(-G.x, .05)
        drape = np.cos(a * 9 + 6 * np.abs(a) * (1 - G.z))
        skirt = skirt - (.009 * drape * (1 - front) + .012 * front * np.cos(G.y * 190)) * near(G.z - .97, .06)
        chest = join(egg(G, (0, 0, 1.2), (.125, .185, .22)), egg(G, (0, 0, 1.36), (.09, .2, .075)), .05)
        fold = near(np.abs(G.z - 1.15) - .18, .05)
        chest = chest - .006 * fold * np.cos((G.z * 1.0 + np.abs(G.y) * 1.3) * 95)
        belt = both(np.abs(G.z - 1.02) - .035, turned(G, [(.9, .172), (1.15, .165)], sx=.95))
        arm = chain(M, [(0, .19, 1.36, .068), (.04, .235, 1.13, .058), (.21, .1, 1.1, .038)], k=.02) if spear else chain(M, [(0, .19, 1.36, .068), (.0, .24, 1.1, .056), (.16, .16, .98, .038)], k=.02)
        # the sleeve hangs as a wide curtain from forearm to thigh
        sl = np.maximum(np.maximum(bone(M, (.0, .215, 1.28), (.1, .2, .84), .075, .1, .55), G.z - 1.34), .74 + .25 * (G.x - .1) - G.z)
        sl = sl - .007 * np.cos((G.x + .18 * G.z) * 120)
        hem = both(np.abs(G.z - .085) - .03, turned(G, [(.0, .245), (.3, .23)], sx=.92))
        shoe = box(M, (.13, .085, .035), (.12, .045, .035), .03)
        hand = egg(M, (.245, .06 if spear else .13, 1.105 if spear else .97), (.045, .034, .04))
        out = [(skirt, robe, .02), (chest, robe, .03), (sl, robe, .02), (arm, robe, .02), (belt, trim, .004), (hem, trim, .003), (shoe, (196, 152, 62), .004), (hand, SKIN, .008)]
        if spear:
            out += [(tube(G, (.27, 0, 1.0), .014, 1.0), (120, 78, 46), .002), (turned(G, [(1.98, .02), (2.03, .032), (2.2, .003)], (.27, 0), 1, .5), (196, 196, 190), .002), (egg(G, (.27, 0, .025), (.03, .03, .035)), GOLD, .002)]
        return out + person_head(G, M, 1.545, hat)
    return parts


def mede(coat, trousers, hat='dome', carry=None):
    """Riding dress: a belted tunic to the knee, trousers and a felt cap; a short sword at the right hip."""
    def parts(G):
        M = mirror(G)
        a = np.arctan2(G.y, G.x)
        tunic = turned(G, [(.5, .2), (.62, .195), (.95, .155), (1.05, .15)], sx=.88, sy=1.0) - .004 * np.cos(a * 14) * near(G.z - .9, .1)
        chest = join(egg(G, (0, 0, 1.2), (.12, .175, .23)), egg(G, (0, 0, 1.36), (.088, .195, .075)), .05)
        belt = both(np.abs(G.z - 1.0) - .018, turned(G, [(.9, .172), (1.15, .165)], sx=.9))
        leg = chain(M, [(0, .09, .62, .09), (.01, .095, .4, .062), (-.01, .1, .28, .062), (0, .1, .09, .042)], k=.03)
        shoe = join(box(M, (.05, .1, .035), (.115, .042, .035), .03), egg(M, (.16, .1, .055), (.03, .02, .03)), .02)
        if carry:
            arm = chain(M, [(0, .19, 1.36, .062), (.05, .235, 1.12, .05), (.24, .14, 1.12, .036)], k=.02)
        else:
            arm = chain(M, [(0, .19, 1.36, .062), (-.01, .245, 1.1, .05), (.1, .2, .88, .036)], k=.02)
        hand = egg(M, (.275, .12, 1.125) if carry else (.115, .195, .84), (.042, .034, .036))
        sword = join(box(moved(G, (.06, -.2, .82), pitch=-70), (0, 0, 0), (.16, .015, .035), .01), box(moved(G, (.12, -.2, .99), pitch=-70), (0, 0, 0), (.055, .018, .02), .01), .01)
        out = [(leg, trousers, .02), (tunic, coat, .02), (chest, coat, .03), (arm, coat, .02), (belt, (92, 58, 38), .003), (shoe, (110, 66, 40), .004), (hand, SKIN, .008), (sword, GOLD, .003)]
        if carry == 'bowl':
            out.append((cut(egg(G, (.3, 0, 1.2), (.15, .15, .09)), egg(G, (.3, 0, 1.26), (.135, .135, .09)), .004), (214, 176, 88), .002))
        if carry == 'cloth':
            out.append((box(G, (.3, 0, 1.19), (.1, .2, .06), .04) - .004 * np.cos(G.z * 160), (170, 60, 48), .002))
        return out + person_head(G, M, 1.545, hat)
    return parts


# name: parts, low corner, high corner, voxel, triangles (near, far)
SHAPES = {
    'guardian_bull': (guardian_bull, (-4.0, -1.05, -.05), (1.6, 1.05, 5.2), .024, (52000, 6000)),
    'guardian_man': (guardian_man, (-4.0, -1.05, -.05), (1.35, 1.05, 5.75), .024, (64000, 7000)),
    'cap_bull': (cap_bull, (-1.95, -.75, -.03), (1.95, .75, 2.12), .015, (15000, 1500)),
    'cap_man': (cap_man, (-1.95, -.75, -.03), (1.95, .75, 2.2), .015, (18000, 1700)),
    'cap_lion': (cap_lion, (-2.05, -.75, -.03), (2.05, .75, 2.12), .015, (15000, 1500)),
    'mastiff': (mastiff, (-.85, -.4, -.02), (.65, .4, 1.42), .01, (12000, 900)),
    'guard': (persian((206, 162, 74), (112, 60, 110), 'fillet'), (-.32, -.34, -.02), (.36, .34, 2.24), .0075, (13000, 1100)),
    'noble': (persian((150, 48, 44), (52, 84, 140), 'fluted', False), (-.32, -.34, -.02), (.36, .34, 1.82), .0075, (12000, 1000)),
    'noble2': (persian((226, 214, 186), (150, 48, 44), 'fluted', False), (-.32, -.34, -.02), (.36, .34, 1.82), .0075, (12000, 1000)),
    'mede': (mede((92, 112, 132), (152, 66, 50)), (-.32, -.34, -.02), (.36, .34, 1.82), .0075, (11000, 1000)),
    'bearer': (mede((186, 142, 84), (84, 96, 78), 'dome', 'bowl'), (-.32, -.34, -.02), (.5, .34, 1.82), .0075, (12000, 1000)),
    'bearer2': (mede((126, 76, 92), (196, 176, 130), 'fillet', 'cloth'), (-.32, -.34, -.02), (.5, .34, 1.82), .0075, (12000, 1000)),
}


def main(names):
    done = {}
    for name in names or SHAPES:
        fn, lo, hi, step, tris = SHAPES[name]
        s = Shape(fn)
        big = hi[2] - lo[2]
        for m, tag in zip(carve(Grid(lo, hi, step), s.dist, s.paint, tris, far=big * .35), ('', '_far')):
            done[name + tag] = m
        print(name, [len(done[name + t]['f']) for t in ('', '_far')], flush=True)
    return done


if __name__ == '__main__':
    made = main(sys.argv[1:])
    if not sys.argv[1:]:
        write(OUT, made, 'Chronoglobe, CC BY-SA 4.0')
        print(os.path.getsize(OUT) / 1e6, 'MB')
