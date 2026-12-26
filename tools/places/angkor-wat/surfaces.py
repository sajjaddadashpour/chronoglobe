"""The surfaces of the Angkor Wat place: sandstone, thatch, woven bamboo, palm bark, laterite soil and leafy ground.

    python tools/places/angkor-wat/surfaces.py <folder with the scans>      # numpy, pillow

Writes public/places/angkor-wat/surfaces/*.webp and surfaces.json, in the format of tools/places/textures.py. The viewer takes them
in place of the shared set, because site.json says so ("surfaces" under "view").
Scans: Poly Haven, CC0 (old_sandstone_02, thatch_roof_angled, bamboo_wall, palm_tree_bark, red_laterite_soil_stones,
leafy_grass, grass_ground), one folder each with Diffuse.jpg and nor_gl.jpg. None of them shows Angkor. The stone's own colour is moved to
the grey sandstone of the temple; its joints, the courses of the thatch and the weave of the bamboo are drawn here.
Polished stone, wood, rock and cloth are taken over from the shared set.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import textures as T  # noqa: E402
from textures import N, U, V, noise, paint, shade, slopes, soft, step  # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'angkor-wat', 'surfaces')
SCANS = sys.argv[1] if len(sys.argv) > 1 else 'scans'
Image.MAX_IMAGE_PIXELS = None


class Scan(T.Scan):
    def __init__(self, name, flat=60, px=N, box=None):
        def img(f):
            im = Image.open(os.path.join(SCANS, name, f)).convert('RGB')
            if box:
                im = im.crop([int(v * im.size[k % 2]) for k, v in enumerate(box)])
            return np.asarray(im.resize((px, px), Image.LANCZOS))
        c = (img('Diffuse.jpg') / 255.0) ** 2.2
        lum = np.log(c @ [.3, .5, .2] + .01)
        if px == N:
            lum = lum - soft(lum, flat)
        self.lum, self.raw = lum - lum.mean(), c
        hue = c / (c.sum(2, keepdims=True) + 1e-6)
        self.hue = hue / hue.mean((0, 1)) - 1
        n = img('nor_gl.jpg') / 127.5 - 1
        self.sx, self.sy = -n[..., 0] / np.maximum(n[..., 2], .3), -n[..., 1] / np.maximum(n[..., 2], .3)
        self.sx, self.sy = self.sx - self.sx.mean(), self.sy - self.sy.mean()
        self.h = T.height(self.sx, self.sy) if px == N else None


def spread(s, rng, times):
    """A scan shown smaller, `times` by `times` on the tile, with two versions mixed so that no copy equals its neighbour."""
    m = Scan.__new__(Scan)
    a, b = rng.integers(0, N, 2), rng.integers(0, N, 2)
    k = step(-.25, .25, noise(rng, 1, 5, .8) + .35 * noise(rng, 10, 60, .8))
    for f in ('lum', 'hue', 'raw', 'sx', 'sy'):
        q = getattr(s, f)
        tall = np.tile(q, (times, times) + (1,) * (q.ndim - 2))
        tall = np.pad(tall, [(0, N - tall.shape[0]), (0, N - tall.shape[1])] + [(0, 0)] * (q.ndim - 2), 'wrap')
        w = k if q.ndim == 2 else k[..., None]
        setattr(m, f, np.roll(tall, tuple(a), (0, 1)) * w + np.roll(tall, tuple(b), (0, 1)) * (1 - w))
    m.h = T.height(m.sx, m.sy)
    return m


def plain(name, boxes, rng, size, tile):
    """Bare stone without its joints: round pieces cut from inside the blocks of a wall, laid over each other on a tile of `tile` m.
    boxes: the inside of each block as shares of the picture; size: metres the picture covers."""
    px = int(N * size / tile)
    s = Scan(name, px=px)
    s.lum = s.lum - blur(s.lum, px // 14)
    s.sx, s.sy = s.sx - blur(s.sx, px // 14), s.sy - blur(s.sy, px // 14)
    out = {f: np.zeros((N, N) + getattr(s, f).shape[2:]) for f in ('lum', 'hue', 'sx', 'sy')}
    sum_ = np.zeros((N, N))
    r = int(min((b[3] - b[1]) for b in boxes) * px / 2) - 1
    y, x = np.mgrid[-r:r, -r:r]
    d = np.hypot(x, y) / r
    n = int(np.ceil(N / (r * .8)))
    for i in range(n):
        for j in range(n):
            b = boxes[rng.integers(len(boxes))]
            cx, cy = int(rng.uniform(b[0] * px + r, max(b[0] * px + r + 1, b[2] * px - r))), int((b[1] + b[3]) / 2 * px)
            w = step(1, .45, d + .16 * np.sin(np.arctan2(y, x) * 5 + i * 3 + j)) ** 3 + 1e-9 * (d < 1)
            fx, fy = (-1 if rng.random() < .5 else 1), (-1 if rng.random() < .5 else 1)
            yy, xx = (y + int((i + .5 * (j % 2)) * N / n)) % N, (x + int(j * N / n)) % N
            sy, sx = cy + y * fy, cx + x * fx
            ok = (sy >= 0) & (sy < px) & (sx >= 0) & (sx < px)
            w = w * ok
            sy, sx = np.clip(sy, 0, px - 1), np.clip(sx, 0, px - 1)
            for f, sign in (('lum', 1), ('hue', 1), ('sx', fx), ('sy', fy)):
                q = getattr(s, f)[sy, sx] * sign
                out[f][yy, xx] += q * (w if q.ndim == 2 else w[..., None])
            sum_[yy, xx] += w
    m = Scan.__new__(Scan)
    for f, q in out.items():
        setattr(m, f, q / np.maximum(sum_, 1e-9)[(...,) + (None,) * (q.ndim - 2)])
    m.lum = T.norm(m.lum) * s.lum.std()  # laying pieces over each other pales the grain: give it back its strength
    k = s.sx.std() / m.sx.std()
    m.sx, m.sy = m.sx * k, m.sy * k
    m.h = T.height(m.sx, m.sy)
    return m


def blur(a, r):
    """Box blur, twice, wrapping round."""
    for ax in (0, 1, 0, 1):
        c = np.cumsum(np.concatenate([np.take(a, range(-r, 0), ax), a, np.take(a, range(0, r + 1), ax)], ax), ax)
        n = a.shape[ax]
        a = (np.take(c, range(2 * r, 2 * r + n), ax) - np.concatenate([np.zeros_like(np.take(c, [0], ax)), np.take(c, range(0, n - 1), ax)], ax)) / (2 * r + 1)
    return a


def dressed(S, rng, tool=1.0, stain=1.0):
    """The temple's sandstone, rubbed smooth: grey with a breath of green or ochre, thin beds, a few pits. New in 1150, so no lichen."""
    r = S['rock']
    c = r.coat((170, 167, 156), .95 * stain, .25 * stain)
    bed = noise(rng, 2, 26, 1.1, 1, .12)
    c = paint(c, (184, 170, 142), stain * np.clip(.10 + .16 * noise(rng, 1, 6), 0, .5))
    c = paint(c, (148, 152, 146), stain * np.clip(.10 + .16 * bed, 0, .45))
    pit = step(2.1, 3.0, noise(rng, 40, 170, .6))
    rub = noise(rng, 60, 300, .4, 1, .22)
    return shade(c, 1 + .012 * rub, 1 - .22 * pit), (.00010 * rub - .0009 * pit) * tool, r


def limestone(S, rng):  # its name in the viewer; here it is smooth sandstone
    size = 1.6
    c, h, r = dressed(S, rng)
    a, b = slopes(h + .0009 * noise(rng, 2, 12), size)
    return c, a + .42 * r.sx, b + .42 * r.sy, r.h, size


def masonry(S, rng):  # the large blocks of the base
    return T.wall(S, rng, 6.0, [1.1, .9, 1.2, 1, 1.1, .9, 1], [4, 5, 4, 6, 4, 5, 4], .02, .0010, .0030, .009, .003, .07)


def ashlar(S, rng):  # dry joints as thin as a blade; blocks of 40 to 60 cm height
    return T.wall(S, rng, 4.0, [1, 1.15, .9, 1.05, 1, .85, 1.1, .95], [3, 4, 3, 3, 4, 3, 4, 3], .012, .0006, .0022, .005, .0016, .060)


def plaster(S, rng):  # its name in the viewer; here the stone under the carvings, without joints that would cut the figures
    size = 2.4
    c, h, r = dressed(S, rng, .7, .5)  # quiet, so that the figures carry the wall
    a, b = slopes(h, size)
    c = np.clip(c * 1.62, 0, 1)  # lighter than the weathered scan, because the cut was fresh; the shade is kept with the carving (reliefs.py)
    return c, a + .18 * r.sx, b + .18 * r.sy, r.h, size


def bark(S, rng):  # trunks of palms: old leaf scars run round them
    s = S['bark']
    c = s.coat((150, 136, 118), .9, .5)
    k = step(.13, .07, np.abs(U - .22)) * step(.26, .20, np.abs(V - .46))  # one torn spot would show the repeat: another piece covers it
    go = lambda a: a + (np.roll(a, N // 2, 1) - a) * (k if a.ndim == 2 else k[..., None])
    return go(c), .8 * go(s.sx), .8 * go(s.sy), go(s.h), 1.3


def earth(S, rng):  # trodden soil round the house: laterite, dusted pale
    s = S['soil']
    c = s.coat((152, 126, 102), 1.0, .5)
    c = paint(c, (176, 158, 134), np.clip(.28 + .20 * noise(rng, 1, 7), 0, .7))
    trod = noise(rng, 3, 16, 1.1)
    a, b = slopes(.0045 * trod, 4.0)
    return shade(c, 1 + .04 * trod), a + .8 * s.sx, b + .8 * s.sy, s.h, 4.0


def steppe(S, rng):  # the grounds and fields: short grass with fallen leaves, in January still green in most places
    s, t = S['leaves'], S['turf']
    big = noise(rng, 1, 5, 1)
    c = s.raw * .82 + s.raw.mean(2, keepdims=True) * .18
    c = c / c.mean((0, 1)) * (np.array([104, 108, 68]) / 255.) ** 2.2
    d = t.raw / t.raw.mean((0, 1)) * (np.array([116, 111, 76]) / 255.) ** 2.2
    k = np.clip(.42 + .30 * noise(rng, 2, 9, 1), 0, .9)[..., None]
    c = c * (1 - k) + d * k
    c = paint(c, (158, 143, 98), np.clip(.10 + .13 * big, 0, .40))  # dry season: some of it has turned
    a, b = slopes(.010 * big, 3.9)
    return c, a + .8 * s.sx, b + .8 * s.sy, s.h, 3.9


def thatch(S, rng):  # palm leaf and grass, laid in courses of 27 cm; the lower edge of each course is ragged
    s, size, rows = S['thatch'], 1.08, 4
    rag = .045 * noise(rng, 20, 300, .5, 1, .02) + .05 * noise(rng, 3, 14)
    q = (V * rows + rag) % 1  # 0 at the top of a course as it is seen, 1 at its lower edge
    lip = step(.965, .999, q)
    c = s.coat((172, 142, 98), 1.05, .5)
    c = paint(c, (150, 138, 118), np.clip(.20 + .22 * noise(rng, 2, 60, .8, 1, .06), 0, .6))
    dark = 1 - .55 * step(.14, .0, q)  # the shade under the course above
    a, b = slopes(.018 * q * (1 - lip), size)
    return shade(c, dark, 1 - .18 * lip), np.clip(a, -1, 1) * .3 + s.sx, np.clip(b, -1, 1) * .6 + s.sy, dark, size


def bamboo(S, rng):  # walls and mats: split bamboo, two over and two under
    s, size, n = S['bamboo'], .8, 28
    iu, iv = np.floor(U * n).astype(int), np.floor(V * n).astype(int)
    fu, fv = U * n - iu, V * n - iv
    up = ((iu + iv) % 4) < 2  # the upright strip lies on top
    across, strip = np.where(up, fu, fv), np.where(up, iu, iv + n)
    # along a strip: how far to where it dives under its neighbours
    run = np.where(up, ((iu + iv) % 4 + fv) / 2, ((iu + iv) % 4 - 2 + fu) / 2)
    edge = np.minimum(across, 1 - across)
    arch = np.sin(np.clip(run, 0, 1) * np.pi) ** .6
    tone, shift = rng.normal(0, 1, 2 * n)[strip], rng.integers(0, N, 2 * n)[strip]
    along, wide = np.where(up, V, U), across / 9
    y, x = (along * N * .8 + shift).astype(int) % N, (wide * N + shift * 7).astype(int) % N
    grain, turn = s.lum[y, x], s.sx[y, x]
    c = (np.array((186, 158, 108)) / 255.) ** 2.2 * np.exp(.55 * grain + .10 * tone)[..., None] * (1 + .05 * tone[..., None] * np.array([1, .2, -1]))
    gap = step(.0, .07, edge)
    h = .0022 * arch * step(0, .22, edge) - .0015 * (1 - gap)
    a, b = slopes(h, size)
    a, b = a + np.where(up, turn, 0) * .5, b + np.where(up, 0, turn) * .5
    hollow = (.35 + .65 * gap) * (.55 + .45 * arch)
    return shade(c, .45 + .55 * gap, .78 + .22 * arch), a, b, hollow, size


def shared(name):
    """A layer of the shared set, as it is."""
    P = os.path.join(T.OUT)
    meta = json.load(open(os.path.join(P, 'surfaces.json'), encoding='utf-8'))['layers']
    i = next(k for k, l in enumerate(meta) if l['name'] == name)
    cut = lambda f, m: np.asarray(Image.open(os.path.join(P, f)).convert(m).crop((0, i * N, N, (i + 1) * N))) / 255.

    def go(S, rng):
        return cut('colour.webp', 'RGB') ** 2.2, cut('slope-x.webp', 'L') * 2 - 1, cut('slope-y.webp', 'L') * 2 - 1, cut('hollow.webp', 'L'), meta[i]['size']
    go.__name__ = name
    return go


# The viewer knows the first ten by their place in the list (render.mjs), so the order stays; thatch and bamboo follow.
KINDS = [limestone, shared('polished'), masonry, ashlar, plaster, bark, shared('cedar'), earth, steppe, shared('rock'), shared('cloth'), thatch, bamboo]


def main():
    os.makedirs(OUT, exist_ok=True)
    T.dressed, rng = dressed, np.random.default_rng(5)
    # the insides of the blocks of old_sandstone_02, away from joints and broken edges
    blocks = [(.02, .055, .27, .175), (.32, .055, .78, .175), (.27, .235, .97, .365), (.14, .43, .97, .57), (.02, .635, .94, .755), (.14, .845, .60, .97), (.65, .845, .98, .97)]
    S = {'rock': plain('old_sandstone_02', blocks, rng, 1.53, 1.6), 'bark': Scan('palm_tree_bark', 90), 'soil': spread(Scan('red_laterite_soil_stones', px=N // 2), rng, 2),
         'leaves': spread(Scan('leafy_grass', px=N // 2), rng, 2), 'turf': spread(Scan('grass_ground', px=N // 2), rng, 2), 'thatch': spread(Scan('thatch_roof_angled', px=N // 2), rng, 2), 'bamboo': Scan('bamboo_wall', 40)}
    n = len(KINDS)
    col, form, meta = np.zeros((N * n, N, 3), np.uint8), np.zeros((3, N * n, N), np.uint8), []
    for i, fn in enumerate(KINDS):
        c, sx, sy, hollow, size = fn(S, np.random.default_rng(1100 + i))
        s, c = slice(i * N, (i + 1) * N), np.clip(c, 0, 1)
        col[s] = c ** (1 / 2.2) * 255 + .5
        lo, hi = np.percentile(hollow, [1, 99])
        for k, a in enumerate((sx * .5 + .5, sy * .5 + .5, (hollow - lo) / (hi - lo + 1e-9))):
            form[k, s] = np.clip(a, 0, 1) * 255 + .5
        meta.append({'name': fn.__name__, 'size': size, 'mean': [round(float(v), 4) for v in c.mean((0, 1))]})
        print(fn.__name__, meta[-1], 'slope', round(float(sx.std()), 3), flush=True)
    Image.fromarray(col).save(os.path.join(OUT, 'colour.webp'), quality=80, method=5)
    for k, name in enumerate(('slope-x', 'slope-y', 'hollow')):
        Image.fromarray(form[k]).save(os.path.join(OUT, name + '.webp'), quality=(64, 64, 45)[k], method=5)
    Image.fromarray(np.concatenate(T.STONES).astype(np.uint8)).save(os.path.join(OUT, 'stones.webp'), lossless=True, method=6)
    with open(os.path.join(OUT, 'surfaces.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'_doc': 'Written by tools/places/angkor-wat/surfaces.py. Do not edit.', 'px': N, 'layers': meta}, fh, indent=1)
        fh.write('\n')


if __name__ == '__main__':
    main()
