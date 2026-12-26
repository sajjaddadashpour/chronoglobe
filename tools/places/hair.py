"""Hair for the people of any place, raised out of the scalp: short locks that fall from the crown, or long hair combed back in waves.
Also a shaved head, and hair made of its own shapes: three-strand braids, in one layer or more.
At the end of the file: snails() and strands(), hair and beards made of separate curls and locks, as at the Persian court.

Used by the people.py scripts. Every lock is a tapering strip with its own bend and length; those nearer the crown lie over the
next, and at the brow and the ears their tips make the hairline, so that no edge runs round the head like that of a cap.
All sizes are in metres for a head of about 1.74 m of body height, measured from between the eyes: x forward, y left, z up.
"""
import numpy as np
from scipy.spatial import cKDTree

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


def shaved(q, seed=1, recede=0.):
    """A head shaved some days ago: no height, only the dark of the stubble in the skin. Returns the same three as locks()."""
    inside = sum(scalp(q, recede + e, up=e) for e in (0, .004, .008, .012)) / 4  # it thins out towards the brow
    a = np.sin(q @ [210., 90, 130] + seed) * np.sin(q @ [-70., 190, -160] + 2 * seed)
    b = np.sin(q @ [2100., 900, 1300]) * np.sin(q @ [-700., 1900, -1600])
    return np.zeros(len(q)), inside * np.clip(.30 + .05 * a + .07 * b, 0, 1), np.full(len(q), 1.15)


def surface(q):
    """The bare head as a distance from the middle of the skull in any direction, smoothed over the ears."""
    p = q - SKULL
    p = p[p[:, 2] > -.035]
    p = p[np.random.default_rng(1).permutation(len(p))[:2500]]
    r = np.linalg.norm(p, axis=1)
    tree = cKDTree(p / r[:, None])

    def far(d):
        e, i = tree.query(d, k=24)
        w = 1 / (e + .05) ** 2
        return (r[i] * w).sum(1) / w.sum(1)
    return far


def tube(c, n, b, rn, rb, sides=7):
    """A round strand along the points c, with n and b across it. Returns points, triangles and how far each point faces out (-1..1)."""
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    v = c[:, None] + n[:, None] * (np.cos(a)[None, :, None] * rn[:, None, None]) + b[:, None] * (np.sin(a)[None, :, None] * rb[:, None, None])
    m = len(c)
    i = np.arange(sides * (m - 1))
    e = i // sides * sides + (i + 1) % sides
    return v.reshape(-1, 3), np.concatenate([np.stack([i, i + sides, e + sides], 1), np.stack([i, e + sides, e], 1)]), np.tile(np.cos(a), m)


def braided(q, low=-.10, count=27, width=.0105, first=1.02, front=35, back=150, fringe=None, inset=0., clear=.0055, flare=.10, uneven=.007, begin=0., seed=1):
    """Hair, or a wig, of narrow three-strand braids that leave a middle parting and hang to `low`, over the ears.

    q: points on the bare head. count: braids on each side. first: where the braids beside the face hang, as an angle from
    straight ahead. front, back: from where to where the parting runs, in degrees over the crown. fringe: braids over the brow
    too, cut at this height (then let `first` be about .06 and `front` about 70). inset and begin: for a layer underneath, how
    much closer it lies and how far down it starts (0..1).
    Returns points, triangles, shade, and a light copy (points, triangles, places in a picture) that takes the picture of the full one."""
    far, rng = surface(q), np.random.default_rng(seed)
    pitch = 2.5 * width
    V, T, S, LV, LT, LU = [], [], [], [], [], []
    nv = nl = 0
    for side in (1, -1):
        for j in range(count):
            f = (j + .5) / count
            A = first + (np.pi - first) * f + rng.normal(0, .012)
            th = np.radians(front + (back - front) * f)
            a = np.array([np.cos(th), side * .042, np.sin(th)])
            a /= np.linalg.norm(a)
            b = np.array([np.cos(A), side * np.sin(A), 0])
            w = np.arccos(np.clip(a @ b, -1, 1))
            s = np.linspace(0, 1, 60)[:, None]
            d = (np.sin((1 - s) * w) * a + np.sin(s * w) * b) / np.sin(w)
            c = SKULL + d * (far(d) + clear - inset)[:, None]
            h = np.linspace(.004, .34, 80)[:, None]
            out = b * [1, 1, 0]
            wide = np.maximum(0, .0885 - inset - np.abs(c[-1, 1])) * np.exp(-((c[-1, 0] + .075) / .035) ** 2)  # room for the ear
            c = np.concatenate([c, c[-1] - [0, 0, 1] * h + out * flare * h + np.array([0, side, 0]) * wide * step(0, .03, h)])
            stop = low if fringe is None else low + (fringe - low) * step(first + .98, first + .86, A)
            stop = stop + rng.uniform(-1, 1) * uneven * (1 if stop < 0 else .3)
            c = c[(c[:, 2] > stop) | (np.arange(len(c)) < 8)]
            k = np.exp(-.5 * (np.arange(-6, 7) / 2.5) ** 2)
            pad = np.concatenate([2 * c[0] - c[6:0:-1], c, 2 * c[-1] - c[-2:-8:-1]])
            c = np.stack([np.convolve(pad[:, i], k / k.sum(), 'valid') for i in range(3)], 1)
            L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
            at = np.arange(begin * L[-1], L[-1], pitch / 9)
            c = np.stack([np.interp(at, L, c[:, i]) for i in range(3)], 1)
            t = np.gradient(c, axis=0)
            t /= np.linalg.norm(t, axis=1, keepdims=True)
            o = c - SKULL
            o[:, 2] = np.maximum(o[:, 2], 0)
            n = o - t * (o * t).sum(1, keepdims=True)
            n /= np.linalg.norm(n, axis=1, keepdims=True)
            x = np.cross(t, n)
            end = at[-1] - at
            thin = (.55 + .45 * step(0, .020, end)) * (1 + .10 * rng.normal())  # tied off at the end
            tone, ph = rng.uniform(.86, 1.14), rng.uniform(0, 6)
            for g in range(3):  # each strand swings from side to side and passes over and under the others
                p = 2 * np.pi * (at / pitch + g / 3) + ph
                cc = c + x * (.27 * width * np.sin(p) * thin)[:, None] + n * (.12 * width * np.sin(2 * p) * thin)[:, None]
                r = width * thin
                v, tt, face = tube(cc, n, x, .20 * r, .235 * r)
                up = np.repeat(np.sin(2 * p), 7)
                hairs = .5 + .5 * np.sin(np.tile(np.arange(7), len(at)) * 2.4 + np.repeat(at, 7) * 900 + 5 * g)
                V.append(v)
                T.append(tt + nv)
                S.append(tone * (.50 + .30 * np.clip(face, 0, 1) + .16 * up) * (.86 + .28 * hairs))
                nv += len(v)
            rows = max(4, int(round((at[-1] - at[0]) / .020)))
            i = np.round(np.linspace(0, len(at) - 1, rows)).astype(int)
            wd = (width * .58 * np.maximum(thin[i], .8))[:, None]
            lv = np.stack([c[i] - x[i] * wd - n[i] * width * .10, c[i] + n[i] * width * .27, c[i] + x[i] * wd - n[i] * width * .10], 1).reshape(-1, 3)
            e = (np.arange(rows - 1)[:, None] * 3 + [0, 1]).ravel()
            tri = np.concatenate([np.stack([e, e + 3, e + 4], 1), np.stack([e, e + 4, e + 1], 1)])
            uv = np.stack([np.tile([0, .5, 1], rows) * width * 1.3 + (j + count * (side < 0)) * width * 1.6, np.repeat(at[i], 3)], 1)
            LV.append(lv)
            LT.append(tri + nl)
            LU.append(uv[tri])
            nl += len(lv)
    return np.concatenate(V), np.concatenate(T), np.concatenate(S), (np.concatenate(LV), np.concatenate(LT), np.concatenate(LU))


# ---------- separate curls and locks, laid on a surface ----------
def spread(p, gap, rng, most=6000):
    """Picks points of p that lie at least `gap` apart (a number, or one for each point), in no order that shows."""
    gap = np.broadcast_to(gap, len(p))
    tree, free, out = cKDTree(p), np.ones(len(p), bool), []
    for i in rng.permutation(len(p)):
        if free[i]:
            out.append(i)
            free[tree.query_ball_point(p[i], gap[i])] = False
            if len(out) == most:
                break
    return np.array(out, int)


def tubes(path, rad, up, tone, rng, m=8):
    """Locks of hair along paths (locks, steps, 3), with radius (locks, steps), flat side to `up`. Returns points, triangles, shade."""
    L, S = path.shape[:2]
    d = np.gradient(path, axis=1)
    d /= np.linalg.norm(d, axis=2, keepdims=True) + 1e-12
    side = np.cross(d, up)
    side /= np.linalg.norm(side, axis=2, keepdims=True) + 1e-12
    top = np.cross(side, d)
    a = np.linspace(0, 2 * np.pi, m, endpoint=False)
    seam = 1 + .16 * np.cos(3 * a + rng.uniform(0, 6, (L, 1, 1)) + np.linspace(0, 2.5, S)[None, :, None])  # strands within the lock
    v = path[:, :, None] + rad[:, :, None, None] * seam[..., None] * (np.cos(a)[:, None] * side[:, :, None] + .8 * np.sin(a)[:, None] * top[:, :, None])
    i = np.arange(L * (S * m)).reshape(L, S, m)
    p, q, r, s = i[:, :-1], np.roll(i, -1, 2)[:, :-1], np.roll(i, -1, 2)[:, 1:], i[:, 1:]
    t = np.concatenate([np.stack([p, q, r], -1).reshape(-1, 3), np.stack([p, r, s], -1).reshape(-1, 3)])
    shade = tone[:, None, None] * (.42 + 2.6 * (seam - .84)) * (.72 + .38 * np.sin(a))
    return v.reshape(-1, 3), t, np.clip(shade, .2, 1.9).ravel()


def snails(c, n, down, size, rng):
    """Curls as made with the iron: each a lock wound into a snail, lying on the surface at c."""
    L, S = len(c), 24
    s = np.linspace(0, 1, S)
    u = down - n * (down * n).sum(1, keepdims=True)
    u /= np.linalg.norm(u, axis=1, keepdims=True) + 1e-12
    w = np.cross(n, u)
    hand, start = np.sign(np.sin(np.arange(L) * 2.4) + rng.normal(0, .8, L)), rng.normal(-1.6, .5, L)
    a = start[:, None] + hand[:, None] * (1.55 + .3 * rng.random((L, 1))) * 2 * np.pi * s
    r = size[:, None] * (1.02 - .86 * s ** .85)
    h = size[:, None] * (.22 + .42 * s + .10 * rng.normal(0, 1, (L, 1)))
    lean = rng.normal(0, .22, (L, 2))
    x, y = np.cos(a) * r, np.sin(a) * r
    h = h + lean[:, :1] * x + lean[:, 1:] * y
    path = c[:, None] + x[..., None] * u[:, None] + y[..., None] * w[:, None] + h[..., None] * n[:, None]
    rad = size[:, None] * .31 * (.55 + .45 * np.minimum(1, s / .15)) * (1.05 - .5 * s)
    return tubes(path, rad, np.repeat(n[:, None], S, 1), rng.uniform(.72, 1.3, L), rng)


def strands(c, flow, skin, nrm, long, wide, rng, wave=.0, waves=2.2, lift=.0016, steps=16):
    """Locks that start at c and follow flow(points) over the surface given by its points `skin` and directions `nrm`."""
    tree = cKDTree(skin)
    p, path, up = c.copy(), [], []
    phase, curl = rng.uniform(0, 6.3, len(c)), rng.normal(1, .25, len(c))
    long = np.broadcast_to(long, len(c)) * rng.uniform(.8, 1.2, len(c))
    for i in range(steps):
        d, j = tree.query(p)
        n = nrm[j]
        f = flow(p)
        f = f - n * (f * n).sum(1, keepdims=True)
        f /= np.linalg.norm(f, axis=1, keepdims=True) + 1e-12
        b = np.cross(n, f)
        t = i / (steps - 1)
        g = skin[j] + (p - skin[j]) - n * ((p - skin[j]) * n).sum(1, keepdims=True)
        path.append(g + n * (lift * (.4 + np.sin(np.pi * min(1, t * 1.1))))[..., None] + b * (wave * np.sin(phase + t * waves * 2 * np.pi) * curl)[:, None])
        up.append(n)
        p = g + f * (long / steps)[:, None]
    path, up = np.stack(path, 1), np.stack(up, 1)
    t = np.linspace(0, 1, steps)
    rad = np.broadcast_to(wide, len(c))[:, None] * (.55 + .45 * np.minimum(1, t / .2)) * np.sqrt(np.clip(1.02 - t ** 3, .02, 1))
    return tubes(path, rad, up, rng.uniform(.70, 1.3, len(c)), rng)
