"""The people of the Teotihuacan model: bodies from MakeHuman (CC0), dress cut and draped in Blender. Uses the processor only.

    blender -b --factory-startup -t 6 --python people.py -- [name ... | pack]      # writes people.glb, people-colour.webp, people-form.webp

Men follow the small painted men of the water mountain wall in this house: a hip cloth with hanging ends or a short belted
kilt, a headband, bare feet. Women follow Hagerman 2018 (clay figurines): a long tunic, or a skirt with a shoulder cloth. The grinding woman's short tunic over a skirt is a guess.
Guesses: body heights, hair, every colour of cloth, and what they carry. Faces are nobody's portrait.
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
import people as P0  # noqa: E402  the shared cutting, draping and picture tools, written for Persepolis
from body import Body, face_image, turn  # noqa: E402
from drape import fall  # noqa: E402
from people import belt, curl, grab, normals, refine, shell, skirt, smooth_noise, step, thick, tris  # noqa: E402,F401

P0.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'teotihuacan')
WORK = P0.WORK
P0.LOW.update(body=3600, hip=700, top=2000, shawl=1500, skirt=1700, head=2600, hands=1300, carried=1500)
P0.FINE.update(body=1.0, head=2.3)
INNER = 13380  # points of the body itself; the rest are helpers


def make_body(who):
    sex, old = who['sex'], who['age']
    avg = f'{sex}-young-averagemuscle-averageweight'
    s = {f'macrodetails/asian-{sex}-young': 1 - old, f'macrodetails/asian-{sex}-old': old, f'macrodetails/universal-{avg}': 1, f'macrodetails/proportions/{avg}-idealproportions': .3, **who.get('face', {})}
    b = Body(s)
    b.v *= who['tall'] / b.v[np.unique(b.faces), 2].max()
    b.head = np.array([b.v[b.meta['joints'][k['head']]].mean(0) for k in b.meta['bones']])
    return b


def pose(b0, who, t):
    b, k = P0.copy(b0), b0.at('neck01')[2] / 1.46
    if who.get('kneel'):  # sitting back on the heels, leaning forward
        for s, q in (('L', 1), ('R', -1)):
            h = b.at('upperleg01.' + s)
            b.aim('upperleg01.' + s, 'lowerleg01.' + s, h * (1 - t) + (h + np.array([.40, q * .05, -.17]) * t) + np.array([0, 0, -.4]) * (1 - t))
            n = b.at('lowerleg01.' + s)
            b.aim('lowerleg01.' + s, 'foot.' + s, n + np.array([-.42 * t, 0, -.42 * (1 - t) - .03 * t]))
            b.rotate('foot.' + s, turn([0, 1, 0], .75 * t))
        for j, a in (('spine05', .10), ('spine03', .16), ('spine01', .16)):
            b.rotate(j, turn([0, 1, 0], a * t))
    else:
        for s, q in (('L', 1), ('R', -1)):
            a = b.at('foot.' + s)
            b.aim('upperleg01.' + s, 'foot.' + s, [a[0] * .5 + who.get('step', 0) * q, q * .085, a[2]])
            b.rotate('foot.' + s, turn([0, 0, 1], -.08 * q))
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
    """Skin of the head with hair raised out of the scalp, and the band or cloth round it."""
    f, fuv, v0 = b.faces, b.fuv, B.v
    k = who['tall'] / 1.7356
    E = (B.head[B.names.index('eye.L')] + B.head[B.names.index('eye.R')]) / 2
    keep = head_skin(B, who)
    hv, ht, huv = refine(P, f[keep], b.uv[fuv[keep]], 3)
    rv, _, _ = refine(v0, f[keep], b.uv[fuv[keep]], 3)
    q = (rv - E) / k
    x, y, z = q[:, 0], np.abs(q[:, 1]), q[:, 2]
    N = normals(hv, ht)
    line = .050 + .010 * np.cos(y * 40) - np.maximum(0, .035 - x) * 1.55
    back = step(-.045, -.062, x)
    hair = step(-.004, .006, z - np.where(x > -.045, np.maximum(line, -.005 + .02 * (x > -.03)), -.095)) * (1 - (1 - step(.0, .01, z - line)) * (1 - back))
    ear = np.exp(-(((x + .073) / .030) ** 2 + ((z + .014) / .038) ** 2) ** 3) * step(.056, .064, y)
    hair *= 1 - ear
    ang = np.arctan2(q[:, 1], x + .065)
    strand = .5 + .5 * np.sin(ang * 170 + 6 * smooth_noise(q, 7, 3)) * np.cos(z * 22 + 2 * smooth_noise(q, 14, 9))
    fine = smooth_noise(q * [1, 1, .25], 170, 5)
    knot = np.exp(-((z + .035) / .042) ** 2 - (y / .045) ** 2) * step(-.075, -.105, x) * who.get('knot', 0)
    under = step(.036, .044, z) * step(.066, .058, z) if who.get('band') else 0
    hv = hv + N * (hair * (1 - .7 * under) * (.007 + .040 * knot + .0034 * strand + .0007 * fine))[:, None]
    arch = .0175 + .0065 * np.sin(np.clip((y - .008) / .046, 0, 1) * np.pi) - .10 * np.maximum(0, y - .036)
    brow = np.exp(-((z - arch) / .0036) ** 2) * step(.006, .012, y) * step(.056, .046, y) * step(-.02, .0, x)
    dark = np.array(who['hair'], float) * (.60 + .8 * strand + .10 * fine)[:, None]
    parts = [dict(v=hv, t=ht, uv=huv, img=None, over=(np.maximum(hair, .75 * brow), dark), name='head')]
    if who.get('band'):  # a folded band round the hair, knotted behind
        a = np.linspace(0, 2 * np.pi, 160, endpoint=False)
        rows = []
        for h, o in ((-.013, -.004), (-.011, .004), (0, .0065), (.011, .004), (.013, -.004)):
            r = 1 + .010 * np.sin(a * 9 + h * 300)
            rows.append(np.stack([E[0] / k - .066 + np.cos(a) * (.1125 + o) * r, np.sin(a) * (.0905 + o) * r, E[2] / k + .052 + h + .010 * np.cos(a)], 1))
        i = np.arange(160 * 4)
        e = i // 160 * 160 + (i + 1) % 160
        v = np.concatenate(rows) * k
        rgb = np.tile(np.array(who['band'], float), (len(v), 1)) * (.9 + .1 * np.sin(np.tile(a, 5) * 60))[:, None]
        parts.append(dict(v=P0.follow_head(b, B, v), t=tris(np.stack([i, e, e + 160, i + 160], 1)), rgb=rgb, name='cap'))
    if who.get('spools'):  # ear ornaments, as the figurines wear them
        for s in (1, -1):
            pr, vf = [(.001, .006), (.007, .004), (.015, .007), (.0165, .003), (.015, 0), (.001, 0)], None
            v, vf = shell(pr, 40)
            v = np.stack([v[:, 0], s * v[:, 2], v[:, 1] * s], 1) + [-.070, s * .083, -.040]
            parts.append(dict(v=P0.follow_head(b, B, v * k + E), t=tris(vf), rgb=np.tile(np.array([92, 128, 104], float), (len(v), 1)), name='spool'))
    return parts, E, k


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
        parts.append(dict(kind='cloth', surf=thick(out, f, flat), sheet=thick(out, f, flat, 0), img=img, name=key, hem=hem or (lambda q: np.zeros(q.shape[:-1])), trim=np.array(trim, float)))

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
        cx = P[np.unique(faces[m])].mean(0)[0]
        if who['dress'] == 'hips':  # the two ends, hanging in front and behind
            for side, long, wide in ((1, .40, .085), (-1, .34, .10)):
                u, h = np.meshgrid(np.linspace(-1, 1, 29), np.linspace(0, 1, 40))
                fold = .010 * np.sin(u * 7 + 1.3 * np.sin(h * 5)) * (.3 + h)
                reach = (.128 if side > 0 else .150) + .022 * np.sin(np.minimum(h * 3, 1) * np.pi / 2)
                v = np.stack([cx + side * (reach + fold), u * wide * (1 + .12 * h), zb - .012 - h * long + .008 * np.cos(u * 3) * h], 2).reshape(-1, 3)
                i = np.arange(28) + np.arange(39)[:, None] * 29
                f = np.stack([i, i + 1, i + 30, i + 29], 2).reshape(-1, 4)
                f = f[:, ::-1] if side > 0 else f
                hem = h.ravel()
                rgb = np.where(((hem > .88) & (hem < .95))[:, None], np.array(who['trim'], float), img) * (.95 + .05 * np.sin(u.ravel() * 60)[:, None])
                both = np.concatenate([v, v - [side * .004, 0, 0]])
                parts.append(dict(v=both, t=np.concatenate([tris(f), tris(f[:, ::-1]) + len(v)]), rgb=np.concatenate([rgb, rgb]), name='end'))
        else:
            v, f, pin, flat = skirt(zb + .012, K * .40, (w[0] + .004, w[1] + .004), (.180, .205), 7, .013, seed=who['seed'])
            garment('skirt', cloth('kilt', [P, P], faces, v, f, pins=pin, frames=60, move=2, bend=.2, mass=.5, stiff=12, friction=4), f, flat, woven(who['cloth'], who.get('stripe')), lambda q, t=zb + .012 - K * .40: step(t - .035, t - .03, q[..., 1]), who['trim'])
        a = np.linspace(0, 2 * np.pi, 72, endpoint=False)  # the folded edge inside the belt, so that no gap shows round the waist
        v = np.concatenate([np.stack([.008 + np.cos(a) * (w[0] + .008) * q, np.sin(a) * (w[1] + .008) * q, np.full(72, zb + z)], 1) for q, z in ((1, .010), (.62, -.004))])
        i, e = np.arange(72), (np.arange(72) + 1) % 72
        parts.append(dict(v=v, t=tris(np.stack([i, e, e + 72, i + 72], 1)), rgb=np.full((144, 3), who['cloth'], float) * .8, name='belt'))
        v, t = belt(zb + .002, (w[0] + .009, w[1] + .009), .045)
        parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), who['trim'], float), name='belt'))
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
            hf = np.concatenate([faces[z0[faces].min(1) > K * .33], sheet])  # without the folded lower legs, which would trap the cloth
            low = P[used, 2].min()
        if who['dress'] == 'skirt':
            v, f, pin, flat = skirt(zb + .02, .10, (w[0] + .008, w[1] + .008), (.200, .225), 6, .016, seed=who['seed'])
            out = cloth('skirt', hit if kneel else [P, P], hf, v, f, pins=pin, frames=150 if kneel else 70, move=90 if kneel else 2, bend=.25, mass=.5, stiff=12, friction=6)
            t = zb + .02 - .10
            garment('skirt', out, f, flat, woven(who['cloth'], who.get('stripe')), lambda q: step(t - .06, t - .055, q[..., 1]) * step(t - .02, t - .025, q[..., 1]), who['trim'])
        long = who.get('long', .58)
        if who['dress'] == 'tunic' or who.get('under'):  # a tunic: two widths sewn at the sides
            wide = .33
            v, f, sew, flat = cloth_sheet(lambda y, s: abs(y) <= wide and abs(s) <= long, K + .062, (.070, .080, .018), lambda y, s: y > wide - .03 and s > .24)
            out = cloth('tunic', hit, hf, v, f, sew, frames=140, move=60, pull=7, bend=.15, mass=.5, stiff=10, friction=20)
            garment('top', out, f, flat, woven(who['tunic'], who.get('tstripe')), lambda q: step(long - .045, long - .04, np.abs(q[..., 1])), who['trim'])
        if who.get('shawl'):  # the shoulder cloth: a square worn with its points in front and behind
            v, f, sew, flat = cloth_sheet(lambda y, s: abs(y) / .50 + abs(s) / .60 <= 1.001, K + .078, (.082, .092, .022), d=.0198, turned_=(.50, .60))
            out = cloth('shawl', hit, hf, v, f, frames=190, move=60, bend=.03, mass=.6, stiff=11, friction=8)
            garment('shawl', out, f, flat, woven(who['shawl'], who.get('sstripe')), lambda q: step(.313, .319, np.maximum(np.abs(q[..., 0]), np.abs(q[..., 1]))), who['trim2'])
        up = z0[faces]
        bare = (np.abs(B.v[faces, 1]).min(1) > .17) & (up.min(1) > K * .75) | (up.max(1) < (.16 if kneel else .50)) | (up.min(1) > K * (.84 if who['dress'] == 'tunic' or who.get('under') else .66))  # what no cloth covers

    # ---------- skin ----------
    skin = np.clip(np.asarray(face_image(who['skin']).convert('RGB')).astype(float) * np.array(who['tan']), 0, 255)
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
    parts.append(dict(v=bv, t=bt, uv=buv, img=skin, name='body'))
    hv, ht, huv = refine(tucked, faces[palm], B.uv[B.fuv[palm]], 1)
    parts.append(dict(v=hv, t=ht, uv=huv, img=skin, name='hands'))
    top, E, k = head(end, B, tucked, who)
    top[0]['img'] = skin
    parts += top
    ev, ef, efu, euv, ref, _ = B.worn('eyes_high-poly')
    ball = ~((euv[efu][..., 0].mean(1) > .86) & (euv[efu][..., 1].mean(1) < .14))
    ef, efu = ef[ball], efu[ball]
    ev = end.follow(ev * who['tall'] / (B.raw[np.unique(faces), 1].max() - B.low) / .1, ref)
    parts.append(dict(v=ev, t=tris(ef), uv=np.concatenate([euv[efu][:, [0, 1, 2]], euv[efu][:, [0, 2, 3]]]), img=np.asarray(face_image('eyes_darkbrown.png').convert('RGB')).astype(float), name='eyes'))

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


DOWN = {'L': ((-.02, .07, -.28), (.09, .225, .86)), 'R': ((-.02, -.07, -.28), (.09, -.225, .86))}
HOLD = {'L': ((.02, .085, -.27), (.255, .110, 1.08)), 'R': ((.02, -.085, -.27), (.255, -.110, 1.08))}
TALK = {'L': DOWN['L'], 'R': ((.05, -.10, -.25), (.30, -.16, 1.16))}
GRIND = {'L': ((.13, .08, -.24), (.50, .115, .575)), 'R': ((.13, -.08, -.24), (.50, -.115, .575))}
CUP = {'L': (0, 1, .5), 'R': (0, -1, .5)}
FLAT = {'L': (1, 0, .1), 'R': (1, 0, .1)}
INWARD = {'L': (0, -1, 0), 'R': (0, 1, 0)}
BASE = dict(hair=(30, 25, 24), grip={'L': .3, 'R': .3}, palm=FLAT, seed=1, tan=(.66, .51, .41), age=.3)
MEN, WOMEN = 'skin_young_asian_male.jpg', 'skin_young_asian_female.jpg'
PEOPLE = {
    'farmer': dict(BASE, sex='male', skin=MEN, tall=1.62, dress='hips', cloth=(222, 208, 176), trim=(150, 62, 44), band=(186, 150, 84), arms=HOLD, palm=CUP, grip={'L': .35, 'R': .35}, carry='jar', step=.05, face={'nose/nose-hump-incr': .4}),
    'speaker': dict(BASE, sex='male', skin='skin_middleage_asian_male.jpg', tall=1.60, dress='kilt', cloth=(196, 164, 104), trim=(70, 104, 92), band=(82, 118, 104), arms=TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, age=.5, spools=True, seed=4, turn=.15, tan=(.74, .58, .47), face={'nose/nose-hump-incr': .6, 'head/head-square': .3}),
    'elder': dict(BASE, sex='male', skin='skin_old_asian_male.jpg', tall=1.58, dress='tunic', long=.98, tunic=(216, 200, 164), tstripe=(142, 62, 46), trim=(142, 62, 46), band=(150, 62, 44), arms=DOWN, age=.85, hair=(98, 92, 88), spools=True, seed=5, tan=(.62, .55, .46)),
    'weaver': dict(BASE, sex='female', skin=WOMEN, tall=1.50, dress='skirt', cloth=(142, 60, 46), stripe=(196, 158, 92), trim=(214, 196, 156), trim2=(142, 60, 46), shawl=(222, 206, 168), sstripe=(70, 104, 92), arms=HOLD, palm=CUP, grip={'L': .3, 'R': .3}, carry='bowl', knot=1, spools=True, seed=7, step=.02, tan=(.72, .57, .47), face={'head/head-round': .4}),
    'mother': dict(BASE, sex='female', skin='skin_middleage_asian_female.jpg', tall=1.48, dress='tunic', long=1.02, tunic=(224, 210, 178), tstripe=(82, 112, 104), trim=(82, 112, 104), arms=TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, age=.5, knot=1, seed=9, turn=-.12, face={'head/head-oval': .4}),
    'grinder': dict(BASE, sex='female', skin=WOMEN, tall=1.49, dress='skirt', kneel=True, cloth=(86, 98, 92), stripe=(206, 188, 146), trim=(206, 188, 146), under=True, long=.50, tunic=(214, 176, 112), tstripe=(86, 98, 92), arms=GRIND, palm=INWARD, grip={'L': .75, 'R': .75}, carry='mano', knot=1, seed=12, nod=.25, tan=(.66, .51, .41), face={'head/head-round': .3}),
}
P0.PEOPLE = PEOPLE
P0.build = build

if __name__ == '__main__':
    P0.main(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
