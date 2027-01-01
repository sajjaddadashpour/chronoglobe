"""The surfaces of the lake works at Hampi: banded red ironstone, grey granite, trodden red earth with ironstone gravel, thin dry pasture, mud plaster, palm leaf.

    python tools/places/hampi/surfaces.py [sheet.jpg]      # numpy, pillow; fetches the scans once

Writes public/places/hampi/surfaces/*.webp and surfaces.json with the tool of Shushtar (tools/places/shushtar/surfaces.py). The grain comes from CC0 scans by
Poly Haven. None of them shows Hampi. Colours follow descriptions: "blocks of red stone" (Archaeology, 2009) and the red soils of the Sandur hills.
"""
import importlib.util
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('shushtar_surfaces', os.path.join(HERE, '..', 'shushtar', 'surfaces.py'))
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
spec = importlib.util.spec_from_file_location('changan_surfaces', os.path.join(HERE, '..', 'changan', 'surfaces.py'))
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
T, U, V, noise, paint, shade, slopes, step, warp = B.T, B.U, B.V, B.noise, B.paint, B.shade, B.slopes, B.step, B.warp
B.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'hampi', 'surfaces')


def sandstone(S, rng):  # its name in the viewer: the red stone of the facing. Ironstone and schist, in thin crooked bands of rust, purple brown and pale quartz, split with iron wedges
    size, r = 1.8, S['rock']
    band = warp(noise(rng, 3, 46, .9, 1, .16), 0 * U, 9 * noise(rng, 1, 5, 1.4))
    c = r.coat((164, 122, 104), .8, .25)
    c = paint(c, (132, 84, 72), np.clip(.30 + .30 * band, 0, .75))
    c = paint(c, (196, 164, 144), .55 * step(1.0, 2.0, -band))
    c = paint(c, (104, 78, 76), .45 * step(.7, 2.0, noise(rng, 2, 18, .9)))
    c = paint(c, (186, 122, 82), .34 * step(.8, 2.1, noise(rng, 3, 26, .9)))
    pit = step(1.1, 2.1, noise(rng, 12, 90, .7))
    split = T.cracks(rng, 7, .0024, 2, 40, 30) * step(-.2, 1.0, noise(rng, 1, 5))
    c = shade(c, 1 - .34 * pit, 1 - .45 * split)
    a, b = slopes(.007 * noise(rng, 2, 20, 1.1) + .0011 * band - .005 * pit - .006 * split, size)
    return c, a + .8 * r.sx, b + .8 * r.sy, np.clip(1 - .6 * pit - .4 * split, 0, 1), size


def granite(S, rng):  # grey and faintly pink, large grains, small chisel pits
    size, r = 1.5, S['rock']
    g, d = noise(rng, 60, 260, .2), noise(rng, 50, 220, .2)
    c = r.coat((172, 164, 154), .45, .15)
    c = paint(c, (206, 198, 188), .55 * step(.7, 1.5, g))
    c = paint(c, (186, 154, 138), .40 * step(.8, 1.6, noise(rng, 40, 180, .3)))
    c = paint(c, (78, 74, 72), .62 * step(1.1, 1.7, d))
    chisel = step(1.3, 2.2, noise(rng, 30, 110, .5))
    c = shade(c, 1 - .18 * chisel, 1 + .05 * noise(rng, 1, 8, 1.2))
    a, b = slopes(.0018 * noise(rng, 2, 20, 1.1) + .0004 * g - .0022 * chisel, size)
    return c, a + .35 * r.sx, b + .35 * r.sy, np.clip(1 - .5 * chisel, 0, 1), size


def bedrock(S, rng):  # the bare granite of the hills: smooth skins a few metres wide, dark streaks where rain runs, lichen, hairline cracks, and the thin edge where a skin has peeled off
    size, r = 7.0, S['rock']
    broad, mid, g = noise(rng, 1, 7, 1.3), noise(rng, 4, 30, 1.0), noise(rng, 70, 300, .2)
    c = r.coat((178, 158, 142), .35, .12)
    c = paint(c, (202, 184, 166), .55 * step(.2, 1.6, broad))
    c = paint(c, (170, 132, 112), .45 * step(.4, 1.7, noise(rng, 2, 11, 1.2)))
    c = paint(c, (70, 66, 64), .55 * step(.7, 2.0, noise(rng, 2, 14, 1.1) + .5 * mid))
    c = paint(c, (122, 126, 100), .40 * step(1.2, 2.2, noise(rng, 6, 40, .9)))
    c = paint(c, (88, 80, 76), .35 * step(1.0, 1.7, g))
    edge = np.clip(1 - np.abs(noise(rng, 1, 6, 1.4) - .45) * 16, 0, 1)
    split = T.cracks(rng, 6, .0013, 1, 30, 22)
    c = shade(c, 1 - .30 * edge, 1 - .62 * split)
    a, b = slopes(.010 * broad + .0016 * mid + .0003 * g - .010 * edge - .012 * split, size)
    return c, a + .22 * r.sx, b + .22 * r.sy, np.clip(1 - .5 * split - .35 * edge, 0, 1), size


def prints(rng, n, size):  # bare feet: a sole and five toes pressed into the ground, heaped a little at the edge
    H = np.zeros(U.shape)
    for _ in range(n):
        x, y, a = rng.random(), rng.random(), rng.normal(0, .5) + np.pi * (rng.random() < .5)
        p, q = ((U - x + .5) % 1 - .5) * size, ((V - y + .5) % 1 - .5) * size
        u, v, m = p * np.cos(a) + q * np.sin(a), (-p * np.sin(a) + q * np.cos(a)) * (1 if rng.random() < .5 else -1), .8 + .5 * rng.random()
        near = (abs(u) < .2) & (abs(v) < .1)
        u, v, f = u[near], v[near], np.zeros(int(near.sum()))
        for cx, cy, rx, ry, k in [(-.082, 0, .034, .028, 1), (-.02, .010, .07, .020, .6), (.055, -.002, .045, .042, 1), *[(.118 - .008 * i, -.030 + .016 * i, .012 - .001 * i, .009, .9) for i in range(5)]]:
            e = ((u - cx) / rx) ** 2 + ((v - cy) / ry) ** 2
            f = np.maximum(f, k * np.clip(1.25 - e, 0, 1)) - .0
        H[near] -= f * m
    return H


def earth(S, rng):  # red earth of the Sandur hills, trodden hard by bare feet: fine dust, ironstone gravel, clods
    size, s, g = 3.4, S['sand'], S['gravel']
    c = s.coat((160, 112, 84), .9, .30)
    c = paint(c, (190, 146, 114), np.clip(.24 + .26 * noise(rng, 1, 9, 1), 0, .7))
    c = paint(c, (122, 78, 58), np.clip(.10 + .22 * noise(rng, 2, 22, 1), 0, .55))
    peb, grit = step(.15, .75, g.lum), step(1.35, 1.9, noise(rng, 50, 170, .2))
    c = paint(c, (176, 146, 126), .55 * peb)
    c = paint(c, (96, 62, 54), .70 * grit)
    c = paint(c, (206, 184, 162), .55 * step(1.9, 2.5, noise(rng, 40, 150, .2)))
    foot = prints(rng, 46, size)
    c = shade(c, 1 + .16 * foot)
    a, b = slopes(.010 * noise(rng, 2, 14, 1.1) + .0035 * noise(rng, 14, 70, .8) + .0045 * grit + .011 * foot, size)
    return c, a + .7 * s.sx + 1.0 * g.sx, b + .7 * s.sy + 1.0 * g.sy, np.clip(.85 + .1 * noise(rng, 5, 40) + .35 * foot, .2, 1), size


def steppe(S, rng):  # thin dry pasture over red soil
    size, d, g = 6.0, S['straw'], S['gravel']
    big, mid = noise(rng, 1, 6, 1), noise(rng, 5, 40, 1)
    c = d.coat((158, 138, 96), 1.0, .6)
    c = paint(c, (166, 118, 88), np.clip(.34 + .34 * big, 0, .8))
    c = shade(c, np.clip(np.exp(g.lum * .8), .4, 2.2))
    c = paint(c, (118, 122, 66), .50 * step(-.2, 1.5, mid))
    a, b = slopes(.012 * mid + .02 * big, size)
    return c, a + .7 * d.sx + .5 * g.sx, b + .7 * d.sy + .5 * g.sy, d.h, size


def rock(S, rng):  # outcrops on the ridges: rust and dark banded ironstone
    c, a, b, h, size = B_ROCK(S, rng)
    return B.tinted(c, (150, 104, 84), .78), a, b, h, size


def plaster(S, rng):  # mud and cow dung over a frame of sticks, smoothed by hand
    c, a, b, h, size = B_PLASTER(S, rng)
    return B.tinted(c, (176, 130, 100), .8), a, b, h, size


B_ROCK, B_PLASTER = B.rock, B.plaster
B.sandstone, B.earth, B.steppe, B.rock, B.plaster = sandstone, earth, steppe, rock, plaster
B.KINDS = [sandstone, granite, B.rubble, B.ashlar, plaster, bedrock, B.timber, earth, steppe, rock, B.cloth, C.silk, B.palmbark, B.reed, C.polished]  # the silk and the metal of Chang'an: figured cloth and gold

if __name__ == '__main__':
    B.main()
