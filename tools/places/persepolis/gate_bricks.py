#!/usr/bin/env python3
"""The glazed walls of the gate at Tol-e Ajori, 3.5 km west of the later terrace: bulls and dragons in moulded brick.

    python3 tools/places/persepolis/gate_bricks.py [preview.jpg]   # writes crew-gate.glb, -colour.webp, -form.webp

What is known (Askari Chaverdi, Callieri and Matin, Iranica Antiqua 52, 2017): bricks of 33 x 33 x 8 cm; at the foot five dark
courses, then a band of yellow, white and dark squares between two yellow courses, a dark course and three courses of open rosettes;
above them moulded bulls and mushkhushshu dragons, turned both ways, as on the Ishtar Gate of Babylon. Blue was measured in the glaze.
What is ours: how many rows of animals there were, the top of the wall, its height, and each line of the animals. They are
drawn anew here in the manner of Babylon; no photograph was used.
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage.measure import marching_cubes

HERE = os.path.dirname(os.path.abspath(__file__))
for p in ('..', '.'):
    sys.path.insert(0, os.path.join(HERE, p))
from press import point_normals, press, side  # noqa: E402
from relief_beasts import bend, foot, ribs  # noqa: E402
from sculpt import Grid, Points, chain, curls, egg, join, moved, near, write  # noqa: E402
from sculptures import Shape  # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'persepolis')
PX, C, SS = 1024, 26, 2  # width of ten bricks and height of one course in the picture; drawn at twice that size
K = PX * SS / 3.333  # drawn pixels to the metre
COURSE = C * SS / K
BLUE, OCHRE, CREAM, AZURE, DARK, BUFF, GREEN = (18, 58, 128), (206, 146, 58), (226, 216, 186), (62, 132, 160), (12, 26, 58), (196, 150, 104), (54, 128, 104)
rng = np.random.default_rng(539)


# ---------- the two animals; x along the wall, z up, seen from -y ----------
def bull(G):
    T = chain(G, [(-.60, 0, .84, .235), (-.25, 0, .81, .250), (.18, 0, .84, .275), (.48, 0, .92, .285)], .7, k=.12) - .012 * ribs(G, -.22, .20, .62, 1.0, 5)
    T = join(T, egg(G, (-.64, -.08, .80), (.23, .15, .29)), .04)
    T = join(T, egg(G, (.46, -.11, .80), (.20, .14, .30)), .04)
    legs = None
    for pts in ([(-.56, .08, .70, .15), (-.42, .08, .46, .090), (-.52, .08, .25, .052), (-.46, .08, .09, .050)], [(-.72, -.10, .68, .17), (-.74, -.12, .46, .104), (-.90, -.12, .26, .055), (-.86, -.12, .09, .052)],
                [(.42, .08, .66, .13), (.38, .08, .40, .074), (.30, .08, .23, .050), (.32, .08, .09, .050)], [(.54, -.12, .66, .14), (.66, -.13, .42, .080), (.74, -.13, .23, .053), (.77, -.13, .09, .051)]):
        q = chain(G, pts, k=.04)
        legs = q if legs is None else join(legs, q, .012)
    hoof = None
    for x, y in ((-.43, .08), (-.83, -.12), (.35, .08), (.81, -.13)):
        q = chain(G, [(x - .02, y, .085, .050), (x + .015, y, .024, .066)])
        hoof = q if hoof is None else np.minimum(hoof, q)
    neck = join(chain(G, [(.48, -.02, .98, .29), (.70, -.03, 1.05, .225), (.86, -.04, 1.12, .165)], .72, k=.08), chain(G, [(.62, -.02, .74, .10), (.80, -.03, .84, .085), (.90, -.04, .98, .06)], .5), .06)
    head = chain(G, [(.90, -.06, 1.16, .145), (1.05, -.07, 1.04, .112), (1.16, -.07, .93, .085)], .8, k=.05)
    muzzle = egg(G, (1.185, -.08, .905), (.074, .066, .066))
    nostril, mouth = egg(G, (1.215, -.145, .925), (.016, .014, .012)), chain(G, [(1.10, -.145, .868, .007), (1.21, -.135, .860, .007)])
    lid, eye, pupil = egg(G, (.985, -.165, 1.125), (.054, .024, .036)), egg(G, (.988, -.181, 1.122), (.040, .020, .023)), egg(G, (.994, -.198, 1.122), (.016, .009, .018))
    ear = egg(moved(G, (.800, -.15, 1.225), pitch=14), (0, 0, 0), (.105, .028, .042))
    horn = chain(G, bend([(.925, -.07, 1.270, .042), (.965, -.07, 1.40, .036), (1.08, -.07, 1.485, .026), (1.20, -.07, 1.46, .009)]))
    tail = chain(G, bend([(-.80, -.02, .98, .040), (-.97, -.03, .90, .034), (-1.03, -.03, .62, .027), (-1.02, -.03, .40, .028)]))
    tuft = chain(G, [(-1.02, -.03, .40, .034), (-1.03, -.03, .28, .058), (-1.01, -.03, .15, .012)]) - .006 * np.sin(G.z * 60 + G.x * 90)
    curl = curls(G.x + .2 * G.z, G.z - .15 * G.x, .062)
    lock = lambda d, *a: np.maximum(np.maximum.reduce([np.abs(d) - .010, *np.broadcast_arrays(*a, G.x + G.y + G.z)[:-1]]), -9) - .014 * curl * near(np.maximum.reduce(np.broadcast_arrays(*a)), .02)
    whole = join(T, neck, .06)
    ridge = lock(whole, np.interp(G.x, [-.9, -.3, .3, .7, .95], [.99, .975, 1.03, 1.17, 1.27]).astype(np.float32) - G.z, G.x - .88)  # along the back and the nape
    belly = lock(T, G.z - .625, np.abs(G.x + .06) - .36)
    bib = lock(whole, .72 - G.x + .0 * G.z, G.z - 1.00 + 1.2 * (.80 - G.x), .62 - G.z)
    top = egg(G, (.905, -.08, 1.275), (.090, .085, .052)) - .012 * curls(G.x, G.z, .046)
    haunch = lock(legs, np.abs(G.z - .36) - .10, G.x + .66)
    return [(T, OCHRE, .05), (legs, OCHRE, .05), (neck, OCHRE, .06), (head, OCHRE, .03), (hoof, AZURE, .006), (muzzle, OCHRE, .015), (nostril, DARK, .002), (mouth, DARK, .002), (lid, OCHRE, .004), (eye, CREAM, .002), (pupil, DARK, .001),
            (ear, OCHRE, .004), (horn, CREAM, .008), (tail, OCHRE, .02), (tuft, AZURE, .01), (ridge, AZURE, .003), (belly, AZURE, .003), (bib, AZURE, .003), (top, AZURE, .005), (haunch, AZURE, .003)]


def dragon(G):
    """The mushkhushshu of the god Marduk: a snake's head with a horn, scales, a lion's forelegs, an eagle's hind legs, a sting on the tail."""
    row = np.floor((G.z + .35 * G.x) / .038)
    u = ((G.x - .35 * G.z) / .044 + .5 * np.mod(row, 2)) % 1 - .5
    w = (G.z + .35 * G.x) / .038 - row
    scale = np.clip(1 - np.hypot(u * 1.7, (w - .9) * .95), 0, 1)
    T = chain(G, [(-.56, 0, .74, .150), (-.20, 0, .74, .128), (.15, 0, .78, .140), (.36, 0, .85, .158)], .75, k=.10)
    T = join(T, egg(G, (-.58, -.06, .70), (.16, .11, .19)), .05)
    neck = chain(G, bend([(.38, -.01, .90, .150), (.56, -.02, 1.08, .098), (.64, -.02, 1.28, .070), (.72, -.02, 1.40, .066)]), .85, k=.05)
    T = join(T, neck, .06) - .013 * scale
    fore = None
    for pts in ([(.32, .08, .72, .11), (.32, .08, .44, .068), (.24, .08, .22, .046), (.30, .08, .08, .044)], [(.42, -.10, .72, .12), (.54, -.11, .46, .074), (.62, -.11, .22, .050), (.66, -.11, .08, .046)]):
        q = chain(G, pts, k=.04)
        fore = q if fore is None else join(fore, q, .012)
    F = [foot(G, x, y, .06, .70) for x, y in ((.36, .08), (.72, -.11))]
    paw, claw = np.minimum(F[0][0], F[1][0]), np.minimum(F[0][1], F[1][1])
    thigh = join(chain(G, [(-.50, .07, .66, .12), (-.40, .07, .44, .075)], k=.04), chain(G, [(-.62, -.09, .66, .14), (-.62, -.10, .44, .085)], k=.04), .012) - .008 * np.abs(np.sin(G.z * 75 + 22 * np.abs(np.sin(G.x * 34)))) ** .6
    shin, talon = None, None
    for x, y, hip in ((-.46, .07, -.40), (-.78, -.10, -.62)):
        q = chain(G, [(hip, y, .42, .046), (x - .02, y, .24, .030), (x + .03, y, .085, .032)], k=.02) - .004 * np.abs(np.sin(G.z * 120))
        for a, b in ((.17, -.02), (.15, .055), (-.10, .0)):
            q = np.minimum(q, chain(G, [(x + .03, y, .075, .030), (x + .03 + a * .6, y - b, .055, .024), (x + .03 + a, y - b, .035, .020)]))
            t = chain(G, [(x + .03 + a, y - b, .040, .018), (x + .03 + a * 1.28, y - b, .018, .004)])
            talon = t if talon is None else np.minimum(talon, t)
        shin = q if shin is None else np.minimum(shin, q)
    head = join(chain(G, [(.72, -.02, 1.42, .068), (.86, -.03, 1.415, .056), (1.00, -.03, 1.385, .036)], .9, k=.03), egg(G, (.775, -.05, 1.445), (.060, .05, .042)), .02)
    jaw = chain(G, [(.78, -.03, 1.365, .034), (.97, -.03, 1.340, .018)])
    tongue = np.minimum(chain(G, [(.98, -.04, 1.362, .009), (1.08, -.04, 1.362, .008), (1.15, -.04, 1.395, .003)]), chain(G, [(1.08, -.04, 1.362, .008), (1.15, -.04, 1.330, .003)]))
    eye, pupil = egg(G, (.805, -.095, 1.440), (.026, .016, .017)), egg(G, (.810, -.109, 1.440), (.010, .008, .012))
    horn = chain(G, [(.755, -.03, 1.48, .021), (.765, -.03, 1.58, .017), (.80, -.03, 1.655, .005)])
    lock = chain(G, bend([(.685, -.05, 1.45, .020), (.62, -.05, 1.44, .018), (.585, -.05, 1.37, .016), (.605, -.05, 1.315, .016), (.64, -.05, 1.335, .010)]))
    mane = chain(G, bend([(.66, -.02, 1.47, .018), (.555, -.02, 1.30, .024), (.49, -.02, 1.12, .026), (.30, -.02, 1.02, .018)])) - .010 * np.abs(np.sin((G.z + G.x) * 62)) ** .5
    tail = chain(G, bend([(-.68, -.01, .82, .070), (-.84, -.02, .90, .050), (-.92, -.02, 1.08, .040), (-.90, -.02, 1.30, .032), (-.95, -.02, 1.46, .026)]), k=.03) - .006 * scale
    sting = np.minimum(chain(G, bend([(-.95, -.02, 1.46, .028), (-1.00, -.02, 1.55, .026), (-1.09, -.02, 1.56, .018), (-1.13, -.02, 1.49, .004)])), egg(G, (-.965, -.02, 1.49), (.040, .035, .045)))
    return [(T, CREAM, .03), (fore, CREAM, .03), (paw, CREAM, .015), (claw, OCHRE, .003), (thigh, CREAM, .03), (shin, OCHRE, .015), (talon, AZURE, .003), (tail, CREAM, .02), (sting, OCHRE, .004), (head, CREAM, .02), (jaw, CREAM, .008), (tongue, OCHRE, .001),
            (eye, OCHRE, .002), (pupil, DARK, .001), (horn, OCHRE, .004), (lock, OCHRE, .003), (mane, OCHRE, .004)]


def beast(fn, tall):
    """Height and colour of one animal on a panel of ten bricks by eighteen courses, walking right."""
    G, S = Grid((-1.25, -.40, -.03), (1.25, .30, 1.72), .008), Shape(fn)
    v, t, _, _ = marching_cubes(np.broadcast_to(S.dist(G), G.shape).astype(np.float32), 0, spacing=(G.step,) * 3)
    v = v + G.lo
    n = point_normals(v, t)
    n = n if ((v - v.mean(0)) * n).sum() > 0 else -n
    c = np.clip(S.paint(Points(v), None), 0, 255)
    s = tall / v[:, 2].max()
    H, W, k = 18 * C * SS, PX * SS, K * s
    box = (-W / k / 2, -.10 / s, W / k, H / k)
    d, gx, gy, col, m = side(v, t, c[t], n, k, box)
    d, gx, gy, col, m = (q[:H, :W] for q in (d, gx, gy, col, m))
    z = nd.gaussian_filter(press(d * s, gx, gy, m, K, .042, 1.3, .016, .14), .8)
    return z, col, m


# ---------- bricks ----------
def bricks(rows, glazed=True, seed=0):
    """A field of bricks: joints, small differences from brick to brick, waves and chips in the glaze."""
    q = np.random.default_rng(seed)
    H, W = rows * C * SS, PX * SS
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = (y // (C * SS)).astype(int)
    b = W / 10
    u = (x + b / 2 * (r % 2)) % W
    i = (u // b).astype(int)
    dx, dy = np.minimum(u % b, b - u % b), np.minimum(y % (C * SS), C * SS - y % (C * SS))
    wob = nd.gaussian_filter(q.standard_normal((H, W)), 5, mode='wrap') * 9
    edge = np.minimum(dx, dy) + wob
    joint = np.clip(1.6 - edge / 1.7, 0, 1)
    pillow = -np.exp(-np.maximum(edge, 0) / 4.) * .0035
    tilt = q.normal(0, .0011, (rows, 10))[r, i] * ((u % b) / b - .5) * 2 + q.normal(0, .0007, (rows, 10))[r, i] * (y % (C * SS)) / (C * SS)
    out = q.normal(0, .0007, (rows, 10))[r, i]
    soft = nd.gaussian_filter(q.standard_normal((H, W)), 7, mode='wrap') * 12
    fine = nd.gaussian_filter(q.standard_normal((H, W)), 1.4, mode='wrap') * 4
    z = pillow + tilt + out + soft * (.00022 if glazed else .0005) + fine * (.00002 if glazed else .0005) - joint * .004
    tone, hue = q.normal(1, .13, (rows, 10))[r, i], q.normal(0, 1, (rows, 10))[r, i]
    chips = nd.gaussian_filter(q.standard_normal((H, W)), 6, mode='wrap') * 20 - np.minimum(edge, 30) * .17
    chip = np.clip((chips - .9) * 5, 0, 1)
    speck = nd.gaussian_filter(q.standard_normal((H, W)), 2.2, mode='wrap') * 8
    chip = np.maximum(chip, np.clip((speck - 3.0) * 3, 0, 1))
    return dict(z=z, joint=joint, tone=tone, hue=hue, chip=chip, soft=soft, fine=fine, r=r, i=i, u=u, b=b, x=x, y=y)


def glaze(f, colour, z=0., m=None):
    """Put glaze colours over a field of bricks. m: where an animal lies."""
    c = np.broadcast_to(np.asarray(colour, np.float32), (*f['z'].shape, 3)).copy()
    own = np.clip((c[..., 2] - c[..., 0]) / 90, 0, 1)  # blue bricks differ most from one another
    c = c * (1 + (f['tone'] - 1) * (.35 + .65 * own) + .05 * f['soft'] + .02 * f['fine'])[..., None] * (1 + np.stack([-.10 * f['hue'], .07 * f['hue'], .02 * f['hue']], -1) * (.12 + .88 * own)[..., None])
    h = f['z'] + z
    fall = np.clip(nd.gaussian_filter(h, 3) - nd.gaussian_filter(h, 14), -.004, .004) / .004
    c *= (1 + .16 * fall)[..., None]  # the glaze runs thin on ridges and pools in hollows
    body = np.array(BUFF, np.float32) * (1 + .10 * f['fine'])[..., None]
    k = f['chip'][..., None] * .85
    c = c * (1 - k) + body * k
    j = f['joint'][..., None]
    c = c * (1 - j * .75) + np.array((74, 66, 58), np.float32) * j * .75
    return c, h - f['chip'] * .0012, np.clip(1 - np.maximum(f['chip'], f['joint']), 0, 1)


def animal(fn, tall, seed):
    f = bricks(18, seed=seed)
    z, col, m = beast(fn, tall)
    c = np.where(m[..., None], col, np.array(BLUE, np.float32))
    return glaze(f, c, z, m), z


def frieze(rows, seed):
    """rows: from the top, one word for each course."""
    f = bricks(len(rows), seed=seed)
    H, W = f['z'].shape
    c, z = np.empty((H, W, 3), np.float32), np.zeros((H, W), np.float32)
    raw = np.zeros((H, W), bool)
    n = 40  # squares in ten bricks
    cell = np.floor(f['x'] / W * n).astype(int)
    for k, name in enumerate(rows):
        s = np.s_[k * C * SS:(k + 1) * C * SS]
        if name == 'squares':
            a = np.array([OCHRE, CREAM, DARK, CREAM], np.float32)[(cell[s] + k) % 4]
        else:
            a = np.array({'blue': BLUE, 'yellow': OCHRE, 'white': CREAM, 'rosette': BLUE, 'raw': BUFF}[name], np.float32)
        c[s] = a
        raw[s] = name == 'raw'
    first = [k for k, a in enumerate(rows) if a == 'rosette']
    for k in first[::3]:  # each open rosette is three courses high
        cy, R = (k + 1.5) * C * SS, 1.32 * C * SS
        for i in range(12):
            dx, dy = f['x'] - (i + .5) * W / 12, f['y'] - cy
            r, a = np.hypot(dx, dy) / R, np.arctan2(dy, dx)
            petal = np.abs(((a / (2 * np.pi) * 16) % 1) - .5) * 2
            leaf = (r > .34) & (r < .98 - .16 * petal ** 2.5) & (petal < .90)
            ring, eye = (r <= .30) & (r > .17), r <= .15
            c[leaf], c[ring], c[eye] = CREAM, OCHRE, CREAM
            z += np.where(leaf, .006 * np.sqrt(np.clip(1 - petal ** 2, 0, 1)), 0) + np.where(ring | eye, .008, 0)
    c, h, shine = glaze(f, c, nd.gaussian_filter(z, 1.2))
    return (c, h, np.where(raw, 0, shine)), z


def bare(rows, seed):
    f = bricks(rows, False, seed)
    c, h, _ = glaze(f, BUFF)
    return (c, h, np.zeros_like(h)), np.zeros_like(h)


def picture(q):
    """Colour, direction and shine at the final size."""
    (c, h, shine), z = q
    gy, gx = np.gradient(h)
    n = np.stack([-gx * K, -np.ones_like(h), gy * K], -1)
    hollow = np.clip((nd.gaussian_filter(z, 10) - z) / .012, 0, 1)
    c = c * (1 - .45 * hollow)[..., None]
    small = lambda a: a.reshape(a.shape[0] // SS, SS, a.shape[1] // SS, SS, *a.shape[2:]).mean((1, 3))
    n = small(n / np.linalg.norm(n, axis=-1, keepdims=True))
    return np.clip(small(c), 0, 255), n / np.linalg.norm(n, axis=-1, keepdims=True), small(shine), small(z)


LOW = ['blue'] + ['rosette'] * 3 + ['blue', 'yellow'] + ['squares'] * 3 + ['yellow'] + ['blue'] * 5 + ['raw'] * 3
TOP = ['blue', 'yellow'] + ['squares'] * 3 + ['yellow', 'blue'] + ['rosette'] * 3 + ['blue', 'yellow', 'white', 'blue']


def tiles():
    a, b = animal(bull, 1.34, 1), animal(dragon, 1.34, 2)
    back = lambda q: tuple(np.flip(v, 1) if v.ndim < 3 else np.flip(v, 1) for v in q)
    turn = lambda q: (q[0][:, ::-1], q[1][:, ::-1] * np.array([-1, 1, 1]), q[2][:, ::-1], q[3][:, ::-1])
    A, B = picture(a), picture(b)
    return [dict(bull=A, dragon=B, bull_back=turn(A), dragon_back=turn(B), patch=picture(bare(6, 9))),
            dict(low=picture(frieze(LOW, 3)), top=picture(frieze(TOP, 4)), blue=picture(frieze(['blue'] * 20, 5)), brick=picture(bare(20, 6)), white=picture(frieze(['white'] * 6, 7)))]


def lay(columns):
    colour, form, shine = np.zeros((2048, 2048, 3)), np.zeros((2048, 2048, 3)), np.zeros((2048, 2048))
    form[..., 1] = -1
    at, high = {}, {}
    for i, col in enumerate(columns):
        y = 0
        for name, (c, n, s, z) in col.items():
            h = min(c.shape[0], 2048 - y)
            r = np.s_[y:y + h, i * PX:(i + 1) * PX]
            colour[r], form[r], shine[r] = c[:h], n[:h], s[:h]
            at[name], high[name] = (i, y, h), z
            y += h
    return colour, form, shine, at, high


# ---------- the pieces of wall: x along the wall, the face at y = 0 looks to -y ----------
class Mesh:
    def __init__(self, at, high):
        self.at, self.high, self.v, self.n, self.uv, self.f = at, high, [], [], [], []

    def uvs(self, name, u, courses):
        """u: 0 to 1 along ten bricks; courses: counted down from the top of the tile."""
        i, y, h = self.at[name]
        return np.stack([(i * PX + 2.5 + np.clip(u, 0, 1) * (PX - 5)) / 2048, (y + np.clip(courses * C, .75, h - .75)) / 2048], -1)

    def add(self, v, n, uv, f):
        m = sum(len(q) for q in self.v)
        self.v.append(v), self.n.append(n), self.uv.append(uv), self.f.append(np.asarray(f) + m)

    def face(self, name, x0, x1, z0, rows, u0, u1, first=0, cells=(1, 1)):
        nx, nz = cells
        s, t = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, nz + 1))
        s, t = s.ravel(), t.ravel()  # t runs down
        U, R = u0 + (u1 - u0) * s, first + rows * t
        z = z0 + rows * COURSE * (1 - t)
        out = 0 * s
        if nx > 1:
            H = self.high[name]
            px, py = np.clip((U * (PX - 1)).astype(int), 0, PX - 1), np.clip((R * C).astype(int), 0, H.shape[0] - 1)
            out = nd.maximum_filter(H, 5)[py, px] * 1.25
            out[(s == 0) | (s == 1) | (t == 0) | (t == 1)] = 0
        v = np.stack([x0 + (x1 - x0) * s, -out, z], 1)
        a = (np.arange(nz)[:, None] * (nx + 1) + np.arange(nx)).ravel()
        f = np.concatenate([np.stack([a, a + nx + 1, a + nx + 2], 1), np.stack([a, a + nx + 2, a + 1], 1)])
        self.add(v, np.tile([0, -1., 0], (len(v), 1)), self.uvs(name, U, R), f)

    def done(self):
        return dict(v=np.concatenate(self.v), n=np.concatenate(self.n), uv=np.concatenate(self.uv), f=np.concatenate(self.f))


FULL, HALF = ['low', 'bull', 'gap', 'dragon', 'gap', 'bull', 'gap', 'dragon', 'top'], ['low', 'bull', 'gap', 'dragon', 'gap']
SIZE = dict(low=18, top=14, gap=3, bull=18, dragon=18)
WIDE = 3.333


def wall(at, high, stack, width=WIDE, u0=0., back=False, cells=(1, 1), animals=True):
    M, z = Mesh(at, high), 0.
    for k, name in enumerate(stack):
        n, u1 = SIZE[name], u0 + width / WIDE
        if name in ('bull', 'dragon') and animals:
            M.face(name + ('_back' if back else ''), -width / 2, width / 2, z, n, 0, 1, cells=cells)
        elif name in ('low', 'top'):
            M.face(name, -width / 2, width / 2, z, n, u0, u1)
        else:
            M.face('blue', -width / 2, width / 2, z, n, u0, u1, first=k % 3)
        z += n * COURSE
    return M.done(), z


def arch(at, high, half, spring, top, n=24):
    """The wall above the passage, with a border of rosettes round the arch."""
    M = Mesh(at, high)
    a = np.linspace(np.pi, 0, n + 1)
    R = 4 * COURSE
    ring = lambda r: np.stack([np.cos(a) * r, 0 * a, spring + np.sin(a) * r], 1)
    inner, outer = ring(half), ring(half + R)
    out_ = np.clip(outer, [-half, 0, 0], [half, 0, 99])
    u = np.linspace(0, 2, n + 1) % 1.0001
    f = np.concatenate([np.stack([np.arange(n), np.arange(n) + n + 1, np.arange(n) + n + 2], 1), np.stack([np.arange(n), np.arange(n) + n + 2, np.arange(n) + 1], 1)])
    f = f[:, ::-1]
    for i in range(n):  # one stone after another, so that the pattern never folds
        q = np.array([inner[i], inner[i + 1], out_[i + 1], out_[i]])
        s = np.array([i / n * 2 % 1, i / n * 2 % 1 + 2 / n])
        r1, r2 = np.hypot(q[3][0], q[3][2] - spring) - half, np.hypot(q[2][0], q[2][2] - spring) - half
        M.add(q, np.tile([0, -1., 0], (4, 1)), M.uvs('low', s[[0, 1, 1, 0]], 4.5 - np.array([0, 0, r2, r1]) / COURSE), [[0, 1, 2], [0, 2, 3]])
    z1 = top - 14 * COURSE
    for i in range(n):  # plain blue from the border up to the frieze
        x = out_[[i, i + 1], 0]
        z = out_[[i, i + 1], 2]
        if x[1] - x[0] < 1e-4:
            continue
        q = np.array([[x[0], 0, z[0]], [x[1], 0, z[1]], [x[1], 0, z1], [x[0], 0, z1]])
        M.add(q, np.tile([0, -1., 0], (4, 1)), M.uvs('blue', q[:, 0] / WIDE / 1.4 + .5, np.clip((z1 - q[:, 2]) / COURSE % 40, 0, 20)), [[0, 1, 2], [0, 2, 3]])
    M.face('top', -half, half, z1, 14, .5 - half / WIDE / 1.4, .5 + half / WIDE / 1.4)
    return M.done()


def merlon(at, high, deep=.55):
    """A stepped battlement, glazed on every side."""
    M = Mesh(at, high)
    for i, (w, rows) in enumerate(((1.60, 5), (1.0, 5), (.42, 4))):
        z = sum((5, 5)[:i]) * COURSE
        h = rows * COURSE
        for turn in range(4):
            c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][turn]
            a, b = (w / 2, deep / 2) if turn % 2 == 0 else (deep / 2, w / 2)
            q = np.array([[-a, -b, z], [a, -b, z], [a, -b, z + h], [-a, -b, z + h]])
            R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
            M.add(q @ R.T, np.tile(R @ [0, -1., 0], (4, 1)), M.uvs('blue' if i < 2 else 'white', np.array([0, 2 * a / WIDE, 2 * a / WIDE, 0]), np.array([rows, rows, 0, 0.])), [[0, 1, 2], [0, 2, 3]])
        q = np.array([[-w / 2, -deep / 2, z + h], [w / 2, -deep / 2, z + h], [w / 2, deep / 2, z + h], [-w / 2, deep / 2, z + h]])
        M.add(q, np.tile([0, 0, 1.], (4, 1)), M.uvs('patch', np.array([0, .3, .3, 0]), np.array([4, 4, 0, 0.])), [[0, 1, 2], [0, 2, 3]])
    return M.done()


# How the walls are divided (model side: before.mjs). Every length is measured on the plan of the excavation.
STRIPS = dict(corner=1.21, front=1.13, pass_=1.18, side=.515, jamb=.86)
FINE = (72, 36)


def shapes(at, high):
    out = {}
    for tag, back in (('', False), ('_back', True)):
        for name, stack in (('tall', FULL), ('short', HALF)):
            out[f'{name}{tag}'], top = wall(at, high, stack, back=back, cells=FINE)
            out[f'{name}{tag}_far'] = wall(at, high, stack, back=back)[0]
            print(name + tag, len(out[f'{name}{tag}']['f']), 'triangles, high', round(top, 3))
    for name, w in STRIPS.items():
        stack = HALF if name == 'pass_' else FULL
        out[name] = out[name + '_far'] = wall(at, high, stack, w, .1, animals=False)[0]
    out['arch'] = out['arch_far'] = arch(at, high, 4.56 / 2, sum(SIZE[k] for k in HALF) * COURSE, sum(SIZE[k] for k in FULL) * COURSE)
    out['merlon'] = out['merlon_far'] = merlon(at, high)
    return out


if __name__ == '__main__':
    colour, form, shine, at, high = lay(tiles())
    alpha = 255 - 150 * (.88 * shine)  # how smooth it is: the viewer reads eyes and glaze from the same channel
    im = Image.fromarray(np.dstack([colour + .5, alpha]).astype(np.uint8))
    if len(sys.argv) > 1:
        sun = np.array([-.5, -.65, .57])
        lit = np.clip(form @ sun, 0, 1)[..., None] * 1.15 + .30
        Image.fromarray(np.clip(colour * lit, 0, 255).astype(np.uint8)).save(sys.argv[1], quality=90)
    im.save(os.path.join(OUT, 'crew-gate-colour.webp'), quality=88, alpha_quality=60, exact=True, method=6)
    Image.fromarray((np.clip(form * .5 + .5, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, 'crew-gate-form.webp'), quality=84, method=6)
    write(os.path.join(OUT, 'crew-gate.glb'), shapes(at, high), 'Chronoglobe, CC BY-SA 4.0')
