"""The surfaces of the Teotihuacan place: hand-laid lime plaster, red paint on it, worn plaster floors, earth and gravel
concrete, logs, a woven mat, clay and rubble.

    python tools/places/teotihuacan/surfaces.py <folder with the scans>      # numpy, pillow

Writes public/places/teotihuacan/surfaces/*.webp and surfaces.json, in the format of tools/places/textures.py. The viewer takes
them in place of the shared set, because site.json says so ("surfaces" under "view").
Scans: Poly Haven, CC0 (names below), one folder each with Diffuse.jpg and nor_gl.jpg. None of them shows Teotihuacan. What the
walls were made of is published: stone, rubble or adobe under a coat of earth with crushed volcanic stone, and a thin lime plaster
on top. How even that plaster was at Tepantitla, and its exact shade, are our choice.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import textures as T  # noqa: E402
from textures import N, U, V, noise, paint, shade, slopes, soft, step  # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'teotihuacan', 'surfaces')
SCANS = sys.argv[1] if len(sys.argv) > 1 else 'scans'
Image.MAX_IMAGE_PIXELS = None


class Scan(T.Scan):
    def __init__(self, name, flat=90, turn=False):
        def img(f):
            return np.asarray(Image.open(os.path.join(SCANS, name, f)).convert('RGB').resize((N, N), Image.LANCZOS))
        c, n = (img('Diffuse.jpg') / 255.0) ** 2.2, img('nor_gl.jpg') / 127.5 - 1
        lum = np.log(c @ [.3, .5, .2] + .01)
        self.lum = lum - soft(lum, flat)
        hue = c / (c.sum(2, keepdims=True) + 1e-6)
        self.hue = hue / hue.mean((0, 1)) - 1
        self.sx, self.sy = -n[..., 0] / np.maximum(n[..., 2], .3), -n[..., 1] / np.maximum(n[..., 2], .3)
        self.sx, self.sy = self.sx - self.sx.mean(), self.sy - self.sy.mean()
        if turn:  # grain that ran up now runs along; rows go down while heights go up, hence the sign
            self.lum, self.hue = self.lum.T.copy(), self.hue.transpose(1, 0, 2).copy()
            self.sx, self.sy = -self.sy.T.copy(), -self.sx.T.copy()
        self.h = T.height(self.sx, self.sy)
        self.lum, self.hue = np.clip(self.lum, -1.2, 1.2), np.clip(self.hue, -.6, .6)


def pits(rng, lo, hi, a=2.2, b=3.0):
    return step(a, b, noise(rng, lo, hi, .7))


def hollows(h):
    """Soft dirt in the hollows: 1 where the surface stands out, less where it lies deep."""
    return np.clip(.80 + .20 * T.norm(h - soft(h, 40)), .3, 1.1)


def hand(rng, deep):
    """Plaster smoothed by hand with a stone: shallow arcs a hand wide and slow swells."""
    arcs = T.warp(noise(rng, 5, 22, 1.1, 1, .5), 60 * noise(rng, 1, 5, 1.2), 60 * noise(rng, 1, 5, 1.2))
    return deep * (1.0 * noise(rng, 1, 4, 1.2) + .11 * arcs)


def lime(S, rng, size, deep, crack):
    """The parts all plaster shares: relief (as slopes), hair cracks, pits, small losses."""
    s, t = S['swell'], S['trowel']
    ck = T.cracks(rng, 9, .0018, 1, 60, 15) * step(-.1, 1.2, noise(rng, 1, 5)) + .6 * T.cracks(rng, 34, .0016, 1, 60, 9) * step(.6, 1.7, noise(rng, 2, 6))
    pt, lost = pits(rng, 50, 260), pits(rng, 9, 90, 2.5, 2.75)
    h = hand(rng, deep) - .0016 * crack * ck - .0016 * pt - .0022 * lost
    a, b = slopes(h, size)
    return ck, pt, lost, a + .34 * s.sx + .26 * t.sx, b + .34 * s.sy + .26 * t.sy, h


def limestone(S, rng):  # its name in the viewer; here plaster under red paint: brushed, rubbed through at small spots
    size, r = 2.6, S['red']
    ck, pt, lost, a, b, h = lime(S, rng, size, .0026, .7)
    brush = noise(rng, 8, 300, .55, 1, .10) + .5 * noise(rng, 8, 300, .55, .16, 1)
    c = r.coat((202, 198, 194), 1.15, .35)
    c = shade(c, 1 + .055 * brush, 1 + .085 * noise(rng, 2, 14, 1), 1 - .42 * ck, 1 - .28 * pt)
    c = paint(c, (238, 226, 214), .62 * lost)  # the plaster shows
    return c, a, b, np.clip(hollows(h) - .4 * ck, 0, 1), size


def polished(S, rng):  # its name in the viewer; here the floor: plaster over earth concrete, trodden, the gravel showing where it is worn
    size, s, g = 3.4, S['floor'], S['gravel']
    ck, pt, lost, a, b, h = lime(S, rng, size, .0022, 1.5)
    c = s.coat((186, 176, 158), 1.0, .5)
    c = shade(c, 1 + .07 * noise(rng, 2, 16, 1), 1 - .45 * ck, 1 - .22 * pt)
    c = paint(c, (150, 136, 114), np.clip(.16 + .20 * noise(rng, 1, 7, 1), 0, .6))  # trodden dirt
    worn = step(.75, 1.55, noise(rng, 2, 22, .9) + .25 * noise(rng, 30, 200, .6))
    k = worn[..., None]
    c = c * (1 - .8 * k) + g.coat((146, 128, 108), 1.25, .7) * .8 * k
    a, b = a + .55 * s.sx + .9 * worn * g.sx, b + .55 * s.sy + .9 * worn * g.sy
    return c, a, b, np.clip(hollows(h) - .4 * ck - .18 * worn, 0, 1), size


def plaster(S, rng):  # the walls: lime plaster in the warm grey-white of the local volcanic sand
    size, s = 3.2, S['swell']
    ck, pt, lost, a, b, h = lime(S, rng, size, .0028, 1.0)
    c = s.coat((196, 188, 172), 1.0, .5)
    c = shade(c, 1 + .045 * noise(rng, 5, 40, 1), 1 - .40 * ck, 1 - .30 * pt)
    c = paint(c, (176, 158, 130), np.clip(.10 + .15 * noise(rng, 1, 6, 1), 0, .5))
    c = paint(c, (108, 84, 72), .55 * pits(rng, 120, 420, 2.3, 2.9))  # crumbs of red and black volcanic stone in the lime
    c = paint(c, (164, 140, 112), .75 * lost)  # the earth coat below shows
    return c, a, b, np.clip(hollows(h) - .4 * ck - .2 * lost, 0, 1), size


def mudbrick(S, rng):  # its name in the viewer; here earth concrete with a wash of lime, for roofs
    size, s, g = 3.0, S['mud'], S['gravel']
    a, b = slopes(hand(rng, .0050), size)
    w = step(-.2, 1.3, noise(rng, 2, 20, 1))
    k = w[..., None]
    c = s.coat((184, 172, 150), 1.1, .5) * (1 - .45 * k) + g.coat((168, 150, 126), 1.1, .6) * .45 * k
    return shade(c, 1 + .06 * noise(rng, 2, 20, 1)), a + .7 * s.sx + .5 * w * g.sx, b + .7 * s.sy + .5 * w * g.sy, s.h, size


def wood(S, rng, along):  # logs with the bark taken off: long fibres, drying cracks, greyed by age and smoke
    size, s = 1.1, S['fibre_along' if along else 'fibre_up']

    def n(lo, hi, slope):
        return noise(rng, lo, hi, slope, *((9, 1) if along else (1, 9)))
    split = step(1.9, 2.6, n(4, 220, .6))
    c = s.coat((148, 116, 82), .85, .35)
    c = paint(c, (122, 108, 90), np.clip(.24 + .22 * n(2, 30, .9), 0, .7))
    c = shade(c, 1 + .07 * n(4, 200, .5), 1 - .62 * split)
    a, b = slopes(-.0022 * split + .0006 * n(3, 60, .8), size)
    return c, a + .75 * s.sx, b + .75 * s.sy, np.clip(1 - .7 * split - .2 * step(.0, 1.5, -T.norm(s.lum)), 0, 1), size


def cedar(S, rng):
    return wood(S, rng, True)


def pole(S, rng):
    return wood(S, rng, False)


def mat(S, rng):  # a petate: flat palm strips, two over and two under
    s, size, n = S['fibre_up'], .72, 32
    iu, iv = np.floor(U * n).astype(int), np.floor(V * n).astype(int)
    fu, fv = U * n - iu, V * n - iv
    up = ((iu + iv) % 4) < 2
    across, strip = np.where(up, fu, fv), np.where(up, iu, iv + n)
    run = np.where(up, ((iu + iv) % 4 + fv) / 2, ((iu + iv) % 4 - 2 + fu) / 2)
    edge, arch = np.minimum(across, 1 - across), np.sin(np.clip(run, 0, 1) * np.pi) ** .6
    tone, off = rng.normal(0, 1, 2 * n)[strip], rng.integers(0, N, 2 * n)[strip]
    y, x = (np.where(up, V, U) * N + off).astype(int) % N, (across / 9 * N + off * 7).astype(int) % N
    c = (np.array((190, 164, 112)) / 255.) ** 2.2 * np.exp(.35 * s.lum[y, x] + .13 * tone)[..., None] * (1 + .05 * tone[..., None] * np.array([1, .2, -1]))
    gap = step(.0, .08, edge)
    a, b = slopes(.0014 * arch * step(0, .22, edge) - .0012 * (1 - gap), size)
    return shade(c, .42 + .58 * gap, .76 + .24 * arch), a, b, (.35 + .65 * gap) * (.55 + .45 * arch), size


def pot(S, rng):  # clay smoothed with a pebble and fired in the open: streaks round the pot, smoke clouds
    size, s = 1.1, S['clay']
    rub = noise(rng, 20, 300, .5, .06, 1)
    c = s.coat((196, 184, 172), 1.0, .3)
    cloud = step(.7, 2.0, noise(rng, 1, 6, 1.1))
    a, b = slopes(.00035 * rub + .0008 * noise(rng, 2, 9), size)
    return shade(c, 1 + .05 * rub, 1 - .55 * cloud), a + .5 * s.sx, b + .5 * s.sy, s.h, size


def masonry(S, rng):  # rough stones in earth mortar: the inside of the walls, where the plaster is gone
    size, s = 2.4, S['stones']
    a, b = slopes(.004 * noise(rng, 2, 16), size)
    return s.coat((150, 136, 120), 1.0, .7), a + .9 * s.sx, b + .9 * s.sy, s.h, size


def ashlar(S, rng):  # not used at this place: kept empty, because the viewer finds the layers by their place in the list
    return np.full((N, N, 3), .4), np.zeros((N, N)), np.zeros((N, N)), .9 + .01 * V, 1.0


def shared(name):
    """A layer of the shared set, as it is."""
    meta = json.load(open(os.path.join(T.OUT, 'surfaces.json'), encoding='utf-8'))['layers']
    i = next(k for k, l in enumerate(meta) if l['name'] == name)

    def cut(f, m):
        return np.asarray(Image.open(os.path.join(T.OUT, f)).convert(m).crop((0, i * N, N, (i + 1) * N))) / 255.

    def go(S, rng):
        return cut('colour.webp', 'RGB') ** 2.2, cut('slope-x.webp', 'L') * 2 - 1, cut('slope-y.webp', 'L') * 2 - 1, cut('hollow.webp', 'L'), meta[i]['size']
    go.__name__ = name
    return go


# The viewer knows the first ten by their place in the list (render.mjs), so the order stays.
KINDS = [limestone, polished, masonry, ashlar, plaster, mudbrick, cedar, shared('earth'), shared('steppe'), shared('rock'), shared('cloth'), pole, mat, pot]


def main():
    os.makedirs(OUT, exist_ok=True)
    S = {'swell': Scan('grey_plaster_03'), 'trowel': Scan('patterned_clay_plaster'), 'red': Scan('red_plaster_weathered'), 'floor': Scan('scuffed_cement'),
         'gravel': Scan('gravel_embedded_concrete_02', 40), 'mud': Scan('clay_plaster'), 'fibre_up': Scan('chinese_cedar_bark', 30), 'fibre_along': Scan('chinese_cedar_bark', 30, True),
         'stones': Scan('byzantine_stone_wall', 200), 'clay': Scan('clay_floor_001')}
    n = len(KINDS)
    col, form, meta = np.zeros((N * n, N, 3), np.uint8), np.zeros((3, N * n, N), np.uint8), []
    for i, fn in enumerate(KINDS):
        c, sx, sy, hollow, size = fn(S, np.random.default_rng(2100 + i))
        s, c = slice(i * N, (i + 1) * N), np.clip(c, 0, 1)
        col[s] = c ** (1 / 2.2) * 255 + .5
        lo, hi = np.percentile(hollow, [1, 99])
        if fn in (limestone, polished, plaster, mudbrick):  # shallow hollows catch little dirt; deep shade there would look like mould
            lo = lo - 1.9 * (hi - lo)
        for k, a in enumerate((sx * .5 + .5, sy * .5 + .5, (hollow - lo) / (hi - lo + 1e-9))):
            form[k, s] = np.clip(a, 0, 1) * 255 + .5
        meta.append({'name': fn.__name__, 'size': size, 'mean': [round(float(v), 4) for v in c.mean((0, 1))]})
        print(fn.__name__, meta[-1], 'slope', round(float(sx.std()), 3), flush=True)
    Image.fromarray(col).save(os.path.join(OUT, 'colour.webp'), quality=84, method=5)
    for k, name in enumerate(('slope-x', 'slope-y', 'hollow')):
        Image.fromarray(form[k]).save(os.path.join(OUT, name + '.webp'), quality=(74, 74, 50)[k], method=5)
    Image.fromarray(np.zeros((N * 2, N), np.uint8)).save(os.path.join(OUT, 'stones.webp'), lossless=True, method=6)
    with open(os.path.join(OUT, 'surfaces.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'_doc': 'Written by tools/places/teotihuacan/surfaces.py. Do not edit.', 'px': N, 'layers': meta}, fh, indent=1)
        fh.write('\n')
    if len(sys.argv) > 2:  # a look at them, lit from the upper left
        L = np.array([-.55, .55, .63])
        sheet = Image.new('RGB', (5 * 400, 3 * 400))
        for i in range(n):
            s = slice(i * N, (i + 1) * N)
            x, y = form[0, s] / 127.5 - 1, form[1, s] / 127.5 - 1
            k = np.clip((-x * L[0] - y * L[1] + L[2]) / np.sqrt(1 + x * x + y * y), 0, 1)[..., None]
            im = Image.fromarray((np.clip((col[s] / 255.) ** 2.2 * k * 1.7, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
            sheet.paste(im.resize((396, 396), Image.LANCZOS), (i % 5 * 400, i // 5 * 400))
        sheet.save(sys.argv[2], quality=90)


if __name__ == '__main__':
    main()
