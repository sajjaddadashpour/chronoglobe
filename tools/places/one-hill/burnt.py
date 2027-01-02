"""Five more surfaces: a bed of ash and charred wood for the burnt ages, veined marble and speckled stone for the churches, and the small glass cubes of a mosaic. Drawn here from nothing; no photograph is in them.

    python tools/places/one-hill/burnt.py [sheet.jpg]      # numpy, pillow, scipy; after surfaces.py, which writes the list this one adds to

A picture file can hold fifteen squares of this size and surfaces.py fills them all, so these go into files of their own (more-*.webp).
Ash: pale powder in drifts, darker where water has stood, with crumbs of charcoal and flakes of lime. Char: wood that burnt slowly splits into small
blocks along and across the grain, black with a dull shine, and the cracks keep a little grey ash.
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from textures import N, noise, slopes, soft, step, warp  # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'one-hill', 'surfaces')


def cells(pts, stretch=(1, 1)):
    """As in textures.py, but quick with thousands of points: distances to the nearest two on the repeating tile, and which is nearest."""
    k, n = np.array(stretch, float), len(pts)
    tree = cKDTree(np.concatenate([(pts + (i, j)) * k for i in (-1, 0, 1) for j in (-1, 0, 1)]))
    y, x = np.mgrid[0:N, 0:N] / N
    d, who = tree.query(np.stack([x, y], -1).reshape(-1, 2) * k, 2, workers=-1)
    return d[:, 0].reshape(N, N), d[:, 1].reshape(N, N), (who[:, 0] % n).reshape(N, N)


def grey(v, warm=0.):
    return np.stack([v * (1 + warm), v * (1 + .3 * warm), v * (1 - .7 * warm)], -1)




def ashbed(rng):
    size = 1.6
    drift, damp, grain = noise(rng, 1, 7, 1.3), noise(rng, 2, 14, 1.1), noise(rng, 60, 380, .3)
    v = .34 * np.exp(.24 * drift - .40 * step(.3, 1.6, damp) + .12 * grain + .10 * noise(rng, 12, 60, .8))
    c, h = grey(v, .03 + .03 * drift), .010 * drift + .0016 * noise(rng, 8, 40, 1.3) + .0006 * noise(rng, 40, 200, .8)
    for n, r0, r1, up, share in ((5200, .0011, .0032, .005, .6), (900, .0036, .0075, .009, .5), (150, .008, .014, .014, .5)):
        d1, d2, who = cells(rng.random((n, 2)), (1, 1.5))
        big, kind, on = rng.uniform(r0, r1, n)[who], rng.random(n)[who], rng.random(n)[who] < share
        k = step(-.0004, .0009, warp(np.minimum((d2 - d1) * .6, big - d1), 3 * grain, 3 * damp)) * on * (step(-.9, .8, damp))
        tone = np.where(kind < .66, .022, np.where(kind < .88, .55, .19))
        col = np.where((kind >= .88)[..., None], np.array([.24, .135, .085]), grey(tone)) * np.exp(.25 * rng.normal(0, 1, n))[who][..., None]
        c, h = c * (1 - k[..., None]) + col * k[..., None], h + k * up * np.clip((big - d1) / big, 0, 1) ** .6
    a, b = slopes(h, size)
    return c, a, b, np.clip(.55 + h / .03, 0, 1), size


def char(rng):  # the grain runs along the first axis of the picture, as for the other woods
    size = .60
    h, v = np.zeros((N, N)), .020 * np.exp(.35 * noise(rng, 3, 30, 1.) + .25 * noise(rng, 30, 200, .6))
    wob = noise(rng, 2, 18, 1.1)
    for n, stretch, wide, deep in ((150, (1, 1.9), .0085, .0075), (900, (1, 1.7), .0030, .0024)):
        d1, d2, who = cells(rng.random((n, 2)), stretch)
        e = warp(d2 - d1, 9 * wob, 9 * np.roll(wob, 300, 0))
        gap = 1 - step(0, wide, e)
        dust = gap * step(-.2, 1.5, noise(rng, 3, 20, 1.)) * (.6 if deep > .005 else .35)
        h += -deep * gap + .0016 * rng.normal(0, 1, n)[who] * (deep > .005) + .0012 * np.clip(e / .03, 0, 1)
        v = v * (1 - .4 * gap) * (1 - dust) + .20 * dust
    grain = noise(rng, 20, 400, .4, .06, 1)
    h, v = h + .00028 * grain, v * np.exp(.14 * grain)
    v += .16 * step(1.5, 2.6, noise(rng, 2, 26, 1.1)) * (.6 + .4 * step(-1, 1, grain))  # ash that still clings to it
    a, b = slopes(soft(h, .7), size)
    return grey(v, .02), a, b, np.clip(1 + h / .010, 0, 1), size


def marbling(rng):
    """Polished marble: clouded bands that lean, and veins that branch. Nearly white, so that a material's own colour decides which marble it is."""
    size = 2.4
    y, x = np.mgrid[0:N, 0:N] / N
    bend, curl, fine = noise(rng, 1, 5, 1.2), noise(rng, 2, 16, 1.2), noise(rng, 12, 90, 1.)
    v = .78 + .045 * bend + .03 * curl + .012 * fine
    for a, b, wide, deep, wob in ((2, 3, .05, .30, .10), (1, 2, .030, .42, .16), (4, 5, .035, .20, .07), (3, 7, .020, .26, .09)):
        p = (a * x + b * y) + wob * 2.2 * np.roll(bend, 97 * a, 0) + wob * np.roll(curl, 61 * b, 1) + .008 * fine
        e = np.abs((p % 1) - .5)
        v = v * (1 - deep * np.exp(-(e / wide) ** 2) * np.clip(.55 + .5 * np.roll(curl, 40 * b, 0), .05, 1.2)) + .05 * np.exp(-((e - 1.8 * wide) / wide) ** 2)
    c = np.stack([v, v * (.985 + .012 * bend), v * (.965 + .02 * bend)], -1)
    a, b = slopes(.00005 * fine + .00008 * curl, size)
    return c, a, b, np.full((N, N), .9), size


def speckled(rng):
    """Stone of closely packed grains with pale crystals in it: granite and porphyry."""
    size = .7
    v = .66 * np.exp(.07 * noise(rng, 3, 30, 1.) + .05 * noise(rng, 60, 300, .4))
    for n, big, tone in ((7000, .0050, .48), (5200, .0042, .92), (1500, .0085, 1.08)):
        d1, d2, who = cells(rng.random((n, 2)), (1, 1.4))
        on = rng.random(n)[who] < .55
        k = step(-.0006, .0012, np.minimum((d2 - d1) * .6, big * (.5 + .5 * rng.random(n))[who] - d1)) * on
        v = v * (1 - .8 * k) + .8 * k * tone * np.exp(.10 * rng.normal(0, 1, n))[who]
    a, b = slopes(.00003 * noise(rng, 20, 200, .6), size)
    return grey(v, .01), a, b, np.full((N, N), .9), size


def tesserae(rng):
    """Small cubes of glass pressed into plaster by hand, in rows that are not quite straight. Each one leans its own way, so a gold wall glitters. Nearly white: the material gives the colour."""
    size, n = .62, 56
    y, x = np.mgrid[0:N, 0:N] / N
    x2, y2 = x + .0022 * noise(rng, 1, 6, 1.2), y + .0022 * noise(rng, 1, 6, 1.2)
    row = np.floor(y2 * n).astype(int) % n
    push, tone, lx, ly = rng.random(n), rng.normal(0, 1, (n, n)), rng.normal(0, 1, (n, n)), rng.normal(0, 1, (n, n))
    u = x2 * n + push[row]
    col = np.floor(u).astype(int) % n
    e = np.minimum(.5 - np.abs(u % 1 - .5), .5 - np.abs(y2 * n % 1 - .5)) + .03 * noise(rng, 30, 160, .8)
    k = step(.03, .11, e)
    v = (.80 * np.exp(.13 * tone[row, col])) * k + .34 * (1 - k)
    a, b = slopes(.0006 * np.clip(e / .16, 0, 1), size)
    return grey(v, .01), a + .085 * lx[row, col] * k, b + .085 * ly[row, col] * k, .35 + .6 * k, size


def main():
    kinds = (ashbed, char, marbling, speckled, tesserae)
    col, form, meta = np.zeros((N * len(kinds), N, 3), np.uint8), np.zeros((3, N * len(kinds), N), np.uint8), []
    for i, fn in enumerate(kinds):
        c, sx, sy, hollow, size = fn(np.random.default_rng(586 + i))
        s, c = slice(i * N, (i + 1) * N), np.clip(c, 0, 1)
        col[s] = c ** (1 / 2.2) * 255 + .5
        for k, a in enumerate((sx * .5 + .5, sy * .5 + .5, hollow)):
            form[k, s] = np.clip(a, 0, 1) * 255 + .5
        meta.append({'name': fn.__name__, 'size': size, 'mean': [round(float(v), 4) for v in c.mean((0, 1))]})
        print(meta[-1], 'slope', round(float(np.std(sx)), 3), flush=True)
    Image.fromarray(col).save(os.path.join(OUT, 'more-colour.webp'), quality=66, method=6)
    for k, name in enumerate(('slope-x', 'slope-y', 'hollow')):
        Image.fromarray(form[k]).save(os.path.join(OUT, f'more-{name}.webp'), quality=(36, 36, 12)[k], method=6)
    at = os.path.join(OUT, 'surfaces.json')
    with open(at, encoding='utf-8') as fh:
        old = json.load(fh)
    first = [q for q in old['layers'] if q['name'] not in {m['name'] for m in meta}]
    with open(at, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'_doc': 'Written by tools/places/one-hill/surfaces.py and burnt.py. Do not edit.', 'px': N, 'first': len(first), 'layers': first + meta}, fh, indent=1)
        fh.write('\n')
    if len(sys.argv) > 1:
        L, sheet = np.array([-.62, .42, .66]), Image.new('RGB', (820 * len(kinds), 820))
        for i in range(len(kinds)):
            s = slice(i * N, (i + 1) * N)
            x, y = form[0, s] / 127.5 - 1, form[1, s] / 127.5 - 1
            k = np.clip((-x * L[0] - y * L[1] + L[2]) / np.sqrt(1 + x * x + y * y), 0, 1)[..., None]
            im = Image.fromarray((np.clip((col[s] / 255.) ** 2.2 * k * 1.9, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
            sheet.paste(im.resize((816, 816), Image.LANCZOS), (i * 820, 0))
        sheet.save(sys.argv[1], quality=90)


if __name__ == '__main__':
    main()
