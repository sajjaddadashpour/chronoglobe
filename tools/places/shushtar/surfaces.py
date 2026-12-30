"""The surfaces of Shushtar: warm sandstone and pebble rock, rubble walls in lime and ash mortar, large squared blocks, baked brick laid in gypsum,
gypsum and clay plaster, mud brick, palm bark and palm mats.

    python tools/places/shushtar/surfaces.py [sheet.jpg]      # numpy, pillow; fetches the scans once

Writes public/places/shushtar/surfaces/*.webp and surfaces.json, in the format of tools/places/textures.py. The viewer takes them in place of
the shared set, because site.json says so ("surfaces" under "view"). The grain comes from CC0 scans by Poly Haven and ambientCG. None of them shows
Shushtar. Beds, pebbles, bricks, joints and colours are drawn here; the colours follow descriptions of the site.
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
from textures import N, U, V, noise, paint, shade, slopes, step, warp  # noqa: E402

spec = importlib.util.spec_from_file_location('machu_surfaces', os.path.join(HERE, '..', 'machu-picchu', 'surfaces.py'))
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'shushtar', 'surfaces')
lin = lambda *c: (np.array(c) / 255.) ** 2.2


def sandstone(S, rng):  # one dressed face, seen close: grains, thin beds, a few pebbles
    size, r = 1.8, S['rock']
    beds = warp(noise(rng, 3, 30, 1.0, 1, .35), 0 * U, 20 * noise(rng, 1, 5, 1.2))
    c = r.coat((190, 158, 116), .55, .4)
    c = paint(c, (208, 184, 146), np.clip(.24 + .22 * beds, 0, .7))
    c = paint(c, (166, 118, 76), .34 * step(.5, 1.8, noise(rng, 2, 20, .9)))
    pit = step(1.3, 2.2, noise(rng, 12, 90, .7))
    c = shade(c, 1 - .30 * pit, 1 + .05 * noise(rng, 120, 500, .2))
    a, b = slopes(.0035 * noise(rng, 2, 20, 1.1) + .0005 * beds - .004 * pit, size)
    return c, a + .5 * r.sx, b + .5 * r.sy, np.clip(1 - .6 * pit, 0, 1), size


def gypsumfloor(S, rng):  # floors and channel beds coated with lime and ash mortar, worn
    size, s = 2.6, S['sand']
    ck = T.cracks(rng, 26, .0030, 2, 60, 20) * step(-.2, 1.2, noise(rng, 1, 6))
    c = s.coat((176, 164, 142), .55, .3)
    c = paint(c, (150, 134, 110), np.clip(.22 + .24 * noise(rng, 1, 9, 1), 0, .7))
    c = paint(c, (204, 196, 178), .35 * step(.2, 1.7, noise(rng, 2, 16, 1)))
    c = shade(c, 1 - .5 * ck)
    a, b = slopes(.004 * noise(rng, 1, 9, 1.2) - .003 * ck, size)
    return c, a + .5 * s.sx, b + .5 * s.sy, np.clip(1 - .7 * ck, 0, 1), size


WALL = [(420, .15, .24, .48, .70), (1500, .09, .15, .50, .80), (3600, .05, .09, .5, .95), (6000, .03, .05, .5, 1.), (9000, .016, .03, .5, 1.)]


def tinted(c, tone, k=.8):  # granite's grey stones turned to sandstone, each keeping its own depth of tone
    lum = c @ np.array([.3, .5, .2])
    return c * (1 - k) + (lum / lum.mean())[..., None] * lin(*tone) * k


def rubble(S, rng):  # walls of the mills and banks: river stones and broken sandstone in lime and ash mortar
    c, a, b, h, size, deep, who, stones = M.rubble(S, rng, 2.6, WALL, (190, 178, 154), .10, deep=.034, joint=.016, tone=(180, 160, 128))
    warm = rng.normal(0, 1, len(stones))[who]
    q = tinted(c, (178, 150, 112), .72)
    q = paint(q, (170, 116, 78), np.clip(.16 * warm, 0, .34))
    q = paint(q, (128, 122, 108), np.clip(-.18 * warm, 0, .36))
    drip = step(.5, 2.2, noise(rng, 5, 70, .9, 1, .07)) * step(-.5, 1, noise(rng, 1, 4))
    return shade(q, 1 - .22 * drip), a, b, h, size, deep, who, stones


def ashlar(S, rng):  # the great squared blocks of the dams, about half a metre high, edges knocked round by eighteen centuries of floods
    c, a, b, h, size, deep, who, seat = M.ashlar(S, rng)
    k = 1.7
    warm = rng.normal(0, 1, who.max() + 1)[who]
    q = tinted(c, (182, 152, 112), .84)
    q = paint(q, (160, 106, 66), np.clip(.15 * warm, 0, .32))
    q = paint(q, (206, 188, 156), np.clip(-.18 * warm, 0, .36))
    drip = step(.6, 2.2, noise(rng, 5, 70, .9, 1, .07)) * step(-.5, 1, noise(rng, 1, 4))
    q = shade(q, 1 - .26 * drip)
    return q, a, b, h, size * k, deep * k, who, [(x * k, y * k) for x, y in seat]


def plaster(S, rng):  # clay plaster with chaff over brick, washed by rain
    size, s = 2.8, S['sand']
    palm = warp(noise(rng, 5, 18, 1, 1, .6), 50 * noise(rng, 1, 5, 1.2), 50 * noise(rng, 1, 5, 1.2))
    ck = T.cracks(rng, 34, .0036, 2, 60, 16) * step(-.4, 1.2, noise(rng, 1, 6))
    straw = step(2.0, 2.7, noise(rng, 70, 330, .3, 1, .10)) + step(2.0, 2.7, noise(rng, 70, 330, .3, .10, 1))
    c = shade(s.coat((196, 168, 128), .6, .3), 1 + .05 * noise(rng, 2, 14, 1), 1 - .45 * ck)
    c = paint(c, (222, 200, 156), .4 * np.clip(straw, 0, 1))
    a, b = slopes(.005 * noise(rng, 1, 6, 1.2) + .0020 * palm + .0006 * straw - .004 * ck, size)
    return c, a + .4 * s.sx, b + .4 * s.sy, np.clip(1 - .6 * ck, 0, 1), size


def bricks(S, rng, size, rows, cols, joint, tone, mortar, wear):
    s = S['sand']
    q = (V * rows + noise(rng, 2, 9) * .05) % rows
    r = np.floor(q).astype(int)
    p = (U * cols + .5 * (r % 2) + noise(rng, 2, 9) * .04) % cols
    k = np.floor(p).astype(int)
    fx, fy = p - k, q - r
    w, h = size / cols, size / rows
    d = np.minimum(np.minimum(fx, 1 - fx) * w, np.minimum(fy, 1 - fy) * h) + .0022 * noise(rng, 14, 140, .7)
    lv, warm, tx, ty, out = (rng.normal(0, 1, (rows, cols))[r, k] for _ in range(5))
    b = step(joint * .45, joint * .45 + .007, d)
    broken = step(1.4, 2.0, noise(rng, 10, 60, .9) + .5 * out) * b
    c = np.ones((N, N, 3)) * lin(*tone)
    c = shade(c, np.exp(.55 * s.lum), np.exp(.17 * lv))
    c = paint(c, (206, 176, 118), np.clip(.20 * warm, 0, .5))  # yellow and greenish bricks from the hot heart of the kiln, red ones from its edge
    c = paint(c, (168, 92, 62), np.clip(-.22 * warm, 0, .5))
    c = paint(c, (92, 78, 62), .30 * step(1.3, 2.2, noise(rng, 8, 70, .8)))
    c = shade(c, 1 - .28 * broken)
    m = shade(s.coat(mortar, .7, .3), .72 + .28 * step(-.01, .006, d))
    c = c * b[..., None] + m * (1 - b[..., None])
    drip = step(.5, 2.2, noise(rng, 5, 70, .9, 1, .07)) * step(-.5, 1, noise(rng, 1, 4))
    c = shade(c, 1 - .18 * drip)
    H = wear * b * (1 + .35 * out) + .010 * b * ((fx - .5) * tx + (fy - .5) * ty) * .5 - .008 * broken + .0012 * noise(rng, 20, 160, .8)
    a, e = slopes(H, size)
    return c, a + .35 * s.sx, e + .35 * s.sy, np.clip(.35 + .65 * b - .25 * broken, 0, 1), size


def brick(S, rng):  # baked bricks, 24 by 5 cm on their faces, in gypsum mortar (the sizes measured in the arches of the dam-bridge)
    return bricks(S, rng, 1.82, 28, 7, .014, (176, 132, 92), (198, 186, 162), .007)


def timber(S, rng):
    return M.timber(S, rng)


def earth(S, rng):  # river clay and silt, trodden, with pebbles
    size, s, g = 3.4, S['sand'], S['gravel']
    c = s.coat((172, 144, 106), .8, .35)
    c = paint(c, (196, 172, 134), np.clip(.25 + .24 * noise(rng, 1, 9, 1), 0, .7))
    peb = step(.35, .95, g.lum)
    c = paint(c, (188, 172, 146), .5 * peb)
    a, b = slopes(.008 * noise(rng, 2, 14, 1.1), size)
    return c, a + .5 * s.sx + .7 * g.sx, b + .5 * s.sy + .7 * g.sy, np.clip(.8 + .1 * noise(rng, 5, 40), .2, 1), size


def steppe(S, rng):  # winter pasture of the plain: thin green over pale clay
    size, d, g = 6.0, S['straw'], S['gravel']
    big, mid = noise(rng, 1, 6, 1), noise(rng, 5, 40, 1)
    c = d.coat((158, 146, 100), 1.0, .6)
    c = paint(c, (186, 160, 118), .3 + .3 * big)
    c = shade(c, np.clip(np.exp(g.lum * .8), .4, 2.2))
    c = paint(c, (112, 124, 62), .62 * step(-.4, 1.4, mid))
    a, b = slopes(.012 * mid + .02 * big, size)
    return c, a + .7 * d.sx + .5 * g.sx, b + .7 * d.sy + .5 * g.sy, d.h, size


def rock(S, rng):  # its name in the viewer: the cliffs. Massive brown sandstone, faint beds, weathered hollows, strings of river pebbles
    size, r, p, m = 7.0, S['rock'], S['gravel'], S['moss']
    sway = 14 * noise(rng, 1, 3, 1.3) + 3 * noise(rng, 6, 24, 1.2)
    bed = warp(noise(rng, 2, 12, 1.0, 1, .10), 0 * U, sway)
    fine = warp(noise(rng, 8, 60, .9, 1, .30), 0 * U, sway)
    lump = noise(rng, 2, 18, 1.1)
    stony = step(.75, 1.5, warp(noise(rng, 1, 6, .8, 1, .14), 0 * U, sway) + .3 * noise(rng, 3, 20, 1))
    hollow = step(1.05, 1.9, noise(rng, 7, 34, .9, 1, .55) + .45 * bed)  # wind and water have eaten small hollows along the softer beds
    crack = T.cracks(rng, 9, .0026, 2, 40, 34) * step(-.3, 1.0, noise(rng, 1, 5))
    c = r.coat((182, 146, 108), 1.05, .4)
    c = shade(c, np.clip(np.exp(.35 * m.lum), .6, 1.5))
    c = paint(c, (208, 180, 140), np.clip(.20 + .16 * bed + .10 * lump, 0, .6))
    c = paint(c, (150, 106, 72), np.clip(-.14 * bed + .12 * fine + .06, 0, .5))
    c = paint(c, (186, 172, 148), .55 * stony * step(.1, .8, p.lum))
    c = paint(c, (104, 84, 64), .34 * step(.9, 2.1, noise(rng, 3, 50, .9, 1, .6)))
    c = shade(c, 1 - .40 * crack, 1 - .38 * hollow)
    a, b = slopes(.045 * lump + .020 * bed + .008 * fine - .035 * hollow - .02 * crack, size)
    return c, a + .8 * r.sx + .4 * m.sx + .9 * stony * p.sx, b + .8 * r.sy + .4 * m.sy + .9 * stony * p.sy, np.clip(1 - .5 * crack - .6 * hollow, 0, 1), size


def cloth(S, rng):
    return T.cloth(S, rng)


def mudbrick(S, rng):
    return bricks(S, rng, 2.8, 20, 8, .022, (178, 146, 104), (168, 140, 102), .008)


def palmbark(S, rng):  # the trunk of a date palm: rows of cut leaf feet, crossing in two spirals
    size, s = 1.2, S['bark']
    a, b = (U * 6 + V * 6) % 1, (U * 6 - V * 6) % 1
    u, v = abs(a - .5) * 2, abs(b - .5) * 2
    foot = 1 - np.maximum(u, v) + .06 * noise(rng, 8, 60, .9)
    tip = ((a + 1 - b) % 1)
    fib = noise(rng, 30, 300, .4, 1, .12)
    c = shade(s.coat((132, 108, 80), .9, .4), np.clip(.45 + 1.1 * foot, .3, 1.15), 1 + .10 * fib)
    c = paint(c, (172, 146, 108), .35 * step(.45, .8, foot))
    H = .034 * step(.0, .55, foot) + .010 * tip * foot
    x, y = slopes(H + .0012 * fib, size)
    return c, .7 * x + .6 * s.sx, .7 * y + .6 * s.sy, np.clip(foot * 1.6, 0, 1), size


def reed(S, rng):  # mats and roofs of palm leaf and reed
    return M.ichu(S, rng)


def cobbles(S, rng):  # ways: river stones and worn slabs set in clay
    c, a, b, h, size, deep, *_ = M.rubble(S, rng, 2.4, [(300, .15, .24, .62, .95), (1800, .08, .14, .6, 1.), (5000, .04, .08, .6, 1.), (8000, .018, .04, .6, 1.)], (160, 136, 102), .1, .020, .014, polish=.45)
    return tinted(c, (176, 150, 114), .75), a, b, h, size


# The viewer knows the first ten by number (render.mjs): 0, 2 and 3 lose most of their colour, 0, 1, 4 and 7 are turned to hide repeats, 7 to 9 make the open ground.
KINDS = [sandstone, gypsumfloor, rubble, ashlar, plaster, brick, timber, earth, steppe, rock, cloth, mudbrick, palmbark, reed, cobbles]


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
    marks = np.zeros((N * 2, N), np.uint8)
    for i, (fn, (c, sx, sy, hollow, size, *more)) in enumerate(zip(KINDS, made)):
        s, c = slice(i * N, (i + 1) * N), np.clip(c, 0, 1)
        col[s] = c ** (1 / 2.2) * 255 + .5
        lo, hi = np.percentile(hollow, [1, 99])
        if more:  # its height, for the depth between the stones
            lo, hi = 0, 1
        elif fn not in (rock, palmbark, timber, brick):  # shallow hollows are not black
            lo -= 1.0 * (hi - lo)
        for k, a in enumerate((sx * .5 + .5, sy * .5 + .5, (hollow - lo) / (hi - lo + 1e-9))):
            form[k, s] = np.clip(a, 0, 1) * 255 + .5
        meta.append({'name': fn.__name__, 'size': size, 'mean': [round(float(v), 4) for v in c.mean((0, 1))], **({'deep': round(more[0], 4)} if more else {})})
        if i in (2, 3):  # which stone each point belongs to, also across the edge of the tile, so that no two copies have the same tone
            who, seat = more[1], np.array([q[:2] for q in more[2]]) / size
            du, dv = (np.round((A - seat[who, k])).astype(int) for k, A in ((0, U), (1, V)))
            marks[(i - 2) * N:(i - 1) * N] = who % 42 * 6 + (du + 1) * 3 + np.clip(dv, -1, 1) + 1
        print(fn.__name__, meta[-1]['mean'], 'slope', round(float(sx.std()), 3), flush=True)
    Image.fromarray(col).save(os.path.join(OUT, 'colour.webp'), quality=74, method=4)
    for k, name in enumerate(('slope-x', 'slope-y', 'hollow')):
        Image.fromarray(form[k]).save(os.path.join(OUT, name + '.webp'), quality=(42, 42, 54)[k], method=4)
    Image.fromarray(marks).save(os.path.join(OUT, 'stones.webp'), lossless=True, method=6)
    with open(os.path.join(OUT, 'surfaces.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'_doc': 'Written by tools/places/shushtar/surfaces.py. Do not edit.', 'px': N, 'layers': meta}, fh, indent=1)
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
