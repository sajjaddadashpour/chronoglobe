#!/usr/bin/env python3
"""The great seated Buddha of Wat Phanan Choeng, sculpted in code from its two measures: about 19.2 m high with the flame and 14.2 m from knee to knee.

    python3 -m pip install numpy scipy pillow scikit-image fast-simplification embreex xatlas
    python3 tools/places/ayutthaya/buddha.py <folder> [gilt first scarred]     # then tools/places/pieces.py ayutthaya <folder>/<state>

Three states: 'gilt' (1685 and today), 'first' (1324: white stucco with the gold half laid on, our guess) and 'scarred' (1767: smoke and gold lost, our guess).
The pose is the one of the real figure: the right hand hangs over the shin and touches the earth, the left lies open in the lap. It is no copy: nothing is traced from a
photograph, a scan or a drawing. The features follow the common rules of Ayutthaya sculpture (oval face, arched brows that run into the nose, a narrow band under the
hair, a flame on the crown, a sash over the left shoulder) and are ours. x is the way the figure looks, y its left, z up from the seat, in metres.
The cutting into triangles and the pictures come from the workshop of todaiji/buddha.py.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('workshop', os.path.join(HERE, '..', 'todaiji', 'buddha.py'))
W = importlib.util.module_from_spec(_s)
_s.loader.exec_module(W)
F, Points, bone, chain, cut, egg, join, moved, step, noise3, rough = W.F, W.Points, W.bone, W.chain, W.cut, W.egg, W.join, W.moved, W.step, W.noise3, W.rough
TALL, CHIN = 19.2, 11.75  # to the tip of the flame; the point of the chin


from scipy.interpolate import PchipInterpolator  # noqa: E402
_Z = np.linspace(-.1, 2.75, 90)
_R = PchipInterpolator([-.1, .10, .34, .62, .95, 1.5, 2.1, 2.6, 2.75], [.50, .44, .28, .40, .44, .31, .16, .05, .015])(_Z)


def of(x, y, z):
    p = Points.__new__(Points)
    p.x, p.y, p.z = x, y, z
    return p


def hairline(p):
    """Below 0 on the hair: a shallow bow over the brow with a soft point in the middle, down before the ears and round the nape."""
    a = np.abs(np.arctan2(p.y, p.x + .55))
    return 2.98 - .10 * np.exp(-(a / .16) ** 2) + .07 * np.sin(np.clip(a / .9, 0, 1) * np.pi) - 1.25 * step(.72, 1.25, a) - .75 * step(1.4, 2.3, a) - p.z


def head(p):
    """Metres from the point of the chin; the face is a long oval, 3.0 m from chin to hair."""
    m = of(p.x, np.abs(p.y), p.z)
    d = join(egg(m, (.02, 0, 1.75), (1.45, 1.27, 1.90)), egg(m, (.12, 0, .86), (1.20, 1.02, .92)), .5)
    d = join(d, egg(m, (-.48, 0, 2.72), (1.62, 1.46, 1.48)), .35)
    d = join(d, egg(m, (.80, .60, 1.22), (.56, .52, .66)), .42)  # cheeks
    d = join(d, egg(m, (1.00, 0, .30), (.36, .40, .28)), .32)  # chin
    d = join(d, egg(m, (.86, 0, 2.52), (.58, .84, .62)), .45)  # forehead
    d = d + .15 * np.exp(-(((m.y - .42) / .28) ** 2 + ((m.z - 1.98) / .17) ** 2)) * step(.2, .9, m.x) + .09 * np.exp(-(((m.y - .88) / .30) ** 2 + ((m.z - 1.98) / .15) ** 2)) * step(.1, .6, m.x)
    d = join(d, egg(m, (.98, .60, 1.80), (.42, .46, .25)), .12)  # the eye under its heavy lid
    # brows: one line that springs from the nose, arches high and falls to the temple
    t = np.clip((m.y - .05) / 1.12, 0, 1)
    brow = 2.02 + .42 * np.sin(np.pi * np.clip(t * .78 + .12, 0, 1)) - .20 * t ** 2.5
    on = step(.02, .12, m.y) * step(1.24, 1.0, m.y) * step(.1, .6, m.x)
    d = d - .060 * np.exp(-((m.z - brow) / .045) ** 2) * on - .030 * step(.0, .10, m.z - brow) * step(.42, .08, m.z - brow) * on
    # a long, slightly hooked nose with fine wings
    nose = chain(m, [(1.36, 0, 2.20, .085), (1.55, 0, 1.78, .105), (1.76, 0, 1.40, .140), (1.74, 0, 1.25, .140)], k=.10)
    nose = join(nose, egg(m, (1.50, .165, 1.235), (.20, .125, .120)), .08)
    d = cut(join(d, nose, .11), egg(m, (1.60, .10, 1.125), (.11, .045, .060)), .025)
    # the mouth: wide and thin, its corners lifted
    ly = m.y / .47
    line = .800 + .085 * ly ** 2 - .030 * np.exp(-(m.y / .06) ** 2)
    front = step(.6, 1.0, m.x)
    d = join(d, egg(m, (1.02, 0, .82), (.32, .54, .32)), .2)
    up = np.exp(-((m.z - line - .080 + .050 * ly ** 2) / .060) ** 2) * step(1.08, .5, ly)
    lo = np.exp(-((m.z - line + .095 - .060 * ly ** 2) / .075) ** 2) * step(1.0, .35, ly)
    d = d - (.070 * up + .095 * lo) * front + .050 * np.exp(-((m.z - line) / .018) ** 2) * step(1.12, .85, ly) * front
    d = d - .008 * np.exp(-((m.z - line - .150 + .05 * ly ** 2) / .018) ** 2) * step(1.1, .9, ly) * front  # the fine edge round the lips
    d = d + .040 * np.exp(-((m.y / .045) ** 2 + ((m.z - 1.02) / .075) ** 2)) * front + .05 * np.exp(-(((m.y - .54) / .07) ** 2 + ((m.z - .90) / .07) ** 2)) * front + .05 * np.exp(-((m.y / .32) ** 2 + ((m.z - .52) / .065) ** 2)) * front
    # lowered lids: the slit is a shallow wave
    t = np.clip((m.y - .17) / .92, 0, 1)
    slit = 1.735 + .11 * t ** 1.3 - .060 * np.sin(np.pi * t) + .020 * np.sin(2 * np.pi * t)
    h, on = m.z - slit, step(-.01, .13, t) * step(1.03, .88, t) * step(.35, .65, m.x)
    d = d - .050 * step(-.004, .016, h) * step(.27, .05, h) * on + .036 * np.exp(-((h + .020) / .022) ** 2) * on - .018 * np.exp(-((h + .075) / .03) ** 2) * on
    d = d + .030 * np.exp(-((m.z - slit - .10 - .17 * np.sin(np.pi * np.clip(t * .92 + .05, 0, 1))) / .022) ** 2) * on
    # hair of small curls with a plain band at its edge, the bump of wisdom and the flame
    e = hairline(p)
    bump = egg(p, (-.55, 0, 4.02), (.94, .92, .80))
    k = W.near(e - .01, .05)
    d = np.where(e < .10, d - k * .055, d) - .050 * np.exp(-((e + .07) / .060) ** 4)
    d = join(d, bump, .10)
    az = np.arctan2(p.y, p.x + .52)
    lat = np.where(p.z < 3.55, p.z * 1.0, 3.55 + (p.z - 3.55) * 1.05)
    row = np.floor(lat / .165)
    rad = np.hypot(p.x + .52, p.y)
    n = np.maximum(np.round(2 * np.pi * np.maximum(rad, .2) / .165), 6)
    u = az * n / (2 * np.pi) + .5 * np.mod(row, 2)
    c = np.hypot(u - np.floor(u) - .5, lat / .165 - row - .5)
    d = d - np.where((e < -.17) & (p.z < 4.72), .070 * np.clip(1 - (c / .5) ** 2, 0, 1), 0)
    z = p.z - 4.70  # the flame: a tongue with a spine, ribbed like a leaf
    r = np.interp(np.clip(z, -.1, 2.75), _Z, _R).astype(F)
    q = np.hypot(p.x + .56 - .08 * np.sin(np.clip(z, 0, 2.7) * 1.9), p.y * 1.0)
    rib = .045 * np.abs(np.sin(np.arctan2(p.y, p.x + .56) * 4 + 1.2 * np.clip(z, 0, 2.6))) * step(.4, .7, z) * step(2.6, 1.6, z)
    d = np.minimum(d, np.maximum((q - r + rib) * .8, np.maximum(-.15 - z, z - 2.75)))
    # ears: long and slender, the lobe drawn out and turned a little forward
    q = moved(m, (-.20, 1.27, 1.62), yaw=20, roll=-5)
    z = np.clip(q.z, -1.42, 1.18)
    w = np.interp(z, [-1.42, -1.3, -1.05, -.6, -.2, .3, .7, 1.0, 1.18], [.05, .13, .17, .165, .21, .36, .42, .30, .05]).astype(F)
    lean = q.x - np.interp(z, [-1.42, -.6, .1, .6, 1.18], [.20, .07, .02, -.05, -.10]).astype(F)
    r, over = np.abs(lean) / w, np.maximum(np.abs(q.z + .12) - 1.30, 0)
    plate = np.sqrt(np.maximum((r - 1) * w * .85 + .09, 0) ** 2 + np.maximum(np.abs(q.y) - .03, 0) ** 2 + over ** 2) - .105
    plate = plate + step(-.02, .05, q.y) * step(-.35, .0, q.z) * step(1.1, .9, q.z) * (.085 * np.exp(-((r - .55) / .17) ** 2) + .045 * np.exp(-((lean - .05) / .11) ** 2 - ((q.z - .0) / .2) ** 2))
    plate = -join(-plate, (np.hypot(lean / .050, (q.z + .88) / .30) - 1) * .05, .03)
    return join(d, plate, .08)


def limb(p, pts, n=26):
    """One smooth limb through points (x, y, z, r): no joints show."""
    a = np.array(pts, float)
    t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(a[:, :3], axis=0), axis=1))])
    q = PchipInterpolator(t, a)(np.linspace(0, t[-1], n))
    d = None
    for u, v in zip(q, q[1:]):
        e = bone(p, tuple(u[:3]), tuple(v[:3]), u[3], v[3])
        d = e if d is None else np.minimum(d, e)
    return d


def finger(p, pts, r):
    d = None
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        e = bone(p, a, b, r * (1 - .07 * i), r * (1 - .07 * (i + 1)))
        d = e if d is None else join(d, e, .012)
    return d


def hand(p, curl, thumb=1.0):
    """A long hand, its four fingers of almost one length, as Ayutthaya sculptors liked it. The wrist is the origin, x where the palm looks, y to the thumb, z along the fingers."""
    d = join(egg(p, (0, 0, .78), (.30, .72, .92)), bone(p, (0, 0, -.5), (0, 0, .35), .50, .50), .26)
    for i, y in enumerate((.50, .165, -.17, -.49)):
        at, a, lo = np.array([-.02, y, 1.35]), 0., .0
        pts = [tuple(at)]
        for j, s in enumerate((.66, .62, .56)):
            a += curl[j]
            at = at + s * (1 - .03 * i * (i > 1)) * np.array([np.sin(a), .015 * (1.5 - i), np.cos(a)])
            pts.append(tuple(at))
        d = join(d, finger(p, pts, .215 - .010 * i), .05)
    th = finger(p, ((.08, .52, .30), (.16, .86, .78), (.16, .98, 1.22), (.12, 1.00, 1.66)), .215)
    return join(d, th, .12) if thumb else d


SEAM = (.22, .47)  # the sash lies between these, metres to his left of the line from shoulder to waist


def body(p):
    m = of(p.x, np.sqrt(p.y ** 2 + .09), p.z)
    # a broad breast, a narrow waist
    d = egg(m, (-1.05, 0, 8.15), (1.72, 2.86, 2.50))
    d = join(d, egg(m, (-.95, 0, 5.0), (1.50, 2.02, 2.5)), .95)
    d = join(d, egg(m, (-.75, 0, 2.3), (2.3, 3.0, 1.9)), .9)
    d = join(d, bone(m, (-1.15, .5, 10.0), (-1.20, 2.95, 9.45), .92, 1.00), .85)
    d = join(d, egg(m, (.02, 1.08, 8.25), (.80, 1.25, 1.10)), .8)
    d = join(d, egg(m, (.25, 0, 4.9), (.78, 1.35, 1.25)), .7)
    neck = bone(m, (-.85, 0, 9.9), (-.72, 0, 12.7), 1.06, .96)
    for z in (11.02, 11.34, 11.66):
        neck = neck + .050 * np.exp(-((m.z - z - .10 * (m.x + .7)) / .035) ** 2)
    d = join(d, neck, .40)
    d = d - .09 * np.exp(-(((m.y - 1.35) / .11) ** 2 + ((m.z - 8.05) / .11) ** 2)) * step(.2, .7, p.x) * (p.y < 0)
    d = d + .10 * np.exp(-((m.y / .15) ** 2 + ((m.z - 4.75) / .15) ** 2)) * step(.2, .7, p.x)
    # legs: folded, the right shin upon the left; flat and very wide
    left = join(bone(p, (-.9, 1.6, 1.25), (1.1, 5.55, .98), 1.50, 1.00), egg(p, (1.05, 5.95, .95), (1.25, 1.15, .95)), .5)
    left = join(left, limb(p, [(1.5, 5.6, .82, .84), (2.45, 1.5, .76, .78), (2.35, -2.6, .70, .72), (1.5, -5.2, .62, .6)]), .45)
    right = join(bone(p, (-.9, -1.6, 1.35), (1.1, -5.55, 1.10), 1.50, 1.05), egg(p, (1.05, -5.95, 1.06), (1.25, 1.15, 1.02)), .5)
    right = join(right, bone(p, (1.45, -5.6, 1.35), (2.35, 2.9, 1.95), .88, .62), .45)
    legs = join(join(left, right, .22), egg(m, (.9, 0, .8), (2.1, 3.4, .8)), .4)
    ft = moved(p, (2.18, 3.25, 2.16), yaw=78, pitch=3, roll=18)
    foot = join(egg(ft, (.35, 0, 0), (1.10, .46, .27)), egg(ft, (-.7, .02, -.02), (.6, .42, .30)), .3)
    for i in range(5):
        foot = join(foot, bone(ft, (1.10, .33 - .165 * i, .02), (1.62 - .02 * i, .35 - .172 * i, .03), .105, .085), .05)
    legs = join(legs, foot, .09)
    # the robe lies so close that only its edges are seen: over both shins, and from the left shoulder down
    hem = np.exp(-((np.abs(p.y) - (4.0 + .25 * p.x) + 30 * (p.z > 3.0)) / .05) ** 2) * 0
    legs = legs - hem
    d = join(d, legs, .55)
    ra = limb(p, [(-1.20, -2.95, 9.45, .98), (-1.10, -3.72, 7.9, .84), (-.85, -4.10, 6.4, .74), (-.45, -4.25, 5.1, .70), (.15, -4.20, 4.25, .64), (.9, -4.08, 3.5, .55), (1.55, -3.95, 2.95, .47)])
    la = limb(p, [(-1.20, 2.95, 9.45, .98), (-1.15, 3.72, 7.9, .84), (-1.0, 4.15, 6.4, .74), (-.62, 4.20, 5.0, .71), (.05, 3.60, 4.25, .64), (.8, 2.65, 3.6, .54), (1.35, 1.80, 3.22, .46)])
    d = join(join(d, ra, .42), la, .42)
    # the robe's upper edge: from the left shoulder under the right breast; the bare side is a little lower
    s = (p.y + .55) * .72 - (p.z - 8.3) * .42 + .10 * p.x  # grows towards his left
    robe = step(-.03, .03, s) * step(3.9, 4.5, p.z)
    d = d - .055 * robe - .045 * np.exp(-((s - .07) / .055) ** 2) * step(3.9, 4.5, p.z)
    # the folded sash on his left shoulder, falling to the waist in front and behind, its end cut like a swallow's tail
    y0 = 1.72 - .050 * (p.z - 9.5)
    low = 4.55 + .40 * np.abs(p.y - y0) / .55
    on = step(.62, .56, np.abs(p.y - y0)) * step(low - .04, low + .04, p.z) * step(-3.4, -3.2, p.x) * step(11, 10.6, p.z)
    d = d - .10 * on - .035 * on * (np.exp(-((np.abs(p.y - y0) - .48) / .05) ** 2) + np.exp(-((np.abs(p.y - y0) - .16) / .035) ** 2))
    # a hem over each ankle and the folded end in front of the seat
    fan = np.hypot((p.x - 2.0) * .55, p.y * .62)
    d = d - .045 * np.exp(-((fan - 1.55) / .06) ** 2) * step(.95, .55, p.z) * step(1.6, 2.4, p.x)
    d = d - .040 * np.exp(-((np.abs(p.y + .2) - 4.55 + .5 * (p.x - 1)) / .05) ** 2) * step(3.0, 2.4, p.z) * step(.4, .9, p.x)
    # hands: the right one over the shin, its fingers to the earth; the left one open in the lap
    palm = egg(moved(p, (2.30, -3.97, 2.62), pitch=-30), (0, 0, 0), (1.05, .74, .34))
    hand_r = None
    for i, y in enumerate((-4.58, -4.16, -3.75, -3.36)):
        e = limb(p, [(2.45, y * .6 - 1.59, 2.62, .26), (3.02, y, 2.16, .245), (3.24, y * 1.0, 1.50, .215), (3.30, y * .99 - .04, .85, .195), (3.26, y * .985 - .06, .28, .165)], 16)
        hand_r = e if hand_r is None else join(hand_r, e, .05)
    d = join(d, join(palm, hand_r, .16), .06)
    d = join(d, limb(p, [(1.85, -3.52, 2.85, .27), (2.45, -3.02, 2.58, .25), (2.98, -2.84, 2.08, .215), (3.20, -2.86, 1.50, .17)], 14), .10)
    hl = moved(p, (1.42, 1.62, 3.16), yaw=-84)
    d = join(d, hand(of(hl.z, -hl.y, hl.x), (.06, .08, .06)), .05)
    return np.maximum(d, -p.z)


def whole(p, state, part=None):
    nod = .11
    x, z = p.x + .75, p.z - CHIN - .9
    h = of(x * np.cos(nod) - z * np.sin(nod), p.y, z * np.cos(nod) + x * np.sin(nod) + .9)
    if part == 'head':
        return head(h)
    if part == 'body':
        return body(p)
    return join(body(p), head(h), .12)


def paint(state, part, q, n, open_):
    a, b, c = rough(q, 1), noise3(q, .7, 9), noise3(q, 24, 5)
    hollow = np.clip(1 - open_, 0, 1)
    # leaf upon leaf, each about a hand wide on so large a figure, laid by many people: the seams show as a fine net
    cell = np.stack([np.arctan2(q[:, 1], q[:, 0] + 1) * 5.2, q[:, 2], np.where(np.abs(n[:, 2]) > .7, q[:, 0], 0)], 1) / .34
    f = np.abs(cell - np.round(cell) + .06 * noise3(q, 2.1, 77)[:, None])
    seam = np.exp(-((.5 - f.max(1)) / .035) ** 2) * (.5 + .5 * b)
    tone = np.sin(np.floor(cell + .5) @ np.array([12.9898, 78.233, 37.719])) * .5
    gold = np.array([255, 190, 84], F) * (1 + .055 * a + .045 * tone + .02 * c)[:, None] * (1 - .10 * np.clip(seam, 0, 1))[:, None]
    warm = np.array([214, 128, 48], F)
    gold = gold * (1 - .55 * hollow[:, None] ** 1.3) + warm * .55 * .62 * hollow[:, None] ** 1.3
    push = .0016 * noise3(q, 9, 3) + .0008 * c - .0012 * np.clip(seam, 0, 1) + .006 * noise3(q, 1.1, 14)  # stucco laid by hand
    lacquer, lime = np.array([96, 38, 26], F) * (1 + .15 * a)[:, None], np.array([236, 226, 206], F) * (1 + .05 * a + .04 * b)[:, None]
    if state == 'gilt':
        k = (step(1.05, 1.5, noise3(q, 3.1, 71) + .5 * noise3(q, 13, 72)))[:, None]
        return gold * (1 - .5 * k) + lacquer * .5 * k, push
    if state == 'first':  # gold down to the breast, red-brown lacquer under it, white stucco below
        edge = q[:, 2] - 8.6 - .7 * b - .25 * noise3(q, 2.6, 33) - 1.1 * (q[:, 1] < 0)
        g, l = step(-.02, .02, edge + .12 * (tone > .2)), step(-1.25, -1.20, edge)
        rgb = lime * (1 - .35 * hollow[:, None])
        rgb = rgb * (1 - l)[:, None] + lacquer * l[:, None]
        return rgb * (1 - g)[:, None] + gold * g[:, None], push + .003 * (1 - l) * noise3(q, 6, 4)
    soot = step(-.5, .9, .30 * n[:, 2] * -1 + .07 * (q[:, 2] - 8) + .7 * b + .5 * a)[:, None]
    lost = step(.35, .55, noise3(q, .55, 51) + .55 * noise3(q, 1.9, 52) + .2 * noise3(q, 7, 53))
    rgb = gold * .86
    bare = lime * .82 * (1 - .5 * hollow[:, None])
    rgb = rgb * (1 - lost)[:, None] + bare * lost[:, None]
    brick = step(.95, 1.05, noise3(q, .5, 61) + .6 * noise3(q, 1.6, 62))
    rgb = rgb * (1 - brick)[:, None] + np.array([150, 92, 66], F) * (1 + .2 * a)[:, None] * brick[:, None]
    push = push - .02 * lost - .05 * brick
    return rgb * (1 - .74 * soot) + np.array([40, 33, 28], F) * .74 * soot, push


W.STATES = {k: dict(tall=TALL, wide=2.82, face=4.74) for k in ('gilt', 'first', 'scarred')}
W.whole, W.paint, W.head, W.body, W.hairline = whole, paint, head, body, hairline
W.SIZE = {'head': (34000, .026), 'body': (56000, .050)}


def box_of(part):
    return ((-2.9, -2.1, CHIN - .8), (1.7, 2.1, TALL + .2)) if part == 'head' else ((-3.6, -7.6, -.06), (5.2, 7.6, 13.0))


_make = W.make


def make(folder, state, part, px=2048):
    """The workshop's own make, with our box round each part."""
    src = W.slabs
    W.slabs = lambda lo, hi, st, n=40: src(*box_of(part), st, n)
    real = W.marching if hasattr(W, 'marching') else None
    import skimage.measure as sk
    keep, lo = sk.marching_cubes, box_of(part)[0]
    wrong = (-3.2, -2.3, TALL - 6.6) if part == 'head' else (-3.8, -6.6, -.06)

    def shifted(d, level, spacing):
        v, t, n, w = keep(d, level, spacing=spacing)
        return v + np.array(lo) - np.array(wrong), t, n, w
    sk.marching_cubes = shifted
    try:
        _make(folder, state, part, px)
    finally:
        sk.marching_cubes, W.slabs = keep, src
    del real


if __name__ == '__main__':
    out, todo = sys.argv[1], sys.argv[2:] or ['gilt', 'first', 'scarred']
    for s_ in todo:
        s_, _, only = s_.partition(':')
        for part_ in [only] if only else ('head', 'body'):
            make(f'{out}/{s_}', s_, part_)
        if all(os.path.exists(f'{out}/{s_}/buddha-{s_}-{p_}.npz') for p_ in ('head', 'body')):
            W.model(f'{out}/{s_}', [f'buddha-{s_}-{p_}' for p_ in ('head', 'body')])
