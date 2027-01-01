"""The people of Chang'an in the time of the Tang: bodies from MakeHuman (CC0), dress cut and draped in Blender. Uses the processor only.

    python3.13 -m pip install bpy numpy pillow scipy
    python3.13 tools/places/changan/people.py [name ... | pack]      # writes people.glb, people-colour.webp, people-form.webp
    python3.13 tools/places/look.py changan out/ dancer collier --head # a quick look

Men of the Tang wore a robe with a round collar and narrow sleeves, a leather belt, boots, and a black kerchief tied over the topknot (futou).
Women wore a short jacket with narrow sleeves and a skirt tied high above the waist, often striped, and a long thin shawl (pibo) over shoulders and
arms. By 809 sleeves had grown wider: ours stay as they were a century earlier.
Every colour, face, build and pose is a guess, and nobody's portrait. No figure copies a tomb figurine or a mural.
PEOPLE_WORK: folder for unfinished work. HUMAN_PACK: a copy of the body data, if it is already on this computer.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('PEOPLE_WORK', os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-changan'))
import numpy as np  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

_s = importlib.util.spec_from_file_location('coast', os.path.join(HERE, '..', 'carthage', 'people.py'))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)
A = C.A
P0 = T = A.P0  # T: the name look.py asks for
P0.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'changan')
P0.WORK = A.WORK = os.environ['PEOPLE_WORK']
import dress as D  # noqa: E402
from drape import fall, wipe, thing  # noqa: E402
step, noise, tris, shell, rod, normals, refine = P0.step, P0.smooth_noise, P0.tris, P0.shell, P0.rod, P0.normals, P0.refine
INNER = A.INNER
BLACK, LEATHER = (38, 34, 34), (74, 46, 32)
EAST = {'asian': 1}


def hat(kind, E, k, skin):
    """Headgear for the first pose of the head; `skin`: its smooth shape there. Returns points, triangles, colours."""
    c = np.array([E[0] - .070 * k, 0, E[2]])
    out = []

    def wrapped(low, top, rx, ry, col, fold=.0015, lean=0., n=160, m=60):
        a, h = np.meshgrid(np.linspace(-np.pi, np.pi, n, endpoint=False), np.linspace(0, 1, m))
        lo = low(a)
        t = h * np.pi / 2
        z = lo + (top - lo) * np.sin(t)
        r = np.cos(t) ** .55 * (.945 + .055 * step(0, .16, h))
        f = 1 + fold * 10 * np.sin(a * 6 + h * 9 + 2 * np.sin(a * 2)) * h * .1
        v = np.stack([np.cos(a) * rx * r * f - lean * h ** 2, np.sin(a) * ry * r * f, z], 2).reshape(-1, 3)
        i = np.arange(n * (m - 1))
        e = i // n * n + (i + 1) % n
        out.append((v, tris(np.stack([i, e, e + n, i + n], 1)), np.array(col, float) * (.94 + .08 * np.sin(v[:, 1] * 160 + v[:, 2] * 90))[:, None]))
    if kind == 'jin':  # a working man's square of hemp wound round the head and knotted behind
        col = np.array((150, 134, 104), float)
        wrapped(lambda a: .046 - .040 * step(.6, 1.3, np.abs(a)) - .080 * step(1.85, 2.5, np.abs(a)) + .004 * np.sin(a * 3), .150, .1225, .1005, col, .004)
        v, t = P0.ring([-.012, 0, .034], .0930, .0085, [1, 0, -.30], [0, 1.0, 0], 60)
        out.append((v, t, np.full((len(v), 3), col * .86, float)))
        for s, long in ((1, .060), (-1, .045)):
            v, t = rod((-.118, s * .006, .000), (-.140, s * .030, -long), .010, .006, 10)
            out.append((v, t, np.full((len(v), 3), col * .92, float)))
    if kind == 'futou':  # black gauze over a topknot: a low front, a higher swelling behind, two ribbons at the nape
        wrapped(lambda a: .040 - .036 * step(.6, 1.3, np.abs(a)) - .078 * step(1.85, 2.5, np.abs(a)), .128, .1205, .0985, BLACK)
        a, h = np.meshgrid(np.linspace(-np.pi, np.pi, 80, endpoint=False), np.linspace(0, 1, 30))
        t = h * np.pi / 2
        r = np.cos(t) ** .5
        v = np.stack([-.040 + np.cos(a) * .058 * r - .02 * h, np.sin(a) * (.066 + .006 * np.cos(2 * a)) * r * (1 - .10 * np.exp(-(a / .5) ** 2)), .085 + .094 * np.sin(t)], 2)
        v[..., 2] -= .010 * np.exp(-(v[..., 1] / .012) ** 2) * h  # the kerchief dips between its two halves
        i = np.arange(80 * 29)
        e = i // 80 * 80 + (i + 1) % 80
        out.append((v.reshape(-1, 3), tris(np.stack([i, e, e + 80, i + 80], 1)), np.full((2400, 3), BLACK, float) * 1.05))
        for s, long in ((1, .150), (-1, .135)):
            h = np.linspace(0, 1, 16)
            q = np.stack([-.120 - .020 * np.sin(h * 2.4), s * (.012 + .022 * h), .010 - long * h], 1)
            w = np.array([.1, 1, 0]) * .011
            g = np.concatenate([q - w, q + w, q + w - [.0016, 0, 0], q - w - [.0016, 0, 0]])
            j = np.arange(15)
            out.append((g, np.concatenate([tris(np.stack([j + 16 * e, j + 1 + 16 * e, j + 1 + 16 * ((e + 1) % 4), j + 16 * ((e + 1) % 4)], 1)) for e in range(4)]), np.full((64, 3), BLACK, float)))
    elif kind == 'topknot':  # hair bound up on the crown under a strip of cloth
        v, f = shell([(.001, .058), (.016, .054), (.027, .036), (.024, .014), (.016, .0), (.019, -.012)][::-1], 60, lambda a: .05 * np.sin(a * 5))
        out.append((v + [-.020, 0, .128], tris(f), np.full((len(v), 3), (34, 28, 27), float)))
        v, t = P0.ring([-.020, 0, .131], .0185, .006, [1, 0, 0], [0, 1, 0], 40)
        out.append((v, t, np.full((len(v), 3), (150, 62, 46), float)))
    V = np.concatenate([o[0] for o in out])
    n = np.cumsum([0] + [len(o[0]) for o in out])
    return V * k + c, np.concatenate([o[1] + j for o, j in zip(out, n)]), np.concatenate([o[2] for o in out])


def stripes(a, b, n=512, bars=8):
    """A skirt sewn from strips of two colours, 24 cm to a tile."""
    x = np.mgrid[0:n, 0:n][1]
    c = np.where(((x * bars // n) % 2 == 0)[..., None], np.array(a, float), np.array(b, float))
    seam = np.abs(((x * bars / n) % 1) - .5) > .47
    y = np.mgrid[0:n, 0:n][0]
    return np.clip(c * (1 - .16 * seam + .035 * np.sin(2 * np.pi * x * 90 / n) * np.sin(2 * np.pi * y * 90 / n))[..., None], 0, 255)


def flowers(img, a, b, big=.5, n=512):
    """Flowers printed or woven on a cloth of 24 cm a side: round ones of eight petals, small sprigs of four between them. The drawing is ours."""
    y, x = np.mgrid[0:n, 0:n] / n
    out, a, b = np.array(img, float), np.array(a, float), np.array(b, float)

    def lay(cx, cy, r, petals, turn=0.):
        dx, dy = (x - cx + .5) % 1 - .5, (y - cy + .5) % 1 - .5
        q, w = np.hypot(dx, dy) / r, np.arctan2(dy, dx) + turn
        edge = .74 + .26 * np.abs(np.cos(w * petals / 2)) ** .6
        for m, c in ((step(edge, edge - .10, q), a), (step(edge * .70, edge * .70 - .08, q) * step(.30, .38, q), b), (step(.24, .16, q), a * .55 + b * .45)):
            out[:] = out * (1 - m[..., None] * .92) + c * (m[..., None] * .92)
    k = .25 * big
    for cx, cy in ((.25, .25), (.75, .75)):
        lay(cx, cy, k, 8)
    for cx, cy in ((.75, .25), (.25, .75)):
        lay(cx, cy, k * .52, 4, .8)
    return np.clip(out * (1 + .03 * np.sin(2 * np.pi * x * 90) * np.sin(2 * np.pi * y * 90))[..., None], 0, 255)


def blossom(at, away, size, col, heart=(226, 186, 84)):
    """A flower for the hair, of silk or fresh: three rings of petals round a yellow heart."""
    away = np.array(away, float) / np.linalg.norm(away)
    e = np.cross(away, [0, 0, 1.])
    e /= np.linalg.norm(e)
    g, vs, ts, cs, j = np.cross(e, away), [], [], [], 0
    for ring, (n, r, lift, tone) in enumerate(((7, 1., .10, 1.), (6, .74, .42, 1.07), (4, .44, .70, 1.14))):
        for i in range(n):
            w = i / n * 2 * np.pi + ring * .5
            u, v = np.meshgrid(np.linspace(0, 1, 9), np.linspace(-1, 1, 9), indexing='ij')
            half = .46 * np.sin(np.pi * np.clip(.12 + .80 * u, 0, 1)) ** .7 * (1 if ring < 2 else 1.2)
            rad, h = u * r, lift * u ** .8 + .16 * v ** 2 * u + .05 * np.sin(v * 7 + i) * u ** 3
            x, y = rad * np.cos(w) - half * v * r * np.sin(w), rad * np.sin(w) + half * v * r * np.cos(w)
            p = (at + size * (x[..., None] * e + y[..., None] * g + h[..., None] * away)).reshape(-1, 3)
            k = (np.arange(8)[:, None] * 9 + np.arange(8)).ravel()
            f = tris(np.stack([k, k + 9, k + 10, k + 1], 1))
            vs += [p, p - away * size * .03]
            ts += [f + j, f[:, ::-1] + j + 81]
            j += 162
            cs += [np.tile((np.array(col, float) * (tone * (.80 + .30 * u))[..., None]).reshape(-1, 3), (2, 1))]
    v, f = shell([(.001, .0), (.16, .05), (.20, .30), (.12, .62), (.001, .70)], 20, lambda a: .1 * np.sin(a * 6))
    vs.append(at + size * (v[:, :1] * e + v[:, 1:2] * g + v[:, 2:] * away))
    ts.append(tris(f) + j)
    cs.append(np.full((len(v), 3), heart, float))
    return dict(v=np.concatenate(vs), t=np.concatenate(ts), rgb=np.clip(np.concatenate(cs), 0, 255), name='girdle')


def comb(at, away, size, col=(214, 168, 78)):
    """The top of a comb: a half round of gold leaf with cut-out work, stuck in at the front of the knot."""
    away = np.array(away, float) / np.linalg.norm(away)
    e = np.cross(away, [0, 0, 1.])
    e /= np.linalg.norm(e)
    g = np.cross(e, away)
    a, r = np.meshgrid(np.linspace(0, np.pi, 41), np.linspace(.05, 1, 14), indexing='ij')
    x, y, m = np.cos(a) * r, np.sin(a) * r * .62, 14
    p = np.concatenate([(at + size * (x[..., None] * e + y[..., None] * g) + s * away * .0014).reshape(-1, 3) for s in (1, -1)])
    k = (np.arange(40)[:, None] * m + np.arange(m - 1)).ravel()
    f = tris(np.stack([k, k + 1, k + m + 1, k + m], 1))
    rim = np.concatenate([np.stack([i := np.arange(40) * m + c, i + m, i + m + 41 * m, i + 41 * m], 1) for c in (0, m - 1)])
    cut = 1 - .55 * step(.5, .8, np.abs(np.sin(a * 9)) * np.abs(np.sin(r * 9))) * step(.96, .90, r)
    return dict(v=p, t=np.concatenate([f[:, ::-1], f + 41 * m, tris(rim)]), rgb=np.tile(np.array(col, float) * cut.reshape(-1, 1), (2, 1)), name='girdle')


def lute(neck, belly):
    """A pear-shaped lute with four strings and a neck bent back, held level across the chest. neck, belly: where the hands are."""
    d = neck - belly
    d /= np.linalg.norm(d)
    n = np.cross(d, [0, 0, 1.])
    n *= np.sign(n[0]) / np.linalg.norm(n)  # its face looks away from the player
    s, o, parts = np.cross(n, d), belly - n * .020, []
    u, a = np.linspace(0, 1, 40), np.linspace(-np.pi, np.pi, 40, endpoint=False)
    U_, A_ = np.meshgrid(u, a, indexing='ij')
    wide = .004 + .098 * np.sin(np.pi * np.clip(U_ * 1.02, 0, 1) ** .62) ** .75 * (1 - .50 * U_ ** 2) + .012 * U_
    back = np.minimum(np.sin(A_), 0) * .052 * np.sin(np.pi * np.clip(U_ + .03, 0, 1)) ** .5
    p = (o + (U_ * .46 - .16)[..., None] * d + (np.cos(A_) * wide)[..., None] * s + back[..., None] * n + (.006 * (np.sin(A_) > 0))[..., None] * n).reshape(-1, 3)
    i = np.arange(40 * 39)
    e = i // 40 * 40 + (i + 1) % 40
    top = (np.sin(A_) > -.02).reshape(-1)
    wood = np.where(top[:, None], np.array([196, 158, 104.]), np.array([96, 48, 34.])) * (1 + .06 * np.sin(np.cos(A_) * wide * 420)).reshape(-1, 1)
    band = (np.abs(U_ - .34) < .075).reshape(-1) & top
    wood[band] = (52, 40, 34)  # leather where the plectrum strikes
    f = tris(np.stack([i, e, e + 40, i + 40], 1))
    if ((p[f[:, 1]] - p[f[:, 0]]) * 1).size and np.einsum('ij,ij', np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]), p[f].mean(1) - p.mean(0)) < 0:
        f = f[:, ::-1]
    parts.append(dict(v=p, t=f, rgb=wood, name='carried'))
    P1, P2 = o + d * .29, o + d * .52
    for A0, B0, r0, r1 in ((P1, P2, .017, .013), (P2 - d * .006, P2 - n * .115 + d * .018, .013, .009)):
        v, t = rod(A0, B0, r0, r1)
        parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), (84, 44, 32), float), name='tool'))
    for q in (-1, 1):
        for h in (.03, .07):
            c = P2 - n * h + d * .006
            v, t = rod(c - s * q * .008, c + s * q * .058, .0045, .007, 10)
            parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), (214, 190, 140), float)))
    for q in (-1.5, -.5, .5, 1.5):
        v, t = rod(o - d * .10 + s * q * .010 + n * .011, P2 + s * q * .005 + n * .016, .0011, .0011, 6)
        parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), (236, 224, 190), float)))
    v, t = rod(o - d * .105 - s * .034 + n * .008, o - d * .105 + s * .034 + n * .008, .007, .007, 12)
    parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), (70, 36, 28), float)))
    return parts


def shawl(end, P, body, K, who, coat, coat_n):
    """A long strip of thin silk: across the back, over both forearms, its ends hanging to the knee."""
    at, rnd = end.at, np.random.default_rng(who['seed'])
    trunk = P[np.unique(body[(body < INNER).all(1)])]
    back = trunk[(np.abs(trunk[:, 2] - K * .905) < .02) & (np.abs(trunk[:, 1]) < .1), 0].min() - .044
    line = []
    for s, y in (('L', 1), ('R', -1)):
        sh, el, wr = at('upperarm01.' + s), at('lowerarm01.' + s), at('wrist.' + s)
        fore, out = el + (wr - el) * .52, np.array([0, y, 0])
        over = fore + [0, 0, .052]
        fall_ = [over + out * .062 + [0, 0, -.06], fore + out * .080 + [.01, 0, -.22], [fore[0] - .02, fore[1] + y * .085, max(.62, fore[2] - .50)], [fore[0] + .02, fore[1] + y * (.10 + .03 * rnd.random()), .44 + .06 * rnd.random()]]
        line.append([[back + .005, y * .085, K * .915], [sh[0] - .085, sh[1] + y * .030, sh[2] - .045], (sh + el) / 2 + [-.075, y * .020, .0], el + (wr - el) * .15 + [-.070, y * .015, .012], over] + fall_)
    pts = np.array(line[0][::-1] + [[back, 0, K * .905]] + line[1], float)
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    from scipy.interpolate import PchipInterpolator
    n, m = 220, 15
    u = np.linspace(0, t[-1], n)
    c = PchipInterpolator(t, pts)(u)
    for _ in range(14):
        c[1:-1] += .5 * ((c[:-2] + c[2:]) / 2 - c[1:-1])
    d = np.gradient(c, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    away = c - np.array([c[:, 0] * .0 + at('neck01')[0], c[:, 1] * .0, c[:, 2]]).T
    away[:, 2] = .02 + .20 * np.exp(-((u - t[4]) / .07) ** 2) + .20 * np.exp(-((u - t[-5]) / .07) ** 2)
    side = np.cross(d, away)
    side /= np.linalg.norm(side, axis=1)[:, None]
    for _ in range(30):
        side[1:-1] += .5 * ((side[:-2] + side[2:]) / 2 - side[1:-1])
        side /= np.linalg.norm(side, axis=1)[:, None]
    up = np.cross(side, d)
    ends = np.minimum(u, t[-1] - u)
    wide = .050 + .030 * step(.30, .02, ends) + .020 * np.exp(-((u - t[-1] / 2) / .12) ** 2)
    w = np.linspace(-1, 1, m)
    fold = .010 * np.sin(w[None] * 8 + 3 * np.sin(u[:, None] * 3)) * (.6 + .6 * step(0, .3, ends)[:, None] * 0 + .4)
    v = (c[:, None] + side[:, None] * (w[None, :, None] * wide[:, None, None]) + up[:, None] * fold[..., None]).reshape(-1, 3)
    i = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)).ravel()
    f = tris(np.stack([i, i + 1, i + m + 1, i + m], 1))
    from scipy.spatial import cKDTree  # the silk lies on the jacket, never in it
    tree = cKDTree(coat)
    for _ in range(3):
        d_, j = tree.query(v)
        deep = ((v - coat[j]) * coat_n[j]).sum(1)
        v = v + coat_n[j] * (np.clip(.011 - deep, 0, .05) * (d_ < .07))[:, None]
        g = v.reshape(n, m, 3)
        g[1:-1] += .35 * ((g[:-2] + g[2:]) / 2 - g[1:-1])
        g[:, 1:-1] += .35 * ((g[:, :-2] + g[:, 2:]) / 2 - g[:, 1:-1])
        v = g.reshape(-1, 3)
    if who.get('bloom'):  # closer points, to carry a row of flowers
        from scipy.ndimage import zoom
        g, n, m = v.reshape(n, m, 3), 660, 31
        v = np.stack([zoom(g[..., k], (n / g.shape[0], m / g.shape[1]), order=1, mode='nearest', grid_mode=False) for k in range(3)], 2).reshape(-1, 3)
        ends, w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(ends)), ends), np.linspace(-1, 1, m)
        i = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)).ravel()
        f = tris(np.stack([i, i + 1, i + m + 1, i + m], 1))
    nn = normals(v, f)
    v2 = np.concatenate([v + nn * .0012, v - nn * .0012])
    edge = np.concatenate([np.stack([a, b, b + n * m, a + n * m], 1) for a, b in ((np.arange(n - 1) * m, (np.arange(n - 1) + 1) * m), ((np.arange(n - 1) + 1) * m + m - 1, np.arange(n - 1) * m + m - 1))])
    rgb = np.tile(np.array(who['shawl'], float) * (1 - .10 * (np.abs(np.tile(w, n)) > .86))[:, None], (2, 1))
    if who.get('bloom'):
        run, across = np.meshgrid(np.linspace(0, t[-1], n) / .105, w * .55, indexing='ij')
        for off, r, petals, col in ((0, .34, 8, who['bloom'][0]), (0, .20, 8, who['bloom'][1]), (.5, .15, 4, who['bloom'][1])):
            dx = (run + off) % 1 - .5
            q = np.hypot(dx, across) / (r * (.72 + .28 * np.abs(np.cos(np.arctan2(across, dx) * petals / 2))))
            k = np.tile(step(1.05, .80, q).reshape(-1), 2)[:, None] * .9
            rgb = rgb * (1 - k) + np.array(col, float) * k
    return dict(v=v2, t=np.concatenate([f, f[:, ::-1] + n * m, tris(edge)]), rgb=rgb, name='girdle')


def head(b, B, P, who):
    """A thin moustache whose ends hang beside the mouth and a pointed tuft on the chin, as men of the Tang are painted; the cheeks bare."""
    parts, E, k = C.plain_head(b, B, P, who)
    if not who.get('beard'):
        return parts, E, k
    f, fuv, keep = B.faces, B.fuv, A.head_skin(B, who)
    rest, t, _ = refine(B.v, f[keep], B.uv[fuv[keep]], 3)
    q = (rest - E) / k
    x, s, z, L = q[:, 0], q[:, 1], q[:, 2], who['beard']
    y, fine = np.abs(s), noise(q * [1, 1, .3], 210, 5)
    out = np.clip((y - .004) / .027, 0, 1)
    mid = -.0508 - .0045 * out - .022 * np.maximum(0, out - .72) ** 1.2 * 3
    lip = np.exp(-((z - mid) / (.0034 - .0012 * out)) ** 4) * step(.0025, .005, y) * step(.034, .030, y) * step(-.012, -.002, x)
    wide = np.interp(-z, [.074, .080, .092, .105, .125], [.004, .006, .0135, .0150, .012])
    chin = step(1.15, .75, y / wide + .16 * fine) * step(-.0745, -.079, z) * step(-.135, -.118, z) * step(-.040, -.020, x)
    streak = .5 + .5 * np.sin((s * 1.2 + x * .3) * 1500 + 3 * fine)
    p = parts[0]
    n = normals(p['v'], p['t'])
    fall_ = chin * step(-.088, -.112, z) * np.exp(-(y / .0115) ** 2)
    p['v'] = p['v'] + n * ((chin * .0032 + lip * .0020) * k * (.7 + .4 * streak))[:, None] + (fall_ * L * .046 * k * (.86 + .14 * streak))[:, None] * np.array([.10, 0, -1.])
    have, col = p['over']
    mine = np.clip(np.maximum(chin * (.80 + .20 * streak), lip * .92), 0, 1)
    p['over'] = (np.maximum(have, mine), np.where((mine > have)[:, None], np.array(who['hair'], float) * (.55 + .5 * streak)[:, None], col))
    return parts, E, k


A.head = head


def build(name, who):
    """All parts of a person: a robe or dress cut in one piece and tied at the waist or high under the arms, sleeves, trousers, boots, head."""
    B = C.make_body(who)
    K, body = B.at('neck01')[2], B.faces
    steps = [A.pose(B, who, i / 8) for i in range(9)]
    pts = [s.posed() for s in steps]
    end, P, parts = steps[-1], pts[-1], []
    woman = who['sex'] == 'female'
    zb = K * (.845 if woman else .685)

    def cloth(key, *a, **kw):
        f = os.path.join(P0.WORK, f'{name}-{key}.npy')
        if os.path.exists(f) and not os.environ.get('PEOPLE_FRESH'):
            return np.load(f)
        os.makedirs(P0.WORK, exist_ok=True)
        r = fall(*a, log=f'{name} {key}', **kw)
        np.save(f, r)
        return r
    near = np.unique(body[(body < INNER).all(1)])
    if who.get('carry') in ('lute', 'pipe') or who.get('slim'):  # forearms held in front of the chest do not widen the skirt
        near = near[np.abs(B.v[near, 1]) < .17]
    near = P[near]
    near = near[(np.abs(near[:, 2] - zb) < .02) & (np.abs(near[:, 1]) < .19)]
    mid, w = (near[:, 0].max() + near[:, 0].min()) / 2, (np.ptp(near[:, 0]) / 2 + .008, min(near[:, 1].max(), .175) + .008)
    z0 = K * who.get('hem', .17)
    trim, ground = np.array(who['trim'], float), who['cloth']
    img = stripes(ground, who['stripe']) if who.get('stripe') else P0.pattern(who.get('weave', 'plain'), ground, who.get('ca', trim), who.get('cb', ground))
    if who.get('flowers'):
        img = flowers(img, *who['flowers'])
    rest = np.abs(B.v[:, 1])
    trunk = (body < INNER).all(1) & ~((rest[body].min(1) > .19) & (B.v[body, 2].min(1) > K * .52))  # the arms do not push the cloth
    # below the tie: cloth that hangs
    v, f, pin, flat = P0.skirt(zb + .012, z0, (w[0] + .010, w[1] + .010), who.get('foot', (.200, .235) if woman else (.245, .290)), who.get('folds', 14 if woman else 10), .020 if woman else .022, seed=who['seed'])
    c = np.array([mid - .008, 0, 0]) * np.linspace(1, .3, len(v))[:, None]
    out = cloth('skirt' if woman else 'gown', [P, P], body[trunk], v + c, f, pins=pin, frames=60, move=2, bend=.12 if woman else .2, mass=.5, stiff=12, friction=5, gap=.017)
    long = zb + .012 - z0
    parts.append(dict(kind='cloth', surf=P0.thick(out, f, flat, .003), sheet=P0.thick(out, f, flat, 0), img=img, name='skirt', trim=trim if woman else np.array(ground, float) * .55, hem=lambda q: step(.0045, .0025, np.abs(q[..., 0] + .30 + .05 * q[..., 1])) + step(long - .012, long - .010, q[..., 1]) if not woman else step(long - .030, long - .027, q[..., 1]) * (1 if who.get('lapel') or who.get('edge') else 0)))
    bv, bt, bs = D.girdle(out, zb - .012, .026 if woman else .026, proud=.006)
    if not woman:  # a leather belt has no hanging knot
        bv, bt, bs = bv[:160 * 5], bt[(bt < 160 * 5).all(1)], bs[:160 * 5]
    parts.append(dict(v=bv, t=bt, rgb=np.array(who.get('belt', trim if woman else LEATHER), float) * bs[:, None], name='girdle'))
    if not woman and who.get('plates', True):  # small bronze plates on the belt
        for i in (0, 6, 12, 154, 148, 24, 136, 40, 120):
            p = bv[160 * 2 + i]
            d = p - [mid, 0, p[2]]
            d /= np.linalg.norm(d) + 1e-9
            v, t = rod(p - d * .002, p + d * .004, .0085, .0080, 12)
            parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), (188, 150, 84), float)))
    z = B.v[:, 2]
    # above the tie: jacket or upper robe with narrow sleeves, shaped on the body itself, wider, with folds at elbow, armpit and belt
    y = np.abs(B.v[:, 1])
    wrist = np.abs(B.head[B.names.index('wrist.L'), 1])
    m = (z[body].min(1) > zb - .055) & ~((z[body].max(1) > K * np.where(woman, np.where(B.v[body, 0].mean(1) < B.at('neck01')[0] - .03, .995, .972), .988)) & (y[body].min(1) < .074)) & (z[body].max(1) < K * 1.045) & (y[body].max(1) < wrist + .035) & (body < 13380).all(1)
    if woman:
        m |= (y[body].min(1) > .17) & (z[body].min(1) > K * .74) & (y[body].max(1) < wrist + .035) & (body < 13380).all(1)
    av, at_, auv = refine(P, body[m], B.uv[B.fuv[m]], 3)
    a0, _, _ = refine(B.v, body[m], B.uv[B.fuv[m]], 3)
    l = np.abs(a0[:, 1])
    along = np.zeros(len(a0))
    for s, sg in (('L', 1), ('R', -1)):  # how far down the forearm a point lies: the sleeve ends before the thumb
        e0, e1 = (B.head[B.names.index(j + s)] for j in ('lowerarm01.', 'wrist.'))
        along = np.where(np.sign(a0[:, 1]) == sg, (a0 - e0) @ (e1 - e0) / ((e1 - e0) @ (e1 - e0)), along)
    on = along[at_].max(1) < .95
    at_, auv = at_[on], auv[on]
    N = normals(av, at_)
    arm = step(.13, .19, l)
    soft = noise(a0, 9, 5)
    # cloth bridges hollows: smooth the trunk before it is widened
    e = np.concatenate([at_[:, [0, 1]], at_[:, [1, 2]], at_[:, [2, 0]]])
    q, deg = av + N * .006, np.bincount(e[:, 0], minlength=len(av)).astype(float)
    used = deg > 0
    border = np.ones(len(av), bool)
    pair = {}
    ec = np.sort(e, 1)
    key = ec[:, 0].astype(np.int64) * len(av) + ec[:, 1]
    uq, ct_ = np.unique(key, return_counts=True)
    edge = uq[ct_ == 1]
    border[:] = False
    border[edge // len(av)] = border[edge % len(av)] = True
    for _ in range(90 if woman else 60):
        s = np.stack([np.bincount(e[:, 0], q[e[:, 1], i], len(av)) for i in range(3)], 1) / np.maximum(deg, 1)[:, None]
        k = .6 * (1 - .75 * arm) * (used & ~border)
        q = q + (s - q) * k[:, None]
    if not woman:  # a robe is cut wide and hangs from the shoulders to the belt: the chest does not show through it
        cx, up_ = a0[:, 0] * 0 + mid, np.clip((a0[:, 2] - zb) / (K * .84 - zb), 0, 1)
        core = arm < .3
        lv_ = np.digitize(q[:, 2], np.linspace(zb, K * .92, 14))
        ax_, ay_, cx_ = (np.zeros(16) for _ in range(3))
        for i in range(16):
            o = core & (lv_ == i) & used
            if o.sum() > 9:
                cx_[i], ax_[i], ay_[i] = (q[o, 0].max() + q[o, 0].min()) / 2, np.ptp(q[o, 0]) / 2, min(np.abs(q[o, 1]).max(), .175)
        good = ax_ > 0
        lvl = np.interp(np.arange(16), np.flatnonzero(good), ax_[good]), np.interp(np.arange(16), np.flatnonzero(good), ay_[good]), np.interp(np.arange(16), np.flatnonzero(good), cx_[good])
        at_h = np.clip((q[:, 2] - zb) / (K * .92 - zb) * 13 + .5, 0, 15)
        rx, ry, cx = (np.interp(at_h, np.arange(16), v) for v in lvl)
        th = np.arctan2(q[:, 1] / ry, (q[:, 0] - cx) / rx)
        sup = (np.abs(np.cos(th)) ** 2.4 + np.abs(np.sin(th)) ** 2.4) ** (-1 / 2.4)
        blouse = 1.015 + .085 * np.sin(np.clip(up_ * 1.25, 0, 1) * np.pi) ** .8
        want = np.stack([cx + np.cos(th) * sup * rx * blouse, np.sin(th) * sup * ry * blouse], 1)
        k_ = (1 - arm) * step(K * .90, K * .80, a0[:, 2]) * used
        wide_ = np.hypot(want[:, 0] - cx, want[:, 1]) > np.hypot(q[:, 0] - cx, q[:, 1])
        q[:, :2] += (want - q[:, :2]) * (k_ * np.where(wide_, 1, .5))[:, None]
        for _ in range(14):
            s = np.stack([np.bincount(e[:, 0], q[e[:, 1], i], len(av)) for i in range(3)], 1) / np.maximum(deg, 1)[:, None]
            q = q + (s - q) * (.5 * used * ~border)[:, None]
    u, elbow = np.clip((l - .150) / (wrist - .150), 0, 1), np.abs(B.head[B.names.index('lowerarm01.L'), 1])
    fold = np.sin(l * 150 + 2.4 * soft + 26 * (a0[:, 2] - K * .93)) * arm
    at = .30 + np.exp(-((l - elbow) / .045) ** 2) + .9 * step(.80, .95, u)
    h = a0[:, 2] - zb
    over = (1 - arm) * np.exp(-((h - .035) / .045) ** 2)
    pleat = np.sin(np.arctan2(a0[:, 1], a0[:, 0] - mid) * 13 + 2 * soft + 5 * h) * (1 - arm) * step(.26, .03, h)
    pull = np.sin((l * .8 + a0[:, 2]) * 120 + 2 * soft) * np.exp(-((l - .15) / .05) ** 2) * step(K * .80, K * .86, a0[:, 2]) * step(K * .95, K * .90, a0[:, 2])
    N = normals(q, at_)
    loose = 0 if woman else .010 * step(.19, .30, l) * step(1.0, .55, u) + .010 * np.exp(-((l - elbow) / .07) ** 2) * (a0[:, 2] < 9)
    off = loose + .010 + .006 * arm - .0055 * step(.55, .95, u) + (.0024 if woman else .0040) * fold * at + .0022 * soft + .014 * over + .0032 * pleat + .0026 * pull
    av = np.where(((av - q) * N).sum(1)[:, None] > 0, av, q) + N * off[:, None]
    av[:, 2] -= .012 * over
    cuff = step(.925, .935, u) * (1 if who.get('lapel') else 0)
    paint = cuff
    if who.get('lapel'):  # the coat of the west: an edge down the front, turned over on the left of the chest
        d = K * 1.0 - a0[:, 2]
        front = (a0[:, 0] > .02) * (1 - arm)
        paint = np.maximum(cuff, front * np.maximum(step(.017, .014, l), step(.010, .014, d) * step(.215, .205, d) * step(0, .003, a0[:, 1]) * step(.082, .079, a0[:, 1] + .30 * np.maximum(0, d - .05))))
    trims = np.tile(trim, (len(av), 1))
    if who.get('crossed'):  # a monk's robe: two bands cross on the chest, the wearer's left one outside
        d, y_ = K * 1.0 - a0[:, 2], a0[:, 1]
        front = (a0[:, 0] > B.at('neck01')[0] - .05) * (1 - arm)
        edge_ = .062 - .36 * d
        inner = step(.013, .010, np.abs(y_ + edge_)) * (d < .19)
        outer = step(.013, .010, np.abs(y_ - edge_))
        inside = step(-.004, 0, edge_ - np.abs(y_))
        paint = front * np.maximum(np.maximum(inner, outer), inside)
        trims = np.where((inside > np.maximum(inner, outer))[:, None], np.array([214., 200, 172]), np.array(trim, float))
    elif not woman and not who.get('lapel'):  # the front is lapped over to the wearer's right: its edge runs from the collar down to the belt
        d = K * .985 - a0[:, 2]
        paint = np.maximum(paint, (a0[:, 0] > B.at('neck01')[0] - .05) * (1 - arm) * step(.0040, .0022, np.abs(a0[:, 1] + .062 + .075 * step(0, .30, d))) * (d > -.02))
        trims = np.tile(np.array(ground, float) * .55, (len(av), 1))
    parts.append(dict(v=av, t=at_, uv=np.stack([a0[:, 1], a0[:, 2]], 1)[at_] * 4.2, img=(flowers(P0.pattern('plain', who['blouse'], trim, trim), *who['sprigs']) if who.get('sprigs') else P0.pattern('plain', who['blouse'], trim, trim)) if woman else img, over=(paint, trims), laid=auv, name='sleeves'))
    # the round collar
    nk = end.at('neck01')
    ring_ = av[(np.abs(a0[:, 1]) < .10) & (a0[:, 2] > K * .95)]
    ga = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    c0 = np.array([nk[0] + .006, 0])
    pa, pr = np.arctan2(ring_[:, 1], ring_[:, 0] - c0[0]), np.hypot(ring_[:, 0] - c0[0], ring_[:, 1])
    rr, zz_ = [], []
    for g in ga:
        o = np.abs(np.angle(np.exp(1j * (pa - g)))) < .16
        i = np.argmin(pr[o])
        rr.append(pr[o][i]), zz_.append(ring_[o][i, 2])
    ker = np.exp(-.5 * (np.arange(-9, 10) / 4) ** 2)
    ker /= ker.sum()
    rr, zz_ = (np.convolve(np.r_[a[-9:], a, a[:9]], ker, 'valid') for a in (np.array(rr), np.array(zz_)))
    tube = np.linspace(0, 2 * np.pi, 10, endpoint=False)
    G_, T_ = np.meshgrid(ga, tube, indexing='ij')
    r_ = rr[:, None] - .002 + .0065 * np.cos(T_)
    cv = np.stack([c0[0] + np.cos(G_) * r_, np.sin(G_) * r_, zz_[:, None] + .003 + .011 * np.sin(T_)], 2).reshape(-1, 3)
    i = np.arange(720)
    up = i // 10 * 10 + (i + 1) % 10
    parts.append(dict(v=cv, t=tris(np.stack([i, (i + 10) % 720, (up + 10) % 720, up], 1)), rgb=np.full((720, 3), who['trim'] if woman or who.get('lapel') else np.array(ground) * .82, float), name='girdle'))
    if not woman or not who.get('shawl'):  # the edge of a white undershirt stands inside the collar and closes it round the neck
        o = (np.abs(B.v[:, 2] - (K + .012)) < .035) & (np.abs(B.v[:, 1]) < .085) & (np.arange(len(B.v)) < INNER)
        np_ = P[o]
        r1 = np.array([np.median(np.sort(np.hypot(np_[:, 0] - c0[0], np_[:, 1])[np.abs(np.angle(np.exp(1j * (np.arctan2(np_[:, 1], np_[:, 0] - c0[0]) - g)))) < .5])[:12]) for g in ga])
        r1 = np.convolve(np.r_[r1[-9:], r1, r1[:9]], ker, 'valid')
        rows = [(rr - .001, zz_ - .006), (rr * .45 + r1 * .55 + .002, zz_ + .010), (r1 + .0065, zz_ + .024), (r1 + .0035, zz_ + .025), (r1 + .001, zz_ + .008)]
        nv = np.concatenate([np.stack([c0[0] + np.cos(ga) * r, np.sin(ga) * r, h], 1) for r, h in rows])
        i = np.arange(72 * 4)
        j_ = i // 72 * 72 + (i + 1) % 72
        parts.append(dict(v=nv, t=tris(np.stack([i, j_, j_ + 72, i + 72], 1)), rgb=np.full((len(nv), 3), (226, 218, 200), float), name='girdle'))
    far_, ang, out_r = [], np.arctan2(av[:, 1], av[:, 0] - c0[0]), np.hypot(av[:, 0] - c0[0], av[:, 1])  # the cloth goes on under the collar
    for g, r in zip(ga, rr):
        o = (np.abs(np.angle(np.exp(1j * (ang - g)))) < .10) & (out_r > r + .016) & (out_r < r + .036) & (a0[:, 2] > K * .93)
        far_.append(av[o].mean(0) if o.any() else [c0[0] + np.cos(g) * (r + .02), np.sin(g) * (r + .02), np.nan])
    far_ = np.array(far_)
    far_[:, 2] = np.where(np.isnan(far_[:, 2]), zz_ - .012, far_[:, 2])
    far_ = np.stack([np.convolve(np.r_[c[-9:], c, c[:9]], ker, 'valid') for c in far_.T], 1) - [0, 0, .005]
    far_[:, :2] -= .006 * np.stack([np.cos(ga), np.sin(ga)], 1)
    near_ = np.stack([c0[0] + np.cos(ga) * (rr - .001), np.sin(ga) * (rr - .001), zz_ - .001], 1)
    nv = np.concatenate([near_, near_ * .67 + far_ * .33, near_ * .33 + far_ * .67, far_])
    i = np.arange(72 * 3)
    j_ = i // 72 * 72 + (i + 1) % 72
    parts.append(dict(v=nv, t=tris(np.stack([i, i + 72, j_ + 72, j_], 1)), rgb=np.full((len(nv), 3), np.array(who['blouse'] if woman else ground, float) * .9), name='girdle'))
    # legs: trousers in tall boots
    m = (z[body].max(1) < K * .46) & (z[body].min(1) > .050) & (body < 13380).all(1)
    lv, lt, luv = refine(P, body[m], B.uv[B.fuv[m]], 3)
    N, h = normals(lv, lt), lv[:, 2]
    soft = noise(lv, 6, 2)
    boot = step(.345, .335, h) if who.get('boots', not woman) else 0 * h
    folds = np.sin(h * 62 + 2.2 * soft)
    if not woman and who.get('hem', .17) > .25:  # wide trousers of hemp, tied above the ankle
        tied = 0 if not who.get('boots', True) else .225
        full = step(.115 + tied, .20 + tied * .95, h) * (1 - step(.40 + tied * .2, .62 - tied * .3, h)) * (1 - .8 * tied)
        N[:, 2] *= 1 - full
        lv = lv + N * ((.034 + .006 * np.sin(np.arctan2(N[:, 1], N[:, 0]) * 7 + 3 * h * 4) + .004 * np.sin(h * 40 + 2 * soft)) * full)[:, None]
        lv[:, 2] -= .018 * step(.115, .17, h) * step(.30, .17, h) * (tied == 0)
    lv = lv + N * (.0125 - .005 * step(.13, .075, h) + .0022 * folds * (.3 + np.exp(-((h - .47) / .07) ** 2) + .8 * np.exp(-((h - .12) / .05) ** 2)) * (1 - .55 * boot) + .003 * boot * step(.325, .335, h))[:, None]
    q = np.array(who.get('legs', (206, 196, 176)), float) * (1 - boot[:, None]) + np.array(who.get('shoe', BLACK), float) * boot[:, None]
    parts.append(dict(v=lv, t=lt, rgb=q * (1 + .03 * folds)[:, None], laid=luv, name='legs'))
    m = (z[body].max(1) < .125) & (body < 13380).all(1)
    sv, _, _ = refine(P, body[m], B.uv[B.fuv[m]], 1)
    for s in (1, -1):
        hv, hf = P0.hull(sv[np.sign(sv[:, 1]) == s])
        wipe()
        o = thing('shoe', hv.mean(0) + (hv - hv.mean(0)) * [1.05, 1.12, 1.05], hf)
        g = o.modifiers.new('g', 'REMESH')
        g.mode, g.voxel_size = 'VOXEL', .002
        g = o.modifiers.new('y', 'SMOOTH')
        g.factor, g.iterations = .5, 40
        dv, dt, _ = P0.grab(o)
        tip = step(.62, 1, (dv[:, 0] - dv[:, 0].min()) / np.ptp(dv[:, 0]))
        dv[:, 2] = np.maximum(dv[:, 2] + .016 * tip ** 2, .001)
        parts.append(dict(v=dv, t=dt, rgb=np.array(who.get('shoe', BLACK), float) * (1 + .8 * step(.012, .008, dv[:, 2]))[:, None], name='shoe'))
    # hands and head
    skin, wr = A.skin_of(who), np.minimum(*(np.linalg.norm(B.v - B.head[B.names.index('wrist.' + s)], axis=1) for s in 'LR'))
    m = (y[body].min(1) > .30) & (wr[body].max(1) < .27) & (body < 13380).all(1)
    hv, ht, huv = refine(P, body[m], B.uv[B.fuv[m]], 1)
    parts.append(dict(v=hv, t=ht, uv=huv, img=skin, name='hands', kind=.5))
    (E, k), heads = A.head_of(end, B, P, who)
    if woman and who.get('high'):  # the knot stands on the crown and is wound taller, as on ladies of the capital
        for p in heads:
            if p.get('name') == 'cap':
                back = np.array([-.176, 0, .012]) * k + E
                q = P0.follow_head(end, B, back[None])[0]
                r = (p['v'] - q) @ np.array([[0, 0, 1.], [0, 1, 0], [-1., 0, 0]])
                p['v'] = P0.follow_head(end, B, (np.array(who['comb']['knot']) * k + E)[None])[0] + r * who['high'] + [0, 0, .024 * k]
    parts += heads
    if woman and who.get('high') and (who.get('wears') or who.get('comb_')):  # a peony and the gold top of a comb in the hair
        q = np.concatenate([p['v'] for p in heads if p.get('name') in ('hair', 'cap')])
        mid_ = np.array([-.075, 0, .150]) * k + E
        for kind_, way in (('wears', (.62, .60, .55)), ('comb_', (.92, -.05, .42))):
            if who.get(kind_):
                way = np.array(way) / np.linalg.norm(way)
                rel = q - mid_
                far_ = rel @ way
                close = np.linalg.norm(rel - far_[:, None] * way, axis=1) < .022
                r = far_[close & (far_ > 0)].max() if (close & (far_ > 0)).any() else .07
                spot = P0.follow_head(end, B, (mid_ + way * (r + (.0 if kind_ == 'wears' else .004)))[None])[0]
                parts.append(blossom(spot, way, .040 * k, who['wears']) if kind_ == 'wears' else comb(spot, way, .034 * k))
    if who.get('hat'):
        cv, ct, cc = hat(who['hat'], E, k, None)
        cv = P0.follow_head(end, B, cv)
        skull = P0.follow_head(end, B, (E + np.array([-.085, 0, .030]) * k)[None])[0]
        hv_ = next(p['v'] for p in heads if p.get('name') == 'head') - skull
        rh = np.linalg.norm(hv_, axis=1)
        tree, m_ = cKDTree(hv_ / rh[:, None]), 160 * 60  # the wound cloth goes round the head it sits on, not through it
        d_ = cv[:m_] - skull
        r_ = np.linalg.norm(d_, axis=1)
        need = rh[tree.query(d_ / r_[:, None], 10)[1]].max(1) + .0045
        need = (np.maximum(r_, need) - r_).reshape(60, 160)
        need = np.array([np.convolve(np.r_[q_[-8:], q_, q_[:8]], np.ones(17) / 17, 'valid') for q_ in np.maximum(need, np.roll(need, 3, 1))]) + .0015 * (need > 0)
        cv[:m_] += d_ / r_[:, None] * np.maximum(need.reshape(-1), np.maximum(0, rh[tree.query(d_ / r_[:, None], 4)[1]].max(1) + .002 - r_))[:, None]
        parts.append(dict(v=cv, t=ct, rgb=cc, name='cap'))
    if who.get('shawl'):
        parts.append(shawl(end, P, body, K, who, av, normals(av, at_)))
    # what is carried
    kind = who.get('carry')
    both = (end.at('finger3-2.L') + end.at('finger3-2.R')) / 2
    if kind in ('axe', 'mallet'):
        parts += C.tool(kind, end, 0)
    elif kind == 'staff':
        g = (end.at('finger3-2.R') + end.at('finger3-3.R') + end.at('wrist.R') * .6 + end.at('finger2-2.R') * .8 + end.at('finger1-3.R') * .6) / 4.
        v, t = rod((g[0], g[1], .01), (g[0], g[1], 1.92), .013, .012)
        parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), (112, 50, 36), float), name='tool'))
    elif kind == 'lute':
        parts += lute((end.at('finger3-1.L') + end.at('finger1-2.L')) / 2, (end.at('finger2-3.R') + end.at('finger1-3.R')) / 2)
    elif kind == 'pipe':  # a short pipe with a double reed, blown straight on
        lip = P0.follow_head(end, B, (E + np.array([.022, 0, -.072]) * k)[None])[0]
        low = (end.at('finger2-3.R') + end.at('finger1-3.R')) / 2
        d = (low - lip) / np.linalg.norm(low - lip)
        for A0, B0, r0, r1, c in ((lip, lip + d * .045, .004, .006, (214, 180, 116)), (lip + d * .04, low + d * .05, .0105, .0115, (128, 78, 44))):
            v, t = rod(A0, B0, r0, r1, 16)
            parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), c, float), name='tool'))
    elif kind == 'jar':
        parts.append(A.turned(A.JAR, both + [.012, 0, -.07], (92, 104, 88)))
    elif kind == 'bowl':
        parts.append(A.turned(A.BOWL, both + [.012, 0, .004], (150, 88, 56)))
    elif kind in ('silk', 'scroll'):  # bolts of plain silk, or a roll of paper
        rows = [(-.03, 0, .043), (.056, 0, .043), (.013, .074, .043)] if kind == 'silk' else [(.012, .012, .017)]
        for i, (x, zz, r) in enumerate(rows):
            half = .245 if kind == 'silk' else .135
            pr = [(.001, -half), (r * .35, -half), (r * .36, -half + .004), (r * .9, -half + .004), (r, -half + .008), (r, half - .008), (r * .9, half - .004), (r * .36, half - .004), (r * .35, half), (.001, half)]
            v, f_ = shell(pr, 48, lambda a: .015 * np.sin(a * 3 + i))
            v = np.stack([v[:, 0], v[:, 2], v[:, 1]], 1)
            col = [(228, 216, 188), (206, 178, 120), (184, 92, 70)][i] if kind == 'silk' else (222, 202, 158)
            parts.append(dict(v=v + both + [x + .01, 0, zz + r + .012], t=tris(f_)[:, ::-1], rgb=np.full((len(v), 3), col, float), name='carried'))
    drop = P[np.unique(body[(body < INNER).all(1)]), 2].min()
    for p in parts:
        for key in ('surf', 'sheet'):
            if key in p:
                p[key] = (p[key][0] - [0, 0, drop], *p[key][1:])
        if 'v' in p:
            p['v'] = p['v'] - [0, 0, drop]
    return parts


SKIN = 'skin_{}_{}_{}.jpg'
YM, MM, OM, YW, MW = SKIN.format('young', 'asian', 'male'), SKIN.format('middleage', 'asian', 'male'), SKIN.format('old', 'asian', 'male'), SKIN.format('young', 'asian', 'female'), SKIN.format('middleage', 'asian', 'female')
FOLD = {'L': ((.03, .12, -.26), (.215, .035, 1.06)), 'R': ((.03, -.12, -.26), (.225, -.030, 1.08))}
BEAT = {'L': ((.16, .10, -.20), (.42, .12, 1.12)), 'R': ((.12, -.14, -.12), (.40, -.20, 1.42))}
STAFF = {'L': A.DOWN['L'], 'R': ((.03, -.12, -.25), (.30, -.23, 1.12))}
CHOP, FIST = C.CHOP, C.FIST
DANCE = {'L': ((.02, .26, -.06), (.12, .52, 1.47)), 'R': ((.10, -.20, -.18), (.34, -.30, 1.10))}
HOLDER = dict(arms=A.HOLD, palm=A.CUP, grip={'L': .35, 'R': .35})
FOLDER = dict(arms=FOLD, palm={'L': (0, 0, 1), 'R': (0, 0, 1)}, grip={'L': .6, 'R': .6})
TALKER = dict(arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12})
MAN = dict(sex='male', kin=EAST, skin=YM, hair=(26, 22, 22), grip={'L': .3, 'R': .3}, palm=A.FLAT, seed=1, tan=(.84, .69, .57), age=.3, hat='futou', arms=A.DOWN, trim=(60, 48, 44), style='shaved', locks=dict(long=.004, curl=0, trim=.010, nape=-.070))
WOMAN = dict(MAN, sex='female', style='locks', skin=YW, hat=None, hem=.045, comb=dict(knot=(-.075, 0, .125), wave=.02), high=1.15, knot=1.15, tan=(.92, .77, .66))
CREAM, HEMP, INK, GREEN, BLUE, OCHRE, MADDER, PURPLE, WHITE, BROWN, ROSE, JADE = (222, 208, 176), (184, 164, 128), (62, 60, 68), (74, 100, 74), (74, 92, 124), (184, 140, 78), (152, 56, 44), (92, 48, 82), (234, 228, 212), (112, 84, 62), (200, 118, 102), (128, 152, 124)
face = A.face
PEOPLE = {
    'official': dict(MAN, **FOLDER, age=.62, build=(.0, .45), skin=MM, tall=1.69, cloth=GREEN, seed=3, hem=.085, face=face(cheek__volume_incr=.4, head__square=.3)),
    'clerk': dict(MAN, **HOLDER, carry='scroll', age=.25, build=(-.2, -.1), tall=1.67, cloth=BLUE, seed=5, nod=.10, face=face(head__oval=.5)),
    'townsman': dict(MAN, **TALKER, age=.80, build=(-.05, .2), skin=OM, tall=1.64, cloth=BROWN, seed=7, beard=1.1, hair=(120, 114, 108), hem=.15, turn=.12, face=face(cheek__volume_decr=.3, head__age_incr=.4)),
    'porter': dict(MAN, **HOLDER, carry='silk', age=.12, build=(.6, -.35), tall=1.66, cloth=HEMP, seed=9, hem=.42, step=.05, hat='jin', plates=False, belt=(150, 128, 92), legs=(150, 134, 106), boots=False, shoe=(120, 98, 66), tan=(.70, .55, .44), face=face(head__square=.4)),
    'guard': dict(MAN, carry='staff', arms=STAFF, palm={'L': (1, 0, .1), 'R': (0, 1, 0)}, grip={'L': .35, 'R': .92}, age=.35, build=(.5, .0), tall=1.75, cloth=(120, 62, 48), seed=11, hem=.32, face=face(head__rectangular=.5, chin__width_incr=.3)),
    'drummer': dict(MAN, carry='mallet', arms=BEAT, palm=FIST, grip={'L': .5, 'R': .92}, age=.20, build=(.65, -.2), tall=1.70, cloth=MADDER, seed=13, hem=.36, step=.08, tan=(.74, .59, .48), face=face(cheek__bones_incr=.4)),
    'lady': dict(WOMAN, high=1.55, **FOLDER, shawl=(214, 186, 132), age=.18, build=(-.1, .0), tall=1.60, cloth=MADDER, stripe=CREAM, blouse=JADE, trim=OCHRE, seed=15, bloom=((240, 232, 212), (170, 66, 54)), sprigs=((226, 226, 204), (196, 150, 80), .34), wears=(206, 74, 92), comb_=1, face=face(head__round=.4, cheek__volume_incr=.3)),
    'seller': dict(WOMAN, **TALKER, age=.66, build=(.1, .5), skin=MW, tall=1.56, cloth=(104, 112, 92), blouse=OCHRE, trim=BROWN, seed=19, sprigs=((236, 214, 160), (142, 70, 46), .36), turn=-.10, high=.95, tan=(.80, .64, .53), hair=(70, 62, 58), face=face(head__round=.5, cheek__volume_incr=.4)),
    'girl': dict(WOMAN, **HOLDER, carry='jar', age=.02, build=(-.2, -.25), tall=1.48, cloth=OCHRE, stripe=(150, 84, 58), blouse=CREAM, trim=MADDER, seed=21, high=.85, face=face(head__round=.4)),
    'singer': dict(WOMAN, **TALKER, age=.22, build=(-.1, .1), tall=1.60, cloth=(82, 122, 112), flowers=((238, 226, 196), (212, 128, 104), .62), blouse=ROSE, trim=CREAM, shawl=(232, 196, 96), seed=17, bloom=((250, 240, 214), (176, 74, 58)), wears=(240, 214, 208), comb_=1, high=1.6, turn=.10, face=face(head__oval=.4, cheek__volume_incr=.3)),
    'dancer': dict(WOMAN, arms=DANCE, palm={'L': (0, 0, -1), 'R': (0, 0, -1)}, grip={'L': .2, 'R': .2}, age=.12, build=(-.05, -.1), tall=1.60, cloth=(172, 40, 38), flowers=((232, 184, 88), (246, 226, 180), .66), sprigs=((206, 92, 70), (222, 168, 74), .34), bloom=((240, 226, 186), (212, 150, 66)), wears=(232, 120, 128), comb_=1, blouse=(236, 222, 190), trim=(206, 158, 62), shawl=(92, 146, 116), seed=29, high=1.65, nod=.10, turn=.22, step=.07, face=face(head__round=.3, cheek__volume_incr=.3)),
    'lutist': dict(WOMAN, carry='lute', arms={'L': ((.10, .15, -.19), (.325, .225, 1.335)), 'R': ((.08, -.15, -.21), (.355, -.075, 1.225))}, palm={'L': (-.6, 0, 1), 'R': (-1, .1, -.2)}, grip={'L': .62, 'R': .55}, age=.24, build=(-.1, .1), tall=1.60, cloth=(196, 122, 62), stripe=(236, 220, 186), blouse=(92, 122, 130), trim=(214, 176, 96), seed=37, high=1.6, nod=.12, turn=.18, shawl=(150, 62, 58), bloom=((240, 226, 190), (224, 164, 90)), sprigs=((222, 226, 214), (206, 160, 92), .34), wears=(226, 96, 84), comb_=1, face=face(head__oval=.3, cheek__volume_incr=.35)),
    'piper': dict(WOMAN, carry='pipe', arms={'L': ((.10, .13, -.22), (.215, .035, 1.345)), 'R': ((.10, -.13, -.24), (.255, -.030, 1.265))}, palm={'L': (-1, 0, .3), 'R': (-1, 0, .3)}, grip={'L': .62, 'R': .62}, age=.30, build=(-.1, .15), tall=1.59, cloth=(76, 94, 132), flowers=((226, 214, 180), (214, 150, 84), .60), blouse=(224, 196, 140), trim=(176, 74, 56), seed=39, high=1.5, nod=.06, shawl=(214, 206, 180), bloom=((150, 74, 70), (92, 124, 118)), wears=(238, 196, 120), comb_=1, face=face(head__round=.4, cheek__volume_incr=.3)),
    'merchant': dict(MAN, **TALKER, age=.52, build=(.05, .55), skin=MM, tall=1.67, cloth=(70, 92, 108), weave='rosette', ca=(92, 116, 128), cb=(58, 78, 94), seed=23, beard=.8, hem=.10, turn=-.10, face=face(cheek__volume_incr=.5, head__round=.4)),
    'carter': dict(MAN, carry='staff', arms=STAFF, palm={'L': (1, 0, .1), 'R': (0, 1, 0)}, grip={'L': .35, 'R': .92}, age=.40, build=(.35, -.2), skin=MM, tall=1.67, cloth=(118, 104, 84), seed=25, beard=.4, hem=.40, step=.05, plates=False, belt=(140, 118, 84), boots=False, shoe=(120, 98, 66), legs=(142, 126, 98), tan=(.70, .55, .44), face=face(head__square=.4, cheek__bones_incr=.3)),
    'poet': dict(MAN, **FOLDER, age=.45, build=(-.2, .05), skin=MM, tall=1.70, cloth=(226, 220, 204), seed=27, beard=.9, hem=.085, nod=.06, face=face(head__oval=.5, cheek__volume_decr=.2)),
    'collier': dict(MAN, **HOLDER, age=.95, build=(-.15, -.35), skin=OM, tall=1.60, cloth=(104, 98, 90), seed=35, beard=1.5, hair=(188, 184, 178), hem=.44, nod=.22, hat='jin', plates=False, belt=(96, 84, 66), legs=(92, 84, 74), boots=False, shoe=(70, 60, 48), tan=(.70, .66, .62), face=face(cheek__volume_decr=.5, head__age_incr=.6)),
    'monk': dict(MAN, **FOLDER, age=.55, build=(-.1, .2), skin=MM, tall=1.65, cloth=(150, 104, 62), crossed=1, trim=(92, 62, 40), seed=31, hat=None, hair=(168, 136, 116), brow=(40, 34, 32), hem=.10, belt=(120, 84, 52), plates=False, boots=False, shoe=(96, 78, 58), locks=dict(long=.003, curl=0, trim=.045, nape=-.070), face=face(head__round=.4)),
    'carpenter': dict(MAN, carry='axe', arms=CHOP, palm=FIST, grip={'L': .3, 'R': .92}, nod=.18, age=.50, build=(.5, -.1), skin=MM, tall=1.65, cloth=(150, 140, 118), seed=33, hem=.44, step=.06, hat='jin', plates=False, belt=(110, 92, 68), legs=(132, 118, 94), boots=False, shoe=(110, 90, 62), tan=(.70, .55, .44), face=face(cheek__bones_incr=.4)),
}
A.PEOPLE = P0.PEOPLE = PEOPLE
pose, head_of = A.pose, A.head_of
P0.build, P0.pose = build, pose

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
