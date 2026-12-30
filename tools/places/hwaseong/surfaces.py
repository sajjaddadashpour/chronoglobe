"""The surfaces of Hwaseong: Suwon granite, grey brick in white lime, lime plaster, pine, clay tiles, rice straw.

    python3 tools/places/hwaseong/surfaces.py [picture to look at]      # numpy, pillow

Writes public/places/hwaseong/surfaces/*.webp and surfaces.json, in the format of tools/places/textures.py. The viewer takes them in
place of the shared set, because site.json says so ("surfaces" under "view").
The grain comes from the CC0 scans that textures.py downloads and checks (Poly Haven, ambientCG). None shows Korea: colours are
moved to what is written of the place; crystals, joints, mortar and straw are drawn here.
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import textures as T  # noqa: E402
from textures import N, U, V, cells, cracks, mudbrick, noise, paint, shade, slopes, steppe, step, warp  # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'hwaseong', 'surfaces')


def polished(S, rng):  # metal, glass and worked ivory: nearly even, with fine marks of the hand
    size = 1.0
    fine = noise(rng, 60, 400, .3, 1, .3)
    c = np.ones((N, N, 3)) * .8 * (1 + .035 * noise(rng, 2, 20, 1) + .02 * fine)[..., None]
    a, b = slopes(.0016 * noise(rng, 3, 14, 1.2) + .00006 * fine, size)
    return c, a, b, .9 + .02 * fine, size


def crystals(S, rng, tone, size):
    """Granite: pale feldspar, grey quartz, black specks of mica, a warm skin where the weather has been."""
    r, s = S['rock'], S['sand']
    c = r.coat(tone, .34, .22)
    k = max(1, 1.6 / size)
    a, b = noise(rng, 90 / k, 480, .2), noise(rng, 130 / k, 500, .15)
    c = shade(c, 1 + .10 * a)
    c = paint(c, (240, 232, 220), .55 * step(1.3, 2.2, a))
    c = paint(c, (64, 60, 58), .72 * step(1.55, 2.3, b))
    c = paint(c, (196, 170, 136), .12 + .13 * noise(rng, 1, 7, 1))
    c = paint(c, (122, 120, 108), .10 + .16 * noise(rng, 2, 14, 1))
    return c, .0004 * a + .0010 * noise(rng, 10, 90, .8), r


def limestone(S, rng):  # its name in the viewer; granite dressed with a point: small pits all over
    size = 1.6
    c, h, r = crystals(S, rng, (188, 183, 174), size)
    pit = step(.9, 2.0, noise(rng, 60, 260, .4))
    a, b = slopes(h - .0016 * pit + .0016 * noise(rng, 2, 12), size)
    return shade(c, 1 - .16 * pit), a + .30 * r.sx, b + .30 * r.sy, np.clip(1 - .6 * pit, 0, 1), size


def courses(S, rng, size, rows, cuts, slant, bow, tone, gap, edge, uneven, tones, lime):
    dist, who, k, px, py, name = T.blocks(rng, rows, cuts, slant, bow)
    c, h, r = crystals(S, rng, tone, size)
    d = dist * size + .0045 * noise(rng, 14, 200, .8)
    lv, warm, tx, ty = (rng.normal(0, 1, k)[who] for _ in range(4))
    bed, soft = 1 - step(0, gap, d), 1 - step(0, edge, d + .35 * edge * noise(rng, 12, 90, .8))
    H = h - .6 * edge * soft ** 2 - .012 * bed + uneven * (.5 * lv + .8 * (tx * px + ty * py) + .5 * noise(rng, 3, 22, 1))
    a, b = slopes(H, size)
    c = shade(c, np.exp(tones * lv), 1 - .12 * soft)
    c = c * (1 + .035 * warm[..., None] * np.array([1, .1, -1.3]))
    if lime:
        c = paint(c, (214, 206, 190), bed * (.62 + .2 * noise(rng, 6, 60, 1)))
        c = shade(c, 1 - .30 * bed * (1 - step(0, gap * .5, d)))
    else:
        c = shade(c, 1 - .62 * bed)
    T.STONES.append(name)
    return c, a + .22 * r.sx, b + .22 * r.sy, np.clip(1 - .75 * bed - .25 * soft, 0, 1), size


def masonry(S, rng):  # the fortress wall seen from afar: large stones below and small ones between, closely fitted
    return courses(S, rng, 6.0, [1.1, .8, 1, .72, .95, .8, 1.05, .7, .9, .8, .75], [6, 9, 7, 10, 8, 9, 7, 10, 8, 9, 9], .022, .007, (182, 176, 166), .012, .05, .02, .16, False)


def ashlar(S, rng):  # the gates: squared granite, thin joints
    return courses(S, rng, 5.0, [1, .92, 1.08, .96, .9, 1.02, .98], [5, 4, 5, 4, 5, 4, 5], .02, .002, (196, 190, 180), .006, .022, .006, .08, False)


def rubble(S, rng):  # parapets: small stones set in lime
    return courses(S, rng, 3.2, [1, .8, .95, .75, .9, .8, 1, .85], [7, 9, 8, 10, 8, 9, 7, 9], .016, .005, (180, 174, 164), .022, .03, .012, .13, True)


def brick(S, rng):  # grey bricks of the state kilns, white lime joints
    dist, who, k, px, py, name = T.blocks(rng, [1] * 24, [6] * 24, .004, .0015)
    size, s = 1.9, S['sand']
    v = np.floor(V * 24).astype(int) % 24
    u = (U * 6 + .5 * (v % 2)) % 1
    who = v * 6 + np.floor((U * 6 + .5 * (v % 2)) % 6).astype(int)
    d = np.minimum(np.minimum(u, 1 - u) * size / 6, np.minimum(V * 24 % 1, 1 - V * 24 % 1) * size / 24) + .0016 * noise(rng, 20, 260, .6)
    lv, warm = rng.normal(0, 1, 144)[who], rng.normal(0, 1, 144)[who]
    j = 1 - step(.0045, .0075, d)
    pits = step(1.7, 2.6, noise(rng, 40, 300, .4))
    c = shade(s.coat((116, 116, 112), .55, .25), np.exp(.15 * lv), 1 - .4 * pits) * (1 + .05 * warm[..., None] * np.array([1, .2, -1.2]))
    c = paint(c, (92, 86, 78), .25 * step(.6, 2, noise(rng, 2, 20, 1)))
    c = paint(c, (218, 212, 198), j * (.8 + .12 * noise(rng, 8, 60, 1)))
    a, b = slopes(-.0030 * j - .0014 * pits + .0006 * noise(rng, 30, 300, .6) + .0010 * lv * (1 - j), size)
    return c, a + .2 * s.sx, b + .2 * s.sy, np.clip(1 - .5 * j - .5 * pits, 0, 1), size


def thatch(S, rng):  # rice straw, laid down the slope and bound with rope
    size, d = 1.8, S['straw']
    f = noise(rng, 60, 500, .5, 1, .05)
    g = noise(rng, 20, 160, .7, 1, .08)
    c = d.coat((176, 150, 102), .55, .4)
    c = shade(c, 1 + .30 * f, 1 + .24 * g, 1 - .4 * step(1.2, 2.2, -g))
    c = paint(c, (112, 98, 76), .28 + .24 * noise(rng, 1, 8, 1))
    a, b = slopes(.0010 * f + .0016 * g, size)
    return c, a + .3 * d.sx, b + .3 * d.sy, np.clip(.6 + .3 * f, 0, 1), size


def tile(S, rng):  # fired grey clay: a soft sheen, pale bloom, lichen in the damp
    size, s = 1.4, S['sand']
    c = s.coat((96, 97, 98), .5, .2)
    c = paint(c, (150, 150, 146), .22 * step(-.2, 1.6, noise(rng, 2, 24, 1)))
    c = paint(c, (58, 60, 62), .30 * step(.2, 1.8, noise(rng, 3, 30, 1)))
    c = paint(c, (150, 150, 110), .5 * step(1.7, 2.5, noise(rng, 14, 120, .8)))
    a, b = slopes(.0012 * noise(rng, 4, 40, 1) + .0004 * noise(rng, 60, 400, .4), size)
    return c, a + .3 * s.sx, b + .3 * s.sy, .8 + .1 * noise(rng, 6, 60), size


def plaster(S, rng):  # lime plaster between the posts, laid on with a trowel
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
    c = c / c.mean() * .40 * np.array([.86, 1.0, .98])
    return shade(c, 1 + .05 * lv * scoop), a + x, b + y, hollow, size


def earth(S, rng):  # trodden ground: weathered granite sand, warm and gritty
    size, s, g = 3.0, S['sand'], S['gravel']
    k = step(-.2, 1.3, noise(rng, 2, 12, 1))
    c = s.coat((186, 158, 122), .7, .35)
    c = shade(c, 1 + (np.clip(np.exp(g.lum * 1.4), .3, 3) - 1) * .5 * k)
    c = paint(c, (208, 190, 158), .20 + .18 * noise(rng, 1, 5))
    shell = step(1.9, 2.6, noise(rng, 60, 400, .4))
    c = paint(c, (226, 214, 194), .5 * shell)
    a, b = slopes(.004 * noise(rng, 2, 16, 1.1) + .0016 * shell, size)
    return c, a + .5 * s.sx + .7 * k * g.sx, b + .5 * s.sy + .7 * k * g.sy, s.h, size


def rock(S, rng):  # the Dragon Head: bare granite, rounded, streaked by rain
    size = 6.0
    c, h, r = crystals(S, rng, (160, 155, 146), 3.0)
    big = noise(rng, 2, 14, 1.2)
    crack = cracks(rng, 4, .0012, 2, 14, 10) * step(-.4, .8, noise(rng, 1, 5))
    c = shade(c, 1 + .12 * big, 1 - .55 * crack)
    c = paint(c, (92, 92, 80), .40 * step(.2, 1.8, noise(rng, 3, 30, 1)))
    c = paint(c, (168, 168, 140), .45 * step(1.2, 2.2, noise(rng, 10, 90, .8)))
    a, b = slopes(.030 * big + .008 * noise(rng, 8, 50, 1) - .02 * crack, size)
    return c, a + .6 * r.sx, b + .6 * r.sy, np.clip(1 - .6 * crack + .1 * big, 0, 1), size


def cloth(S, rng):  # plain weave of linen and wool, with thick and thin threads
    size, k = .8, 150
    x, y = np.sin(2 * np.pi * U * k), np.sin(2 * np.pi * V * k)
    over = np.where((np.floor(U * k * 2) + np.floor(V * k * 2)) % 2 > 0, np.abs(x), np.abs(y))
    slub = noise(rng, 20, 300, .5, 1, .08) + noise(rng, 20, 300, .5, .08, 1)
    c = np.ones((N, N, 3)) * .72 * (1 + .12 * (over - .6) + .05 * slub + .03 * noise(rng, 2, 16, 1))[..., None]
    a, b = slopes(.00026 * over + .00012 * slub + .0011 * noise(rng, 2, 10), size)
    return c, a, b, over, size


KINDS = [limestone, polished, masonry, ashlar, plaster, mudbrick, cedar, earth, steppe, rock, cloth, brick, rubble, thatch, tile]  # the viewer knows the first ten by their place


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
        if fn.__name__ in ('cloth', 'polished', 'thatch'):  # grain finer than anybody sees: it would only make the file heavy
            hollow = gaussian_filter(hollow, 1.6, mode='wrap')
        if fn.__name__ in ('ashlar', 'mudbrick'):  # no material of this place uses these layers; they keep their numbers
            col[s], sx, sy, hollow = np.uint8(np.clip(c.mean((0, 1)), 0, 1) ** (1 / 2.2) * 255), sx * 0, sy * 0, hollow * 0
        for k, a in enumerate((sx * .5 + .5, sy * .5 + .5, (hollow - lo) / (hi - lo + 1e-9))):
            form[k, s] = np.clip(a, 0, 1) * 255 + .5
        meta.append({'name': fn.__name__, 'size': size, 'mean': [round(float(v), 4) for v in c.mean((0, 1))]})
        print(fn.__name__, meta[-1], 'slope', round(float(sx.std()), 3), flush=True)
    Image.fromarray(col).save(os.path.join(OUT, 'colour.webp'), quality=72, method=6)
    for k, name in enumerate(('slope-x', 'slope-y', 'hollow')):
        Image.fromarray(form[k]).save(os.path.join(OUT, name + '.webp'), quality=(54, 54, 34)[k], method=6)
    Image.fromarray(np.concatenate(T.STONES).astype(np.uint8)).save(os.path.join(OUT, 'stones.webp'), lossless=True, method=6)
    with open(os.path.join(OUT, 'surfaces.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'_doc': 'Written by tools/places/hwaseong/surfaces.py. Do not edit.', 'px': N, 'layers': meta}, fh, indent=1)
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
