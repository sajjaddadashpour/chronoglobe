"""Hair for the people of any place, raised out of the scalp: short locks that fall from the crown, or long hair combed back in waves.

Used by the people.py scripts. Every lock is a tapering strip with its own bend and length; those nearer the crown lie over the
next, and at the brow and the ears their tips make the hairline, so that no edge runs round the head like that of a cap.
All sizes are in metres for a head of about 1.74 m of body height, measured from between the eyes: x forward, y left, z up.
"""
import numpy as np

SKULL, RADII = np.array([-.082, 0, .030]), np.array([.102, .080, .112])


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def chance(*k):
    """A number from 0 to 1 that belongs to these whole numbers."""
    s = sum(np.asarray(v, float) * w for v, w in zip(k, (12.9898, 78.233, 37.719, 9.151)))
    return np.modf(np.abs(np.sin(s) * 43758.5453))[0]


def scalp(q, recede=0., nape=-.085, up=0.):
    """How far inside the hairline a point lies: 1 well inside, 0 outside. up: raise the line by so much, for roots."""
    x, y, z = q[..., 0], np.abs(q[..., 1]), q[..., 2]
    brow = .060 + recede * (.6 + np.exp(-((y - .035) / .016) ** 2)) - .012 * step(.030, .055, y)
    side = np.where(x > -.048, .004 + (x + .048) * .35, nape + .02 * step(-.075, -.05, x))  # over the ear, and down to the nape behind it
    line = np.where(x > -.030, np.maximum(side, brow - np.maximum(0, .012 - x) * 1.25), side)
    line = line + up * np.where(x > -.030, 1, .55)
    return step(-.004, .004, z - line) * step(-.10, -.09, z) * step(.055, .045, np.hypot(np.maximum(0, x - .0), np.maximum(0, -.03 - z)))


def locks(q, long=.040, wide=.0125, lift=.0052, body=.0042, seed=1, recede=0., trim=.043, nape=-.066, crown=(-.52, .06, .85), curl=.5):
    """q: points on the bare head. Returns (height above the skin, cover 0..1, shade about 1)."""
    d = (q - SKULL) / RADII
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    c = np.array(crown, float)
    c /= np.linalg.norm(c)
    a = np.cross(c, [0, 1, 0])
    a /= np.linalg.norm(a)
    b = np.cross(c, a)
    th, ph = np.arccos(np.clip(d @ c, -1, 1)), np.arctan2(d @ b, d @ a)
    R = .098
    gap, L0 = long * .36 / R, long / R
    high, cover, shade = np.zeros(len(q)), np.zeros(len(q)), np.ones(len(q))
    top = np.full(len(q), -1.)
    ay = np.abs(q[:, 1])
    # where the scissors stopped: over the brow, at the temples, before the ear, on the nape
    cut = np.where(q[:, 0] > -.030, np.maximum(-.004, trim - 1.3 * np.maximum(0, ay - .034) - .5 * np.maximum(0, .006 - q[:, 0])), -.016)
    cut = cut + (nape - cut) * step(-.074, -.088, q[:, 0])
    at = np.floor(th / gap)
    for j in range(5):
        row = at - j
        ok = row >= -1
        mid = np.maximum(row * gap + L0 * .45, .05)
        n = np.maximum(5, np.round(2 * np.pi * np.sin(np.minimum(mid, np.pi - .1)) * R / wide))
        for side in (0, 1):  # two locks may cover the same spot
            s0 = (th - row * gap) / L0
            swirl = .30 * np.sin(row * 1.7 + seed) * s0 ** 2 * wide / R / np.maximum(.25, np.sin(mid))
            g = (ph + swirl) / (2 * np.pi) * n + chance(row, seed) * 7 + side * .5
            cell = np.floor(g) + side * 1000
            r1, r2, r3 = chance(cell, row, seed), chance(cell, row, seed + 5), chance(cell, row, seed + 9)
            t = s0 / (.72 + .5 * r1)
            u = 2 * (g - np.floor(g)) - 1 + (r2 - .5) * (.5 + 1.8 * curl * t ** 2)
            w = (1.05 + .25 * r3) * np.sqrt(np.clip(1 - np.clip(t, 0, 1) ** 2.6, 0, 1)) + 1e-4
            k = np.abs(u) / w
            # where this lock grows: its root must lie on the scalp
            pr = ((np.floor(g) + .5 - side * .5 - chance(row, seed) * 7) / n) * 2 * np.pi
            tr = np.maximum(row * gap, .02)
            root = SKULL + RADII * (np.cos(tr)[:, None] * c + np.sin(tr)[:, None] * (np.cos(pr)[:, None] * a + np.sin(pr)[:, None] * b))
            on = ok & (t > 0) & (t < 1) & (k < 1) & (scalp(root, recede, up=long * .55) > .5) & (q[:, 2] > cut + .010 * (r3 - .5) + .007 * k ** 2)
            round_ = np.sqrt(np.clip(1 - k ** 2, 0, 1))
            h = lift * (.25 + .75 * t ** .8) * (.7 + .6 * r3) * (1 - .55 * step(.75, 1, t)) + body * round_ * (1 - .5 * t)
            strand = .5 + .25 * np.sin(u * 13 + r1 * 40 + 3 * t) + .25 * np.sin(u * 29 + r2 * 60 - 2 * t)
            h = h + .0007 * strand
            best = on & (h > top)
            top = np.where(best, h, top)
            high = np.where(best, h, high)
            cover = np.where(best, np.minimum(1, np.maximum(step(1, .72, k) * step(1, .90, t), .35)), cover)
            shade = np.where(best, (.50 + .55 * strand) * (.62 + .45 * round_) * (.80 + .35 * t) * (.86 + .28 * r2), shade)
    inside = scalp(q, recede)
    inside = inside * step(-.004, .006, q[:, 2] - cut - .006)
    cover = np.maximum(cover, inside * .92)  # the roots darken the scalp between the locks
    shade = np.where(top < 0, .45, shade)
    return high * step(0, .3, cover), cover, shade


def combed(q, knot=(-.172, 0, .012), wave=.10, roll=.010, seed=1):
    """Long hair parted in the middle and drawn back in waves to a knot. Returns the same three as locks()."""
    x, y, z = q[:, 0] - knot[0], q[:, 1], q[:, 2] - knot[2]
    ay = np.abs(y)
    way = np.arctan2(z, ay + .004)  # which strand a point lies on, seen from the knot
    along = np.hypot(x, .6 * ay)
    psi = way + wave * np.sin(along * 95 + ay * 30 + seed) * step(.02, .07, along)
    strand = .5 + .2 * np.sin(psi * 46 + 3 * np.sin(along * 22)) + .17 * np.sin(psi * 97 + 1.7 + 4 * np.sin(along * 15 + 1)) + .13 * np.sin(psi * 171 + along * 20)
    crest = .5 + .5 * np.cos(along * 95 + ay * 30 + seed)  # light falls on the backs of the waves
    line = .057 - .016 * step(.0, .05, ay) - np.maximum(0, .022 - q[:, 0]) * 1.05
    line = np.maximum(line, -.012) + (-.080 - np.maximum(line, -.012)) * step(-.074, -.088, q[:, 0])
    cover = step(-.0045, .0075, q[:, 2] - line + .0012 * np.sin(psi * 37 + seed) + .0009 * np.sin(psi * 83 + 2))
    part = np.exp(-(y / .0022) ** 2) * step(-.075, -.045, q[:, 0]) * step(.0, .02, q[:, 2])
    edge = step(0, .022, q[:, 2] - line)
    high = cover * (.004 + roll * edge * (.75 + .35 * crest) + .0011 * strand) * (1 - .75 * part)
    shade = (.66 + .36 * strand) * (.82 + .30 * crest) * (.72 + .28 * edge) * (1 - .35 * part)
    return high, cover, shade


def curls(q, high=.019, size=.0108, seed=1):
    """The raised crown of small curls that ladies of the Flavian years wore above the brow. Adds to combed()."""
    x, y, z = q[:, 0], q[:, 1], q[:, 2]
    a = np.arctan2(y, z + .06)  # along the arch, from ear to ear
    s = (x + .045 + .35 * np.maximum(0, .06 - z)) / size
    u, v = a * .115 / size, s
    r = np.floor(v)
    du, dv = u + .5 * np.mod(r, 2), v - r - .5
    k = np.floor(du)
    du = du - k - .5
    e, ang = np.hypot(du, dv), np.arctan2(dv, du)
    c = np.clip(1 - (e / .56) ** 4, 0, 1)
    turn = .5 + .5 * np.cos(e * 24 - ang + 6 * chance(k, r, seed))
    zone = step(-.045, -.030, x) * step(-.004, .010, z - .050 + np.maximum(0, .022 - x) * 1.05 + .016 * step(0, .05, np.abs(y)))
    return zone * high * (.55 + .45 * c) + zone * c * (.0035 + .0015 * turn), zone, (.45 + .6 * turn) * (.55 + .5 * c)
