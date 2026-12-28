"""The surfaces of L'Anse aux Meadows: cut sods, peat, heath, trodden floors, slate, clay, beach gravel, adzed boards, bark.

    python tools/places/lanse-aux-meadows/surfaces.py [picture to look at]      # numpy, pillow

Writes public/places/lanse-aux-meadows/surfaces/*.webp and surfaces.json, in the format of tools/places/textures.py. The viewer
takes them in place of the shared set, because site.json says so ("surfaces" under "view").
The grain comes from the CC0 scans that textures.py downloads and checks (Poly Haven, ambientCG). None shows Newfoundland: colours
are moved to what the reports describe, and sods, tool marks, bark and pebbles are drawn here.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import textures as T  # noqa: E402
from textures import N, U, V, cells, cracks, moved, noise, paint, shade, slopes, soft, step, warp  # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'lanse-aux-meadows', 'surfaces')


def limestone(S, rng):  # its name in the viewer; here grey slate and sandstone slabs from the shore, split along the bed
    size, r = 1.4, S['rock']
    leaf = warp(noise(rng, 1, 9, 1.0, 1, .35), 40 * noise(rng, 1, 5), 40 * noise(rng, 1, 5))
    edge = np.floor(leaf * 2.2) / 2.2
    c = r.coat((128, 128, 126), .9, .3)
    c = paint(c, (150, 142, 128), .18 + .16 * noise(rng, 1, 6))
    c = shade(c, 1 + .07 * np.sin(edge * 9), 1 - .35 * cracks(rng, 9, .0022))
    a, b = slopes(.0030 * edge + .0006 * noise(rng, 20, 200, .8), size)
    return c, np.clip(a, -.6, .6) + .55 * r.sx, np.clip(b, -.6, .6) + .55 * r.sy, r.h, size


def polished(S, rng):  # its name in the viewer; here the floor of a hall: sand and peat trodden hard, black with charcoal near the fires
    size, s, g = 2.6, S['sand'], S['gravel']
    c = s.coat((92, 78, 64), .8, .4)
    c = paint(c, (52, 45, 40), .42 + .30 * noise(rng, 1, 7, 1))
    c = paint(c, (132, 116, 94), .5 * step(.9, 2.2, noise(rng, 2, 18, 1)))
    coal = step(2.35, 2.9, noise(rng, 50, 260, .5))
    chip = step(2.5, 3.0, noise(rng, 24, 200, .5, 1, .25)) + step(2.5, 3.0, noise(rng, 24, 200, .5, .25, 1))
    c = paint(c, (24, 22, 21), .8 * coal)
    c = paint(c, (168, 138, 98), .55 * np.clip(chip, 0, 1))
    a, b = slopes(.0040 * noise(rng, 2, 14, 1.1) + .0008 * chip + .0006 * noise(rng, 30, 200, .8), size)
    return c, a + .5 * s.sx + .16 * g.sx, b + .5 * s.sy + .16 * g.sy, .8 + .2 * T.norm(s.h).clip(-1, 1), size


def blank(S, rng):  # not used here: the viewer finds the layers by their place in the list
    return np.full((N, N, 3), .3), np.zeros((N, N)), np.zeros((N, N)), .9 + .01 * V, 1.0


def masonry(S, rng):
    return blank(S, rng)


def ashlar(S, rng):
    return blank(S, rng)


def plaster(S, rng):  # its name in the viewer; here clay tempered with sand, smoothed with wet hands and baked by the fire
    size, s = 1.6, S['sand']
    arcs = warp(noise(rng, 6, 26, 1.1, 1, .4), 50 * noise(rng, 1, 5), 50 * noise(rng, 1, 5))
    ck = cracks(rng, 26, .0034, 2, 40, 18)
    c = s.coat((150, 126, 104), .8, .5)
    c = paint(c, (168, 98, 66), np.clip(.20 + .28 * noise(rng, 1, 5, 1), 0, .7))
    c = shade(c, 1 - .55 * ck, 1 + .05 * arcs)
    a, b = slopes(.0035 * noise(rng, 1, 6, 1.2) + .0011 * arcs - .003 * ck, size)
    return c, a + .5 * s.sx, b + .5 * s.sy, np.clip(1 - .6 * ck, 0, 1), size


def mudbrick(S, rng):  # its name in the viewer; here the beach: rolled pebbles in coarse sand
    size, s = 1.5, S['sand']
    d1, d2, who = cells(rng.random((900, 2)))
    e = warp(d2 - d1, 2 * noise(rng, 3, 14), 2 * noise(rng, 3, 14))
    small = rng.random(900)[who]
    keep = step(.30, .36, small)
    dome = step(.004, .026, soft(e, 4)) * keep
    tones = np.array([(118, 116, 114), (92, 92, 94), (146, 138, 126), (128, 108, 94), (160, 156, 150), (78, 80, 84)])[rng.integers(0, 6, 900)][who]
    grit = noise(rng, 90, 420, .3)
    c = shade(s.coat((122, 110, 94), .8, .4), 1 + .13 * grit)
    k = dome[..., None]
    c = c * (1 - k) + (tones / 255.) ** 2.2 * np.exp(.6 * s.lum)[..., None] * k
    c = shade(c, .62 + .38 * np.where(keep > .5, step(.0, .012, e), 1))
    a, b = slopes(.011 * np.sqrt(dome + 1e-4) + .0008 * grit * (1 - dome), size)
    return c, np.clip(a, -1, 1), np.clip(b, -1, 1), np.where(keep > .5, .45 + .55 * step(0, .014, e), .75), size


def wood(S, rng, planks, rgb, tool):
    """Boards split from the log and dressed with an adze: long fibres, and a row of shallow scoops."""
    size, w = 1.5, S['wood']
    p = np.floor(V * planks).astype(int)
    f = V * planks - p
    ox, oy = rng.integers(0, N, planks)[p], rng.integers(0, N, planks)[p]
    c = w.coat(rgb, 1.3, .5)
    c = np.stack([moved(c[..., i], ox, oy, 0 * p) for i in range(3)], 2)
    e = np.minimum(f, 1 - f) * size / planks
    wav = .0035 * noise(rng, 2, 9, 1)
    gap, round_ = 1 - step(.0008, .005, e + wav * .3), 1 - step(0, .014, e)
    row = (U * 15 + rng.random(planks)[p] + .25 * noise(rng, 2, 12)) % 1
    scoop = np.sin(row * np.pi) * step(-.6, .6, noise(rng, 1, 6))
    c = paint(c, (128, 122, 112), np.clip(.22 + .20 * noise(rng, 2, 20, .9, 6, 1), 0, .6))
    c = shade(c, np.exp(.15 * rng.normal(0, 1, planks)[p]), 1 - .8 * gap, 1 + .06 * (scoop - .5), 1 - .4 * step(2.1, 2.7, noise(rng, 6, 200, .6, 14, 1)))
    a, b = slopes(-.005 * gap - .003 * round_ + tool * scoop + .0005 * noise(rng, 6, 200, .7, 9, 1), size)
    return c, a + moved(w.sx, ox, oy, 0 * p), b + moved(w.sy, ox, oy, 0 * p), 1 - .7 * gap - .2 * round_, size


def cedar(S, rng):  # its name in the viewer; here boards of fir and larch
    return wood(S, rng, 6, (164, 128, 88), .0011)


def earth(S, rng):  # peat and sand, laid bare by feet and spades
    size, s, g, d = 3.0, S['sand'], S['gravel'], S['straw']
    c = s.coat((104, 84, 64), .9, .4)
    c = paint(c, (64, 50, 40), .40 + .24 * noise(rng, 1, 9, 1))
    k = step(-.1, 1.4, noise(rng, 2, 12, 1))
    c = shade(c, np.clip(np.exp(g.lum * .9 * k), .4, 2.2), np.clip(np.exp(d.lum * .5), .5, 1.6))
    c = paint(c, (150, 136, 108), .4 * step(2.2, 2.9, noise(rng, 40, 300, .5, 1, .2)))
    a, b = slopes(.007 * noise(rng, 2, 18, 1.1), size)
    return c, a + .5 * s.sx + .7 * k * g.sx, b + .5 * s.sy + .7 * k * g.sy, s.h, size


def steppe(S, rng):  # its name in the viewer; here the heath and meadow of early September: sedge going yellow, crowberry, moss, bilberry red
    size, d, g = 5.0, S['straw'], S['gravel']
    big, mid = noise(rng, 1, 6, 1), noise(rng, 5, 40, 1)
    blades = noise(rng, 40, 380, .35, 1, .22) + noise(rng, 40, 380, .35, .5, 1)
    c = d.coat((118, 116, 66), 1.0, .5)
    c = paint(c, (84, 96, 48), np.clip(.38 + .28 * big, 0, .85))
    c = paint(c, (150, 132, 78), .55 * step(.2, 1.8, mid))
    c = paint(c, (44, 58, 34), .75 * step(.9, 2.0, noise(rng, 4, 26, 1)))  # crowberry
    c = paint(c, (116, 58, 40), .50 * step(1.3, 2.4, noise(rng, 6, 40, .9)))  # bilberry leaves turning
    c = shade(c, np.clip(np.exp(g.lum * .55), .5, 1.8), np.clip(1 + .13 * blades, .4, 1.8))
    a, b = slopes(.014 * mid + .02 * big + .0016 * blades, size)
    return c, a + .6 * d.sx + .5 * g.sx, b + .6 * d.sy + .5 * g.sy, d.h, size


def rock(S, rng):  # the dark sandstone and slate of the shore and islands, with grey and orange lichen
    c, a, b, h, size = T.rock(S, rng)
    lum = (c @ [.3, .5, .2])[..., None]
    c = (.35 * c + .65 * lum * np.array([1., .99, .96])) * .62
    lich = step(1.1, 1.9, noise(rng, 6, 90, .8))
    c = paint(c, (168, 170, 158), .55 * lich)
    c = paint(c, (178, 128, 56), .5 * step(2.1, 2.8, noise(rng, 6, 90, .8)))
    return c, .55 * a, .55 * b, h, size


def cloth(S, rng):  # wool in 2/2 twill, the common cloth of the North Atlantic
    size, k = .8, 128
    iu, iv = np.floor(U * k).astype(int), np.floor(V * k).astype(int)
    fu, fv = U * k - iu, V * k - iv
    up = ((iu + iv) % 4) < 2
    over = np.where(up, np.sin(fu * np.pi), np.sin(fv * np.pi)) ** .6
    fuzz = noise(rng, 60, 420, .3)
    slub = noise(rng, 20, 300, .5, 1, .08) + noise(rng, 20, 300, .5, .08, 1)
    c = np.ones((N, N, 3)) * .70 * (1 + .16 * (over - .6) + .04 * slub + .05 * fuzz)[..., None]
    a, b = slopes(.00035 * over + .00012 * slub + .00008 * fuzz + .0008 * noise(rng, 2, 10), size)
    return c, a, b, over, size


def sod(S, rng):  # a wall of cut turf: sods laid flat in courses, roots and dead grass hanging out of every joint
    size, rows, cols, s, d = 2.4, 22, 5, S['sand'], S['straw']
    sag = .55 * noise(rng, 1, 5, 1.2) + .20 * noise(rng, 5, 22, 1)
    q = (V * rows + .42 * sag) % rows
    r = np.floor(q).astype(int)
    p = (U * cols + rng.random(rows)[r] + .05 * noise(rng, 3, 20)) % cols
    k = np.floor(p).astype(int)
    fx, fy = p - k, q - r
    e = np.minimum(np.minimum(fx, 1 - fx) * size / cols * .8, np.minimum(fy, 1 - fy) * size / rows)
    e = e + .006 * noise(rng, 16, 140, .8)
    body = step(.0, .030, e)
    lv, warm, out = (rng.normal(0, 1, (rows, cols))[r, k] for _ in range(3))
    c = s.coat((78, 60, 45), .9, .5)
    c = paint(c, (108, 86, 62), np.clip(.30 + .25 * warm, 0, .8))
    c = paint(c, (50, 39, 32), np.clip(.25 - .25 * lv, 0, .8))
    root = step(1.3, 2.3, noise(rng, 50, 400, .3, 1, .13) * .8 + .5 * noise(rng, 20, 200, .4, .3, 1))
    c = paint(c, (146, 124, 84), .60 * root)
    mat = np.exp(-(((fy - .80) / .16) ** 2))  # the old grass side of each sod, pressed flat
    hang = step(-.3, 1.2, noise(rng, 60, 400, .25, 1, .22))
    c = paint(c, (150, 134, 86), .66 * mat * (.35 + .65 * hang))
    c = paint(c, (78, 92, 44), .55 * step(1.0, 1.9, noise(rng, 3, 30, .9)) * (.4 + .6 * mat))  # it goes on growing here and there
    c = shade(c, np.clip(np.exp(d.lum * .45), .5, 1.6), .34 + .66 * body)
    a, b = slopes(.020 * body + .010 * out * body + .006 * noise(rng, 6, 60, .9) + .0035 * mat * hang + .0020 * root, size)
    return c, np.clip(a, -.95, .95) + .4 * s.sx, np.clip(b, -.95, .95) + .4 * s.sy, .25 + .75 * body, size


def birch(S, rng):  # sheets of birch bark, white side out, sewn or laid like shingles; brown inside where they curl
    size, w = 1.8, S['wood']
    d1 = (V * 3 + .05 * noise(rng, 1, 5)) % 3
    r = np.floor(d1).astype(int)
    f = d1 - r
    p = (U * 2 + rng.random(4)[r] + .02 * noise(rng, 2, 9)) % 2
    k = np.floor(p).astype(int)
    lv = rng.normal(0, 1, (4, 3))[r, k]
    lap = np.minimum(f * size / 3, (p - k) * size / 2)
    c = np.ones((N, N, 3)) * (np.array((206, 192, 168)) / 255.) ** 2.2
    c = paint(c, (182, 144, 108), np.clip(.32 + .30 * lv + .16 * noise(rng, 2, 14), 0, .85))
    dash = step(1.9, 2.5, noise(rng, 26, 300, .35, 7, 1)) * step(-.8, .8, noise(rng, 2, 14))
    peel = step(1.5, 2.3, noise(rng, 5, 60, .8, .3, 1))
    c = paint(c, (74, 60, 50), .75 * dash)
    c = paint(c, (150, 104, 70), .7 * peel)
    c = shade(c, .45 + .55 * step(0, .012, lap), 1 + .05 * noise(rng, 30, 300, .4, .1, 1))
    a, b = slopes(.004 * step(0, .012, lap) + .0009 * dash + .0011 * peel + .0035 * noise(rng, 1, 8, 1.1), size)
    return c, a + .10 * w.sx, b + .10 * w.sy, .5 + .5 * step(0, .012, lap), size


def pole(S, rng):  # young fir with the bark on, the grain running up
    size, s = .9, S['bark']
    c = s.coat((112, 96, 80), 1.1, .5)
    c = paint(c, (150, 150, 140), .5 * step(1.0, 2.0, noise(rng, 6, 60, .8)))  # lichen
    c = shade(c, 1 - .5 * step(1.7, 2.4, noise(rng, 14, 120, .6, .3, 1)))
    a, b = slopes(.002 * noise(rng, 5, 60, .9, 1, 2), size)
    return c, a + .8 * s.sx, b + .8 * s.sy, s.h, size


def bare(S, rng):  # posts with the bark taken off, greyed and smoked, the grain running up
    c, a, b, h, size = wood(S, rng, 3, (138, 110, 80), .0012)
    return c.transpose(1, 0, 2).copy(), -b.T.copy(), -a.T.copy(), np.clip(h.T.copy() * 0 + .9 - .3 * step(1.9, 2.6, noise(rng, 6, 200, .6, 1, 14)), 0, 1), size


KINDS = [limestone, polished, masonry, ashlar, plaster, mudbrick, cedar, earth, steppe, rock, cloth, sod, birch, pole, bare]  # the viewer knows the first ten by their place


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
        c, sx, sy, hollow, size = fn(S, np.random.default_rng(3100 + i))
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
    Image.fromarray(np.zeros((N * 2, N), np.uint8)).save(os.path.join(OUT, 'stones.webp'), lossless=True, method=6)
    with open(os.path.join(OUT, 'surfaces.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'_doc': 'Written by tools/places/lanse-aux-meadows/surfaces.py. Do not edit.', 'px': N, 'layers': meta}, fh, indent=1)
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
