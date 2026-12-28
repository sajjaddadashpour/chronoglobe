"""The surfaces of Machu Picchu: living granite, walls of field stone set in clay, fitted granite, terrace walls grown over with lichen,
paving, clay floors and plaster, roof grass, mountain turf and forest rock.

    python tools/places/machu-picchu/surfaces.py [sheet.jpg]      # numpy, pillow; fetches the scans once

Writes public/places/machu-picchu/surfaces/*.webp and surfaces.json, in the format of tools/places/textures.py. The viewer takes them in
place of the shared set, because site.json says so ("surfaces" under "view"). The grain comes from CC0 scans by Poly Haven and ambientCG (rock_05,
mossy_rock, sandstone_cracks, forrest_ground_03, aerial_grass_rock, bark_brown_02, brown_planks_04). None of them shows Machu Picchu.
Stones, joints, lichen and colours are drawn here.
"""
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

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'machu-picchu', 'surfaces')
lin = lambda *c: (np.array(c) / 255.) ** 2.2


def speckle(rng):
    """Granite seen close: pale feldspar, clear grey quartz, black mica."""
    return step(1.0, 1.5, noise(rng, 110, 420, .4)), step(1.35, 1.8, noise(rng, 160, 480, .3))


def lichen(c, rng, much=1.):
    grey = step(1.0, 1.5, noise(rng, 5, 70, .9)) * step(-.2, 1.2, noise(rng, 1, 5))
    dark = step(.9, 1.9, noise(rng, 2, 40, 1.0))
    c = paint(c, (92, 92, 84), .42 * much * dark)
    c = paint(c, (196, 200, 188), .55 * much * grey)
    c = paint(c, (178, 150, 74), .5 * much * step(1.9, 2.4, noise(rng, 6, 80, .9)))
    return paint(c, (88, 98, 56), .40 * much * step(.9, 2.0, noise(rng, 2, 30, 1.)))


def granite(S, rng):  # living rock and large blocks: white-grey granite, weathered
    size, r = 3.0, S['rock']
    pale, black = speckle(rng)
    c = r.coat((168, 165, 156), .75, .4)
    c = paint(c, (206, 202, 192), .30 * pale)
    c = paint(c, (66, 64, 62), .42 * black)
    c = lichen(c, rng, .8)
    pit = step(1.4, 2.3, noise(rng, 6, 50, .9))
    c = shade(c, 1 - .25 * pit)
    a, b = slopes(.009 * noise(rng, 2, 14, 1.2) - .005 * pit + .0005 * pale, size)
    return c, a + .6 * r.sx, b + .6 * r.sy, np.clip(1 - .6 * pit, 0, 1), size


def clayfloor(S, rng):  # beaten clay with grit
    size, s, g = 3.0, S['sand'], S['gravel']
    c = s.coat((160, 147, 128), .45, .35)
    c = paint(c, (190, 172, 142), np.clip(.25 + .2 * noise(rng, 1, 9, 1), 0, .7))
    c = paint(c, (112, 100, 84), .35 * step(.3, 2., noise(rng, 1, 8, 1)))
    grit = step(.5, 1.2, g.lum)
    c = paint(c, (196, 190, 178), .45 * grit)
    a, b = slopes(.004 * noise(rng, 1, 7, 1.2) + .0012 * noise(rng, 10, 60, 1), size)
    return c, a + .4 * s.sx + .4 * g.sx, b + .4 * s.sy + .4 * g.sy, np.clip(.8 + .1 * noise(rng, 4, 30), 0, 1), size


def ashlar(S, rng):  # fitted granite: no mortar, courses that sink and rise a little, each face swelling from its joints
    size, r, rows = 3.2, S['rock'], 8
    e = np.cumsum(rng.uniform(.72, 1.28, rows))
    e = np.concatenate([[0], e / e[-1]])
    wob = lambda k: k * noise(rng, 1, 5, 1.4) / N
    y = (V + wob(7)) % 1
    x = (U + wob(5)) % 1
    row = np.clip(np.searchsorted(e, y, side='right') - 1, 0, rows - 1)
    lo, hi = e[row], e[row + 1]
    d, who = np.minimum(y - lo, hi - y), np.zeros((N, N), int)
    for k in range(rows):
        n = int(rng.integers(5, 8))
        w = np.cumsum(rng.uniform(.6, 1.4, n))
        w = np.concatenate([[0], w / w[-1]])
        m = row == k
        q = (x + rng.random() + .10 * (y - lo) * rng.uniform(-1, 1)) % 1
        i = np.clip(np.searchsorted(w, q, side='right') - 1, 0, n - 1)
        d = np.where(m, np.minimum(d, np.minimum(q - w[i], w[i + 1] - q)), d)
        who = np.where(m, k * 10 + i, who)
    d = d * size
    joint = 1 - step(.0015, .0065, d)
    swell = 1 - (1 - np.clip(d / .075, 0, 1)) ** 2.4
    tone, tx, ty, kind = (rng.normal(0, 1, 100)[who] for _ in range(4))
    pale, black = speckle(rng)
    c = r.coat((182, 179, 170), .55, .3)
    c = shade(c, np.exp(.075 * tone))
    c = paint(c, (188, 172, 146), np.clip(.14 * kind, 0, .3))
    c = paint(c, (214, 210, 200), .25 * pale)
    c = paint(c, (74, 72, 70), .34 * black)
    c = lichen(c, rng, .45)
    c = shade(c, 1 - .72 * joint, .86 + .14 * step(0, .03, d))
    a, b = slopes(.020 * swell + .0012 * noise(rng, 20, 90, 1), size)
    return c, a + .30 * r.sx + .02 * tx, b + .30 * r.sy + .02 * ty, np.clip(1 - .85 * joint, 0, 1), size


def rubble(S, rng, size, n, clay, moss, flat):
    """Stones as they come, the flatter ones laid on their beds, with clay and small stones between them."""
    r, s = S['rock'], S['sand']
    q = rng.random((n, 2))
    for _ in range(3):  # move the points apart, so that no two stones are slivers
        d = q[:, None] - q[None]
        d -= np.round(d)
        l = np.hypot(d[..., 0], d[..., 1] * flat) + 1e-6
        push = np.clip(.75 / np.sqrt(n) - l, 0, None) / l
        np.fill_diagonal(push, 0)
        q = (q + .35 * (d * push[..., None]).sum(1)) % 1
    d1, d2, who = cells(q, (1, flat))
    wob = lambda: 7 * noise(rng, 3, 12, 1.4) + .5 * noise(rng, 20, 60, 1)
    dx, dy = wob(), wob()
    e = warp(d2 - d1, dx, dy) * size
    top = step(.012, .055, e)
    round_ = 1 - (1 - np.clip(e / (.42 * size / np.sqrt(n)), 0, 1)) ** 2.2
    tone, tx, ty, kind = (rng.normal(0, 1, n)[who] for _ in range(4))
    pale, black = speckle(rng)
    c = r.coat((164, 160, 150), .75, .4)
    c = shade(c, np.exp(.17 * tone))
    c = paint(c, (182, 160, 128), np.clip(.2 * kind, 0, .45))
    c = paint(c, (208, 204, 194), .22 * pale)
    c = paint(c, (70, 68, 64), .30 * black)
    c = lichen(c, rng, moss)
    fill = s.coat(clay, .8, .4)
    chips = step(1.0, 1.5, noise(rng, 30, 120, .8))
    fill = paint(fill, (150, 146, 136), .6 * chips)
    k = top[..., None]
    c = shade(c * k + fill * (1 - k), .55 + .45 * step(.0, .05, e))
    a, b = slopes(.045 * round_ + .004 * noise(rng, 8, 40, 1) * top + .006 * chips * (1 - top), size)
    return c, a + (.55 * r.sx + .11 * tx) * top, b + (.55 * r.sy + .11 * ty) * top, np.clip(.25 + .75 * top, 0, 1), size


def pirka(S, rng):  # house walls: field stone in clay
    return rubble(S, rng, 2.8, 105, (150, 124, 92), .6, 1.32)


def plaster(S, rng):  # clay plaster with straw
    size, s = 2.4, S['sand']
    palm = warp(noise(rng, 5, 18, 1, 1, .6), 50 * noise(rng, 1, 5, 1.2), 50 * noise(rng, 1, 5, 1.2))
    ck = T.cracks(rng, 40, .0040, 2, 60, 16) * step(-.4, 1.2, noise(rng, 1, 6))
    straw = step(2.0, 2.7, noise(rng, 70, 330, .3, 1, .10)) + step(2.0, 2.7, noise(rng, 70, 330, .3, .10, 1))
    c = shade(s.coat((186, 128, 92), .7, .3), 1 + .05 * noise(rng, 2, 14, 1), 1 - .45 * ck)
    c = paint(c, (208, 176, 120), .4 * np.clip(straw, 0, 1))
    a, b = slopes(.005 * noise(rng, 1, 6, 1.2) + .0022 * palm + .0006 * straw - .004 * ck, size)
    return c, a + .4 * s.sx, b + .4 * s.sy, np.clip(1 - .6 * ck, 0, 1), size


def paving(S, rng):  # ways: worn flat stones in trodden earth
    c, a, b, h, size = rubble(S, rng, 3.4, 64, (122, 104, 80), .35, 1.05)
    return c, .45 * a, .45 * b, np.clip(h + .2, 0, 1), size


def timber(S, rng):  # poles and beams, smoked brown
    size, w = 1.5, S['plank']
    split = step(1.9, 2.7, noise(rng, 4, 200, .6, 9, 1))
    c = shade(w.coat((136, 104, 72), .9, .35), 1 + .08 * noise(rng, 4, 220, .5, 9, 1), 1 - .55 * split)
    a, b = slopes(.0016 * noise(rng, 5, 14, .6, 1, 1.2) - .0024 * split, size)
    return c, a + .5 * w.sx, b + .5 * w.sy, 1 - .6 * split, size


def earth(S, rng):  # dark mountain soil with chips of granite
    size, s, g = 3.6, S['sand'], S['gravel']
    c = s.coat((104, 86, 62), .9, .4)
    c = paint(c, (138, 118, 88), np.clip(.25 + .24 * noise(rng, 1, 9, 1), 0, .7))
    peb = step(.35, .95, g.lum)
    c = paint(c, (178, 172, 160), .55 * peb)
    straw = step(2.1, 2.8, noise(rng, 60, 300, .3, 1, .10)) + step(2.1, 2.8, noise(rng, 60, 300, .3, .12, 1))
    c = paint(c, (182, 158, 100), .5 * np.clip(straw, 0, 1))
    a, b = slopes(.010 * noise(rng, 2, 14, 1.1), size)
    return c, a + .5 * s.sx + .7 * g.sx, b + .5 * s.sy + .7 * g.sy, np.clip(.8 + .1 * noise(rng, 5, 40), .2, 1), size


def grass(S, rng):  # short mountain turf
    d, g, m = S['straw'], S['gravel'], S['moss']
    blade = noise(rng, 60, 460, .35, 1, .30) + noise(rng, 60, 460, .35, .30, 1)
    tuft = noise(rng, 10, 60, .8)
    c = d.coat((94, 106, 54), .9, .35)
    c = paint(c, (66, 86, 38), .38 + .22 * tuft)
    c = paint(c, (150, 146, 80), .28 * step(.2, 1.9, noise(rng, 3, 40, .9)))
    c = shade(c, np.clip(1 + .16 * blade, .5, 1.6), np.clip(np.exp(.4 * g.lum), .6, 1.4))
    a, b = slopes(.009 * tuft + .0012 * blade + .02 * noise(rng, 1, 6, 1), 5.)
    return c, a + .6 * d.sx + .2 * m.sx, b + .6 * d.sy + .2 * m.sy, np.clip(.6 + .2 * tuft + .1 * blade, 0, 1), 5.


def rock(S, rng):  # its name in the viewer: the granite of the cliffs, with moss and streaks
    size, r, m = 7.0, S['rock'], S['moss']
    crack = T.cracks(rng, 16, .004, 2, 40, 26)
    c = r.coat((140, 137, 128), .95, .5)
    c = paint(c, (92, 92, 86), .45 * step(.2, 1.8, noise(rng, 2, 40, .8, 3, .4)))
    c = paint(c, (76, 92, 44), .62 * step(.45, 1.5, noise(rng, 2, 40, .9)))
    c = shade(c, 1 - .55 * crack, np.clip(np.exp(.3 * m.lum), .6, 1.5))
    a, b = slopes(.05 * noise(rng, 2, 14, 1.2) - .03 * crack, size)
    return c, a + .8 * r.sx + .3 * m.sx, b + .8 * r.sy + .3 * m.sy, np.clip(1 - .6 * crack, 0, 1), size


def cloth(S, rng):
    return T.cloth(S, rng)


def ichu(S, rng):  # roof grass laid in bundles, silver where the rain reaches it
    size = 1.4
    lean = 7 * noise(rng, 2, 9, 1.1)
    st = warp(noise(rng, 24, 330, .30, .035, 1), lean, 0 * lean)
    fat = warp(noise(rng, 8, 40, .5, .07, 1), lean, 0 * lean)
    ends = step(1.7, 2.3, noise(rng, 60, 400, .3, .16, 1))
    c = np.ones((N, N, 3)) * lin(166, 146, 106)
    c = shade(c, np.clip(1 + .30 * st, .35, 2.), np.clip(1 + .15 * fat, .55, 1.5))
    c = paint(c, (128, 118, 98), np.clip(.45 + .10 * noise(rng, 2, 9, 1), 0, .85))
    c = paint(c, (92, 96, 58), .14 * step(.8, 2., noise(rng, 2, 14, 1)))
    c = paint(c, (224, 202, 146), .45 * ends)
    y = (V * 4 + .22 * noise(rng, 3, 14, 1.2) + .10 * noise(rng, 30, 200, .5, 1, .1)) % 1  # four courses: cut tips over the shade of the next one
    tip, under = step(.80, .97, y), step(.0, .05, y) * (1 - step(.05, .34, y))
    c = shade(c, 1 - .58 * under, 1 + .22 * tip)
    a, b = slopes(.00024 * st + .0014 * fat + .0002 * ends + .012 * y, size)
    return c, a, b, np.clip((.62 + .22 * st + .14 * fat) * (1 - .55 * under), 0, 1), size


def hide(S, rng):  # hide and wool with the hair on
    size = .7
    lean = 40 * noise(rng, 1, 6, 1.1)
    hair = warp(noise(rng, 40, 480, .35, 1, .10), lean, .4 * lean)
    c = shade(np.ones((N, N, 3)) * .42, np.clip(1 + .28 * hair, .3, 2), 1 + .14 * noise(rng, 1, 9, 1))
    a, b = slopes(.0006 * hair + .002 * noise(rng, 3, 20, 1), size)
    return c, a, b, np.clip(.6 + .2 * hair, 0, 1), size


def terrace(S, rng):  # terrace walls: larger stones, fewer joints filled, moss in the shade
    return rubble(S, rng, 3.5, 120, (104, 92, 66), 1.0, 1.25)


def bark(S, rng):
    size, s = 1.5, S['bark']
    c = paint(s.coat((120, 104, 84), 1.0, .4), (128, 138, 108), .34 * step(.3, 1.8, noise(rng, 2, 24, .9)))
    a, b = slopes(.004 * noise(rng, 3, 30, .8, 1, .3), size)
    return shade(c, 1 + .06 * noise(rng, 1, 8, 1)), a + 1.0 * s.sx, b + 1.0 * s.sy, s.h, size


# The viewer knows the first ten by number (render.mjs): 0, 2 and 3 lose most of their colour, 0, 1, 4 and 7 are turned to hide repeats, 7 to 9 make the open ground.
KINDS = [granite, clayfloor, ashlar, pirka, plaster, paving, timber, earth, grass, rock, cloth, ichu, hide, terrace, bark]


def main():
    os.makedirs(OUT, exist_ok=True)
    tar = T.scans()
    P = lambda n, **k: T.Scan(tar, f'{n}_2k_jpg', f'{n}_diff_2k.jpg', f'{n}_nor_2k.jpg', **k)
    S = {'rock': P('rock_05', marks=[(.645, .385, .07), (.94, .585, .09), (.07, .79, .10), (.30, .805, .06), (.46, .815, .07), (.70, .41, .05)]), 'moss': P('mossy_rock'), 'sand': P('sandstone_cracks'),
         'straw': P('forrest_ground_03'), 'gravel': P('aerial_grass_rock', flat=24), 'bark': P('bark_brown_02'), 'plank': P('brown_planks_04')}
    n = len(KINDS)
    col, form, meta = np.zeros((N * n, N, 3), np.uint8), np.zeros((3, N * n, N), np.uint8), []
    with ThreadPool(4) as pool:
        made = pool.map(lambda fn: fn(S, np.random.default_rng(sum(map(ord, fn.__name__)))), KINDS)
    for i, (fn, (c, sx, sy, hollow, size)) in enumerate(zip(KINDS, made)):
        s, c = slice(i * N, (i + 1) * N), np.clip(c, 0, 1)
        col[s] = c ** (1 / 2.2) * 255 + .5
        lo, hi = np.percentile(hollow, [1, 99])
        if fn not in (granite, rock, bark, timber):  # shallow hollows are not black
            lo -= 1.0 * (hi - lo)
        for k, a in enumerate((sx * .5 + .5, sy * .5 + .5, (hollow - lo) / (hi - lo + 1e-9))):
            form[k, s] = np.clip(a, 0, 1) * 255 + .5
        meta.append({'name': fn.__name__, 'size': size, 'mean': [round(float(v), 4) for v in c.mean((0, 1))]})
        print(fn.__name__, meta[-1]['mean'], 'slope', round(float(sx.std()), 3), flush=True)
    Image.fromarray(col).save(os.path.join(OUT, 'colour.webp'), quality=72, method=4)
    for k, name in enumerate(('slope-x', 'slope-y', 'hollow')):
        Image.fromarray(form[k]).save(os.path.join(OUT, name + '.webp'), quality=(42, 42, 24)[k], method=4)
    Image.fromarray(np.zeros((N * 2, N), np.uint8)).save(os.path.join(OUT, 'stones.webp'), lossless=True)
    with open(os.path.join(OUT, 'surfaces.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'_doc': 'Written by tools/places/machu-picchu/surfaces.py. Do not edit.', 'px': N, 'layers': meta}, fh, indent=1)
        fh.write('\n')
    if len(sys.argv) > 1:  # a look at them, lit from the upper left
        L = np.array([-.62, .42, .66])
        sheet = Image.new('RGB', (5 * 360, 3 * 360))
        for i in range(n):
            s = slice(i * N, (i + 1) * N)
            x, y = form[0, s] / 127.5 - 1, form[1, s] / 127.5 - 1
            k = np.clip((-x * L[0] - y * L[1] + L[2]) / np.sqrt(1 + x * x + y * y), 0, 1)[..., None]
            im = Image.fromarray((np.clip((col[s] / 255.) ** 2.2 * k * 1.7, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
            sheet.paste(im.resize((356, 356), Image.LANCZOS), (i % 5 * 360, i // 5 * 360))
        sheet.save(sys.argv[1], quality=90)


if __name__ == '__main__':
    main()
