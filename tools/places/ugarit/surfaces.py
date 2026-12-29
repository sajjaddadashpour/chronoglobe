"""The surfaces of Ugarit: ramleh (the yellow coast stone), house walls of rough stone and earth, mud plaster with chaff, limewash,
beams cut with an adze, streets of beaten earth.

    python tools/places/ugarit/surfaces.py [picture to look at]      # numpy, pillow

Writes public/places/ugarit/surfaces/*.webp and surfaces.json, in the format of tools/places/textures.py. The viewer takes them in
place of the shared set, because site.json says so ("surfaces" under "view"). Several are made the way Carthage's are, for the
stone is of the same kind: old dunes turned to rock, full of shell.
The grain comes from the CC0 scans that textures.py downloads and checks (Poly Haven, ambientCG). None shows Syria: the colours,
the shells, the joints, the chaff, the patches and the tool marks are made here.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import textures as T  # noqa: E402
from textures import N, U, V, cells, cracks, limestone, mudbrick, noise, paint, rock, shade, slopes, steppe, step, warp  # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'ugarit', 'surfaces')


def polished(S, rng):  # metal, glass and worked ivory: nearly even, with fine marks of the hand
    size = 1.0
    fine = noise(rng, 60, 400, .3, 1, .3)
    c = np.ones((N, N, 3)) * .8 * (1 + .035 * noise(rng, 2, 20, 1) + .02 * fine)[..., None]
    a, b = slopes(.0016 * noise(rng, 3, 14, 1.2) + .00006 * fine, size)
    return c, a, b, .9 + .02 * fine, size


def grit(S, rng, size, tone):
    """Ramleh: a fossil dune, coarse and yellow, full of small holes and bits of shell, laid down in slanting beds."""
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
    c = c * (1 + .022 * warm[..., None] * np.array([1, .1, -1.3]))
    T.STONES.append(name)
    return c, a + .35 * r.sx, b + .35 * r.sy, np.clip(1 - .75 * bed - .25 * soft - .45 * pits, 0, 1), size


def cedar(S, rng):  # its name in the viewer; beams and boards cut with an adze: shallow scoops across the grain
    c, a, b, hollow, size = T.cedar(S, rng)
    d1, d2, who = cells(rng.random((260, 2)), (1, 3.2))
    scoop = np.clip(d2 - d1, 0, .06) / .06
    lv = rng.normal(0, 1, 260)[who]
    x, y = slopes(.0016 * scoop + .0008 * lv * scoop, size)
    grey = c.mean(2, keepdims=True)
    c = grey + (c - grey) * .55
    c = c * np.array([1.12, .92, .70])
    c = c / c.mean() * .33
    return shade(c, 1 + .05 * lv * scoop), a + x, b + y, hollow, size


def cloth(S, rng):  # plain weave of linen and wool, with thick and thin threads
    size, k = .8, 150
    x, y = np.sin(2 * np.pi * U * k), np.sin(2 * np.pi * V * k)
    over = np.where((np.floor(U * k * 2) + np.floor(V * k * 2)) % 2 > 0, np.abs(x), np.abs(y))
    slub = noise(rng, 20, 300, .5, 1, .08) + noise(rng, 20, 300, .5, .08, 1)
    c = np.ones((N, N, 3)) * .72 * (1 + .12 * (over - .6) + .05 * slub + .03 * noise(rng, 2, 16, 1))[..., None]
    a, b = slopes(.00026 * over + .00012 * slub + .0011 * noise(rng, 2, 10), size)
    return c, a, b, over, size


def masonry(S, rng):
    """A house wall: rough field stones of all sizes laid in rows, small ones wedged between, earth in the joints."""
    size, rows, s = 3.6, 13, S['sand']
    c0, h0, pits, r = grit(S, rng, size, (196, 176, 142))
    pts = []
    for j in range(rows):
        x = rng.random()
        end = x + 1
        while x < end - .02:
            w = rng.uniform(.045, .125)
            pts.append(((x + w / 2) % 1, ((j + .5 + rng.uniform(-.16, .16)) / rows) % 1))
            x += w
    pts = np.array(pts)
    k = len(pts)
    d1, d2, who = cells(pts, (1, 1.25))
    e = warp(d2 - d1, 2.5 * noise(rng, 6, 60, 1), 2.5 * noise(rng, 6, 60, 1))
    ax, ay = ((U - pts[who, 0] + .5) % 1 - .5) * 9, ((V - pts[who, 1] + .5) % 1 - .5) * 9
    lv, warm, tx, ty = (rng.normal(0, 1, k)[who] for _ in range(4))
    ox, oy = rng.integers(0, N, k)[who], rng.integers(0, N, k)[who]
    turn = np.zeros((N, N), int)
    stone = step(.004, .017, e)
    c = np.stack([T.moved(c0[..., i], ox, oy, turn) for i in range(3)], 2)
    c = shade(c, np.exp(.15 * lv)) * (1 + .09 * warm[..., None] * np.array([1, .1, -1.3]))
    clay = s.coat((170, 140, 104), .7, .4)
    smear = step(.5, 1.7, noise(rng, 2, 18, 1))  # earth wiped over some of the stones
    k2 = stone * (1 - .72 * smear)
    c = clay + (c - clay) * k2[..., None]
    dome = step(0, .05, e)
    H = (.026 * stone + .016 * dome + .010 * lv * stone) * (1 - .55 * smear) + .012 * (tx * ax + ty * ay) * stone + .003 * noise(rng, 6, 80, 1)
    a, b = slopes(H, size)
    c = shade(c, 1 - .42 * (1 - stone) * (1 - smear))
    return c, np.clip(a, -1.2, 1.2) + .35 * r.sx, np.clip(b, -1.2, 1.2) + .35 * r.sy, np.clip(.42 + .58 * np.maximum(stone, smear) - .3 * pits * stone, 0, 1), size


def ashlar(S, rng):  # large squared blocks of ramleh: palace, temple, corners and door frames
    return joints(S, rng, 4.4, [1, 1.12, .9, 1.05, .95], [4, 3, 5, 3, 4], .012, .0016, (205, 182, 140), .006, .022, .008, .075)


def plaster(S, rng):
    """Mud plaster laid on by hand every year: trowel sweeps, bits of chaff, newer patches, washed streaks, a few shrinkage cracks."""
    size, s = 4.4, S['sand']
    big, mid = noise(rng, 1, 5, 1.2), noise(rng, 5, 34, 1.2)
    a0 = 12 * noise(rng, 1, 3)
    sweep = warp(noise(rng, 5, 40, 1.2, 1, .32), a0, 1.4 * a0)
    ridge = step(1.1, 2.2, np.abs(sweep))
    patch = step(.35, .5, warp(noise(rng, 1, 3, 1), 8 * noise(rng, 6, 40, 1), 8 * noise(rng, 6, 40, 1)))
    rim = np.clip(patch * (1 - patch) * 4, 0, 1)
    c = s.coat((197, 172, 136), .5, .35)
    c = paint(c, (214, 192, 156), .28 + .24 * big)
    c = paint(c, (178, 150, 114), .16 + .18 * mid)
    c = paint(c, (206, 180, 142), .45 * patch)
    straw = sum(step(2.2, 2.9, noise(rng, 90, 420, .3, x, y)) for x, y in ((1, .12), (.12, 1), (1, .3)))
    c = paint(c, (222, 200, 150), .5 * np.clip(straw, 0, 1))
    run = step(.6, 2.3, noise(rng, 6, 80, .9, 1, .045)) * step(-.5, 1, noise(rng, 1, 4))
    crack = cracks(rng, 16, .0012, 2, 40, 40) * step(.7, 1.6, noise(rng, 1, 6))
    c = shade(c, 1 + .020 * sweep, 1 - .11 * run, 1 - .30 * crack, 1 - .07 * rim)
    a, b = slopes(.0044 * big + .0036 * mid + .0013 * sweep + .0007 * ridge + .0022 * patch - .0016 * crack - .0007 * np.clip(straw, 0, 1), size)
    return c, a + .3 * s.sx, b + .3 * s.sy, .92 - .5 * crack - .1 * run + .03 * sweep, size


def limewash(S, rng):
    """Lime plaster over it, for fine rooms and the temple: smoother, brushed, rubbed at places."""
    size, s = 3.6, S['sand']
    big, mid = noise(rng, 1, 5, 1.2), noise(rng, 5, 30, 1.2)
    brush = warp(noise(rng, 4, 110, .9, 1, .10), 9 * noise(rng, 1, 3), 14 * noise(rng, 1, 3))
    worn = step(.2, 3, noise(rng, 2, 14, 1.1))
    crack = cracks(rng, 11, .0010, 2, 36, 50) * step(.5, 1.5, noise(rng, 1, 6))
    c = s.coat((224, 218, 204), .24, .2)
    c = paint(c, (232, 227, 213), .24 + .13 * big)
    c = paint(c, (208, 198, 178), .08 + .08 * mid)
    c = paint(c, (204, 184, 150), .11 * worn)
    c = shade(c, 1 + .010 * brush, 1 - .26 * crack)
    a, b = slopes(.0032 * big + .0024 * mid + .0004 * brush - .0008 * worn - .0010 * crack, size)
    return c, a + .16 * s.sx, b + .16 * s.sy, .92 - .45 * crack - .02 * worn, size


def earth(S, rng):
    """Streets and courts: beaten earth, ash and gravel trodden in, broken pottery everywhere, as in every dig."""
    size, s, g = 3.4, S['sand'], S['gravel']
    k = step(-.2, 1.3, noise(rng, 2, 12, 1))
    foot = noise(rng, 7, 34, .8)
    c = s.coat((176, 150, 116), .75, .35)
    c = shade(c, 1 + (np.clip(np.exp(g.lum * 1.5), .3, 3) - 1) * .55 * k)
    c = paint(c, (198, 174, 138), .22 + .2 * noise(rng, 1, 5))
    c = paint(c, (134, 118, 98), .28 * step(.4, 2, noise(rng, 2, 14, 1)))
    pot = step(2.55, 2.85, noise(rng, 22, 170, .5))
    chip = step(2.6, 3.0, noise(rng, 26, 220, .45))
    c = paint(c, (178, 104, 70), .75 * pot)
    c = paint(c, (212, 200, 174), .7 * chip)
    a, b = slopes(.0050 * noise(rng, 2, 14, 1.1) + .0022 * foot + .0030 * pot + .0032 * chip, size)
    return c, a + .5 * s.sx + .8 * k * g.sx, b + .5 * s.sy + .8 * k * g.sy, s.h, size


def reed(S, rng):
    """Reed and rush, side by side, tied across: mats, screens, ceilings."""
    size, n = 1.2, 44
    q = V * n + .10 * noise(rng, 1, 6, 1, 1, .4)
    i = np.floor(q).astype(int) % n
    f = q - np.floor(q)
    lv = rng.normal(0, 1, n)[i]
    round_ = np.sqrt(np.clip(1 - (2 * f - 1) ** 2, 0, 1))
    knot = np.exp(-(((U * 3 + rng.random(n)[i]) % 1 - .5) * size / 3 / .004) ** 2)
    tie = np.exp(-(((U * 3) % 1 - .5) * size / 3 / .016) ** 2) * (.6 + .4 * np.sin(2 * np.pi * V * n))
    c = np.ones((N, N, 3)) * (np.array((190, 160, 104)) / 255.) ** 2.2
    c = shade(c, np.exp(.13 * lv + .06 * noise(rng, 6, 300, .5, .05, 1)), .28 + .72 * round_, 1 - .25 * knot)
    c = paint(c, (92, 66, 38), .95 * np.clip(tie, 0, 1))
    a, b = slopes(.0085 * round_ + .0012 * knot + .004 * np.clip(tie, 0, 1), size)
    return c, np.clip(a, -1.3, 1.3), np.clip(b, -1.3, 1.3), .35 + .65 * round_, size


def hide(S, rng):
    """The coat of cattle, donkeys and goats: short hair that lies down and turns a little, with worn and dusty spots."""
    size = .7
    hair = noise(rng, 24, 460, .25, .22, 1.6) + .6 * noise(rng, 60, 500, .2, .2, 1.8)
    tuft = noise(rng, 7, 40, .7, .6, 1.2)
    c = np.ones((N, N, 3)) * .72 * (1 + .12 * hair + .07 * tuft + .05 * noise(rng, 1, 6, 1))[..., None]
    c = paint(c, (206, 190, 164), .22 * step(.7, 2.2, noise(rng, 2, 12, 1)))
    a, b = slopes(.00009 * hair + .00022 * tuft, size)
    return c, np.clip(a, -.9, .9), np.clip(b, -.9, .9), .7 + .1 * hair, size


KINDS = [limestone, polished, masonry, ashlar, plaster, mudbrick, cedar, earth, steppe, rock, cloth, limewash, reed, hide]  # the viewer knows the first ten by their place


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
        if fn in (limestone, polished, plaster, limewash):  # shallow hollows catch little dirt
            lo = lo - 1.2 * (hi - lo)
        for k, a in enumerate((sx * .5 + .5, sy * .5 + .5, (hollow - lo) / (hi - lo + 1e-9))):
            form[k, s] = np.clip(a, 0, 1) * 255 + .5
        meta.append({'name': fn.__name__, 'size': size, 'mean': [round(float(v), 4) for v in c.mean((0, 1))]})
        print(fn.__name__, meta[-1], 'slope', round(float(sx.std()), 3), flush=True)
    Image.fromarray(col).save(os.path.join(OUT, 'colour.webp'), quality=74, method=5)
    for k, name in enumerate(('slope-x', 'slope-y', 'hollow')):
        Image.fromarray(form[k]).save(os.path.join(OUT, name + '.webp'), quality=(46, 46, 40)[k], method=5)
    Image.fromarray(np.concatenate(T.STONES).astype(np.uint8)).save(os.path.join(OUT, 'stones.webp'), lossless=True, method=6)
    with open(os.path.join(OUT, 'surfaces.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'_doc': 'Written by tools/places/ugarit/surfaces.py. Do not edit.', 'px': N, 'layers': meta}, fh, indent=1)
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
