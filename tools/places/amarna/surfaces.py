"""The surfaces of Nakht's house: whitewashed mud plaster, bare mud plaster, floor tiles of mud, dressed trunks, painted wood.

    python tools/places/amarna/surfaces.py <folder with the scans>      # numpy, pillow

Writes public/places/amarna/surfaces/*.webp and surfaces.json, in the format of tools/places/textures.py. The viewer takes them
in place of the shared set, because site.json says so ("surfaces" under "view").
Scans: Poly Haven, CC0 (clay_plaster, clay_floor_001, grey_plaster_03, rough_wood), one folder each with Diffuse.jpg and nor_gl.jpg.
None of them shows Amarna. What the house was made of comes from Peet and Woolley 1923 (pp. 5-7, 41): mud brick, mud plaster,
whitewash, wooden columns on stone bases, floors of large mud tiles. Chopped straw in the plaster follows the Amarna Project's page
on mud brick. How worn each surface looked is our guess. Limestone, mud brick, planks, earth and cloth come from the shared set.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import textures as T  # noqa: E402
from textures import N, U, V, cracks, noise, paint, shade, slopes, soft, step  # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'amarna', 'surfaces')
SCANS = sys.argv[1] if len(sys.argv) > 1 else 'scans'
Image.MAX_IMAGE_PIXELS = None


class Scan(T.Scan):
    """A scan of Poly Haven, shown on `share` of the tile. marks: striking spots, covered with another piece of the scan."""

    def __init__(self, name, flat=60, marks=(), times=1, rng=None):
        px = N // times

        def img(f):
            return np.asarray(Image.open(os.path.join(SCANS, name, f)).convert('RGB').resize((px, px), Image.LANCZOS)) / 255.
        c, n = img('Diffuse.jpg') ** 2.2, img('nor_gl.jpg') * 2 - 1
        lum, hue = np.log(c @ [.3, .5, .2] + .01), c / (c.sum(2, keepdims=True) + 1e-6)
        q = {'lum': lum, 'hue': hue / hue.mean((0, 1)) - 1, 'sx': -n[..., 0] / np.maximum(n[..., 2], .3), 'sy': -n[..., 1] / np.maximum(n[..., 2], .3)}
        if marks:
            v, u = np.mgrid[0:px, 0:px] / px
            k = np.zeros((px, px))
            for a, b, r in marks:
                k = np.maximum(k, 1 - step(r * .6, r, np.hypot((u - a + .5) % 1 - .5, (v - b + .5) % 1 - .5)))
            q = {f: a + (np.roll(a, (px // 5 * 2, -px // 3), (0, 1)) - a) * (k if a.ndim == 2 else k[..., None]) for f, a in q.items()}
        if times > 1:  # two versions mixed, so that no copy equals its neighbour
            s, t = rng.integers(0, N, 2), rng.integers(0, N, 2)
            k = step(-.25, .25, noise(rng, 1, 4, .8, 1, .5) + .25 * noise(rng, 10, 60, .8))
            for f, a in q.items():
                tall = np.tile(a, (times, times) + (1,) * (a.ndim - 2))
                w = k if a.ndim == 2 else k[..., None]
                q[f] = np.roll(tall, tuple(s), (0, 1)) * w + np.roll(tall, tuple(t), (0, 1)) * (1 - w)
        q['lum'] = q['lum'] - soft(q['lum'], flat)
        self.lum, self.hue, self.sx, self.sy = q['lum'], q['hue'], q['sx'] - q['sx'].mean(), q['sy'] - q['sy'].mean()
        self.h = T.norm(T.height(self.sx, self.sy))


def chaff(rng, count, long, wide=1.1):
    """Bits of chopped straw lying in all directions: count on the tile, up to `long` pixels each."""
    out = np.zeros((N, N))
    for x, y, a, l, k in zip(rng.uniform(0, N, count), rng.uniform(0, N, count), rng.uniform(0, np.pi, count), rng.uniform(.25, 1, count) ** 2 * long + 3, rng.uniform(.35, 1, count)):
        r = int(l / 2) + 3
        j, i = np.mgrid[-r:r + 1, -r:r + 1]
        along, off = i * np.cos(a) + j * np.sin(a), -i * np.sin(a) + j * np.cos(a) + .004 * k * (i * np.cos(a) + j * np.sin(a)) ** 2
        b = step(l / 2 + 1, l / 2 - 1, np.abs(along)) * step(wide + .7, wide - .5, np.abs(off)) * k
        yy, xx = (j + int(y)) % N, (i + int(x)) % N
        out[yy, xx] = np.maximum(out[yy, xx], b)
    return out


def limewash(S, rng):
    """Mud plaster smoothed by hand and brushed white: ridges of the hand, strokes of the brush, straw under the coat, thin spots."""
    size, s, m = 1.6, S['smear'], S['mud']
    hand, brush = noise(rng, 2, 9, 1.2, 1, 1.7), noise(rng, 30, 260, .7, 1, .14) * step(-.6, 1, noise(rng, 2, 8)) + noise(rng, 30, 260, .7, .16, 1) * step(-.4, 1.2, noise(rng, 2, 8))
    straw, line = chaff(rng, 420, 22), 0 * cracks(rng, 9, .0016, 3, 50, 40) * step(.3, 1.3, noise(rng, 2, 6))  # no cracks: they curl like scribbled numbers
    thin = step(.9, 2.5, .7 * noise(rng, 3, 22, 1) + .5 * s.h + .45 * brush)  # where the brush went over quickly the mud shines through
    c = np.ones((N, N, 3)) * (np.array((238, 231, 216)) / 255.) ** 2.2
    c = shade(c, np.exp(.40 * s.lum), 1 + .020 * brush, 1 + .022 * hand)
    c = paint(c, (205, 183, 146), .42 * thin)
    c = paint(c, (196, 168, 118), .30 * straw)
    c = paint(c, (150, 124, 92), .55 * line)
    a, b = slopes(.0026 * hand + .00022 * brush + .0007 * straw - .0012 * line, size)
    pit = np.clip(1 - .5 * step(.10, .45, -s.lum) - .7 * line - .08 * thin, 0, 1)
    return c, a + .85 * s.sx + .30 * m.sx, b + .85 * s.sy + .30 * m.sy, pit, size


def plaster(S, rng):
    """Bare mud plaster, laid on with the hand, with chopped straw in it."""
    size, m, s = 2.0, S['mud'], S['smear']
    straw = np.maximum(chaff(rng, 1500, 20), .8 * chaff(rng, 2600, 9, .8))
    dent = chaff(rng, 700, 18) * .8  # where straw has fallen out
    line = 0 * cracks(rng, 16, .0018, 3, 60, 40) * step(.1, 1.2, noise(rng, 2, 7))  # as in limewash
    c = m.coat((186, 155, 114), .35, .4)
    c = shade(c, np.exp(.22 * s.lum), 1 + .02 * m.h, 1 + .05 * noise(rng, 2, 10, 1))
    c = paint(c, (222, 196, 142), .62 * straw)
    c = paint(c, (118, 92, 62), .5 * dent)
    c = paint(c, (96, 74, 50), .6 * line)
    a, b = slopes(.0009 * straw - .0012 * dent - .002 * line, size)
    return c, a + 1.0 * m.sx + .4 * s.sx, b + 1.0 * m.sy + .4 * s.sy, np.clip(1 - .14 * step(.4, 2.6, -m.h) - .5 * line - .3 * dent, 0, 1), size


def tiles(S, rng):
    """The floor: unbaked mud tiles of half a metre, trodden smooth, their edges rubbed round, dust in the joints. Four by four."""
    size, n, f, s = 2.0, 4, S['floor'], S['mud']
    wob = noise(rng, 2, 14, 1.1)
    q = (V + .0016 * wob) % 1 * n
    r = np.floor(q).astype(int) % n
    p = U * n + .5 * (r % 2) + .006 * noise(rng, 2, 14, 1.1)
    k = np.floor(p).astype(int)
    who = r * n + k % n
    fx, fy = p - np.floor(p), q - np.floor(q)
    left = np.floor((k - .5 * (r % 2)) / n + 1e-6).astype(int)  # did this tile begin in the picture to the left?
    d = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)) * size / n + .0016 * noise(rng, 20, 200, .8)
    ox, oy, turn = rng.integers(0, N, 16)[who], rng.integers(0, N, 16)[who], rng.integers(0, 2, 16)[who]
    go = lambda a: T.moved(a, ox, oy, turn)
    lv, warm, tx, ty = (rng.normal(0, 1, 16)[who] for _ in range(4))
    lum, hue = go(f.lum), np.stack([go(f.hue[..., i]) for i in range(3)], 2)
    chip = step(.7, 2.0, noise(rng, 12, 70, .9)) * step(.045, .004, d)
    joint, edge, straw = step(.0075, .0025, d), step(.030, .003, d), np.maximum(chaff(rng, 900, 16), .7 * chaff(rng, 1400, 8, .8))
    crack = cracks(rng, 13, .0016, 3, 60, 46) * step(.35, 1.2, noise(rng, 2, 6)) * (1 - joint)
    c = (np.array((172, 141, 102)) / 255.) ** 2.2 * np.exp(1.35 * lum)[..., None] * (1 + .7 * hue)
    c = shade(c, np.exp(.05 * lv), 1 + .05 * go(s.h), 1 + .04 * noise(rng, 2, 9, 1))
    c = c * (1 + .04 * warm[..., None] * np.array([1, .1, -1.1]))
    c = paint(c, (208, 180, 132), .40 * straw)
    c = paint(c, (150, 122, 86), .35 * edge)
    c = paint(c, (88, 68, 47), .80 * joint + .55 * crack)
    c = paint(c, (196, 172, 134), .30 * step(.2, 1.8, noise(rng, 3, 26, 1)) * (1 - joint))  # dust
    x, y = np.where(fx > .5, fx - 1, fx), np.where(fy > .5, fy - 1, fy)
    h = -.0055 * joint - .0035 * edge ** 2 - .004 * chip - .0016 * crack + .0014 * lv + .0020 * (tx * x + ty * y) + .0007 * noise(rng, 6, 50, 1) + .0004 * straw
    a, b = slopes(h, size)
    sign = np.where(turn > 0, -1, 1)
    T.STONES.append(who * 6 + np.clip(left + 1, 0, 1) * 3 + 1)
    return c, a + (1.6 * go(f.sx) + .5 * go(s.sx)) * sign, b + 1.6 * go(f.sy) + .5 * go(s.sy), np.clip(1 - .85 * joint - .5 * crack - .20 * edge - .3 * step(.12, .5, -lum), 0, 1), size


def trunk(S, rng):
    """Dressed wood with the grain upright: posts, bars, doors."""
    w = S['wood']
    c = w.coat((150, 112, 74), .95, .35)
    c = shade(c, 1 + .05 * noise(rng, 3, 60, .8, 1, 9))
    return c, .85 * w.sx, .85 * w.sy, np.clip(1 - .85 * step(.25, .95, -w.lum), 0, 1), 1.0


def painted(S, rng):
    """A trunk painted red-brown: the grain and its cracks stand out through the paint, which has rubbed off the high ridges."""
    w, size = S['wood'], 1.0
    c = w.coat((166, 126, 84), .9, .35)
    fibre, brush = noise(rng, 20, 300, .6, 1, 16), noise(rng, 14, 200, .7, 1, 7)
    split = step(.28, .85, -w.lum)
    k = (np.array((136, 70, 50)) / 255.) ** 2.2 * np.exp(.62 * w.lum + .10 * brush + .05 * fibre + .10 * noise(rng, 1, 7, 1, 1, 2))[..., None]
    rub = step(1.55, 2.7, .75 * noise(rng, 2, 26, .9, 1, 3.5) + .55 * fibre + .9 * np.clip(w.lum, -1, 1))
    cover = np.clip(1 - .78 * rub - .55 * split, 0, 1)[..., None]
    c = c * (1 - cover) + k * cover
    a, b = slopes(.00016 * brush + .00012 * fibre - .0003 * rub, size)
    return shade(c, 1 - .35 * split), a + .80 * w.sx, b + .80 * w.sy, np.clip(1 - .85 * split, 0, 1), size


def shared(name):
    """A layer of the shared set, as it is."""
    meta = json.load(open(os.path.join(T.OUT, 'surfaces.json'), encoding='utf-8'))['layers']
    i = next(k for k, l in enumerate(meta) if l['name'] == name)
    cut = lambda f, m: np.asarray(Image.open(os.path.join(T.OUT, f)).convert(m).crop((0, i * N, N, (i + 1) * N))) / 255.

    def go(S, rng):
        return cut('colour.webp', 'RGB') ** 2.2, cut('slope-x.webp', 'L') * 2 - 1, cut('slope-y.webp', 'L') * 2 - 1, cut('hollow.webp', 'L'), meta[i]['size']
    go.__name__ = name
    return go


def spare(S, rng):  # the viewer lays this place in the list out as cut stone, which the house has not
    T.STONES.append(np.ones((N, N), int))
    return np.full((N, N, 3), .4), np.zeros((N, N)), np.zeros((N, N)), np.ones((N, N)), 2.0


# The viewer knows the first ten by their place in the list (render.mjs): 0, 1, 4 and 7 are shifted about so that no repeat shows,
# and in 2 and 3 every stone (here every floor tile) gets its own tone. So the order stays.
KINDS = [shared('limestone'), limewash, tiles, spare, plaster, shared('mudbrick'), shared('cedar'), shared('earth'), trunk, painted, shared('cloth')]


MEAN = {'limewash': (.8533, .797, .6847), 'plaster': (.5035, .3388, .1721)}  # held, so that a small change of pattern does not shift the wall colours the light was traced with


def main():
    os.makedirs(OUT, exist_ok=True)
    rng = np.random.default_rng(5)
    S = {'mud': Scan('clay_plaster', 28), 'floor': Scan('clay_floor_001', 50), 'wood': Scan('rough_wood', 70, [(.14, .56, .10), (.38, .37, .04), (.44, .92, .05), (.76, .05, .10)], 2, rng),
         'smear': Scan('grey_plaster_03', 45, [(.145, .235, .07), (.82, .235, .05), (.33, .95, .05), (.07, .15, .08), (.88, .03, .05)], 1)}
    n = len(KINDS)
    col, form, meta = np.zeros((N * n, N, 3), np.uint8), np.zeros((3, N * n, N), np.uint8), []
    for i, fn in enumerate(KINDS):
        c, sx, sy, hollow, size = fn(S, np.random.default_rng(1200 + i))
        s, c = slice(i * N, (i + 1) * N), np.clip(c, 0, 1)
        for _ in range(4 if fn.__name__ in MEAN else 0):
            c = np.clip(c * (np.array(MEAN[fn.__name__]) / c.mean((0, 1))), 0, 1)
        col[s] = c ** (1 / 2.2) * 255 + .5
        lo, hi = np.percentile(hollow, [1, 99])
        for k, a in enumerate((sx * .5 + .5, sy * .5 + .5, (hollow - lo) / (hi - lo + 1e-9) if hi > lo else hollow)):
            form[k, s] = np.clip(a, 0, 1) * 255 + .5
        meta.append({'name': fn.__name__, 'size': size, 'mean': [round(float(v), 4) for v in c.mean((0, 1))]})
        print(fn.__name__, meta[-1], 'slope', round(float(sx.std()), 3), 'hollow', round(float(form[2, s].mean() / 255), 2), flush=True)
    Image.fromarray(col).save(os.path.join(OUT, 'colour.webp'), quality=88, method=5)
    for k, name in enumerate(('slope-x', 'slope-y', 'hollow')):
        Image.fromarray(form[k]).save(os.path.join(OUT, name + '.webp'), quality=(80, 80, 60)[k], method=5)
    Image.fromarray(np.concatenate(T.STONES).astype(np.uint8)).save(os.path.join(OUT, 'stones.webp'), lossless=True, method=6)
    with open(os.path.join(OUT, 'surfaces.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'_doc': 'Written by tools/places/amarna/surfaces.py. Do not edit.', 'px': N, 'layers': meta}, fh, indent=1)
        fh.write('\n')


if __name__ == '__main__':
    main()
