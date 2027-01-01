#!/usr/bin/env python3
"""The people of the Persepolis model: bodies from MakeHuman, dress cut and draped in Blender, hair and beards sculpted.

    python3.13 -m pip install bpy numpy pillow scipy        # Blender as a Python module
    python3.13 tools/places/persepolis/people.py [name ...]  # writes people.glb, people-colour.webp, people-form.webp

Dress, hair, beards, headgear and what is carried follow the carvings of the Apadana stairs, as Schmidt describes them
(Persepolis I, pp. 83-90 and 111), and the glazed guards of Susa. The robe is one wide cloth with a slit for the head and a
belt, as Herzfeld explained it. Faces are nobody's portrait.
"""
import os
import sys
import time

import bpy
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from body import Body, face_image, frame, turn  # noqa: E402
from drape import fall, thing, wipe  # noqa: E402
import dress as D  # noqa: E402
import hair as H  # noqa: E402
from sculpt import write  # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'persepolis')
WORK = os.environ.get('PEOPLE_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people')
PX, SHARP = 1024, (86, 80)  # SHARP: how finely the pictures are stored, colours and folds
STEM = 'people'  # how the written files begin; another company of figures gives its own
AVG = 'male-young-averagemuscle-averageweight'


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def smooth_noise(p, f, seed=0):
    """Soft noise at points p, about f waves to the metre."""
    rng = np.random.default_rng(seed)
    d = rng.normal(0, 1, (24, 3))
    d *= f * 2 * np.pi * rng.uniform(.6, 1.4, (24, 1)) / np.linalg.norm(d, axis=1, keepdims=True)
    return np.sin(p @ d.T + rng.uniform(0, 7, 24)).sum(1) / 24 ** .5


# ---------- the body ----------
def make_body(who):
    s = {'macrodetails/caucasian-male-young': 1 - who['age'], 'macrodetails/caucasian-male-old': who['age'], f'macrodetails/universal-{AVG}': 1,
         f'macrodetails/proportions/{AVG}-idealproportions': .6, **who.get('face', {})}
    if 'build' in who:  # his own build: (muscle, weight)
        s = {**frame('male', who['age'], who.get('kin'), *who['build']), **who.get('face', {})}
    b = Body(s)
    b.v *= who.get('tall', 1.70) / b.v[np.unique(b.faces), 2].max()
    b.head = np.array([b.v[b.meta['joints'][k['head']]].mean(0) for k in b.meta['bones']])
    return b


def copy(b):
    c = Body.__new__(Body)
    c.__dict__.update(b.__dict__)
    c.R = b.R.copy()
    return c


def curl(b, s, k, thumb=.5):
    """Close the fingers of one hand by k (0 open .. 1 round a spear)."""
    f = b.at('finger3-1.' + s) - b.at('wrist.' + s)
    w = b.at('finger2-1.' + s) - b.at('finger5-1.' + s)
    n = np.cross(f, w)
    n *= np.sign(n @ (b.at('finger1-2.' + s) - b.at('wrist.' + s))) or 1
    ax = np.cross(f, n)
    for i in range(2, 6):
        for j, a in ((1, 1.15), (2, 1.45), (3, .9)):
            b.rotate(f'finger{i}-{j}.{s}', turn(ax, a * k * (1 + .06 * (i - 3))))
    b.rotate(f'finger1-2.{s}', turn(ax, .55 * thumb))
    b.rotate(f'finger1-3.{s}', turn(ax, .5 * thumb))


def pose(b0, who, t):
    b = copy(b0)
    k = b.at('neck01')[2] / 1.46
    for s, q in (('L', 1), ('R', -1)):
        a = b.at('foot.' + s)
        fwd = who.get('step', 0) * q
        b.aim('upperleg01.' + s, 'foot.' + s, [a[0] * .5 + fwd, q * .088, a[2]])
        b.rotate('foot.' + s, turn([0, 0, 1], -.08 * q))
        up, hand = who['arms'][s]
        sh, k1 = b.at('upperarm01.' + s), min(1, t * 1.35)
        e0, e1 = np.array([.02, q * .30, 0]), np.array(up, float)
        b.aim('upperarm01.' + s, 'lowerarm01.' + s, sh + e0 * (1 - k1) + e1 * k1 + np.array([0, q * .12 * np.sin(k1 * np.pi), 0]))
        el = b.at('lowerarm01.' + s)
        goal = np.array(hand, float) * [1, 1, k] - el if len(hand) == 3 else None
        h0 = np.array([.02, q * .25, 0])
        b.aim('lowerarm01.' + s, 'wrist.' + s, el + h0 * (1 - t) + goal * t + np.array([.10, q * .05, 0]) * np.sin(t * np.pi))
        if t > 0:  # the wrist: index side towards `palm`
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


# ---------- garments ----------
def poncho(top, W, D, HB, LEN, belt, zb, waist, d=.02, neck=(.080, .092, .022), drop=.09, tight=1.0):
    """A cloth with a hole for the head. W: half its width at the sleeves, D: depth of the sleeves, HB: half its width below
    them, LEN: length from the shoulder. It is sewn below the sleeves and gathered into a belt at height zb."""
    ys, ss = np.arange(-round(W / d), round(W / d) + 1) * d, np.arange(-round(LEN / d), round(LEN / d) + 1) * d
    idx, v, flat = {}, [], []
    for j, s in enumerate(ss):
        for i, y in enumerate(ys):
            if (abs(y) > HB + 1e-6 and abs(s) > D) or (y / neck[0]) ** 2 + ((s - neck[2]) / neck[1]) ** 2 < 1:
                continue
            a, r = abs(s), .13
            m = min(a / r, 1) * np.pi / 2
            x = np.sign(s) * (r * np.sin(m) + .03 * (a > r)) * 1.25 + .012
            z = top - (r - r * np.cos(m)) * .6 - max(0, a - r) - drop * max(0, abs(y) - .12) / .6
            idx[i, j] = len(v)
            v.append((x, y, z))
            flat.append((y, s))
    f = [(idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]) for i, j in idx if all(k in idx for k in ((i + 1, j), (i, j + 1), (i + 1, j + 1)))]
    n, sew, ring = len(ss), [], []
    for (i, j), k in idx.items():
        m = (i, n - 1 - j)
        if j < n // 2 and m in idx and abs(ys[i]) > .2:
            side = (i - 1, j) not in idx or (i + 1, j) not in idx
            if (side and abs(ys[i]) < W - 1e-6) or ((i, j - 1) not in idx and abs(ys[i]) > HB - 1e-6):
                sew.append((k, idx[m]))
        row = abs(j - n // 2) - round(belt / d)
        if abs(row) <= 1 and abs(ys[i]) <= HB + 1e-6:
            a = ys[i] / HB * np.pi / 2
            ring.append((np.cos(a) * (waist[0] + .012 if j > n // 2 else -waist[0]) + .008, np.sin(a) * waist[1], zb - row * .012))
            sew.append((k, len(v) + len(ring) - 1))
    return np.array(v + ring), np.array(f), sew, np.arange(len(v), len(v) + len(ring)), np.array(flat), len(v)


def skirt(z1, z0, waist, foot, folds, deep, front=None, d=.016, seed=1):
    """A gathered skirt from the belt to the hem, laid in pleats: `folds` round the body, and a bundle in front."""
    n, m = int(round(2 * np.pi * .24 * 1.9 / d)), int(round((z1 - z0) / .02))
    rng = np.random.default_rng(seed)
    a = np.linspace(-np.pi, np.pi, n, endpoint=False)
    ph = folds * a + .5 * np.sin(2 * a + 1) + .35 * np.sin(3 * a + rng.uniform(0, 6))
    wave = np.sin(ph) + .22 * np.sin(2 * ph + .7)
    amp = np.ones(n)
    if front:
        k = np.exp(-(a / front[0]) ** 4)
        wave, amp = wave * (1 - k) + np.sin(a * front[1]) * k, 1 - k * (1 - front[2])
    v, flat = [], []
    for j in range(m + 1):
        t = j / m
        rx, ry = waist[0] + (foot[0] - waist[0]) * t ** .8, waist[1] + (foot[1] - waist[1]) * t ** .8
        r = deep * (.16 + .84 * t ** .6) * wave * amp
        v.append(np.stack([np.cos(a) * (rx + r) + .008, np.sin(a) * (ry + r), np.full(n, z1 - (z1 - z0) * t)], 1))
        flat.append(np.stack([a * .42, np.full(n, (z1 - z0) * t)], 1))
    i = np.arange(n * m)
    e = i // n * n + (i + 1) % n
    f = np.stack([i, i + n, e + n, e], 1)
    return np.concatenate(v), f, np.arange(n * 2), np.concatenate(flat)


def thick(v, f, flat, by=.004):
    """Cloth with a back and an edge, one finer step of roundness. by=0: the single sheet, for the light figure."""
    wipe()
    o = thing('c', v, f)
    uv = o.data.uv_layers.new(name='flat')
    li = np.empty(len(o.data.loops), int)
    o.data.loops.foreach_get('vertex_index', li)
    q = flat[li].copy()
    c = q.reshape(-1, 4, 2)
    round_ = np.ptp(c[..., 0], axis=1) > 1.3  # the faces that close the skirt at the back
    c[round_, :, 0] += np.where(c[round_, :, 0] < 0, 2 * np.pi * .42, 0)
    uv.data.foreach_set('uv', q.ravel())
    s = o.modifiers.new('s', 'SUBSURF')
    s.levels = 1
    if by:
        k = o.modifiers.new('k', 'SOLIDIFY')
        k.thickness, k.offset = by, 0
    return grab(o)


def grab(o):
    dg = bpy.context.evaluated_depsgraph_get()
    m = o.evaluated_get(dg).to_mesh()
    m.calc_loop_triangles()
    v, t, li = np.empty(len(m.vertices) * 3), np.empty(len(m.loop_triangles) * 3, int), np.empty(len(m.loop_triangles) * 3, int)
    m.vertices.foreach_get('co', v)
    m.loop_triangles.foreach_get('vertices', t)
    m.loop_triangles.foreach_get('loops', li)
    uv = None
    if m.uv_layers:
        uv = np.empty(len(m.loops) * 2)
        m.uv_layers[0].data.foreach_get('uv', uv)
        uv = uv.reshape(-1, 2)[li].reshape(-1, 3, 2)
    return v.reshape(-1, 3), t.reshape(-1, 3), uv


# ---------- cloth patterns, drawn flat ----------
def pattern(kind, ground, a, b):
    """A tile of 24 x 24 cm: rosettes, castles in squares, as on the robes of the glazed guards; or plain weave."""
    n = 512
    im = Image.new('RGB', (n, n), tuple(ground))
    d = ImageDraw.Draw(im)
    if kind == 'rosette':
        for cx, cy in ((128, 128), (384, 384), (384, 128), (128, 384)):
            d.ellipse([cx - 58, cy - 58, cx + 58, cy + 58], outline=tuple(a), width=9)
            for q in range(8):
                w = q * np.pi / 4
                x, y = cx + np.cos(w) * 28, cy + np.sin(w) * 28
                d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=tuple(b if q % 2 else a))
            d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=tuple(b))
    elif kind == 'castle':
        for cx, cy in ((128, 128), (384, 384), (384, 128), (128, 384)):
            d.rectangle([cx - 56, cy - 56, cx + 56, cy + 56], fill=tuple(a), outline=tuple(b), width=7)
            for k in (-1, 0, 1):
                x = cx + k * 29
                d.rectangle([x - 10, cy - 26, x + 10, cy + 36], fill=tuple(b))
                d.polygon([(x - 13, cy - 24), (x, cy - 42), (x + 13, cy - 24)], fill=tuple(b))
    elif kind == 'stripe':
        for x in range(0, n, 64):
            d.rectangle([x, 0, x + 13, n], fill=tuple(a))
            d.rectangle([x + 30, 0, x + 34, n], fill=tuple(b))
    c = np.asarray(im).astype(float)
    y, x = np.mgrid[0:n, 0:n]
    weave = np.sin(2 * np.pi * x * 80 / n) * np.sin(2 * np.pi * y * 80 / n)
    rng = np.random.default_rng(4)
    s = np.repeat(rng.normal(0, 1, (n, 1)), n, 1) + np.repeat(rng.normal(0, 1, (1, n)), n, 0)
    return np.clip(c * (1 + .05 * weave + .018 * s)[..., None], 0, 255)


# ---------- head: skin, hair, beard, cap ----------
def refine(v, f, uv, times):
    """Catmull-Clark; uv given per corner."""
    wipe()
    use, f = np.unique(f, return_inverse=True)  # only the points these faces need
    v, f = v[use], f.reshape(-1, 4)
    o = thing('h', v, f)
    l = o.data.uv_layers.new(name='uv')
    l.data.foreach_set('uv', np.asarray(uv, float).ravel())
    s = o.modifiers.new('s', 'SUBSURF')
    s.levels = times
    return grab(o)


def normals(v, t):
    n = np.zeros_like(v)
    c = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    for i in range(3):
        np.add.at(n, t[:, i], c)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)


def snails(u, v, s):
    """Rows of tight curls."""
    q = v / s
    r = np.floor(q)
    x, y = u / s + .5 * np.mod(r, 2), q - r - .5
    x = x - np.floor(x) - .5
    d = np.hypot(x, y)
    a = np.arctan2(y, x)
    return np.clip(1 - (d / .54) ** 4, 0, 1) * (.66 + .34 * np.cos(d * 21 - a))


def head_parts(b, P, who):
    """The skin of the head and hands, with hair and beard raised out of the scalp and jaw."""
    f, fuv = b.faces, b.fuv
    v0 = b.v  # first pose, upright: where hair grows is decided there
    z = v0[:, 2]
    k = who.get('tall', 1.70) / 1.7356
    E = (b.head[b.names.index('eye.L')] + b.head[b.names.index('eye.R')]) / 2
    keep = (z[f].min(1) > E[2] - .26 * k) & (np.abs(v0[f, 1]).max(1) < .17)
    inside = (f < 13380).all(1)
    hv, ht, huv = refine(P, f[keep & inside], b.uv[fuv[keep & inside]], 3)
    rv, _, _ = refine(v0, f[keep & inside], b.uv[fuv[keep & inside]], 3)
    q = (rv - E) / k  # from between the eyes: x forward, z up
    x, y, zz = q[:, 0], np.abs(q[:, 1]), q[:, 2]
    N = normals(hv, ht)
    line = .048 + .012 * np.cos(y * 40) - np.maximum(0, .035 - x) * 1.55  # hairline: forehead, temples, over the ear
    back = step(-.045, -.062, x)  # behind the ear it falls to the nape
    hair = step(-.004, .006, zz - np.where(x > -.045, np.maximum(line, -.005 + .02 * (x > -.03)), -.095)) * (1 - (1 - step(.0, .01, zz - line)) * (1 - back))
    ear = np.exp(-(((x + .073) / .030) ** 2 + ((zz + .014) / .038) ** 2) ** 3) * step(.056, .064, y)
    hair *= 1 - ear
    chin, mouth = zz + .072, np.exp(-((zz + .0645) / .0092) ** 4 - (y / .0255) ** 4) * step(-.005, .005, x)
    cheek = -.030 - .034 * step(-.055, .012, x)  # from the ear down to the corner of the mouth
    beard = step(.004, -.007, zz - cheek) * step(-.155, -.125, zz) * step(-.078, -.066, x)
    lip = np.exp(-(((zz + .0512) / .0058) ** 2 + (np.maximum(0, y - .021) / .008) ** 2)) * step(.008, .018, x)  # moustache
    beard = np.maximum(beard * (1 - np.clip(mouth * 1.8, 0, 1)), lip * .95 * (1 - np.clip(mouth * 1.3, 0, 1))) * (1 - ear)
    ang = np.arctan2(q[:, 1], x + .065)
    long = who.get('beard', .06)
    bun = np.exp(-(((zz + .062) / .05) ** 2)) * step(-.06, -.10, x)
    under = {'fluted': step(.030, .036, zz), 'pointed': step(.030, .040, zz), 'dome': step(.030, .040, zz) * step(-.13, -.05, x)}.get(who['hat'], 0)
    s1 = snails(ang * .105, zz, .0185) if who.get('curls', True) else .5 + .5 * np.sin(ang * 95 + 9 * smooth_noise(q, 9, 3))
    fine = smooth_noise(q * [1, 1, .25], 170, 5)
    up = hair * (1 - .8 * under) * (.010 + .034 * bun * who.get('bun', 1) + .0072 * s1 + .0007 * fine)
    s2 = snails(ang * .115, zz, .0135) if who.get('curls', True) else .5 + .5 * np.sin(ang * 110 + zz * 60)
    low = step(-.080, -.112, zz) * step(-.055, .0, x)
    up2 = beard * (.0052 + .004 * s2 + .0006 * fine) * (1 - .45 * lip)
    hv = hv + N * (np.maximum(up, up2))[:, None]
    # the beard hangs from the chin: pull the jaw's underside down and forward, squared at the end
    d = beard * low * long * (1 - .5 * step(.045, .075, y))
    hv = hv + np.stack([d * .20, 0 * d, -d], 1)
    wave = beard * low * np.sin(zz * 480 + 0 * y) * .0016
    hv = hv + N * wave[:, None]
    arch = .0175 + .0075 * np.sin(np.clip((y - .008) / .046, 0, 1) * np.pi) - .10 * np.maximum(0, y - .036)
    brow = np.exp(-((zz - arch) / (.0046 - .045 * np.maximum(0, y - .02) * .6)) ** 2) * step(.006, .012, y) * step(.056, .046, y) * step(-.02, .0, x)
    tuft = .5 + .5 * np.sin((y * .9 + zz * .6) * 1900 + 2 * fine)
    hv = hv + N * (brow * (.0011 + .0007 * tuft))[:, None]
    hairy = np.maximum(np.maximum(hair, beard), brow * (.80 + .2 * tuft))
    dark = np.array(who['hair'], float)
    col = dark * (.62 + .75 * np.where(hair > beard, s1, s2) + .10 * fine)[:, None]
    return (hv, ht, huv, hairy, col), (E, k)


def groomed(b, P, who):
    """Head of a man of the court: hair and beard in real curls, laid as on the carvings. Snail curls stand over the brow and in
    a bunch at the nape; the beard is curled down from the ears. who['groom']: `tip` length of the beard below the chin, `wavy`
    whether its end falls in waves (dignitaries) or is curled to the tip (guards), `size` of a curl, `bare` hair without beard.
    Returns as head_parts(), and the smooth shape under the curls."""
    g = dict(dict(tip=.03, wavy=False, size=.0070, bunch=1., top=.010, bare=False, thin=0.), **who['groom'])
    rng = np.random.default_rng(who['seed'])
    f, fuv, v0, k = b.faces, b.fuv, b.v, who['tall'] / 1.7356
    E = (b.head[b.names.index('eye.L')] + b.head[b.names.index('eye.R')]) / 2
    keep = (v0[f, 2].min(1) > E[2] - .30 * k) & (np.abs(v0[f, 1]).max(1) < .17) & (f < 13380).all(1)
    hv, ht, huv = refine(P, f[keep], b.uv[fuv[keep]], 3)
    rv, _, _ = refine(v0, f[keep], b.uv[fuv[keep]], 3)
    turned = b.world()[0][b.names.index('head')]
    q = (rv - E) / k
    x, y, zz = q[:, 0], np.abs(q[:, 1]), q[:, 2]
    N = normals(hv, ht)
    fine, soft = smooth_noise(q, 170, 5), smooth_noise(q, 28, who['seed'])
    # where hair grows
    line = .056 - .010 * step(.030, .055, y) - np.maximum(0, .024 - x) * 1.45 + g['thin'] * np.exp(-((y - .032) / .014) ** 2)
    line = np.maximum(line, -.004 + .02 * (x > -.03))
    back = step(-.052, -.070, x)
    hair = step(-.004, .004, zz - (line * (1 - back) - .098 * back) + .0010 * fine)
    ear = np.exp(-(((x + .073) / .026) ** 2 + ((zz + .016) / .035) ** 2) ** 3) * step(.058, .066, y)
    hair = hair * (1 - ear)
    cheek = -.034 - .030 * step(-.058, .010, x) + .0016 * soft  # from the ear down to the corner of the mouth
    lips = np.exp(-(((zz + .0635) / .0100) ** 4 + (y / .0250) ** 4)) * step(-.005, .005, x)
    beard = step(.005, -.006, zz - cheek) * step(-.150, -.125, zz + .10 * np.maximum(0, .0 - x)) * step(-.082, -.070, x) * (1 - lips) * (1 - ear)
    lip = np.exp(-(((zz + .0515 + .12 * np.maximum(0, y - .012)) / .0052) ** 4 + (np.maximum(0, y - .020) / .010) ** 4)) * step(.004, .014, x) * (1 - .8 * lips) * step(-.42, -.18, (N @ turned)[:, 2])  # not under the nose
    if g['bare']:
        beard, lip = 0 * beard, 0 * lip
    crown = hair * step(.045, .075, zz)  # what a cap covers, or lies in long strands under a fillet
    # the smooth shape: hair stands off the head, bunched at the nape; the beard hangs from the jaw
    nape = np.exp(-(np.abs(zz + .052) / .046) ** 3.) * back * g['bunch']
    out = N * (hair * (g['top'] * (1 - .55 * crown)) + beard * (.0045 + .3 * g['size']))[:, None]
    away = np.stack([x + .045, .85 * q[:, 1], 0 * x - .012], 1)
    away /= np.linalg.norm(away, axis=1, keepdims=True)
    out = out + (away * (hair * nape * .036)[:, None]) @ turned.T
    low = step(-.076, -.112, zz) * step(-.050, .004, x)
    hang = beard * low * g['tip'] * (1 - .55 * step(.030, .070, y) ** 1.5)
    out = out + np.stack([hang * .16, 0 * hang, -hang], 1)
    ev = hv + out * k
    en = normals(ev, ht)
    # the locks
    H_, dark = [], np.array(who['hair'], float) * 1.75  # black hair is painted lighter than it is, or its curls would not show
    grey = who.get('grey', 0.)
    down = np.array([0, 0, -1.])

    def curls(mask, size, gap=1.32):
        at = np.flatnonzero(mask)
        s = size * (1 + .16 * smooth_noise(q[at], 14, 7))
        i = at[H.spread(ev[at], s * gap * k, rng)]
        z = size * (1 + .16 * smooth_noise(q[i], 14, 7)) * rng.uniform(.88, 1.14, len(i)) * k
        H_.append(H.snails(ev[i], en[i], np.tile(down, (len(i), 1)), z, rng))
    under = who['hat'] != 'fillet'
    low_ = hair > .75
    curls(low_ & (zz < (.056 if not under else .050) + .012 * (x > .0)) & ((x > -.05) | (zz > -.09)), g['size'])
    if not under:  # combed from the crown down to the fillet
        i = np.flatnonzero(low_ & (zz > .050))
        i = i[H.spread(ev[i], .0052 * k, rng)]
        top = P_at(b, E + np.array([-.105, 0, .14]) * k)
        H_.append(H.strands(ev[i], lambda p: p - top, ev, en, .038 * k, .0030 * k, rng, wave=.0011, waves=1.4))
    if not g['bare']:
        tip = beard * low > .55
        b_ = beard > .6
        fringe = g['wavy'] & (ev[:, 2] < ev[b_, 2].min() + .55 * g['tip'] * k)
        curls(b_ & ~fringe, g['size'] * .80, 1.28)
        if g['wavy']:
            i = np.flatnonzero(b_ & (ev[:, 2] < ev[b_, 2].min() + .72 * g['tip'] * k) & tip)
            i = i[H.spread(ev[i], .0050 * k, rng)]
            H_.append(H.strands(ev[i], lambda p: np.tile(down + np.array([.05, 0, 0]), (len(p), 1)), ev, en, .034 * k, .0032 * k, rng, wave=.0024, waves=1.8, lift=.0022))
        i = np.flatnonzero((lip > .5) & (y > .0015))
        i = i[H.spread(ev[i], .0024 * k, rng)]
        side = np.sign(q[i, 1])[:, None]
        H_.append(H.strands(ev[i], lambda p: (side * np.array([[0, 1., 0]]) + np.array([[-.1, 0, -.52]])) @ turned.T, ev, en, .017 * k, .0014 * k, rng, wave=.0004, lift=.0016))
    # eyebrows: short hairs that lie outward
    arch = .0150 + .0070 * np.sin(np.clip((y - .008) / .046, 0, 1) * np.pi) - .10 * np.maximum(0, y - .036)
    heavy = who.get('brow', 1.)
    brow = np.exp(-((zz - arch) / (.0036 * heavy)) ** 2) * step(.007, .013, y) * step(.054, .046, y) * step(-.02, .0, x)
    i = np.flatnonzero(brow > .55)
    i = i[H.spread(ev[i], .0017 * k, rng)]
    side = np.sign(q[i, 1])[:, None]
    H_.append(H.strands(ev[i], lambda p: (side * np.array([[0, 1., 0]]) + np.array([[-.25, 0, .22]])) @ turned.T, ev, en, .0085 * k, .00055 * k, rng, lift=.0006, steps=7))
    # skin and locks together
    root = np.maximum(np.maximum(hair, beard * .96), np.maximum(lip * .75, brow * .45))
    V, T, S, n = [ev], [ht], [], len(ev)
    for v, t, s in H_:
        V.append(v)
        T.append(t + n)
        S.append(s)
        n += len(v)
    S = np.concatenate(S)
    V = np.concatenate(V)
    tone = np.tile(dark, (len(S), 1)) * S[:, None]
    if grey:  # grey comes first at the temples and in the beard
        w = np.clip(grey + .30 * smooth_noise(V[len(ev):], 30, 9), 0, 1)[:, None]
        tone = tone * (1 - w) + np.array((150, 144, 136.)) * np.clip(S, .35, 1.4)[:, None] * w
    col = np.concatenate([np.tile(dark * .36, (len(ev), 1)) * (1 - .5 * grey) + 84 * .5 * grey, tone])
    uv = np.concatenate([huv, np.zeros((sum(len(t) for _, t, _ in H_), 3, 2)) + .5])
    return (V, np.concatenate(T), uv, np.concatenate([root, np.ones(len(S))]), col), (E, k), (ev, ht, huv)


def P_at(b, p):
    """A point of the first pose, moved with the head."""
    return follow_head(b, None, np.asarray(p, float)[None])[0]


def follow_head(b, B, p):
    """Points given for the first pose of the head, taken along with its movement."""
    R, t = b.world()
    i = b.names.index('head')
    return p @ R[i].T + t[i]


def shell(profile, n=96, wave=None, lean=0):
    """A turned shape: (radius, height) pairs."""
    pr = np.array(profile, float)
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    v = [np.stack([np.cos(a) * r * (1 + (wave(a) if wave else 0)) + lean * h, np.sin(a) * r * (1 + (wave(a) if wave else 0)), np.full(n, h)], 1) for r, h in pr]
    m = len(pr)
    i = np.arange(n * (m - 1))
    e = i // n * n + (i + 1) % n
    f = np.stack([i, e, e + n, i + n], 1)
    return np.concatenate(v), f


def tris(f):
    f = np.asarray(f)
    return f if f.shape[1] == 3 else np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])


def cap(kind, E, k):
    """Headgear, placed on the first pose of the head. Returns points, triangles, colours."""
    c = np.array([E[0] - .064 * k, 0, E[2]])
    if kind == 'fluted':
        v, f = shell([(.001, .138), (.095, .142), (.105, .144), (.1080, .138), (.1045, .12), (.1000, .085), (.0980, .058), (.0975, .034), (.092, .032), (.088, .05)][::-1], 240, lambda a: .022 * (np.abs(np.sin(a * 14)) ** .6 - .6))
        v = v * [1.12, .95, 1.0]
        col = np.full((len(v), 3), (214, 200, 168), float)
    elif kind == 'pointed':  # the tall stiff cap of the pointed-hat Scythians, with three ribs
        v, f = shell([(.001, .372), (.012, .362), (.034, .29), (.060, .215), (.086, .145), (.1025, .085), (.1065, .046), (.1065, .022), (.098, .020), (.092, .04)][::-1], 240, lambda a: .003 * np.abs(np.cos(a * 3)) ** 40)
        v = v * [1.14, .96, 1.0]
        v[:, 0] -= .32 * np.maximum(0, v[:, 2] - .08) ** 1.5
        col = np.full((len(v), 3), (196, 168, 120), float)
        col[np.abs(v[:, 2] - .040) < .010] = (150, 58, 44)
    elif kind == 'fillet':  # twisted cord round the hair, as worn by the guards
        a = np.linspace(0, 2 * np.pi, 200, endpoint=False)
        m = 14
        g = np.linspace(0, 2 * np.pi, m, endpoint=False)
        A, Gm = np.meshgrid(a, g, indexing='ij')
        r = .0088 * (1 + .22 * np.cos(2 * Gm + A * 26))
        v = np.stack([np.cos(A) * (.1165 + r * np.cos(Gm)), np.sin(A) * (.0965 + r * np.cos(Gm)), .052 + r * np.sin(Gm) + .010 * np.cos(A)], 2).reshape(-1, 3)
        i = np.arange(200 * m)
        up = i // m * m + (i + 1) % m
        f = np.stack([i, (i + m) % (200 * m), (up + m) % (200 * m), up], 1)
        col = np.where((np.cos(2 * Gm + A * 26) > 0).reshape(-1, 1), (196, 160, 70), (120, 82, 46)).astype(float)
    else:  # felt cap, rounded, with neck flap and a knob falling to the back
        n, m = 200, 170
        a, h = np.linspace(-np.pi, np.pi, n, endpoint=False), np.linspace(0, 1, m)
        A, H = np.meshgrid(a, h, indexing='xy')
        flap = step(1.35, 1.9, np.abs(A))
        zlow = .040 - .125 * flap + .008 * np.cos(A * 2)
        top = .148
        zv = zlow + (top - zlow) * H
        dome = np.sqrt(np.clip(1 - (np.maximum(0, zv - .04) / .1085) ** 2.3, 0, 1))
        rx, ry = .1215 * dome, .0985 * dome + .004 * flap
        p = np.stack([np.cos(A) * rx - .035 * np.maximum(0, zv - .07) ** 1 * 2, np.sin(A) * ry, zv], 2)
        fold = .0035 * np.sin(H * 23 + 2 * np.sin(A * 2)) * flap + .0022 * np.sin(A * 5 + H * 9)
        p[..., 0] += np.cos(A) * fold
        p[..., 1] += np.sin(A) * fold
        v = p.reshape(-1, 3)
        i = np.arange(n * (m - 1))
        e = i // n * n + (i + 1) % n
        f = np.stack([i, e, e + n, i + n], 1)
        col = np.full((len(v), 3), (206, 190, 158), float)
        band = np.abs(v[:, 2] - .049) < .0075
        col[band] = (150, 58, 44)
    return v * k + c, tris(f), col


def headgear(kind, E, k, hair):
    """The felt caps of the men with groomed hair, fitted over it. `hair`: its smooth shape, in the first pose of the head.
    'round': the domed cap of the Median dignitaries, with a ribbon behind. 'hood': the soft cap of the delegations, with flaps
    over the ears and three knobs on top. Others as in cap()."""
    if kind not in ('round', 'hood'):
        v, t, c = cap(kind, E, k)
        if kind == 'fluted':  # deeper flutes, darker in the grooves
            p = v - [E[0] - .064 * k, 0, 0]
            groove = 1 - np.abs(np.sin(np.arctan2(p[:, 1] / .95, p[:, 0] / 1.12) * 14)) ** .6
            on = (step(E[2] + .036 * k, E[2] + .046 * k, v[:, 2]) * step(E[2] + .143 * k, E[2] + .136 * k, v[:, 2]) * groove)[:, None]
            v, c = v - p * [1, 1, 0] * .035 * on, c * (.90 - .34 * on)
        return v, t, c
    hood = kind == 'hood'
    q = (hair - np.array([E[0], 0, E[2]])) / k
    n, m = 200, 90
    a, h = np.linspace(-np.pi, np.pi, n), np.linspace(0, 1, m)  # columns from the nape round to the nape, rows from the top down
    A, G = np.meshgrid(a, h, indexing='xy')
    c = np.array([-.078, 0, 0])
    if hood:
        low = .050 - (.176 * step(1.12, 1.62, np.abs(A)) - .020 * step(2.2, 3.0, np.abs(A)))
    else:
        low = .044 - .034 * step(1.2, 2.4, np.abs(A)) + .004 * np.cos(A)
    top = .152 if hood else .176
    zt = top - .080 * (1 - np.sqrt(np.clip(1 - np.minimum(1, G / .42) ** 2, 0, 1))) - np.maximum(0, G - .30) / .70 * (top - .070 - low) * step(.30, .5, G)
    zt = np.maximum(zt, low)
    r = np.minimum(1, G / .42) ** .8
    v = np.stack([c[0] + np.cos(A) * .112 * r, np.sin(A) * .092 * r, zt], 2)
    free = int(m * .30)
    p = D.around(v.reshape(-1, 3), (m, n), free, q, c[:2], gap=.0115 if hood else .0090).reshape(m, n, 3)
    # felt: soft creases, a turned-up edge
    wob = .0035 * np.sin(A * 5 + G * 7) * step(.1, .5, G) + .0024 * np.sin(G * 31 + 2.4 * np.sin(A * 2)) * step(.45, .7, G) * step(1.0, 1.6, np.abs(A)) if hood else .0010 * np.sin(A * 4 + 6 * G)
    edge = .0026 * step(.93, .96, G) * hood
    p[..., 0] += np.cos(A) * (wob + edge)
    p[..., 1] += np.sin(A) * (wob + edge)
    v = p.reshape(-1, 3)
    i = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel()
    outer = np.stack([i, i + n, i + n + 1, i + 1], 1)
    inner = v - np.stack([np.cos(A) * .004, np.sin(A) * .004, 0 * A + .003], 2).reshape(-1, 3)
    rim = (m - 1) * n + np.arange(n - 1)
    f = np.concatenate([outer, outer[:, ::-1] + n * m, np.stack([rim, rim + n * m, rim + n * m + 1, rim + 1], 1)])
    base = (206, 186, 146) if hood else (176, 140, 92)
    fz = 1 + .025 * smooth_noise(v, 40, 3) + .03 * smooth_noise(v, 150, 4)
    col = np.array(base, float) * np.r_[fz, .7 * fz][:, None]
    V, T, C = [np.concatenate([v, inner])], [tris(f)], [col]

    def add(v, t, c):
        T.append(np.asarray(t) + sum(len(x) for x in V))
        V.append(v)
        C.append(np.tile(np.array(c, float), (len(v), 1)))
    if hood:
        for x, y, z in ((.004, -.014, .138), (-.030, .016, .150), (-.068, -.006, .155)):
            kv, kf = shell([(.0005, -.014), (.017, -.012), (.0165, .000), (.0175, .007), (.012, .014), (.0005, .016)], 10)
            add(kv + [x, y, z], tris(kf), np.array(base) * .92)
    else:  # the ribbon, knotted behind and hanging
        s = np.linspace(0, 1, 24)
        back = v[np.argmin(np.abs(v[:, 2] - .030) + 10 * np.abs(v[:, 1]) + 9 * np.maximum(0, v[:, 0] + .1))]
        for y0, lean, long in ((-.006, -.10, .150), (.008, .13, .118)):
            mid = np.stack([back[0] - .008 - .024 * np.sin(np.pi * np.minimum(1, s * 1.5)) + 0 * s, y0 + lean * s * long + .004 * np.sin(s * 7), back[2] + .010 - s * long], 1)
            w = np.stack([.3 * np.sin(s * 5), np.ones(24), 0 * s], 1) * .0085
            g = np.concatenate([mid - w, mid + w, mid + w + [-.0016, 0, 0], mid - w + [-.0016, 0, 0]])
            j = np.arange(23)
            add(g, np.concatenate([tris(np.stack([j + 24 * e, j + 1 + 24 * e, j + 1 + 24 * ((e + 1) % 4), j + 24 * ((e + 1) % 4)], 1)) for e in range(4)]), (150, 54, 44))
        band = np.abs(G.ravel() - .90) < .055
        C[0][:n * m][band] = (150, 54, 44)
    return np.concatenate(V) * k + [E[0], 0, E[2]], np.concatenate(T), np.concatenate(C)


def ring(c, r, thin, u, w, n=48, twist=0):
    """A ring of gold wire round c, in the plane of u and w; r: one radius, or two."""
    a, b = np.linspace(0, 2 * np.pi, n, endpoint=False), np.linspace(0, 2 * np.pi, 10, endpoint=False)
    u, w, r = np.asarray(u, float), np.asarray(w, float), np.broadcast_to(r, 2)
    x = np.cross(u, w)
    A, B = np.meshgrid(a, b, indexing='ij')
    t = thin * (1 + .22 * np.cos(twist * A + 2 * B) * (twist > 0))
    v = np.asarray(c) + ((r[0] + t * np.cos(B)) * np.cos(A))[..., None] * u + ((r[1] + t * np.cos(B)) * np.sin(A))[..., None] * w + (t * np.sin(B))[..., None] * x
    i = np.arange(n * 10)
    up = i // 10 * 10 + (i + 1) % 10
    return v.reshape(-1, 3), tris(np.stack([i, (i + 10) % (n * 10), (up + 10) % (n * 10), up], 1))


def rod(a, b, ra, rb, n=20):
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    u = np.cross(d, [0, 1, 0] if abs(d[1]) < .8 else [1, 0, 0])
    u /= np.linalg.norm(u)
    w = np.cross(d, u)
    q = np.linspace(0, 2 * np.pi, n, endpoint=False)
    ring = lambda c, r: c + (np.cos(q)[:, None] * u + np.sin(q)[:, None] * w) * r
    v = np.concatenate([ring(a, ra * .01), ring(a, ra), ring(b, rb), ring(b, rb * .01)])
    i = np.arange(3 * n)
    e = i // n * n + (i + 1) % n
    return v, tris(np.stack([i, e, e + n, i + n], 1))


def bowl(c, r=.105, h=.062):
    pr = [(.001, 0), (r * .5, .002), (r * .86, h * .45), (r, h), (r * .965, h), (r * .82, h * .5), (r * .45, .012), (.001, .010)]
    v, f = shell(pr, 120, lambda a: .018 * np.cos(a * 24))
    return v + c, tris(f)


def belt(z, w, high, n=140, knot=False):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    pr = [(-.5, 0), (-.46, .006), (.46, .006), (.5, 0)]
    v = np.concatenate([np.stack([np.cos(a) * (w[0] + o) + .008 + .006 * (np.cos(a) > 0) * np.cos(a), np.sin(a) * (w[1] + o), z + h * high + .004 * np.sin(a * 2)], 1) for h, o in pr])
    i = np.arange(n * 3)
    e = i // n * n + (i + 1) % n
    return v, tris(np.stack([i, e, e + n, i + n], 1))


def skin_of(who):
    return np.clip(np.asarray(face_image(who['skin']).convert('RGB')).astype(float) * np.array(who.get('tan', (.86, .78, .70))), 0, 255)


def head_of(end, B, P, who, skin=None):
    """Skin, hair, beard and eyes. Returns where the eyes are and the parts."""
    tall = who.get('tall', 1.70)
    who, under = dict(who, tall=tall), {}
    if 'groom' in who:
        (hv, ht, huv, hairy, col), (E, k), under['under'] = groomed(end, P, who)
    else:
        (hv, ht, huv, hairy, col), (E, k) = head_parts(end, P, who)
    parts = [dict(v=hv, t=ht, uv=huv, img=skin_of(who) if skin is None else skin, over=(hairy, col), name='head', kind=.5, **under)]
    ev, ef, efu, euv, ref, _ = B.worn('eyes_high-poly')
    ball = ~((euv[efu][..., 0].mean(1) > .86) & (euv[efu][..., 1].mean(1) < .14))  # not the clear shell in front of the iris
    ef, efu = ef[ball], efu[ball]
    ev = end.follow(ev * (tall / (B.raw[np.unique(B.faces), 1].max() - B.low) / .1), ref)
    parts.append(dict(v=ev, t=tris(ef), uv=np.concatenate([euv[efu][:, [0, 1, 2]], euv[efu][:, [0, 2, 3]]]), img=np.asarray(face_image('eyes_darkbrown.png').convert('RGB')).astype(float), name='eyes', kind=1.))
    return (E, k), parts


# ---------- one person ----------
def build(name, who):
    """All parts of a person in full detail: list of dicts with v, t and either rgb per point, or uv and an image."""
    B = make_body(who)
    K = B.at('neck01')[2]  # height of the neck, for sizes that follow the person
    steps = [pose(B, who, i / 8) for i in range(9)]
    pts = [s.posed() for s in steps]
    end, P = steps[-1], pts[-1]
    body = B.faces
    parts = []
    zb = K * .69
    w = who['waist']
    dress, (ground, ca, cb) = who['dress'], who['cloth']
    img = pattern(who.get('weave', 'plain'), ground, ca, cb)
    trim = np.array(who['trim'], float)

    def cloth(key, *a, **kw):
        f = os.path.join(WORK, f'{name}-{key}.npy')
        if os.path.exists(f) and not os.environ.get('PEOPLE_FRESH'):
            return np.load(f)
        os.makedirs(WORK, exist_ok=True)
        r = fall(*a, log=f'{name} {key}', **kw)
        np.save(f, r)
        return r

    if 'groom' in who:
        parts += dressed(name, who, B, pts, cloth, img, trim, K, zb)
    elif dress == 'robe':
        v, f, sew, pin, flat, n = poncho(K + .065, .72, .56, .37, .78, .655, zb, w)
        out = cloth('top', pts, body, v, f, sew, pins=pin, frames=130, move=60, pull=8, bend=.04, mass=.5, stiff=10, friction=8)[:n]
        parts.append(dict(kind='cloth', surf=thick(out, f, flat), sheet=thick(out, f, flat, 0), img=img, name='top', hem=lambda q: np.maximum(step(.675, .69, np.abs(q[..., 0])), 0), trim=trim))
        v, f, pin, flat = skirt(zb + .015, .062, (w[0] + .006, w[1] + .006), who['foot'], 13, .034, (.42, 25, .55), seed=who['seed'])
        out = cloth('skirt', [P, P], body, v, f, pins=pin, frames=70, move=2, bend=.05, mass=.5, stiff=12, friction=4)
        top = zb + .015 - .062
        parts.append(dict(kind='cloth', surf=thick(out, f, flat), sheet=thick(out, f, flat, 0), img=img, name='skirt', hem=lambda q: step(top - .055, top - .05, q[..., 1]), trim=trim))
        bv, bt = belt(zb + .002, (w[0] + .016, w[1] + .016), .062)
        parts.append(dict(v=bv, t=bt, rgb=np.full((len(bv), 3), trim)))
    else:
        v, f, sew, pin, flat, n = poncho(K + .06, .655, .165, .30, .66, .555, zb + .005, w, neck=(.074, .082, .018))
        out = cloth('top', pts, body, v, f, sew, pins=pin, frames=130, move=60, pull=8, bend=.08, mass=.5, stiff=10, friction=8)[:n]
        parts.append(dict(kind='cloth', surf=thick(out, f, flat), sheet=thick(out, f, flat, 0), img=img, name='top', hem=lambda q: step(.62, .63, np.abs(q[..., 0])), trim=trim))
        z0 = K * .345
        v, f, pin, flat = skirt(zb + .015, z0, (w[0] + .004, w[1] + .004), (.185, .215), 9, .022, None, seed=who['seed'])
        out = cloth('skirt', [P, P], body, v, f, pins=pin, frames=60, move=2, bend=.08, mass=.5, stiff=12, friction=4)
        top = zb + .015 - z0
        parts.append(dict(kind='cloth', surf=thick(out, f, flat), sheet=thick(out, f, flat, 0), img=img, name='skirt', hem=lambda q: step(top - .035, top - .03, q[..., 1]), trim=trim))
        bv, bt = belt(zb + .002, (w[0] + .013, w[1] + .013), .034)
        parts.append(dict(v=bv, t=bt, rgb=np.full((len(bv), 3), (92, 58, 36), float)))
        # trousers: the legs themselves, wider, creased at knee and ankle
        z = B.v[:, 2]
        m = (z[body].max(1) < K * .44) & (z[body].min(1) > .055) & (body < 13380).all(1)
        lv, lt, luv = refine(P, body[m], B.uv[B.fuv[m]], 2)
        N = normals(lv, lt)
        crease = np.sin(lv[:, 2] * 150 + 3.2 * smooth_noise(lv, 5, 2) + 5 * lv[:, 0]) * (.35 + .65 * np.exp(-((lv[:, 2] - .47) / .10) ** 2) + np.exp(-((lv[:, 2] - .13) / .08) ** 2))
        lv = lv + N * (.017 - .009 * step(.16, .07, lv[:, 2]) + .0034 * crease + .003 * smooth_noise(lv, 9, 6))[:, None]
        q = np.array(who['legs'], float) * (1 + .05 * smooth_noise(lv, 60, 3))[:, None]
        parts.append(dict(v=lv, t=lt, rgb=q, laid=luv, name='legs'))
    # shoes: the foot, wrapped in leather
    z = B.v[:, 2]
    m = (z[body].max(1) < .125) & (body < 13380).all(1)
    sv, st, _ = refine(P, body[m], B.uv[B.fuv[m]], 1)
    for s in (1, -1) if 'groom' not in who else ():  # no toes: each foot is wrapped by its own hull
        h = sv[np.sign(sv[:, 1]) == s]
        if len(h):
            hv, hf = hull(h)
            c = hv.mean(0)
            hv = c + (hv - c) * [1.05, 1.10, 1.05]
            hv[:, 2] = np.maximum(hv[:, 2], .001)
            col = np.array(who['shoe'], float) * (1 - .5 * step(.018, .010, hv[:, 2]))[:, None]
            parts.append(dict(v=hv, t=hf, rgb=col))
    skin = skin_of(who)
    # hands
    z = B.v
    wrist = np.minimum(np.linalg.norm(z - B.head[B.names.index('wrist.L')], axis=1), np.linalg.norm(z - B.head[B.names.index('wrist.R')], axis=1))
    m = (np.abs(z[body, 1]).min(1) > .30) & (wrist[body].max(1) < .27) & (body < 13380).all(1)
    hv, ht, huv = refine(P, body[m], B.uv[B.fuv[m]], 1)
    parts.append(dict(v=hv, t=ht, uv=huv, img=skin, name='hands', kind=.5))
    (E, k), heads = head_of(end, B, P, who, skin)
    parts += heads
    if 'groom' in who:
        R, at = (q[B.names.index('head')] for q in end.world())
        cv, ct, cc = headgear(who['hat'], E, k, (heads[0]['under'][0] - at) @ R)
        if who.get('gold'):
            gold = (214, 168, 74)
            for q in (1, -1):  # ear rings
                v, t = ring(follow_head(end, B, (np.array([[-.070, q * .0785, -.046]]) * k + E * [1, 0, 1]))[0], .0085, .0014, R @ [1, 0, 0], R @ [0, 0, 1], 28)
                parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), gold, float)))
            v, t = ring(end.at('neck01') + [.012, 0, -.006], (.094, .092), .0052, [.93, 0, -.36], [0, 1, 0], 90, 34)
            parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), gold, float), name='torque'))
    else:
        cv, ct, cc = cap(who['hat'], E, k)
    parts.append(dict(v=follow_head(end, B, cv), t=ct, rgb=cc, name='hood' if who['hat'] == 'hood' else 'cap'))
    # what is carried
    grip = lambda s: (end.at('finger3-2.' + s) + end.at('finger3-3.' + s) + end.at('wrist.' + s) * .6 + end.at('finger2-2.' + s) * .8 + end.at('finger1-3.' + s) * .6) / 4.0
    if who.get('carry') == 'spear':
        g = (grip('L') + grip('R')) / 2
        x, y = g[0], g[1]
        for a, b, ra, rb, c in (((x, y, .05), (x, y, 1.98), .0125, .0115, (112, 74, 44)), ((x, y, .02), (x, y, .06), .021, .021, (206, 160, 72)), ((x, y, 1.96), (x, y, 2.02), .017, .014, (196, 158, 84)), ((x, y, 2.01), (x, y, 2.06), .012, .030, (186, 188, 186)), ((x, y, 2.06), (x, y, 2.24), .030, .001, (200, 202, 200))):
            v, t = rod(a, b, ra, rb)
            if c[2] > 180:
                v[:, 0] = x + (v[:, 0] - x) * .3
            parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), c, float)))
    elif who.get('carry') == 'bowl':
        g = (end.at('finger3-2.L') + end.at('finger3-2.R')) / 2
        v, t = bowl(g + [.015, 0, .012])
        parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), (206, 172, 92), float)))
    elif who.get('carry') == 'cloth':
        g = (end.at('finger3-1.L') + end.at('finger3-1.R')) / 2
        n, m = 90, 60
        a, h = np.meshgrid(np.linspace(-np.pi, np.pi, n, endpoint=False), np.linspace(-np.pi / 2, np.pi / 2, m))
        sg = lambda q, e: np.sign(q) * np.abs(q) ** e
        lay = .05 + .042 * sg(np.sin(h), .5)
        fold = .0035 * np.abs(np.sin(lay * 210)) + .003 * np.sin(np.cos(a) * 5 + np.sin(a) * 9)
        v = np.stack([sg(np.cos(h), .28) * sg(np.cos(a), .35) * (.115 - fold), sg(np.cos(h), .28) * sg(np.sin(a), .35) * (.185 - fold), lay], 2).reshape(-1, 3) + g + [.0, 0, .0]
        i = np.arange(n * (m - 1))
        e = i // n * n + (i + 1) % n
        rgb = np.where((np.abs(np.abs(v[:, 1] - g[1]) - .12) < .012)[:, None], (214, 178, 92), (146, 44, 40)).astype(float)
        parts.append(dict(v=v, t=tris(np.stack([i, e, e + n, i + n], 1)), rgb=rgb))
    elif who.get('carry') == 'vase':
        g = (grip('L') + grip('R')) / 2 + [.02, 0, -.02]
        pr = [(.001, 0), (.045, .004), (.082, .06), (.092, .11), (.070, .17), (.040, .20), (.036, .24), (.062, .275), (.056, .276), (.001, .25)]
        q = [(.085, .13), (.135, .19), (.12, .26), (.06, .262)]
        v, f = shell(pr, 120, lambda a: .006 * np.cos(a * 20))
        for v, t in [(v + g, tris(f)), *(rod(g + [k * a, 0, b], g + [k * c, 0, d], .010, .010) for k in (-1, 1) for (a, b), (c, d) in zip(q, q[1:]))]:
            parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), (214, 168, 74), float)))
    elif who.get('carry') == 'staff':
        g = grip('R')
        v, t = rod((g[0], g[1], .01), (g[0], g[1], 1.36), .012, .013)
        parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), (120, 80, 48), float)))
    if dress != 'robe' and who.get('sword', True):  # the short sword at the right hip
        for a, b, ra, rb, c in (((.05, -w[1] - .045, zb - .02), (.10, -w[1] - .06, zb - .33), .026, .020, (150, 104, 58)), ((.045, -w[1] - .043, zb + .01), (.03, -w[1] - .040, zb + .10), .012, .013, (208, 166, 78)), ((.025, -w[1] - .038, zb + .10), (.022, -w[1] - .038, zb + .125), .024, .020, (208, 166, 78)), ((.10, -w[1] - .06, zb - .33), (.105, -w[1] - .062, zb - .37), .027, .018, (208, 166, 78))):
            v, t = rod(a, b, ra, rb)
            v[:, 1] = v[:, 1].mean() + (v[:, 1] - v[:, 1].mean()) * .55
            parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), c, float)))
    return parts


def dressed(name, who, B, pts, cloth, img, trim, K, zb):
    """The dress of the court, each garment cut in one piece: the Persian robe with its wide open sleeves, gathered by a cloth
    belt; or the Median coat with long narrow sleeves, over trousers, with an overcoat hung on the shoulders of dignitaries."""
    P, body, parts = pts[-1], B.faces, []
    near = P[np.unique(body)]
    near = near[(np.abs(near[:, 2] - zb) < .02) & (np.abs(near[:, 1]) < .20)]
    mid, w = (near[:, 0].max() + near[:, 0].min()) / 2, (np.ptp(near[:, 0]) / 2 + .008, min(near[:, 1].max(), .185) + .008)
    robe = who['dress'] == 'robe'
    if robe:
        cut = dict(half=.50, sleeve=.78, deep=.46, blouse=.050, folds=19, full=2.1, hem=(.205, .225), neck=(.078, .070, .016), d=.0165)
        z0 = .056
    else:
        cut = dict(half=.265, sleeve=.35, deep=.135, blouse=.030, folds=11, full=1.1, hem=(.165, .205), neck=(.074, .066, .014), d=.0145)
        z0 = K * who.get('length', .37)
    v, f, sew, pin, flat, n = D.tunic(K + .050, zb, z0, w, **{**cut, 'mid': mid, 'seed': who['seed'], **who.get('cut', {})})
    out = cloth('robe' if robe else 'coat', pts, body, v, f, sew, pins=pin, frames=150, move=55, wait=30, pull=8, bend=.025, mass=.5, stiff=11, friction=8, selfgap=.003, gap=.006 if robe else .015)[:n]
    c = out[f].mean(1) - out.mean(0)
    if (np.cross(out[f[:, 1]] - out[f[:, 0]], out[f[:, 3]] - out[f[:, 0]])[:, :2] * c[:, :2]).sum() < 0:
        f = f[:, ::-1]
    if not robe:  # cut out at the armhole, where the narrow sleeve is set in
        q = np.abs(flat[f].mean(1))
        f = f[(q[:, 0] < .170 + .05 * step(.06, cut['deep'], q[:, 1])) | (q[:, 1] > cut['deep'] + .010)]
    end, arm = np.abs(flat[:, 1]).max(), np.abs(flat[:, 0]).max()
    wide = .042 if robe else .022

    def hem(q):
        x, y = np.abs(q[..., 0]), np.abs(q[..., 1])
        k = step(end - wide, end - wide + .004, y)
        if robe:
            k = np.maximum(k, step(arm - wide, arm - wide + .004, x))
        if robe:  # the open edge of the sleeve as well
            k = np.maximum(k, step(cut['deep'] - .026, cut['deep'] - .022, y) * step(cut['deep'] + .010, cut['deep'] + .006, y) * step(cut['half'] - .004, cut['half'], x))
        elif who.get('front'):  # a border down the front of the coat
            k = np.maximum(k, step(.017, .014, x) * (q[..., 1] > 0))
        return np.maximum(k, step(1.20, 1.16, np.hypot(q[..., 0] / cut['neck'][0], (q[..., 1] - cut['neck'][2]) / cut['neck'][1])) * (0 if robe else 1))
    parts.append(dict(kind='cloth', surf=thick(out, f, flat, .003), sheet=thick(out, f, flat, 0), img=img, name='tunic', hem=hem, trim=trim, cut=lambda q: 3. * (q[..., 1].mean(1) < 0)))
    bv, bt, bs = D.girdle(out, zb, .050 if robe else .026, proud=.005)
    parts.append(dict(v=bv, t=bt, rgb=np.array(who.get('belt', trim), float) * bs[:, None], name='girdle'))
    front = bv[np.argmax(bv[:, 0] - 5 * np.abs(bv[:, 1]))]
    if who.get('dagger'):  # tucked behind the belt in front
        a = np.array([front[0] - .004, .050, zb + .018])
        d = np.array([-.03, .62, .78])
        for p, q, ra, rb, col in ((-.06, .05, .014, .013, (176, 120, 66)), (.05, .13, .0095, .0095, (216, 172, 84)), (.128, .150, .010, .019, (216, 172, 84)), (.046, .056, .021, .021, (216, 172, 84))):
            v, t = rod(a + d * p, a + d * q, ra, rb)
            v[:, 0] = a[0] + (v[:, 0] - a[0]) * .5
            parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), col, float)))
    z = B.v[:, 2]
    worn, faces = [P, out], [body, f + len(P)]
    if not robe:  # narrow sleeves: the arms themselves, wider, creased at the elbow and pushed up at the wrist
        y = np.abs(B.v[:, 1])
        shoulder, wrist = .150, np.abs(B.head[B.names.index('wrist.L'), 1])
        m = ((y[body].min(1) > .10) | ((y[body].min(1) > .045) & (z[body].min(1) > K * .82))) & (z[body].max(1) < K * 1.03) & (y[body].max(1) < wrist + .035) & (z[body].min(1) > K * .74) & (body < 13380).all(1)  # and a shirt under the coat
        av, at_, auv = refine(P, body[m], B.uv[B.fuv[m]], 3)
        a0, _, _ = refine(B.v, body[m], B.uv[B.fuv[m]], 3)
        N, l = normals(av, at_), np.abs(a0[:, 1])
        on = l[at_].max(1) < wrist - .004
        at_, auv = at_[on], auv[on]
        u, elbow = (l - shoulder) / (wrist - shoulder), np.abs(B.head[B.names.index('lowerarm01.L'), 1])
        soft = smooth_noise(av, 9, 5)
        fold = np.sin(l * 150 + 2.4 * soft + 26 * (a0[:, 2] - a0[:, 2].mean()))
        at = .30 + np.exp(-((l - elbow) / .045) ** 2) + .9 * step(.80, .95, u)
        av = av + N * (.0050 + .0075 * step(-.05, .06, u) - .0055 * step(.55, .95, u) + .0022 * fold * at + .0022 * soft)[:, None]
        cuff = step(.925, .935, u)
        av = av + N * (.0012 * cuff)[:, None]
        parts.append(dict(v=av, t=at_, uv=auv * 6, img=img, over=(cuff, np.tile(trim, (len(av), 1))), laid=auv, name='sleeves'))
        faces.append(at_ + sum(len(q) for q in worn))
        worn.append(av)
    if not robe:  # trousers: the legs themselves, wider, lying in soft folds at knee and ankle
        m = (z[body].max(1) < K * .46) & (z[body].min(1) > .050) & (body < 13380).all(1)
        lv, lt, luv = refine(P, body[m], B.uv[B.fuv[m]], 3)
        N, h = normals(lv, lt), lv[:, 2]
        s = np.sign(lv[:, 1])
        turn_ = np.arctan2(lv[:, 1] - s * .095, lv[:, 0] - np.where(s > 0, lv[s > 0, 0].mean(), lv[s < 0, 0].mean()))
        soft = smooth_noise(lv, 6, 2)
        folds = np.sin(h * 62 + 1.7 * np.sin(turn_ + s) + 2.2 * soft)
        folds = np.sign(folds) * np.abs(folds) ** 1.5
        at = .22 + np.exp(-((h - .47) / .07) ** 2) + 1.25 * np.exp(-((h - .135) / .055) ** 2)
        long_ = np.sin(turn_ * 5 + 2 * soft) * .0016 * step(.12, .3, h)
        lv = lv + N * (.0135 - .005 * step(.13, .075, h) + (.0009 + .0016 * (at > .5)) * folds * at + long_ + .0025 * soft)[:, None]
        q = np.array(who['legs'], float) * (1 + .025 * smooth_noise(lv, 22, 3) + .04 * folds * at)[:, None]
        if who.get('legband'):  # woven pattern on the trousers, as in the glazed bricks and later mosaics
            ga, gb = np.modf(h * 13 + 40)[0] - .5, np.modf(turn_ * 1.27 + 9)[0] - .5
            q = np.where((np.abs(np.abs(ga) + np.abs(gb) - .34) < .06)[:, None], np.array(who['legband'], float), q)
        parts.append(dict(v=lv, t=lt, rgb=q, laid=luv, name='legs'))
    m = (z[body].max(1) < .125) & (body < 13380).all(1)
    sv, _, _ = refine(P, body[m], B.uv[B.fuv[m]], 1)
    for s in (1, -1):
        hv, hf = hull(sv[np.sign(sv[:, 1]) == s])
        wipe()
        o = thing('shoe', hv.mean(0) + (hv - hv.mean(0)) * [1.05, 1.10, 1.05], hf)
        g = o.modifiers.new('g', 'REMESH')
        g.mode, g.voxel_size = 'VOXEL', .0016
        y = o.modifiers.new('y', 'SMOOTH')
        y.factor, y.iterations = .5, 14
        dv, dt, _ = grab(o)
        dv, col = D.shoe(dv, 3 if robe or who['hat'] == 'hood' else 0, who['shoe'], who.get('strap', (96, 58, 34)), s)
        parts.append(dict(v=dv, t=dt, rgb=col, name='shoe'))
    if who.get('overcoat'):
        c = np.array([mid - .012, 0.])
        v, f2, flat2, grid, free = D.cape(np.array([c[0], 0]), K + .062, 1.17 * K / 1.46)
        under = np.concatenate(worn)
        for i in range(free * grid[1]):  # the part that rests on the shoulders
            on = under[np.hypot(under[:, 0] - v[i, 0], under[:, 1] - v[i, 1]) < .022]
            if len(on):
                v[i, 2] = min(v[i, 2] + .03, on[:, 2].max() + .010)
        v = D.around(v, grid, 14, np.concatenate([P[np.unique(body)], *worn[1:]]), c, .010)
        out2 = cloth('overcoat', [under] * 2, np.concatenate([tris(q) for q in faces]), v, f2, pins=np.arange(free * grid[1]), frames=60, move=2, bend=.09, mass=.45, stiff=11, friction=9)
        far, side = flat2[:, 1].max(), np.abs(flat2[:, 0]).max()
        edge = lambda q: np.maximum(step(far - .032, far - .028, q[..., 1]), np.maximum(step(side - .032, side - .028, np.abs(q[..., 0])), step(.022, .018, q[..., 1])))
        c1, c2, c3 = who['overcoat']
        parts.append(dict(kind='cloth', surf=thick(out2, f2, flat2, .005), sheet=thick(out2, f2, flat2, 0), img=pattern('plain', c1, c2, c3), name='overcoat', hem=edge, trim=np.array(c2, float)))
    return parts


def hull(p):
    import bmesh
    m = bpy.data.meshes.new('h')
    bm = bmesh.new()
    for q in p[:: max(1, len(p) // 1500)]:
        bm.verts.new(q)
    r = bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[g for g in r['geom_interior'] if isinstance(g, bmesh.types.BMVert)], context='VERTS')
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(m)
    v, t = np.empty(len(m.vertices) * 3), np.empty(len(m.polygons) * 3, int)
    m.vertices.foreach_get('co', v)
    m.polygons.foreach_get('vertices', t)
    return v.reshape(-1, 3), t.reshape(-1, 3)


# ---------- from the full figure to a light one with its picture ----------
LOW = {'overcoat': 1500, 'sleeves': 1100, 'shoe': 420, 'torque': 300, 'tunic': 4400, 'girdle': 420, 'top': 2300, 'skirt': 1700, 'legs': 1000, 'head': 2600, 'hands': 1300, 'cap': 500, 'hood': 1300, 'eyes': 120}
FINE = {'head': 2.3, 'eyes': 2.0, 'hands': 1.35, 'cap': 1.4, 'hood': 1.1}  # more picture where people look


def material(name, part, emit=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = .8

    def picture(img, uv):
        h, w = img.shape[:2]
        i = bpy.data.images.new(name, w, h)
        i.pixels.foreach_set(np.concatenate([img[::-1] / 255, np.ones((h, w, 1))], 2).astype(np.float32).ravel())
        n = nt.nodes.new('ShaderNodeTexImage')
        n.image = i
        u = nt.nodes.new('ShaderNodeUVMap')
        u.uv_map = uv
        nt.links.new(u.outputs[0], n.inputs[0])
        return n.outputs[0]

    def points_colour(layer):
        n = nt.nodes.new('ShaderNodeVertexColor')
        n.layer_name = layer
        return n
    if part.get('img') is not None:
        c = picture(part['img'], 'src')
        if part.get('rgbmix'):
            v = points_colour('over')
            x = nt.nodes.new('ShaderNodeMix')
            x.data_type = 'RGBA'
            nt.links.new(v.outputs[1], x.inputs[0])
            nt.links.new(c, x.inputs[6])
            nt.links.new(v.outputs[0], x.inputs[7])
            c = x.outputs[2]
    else:
        c = points_colour('over').outputs[0]
    nt.links.new(c, b.inputs['Base Color'])
    if isinstance(part.get('kind'), float):  # skin .5, eyes 1: baked as light of its own, so that the viewer can tell them from cloth
        g = nt.nodes.new('ShaderNodeMath')
        g.operation = 'MULTIPLY_ADD'
        g.inputs[1].default_value, g.inputs[2].default_value = -part['kind'], part['kind']
        nt.links.new(points_colour('over').outputs[1], g.inputs[0]) if part.get('rgbmix') else setattr(g.inputs[0], 'default_value', 0)
        nt.links.new(g.outputs[0], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = 1
    return m


def full(i, p):
    if 'surf' in p:
        v, t, uv = p['surf']
        q = uv
        rgb, a = np.tile(p['trim'], (len(v), 1)), np.zeros(len(v))
        a[t.ravel()] = p['hem'](q).ravel()
        uv = q / .24
        p = dict(p, v=v, t=t, uv=uv, over=(a, rgb))
    o = thing(f'full{i}', p['v'], p['t'])
    if p.get('uv') is not None:
        l = o.data.uv_layers.new(name='src')
        l.data.foreach_set('uv', np.asarray(p['uv'], float).ravel())
    p['rgbmix'] = p.get('over') is not None
    a, rgb = p['over'] if p['rgbmix'] else (np.ones(len(p['v'])), p.get('rgb', np.zeros((len(p['v']), 3))))
    l = o.data.color_attributes.new('over', 'FLOAT_COLOR', 'POINT')
    l.data.foreach_set('color', np.concatenate([(np.clip(rgb, 0, 255) / 255) ** 2.2, np.clip(a, 0, 1)[:, None]], 1).ravel())
    o.data.shade_smooth()
    o.data.materials.append(material(f'm{i}', p))
    return o, p


def light(name, parts):
    """Low shape with its own unwrapped picture; colour, directions and shade are taken from the full figure."""
    wipe()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.use_denoising = False
    fulls, lows = [], []
    for i, p in enumerate(parts):
        o, p = full(i, p)
        fulls.append(o)
        n = LOW.get(p.get('name'), 0) or min(len(p['t']), 420)
        v, t, laid = p.get('sheet') or p.get('under') or (p['v'], p['t'], p.get('laid', p.get('uv')))  # under: the smooth shape below fine work
        if 'sheet' in p:  # its face outward, away from the wearer
            c = v[t].mean(1) - v.mean(0)
            if (np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])[:, :2] * c[:, :2]).sum() < 0:
                t, laid = t[:, ::-1], laid[:, ::-1]
        q = thing(f'low{i}', v, t)
        if laid is not None:  # cut as it is sewn, or as the body was unwrapped
            q.data.uv_layers.new(name='UVMap').data.foreach_set('uv', np.asarray(laid, float).ravel())
        q['laid'] = laid is not None
        if len(t) > n:
            m = q.modifiers.new('d', 'DECIMATE')
            m.ratio = n / len(t)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(q.evaluated_get(dg))
        q.modifiers.clear()
        q.data = me
        if p.get('cut'):  # laid apart in the picture, so that long cloths fill it better
            uv = np.empty(len(me.loops) * 2)
            me.uv_layers.active.data.foreach_get('uv', uv)
            uv = uv.reshape(-1, 3, 2)
            uv[..., 1] += p['cut'](uv)[:, None]
            me.uv_layers.active.data.foreach_set('uv', uv.ravel())
        q['fine'] = FINE.get(p.get('name'), 1.0)
        q['cage'] = p.get('cage', .010)  # how far outside the light shape the pictures are taken from: deep folds need more
        lows.append(q)
    for q in lows:  # unwrap each part, then pack all with the wanted sizes
        if not q['laid']:
            bpy.ops.object.select_all(action='DESELECT')
            q.select_set(True)
            bpy.context.view_layer.objects.active = q
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.uv.smart_project(angle_limit=1.25, island_margin=.0, area_weight=.3, correct_aspect=False, scale_to_bounds=False)
            bpy.ops.object.mode_set(mode='OBJECT')
        me = q.data
        uv = np.empty(len(me.loops) * 2)
        me.uv_layers.active.data.foreach_get('uv', uv)
        uv = uv.reshape(-1, 3, 2)
        v, li = np.empty(len(me.vertices) * 3), np.empty(len(me.loops), int)
        me.vertices.foreach_get('co', v)
        me.loops.foreach_get('vertex_index', li)
        t = v.reshape(-1, 3)[li].reshape(-1, 3, 3)
        A3 = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1).sum()
        a, b = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
        A2 = np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum()
        uv = uv * np.sqrt(A3 / max(A2, 1e-12)) * q['fine'] * .2
        me.uv_layers.active.data.foreach_set('uv', uv.ravel())
    def only(*o):
        bpy.ops.object.select_all(action='DESELECT')
        for q in o:
            q.select_set(True)
        bpy.context.view_layer.objects.active = o[-1]
    only(*lows)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(margin=.0022, margin_method='FRACTION', rotate=True, scale=True, shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    m = bpy.data.materials.new('bake')
    m.use_nodes = True
    node = m.node_tree.nodes.new('ShaderNodeTexImage')
    m.node_tree.nodes.active = node
    for q in lows:
        q.data.shade_smooth()
        q.data.materials.append(m)
        q.visible_diffuse = q.visible_glossy = q.visible_shadow = q.visible_transmission = False
    shots, began = {}, time.time()

    def bake(kind, spp, pairs, **kw):
        im = bpy.data.images.new(kind, PX, PX, float_buffer=True, is_data=True)
        node.image = im
        sc.cycles.samples = spp
        for i, pair in enumerate(pairs):
            for o in fulls:
                o.hide_render = o not in pair
            only(*pair)
            bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=pair[-1].get('cage', .010), max_ray_distance=3 * pair[-1].get('cage', .010), margin=0, use_clear=i == 0, **kw)
        a = np.empty(PX * PX * 4, np.float32)
        im.pixels.foreach_get(a)
        shots[kind] = a.reshape(PX, PX, 4)[::-1, :, :3].copy()
        print(name, kind, round(time.time() - began), 's', flush=True)
    # colour and direction: each part from its own full shape, or skin takes the colour of the sleeve that lies on it
    for kind, spp, kw in (('NORMAL', 4, dict(normal_space='OBJECT')), ('DIFFUSE', 4, dict(pass_filter={'COLOR'})), ('EMIT', 2, {})):
        bake(kind, spp, [(o, q) for o, q in zip(fulls, lows)], **kw)
    bake('AO', int(os.environ.get('PEOPLE_AO', 48)), [(*fulls, q) for q in lows if q['cage'] > .010]) if (deep := [q for q in lows if q['cage'] > .010]) else None  # shade: everyone's parts darken each other
    shade = shots.get('AO')
    rest = [q for q in lows if q not in deep]
    only(*rest)
    bpy.ops.object.join()
    lo = bpy.context.view_layer.objects.active
    bake('AO', int(os.environ.get('PEOPLE_AO', 48)), [(*fulls, lo)])
    if deep:
        shots['AO'] = np.maximum(shots['AO'], shade)
        only(*deep, lo)
        bpy.ops.object.join()
        lo = bpy.context.view_layer.objects.active
    # the shape itself
    me = lo.data
    me.calc_loop_triangles()
    far = lo.copy()
    far.data = me.copy()
    sc.collection.objects.link(far)
    d = far.modifiers.new('d', 'DECIMATE')
    d.ratio = 1300 / len(me.loop_triangles)
    d.use_collapse_triangulate = True
    out = {}
    for tag, o in (('', lo), ('_far', far)):
        v, t, uv = grab(o)
        k = np.concatenate([np.repeat(np.arange(len(v)), 0).astype(int)])
        c = np.concatenate([t.reshape(-1, 1), np.round(uv.reshape(-1, 2) * 65535).astype(int)], 1)
        u, first, inv = np.unique(c, axis=0, return_index=True, return_inverse=True)
        out[name + tag] = dict(v=v[u[:, 0]], uv=u[:, 1:], f=inv.reshape(-1, 3), n=normals(v, t)[u[:, 0]])
    return out, shots


BASE = {'skin': 'skin_middleage_caucasian_male.jpg', 'hair': (40, 31, 27), 'waist': (.122, .152), 'foot': (.205, .225), 'grip': {'L': .8, 'R': .8}, 'palm': {'L': (0, 0, 1), 'R': (0, 0, 1)}, 'seed': 1, 'shoe': (150, 96, 52)}
SPEAR = {'L': ((.05, .10, -.25), (.262, .060, 1.215)), 'R': ((.05, -.10, -.25), (.255, -.060, 1.085))}
FOLDED = {'L': ((.03, .12, -.26), (.205, .055, 1.02)), 'R': ((.03, -.12, -.26), (.225, -.045, 1.06))}
DOWN = {'L': ((-.02, .075, -.28), (.10, .235, .885)), 'R': ((-.02, -.075, -.28), (.10, -.235, .885))}
HOLD = {'L': ((.02, .085, -.27), (.262, .105, 1.105)), 'R': ((.02, -.085, -.27), (.262, -.105, 1.105))}
UPTURNED = {'L': (0, 1, .35), 'R': (0, -1, .35)}
SQUINT = {'eyes/l-eye-height2-decr': .35, 'eyes/r-eye-height2-decr': .35}  # they stand in the sun
FACE = lambda *cheek, **k: {**SQUINT, **{a.replace('__', '/').replace('_', '-'): v for a, v in k.items()}, **{f'{g}/{s}-{n}': v for g, n, v in cheek for s in 'lr'}}
PEOPLE = {
    # guards of the glazed bricks of Susa: patterned robes, a twisted fillet, beard curled to the tip
    'guard': dict(BASE, age=.42, build=(.45, .10), kin={'caucasian': 1}, face=FACE(('cheek', 'cheek-bones-incr', .5), nose__nose_hump_incr=.8, nose__nose_scale_depth_incr=.5, head__head_rectangular=.7, chin__chin_width_incr=.4, eyebrows__eyebrows_trans_down=.5), brow=1.25, dress='robe', weave='rosette', cloth=((214, 172, 88), (240, 226, 190), (112, 62, 40)), trim=(98, 52, 88), hat='fillet', arms=SPEAR, carry='spear', groom=dict(tip=.022), hair=(50, 38, 32), tall=1.76, seed=3),
    'guard2': dict(BASE, age=.08, build=(.25, -.45), kin={'caucasian': .72, 'african': .28}, skin='skin_young_caucasian_male2.jpg', face=FACE(('cheek', 'cheek-inner-decr', .5), nose__nose_curve_convex=.5, nose__nose_width2_incr=.4, head__head_oval=.8, mouth__mouth_lowerlip_volume_incr=.5, neck__neck_scale_vert_incr=.4), dress='robe', weave='castle', cloth=((228, 216, 186), (196, 150, 70), (110, 66, 42)), trim=(142, 60, 44), hat='fillet', arms=SPEAR, carry='spear', groom=dict(tip=.008, size=.0062), hair=(44, 33, 28), tall=1.71, seed=8, tan=(.64, .52, .43)),
    # Persian dignitaries: fluted hat, long beard with a wavy tip
    'noble': dict(BASE, age=.55, build=(-.05, .45), face=FACE(('cheek', 'cheek-volume-incr', .4), nose__nose_hump_incr=.6, nose__nose_point_down=.6, nose__nose_volume_incr=.4, head__head_square=.5, forehead__forehead_scale_vert_incr=.3), dress='robe', weave='rosette', cloth=((132, 44, 42), (206, 164, 84), (224, 206, 164)), trim=(52, 74, 118), hat='fluted', gold=True, dagger=True, arms=FOLDED, grip={'L': .25, 'R': .45}, palm={'L': (0, .3, 1), 'R': (0, -.3, 1)}, groom=dict(tip=.075, wavy=True, size=.0074), grey=.08, hair=(56, 41, 33), tall=1.72, seed=5),
    'noble2': dict(BASE, age=.95, build=(-.5, -.35), skin='skin_old_caucasian_male.jpg', face=FACE(('cheek', 'cheek-volume-decr', .6), ('eyes', 'eye-bag-incr', .5), nose__nose_hump_incr=.5, nose__nose_scale_vert_incr=.6, nose__nose_width2_decr=.4, head__head_oval=.5, forehead__forehead_temple_decr=.5), brow=1.2, dress='robe', weave='stripe', cloth=((222, 210, 182), (168, 62, 48), (60, 84, 128)), trim=(150, 48, 42), hat='fluted', gold=True, dagger=True, arms={'L': FOLDED['L'], 'R': ((.03, -.13, -.24), (.31, -.15, 1.14))}, grip={'L': .3, 'R': .75}, carry='staff', groom=dict(tip=.090, wavy=True, size=.0070), grey=.80, hair=(66, 56, 50), tall=1.67, seed=11, tan=(.90, .81, .73)),
    # Medes and men of the delegations: felt cap, belted coat, trousers
    'mede': dict(BASE, age=.25, build=(.30, -.05), kin={'caucasian': .88, 'asian': .12}, skin='skin_young_caucasian_male.jpg', face=FACE(('cheek', 'cheek-bones-incr', .7), nose__nose_greek_incr=.5, head__head_diamond=.5, chin__chin_prominent_incr=.4), dress='tunic', cloth=((92, 104, 122), (150, 60, 46), (214, 186, 120)), trim=(178, 142, 74), legs=(138, 66, 50), hat='round', gold=True, overcoat=((112, 54, 48), (206, 170, 96), (60, 40, 36)), front=True, arms={'L': ((-.02, .10, -.27), (.06, .315, .90)), 'R': ((-.02, -.10, -.27), (.06, -.315, .90))}, grip={'L': .3, 'R': .3}, palm={'L': (1, 0, .1), 'R': (1, 0, .1)}, groom=dict(tip=.030, wavy=True, size=.0066), hair=(74, 52, 38), tall=1.74, seed=2, step=.05, tan=(.80, .70, .61)),
    'bearer': dict(BASE, age=.60, build=(.35, .70), face=FACE(('cheek', 'cheek-volume-incr', .6), nose__nose_volume_incr=.7, nose__nose_scale_horiz_incr=.4, head__head_round=.7, neck__neck_double_incr=.4), brow=1.3, dress='tunic', cloth=((172, 134, 84), (120, 70, 46), (226, 206, 158)), trim=(120, 60, 44), legs=(86, 92, 74), hat='hood', front=True, sword=False, arms=HOLD, grip={'L': .35, 'R': .35}, palm=UPTURNED, carry='bowl', groom=dict(tip=.050, wavy=True, size=.0078), grey=.30, hair=(58, 43, 35), tall=1.66, seed=6, step=.04, tan=(.72, .60, .51)),
    'bearer2': dict(BASE, age=.0, build=(-.35, -.40), kin={'caucasian': .8, 'african': .12, 'asian': .08}, skin='skin_young_caucasian_male.jpg', face=FACE(('eyes', 'eye-scale-incr', .3), nose__nose_curve_concave=.3, nose__nose_point_up=.2, head__head_oval=.6, chin__chin_height_decr=.4, mouth__mouth_upperlip_volume_incr=.4), brow=.8, dress='tunic', cloth=((118, 72, 86), (196, 166, 110), (60, 44, 60)), trim=(200, 166, 96), legs=(188, 170, 132), hat='fillet', sword=False, arms=HOLD, grip={'L': .1, 'R': .1}, palm=UPTURNED, carry='cloth', groom=dict(bare=True, size=.0064), hair=(50, 36, 29), tall=1.62, seed=9, step=.03, tan=(.74, .62, .53)),
    'bearer3': dict(BASE, age=.70, build=(.05, -.25), face=FACE(('cheek', 'cheek-inner-decr', .7), nose__nose_hump_incr=.9, nose__nose_scale_vert_incr=.4, nose__nose_point_width_decr=.4, head__head_rectangular=.5, head__head_scale_horiz_decr=.3), dress='tunic', cloth=((164, 78, 58), (226, 200, 140), (90, 40, 36)), trim=(206, 170, 100), legs=(196, 178, 140), hat='hood', sword=False, legband=(150, 84, 52), arms=HOLD, grip={'L': .35, 'R': .35}, palm=UPTURNED, carry='vase', groom=dict(tip=.042, wavy=True), grey=.15, hair=(52, 39, 32), tall=1.73, seed=12, step=.04, tan=(.66, .54, .45)),
}


def fill(a, drawn):
    """Colours spread into the gaps between the pieces, so that smaller copies of the picture have no dark seams."""
    if len(a) < 2:
        return a
    w = drawn[..., None].astype(np.float32)
    four = lambda q: q.reshape(len(q) // 2, 2, len(q) // 2, 2, -1).sum((1, 3))
    s = four(w)
    low = fill(four(a * w) / np.maximum(s, 1), s[..., 0] > 0)
    return np.where(drawn[..., None], a, low.repeat(2, 0).repeat(2, 1))


def main(names):
    """No names: everyone, then the shared pictures. Names: only those people. "pack": only the shared pictures."""
    os.makedirs(WORK, exist_ok=True)
    for name in [] if names == ['pack'] else names or PEOPLE:
        parts = build(name, PEOPLE[name])
        shape, shots = light(name, parts)
        np.savez(os.path.join(WORK, name + '.npz'), **{f'{n}|{k}': a for n, s in shape.items() for k, a in s.items()}, **shots)
        print(name, [len(s['f']) for s in shape.values()], flush=True)
    if names and names != ['pack']:
        return
    n, cols = len(PEOPLE), 4
    rows = -(-n // cols)
    colour, form, shapes = np.zeros((rows * PX, cols * PX, 3), np.float32), np.zeros((rows * PX, cols * PX, 3), np.float32), {}
    colour[:], form[:] = .05, .5
    kind = np.zeros((rows * PX, cols * PX), np.float32)
    for i, name in enumerate(PEOPLE):
        z = np.load(os.path.join(WORK, name + '.npz'))
        r, c = divmod(i, cols)
        at = np.s_[r * PX:(r + 1) * PX, c * PX:(c + 1) * PX]
        ao, drawn = np.clip(z['AO'][..., :1], 0, 1), z['NORMAL'].sum(2) > 0
        colour[at] = fill(np.clip(z['DIFFUSE'], 0, 1) * (.35 + .65 * ao), drawn)  # hollows of the folds keep some of their shade
        form[at] = fill(z['NORMAL'], drawn)
        kind[at] = fill(z['EMIT'][..., :1], drawn)[..., 0] if 'EMIT' in z else 0
        for tag in ('', '_far'):
            q = {k: z[f'{name}{tag}|{k}'] for k in ('v', 'uv', 'f', 'n')}
            u = q['uv'] / 65535
            q['uv'] = np.stack([(np.clip(u[:, 0], 0, 1) + c) / cols, (1 - np.clip(u[:, 1], 0, 1) + r) / rows], 1)
            shapes[name + tag] = q
    rgb = (np.clip(colour, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)
    if kind.any():  # how much of the picture is skin (alpha 180) or eye (alpha 105)
        soft = np.asarray(Image.fromarray((np.clip(kind, 0, 1) * 255).astype(np.uint8)).resize((cols * PX // 4, rows * PX // 4), Image.BOX).resize((cols * PX, rows * PX), Image.BILINEAR)).astype(float) / 255
        rgb = np.dstack([rgb, (255 - 150 * soft + .5).astype(np.uint8)])
    Image.fromarray(rgb).save(os.path.join(OUT, f'{STEM}-colour.webp'), quality=SHARP[0], alpha_quality=40, exact=True, method=6)
    Image.fromarray((np.clip(form, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, f'{STEM}-form.webp'), quality=SHARP[1], method=6)
    write(os.path.join(OUT, f'{STEM}.glb'), shapes, 'Chronoglobe, CC BY-SA 4.0; bodies from the MakeHuman base mesh, CC0')


if __name__ == '__main__':
    main(sys.argv[1:])
