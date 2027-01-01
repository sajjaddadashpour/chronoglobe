"""The surfaces of Chang'an: rammed loess in thin layers, grey brick and tile, painted wood, yellow dust of the streets, plain silk.

    python tools/places/changan/surfaces.py [picture to look at]      # numpy, pillow

Writes public/places/changan/surfaces/*.webp and surfaces.json, in the format of tools/places/textures.py. The viewer takes them in
place of the shared set, because site.json says so ("surfaces" under "view").
The grain comes from the CC0 scans that textures.py downloads and checks (Poly Haven, ambientCG). None shows Xi'an, and no picture of a
find was used: colours follow what the reports say (yellow earth, grey brick and tile); joints, layers and weave are drawn here.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import textures as T  # noqa: E402
from textures import N, U, V, cells, cracks, limestone, noise, paint, shade, slopes, step, warp  # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'changan', 'surfaces')
LOESS = (196, 162, 112)


def polished(S, rng):  # metal, glazed ware, stones: nearly even
    size = 1.0
    fine = noise(rng, 60, 400, .3, 1, .3)
    c = np.ones((N, N, 3)) * .8 * (1 + .035 * noise(rng, 2, 20, 1) + .02 * fine)[..., None]
    a, b = slopes(.0016 * noise(rng, 3, 14, 1.2) + .00006 * fine, size)
    return c, a, b, .9 + .02 * fine, size


def grey(S, rng, spread=.3):
    """Fired grey clay: even, a little sandy, with paler lime and darker smoke."""
    c = S['sand'].coat((142, 142, 138), spread, .12)
    c = paint(c, (168, 166, 156), .16 + .16 * noise(rng, 1, 7, 1))
    c = paint(c, (104, 106, 106), .10 + .16 * noise(rng, 2, 14, 1))
    pit = step(1.8, 2.8, noise(rng, 40, 300, .4))
    return shade(c, 1 - .3 * pit), pit


def masonry(S, rng):  # its name in the viewer; here floors of square grey bricks, 34 cm, with yellow dust in the joints
    size, n = 2.72, 8
    x, y = U * n + .012 * noise(rng, 3, 20), V * n + .012 * noise(rng, 3, 20)
    i, j = np.floor(x).astype(int) % n, np.floor(y).astype(int) % n
    d = np.minimum(np.minimum(x % 1, 1 - x % 1), np.minimum(y % 1, 1 - y % 1)) * size / n + .002 * noise(rng, 14, 200, .8)
    lv, tx, ty = (rng.normal(0, 1, (n, n))[j, i] for _ in range(3))
    c, pit = grey(S, rng)
    gap, soft = 1 - step(.002, .006, d), 1 - step(0, .024, d)
    worn = step(-.4, 1.6, noise(rng, 2, 14, 1))
    c = shade(c, np.exp(.10 * lv), 1 - .12 * soft)
    c = paint(c, LOESS, .75 * gap + .16 * soft + .10 * worn)
    H = -.008 * gap - .005 * soft ** 2 + .003 * lv + .004 * (tx * (x % 1 - .5) + ty * (y % 1 - .5)) - .002 * pit
    a, b = slopes(H, size)
    T.STONES.append((j * n + i) * 6 + 4)
    return c, a + .25 * S['sand'].sx, b + .25 * S['sand'].sy, 1 - .7 * gap - .2 * soft, size


def ashlar(S, rng):  # its name in the viewer; here grey bricks of 34 by 6 cm, laid without much mortar
    size, rows, cols = 2.04, 32, 6
    y = V * rows + .10 * noise(rng, 2, 7)
    r = np.floor(y).astype(int) % rows
    x = U * cols + .5 * (r % 2) + .03 * noise(rng, 3, 20)
    k = np.floor(x).astype(int) % cols
    d = np.minimum(np.minimum(x % 1, 1 - x % 1) * size / cols, np.minimum(y % 1, 1 - y % 1) * size / rows) + .0016 * noise(rng, 14, 200, .8)
    lv, out = rng.normal(0, 1, (rows, cols))[r, k], rng.normal(0, 1, (rows, cols))[r, k]
    c, pit = grey(S, rng)
    gap, soft = 1 - step(.0012, .0042, d), 1 - step(0, .012, d)
    chip = step(1.2, 2.2, noise(rng, 12, 80, .9)) * (1 - step(0, .03, d))
    c = shade(c, np.exp(.13 * lv), 1 - .5 * gap, 1 - .1 * soft)
    c = paint(c, LOESS, .35 * gap + .12 * step(.4, 2, noise(rng, 2, 18, 1)))
    a, b = slopes(-.006 * gap - .003 * soft ** 2 - .008 * chip + .0022 * out - .0015 * pit, size)
    T.STONES.append((r * cols + k) * 6 + 4)
    return c, a + .22 * S['sand'].sx, b + .22 * S['sand'].sy, np.clip(1 - .7 * gap - .2 * soft - .3 * chip, 0, 1), size


def plaster(S, rng):  # lime wash over clay and chopped straw
    size, s = 3.4, S['sand']
    big, mid = noise(rng, 1, 5, 1.2), noise(rng, 5, 34, 1.2)
    trowel = warp(noise(rng, 3, 26, 1.3, 1, .4), 12 * noise(rng, 1, 3), 16 * noise(rng, 1, 3))
    crack = cracks(rng, 9, .0011, 2, 30, 50) * step(.2, 1.4, noise(rng, 1, 6))
    straw = step(2.4, 3.0, noise(rng, 70, 300, .3, 1, .14)) + step(2.4, 3.0, noise(rng, 70, 300, .3, .14, 1))
    c = s.coat((222, 214, 196), .24, .2)
    c = paint(c, (232, 222, 200), .2 + .2 * big)
    c = paint(c, (196, 178, 146), .12 + .14 * mid + .2 * straw)
    run = step(.7, 2.4, noise(rng, 6, 70, .9, 1, .05)) * step(-.4, 1, noise(rng, 1, 4))
    c = shade(c, 1 + .010 * trowel, 1 - .08 * run, 1 - .30 * crack)
    a, b = slopes(.0032 * big + .0028 * mid + .0008 * trowel - .0014 * crack + .0004 * straw, size)
    return c, a + .18 * s.sx, b + .18 * s.sy, .9 - .5 * crack + .04 * trowel, size


def mudbrick(S, rng):  # its name in the viewer; here rammed earth: layers a hand's breadth high, dimpled by the rammer, with the marks of the boards
    size, rows, s = 3.2, 32, S['sand']
    y = V * rows + .30 * noise(rng, 2, 8) + .08 * noise(rng, 6, 40, 1)
    r, f = np.floor(y).astype(int) % rows, y % 1
    lv = rng.normal(0, 1, rows)[r]
    seam = 1 - step(0, .16, np.minimum(f, 1 - f) + .05 * noise(rng, 20, 160, .8))
    lift = np.abs((V * 8 / 3 + .01 * noise(rng, 2, 9)) % 1 - .5)  # where one lift of boards ended
    line = 1 - step(0, .012, lift)
    c = s.coat(LOESS, .55, .3)
    c = shade(c, np.exp(.065 * lv), 1 - .16 * seam, 1 - .18 * line)
    c = paint(c, (222, 192, 142), .16 + .18 * noise(rng, 1, 6) + .10 * (f - .5))
    c = paint(c, (160, 122, 80), .10 + .14 * noise(rng, 2, 20, 1))
    lime = step(2.5, 3.1, noise(rng, 30, 240, .4))
    c = paint(c, (232, 222, 204), .5 * lime)
    hole = step(2.0, 2.7, noise(rng, 14, 120, .5))
    fall = step(.5, 2.0, noise(rng, 2, 16, 1.1))
    a, b = slopes(-.0060 * seam - .006 * line + .0016 * lv - .010 * hole + .008 * noise(rng, 3, 24, 1.1) - .010 * fall, size)
    return shade(c, 1 - .35 * hole, 1 - .06 * fall), a + .45 * s.sx, b + .45 * s.sy, np.clip(1 - .4 * seam - .5 * hole - .3 * line, 0, 1), size


def cedar(S, rng):  # its name in the viewer; beams and boards, dressed with the adze
    c, a, b, hollow, size = T.cedar(S, rng)
    d1, d2, who = cells(rng.random((260, 2)), (1, 3.2))
    scoop = np.clip(d2 - d1, 0, .06) / .06
    lv = rng.normal(0, 1, 260)[who]
    x, y = slopes(.0014 * scoop + .0007 * lv * scoop, size)
    g = c.mean(2, keepdims=True)
    c = g + (c - g) * .6
    c = c / c.mean() * .40
    return shade(c, 1 + .05 * lv * scoop), a + x, b + y, hollow, size


def earth(S, rng):  # the street: yellow dust over trodden loess, crumbs of brick and tile, straw and dung
    size, s, g = 3.0, S['sand'], S['gravel']
    k = step(.0, 1.6, noise(rng, 2, 12, 1))
    c = s.coat((198, 168, 122), .6, .3)
    c = shade(c, 1 + (np.clip(np.exp(g.lum * 1.2), .4, 2.4) - 1) * .32 * k)
    c = paint(c, (218, 192, 146), .22 + .2 * noise(rng, 1, 5))
    c = paint(c, (150, 118, 80), .12 + .16 * noise(rng, 2, 18, 1))
    straw = step(2.5, 3.1, noise(rng, 60, 300, .3, 1, .12)) + step(2.5, 3.1, noise(rng, 60, 300, .3, .12, 1))
    tile = step(2.75, 3.15, noise(rng, 26, 200, .5))
    c = paint(c, (222, 198, 140), .5 * straw)
    c = paint(c, (122, 122, 120), .75 * tile)
    foot = np.minimum(noise(rng, 14, 40, .8), 0)
    a, b = slopes(.004 * noise(rng, 2, 16, 1.1) + .0028 * foot + .0022 * tile + .0006 * straw, size)
    return c, a + .45 * s.sx + .4 * k * g.sx, b + .45 * s.sy + .4 * k * g.sy, s.h, size


def steppe(S, rng):  # fields and rough grass of the plain
    size, d, g = 6.0, S['straw'], S['gravel']
    big, mid = noise(rng, 1, 6, 1), noise(rng, 5, 40, 1)
    c = d.coat((172, 156, 104), 1.0, .6)
    c = paint(c, (198, 172, 122), .25 + .3 * big)
    c = shade(c, np.clip(np.exp(g.lum * .8), .4, 2.2))
    c = paint(c, (122, 130, 72), .6 * step(-.2, 1.5, mid))
    c = shade(c, np.clip(np.exp(d.lum * .6), .5, 1.8))
    a, b = slopes(.012 * mid + .02 * big, size)
    return c, a + .7 * d.sx + .5 * g.sx, b + .7 * d.sy + .5 * g.sy, d.h, size


def rock(S, rng):  # not used here: the viewer finds the first ten by their place in the list
    return np.full((N, N, 3), .3), np.zeros((N, N)), np.zeros((N, N)), .9 + .01 * V, 1.0


def cloth(S, rng):  # plain weave of hemp, wool and raw silk, with thick and thin threads
    size, k = .8, 150
    x, y = np.sin(2 * np.pi * U * k), np.sin(2 * np.pi * V * k)
    over = np.where((np.floor(U * k * 2) + np.floor(V * k * 2)) % 2 > 0, np.abs(x), np.abs(y))
    slub = noise(rng, 20, 300, .5, 1, .08) + noise(rng, 20, 300, .5, .08, 1)
    c = np.ones((N, N, 3)) * .72 * (1 + .12 * (over - .6) + .05 * slub + .03 * noise(rng, 2, 16, 1))[..., None]
    a, b = slopes(.00026 * over + .00012 * slub + .0011 * noise(rng, 2, 10), size)
    return c, a, b, over, size


def rooftile(S, rng):  # grey roof tile: smooth, streaked by rain, with lichen
    size = 1.6
    c, pit = grey(S, rng, .22)
    streak = noise(rng, 4, 60, 1, 1, .25)
    c = shade(c, 1 + .07 * streak)
    lich = step(.9, 2.2, noise(rng, 6, 60, .9)) * step(-.2, 1.4, noise(rng, 1, 6))
    c = paint(c, (150, 148, 112), .45 * lich)
    c = paint(c, (196, 180, 150), .12 * step(.3, 1.8, noise(rng, 2, 12, 1)))
    a, b = slopes(.0010 * noise(rng, 8, 90, 1) - .0010 * pit + .0006 * lich, size)
    return c, a + .14 * S['sand'].sx, b + .14 * S['sand'].sy, 1 - .25 * pit, size


def lacquer(S, rng):  # painted wood: thin mineral paint over the grain, rubbed through and cracked along the wood
    size, w = 1.4, S['wood']
    grain = noise(rng, 20, 300, .8, .06, 1)
    split = step(2.0, 2.9, noise(rng, 14, 160, .6, .05, 1)) * step(-.2, 1.2, noise(rng, 1, 6))
    rub = step(1.0, 2.4, noise(rng, 4, 60, .9, .4, 1))
    c = np.ones((N, N, 3)) * .62 * (1 + .05 * grain + .05 * noise(rng, 1, 9, 1))[..., None]
    c = paint(c, (150, 128, 104), .22 * rub)
    c = shade(c, 1 - .55 * split)
    a, b = slopes(.0007 * grain - .0035 * split + .0009 * noise(rng, 2, 14, 1.1) - .0006 * rub, size)
    return c, a + .25 * w.sx, b + .25 * w.sy, 1 - .6 * split, size


def silk(S, rng):  # figured silk: round flowers within flowers, small crosses of petals between them, as weavers of the time liked them; the drawing is ours
    size = .6
    c, fig = np.ones((N, N, 3)) * .60, np.zeros((N, N))

    def ring(cx, cy, R, r, n, half, tone, turn=0., pointed=.0):  # n petals whose middles stand r away from the heart
        x, y = (U - cx + .5) % 1 - .5, (V - cy + .5) % 1 - .5
        q, w = np.hypot(x, y) / R, (np.arctan2(y, x) + turn) * n / (2 * np.pi)
        side, out = ((w + .5) % 1 - .5) * 2 * np.pi / n * np.maximum(q, .02), q - r
        d = np.hypot(side / half, out / (half * (1.15 + pointed * step(half, 0, np.abs(side)))))
        for m, k in ((step(1.06, .98, d), .30), (step(.90, .82, d), tone), (step(.50, .40, d), .66 if tone is not CREAM else GOLD), (step(.20, .12, d), CREAM)):
            c[:] = c * (1 - m[..., None]) + np.array(k) * m[..., None]
        fig[:] = np.maximum(fig, step(1.0, .8, d))
    CREAM, GOLD, LEAF = (1., .95, .80), (.96, .74, .40), (.52, .74, .62)
    for cx, cy in ((.25, .25), (.75, .75)):
        ring(cx, cy, .225, .80, 16, .155, LEAF, 0, .5)
        ring(cx, cy, .225, .60, 8, .225, CREAM)
        ring(cx, cy, .225, .33, 8, .125, GOLD, np.pi / 8)
        ring(cx, cy, .225, .12, 6, .085, CREAM)
    for cx, cy in ((.75, .25), (.25, .75)):
        ring(cx, cy, .17, .72, 4, .20, LEAF, np.pi / 4, .9)
        ring(cx, cy, .17, .44, 4, .25, GOLD)
        ring(cx, cy, .17, .14, 4, .12, CREAM, np.pi / 4)
    warp_, weft = np.sin(2 * np.pi * U * 220), np.sin(2 * np.pi * V * 170)
    c *= (1 + .05 * warp_ * (1 - fig) + .06 * weft * fig + .03 * noise(rng, 2, 14, 1))[..., None]
    a, b = slopes(.00022 * fig + .00004 * warp_ * (1 - fig) + .00004 * weft * fig + .0011 * noise(rng, 2, 9), size)
    return c, a, b, .8 + .2 * fig, size


KINDS = [limestone, polished, masonry, ashlar, plaster, mudbrick, cedar, earth, steppe, rock, cloth, rooftile, lacquer, silk]  # the viewer knows the first ten by their place


TONE = {'earth': (.52, .415, .285), 'mudbrick': (.52, .405, .265), 'plaster': (.76, .715, .62), 'cedar': (.50, .345, .245), 'steppe': (.42, .37, .19)}  # the pale yellow earth of the plain; whitewash; plain wood


QUALITY = [78, 66, 66, 42]  # colour, the two slopes, hollows: a place with many large shapes may pack its pictures harder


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
        c, sx, sy, hollow, size = fn(S, np.random.default_rng(677 + i))
        s, c = slice(i * N, (i + 1) * N), np.clip(c, 0, 1)
        if fn.__name__ in TONE:
            t = np.array(TONE[fn.__name__])
            c = np.clip(c.mean(2, keepdims=True) / c.mean() * t * .55 + c * (t / c.mean((0, 1))) * .45, 0, 1)
        col[s] = c ** (1 / 2.2) * 255 + .5
        lo, hi = np.percentile(hollow, [1, 99])
        if fn in (limestone, polished, plaster, lacquer):  # shallow hollows catch little dirt
            lo = lo - 1.2 * (hi - lo)
        for k, a in enumerate((sx * .5 + .5, sy * .5 + .5, (hollow - lo) / (hi - lo + 1e-9))):
            form[k, s] = np.clip(a, 0, 1) * 255 + .5
        meta.append({'name': fn.__name__, 'size': size, 'mean': [round(float(v), 4) for v in c.mean((0, 1))]})
        print(fn.__name__, meta[-1], 'slope', round(float(sx.std()), 3), flush=True)
    Image.fromarray(col).save(os.path.join(OUT, 'colour.webp'), quality=QUALITY[0], method=5)
    for k, name in enumerate(('slope-x', 'slope-y', 'hollow')):
        Image.fromarray(form[k]).save(os.path.join(OUT, name + '.webp'), quality=QUALITY[k + 1], method=5)
    Image.fromarray(np.concatenate(T.STONES).astype(np.uint8)).save(os.path.join(OUT, 'stones.webp'), lossless=True, method=6)
    with open(os.path.join(OUT, 'surfaces.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'_doc': 'Written by tools/places/changan/surfaces.py. Do not edit.', 'px': N, 'layers': meta}, fh, indent=1)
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
