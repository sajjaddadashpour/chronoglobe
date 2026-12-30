"""The face of the boundary stela while it is being cut, for crew-founding.glb: 2.6 m wide and 3.9 m high, in an upper and a lower half.

What is known: the first stelae (K, M and X) were cut into the cliffs with a scene at the top and rows of writing below, and give the date
"year 5, fourth month of winter, day 13". What is ours: this drawing. It is no copy of a stela. The signs shown are only the date, the name
of the city, Akhet-Aten, and "the living Aten", over and over: the real lines are not written here. The two figures are our own (founders.py), pressed flat.
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter

HERE = os.path.dirname(os.path.abspath(__file__))
WIDE, HIGH, PX = 2.6, 3.9, .0025
W, H = round(WIDE / PX), round(HIGH / PX)
FONT = ImageFont.truetype(os.path.join(HERE, 'hieroglyphs.ttf'), 300)
G = dict(year=0x131B3, times=0x13297, five=0x133FE, moon=0x131F9, four=0x133FD, house=0x13250, r=0x1308B, t=0x133CF, sun=0x131F3, ten=0x13386, three=0x133FC, one=0x133E4, horizon=0x1320C, reed=0x131CB, n=0x13216, ankh=0x132F9)
# Each group is a column of rows; a row is signs side by side, each with its height in shares of the line.
DATE = [[['year']], [['times'], ['five']], [['moon'], ['four']], [['house'], ['r', 't']], [['sun']], [['sun', 'one']], [['ten', 'three']]]
CITY = [[['horizon'], ['t', 'house']], [['reed']], [['t'], ['n']], [['sun']]]
GOD = [[['ankh']], [['reed']], [['t'], ['n']], [['sun']]]


def glyph(name, h, wmax):
    c = chr(G[name])
    x0, y0, x1, y1 = FONT.getbbox(c)
    m = Image.new('L', (x1 - x0 + 8, y1 - y0 + 8))
    ImageDraw.Draw(m).text((4 - x0, 4 - y0), c, 255, font=FONT)
    m = m.crop(m.getbbox())
    k = min(h / m.height, wmax / m.width)
    m = m.resize((max(1, round(m.width * k)), max(1, round(m.height * k))), Image.LANCZOS)
    return m.filter(ImageFilter.MaxFilter(3))


def line(high, wide):
    """One row of writing as a mask, read from right to left: laid out from the left, then turned round."""
    img = Image.new('L', (wide, high))
    x, words, k = 0, [DATE, CITY, GOD], 0
    while x < wide:
        for group in (words[0] if k == 0 else words[1 + k % 2]):
            big = high * .84
            rows, sizes = len(group), {'t': .30, 'n': .17, 'r': .24, 'one': .5, 'three': .40, 'four': .30, 'five': .34, 'times': .40, 'moon': .30, 'house': .42, 'horizon': .46, 'sun': .46, 'ten': .46}
            drawn = [[glyph(g, big * (sizes.get(g, .98) if rows > 1 or len(r) > 1 or g in ('sun',) else .98), high * .92) for g in r] for r in group]
            w = max(sum(m.width + 6 for m in r) for r in drawn)
            tall = sum(max(m.height for m in r) for r in drawn)
            gap = (big - tall) / (rows + 1) if rows > 1 else (big - tall) / 2
            y = high * .08 + gap
            for r in drawn:
                rw, rh = sum(m.width + 6 for m in r), max(m.height for m in r)
                q = x + (w - rw) / 2
                for m in r:
                    img.paste(255, (round(q), round(y + (rh - m.height) / 2)), m)
                    q += m.width + 6
                y += rh + gap
            x += w + round(high * .10)
        k += 1
    return img.transpose(Image.FLIP_LEFT_RIGHT)


def pressed(parts, tall):
    """A figure seen from its left side: mask and depth (0 to 1), `tall` metres high at the crown."""
    from embreex import rtcore_scene as rtcs
    from embreex.mesh_construction import TriangleMesh
    sc, lo, hi = rtcs.EmbreeScene(), np.full(3, 9.), np.full(3, -9.)
    for p in parts:
        v, t = (p['surf'] if 'surf' in p else (p['v'], p['t']))[:2]
        v, t = np.asarray(v, np.float32), np.asarray(t)
        TriangleMesh(sc, v[t].astype(np.float32))
        lo, hi = np.minimum(lo, v[t].reshape(-1, 3).min(0)), np.maximum(hi, v[t].reshape(-1, 3).max(0))
    k = tall / (hi[2] - lo[2])
    w, h = round((hi[0] - lo[0]) * k / PX) + 8, round(tall / PX)
    X, Z = np.meshgrid(lo[0] + (np.arange(w) - 4 + .5) * PX / k, hi[2] - (np.arange(h) + .5) * PX / k)
    o = np.stack([X.ravel(), np.full(X.size, -3.), Z.ravel()], 1).astype(np.float32)
    d = np.tile(np.array([[0, 1, 0]], np.float32), (len(o), 1))
    far = sc.run(o, d, query='DISTANCE').reshape(h, w)
    on = far < 50
    y = np.where(on, -(far - 3.), 0)  # nearer is higher
    a, b = np.percentile(y[on], 2), np.percentile(y[on], 98)
    return on, np.where(on, np.clip((y - a) / (b - a), 0, 1), 0)


def soft(a, r):
    return gaussian_filter(np.asarray(a, float), r)


def rough(seed, scale, shape=(H, W)):
    r = np.random.default_rng(seed)
    s = r.normal(size=(shape[0] // scale + 3, shape[1] // scale + 3)).astype(np.float32)
    return np.asarray(Image.fromarray(s).resize((shape[1], shape[0]), Image.BICUBIC), float)


def face(king, queen):
    """Height in metres (0 is the dressed face) and colour for the whole panel. Row 0 is the top."""
    h = .0016 * rough(1, 60) + .0007 * rough(2, 14) + .0003 * rough(3, 4)
    y, x = np.mgrid[0:H, 0:W]
    X, Z = (x + .5) * PX - WIDE / 2, HIGH - (y + .5) * PX
    stroke = np.sin((X * .9 + Z * 1.0) * 170 + 2.5 * rough(4, 90)) * np.sin(Z * 21 + 3 * rough(5, 70))
    raw = np.clip((1.30 - Z + .05 * rough(6, 60)) / .10, 0, 1)  # the lowest third is only roughly dressed
    way = np.where(rough(11, 150) > 0, 1., -1.)  # the masons turn as they work: patches of slanting strokes, each about 6 cm long
    a, b = X * .62 * way + Z * .78, Z * .62 * way - X * .78
    lane = np.floor(b / .021)
    strokes = np.abs(np.sin(b / .021 * np.pi)) ** .6 * (.6 + .4 * np.sin(lane * 12.9898 + np.floor(a / .06 + np.sin(lane * 78.2) * 3) * 4.1))
    h += .0008 * stroke + raw * (.0045 * rough(7, 90) + .0042 * strokes + .006)
    rgb = np.zeros((H, W, 3)) + np.array((226, 208, 172.))
    rgb *= (1 + .035 * rough(9, 50) + .025 * rough(10, 8))[..., None]
    rgb = rgb * (1 - .10 * raw[..., None])
    red = np.zeros((H, W))

    def sink(mask, inner, deep):
        nonlocal h
        m = soft(mask * 1., 1.2)
        h = h * (1 - m) + m * (-deep + inner)
    # the disc of the Aten and its rays, each ending in a hand
    cx, cz = 0., 3.42
    r = np.hypot(X - cx, Z - cz)
    sink(r < .19, .011 * np.sqrt(np.clip(1 - (r / .205) ** 2, 0, 1)), .012)
    for i, a in enumerate(np.linspace(-62, 62, 13)):
        s, c = np.sin(np.radians(a)), np.cos(np.radians(a))
        along, off = (X - cx) * s - (Z - cz) * c, (X - cx) * c + (Z - cz) * s
        L = .92 + .10 * (abs(a) < 20) - .10 * (abs(a) > 45)
        done = i < 9  # the last rays are drawn in red and not yet cut
        ray = (along > .215) & (along < L) & (np.abs(off) < .011 + .006 * along)
        hand = np.hypot((along - L - .022) / .034, off / .016) < 1
        for f in (-1, 0, 1):
            hand |= (np.hypot((along - L - .062) / .024, (off - f * .008) / .0042) < 1)
        m = ray | hand
        if done:
            sink(m, .004 * np.clip(1 - np.abs(off) / .014, 0, 1), .008)
        else:
            red = np.maximum(red, np.clip(soft(m * 1., 1.0) * (1 - soft(m * 1., 1.0)) * 4, 0, 1))
    # the king, cut; the queen, still a drawing
    for fig, x0, flip in ((king, -.98, False), (queen, .98, True)):
        on, deep = fig
        if flip:
            on, deep = on[:, ::-1], deep[:, ::-1]
        fh, fw = on.shape
        left = round((x0 + WIDE / 2) / PX - fw / 2)
        top = round((HIGH - 1.93) / PX) - fh
        whole, dp = np.zeros((H, W)), np.zeros((H, W))
        whole[top:top + fh, left:left + fw], dp[top:top + fh, left:left + fw] = on, deep
        if not flip:
            sink(whole > 0, .014 * soft(dp, 1.5), .0165)
        else:
            m = soft(whole, 1.4)
            inner = soft(np.abs(dp - soft(dp, 5)) > .055, 1.1) * (whole > 0)
            red = np.maximum(red, np.clip(m * (1 - m) * 4.4, 0, 1) + .75 * inner)
    # an altar between them
    top = np.abs(X) < .20
    m = ((np.abs(Z - 2.40) < .016) & top) | ((np.abs(X) < .035 + .075 * np.clip((2.1 - Z) / .17, 0, 1) ** 2) & (Z < 2.40) & (Z > 1.95))
    for i in range(5):
        m |= np.hypot((X + .15 - i * .075) / .034, (Z - 2.445) / .030) < 1
    for i in range(4):
        m |= np.hypot((X + .11 - i * .075) / .034, (Z - 2.500) / .030) < 1
    sink(m, .004, .009)
    # rows of writing
    lh, z0 = .148, 1.86
    for k in range(12):
        zt = z0 - k * lh
        rule = np.abs(Z - zt) < .0028
        if k <= 3:
            sink(rule, 0, .004)
        else:
            red = np.maximum(red, rule * (.55 + .3 * (rough(20, 30) > -.6)))
        if k > 5 or zt - lh < 0:
            continue
        m = np.asarray(line(round(lh / PX), W + 40 + 90 * k)).astype(float)[:, -W - 90 * k - 1: -90 * k - 1] / 255
        a = round((HIGH - zt) / PX)
        whole = np.zeros((H, W))
        whole[a:a + m.shape[0]] = m
        edge = (np.abs(X) < WIDE / 2 - .07)
        whole *= edge
        cut = np.ones((H, W)) if k < 3 else (X > .22) * 1. if k == 3 else np.zeros((H, W))
        sink((whole * cut) > .5, .0, .0085)
        red = np.maximum(red, whole * (1 - cut) * .9)
    for s in (-1, 1):
        sink(np.abs(X - s * (WIDE / 2 - .045)) < .003, 0, .004)
    dust = np.clip(-h / .012, 0, 1)[..., None]
    rgb = rgb * (1 - dust * .06)
    k = np.clip(red, 0, 1)[..., None] * .86
    rgb = rgb * (1 - k) + np.array((150, 52, 36.)) * k
    return h, np.clip(rgb, 0, 255)


def half(which, h, rgb):
    """One half as a part for people.py. It looks along +x; its own left is +y; its lower edge lies at z = 0."""
    a = slice(0, H // 2 + 1) if which == 'upper' else slice(H // 2, H)
    h, rgb = h[a], rgb[a]
    n, w = h.shape
    y, x = np.mgrid[0:n, 0:w]
    v = np.stack([h, (x - (w - 1) / 2) * PX, (n - 1 - y) * PX], 2).reshape(-1, 3)
    i = (np.arange(w - 1) + np.arange(n - 1)[:, None] * w).ravel()
    t = np.concatenate([np.stack([i, i + w, i + w + 1], 1), np.stack([i, i + w + 1, i + 1], 1)])
    m = np.cross(v[t[:1, 1]] - v[t[:1, 0]], v[t[:1, 2]] - v[t[:1, 0]])
    if m[0, 0] < 0:
        t = t[:, ::-1]
    lo = np.mgrid[0:41, 0:41].reshape(2, -1).T / 40.  # the light shape below: a grid that follows the larger unevenness
    r, c = np.round(lo[:, 0] * (n - 1)).astype(int), np.round(lo[:, 1] * (w - 1)).astype(int)
    sv = v.reshape(n, w, 3)[r, c]
    j = (np.arange(40) + np.arange(40)[:, None] * 41).ravel()
    st = np.concatenate([np.stack([j, j + 41, j + 42], 1), np.stack([j, j + 42, j + 1], 1)])
    if m[0, 0] < 0:
        st = st[:, ::-1]
    uv = np.stack([lo[:, 1], 1 - lo[:, 0]], 1)
    return [dict(v=v, t=t, rgb=rgb.reshape(-1, 3), name='stone', under=(sv, st, uv[st]))]
