#!/usr/bin/env python3
"""Make the surfaces that every 3D place shares: stone, masonry, plaster, brick, wood, earth, rock and cloth.

    python3 -m pip install numpy pillow
    python3 tools/places/textures.py          # writes public/places/surfaces/*.webp and surfaces.json

The grain comes from photo-scanned materials that their makers gave to the public domain (CC0): Poly Haven's
rock_05, sandstone_cracks, forrest_ground_03 and aerial_grass_rock, and ambientCG's Wood027. No scan shows
Persepolis: colours are moved to the stone, earth and plaster described in the sources, and the joints of the
walls, the bricks and the tool marks are drawn here. Every surface repeats without a seam. It is stored as tall
pictures with one square per surface: colour, slope east, slope north, and hollows.
"""
import hashlib
import io
import json
import os
import tarfile
import urllib.request

import numpy as np
from PIL import Image

N = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'places', 'surfaces')
F = np.fft.rfftfreq(N, 1 / N)[None, :], np.fft.fftfreq(N, 1 / N)[:, None]
V, U = np.mgrid[0:N, 0:N] / N
PACK = 'https://registry.npmjs.org/aframe-enviropacks/-/aframe-enviropacks-0.10.0.tgz'  # carries the CC0 scans unchanged
PACK_SHA = 'ce5772095da479c237e311cbd4a364f24e7bdacc00a7f7a1d22eb48aa9f139bd'
STORE = os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'scans.tgz')


def norm(a):
    return (a - a.mean()) / (a.std() + 1e-9)


def noise(rng, lo, hi, slope=1.0, sx=1.0, sy=1.0):
    """Seamless noise with waves between lo and hi per tile; sx, sy stretch it."""
    fx, fy = F
    f = np.hypot(fx * sx, fy * sy)
    amp = np.where((f >= lo) & (f <= hi), 1 / np.maximum(f, 1e-6) ** slope, 0)
    ph = rng.uniform(0, 2 * np.pi, f.shape)
    return norm(np.fft.irfft2(amp * np.exp(1j * ph) * rng.rayleigh(1, f.shape), (N, N)))


def soft(a, r):
    fx, fy = F
    return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (np.pi * r / N) ** 2 * (fx ** 2 + fy ** 2)), (N, N))


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def warp(a, dx, dy):
    """Shift a tile by dx, dy pixels, wrapping round."""
    y, x = np.mgrid[0:N, 0:N]
    x, y = (x + dx) % N, (y + dy) % N
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    u, v = x - i, y - j
    i2, j2 = (i + 1) % N, (j + 1) % N
    i, j = i % N, j % N
    return (a[j, i] * (1 - u) + a[j, i2] * u) * (1 - v) + (a[j2, i] * (1 - u) + a[j2, i2] * u) * v


def cells(pts, stretch=(1, 1)):
    """Distances to the nearest and second nearest point on the repeating tile, and which is nearest."""
    d1 = np.full((N, N), 9.0)
    d2 = np.full((N, N), 9.0)
    who = np.zeros((N, N), int)
    for k, (px, py) in enumerate(pts):
        dx = (U - px + .5) % 1 - .5
        dy = (V - py + .5) % 1 - .5
        d = np.hypot(dx * stretch[0], dy * stretch[1])
        near = d < d1
        d2 = np.where(near, d1, np.minimum(d2, d))
        who = np.where(near, k, who)
        d1 = np.where(near, d, d1)
    return d1, d2, who


def cracks(rng, n, width, lo=3, hi=40, wob=26):
    d1, d2, _ = cells(rng.random((n, 2)))
    e = warp(d2 - d1, noise(rng, lo, hi, 1.2) * wob, noise(rng, lo, hi, 1.2) * wob)
    return np.exp(-(e / width) ** 2)


def scans():
    if not os.path.exists(STORE):
        os.makedirs(os.path.dirname(STORE), exist_ok=True)
        with urllib.request.urlopen(PACK) as r:
            data = r.read()
        if hashlib.sha256(data).hexdigest() != PACK_SHA:
            raise SystemExit('The scans are not the ones this tool was written for.')
        with open(STORE, 'wb') as fh:
            fh.write(data)
    return tarfile.open(STORE)


class Scan:
    """One scanned material: lum (light and dark, mean 0), hue (colour casts), slope x and y, height."""

    def __init__(self, tar, name, colour, normal, flat=60, marks=()):
        def img(f):
            return Image.open(io.BytesIO(tar.extractfile(f'package/asset/{name}/{f}').read())).convert('RGB').resize((N, N), Image.LANCZOS)
        c = (np.asarray(img(colour)) / 255.0) ** 2.2
        lum = np.log(c @ [.3, .5, .2] + .01)
        self.lum = lum - soft(lum, flat)  # the light of the day it was scanned, taken out
        hue = c / (c.sum(2, keepdims=True) + 1e-6)
        self.hue = hue / hue.mean((0, 1)) - 1
        n = np.asarray(img(normal)) / 127.5 - 1
        self.sx, self.sy = -n[..., 0] / np.maximum(n[..., 2], .3), -n[..., 1] / np.maximum(n[..., 2], .3)
        self.sx, self.sy = self.sx - self.sx.mean(), self.sy - self.sy.mean()
        k = np.zeros((N, N))  # striking marks would show the repeat: cover them with another piece of the scan
        for u, v, r in marks:
            d = np.hypot((U - u + .5) % 1 - .5, (V - v + .5) % 1 - .5)
            k = np.maximum(k, 1 - step(r * .6, r, d))
        go = lambda a: a + (np.roll(a, (N // 5, -N // 3), (0, 1)) - a) * (k if a.ndim == 2 else k[..., None])
        self.lum, self.hue, self.sx, self.sy = go(self.lum), go(self.hue), go(self.sx), go(self.sy)
        self.h = height(self.sx, self.sy)

    def coat(self, rgb, light=1.0, cast=.5):
        """The scan's grain in another colour (0..255, sRGB)."""
        base = (np.array(rgb, float) / 255) ** 2.2
        return base * np.exp(self.lum * light)[..., None] * (1 + self.hue * cast)


def height(sx, sy):
    """Heights, in tiles, whose slopes fit best."""
    fx, fy = F[0] * 2j * np.pi, -F[1] * 2j * np.pi
    d = np.abs(fx) ** 2 + np.abs(fy) ** 2
    d[0, 0] = 1
    return np.fft.irfft2((np.conj(fx) * np.fft.rfft2(sx) + np.conj(fy) * np.fft.rfft2(sy)) / d, (N, N))


def slopes(h, size):
    """Slopes of a height given in metres, on a tile of `size` metres."""
    k = N / size / 2
    return (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k, (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * k


def paint(c, rgb, k):  # c is linear light
    k = np.clip(k, 0, 1)[..., None]
    return c * (1 - k) + (np.array(rgb, float) / 255) ** 2.2 * k


def shade(c, *k):
    for a in k:
        c = c * a[..., None]
    return c


def moved(a, dx, dy, turn):
    """A different piece of the same scan for every stone: shifted by whole pixels, mirrored where turn is 1."""
    y, x = np.mgrid[0:N, 0:N]
    x = np.where(turn > 0, -x, x)
    return a[(y + dy) % N, (x + dx) % N]


def dressed(S, rng, tool=1.0):  # limestone worked with a toothed chisel; colour, height detail in metres on a 1.6 m tile
    r = S['rock']
    mid = noise(rng, 2, 14, 1)
    c = r.coat((176, 168, 152), .62, .55)
    c = paint(c, (196, 176, 142), .16 + .16 * noise(rng, 1, 6))
    c = paint(c, (150, 148, 142), .10 + .12 * mid)
    fan = noise(rng, 1, 3)
    teeth = noise(rng, 70, 240, .3, 1, .10) * step(-.8, .9, noise(rng, 2, 9)) + .6 * noise(rng, 70, 240, .3, 1, .22) * step(.2, 1.4, fan)
    vein = cracks(rng, 7, .0018, 2, 30, 50) * step(.2, 1.3, noise(rng, 2, 7))
    c = paint(c, (222, 216, 202), .4 * vein)
    return shade(c, 1 + .03 * teeth), teeth * .0004 * tool, r


def limestone(S, rng):
    size = 1.6
    c, h, r = dressed(S, rng)
    a, b = slopes(h + .0016 * noise(rng, 2, 12), size)
    return c, a + .55 * r.sx, b + .55 * r.sy, r.h, size


def polished(S, rng):  # the dark, almost black limestone of the doorways, polished
    size, r = 2.0, S['rock']
    c = r.coat((92, 90, 87), .34, .3)
    vein = cracks(rng, 9, .0016, 2, 30, 60) + .5 * cracks(rng, 26, .0011, 3, 60, 30)
    c = paint(c, (182, 176, 164), .42 * vein * step(-.4, 1, noise(rng, 2, 8)))
    c = shade(c, 1 + .10 * noise(rng, 1, 6))
    return c, .07 * r.sx, .07 * r.sy, r.h, size


def blocks(rng, rows, cuts, slant, bow):
    """Courses of large stones; joints may lean and bow, as in the terrace wall. Distance to the joint, stone number, place in the stone."""
    hs = np.array(rows, float)
    ys = np.concatenate([[0], np.cumsum(hs / hs.sum())])
    u, v = (U + noise(rng, 1, 5) * bow) % 1, (V + noise(rng, 1, 5) * bow) % 1
    over = np.floor(V + (v - V + .5) % 1 - .5).astype(int)  # stones that reach across the edge of the tile
    dist, who, near = np.full((N, N), 1.0), np.zeros((N, N), int), np.zeros((N, N), int)
    px, py = np.zeros((N, N)), np.zeros((N, N))
    k = 0
    for r in range(len(hs)):
        inr = (v >= ys[r]) & (v < ys[r + 1])
        t = (v - ys[r]) / (ys[r + 1] - ys[r])
        dy = np.minimum(v - ys[r], ys[r + 1] - v)
        n = cuts[r]
        xs = (np.arange(n) + rng.uniform(.25, .75, n)) / n
        sl = rng.uniform(-slant, slant, n)
        e = np.stack([((u - (xs[i] + sl[i] * (t - .5)) + .5) % 1) - .5 for i in range(n)])
        dist = np.where(inr, np.minimum(dy, np.abs(e).min(0)), dist)
        right = np.where(e >= 0, e, 9)
        idx = np.where((e >= 0).any(0), right.argmin(0), e.argmax(0))
        who = np.where(inr, k + idx, who)
        left = U + (u - U + .5) % 1 - .5 - np.where((e >= 0).any(0), right.min(0), 1 + e.max(0))
        near = np.where(inr, np.floor(left + slant).astype(int), near)
        px, py = np.where(inr, np.where(right.min(0) < 9, right.min(0), 0) * n - .5, px), np.where(inr, t - .5, py)
        k += n
    return dist, who, k, px, py, who * 6 + np.clip(near + 1, 0, 1) * 3 + np.clip(over + 1, 0, 2)


def wall(S, rng, size, rows, cuts, slant, bow, joint, edge, uneven, tones):
    """Dry masonry. The joints are hairlines; what the eye sees is the rounded edge of each stone and its own tone."""
    dist, who, k, px, py, name = blocks(rng, rows, cuts, slant, bow)
    d = dist * size + .0011 * noise(rng, 30, 300, .7)
    c, h, r = dressed(S, rng, 1.5)
    ox, oy, turn = rng.integers(0, N, k)[who], rng.integers(0, N, k)[who], rng.integers(0, 2, k)[who]
    c = np.stack([moved(c[..., i], ox, oy, turn) for i in range(3)], 2)
    sx, sy, fine = moved(r.sx, ox, oy, turn) * np.where(turn > 0, -1, 1), moved(r.sy, ox, oy, turn), moved(h, ox, oy, turn)
    lv, warm, tx, ty = (rng.normal(0, 1, k)[who] for _ in range(4))
    chip = step(.8, 2.2, noise(rng, 14, 70, .9)) * (1 - step(.0, edge * 1.9, d))
    bed = 1 - step(0, joint, d)
    round_ = 1 - step(0, edge, d + .3 * edge * noise(rng, 20, 120, .8))
    H = -.4 * edge * round_ ** 2 - .55 * edge * chip - .010 * bed + uneven * (.5 * lv + .8 * (tx * px + ty * py) + .35 * noise(rng, 3, 24, 1)) + fine * 2
    a, b = slopes(H, size)
    drip = step(.5, 2.2, noise(rng, 5, 70, .9, 1, .07)) * step(-.5, 1, noise(rng, 1, 4))
    c = shade(c, np.exp(tones * .35 * lv), 1 - .62 * bed, 1 - .10 * round_, 1 + .10 * chip, 1 - .12 * drip)
    c = c * (1 + .035 * warm[..., None] * np.array([1, .1, -1.2]))
    hollow = np.clip(1 - .75 * bed - .22 * round_, 0, 1)
    STONES.append(name)
    return c, a + .6 * sx, b + .6 * sy, hollow, size


def masonry(S, rng):
    return wall(S, rng, 6.0, [1.3, .9, 1.6, 1.1, 1.4], [3, 5, 3, 4, 3], .045, .0035, .0045, .022, .010, .10)


def ashlar(S, rng):  # smooth faced blocks with fine joints
    return wall(S, rng, 4.0, [1, 1.1, .9, 1], [2, 2, 3, 2], .0, .0004, .003, .006, .0014, .055)


def plaster(S, rng):  # mud plaster with a thin greenish-grey finish, laid on by hand
    size, s = 4.0, S['sand']
    big, mid = noise(rng, 1, 5, 1.2), noise(rng, 5, 30, 1.2)
    sweep = noise(rng, 5, 50, 1.1, 1, .5)
    c = s.coat((190, 187, 164), .42, .25)
    c = paint(c, (208, 200, 172), .22 + .2 * big)
    c = paint(c, (166, 166, 148), .14 + .14 * mid)
    straw = step(2.3, 3.0, noise(rng, 70, 300, .3, 1, .14)) + step(2.3, 3.0, noise(rng, 70, 300, .3, .14, 1))
    c = paint(c, (206, 188, 136), .18 * straw)
    a, b = slopes(.0030 * big + .0022 * mid + .0008 * sweep, size)
    return shade(c, 1 + .018 * sweep), a + .22 * s.sx, b + .22 * s.sy, s.h, size


def mudbrick(S, rng):  # courses of 33 x 13 cm bricks in mud mortar
    size, rows, cols, s = 2.72, 16, 8, S['sand']
    q = (V * rows + noise(rng, 2, 9) * .05) % rows
    r = np.floor(q).astype(int)
    p = (U * cols + .5 * (r % 2) + noise(rng, 2, 9) * .04) % cols
    c_ = np.floor(p).astype(int)
    fx, fy = p - c_, q - r
    d = np.minimum(np.minimum(fx, 1 - fx) * .34, np.minimum(fy, 1 - fy) * .17) + .004 * noise(rng, 10, 120, .8)
    lv = rng.normal(0, 1, (rows, cols))[r, c_]
    b = step(.004, .026, d)
    c = s.coat((156, 130, 99), .8, .5)
    c = paint(c, (174, 148, 114), b * (.45 + .2 * lv))
    straw = step(2.3, 3.0, noise(rng, 60, 300, .3, 1, .16))
    c = paint(c, (196, 174, 130), .4 * straw)
    a, e = slopes(.012 * b + .0035 * lv * b + .002 * noise(rng, 6, 60, 1), size)
    return shade(c, .8 + .2 * b), a + .5 * s.sx, e + .5 * s.sy, .55 + .45 * b, size


def cedar(S, rng):  # sawn and planed planks, grain along the first axis
    size, planks, w = 1.4, 4, S['wood']
    p = np.floor(V * planks).astype(int)
    f = V * planks - p
    ox, oy, turn = rng.integers(0, N, planks)[p], rng.integers(0, N, planks)[p], np.zeros((N, N), int)
    c = w.coat((146, 96, 61), 1.5, .5)
    c = np.stack([moved(c[..., i], ox, oy, turn) for i in range(3)], 2)
    e = np.minimum(f, 1 - f) * size / planks
    gap, soft_ = 1 - step(.0005, .003, e), 1 - step(0, .008, e)
    a, b = slopes(-.004 * gap - .0015 * soft_ + .0004 * noise(rng, 6, 200, .7, 9, 1), size)
    return shade(c, np.exp(.12 * rng.normal(0, 1, planks)[p]), 1 - .8 * gap), a + moved(w.sx, ox, oy, turn), b + moved(w.sy, ox, oy, turn), 1 - .7 * gap - .15 * soft_, size


def earth(S, rng):  # trodden court: packed earth, dust and fine gravel
    size, s, g = 3.0, S['sand'], S['gravel']
    c = s.coat((188, 172, 145), .75, .35)
    k = step(-.2, 1.3, noise(rng, 2, 12, 1))
    grit = np.clip(np.exp(g.lum * 1.5), .3, 3)
    c = shade(c, 1 + (grit - 1) * .55 * k)
    c = paint(c, (204, 190, 164), .20 + .18 * noise(rng, 1, 5))
    peb = step(.45, 1.0, g.lum) * k
    c = paint(c, (192, 186, 174), .55 * peb)
    a, b = slopes(.004 * noise(rng, 2, 16, 1.1), size)
    return c, a + .5 * s.sx + .8 * k * g.sx, b + .5 * s.sy + .8 * k * g.sy, s.h, size


def steppe(S, rng):  # dry grass, straw and wormwood over pale soil
    size, d, g = 6.0, S['straw'], S['gravel']
    big, mid = noise(rng, 1, 6, 1), noise(rng, 5, 40, 1)
    c = d.coat((182, 163, 126), 1.0, .6)
    c = paint(c, (204, 184, 146), .3 + .3 * big)
    c = shade(c, np.clip(np.exp(g.lum * .8), .4, 2.2))
    c = paint(c, (150, 142, 98), .5 * step(.2, 1.8, mid))
    c = shade(c, np.clip(np.exp(d.lum * .6), .5, 1.8))
    a, b = slopes(.012 * mid + .02 * big, size)
    return c, a + .7 * d.sx + .5 * g.sx, b + .7 * d.sy + .5 * g.sy, d.h, size


def rock(S, rng):  # bedded limestone of the hill
    size, r = 7.0, S['rock']
    bed = warp(noise(rng, 1, 8, 1.0, 1, .22), noise(rng, 1, 5) * 14, noise(rng, 1, 5) * 30)
    d1, d2, who = cells(rng.random((70, 2)), (1, 1.8))
    e = warp(d2 - d1, noise(rng, 4, 60) * 13, noise(rng, 4, 60) * 13)
    crack = 1 - step(.0, .010, e)
    lv = rng.normal(0, 1, 70)[who]
    c = r.coat((178, 163, 139), 1.0, .6)
    c = paint(c, (200, 186, 160), .25 + .2 * bed)
    c = paint(c, (150, 128, 96), .12 + .18 * noise(rng, 1, 6))
    c = shade(c, np.exp(.08 * lv), 1 - .6 * crack)
    a, b = slopes(.075 * bed + .03 * lv * (1 - crack) - .05 * crack + .003 * noise(rng, 20, 200, .9), size)
    return c, a + .9 * r.sx, b + .9 * r.sy, 1 - .7 * crack, size


def cloth(S, rng):  # plain weave
    size, k = .8, 160
    warp_, weft = np.sin(2 * np.pi * U * k), np.sin(2 * np.pi * V * k)
    over = np.where((np.floor(U * k * 2) + np.floor(V * k * 2)) % 2 > 0, np.abs(warp_), np.abs(weft))
    slub = noise(rng, 20, 300, .5, 1, .08) + noise(rng, 20, 300, .5, .08, 1)
    c = np.ones((N, N, 3)) * .72 * (1 + .10 * (over - .6) + .035 * slub)[..., None]
    a, b = slopes(.00022 * over + .00010 * slub + .0008 * noise(rng, 2, 10), size)
    return c, a, b, over, size


STONES = []  # for each wall: which stone, and whether it began in the tile to the left or above
KINDS = [limestone, polished, masonry, ashlar, plaster, mudbrick, cedar, earth, steppe, rock, cloth]


def main():
    os.makedirs(OUT, exist_ok=True)
    tar = scans()
    S = {'rock': Scan(tar, 'rock_05_2k_jpg', 'rock_05_diff_2k.jpg', 'rock_05_nor_2k.jpg', marks=[(.645, .385, .07), (.94, .585, .09), (.07, .79, .10), (.30, .805, .06), (.46, .815, .07), (.70, .41, .05)]),
         'sand': Scan(tar, 'sandstone_cracks_2k_jpg', 'sandstone_cracks_diff_2k.jpg', 'sandstone_cracks_nor_2k.jpg'),
         'straw': Scan(tar, 'forrest_ground_03_2k_jpg', 'forrest_ground_03_diff_2k.jpg', 'forrest_ground_03_nor_2k.jpg'),
         'gravel': Scan(tar, 'aerial_grass_rock_2k_jpg', 'aerial_grass_rock_diff_2k.jpg', 'aerial_grass_rock_nor_2k.jpg', 24),
         'wood': Scan(tar, 'Wood027_2K-JPG', 'Wood027_2K_Color.jpg', 'Wood027_2K_Normal.jpg')}
    n = len(KINDS)
    col = np.zeros((N * n, N, 3), np.uint8)
    form = np.zeros((3, N * n, N), np.uint8)
    meta = []
    for i, fn in enumerate(KINDS):
        c, sx, sy, hollow, size = fn(S, np.random.default_rng(1000 + i))
        s = slice(i * N, (i + 1) * N)
        c = np.clip(c, 0, 1)
        col[s] = c ** (1 / 2.2) * 255 + .5
        lo, hi = np.percentile(hollow, [1, 99])
        for k, a in enumerate((sx * .5 + .5, sy * .5 + .5, (hollow - lo) / (hi - lo + 1e-9))):
            form[k, s] = np.clip(a, 0, 1) * 255 + .5
        meta.append({'name': fn.__name__, 'size': size, 'mean': [round(float(v), 4) for v in c.mean((0, 1))]})
        print(fn.__name__, meta[-1], 'slope', round(float(sx.std()), 3))
    Image.fromarray(col).save(os.path.join(OUT, 'colour.webp'), quality=84, method=5)
    for k, name in enumerate(('slope-x', 'slope-y', 'hollow')):
        Image.fromarray(form[k]).save(os.path.join(OUT, name + '.webp'), quality=(74, 74, 50)[k], method=5)
    Image.fromarray(np.concatenate(STONES).astype(np.uint8)).save(os.path.join(OUT, 'stones.webp'), lossless=True, method=6)
    with open(os.path.join(OUT, 'surfaces.json'), 'w', encoding='utf-8') as fh:
        json.dump({'_doc': 'Written by tools/places/textures.py. Do not edit.', 'px': N, 'layers': meta}, fh, indent=1)
        fh.write('\n')


if __name__ == '__main__':
    main()
