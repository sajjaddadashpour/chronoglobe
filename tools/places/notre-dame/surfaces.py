"""The surfaces of Notre-Dame: Paris limestone, its ashlar walls, lime plaster, oak, plain roof tiles, trodden ground.

    python3 tools/places/notre-dame/surfaces.py [picture to look at]      # numpy, pillow, scipy

Writes public/places/notre-dame/surfaces/*.webp and surfaces.json, in the format of tools/places/textures.py. The viewer takes them in
place of the shared set, because site.json says so ("surfaces" under "view").
The grain comes from the CC0 scans that textures.py downloads and checks (Poly Haven, ambientCG). None shows Paris: colours are
moved to what is written of the place; shells, strokes of the axe, joints, mortar and tiles are drawn here.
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
from textures import N, U, V, cells, cracks, noise, paint, shade, slopes, steppe, step, warp  # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'notre-dame', 'surfaces')


def polished(S, rng):  # metal, glass and worked ivory: nearly even, with fine marks of the hand
    size = 1.0
    fine = noise(rng, 60, 400, .3, 1, .3)
    c = np.ones((N, N, 3)) * .8 * (1 + .035 * noise(rng, 2, 20, 1) + .02 * fine)[..., None]
    a, b = slopes(.0016 * noise(rng, 3, 14, 1.2) + .00006 * fine, size)
    return c, a, b, .9 + .02 * fine, size


def strokes(rng, size, n=34):
    """The marks of the stonecutter's axe: short slanting strokes in patches, each patch at its own slope."""
    d1, d2, who = cells(rng.random((90, 2)), (1, 1.4))
    k = rng.integers(0, 3, 90)[who]
    f = [np.sin(2 * np.pi * (n * V + m * U) + 1.6 * noise(rng, 3, 20, 1)) for m in (n - 6, n // 2, -(n - 9))]
    return np.choose(k, f) * step(-1.2, .4, noise(rng, 3, 20, 1))


def lutetian(S, rng, tone, size):
    """Paris limestone: cream, close grained, with small shells and pin holes, and a warm skin."""
    s, r = S['sand'], S['rock']
    c = s.coat(tone, .30, .22)
    k = max(1, 1.6 / size)
    a = noise(rng, 90 / k, 460, .3)
    c = shade(c, 1 + .045 * a)
    shell = step(2.0, 2.8, noise(rng, 70 / k, 420, .3, 1, .45))
    hole = step(2.1, 2.9, noise(rng, 60 / k, 380, .3))
    c = paint(c, (240, 230, 208), .40 * shell)
    c = shade(c, 1 - .35 * hole)
    c = paint(c, (206, 176, 128), .10 + .10 * noise(rng, 1, 7, 1))
    c = paint(c, (176, 170, 156), .08 + .10 * noise(rng, 2, 16, 1))
    return c, .0003 * a + .0006 * noise(rng, 10, 90, .8) - .0012 * hole + .0004 * shell, s


def limestone(S, rng):  # dressed blocks, columns and mouldings: the strokes of the axe still show in a low sun
    size = 1.6
    c, h, r = lutetian(S, rng, (222, 206, 172), size)
    k = strokes(rng, size, 60)
    a, b = slopes(h + .00055 * k + .0010 * noise(rng, 2, 12), size)
    return shade(c, 1 + .018 * k), a + .16 * r.sx, b + .16 * r.sy, np.clip(.9 + .1 * k, 0, 1), size


def courses(S, rng, size, rows, cuts, slant, bow, tone, gap, edge, uneven, tones, lime):
    dist, who, k, px, py, name = T.blocks(rng, rows, cuts, slant, bow)
    c, h, r = lutetian(S, rng, tone, size)
    m = strokes(rng, size, int(38 * size))
    d = dist * size + .0016 * noise(rng, 14, 200, .8)
    lv, warm, tx, ty = (rng.normal(0, 1, k)[who] for _ in range(4))
    bed, soft = 1 - step(gap * .6, gap, d), 1 - step(0, edge, d + .35 * edge * noise(rng, 12, 90, .8))
    H = h - .5 * edge * soft ** 2 - .004 * bed + uneven * (.5 * lv + .8 * (tx * px + ty * py) + .5 * noise(rng, 3, 22, 1)) + .0005 * m * (1 - bed)
    a, b = slopes(H, size)
    c = shade(c, np.exp(tones * lv), 1 - .08 * soft, 1 + .018 * m)
    c = c * (1 + .035 * warm[..., None] * np.array([1, .1, -1.3]))
    c = paint(c, (232, 222, 200), bed * lime)
    c = shade(c, 1 - .22 * bed)
    drip = step(.6, 2.3, noise(rng, 6, 70, .9, 1, .06)) * step(-.4, 1, noise(rng, 1, 4))
    c = shade(c, 1 - .08 * drip)
    T.STONES.append(name)
    return c, a + .16 * r.sx, b + .16 * r.sy, np.clip(1 - .55 * bed - .2 * soft, 0, 1), size


def masonry(S, rng):  # the walls: courses of about a foot, white lime in fine joints
    return courses(S, rng, 4.8, [1, .92, 1.1, .96, 1.06, .9, 1.04, 1, 1.12, .94, 1, .9, 1.08, 1], [8, 7, 9, 7, 8, 8, 7, 9, 7, 8, 7, 8, 9, 7], .0, .0008, (220, 204, 170), .005, .012, .0022, .085, .55)


def ashlar(S, rng):  # the floor: big worn slabs
    return courses(S, rng, 5.0, [1, 1.12, .9, 1.05, .95, 1.1, .9], [6, 5, 6, 5, 6, 5, 6], .01, .0012, (206, 192, 162), .006, .020, .0040, .12, .15)


def rubble(S, rng):  # yard and garden walls: small stones set in lime
    return courses(S, rng, 3.2, [1, .8, .95, .75, .9, .8, 1, .85, .7, .9], [9, 11, 10, 12, 9, 11, 9, 11, 12, 10], .016, .005, (202, 188, 158), .014, .024, .009, .13, .6)


def mudbrick(S, rng):  # its name in the viewer; here the paving of Philip Augustus: great slabs of sandstone, worn round by wheels, dung and mud in the joints
    size = 5.2
    dist, who, k, px, py, name = T.blocks(rng, [1, 1.16, .86, 1.08, .94, 1.12], [6, 5, 6, 5, 7, 5], .03, .010)
    s, g = S['sand'], S['gravel']
    d = dist * size + .010 * noise(rng, 5, 40, .8) + .004 * noise(rng, 40, 240, .6)
    lv, warm, tx, ty = (rng.normal(0, 1, k)[who] for _ in range(4))
    bed = 1 - step(.012, .040, d)
    dome = step(0, .26, d) ** .6
    pit = step(1.3, 2.4, noise(rng, 24, 160, .7))
    crack = cracks(rng, 9, .0022, 2, 30, 50) * step(.7, 1.4, noise(rng, 2, 7))
    H = np.clip(.42 + .42 * dome + .07 * lv + .07 * (tx * px + ty * py) + .06 * noise(rng, 6, 50, 1) - .10 * pit - .18 * crack, 0, 1) * (1 - bed) + bed * np.clip(.10 + .07 * noise(rng, 20, 160, .8), 0, .3)
    c = s.coat((166, 158, 142), .55, .3)
    c = shade(c, np.exp(.16 * lv), 1 + .05 * noise(rng, 60, 400, .5))
    c = c * (1 + .06 * warm[..., None] * np.array([1, .1, -1.2]))
    c = shade(c, 1 - .28 * pit, 1 - .45 * crack)
    mud = np.clip(bed + .55 * step(.10, .0, d - .03) + .55 * step(.5, 1.9, noise(rng, 2, 14, 1)), 0, 1)
    c = paint(c, (92, 76, 56), .80 * mud)
    c = paint(c, (206, 198, 180), .22 * dome * step(-.2, 1.4, noise(rng, 2, 10, 1)))  # polished pale where feet and wheels go
    straw = step(2.2, 2.9, noise(rng, 50, 300, .3, 1, .10)) + step(2.2, 2.9, noise(rng, 50, 300, .3, .10, 1))
    c = paint(c, (178, 150, 92), .55 * straw * step(-.2, .8, mud + .3 * noise(rng, 3, 20, 1)))
    a, b = slopes(.034 * gaussian_filter(H, 1.2, mode='wrap') + .0012 * straw, size)
    return c, np.clip(a, -.8, .8) + .22 * s.sx * (1 - bed) + .4 * bed * g.sx, np.clip(b, -.8, .8) + .22 * s.sy * (1 - bed) + .4 * bed * g.sy, H, size


def tile(S, rng):  # plain clay roof tiles, 16 cm wide and 10 cm showing, each its own colour
    size, s, nr, nc = 1.6, S['sand'], 16, 10
    v = V * nr
    row = np.floor(v).astype(int) % nr
    jog = rng.normal(0, .05, (nr, nc))
    u = (U * nc + .5 * (row % 2)) % nc
    col = np.floor(u).astype(int) % nc
    fu, fv = u - np.floor(u), (v + jog[row, col]) % 1  # rows count downward in the picture: the lower edge of a tile is its thick one
    who = row * nc + col
    lv, warm, tilt = (rng.normal(0, 1, nr * nc)[who] for _ in range(3))
    side = 1 - step(.008, .035, np.minimum(fu, 1 - fu))
    c = s.coat((150, 92, 64), .5, .25)
    c = shade(c, np.exp(.20 * lv)) * (1 + .07 * warm[..., None] * np.array([1, 0, -.8]))
    burnt = rng.random(nr * nc)[who] > .86
    c = paint(c, (84, 62, 54), .6 * burnt)
    lich = step(1.0, 2.2, noise(rng, 8, 80, .9))
    c = paint(c, (150, 146, 104), .45 * lich)
    c = paint(c, (90, 80, 66), .22 * step(-.2, 1.8, noise(rng, 2, 20, 1)))
    return c, side, fv, tilt, s, size, noise(rng, 6, 60, 1)


def rooftile(S, rng):
    c, side, fv, tilt, s, size, n = tile(S, rng)
    thick = 1 - step(.0, .10, fv)  # just under the edge of the tile above it lies in shade
    H = .013 * (1 - fv) * 1.0 - .006 * side + .0016 * tilt * (fv - .5) + .0010 * n
    a, b = slopes(H, size)
    c = shade(c, 1 - .5 * side, 1 - .45 * (1 - step(.86, 1.0, 1 - fv)) * 0 - .42 * thick)
    return c, np.clip(a, -.6, .6) + .2 * s.sx, np.clip(b, -.6, .6) + .2 * s.sy, np.clip(1 - .5 * side - .5 * thick, 0, 1), size


def plaster(S, rng):  # lime plaster between the posts, laid on with a trowel
    size, s = 3.4, S['sand']
    big, mid = noise(rng, 1, 5, 1.2), noise(rng, 5, 34, 1.2)
    trowel = warp(noise(rng, 3, 26, 1.3, 1, .4), 12 * noise(rng, 1, 3), 16 * noise(rng, 1, 3))
    ridge = step(1.2, 2.2, np.abs(trowel))
    crack = cracks(rng, 7, .0011, 2, 30, 50) * step(.4, 1.5, noise(rng, 1, 6))
    c = s.coat((212, 200, 174), .26, .2)
    c = paint(c, (222, 202, 166), .2 + .2 * big)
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
    c = c / c.mean() * .40 * np.array([.90, 1.0, 1.0])
    return shade(c, 1 + .05 * lv * scoop), a + x, b + y, hollow, size


def earth(S, rng):  # trodden ground of the town: grey-brown loam full of lime dust, chips and grit
    size, s, g = 3.0, S['sand'], S['gravel']
    k = step(-.2, 1.3, noise(rng, 2, 12, 1))
    c = s.coat((158, 138, 108), .7, .35)
    c = shade(c, 1 + (np.clip(np.exp(g.lum * 1.4), .3, 3) - 1) * .5 * k)
    c = paint(c, (188, 174, 146), .16 + .20 * noise(rng, 1, 5))
    chip = step(1.9, 2.5, noise(rng, 50, 300, .4))
    c = paint(c, (224, 212, 184), .55 * chip)
    straw = step(2.4, 3.1, noise(rng, 60, 300, .3, 1, .12)) + step(2.4, 3.1, noise(rng, 60, 300, .3, .12, 1))
    c = paint(c, (200, 172, 112), .4 * straw)
    a, b = slopes(.005 * noise(rng, 2, 16, 1.1) + .0020 * chip + .0010 * straw, size)
    return c, a + .5 * s.sx + .7 * k * g.sx, b + .5 * s.sy + .7 * k * g.sy, s.h, size


def cloth(S, rng):  # plain weave of linen and wool, with thick and thin threads
    size, k = .8, 150
    x, y = np.sin(2 * np.pi * U * k), np.sin(2 * np.pi * V * k)
    over = np.where((np.floor(U * k * 2) + np.floor(V * k * 2)) % 2 > 0, np.abs(x), np.abs(y))
    slub = noise(rng, 20, 300, .5, 1, .08) + noise(rng, 20, 300, .5, .08, 1)
    c = np.ones((N, N, 3)) * .72 * (1 + .12 * (over - .6) + .05 * slub + .03 * noise(rng, 2, 16, 1))[..., None]
    a, b = slopes(.00026 * over + .00012 * slub + .0011 * noise(rng, 2, 10), size)
    return c, a, b, over, size


def thatch(S, rng):  # rice straw, laid down the slope and bound with rope
    size, d = 1.8, S['straw']
    f = noise(rng, 60, 500, .5, 1, .05)
    g = noise(rng, 20, 160, .7, 1, .08)
    c = d.coat((176, 150, 102), .55, .4)
    c = shade(c, 1 + .30 * f, 1 + .24 * g, 1 - .4 * step(1.2, 2.2, -g))
    c = paint(c, (112, 98, 76), .28 + .24 * noise(rng, 1, 8, 1))
    a, b = slopes(.0010 * f + .0016 * g, size)
    return c, a + .3 * d.sx, b + .3 * d.sy, np.clip(.6 + .3 * f, 0, 1), size


def rock(S, rng):
    return T.rock(S, rng)


KINDS = [limestone, polished, masonry, ashlar, plaster, mudbrick, cedar, earth, steppe, rock, cloth, rubble, thatch, rooftile]  # the viewer knows the first ten by their place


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
        c, sx, sy, hollow, size = fn(S, np.random.default_rng(1258 + i))
        s, c = slice(i * N, (i + 1) * N), np.clip(c, 0, 1)
        k = {'limestone': .62, 'masonry': .62, 'ashlar': .62, 'plaster': .62, 'cedar': .55, 'rooftile': .66, 'earth': .7, 'mudbrick': .7}.get(fn.__name__, 1)  # the pale grey-gold of Paris stone, tiles gone brown with age
        c = np.clip(c @ np.array([.3, .59, .11]), 0, 1)[..., None] * (1 - k) + c * k
        col[s] = c ** (1 / 2.2) * 255 + .5
        lo, hi = np.percentile(hollow, [1, 99])
        if fn in (limestone, polished, plaster):  # shallow hollows catch little dirt
            lo = lo - 1.2 * (hi - lo)
        if fn.__name__ in ('cloth', 'polished', 'thatch'):  # grain finer than anybody sees: it would only make the file heavy
            hollow = gaussian_filter(hollow, 1.6, mode='wrap')
        if fn.__name__ == 'rock':  # no material of this place uses this layer; it keeps its number
            col[s], sx, sy, hollow = np.uint8(np.clip(c.mean((0, 1)), 0, 1) ** (1 / 2.2) * 255), sx * 0, sy * 0, hollow * 0
        for k, a in enumerate((sx * .5 + .5, sy * .5 + .5, (hollow - lo) / (hi - lo + 1e-9))):
            form[k, s] = np.clip(a, 0, 1) * 255 + .5
        meta.append({'name': fn.__name__, 'size': size, 'mean': [round(float(v), 4) for v in c.mean((0, 1))]})
        if fn is mudbrick:
            meta[-1]['deep'] = .034
        print(fn.__name__, meta[-1], 'slope', round(float(sx.std()), 3), flush=True)
    Image.fromarray(col).save(os.path.join(OUT, 'colour.webp'), quality=72, method=6)
    for k, name in enumerate(('slope-x', 'slope-y', 'hollow')):
        Image.fromarray(form[k]).save(os.path.join(OUT, name + '.webp'), quality=(54, 54, 34)[k], method=6)
    Image.fromarray(np.concatenate(T.STONES).astype(np.uint8)).save(os.path.join(OUT, 'stones.webp'), lossless=True, method=6)
    with open(os.path.join(OUT, 'surfaces.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'_doc': 'Written by tools/places/notre-dame/surfaces.py. Do not edit.', 'px': N, 'layers': meta}, fh, indent=1)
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
