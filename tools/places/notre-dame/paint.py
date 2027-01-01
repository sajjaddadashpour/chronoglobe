"""The pictures of Notre-Dame: the inscription of 1258, the rose on the tracing floor, a music book, painted cloth, a carved frontal.

    python3 tools/places/notre-dame/paint.py [picture to look at]      # numpy, pillow, scipy

Writes relief-colour.webp, relief-form.webp (slopes and height) and reliefs.json, large and small. Everything is drawn here. The letters are
set in Uncial Antiqua (letters.woff2, SIL Open Font License); they are like the letters of the wall and are not a copy of them.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'notre-dame')
N, GAP, K = 2048, 8, 3
LINE = ['+ ANNO · DOMINI · MCCLVII · MENSE', 'FEBRUARIO · IDUS · SECUNDO · HOC · FUIT', 'INCEPTUM · CHRISTI · GENITRICIS · HONORE', 'KALLENSI · LATHOMO · VIVENTE · JOHANNE · MAGISTRO']


def rough(shape, seed, *sizes):
    r, out = np.random.default_rng(seed), np.zeros(shape)
    for s in sizes:
        a = nd.gaussian_filter(r.normal(0, 1, shape), s, mode='wrap')
        out += a / a.std()
    return out / len(sizes)


def finish(col, z, px):
    """Colour 0 to 255, height in metres, metres per pixel: the picture, its slopes (stored over .. 1.0) and its height."""
    return np.clip(col, 0, 255), np.gradient(z, px, axis=1), np.gradient(z, px, axis=0), z


def letters(text, w=2000, h=72, long=3.65):
    f = ImageFont.truetype(os.path.join(HERE, 'letters.woff2'), 100 * K)
    b = f.getbbox(text)
    im = Image.new('L', (b[2] + 20, 150 * K), 0)
    ImageDraw.Draw(im).text((10, 75 * K), text, font=f, fill=255, anchor='lm')
    a = np.asarray(im)
    rows = np.flatnonzero(a.max(1))
    a = Image.fromarray(a[rows[0]:rows[-1] + 1]).resize((w - 40, h - 16), Image.LANCZOS)
    m = np.zeros((h, w))
    m[8:h - 8, 20:w - 20] = np.asarray(a) / 255.
    px = long / w
    up = nd.gaussian_filter(np.clip(nd.gaussian_filter(m, 1.0) * 1.5, 0, 1), .7)
    z = .011 * up + .0006 * rough(m.shape, len(text), 1.2, 6)
    shade = nd.gaussian_filter(m, 5) - nd.gaussian_filter(m, 1.2)
    c = np.array([226, 212, 182.]) * (1 + .035 * rough(m.shape, 5, 1.5, 9, 40))[..., None] * (1 - .55 * np.clip(shade, 0, 1) - .16 * (1 - m))[..., None]
    return finish(c, z, px)


def tracing(n=1024, long=5.6):
    """Half of the south rose at half size, scratched into plaster with compass and rule."""
    im = Image.new('L', (n * 2, n * 2), 0)
    d, S = ImageDraw.Draw(im), n * 2
    old = Image.new('L', im.size, 0)
    o = ImageDraw.Draw(old)
    cx, cy, R = S * .5, S * .93, S * .455

    def ring(D, x, y, r, a=180, b=360, w=3):
        D.arc((x - r, y - r, x + r, y + r), a, b, fill=255, width=w)

    def ray(D, a, r0, r1, w=3):
        D.line([(cx + math.cos(a) * r0, cy - math.sin(a) * r0), (cx + math.cos(a) * r1, cy - math.sin(a) * r1)], fill=255, width=w)
    for r in (.10, .115, .30, .56, .585, .90, .94, 1.0):
        ring(d, cx, cy, R * r, w=3)
    d.line([(0, cy), (S, cy)], fill=255, width=3)
    d.line([(cx, cy), (cx, S * .02)], fill=255, width=2)
    k = 12
    for i in range(k * 2 + 1):
        a = math.pi * i / (k * 2) * 2 / 2
        ray(d, a, R * .115, R * (.94 if i % 2 else 1.0), 2)
    for i in range(k + 1):
        a = math.pi * i / k
        for q in (-1, 1):
            b = a + q * math.pi / k * .07
            ray(d, b, R * .115, R * .50, 3)
        m = a + math.pi / k / 2
        w = math.pi / k / 2
        x, y = cx + math.cos(m) * R * .50, cy - math.sin(m) * R * .50
        ring(d, x, y, R * .50 * w * .92, 0, 360, 3)
        for s in (-.5, .5):
            u = m + s * w
            X, Y = cx + math.cos(u) * R * .79, cy - math.sin(u) * R * .79
            ring(d, X, Y, R * .79 * w * .46, 0, 360, 3)
            for t in range(3):
                e = u + t * 2.094
                ring(d, X + math.cos(e) * R * .028, Y - math.sin(e) * R * .028, R * .028, 0, 360, 2)
    d.polygon([(0, cy + 4), (S, cy + 4), (S, S), (0, S)], fill=0)
    # along the foot: the plan of a pier and a section of a moulding, one over the other
    for r in (70, 58, 40):
        ring(d, S * .12, S * .965, r * .8, 0, 360, 3)
    # an older drawing, rubbed out
    for r in (.4, .43, .7, .73):
        ring(o, S * .30, S * .75, S * r * .5, 190, 340, 4)
    for i in range(6):
        o.line([(S * (.1 + .07 * i), S * .2), (S * (.1 + .07 * i), S * .75)], fill=255, width=4)
    a, b = (np.asarray(v.resize((n, n), Image.LANCZOS)) / 255. for v in (im, old))
    a = np.clip(a * 1.7, 0, 1)
    b *= .45 * (rough((n, n), 4, 30) > -.3)
    px = long / n
    z = .0012 * rough((n, n), 9, 2, 20, 60) - .0035 * nd.gaussian_filter(a, .7) - .0012 * nd.gaussian_filter(b, 1.2)
    c = np.array([219, 209, 188.]) * (1 + .04 * rough((n, n), 8, 2, 14, 70))[..., None]
    grime = np.clip(rough((n, n), 12, 40, 90) - .2, 0, 1)[..., None]
    c = c * (1 - .20 * grime)
    c = c * (1 - .66 * a[..., None]) + np.array([64, 46, 34.]) * .66 * a[..., None]
    c = c * (1 - .25 * b[..., None])
    return finish(c, z, px)


def page(w=500, h=700):
    """An opening of a book of organum: four red staves with square notes, a painted capital. The notes are ours."""
    im = Image.new('RGB', (w * K, h * K), (232, 219, 188))
    d, r = ImageDraw.Draw(im), np.random.default_rng(3)
    f, g = (ImageFont.truetype(os.path.join(HERE, 'letters.woff2'), s * K) for s in (24, 128))
    q = lambda *v: [x * K for x in v]
    words = ['de - runt', 'om - nes', 'fi - nes', 'ter - re', 'sa - lu - ta - re', 'de - i nos - tri']
    for k in range(6):
        y0 = 40 + k * 106
        x0 = 170 if k < 2 else 44
        for s in range(5):
            d.line(q(x0, y0 + s * 11, w - 40, y0 + s * 11), fill=(186, 52, 36), width=4)
        x, at = x0 + 12, 4
        while x < w - 60:
            m = int(r.integers(1, 5))
            for _ in range(m):
                at = int(np.clip(at + r.integers(-2, 3), 0, 8))
                y = y0 + 44 - at * 5.5
                d.rectangle(q(x, y - 4, x + 7, y + 4), fill=(38, 30, 26))
                if _ == 0:
                    d.line(q(x + 7, y, x + 7, y + 17), fill=(38, 30, 26), width=3)
                x += 10
            x += int(r.integers(7, 20))
            if r.random() < .24:
                d.line(q(x, y0 + 6, x, y0 + 38), fill=(60, 44, 36), width=3)
                x += 8
        d.text((x0 * K, (y0 + 54) * K), words[k], font=f, fill=(46, 34, 28))
    d.rounded_rectangle(q(38, 34, 156, 176), 8 * K, fill=(36, 66, 140), outline=(196, 150, 52), width=12)
    for i in range(26):
        a = i * 2.4
        x, y = 97 + math.cos(a) * i * 1.9, 105 + math.sin(a) * i * 2.3
        d.ellipse(q(x - 3, y - 3, x + 3, y + 3), fill=(170, 44, 36) if i % 2 else (226, 214, 190))
    d.text((97 * K, 108 * K), 'V', font=g, fill=(206, 162, 60), anchor='mm')
    c = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(float) * (1 + .03 * rough((h, w), 2, 3, 40))[..., None]
    return finish(c, .0006 * rough((h, w), 6, 8, 60), .0009)


def hanging(w=256, h=512):
    """Blue cloth sewn with golden lilies, the cloth of the kings of France."""
    im = Image.new('RGB', (w * K, h * K), (34, 56, 122))
    d = ImageDraw.Draw(im)
    for j in range(-1, 9):
        for i in range(-1, 5):
            x, y = (i + .5 * (j % 2)) * 64 + 32, j * 64 + 32
            o = (212, 166, 60)
            d.polygon([(a * K, b * K) for a, b in [(x, y - 21), (x + 7, y - 6), (x + 3, y + 5), (x + 3, y + 17), (x, y + 20), (x - 3, y + 17), (x - 3, y + 5), (x - 7, y - 6)]], fill=o)
            for s in (-1, 1):
                d.arc([K * v for v in (x + s * 11 - 8, y - 14, x + s * 11 + 8, y + 8)], 150 if s < 0 else 180, 360 if s < 0 else 390, fill=o, width=5 * K)
                d.line([K * v for v in (x + s * 4, y + 4, x + s * 9, y + 14)], fill=o, width=4 * K)
            d.line([K * v for v in (x - 9, y + 5, x + 9, y + 5)], fill=o, width=4 * K)
    c = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(float)
    y, x = np.mgrid[0:h, 0:w]
    return finish(c * (1 + .05 * np.sin(x * 2.1) * np.sin(y * 2.1))[..., None], .0002 * np.sin(x * 2.1) + .0002 * np.sin(y * 2.1), .004)


def main():
    os.makedirs(os.path.join(OUT, 'small'), exist_ok=True)
    col, form, panels = np.full((N, N, 3), 200.), np.full((3 * N, N), 127.5), {}
    form[2 * N:] = 0
    todo = [(f'line{i + 1}', letters(t)) for i, t in enumerate(LINE)] + [('tracing', tracing()), ('page', page()), ('hanging', hanging())]
    x = y = tall = 0
    for name, (c, gx, gy, z) in todo:
        h, w = z.shape
        if x + w + 2 * GAP > N:
            x, y, tall = 0, y + tall, 0
        assert y + h + 2 * GAP <= N, name
        r, e = (slice(y, y + h + 2 * GAP), slice(x, x + w + 2 * GAP)), [(GAP, GAP), (GAP, GAP)]
        col[r] = np.pad(c, e + [(0, 0)], mode='edge')
        for i, a in enumerate((gx * 127.5 + 127.5, gy * 127.5 + 127.5, (z - z.min()) / .2 * 255)):
            form[slice(r[0].start + i * N, r[0].stop + i * N), r[1]] = np.pad(a, e, mode='edge')
        panels[name] = {'uv': [round(v / N, 6) for v in (x + GAP, y + GAP, x + GAP + w, y + GAP + h)]}
        x, tall = x + w + 2 * GAP, max(tall, h + 2 * GAP)
    col, form = Image.fromarray(np.uint8(np.clip(col, 0, 255) + .5)), Image.fromarray(np.uint8(np.clip(form, 0, 255) + .5))
    for f, k in (('', 1), ('small/', 2)):
        col.resize((N // k, N // k), Image.LANCZOS).save(os.path.join(OUT, f + 'relief-colour.webp'), quality=84, method=6)
        form.resize((N // k, 3 * N // k), Image.LANCZOS).save(os.path.join(OUT, f + 'relief-form.webp'), quality=72, method=6)
    with open(os.path.join(OUT, 'reliefs.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'_doc': 'Written by tools/places/notre-dame/paint.py. Do not edit.', 'size': [N, N], 'slope': 1.0, 'low': 0, 'span': .2, 'panels': panels}, fh, indent=1)
        fh.write('\n')
    print('used to', y + tall, 'of', N)
    if len(sys.argv) > 1:
        col.resize((1400, 1400), Image.LANCZOS).save(sys.argv[1], quality=88)


if __name__ == '__main__':
    main()
