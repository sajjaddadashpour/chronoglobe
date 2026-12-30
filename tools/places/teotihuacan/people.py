"""The people of the Teotihuacan model: bodies from MakeHuman (CC0), dress cut and draped in Blender. Uses the processor only.

    blender -b --factory-startup -t 6 --python people.py -- [name ... | pack]      # writes people.glb, people-colour.webp, people-form.webp

Men follow the small painted men of the water mountain wall in this house: a hip cloth with hanging ends or a short belted
kilt, a headband, bare feet. Women follow Hagerman 2018 (clay figurines): a long tunic, or a skirt with a shoulder cloth. The grinding woman's short tunic over a skirt is a guess.
Guesses: body heights and builds, hair, every colour of cloth, and what they carry. Faces are nobody's portrait.
PEOPLE_WORK: folder for unfinished work. HUMAN_PACK: a copy of the body data, if it is already on this computer.
"""
import os
import sys

import bpy
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
for p in ('..', os.path.join('..', 'persepolis')):
    sys.path.insert(0, os.path.join(HERE, p))
import body  # noqa: E402
if os.environ.get('HUMAN_PACK'):
    body.STORE = os.environ['HUMAN_PACK']
import importlib.util  # noqa: E402
_s = importlib.util.spec_from_file_location('people_tools', os.path.join(HERE, '..', 'persepolis', 'people.py'))
P0 = importlib.util.module_from_spec(_s)  # the shared cutting, draping and picture tools, written for Persepolis
sys.modules['people_tools'] = P0
_s.loader.exec_module(P0)
import dress as D  # noqa: E402
import hair as H  # noqa: E402
from body import Body, face_image, frame, turn  # noqa: E402
from drape import fall  # noqa: E402
from people_tools import belt, curl, grab, normals, refine, shell, skirt, smooth_noise, step, thick, tris  # noqa: E402,F401

P0.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'teotihuacan')
WORK = P0.WORK
T = P0  # the name look.py asks for
P0.LOW.update(end=420, belt=420, body=3600, hip=700, top=6000, shawl=2600, skirt=2600, head=2600, hands=1300, carried=1500)
P0.FINE.update(body=1.0, head=2.5, hands=1.3)
INNER = 13380  # points of the body itself; the rest are helpers


def make_body(who):
    sex, old = who['sex'], who['age']
    s = {**frame(sex, old, {'asian': 1}, *who.get('build', (0, 0)), proportions=.45), **who.get('face', {})}
    b = Body(s)
    b.v *= who['tall'] / b.v[np.unique(b.faces), 2].max()
    b.head = np.array([b.v[b.meta['joints'][k['head']]].mean(0) for k in b.meta['bones']])
    return b


LEAN = (('spine05', .18), ('spine03', .26), ('spine01', .24))  # from the lowest joint up


def pose(b0, who, t, sat=None):
    """t: 0 with the arms out to the sides .. 1 as wanted. sat: the same for the legs and back alone, for a tunic put on when already kneeling."""
    b, k = P0.copy(b0), b0.at('neck01')[2] / 1.46
    arms_t, t = t, t if sat is None else sat
    if who.get('kneel'):  # sitting back on the heels, leaning forward
        for s, q in (('L', 1), ('R', -1)):
            h = b.at('upperleg01.' + s)
            b.aim('upperleg01.' + s, 'lowerleg01.' + s, h * (1 - t) + (h + np.array([.40, q * .05, -.17]) * t) + np.array([0, 0, -.4]) * (1 - t))
            n = b.at('lowerleg01.' + s)
            b.aim('lowerleg01.' + s, 'foot.' + s, n + np.array([-.42 * t, 0, -.42 * (1 - t) - .03 * t]))
            b.rotate('foot.' + s, turn([0, 1, 0], .75 * t))
        for j, a in LEAN:
            b.rotate(j, turn([0, 1, 0], a * t))
    else:
        for s, q in (('L', 1), ('R', -1)):
            a = b.at('foot.' + s)
            b.aim('upperleg01.' + s, 'foot.' + s, [a[0] * .5 + who.get('step', 0) * q, q * .085, a[2]])
            b.rotate('foot.' + s, turn([0, 0, 1], -.08 * q))
    t = arms_t
    for s, q in (('L', 1), ('R', -1)):
        up, hand = who['arms'][s]
        sh, k1 = b.at('upperarm01.' + s), min(1, t * 1.35)
        b.aim('upperarm01.' + s, 'lowerarm01.' + s, sh + np.array([.02, q * .30, 0]) * (1 - k1) + np.array(up, float) * k1 + np.array([0, q * .12 * np.sin(k1 * np.pi), 0]))
        el = b.at('lowerarm01.' + s)
        b.aim('lowerarm01.' + s, 'wrist.' + s, el + np.array([.02, q * .25, 0]) * (1 - t) + (np.array(hand, float) * [1, 1, k] - el) * t + np.array([.10, q * .05, 0]) * np.sin(t * np.pi))
        if t > 0:
            f = b.at('finger3-1.' + s) - b.at('wrist.' + s)
            f /= np.linalg.norm(f)
            w = b.at('finger2-1.' + s) - b.at('finger5-1.' + s)
            w -= f * (w @ f)
            g = np.array(who['palm'][s], float)
            g -= f * (g @ f)
            a = np.arctan2(np.cross(w, g) @ f, w @ g)
            b.rotate('lowerarm02.' + s, turn(f, a * .5 * t))
            b.rotate('wrist.' + s, turn(f, a * .5 * t))
            curl(b, s, who['grip'][s] * t, who['grip'][s])
    b.rotate('neck02', turn([0, 0, 1], who.get('turn', 0) * t))
    b.rotate('neck03', turn([0, 1, 0], who.get('nod', 0) * t))
    return b


def worn_body(P, faces, m, N=None):
    """The body with the thickness of a wrapped cloth over some of its faces, for cloth that hangs over it."""
    N = normals(P, tris(faces))
    on = np.zeros(len(P))
    on[np.unique(faces[m])] = .010
    return P + N * on[:, None]


def lap(legs, z1, floor, waist, seed, d=.016):
    """A skirt laid over folded legs (points of their round shape): from the waist outwards, down, and a little way over the ground."""
    n, m, fine = 150, 44, 400
    a = np.linspace(-np.pi, np.pi, n, endpoint=False)
    c = np.array([(legs[:, 0].max() + legs[:, 0].min()) / 2, 0])
    ways = np.stack([np.cos(a), np.sin(a)], 1)
    far = ((legs[:, :2] - c) @ ways.T).max(0)  # how far the legs reach each way
    ring = np.stack([np.cos(a) * waist[0] + .008, np.sin(a) * waist[1]], 1)
    p = np.random.default_rng(seed).uniform(0, 6, 2)
    wave = np.sin(13 * a + .9 * np.sin(2 * a + p[0]) + .6 * np.sin(3 * a + p[1]))
    rows = []
    for j in range(fine + 1):
        t = j / fine
        g, h = step(0, .60, t), .08 * t + .92 * step(.10, .92, t)
        edge = c + ways * (far + .035 + .040 * max(0, t - .7) / .3 + .013 * wave * g)[:, None]
        rows.append(np.c_[ring * (1 - g) + edge * g, np.full(n, z1 - (z1 - floor - .016) * h)])
    v = np.stack(rows)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(v, axis=0), axis=2).mean(1))]
    v = v[np.searchsorted(s, np.linspace(0, s[-1], m + 1) - 1e-9)]  # rows equally far apart
    s = np.linspace(0, s[-1], m + 1)
    i = np.arange(n * m)
    e = i // n * n + (i + 1) % n
    flat = np.stack([np.tile(a * .42, m + 1), np.repeat(s, n)], 1)
    return v.reshape(-1, 3), np.stack([i, i + n, e + n, e], 1), np.arange(n * 2), flat, s[-1]


def cloth_sheet(inside, top, neck, sewn=None, d=.02, reach=1.04, turned_=None):
    """A cloth with a hole for the head, laid over the shoulders. inside(y, s): what is cloth; sewn(y, s): where front meets back.
    turned_: a square worn on its point, given as half its diagonals across and along; its weave then runs with its edges."""
    n = int(round(reach / d))
    idx, v, flat = {}, [], []
    for j in range(-n, n + 1):
        for i in range(-n, n + 1):
            y, s = (i * d, j * d) if not turned_ else ((i - j) * d * .7071, (i + j) * d * .7071 * turned_[1] / turned_[0])
            if not inside(y, s) or (y / neck[0]) ** 2 + ((s - neck[2]) / neck[1]) ** 2 < 1:
                continue
            a, r = abs(s), .13
            m = min(a / r, 1) * np.pi / 2
            idx[i, j] = len(v)
            v.append((np.sign(s) * (r * np.sin(m) + .03 * (a > r)) * 1.25 + .012, y, top - (r - r * np.cos(m)) * .6 - max(0, a - r) - .09 * max(0, abs(y) - .12) / .6))
            flat.append((y, s) if not turned_ else (i * d, j * d))
    f = [(idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]) for i, j in idx if all(k in idx for k in ((i + 1, j), (i, j + 1), (i + 1, j + 1)))]
    sew = [(k, idx[i, -j]) for (i, j), k in idx.items() if j < 0 and (i, -j) in idx and sewn and sewn(abs(i * d), abs(j * d)) and ((i - 1, j) not in idx or (i + 1, j) not in idx)]
    return np.array(v), np.array(f), sew, np.array(flat)


def woven(ground, stripe=None, coarse=70):
    n = 512
    y, x = np.mgrid[0:n, 0:n]
    c = np.tile(np.array(ground, float), (n, n, 1))
    if stripe:
        for at, w in ((0, 20), (30, 6)):
            c[(x % 256 >= at) & (x % 256 < at + w)] = stripe
    rng = np.random.default_rng(7)
    slub = np.repeat(rng.normal(0, 1, (n, 1)), n, 1) + np.repeat(rng.normal(0, 1, (1, n)), n, 0)
    return np.clip(c * (1 + .07 * np.sin(2 * np.pi * x * coarse / n) * np.sin(2 * np.pi * y * coarse / n) + .03 * slub)[..., None], 0, 255)


def head_skin(B, who):
    """Which faces belong to the head's own skin."""
    f, k = B.faces, who['tall'] / 1.7356
    z = (B.head[B.names.index('eye.L')][2] + B.head[B.names.index('eye.R')][2]) / 2
    return (B.v[f, 2].min(1) > z - .26 * k) & (np.abs(B.v[f, 1]).max(1) < .17) & (f < INNER).all(1)


def rings(faces, patch, n):
    """How many steps each point of a patch of skin lies from the patch's edge (0 at the edge; -1 outside the patch)."""
    d = np.full(n, -1)
    d[np.unique(faces[patch])] = 99
    d[np.intersect1d(np.unique(faces[patch]), np.unique(faces[~patch]))] = 0
    for i in range(3):
        near = faces[patch & (d[faces] == i).any(1)]
        d[near] = np.where(d[near] == 99, i + 1, d[near])
    return d


def head(b, B, P, who):
    """Skin of the head with hair raised out of the scalp, and the band round it."""
    f, fuv, v0 = b.faces, b.fuv, B.v
    k = who['tall'] / 1.7356
    E = (B.head[B.names.index('eye.L')] + B.head[B.names.index('eye.R')]) / 2
    keep = head_skin(B, who)
    hv, ht, huv = refine(P, f[keep], b.uv[fuv[keep]], 3)
    rv, _, _ = refine(v0, f[keep], b.uv[fuv[keep]], 3)
    q = (rv - E) / k
    x, y, z = q[:, 0], np.abs(q[:, 1]), q[:, 2]
    N, N0 = normals(hv, ht), normals(rv, ht)
    ear = np.exp(-(((x + .073) / .024) ** 2 + ((z + .016) / .032) ** 2) ** 3) * step(.060, .067, y)
    if who['sex'] == 'female':
        up, hair, shade = H.combed(q, seed=who['seed'], **who.get('comb', {}))
    else:
        up, hair, shade = H.locks(q, seed=who['seed'], **who.get('locks', {}))
    hair = hair * (1 - ear)
    if who.get('band'):  # the hair lies flat under it
        at = .046 + .012 * step(-.17, .03, x)
        up = up * (1 - .72 * np.exp(-((z - at) / .015) ** 4))
    up = up * (1 - ear)
    hv = hv + N * (up * k)[:, None]
    fine = smooth_noise(q * [.4, 1, .4], 150, 5)
    arch = .0160 + .0060 * np.sin(np.clip((y - .008) / .046, 0, 1) * np.pi) - .10 * np.maximum(0, y - .036)
    brow = np.exp(-((z - arch) / (.0026 if who['sex'] == 'female' else .0034)) ** 2) * step(.007, .013, y) * step(.054, .046, y) * step(-.02, .0, x)
    tuft = .5 + .5 * np.sin((y * .9 + z * .6) * 1900 + 2 * fine)
    hv = hv + N * (brow * .0008 * tuft)[:, None]
    col = np.where((brow > hair)[:, None], np.array(who['hair'], float) * .8, np.array(who['hair'], float) * shade[:, None])
    parts = [dict(v=hv, t=ht, uv=huv, img=None, over=(np.maximum(hair, brow * (.45 + .35 * tuft)), col), name='head', kind=.5)]
    if who.get('band'):  # a folded band that lies on the hair as it is, knotted behind
        r3, n = q + N0 * up[:, None], 160
        a = np.linspace(0, 2 * np.pi, n, endpoint=False)
        pa, pr = np.arctan2(r3[:, 1], r3[:, 0] + .070), np.hypot(r3[:, 0] + .070, r3[:, 1])
        level = lambda c: .046 + .012 * step(-.17, .03, -.070 + c * .105)
        on = np.abs(r3[:, 2] - level(np.cos(pa))) < .013
        r = np.array([np.percentile(pr[on][np.abs(np.angle(np.exp(1j * (pa[on] - w)))) < .10], 88) for w in a])
        g = np.exp(-.5 * (np.arange(-10, 11) / 4) ** 2)
        r = np.convolve(np.r_[r[-10:], r, r[:10]], g / g.sum(), 'valid')
        rows = []
        for h, o in ((-.0135, -.006), (-.0125, .0014), (-.004, .0032), (.004, .0022), (.0125, .0018), (.0135, -.006)):
            o = o + .0007 * np.sin(a * 7 + h * 400)
            rows.append(np.stack([-.070 + np.cos(a) * (r + o), np.sin(a) * (r + o), level(np.cos(a)) + h + .0012 * np.sin(a * 5 + 1)], 1))
        i = np.arange(n * 5)
        e = i // n * n + (i + 1) % n
        v, t = np.concatenate(rows), tris(np.stack([i, e, e + n, i + n], 1))
        back = np.array([-.070 - r[n // 2] - .004, 0, level(-1.)])
        for side, long in ((1, .085), (-1, .070)):  # the two ends of the knot
            u, h = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(0, 1, 12))
            p = np.stack([back[0] - .006 * np.sin(h * np.pi) - .002 * np.cos(u * 3), side * (.006 + .020 * h) + u * (.007 + .005 * h), back[2] + .002 - h * long], 2).reshape(-1, 3)
            i = np.arange(6) + np.arange(11)[:, None] * 7
            s = tris(np.stack([i, i + 1, i + 8, i + 7], 2).reshape(-1, 4))
            t = np.concatenate([t, s + len(v), s[:, ::-1] + len(v)])
            v = np.concatenate([v, p])
        kv, kf = shell([(.0005, -.011), (.008, -.007), (.011, 0), (.008, .007), (.0005, .011)], 20)
        t = np.concatenate([t, tris(kf) + len(v)])
        v = np.concatenate([v, kv + back])
        rgb = np.array(who['band'], float) * (.93 + .05 * np.sin(v[:, 2] * 1500) + .05 * smooth_noise(v, 40, 3))[:, None]
        parts.append(dict(v=P0.follow_head(b, B, v * k + E), t=t, rgb=rgb, name='cap'))
    if who['sex'] == 'female':  # the hair wound into a knot at the back of the head
        a, w = np.meshgrid(np.linspace(0, 2 * np.pi, 61)[:-1], np.linspace(-1, 1, 25))
        wind = .0022 * np.sin(a * 2 + w * 26) + .0009 * np.sin(a * 5 + w * 90)
        rr = np.sqrt(np.maximum(1 - w ** 2, .0004)) * (.034 + wind)
        v = np.stack([-w * .024 - .002, np.cos(a) * rr * 1.05, np.sin(a) * rr], 2).reshape(-1, 3) * who.get('knot', 1)
        i = np.arange(60 * 24)
        e = i // 60 * 60 + (i + 1) % 60
        v = v @ np.array([[.94, 0, -.34], [0, 1, 0], [.34, 0, .94]]) + [-.176, 0, .012]
        parts.append(dict(v=P0.follow_head(b, B, v * k + E), t=tris(np.stack([i, i + 60, e + 60, e], 1)), rgb=np.array(who['hair'], float) * (.75 + 190 * (wind + .0015).reshape(-1, 1)), name='cap'))
    if who.get('spools'):  # ear ornaments, as the figurines wear them
        for s in (1, -1):
            pr, vf = [(.001, .006), (.007, .004), (.015, .007), (.0165, .003), (.015, 0), (.001, 0)], None
            v, vf = shell(pr, 40)
            v = np.stack([v[:, 0], s * v[:, 2], v[:, 1] * s], 1) + [-.070, s * .083, -.040]
            parts.append(dict(v=P0.follow_head(b, B, v * k + E), t=tris(vf), rgb=np.tile(np.array([92, 128, 104], float), (len(v), 1)), name='spool'))
    return parts, E, k


def skin_of(who):
    return np.clip(np.asarray(face_image(who['skin']).convert('RGB')).astype(float) * np.array(who['tan']), 0, 255)


def head_of(end, B, P, who):
    """Skin, hair, band and eyes. Returns where the eyes are, and the parts."""
    parts, E, k = head(end, B, P, who)
    parts[0]['img'] = skin_of(who)
    ev, ef, efu, euv, ref, _ = B.worn('eyes_high-poly')
    ball = ~((euv[efu][..., 0].mean(1) > .86) & (euv[efu][..., 1].mean(1) < .14))
    ef, efu = ef[ball], efu[ball]
    ev = end.follow(ev * who['tall'] / (B.raw[np.unique(B.faces), 1].max() - B.low) / .1, ref)
    parts.append(dict(v=ev, t=tris(ef), uv=np.concatenate([euv[efu][:, [0, 1, 2]], euv[efu][:, [0, 2, 3]]]), img=np.asarray(face_image('eyes_darkbrown.png').convert('RGB')).astype(float), name='eyes', kind=1.))
    return (E, k), parts


def turned(profile, at, rgb):
    v, f = shell(profile, 72)
    shade = 1 + .06 * np.sin(v[:, 2] * 210)[:, None] * [1, 1, 1]
    return dict(v=v + at, t=tris(f[:, ::-1]), rgb=np.array(rgb, float) * shade, name='carried')


JAR = [(.001, .03), (.07, .032), (.106, .09), (.10, .135), (.041, .20), (.037, .235), (.055, .262), (.062, .265), (.066, .255), (.045, .235), (.05, .20), (.112, .14), (.118, .09), (.08, .02), (.045, 0), (.001, 0)]
BOWL = [(.001, .012), (.05, .015), (.095, .05), (.112, .078), (.118, .078), (.102, .045), (.055, .004), (.001, 0)]


def build(name, who):
    B = make_body(who)
    K = B.at('neck01')[2]
    steps = [pose(B, who, i / 8) for i in range(9)]
    pts, faces = [s.posed() for s in steps], B.faces
    end, P = steps[-1], pts[-1]
    core = (faces < INNER).all(1)
    z0, parts = B.v[:, 2], []

    def cloth(key, *a, **kw):
        path = os.path.join(WORK, f'teo-{name}-{key}.npy')
        if os.path.exists(path) and not os.environ.get('PEOPLE_FRESH'):
            return np.load(path)
        os.makedirs(WORK, exist_ok=True)
        r = fall(*a, log=f'{name} {key}', **kw)
        np.save(path, r)
        return r

    def garment(key, out, f, flat, img, hem=None, trim=(0, 0, 0)):
        parts.append(dict(kind='cloth', surf=thick(out, f, flat), sheet=thick(out, f, flat, 0), img=img, name=key, cut=(lambda q: 3. * (q[..., 1].mean(1) < 0)) if key == 'top' else None, hem=hem or (lambda q: np.zeros(q.shape[:-1])), trim=np.array(trim, float)))

    # ---------- dress ----------
    zb, low = K * .70, 0
    ring = B.v[np.unique(faces[core])]  # the waist as this body has it
    ring = ring[(np.abs(ring[:, 2] - zb) < .035) & (np.abs(ring[:, 1]) < .24)]
    w = (max(ring[:, 0].max() - .008, .008 - ring[:, 0].min()) + .004, ring[:, 1].max() + .004)
    if who['dress'] in ('hips', 'kilt'):
        img = np.array(who['cloth'], float)
        m = (z0[faces].max(1) < K * .705) & (z0[faces].min(1) > K * .515) & core & (np.abs(B.v[faces, 1]).max(1) < .26)
        hv, ht, _ = refine(P, faces[m], B.uv[B.fuv[m]], 2)
        N = normals(hv, ht)
        crease = np.sin(hv[:, 2] * 120 + 24 * np.abs(hv[:, 1]) + 2.5 * smooth_noise(hv, 6, 2))
        parts.append(dict(v=hv + N * (.009 + .0022 * crease)[:, None], t=ht, rgb=img * (.93 + .07 * crease)[:, None], name='hip'))
        worn = hv + N * .009
        if who['dress'] == 'hips':  # the two ends, hanging in front and behind from under the belt
            for key, side, long in (('front', 1, .40), ('behind', -1, .34)):
                nu, nv = 19, int(round(long / .0125)) + 1
                u, h = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv))
                line = worn[(np.abs(worn[:, 2] - (zb - .025)) < .02) & (np.abs(worn[:, 1]) < .05)][:, 0]
                x0 = (line.max() if side > 0 else line.min()) + side * .006
                fold = .010 * np.cos(u * 8.5 + .8 * np.sin(2 * u))  # gathered at the belt, wider below
                v = np.stack([x0 + side * (fold * .8 + .010 + .030 * np.sqrt(h)), u * (.062 + .028 * h ** .7), zb - .010 - h * long], 2).reshape(-1, 3)
                i = np.arange(nu - 1) + np.arange(nv - 1)[:, None] * nu
                f = np.stack([i, i + 1, i + nu + 1, i + nu], 2).reshape(-1, 4)
                f = f[:, ::-1] if side > 0 else f
                flat = np.stack([(u * .085).ravel(), (h * long).ravel()], 1)
                out = cloth(key, [worn_body(P, faces, m, N=None), worn_body(P, faces, m, N=None)], faces, v, f, pins=np.arange(nu * 2), frames=70, move=2, bend=.06, mass=.5, stiff=11, friction=6)
                garment('end', out, f, flat, woven(who['cloth']), lambda q, t=long: step(t - .040, t - .036, q[..., 1]) * step(t - .012, t - .016, q[..., 1]), who['trim'])
        else:
            v, f, pin, flat = skirt(zb + .012, K * .40, (w[0] + .004, w[1] + .004), (.185, .215), 9, .014, seed=who['seed'])
            worn = cloth('kilt', [P, P], faces, v, f, pins=pin, frames=60, move=2, bend=.2, mass=.5, stiff=12, friction=4)
            garment('skirt', worn, f, flat, woven(who['cloth'], who.get('stripe')), lambda q, t=zb + .012 - K * .40: step(t - .035, t - .03, q[..., 1]), who['trim'])
        v, t, shade = D.girdle(worn, zb - .012, .042)
        n = 160
        top = v[n * 4:n * 5]
        mid_ = top.mean(0)
        edge = np.concatenate([top + [0, 0, -.001], mid_ + (top - mid_) * [.70, .70, 1] - [0, 0, .010]])  # the folded edge inside, so that no gap shows round the waist
        i, e = np.arange(n), (np.arange(n) + 1) % n
        parts.append(dict(v=edge, t=tris(np.stack([i, e, e + n, i + n], 1)), rgb=np.full((2 * n, 3), who['cloth'], float) * .8, name='belt'))
        parts.append(dict(v=v, t=t, rgb=np.array(who['trim'], float) * np.array(shade)[:, None], name='belt'))
        bare = z0[faces].max(1) < 9
    else:
        kneel = who.get('kneel')
        hit, hf = pts, faces
        if kneel:  # a floor that rises to the folded legs, so that the skirt can spread on it
            g = np.linspace(-1.1, 1.1, 23)
            gx, gy = np.meshgrid(g, g)
            i = np.arange(22) + np.arange(22)[:, None] * 23
            sheet = np.stack([i, i + 1, i + 24, i + 23], 2).reshape(-1, 4) + len(P)
            used = np.unique(faces[core])
            hit = [np.concatenate([p, np.stack([gx.ravel(), gy.ravel(), np.full(gx.size, p[used, 2].min() - .004)], 1)]) for p in pts]
            low = P[used, 2].min()
            limbs = np.unique(faces[core & (z0[faces].max(1) < K * .56) & (z0[faces].min(1) > .10)])
            kv, kt = P0.hull(P[limbs])  # the folded legs as one round shape, or the cloth is caught between them
            hit = [np.concatenate([p, kv]) for p in hit]
            hf = np.concatenate([tris(faces[z0[faces].min(1) > K * .50]), tris(sheet), kt + len(P) + gx.size])
        if who['dress'] == 'skirt':
            long_ = zb + .02 - .10
            if kneel:
                v, f, pin, flat, long_ = lap(kv, zb + .02, low, (w[0] + .008, w[1] + .008), who['seed'])
                out = cloth('skirt', [hit[-1], hit[-1]], hf, v, f, pins=pin, frames=90, move=2, bend=.10, mass=.5, stiff=12, friction=12)
            else:
                v, f, pin, flat = skirt(zb + .02, .10, (w[0] + .008, w[1] + .008), (.200, .225), 6, .016, seed=who['seed'])
                out = cloth('skirt', [P, P], hf, v, f, pins=pin, frames=70, move=2, bend=.25, mass=.5, stiff=12, friction=6)
            t, below = long_, tris(f)
            garment('skirt', out, f, flat, woven(who['cloth'], who.get('stripe')), lambda q: step(t - .06, t - .055, q[..., 1]) * step(t - .02, t - .025, q[..., 1]), who['trim'])
        long = who.get('long', .58)
        if who['dress'] == 'tunic' or who.get('under'):  # a tunic: two widths sewn at the sides
            near = P[np.unique(faces[core])] if not kneel else B.v[np.unique(faces[core])]
            near = near[(np.abs(near[:, 2] - zb) < .03) & (np.abs(near[:, 1]) < .22)]
            mid_, w1 = (near[:, 0].max() + near[:, 0].min()) / 2, (np.ptp(near[:, 0]) / 2 + .030, near[:, 1].max() + .035)
            v, f, sew, pin, flat, n = D.tunic(K + .058, zb, K + .058 - long, w1, half=who.get('wide', .36), sleeve=who.get('wide', .36) + .045, deep=.20, blouse=0, hem=(w1[0] + (.060 if kneel else .035), w1[1] + (.055 if kneel else .035)), neck=(.066, .062, .012) if kneel else (.080, .068, .014), folds=who.get('folds', 13), seed=who['seed'], mid=mid_)
            v, sew = v[:n], [s for s in sew if max(s) < n]  # no belt
            hit2, hf2 = hit, hf
            if kneel:
                sat = [pose(B, who, i / 8, 1.) for i in range(9)]
                hit2 = [np.concatenate([s.posed(), hit[0][len(P):], out]) for s in sat]  # and it lies over the skirt
                hf2 = np.concatenate([hf, below + len(hit[0])])
                up = v[:, 2].copy()
                for j, a in LEAN[::-1]:  # the cloth is bent as her back is
                    at, k = B.at(j), step(-.05, .05, up - B.at(j)[2])[:, None]
                    v = v * (1 - k) + ((v - at) @ turn([0, 1, 0], a).T + at) * k
            soft = dict(pull=8, bend=.04, mass=.5, stiff=11, friction=14, selfgap=.003)
            hold = None
            if kneel:  # first it settles on her; then the line of the shoulders keeps its place while the arms come forward, or it slips off
                v = cloth('settled', [hit2[0], hit2[0]], hf2, v, f, sew, frames=36, move=2, **soft)
                hold = np.flatnonzero((np.abs(flat[:, 1]) < .035) & (np.abs(flat[:, 0]) > .075) & (np.abs(flat[:, 0]) < .125))
            out = cloth('tunic', hit2, hf2, v, f, sew, pins=hold, frames=130 if kneel else 150, move=60, wait=8 if kneel else 20, **soft)
            garment('top', out, f, flat, woven(who['tunic'], who.get('tstripe')), lambda q: step(long - .045, long - .04, np.abs(q[..., 1])), who['trim'])
        if who.get('shawl'):  # the shoulder cloth: a square worn with its points in front and behind
            v, f, sew, flat = cloth_sheet(lambda y, s: abs(y) / .50 + abs(s) / .60 <= 1.001, K + .072, (.070, .078, .018), d=.0198, turned_=(.50, .60))
            out = cloth('shawl', hit, hf, v, f, frames=170, move=60, bend=.03, mass=.45, stiff=12, friction=30)
            garment('shawl', out, f, flat, woven(who['shawl'], who.get('sstripe')), lambda q: step(.313, .319, np.maximum(np.abs(q[..., 0]), np.abs(q[..., 1]))), who['trim2'])
        up = z0[faces]
        bare = (np.abs(B.v[faces, 1]).min(1) > .17) & (up.min(1) > K * .75) | (up.max(1) < (.20 if kneel else who.get('bare', .50))) | (up.min(1) > K * (.84 if who['dress'] == 'tunic' or who.get('under') else .66))  # what no cloth covers

    # ---------- skin ----------
    skin = skin_of(who)
    wrist = np.minimum(*(np.linalg.norm(B.v - B.head[B.names.index('wrist.' + s)], axis=1) for s in 'LR'))
    E2 = (B.head[B.names.index('eye.L')][2] + B.head[B.names.index('eye.R')][2]) / 2
    m = core & bare & ~((z0[faces].min(1) >= E2 - .215 * who['tall'] / 1.7356) & (np.abs(B.v[faces, 1]).max(1) < .11))
    m &= ~((np.abs(B.v[faces, 1]).min(1) > .33) & (wrist[faces].max(1) < .22))
    # the skin of the head and the hands lies over the body's: its edge dips just under the body, and further in the body dips
    # under it, so that the two pass through each other once and no edge stands free
    palm = (np.abs(B.v[faces, 1]).min(1) > .30) & (wrist[faces].max(1) < .27) & core
    N, sunk, tucked = normals(P, tris(faces[core])), P.copy(), P.copy()
    for patch in (head_skin(B, who), palm):
        d = rings(faces[core], patch[core], len(P))
        tucked -= N * np.where(d == 0, .003, 0)[:, None]
        sunk -= N * np.select([d == 1, d == 2, d > 2], [.003, .005, .006], 0)[:, None]
    bv, bt, buv = refine(sunk, faces[m], B.uv[B.fuv[m]], 2)
    parts.append(dict(v=bv, t=bt, uv=buv, img=skin, name='body', kind=.5))
    hv, ht, huv = refine(tucked, faces[palm], B.uv[B.fuv[palm]], 1)
    parts.append(dict(v=hv, t=ht, uv=huv, img=skin, name='hands', kind=.5))
    (E, k), top = head_of(end, B, tucked, who)
    parts += top

    # ---------- what is carried ----------
    mid = (end.at('finger3-2.L') + end.at('finger3-2.R')) / 2
    if who.get('carry') == 'jar':
        parts.append(turned(JAR, mid + [.012, 0, -.07], (168, 100, 62)))
    elif who.get('carry') == 'bowl':
        parts.append(turned(BOWL, mid + [.012, 0, .004], (150, 88, 56)))
    elif who.get('carry') == 'mano':  # the hand stone
        a = np.linspace(-.165, .165, 24)
        c = np.linspace(0, 2 * np.pi, 20, endpoint=False)
        r = .030 * np.sqrt(np.clip(1 - (a / .17) ** 6, .02, 1))
        v = np.stack([mid[0] + np.outer(r, np.cos(c)), np.repeat(a[:, None], 20, 1), mid[2] - .012 + np.outer(r, np.sin(c)) * .8], 2).reshape(-1, 3)
        i = np.arange(20 * 23)
        e = i // 20 * 20 + (i + 1) % 20
        parts.append(dict(v=v, t=tris(np.stack([i, i + 20, e + 20, e], 1)), rgb=np.full((len(v), 3), (98, 95, 92), float), name='carried'))
    used = np.concatenate([p['v'] if 'v' in p else p['surf'][0] for p in parts])
    drop = P[np.unique(faces[core]), 2].min()
    for p in parts:  # stand on the ground
        for key in ('surf', 'sheet'):
            if key in p:
                p[key] = (p[key][0] - [0, 0, drop], *p[key][1:])
        if 'v' in p:
            p['v'] = p['v'] - [0, 0, drop]
    print(name, 'hands meet at', (mid - [0, 0, drop]).round(3), 'height', round(float(used[:, 2].max() - drop), 2), flush=True)
    return parts


DOWN = {'L': ((-.02, .10, -.28), (.07, .285, .87)), 'R': ((-.02, -.10, -.28), (.07, -.285, .87))}  # clear of the clothes
HOLD = {'L': ((.02, .085, -.27), (.255, .110, 1.08)), 'R': ((.02, -.085, -.27), (.255, -.110, 1.08))}
TALK = {'L': DOWN['L'], 'R': ((.05, -.10, -.25), (.30, -.16, 1.16))}
GRIND = {'L': ((.20, .05, -.19), (.60, .115, .80)), 'R': ((.20, -.05, -.19), (.60, -.115, .80))}
CUP = {'L': (0, 1, .5), 'R': (0, -1, .5)}
FLAT = {'L': (1, 0, .1), 'R': (1, 0, .1)}
INWARD = {'L': (0, -1, 0), 'R': (0, 1, 0)}
BASE = dict(hair=(30, 25, 24), grip={'L': .3, 'R': .3}, palm=FLAT, seed=1, tan=(.66, .51, .41), age=.3)
MEN, WOMEN = 'skin_young_asian_male.jpg', 'skin_young_asian_female.jpg'
def face(**k):
    """Small shapes of the face; 'both' ones are set on the left and the right."""
    out = {}
    for n, v in k.items():
        part, name = n.split('__')
        name = name.replace('_', '-')
        for s in ('l-', 'r-') if part in ('eyes', 'cheek', 'ears') else ('',):
            out[f'{part}/{s}{dict(eyes="eye", ears="ear").get(part, part)}-{name}'] = v
    return out


PEOPLE = {
    # a strong young man from the fields
    'farmer': dict(BASE, sex='male', age=.12, build=(.6, -.35), skin=MEN, tall=1.63, dress='hips', cloth=(222, 208, 176), trim=(150, 62, 44), band=(186, 150, 84), arms=HOLD, palm=CUP, grip={'L': .35, 'R': .35}, carry='jar', step=.05, seed=1, locks=dict(long=.052, curl=.18, trim=.034, nape=-.080),
        face=face(nose__hump_incr=.7, nose__scale_vert_incr=.3, head__rectangular=.4, chin__prominent_incr=.4, cheek__bones_incr=.5)),
    # a well-fed man of middle age, talking
    'speaker': dict(BASE, sex='male', age=.5, build=(.05, .55), skin='skin_middleage_asian_male.jpg', tall=1.60, dress='kilt', cloth=(196, 164, 104), trim=(70, 104, 92), band=(82, 118, 104), arms=TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, spools=True, seed=4, turn=.15, tan=(.74, .58, .47), locks=dict(long=.046, curl=.2, trim=.042, nape=-.072, recede=.006),
        face=face(nose__width3_incr=.5, nose__volume_incr=.4, head__square=.5, head__fat_incr=.5, neck__double_incr=.5, mouth__scale_horiz_incr=.4, cheek__volume_incr=.4)),
    # a thin old man
    'elder': dict(BASE, sex='male', age=.95, build=(-.45, -.45), skin='skin_old_asian_male.jpg', tall=1.56, dress='tunic', long=.98, tunic=(216, 200, 164), tstripe=(142, 62, 46), trim=(142, 62, 46), band=(150, 62, 44), arms=DOWN, hair=(134, 128, 122), spools=True, seed=5, tan=(.62, .55, .46), nod=.06, locks=dict(long=.040, curl=.3, trim=.050, nape=-.076, recede=.014, body=.0032),
        face=face(head__age_incr=.7, head__oval=.5, nose__hump_incr=.9, nose__point_down=.5, cheek__volume_decr=.7, cheek__bones_incr=.6, eyes__bag_incr=.4, ears__scale_incr=.5, mouth__angles_up=.35)),
    # a slim young woman
    'weaver': dict(BASE, sex='female', age=.08, build=(-.2, -.25), skin=WOMEN, tall=1.52, dress='skirt', cloth=(142, 60, 46), stripe=(196, 158, 92), trim=(214, 196, 156), trim2=(142, 60, 46), shawl=(222, 206, 168), sstripe=(70, 104, 92), arms=HOLD, palm=CUP, grip={'L': .3, 'R': .3}, carry='bowl', spools=True, seed=7, step=.02, tan=(.72, .57, .47), comb=dict(wave=.03),
        face=face(head__oval=.6, nose__curve_convex=.4, eyes__scale_incr=.3, chin__width_decr=.3)),
    # a heavier woman of middle age
    'mother': dict(BASE, sex='female', age=.55, build=(0, .65), skin='skin_middleage_asian_female.jpg', tall=1.48, dress='tunic', long=1.02, wide=.39, tunic=(224, 210, 178), tstripe=(82, 112, 104), trim=(82, 112, 104), arms=TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, hair=(44, 38, 36), seed=9, turn=-.12, comb=dict(wave=.05), knot=1.08,
        face=face(head__round=.6, head__fat_incr=.5, cheek__volume_incr=.5, nose__width3_incr=.5, neck__double_incr=.4, mouth__laugh_lines_in=.4)),
    # a sturdy woman at the grinding stone
    'grinder': dict(BASE, sex='female', age=.25, build=(.45, .15), skin=WOMEN, tall=1.49, dress='skirt', kneel=True, cloth=(86, 98, 92), stripe=(206, 188, 146), trim=(206, 188, 146), under=True, long=.55, tunic=(214, 176, 112), tstripe=(86, 98, 92), arms=GRIND, palm=INWARD, grip={'L': .75, 'R': .75}, carry='mano', seed=12, nod=.06, tan=(.62, .48, .38), comb=dict(wave=.04), knot=.95,
        face=face(head__square=.3, cheek__bones_incr=.6, nose__hump_incr=.4, chin__width_incr=.3)),
}
P0.PEOPLE = PEOPLE
P0.build, P0.pose = build, pose

if __name__ == '__main__':
    P0.main(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
