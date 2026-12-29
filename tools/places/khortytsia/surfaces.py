"""The surfaces of the Sich complex on Khortytsia: weathered pine boards and shingles, whitewashed clay, reed thatch, granite rubble, shell
limestone, pale granite gravel, autumn steppe, charred timber.

    python tools/places/khortytsia/surfaces.py [sheet.jpg]      # numpy, pillow; fetches the scans once

Writes public/places/khortytsia/surfaces/*.webp and surfaces.json, in the format of tools/places/textures.py. The viewer takes them in place of
the shared set, because site.json says so ("surfaces" under "view"). The grain comes from CC0 scans by Poly Haven and ambientCG; none of them
shows Khortytsia, and no photograph of the complex is in here. The methods are those of Stonehenge, Machu Picchu and L'Anse aux Meadows.
"""
import importlib.util
import json
import os
import sys
from multiprocessing.pool import ThreadPool

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import textures as T  # noqa: E402
from textures import N, U, V, cells, noise, paint, shade, slopes, soft, step, warp  # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'khortytsia', 'surfaces')


def other(slug):
    s = importlib.util.spec_from_file_location(slug.replace('-', '_') + '_surfaces', os.path.join(HERE, '..', slug, 'surfaces.py'))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


STONE, INCA, NORSE = other('stonehenge'), other('machu-picchu'), other('lanse-aux-meadows')


def limestone(S, rng):  # shell limestone of the old Cossack crosses: coarse, full of small holes, with lichen
    size, r = 1.3, S['rock']
    pit = step(1.0, 1.9, noise(rng, 24, 170, .7)) + .8 * step(1.6, 2.3, noise(rng, 8, 60, .8))
    c = r.coat((150, 130, 104), .8, .4)
    c = paint(c, (176, 160, 132), .35 + .2 * noise(rng, 2, 20, 1))
    c = shade(c, 1 - .55 * np.clip(pit, 0, 1), 1 + .10 * noise(rng, 60, 300, .4))
    c = paint(c, (92, 92, 84), .45 * step(.7, 1.9, noise(rng, 2, 30, 1)))
    c = paint(c, (186, 188, 172), .5 * step(1.3, 1.9, noise(rng, 6, 80, .9)))
    a, b = slopes(.004 * noise(rng, 3, 20, 1.2) - .0042 * np.clip(pit, 0, 1.4), size)
    return c, a + .5 * r.sx, b + .5 * r.sy, np.clip(1 - .7 * pit, 0, 1), size


def polished(S, rng):  # its name in the viewer; planed floor boards, worn by many shoes
    c, a, b, h, size = NORSE.wood(S, rng, 9, (150, 116, 80), .0003)
    return paint(c, (120, 104, 86), .35 + .2 * noise(rng, 1, 8, 1)), .6 * a, .6 * b, h, size


def masonry(S, rng):  # its name in the viewer; reddish and grey granite of the island, rough stones in mortar
    c, a, b, h, size, *_ = INCA.rubble(S, rng, 2.8, INCA.WALL, (150, 142, 130), .3, tone=(158, 142, 130))
    return c, a, b, h, size


def ashlar(S, rng):  # its name in the viewer; the face of old shingles: silver-grey, split along the grain, streaked by rain
    size, w = 1.1, S['wood']
    c, a, b = w.coat((112, 104, 97), 1.0, .3).transpose(1, 0, 2).copy(), -w.sy.T, -w.sx.T
    fib = noise(rng, 20, 420, .5, 1, 14)
    c = paint(c, (74, 66, 60), np.clip(.30 + .30 * noise(rng, 2, 16, 1, 3, 1), 0, .8))
    c = paint(c, (140, 116, 94), .35 * step(.6, 1.8, noise(rng, 2, 20, 1)))
    c = shade(c, 1 + .10 * fib, 1 - .5 * step(1.9, 2.6, noise(rng, 10, 300, .5, 1, 20)))
    x, y = slopes(.0007 * fib, size)
    return c, x + .5 * a, y + .5 * b, np.clip(.8 + .1 * fib, 0, 1), size


def plaster(S, rng):  # clay and straw under many coats of lime
    c, a, b, h, size = STONE.daub(S, rng)
    c = paint(c, (232, 229, 220), .80 + .12 * noise(rng, 1, 9, 1))
    c = paint(c, (166, 150, 126), .5 * step(1.5, 2.4, noise(rng, 3, 40, 1)))
    return c, .8 * a, .8 * b, h, size


def mudbrick(S, rng):  # its name in the viewer; granite gravel
    c, a, b, h, size = NORSE.mudbrick(S, rng)
    return paint(c, (170, 150, 134), .35), a, b, h, size


def cedar(S, rng):  # its name in the viewer; pine boards
    return NORSE.wood(S, rng, 6, (164, 128, 88), .0006)


def earth(S, rng):  # the square: pale granite sand and dust, trodden hard
    size, s, g = 2.6, S['sand'], S['gravel']
    c = s.coat((176, 158, 138), .7, .35)
    c = paint(c, (150, 128, 108), .30 + .22 * noise(rng, 1, 9, 1))
    c = shade(c, np.clip(np.exp(g.lum * .8), .5, 1.9))
    c = paint(c, (206, 194, 178), .6 * step(1.7, 2.4, noise(rng, 60, 380, .4)))
    c = paint(c, (96, 84, 78), .6 * step(1.9, 2.6, noise(rng, 60, 380, .4)))
    a, b = slopes(.004 * noise(rng, 2, 18, 1.1) + .0009 * noise(rng, 60, 300, .4), size)
    return c, a + .4 * s.sx + .5 * g.sx, b + .4 * s.sy + .5 * g.sy, s.h, size


def rock(S, rng):  # the pink-grey granite of the island
    c, a, b, h, size = INCA.granite(S, rng)
    return paint(c, (168, 132, 116), .35 + .2 * noise(rng, 1, 7, 1)), a, b, h, size


def thatch(S, rng):  # reed, grey-brown after a few winters
    c, a, b, h, size = STONE.thatch(S, rng)
    return paint(shade(c, .8 * np.ones((N, N))), (104, 94, 80), .45 + .15 * noise(rng, 1, 8, 1)), a, b, h, size


def char(S, rng):  # burnt timber: black, cracked across and along into small shining blocks, grey ash in the cracks
    size = .8
    d1, d2, who = cells(rng.random((1500, 2)) * [1, 1])
    e = warp(d2 - d1, 9 * noise(rng, 3, 20), 9 * noise(rng, 3, 20))
    gap = 1 - step(.0015, .008, e)
    tone = rng.normal(0, 1, 1500)[who]
    c = np.ones((N, N, 3)) * (np.array((40, 37, 36)) / 255.) ** 2.2
    c = shade(c, np.exp(.35 * tone), 1 - .7 * gap, 1 + .12 * noise(rng, 40, 300, .4))
    c = paint(c, (150, 146, 142), np.clip(.30 * step(.9, 2.1, noise(rng, 2, 22, 1)) + .10 * gap, 0, 1))
    c = paint(c, (88, 58, 40), .30 * step(1.5, 2.4, noise(rng, 1, 9, 1)))
    a, b = slopes(.006 * step(0, .012, e) + .0008 * noise(rng, 30, 200, .5), size)
    return c, np.clip(a, -.9, .9), np.clip(b, -.9, .9), 1 - .8 * gap, size


KINDS = [limestone, polished, masonry, ashlar, plaster, mudbrick, cedar, earth, NORSE.steppe, rock, STONE.cloth, thatch, STONE.bark, NORSE.bare, char]  # the viewer knows the first ten by their place


def main():
    os.makedirs(OUT, exist_ok=True)
    tar = T.scans()
    P = lambda n, **k: T.Scan(tar, f'{n}_2k_jpg', f'{n}_diff_2k.jpg', f'{n}_nor_2k.jpg', **k)  # noqa: E731
    S = {'rock': P('rock_05', marks=[(.645, .385, .07), (.94, .585, .09), (.07, .79, .10), (.30, .805, .06), (.46, .815, .07), (.70, .41, .05)]), 'moss': P('mossy_rock'), 'sand': P('sandstone_cracks'),
         'straw': P('forrest_ground_03'), 'gravel': P('aerial_grass_rock', flat=24), 'bark': P('bark_brown_02'), 'plank': P('brown_planks_04'), 'wood': T.Scan(tar, 'Wood027_2K-JPG', 'Wood027_2K_Color.jpg', 'Wood027_2K_Normal.jpg')}
    n = len(KINDS)
    col, form, meta = np.zeros((N * n, N, 3), np.uint8), np.zeros((3, N * n, N), np.uint8), []
    with ThreadPool(4) as pool:
        made = pool.map(lambda fn: fn(S, np.random.default_rng(sum(map(ord, fn.__name__)))), KINDS)
    for i, (fn, (c, sx, sy, hollow, size)) in enumerate(zip(KINDS, made)):
        s, c = slice(i * N, (i + 1) * N), np.clip(c, 0, 1)
        col[s] = c ** (1 / 2.2) * 255 + .5
        lo, hi = np.percentile(hollow, [1, 99])
        if fn.__name__ not in ('masonry', 'rock', 'bark', 'char'):
            lo -= 1.0 * (hi - lo)
        for k, a in enumerate((sx * .5 + .5, sy * .5 + .5, (hollow - lo) / (hi - lo + 1e-9))):
            form[k, s] = np.clip(a, 0, 1) * 255 + .5
        meta.append({'name': fn.__name__, 'size': size, 'mean': [round(float(v), 4) for v in c.mean((0, 1))]})
        print(fn.__name__, meta[-1], 'slope', round(float(sx.std()), 3), flush=True)
    Image.fromarray(col).save(os.path.join(OUT, 'colour.webp'), quality=74, method=5)
    for k, name in enumerate(('slope-x', 'slope-y', 'hollow')):
        Image.fromarray(form[k]).save(os.path.join(OUT, name + '.webp'), quality=(62, 62, 42)[k], method=5)
    Image.fromarray(np.zeros((N * 2, N), np.uint8)).save(os.path.join(OUT, 'stones.webp'), lossless=True, method=6)
    with open(os.path.join(OUT, 'surfaces.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'_doc': 'Written by tools/places/khortytsia/surfaces.py. Do not edit.', 'px': N, 'layers': meta}, fh, indent=1)
        fh.write('\n')
    if len(sys.argv) > 1:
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
