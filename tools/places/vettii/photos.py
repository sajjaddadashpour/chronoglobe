#!/usr/bin/env python3
"""Straightens photographs of the real walls into pictures for the model of the House of the Vettii.

    python3 tools/places/vettii/photos.py FOLDER          make every picture again
    python3 tools/places/vettii/photos.py FOLDER NAME...  only these

FOLDER holds the photographs named in SHOTS, at the width given there (Wikimedia Commons serves
them at these widths). They are not kept in this repository; what this script makes of them is, in
photos/, with every photographer and licence in photos/CREDITS.md. All are CC BY-SA 4.0 and so are the
pictures made from them.

A wall in a photograph is a leaning four-sided shape. CUTS gives its corners in the photograph and
its true size in metres; the picture is stretched back into a rectangle. Where the plaster is lost,
the hole is filled from the same wall: mostly from its mirror image, as these walls are laid out
alike to the left and right of the middle. No missing figure is invented. The dust of the
centuries is lightened a little; nothing is redrawn.
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'photos')
DD = 'Antigua ciudad de Pompeya, Italia, 2023-03-27, DD %d.jpg'
WLM = 'Casa dei Vettii WLM24 (%d).jpg'
CP = 'Pompeii VI.15.1 (House of the Vetti), '
SHOTS = {  # short name: (width, title on Wikimedia Commons)
    'n-east': (1920, DD % 213), 'p-east': (1920, DD % 203), 'p-north': (1920, DD % 204), 'p-south': (1920, DD % 205), 'daedalus': (1280, DD % 206),
    'q-socle': (1920, DD % 211), 'q-field': (1920, DD % 212),
    'pentheus': (1280, 'Death of Pentheus, ' + CP + 'triclinium n, east wall.jpg'), 'dirce': (1280, 'Punishment of Dirce, ' + CP + 'triclinium n, south wall.jpg'),
    'ariadne': (1280, 'Bacchus discovering Ariadne, ' + CP + 'polychrome exedra p, south wall - 01.jpg'), 'ixion': (1280, 'Punishment of Ixion, ' + CP + 'triclinium (polychrome exedra) p, east wall - 01.jpg'),
    'shore': (1280, 'Theseus abandoning Ariadne, ' + CP + 'cubiculum south of entrance vestibule, north wall.jpg'),
    'lararium': (1920, WLM % 16), 'victory': (1920, WLM % 43), 'court-a': (1920, WLM % 60), 'court-b': (1920, WLM % 62), 'gold': (1920, WLM % 93), 'wine': (1920, WLM % 95), 'priestess': (1920, WLM % 103),
}
PX = 420  # dots to a metre, unless a cut says otherwise
FOLDER = None
_open = {}


def shot(name):
    if name not in _open:
        width, title = SHOTS[name]
        im = Image.open(os.path.join(FOLDER, title)).convert('RGB')
        if im.width != width:
            raise SystemExit(f'{title}: {im.width} dots wide, expected {width}')
        _open[name] = im
    return _open[name]


def cut(name, quad, w, h, px=PX):
    """The four-sided shape (top left, top right, bottom right, bottom left) as a w x h metre rectangle."""
    W, H = round(w * px), round(h * px)
    a, b = [], []
    for (u, v), (x, y) in zip([(0, 0), (W, 0), (W, H), (0, H)], quad):
        a += [[u, v, 1, 0, 0, 0, -x * u, -x * v], [0, 0, 0, u, v, 1, -y * u, -y * v]]
        b += [x, y]
    k = np.linalg.solve(np.array(a, float), np.array(b, float))
    big = max(1, round(np.hypot(quad[1][0] - quad[0][0], quad[1][1] - quad[0][1]) / W))  # finer first where the photograph is much larger
    if big > 1:
        k2 = k.copy()
        k2[[0, 1, 3, 4, 6, 7]] /= big
        return np.asarray(shot(name).transform((W * big, H * big), Image.PERSPECTIVE, k2, Image.BICUBIC).resize((W, H), Image.LANCZOS)).astype(float)
    return np.asarray(shot(name).transform((W, H), Image.PERSPECTIVE, k, Image.BICUBIC)).astype(float)


def tone(im, gain=(1.2, 1.2, 1.2), dark=0, sat=1.1, gamma=1.):
    im = np.clip((im - dark) * 255 / (255 - dark), 0, 255) * np.array(gain)
    grey = im.mean(2, keepdims=True)
    im = np.clip(grey + (im - grey) * sat * .84, 0, 255)
    return 255 * (im / 255) ** gamma


def box(im, x0, y0, x1, y1):
    h, w = im.shape[:2]
    return round(x0 * w), round(y0 * h), round(x1 * w), round(y1 * h)


def lay(im, src, mask, soft=6):
    """src over im where the mask is set, with a soft edge."""
    m = nd.gaussian_filter(nd.binary_dilation(mask, iterations=soft // 2).astype(float), soft / 2)[..., None]
    m = np.maximum(m, mask[..., None])
    return im * (1 - m) + src * m


def shape(im, *polys):
    from PIL import ImageDraw
    h, w = im.shape[:2]
    m = Image.new('L', (w, h))
    for p in polys:
        ImageDraw.Draw(m).polygon([(x * w, y * h) for x, y in p], fill=255)
    return np.asarray(m) > 0


def match(src, im, mask, r=40):
    """Shifts src so that its broad colour meets that of im round the hole."""
    ring = nd.binary_dilation(mask, iterations=12) & ~nd.binary_dilation(mask, iterations=2)
    if not ring.any():
        return src
    d = np.where(ring[..., None], im - src, 0)
    s = max(8, int(np.sqrt(mask.sum()) / 3))
    w = nd.gaussian_filter(ring.astype(float), s)[..., None] + 1e-4
    return src + np.clip(np.dstack([nd.gaussian_filter(d[..., c], s) for c in range(3)]) / w, -45, 45)


def twin(im, *polys, axis=.5, soft=8):
    """Fills the holes from the mirror image about axis (a share of the width)."""
    m, h, w = shape(im, *polys), *im.shape[:2]
    x = np.clip(np.round(2 * axis * w - np.arange(w)).astype(int), 0, w - 1)
    src = im[:, x]
    return lay(im, match(src, im, m), m, soft)


def clone(im, dx, dy, *polys, soft=10):
    """Fills the holes from sound plaster dx, dy (shares of the picture) away."""
    m, h, w = shape(im, *polys), *im.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    src = im[np.clip(y + round(dy * h), 0, h - 1), np.clip(x + round(dx * w), 0, w - 1)]
    return lay(im, match(src, im, m), m, soft)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def join(*parts):
    return np.concatenate(parts, axis=1)


def both(right):
    """A piece laid out alike on both sides of its left edge."""
    return join(right[:, ::-1], right)


def smooth(im, *polys, seed=1, tint=(0, 0, 0)):
    """A lost part with nothing to copy: the colours round it run together, with the grain of old plaster."""
    m = shape(im, *polys)
    out = im.copy()
    k = ~nd.binary_dilation(m, iterations=14)
    for s in (120, 60, 30, 14):
        w = nd.gaussian_filter(k.astype(float), s)[..., None]
        near = np.clip(w * 2.2, 0, 1) if s < 120 else 1
        out = out * (1 - near) + near * np.dstack([nd.gaussian_filter(im[..., c] * k, s) for c in range(3)]) / (w + 1e-4)
    r = np.random.default_rng(seed)
    g = sum(nd.gaussian_filter(r.standard_normal(m.shape), s) * s * a for s, a in ((1, 14), (6, 10), (22, 16)))
    return lay(im, np.clip(out + g[..., None] + np.array(tint), 0, 255), m, 14)


def even(im, k, s=.13, where=None):
    """Takes out a share k of the slow changes of light and stain across a plain field."""
    s = s * im.shape[1]
    w = np.ones(im.shape[:2]) if where is None else where.astype(float)
    n = nd.gaussian_filter(w, s, mode='nearest') + 1e-4
    low = np.dstack([nd.gaussian_filter(im[..., c] * w, s, mode='nearest') / n for c in range(3)])
    mid = np.array([np.median(im[..., c][w > 0]) for c in range(3)])
    return im + (mid - low) * k * nd.gaussian_filter(w, 2)[..., None]


YELLOW = dict(gain=(1.27, 1.24, 1.2), dark=10, sat=1.12)
RED = dict(gain=(1.2, 1.24, 1.34), dark=10, sat=1.1)
CINNABAR = dict(gain=(1.05, 1.17, 1.18), dark=10, sat=1.0)
COURT = dict(gain=(1.55, 1.6, 1.62), dark=26, sat=1.2)
MADE = {}


def picture(w, h, px=PX):
    def deco(f):
        MADE[f.__name__.replace('_', '-')] = (w, h, px, f)
        return f
    return deco


# ---------- the yellow room (n): Pentheus, Hercules, Dirce ----------
@picture(2.10, 2.0, 340)
def n_mid_e():
    im = cut('n-east', [(1285, 374), (1883, 288), (1884, 962), (1289, 902)], 1.88, 2.0, 340)
    k = round(.22 * 340)
    return tone(join(im, im[:, :k][:, ::-1]), **YELLOW)


@picture(.8, 2.0, 340)
def n_vis_e():
    return tone(cut('n-east', [(1103, 400), (1285, 374), (1289, 902), (1108, 883)], .8, 2.0, 340), **YELLOW)


@picture(1.88, 2.18, 340)
def n_mid_n():
    return tone(cut('n-east', [(304, 22), (894, 245), (896, 937), (310, 1072)], 1.88, 2.18, 340), **YELLOW)


@picture(1.27, 2.18, 340)
def n_vis_n():
    im = cut('n-east', [(894, 245), (1107, 326), (1108, 888), (896, 937)], 1.27, 2.18, 340)
    im = clone(im, -.3, .0, [(.62, -.01), (1.01, -.01), (1.01, .2), (.86, .19), (.74, .12)])
    return tone(im, **YELLOW)


@picture(2.10, .6, 300)
def n_soc_e():
    im = cut('n-east', [(1289, 902), (1879, 961), (1879, 1143), (1291, 1045)], 1.88, .6, 300)
    im = twin(im, [(.93, .4), (1.01, .3), (1.01, 1.01), (.9, 1.01)], axis=.555)
    k = round(.22 * 300)
    return tone(join(im, im[:, :k][:, ::-1]), **YELLOW)


@picture(.8, .6, 300)
def n_socv_e():
    return tone(cut('n-east', [(1108, 883), (1289, 902), (1291, 1045), (1110, 1016)], .8, .6, 300), **YELLOW)


@picture(1.88, .6, 300)
def n_soc_n():
    return tone(cut('n-east', [(429, 1045), (896, 937), (896, 1084), (429, 1254)], 1.88, .6, 300), **YELLOW)


@picture(1.27, .6, 300)
def n_socv_n():
    im = cut('n-east', [(896, 937), (1108, 888), (1108, 1008), (896, 1084)], 1.27, .6, 300)
    return tone(twin(im, [(.7, .0), (1.01, 0), (1.01, 1.01), (.7, 1.01)], axis=.52), **YELLOW)


@picture(1.0, 1.05, 490)
def pentheus():
    return tone(cut('pentheus', [(0, 0), (1280, 0), (1280, 1339), (0, 1339)], 1.0, 1.05, 490), (1.18, 1.16, 1.12), 8, 1.1)


@picture(.97, 1.07, 490)
def dirce():
    im = cut('dirce', [(20, 0), (1270, 0), (1270, 1400), (20, 1400)], .97, 1.07, 490)
    im = smooth(im, [(-.01, -.01), (1.01, -.01), (1.01, .06), (.9, .13), (.78, .19), (.66, .21), (.6, .235), (.5, .27), (.38, .27), (.26, .22), (.12, .18), (-.01, .2)], tint=(-34, -2, 12))
    return tone(im, (1.2, 1.14, 1.06), 8, 1.12)


# ---------- the red room (p): Ixion, Daedalus, Ariadne ----------
@picture(1.84, 2.2, 290)
def p_mid_e():
    return tone(cut('p-east', [(692, 552), (1262, 552), (1262, 1240), (692, 1240)], 1.84, 2.2, 290), **RED)


@picture(.94, 2.2, 330)
def p_vis_e():
    return tone(cut('p-east', [(400, 552), (692, 552), (690, 1240), (400, 1240)], .94, 2.2, 330), **RED)


@picture(3.72, 1.27, 330)
def p_up_e():
    im = cut('p-east', [(402, 152), (1546, 152), (1545, 548), (398, 548)], 3.72, 1.27, 330)
    return tone(im, (1.1, 1.16, 1.34), 14, 1.1)


@picture(2.16, 2.2, 290)
def p_mid_n():
    im = cut('p-north', [(437, 22), (1478, 22), (1470, 1062), (432, 1062)], 2.16, 2.2, 290)
    im = twin(im, [(-.01, -.01), (.47, -.01), (.44, .09), (.40, .15), (.06, .15), (.02, .11), (-.01, .11)], axis=.5)
    im = even(im, .55, .12, shape(im, rect(.09, .1, .91, .99)) & ~shape(im, rect(.25, .22, .76, .75)))
    return tone(im, (1.12, 1.18, 1.26), 10, 1.12)


@picture(.72, 2.2, 330)
def p_vis_n():
    return tone(cut('p-north', [(1466, 22), (1742, 22), (1730, 1062), (1466, 1062)], .72, 2.2, 330), (1.1, 1.18, 1.36), 10, 1.12)


@picture(2.16, 2.2, 290)
def p_mid_s():
    im = cut('p-south', [(20, 1185), (1900, 1185), (1900, 3115), (20, 3115)], 2.16, 2.2, 290)
    im = twin(im, [(.6, .73), (.64, .68), (.78, .67), (.9, .74), (.965, 1.01), (.58, 1.01)], axis=.504)
    im = even(im, .55, .12, shape(im, rect(.08, .06, .93, .96)) & ~shape(im, rect(.25, .2, .77, .76)))
    return tone(im, (1.3, 1.24, 1.3), 10, 1.1)


@picture(1.26, 2.2, 330)
def p_float():
    im = tone(cut('p-east', [(1598, 566), (1918, 338), (1918, 1294), (1598, 1212)], 1.06, 2.0, 330), (1.32, 1.36, 1.5), 10, 1.05)
    h, w = im.shape[:2]
    H, W = round(2.2 * 330), round(1.26 * 330)
    rnd = nd.gaussian_filter(np.random.default_rng(4).standard_normal((H, W)), 2.5)[..., None] * 26
    out = np.zeros((H, W, 3)) + np.array([186, 46, 38.]) + rnd
    y, x = (H - h) // 2, (W - w) // 2
    out[y - 9:y + h + 9, x - 9:x + w + 9] = np.array([62, 66, 50.]) + rnd[y - 9:y + h + 9, x - 9:x + w + 9] * .6
    out[y:y + h, x:x + w] = im
    return out


@picture(1.1, 1.18, 490)
def ixion():
    return tone(cut('ixion', [(0, 0), (1280, 0), (1280, 1379), (0, 1379)], 1.1, 1.18, 490), (1.16, 1.14, 1.1), 8, 1.1)


@picture(1.1, 1.12, 500)
def daedalus():
    return tone(cut('daedalus', [(296, 294), (984, 294), (984, 1020), (296, 1020)], 1.1, 1.12, 500), (1.12, 1.16, 1.2), 10, 1.12)


@picture(1.06, 1.12, 490)
def ariadne():
    im = cut('ariadne', [(0, 0), (1272, 0), (1272, 1352), (0, 1352)], 1.06, 1.12, 490)
    im = clone(im, -.2, .0, [(.78, 1.01), (.8, .965), (.92, .925), (1.01, .9), (1.01, 1.01)])
    return tone(im, (1.16, 1.12, 1.06), 10, 1.12)


@picture(.45, .5, 600)
def ariadne_shore():
    return tone(cut('shore', [(0, 0), (1280, 0), (1280, 1454), (0, 1454)], .45, .5, 600), (1.16, 1.14, 1.08), 8, 1.12)


# ---------- the great room (q) of the Cupids ----------
def field_ground():
    """The cinnabar field without its figures, right half: the middle is at the left edge."""
    im = cut('q-field', [(330, 66), (1000, 66), (985, 2436), (330, 2436)], .625, 1.75, 440)
    im = clone(im, .0, .40, rect(-.01, .205, .58, .572))
    im = clone(im, .0, .2, rect(.55, .385, .64, .425))
    im = clone(im, .1, .02, rect(.64, .385, .8, .425))
    return even(clone(im, .0, .58, [(.12, -.01), (.74, -.01), (.74, .06), (.47, .17), (.32, .2), (.1, .2)]), .75)


@picture(1.25, 1.75, 440)
def q_field():
    """Below: Cupids' garlands and peacocks as on the same wall."""
    return tone(both(field_ground()), **CINNABAR)


@picture(.92, .86, 440)
def q_pair():
    """Perseus and Andromeda, cut out with the red round them: laid on q-field, middle 1.165 m up."""
    im = both(field_ground())
    k = im.shape[1] / 1340
    p = np.asarray(shot('q-field').crop((0, 548, 728, 1420)).resize((round(728 * k), round(872 * im.shape[0] / 2370)), Image.LANCZOS)).astype(float)
    x, y = round(300 * k), round((548 - 66) * im.shape[0] / 2370)
    h, w = p.shape[:2]
    m = np.zeros((h, w))
    m[10:-10, 10:-6] = 1
    r, g, b = np.moveaxis(nd.gaussian_filter(p, (2, 2, 0)), 2, 0)
    figure = (g > .30 * r) | (r < 110)
    figure = nd.binary_opening(figure, iterations=2)
    lab, n = nd.label(nd.binary_dilation(figure, iterations=5))
    size = nd.sum(figure, lab, range(1, n + 1))
    figure = nd.binary_fill_holes(lab == 1 + int(np.argmax(size)))
    m = nd.gaussian_filter(figure * m, 3)[..., None]
    im[y:y + h, x:x + w] = im[y:y + h, x:x + w] * (1 - m) + p * m
    return middle(tone(im, **CINNABAR), 1.25, 1.75, .92, .86, 1.165)


@picture(.60, 1.75, 440)
def q_cand():
    im = cut('q-field', [(1008, 66), (1700, 66), (1696, 2436), (996, 2436)], .60, 1.75, 440)
    im = twin(im, [(.62, -.01), (1.01, -.01), (1.01, .075), (.86, .06)], axis=.5)
    return tone(im, (1.35, 1.35, 1.35), 24, 1.2)


@picture(.60, .28, 560)
def q_cand_foot():
    return tone(cut('q-socle', [(1010, 1345), (1718, 1345), (1718, 1650), (1012, 1650)], .60, .28, 560), (1.4, 1.4, 1.4), 22, 1.15)


@picture(1.25, .28, 640)
def cupids_gold():
    return tone(cut('gold', [(8, 578), (1893, 578), (1884, 985), (40, 985)], 1.25, .28, 640), (1.45, 1.45, 1.45), 18, 1.12)


@picture(1.25, .28, 640)
def cupids_wine():
    im = cut('wine', [(330, 205), (1620, 200), (1620, 845), (330, 845)], .56, .28, 640)
    im = clone(im, .5, .0, [(-.01, .02), (.03, .1), (.03, .3), (-.01, .34)])
    h, w = im.shape[:2]
    W = round(1.25 * 640)
    strip = np.median(im[:, round(.03 * w):round(.9 * w)], axis=1, keepdims=True)
    ground = np.repeat(strip, W, 1)
    g = nd.gaussian_filter(np.random.default_rng(6).standard_normal((h, W)), 1.4)[..., None] * 14
    ground = np.clip(ground + g, 0, 255)
    dark = np.percentile(im[round(.1 * h):round(.3 * h)], 35, axis=(0, 1))
    ground[round(.09 * h):round(.74 * h)] = dark + g[round(.09 * h):round(.74 * h)]
    ground[round(.74 * h):round(.88 * h)] = dark * .92 + g[round(.74 * h):round(.88 * h)]
    y = round(.88 * h)  # the row of gold beads runs on
    bead = im[y:, round(.1 * w):round(.8 * w)]
    row = join(bead, bead[:, ::-1], bead, bead[:, ::-1])
    ground[y:] = row[:, :W]
    x = (W - w) // 2
    m = np.zeros((h, W))
    m[:, x + 26:x + w - 40] = 1
    m = nd.gaussian_filter1d(m, 9, axis=1)[..., None]
    full = np.zeros((h, W, 3))
    full[:, x:x + w] = im
    return tone(ground * (1 - m) + full * m, (1.65, 1.4, 1.14), 22, 1.05)


@picture(1.25, .28, 120)
def cupids_plain():
    """Black ground and gold beads only: for strips that are lost or that we have no picture of."""
    im = cut('wine', [(330, 205), (1620, 200), (1620, 845), (330, 845)], .56, .28, 120)
    h, w = im.shape[:2]
    dark = np.percentile(im[round(.1 * h):round(.3 * h)], 35, axis=(0, 1))
    row = im[:, round(.12 * w):round(.8 * w)].copy()
    row[round(.09 * h):round(.86 * h)] = dark
    return tone(join(row, row[:, ::-1], row, row[:, ::-1])[:, :150], (1.65, 1.4, 1.14), 22, 1.05)


@picture(.60, .22, 640)
def q_scene():
    return tone(cut('q-socle', [(1056, 1658), (1702, 1658), (1702, 1922), (1058, 1922)], .60, .22, 640), (1.45, 1.45, 1.45), 20, 1.15)


@picture(.60, .22, 640)
def q_scene_flowers():
    im = cut('priestess', [(512, 22), (1412, 22), (1402, 392), (524, 392)], .60, .22, 640)
    lost = shape(im, [(.10, -.01), (1.01, -.01), (1.01, .47), (.86, .47), (.77, .42), (.70, .41), (.66, .33), (.60, .31), (.54, .27), (.50, .21), (.4, .19), (.3, .2), (.2, .1)])
    g = nd.gaussian_filter(np.random.default_rng(8).standard_normal(im.shape[:2]), 1.5)[..., None] * 12
    return tone(lay(im, np.array([38, 36, 38.]) + g, lost, 5), (1.4, 1.4, 1.4), 20, 1.15)


@picture(1.25, .22, 480)
def q_strip():
    return tone(both(cut('q-socle', [(329, 1662), (1050, 1662), (1050, 1922), (329, 1922)], .625, .22, 480)), **CINNABAR)


@picture(1.25, .64, 320)
def q_soc():
    return tone(both(even(cut('q-socle', [(366, 1990), (1038, 1990), (1038, 2640), (366, 2640)], .625, .64, 320), .4)), (1.25, 1.28, 1.34), 30, 1.15)


@picture(.60, .64, 440)
def q_soc_muse():
    return tone(cut('q-socle', [(1038, 1990), (1716, 1990), (1716, 2640), (1038, 2640)], .60, .64, 440), (1.35, 1.38, 1.44), 30, 1.15)


@picture(.60, .64, 440)
def q_soc_priestess():
    im = cut('priestess', [(505, 496), (1400, 496), (1322, 1250), (550, 1250)], .60, .64, 440)
    return tone(im, (1.4, 1.4, 1.4), 24, 1.15)


# ---------- the colonnade of the garden court ----------
def court():
    im = cut('court-a', [(272, 24), (1470, 24), (1500, 1275), (222, 1275)], 1.9, 2.35, 340)
    im = twin(im, [(-.01, -.01), (.73, -.01), (.73, .055), (.66, .13), (.55, .2), (.40, .27), (.28, .36), (.1, .4), (-.01, .4)], axis=.502, soft=10)
    im = clone(im, .0, .5, [(.24, .1), (.77, .1), (.77, .36), (.24, .36)])
    h, w = im.shape[:2]
    a, b = round(.075 * h), round(.036 * h)  # the red band above, from the one below
    im[:a] = np.asarray(Image.fromarray(np.clip(im[h - b:][::-1], 0, 255).astype(np.uint8)).resize((w, a), Image.BICUBIC))
    black = shape(im, rect(.135, .11, .872, .942))
    im = even(im, .85, .05, black)
    grey = im.mean(2, keepdims=True)
    soft = nd.gaussian_filter(black.astype(float), 3)[..., None]
    quiet = np.clip((grey + (im - grey) * .5 - 34) * .92, 0, 255)  # the black shows again under its bloom of lime
    im = im * (1 - soft) + quiet * soft
    return even(im, .7, .1, ~shape(im, rect(.12, .08, .89, .96)))


def plain_court():
    return clone(court(), .0, .2, rect(.36, .37, .65, .57))


def middle(im, w, h, a, b, up):
    """The part a x b metres of a w x h picture round a point in the middle, up metres from its foot."""
    H, W = im.shape[:2]
    x, y = round((w - a) / 2 / w * W), round((h - up - b / 2) / h * H)
    return im[y:y + round(b / h * H), x:x + round(a / w * W)]


def with_figure(name, quad, w, h, cx, cy, ground=70):
    im = tone(plain_court(), **COURT)
    f = tone(cut(name, quad, w, h, 340), **COURT)
    y, x = round(cy * im.shape[0] - f.shape[0] / 2), round(cx * im.shape[1] - f.shape[1] / 2)
    m = np.zeros(f.shape[:2])
    m[14:-14, 14:-14] = 1
    m = nd.gaussian_filter(m, 7)[..., None]
    part = im[y:y + f.shape[0], x:x + f.shape[1]]
    f = f + (np.median(part, (0, 1)) - np.median(f[~(f.mean(2) > np.percentile(f.mean(2), 60))], 0)) * .8
    im[y:y + f.shape[0], x:x + f.shape[1]] = part * (1 - m) + np.clip(f, 0, 255) * m
    return im


@picture(1.9, 2.35, 340)
def court_panel():
    return tone(plain_court(), **COURT)


@picture(.56, .44, 420)
def court_offering():
    """The small framed picture; this and the two figures are laid on court-panel, their middle 1.316 m up."""
    return middle(np.asarray(Image.fromarray(np.clip(tone(court(), **COURT), 0, 255).astype(np.uint8)).resize((798, 987), Image.LANCZOS)).astype(float), 1.9, 2.35, .56, .44, 1.2)


@picture(.44, .64, 340)
def court_figure():
    return middle(with_figure('court-b', [(850, 460), (1080, 460), (1080, 800), (850, 800)], .42, .62, .5, .44), 1.9, 2.35, .44, .64, 1.316)


@picture(.64, .70, 340)
def court_victory():
    return middle(with_figure('victory', [(660, 350), (1240, 350), (1240, 980), (660, 980)], .62, .67, .5, .44), 1.9, 2.35, .64, .70, 1.316)


@picture(.62, 2.35, 340)
def court_vista():
    im = cut('court-a', [(1484, 24), (1868, 24), (1905, 1275), (1504, 1275)], .62, 2.35, 340)
    im = clone(im, .3, -.03, [(-.01, .9), (.2, .92), (.24, 1.01), (-.01, 1.01)])
    return tone(im, (1.3, 1.34, 1.36), 24, 1.3)


# ---------- the shrine of the house gods ----------
@picture(1.3, 1.48, 420)
def lararium():
    im = tone(cut('lararium', [(302, 192), (1515, 192), (1532, 1180), (293, 1180)], 1.3, 1.1, 420), (2.0, 1.72, 1.36), 14, 1.2)
    white = np.percentile(im[14:40], 60, axis=1, keepdims=True).mean(0, keepdims=True)  # the ground above the garlands lies in the dark in the photograph: plain here
    top = np.zeros((round(.38 * 420) + 40, im.shape[1], 3)) + white
    top += nd.gaussian_filter(np.random.default_rng(3).standard_normal(top.shape[:2]), 2)[..., None] * 16
    k = np.linspace(0, 1, 40)[:, None, None]
    return np.concatenate([top[:-40], top[-40:] * (1 - k) + im[6:46] * k, im[46:]])


def main():
    global FOLDER
    FOLDER, names = sys.argv[1], sys.argv[2:] or list(MADE)
    os.makedirs(OUT, exist_ok=True)
    for n in names:
        w, h, px, f = MADE[n]
        im = np.clip(f(), 0, 255).astype(np.uint8)
        Image.fromarray(im).save(os.path.join(OUT, n + '.webp'), quality=88, method=5)
        print(n, im.shape[1::-1], flush=True)


if __name__ == '__main__':
    main()
