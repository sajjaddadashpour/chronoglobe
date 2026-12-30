#!/usr/bin/env python3
"""The king on the day the city was founded, about 1347 BCE, and his two stallions: the three figures one looks at from closest.

    python3.13 tools/places/amarna/royal.py [name ... | pack]   # writes crew-royal.glb, -colour.webp, -form.webp

What is known: he came on a chariot of electrum (boundary stelae K, M and X). In the tomb of Panehesy he drives his own chariot, and wears
the names of the god in ovals on his upper arms, wrists and chest (N. de Garis Davies, The Rock Tombs of El Amarna II). The sculpture of
these years gives him a long face, narrow eyes, full lips, a long chin, a thin neck, a soft belly and wide hips.
What is ours: the blue crown on this day (its real material is unknown, none was ever found), the order of the beads, the colours of the
sash and the age of the face. It follows how he had himself shown; it is not his portrait. The ovals carry no readable names.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault('PEOPLE_WORK', os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-royal'))
import founders as C  # noqa: E402
import stallions as S  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

N, P0 = C.N, C.P0
T = P0
P0.STEM = 'crew-royal'
GOLD, LAPIS, SKY, CARNELIAN, WHITE = (228, 178, 82), (26, 52, 122), (44, 128, 146), (164, 50, 34), (240, 232, 214)
before_build, before_head = C.plain, C.plain_head


def bump(q, at, w):
    return np.exp(-((q - at) / w) ** 2)


# ---------- the blue crown ----------
def crown_at(u, v):
    """The surface, from between the eyes, in metres. u: round from the brow, v: from the band (0) to the top (1)."""
    c, s = np.cos(u), np.sin(u)
    cap = np.clip(1 - np.clip(v, 0, 1) ** 3.3, 0, 1) ** (1 / 2.0)
    a = (.106 + .020 * np.sin(np.clip(v * 1.1, 0, 1) * np.pi)) * cap
    b = (.0845 + .034 * np.sin(np.clip(v * .95 + .02, 0, 1) * np.pi) ** 1.2) * cap
    x = -.083 - .052 * v ** 1.25 + a * c * np.where(c < 0, 1.02 + .10 * np.sin(v * np.pi), 1)
    y = b * s
    foot = .043 - .024 * np.clip(np.abs(s), 0, 1) ** 2 - .088 * np.clip(-c, 0, 1) ** 1.4   # high at the brow, over the ears, low at the nape
    z = foot * (1 - v) + v * .236 + .016 * np.sin(v * np.pi) - .034 * v * np.clip(c, 0, 1) * (1 - v)
    line = 1.02 + 1.05 * v ** .9                                  # the raised edge: from the temple up and back
    q = np.abs(np.angle(np.exp(1j * u))) - line
    edge = np.where(q < 0, np.exp(-(q / .30) ** 2), np.exp(-(q / .10) ** 2)) * np.sin(np.clip(v * 1.06, 0, 1) * np.pi) ** .7
    k = 1 + .165 * edge
    return np.stack([-.10 - .03 * v + (x + .10 + .03 * v) * (1 + .3 * (k - 1)), y * k, z], -1)


def outward(p):
    n = np.cross(np.gradient(p, axis=1), np.gradient(p, axis=0))
    n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-12
    c = p - p.reshape(-1, 3).mean(0)
    return n if (n * c).sum() > 0 else -n


def crown():
    nu, nv = 721, 321
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, nu), np.linspace(0, .9995, nv))
    p = crown_at(u, v)
    n = outward(p)
    s = np.concatenate([np.zeros((nv, 1)), np.cumsum(np.linalg.norm(np.diff(p, axis=1), axis=2), 1)], 1)
    s = s - s[:, nu // 2:nu // 2 + 1]
    t = np.concatenate([np.zeros((1, nu)), np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=2), 0)], 0)
    d = .0150  # small rings in rows
    r = np.round(t / (d * .87))
    a = s / d + .5 * (r % 2)
    q = np.hypot((a - np.round(a)) * d, t - r * d * .87)
    band = .0165
    on = (t > band + .006) & (v < .985)
    ring = np.exp(-((q - .0036) / .0011) ** 2) * on
    rgb = np.array(LAPIS, float) * (1.06 + .10 * np.sin(p[..., 0:1] * 90) * np.sin(p[..., 2:3] * 70)) + 0 * p
    m = np.clip(ring * 1.3, 0, .78)[..., None]
    rgb = rgb * (1 - m) + np.array(GOLD, float) * m
    b = (t < band)
    rgb[b] = np.array(GOLD, float) * (.93 + .10 * np.cos((t[b] / band - .5) * 5))[:, None]
    up = .0011 * ring + np.where(b, .0030 * np.sqrt(np.clip(1 - (t / band * 2 - 1) ** 6, 0, 1)), 0)
    p = p + n * up[..., None]
    i = (np.arange(nu - 1) + np.arange(nv - 1)[:, None] * nu).ravel()
    f = np.concatenate([np.stack([i, i + 1, i + nu + 1], 1), np.stack([i, i + nu + 1, i + nu], 1)])
    flat = p.reshape(-1, 3)
    if (np.cross(flat[f[:, 1]] - flat[f[:, 0]], flat[f[:, 2]] - flat[f[:, 0]]) * n.reshape(-1, 3)[f[:, 0]]).sum() < 0:
        f = f[:, ::-1]
    return flat, f, rgb.reshape(-1, 3)


def cobra():
    """The royal cobra: two loops lying on the crown, a tail over its top, the raised hood and head before the brow."""
    s = np.linspace(0, 1, 170)
    u = .30 * np.sin(s * 4 * np.pi) * np.clip(1 - s * 1.7, 0, 1) ** .6
    v = .13 + .10 * np.sin(np.clip(s / .55, 0, 1) * np.pi) * .3 + s * .74
    p = crown_at(u, v)
    e = 1e-3
    n = np.cross(crown_at(u + e, v) - p, crown_at(u, v + e) - p)
    n /= np.linalg.norm(n, axis=1)[:, None]
    n *= np.sign((n * (p - [-.1, 0, .1])).sum(1))[:, None]
    body = S.pipe(p + n * .0022, .0046 * (1 - .72 * s), GOLD, 10)
    a, h = np.meshgrid(np.linspace(0, 2 * np.pi, 41), np.linspace(0, 1, 60))
    at = crown_at(np.zeros(1), np.zeros(1))[0]
    ax = at[0] + .006 + .020 * np.sin(h * np.pi * 1.0) * (1 - .3 * h) + .012 * np.clip((h - .80) / .2, 0, 1)
    az = at[2] + .004 + .060 * h
    w = np.interp(h, [0, .15, .45, .68, .80, .90, .97, 1], [.0060, .0085, .0170, .0125, .0062, .0072, .0050, .0006])
    t = np.interp(h, [0, .3, .7, .82, .92, 1], [.0060, .0052, .0045, .0056, .0075, .0008])
    q = np.stack([ax + np.cos(a) * t, np.sin(a) * w, az], 2)
    front = np.clip(np.cos(a), 0, 1) * (h > .12) * (h < .74)
    rgb = np.where(((front > .35) & (np.abs(np.sin(a)) < .62))[..., None], np.where((np.sin(h * 150) > 0)[..., None], np.array(LAPIS, float), np.array(CARNELIAN, float)), np.array(GOLD, float))
    i = (np.arange(40) + np.arange(59)[:, None] * 41).ravel()
    f = np.concatenate([np.stack([i, i + 1, i + 42], 1), np.stack([i, i + 42, i + 41], 1)])
    hood = (q.reshape(-1, 3), f, rgb.reshape(-1, 3))
    eyes = [S.disc((float(np.interp(.90, h[:, 0], ax[:, 0])) + .004, y, float(az[0, 0]) + .060 * .905), (.3, np.sign(y), .1), .0016, CARNELIAN, .001) for y in (.0062, -.0062)]
    return S.together(body, hood, *eyes)


def ribbons():
    """Two bands of linen that hang from the back of the crown."""
    L = []
    for y0, y1, long, k in ((.012, .040, .40, 0.), (-.012, -.026, .35, 1.7)):
        s, w = np.meshgrid(np.linspace(0, 1, 70), np.linspace(-1, 1, 11), indexing='ij')
        x = -.186 - .040 * np.sin(s * np.pi * .9) - .030 * s + .007 * np.sin(s * 11 + k)
        y = y0 + (y1 - y0) * s + w * (.0085 + .007 * s) + .004 * np.sin(s * 8 + k)
        z = -.036 - s * long + .003 * w * np.sin(s * 9)
        p = np.stack([x + .0018 * np.cos(w * 9), y, z], 2).reshape(-1, 3)
        v, f = S.thickened(p, np.tile([-1., 0, .1], (len(p), 1)), 70, 11, .0016)
        ss, ww = np.tile(s.ravel(), 2), np.tile(w.ravel(), 2)
        c = np.tile(np.array(CARNELIAN, float), (len(v), 1))
        c[np.abs(ww) > .72] = GOLD
        c[(ss > .93) | (np.abs(ss - .90) < .008)] = GOLD
        L.append((v, f, c))
    return S.together(*L)


def head_of(end, B, P, who, skin=None):
    got, parts = before_head(end, B, P, who, skin)
    if not who.get('royal'):
        return got, parts
    E, k = got
    put = lambda q: P0.follow_head(end, B, np.asarray(q, float) * k + E)
    for (v, f, c), n in ((crown(), 'crown'), (cobra(), 'cobra'), (ribbons(), 'ribbons')):
        parts.append(dict(v=put(v), t=f, rgb=c, name=n))
    h = parts[0]  # kohl round the eyes and along the brows, a touch of red on the lips
    f, v0 = B.faces, B.v
    e0 = (B.head[B.names.index('eye.L')] + B.head[B.names.index('eye.R')]) / 2
    keep = (v0[f, 2].min(1) > e0[2] - .26 * k) & (np.abs(v0[f, 1]).max(1) < .17) & (f < N.INNER).all(1)
    q = (N.refine(v0, f[keep], B.uv[B.fuv[keep]], 3)[0] - e0) / k
    x, y, z = q[:, 0], np.abs(q[:, 1]), q[:, 2]
    a, c = h['over']
    yc, half = who.get('eye', (.0325, .0150))
    m = (y - yc) / half
    lift = .0022 * m
    front = x > -.045
    rim = np.clip(1.6 - 1.5 * ((m / 1.10) ** 2 + ((z - lift - .0004) / np.where(z > lift, .0072, .0062)) ** 2), 0, 1)
    tail = np.clip(1.5 * bump(z, .0020 + (y - yc - half) * .16, .0017 - .02 * np.clip(y - yc - half, 0, .012) * .5), 0, 1) * np.clip((y - yc - half * .80) / .002, 0, 1) * np.clip((yc + half + .0105 - y) / .004, 0, 1)
    arch = .0205 + .0045 * np.sin(np.clip((y - .008) / .052, 0, 1) * np.pi)
    brow = bump(z, arch, .0021) * np.clip((y - .008) / .004, 0, 1) * np.clip((.062 - y) / .006, 0, 1)
    k1 = np.clip(np.maximum.reduce([rim, tail, brow * .92]) * 1.1, 0, 1) * front * .95
    ink = np.array((24, 20, 22), float)
    c = c * (1 - k1[:, None]) + ink * k1[:, None]
    a = np.maximum(a, k1)
    h['over'] = (a, c)
    return got, parts


# ---------- jewels laid on the body ----------
def tree(B, P):
    f = B.faces[(B.faces < N.INNER).all(1)]
    return BVHTree.FromPolygons([tuple(p) for p in P], [tuple(int(i) for i in q) for q in f])


def reach(bvh, c, d, far):
    """How far the skin lies from c in the directions d."""
    out = np.full(len(d), np.nan)
    for i, e in enumerate(d):
        hit = bvh.ray_cast(Vector(c), Vector(e), far)  # from inside, or a hand held before the chest is met first
        if hit[0] is not None:
            out[i] = hit[3]
    return out


def collar(bvh, B, end):
    """The broad collar: rows of tube beads between gold wires, a last row of petals."""
    from scipy.ndimage import gaussian_filter1d
    nt, ns = 480, 150
    neck = end.at('neck01')
    c = neck + [.012, 0, -.055]
    th = np.linspace(0, 2 * np.pi, nt, endpoint=False)
    ph = np.radians(np.linspace(14, 158, 150))
    P = np.zeros((nt, ns, 3))
    lines, first = [], []
    for a in th:
        d = np.stack([np.cos(a) * np.sin(ph), np.sin(a) * np.sin(ph), np.cos(ph)], 1)
        r = reach(bvh, c, d, .42)
        ok = ~np.isnan(r)
        r = np.interp(ph, ph[ok], r[ok])
        p = c + d * r[:, None]
        far = np.hypot(p[:, 0] - neck[0], p[:, 1])
        i = np.flatnonzero((far > .064) & (p[:, 2] < neck[2] + .024 - .062 * np.clip(np.cos(a), 0, 1) ** 1.5))[0]
        lines.append(p), first.append(ph[i])
    first = gaussian_filter1d(np.array(first), 9, mode='wrap')
    R = np.stack([np.linalg.norm(p - c, axis=1) for p in lines])
    R = gaussian_filter1d(gaussian_filter1d(R, 5, axis=0, mode='wrap'), 2, axis=1)
    for j, a in enumerate(th):
        d = np.stack([np.cos(a) * np.sin(ph), np.sin(a) * np.sin(ph), np.cos(ph)], 1)
        p = c + d * R[j][:, None]
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        s0 = np.interp(first[j], ph, s)
        long = .098 + .006 * np.clip(np.cos(a), 0, 1) ** 2 + .006 * np.clip(-np.cos(a), 0, 1)
        q = s0 + np.linspace(0, 1, ns) * long
        P[j] = np.stack([np.interp(q, s, p[:, i]) for i in range(3)], 1)
    P = np.concatenate([P, P[:1]])
    n = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))
    n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-12
    n = n if (n * (P - c)).sum() > 0 else -n
    v = np.linspace(0, 1, ns)[None] + 0 * P[..., 0]
    round_ = np.concatenate([np.zeros((1, ns)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)])
    colours = [SKY, CARNELIAN, LAPIS, SKY, WHITE, LAPIS]
    k = v / .845 * len(colours)
    row, t = np.minimum(np.floor(k), len(colours) - 1).astype(int), k % 1
    beads = np.stack([np.round(round_[-1] / .0052)] * 1)  # so many beads that they close, row for row
    a = (round_ / round_[-1:] * beads) % 1 - .5
    wire = (t < .13)
    up = np.where(wire, .0030, .0010 + .0030 * np.sqrt(np.clip(1 - (a * 2.05) ** 2, 0, 1)) * np.sqrt(np.clip(1 - ((t - .565) / .47) ** 6, 0, 1)))
    rgb = np.array(colours, float)[row] * (.62 + .45 * np.sqrt(np.clip(1 - (a * 2) ** 2, 0, 1)))[..., None]
    rgb[wire] = GOLD
    petal = v > .845
    a = (round_ / round_[-1:] * np.round(round_[-1] / .0105)) % 1 - .5
    h = np.clip((v - .845) / .155, 0, 1)
    in_ = np.abs(a) < .47 * np.sqrt(np.clip(1 - np.clip((h - .45) / .55, 0, 1) ** 2, 0, 1)) + 0
    up = np.where(petal, np.where(in_, .0024 + .0014 * np.cos(a * 3), .0006), up)
    col = np.where((h < .40)[..., None], np.array(LAPIS, float), np.where((h < .66)[..., None], np.array(WHITE, float), np.array(CARNELIAN, float)))
    rgb = np.where(petal[..., None], np.where(in_[..., None], col, np.array(GOLD, float) * .9), rgb)
    ij = np.ix_(np.arange(0, nt + 1, 4), np.r_[0:ns:12, ns - 1])
    light_ = (P + n * .0105)[ij]
    lf = S.grid(*light_.shape[:2])
    lv = light_.reshape(-1, 3)
    if (np.cross(lv[lf[:, 1]] - lv[lf[:, 0]], lv[lf[:, 2]] - lv[lf[:, 0]]) * n[ij].reshape(-1, 3)[lf[:, 0]]).sum() < 0:
        lf = lf[:, ::-1]
    P = P + n * (.0025 + up)[..., None]
    q = P.reshape(-1, 3)
    f = S.grid(nt + 1, ns)
    if (np.cross(q[f[:, 1]] - q[f[:, 0]], q[f[:, 2]] - q[f[:, 0]]) * n.reshape(-1, 3)[f[:, 0]]).sum() < 0:
        f = f[:, ::-1]
    return dict(v=q, t=f, rgb=rgb.reshape(-1, 3), name='collar', under=(lv, lf, None))


def hoop(bvh, a, b, at, wide, kind):
    """A bracelet round a limb that runs from a to b, at a share of its length."""
    ax = (b - a) / np.linalg.norm(b - a)
    e1 = np.cross(ax, [0, 0, 1.])
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(ax, e1)
    nt, nw = 241, 21
    th, w = np.linspace(0, 2 * np.pi, nt), np.linspace(-1, 1, nw)
    P, out = np.zeros((nt, nw, 3)), np.cos(th)[:, None] * e1 + np.sin(th)[:, None] * e2
    R = np.stack([reach(bvh, a + (b - a) * at + ax * k * wide / 2, out, .09) for k in (-1, 0, 1)])
    R = np.where(np.isnan(R) | (R > .075), np.nanmedian(R), R)
    r = np.maximum(R.max(0), np.median(R.max(0)) * .9)
    r = np.convolve(np.r_[r[-9:-1], r, r[1:9]], np.ones(9) / 9, 'same')[8:-8] + .0025
    dome = np.sqrt(np.clip(1 - np.abs(w) ** 5, 0, 1))
    s = (th / (2 * np.pi))
    q = (s * 34) % 1 - .5
    up = .0035 * dome[None] + .0010 * (np.abs(np.abs(w) - .80) < .10)[None] + .0010 * np.sqrt(np.clip(1 - (q * 2.1) ** 2, 0, 1))[:, None] * (np.abs(w) < .66)[None]
    P = a + (b - a) * at + ax * (w * wide / 2)[None, :, None] + out[:, None] * (r[:, None] + up)[..., None]
    rgb = np.tile(np.array(GOLD, float), (nt, nw, 1))
    three = np.array([LAPIS, SKY, CARNELIAN], float)[(np.floor(s * 34) % 3).astype(int)]
    if kind == 'inlaid':
        m = (np.abs(w) < .62)[None] & (np.abs(q) < .42)[:, None]
        rgb = np.where(m[..., None], three[:, None], rgb)
    v, f = S.thickened(P.reshape(-1, 3), np.repeat(out, nw, 0), nt, nw, .002)
    return v, f, np.concatenate([rgb.reshape(-1, 3)] * 2)


def ovals(c, n, up, size=.017):
    """Two upright ovals side by side, gold round lapis, as his jewels carry the names of the god. Nothing readable stands in them."""
    n = n / np.linalg.norm(n)
    up = up - n * (up @ n)
    up /= np.linalg.norm(up)
    side = np.cross(up, n)
    L = []
    for s in (-1, 1):
        R, A = np.meshgrid(np.linspace(0, 1, 18), np.linspace(0, 2 * np.pi, 49), indexing='ij')
        w, h = size * .50, size
        x, y = np.sign(np.cos(A)) * np.abs(np.cos(A)) ** .8 * R * w, np.sign(np.sin(A)) * np.abs(np.sin(A)) ** .8 * R * h
        z = .0022 + .0014 * np.exp(-((R - .88) / .09) ** 2)
        p = c + side * (s * size * .54 + x)[..., None] + up * y[..., None] + n * z[..., None]
        rgb = np.where((R > .74)[..., None], np.array(GOLD, float), np.array(LAPIS, float))
        for dy, r in ((.48, .20), (0, .13), (-.42, .13)):
            rgb[np.hypot(x / w, (y / h - dy) * 1.9) < r * 1.9] = GOLD
        L.append((p.reshape(-1, 3), S.grid(18, 49), rgb.reshape(-1, 3)))
        v, f, k = L[-1]
        if (np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]) @ n).sum() < 0:
            L[-1] = (v, f[:, ::-1], k)
        b = c + side * s * size * .54 - up * size * 1.12
        L.append(S.pipe([b - side * w, b + side * w], .0014, GOLD, 8))
    return S.together(*L)


def jewels(bvh, B, end):
    L = []
    for s in 'LR':
        sh, el, wr = end.at('upperarm01.' + s), end.at('lowerarm01.' + s), end.at('wrist.' + s)
        L.append(hoop(bvh, sh, el, .60, .030, 'inlaid'))
        for at, w, k in ((.80, .022, 'inlaid'), (.905, .014, 'gold')):
            L.append(hoop(bvh, el, wr, at, w, k))
    return dict(zip(('v', 't', 'rgb'), S.together(*L)), name='jewels')


def plaques(bvh, B, end):
    L = []
    def on(o, d, up, size):
        hit = bvh.ray_cast(Vector(o + d * .3), Vector(-d), .4)
        if hit[0] is not None:
            n = np.array(hit[1])
            n = n if n @ d > 0 else -n
            L.append(ovals(np.array(hit[0]) - n * .0005, n, up, size))
    neck, hip = end.at('neck01'), end.at('spine03')
    chest = neck * .34 + hip * .66
    on(np.array([chest[0], 0, neck[2] - .300]), np.array([1., 0, 0]), np.array([0, 0, 1.]), .020)
    for s, k in (('L', 1), ('R', -1)):
        sh, el, wr = end.at('upperarm01.' + s), end.at('lowerarm01.' + s), end.at('wrist.' + s)
        d = np.array([.25, k, .1])
        ax = (el - sh) / np.linalg.norm(el - sh)
        d -= ax * (d @ ax)
        on(sh + (el - sh) * .46, d / np.linalg.norm(d), -ax, .0165)
        ax = (wr - el) / np.linalg.norm(wr - el)
        d = np.array([0, k * .5, 1.])
        d -= ax * (d @ ax)
        on(el + (wr - el) * .66, d / np.linalg.norm(d), ax, .0125)
    return dict(zip(('v', 't', 'rgb'), S.together(*L)), name='plaques')


def sash(bvh, B, end, zb, worn):
    """A woven belt that sits low before the belly, a stiff patterned panel with cobras at its foot, and red bands at the sides."""
    L = []
    nt, nw = 300, 25
    th, w = np.linspace(0, 2 * np.pi, nt), np.linspace(-1, 1, nw)
    c = np.array([end.at('spine04')[0] if 'spine04' in B.names else 0, 0, zb])
    d = np.stack([np.cos(th), np.sin(th), 0 * th], 1)
    rows = []
    for h in np.linspace(-.05, .06, 12):
        r = reach(bvh, c + [0, 0, h], d, .34)
        rows.append(np.where(np.isnan(r) | (r > .235), np.nanmin([np.nanmedian(r), .19]), r))
    rows = np.array(rows)
    dip = -.030 * np.clip(np.cos(th), 0, 1) ** 1.5 + .012 * np.clip(-np.cos(th), 0, 1)
    P = np.zeros((nt, nw, 3))
    from scipy.ndimage import gaussian_filter1d, map_coordinates
    rows = gaussian_filter1d(rows, 4, axis=1, mode='wrap')
    for j, k in enumerate(w):
        z = dip + k * .026
        r = map_coordinates(rows, [np.clip((z + .05) / .01, 0, 11), np.arange(nt)], order=1)
        P[:, j] = c + d * (r + .0155 + .003 * (1 - k ** 4))[:, None] + np.stack([0 * z, 0 * z, z], 1)
    s = th / (2 * np.pi)
    zig = np.abs(((s * 44) % 1) * 2 - 1) * 1.3 - .65
    W = w[None] + 0 * P[..., 0]
    rgb = np.where((np.abs(W - zig[:, None]) < .24)[..., None], np.array(WHITE, float), np.where((W > zig[:, None])[..., None], np.array(LAPIS, float), np.array(CARNELIAN, float)))
    rgb[np.abs(W) > .80] = GOLD
    v, f = S.thickened(P.reshape(-1, 3), np.repeat(d, nw, 0), nt, nw, .003)
    L.append((v, f, np.concatenate([rgb.reshape(-1, 3)] * 2)))
    front = P[0].max(0)[0] + .004
    top = zb - .035
    # the panel
    s, w = np.meshgrid(np.linspace(0, 1, 120), np.linspace(-1, 1, 41), indexing='ij')
    half = .040 + .036 * s
    linen = BVHTree.FromPolygons([tuple(p) for p in worn[0]], [tuple(int(i) for i in f) for f in worn[1]])

    def before(y, z):  # how far forward the skirt reaches there
        x = np.zeros(y.shape)
        for i in np.ndindex(y.shape):
            h = linen.ray_cast(Vector((1., y[i], z[i])), Vector((-1., 0, 0)), 1.2)
            x[i] = h[0][0] if h[0] is not None else np.nan
        x = np.where(np.isnan(x), np.nanmedian(x), x)
        return np.maximum.accumulate(x, 0)
    x = np.maximum(before(w * half, top - s * .40).max(1, keepdims=True) - .012 * (w * half / .07) ** 2, front) + .008
    foot = x[-1, 20]
    p = np.stack([x, w * half, top - s * .40], 2)
    v, f = S.thickened(p.reshape(-1, 3), np.tile([1., 0, 0], (p.shape[0] * p.shape[1], 1)), 120, 41, .004)
    y = np.abs(w * half)
    k = np.floor(s * 26)
    q = (y / .0105 + .5 * (k % 2)) % 1 - .5
    t = (s * 26) % 1
    scale = np.hypot(q * 1.0, (t - .0) * .62) < .52
    col = np.where(scale[..., None], np.array([LAPIS, SKY, CARNELIAN, GOLD], float)[(k % 4).astype(int)], np.array(GOLD, float))
    col[np.abs(w) > .86] = GOLD
    col[(np.abs(w) < .035)] = GOLD
    col[s > .955] = GOLD
    L.append((v, f, np.concatenate([col.reshape(-1, 3)] * 2)))
    for y in (-.060, -.036, -.012, .012, .036, .060):  # cobras along its foot, each with a sun disk
        z0 = top - .40
        xq = foot - .012 * (y / .07) ** 2 + .006
        h = np.linspace(0, 1, 30)
        L.append(S.pipe(np.stack([xq + .006 * np.sin(h * 3), y + 0 * h, z0 - .012 + .046 * h], 1), np.interp(h, [0, .3, .6, .8, .92, 1], [.004, .007, .0095, .005, .006, .001]), GOLD, 12))
        L.append(S.disc((xq + .006, y, z0 + .043), (1, 0, 0), .0085, CARNELIAN, .003))
    for sg in (1, -1):  # the red bands
        for off, long in ((0, .43), (.026, .36)):
            s, w = np.meshgrid(np.linspace(0, 1, 60), np.linspace(-1, 1, 9), indexing='ij')
            y, z = sg * (.086 + off + .020 * s) + w * (.010 + .006 * s), top + .004 - s * long
            p = np.stack([before(y, z) + .006 + .003 * np.sin(s * 9 + off * 80), y, z], 2)
            v, f = S.thickened(p.reshape(-1, 3), np.tile([1., sg * .3, 0], (p.shape[0] * 9, 1)), 60, 9, .002)
            c_ = np.tile(np.array(CARNELIAN, float), (len(v), 1))
            ww, ss = np.tile(w.ravel(), 2), np.tile(s.ravel(), 2)
            c_[np.abs(ww) > .74] = GOLD
            c_[ss > .94] = LAPIS
            L.append((v, f, c_))
    return dict(zip(('v', 't', 'rgb'), S.together(*L)), name='sash')


def ease(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def cab():
    """The skin of the chariot's body, hammered and inlaid: the disc of the sun before, its rays ending in hands; feathers, spirals and rosettes round it;
    and the gilded falcon with the sun on its head that sat on the pole of Tutankhamun's state chariots. The order of the patterns is ours."""
    nu, nv, floor = 1500, 330, .6
    t, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij')
    a = (t - .5) * np.pi
    x, y = .02 + .50 * np.clip(np.cos(a), 0, 1) ** .55, .50 * np.sign(a) * np.abs(np.sin(a)) ** .8
    top = floor + .30 + .46 * ease(.02, .30, t) * ease(.98, .70, t)
    z = floor - .01 + (top - floor + .01) * v
    d = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x[:, 0]), np.diff(y[:, 0])))])
    s = (d - d[-1] / 2)[:, None] + 0 * t  # metres from the middle of the front
    h, room = z - floor, top - floor
    up, c = np.zeros(t.shape), np.zeros((*t.shape, 3)) + np.array((232, 196, 112), float)

    def inlay(m, rgb, deep=-.0009):
        c[m] = np.array(rgb, float)
        up[m] = deep

    def wire(q, w, hi=.0022):
        nonlocal up
        k = np.exp(-(q / w) ** 2)
        up = np.maximum(up, hi * k)
        c[k > .35] = np.array((236, 190, 96), float)
    # four frames: along the foot, along the rim, a band of feathers above the foot, a band of spirals under the rim
    lo, hi = h, room - h
    k = lo / .055
    f = (lo > .022) & (lo < .077)
    p = s / .017 + .5
    q = p % 1 - .5
    r = (lo - .022) / .055
    tip = .46 * np.sqrt(np.clip(1 - np.clip((r - .5) / .5, 0, 1) ** 2, 0, 1))
    feather = f & (np.abs(q) < tip)
    for i, rgb in enumerate((LAPIS, CARNELIAN, SKY)):
        inlay(feather & (np.floor(p) % 3 == i), rgb)
    inlay(feather & (r > .62) & (np.floor(p) % 3 == 0), WHITE)
    wire(lo - .018, .0030), wire(lo - .083, .0030), wire(lo - .006, .0045, .0030)
    f = (hi > .026) & (hi < .070)
    w = .040
    m = s / w
    e, n = (m % 1 - .5) * w, hi - .048
    R, A = np.hypot(e, n), np.arctan2(n * np.where(np.floor(m) % 2 == 0, 1, -1), e)
    coil = np.abs(((R / .0062 - A / (2 * np.pi)) % 1) - .5)
    link = np.exp(-((n - .014 * np.sin(s / w * np.pi)) / .0018) ** 2)
    up = np.where(f, np.maximum(.0021 * np.clip(1 - coil * 3.6, 0, 1) * (R < .018), .0019 * link * (R > .016)), up)
    inlay(f & (R < .0032), CARNELIAN, .0012)
    wire(hi - .023, .0028), wire(hi - .073, .0028), wire(hi - .006, .0045, .0030)
    # the field between: the sun before, rosettes at the sides
    lo, hi = lo - .090, hi - .080
    field = (lo > 0) & (hi > 0)
    sun = np.array([0., room.max() - .150])
    dx, dz = s - sun[0], h - sun[1]
    R = np.hypot(dx, dz)
    for i in range(13):  # the rays, each with its small hand
        g = np.radians(-90 + (i - 6) * 13.2)
        along, off = dx * np.cos(g) + dz * np.sin(g), -dx * np.sin(g) + dz * np.cos(g)
        long = min((sun[1] - .105) / max(-np.sin(g), .3), .37)
        ray = field & (along > .044) & (along < long)
        q = np.exp(-(off / (.0026 + .013 * np.clip(along, 0, 1))) ** 2) * ray
        up = np.maximum(up, .0042 * q)
        c[(q > .80) & (along > .055)] = CARNELIAN
        hand = np.hypot((along - long - .010) / .024, off / .0125)
        up = np.maximum(up,   .0052 * np.clip(1.25 - hand, 0, 1) * (lo > -.004))
        fingers = (np.abs(off) < .0125) & (along > long + .010) & (along < long + .034) & (np.abs((off / .0060) % 1 - .5) < .13)
        up = np.where(fingers, 0, up)
        rim = field & (((hand > .98) & (hand < 1.40)) | (fingers & (hand < 1)))
        c[rim] = CARNELIAN
    disc_ = R < .044
    up = np.where(disc_, .0030 + .0050 * np.sqrt(np.clip(1 - (R / .046) ** 2, 0, 1)), up)
    c[disc_ & (R < .037)] = CARNELIAN
    wire(R - .0405, .0026, .0060)
    side = field & (np.abs(s) > .36)
    g = .052
    p, q = (np.abs(s) - .36) / g, lo / g
    row = np.floor(q)
    p = p + .5 * (row % 2)
    ex, ez = (p % 1 - .5) * g, (q % 1 - .5) * g
    R, A = np.hypot(ex, ez), np.arctan2(ez, ex)
    whole = side & (hi > g * (1 - q % 1) - .004) & (np.abs(s) - ex > .386)
    leaf = np.abs(np.cos(A * 4)) ** .5
    inlay(whole & (R < .0205) & (R > .0075) & (leaf > .52) & (np.floor(p) % 2 == 0), LAPIS)
    inlay(whole & (R < .0205) & (R > .0075) & (leaf > .52) & (np.floor(p) % 2 == 1), SKY)
    up = np.where(whole & (R < .0065), .0030 * np.sqrt(np.clip(1 - (R / .007) ** 2, 0, 1)) + .0006, up)
    q = np.where(whole, R - .0232, 1.)
    wire(q, .0014, .0018)
    wire(np.where(field, np.abs(s) - .352, 1.), .0026)
    up = up + .00035 * np.sin(s * 160 + np.sin(z * 90)) * np.sin(z * 210 + np.sin(s * 60))  # the hammer
    n = np.stack([np.cos(a), np.sin(a), 0 * a], 2)
    P = np.stack([x, y, z], 2) + n * (.015 + up)[..., None]
    V = P.reshape(-1, 3)
    F = S.grid(nu, nv)
    if (np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]) * n.reshape(-1, 3)[F[:, 0]]).sum() < 0:
        F = F[:, ::-1]
    return [dict(v=V, t=F, rgb=c.reshape(-1, 3), name='cab'), falcon()]


def falcon():
    """A falcon at rest, looking ahead, with the disc of the sun on its head; it sits on the pole before the yoke."""
    from sculpt import Points, chain, egg, join, moved, ridges
    at = np.array([2.60, 0, 1.415])

    def parts(G):
        M = S.half(G)
        body = join(egg(moved(G, (0, 0, .085), pitch=62), (0, 0, 0), (.088, .040, .044)), egg(G, (.018, 0, .150), (.034, .030, .032)), .020)
        head = join(body, egg(G, (.026, 0, .186), (.030, .026, .026)), .012)
        head = join(head, chain(G, [(.050, 0, .186, .011), (.064, 0, .176, .006), (.064, 0, .168, .003)], k=.004), .005)
        wing = egg(moved(M, (-.020, .034, .085), pitch=64), (0, 0, 0), (.098, .014, .038)) - .0011 * ridges(G.x * 1.0 + G.z * .4, .017)
        tail = egg(moved(G, (-.066, 0, .012), pitch=52), (0, 0, 0), (.058, .024, .010)) - .0008 * ridges(G.y, .008)
        leg = chain(M, [(.010, .018, .045, .016), (.016, .018, .004, .010), (.034, .018, .002, .007)], k=.010)
        stand = np.maximum(np.maximum(np.abs(G.x - .0) - .055, np.abs(G.y) - .030), np.abs(G.z + .006) - .008)
        sun = egg(G, (.020, 0, .243), (.012, .036, .036))
        eye = egg(M, (.045, .021, .192), (.005, .004, .005))
        return head, wing, tail, leg, stand, sun, eye

    def fn(G):
        h, w, t, l, s, d, e = parts(G)
        return np.minimum.reduce(np.broadcast_arrays(join(join(h, w, .004), join(t, l, .006), .008), s, d, e))
    v, f = S.surface(fn, (-.14, -.062, -.020), (.09, .062, .29), .0017)
    d = np.stack([np.broadcast_to(np.asarray(q).reshape(-1), len(v)) for q in parts(Points(v.astype(np.float32)))])
    own = d.argmin(0)
    rgb = np.array([GOLD, GOLD, GOLD, GOLD, GOLD, CARNELIAN, LAPIS], float)[own]
    k = (own == 1) & (np.sin((v[:, 0] + v[:, 2] * .4) / .017 * np.pi) ** 2 > .40) & (v[:, 2] < .135)
    rgb[k] = np.where((np.floor((v[k, 0] + v[k, 2] * .4) / .017) % 2 == 0)[:, None], np.array(LAPIS, float), np.array(CARNELIAN, float))
    return dict(v=v + at, t=f, rgb=rgb, name='falcon')


def build(name, who):
    if name == 'cab':
        return cab()
    if name in S.HORSES:
        return S.stallion(name)
    parts, B = before_build(name, who), N.make_body(who)
    end = N.pose(B, who, 1.)
    P = end.posed()
    drop = P[np.unique(B.faces[(B.faces < N.INNER).all(1)]), 2].min()
    fist = {s: (end.at('finger3-2.' + s) + end.at('finger3-3.' + s) + end.at('wrist.' + s) * .6 + end.at('finger2-2.' + s) * .8 + end.at('finger1-3.' + s) * .6) / 4 - [0, 0, drop] for s in 'LR'}
    print(name, {s: q.round(3).tolist() for s, q in fist.items()}, flush=True)
    bvh = tree(B, P)
    parts = [p for p in parts if p.get('name') not in ('end', 'belt')]
    skirt = next(p for p in parts if p['name'] == 'skirt')
    h, w = skirt['img'].shape[:2]  # pressed pleats, a hand of them to the palm
    t = (np.arange(w) / w * 18) % 1
    skirt['img'] = np.clip(skirt['img'] * (.80 + .24 * np.clip(t * 1.6, 0, 1) - .10 * np.clip((t - .85) / .15, 0, 1))[None, :, None], 0, 255)
    for q in (collar(bvh, B, end), jewels(bvh, B, end), plaques(bvh, B, end), sash(bvh, B, end, B.at('neck01')[2] * .70, (skirt['surf'][0] + [0, 0, drop], skirt['surf'][1]))):
        q['v'] = q['v'] - [0, 0, drop]
        parts.append(q)
    return parts


both = N.both
REINS = {'L': ((.13, .10, -.23), (.40, .085, 1.17)), 'R': ((.13, -.10, -.23), (.40, -.085, 1.17))}
PEOPLE = {
    'king': dict(N.BASE, sex='male', royal=True, skin=N.SKIN.format('young', 'male'), tall=1.70, age=.22, build=(-.05, .05), kin=N.kin(.50), tan=(.71, .57, .47), dress='kilt', low=.27, foot=(.190, .215), folds=25, linen=(247, 243, 232), style='shaved', stubble=.0,
                 arms=REINS, grip={'L': .98, 'R': .98}, palm={'L': (.1, -.35, 1), 'R': (.1, .35, 1)}, step=.05, seed=21, nod=-.03,
                 face={'head/head-oval': .7, 'head/head-scale-horiz-decr': .65, 'head/head-scale-vert-incr': .35, 'chin/chin-height-incr': .75, 'chin/chin-prominent-incr': .55, 'chin/chin-width-decr': .75, 'chin/chin-jaw-drop-incr': .25,
                       'nose/nose-scale-vert-incr': .55, 'nose/nose-scale-horiz-decr': .30, 'nose/nose-hump-decr': .3, 'nose/nose-point-width-decr': .5, 'nose/nose-width3-decr': .35, 'nose/nose-flaring-decr': .3, 'nose/nose-point-down': .25, 'mouth/mouth-lowerlip-volume-incr': .8, 'mouth/mouth-upperlip-volume-incr': .75, 'mouth/mouth-lowerlip-height-incr': .4,
                       'mouth/mouth-upperlip-height-incr': .35, 'mouth/mouth-cupidsbow-incr': .4, 'mouth/mouth-angles-up': .15, 'neck/neck-scale-vert-incr': .45, 'neck/neck-scale-horiz-decr': .40, 'torso/torso-scale-horiz-decr': .25,
                       'hip/hip-scale-horiz-incr': .35, 'stomach/stomach-pregnant-incr': .10, 'stomach/stomach-tone-decr': .3, 'eyebrows/eyebrows-trans-up': .3,
                       **both('cheek/cheek-bones-incr', .65), **both('cheek/cheek-volume-decr', .65), **both('eyes/eye-corner2-up', .55), **both('eyes/eye-height2-decr', .25), **both('eyes/eye-scale-incr', .30), **both('eyes/eye-eyefold-convex', .4)}),
    'stallion': {}, 'second': {}, 'cab': {},
}
N.head_of = head_of
P0.PEOPLE, P0.build = PEOPLE, build
P0.LOW.update(S.COUNT, cab=2600, falcon=1500, crown=2600, cobra=1100, ribbons=500, collar=4000, jewels=2400, plaques=1100, sash=2600, skirt=2600, head=5200, hands=2200, body=5000)
P0.FINE.update(cab=1.0, falcon=1.3, crown=1.7, cobra=1.9, collar=1.6, jewels=1.5, plaques=2.0, sash=1.2, head=2.4, coat=1.0, cloth=1.15, harness=1.35, plumes=.8, mane=.8, tail=.7)

CELL = 1280


def tuck(v, f, skin=.007, lift=.003):
    """In the light figure the coarse chest came through the broad collar: press the skin in under it, and lift the collar a little."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree
    _, w = np.unique(np.round(v, 5), axis=0, return_inverse=True)
    w = w.ravel()
    g = w[f]
    c = connected_components(coo_matrix((np.ones(len(g) * 2), (np.r_[g[:, 0], g[:, 1]], np.r_[g[:, 1], g[:, 2]])), shape=(w.max() + 1,) * 2), directed=False)[1]
    part, face = c[w], c[g[:, 0]]
    box = {k: (v[part == k].min(0), v[part == k].max(0), (face == k).sum()) for k in np.unique(face)}
    own = [k for k, (a, b, n) in box.items() if n > 2000 and .10 < b[2] - a[2] < .20 and a[2] > 1.25]
    assert len(own) == 1, box
    own = own[0]
    flesh = [k for k, (a, b, n) in box.items() if k != own and n > 1500 and a[2] < 1.40 and b[2] > 1.40 and b[1] - a[1] > .3]

    def points(t, m, r=np.random.default_rng(1)):
        a = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
        size = np.linalg.norm(a, axis=1)
        i, u = r.choice(len(t), m, p=size / size.sum()), r.random((m, 2))
        u[u.sum(1) > 1] = 1 - u[u.sum(1) > 1]
        return v[t[i, 0]] + (v[t[i, 1]] - v[t[i, 0]]) * u[:, :1] + (v[t[i, 2]] - v[t[i, 0]]) * u[:, 1:], a[i] / size[i][:, None]
    v = v.copy()
    sheet, out = points(f[face == own], 80000)
    tree = cKDTree(sheet)
    mine = np.flatnonzero(part == own)
    v[mine] += out[tree.query(v[mine], 12)[1]].mean(1) * lift
    for turn in range(4):
        for k in flesh:
            t = f[face == k]
            s = np.unique(t)
            d, i = tree.query(v[s])
            h = ((v[s] - sheet[i]) * out[i]).sum(1)
            on = (np.sqrt(np.maximum(d ** 2 - h ** 2, 0)) < .005) & (h > -skin * (1 + turn * .4)) & (h < .02)
            v[s[on]] -= out[i[on]] * (h[on] + skin * (1 + turn * .4))[:, None]
    p = np.concatenate([points(f[face == k], 40000)[0] for k in flesh])
    d, i = tree.query(p)
    h = ((p - sheet[i]) * out[i]).sum(1)
    on = np.sqrt(np.maximum(d ** 2 - h ** 2, 0)) < .003
    print('collar: skin above it', ((h > lift) & (h < .02) & on).sum(), 'of', on.sum(), 'points')
    return v


def pack():
    """The shared pictures, two by two. Alpha: 255 cloth and coat, about 180 skin, about 105 eyes, about 38 metal."""
    from PIL import Image
    from sculpt import write
    n = CELL
    colour, form, alpha, shapes = np.zeros((2 * n, 2 * n, 3), np.uint8), np.full((2 * n, 2 * n, 3), 128, np.uint8), np.full((2 * n, 2 * n), 255, np.uint8), {}

    def small(a):
        return np.stack([np.asarray(Image.fromarray(a[..., i].astype(np.float32)).resize((n, n), Image.BOX if a.shape[0] % n == 0 else Image.LANCZOS)) for i in range(a.shape[2])], 2)
    for i, name in enumerate(PEOPLE):
        z = np.load(os.path.join(P0.WORK, name + '.npz'))
        r, c = divmod(i, 2)
        at = np.s_[r * n:(r + 1) * n, c * n:(c + 1) * n]
        drawn, ao = z['NORMAL'].sum(2) > 0, np.clip(z['AO'][..., :1], 0, 1)
        d = np.clip(z['DIFFUSE'], 0, 1)
        g = (d[..., 1] / np.maximum(d[..., 0], 1e-4), d[..., 2] / np.maximum(d[..., 0], 1e-4))
        ore = np.clip((g[0] - .40) / .08, 0, 1) * np.clip((.78 - g[0]) / .06, 0, 1) * np.clip((.27 - g[1]) / .08, 0, 1) * np.clip((d[..., 0] - .22) / .12, 0, 1)
        e = z['EMIT'][..., 0] if 'EMIT' in z else 0 * ore
        ore = np.where(e > .2, 0, ore)
        k = np.clip(P0.fill((ore * 1.45 + e)[..., None], drawn), 0, 1.45)
        colour[at] = np.clip(np.clip(small(P0.fill(d * (.35 + .65 * ao), drawn)), 0, 1) ** (1 / 2.2) * 255 + .5, 0, 255).astype(np.uint8)
        form[at] = np.clip(small(P0.fill(z['NORMAL'], drawn)) * 255 + .5, 0, 255).astype(np.uint8)
        alpha[at] = np.clip(255 - 150 * small(k)[..., 0] + .5, 30, 255).astype(np.uint8)
        for tag in ('', '_far'):
            q = {k: z[f'{name}{tag}|{k}'] for k in ('v', 'uv', 'f', 'n')}
            u = q['uv'] / 65535
            q['uv'] = np.stack([(np.clip(u[:, 0], 0, 1) + c) / 2, (1 - np.clip(u[:, 1], 0, 1) + r) / 2], 1)
            if name == 'king' and not tag:
                q['v'] = tuck(q['v'], q['f'])
            shapes[name + tag] = q
    Image.fromarray(np.dstack([colour, alpha])).save(os.path.join(P0.OUT, 'crew-royal-colour.webp'), quality=86, alpha_quality=70, exact=True, method=6)
    Image.fromarray(form).save(os.path.join(P0.OUT, 'crew-royal-form.webp'), quality=82, method=6)
    write(os.path.join(P0.OUT, 'crew-royal.glb'), shapes, 'Chronoglobe, CC BY-SA 4.0; the body from the MakeHuman base mesh, CC0')


if __name__ == '__main__':
    P0.PX = 2048
    names = sys.argv[1:] or list(PEOPLE)
    if names != ['pack']:
        P0.main(names)
    if not sys.argv[1:] or names == ['pack']:
        pack()
