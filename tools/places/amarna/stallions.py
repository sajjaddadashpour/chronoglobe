"""The king's two stallions, with everything they wear. royal.py packs them with the king.

What is known: horses that stood about 1.35 to 1.45 m at the withers (the bones from Thebes and Soleb), light and long in the leg, as the
carvers of these years drew them; a yoke with a saddle for each horse, breast and girth straps, blinkers, a bridle, reins through a ring
at the saddle (Tutankhamun's chariots, Carter's notes, Griffith Institute); ostrich plumes and patterned cloths (the same reliefs).
What is ours: these two horses, their coats, the pattern of the cloth and the colours of the feathers.
All sculpted in code from the proportions of real horses; nothing is scanned or copied from a photograph. They face +x and stand on z = 0.
"""
import os
import sys

import numpy as np
from scipy.interpolate import PchipInterpolator as Curve

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..')]
from sculpt import Grid, Points, chain, egg, join, marching_cubes, fast_simplification  # noqa: E402

GOLD, RED, BLUE, LINEN, LEATHER, DARK = (226, 176, 78), (158, 44, 34), (34, 70, 140), (236, 228, 208), (120, 40, 30), (30, 24, 23)
F = np.float32


def half(G):  # the horse is worked out on one side only and mirrored
    g = Points.__new__(Points)
    g.x, g.y, g.z = G.x, np.abs(G.y), G.z
    return g


def curve(x, xs, ys):
    return Curve(xs, ys)(np.clip(x, xs[0], xs[-1])).astype(F)


# ---------- the body ----------
TX = [-.80, -.77, -.70, -.58, -.45, -.30, -.12, .05, .20, .31, .42, .54, .62, .66]
TOP = [1.16, 1.25, 1.325, 1.385, 1.405, 1.385, 1.345, 1.335, 1.365, 1.405, 1.375, 1.27, 1.16, 1.08]
LOW = [1.10, .99, .92, .875, .845, .815, .775, .748, .742, .745, .770, .840, .93, 1.02]
WIDE = [.02, .085, .150, .212, .236, .236, .250, .256, .240, .212, .196, .160, .100, .02]


def torso(M):
    t, b, w = curve(M.x, TX, TOP), curve(M.x, TX, LOW), curve(M.x, TX, WIDE)
    c, h = (t + b) / 2 - .03 * (t - b), (t - b) / 2
    up = np.where(M.z > c, (M.z - c) / (h * 1.06), (M.z - c) / (h * .94))
    side = np.abs(M.y) / np.where(M.z > c, w * (1 - .30 * np.clip(up, 0, 1) ** 2), w * (1 - .06 * np.clip(-up, 0, 1)))
    k = np.sqrt(side ** 2 + np.abs(up) ** 2.15 + 1e-9)
    d = (k - 1) * np.maximum(np.minimum(w, h), .05)
    return np.maximum(d, np.maximum(-.80 - M.x, M.x - .66) * .9)


NECK = [(.40, 0, 1.135, .275), (.53, 0, 1.295, .205), (.645, 0, 1.455, .160), (.735, 0, 1.600, .128), (.795, 0, 1.715, .106), (.835, 0, 1.785, .092)]


def neck_of(M):
    n = chain(M, NECK[:3], .62, k=.10)
    n = join(n, chain(M, NECK[2:], .66, k=.07), .06)
    crest = chain(M, [(.33, 0, 1.385, .040), (.455, 0, 1.485, .048), (.575, 0, 1.625, .046), (.680, 0, 1.760, .040), (.765, 0, 1.858, .034)], .60, k=.05)
    n = join(n, crest, .06)
    return n + ditch(M, [(.625, .125, 1.12), (.70, .098, 1.33), (.775, .080, 1.53)], .010, .022)  # beside the windpipe


def ditch(M, pts, deep, wide):
    """A soft furrow along points near the surface."""
    return deep * np.exp(-(np.maximum(chain(M, [(*p, 0.) for p in pts], k=.004), 0) / wide) ** 2)


# the head in its own frame: u from the poll to the lips, v out of the face, both in the plane of the horse
PITCH, POLL = np.radians(-57), (.842, 1.835)
CU, SU = np.cos(PITCH), np.sin(PITCH)


def face(M):
    x, z = M.x - POLL[0], M.z - POLL[1]
    return x * CU + z * SU, -x * SU + z * CU


def at(u, v, y=0.):
    return (POLL[0] + u * CU - v * SU, y, POLL[1] + u * SU + v * CU)


def inhead(M, c, r, spin=0.):
    u, v = face(M)
    u, v, y = u - c[0], v - c[1], M.y - c[2]
    if spin:
        u, v = u * np.cos(spin) + v * np.sin(spin), v * np.cos(spin) - u * np.sin(spin)
    k = np.sqrt((u / r[0]) ** 2 + (v / r[1]) ** 2 + (y / r[2]) ** 2)
    return (k - 1) * min(r) * .5 + (k - 1) * np.minimum(k, 1.5) * .5 * float(np.mean(r))


HU = [-.045, .0, .07, .14, .21, .30, .38, .44, .485, .515, .535]
HT = [.018, .044, .062, .064, .054, .040, .034, .034, .031, .018, -.012]
HB = [-.03, -.080, -.142, -.160, -.140, -.088, -.060, -.052, -.055, -.052, -.030]
HW = [.03, .056, .074, .083, .072, .049, .038, .040, .045, .038, .016]


def skull(M):
    u, v = face(M)
    t, b, w = curve(u, HU, HT), curve(u, HU, HB), curve(u, HU, HW)
    c, h = t - (t - b) * .36, 0
    up = np.where(v > c, (v - c) / np.maximum(t - c, .004), (v - c) / np.maximum(c - b, .004))
    wide = w * np.where(up < 0, 1 - .26 * np.clip(-up, 0, 1) ** 1.5, 1)
    k = (np.abs(np.abs(M.y) / wide) ** 2.3 + np.abs(up) ** 2.5 + 1e-9) ** (1 / 2.4)
    d = (k - 1) * np.maximum(np.minimum(w, (t - b) / 2), .012)
    d = np.maximum(d, np.maximum(-.045 - u, u - .535))
    e = lambda c, r, s=0.: inhead(M, c, r, s)
    d = join(d, e((.128, -.088, .050), (.092, .070, .031), .15), .022)           # the round cheek
    d = join(d, e((.140, .046, .062), (.046, .017, .021), .12), .022)            # the bone over the eye
    d = join(d, e((.255, .008, .045), (.088, .0085, .013), .02), .012)           # the crest below the eye
    d = join(d, e((.225, .044, .012), (.17, .012, .020)), .015)                  # the nose bone
    d = join(d, e((.468, .012, .030), (.036, .026, .021), .2), .015)             # the nostril's soft rim
    d = join(d, e((.515, -.010, .006), (.024, .026, .036)), .014)                # upper lip
    d = join(d, e((.492, -.044, .004), (.026, .017, .024)), .010)                # lower lip and chin
    hollow = lambda d, c, r, s=0., k=.012: -join(-d, e(c, r, s), k)
    d = hollow(d, (.090, .060, .044), (.026, .012, .012), .0, .018)              # above the eye
    d = hollow(d, (.350, .010, .052), (.080, .018, .011), .0, .020)              # beside the nose
    d = hollow(d, (.215, -.045, .078), (.06, .020, .012), .3, .02)
    d = hollow(d, (.158, .026, .082), (.024, .0145, .016), .10, .006)            # the socket
    d = hollow(d, (.474, .014, .048), (.0200, .0110, .018), -.75, .005)          # the nostril
    mouth = np.maximum(np.abs(v + .026 + .10 * (u - .49)) - .0018, np.maximum(.435 - u, .030 - np.abs(M.y) - .040))
    return -join(-d, mouth, .004)


def eyes(M):
    ball = inhead(M, (.160, .024, .0715), (.0215, .0185, .0185))
    lid = np.maximum(inhead(M, (.158, .029, .0705), (.0275, .0225, .0215), .12), -inhead(M, (.162, .0215, .092), (.0215, .0130, .030), .10))
    return ball, lid


def ear(M):
    x, z, y = M.x - .815, M.z - 1.862, M.y - .040
    x, z = x * .97 + z * .24, z * .97 - x * .24  # pricked, a little forward
    y = y - z * .16
    t = np.clip(z / .135, 0, 1)
    r = .0285 * np.clip(np.sin(np.clip(t * .84 + .14, 0, 1) * np.pi), 1e-4, 1) ** .72 + .0045
    out = np.maximum((np.hypot(x / 1.0, y / .82) - r) * .8, np.maximum(-z - .02, z - .137))
    inner = np.hypot((x - .014 - .004 * t) / 1.0, (y - .003) / .72) - r * .66
    return np.maximum(out, -np.maximum(inner, .016 - z))


def limbs(M):
    fore = join(chain(M, [(.42, .125, .97, .115), (.425, .145, .84, .080), (.440, .148, .72, .062), (.452, .148, .60, .046), (.458, .148, .50, .040)], .86, k=.05), egg(M, (.455, .148, .455), (.040, .037, .050)), .02)
    fore = join(fore, chain(M, [(.452, .148, .41, .030), (.446, .148, .30, .0255), (.446, .148, .215, .0285)], .80, k=.02), .022)
    fore = join(fore, chain(M, [(.418, .148, .43, .013), (.418, .148, .30, .0125), (.420, .148, .20, .016)], .9, k=.02), .010)   # the tendon behind
    fore = join(fore, egg(M, (.440, .148, .165), (.038, .032, .036)), .016)
    fore = join(fore, chain(M, [(.445, .148, .16, .030), (.478, .148, .095, .0265), (.488, .148, .070, .037)], .95, k=.02), .016)
    hind = join(egg(M, (-.44, .125, 1.02), (.215, .105, .265)), egg(M, (-.640, .095, 1.095), (.115, .085, .195)), .08)
    hind = join(hind, egg(M, (-.365, .155, .895), (.090, .066, .110)), .09)                                                   # stifle
    hind = join(hind, chain(M, [(-.46, .150, .93, .145), (-.525, .156, .775, .098), (-.585, .155, .655, .062), (-.628, .152, .570, .043)], .74, k=.07), .09)
    hind = join(hind, egg(M, (-.648, .150, .525), (.042, .034, .070)), .035)                                                  # hock
    hind = join(hind, chain(M, [(-.694, .150, .580, .017), (-.684, .150, .520, .020), (-.670, .150, .43, .017)], .9, k=.02), .022)
    hind = join(hind, chain(M, [(-.585, .156, .72, .020), (-.688, .151, .588, .0125)], .6, k=.02), .020)                       # the great tendon
    hind = join(hind, chain(M, [(-.642, .150, .47, .035), (-.632, .150, .34, .0275), (-.630, .150, .215, .030)], .80, k=.02), .020)
    hind = join(hind, chain(M, [(-.668, .150, .43, .0135), (-.662, .150, .30, .0125), (-.656, .150, .20, .016)], .9, k=.02), .010)
    hind = join(hind, egg(M, (-.635, .150, .165), (.039, .033, .037)), .016)
    hind = join(hind, chain(M, [(-.630, .150, .16, .031), (-.600, .150, .095, .027), (-.590, .150, .070, .037)], .95, k=.02), .016)
    return fore, hind


def hooves(M):
    d = None
    for x, y in ((.488, .148), (-.590, .150)):
        z = M.z
        r = .0545 - np.clip(z, 0, .075) * .22
        e = np.hypot((M.x - x - .022 + z * .50) / 1.10, M.y - y) - r + .0004 * np.sin(z * 420)
        e = np.maximum(e, np.maximum(-z, z - .072 + .25 * (x + .05 - M.x) * .5))
        d = e if d is None else np.minimum(d, e)
    return d


def muscles(M, d):
    add = lambda d, c, r, k: join(d, egg(M, c, r), k)
    d = add(d, (.385, .150, 1.095), (.105, .052, .200), .045)   # shoulder blade
    d = add(d, (.315, .172, .935), (.125, .050, .115), .035)    # triceps
    d = add(d, (.560, .075, 1.000), (.085, .070, .120), .035)   # breast
    d = add(d, (-.40, .130, 1.255), (.120, .080, .095), .06)    # point of the hip
    d = add(d, (-.665, .065, 1.205), (.10, .065, .115), .05)
    d = d + ditch(M, [(.255, .245, 1.16), (.228, .262, 1.03), (.250, .240, .90)], .011, .040)     # behind the shoulder
    d = d + ditch(M, [(-.745, .150, 1.16), (-.700, .195, 1.00), (-.640, .185, .84)], .010, .026)  # down the back of the thigh
    d = d + ditch(M, [(-.215, .235, 1.12), (-.250, .235, .93)], .012, .060)                       # flank
    d = d + ditch(M, [(.520, .150, 1.05), (.512, .165, .92)], .009, .032)                         # before the arm
    d = d + ditch(M, [(.440, .205, 1.24), (.350, .225, 1.05)], .006, .030)                        # between blade and arm
    d = d + ditch(M, [(.655, 0., 1.06), (.625, 0., .93)], .012, .020)                             # between the breasts
    ribs = np.sin((M.x + (1.05 - M.z) * .18) * 118) * np.exp(-((M.x + .02) / .15) ** 2 - ((M.z - 1.0) / .15) ** 2) * np.clip((M.y - .1) / .1, 0, 1)
    return d + .0014 * ribs


def body(M):
    d = join(torso(M), neck_of(M), .10)
    fore, hind = limbs(M)
    d = join(join(d, fore, .05), hind, .045)
    d = muscles(M, d)
    d = join(d, chain(M, [(-.70, 0, 1.335, .040), (-.775, 0, 1.325, .028), (-.805, 0, 1.27, .020)], k=.04), .035)  # the dock
    d = join(d, chain(M, [(.700, .034, 1.67, .050), at(.055, -.075, .035) + (.040,)], .9), .05)       # throat
    d = join(d, skull(M), .038)
    ball, lid = eyes(M)
    d = join(d, ear(M), .012)
    return join(d, lid, .004)


def veins(M):  # raised lines under a fine coat
    lines = [[(.30, .20, 1.02), (.36, .19, .90), (.42, .185, .78)], [at(.24, -.02, .058), at(.30, -.035, .048), at(.35, -.02, .040)], [at(.24, -.02, .058), at(.32, .004, .046)],
             [(-.30, .19, .86), (-.10, .20, .80), (.12, .19, .79)], [(-.50, .215, .80), (-.57, .19, .70), (-.61, .175, .60)]]
    return sum(ditch(M, l, .0032, .0042) for l in lines)


# ---------- surfaces ----------
def surface(fn, lo, hi, step, keep=None):
    G = Grid(lo, hi, step)
    d = np.broadcast_to(fn(G), G.shape).astype(F)
    v, f, _, _ = marching_cubes(d, 0., spacing=(step,) * 3)
    v, f = (v + G.lo).astype(F), f.astype(np.int32)
    if keep and len(f) > keep:
        v, f = fast_simplification.simplify(v, f, target_count=keep, agg=4)
    v, f = np.asarray(v, float), np.asarray(f, int)
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    if np.einsum('ij,ij->i', a, np.cross(b, c)).sum() < 0:
        f = f[:, ::-1]
    return v, f


def whole(v, f, least=400):
    """One skin: points that lie on each other become one, and loose crumbs go."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    _, first, to = np.unique(np.round(v / 2e-5).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    v, f = v[first], to.ravel()[f]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    part = connected_components(coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (len(v),) * 2))[1]
    f = f[np.bincount(part[f[:, 0]])[part[f[:, 0]]] >= least]
    used, f = np.unique(f, return_inverse=True)
    return v[used], f.reshape(-1, 3)


def wrap(v, f, h=.005, soft=1.1, least=.22, keep=60000):
    """A smooth shape round loose hair, threads or feathers: the light copy of the figure is cut from it, and the strands are drawn on it."""
    from scipy.ndimage import gaussian_filter
    t = v[f]
    b = np.random.default_rng(1).dirichlet((1, 1, 1), (len(f), 6))
    p = np.concatenate([v, np.einsum('fki,fij->fkj', b, t).reshape(-1, 3)])
    lo = v.min(0) - 5 * h
    q = np.round((p - lo) / h).astype(int)
    d = np.zeros(q.max(0) + 6, np.float32)
    d[tuple(q.T)] = 1
    d = gaussian_filter(d, soft)
    a, g, _, _ = marching_cubes(d, least, spacing=(h,) * 3)
    a = a + lo
    x, y, z = (a[g[:, i]] for i in range(3))
    if np.einsum('ij,ij->i', x - lo, np.cross(y - lo, z - lo)).sum() < 0:
        g = g[:, ::-1]
    a, g = whole(np.asarray(a, float), np.asarray(g, int), 60)
    return a, g, None


def noise(p, f, seed, n=5):
    q, out = np.asarray(p, float) * f, 0
    for i in range(n):
        a = np.random.default_rng(seed * 10 + i).normal(size=3)
        out = out + np.sin(q @ (a / np.linalg.norm(a)) * (1 + .37 * i) + i * 1.7)
    return out / n


SOLID = {}


def solid():
    """The bare horse at full detail, once for both."""
    if not SOLID:
        fn = lambda G: (lambda M: body(M) - veins(M))(half(G))
        v, f = surface(fn, (-.92, 0 - .0045, -.0045), (1.26, .345, 2.02), .0045)
        on = v[:, 1] > 1e-4  # closed by its mirror image
        keep = on[f].any(1)
        f = f[keep]
        w = v * [1, -1, 1]
        SOLID['v'], SOLID['f'] = np.concatenate([np.maximum(v, [-9, 0, -9]), np.minimum(w, [9, 0, 9])]), np.concatenate([f, f[:, ::-1] + len(v)])
        SOLID['v'], SOLID['f'] = whole(SOLID['v'], SOLID['f'])
    return SOLID['v'], SOLID['f']


def paint(v, coat, seed):
    M = half(Points(v.astype(F)))
    x, y, z = v.T
    u, w = (np.asarray(q, float) for q in face(M))
    base, points, light = (np.array(c, float) for c in coat)
    big, small = noise(v, 4.5, seed), noise(v * [1, 1, .45], 230., seed + 3)
    hair = noise(v * [.35, 1, 1], 620., seed + 5)
    c = base * (1 + .055 * big + .035 * small + .05 * hair)[:, None]
    s = lambda a, b, q: (lambda t: t * t * (3 - 2 * t))(np.clip((q - a) / (b - a), 0, 1))
    under = s(1.02, .80, z) * s(-.75, -.45, x) * s(.60, .35, x)
    c = c * (1 - .38 * under[:, None]) + light * (.38 * under)[:, None]           # paler below
    c *= (1 - .16 * s(1.28, 1.42, z) * (x < .4))[:, None]                          # darker along the back
    dapple = np.clip(noise(v, 62., seed + 8, 7) * 2.2, -1, 1) * s(.85, 1.05, z) * s(1.38, 1.25, z) * (x < .3)
    c *= (1 + .035 * dapple)[:, None]
    legs = s(.66, .44, z + .03 * big)
    muzzle = s(.385, .475, u) * s(-.14, -.09, w) * (u > .3)
    around = np.exp(-((u - .158) / .034) ** 2 - ((w - .026) / .024) ** 2) * (np.asarray(M.y) > .045)
    tips = s(1.945, 1.99, z)
    k = np.clip(np.maximum.reduce([legs, muzzle * .92, around * .75, tips]), 0, 1)[:, None]
    c = c * (1 - k) + points * (1 + .10 * hair + .12 * big)[:, None] * k
    nostril = np.exp(-((u - .477) / .015) ** 2 - ((w - .014) / .010) ** 2)[:, None]
    c = c * (1 - .7 * nostril) + np.array((58, 30, 28)) * .7 * nostril
    inside = np.asarray(ear(M)) < .004
    inside &= (v[:, 0] > .822 + (z - 1.86) * -.2) & (np.abs(np.abs(y) - .042 - (z - 1.862) * .16) < .013) & (z > 1.90)
    c[inside] = c[inside] * .55 + np.array((60, 42, 38)) * .45
    return np.clip(c, 0, 255)


def strands(roots, way, long, r, n, seed, colour, droop, wave=.010):
    """Locks of hair as tapering tubes, five-sided. roots, way: (k, 3)."""
    R = np.random.default_rng(seed)
    k = len(roots)
    t = np.linspace(0, 1, n)[None, :, None]
    long = (long * R.uniform(.78, 1.12, k))[:, None, None]
    way = way / np.linalg.norm(way, axis=1)[:, None]
    p = roots[:, None] + way[:, None] * t * long
    down = np.array([0, 0, -1.])
    p = p + down * long * droop * t ** 2 - way[:, None] * long * droop * .6 * t ** 2
    a, b = R.uniform(0, 6.28, (2, k, 1))
    side = np.stack([np.sin(t[..., 0] * 5 + a), np.sin(t[..., 0] * 4 + b), 0 * t[..., 0] * a], 2)
    p = p + side * wave * t
    d = np.gradient(p, axis=1)
    d /= np.linalg.norm(d, axis=2)[..., None] + 1e-9
    u = np.cross(d, [0.3, 1, .2])
    u /= np.linalg.norm(u, axis=2)[..., None] + 1e-9
    w = np.cross(d, u)
    rr = (r * R.uniform(.7, 1.3, k))[:, None] * np.clip(np.sin(np.linspace(.35, 1, n) * np.pi) ** .55, .08, 1)[None]
    e = np.linspace(0, 2 * np.pi, 5, endpoint=False)
    v = p[:, :, None] + (u[:, :, None] * np.cos(e)[:, None] + w[:, :, None] * np.sin(e)[:, None]) * rr[:, :, None, None]
    i = (np.arange(k)[:, None, None] * n * 5 + np.arange(n - 1)[None, :, None] * 5 + np.arange(5)[None, None]).ravel()
    j = i // 5 * 5 + (i + 1) % 5
    f = np.concatenate([np.stack([i, j, j + 5], 1), np.stack([i, j + 5, i + 5], 1)])
    shade = np.repeat(R.uniform(.70, 1.35, k), n * 5) * (.85 + .3 * np.tile(np.repeat(np.linspace(0, 1, n), 5), k))
    return v.reshape(-1, 3), f, np.array(colour, float) * shade[:, None]


def together(*L):
    n, V, T, C = 0, [], [], []
    for v, f, c in L:
        V.append(v), T.append(f + n), C.append(np.broadcast_to(c, (len(v), 3)))
        n += len(v)
    return np.concatenate(V), np.concatenate(T), np.concatenate(C)


CREST = Curve(np.linspace(0, 1, 6), np.array([(.31, 1.425), (.44, 1.530), (.565, 1.668), (.672, 1.797), (.760, 1.888), (.835, 1.885)]))


def mane(colour, seed):
    """Falls to the left in locks, with an under-layer that hides the skin; a forelock between the ears."""
    R, L = np.random.default_rng(seed), []
    for k, long, r, out in ((420, .155, .0075, .8), (520, .20, .0052, 1.0), (260, .11, .0042, 1.5)):
        t = np.sort(R.uniform(.05, .95, k))
        c, d = CREST(t), CREST(t, 1)
        d /= np.linalg.norm(d, axis=1)[:, None]
        root = np.stack([c[:, 0], R.uniform(-.012, .012, k), c[:, 1] - .012], 1)
        way = np.stack([-d[:, 1] * .55 + R.normal(0, .10, k), np.full(k, .62 * out) + R.normal(0, .10, k), d[:, 0] * .8 + .2], 1)
        L.append(strands(root, way, long, r, 9, seed + k, colour, .95))
    t = R.uniform(0, 1, 90)
    root = np.stack([.838 + .02 * t, R.uniform(-.02, .02, 90), 1.876 - .01 * t], 1)
    way = np.stack([np.full(90, 1.) + R.normal(0, .1, 90), R.normal(0, .16, 90), np.full(90, .25)], 1)
    L.append(strands(root, way, .17, .0048, 9, seed + 7, colour, 1.05))
    return together(*L)


def tail(colour, seed):
    R, L = np.random.default_rng(seed + 1), []
    for k, long, r in ((300, .82, .0085), (420, .70, .0060), (160, .45, .0050)):
        s = R.uniform(0, 1, k)
        a = R.uniform(0, 6.283, k)
        root = np.stack([-.715 - .095 * s, .024 * np.cos(a) * (1 - .2 * s), 1.352 - .085 * s ** 1.6 + .018 * np.sin(a)], 1)
        way = np.stack([-.42 + R.normal(0, .05, k), .10 * np.cos(a) + R.normal(0, .05, k), -.45 + R.normal(0, .05, k)], 1)
        L.append(strands(root, way, long, r, 15, seed + k, colour, .80, .028))
    v, f, c = together(*L)
    pinch = np.exp(-((v[:, 2] - 1.10) / .16) ** 2) * .35 + np.clip((.62 - v[:, 2]) / .2, 0, 1) * .35
    v[:, 1] *= 1 - pinch
    return v, f, c


# ---------- what they wear ----------
def skin_at(M):  # one side at a time, cheap enough for rays
    return body(M)


def ray(o, d, far, n=26):
    """Where lines from outside, o - d * far to o, first meet the horse."""
    a, b = np.zeros(len(o)), np.full(len(o), far)
    best = np.full(len(o), far)
    s = np.linspace(0, far, 60)
    hit = np.zeros(len(o), bool)
    prev = np.zeros(len(o))
    for q in s:
        p = o - d * (far - q)[..., None] if np.ndim(q) else o - d * (far - q)
        e = np.asarray(skin_at(half(Points(p.astype(F))))) < 0
        new = e & ~hit
        a[new], b[new] = prev[new], q
        hit |= e
        prev = np.full(len(o), q)
    for _ in range(12):
        m = (a + b) / 2
        e = np.asarray(skin_at(half(Points((o - d * (far - m)[:, None]).astype(F))))) < 0
        b, a = np.where(e, m, b), np.where(e, a, m)
    best = np.where(hit, b, far)
    return o - d * (far - best)[:, None], hit


def grid(nu, nv, closed=False):
    i = (np.arange(nu - 1)[:, None] * nv + np.arange(nv - 1)[None]).ravel()
    f = np.concatenate([np.stack([i, i + nv, i + nv + 1], 1), np.stack([i, i + nv + 1, i + 1], 1)])
    return f


def thickened(p, out, nu, nv, t):
    """A sheet p with its back t behind it and closed edges."""
    n = nu * nv
    f = grid(nu, nv)
    v = np.concatenate([p + out * t / 2, p - out * t / 2])
    ring = np.concatenate([np.arange(nv), np.arange(1, nu) * nv + nv - 1, (nu - 1) * nv + np.arange(nv - 2, -1, -1), np.arange(nu - 2, -1, -1) * nv])
    a, b = ring[:-1], ring[1:]
    e = np.concatenate([np.stack([a, b, b + n], 1), np.stack([a, b + n, a + n], 1)])
    tri = np.concatenate([f, f[:, ::-1] + n, e])
    c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    if (c * out[f[:, 0]]).sum() < 0:
        tri = tri[:, ::-1]
    return v, tri


def cloth(seed):
    """The housing over the back: falls from the spine down both sides, stands a little off below."""
    nu, nv = 130, 216
    xs, s = np.linspace(-.755, .105, nu), np.linspace(-1, 1, nv)
    X, S = np.meshgrid(xs, s, indexing='ij')
    turn = np.clip(np.abs(S) / .72, 0, 1)
    ang = np.sign(S) * turn * 1.66  # from the middle line round the body to its widest place, from there straight down
    O = np.stack([X, 0 * X, np.full_like(X, 1.10)], 2).reshape(-1, 3)
    D = np.stack([0 * X, np.sin(ang), np.cos(ang)], 2).reshape(-1, 3)
    p, hit = ray(O, -D, .45)
    r = np.linalg.norm(p - O, axis=1).reshape(nu, nv)
    p = np.stack([X, r * np.sin(ang), 1.10 + r * np.cos(ang)], 2)
    fall = np.clip((np.abs(S) - .72) / .28, 0, 1)
    low = np.where(np.abs(S) < .72, p[..., 2], 0)
    for j in range(nv // 2, nv):
        for k in (j, nv - 1 - j):
            i = k - (1 if k >= nv // 2 else -1)
            if fall[0, k] > 0:
                f0 = fall[0, i]
                p[:, k, 1] = np.sign(S[0, k]) * np.maximum(np.abs(p[:, i, 1]), np.abs(p[:, k, 1]) * 0)
                p[:, k, 2] = p[:, i, 2] + (.842 - p[:, i, 2]) * (fall[0, k] - f0) / max(1 - f0, 1e-6)
    z = p[..., 2]
    hang = fall ** .8
    fold = hang * (.011 * np.sin(X * 47 + 1.5 * np.sin(X * 9) + (S > 0) * 2) + .005 * np.sin(X * 118 + seed))
    p[..., 1] += np.sign(S) * (fold + .012 * hang)
    d = np.linalg.norm(np.diff(p, axis=1), axis=2)
    t = np.concatenate([np.zeros((nu, 1)), np.cumsum(d, 1)], 1)
    t = t - (t[:, nv // 2 - 1] + t[:, nv // 2])[:, None] / 2
    t = t * .60 / np.abs(t).max(1, keepdims=True)  # the bands run level along the lower edge
    out = np.stack([0 * X, np.sin(ang), np.cos(ang)], 2)
    out /= np.linalg.norm(out, axis=2)[..., None]
    sag = .012 + .004 * hang
    v, f = thickened((p + out * sag[..., None]).reshape(-1, 3), out.reshape(-1, 3), nu, nv, .006)
    uv = np.stack([(X - xs[0]) / (xs[-1] - xs[0]), .5 + t / 1.70], 2).reshape(-1, 2)
    uv = np.concatenate([uv, uv])
    # a fringe of twisted threads with small beads along the lower edges
    L, R = [], np.random.default_rng(seed)
    for j, sg in ((0, -1), (nv - 1, 1)):
        e = (p + out * sag[..., None])[:, j]
        xq = np.linspace(xs[0] + .004, xs[-1] - .004, 150)
        root = np.stack([xq, np.interp(xq, xs, e[:, 1]) + sg * .001, np.interp(xq, xs, e[:, 2]) + .004], 1)
        L.append(strands(root, np.tile([0, sg * .02, -1.], (150, 1)), .060, .0030, 5, seed + j, GOLD if 1 else RED, 0., .002))
    return dict(v=v, t=f, uv=uv[f], img=pattern(), name='cloth'), dict(zip(('v', 't', 'rgb'), together(*L)), name='fringe')


def pattern(n=1536):
    """Woven and sewn work: rows of rosettes, a feather band, a chequer and gold edges. Its order is ours."""
    y, x = np.mgrid[0:n, 0:n] / n
    X, T = x * .86, np.abs(1 - y - .5) * 1.70  # metres along the horse, metres down from the spine
    c = np.zeros((n, n, 3)) + np.array(RED, float)
    def lay(m, rgb):
        c[m] = np.array(rgb, float)
    edge = np.minimum(X, .86 - X)
    end = .60
    field = (T < .42)
    # field: rosettes in a net of blue lozenges
    a, b = X / .086, T / .086
    p, q = (a + b), (a - b)
    line = np.minimum(np.abs(p - np.round(p)), np.abs(q - np.round(q)))
    lay(field & (line < .055), GOLD)
    pc, qc = np.floor(p) + .5, np.floor(q) + .5
    cx, cy = (pc + qc) / 2 * .086, (pc - qc) / 2 * .086
    r, th = np.hypot(X - cx, T - cy), np.arctan2(T - cy, X - cx)
    lay(field & ((np.floor(p) + np.floor(q)) % 2 == 0) & (line >= .055), BLUE)
    lay(field & (r < .0225 * (.72 + .28 * np.abs(np.cos(th * 4)))), LINEN)
    lay(field & (r < .0085), GOLD)
    # bands below the field
    def band(t0, t1):
        return (T >= t0) & (T < t1)
    lay(band(.42, .432), GOLD)
    f = band(.432, .502)
    k = (X / .024) % 1 - .5
    h = (T - .432) / .070
    tip = np.sqrt(np.clip(1 - np.clip((h - .55) / .45, 0, 1) ** 2, 0, 1)) * .46
    lay(f, LINEN)
    lay(f & (np.abs(k) < tip), BLUE)
    lay(f & (np.abs(k) < tip) & (np.floor(X / .024) % 2 == 0), RED)
    lay(f & (np.abs(k) < .05) & (h < .9), GOLD)
    lay(band(.502, .514), GOLD)
    f = band(.514, .556)
    ch = (np.floor(X / .014) + np.floor((T - .514) / .014)) % 3
    for i, rgb in enumerate((BLUE, LINEN, RED)):
        lay(f & (ch == i), rgb)
    lay(T >= .556, GOLD)
    s = edge < .050
    lay(s, BLUE)
    d = (T / .034) % 1 - .5
    lay(s & (np.hypot((edge - .025) / .034, d) < .32), LINEN)
    lay(s & (np.hypot((edge - .025) / .034, d) < .14), RED)
    lay((edge < .007) | ((edge > .043) & (edge < .050)), GOLD)
    lay(T < .010, GOLD)
    thread = 1 + .07 * np.sin(x * n * np.pi / 2) * np.sin(y * n * np.pi / 2) + .05 * np.random.default_rng(3).normal(0, 1, (n, n))
    wear = 1 + .05 * np.sin(X * 31 + 3 * np.sin(T * 17)) + .04 * np.sin(T * 47 + X * 13)
    return np.clip(c * (thread * wear)[..., None], 0, 255)


def strap(line, wide, off, rgb, name, thick=.008, bead=None, across=None):
    """A flat strap laid along points on the horse. line: (k, 3) on or near the surface, across: direction of its width."""
    line = np.asarray(line, float)
    M = Points(line.astype(F))
    e = .004
    g = np.stack([np.asarray(skin_at(half(Points((line + a).astype(F))))) - np.asarray(skin_at(half(Points((line - a).astype(F))))) for a in np.eye(3) * e], 1)
    g /= np.linalg.norm(g, axis=1)[:, None] + 1e-9
    d = np.gradient(line, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9
    side = np.cross(g, d)
    side /= np.linalg.norm(side, axis=1)[:, None] + 1e-9
    nv = 15
    w = np.linspace(-1, 1, nv)
    p = line[:, None] + side[:, None] * (w * wide / 2)[None, :, None]
    q = p.reshape(-1, 3)
    for _ in range(4):  # every point back to the surface
        dist = np.asarray(skin_at(half(Points(q.astype(F)))), float)
        q = q - np.repeat(g, nv, 0) * (dist * .9)[:, None]
    q = q + np.repeat(g, nv, 0) * (off + thick / 2 * (1 - .5 * np.tile(np.abs(w), len(line)) ** 4))[:, None]
    v, f = thickened(q, np.repeat(g, nv, 0), len(line), nv, thick)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    col = np.tile(np.array(rgb, float), (len(v), 1))
    W, S = np.tile(np.tile(w, len(line)), 2), np.tile(np.repeat(s, nv), 2)
    if bead is not None:
        col = bead(W, S, col)
    return v, f, col


def disc(c, n, r, rgb=GOLD, h=.010, petals=8):
    """A gold boss with a rosette worked in it, facing n."""
    n = np.asarray(n, float) / np.linalg.norm(n)
    a = np.cross(n, [0, 0, 1.] if abs(n[2]) < .9 else [1., 0, 0])
    a /= np.linalg.norm(a)
    b = np.cross(n, a)
    R, T = np.meshgrid(np.linspace(0, 1, 16), np.linspace(0, 2 * np.pi, 49), indexing='ij')
    z = h * (1 - R ** 3) + h * .30 * np.abs(np.cos(T * petals / 2)) * np.sin(np.clip((R - .25) / .6, 0, 1) * np.pi) + h * .5 * np.exp(-((R / .2) ** 2)) + h * .3 * np.exp(-((R - .92) / .05) ** 2)
    v = np.asarray(c) + (a * (R * np.cos(T))[..., None] + b * (R * np.sin(T))[..., None]) * r + n * z[..., None]
    f = grid(16, 49)
    v = v.reshape(-1, 3)
    if (np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]) @ n).sum() < 0:
        f = f[:, ::-1]
    shade = (.80 + .28 * np.clip(z / z.max(), 0, 1)).reshape(-1)
    return v, f, np.array(rgb, float) * shade[:, None]


def pipe(line, r, rgb, n=12):
    line, r = np.asarray(line, float), np.broadcast_to(r, len(line))
    d = np.gradient(line, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    up = np.where(np.abs(d[:, 2:]) > .9, [[1., 0, 0]], [[0, 0, 1.]])
    a = np.cross(d, up)
    a /= np.linalg.norm(a, axis=1)[:, None]
    b = np.cross(d, a)
    w = np.linspace(0, 2 * np.pi, n, endpoint=False)
    v = (line[:, None] + (a[:, None] * np.cos(w)[:, None] + b[:, None] * np.sin(w)[:, None]) * r[:, None, None]).reshape(-1, 3)
    i = np.arange((len(line) - 1) * n)
    j = i // n * n + (i + 1) % n
    f = np.concatenate([np.stack([i, j, j + n], 1), np.stack([i, j + n, i + n], 1)])
    c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    if (c * (v[f[:, 0]] - np.repeat(line, n, 0)[f[:, 0]])).sum() < 0:
        f = f[:, ::-1]
    return v, f, np.tile(np.array(rgb, float), (len(v), 1))


def smooth(pts, n):
    p = np.asarray(pts, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    return Curve(s, p)(np.linspace(0, s[-1], n))


def around(c, u, w, n, r=.45):
    """A closed line round the horse, in the plane of u and w through c."""
    a = np.linspace(0, 2 * np.pi, n)
    d = np.cos(a)[:, None] * np.asarray(u, float) + np.sin(a)[:, None] * np.asarray(w, float)
    p, _ = ray(np.tile(np.asarray(c, float), (n, 1)), -d, r)
    return p


def studs(rgb, every, wide=.55):
    def f(W, S, col):
        k = (S / every) % 1 - .5
        m = np.hypot(k, W * wide) < .30
        col[m] = np.array(rgb, float)
        col[np.abs(W) > .84] = np.array(GOLD, float) * .92
        return col
    return f


def rows(*colours):
    def f(W, S, col):
        k = np.clip(((W + 1) / 2 * len(colours)).astype(int), 0, len(colours) - 1)
        cc = np.array(colours, float)[k]
        return cc * (.86 + .20 * np.abs(np.sin(S / .012 * np.pi)))[:, None]
    return f


def harness():
    L = []
    P = lambda u, v, y: np.array(at(u, v, y))
    def head_ring(u, tilt=0., n=60):  # a strap round the head at u
        c, a, b = P(u, -.03, 0), np.array([-SU, 0, CU]), np.array([0, 1., 0])
        a = a * np.cos(tilt) + np.array([CU, 0, SU]) * np.sin(tilt)
        return around(c, a, b, n, .25)
    st = studs(GOLD, .022)
    L.append(strap(head_ring(.375, n=300), .020, .001, LEATHER, 'n', bead=st))                           # noseband
    brow = head_ring(.070, -.35, 480)
    q = np.asarray(face(Points(brow.astype(F)))[1])
    first = np.flatnonzero((q > -.050) & (np.roll(q, 1) <= -.050))[0]
    brow = np.roll(brow, -first, 0)
    L.append(strap(brow[np.roll(q, -first) > -.050], .022, .001, LEATHER, 'b', bead=st))                     # brow and throat
    for s in (1, -1):
        cheek = smooth([P(.055, -.045, s * .075), P(.150, -.052, s * .085), P(.26, -.046, s * .07), P(.375, -.026, s * .045), P(.440, -.026, s * .044)], 220)
        L.append(strap(cheek, .018, .001, LEATHER, 'c', bead=st))
        L.append(disc(P(.378, -.022, s * .046), (0, s, .05), .021))
        L.append(disc(P(.066, -.040, s * .083), (.1, s, .1), .026))
        L.append(pipe(smooth([P(.440, -.026, s * .050), P(.452, -.040, s * .056), P(.462, -.026, s * .056), P(.452, -.012, s * .053), P(.440, -.026, s * .050)], 24), .0035, GOLD, 8))   # ring of the bit
        # blinker: a small shaped plate behind the eye, standing out
        U, V = np.meshgrid(np.linspace(-1, 1, 21), np.linspace(-1, 1, 21), indexing='ij')
        a, b = U * np.sqrt(1 - V ** 2 / 2), V * np.sqrt(1 - U ** 2 / 2)
        q = np.array([P(.118 + .030 * i, .022 + .034 * j, s * (.098 + .016 * (i + 1) / 2 + .004 * (1 - i * i - j * j))) for i, j in zip(a.ravel(), b.ravel())])
        v, f = thickened(q, np.tile([0, s, 0.], (len(q), 1)), 21, 21, .005)
        r = np.tile(np.hypot(a, b).ravel(), 2)
        col = np.where((r > .82)[:, None], np.array(GOLD, float), np.array(BLUE, float))
        col[np.tile((np.hypot(a.ravel(), b.ravel() * 1.7) < .52), 2)] = LINEN
        col[r < .22] = DARK
        L.append((v, f, col))
    bands = rows(GOLD, BLUE, GOLD, RED, GOLD, LINEN, GOLD, BLUE, GOLD)
    c = np.array([.485, 0, 1.20])
    L.append(strap(around(c, (-.66, 0, .75), (0, 1, 0), 420), .105, .003, GOLD, 'neck', .012, bead=bands))      # the broad neck band that takes the pull
    L.append(strap(around((.165, 0, 1.05), (.06, 0, 1), (0, 1, 0), 420), .060, .003, LEATHER, 'girth', .010, bead=studs(GOLD, .034)))
    # the yoke saddle: a pad, and over it the forked gilded saddle with its knob and the rings of the reins
    pad = around((.225, 0, 1.12), (0, 0, 1), (0, 1, 0), 121)[:, :]
    pad = pad[np.r_[91:120, 0:31]]
    L.append(strap(pad, .150, .004, LINEN, 'pad', .022, bead=lambda W, S, col: np.where((np.abs(W) > .80)[:, None], np.array(RED, float), col * (.94 + .06 * np.cos(S * 260))[:, None])))
    arm = pad[2:-2] + 0
    out = arm - [.225, 0, 1.12]
    out /= np.linalg.norm(out, axis=1)[:, None]
    line = smooth(arm + out * .046, 60)
    L.append(pipe(line, .0125 + .010 * np.sin(np.linspace(0, 1, 60) * np.pi) ** 2, GOLD, 16))
    top = line[30]
    L.append(pipe([top + [0, 0, z] for z in (0, .02, .035, .050, .066, .080, .088)], [.024, .019, .014, .024, .030, .022, .004], GOLD, 20))
    for e in (line[0], line[-1]):
        L.append(disc(e + [0, np.sign(e[1]) * .008, 0], (0, np.sign(e[1]), 0), .030))
    for s in (1, -1):
        q = line[30 + s * 13]
        a = np.linspace(0, 2 * np.pi, 25)
        L.append(pipe(np.stack([q[0] + 0 * a, q[1] + s * .012 + .020 * np.cos(a), q[2] + .024 + .020 * np.sin(a)], 1), .0040, GOLD, 8))
    v, f, c = together(*L)
    return dict(v=v, t=f, rgb=c, name='harness'), line


def plumes(seed):
    """Ostrich feathers in a gilded socket on the poll: broad, soft-edged, with tips that curl over."""
    base = np.array([.852, 0, 1.900])
    R, L = np.random.default_rng(seed), []
    L.append(pipe([base + [0, 0, z] for z in (-.035, -.015, .0, .012, .030, .055, .060)], [.030, .034, .034, .024, .022, .036, .012], GOLD, 24))
    L.append(disc(base + [.034, 0, -.004], (1, 0, .1), .026))
    for a, lean, long, rgb in ((-.30, -.02, .40, RED), (.30, -.02, .40, RED), (-.155, .035, .46, BLUE), (.155, .035, .46, BLUE), (0, .085, .52, LINEN), (-.08, -.03, .47, LINEN), (.08, -.03, .47, LINEN)):
        s = np.linspace(0, 1, 40)
        x = -.10 * s ** 1.5 + lean * s - .085 * np.clip((s - .72) / .28, 0, 1) ** 2
        rib = base + [0, 0, .050] + np.stack([x, np.sin(a) * long * s * (1 - .1 * s), long * (s - .16 * s ** 3 - .13 * np.clip((s - .74) / .26, 0, 1) ** 2)], 1)
        L.append(pipe(rib, np.interp(s, [0, 1], [.0042, .0012]), np.array(rgb) * .55 + 90, 6))
        d = np.gradient(rib, axis=0)
        d /= np.linalg.norm(d, axis=1)[:, None]
        n = 300
        for sg in (1, -1):
            t = np.sort(R.uniform(.10, 1, n))
            r0 = np.stack([np.interp(t, s, rib[:, i]) for i in range(3)], 1)
            dd = np.stack([np.interp(t, s, d[:, i]) for i in range(3)], 1)
            side = np.stack([-.25 * np.ones(n) * np.abs(sg), sg * np.cos(a) * np.ones(n), 0 * t], 1)
            way = side + dd * .75 + R.normal(0, .12, (n, 3))
            wide = .085 * np.sin(np.clip(.10 + t * .86, 0, 1) * np.pi) ** .55 + .008
            v, f, c = strands(r0, way, 1., .0026, 7, seed + int(100 * a) + sg * 3 + 40, rgb, .30, .010)
            k = np.repeat(wide, 7 * 5)[:, None]
            v = np.repeat(r0, 35, 0) + (v - np.repeat(r0, 35, 0)) * k
            # strands() made them a metre long: give the thickness back
            m = v.reshape(n, 7, 5, 3).mean(2, keepdims=True)
            e = v.reshape(n, 7, 5, 3) - m
            e = e / (np.linalg.norm(e, axis=3, keepdims=True) + 1e-9) * np.linspace(.0036, .0012, 7)[None, :, None, None]
            L.append(((m + e).reshape(-1, 3), f, c))
    v, f, c = together(*L)
    return dict(v=v, t=f, rgb=c, name='plumes')


# ---------- standing ----------
def stand(v, turn, nod, paw):
    """Small turns after the shape is made: the neck and head to one side, one foreleg resting."""
    v = np.array(v, float)
    x, y, z = v.T.copy()
    t = np.clip((x - .38 + (z - 1.15) * .45) / .62, 0, 1) * (z > .95)
    t = t * t * (3 - 2 * t)
    a = turn * t
    px = .45
    v[:, 0], v[:, 1] = px + (x - px) * np.cos(a) - y * np.sin(a), (x - px) * np.sin(a) + y * np.cos(a)
    b = nod * np.clip((x - .72) / .12, 0, 1) * (z > 1.2)
    dx, dz = v[:, 0] - .80, v[:, 2] - 1.80
    v[:, 0], v[:, 2] = .80 + dx * np.cos(b) + dz * np.sin(b), 1.80 + dz * np.cos(b) - dx * np.sin(b)
    for sx, sy, k in paw:  # which leg, how far its foot stands from the plain place
        leg = (np.sign(y) == sy) & (np.abs(x - sx) < .30) & (z < .95) & (np.abs(y) > .02)
        w = np.clip((.95 - z) / .90, 0, 1)
        v[:, 0] += np.where(leg, k * w * w * (3 - 2 * w) * np.clip((np.abs(y) - .02) / .05, 0, 1), 0)
    return v


HORSES = {
    'stallion': dict(coat=((134, 74, 42), DARK, (176, 122, 84)), hair=(34, 26, 24), turn=.20, nod=.05, paw=[(.45, 1, .09), (-.62, -1, -.12), (-.62, 1, .05)], seed=3),
    'second': dict(coat=((96, 48, 30), (26, 20, 20), (138, 84, 58)), hair=(26, 20, 20), turn=-.10, nod=-.06, paw=[(.45, -1, .07), (-.62, 1, -.10)], seed=6),
}


def stallion(name):
    h = HORSES[name]
    v, f = solid()
    put = lambda q: stand(q, h['turn'], h['nod'], h['paw'])
    parts = [dict(v=put(v), t=f, rgb=paint(v, h['coat'], h['seed']), name='coat')]
    M = lambda G: half(G)
    ev, ef = surface(lambda G: eyes(M(G))[0], (.86, .03, 1.62), (1.02, .10, 1.78), .0016)
    ev = np.concatenate([ev, ev * [1, -1, 1]])
    ef = np.concatenate([ef, ef[:, ::-1] + len(ev) // 2])
    parts.append(dict(v=put(ev), t=ef, rgb=np.tile(np.array((26, 14, 10), float), (len(ev), 1)), name='horse-eye', kind=1.))
    w, g = surface(lambda G: hooves(M(G)), (-.70, -.23, -.004), (.60, .23, .085), .0032)
    parts.append(dict(v=put(w), t=g, rgb=np.array((66, 54, 46), float) * (1 + .04 * np.sin(w[:, 2] * 420) + .10 * noise(w, 40, 4))[:, None], name='hoof'))
    for made, n in ((mane(h['hair'], h['seed']), 'mane'), (tail(h['hair'], h['seed']), 'tail')):
        parts.append(dict(v=put(made[0]), t=made[1], rgb=made[2], name=n))
    parts += [dict(p, v=put(p['v'])) for p in (harness()[0], *cloth(h['seed']), plumes(h['seed']))]
    for p in parts:
        if p['name'] in LOOSE:
            p['under'] = wrap(p['v'], np.asarray(p['t']), *LOOSE[p['name']])
    return parts


LOOSE = dict(mane=(.0050, 1.0, .20), tail=(.0050, 1.0, .20), fringe=(.0030, .9, .20), plumes=(.0045, 1.0, .20))


COUNT = dict(coat=9000, hoof=500, mane=5200, tail=3400, harness=5200, cloth=2600, fringe=900, plumes=6500, **{'horse-eye': 160})


def fastenings(name):
    """Where the reins pass: the two rings at the saddle and the two rings of the bit, left and right, after the turn of the head."""
    h, (_, line) = HORSES[name], harness()
    p = [line[30 + s * 13] + [0, s * .012, .024] for s in (1, -1)] + [at(.455, -.026, s * .055) for s in (1, -1)]
    p = np.array(p)
    if p[0, 1] < p[1, 1]:
        p[:2] = p[:2][::-1]
    return stand(p, h['turn'], h['nod'], [])
