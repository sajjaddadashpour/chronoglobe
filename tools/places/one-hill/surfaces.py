"""The surfaces of the bare hill: weathered limestone, the same rock where it broke lately, the wet rock of the spring, bark, spring turf, red soil.

    python tools/places/one-hill/surfaces.py [sheet.jpg]      # numpy, pillow; fetches the scans once

Writes public/places/one-hill/surfaces/*.webp and surfaces.json, in the format of tools/places/textures.py. The grain comes from CC0 scans by
Poly Haven and ambientCG (rock_05, mossy_rock, sandstone_cracks, forrest_ground_03, aerial_grass_rock, bark_brown_02). None of them shows Jerusalem.
Runnels, pits, lichen and colours are drawn here, after descriptions of the limestones of the Judean hills.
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
from textures import N, cells, noise, paint, shade, slopes, soft, step, warp  # noqa: E402

spec = importlib.util.spec_from_file_location('stonehenge_surfaces', os.path.join(HERE, '..', 'stonehenge', 'surfaces.py'))
H = importlib.util.module_from_spec(spec)
spec.loader.exec_module(H)  # hide, bark and grass are made as at Stonehenge, in other colours
def other(place):
    s = importlib.util.spec_from_file_location(place.replace('-', '_') + '_surfaces', os.path.join(HERE, '..', place, 'surfaces.py'))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


M, W = other('machu-picchu'), other('teotihuacan')  # walls laid stone by stone, and plaited mats
M.speckle = lambda rng: (np.zeros((N, N)), np.zeros((N, N)))  # limestone has no dark crystals
OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'one-hill', 'surfaces')


def lichen(c, rng, much=1.):
    dark = step(.5, 1.7, noise(rng, 2, 40, 1.0))
    grey = step(1.0, 1.5, noise(rng, 5, 70, .9)) * step(-.2, 1.2, noise(rng, 1, 5))
    c = paint(c, (96, 98, 98), .50 * much * dark)  # the grey-black skin of tiny living things that open limestone wears
    c = paint(c, (208, 208, 198), .45 * much * grey)
    return paint(c, (196, 146, 62), .55 * much * step(2.0, 2.5, noise(rng, 6, 80, .9)))


def karst(S, rng):  # open limestone, eaten by rain: runnels, pits and a grey living skin
    size, r, m = 3.0, S['rock'], S['moss']
    run = warp(noise(rng, 7, 40, .8, 1, .16), 26 * noise(rng, 1, 5, 1.2), 26 * noise(rng, 1, 5, 1.2))
    groove = step(.5, 1.9, run)
    pit = step(1.5, 2.3, noise(rng, 6, 46, .9)) + .8 * step(1.9, 2.6, noise(rng, 22, 110, .8))
    ck = T.cracks(rng, 9, .0034, 2, 40, 40) * step(-.3, 1.2, noise(rng, 1, 6))
    c = r.coat((176, 170, 156), .85, .4)
    c = paint(c, (208, 200, 182), np.clip(.30 + .24 * noise(rng, 1, 8, 1), 0, .7))
    c = paint(c, (188, 150, 112), .34 * step(.6, 2.0, noise(rng, 1, 9, 1.1)))  # red soil washed into the pores
    c = lichen(c, rng)
    c = shade(c, 1 - .42 * np.clip(pit, 0, 1), 1 - .22 * groove, 1 - .62 * ck, np.clip(np.exp(.22 * m.lum), .7, 1.3))
    a, b = slopes(.012 * noise(rng, 2, 14, 1.2) - .010 * groove - .013 * np.clip(pit, 0, 1.3) - .012 * ck, size)
    return c, a + .75 * r.sx + .2 * m.sx, b + .75 * r.sy + .2 * m.sy, np.clip(1 - .55 * pit - .3 * groove - .5 * ck, 0, 1), size


def meleke(S, rng):  # the pale, warm limestone itself, where a face has split off not long ago
    size, r = 2.6, S['rock']
    ck = T.cracks(rng, 8, .0020, 2, 40, 40) * step(-.2, 1.3, noise(rng, 1, 6))
    chip = H.bumps(rng, 260, 40, 110, .012)
    c = r.coat((222, 206, 176), .55, .35)
    c = paint(c, (232, 192, 140), .38 * step(.0, 1.8, noise(rng, 1, 8, 1.1)))
    c = paint(c, (150, 146, 136), .30 * step(.8, 2.0, noise(rng, 2, 24, 1)))
    c = shade(c, 1 - .5 * ck, 1 + 9 * np.clip(chip + .005, -.012, .006))
    a, b = slopes(chip + .004 * noise(rng, 3, 20, 1.1) - .006 * ck, size)
    return c, a + .55 * r.sx, b + .55 * r.sy, np.clip(1 - .5 * ck + 14 * chip, 0, 1), size


def grotto(S, rng):  # the wet rock of the spring: brown, smoothed by water, with lime laid down on it
    size, r, m = 2.8, S['rock'], S['moss']
    flow = warp(noise(rng, 3, 24, .9, .3, 1), 40 * noise(rng, 1, 5, 1.2), 0 * r.lum)
    c = r.coat((120, 108, 88), .7, .4)
    c = paint(c, (176, 160, 128), .5 * step(.3, 1.8, flow))
    c = paint(c, (58, 72, 34), .60 * step(.7, 1.9, noise(rng, 2, 30, 1)))  # moss
    c = shade(c, np.clip(np.exp(.3 * m.lum), .6, 1.4), 1 + .06 * flow)
    a, b = slopes(.010 * flow + .008 * noise(rng, 2, 12, 1.2), size)
    return c, a + .4 * r.sx + .3 * m.sx, b + .4 * r.sy + .3 * m.sy, np.clip(.7 + .2 * flow, 0, 1), size


def gravel(S, rng):  # stones of the stream bed: limestone rolled round, and some brown flint
    size = 1.6
    c, h = S['sand'].coat((128, 112, 88), .8, .4), .0010 * noise(rng, 8, 90, .8)
    for n, r0, r1, up in ((2600, .006, .013, .006), (700, .013, .026, .013), (150, .026, .050, .022)):
        d1, d2, who = cells(rng.random((n, 2)), (1, 1.2))
        big, kind, tone = rng.uniform(r0, r1, n)[who], rng.random(n)[who], rng.normal(0, 1, n)[who]
        e = np.minimum((d2 - d1) * .62, big - d1)
        k = step(-.0004, .0012, e) * (rng.random(n)[who] < .8)
        dome = np.clip(e / (big * .8), 0, 1) ** .5
        col = np.where(kind[..., None] < .72, (np.array((190, 180, 160)) / 255.) ** 2.2, (np.array((112, 84, 62)) / 255.) ** 2.2) * (np.exp(.22 * tone) * (1 + .12 * noise(rng, 20, 200, .8)))[..., None]
        c = c * (1 - .5 * step(-.008, 0, e) * (k < .5))[..., None]
        c, h = c * (1 - k[..., None]) + col * k[..., None], h * (1 - k) + k * (up * dome + .3 * h)
    a, b = slopes(h, size)
    return c, a, b, np.clip(.2 + h / .02, 0, 1), size


def scree(S, rng):  # broken limestone lying in red soil
    size, s, r = 3.2, S['sand'], S['rock']
    c, h, lit = s.coat((132, 78, 50), .9, .4), .003 * noise(rng, 4, 60, .9), np.ones((N, N))
    for n, r0, r1, up in ((2400, .008, .018, .008), (520, .018, .045, .020), (90, .05, .12, .045)):
        d1, d2, who = cells(rng.random((n, 2)), (1, 1.15))
        big, tone, there = rng.uniform(r0, r1, n)[who], rng.normal(0, 1, n)[who], rng.random(n)[who] < (.62 if n < 2000 else .5)
        e = np.minimum((d2 - d1) * .8, big - d1 + .004 * noise(rng, 14, 90, .8))
        k = step(-.0006, .0016, e) * there
        col = (np.array((186, 176, 156)) / 255.) ** 2.2 * (np.exp(.2 * tone) * (1 + .25 * r.lum))[..., None]
        lit = np.where(k > .5, 1, lit * (1 - .45 * step(-.012, 0, e) * there))
        c, h = c * (1 - k[..., None]) + col * k[..., None], h * (1 - k) + k * (up * np.clip(e / (big * .5), 0, 1) ** .6 + .4 * h)
    c = lichen(c, rng, .35)
    a, b = slopes(h, size)
    return shade(c, lit), a + .3 * r.sx, b + .3 * r.sy, np.clip(.3 + h / .04, 0, 1), size


def earth(S, rng):  # terra rossa, the red soil that is left when limestone dissolves; a crust after rain, crumbs, small stones
    size, s, g = 3.6, S['sand'], S['gravel']
    crumb = noise(rng, 40, 220, .7)
    ck = T.cracks(rng, 60, .0032, 2, 60, 14) * step(-.2, 1.2, noise(rng, 1, 6))
    c = s.coat((142, 82, 52), .9, .35)
    c = paint(c, (164, 104, 68), np.clip(.28 + .24 * noise(rng, 1, 9, 1), 0, .8))
    c = shade(c, 1 + .10 * crumb, 1 - .4 * ck)
    c = paint(c, (190, 178, 156), .7 * step(.55, 1.05, g.lum))
    a, b = slopes(.0012 * crumb + .010 * noise(rng, 2, 14, 1.1) - .004 * ck, size)
    return c, a + .45 * s.sx + .6 * g.sx, b + .45 * s.sy + .6 * g.sy, np.clip(.8 + .1 * crumb - .5 * ck, 0, 1), size


def turf(S, rng):  # the green of a wet winter
    c, a, b, over, size = H.grass(S, rng, False)
    return c * np.array([.80, 1.10, .62]), a, b, over, size


def rock(S, rng):  # its name in the viewer: low thorny scrub and last year's stalks
    c, a, b, over, size = H.grass(S, rng, True)
    return c * np.array([.86, .96, .74]), a, b, over, size


def bark(S, rng):  # old oak bark: grey, deeply split into small plates
    c, a, b, over, size = H.bark(S, rng)
    ck = T.cracks(rng, 90, .0060, 2, 40, 30)
    c = shade(paint(c, (132, 128, 118), .35), 1 - .5 * ck)
    return c, a, b, over * (1 - .5 * ck), size


cloth, hide = H.cloth, H.hide


# ---------- the town ----------
def fieldstone(S, rng):  # house walls: limestone from the fields, set in a mortar of clay, straw and gravel
    return M.rubble(S, rng, 2.8, M.WALL, (168, 128, 92), .12, tone=(206, 196, 176))


def mudplaster(S, rng):  # clay with chopped straw, rubbed on by hand
    c, a, b, over, size = M.plaster(S, rng)
    c = paint(c, (182, 166, 142), .55)  # pale clay of the hills, dried by the sun
    grey = c.mean(2, keepdims=True)
    return grey + (c - grey) * .55, a, b, over, size


def timber(S, rng):
    return M.timber(S, rng)


def mat(S, rng):  # plaited rushes
    return W.mat({'fibre_up': S['plank']}, rng)


# The viewer knows the first ten by number (render.mjs): 7 to 9 make the open ground.
KINDS = [karst, meleke, hide, scree, grotto, fieldstone, bark, earth, turf, rock, cloth, mudplaster, gravel, timber, mat]  # a picture holds fifteen at most


def main():
    os.makedirs(OUT, exist_ok=True)
    tar = T.scans()
    P = lambda n, **k: T.Scan(tar, f'{n}_2k_jpg', f'{n}_diff_2k.jpg', f'{n}_nor_2k.jpg', **k)
    S = {'rock': P('rock_05', marks=[(.645, .385, .07), (.94, .585, .09), (.07, .79, .10), (.30, .805, .06), (.46, .815, .07), (.70, .41, .05)]), 'moss': P('mossy_rock'), 'sand': P('sandstone_cracks'),
         'straw': P('forrest_ground_03'), 'gravel': P('aerial_grass_rock', flat=24), 'bark': P('bark_brown_02'), 'plank': P('brown_planks_04')}
    names = [k.__name__ for k in KINDS]
    names = [f'{k}{names[:i].count(k) + 1}' if k in names[:i] else k for i, k in enumerate(names)]
    n = len(KINDS)
    col, form, meta = np.zeros((N * n, N, 3), np.uint8), np.zeros((3, N * n, N), np.uint8), []
    with ThreadPool(4) as pool:
        made = pool.map(lambda q: q[0](S, np.random.default_rng(sum(map(ord, q[1])))), zip(KINDS, names))
    for i, (name, (c, sx, sy, hollow, size, *more)) in enumerate(zip(names, made)):
        if name == 'scree':  # weathered, with lichen: fresh chips would blind in this light
            c = c * np.array([.60, .59, .55])
        s, c = slice(i * N, (i + 1) * N), np.clip(c, 0, 1)
        col[s] = c ** (1 / 2.2) * 255 + .5
        lo, hi = np.percentile(hollow, [1, 99])
        if name in ('karst', 'karst2', 'meleke', 'grotto'):  # shallow hollows are not black
            lo -= 1.0 * (hi - lo)
        for k, a in enumerate((sx * .5 + .5, sy * .5 + .5, (hollow - lo) / (hi - lo + 1e-9))):
            form[k, s] = np.clip(a, 0, 1) * 255 + .5
        meta.append({'name': name, 'size': size, 'mean': [round(float(v), 4) for v in c.mean((0, 1))], **({'deep': round(more[0], 4)} if more else {})})
        print(name, meta[-1], 'slope', round(float(sx.std()), 3), flush=True)
    Image.fromarray(col).save(os.path.join(OUT, 'colour.webp'), quality=68, method=6)  # run burnt.py after this: surfaces.json below lacks its layers
    for k, name in enumerate(('slope-x', 'slope-y', 'hollow')):
        Image.fromarray(form[k]).save(os.path.join(OUT, name + '.webp'), quality=(40, 40, 20)[k], method=6)
    Image.fromarray(np.zeros((N * 2, N), np.uint8)).save(os.path.join(OUT, 'stones.webp'), lossless=True, method=6)
    with open(os.path.join(OUT, 'surfaces.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'_doc': 'Written by tools/places/one-hill/surfaces.py. Do not edit.', 'px': N, 'layers': meta}, fh, indent=1)
        fh.write('\n')
    if len(sys.argv) > 1:  # a look at them, lit from the upper left
        L = np.array([-.62, .42, .66])
        sheet = Image.new('RGB', (5 * 420, 4 * 420))
        for i in range(n):
            s = slice(i * N, (i + 1) * N)
            x, y = form[0, s] / 127.5 - 1, form[1, s] / 127.5 - 1
            k = np.clip((-x * L[0] - y * L[1] + L[2]) / np.sqrt(1 + x * x + y * y), 0, 1)[..., None]
            im = Image.fromarray((np.clip((col[s] / 255.) ** 2.2 * k * 1.7, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
            sheet.paste(im.resize((416, 416), Image.LANCZOS), (i % 5 * 420, i // 5 * 420))
        sheet.save(sys.argv[1], quality=90)


if __name__ == '__main__':
    main()
