"""A small carving bench for low relief: shapes seen exactly from the side, as heights above the wall in metres.

Everything is drawn by us from numbers. No photograph goes in. Needs numpy and OpenImageIO (both come with Blender's Python), and no graphics card.
"""
import numpy as np

F = np.float32


def flow(p, closed=False, n=8):
    """A smooth curve through the points. A point given twice in a row makes a corner. Extra columns (a radius) follow along."""
    p = np.array(p, float)
    if closed:
        p = np.vstack([p, p[:1]])
    out = []
    for i in range(len(p) - 1):
        b, c = p[i], p[i + 1]
        if (b[:2] == c[:2]).all():
            continue
        a = p[i - 1] if i else (p[-2] if closed else 2 * b - c)
        d = p[i + 2] if i + 2 < len(p) else (p[1] if closed else 2 * c - b)
        m0 = (c - a) / 2 if (a[:2] != b[:2]).any() else (c - b) / 2
        m1 = (d - b) / 2 if (d[:2] != c[:2]).any() else (c - b) / 2
        for t in np.arange(n) / n:
            out.append((2 * t ** 3 - 3 * t ** 2 + 1) * b + (t ** 3 - 2 * t ** 2 + t) * m0 + (3 * t ** 2 - 2 * t ** 3) * c + (t ** 3 - t ** 2) * m1)
    out.append(p[-1])
    return np.array(out)


def ease(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def dome(t):
    return np.sqrt(np.clip(1 - (1 - np.clip(t, 0, 1)) ** 2, 0, 1))


class Relief:
    def __init__(self, w, h, px=370, ss=3):
        self.w, self.h, self.px, self.ss, self.k = w, h, px, ss, px * ss
        self.nx, self.nz = round(w * px) * ss, round(h * px) * ss
        self.H = np.zeros((self.nz, self.nx), F)
        self.at(0, 0, 1, 1)

    def at(self, x0, z0, sx, sz=None, down=False):
        """Drawing units to metres. down: the drawing's second number counts downwards from z0."""
        self.o, self.s = np.array([x0, z0]), np.array([sx, (sz or sx) * (-1 if down else 1)])
        self.u = (abs(self.s[0]) + abs(self.s[1])) / 2
        return self

    def m(self, p):
        p = np.array(p, float); q = p.copy(); q[:, :2] = self.o + p[:, :2] * self.s
        if p.shape[1] > 2:
            q[:, 2] *= self.u
        return q

    def crop(self, p, pad):
        lo, hi = p[:, :2].min(0) - pad, p[:, :2].max(0) + pad
        a, b = (int(np.clip(v * self.k, 0, self.nx)) for v in (lo[0], hi[0]))
        c, d = (int(np.clip(v * self.k, 0, self.nz)) for v in (lo[1], hi[1]))
        x, z = np.meshgrid((np.arange(a, b) + .5) / self.k, (np.arange(c, d) + .5) / self.k)
        return (slice(c, d), slice(a, b)), x.astype(F), z.astype(F)

    def close(self, p, x, z):
        """Distance to a line, less its radius if it has one; how far along; and on which side (left of the way is positive)."""
        best = np.full(x.shape, 1e9, F); run = np.zeros(x.shape, F); side = np.zeros(x.shape, F); s = 0.
        for a, b in zip(p, p[1:]):
            d = b[:2] - a[:2]; L = float(np.hypot(*d))
            if L < 1e-9:
                continue
            qx, qz = x - F(a[0]), z - F(a[1])
            t = np.clip((qx * F(d[0]) + qz * F(d[1])) / F(L * L), 0, 1)
            e = np.hypot(qx - t * F(d[0]), qz - t * F(d[1]))
            if len(a) > 2:
                e = e - (F(a[2]) + t * F(b[2] - a[2]))
            on = e < best
            best = np.where(on, e, best); run = np.where(on, F(s) + t * F(L), run); side = np.where(on, np.sign(F(d[0]) * qz - F(d[1]) * qx), side)
            s += L
        return best, run, side, s

    def area(self, pts, pad=.012):
        """Signed distance to a closed outline, negative inside."""
        p = flow(self.m(pts), True); cut, x, z = self.crop(p, pad)
        d, *_ = self.close(p, x, z)
        odd = np.zeros(x.shape, bool)
        for a, b in zip(p, p[1:]):
            if a[1] != b[1]:
                odd ^= ((a[1] > z) != (b[1] > z)) & (x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0])
        return cut, np.where(odd, -d, d), x, z

    def raised(self, cut, d, h, r, lvl, melt=0.):
        """melt: how softly it flows into what lies there already, 0 to 1 (may differ from spot to spot)."""
        old, new = self.H[cut], lvl + h * dome(-d / r)
        k = .0002 + .0075 * melt
        e = np.clip(.5 + .5 * (new - old) / k, 0, 1)
        soft = old * (1 - e) + new * e + k * e * (1 - e)
        self.H[cut] = np.where(d < 0, np.where(old > .002, soft, np.maximum(old, new)), old)

    def shape(self, pts, h, r, lvl=0., apart=0.):
        """A raised part. apart: a fine cut round it, where it lies on something else."""
        cut, d, x, z = self.area(pts)
        if apart:
            self.H[cut] -= F(apart) * np.exp(-(np.maximum(d, 0) / .004) ** 2) * (self.H[cut] > 0) * (d > 0)
        self.raised(cut, d, h, r, lvl)
        return cut, d, x, z

    def limb(self, pts, h, lvl=0., apart=0., r=None, top=0.):
        """A leg or tail through (x, z, half width)."""
        p = flow(self.m(pts), n=24); cut, x, z = self.crop(p, p[:, 2].max() + .01)
        d, run, side, L = self.close(p, x, z)
        way = p[-1, :2] - p[0, :2]; far = ((x - p[0, 0]) * way[0] + (z - p[0, 1]) * way[1]) / max(float(way @ way), 1e-9)
        free = ease((far - top * .5) / max(top, 1e-6)) if top else 1.        # the upper end grows out of the body, the lower one stands free
        if apart:
            self.H[cut] -= F(apart) * free * np.exp(-(np.maximum(d, 0) / .004) ** 2) * (self.H[cut] > 0) * (d > 0)
        self.raised(cut, d, h, r or .022, lvl * (.35 + .65 * free) - .004 * (1 - free), 1 - free)
        return cut, d, x, z, run / L, side

    def swell(self, pts, h, r):
        """A muscle: a soft rise inside an outline."""
        cut, d, *_ = self.area(pts)
        self.H[cut] += F(h) * ease(-d / (r * 1.5)) * (d < 0) * (self.H[cut] > 0)

    def bulge(self, pts, h):
        """A long muscle or a tendon through (x, z, half width)."""
        p = flow(self.m(pts)); cut, x, z = self.crop(p, p[:, 2].max() * 1.7)
        q = np.column_stack([p[:, :2], np.zeros(len(p))]); far = np.linspace(0, 1, len(p)); w = p[:, 2] * 1.7 * np.sqrt(np.clip(np.minimum(far, 1 - far) * 3.2, .02, 1))
        best = np.zeros(x.shape, F)
        for i in range(len(q) - 1):
            a, b = q[i], q[i + 1]; e = b[:2] - a[:2]; L = float(e @ e)
            if L < 1e-12:
                continue
            t = np.clip(((x - a[0]) * e[0] + (z - a[1]) * e[1]) / L, 0, 1)
            best = np.maximum(best, (np.clip(1 - (np.hypot(x - a[0] - t * e[0], z - a[1] - t * e[1]) / np.maximum(w[i] + t * (w[i + 1] - w[i]), 1e-5)) ** 2, 0, 1)) ** 2)
        self.H[cut] += F(h) * best * (self.H[cut] > 0)

    def line(self, pts, w=.0028, deep=.0035, closed=False, fade=.12):
        """A cut line, fading at both ends."""
        p = flow(self.m(pts), closed); cut, x, z = self.crop(p, w * 3)
        d, run, _, L = self.close(p[:, :2], x, z)
        t = run / L; e = 1. if closed or not fade else np.clip(np.minimum(t, 1 - t) / fade, 0, 1) ** .5
        self.H[cut] = np.where(self.H[cut] > 0, np.maximum(self.H[cut] - F(deep) * e * np.exp(-(d / w) ** 2), .0008), 0)

    def cord(self, pts, w, h, closed=False, twist=0.):
        """A raised band or rope lying on the figure."""
        p = flow(self.m(pts), closed); cut, x, z = self.crop(p, w * 2)
        d, run, side, _ = self.close(p[:, :2], x, z)
        g = 1. if not twist else .7 + .3 * np.abs(np.sin(np.pi * (run + side * d) / twist))
        self.H[cut] -= .0016 * np.exp(-((d - w) / .002) ** 2) * (d > w) * (self.H[cut] > 0)
        self.H[cut] += F(h) * dome(1 - d / w) * (d < w) * g

    def oval(self, x, z, a, b, h, turn=0., flat=False, wall=False):
        """Raised (h > 0) or sunk oval, in drawing units."""
        c = self.m([(x, z)])[0]; a, b = a * self.u, b * self.u; cut, X, Z = self.crop(np.array([c]), max(a, b))
        t = np.radians(turn); u, v = (X - c[0]) * np.cos(t) + (Z - c[1]) * np.sin(t), (Z - c[1]) * np.cos(t) - (X - c[0]) * np.sin(t)
        q = np.hypot(u / a, v / b)
        self.H[cut] += F(h) * (np.clip((1 - q) * 6, 0, 1) if flat else np.sqrt(np.clip(1 - q * q, 0, 1))) * ((self.H[cut] > 0) | wall)

    def curls(self, pts, rows, s=.017, h=.0045, side=1, spin=True):
        """Rows of tight round curls along a line, on its left (side 1) or right (-1)."""
        p = flow(self.m(pts)); cut, x, z = self.crop(p, rows * s + .004)
        d, run, sd, L = self.close(p[:, :2], x, z)
        n = max(1, round(L / s)); u = run / L * n; v = d / s
        on = (sd == side) & (v < rows) & (run > 1e-4) & (run < L - 1e-4) & (self.H[cut] > 0)
        a, b = u % 1 - .5, v % 1 - .5; q = np.hypot(a, b)
        g = np.sqrt(np.clip(1 - (q / .5) ** 2, 0, 1)) * ((.74 + .26 * np.cos(q * 19 - np.arctan2(b, a))) if spin else 1)
        self.H[cut] += np.where(on, F(h) * g - .0012, 0)

    def comb(self, pts, wide, s=.006, deep=.0022, side=1, lean=.6, up=.002):
        """A strip of short combed hair along a line: fine cuts that lean."""
        p = flow(self.m(pts)); cut, x, z = self.crop(p, wide + .003)
        d, run, sd, _ = self.close(p[:, :2], x, z)
        on = (sd == side) & (d < wide) & (self.H[cut] > 0)
        edge = np.clip((wide - d) / .003, 0, 1)
        self.H[cut] += np.where(on, up * edge - F(deep) * edge * np.abs(np.sin(np.pi * (run - lean * d) / s)) ** 4, 0)

    def hair(self, pts, s=.006, deep=.002, angle=0., wave=0., length=.05):
        """Fine strands inside an outline."""
        cut, d, x, z = self.area(pts); t = np.radians(angle)
        u, v = x * np.cos(t) + z * np.sin(t), z * np.cos(t) - x * np.sin(t)
        v = v + wave * np.sin(u / length * 2 * np.pi)
        self.H[cut] -= F(deep) * np.abs(np.sin(np.pi * v / s)) ** 4 * np.clip(-d / .006, 0, 1) * (self.H[cut] > 0)

    def picture(self):
        """Heights at the final size, in metres."""
        s = self.ss
        H = np.clip(self.H, 0, None); a, b = .024, .0058
        H = np.where(H > a, a + b * np.tanh((H - a) / b), H)
        return H.reshape(self.nz // s, s, self.nx // s, s).mean((1, 3))[::-1]


def save_height(h, path, white=.03):
    import OpenImageIO as oiio
    a = np.round(np.clip(h / white, 0, 1) * 65535).astype(np.uint16)
    b = oiio.ImageOutput.create(path); b.open(path, oiio.ImageSpec(a.shape[1], a.shape[0], 1, 'uint16')); b.write_image(np.ascontiguousarray(a)[..., None]); b.close()
    r = oiio.ImageBuf(path); return r.spec().width, r.spec().height, str(r.spec().format), float((h > white).mean())


def save_look(h, path, px, big=2, sun=(-.62, .52, .58)):
    """How the carving looks in raking light, only to judge it."""
    import OpenImageIO as oiio
    a = np.repeat(np.repeat(h, big, 0), big, 1).astype(np.float64)
    k = np.array([1, 4, 6, 4, 1]) / 16.
    for ax in (0, 1):
        a = np.apply_along_axis(lambda r: np.convolve(np.pad(r, 2, 'edge'), k, 'valid'), ax, a)
    gz, gx = np.gradient(a[::-1], 1 / (px * big)); s = np.array(sun) / np.linalg.norm(sun)
    n = np.stack([-gx, -gz, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=0)
    shade = np.ones_like(a); up = a[::-1]
    for i in range(1, 60):         # cast shadow
        dx, dz = s[0] * i * .75, s[1] * i * .75
        q = np.roll(np.roll(up, -round(dz), 0), -round(dx), 1)
        shade = np.minimum(shade, np.clip(1 - (q - up - i * .75 / (px * big) * s[2] / np.hypot(s[0], s[1])) / .002, 0, 1))
    c = .30 + .20 * n[1] + .85 * np.clip(np.tensordot(s, n, 1), 0, 1) * shade
    c = np.clip(c * .72, 0, 1)[::-1] ** (1 / 1.6)
    out = (np.stack([c * 1.0, c * .97, c * .91], 2) * 255).astype(np.uint8)
    b = oiio.ImageOutput.create(path); b.open(path, oiio.ImageSpec(out.shape[1], out.shape[0], 3, 'uint8')); b.write_image(np.ascontiguousarray(out)); b.close()
