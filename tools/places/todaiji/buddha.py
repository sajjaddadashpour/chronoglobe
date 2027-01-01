#!/usr/bin/env python3
"""The Great Buddha of Todaiji, sculpted in code from measures, in three states: the clay model of 748, the new bronze of 752 with a gilded face, and the figure of today.

    python3 -m pip install numpy scipy pillow scikit-image fast-simplification embreex xatlas
    python3 tools/places/todaiji/buddha.py <folder> [clay new now]     # then tools/places/pieces.py todaiji <folder>/<state>

Heights and widths of 752 follow the reconstruction of the Ikeuchi laboratory (University of Tokyo): 15.85 m to the top, face 4.74 by 2.82 m, eye 1.16, ear 2.52. Those of today: 14.98 m,
face 5.33 by 3.20 m. The right hand is raised in the sign "have no fear", the left lies open on the knee in the sign of giving. No scan, photograph or drawing is traced: the features follow the common
rules of carving in the Tenpyo age and are ours. x is the way the figure looks, y its left, z up from the seat, in metres.
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from sculpt import F, Grid, Points, bone, chain, cut, egg, join, mirror, moved, near  # noqa: E402

STATES = {'new': dict(tall=15.85, wide=2.82, face=4.74), 'now': dict(tall=14.98, wide=3.20, face=5.33)}
STATES['clay'] = STATES['new']


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def bump(x, c, w):
    return np.exp(-((x - c) / w) ** 2)


def wave(p, f, s=0.):
    """A slow, smooth unevenness, as a surface shaped by many hands has."""
    x, y, z = p.x * f, p.y * f, p.z * f
    return (np.sin(x * 1.7 + 1.3 * np.sin(y * .9 + s) + s) + np.sin(y * 1.9 + 1.1 * np.sin(z * 1.1 + s * 2)) + np.sin(z * 1.5 + 1.2 * np.sin(x * 1.2 + s * 3))) / 3


# ---------- the head: metres of 752 from the point of the chin ----------
ROW = {'new': .1935, 'now': .271}  # from curl to curl, in metres of 752: the old record counts 966 curls, the scan of our time 492
DOMES = [((-.42, 0, 2.95), 1.95), ((-.52, 0, 4.60), 1.03)]  # skull and bump of wisdom: middle, and about how far out the hair lies


def hairline(p):
    """Below 0 on the hair: a slow bow over the brow, down in front of the ears and round the nape."""
    a = np.abs(np.arctan2(p.y, p.x + .42))
    low = 3.28 + .10 * np.cos(a * 2.4) - 1.12 * step(.62, 1.22, a) - .55 * step(1.35, 2.2, a) - .35 * step(2.2, 3.1, a)
    return low - p.z


def eye_lines(y):
    """Height of the slit and of the two lids at a distance y from the middle."""
    t = np.clip((y - .20) / 1.06, 0, 1)
    slit = 1.955 + .085 * t - .055 * np.sin(np.pi * t) + .022 * np.sin(2 * np.pi * t)
    return t, slit


def head(p, paint=False):
    m = Points.__new__(Points)
    m.x, m.y, m.z = p.x, np.abs(p.y), p.z
    skull = egg(m, (-.40, 0, 3.02), (1.82, 1.68, 1.66))
    face = egg(m, (.16, 0, 1.95), (1.52, 1.40, 1.98))
    jaw = egg(m, (.20, 0, .95), (1.30, 1.20, .98))
    d = join(join(face, jaw, .55), skull, .35)
    d = join(d, egg(m, (.98, .64, 1.30), (.58, .60, .62)), .45)  # full cheeks
    d = join(d, egg(m, (1.10, 0, .36), (.46, .52, .34)), .38)  # chin
    d = join(d, egg(m, (1.02, 0, 2.90), (.60, .95, .62)), .5)  # forehead
    # the plane from brow to lid, sunk beside the root of the nose
    d = d + .17 * np.exp(-(((m.y - .40) / .30) ** 2 + ((m.z - 2.17) / .20) ** 2)) * step(.3, 1., m.x) + .10 * np.exp(-(((m.y - .95) / .36) ** 2 + ((m.z - 2.16) / .17) ** 2)) * step(.2, .8, m.x)
    # eyeball under heavy lids
    ball = egg(m, (1.13, .70, 1.98), (.46, .52, .30))
    d = join(d, ball, .13)
    # brow: an edge that springs from the nose and arches far out
    t = np.clip((m.y - .10) / 1.22, 0, 1)
    brow = 2.30 + .36 * np.sin(np.pi * (t * .80 + .10)) - .16 * t ** 3
    d = d - .055 * np.exp(-((m.z - brow) / .055) ** 2) * step(.06, .2, m.y) * step(1.38, 1.05, m.y) * step(.2, .7, m.x) - .035 * step(.0, .14, m.z - brow) * step(.5, .1, m.z - brow) * step(1.3, .9, m.y) * step(.4, .9, m.x)
    # nose
    nose = chain(m, [(1.52, 0, 2.34, .115), (1.72, 0, 1.92, .135), (1.93, 0, 1.55, .185), (1.945, 0, 1.44, .195)], k=.12)
    nose = join(nose, egg(m, (1.70, .20, 1.40), (.21, .155, .145)), .09)
    d = join(d, nose, .13)
    d = cut(d, egg(m, (1.80, .125, 1.27), (.12, .058, .075)), .03)
    # mouth: a short full bow
    ly = m.y / .50
    line = .930 + .050 * ly ** 2 - .040 * np.exp(-(m.y / .07) ** 2) + .035 * step(.75, 1.05, ly)
    front = step(.8, 1.2, m.x)
    d = join(d, egg(m, (1.16, 0, .93), (.36, .56, .36)), .2)
    up = np.exp(-((m.z - line - .095 + .055 * ly ** 2) / .080) ** 2) * step(1.08, .55, ly)
    lo = np.exp(-((m.z - line + .115 - .070 * ly ** 2) / .098) ** 2) * step(1.0, .35, ly)
    d = d - (.085 * up + .115 * lo) * front + .055 * np.exp(-((m.z - line) / .022) ** 2) * step(1.12, .85, ly) * front
    d = d + .040 * np.exp(-(((m.y - .055) / .045) ** 2)) * 0 + .045 * np.exp(-((m.y / .055) ** 2 + ((m.z - 1.15) / .085) ** 2)) * front  # the groove under the nose
    d = d + .05 * np.exp(-(((m.y - .57) / .07) ** 2 + ((m.z - .985) / .07) ** 2)) * front + .055 * np.exp(-((m.y / .36) ** 2 + ((m.z - .63) / .075) ** 2)) * front
    # lids: the slit with its lower lid, and the fold above
    t, slit = eye_lines(m.y)
    on = step(-.01, .13, t) * step(1.03, .86, t) * step(.5, .8, m.x)
    h = m.z - slit
    d = d - .050 * step(-.004, .018, h) * step(.30, .06, h) * on + .034 * np.exp(-((h + .022) / .026) ** 2) * on - .020 * np.exp(-((h + .085) / .035) ** 2) * on
    fold = slit + .12 + .165 * np.sin(np.pi * np.clip(t * .92 + .05, 0, 1))
    d = d + .032 * np.exp(-((m.z - fold) / .026) ** 2) * on
    # hair with its edge
    line = hairline(p)
    k = near(line - .02, .05)
    d = np.where(line < .08, d - k * .06, d)
    # the bump of wisdom, and the curls over both
    top = egg(p, (-.52, 0, 4.60), (1.06, 1.02, 1.03))
    d = join(d, top, .10)
    # the curl between the brows
    d = np.minimum(d, egg(m, (1.605, 0, 2.62), (.13, .125, .125)))
    # ears: long, with a rim, a hollow and a pierced lobe
    q = moved(m, (-.10, 1.50, 1.95), yaw=24, roll=-4)
    z = np.clip(q.z, -1.26, 1.26)
    w = np.interp(z, [-1.26, -1.18, -1.0, -.7, -.4, -.1, .3, .7, 1.0, 1.18, 1.26], [.08, .19, .245, .245, .25, .33, .45, .485, .40, .24, .06]).astype(F)
    mid = np.interp(z, [-1.26, -.6, 0, .6, 1.26], [.10, .08, .03, -.06, .02]).astype(F)
    lean = q.x - mid
    r = np.abs(lean) / w
    over = np.maximum(np.abs(q.z) - 1.26, 0)
    plate = np.sqrt(np.maximum((r - 1) * w * .85 + .10, 0) ** 2 + np.maximum(np.abs(q.y + .05 * r ** 2) - .03, 0) ** 2 + over ** 2) - .125
    out = step(-.02, .06, q.y)
    upper = step(-.40, .0, q.z) * step(1.20, .95, q.z)
    plate = plate + out * upper * (.095 * np.exp(-((r - .58) / .17) ** 2) + .05 * np.exp(-((lean - .06) / .13) ** 2) * np.exp(-((q.z - .02) / .22) ** 2))
    hole = np.hypot(lean / .075, (q.z + .80) / .25) - 1
    plate = -join(-plate, hole * .075, .04)
    d = join(d, plate, .10)
    # three rings of flesh on the neck come with the body
    return d


# ---------- the body: metres of 752 from the seat ----------
def folds(phase, s, deep, sharp=.62):
    """Pleats of a heavy robe: broad round ridges with narrow valleys between them. s: metres from one valley to the next."""
    k = (np.sin(np.pi * phase / s) ** 2 + .012) ** (sharp / 2)
    return deep * (k - .7)


def finger(p, pts, r):
    d = None
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        e = bone(p, a, b, r * (1 - .07 * i), r * (1 - .07 * (i + 1)))
        d = e if d is None else join(d, e, .05)
    return d


def right_hand(p):
    """Raised, the palm turned to the visitor, the middle finger a little forward. The origin is the wrist, x where the palm looks, y the figure's left, z up."""
    palm = egg(p, (.02, -.02, .92), (.40, .88, 1.02))
    d = join(palm, bone(p, (-.02, 0, -.5), (-.02, 0, .45), .60, .58), .28)
    d = join(d, egg(p, (.24, .48, .62), (.36, .42, .62)), .18)  # ball of the thumb (towards the middle)
    d = join(d, egg(p, (.20, -.50, .55), (.30, .34, .58)), .18)
    for y, z, lo, lean, r in ((.60, 1.55, 1.16, .02, .235), (.16, 1.70, 1.30, .36, .245), (-.28, 1.62, 1.20, .14, .235), (-.70, 1.42, .98, .03, .205)):
        a = (.06, y, z - .35)
        b = (.08 + lean * .25, y * 1.05, z + lo * .42)
        c = (.10 + lean * .85, y * 1.08, z + lo * .76)
        e = (.10 + lean * 1.5, y * 1.09, z + lo * 1.04)
        g = finger(p, (a, b, c, e), r)
        d = join(d, g, .07)
        n = moved(p, (.10 + lean * 1.45 - .17, y * 1.09, z + lo * .99))
        d = d + .02 * np.exp(-((n.y / .13) ** 2 + (n.z / .17) ** 2) ** 2) * step(.05, -.05, n.x)
        for q, w in ((.42, .5), (.76, .8)):
            d = d + .028 * np.exp(-(((p.z - z - lo * q) / .035) ** 2 + ((p.y - y * 1.06) / .22) ** 2)) * step(0, .12, p.x)
    d = join(d, finger(p, ((.18, .62, .55), (.26, .98, 1.02), (.27, 1.12, 1.44), (.24, 1.15, 1.80)), .25), .14)
    for z0, k, a in ((1.02, .34, .5), (1.27, .12, -.3)):  # lines of the palm
        d = d + .030 * np.exp(-((p.z - z0 - a * .28 * p.y - k * p.y ** 2 * .5) / .030) ** 2) * step(.62, .45, np.abs(p.y)) * step(.05, .2, p.x)
    return d


def left_hand(p):
    """Lying open: the origin is the wrist, x along the fingers, y the figure's left, z where the palm looks."""
    q = Points.__new__(Points)
    q.x, q.y, q.z = p.z, p.y, p.x  # the same hand: its palm up, its fingers forward; the thumb outside
    q.y = -q.y * 1.0
    q = moved(q, (0, 0, 0))
    r = Points.__new__(Points)
    r.x, r.y, r.z = q.x, -q.y, q.z
    return right_hand(r)


def body(p):
    m = Points.__new__(Points)
    m.x, m.y, m.z = p.x, np.abs(p.y), p.z
    # trunk
    d = egg(m, (-1.05, 0, 7.65), (2.05, 3.10, 2.75))
    d = join(d, egg(m, (-1.0, 0, 4.4), (2.10, 2.75, 3.0)), 1.0)
    d = join(d, egg(m, (-.75, 0, 2.2), (2.75, 3.6, 2.2)), 1.0)
    d = join(d, bone(m, (-1.15, .6, 9.35), (-1.15, 3.30, 8.75), 1.18, 1.18), .9)  # shoulders
    d = join(d, egg(m, (.18, 1.15, 7.65), (.95, 1.35, 1.15)), .8)  # breast
    d = join(d, egg(m, (.62, 0, 4.25), (.95, 1.75, 1.35)), .8)  # belly
    neck = bone(m, (-.88, 0, 9.0), (-.72, 0, 11.3), 1.28, 1.10)
    for z in (9.98, 10.36, 10.74):
        neck = neck + .045 * np.exp(-((m.z - z - .10 * (m.x + .7)) / .040) ** 2)
    skin = join(d, neck, .42)
    skin = skin + .035 * np.exp(-((m.z - (6.55 + .55 * (np.abs(m.y) - 1.15) ** 2 * .55)) / .06) ** 2) * step(.2, .8, m.x) * step(2.2, 1.7, m.y)  # under the breast
    # arms: the right one raised at the elbow, the left one laid to the knee; both inside wide sleeves
    ra = chain(p, [(-1.15, -3.55, 8.75, 1.16), (-.55, -4.15, 6.4, 1.02), (.15, -4.05, 4.95, .98), (1.75, -3.55, 5.55, .74), (2.35, -3.40, 6.05, .62)], k=.5)
    la = chain(p, [(-1.15, 3.55, 8.75, 1.16), (-.65, 4.20, 6.4, 1.02), (-.10, 4.20, 4.55, .98), (1.55, 3.85, 3.55, .76), (2.55, 3.65, 3.05, .60)], k=.5)
    # legs crossed: thighs, shins, the soles upon them
    thigh = bone(m, (-.9, 1.6, 1.45), (1.65, 4.55, 1.12), 1.75, 1.10)
    knee = egg(m, (1.75, 4.70, 1.08), (1.50, 1.42, 1.07))
    shin = bone(m, (2.1, 4.5, .98), (3.45, .3, 1.06), 1.02, .92)
    legs = join(join(thigh, knee, .6), shin, .55)
    legs = join(legs, egg(m, (2.3, 0, .95), (2.35, 2.9, .95)), .6)
    # the robe over all of it but breast, hands and neck
    cloth = join(join(join(d, ra, .55), la, .55) - .13, legs, .75)
    # its pleats
    az = np.arctan2(p.y, p.x + 1.0)
    left = step(-.6, 1.4, p.y + .10 * (p.z - 5))  # his left side: long falls from the shoulder
    r_arm = np.exp(-(np.maximum(ra - .2, 0) / .35) ** 2) * step(-2.7, -3.3, p.y)
    l_arm = np.exp(-(np.maximum(la - .2, 0) / .35) ** 2) * step(2.7, 3.3, p.y)
    trunk = step(1.9, 3.2, p.z)
    # in front: deep bows that hang from both shoulders and cross the belly
    bow = p.z + .33 * np.abs(p.y + .5) ** 1.35 * -1. + .12 * p.x
    f1 = folds(bow + .10 * wave(p, .5, 1.), .56, .115) * step(-.2, .7, p.x) * step(6.3, 5.2, p.z) * trunk
    f2 = folds(p.y * 1.25 + .28 * (p.z - 6) + .10 * wave(p, .6, 2.) + .3 * p.x, .60, .10) * step(-3.2, -2.2, p.x) * left * trunk * (1 - l_arm)
    bend_r = (p.z - 4.9) * .75 + (p.x - .1) * .85 + .35 * np.sin((p.y + 4) * .9)
    f3 = folds(bend_r + .1 * wave(p, .7, 3.), .50, .115) * r_arm * trunk
    bend_l = (p.z - 4.6) * 1.0 - (p.x) * .55 + .30 * np.sin((p.y - 4) * 1.1)
    f4 = folds(bend_l + .1 * wave(p, .7, 4.), .50, .115) * l_arm * trunk
    back = folds(p.y * .9 + .55 * p.z + .15 * wave(p, .4, 5.), .75, .09) * step(-1.6, -2.4, p.x) * trunk
    # over the legs: long bows from knee to knee, and round each knee
    ring = np.hypot((p.x + .6) * 1.02, np.abs(p.y) * .80)
    low = step(3.1, 2.2, p.z)
    f5 = folds(ring - .75 * p.z + .10 * wave(p, .6, 6.), .52, .125) * low * step(-.6, .8, p.x)
    side = folds(p.z * 1.0 + .10 * np.sin(az * 5), .42, .085) * low * step(.2, -1.0, p.x)
    cloth = cloth - (f1 * (1 - np.maximum(r_arm, l_arm)) + f2 * (1 - r_arm) + f3 + f4 + back + f5 + side)
    # the opening on the breast: a deep bow, its hem doubled, falling lower on his right
    c = .35
    open_ = np.hypot((p.y - .10 + .16 * (p.z - 8)) / 1.70, np.clip(p.z - 9.6, None, 0) / 3.55) - 1
    open_ = np.where(p.z > 9.6, np.abs(p.y) / (1.70 + .10 * (p.z - 9.6)) - 1, open_)
    open_ = open_ * 1.5
    nape = np.hypot(p.x + .85, p.y) - 1.70 - .10 * np.clip(p.z - 9.6, 0, 2)
    front = np.maximum(open_, -.85 - p.x)
    hole = np.minimum(front, np.maximum(nape, 9.2 - p.z + .4 * step(-.6, .4, p.x)))
    open_ = hole
    hem = np.exp(-((open_ - .11) / .085) ** 2) * .085 + np.exp(-((open_ - .34) / .060) ** 2) * .045
    cloth = cloth - hem
    cloth = np.maximum(cloth, -hole * .8)
    # the undergarment that covers the breast slantwise, with its band
    under = skin - .055
    slant = p.z - (6.75 + .42 * (p.y + .2) + .04 * p.y ** 2)
    under = under - .040 * np.exp(-((slant + .10) / .09) ** 2)
    under = np.maximum(under, slant)
    d2 = join(np.minimum(skin, under), cloth, .035)
    # wide mouths of the sleeves
    rs = moved(p, (1.75, -3.52, 5.55), pitch=38, yaw=8)
    lip = np.maximum(np.abs(np.hypot(rs.y / 1.02, (rs.z + .30) / 1.18) - 1) - .085, np.abs(rs.x + .32) - .50)
    d2 = join(d2, lip * .95, .10)
    fall = chain(p, [(1.55, -3.95, 4.9, .48), (1.35, -4.1, 3.6, .50), (1.0, -4.3, 2.4, .62)], k=.4) + folds(p.y * 1.4 + p.x * .9, .38, -.07)
    d2 = join(d2, fall, .22)
    ls = moved(p, (1.95, 3.76, 3.40), pitch=-24, yaw=-8)
    lip = np.maximum(np.abs(np.hypot(ls.y / 1.10, (ls.z + .12) / .92) - 1) - .085, np.abs(ls.x + .30) - .48)
    d2 = join(d2, lip * .9, .10)
    fall = chain(p, [(1.8, 4.65, 3.0, .40), (1.6, 5.05, 2.1, .52), (1.4, 5.3, 1.1, .60)], k=.4) + folds(p.x * 1.5 + p.y * .7, .38, -.07)
    d2 = join(d2, fall, .25)
    # hands and the sole of the right foot
    hr = moved(p, (2.38, -3.38, 6.05), yaw=6, pitch=-4)
    d2 = join(d2, right_hand(hr), .06)
    hl = moved(p, (2.45, 3.62, 3.02), yaw=-10, pitch=-13)
    d2 = join(d2, left_hand(hl), .06)
    ft = moved(p, (2.55, 1.35, 2.05), yaw=62, pitch=4, roll=16)
    foot = join(egg(ft, (.35, 0, 0), (1.28, .62, .34)), egg(ft, (-.95, .02, -.02), (.62, .48, .36)), .3)
    for i in range(5):
        foot = join(foot, bone(ft, (1.25, .46 - .22 * i, .02), (1.80 - .07 * abs(i - .5) * (1 if i else 0), .50 - .245 * i, .06), .165 if not i else .125, .15 if not i else .105), .06)
    d2 = join(d2, foot, .10)
    return np.maximum(d2, -p.z)


def whole(p, state, part=None):
    """The distance to the whole figure; part 'head' or 'body' where only that is asked for."""
    s = STATES[state]
    ky, kz = s['wide'] / 2.82, s['face'] / 4.74
    chin = s['tall'] - 5.69 * kz
    kb = chin / 10.16 if state == 'now' else 1.
    b = Points.__new__(Points)
    b.x, b.y, b.z = p.x, p.y, p.z / kb
    h = Points.__new__(Points)
    nod = .10
    x, z = p.x + .82, p.z - chin - .9
    h.x, h.y, h.z = (x * np.cos(nod) + 0 - z * np.sin(nod) - .02 - 0) / ky, p.y / ky, (z * np.cos(nod) + x * np.sin(nod)) / kz + .9
    if part == 'head':
        return head(h)
    if part == 'body':
        return body(b)
    return join(body(b), head(h), .12)


# ---------- pictures ----------
def noise3(q, f, seed=0):
    """Smooth noise between -1 and 1 at the points q (n, 3); f: how many swells to a metre."""
    g = np.random.default_rng(seed).standard_normal((32, 32, 32)).astype(F)
    g = ndimage.gaussian_filter(g, .8, mode='wrap')
    return ndimage.map_coordinates(g / g.std() / 2.2, (q * f % 32).T, order=1, mode='grid-wrap')


def rough(q, seed=0):
    return noise3(q, 1.1, seed) * .5 + noise3(q, 3.7, seed + 1) * .3 + noise3(q, 11, seed + 2) * .2


TIERS = [1.55, 3.3, 5.1, 6.9, 8.7, 10.3, 12.6]  # where one pour of bronze met the next: eight pours in three years; the heights are ours


def paint(state, part, q, n, open_):
    """Colour of the metal or clay, with what is a little rougher than the shape can hold: seams and patches (as a push along the normal)."""
    a, b, c = rough(q, 1), noise3(q, .7, 9), noise3(q, 24, 5)
    push = np.zeros(len(q), F)
    hollow = np.clip(1 - open_, 0, 1)
    if state == 'clay':
        rgb = np.array([184, 156, 122], F) * (1 + .10 * a + .06 * b + .05 * c)[:, None]
        damp = step(.1, .9, b + a * .6)[:, None]
        rgb = rgb * (1 - .22 * damp) + np.array([-6, 0, 6], F) * damp
        push += .010 * noise3(q, 6, 3) + .004 * c
        crack = np.abs(noise3(q, 1.6, 21) + .35 * noise3(q, 5, 22))
        k = step(.035, .008, crack) * step(.0, .5, noise3(q, .5, 23))
        push -= .020 * k
        rgb *= (1 - .45 * k)[:, None]
        rgb *= (1 - .30 * hollow)[:, None]
        return rgb, push
    if state == 'new':
        rgb = np.array([186, 126, 76], F) * (1 + .07 * a + .05 * c)[:, None]
        warm = step(-.3, .9, b + .4 * a)[:, None]
        rgb = rgb * (1 - warm * .28) + np.array([140, 108, 74], F) * warm * .28
        tarnish = step(.15, .9, noise3(q, .45, 31) + .5 * a)[:, None]
        rgb *= 1 - .22 * tarnish
        if part == 'body':
            for i, z in enumerate(TIERS):
                h = q[:, 2] - z - .05 * noise3(q * [1, 1, .1], .6, 40 + i)
                line = np.exp(-(h / .018) ** 2)
                push += -.012 * line + .010 * np.exp(-((h - .045) / .03) ** 2)
                rgb *= (1 - .38 * line)[:, None]
            cell = np.floor(np.stack([np.arctan2(q[:, 1], q[:, 0] + 1) * 4.2, q[:, 2] / .9], 1))
            r = np.modf(np.abs(np.sin(cell @ [12.9898, 78.233]) * 43758.5453))[0]
            u, v = np.arctan2(q[:, 1], q[:, 0] + 1) * 4.2 - cell[:, 0] - .5, q[:, 2] / .9 - cell[:, 1] - .5
            box = np.maximum(np.abs(u) / (.16 + .18 * r), np.abs(v) / (.12 + .15 * r))
            on = (r > .74) & (np.abs(q[:, 2]) > 0)
            patch = step(1.04, .98, box) * on  # places cast again and hammered in
            rim = np.exp(-((box - 1.03) / .035) ** 2) * on
            push -= .006 * rim
            rgb = rgb * (1 - .34 * rim)[:, None] * (1 + .13 * patch)[:, None]
        push += .0022 * noise3(q, 15, 8) + .0012 * c  # chisel and file
        if part == 'head':
            gold = np.array([255, 196, 92], F) * (1 + .035 * a + .02 * c)[:, None]
            k = (step(.03, -.01, hair_at(state, q)) * step(-.4, .2, noise3(q, 9, 70) + 1.2))[:, None]
            rgb = rgb * (1 - k) + gold * k
            red = (step(.78, 1.1, noise3(q, 5, 71) + .5 * noise3(q, 17, 72)) * k[:, 0])[:, None]
            rgb = rgb * (1 - .35 * red) + np.array([186, 126, 76], F) * .35 * red
        rgb *= (1 - .42 * hollow ** 1.4)[:, None]
        return rgb, push
    base = np.array([92, 84, 68], F) if part == 'body' else np.array([74, 70, 60], F)
    rgb = base * (1 + .16 * a + .12 * b + .06 * c)[:, None]
    green = step(.0, .9, noise3(q, .9, 51) + .5 * a)[:, None]
    rgb = rgb * (1 - .34 * green) + np.array([92, 108, 92], F) * .34 * green
    worn = step(.25, .9, noise3(q, .6, 52) + .6 * open_ - .25)[:, None]
    rgb = rgb * (1 - .28 * worn) + np.array([150, 122, 82], F) * .28 * worn
    dust = (step(.35, .9, n[:, 2]) * (.55 + .3 * a))[:, None]
    rgb = rgb * (1 - .55 * dust) + np.array([148, 142, 130], F) * .55 * dust
    if part == 'body':
        for i, z in enumerate(TIERS):
            h = q[:, 2] - z * .94 - .06 * noise3(q * [1, 1, .1], .6, 40 + i)
            line = np.exp(-(h / .02) ** 2)
            push -= .010 * line
            rgb *= (1 - .30 * line)[:, None]
    push += .003 * noise3(q, 12, 8) + .0015 * c
    rgb *= (1 - .45 * hollow ** 1.3)[:, None]
    return rgb, push


def hair_at(state, q):
    s = STATES[state]
    ky, kz = s['wide'] / 2.82, s['face'] / 4.74
    chin = s['tall'] - 5.69 * kz
    p, h, nod = Points(q), Points.__new__(Points), .10
    x, z = p.x + .82, p.z - chin - .9
    h.x, h.y, h.z = (x * np.cos(nod) - z * np.sin(nod) - .02) / ky, p.y / ky, (z * np.cos(nod) + x * np.sin(nod)) / kz + .9
    return -hairline(h) if False else np.where(hairline(h) < .0, .1, -.1).astype(F)


def field(state, part):
    return lambda q: np.asarray(whole(Points(q), state, part)).reshape(-1).astype(F)


def slope(f, q, e):
    o = np.eye(3, dtype=F) * e
    g = np.stack([f(q + o[i]) - f(q - o[i]) for i in range(3)], 1) / (2 * e)
    return g


SIZE = {'head': (30000, .024), 'body': (56000, .045)}


def make(folder, state, part, px=2048):
    import fast_simplification
    import xatlas
    from skimage.measure import marching_cubes
    from sculpt import compact, occlusion
    most, st = SIZE[part]
    s = STATES[state]
    lo, hi = ((-3.2, -2.3, s['tall'] - 6.6), (2., 2.3, s['tall'] + .2)) if part == 'head' else ((-3.8, -6.6, -.06), (5.8, 6.6, 12.1))
    if state == 'clay' and part == 'body':
        lo = (-3.8, -6.6, 5.0)
        most = 34000
    f, other = field(state, part), field(state, 'body' if part == 'head' else 'head')
    d = np.concatenate([np.broadcast_to(np.asarray(whole(g, state, part)), g.shape).astype(F)[(0 if i == 0 else 1):] for i, g in enumerate(slabs(lo, hi, st))])
    v, t, _, _ = marching_cubes(d, 0., spacing=(st,) * 3)
    v = (v + np.array(lo)).astype(F)
    t = t[:, ::-1].astype(np.int32)
    v, t = fast_simplification.simplify(v, t, target_count=int(most * 1.25), agg=3)
    mid = v[t].mean(1)
    keep = other(mid) > -.10
    if state == 'clay' and part == 'body':
        keep &= mid[:, 2] > 5.02
    else:
        keep &= mid[:, 2] > -.02
    v, t = compact(np.asarray(v, F), np.asarray(t[keep], np.int32))
    n = slope(f, v, .02)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    if (np.einsum('ij,ij->i', np.cross(b - a, c - a), n[t[:, 0]]) > 0).mean() < .5:
        t = t[:, ::-1].copy()
    at = xatlas.Atlas()
    at.add_mesh(v, t.astype(np.uint32), n)
    co, po = xatlas.ChartOptions(), xatlas.PackOptions()
    co.max_cost, co.normal_deviation_weight = 6., 1.4
    po.resolution, po.padding, po.bilinear = px, 5, True
    at.generate(co, po)
    vm, idx, uv = at[0]
    uv = uv.astype(F) * (max(at.width, at.height) and 1.)
    print(state, part, len(t), 'charts', at.chart_count, at.width, at.height, flush=True)
    uv = uv * np.array([at.width, at.height], F) / max(at.width, at.height)
    V, N = v[vm], n[vm]
    # which spot of the shape every dot of the picture shows
    pos, on = np.zeros((px, px, 3), F), np.zeros((px, px), bool)
    for tri in idx:
        q = uv[tri] * px
        l, h = np.maximum(np.floor(q.min(0) - 1).astype(int), 0), np.minimum(np.ceil(q.max(0) + 1).astype(int), px)
        e1, e2 = q[1] - q[0], q[2] - q[0]
        det = e1[0] * e2[1] - e1[1] * e2[0]
        if abs(det) < 1e-9:
            continue
        X, Y = np.meshgrid(np.arange(l[0], h[0]) + .5 - q[0, 0], np.arange(l[1], h[1]) + .5 - q[0, 1])
        u, w = (X * e2[1] - Y * e2[0]) / det, (Y * e1[0] - X * e1[1]) / det
        i = (u >= -.02) & (w >= -.02) & (u + w <= 1.02)
        p = V[tri]
        pos[l[1]:h[1], l[0]:h[0]][i] = p[0] + u[i][:, None] * (p[1] - p[0]) + w[i][:, None] * (p[2] - p[0])
        on[l[1]:h[1], l[0]:h[0]] |= i
    ys, xs = np.nonzero(on)
    q, out_c, out_n = pos[ys, xs], np.zeros((len(ys), 3), F), np.zeros((len(ys), 3), F)
    scale = np.sqrt(np.linalg.norm(np.cross(b - a, c - a), axis=1).sum() / 2 / max(on.sum(), 1))  # metres to a dot
    fine = max(scale, .004)
    for k in range(0, len(q), 400000):
        p = q[k:k + 400000].copy()
        for _ in range(3):
            g = slope(f, p, .01)
            p -= g * np.clip(f(p) / np.maximum((g * g).sum(1), .05), -.06, .06)[:, None]
        g = slope(f, p, fine)
        m = g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9)
        sky = np.clip(.5 + .5 * f(p + m * .30) / .30, 0, 1) * .5 + np.clip(f(p + m * .10) / .10, 0, 1) * .5  # how far the shape stands away: hollows are darker
        rgb, push = paint(state, part, p, m, sky)
        e = fine * 1.2
        dp = np.stack([paint(state, part, p + np.eye(3, dtype=F)[i] * e, m, sky)[1] - push for i in range(3)], 1) / e
        dp -= (dp * m).sum(1, keepdims=True) * m
        m = m - dp
        out_c[k:k + 400000], out_n[k:k + 400000] = rgb, m / (np.linalg.norm(m, axis=1, keepdims=True) + 1e-9)
    col, nor = np.zeros((px, px, 3), F), np.zeros((px, px, 3), F)
    col[ys, xs], nor[ys, xs] = out_c, out_n[:, [1, 2, 0]]
    i = tuple(ndimage.distance_transform_edt(~on, return_distances=False, return_indices=True))
    name = f'buddha-{state}-{part}'
    os.makedirs(folder, exist_ok=True)
    Image.fromarray(np.clip(col[i], 0, 255).astype(np.uint8)).save(f'{folder}/{name}-colour.webp', quality=95)
    Image.fromarray(np.clip(nor[i] * 127.5 + 127.5, 0, 255).astype(np.uint8)).save(f'{folder}/{name}-normal.png')
    np.savez(f'{folder}/{name}.npz', p=V[:, [1, 2, 0]], n=N[:, [1, 2, 0]], uv=uv, i=idx.astype(np.uint32))


def slabs(lo, hi, st, n=40):
    """The grid in slices, so that it needs little memory."""
    k = int(np.ceil((hi[0] - lo[0]) / st)) + 1
    for i in range(0, k, n):
        a = lo[0] + max(i - 1, 0) * st if i else lo[0]
        yield Grid((a, lo[1], lo[2]), (lo[0] + (min(i + n, k) - 1) * st - st * .5, hi[1], hi[2]), st)


def curls(state):
    """Where the curls of the hair sit, each cast by itself and set on the head: place and direction in metres of the whole figure."""
    s, gap, out = STATES[state], ROW[state], []
    ky, kz = s['wide'] / 2.82, s['face'] / 4.74
    chin, nod = s['tall'] - 5.69 * kz, .10

    def world(h):
        a, z = h[:, 0] * ky + .02, (h[:, 2] - .9) * kz
        return np.stack([a * np.cos(nod) + z * np.sin(nod) - .82, h[:, 1] * ky, z * np.cos(nod) - a * np.sin(nod) + chin + .9], 1).astype(F)
    for which, (c, big) in enumerate(DOMES):
        for row in range(0, int(np.pi * big / gap)):
            lat = row * gap / big
            n = max(int(round(2 * np.pi * np.sin(lat) * big / (gap * .98))), 1)
            a = (np.arange(n) + .5 * (row % 2)) / n * 2 * np.pi
            d = np.stack([np.sin(lat) * np.cos(a), np.sin(lat) * np.sin(a), np.full(n, np.cos(lat))], 1)
            h = np.array(c) + d * big * 1.35
            for _ in range(40):
                h = h - d * np.asarray(head(Points(h.astype(F)))).reshape(-1)[:, None] * .7
            g = slope(lambda q: np.asarray(head(Points(q))).reshape(-1).astype(F), h.astype(F), .05)
            g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9
            top = np.asarray(egg(Points(h.astype(F)), (-.52, 0, 4.60), (1.06, 1.02, 1.03))).reshape(-1)
            ok = (hairline(Points(h)) < -.04) & (np.abs(np.asarray(head(Points(h.astype(F))))) < .02)
            ok &= (top < .10) if which else (top > .16)
            w, w2 = world(h[ok]), world(h[ok] + g[ok] * .1)
            m = (w2 - w) / np.linalg.norm(w2 - w, axis=1, keepdims=True)
            out += np.concatenate([w, m], 1).tolist()
    keep = []
    for q in out:  # no curl inside another or behind the ear
        if all(np.hypot(np.hypot(q[0] - p[0], q[1] - p[1]), q[2] - p[2]) > gap * .72 for p in keep):
            keep.append(q)
    return [[round(v, 3) for v in q] for q in keep]


def model(folder, names):
    """One plain glTF file for pieces.py, y up, the figure looking to +z (south)."""
    import struct
    js, chunks, off = dict(asset=dict(version='2.0', generator='Chronoglobe'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[], buffers=[]), [], 0
    for name in names:
        z, at = np.load(f'{folder}/{name}.npz'), {}
        for k, key, ty in (('POSITION', 'p', 'VEC3'), ('NORMAL', 'n', 'VEC3'), ('TEXCOORD_0', 'uv', 'VEC2'), ('i', 'i', 'SCALAR')):
            v = z[key].astype(np.uint32 if k == 'i' else F)
            v = v.reshape(-1) if k == 'i' else v
            js['bufferViews'].append(dict(buffer=0, byteOffset=off, byteLength=v.nbytes))
            js['accessors'].append(dict(bufferView=len(js['bufferViews']) - 1, componentType=5125 if k == 'i' else 5126, count=len(v), type=ty, **(dict(min=v.min(0).tolist(), max=v.max(0).tolist()) if k == 'POSITION' else {})))
            at[k] = len(js['accessors']) - 1
            chunks.append(v.tobytes())
            off += v.nbytes
        i = at.pop('i')
        js['meshes'].append(dict(name=name, primitives=[dict(attributes=at, indices=i)]))
        js['nodes'].append(dict(name=name, mesh=len(js['meshes']) - 1))
        js['scenes'][0]['nodes'].append(len(js['nodes']) - 1)
    js['buffers'].append(dict(byteLength=off))
    J, B = json.dumps(js).encode(), b''.join(chunks)
    J += b' ' * (-len(J) % 4)
    open(f'{folder}/model.glb', 'wb').write(struct.pack('<4sIIII', b'glTF', 2, 28 + len(J) + len(B), len(J), 0x4E4F534A) + J + struct.pack('<II', len(B), 0x004E4942) + B)


if __name__ == '__main__':
    out, todo = sys.argv[1], sys.argv[2:] or ['clay', 'new', 'now']
    if todo == ['curls']:
        json.dump({'_doc': 'Written by buddha.py. Do not edit. Curls of the hair: x, y, z and the way each looks, in the axes of buddha.py.', 'size': ROW, **{k_: curls(k_) for k_ in ('new', 'now')}}, open(os.path.join(HERE, 'curls.json'), 'w'), separators=(',', ':'))
        sys.exit()
    for st_ in todo:
        st_, _, only_ = st_.partition(':')
        for part_ in [only_] if only_ else ('head', 'body'):
            make(f'{out}/{st_}', st_, part_)
        if all(os.path.exists(f'{out}/{st_}/buddha-{st_}-{p_}.npz') for p_ in ('head', 'body')):
            model(f'{out}/{st_}', [f'buddha-{st_}-{p_}' for p_ in ('head', 'body')])
