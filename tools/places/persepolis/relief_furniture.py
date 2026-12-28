"""The throne, footstool, censers and canopy poles of the audience scene, turned and carved as 3D shapes for reliefs.py.

Forms and sizes after Schmidt, Persepolis I, pls. 96-99, 105 and 121: a high-backed throne on turned legs that end in lion's
paws over fluted drums, a footstool on bull's hoofs, two tall censers with stepped lids. Our own modelling; paint is a guess.
All in the measure of the seated figure of relief_court.py: metres of a person 1.70 m tall, x forward, z up.
"""
import numpy as np

GOLD, PALE, DARK, BLUE, RED = (212, 164, 70), (236, 204, 128), (150, 104, 44), (62, 96, 146), (158, 54, 42)
FLOOR = .295  # the ground under the seated king, whose hips stay at standing height in his own file


class Kit:
    def __init__(self):
        self.V, self.T, self.C, self.n = [], [], [], 0

    def add(self, v, t, c):
        v, t = np.asarray(v, float), np.asarray(t, int)
        a, b, d = (v[t[:, i]] - v.mean(0) for i in range(3))
        if (a * np.cross(b, d)).sum() < 0:
            t = t[:, ::-1]
        self.V.append(v)
        self.T.append(t + self.n)
        self.C.append(np.broadcast_to(np.array(c, float), (len(t), 3, 3)) if np.ndim(c) == 1 else c)
        self.n += len(v)

    def lathe(self, at, prof, c, n=72, flute=0, deep=0.):
        """Turned shape round an upright line; prof: (radius, height) from the foot up."""
        p = np.array(prof, float)
        q = np.concatenate([np.linspace(p[i], p[i + 1], max(2, int(np.abs(p[i + 1] - p[i]).max() / .004) + 1))[:-1] for i in range(len(p) - 1)] + [p[-1:]])
        a = np.linspace(0, 2 * np.pi, n, endpoint=False)
        r = q[:, :1] * (1 - deep * np.abs(np.sin(a * flute / 2))[None] ** 1.5 if flute else np.ones((1, n)))
        v = np.stack([r * np.cos(a) + at[0], r * np.sin(a) + at[1], np.broadcast_to(q[:, 1:] + at[2], r.shape)], -1).reshape(-1, 3)
        m, i, j = len(q), *np.mgrid[0:len(q) - 1, 0:n].reshape(2, -1)
        k = (j + 1) % n
        t = np.concatenate([np.stack([i * n + j, i * n + k, i * n + n + k], 1), np.stack([i * n + j, i * n + n + k, i * n + n + j], 1)])
        v = np.vstack([v, [at[0], at[1], at[2] + q[0, 1]], [at[0], at[1], at[2] + q[-1, 1]]])
        J = np.arange(n)
        t = np.vstack([t, np.stack([(J + 1) % n, J, 0 * J + m * n], 1), np.stack([(m - 1) * n + J, (m - 1) * n + (J + 1) % n, 0 * J + m * n + 1], 1)])
        self.add(v, t, c)

    def ball(self, at, r, c, n=24, turn=0.):
        u, w = np.meshgrid(np.linspace(0, np.pi, n), np.linspace(0, 2 * np.pi, 2 * n, endpoint=False), indexing='ij')
        p = np.stack([np.sin(u) * np.cos(w), np.sin(u) * np.sin(w), np.cos(u)], -1).reshape(-1, 3) * np.array(r)
        x, z = p[:, 0] * np.cos(turn) - p[:, 2] * np.sin(turn), p[:, 0] * np.sin(turn) + p[:, 2] * np.cos(turn)
        i, j = np.mgrid[0:n - 1, 0:2 * n].reshape(2, -1)
        k, N = (j + 1) % (2 * n), 2 * n
        self.add(np.stack([x, p[:, 1], z], 1) + at, np.concatenate([np.stack([i * N + j, i * N + N + j, i * N + N + k], 1), np.stack([i * N + j, i * N + N + k, i * N + k], 1)]), c)

    def box(self, lo, hi, c, soft=.004):
        lo, hi = np.array(lo, float), np.array(hi, float)
        g = np.linspace(-1, 1, 9)
        V, T, n = [], [], 0
        i, j = np.mgrid[0:8, 0:8].reshape(2, -1)
        for ax in range(3):
            for s in (-1, 1):
                a, b = np.meshgrid(g, g, indexing='ij')
                p = np.stack([a, b, np.full_like(a, s)], -1).reshape(-1, 3)
                p = p[:, np.argsort([(ax + 1) % 3, (ax + 2) % 3, ax])]
                t = np.concatenate([np.stack([i * 9 + j, i * 9 + 9 + j, i * 9 + 10 + j], 1), np.stack([i * 9 + j, i * 9 + 10 + j, i * 9 + j + 1], 1)])
                V.append(p)
                T.append((t if s > 0 else t[:, ::-1]) + n)
                n += len(p)
        p, h = np.concatenate(V), (hi - lo) / 2
        edge = np.sort(np.abs(p), 1)[:, 1] > .99  # corners and edges a little rounded
        self.add(p * (h - soft * edge[:, None] * .5) + (lo + hi) / 2, np.concatenate(T), c)

    def bar(self, a, b, r, c, beads=0):
        """A round rail, with turned rings along it."""
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        prof = [(r, 0.)]
        for i in range(beads):
            m = L * (i + .5) / beads
            prof += [(r, m - .009), (r * 1.45, m - .005), (r * 1.45, m + .005), (r, m + .009)]
        prof += [(r, L)]
        k = Kit()
        k.lathe((0, 0, 0), prof, c, 36)
        d = (b - a) / L
        u = np.cross(d, [0, 1, 0]) if abs(d[1]) < .9 else np.cross(d, [1, 0, 0])
        u /= np.linalg.norm(u)
        self.add(k.V[0] @ np.stack([u, np.cross(d, u), d]) + a, k.T[0], c)

    def out(self):
        return np.concatenate(self.V), np.concatenate(self.T), np.concatenate(self.C)


def rings(r, z0, z1, n, up=1.5):
    """A stretch of round rings, one on the other."""
    out, h = [], (z1 - z0) / n
    for i in range(n):
        out += [(r, z0 + h * i), (r * up * .93, z0 + h * (i + .22)), (r * up, z0 + h * (i + .5)), (r * up * .93, z0 + h * (i + .78))]
    return out + [(r, z1)]


def paw(K, x, y, z, s=1., c=GOLD):
    """A lion's paw, toes forward: the leg above, the round of the foot, four toes with claws."""
    K.lathe((x - .004 * s, y, z), [(.024 * s, .03 * s), (.027 * s, .06 * s), (.030 * s, .085 * s), (.027 * s, .12 * s)], c)
    K.ball((x + .006 * s, y, z + .032 * s), (.044 * s, .034 * s, .031 * s), c)
    for i in range(4):
        q = (i - 1.5) * .0165 * s
        K.ball((x + (.040 - abs(i - 1.5) * .004) * s, y + q, z + .019 * s), (.024 * s, .0098 * s, .019 * s), c, 14)
        K.ball((x + (.062 - abs(i - 1.5) * .004) * s, y + q, z + .009 * s), (.008 * s, .005 * s, .007 * s), PALE, 8)
    for q in (-.024, .024):  # the sinews
        K.bar((x + .012 * s, y + q * s * .7, z + .10 * s), (x + .038 * s, y + q * s, z + .036 * s), .005 * s, c)


def leg(K, x, y, z, top, r=.026):
    """One leg of the throne from the ground to the seat."""
    h = top - z
    K.lathe((x, y, z), [(.040, 0), (.042, .006), (.040, .012), (.036, .016)] + [(.032, .018), (.030, .05), (.034, .085)], GOLD, 96, 18, .16)  # fluted drum
    K.lathe((x, y, z), [(.034, .085), (.043, .089), (.043, .097), (.034, .101)], PALE)
    paw(K, x, y, z + .10, 1.02)
    K.lathe((x, y, z), rings(.021, .215, .285, 3), GOLD)
    K.lathe((x, y, z), [(.021, .285), (.030, .30), (.033, .325), (.027, .352), (.020, .368)], GOLD, 96, 14, .14)
    K.lathe((x, y, z), rings(.021, .368, h - .055, 3), GOLD)
    K.box((x - .030, y - .030, top - .06), (x + .030, y + .030, top), GOLD)


def throne():
    K, z, top = Kit(), FLOOR, .800
    back, front, side = -.215, .175, .255
    for y in (-side, side):
        for x in (back, front):
            leg(K, x, y, z, top - .02)
        K.box((back - .036, y - .034, top - .045), (front + .040, y + .034, top - .004), GOLD)  # the seat rail
        for i in range(9):
            K.ball((back + .02 + i * .044, y - .034, top - .024), (.013, .006, .013), PALE if i % 2 else BLUE, 10)
        for q in (.235, .315):  # stretchers, with small turned posts between and above them
            K.bar((back, y, z + q), (front, y, z + q), .0125, GOLD, 7)
        for i in range(5):
            x = back + (front - back) * (i + 1) / 6
            K.lathe((x, y, z), rings(.0070, .245, .305, 2, 1.7), PALE)
            K.lathe((x, y, z), rings(.0075, .325, top - z - .045, 4, 1.8), PALE)
        # the back post, all rings, leaning a little
        n = Kit()
        n.lathe((0, 0, 0), rings(.0215, 0, .62, 14, 1.36) + [(.030, .632), (.034, .655), (.030, .680), (.012, .694), (.004, .698)], GOLD)
        v = n.V[0].copy()
        v[:, 0] -= v[:, 2] * .085
        K.add(v + (back, y, top - .01), n.T[0], GOLD)
    for i in range(6):  # cross pieces of the back, with cloth stretched behind them
        q = .10 + i * .095
        K.bar((back - q * .085, -side, top + q), (back - q * .085, side, top + q), .012, GOLD, 9)
    K.box((back - .01, -side, top - .035), (front, side, top + .004), RED)
    K.box((back, -side - .030, top + .002), (front + .03, side + .030, top + .036), (126, 40, 48), .016)  # cushion
    return K.out()


def footstool(x0=.36, x1=.76, top=.400):
    K = Kit()
    for y in (-.20, .20):
        for x in (x0 + .035, x1 - .035):
            h = top - FLOOR
            K.lathe((x, y, FLOOR), [(.028, 0), (.026, .024), (.016, .032), (.019, .045)] + rings(.015, .045, h - .028, 2), GOLD)
        K.bar((x0 + .035, y, FLOOR + .05), (x1 - .035, y, FLOOR + .05), .008, GOLD, 9)
    K.box((x0, -.23, top - .032), (x1, .23, top), GOLD)
    for i in range(10):
        K.ball((x0 + .022 + i * (x1 - x0 - .044) / 9, -.23, top - .016), (.0095, .005, .0095), BLUE if i % 2 else PALE, 9)
    return K.out()


def censer():
    """0.62 high in the measure of a person of 1.70 m; a chain runs from the lid to the stand."""
    K = Kit()
    prof = [(.074, 0), (.078, .010), (.070, .020), (.040, .034), (.024, .052)] + rings(.0165, .055, .30, 11, 1.5)
    prof += [(.018, .305), (.045, .318), (.062, .345), (.066, .372), (.060, .380)]
    K.lathe((0, 0, 0), prof, PALE)
    lid = [(.064, .380), (.066, .392)]
    for i in range(6):  # the stepped lid
        r = .060 - i * .0088
        lid += [(r, .394 + i * .022), (r - .002, .413 + i * .022)]
    lid += [(.010, .526), (.012, .534), (.017, .548), (.015, .562), (.006, .574), (.002, .58)]
    K.lathe((0, 0, 0), lid, GOLD)
    for i in range(16):
        q = i / 15
        K.ball((-.012 - .085 * np.sin(np.pi * q) ** .8 - .012 * q, -.03, .548 - .37 * q), (.0052, .004, .0125), DARK, 8)
    return K.out()


def pole(h=2.05):
    """Pole of the canopy, on a bell foot, ringed."""
    K = Kit()
    K.lathe((0, 0, 0), [(.046, 0), (.050, .012), (.046, .024), (.036, .05), (.024, .085)] + rings(.0185, .09, .17, 3, 1.4) + [(.0165, .18), (.0165, h)], GOLD)
    for i in range(1, 6):
        K.lathe((0, 0, h * i / 6), rings(.0165, 0, .045, 2, 1.5), PALE)
    return K.out()


SHAPES = {'throne': throne, 'footstool': footstool, 'censer': censer, 'pole': pole}
