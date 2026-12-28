"""The surfaces of the Stonehenge place: sarsen as worked and as nature left it, dolerite, puddled chalk floors, chalk daub, thatch, bark,
split oak, wattle, flint, hide, grazed winter turf and trodden chalky mud.

    python tools/places/stonehenge/surfaces.py [sheet.jpg]      # numpy, pillow; fetches the scans once

Writes public/places/stonehenge/surfaces/*.webp and surfaces.json, in the format of tools/places/textures.py. The viewer takes them in place
of the shared set, because site.json says so ("surfaces" under "view"). The grain comes from CC0 scans by Poly Haven and ambientCG (rock_05, mossy_rock, sandstone_cracks,
forrest_ground_03, aerial_grass_rock, bark_brown_02, brown_planks_04, Fabric026). None of them shows Stonehenge, and no photograph of the
monument was used. Pick marks, straw, rods, flints and colours are drawn here.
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

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'stonehenge', 'surfaces')


def bumps(rng, n, r0, r1, deep):
    """Hollows struck with a stone hammer: many shallow bowls that cut into one another."""
    h = np.zeros((N, N))
    for _ in range(n):
        r, x, y = rng.uniform(r0, r1), rng.integers(0, N), rng.integers(0, N)
        k = int(r * 1.05) + 1
        a = np.arange(-k, k + 1)
        d2 = (a[None] ** 2 + a[:, None] ** 2 * rng.uniform(.6, 1.2)) / r ** 2
        i, j = (y + a) % N, (x + a) % N
        w = np.ix_(i, j)
        h[w] = np.minimum(h[w], -deep * rng.uniform(.5, 1) * np.clip(1 - d2, 0, 1) + .25 * h[w])
    return h


def sarsen(S, rng):  # sarsen dressed with stone hammers, new and pale
    size, r = 2.4, S['rock']
    pick = bumps(rng, 3000, 14, 34, .0125) + .6 * bumps(rng, 420, 34, 70, .012)
    ridge = noise(rng, 6, 40, .8, .16, 1)  # long shallow grooves up the stone
    grain, pits = noise(rng, 120, 480, .3), step(1.9, 2.6, noise(rng, 24, 150, .8))
    c = r.coat((172, 165, 152), .95, .5)
    c = paint(c, (200, 193, 180), np.clip(.30 + .20 * noise(rng, 2, 12, 1), 0, .7))
    c = paint(c, (166, 122, 82), .55 * step(.6, 2.0, noise(rng, 1, 9, 1.1)))  # iron in the stone
    c = paint(c, (122, 122, 114), .45 * step(.5, 1.9, warp(noise(rng, 2, 16, 1, .30, 1), 12 * noise(rng, 2, 9), 0 * grain)))  # grey runs where the rain goes down
    c = shade(c, 1 + .07 * grain, 1 + 26 * np.clip(pick + .004, -.0085, .0045), 1 + .05 * ridge, 1 - .5 * pits)
    a, b = slopes(pick + .0011 * ridge + .0050 * noise(rng, 2, 10, 1.2) + .00022 * grain - .003 * pits, size)
    return c, a + .5 * r.sx, b + .5 * r.sy, np.clip(.75 + 45 * (pick - soft(pick, 12)) - .4 * pits, 0, 1), size


def chalkfloor(S, rng):  # a floor of puddled chalk: smoothed by hand, trodden, ash rubbed in
    size, s = 3.0, S['sand']
    ck = T.cracks(rng, 16, .0016, 2, 60, 12) * step(-.2, 1.3, noise(rng, 1, 6)) + .5 * T.cracks(rng, 60, .0014, 2, 60, 8) * step(.4, 1.6, noise(rng, 2, 8))
    hand = warp(noise(rng, 6, 26, 1.1, 1, .5), 60 * noise(rng, 1, 5, 1.2), 60 * noise(rng, 1, 5, 1.2))
    c = s.coat((214, 208, 192), .5, .25)
    c = shade(c, 1 + .05 * noise(rng, 2, 14, 1), 1 - .35 * ck)
    c = paint(c, (150, 138, 120), np.clip(.20 + .20 * noise(rng, 1, 7, 1), 0, .6))
    c = paint(c, (120, 112, 102), .5 * step(2.2, 3.0, noise(rng, 60, 260, .7)))  # charcoal and crumbs
    a, b = slopes(.0026 * noise(rng, 1, 5, 1.2) + .0007 * hand - .0014 * ck, size)
    return c, a + .3 * s.sx, b + .3 * s.sy, 1 - .5 * ck, size


def daub(S, rng):  # daub of crushed chalk, clay and chopped straw, pressed on by hand
    size, s = 2.2, S['sand']
    lumps = np.clip(noise(rng, 30, 160, .8) - .9, 0, 2)
    palm = warp(noise(rng, 5, 18, 1, 1, .6), 50 * noise(rng, 1, 5, 1.2), 50 * noise(rng, 1, 5, 1.2))
    ck = T.cracks(rng, 40, .0040, 2, 60, 16) * step(-.4, 1.2, noise(rng, 1, 6))
    straw = step(2.0, 2.7, noise(rng, 70, 330, .3, 1, .10)) + step(2.0, 2.7, noise(rng, 70, 330, .3, .10, 1))
    c = s.coat((200, 188, 164), .8, .35)
    c = shade(c, 1 + .06 * noise(rng, 2, 14, 1), 1 - .5 * ck)
    c = paint(c, (226, 220, 204), .55 * np.clip(lumps, 0, 1))
    c = paint(c, (206, 178, 116), .5 * np.clip(straw, 0, 1))
    chop, tint = stems(rng, 520, (22, 70), (1.2, 2.2), .9)
    chop2, tint2 = stems(rng, 520, (22, 70), (1.2, 2.2), .9)
    chop, tint = np.maximum(chop, chop2.T), np.where(chop2.T > chop, tint2.T, tint)
    c = shade(c, 1 - .22 * step(.02, .5, np.roll(chop, 2, 0)))
    c = paint(c, (214, 184, 118), .75 * step(.05, .4, chop) * (.4 + .6 * tint))
    c = paint(c, (158, 134, 104), np.clip(.14 + .18 * noise(rng, 1, 7, 1), 0, .5))
    a, b = slopes(.0011 * chop + .0090 * noise(rng, 1, 6, 1.2) + .0040 * palm + .0016 * lumps + .0006 * straw - .0045 * ck, size)
    return c, a + .5 * s.sx, b + .5 * s.sy, np.clip(1 - .6 * ck, 0, 1), size


def fieldsarsen(S, rng):  # sarsen as it lay in the field: a hard skin, hollows, holes left by roots, lichen
    size, r, m = 3.4, S['rock'], S['moss']
    pit = step(1.5, 2.4, noise(rng, 5, 40, .9)) + .7 * step(2.0, 2.7, noise(rng, 20, 90, .8))
    c = r.coat((138, 133, 124), .95, .5)
    c = paint(c, (164, 158, 146), .3 + .25 * noise(rng, 1, 8, 1))
    c = paint(c, (160, 120, 84), .40 * step(.4, 1.9, noise(rng, 1, 7, 1.1)))
    c = shade(c, 1 - .45 * np.clip(pit, 0, 1), np.clip(np.exp(.35 * m.lum), .6, 1.5))
    lich = step(1.15, 1.6, noise(rng, 4, 60, .9)) * step(.0, 1.2, noise(rng, 1, 5))
    c = paint(c, (176, 180, 164), .5 * lich)
    c = paint(c, (150, 146, 84), .4 * step(1.9, 2.4, noise(rng, 5, 70, .9)))
    a, b = slopes(.016 * noise(rng, 2, 12, 1.2) - .017 * np.clip(pit, 0, 1.3), size)
    return c, a + .85 * r.sx + .25 * m.sx, b + .85 * r.sy + .25 * m.sy, np.clip(1 - .6 * pit, 0, 1), size


def oak(S, rng):  # oak split with wedges and trimmed with a flint adze
    size, w = 1.5, S['plank']
    split = step(1.9, 2.7, noise(rng, 4, 200, .6, 9, 1))
    facet = noise(rng, 5, 14, .6, 1, 1.2)
    c = w.coat((158, 124, 84), .9, .35)
    c = shade(c, 1 + .08 * noise(rng, 4, 220, .5, 9, 1), 1 - .55 * split)
    a, b = slopes(.0016 * facet - .0024 * split + .0007 * noise(rng, 5, 90, .7, 9, 1), size)
    return c, a + .5 * w.sx, b + .5 * w.sy, 1 - .6 * split, size


def earth(S, rng):  # trodden ground of the village: chalky mud, pressed by many feet and hooves, straw and crumbs of chalk
    size, s, g = 3.6, S['sand'], S['gravel']
    foot = bumps(rng, 420, 26, 58, .024)
    c = s.coat((142, 124, 98), .9, .4)
    c = paint(c, (178, 166, 144), np.clip(.30 + .24 * noise(rng, 1, 9, 1), 0, .8))
    c = shade(c, np.clip(1 + 9 * (foot + .004), .62, 1.12))
    peb = step(.35, .95, g.lum)
    c = paint(c, (216, 210, 196), .75 * peb)
    straw = step(2.1, 2.8, noise(rng, 60, 300, .3, 1, .10)) + step(2.1, 2.8, noise(rng, 60, 300, .3, .12, 1))
    c = paint(c, (184, 158, 104), .55 * np.clip(straw, 0, 1))
    a, b = slopes(foot + .008 * noise(rng, 2, 14, 1.1), size)
    return c, a + .5 * s.sx + .7 * g.sx, b + .5 * s.sy + .7 * g.sy, np.clip(1 + 22 * foot, .2, 1), size


def grass(S, rng, tall):
    d, g = S['straw'], S['gravel']
    blade = noise(rng, 60, 460, .35, 1, .30) + noise(rng, 60, 460, .35, .30, 1)
    tuft = noise(rng, 10, 60, .8)
    c = d.coat((104, 108, 58) if not tall else (134, 124, 74), .9, .35)
    c = paint(c, (70, 88, 36) if not tall else (100, 102, 52), .35 + .22 * tuft)
    c = paint(c, (164, 150, 98), .34 * step(.2, 1.9, noise(rng, 3, 40, .9)) * (1.5 if tall else 1))
    c = shade(c, np.clip(1 + .16 * blade, .5, 1.6), np.clip(np.exp(.5 * g.lum), .6, 1.4))
    a, b = slopes((.016 if tall else .008) * tuft + .0012 * blade + .02 * noise(rng, 1, 6, 1), 5.)
    return c, a + .6 * d.sx + .2 * g.sx, b + .6 * d.sy + .2 * g.sy, np.clip(.6 + .2 * tuft + .1 * blade, 0, 1), 5.


def turf(S, rng):  # short winter turf, grazed all year
    return grass(S, rng, False)


def rock(S, rng):  # its name in the viewer; longer, paler grass that the herds leave
    return grass(S, rng, True)


def cloth(S, rng):  # coarse cloth of plant fibre, and the base for people
    c, a, b, over, size = T.cloth(S, rng)
    return c, a, b, over, size


def bark(S, rng):  # oak with its bark on; the ridges run up the trunk
    size, s = 1.5, S['bark']
    c = s.coat((112, 98, 80), 1.0, .4)
    c = paint(c, (128, 134, 112), .30 * step(.3, 1.8, noise(rng, 2, 24, .9)))  # green dust of algae
    a, b = slopes(.004 * noise(rng, 3, 30, .8, 1, .3), size)
    return shade(c, 1 + .06 * noise(rng, 1, 8, 1)), a + 1.0 * s.sx, b + 1.0 * s.sy, s.h, size


def stems(rng, n, long, wide, stray=.10):
    """Single stems laid over one another, along the second axis: height, tone and number of the uppermost at every spot."""
    h, tone = np.zeros((N, N)), np.zeros((N, N))
    for i in range(n):
        w, le, x, y, a = rng.uniform(*wide), rng.uniform(*long), rng.integers(0, N), rng.integers(0, N), rng.normal(0, stray)
        t = np.arange(int(le))
        mid = x + a * t + rng.normal(0, 2.5) * np.sin(t / le * np.pi)
        r = int(w) + 1
        for o in range(-r, r + 1):
            across = (np.floor(mid) + o - mid) / w
            ok = np.abs(across) < 1
            u, v = (np.floor(mid).astype(int) + o)[ok] % N, (y + t)[ok] % N
            top = .35 * i / n + .65 * np.sqrt(1 - across[ok] ** 2) * (.6 + .4 * i / n)
            over = top > h[v, u] * (1 - .55 * i / n)
            h[v[over], u[over]], tone[v[over], u[over]] = top[over], (i * 7919 % n) / n
    return h, tone


def thatch(S, rng):  # straw, stem by stem, in courses; weathered on top, golden beneath
    size = 1.4
    h, tone = stems(rng, 5200, (120, 330), (2.2, 4.2))
    c = np.ones((N, N, 3)) * (np.array((176, 150, 100)) / 255.) ** 2.2
    c = shade(c, .42 + 1.05 * tone ** 1.4, .30 + .95 * h, 1 + .10 * noise(rng, 2, 14, 1))
    c = paint(c, (112, 104, 90), np.clip(.30 + .22 * noise(rng, 1, 7, 1) + .5 * (tone > .86), 0, .8))  # grey where rain and smoke reach it
    c = paint(c, (92, 100, 62), .30 * step(1.0, 2.2, noise(rng, 2, 16, 1)))  # a little moss
    a, b = slopes(.0042 * soft(h, .8), size)
    return c, a, b, np.clip(.25 + .9 * h, 0, 1), size


def flint(S, rng):  # a road of broken flint rammed into chalk: large pieces, small ones in the gaps, chalk mud between them
    size, s, r = 2.4, S['sand'], S['rock']
    c, h, tx, ty, lit = s.coat((166, 156, 136), .9, .5), .0012 * noise(rng, 8, 90, .8), np.zeros((N, N)), np.zeros((N, N)), np.ones((N, N))
    for n, r0, r1, up in ((5200, .004, .010, .004), (1500, .010, .019, .009), (330, .018, .034, .016)):
        d1, d2, who = cells(rng.random((n, 2)), (1, 1.2)) if n < 2000 else cells(rng.random((n // 3, 2)), (1, 1.1))
        m = n if n < 2000 else n // 3
        big, kind, tone = rng.uniform(r0, r1, m)[who], rng.random(m)[who], rng.normal(0, 1, m)[who]
        e = np.minimum((d2 - d1) * .75, big - d1 + .0022 * noise(rng, 20, 120, .7))  # broken edges, never quite round
        k = step(-.0004, .0010, e) * (rng.random(m)[who] < (.80 if n > 2000 else .72 if n > 1000 else .62))
        dome = np.clip(e / (big * .45), 0, 1)
        dark, brown, white = [(np.array(q) / 255.) ** 2.2 for q in ((64, 65, 70), (128, 116, 98), (222, 216, 202))]
        rind = step(.35, .0, dome) * (kind < .5) * .8  # the white rind of a broken nodule
        col = np.where(kind[..., None] < .50, dark, np.where(kind[..., None] < .78, brown, white)) * (np.exp(.22 * tone) * (1 + .10 * r.lum + .12 * noise(rng, 30, 260, .7)))[..., None]
        col = col * (1 - rind[..., None]) + white * rind[..., None]
        kk = k[..., None]
        c = c * (1 - kk) + col * kk
        lit = np.where(k > .5, 1, lit * (1 - .5 * step(-.007, .0, e)))  # shade in the gap round it
        h = h * (1 - k) + k * (up * dome ** .5 + .4 * h)
        gx, gy = rng.normal(0, .20, m)[who], rng.normal(0, .20, m)[who]
        tx, ty = tx * (1 - k) + gx * k, ty * (1 - k) + gy * k
    a, b = slopes(h, size)
    return shade(c, lit), a + .35 * s.sx + tx, b + .35 * s.sy + ty, np.clip(.25 + h / .016, 0, 1), size


def hide(S, rng):  # skin under a coat, and hide with the hair on: short hairs lying one over the other
    size = .7
    h, tone = stems(rng, 15000, (26, 60), (1.1, 1.9), .28)
    h, tone = h.T, tone.T  # along the body
    c = np.ones((N, N, 3)) * .42
    c = shade(c, .55 + .70 * tone, .50 + .62 * h, 1 + .10 * noise(rng, 1, 9, 1))
    a, b = slopes(.0011 * h + .0012 * noise(rng, 3, 20, 1), size)
    return c, a, b, np.clip(.4 + .7 * h, 0, 1), size


def bluestone(S, rng):  # spotted dolerite: blue-grey, with pale spots as large as a pea
    size, r = 1.8, S['rock']
    d1, _, _ = cells(rng.random((420, 2)))
    spot = 1 - step(.006, .013, d1 + .003 * noise(rng, 20, 90, .8))
    c = r.coat((102, 112, 116), .8, .3)
    c = paint(c, (128, 138, 134), .25 + .2 * noise(rng, 1, 8, 1))
    c = paint(c, (182, 184, 172), .55 * spot * step(-1.2, .3, noise(rng, 2, 9)))
    pk = bumps(rng, 2400, 8, 18, .0024)
    a, b = slopes(pk + .005 * noise(rng, 2, 14, 1.2), size)
    return c, a + .6 * r.sx, b + .6 * r.sy, r.h, size


def wattle(S, rng):  # hazel rods woven round upright stakes
    size, rows, stakes = 1.2, 30, 3
    v = V * rows + .10 * noise(rng, 2, 9)
    r = np.floor(v).astype(int) % rows
    f = v - np.floor(v)
    wave = np.cos(np.pi * (U * stakes * 2 + r))
    across = np.sqrt(np.clip(1 - (2 * f - 1) ** 2, 0, 1))
    tone = rng.normal(0, 1, rows)[r]
    grain = noise(rng, 8, 300, .5, 9, 1)
    h = .012 * across + .012 * wave
    c = np.ones((N, N, 3)) * (np.array((132, 104, 72)) / 255.) ** 2.2
    c = shade(c, np.exp(.18 * tone), 1 + .10 * grain, .35 + .65 * across, .72 + .28 * wave)
    c = paint(c, (108, 106, 88), .3 * step(.2, 1.7, noise(rng, 1, 9, 1)))
    a, b = slopes(h, size)
    return c, a, b, np.clip(.3 + .5 * across + .2 * wave, 0, 1), size


# The viewer knows the first ten by number (render.mjs): 2 and 3 give every tile a tone of its own, 7 to 9 make the open ground.
KINDS = [sarsen, chalkfloor, hide, wattle, daub, fieldsarsen, oak, earth, turf, rock, cloth, bark, thatch, flint, bluestone]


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
        if fn in (sarsen, chalkfloor, daub, flint, wattle, thatch):  # shallow hollows are not black
            lo -= 1.0 * (hi - lo)
        for k, a in enumerate((sx * .5 + .5, sy * .5 + .5, (hollow - lo) / (hi - lo + 1e-9))):
            form[k, s] = np.clip(a, 0, 1) * 255 + .5
        meta.append({'name': fn.__name__, 'size': size, 'mean': [round(float(v), 4) for v in c.mean((0, 1))]})
        print(fn.__name__, meta[-1], 'slope', round(float(sx.std()), 3), flush=True)
    Image.fromarray(col).save(os.path.join(OUT, 'colour.webp'), quality=74, method=6)
    for k, name in enumerate(('slope-x', 'slope-y', 'hollow')):
        Image.fromarray(form[k]).save(os.path.join(OUT, name + '.webp'), quality=(44, 44, 24)[k], method=6)
    Image.fromarray(np.zeros((N * 2, N), np.uint8)).save(os.path.join(OUT, 'stones.webp'), lossless=True, method=6)
    with open(os.path.join(OUT, 'surfaces.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'_doc': 'Written by tools/places/stonehenge/surfaces.py. Do not edit.', 'px': N, 'layers': meta}, fh, indent=1)
        fh.write('\n')
    if len(sys.argv) > 1:  # a look at them, lit from the upper left
        L = np.array([-.62, .42, .66])
        sheet = Image.new('RGB', (6 * 360, 3 * 360))
        for i in range(n):
            s = slice(i * N, (i + 1) * N)
            x, y = form[0, s] / 127.5 - 1, form[1, s] / 127.5 - 1
            k = np.clip((-x * L[0] - y * L[1] + L[2]) / np.sqrt(1 + x * x + y * y), 0, 1)[..., None]
            im = Image.fromarray((np.clip((col[s] / 255.) ** 2.2 * k * 1.7, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
            sheet.paste(im.resize((356, 356), Image.LANCZOS), (i % 6 * 360, i // 6 * 360))
        sheet.save(sys.argv[1], quality=90)


if __name__ == '__main__':
    main()
