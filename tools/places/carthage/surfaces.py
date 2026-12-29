"""The surfaces of Carthage: El Haouaria sandstone, piers filled with rubble, lime stucco, red mortar floors with white chips, hull planks.

    python tools/places/carthage/surfaces.py [picture to look at]      # numpy, pillow

Writes public/places/carthage/surfaces/*.webp and surfaces.json, in the format of tools/places/textures.py. The viewer takes them in
place of the shared set, because site.json says so ("surfaces" under "view").
The grain comes from the CC0 scans that textures.py downloads and checks (Poly Haven, ambientCG). None shows Tunisia: colours are
moved to what the reports describe; shells, tool marks, chips of marble, plank seams and nails are drawn here.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import textures as T  # noqa: E402
from textures import N, U, V, cells, cracks, limestone, mudbrick, noise, paint, shade, slopes, steppe, step, warp  # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'carthage', 'surfaces')


def polished(S, rng):  # metal, glass and worked ivory: nearly even, with fine marks of the hand
    size = 1.0
    fine = noise(rng, 60, 400, .3, 1, .3)
    c = np.ones((N, N, 3)) * .8 * (1 + .035 * noise(rng, 2, 20, 1) + .02 * fine)[..., None]
    a, b = slopes(.0016 * noise(rng, 3, 14, 1.2) + .00006 * fine, size)
    return c, a, b, .9 + .02 * fine, size


def grit(S, rng, size, tone):
    """El Haouaria stone: a fossil dune, coarse and yellow, full of small holes and bits of shell, laid down in slanting beds."""
    r, s = S['rock'], S['sand']
    bed = noise(rng, 3, 60, .7, 1, .16)
    grain = noise(rng, 90, 480, .15)
    pits = step(1.25, 2.3, noise(rng, 22, 260, .45))
    shell = step(2.55, 3.0, noise(rng, 40, 300, .4, 1, .35))
    c = s.coat(tone, .55, .25)
    c = paint(c, (206, 164, 104), .16 + .15 * noise(rng, 1, 7, 1))
    c = paint(c, (150, 136, 116), .10 + .14 * noise(rng, 2, 16, 1))
    c = shade(c, 1 + .045 * bed, 1 + .05 * grain, 1 - .42 * pits)
    c = paint(c, (240, 232, 214), .55 * shell)
    h = .0010 * bed + .00035 * grain - .0040 * pits
    return c, h, pits, r


def joints(S, rng, size, rows, cuts, slant, bow, tone, gap, edge, uneven, tones):
    dist, who, k, px, py, name = T.blocks(rng, rows, cuts, slant, bow)
    c, h, pits, r = grit(S, rng, size, tone)
    d = dist * size + .0035 * noise(rng, 14, 200, .8)
    lv, warm, tx, ty = (rng.normal(0, 1, k)[who] for _ in range(4))
    bed, soft = 1 - step(0, gap, d), 1 - step(0, edge, d + .35 * edge * noise(rng, 12, 90, .8))
    chip = step(1.0, 2.2, noise(rng, 9, 60, .9)) * (1 - step(0, edge * 2.2, d))
    H = h - .5 * edge * soft ** 2 - .5 * edge * chip - .014 * bed + uneven * (.5 * lv + .8 * (tx * px + ty * py) + .5 * noise(rng, 3, 22, 1))
    a, b = slopes(H, size)
    c = shade(c, np.exp(tones * lv), 1 - .55 * bed, 1 - .10 * soft)
    c = c * (1 + .05 * warm[..., None] * np.array([1, .1, -1.3]))
    T.STONES.append(name)
    return c, a + .35 * r.sx, b + .35 * r.sy, np.clip(1 - .75 * bed - .25 * soft - .45 * pits, 0, 1), size


def masonry(S, rng):  # its name in the viewer; here the paving of quays and streets: worn slabs, wide sandy joints
    return joints(S, rng, 4.8, [1, 1.25, .85, 1.1, .95], [4, 3, 5, 4, 4], .05, .006, (196, 178, 146), .016, .034, .009, .10)


def ashlar(S, rng):  # big squared blocks of El Haouaria stone
    return joints(S, rng, 5.2, [1, .92, 1.08, 1, .9, 1.02], [4, 3, 4, 5, 4, 3], .012, .0016, (204, 176, 128), .006, .024, .008, .085)


def plaster(S, rng):  # lime stucco over sandstone, laid on with a trowel, washed many times
    size, s = 3.4, S['sand']
    big, mid = noise(rng, 1, 5, 1.2), noise(rng, 5, 34, 1.2)
    trowel = warp(noise(rng, 3, 26, 1.3, 1, .4), 12 * noise(rng, 1, 3), 16 * noise(rng, 1, 3))
    ridge = step(1.2, 2.2, np.abs(trowel))
    crack = cracks(rng, 7, .0011, 2, 30, 50) * step(.4, 1.5, noise(rng, 1, 6))
    c = s.coat((214, 208, 194), .26, .2)
    c = paint(c, (226, 214, 188), .2 + .2 * big)
    c = paint(c, (186, 176, 158), .10 + .14 * mid)
    run = step(.7, 2.4, noise(rng, 6, 70, .9, 1, .05)) * step(-.4, 1, noise(rng, 1, 4))
    c = shade(c, 1 + .009 * trowel, 1 - .09 * run, 1 - .30 * crack)
    a, b = slopes(.0030 * big + .0026 * mid + .0006 * trowel + .0003 * ridge - .0012 * crack, size)
    return c, a + .16 * s.sx, b + .16 * s.sy, .9 - .5 * crack + .04 * trowel, size


def cedar(S, rng):  # its name in the viewer; beams and boards cut with an adze: shallow scoops across the grain
    c, a, b, hollow, size = T.cedar(S, rng)
    d1, d2, who = cells(rng.random((260, 2)), (1, 3.2))
    scoop = np.clip(d2 - d1, 0, .06) / .06
    lv = rng.normal(0, 1, 260)[who]
    x, y = slopes(.0016 * scoop + .0008 * lv * scoop, size)
    grey = c.mean(2, keepdims=True)
    c = grey + (c - grey) * .55
    c = c / c.mean() * .40
    return shade(c, 1 + .05 * lv * scoop), a + x, b + y, hollow, size


def earth(S, rng):  # beaten earth of streets and slipways: clayey sand with crushed shell and bits of pot
    size, s, g = 3.0, S['sand'], S['gravel']
    k = step(-.2, 1.3, noise(rng, 2, 12, 1))
    c = s.coat((190, 168, 134), .7, .35)
    c = shade(c, 1 + (np.clip(np.exp(g.lum * 1.4), .3, 3) - 1) * .5 * k)
    c = paint(c, (208, 190, 158), .20 + .18 * noise(rng, 1, 5))
    shell = step(2.5, 3.0, noise(rng, 40, 300, .4))
    pot = step(2.75, 3.1, noise(rng, 26, 200, .5))
    c = paint(c, (238, 230, 212), .7 * shell)
    c = paint(c, (176, 92, 58), .7 * pot)
    a, b = slopes(.004 * noise(rng, 2, 16, 1.1) + .0016 * shell + .0024 * pot, size)
    return c, a + .5 * s.sx + .7 * k * g.sx, b + .5 * s.sy + .7 * k * g.sy, s.h, size


def rock(S, rng):  # not used here: the viewer finds the first ten by their place in the list
    return np.full((N, N, 3), .3), np.zeros((N, N)), np.zeros((N, N)), .9 + .01 * V, 1.0


def cloth(S, rng):  # plain weave of linen and wool, with thick and thin threads
    size, k = .8, 150
    x, y = np.sin(2 * np.pi * U * k), np.sin(2 * np.pi * V * k)
    over = np.where((np.floor(U * k * 2) + np.floor(V * k * 2)) % 2 > 0, np.abs(x), np.abs(y))
    slub = noise(rng, 20, 300, .5, 1, .08) + noise(rng, 20, 300, .5, .08, 1)
    c = np.ones((N, N, 3)) * .72 * (1 + .12 * (over - .6) + .05 * slub + .03 * noise(rng, 2, 16, 1))[..., None]
    a, b = slopes(.00026 * over + .00012 * slub + .0011 * noise(rng, 2, 10), size)
    return c, a, b, over, size


def africanum(S, rng):  # Carthage's own way of building: tall stone uprights, small stones in clay between them
    size, n = 4.2, 4
    c, h, pits, r = grit(S, rng, size, (204, 176, 128))
    u = (U * n + .022 * noise(rng, 1, 9)) % 1
    pier = 1 - step(.135, .15, np.minimum(u, 1 - u) + .008 * noise(rng, 6, 50, 1))
    v = (V * 5 + .5 * (np.floor(U * n + .5) % 2) + .03 * noise(rng, 2, 9)) % 1  # uprights made of standing and lying blocks
    cut = (1 - step(0, .012, np.minimum(v, 1 - v))) * pier
    pts = rng.random((950, 2))
    d1, d2, who = cells(pts, (1, 1.5))
    e = warp(d2 - d1, 5 * noise(rng, 5, 30, 1), 5 * noise(rng, 5, 30, 1))
    lv, warm = rng.normal(0, 1, 950)[who], rng.normal(0, 1, 950)[who]
    stone = step(.002, .011, e)
    clay = S['sand'].coat((196, 170, 132), .6, .4)
    small = shade(c, np.exp(.12 * lv)) * (1 + .08 * warm[..., None] * np.array([1, .1, -1.2]))
    fill = clay + (small - clay) * (stone * .9)[..., None]
    c = fill + (c - fill) * pier[..., None]
    side = 1 - step(0, .02, np.abs(np.minimum(u, 1 - u) - .142))
    c = shade(c, 1 - .5 * cut, 1 - .35 * side)
    a, b = slopes(h + (1 - pier) * (.020 * stone + .006 * lv * stone - .016) - .014 * cut, size)
    return c, np.clip(a, -1, 1) + .3 * r.sx, np.clip(b, -1, 1) + .3 * r.sy, np.clip(1 - .7 * cut - .5 * side - .55 * (1 - pier) * (1 - stone), 0, 1), size


def pavimentum(S, rng):  # the Punic floor: lime mortar red with crushed pottery, small white marble chips set in it, rubbed smooth
    size = 1.5
    c = np.ones((N, N, 3)) * (np.array((168, 84, 60)) / 255.) ** 2.2
    c = c * (1 + .10 * noise(rng, 1, 7, 1) + .05 * noise(rng, 60, 400, .3))[..., None]
    c = paint(c, (196, 112, 78), .8 * step(1.5, 2.4, noise(rng, 40, 300, .4)))
    c = paint(c, (120, 56, 42), .7 * step(1.9, 2.6, noise(rng, 50, 340, .4)))
    m = 15
    gx, gy = np.meshgrid(np.arange(m), np.arange(m))
    pts = (np.stack([gx.ravel() + .5, gy.ravel() + .5], 1) + rng.uniform(-.24, .24, (m * m, 2))) / m
    d1, _, who = cells(pts, (1, 1))
    du, dv = (U - pts[who, 0] + .5) % 1 - .5, (V - pts[who, 1] + .5) % 1 - .5
    t = rng.uniform(0, 3.14, m * m)[who]
    q = np.maximum(np.abs(du * np.cos(t) + dv * np.sin(t)), np.abs(dv * np.cos(t) - du * np.sin(t)) * rng.uniform(.8, 1.3, m * m)[who]) * size
    chip = 1 - step(.0085, .0105, q + .0009 * noise(rng, 30, 200, .6))
    rim = (1 - step(.0105, .0135, q)) * (1 - chip)
    c = paint(c, (236, 230, 216), chip * (.86 + .08 * rng.normal(0, 1, m * m)[who]))
    c = shade(c, 1 - .30 * rim, 1 - .35 * cracks(rng, 4, .0011) * step(.5, 1.5, noise(rng, 1, 5)))
    a, b = slopes(.0005 * chip - .0006 * rim + .0014 * noise(rng, 2, 14, 1.1) + .00015 * noise(rng, 60, 400, .3), size)
    return c, a, b, 1 - .3 * rim, size


def strakes(S, rng):  # the side of a ship: planks edge to edge, tarred seams, the ends of pegs and copper nails
    size, rows, w = 2.4, 12, S['wood']
    p = np.floor(V * rows).astype(int) % rows
    f = V * rows - np.floor(V * rows)
    turn = np.zeros((N, N), int)
    ox, oy = rng.integers(0, N, rows)[p], rng.integers(0, N, rows)[p]
    c = w.coat((176, 134, 92), 1.2, .5)
    c = np.stack([T.moved(c[..., i], ox, oy, turn) for i in range(3)], 2)
    c = c / c.mean() * .36 * (1 + .05 * noise(rng, 2, 22, 1, .2, 1))[..., None]
    d = np.minimum(f, 1 - f) * size / rows
    butt = np.abs((U - rng.random(rows)[p] + .5) % 1 - .5) * size
    seam = np.maximum(1 - step(.0016, .0052, d + .0008 * noise(rng, 20, 200, .7)), 1 - step(.0012, .0040, butt))
    x = (U * 16 + .5 * (p % 2)) % 1 - .5
    nail = np.hypot(x * size / 16, (np.abs(f - .5) - .30) * size / rows)
    peg = 1 - step(.0065, .0085, nail)
    ring = (1 - step(.0085, .0130, nail)) * (1 - peg)
    c = shade(c, np.exp(.10 * rng.normal(0, 1, rows)[p]), 1 - .72 * seam, 1 - .28 * ring, 1 - .25 * peg)
    weed = step(.6, 2.2, noise(rng, 2, 40, 1, .15, 1))
    c = shade(c, 1 - .14 * weed)
    a, b = slopes(-.0050 * seam - .0012 * (1 - step(0, .02, d)) + .0010 * peg - .0008 * ring + .0014 * noise(rng, 3, 60, 1, .2, 1), size)
    return c, a + .4 * T.moved(w.sx, ox, oy, turn), b + .4 * T.moved(w.sy, ox, oy, turn), 1 - .75 * seam - .2 * ring, size


KINDS = [limestone, polished, masonry, ashlar, plaster, mudbrick, cedar, earth, steppe, rock, cloth, africanum, pavimentum, strakes]  # the viewer knows the first ten by their place


def main():
    os.makedirs(OUT, exist_ok=True)
    tar = T.scans()

    def scan(name, *more, **kw):
        return T.Scan(tar, name + '_2k_jpg', name + '_diff_2k.jpg', name + '_nor_2k.jpg', *more, **kw)
    S = {'rock': scan('rock_05', marks=[(.645, .385, .07), (.94, .585, .09), (.07, .79, .10), (.30, .805, .06), (.46, .815, .07), (.70, .41, .05)]),
         'sand': scan('sandstone_cracks'), 'straw': scan('forrest_ground_03'), 'gravel': scan('aerial_grass_rock', 24), 'bark': scan('bark_brown_02', 80),
         'wood': T.Scan(tar, 'Wood027_2K-JPG', 'Wood027_2K_Color.jpg', 'Wood027_2K_Normal.jpg')}
    n = len(KINDS)
    col, form, meta = np.zeros((N * n, N, 3), np.uint8), np.zeros((3, N * n, N), np.uint8), []
    for i, fn in enumerate(KINDS):
        c, sx, sy, hollow, size = fn(S, np.random.default_rng(814 + i))
        s, c = slice(i * N, (i + 1) * N), np.clip(c, 0, 1)
        col[s] = c ** (1 / 2.2) * 255 + .5
        lo, hi = np.percentile(hollow, [1, 99])
        if fn in (limestone, polished, plaster):  # shallow hollows catch little dirt
            lo = lo - 1.2 * (hi - lo)
        for k, a in enumerate((sx * .5 + .5, sy * .5 + .5, (hollow - lo) / (hi - lo + 1e-9))):
            form[k, s] = np.clip(a, 0, 1) * 255 + .5
        meta.append({'name': fn.__name__, 'size': size, 'mean': [round(float(v), 4) for v in c.mean((0, 1))]})
        print(fn.__name__, meta[-1], 'slope', round(float(sx.std()), 3), flush=True)
    Image.fromarray(col).save(os.path.join(OUT, 'colour.webp'), quality=78, method=5)
    for k, name in enumerate(('slope-x', 'slope-y', 'hollow')):
        Image.fromarray(form[k]).save(os.path.join(OUT, name + '.webp'), quality=(66, 66, 42)[k], method=5)
    Image.fromarray(np.concatenate(T.STONES).astype(np.uint8)).save(os.path.join(OUT, 'stones.webp'), lossless=True, method=6)
    with open(os.path.join(OUT, 'surfaces.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'_doc': 'Written by tools/places/carthage/surfaces.py. Do not edit.', 'px': N, 'layers': meta}, fh, indent=1)
        fh.write('\n')
    if len(sys.argv) > 1:  # a look at them, lit from the upper left
        L = np.array([-.55, .55, .63])
        sheet = Image.new('RGB', (5 * 400, 3 * 400))
        for i in range(n):
            s = slice(i * N, (i + 1) * N)
            x, y = form[0, s] / 127.5 - 1, form[1, s] / 127.5 - 1
            k = np.clip((-x * L[0] - y * L[1] + L[2]) / np.sqrt(1 + x * x + y * y), 0, 1)[..., None]
            im = Image.fromarray((np.clip((col[s] / 255.) ** 2.2 * k * 1.9, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
            sheet.paste(im.resize((396, 396), Image.LANCZOS), (i % 5 * 400, i // 5 * 400))
        sheet.save(sys.argv[1], quality=90)


if __name__ == '__main__':
    main()
