#!/usr/bin/env python3
"""Draw the surfaces that every 3D place shares: stone, masonry, plaster, brick, wood, earth, rock and cloth.

    python3 -m pip install numpy pillow
    python3 tools/places/textures.py          # writes public/places/surfaces/*.webp and surfaces.json

Nothing here is a photograph. Each surface is drawn from noise and simple rules, repeats without a seam, and
is stored as two tall pictures with one square per surface: colour and height. The viewer takes the slopes
from the heights.
"""
import json
import os

import numpy as np
from PIL import Image

N = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'places', 'surfaces')
F = np.fft.rfftfreq(N, 1 / N)[None, :], np.fft.fftfreq(N, 1 / N)[:, None]
V, U = np.mgrid[0:N, 0:N] / N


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


def mix(rgb, a):
    return np.array(rgb, float)[None, None, :] / 255 * np.ones((N, N, 1)) if a is None else np.array(rgb, float)[None, None, :] / 255 * a[..., None]


def tone(base, *layers):
    c = mix(base, None)
    for rgb, k in layers:
        k = np.clip(k, 0, 1)[..., None]
        c = c * (1 - k) + np.array(rgb, float) / 255 * k
    return c


def shade(c, *k):
    for a in k:
        c = c * a[..., None]
    return c


def limestone(rng):  # grey limestone, dressed with a toothed chisel
    big, mid, fine = noise(rng, 1, 6, 1), noise(rng, 6, 60, 1), noise(rng, 60, 400, .6)
    tool = noise(rng, 60, 220, .4, 1, .12) * step(-.6, .8, noise(rng, 2, 9))
    pits = step(1.7, 2.6, noise(rng, 30, 160, .7))
    vein = cracks(rng, 14, .003) * step(-.2, 1, noise(rng, 2, 7))
    h = .012 * big + .014 * mid + .0035 * fine + .006 * tool - .045 * pits - .02 * vein
    c = tone((171, 164, 151), ((194, 186, 169), .5 + .28 * big), ((146, 141, 133), .22 + .2 * mid), ((189, 166, 130), .12 + .22 * noise(rng, 1, 5)), ((222, 216, 204), .55 * vein), ((104, 97, 87), .6 * pits))
    return shade(c, 1 + .035 * fine + .02 * tool), h, 1.6


def polished(rng):  # the dark, almost black limestone of the doorways, polished
    big, mid = noise(rng, 1, 6, 1), noise(rng, 5, 50, 1)
    vein = cracks(rng, 9, .0022, 2, 30, 60) + .5 * cracks(rng, 30, .0014, 3, 60, 30)
    foss = step(2.0, 2.7, noise(rng, 24, 90, .6))
    c = tone((86, 84, 81), ((110, 106, 100), .4 + .25 * big), ((66, 65, 64), .3 + .25 * mid), ((178, 172, 160), .5 * vein * step(-.5, 1, noise(rng, 2, 8))), ((150, 146, 138), .5 * foss))
    return shade(c, 1 + .02 * noise(rng, 60, 300, .5)), .004 * mid + .0012 * noise(rng, 60, 400, .5) - .006 * vein, 2.0


def blocks(rng, rows, cuts, joint, slant):  # courses of large stones with slanted joints, as in the terrace wall
    hs = np.array(rows, float)
    ys = np.concatenate([[0], np.cumsum(hs / hs.sum())])
    wx, wy = noise(rng, 1, 5) * .004, noise(rng, 1, 5) * .0035
    u, v = (U + wx) % 1, (V + wy) % 1
    dist = np.full((N, N), 1.0)
    who = np.zeros((N, N), int)
    k = 0
    for r in range(len(hs)):
        inr = (v >= ys[r]) & (v < ys[r + 1])
        t = (v - ys[r]) / (ys[r + 1] - ys[r])
        dy = np.minimum(v - ys[r], ys[r + 1] - v)
        n = cuts[r]
        xs = np.sort((np.arange(n) + rng.uniform(.18, .82, n)) / n)
        sl = rng.uniform(-slant, slant, n)
        e = np.stack([((u - (xs[i] + sl[i] * (t - .5)) + .5) % 1) - .5 for i in range(n)])
        dist = np.where(inr, np.minimum(dy, np.abs(e).min(0)), dist)
        right = np.where(e >= 0, e, 9)
        idx = np.where((e >= 0).any(0), right.argmin(0), e.argmax(0))
        who = np.where(inr, k + idx, who)
        k += n
    return dist, who, k


def masonry(rng):
    dist, who, k = blocks(rng, [1.3, .9, 1.6, 1.1, 1.4], [3, 5, 3, 4, 3], .004, .05)
    lv, hue = rng.normal(0, 1, k)[who], rng.normal(0, 1, k)[who]
    c0, h0, _ = limestone(rng)
    edge = dist + noise(rng, 20, 200, .8) * .0009
    seam, chip = 1 - step(.0004, .0022, edge), 1 - step(.001, .011, edge + .003 * noise(rng, 8, 60))
    tiltx, tilty = rng.normal(0, 1, k)[who], rng.normal(0, 1, k)[who]
    h = 1.6 * h0 + .1 * lv + .5 * (tiltx * (U - .5) + tilty * (V - .5)) - .55 * seam - .22 * chip + .05 * noise(rng, 3, 30)
    streak = step(.2, 2, noise(rng, 3, 60, .8, 1, .08))
    c = shade(c0, 1 + .055 * lv, 1 - .5 * seam, 1 - .12 * chip, 1 - .1 * streak)
    return np.clip(c * (1 + .025 * hue[..., None] * np.array([1, .2, -.9])), 0, 1), h, 6.0


def ashlar(rng):  # smooth faced blocks with fine joints
    dist, who, k = blocks(rng, [1, 1, 1, 1], [2, 2, 3, 2], .002, 0)
    lv = rng.normal(0, 1, k)[who]
    c0, h0, _ = limestone(rng)
    seam = 1 - step(.0002, .0011, dist)
    return shade(c0, 1 + .03 * lv, 1 - .42 * seam), 1.1 * h0 - .2 * seam + .02 * lv, 4.0


def plaster(rng):  # mud plaster with a thin greenish-grey finish, laid on by hand
    big, mid = noise(rng, 1, 5, 1.2), noise(rng, 5, 30, 1.2)
    sweep = noise(rng, 6, 70, .9, 1, .35)
    straw = step(2.2, 3.0, noise(rng, 50, 260, .3, 1, .16)) + step(2.2, 3.0, noise(rng, 50, 260, .3, .16, 1))
    hair = cracks(rng, 40, .0016, 3, 60, 20) * step(.1, 1.2, noise(rng, 2, 8))
    h = .07 * big + .05 * mid + .02 * sweep + .003 * noise(rng, 100, 400, .4) - .03 * hair + .008 * straw
    c = tone((186, 183, 160), ((200, 194, 168), .5 + .3 * big), ((168, 170, 150), .3 + .25 * mid), ((206, 190, 140), .4 * straw), ((128, 122, 104), .45 * hair))
    return shade(c, 1 + .02 * sweep), h, 4.0


def mudbrick(rng):  # courses of 33 x 13 cm bricks in mud mortar
    rows, cols = 16, 8
    q = (V * rows + noise(rng, 2, 9) * .05) % rows
    r = np.floor(q).astype(int)
    p = (U * cols + .5 * (r % 2) + noise(rng, 2, 9) * .04) % cols
    c_ = np.floor(p).astype(int)
    fx, fy = p - c_, q - r
    d = np.minimum(np.minimum(fx, 1 - fx) * .35, np.minimum(fy, 1 - fy) * .16) + .004 * noise(rng, 10, 90, .8)
    lv = rng.normal(0, 1, (rows, cols))[r, c_]
    b = step(.008, .024, d)
    h = .12 * b + .03 * lv * b + .016 * noise(rng, 20, 200, .8) + .03 * noise(rng, 3, 16)
    straw = step(2.3, 3.0, noise(rng, 60, 260, .3, 1, .2))
    c = tone((150, 126, 96), ((168, 141, 106), b * (.6 + .2 * lv)), ((190, 168, 126), .4 * straw), ((120, 98, 74), .22 + .2 * noise(rng, 2, 12)))
    return shade(c, 1 + .03 * noise(rng, 60, 300, .5)), h, 2.72


def cedar(rng):  # sawn and planed planks, grain along the first axis
    planks = 4
    p = np.floor(V * planks).astype(int)
    f = V * planks - p
    off = rng.random(planks)[p]
    g = warp(noise(rng, 14, 260, .5, 9, 1), noise(rng, 1, 6) * 10, noise(rng, 1, 6) * 14)
    ring = np.sin(2 * np.pi * (V * 26 + off * 9 + .8 * noise(rng, 1, 5, 1.2, 3, 1)))
    gap = 1 - step(.004, .02, np.minimum(f, 1 - f))
    c = tone((133, 86, 54), ((158, 106, 68), .45 + .28 * g), ((104, 62, 38), .28 + .25 * ring), ((70, 42, 27), .8 * gap))
    return shade(c, 1 + .12 * (off - .5)), .010 * g + .006 * ring - .06 * gap, 1.4


def earth(rng):  # trodden court: packed earth with fine gravel
    big, mid = noise(rng, 1, 5, 1), noise(rng, 5, 40, 1)
    peb = noise(rng, 70, 200, .2)
    stone = step(1.25, 1.9, peb)
    c = tone((178, 157, 124), ((196, 176, 142), .5 + .3 * big), ((152, 131, 101), .3 + .25 * mid), ((186, 178, 164), .5 * stone), ((128, 110, 86), .4 * step(1.2, 2.2, -peb)))
    return shade(c, 1 + .05 * noise(rng, 90, 420, .4)), .05 * mid + .05 * stone + .008 * noise(rng, 60, 400, .5), 3.0


def steppe(rng):  # dry grass and wormwood over pale soil
    big, tuft = noise(rng, 1, 6, 1), noise(rng, 14, 70, .5)
    t = step(.1, 1.3, tuft + .5 * big)
    blade = noise(rng, 80, 420, .2)
    c = tone((176, 154, 118), ((196, 172, 132), .4 + .3 * big), ((158, 146, 94), .85 * t), ((122, 124, 84), .5 * t * step(0, 1.4, blade)))
    return shade(c, 1 + .1 * blade * (.4 + .6 * t)), .25 * t + .06 * blade * t + .04 * noise(rng, 30, 200, .7), 6.0


def rock(rng):  # bedded limestone of the hill
    bed = warp(noise(rng, 5, 60, .7, .12, 1), noise(rng, 1, 5) * 20, noise(rng, 1, 5) * 60)
    d1, d2, who = cells(rng.random((60, 2)), (1, 1.7))
    e = warp(d2 - d1, noise(rng, 4, 40) * 14, noise(rng, 4, 40) * 14)
    crack = 1 - step(.0, .016, e)
    lv = rng.normal(0, 1, 60)[who]
    c = tone((158, 143, 122), ((184, 168, 142), .45 + .25 * bed), ((124, 111, 95), .3 + .2 * noise(rng, 3, 30)), ((86, 76, 65), .7 * crack), ((172, 138, 98), .2 + .2 * noise(rng, 1, 5)))
    return shade(c, 1 + .07 * lv, 1 + .05 * noise(rng, 60, 300, .5)), 1.1 * bed * .25 + .5 * lv - .9 * crack + .1 * noise(rng, 20, 200, .8), 7.0


def cloth(rng):  # plain weave with soft folds
    k = 128
    w = np.sin(2 * np.pi * U * k) * np.sin(2 * np.pi * V * k)
    c = tone((214, 210, 202), ((236, 232, 224), .5 + .25 * noise(rng, 2, 20)))
    return shade(c, 1 + .06 * w, 1 + .03 * noise(rng, 20, 200, .5, 1, 6)), .004 * w + .01 * noise(rng, 2, 12), .8


KINDS = [limestone, polished, masonry, ashlar, plaster, mudbrick, cedar, earth, steppe, rock, cloth]


def main():
    os.makedirs(OUT, exist_ok=True)
    n = len(KINDS)
    col = np.zeros((N * n, N, 3), np.uint8)
    high = np.zeros((N * n, N), np.uint8)
    meta = []
    for i, fn in enumerate(KINDS):
        c, h, size = fn(np.random.default_rng(1000 + i))
        s = slice(i * N, (i + 1) * N)
        col[s] = (np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)
        lo, hi = np.percentile(h, [.3, 99.7])
        high[s] = np.clip((h - lo) / (hi - lo) * 255 + .5, 0, 255)
        # heights are drawn in tenths of a metre
        meta.append({'name': fn.__name__, 'size': size, 'relief': round(float(hi - lo) * .1, 5), 'mean': [round(float(v), 4) for v in (np.clip(c, 0, 1) ** 2.2).mean((0, 1))]})
        print(fn.__name__, meta[-1])
    Image.fromarray(col).save(os.path.join(OUT, 'colour.webp'), quality=82, method=4)
    Image.fromarray(high).save(os.path.join(OUT, 'height.webp'), quality=80, method=4)
    with open(os.path.join(OUT, 'surfaces.json'), 'w', encoding='utf-8') as fh:
        json.dump({'_doc': 'Written by tools/places/textures.py. Do not edit.', 'px': N, 'layers': meta}, fh, indent=1)
        fh.write('\n')


if __name__ == '__main__':
    main()
