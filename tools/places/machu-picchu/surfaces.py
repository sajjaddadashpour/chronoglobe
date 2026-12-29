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
    size, r, rows = 3.2, S['rock'], 9
    deep = .022
    e = np.cumsum(rng.uniform(.66, 1.34, rows))
    e = np.concatenate([[0], e / e[-1]])
    y = (V + 2.6 * noise(rng, 1, 4, 1.6) / N + .5 * noise(rng, 20, 60, 1) / N) % 1
    x = (U + 1.5 * noise(rng, 2, 9, 1.4) / N + .5 * noise(rng, 20, 60, 1) / N) % 1
    row = np.clip(np.searchsorted(e, y, side='right') - 1, 0, rows - 1)
    lo, hi = e[row], e[row + 1]
    d, who = np.minimum(y - lo, hi - y), np.zeros((N, N), int)
    seat = np.zeros((rows * 10, 2))
    for k in range(rows):
        n = int(rng.integers(5, 9))
        w = np.cumsum(rng.uniform(.45, 1.55, n))
        w = np.concatenate([[0], w / w[-1]])
        m = row == k
        shift = rng.random()
        q = (x + shift + .16 * (y - lo) * rng.uniform(-1, 1)) % 1
        i = np.clip(np.searchsorted(w, q, side='right') - 1, 0, n - 1)
        d = np.where(m, np.minimum(d, np.minimum(q - w[i], w[i + 1] - q)), d)
        who = np.where(m, k * 10 + i, who)
        for t in range(n):
            seat[k * 10 + t] = ((w[t] + w[t + 1]) / 2 - shift) % 1 * size, (e[k] + e[k + 1]) / 2 * size
    d = d * size
    n = rows * 10
    yy, xx = np.mgrid[0:N, 0:N]
    ox, oy = rng.integers(0, N, n)[who], rng.integers(0, N, n)[who]
    own = lambda a: a[(yy + oy) % N, (xx + ox) % N]
    chip = .003 * np.clip(own(noise(rng, 8, 50, 1.)), 0, 3)  # the edges are not ruled
    joint = 1 - step(.0012 + chip * .3, .0045 + chip, d)
    swell = 1 - (1 - np.clip((d - .001) / .040, 0, 1)) ** 2.8
    tone, tx, ty, warm = (rng.normal(0, 1, n)[who] for _ in range(4))
    pale, black = speckle(rng)
    c = np.ones((N, N, 3)) * lin(184, 181, 172)
    c = shade(c, np.exp(.42 * own(r.lum)), np.exp(.085 * tone))
    c = paint(c, (196, 178, 148), np.clip(.10 * warm, 0, .26))
    c = paint(c, (150, 154, 156), np.clip(-.10 * warm, 0, .22))
    c = paint(c, (218, 215, 206), .28 * pale)
    c = paint(c, (62, 61, 59), .38 * black)
    c = lichen(c, rng, .30)
    c = shade(c, 1 - .62 * joint, .90 + .14 * swell)
    H = deep * (.80 * swell + .07 * own(noise(rng, 2, 16, 1.4)) * swell) - .004 * joint + .0006 * own(noise(rng, 30, 140, .8))
    a, b = slopes(H, size)
    return c, a + .30 * own(r.sx) + .012 * tx, b + .30 * own(r.sy) + .012 * ty, np.clip((H + .004) / (deep + .006), 0, 1), size, deep + .006, who, [tuple(q) for q in seat]


def laid(rng, size, classes, joint, grow=.03, course=.0):
    """Stones laid by hand: the great ones first, then smaller ones wherever a gap is left. Each is an uneven, angular block, wider than high.
    classes: [how many tries, half width from, to, how high for its width from, to]. Gives, for every point, how far inside its stone it lies
    (metres, below nought between the stones), which stone that is, and what each stone is like."""
    k, m = N // 4, size / N  # placing is tried on a coarse picture
    full, stones = np.zeros((k, k), bool), []
    yy, xx = np.mgrid[0:k, 0:k] * (size / k)
    for tries, w0, w1, h0, h1 in classes:
        for _ in range(tries):
            w, x, y = rng.uniform(w0, w1), rng.uniform(0, size), rng.uniform(0, size)
            h = w * rng.uniform(h0, h1)
            i, j = int(y / size * k) % k, int(x / size * k) % k
            if full[i, j]:
                continue
            lean = rng.normal(0, .07)
            a = np.array([0, np.pi / 2, np.pi, -np.pi / 2]) + lean + rng.normal(0, .10, 4)
            r = np.array([w, h, w, h]) * rng.uniform(.90, 1.06, 4)
            for q in range(4):  # corners knocked off
                if rng.random() < .75:
                    c = lean + (q + .5) * np.pi / 2 + rng.normal(0, .20)
                    a, r = np.append(a, c), np.append(r, (abs(np.cos(c)) * w + abs(np.sin(c)) * h) * rng.uniform(.74, .95))
            c, s = np.cos(a), np.sin(a)
            R = int(np.ceil(1.25 * max(w, h) / size * k)) + 1
            I, J = np.mgrid[i - R:i + R + 1, j - R:j + R + 1]
            dx, dy = J * (size / k) - x, I * (size / k) - y
            inside = (dx[..., None] * c + dy[..., None] * s - r).max(-1) < joint * .3
            I, J = I % k, J % k
            if (inside & full[I, J]).any():
                continue
            full[I, J] |= inside
            stones.append((x, y, c, s, r, max(w, h) * 1.25))
    near, next_, who = np.full((N, N), 9.), np.full((N, N), 9.), np.zeros((N, N), int)
    for n, (x, y, c, s, r, reach) in enumerate(stones):
        R, i, j = int((reach + .09) / m), int(y / m), int(x / m)
        I, J = np.mgrid[i - R:i + R + 1, j - R:j + R + 1]
        d = ((J * m - x)[..., None] * c + (I * m - y)[..., None] * s - r).max(-1)
        I, J = I % N, J % N
        a, b, w = near[I, J], next_[I, J], who[I, J]
        near[I, J], next_[I, J], who[I, J] = np.minimum(a, d), np.where(d < a, a, np.minimum(b, d)), np.where(d < a, n, w)
    return np.minimum(grow - near, (next_ - near) / 2 - joint / 2), who, stones


def rubble(S, rng, size, classes, clay, moss, deep=.05, joint=.010, tone=(170, 166, 156), polish=0.):
    """Granite as it was found, set in clay: every stone stands out from the joint, leans a little its own way and has its own grain."""
    t, who, stones = laid(rng, size, classes, joint)
    n = len(stones)
    wob = lambda: 3.0 * noise(rng, 5, 22, 1.4) + .35 * noise(rng, 40, 160, 1)
    dx, dy = wob(), wob()
    t = warp(np.clip(t, -.05, .2), dx, dy)
    y, x = np.mgrid[0:N, 0:N]
    who = who[(y + np.round(dy).astype(int)) % N, (x + np.round(dx).astype(int)) % N]
    r, s = S['rock'], S['sand']
    ox, oy = rng.integers(0, N, n)[who], rng.integers(0, N, n)[who]
    own = lambda a: a[(y + oy) % N, (x + ox) % N]  # each stone is another piece of the scan
    lum, sx, sy = own(r.lum), own(r.sx), own(r.sy)
    g, warm, tx, ty, up = (rng.normal(0, 1, n)[who] for _ in range(5))
    cx, cy = np.array([q[0] for q in stones])[who], np.array([q[1] for q in stones])[who]
    m = size / N
    u, v = (x * m - cx + size / 2) % size - size / 2, (y * m - cy + size / 2) % size - size / 2
    top = step(-.001, .005, t)
    rim = 1 - (1 - np.clip(t / .034, 0, 1)) ** 2.6
    face = own(noise(rng, 2, 16, 1.5))
    H = top * (.62 * rim * deep + .10 * deep * np.clip(up, -1.5, 1.5) * rim + (.040 * tx * u + .040 * ty * v) * rim + .0050 * face * rim)
    chips = step(.9, 1.4, noise(rng, 26, 110, .8))
    H += (1 - top) * (.05 * deep * noise(rng, 6, 40, 1) + .16 * deep * chips - .02)
    pale, black = speckle(rng)
    c = np.ones((N, N, 3)) * lin(*tone)
    c = shade(c, np.exp(.62 * lum), np.exp(.15 * g))
    c = paint(c, (188, 170, 140), np.clip(.13 * warm, 0, .34))
    c = paint(c, (150, 154, 156), np.clip(-.16 * warm, 0, .34))
    c = paint(c, (222, 219, 210), .26 * pale)
    c = paint(c, (58, 57, 55), .40 * black)
    c = lichen(c, rng, moss)
    c = shade(c, .90 + .16 * rim)
    fill = paint(s.coat(clay, .8, .3), (158, 152, 140), .55 * chips)
    k = top[..., None]
    c = c * k + shade(fill, .40 + .30 * step(-.03, .0, t)) * (1 - k)
    a, b = slopes(H, size)
    q = 1 - polish
    hollow = np.clip((H + .02) / (deep + .012), 0, 1)
    return c, a * q + .42 * sx * top, b * q + .42 * sy * top, hollow, size, deep + .012, who, stones


WALL = [(260, .20, .29, .50, .78), (900, .13, .20, .50, .85), (2600, .08, .13, .5, .95), (5000, .045, .08, .5, 1.), (9000, .022, .045, .5, 1.)]


def pirka(S, rng):  # house walls: field stone in clay
    return rubble(S, rng, 2.8, WALL, (148, 130, 104), .42)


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
    return rubble(S, rng, 3.4, [(400, .26, .40, .62, .95), (1500, .16, .26, .6, 1.), (4000, .08, .16, .6, 1.), (7000, .03, .08, .6, 1.)], (112, 98, 76), .3, .030, .016, polish=.45)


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


def stalks(rng, lo, hi, long, slope=.3):
    """Upright streaks: lo to hi of them side by side on a tile, each running on for about 1 / long of it."""
    fx, fy = T.F
    amp = np.where((abs(fx) >= lo) & (abs(fx) <= hi), 1 / np.maximum(abs(fx), 1) ** slope, 0) * np.exp(-(fy / long) ** 2)
    return T.norm(np.fft.irfft2(amp * np.exp(2j * np.pi * rng.random((N, N // 2 + 1))) * rng.rayleigh(1, (N, N // 2 + 1)), (N, N)))


def ichu(S, rng):  # roof grass laid in bundles, silver where the rain reaches it
    size = 1.8
    lean = 1.5 * noise(rng, 2, 7, 1.3)
    y0 = (V * 6 + .10 * noise(rng, 3, 12, 1.)) % 1  # six courses: cut tips over the shade of the next one
    st, fine, fat = (warp(q, lean + 7 * (y0 - .5) * k, 0 * lean) for q, k in ((stalks(rng, 90, 340, 9), noise(rng, 3, 9, 1)), (stalks(rng, 240, 500, 12), -noise(rng, 3, 9, 1)), (stalks(rng, 12, 60, 6), 0)))
    y = (V * 6 + .16 * fat + .10 * st + .10 * noise(rng, 3, 12, 1.)) % 1
    tip, under = step(.62, .95, y), 1 - step(.0, .30, y)
    c = np.ones((N, N, 3)) * lin(152, 130, 90)
    c = shade(c, np.exp(.30 * st + .22 * fine), np.exp(.16 * fat))
    c = paint(c, (136, 128, 110), np.clip(.34 + .10 * fat, 0, .7))
    c = paint(c, (208, 186, 134), .50 * step(.8, 1.8, st + .4 * fine))
    c = paint(c, (70, 56, 36), .60 * step(.8, 1.9, -st))
    c = shade(c, 1 - .66 * under, 1 + .20 * tip)
    a, b = slopes(.0030 * st + .0012 * fine + .008 * fat + .020 * y, size)
    return c, .5 * a, .30 * np.clip(b, -1.5, 1.5), np.clip((.60 + .18 * st + .12 * fat) * (1 - .6 * under), 0, 1), size


def hide(S, rng):  # hide and wool with the hair on
    size = .7
    lean = 40 * noise(rng, 1, 6, 1.1)
    hair = warp(noise(rng, 40, 480, .35, 1, .10), lean, .4 * lean)
    c = shade(np.ones((N, N, 3)) * .42, np.clip(1 + .28 * hair, .3, 2), 1 + .14 * noise(rng, 1, 9, 1))
    a, b = slopes(.0006 * hair + .002 * noise(rng, 3, 20, 1), size)
    return c, a, b, np.clip(.6 + .2 * hair, 0, 1), size


def terrace(S, rng):  # terrace walls: larger stones, fewer joints filled, moss in the shade
    return rubble(S, rng, 3.5, [(420, .24, .38, .50, .80)] + WALL[:], (104, 94, 72), .85, .060, .012, (160, 157, 146))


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
    marks = np.zeros((N * 2, N), np.uint8)
    for i, (fn, (c, sx, sy, hollow, size, *more)) in enumerate(zip(KINDS, made)):
        s, c = slice(i * N, (i + 1) * N), np.clip(c, 0, 1)
        col[s] = c ** (1 / 2.2) * 255 + .5
        lo, hi = np.percentile(hollow, [1, 99])
        if more:  # its height, for the depth between the stones
            lo, hi = 0, 1
        elif fn not in (granite, rock, bark, timber):  # shallow hollows are not black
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
