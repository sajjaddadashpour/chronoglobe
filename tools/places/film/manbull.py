"""The human-headed winged bull of the east door of the Gate of All Lands, sculpted anew for close-up pictures.

x forward (out of the gate), y left (the passage side), z up from the top of the pedestal; metres.
Total height 5.05 m after Schmidt, Persepolis I. Proportions measured by eye from openly licensed photographs
(listed in docs/film-light.md); no photograph is copied into the shape. The face is a reconstruction: on all the originals it is broken.
"""
import os
import sys

import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fine  # noqa: F401  puts the project's tools on the path
from sculpt import bone, box, chain, curls, cut, egg, join, mirror, moved, near, ridges

F = np.float32
WALL = .50    # passage face of the jamb
lerp = lambda z, pts: np.interp(z, [p[0] for p in pts], [p[1] for p in pts]).astype(F)
smooth = lambda a: a * a * (3 - 2 * a)
curve = lambda z, pts: _hermite(z, np.array(pts, float))


def _hermite(z, p):  # smooth curve through (z, value) points
    x, y = p[:, 0], p[:, 1]
    m = np.gradient(y, x)
    i = np.clip(np.searchsorted(x, z) - 1, 0, len(x) - 2)
    h = x[i + 1] - x[i]
    t = np.clip((z - x[i]) / h, 0, 1)
    return ((2 * t ** 3 - 3 * t ** 2 + 1) * y[i] + (t ** 3 - 2 * t ** 2 + t) * h * m[i] + (-2 * t ** 3 + 3 * t ** 2) * y[i + 1] + (t ** 3 - t ** 2) * h * m[i + 1]).astype(F)


def loft(G, cx, rx, ry, lo, hi, e=2.3, k=.05):
    """Upright form with an oval outline that changes with height."""
    x, y = np.abs(G.x - cx) / rx, np.abs(G.y) / ry
    q = (x ** e + y ** e + 1e-9) ** (1 / e)
    d = (q - 1) * np.minimum(rx, ry)
    return -join(-d, -np.maximum(lo - G.z, G.z - hi), k)


smooth_steps = lambda n: np.linspace(0, 1, n)
spline = lambda t, x, y: float(_hermite(np.array([t]), np.array(list(zip(x, y)), float))[0])


def along(x, z, pts, n=90, soft=.075):
    """Place along a smooth curve (0..1) and signed distance from it, without steps on the outer side of a bend."""
    p = np.array(pts, float)
    k = np.linspace(0, len(p) - 1, 1200)
    ext = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    i = np.minimum(k.astype(int), len(p) - 2)
    u = (k - i)[:, None]
    a, b, c, d = (ext[i + j] for j in range(4))
    q = .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))])
    e = np.linspace(0, L[-1], n)
    q = np.stack([np.interp(e, L, q[:, 0]), np.interp(e, L, q[:, 1])], 1)
    g = np.gradient(q, axis=0)
    g /= np.hypot(*g.T)[:, None]
    shape = np.broadcast_shapes(x.shape, z.shape)
    D = np.empty((n,) + shape, F)
    for j in range(n):
        D[j] = (x - q[j, 0]) ** 2 + (z - q[j, 1]) ** 2
    best = D.min(0)
    T, S, W = np.zeros(shape, F), np.zeros(shape, F), np.zeros(shape, F)
    for j in range(n):
        w = np.exp(-(D[j] - best) / (2 * soft ** 2) / (1 + 1.5 * best))
        dx, dz = x - q[j, 0], z - q[j, 1]
        w = w * (.5 if j in (0, n - 1) else 1)
        T += w * (j + np.clip((dx * g[j, 0] + dz * g[j, 1]) / (e[1] - e[0]), -.5, .5))
        S += w * (dz * g[j, 0] - dx * g[j, 1])
        W += w
    return T / W / (n - 1), S / W


# ---------- feathers ----------
def vane(a, s, soft=.10, tip=None):
    """Relief of one feather. a: -1..1 across, s: 0 root .. 1 tip. A flat blade, a raised rim and a quill."""
    a = np.abs(a)
    e = 1 - a if tip is None else np.minimum(1 - a, tip)
    blade = .30 + .62 * s
    rim = .36 * near(np.abs(e - .20) - .07, soft)
    quill = .42 * near(a - .07, soft) * (1 - .35 * s)
    groove = near(e - .06, .10)
    return np.clip(blade + rim + quill, 0, 2) * (1 - .9 * groove)


def tiled(u, v, w, U, tip=.95):
    """Feathers in overlapping tiers. They point along +u, w wide in v; U lists where each tier ends. Height 0..1.3."""
    out = np.zeros(np.broadcast_shapes(u.shape, v.shape), F)
    open_ = np.ones_like(out)
    prev = U[0] - (U[1] - U[0])
    for k, e in enumerate(U):
        a = 2 * (np.mod(v / w + .5 * (k % 2), 1) - .5)
        reach = e - tip * w * (1 - np.sqrt(np.clip(1 - a * a, 0, 1)))
        inside = near(u - reach, .007)
        s = np.clip((u - prev) / (e - prev), 0, 1)
        out += open_ * inside * vane(a, s, tip=np.clip((reach - u) / (.5 * w), 0, 9))
        open_ *= 1 - inside
        prev = e - w * .3
    return out, 1 - open_


def coat(G, M):
    """The coat of feathers over breast and shoulder: scales in front, long blades behind."""
    R, xc = .74, -.05
    a = np.arctan2(M.y, G.x - xc)
    u = np.where(G.x > xc, a * R, np.pi / 2 * R + (xc - G.x))
    v = G.z - .10 * np.clip(u - .9, 0, 3) + .006 * np.sin(u * 7.3) + .004 * np.sin(u * 17 + G.z * 5)
    ends = np.cumsum([.40, .105, .105, .107, .11, .115, .12, .13, .15, .19, .27, .38, .52])
    cut_ = 1.62 + 1.05 * np.clip(G.z - 1.95, 0, 2)  # the lower rows end sooner
    h, on = tiled(u, v, .112, ends)
    last, lon = tiled(u - cut_, v, .112, [-.4, 0.])
    low = near(1.965 + .035 * np.cos(np.clip(a, 0, 1.6) * 2) - G.z, .012)
    area = near(.315 - u, .012) * low * near(G.z - 3.55, .05) * lon
    return np.minimum(h, 1.3) * area, area


def wing(G, M):
    t, s = along(G.x, G.z, [(.02, 3.36), (-.55, 3.40), (-1.10, 3.66), (-1.45, 4.16), (-1.53, 4.72), (-1.36, 5.02)])
    W = curve(t, [(0, 1.20), (.2, 1.42), (.45, 1.36), (.7, 1.10), (.9, .74), (1, .42)])
    w = s / W
    n = 25
    lean = 6.4 * np.clip(w, 0, 1.1) ** 1.25 * (1 - .62 * t)
    p = t * n - lean
    c = 2 * (np.mod(p, 1) - .5)
    end = 1 - .055 * c ** 2
    edge = np.maximum(np.maximum(-s, (w - end) * W), np.maximum((.012 - t) * 3, (t - .975 + .16 * (w - .45) ** 2) * 2.6))
    h = np.zeros_like(w)
    open_ = np.ones_like(w)
    tiers = [.10, .17, .24, .31, .56, 1.02]
    prev = 0.
    for k, e in enumerate(tiers):
        q = p * (1.6 if k < 4 else 1) + .5 * (k % 2)
        a = 2 * (np.mod(q, 1) - .5)
        fall = (e + .01 - (.075 if k > 3 else .045) * (1 - np.sqrt(np.clip(1 - a * a, 0, 1))) - w) * W
        inside = near(-fall, .008)
        z = np.clip((w - prev) / (e - prev), 0, 1)
        h += open_ * inside * (vane(a, z, tip=np.clip(fall / .055, 0, 9)) * .034 + .011 * (5 - k))
        open_ *= 1 - inside
        prev = e - .02
    h += .035 * near(s - .05, .03)
    edge = np.maximum(edge, G.x + .02)
    root = np.clip(t / .20, 0, 1)
    sink = .13 * (1 - root * root * (3 - 2 * root))  # at the shoulder the wing grows out of the coat
    return np.maximum(edge * .8, np.abs(M.y - WALL) - .025 - h + sink), t, w


# ---------- body ----------
def leg(M, x, y, k=1.0):
    P = [(x - .05, y, 2.25, .36), (x + .02, y, 1.85, .275), (x + .05, y, 1.55, .215), (x + .07, y, 1.30, .182), (x + .05, y, 1.10, .160), (x + .02, y, .85, .132), (x + .02, y, .62, .142), (x + .05, y, .44, .170)]
    d = chain(M, P, k=.12)
    d = join(d, box(M, (x + .125, y, 1.27), (.105, .125, .155), .08), .06)  # the square knee
    g = moved(M, (x, y, 0))
    a = np.arctan2(g.y, g.x - .04)
    # long tendons, and the folds that frame the knee
    d = d - .016 * near(np.abs(g.z - .84) - .20, .12) * np.abs(np.cos(a * 2.5)) ** 3
    d = d - .020 * near(np.abs(g.z - 1.72) - .26, .20) * np.abs(np.cos(a * 2 + .9 * (g.z - 1.6))) ** 5
    for z in (1.47, 1.065):
        d = d - .013 * near(np.abs(g.z - z + .06 * np.cos(a)) - .016, .045)
    band = egg(g, (.06, 0, .435), (.215, .205, .085))  # pastern
    hoof = box(moved(g, (.13, 0, .17), pitch=11), (0, 0, 0), (.265, .185, .20), .13)
    hoof = cut(hoof, box(g, (.42, 0, .16), (.22, .012, .3), .008), .03)
    hoof = np.maximum(hoof, -M.z)
    hoof = hoof - .007 * near(np.abs(g.z - .29) - .008, .012)
    dew = egg(moved(g, (-.13, 0, .47)), (0, .07, 0), (.07, .055, .07))
    return join(join(join(d, band, .03), hoof, .025), dew, .02)


def body(G, M):
    z = np.clip(G.z, 1.5, 3.9)
    ry = curve(z, [(1.5, .50), (1.95, .655), (2.3, .690), (2.7, .655), (3.05, .575), (3.35, .465), (3.6, .37), (3.9, .30)])
    rx = curve(z, [(1.5, .55), (1.95, .80), (2.3, .87), (2.7, .86), (3.05, .78), (3.35, .68), (3.6, .56), (3.9, .45)])
    fore = loft(G, -.05, rx, ry, 1.80, 3.9, 2.25, .14)
    barrel = join(egg(G, (-1.55, 0, 2.28), (1.75, .80, .70)), egg(G, (-2.75, 0, 2.32), (.80, .82, .76)), .25)
    barrel = join(barrel, bone(G, (-3.0, 0, 2.62), (-.4, 0, 2.70), .36, .40, 1.6), .2)
    rib = np.mod(G.x + .10 * (G.z - 2.2) ** 2, .19) - .095
    barrel = barrel - .018 * near(np.abs(rib) - .03, .05) * near(np.abs(G.x + 1.55) - .55, .1) * near(np.abs(G.z - 2.12) - .30, .15)
    for r, h in ((.80, .030), (.69, .020)):
        barrel = barrel - h * near(np.abs(np.hypot(G.x + 2.72, (G.z - 1.95) * .85) - r) - .022, .03) * near(-2.35 - G.x, .1) * near(G.x + 1.6, .1)
    fl = leg(M, .30, .345)
    hind = chain(M, [(-2.75, .42, 2.3, .55), (-2.72, .46, 1.9, .42), (-2.86, .48, 1.55, .29), (-3.05, .48, 1.22, .205), (-2.98, .48, .9, .155), (-2.90, .48, .6, .15), (-2.86, .48, .44, .17)], k=.16)
    hind = join(hind, chain(M, [(-3.0, .48, 1.7, .10), (-3.2, .48, 1.4, .085), (-3.26, .48, 1.22, .08)], k=.04), .05)
    g = moved(M, (-2.92, .48, 0))
    hoof = box(moved(g, (.13, 0, .17), pitch=11), (0, 0, 0), (.265, .185, .20), .13)
    hoof = np.maximum(cut(hoof, box(g, (.42, 0, .16), (.22, .012, .3), .008), .03), -G.z)
    hind = join(join(hind, egg(g, (.06, 0, .435), (.215, .205, .085)), .03), hoof, .025)
    tail = chain(M, [(-3.45, .50, 2.75, .10), (-3.62, .54, 2.2, .085), (-3.62, .55, 1.4, .08), (-3.60, .55, 1.0, .11), (-3.58, .55, .6, .13), (-3.56, .55, .3, .07)], k=.04)
    tail = tail - .03 * near(np.abs(G.z - .72) - .42, .06) * curls(np.arctan2(M.y - .55, G.x + 3.6) * .14, G.z, .075)
    return fore, barrel, fl, hind, tail


def snails(u, v, s, h=.040):
    """A field of snail curls: round knobs, each with its spiral."""
    q = v / s
    r = np.floor(q)
    p = u / s
    x, y = p - np.floor(p) - .5, q - r - .5
    d = np.hypot(x, y)
    dome = np.sqrt(np.clip(1 - (d / .49) ** 2, 0, 1))
    spiral = .5 + .5 * np.cos(d * 27 - np.arctan2(y, x))
    return h * dome * (.80 + .20 * spiral * near(d - .40, .08))


# ---------- head ----------
def face(G, M, at, s):
    g, m = moved(G, at), moved(M, at)
    for q in (g, m):
        q.x, q.y, q.z = q.x / s, q.y / s, q.z / s
    d = egg(g, (-.02, 0, .03), (.275, .235, .33))
    d = join(d, egg(g, (.08, 0, -.10), (.185, .185, .22)), .08)
    d = join(d, egg(m, (.165, .105, -.075), (.095, .080, .085)), .06)       # cheeks
    d = join(d, box(g, (.17, 0, .135), (.07, .15, .05), .045), .05)          # forehead
    d = cut(d, egg(m, (.275, .100, .040), (.060, .078, .040)), .030)         # sockets
    nose = chain(g, [(.225, 0, .085, .026), (.262, 0, .02, .030), (.300, 0, -.045, .038)], k=.02)
    nose = join(nose, egg(m, (.272, .036, -.054), (.034, .022, .023)), .014)
    d = join(d, nose, .022)
    d = cut(d, egg(m, (.300, .020, -.078), (.016, .010, .010)), .006)
    eye = egg(m, (.172, .098, .036), (.072, .072, .046))
    tt = np.linspace(0, 1, 15)
    ring = lambda up: chain(m, [(float(spline(q, [0, .3, .55, .8, 1], [.232, .243, .241, .226, .200])), .042 + .120 * q, .034 - .004 * q + (.027 if up > 0 else -.022) * float(np.sin(np.pi * q ** .85)), .0062 + .0028 * float(np.sin(np.pi * q))) for q in tt], k=.006)
    d = join(np.minimum(d, eye), join(ring(1), ring(-.85), .006), .004)
    pupil = np.hypot(m.y - .094, m.z - .036)
    d = d + .0035 * near(np.abs(pupil - .0165) - .0018, .003) * near(.2 - g.x, .02)
    brow = chain(m, [(.262, .006, .086, .010), (.261, .035, .099, .0115), (.254, .065, .109, .012), (.241, .100, .112, .012), (.222, .135, .105, .011), (.196, .168, .088, .009), (.165, .196, .062, .006)], k=.012)
    brow = brow - .0018 * ridges(m.y - .6 * m.z, .013)
    d = join(d, brow, .008)
    d = join(d, egg(g, (.200, 0, -.135), (.084, .100, .090)), .03)          # the swell of the mouth and chin
    lip = np.minimum(chain(m, [(.281, 0, -.1290, .0125), (.276, .020, -.1265, .0130), (.262, .043, -.1255, .0100), (.240, .066, -.1230, .0050)], k=.012), chain(m, [(.283, 0, -.1530, .0160), (.274, .022, -.1510, .0150), (.258, .043, -.1430, .0100), (.240, .064, -.1290, .0040)], k=.012))
    d = join(d, lip, .007)
    ear = join(egg(m, (-.045, .236, .0), (.055, .024, .082)), egg(m, (-.03, .235, -.062), (.030, .022, .030)), .02)
    ear = cut(ear, egg(m, (-.035, .262, .008), (.030, .016, .052)), .010)
    d = join(d, ear, .012)
    tash = None
    for i in range(3):
        o = i * .0135
        e = chain(m, [(.292, .002 + o * .5, -.092 - o * .25, .0075), (.286, .024 + o * .4, -.0945 - o * .5, .0085), (.270, .050, -.100 - o * .8, .0088), (.246, .078, -.112 - o, .0088), (.216, .104, -.130 - o, .0086), (.186, .128, -.150 - o * .8, .0080)], k=.010)
        tash = e if tash is None else np.minimum(tash, e)
    d = join(d, tash - .0045, .005)
    return d * s


def beard(G, M, x0, z0):
    """The long squared beard: snail curls below the lip, then bands of straight locks between bands of curls."""
    top, bot = z0 - .22, z0 - 1.40
    z = np.clip(G.z, bot, top)
    ry = curve(z, [(bot, .335), (z0 - 1.0, .325), (z0 - .6, .315), (z0 - .35, .315), (top, .300)])
    rx = curve(z, [(bot, .30), (z0 - 1.0, .29), (z0 - .6, .275), (z0 - .35, .245), (top, .19)])
    d = loft(G, x0 + .16, rx, ry, bot, top, 2.7, .05)
    d = join(d, egg(M, (x0 + .08, .235, z0 - .22), (.20, .10, .27)), .06)     # along the jaw to the ear
    a = np.arctan2(G.y, G.x - x0 - .02)
    u = a * .40
    q = z0 - .20 - G.z
    lock, y = np.zeros(q.shape, F), 0
    for lo, hi in ((-.30, .47), (.62, .76), (.93, 1.07)):
        lock = np.maximum(lock, near(lo - q, .006) * near(q - hi, .006))
    end = near(1.165 - q, .006)
    s = .0745
    # keep the mouth and chin free of curls
    m = np.hypot(G.y / .135, (G.z - z0 + .185) / .108)
    free = near(1 - m, .15)
    d = d - free * lock * (.010 + snails(u + .5 * s, q, s, .034))
    strand = np.abs(np.sin(np.pi * (u + .006 * np.sin(q * 38)) / .046)) ** .7
    d = d - (1 - lock) * near(.45 - q, .01) * (.006 + .016 * strand * (.8 + .2 * np.cos(q * 75)))
    return d - .016 * end * (.5 + .5 * np.abs(np.sin(np.pi * u / s)))


def hair(G, M, x0, z0):
    waves = join(egg(G, (x0 - .16, 0, z0 + .05), (.36, .405, .36)), bone(M, (x0 - .02, .345, z0 + .10), (x0 - .20, .43, z0 - .25), .10, .17), .1)
    c = np.hypot(G.x - x0 - .30, G.z - z0 + .42)
    waves = waves - .017 * np.abs(np.sin(np.pi * c / .062)) ** .8 * near(np.abs(M.y) * -1 + .22, .05)
    bunch = join(egg(M, (x0 - .24, .47, z0 - .46), (.25, .20, .30)), egg(M, (x0 - .30, .36, z0 - .30), (.26, .22, .28)), .08)
    a = np.arctan2(M.y - .22, G.x - x0 + .24)
    return join(waves, bunch - .008 - snails(a * .33, G.z - z0, .074, .034), .025)




def crown(G, M, x0, z0):
    b, H = z0 + .225, .80
    c = x0 - .10
    k = np.clip((G.z - b) / H, 0, 1)
    R = curve(k, [(0, .452), (.06, .455), (.13, .418), (.3, .392), (.6, .398), (.8, .412), (.86, .432), (1, .448)])
    d = loft(G, c, R * 1.02, R, b, b + H, 2.0, .012)
    a = np.arctan2(G.y, G.x - c)
    d = d - .012 * near(np.abs(k - .045) - .035, .012) * (.7 + .3 * np.abs(np.sin(a * 38)))
    # feathers standing round the top
    f = 2 * (np.mod(a / (2 * np.pi / 46), 1) - .5)
    top = near(.875 - k, .012)
    d = d - top * .020 * vane(f, np.clip((k - .87) / .13, 0, 1)) + .05 * near(.985 - .05 * f * f - k, .004) * near(R - .05 - np.hypot(G.x - c, G.y), .01)
    # rosettes in a frame
    step = 2 * np.pi / 24
    e = (np.mod(a, step) - step / 2) * .415
    zr = b + .815 * H
    r = np.hypot(e, G.z - zr)
    petals = near(r - .036, .006) * (.55 + .45 * np.abs(np.cos(6 * np.arctan2(G.z - zr, e)))) * near(.010 - r, .003) + near(r - .008, .004)
    d = d - .013 * petals - .009 * (near(np.abs(G.z - zr - .048) - .005, .005) + near(np.abs(G.z - zr + .048) - .005, .005))
    # horns: they start at the back, lie round the drum and turn up side by side over the brow
    hs = None
    for i in range(4):
        y0 = .045 + .050 * i
        lo = b + .115 + .066 * (3 - i)
        P = []
        for t in smooth_steps(34):
            ang = spline(t, [0, .35, .62, .82, 1], [2.25, 1.60, .92, .42 + .09 * i, (y0 / .41) * 1.05])
            zz = spline(t, [0, .40, .62, .82, 1], [lo + .05, lo - .008, lo + .018, lo + .13, b + .61 - .030 * i])
            rr = float(np.interp((zz - b) / H, [.1, .3, .6, .8], [.425, .394, .398, .412]))
            P.append((c + rr * 1.02 * np.cos(ang), rr * np.sin(ang), zz, float(np.interp(t, [0, .3, .7, 1], [.022, .034, .031, .014]))))
        e = chain(M, P, k=.02)
        hs = e if hs is None else np.minimum(hs, e)
    return join(d, hs, .012)


X0, Z0, SF = .62, 4.02, 1.42


def dist(G):
    M = mirror(G)
    fore, barrel, fl, hind, tail = body(G, M)
    h, area = coat(G, M)
    u = np.arctan2(G.y, G.x + .05) * .80
    apron = near(np.abs(u) - .335, .008) * near(1.82 - G.z, .008) * near(G.z - 3.0, .05)
    s = .0838
    fore = fore - apron * (.014 + snails(u, G.z - 1.82, s, .042))
    d = join(fore, barrel, .16)
    d = d - (.012 * area + .027 * h) * near(np.abs(M.y) * -1 + .26, .04)
    a = np.arctan2(M.y, G.z - 2.25)
    cloth = near(a - 1.02, .012) * near(np.abs(G.x + 2.35) - .62, .012) + near(2.62 - a, .02) * near(np.abs(G.x + 1.35) - .78, .012)
    d = d - cloth * (.012 + snails(G.x, a * .84, .088, .040)) * near(G.x + .75, .02)
    d = np.minimum(join(d, fl, .05), join(hind, d, .06))
    d = np.minimum(d, tail)
    w, _, _ = wing(G, M)
    d = join(d, w, .012)
    d = join(d, face(G, M, (X0, 0, Z0), SF), .02)
    d = join(d, hair(G, M, X0, Z0), .012)
    d = join(d, beard(G, M, X0, Z0), .008)
    return join(d, crown(G, M, X0, Z0), .006)


BOX = (-3.9, -1.05, -.01), (1.45, 1.05, 5.12)

if __name__ == '__main__':
    import sys
    args = sys.argv[sys.argv.index('--') + 1:]
    step, out = args[:2]
    part = {'head': ((.0, -.75, 3.2), (1.15, .75, 5.12)), 'coat': ((-2.9, .2, 1.8), (.9, 1.05, 5.1))}.get(args[2] if len(args) > 2 else '', BOX)
    v, q = fine.mesh(dist, *part, float(step), reach=.05)
    np.savez(out, v=v, q=q)
