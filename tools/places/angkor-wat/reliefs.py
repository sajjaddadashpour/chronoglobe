"""Carved panels for Angkor Wat, made from photographs of the real wall. Needs numpy, scipy and pillow.

    python3 tools/places/angkor-wat/reliefs.py <folder with the photographs> <folder that depth.py wrote> [folder for check pictures]

Writes relief-form.webp (slope across, slope up and height, one below the other), relief-colour.webp and reliefs.json.
Outlines come from traces.json, the rounding of bodies from depth.py, fine lines from the light and dark of the photograph.
The depth is an estimate and not a scan. The photograph's own colour is not used: today's stains, lichen and polish are not those of about 1150.
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'angkor-wat')
W, H, K, HIGH = 4096, 4096, 480, 2.0  # the sheet; pixels to the metre; height of the frieze (a panel may set its own k and high)
SLOPE, LOW, SPAN = 1.5, -.03, .2  # what the viewer expects
STONE = np.array([206, 198, 180])  # what the viewer takes for bare stone; any other colour counts as paint
DEEP = 2.4  # the highest forms then stand about 30 mm out: our estimate, no source gives the depth

BRIGHT = 1.06  # the brightest spot against the flat wall
# The real ground between the figures is covered with leaves cut small and deep, which hold shade. Our depth misses most of that, so the
# ground gets SHADE less light, and all shade is made stronger (HARD). Both are our choice, so that the figures read from the middle of the gallery.
SHADE, HARD = .42, 1.5


def straight(photo, t):
    """The panel cut out and levelled, at K pixels to the metre, and the photo's pixel at each point. Where the picture ends
    below the top of the frieze, the leaves are mirrored upwards."""
    im = np.asarray(Image.open(photo).convert('RGB'), np.float32) / 255
    s, (x0, x1), (b0, b1) = t['per_m'] / t.get('k', K), t['x'], t['base']
    w, h = int((x1 - x0) / s), int(t.get('high', HIGH) * t.get('k', K))
    X, Y = np.meshgrid(x0 + (np.arange(w) + .5) * s, (np.arange(h) + .5 - h) * s)
    Y = Y + b0 + (b1 - b0) * (X / im.shape[1])
    small = np.stack([nd.gaussian_filter(im[..., k], s * .42) for k in range(3)], -1)
    rgb = np.stack([nd.map_coordinates(small[..., k], [Y, X], order=1, mode='mirror') for k in range(3)], -1)
    return rgb, X, Y


def rounded(p):
    """A smooth closed curve through hand-set points; sharp corners stay nearly sharp."""
    p, out = np.array(p, float), []
    for i in range(len(p)):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % len(p)], p[(i + 2) % len(p)]
        for u in np.arange(6) / 6:
            out.append(b + .5 * u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a))))
    return [list(q) for q in out]


def polygon(p, X, Y, smooth=True):
    p = rounded(p) if smooth else p
    m = np.zeros(X.shape, bool)
    for (x0, y0), (x1, y1) in zip(p, p[1:] + p[:1]):
        if y0 != y1:
            m ^= ((y0 > Y) != (y1 > Y)) & (X < (x1 - x0) * (Y - y0) / (y1 - y0) + x0)
    return m


def line(p, wide, X, Y):
    m = np.zeros(X.shape, bool)
    for (x0, y0), (x1, y1) in zip(p, p[1:]):
        u = np.clip(((X - x0) * (x1 - x0) + (Y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1)
        m |= (X - x0 - u * (x1 - x0)) ** 2 + (Y - y0 - u * (y1 - y0)) ** 2 < (wide / 2) ** 2
    return m


def carve(photo, t, near, laid=None):
    """Height of the carving in millimetres."""
    rgb, X, Y = laid or straight(photo, t)  # walls.py lays its photographs itself
    q = t.get('k', K) / K
    g = lambda a, s: nd.gaussian_filter(a, s * q, mode='nearest')
    body = np.zeros(X.shape)

    def lift(m, up):  # a crisp edge with a rounded top, as on the wall
        m = m.astype(float)
        np.maximum(body, up * m * np.clip(.2 + .35 * g(m, 1.2) + .45 * g(m, 5), 0, 1), out=body)
    for x0, x1, y0, y1 in t['parasols']:
        c, d = x1 - x0, y1 - y0
        lift(polygon([[x0, y1], [x0 + .15 * c, y0 + .45 * d], [x0 + .32 * c, y0], [x0 + .68 * c, y0], [x0 + .85 * c, y0 + .45 * d], [x1, y1]], X, Y), 7)
    for s in t['shapes']:
        lift((X - s['circle'][0]) ** 2 + (Y - s['circle'][1]) ** 2 < s['circle'][2] ** 2 if 'circle' in s else line(s['line'], s['w'], X, Y) if 'line' in s else polygon(s['p'], X, Y), s['up'])
    # Raised parts are dark from hands and soot; the cuts between them hold pale dust. So dark is high, at every fine scale.
    grey = np.log(rgb @ np.array(t.get('mix', [.3, .6, .1]), np.float32) + .02)
    fine = np.zeros(X.shape)
    # Inside the traced figures the stone is polished dark and evenly, so faint lines there are dress and faces, not grain.
    figure = g((body > 6).astype(float), 1.5)
    faint = .35 - .27 * figure
    even = 1 + figure * np.clip(.05 / (np.sqrt(g((g(grey, .8) - g(grey, 6)) ** 2, 12)) + .012) - 1, 0, 1.6)
    for s, up in ((.8, .45), (1.6, .9), (3.5, 1.1)) + (((.4, .4),) if q > 1 else ()):
        band = (g(grey, s) - g(grey, s * 2.5)) / .05 * even
        fine -= (-1 if t.get('dark') == 'deep' else 1) * up * np.tanh(np.sign(band) * np.maximum(np.abs(band) - faint, 0))  # faint speckle is the grain of the stone, not carving
    if t.get('grain'):  # weathered stone: a cut runs in one direction, pits do not, so only what runs is kept in full
        gy, gx = np.gradient(g(grey, 1.1))
        xx, yy, xy = g(gx * gx, 4), g(gy * gy, 4), g(gx * gy, 4)
        runs = np.sqrt((xx - yy) ** 2 + 4 * xy ** 2) / (xx + yy + 1e-5)
        fine *= t['grain'] + (1 - t['grain']) * g(np.clip((runs - .35) / .35, 0, 1), 1.5)
    # Where hands reach, whole arms, faces, legs and horses are dark. Compare with the pale ground over a wide and a narrow field.
    soft = g(grey, 1.6)
    wide, close = soft - g(grey, 60), soft - g(grey, 14)
    solid = 1 / (1 + np.exp(np.clip((np.minimum(wide + .10, close + .03) + .02) / .04, -30, 30)))
    big = 1 / (1 + np.exp(np.clip((wide + .22) / .05, -30, 30)))
    solid = np.maximum(solid, big)
    solid = nd.median_filter(solid, int(7 * q) | 1)  # keeps edges, drops specks
    inside = body > 6  # traced figures already stand out: only their detail is added
    solid = np.where(inside, 0, solid)
    reach = 1 / (1 + np.exp(np.clip((t['touched_below'] - Y) / 25, -30, 30)))
    touched = 7 * reach * solid * (.35 + .35 * g(solid, 2.5) + .3 * g(solid, 7))
    # Near and far as the model reads them: large forms from the wide view, faces and hands from the close ones. Deep parts are pressed
    # together, as the carvers did.
    form = .55 * near[0] + .75 * near[1] + .8 * near[2]
    form = 8 * np.tanh(form / 2.2)
    z = nd.gaussian_filter((.38 - .1 * figure) * body + form + (.8 + .5 * figure) * fine + .35 * touched, .6)
    return DEEP * np.clip(z, *np.percentile(z, (.5, 99.995)))


# The soft light on this wall, measured by rays in the finished model with bake.py's light, the direct sun left out. SIDES: how much
# comes from the right, right-up, up, and so on round, 1 on average. AHEAD: what share of it lies within 0, 20, ... 100 % of the half
# sphere before the wall, counted from straight ahead. Most is thrown up by the sunlit floor or comes in between the pillars.
SIDES, AHEAD = [1.40, .28, .17, .30, 1.03, 1.49, 1.44, 1.90], [0, .39, .67, .85, .955, 1]


def shade(z, k):
    """How much of that light each point of the carving gets, 1 being the flat wall: by the way it faces, by what stands in front of
    it, and with the light the stone throws about. The viewer knows the light's direction only a metre apart; here it counts for every point."""
    z = z.astype(np.float32)
    h, w = z.shape
    got = np.zeros_like(z)
    gy, gx = np.gradient(z, 1 / k)
    long = np.sqrt(1 + gx ** 2 + gy ** 2)
    ring = np.diff(AHEAD)
    for i in range(16):
        a = i * np.pi / 8
        weight = (SIDES[i // 2] if i % 2 == 0 else (SIDES[i // 2] + SIDES[(i // 2 + 1) % 8]) / 2) / 16
        steep = np.zeros_like(z)  # the steepest rise seen that way
        far, last = 1.0, None
        while far / k < .09:
            dx, dy = int(round(far * np.cos(a))), int(round(-far * np.sin(a)))
            far *= 1.22
            if (dx, dy) == last:
                continue
            last = (dx, dy)
            to = (slice(max(0, -dy), min(h, h - dy)), slice(max(0, -dx), min(w, w - dx)))
            at = (slice(max(0, dy), min(h, h + dy)), slice(max(0, dx), min(w, w + dx)))
            steep[to] = np.maximum(steep[to], (z[at] - z[to]) / (np.hypot(dx, dy) / k))
        side, open_ = -gx * np.cos(a) + gy * np.sin(a), 1 / (1 + steep ** 2)  # leaning towards that side; how far down it is open
        for b in range(5):
            u = (b + .5) / 5
            got += weight * ring[b] * np.clip((open_ - b / 5) * 5, 0, 1) * np.maximum(0, 1 + side * np.sqrt(u / (1 - u))) / long
    got /= sum(SIDES) / 8
    return np.where(got < 1, got / (1 - .4 * (1 - got)), got)  # the stone throws back about 40 %


def ground(z, k, close=False):
    """Where the ground between the figures lies: 1 there, 0 on the figures, judged against the highest and lowest within a hand's reach."""
    step = 4
    s = nd.zoom(nd.gaussian_filter(z, .006 * k), 1 / step, order=1)
    n = int(.22 * k / step) | 1
    lo, hi = (nd.gaussian_filter(f(s, n), n / 3) for f in (nd.minimum_filter, nd.maximum_filter))
    u = np.clip((s - lo) / np.maximum(hi - lo, .024), 0, 1)
    # A figure has a cut edge near by. A gentle swelling without one is the depth model's guess about bare ground.
    gy, gx = np.gradient(s, step / k)
    edge = nd.gaussian_filter(nd.percentile_filter(np.hypot(gx, gy), 92, int(.12 * k / step) | 1), .03 * k / step)
    if not close:  # the two panels photographed from close by need no such help
        u = u * (.15 + .85 * np.clip((edge - .14) / .22, 0, 1))
    u = nd.zoom(u, (z.shape[0] / u.shape[0], z.shape[1] / u.shape[1]), order=1)[:z.shape[0], :z.shape[1]]
    t = np.clip((u - .2) / .4, 0, 1)
    return 1 - t * t * (3 - 2 * t)


def main(photos, depth, check=None):
    T = json.load(open(os.path.join(HERE, 'traces.json'), encoding='utf-8'))['panels']
    form, col, info = np.full((3 * H, W), 128, np.uint8), np.zeros((H, W, 4), np.uint8), {}
    col[..., :3], col[..., 3] = STONE, 255
    x = y = bottom = 0
    pad = 12
    for n, t in T.items():
        z = carve(os.path.join(photos, t['photo']), t, np.load(os.path.join(depth, n + '.npy'))) / 1000
        h, w = z.shape
        k = t.get('k', K)
        gy, gx = np.gradient(z, 1 / k)
        if x + w + 2 * pad > W:
            x, y = 0, bottom
        bottom = max(bottom if x else 0, y + h + 2 * pad)
        if y + h + 2 * pad > H:
            raise SystemExit(f'the sheet is full at {n}')
        r = (slice(y, y + h + 2 * pad), slice(x, x + w + 2 * pad))
        # how steeply the surface rises to the right and upwards, as in the other places
        for i, a in enumerate((gx / SLOPE * 127.5 + 127.5, -gy / SLOPE * 127.5 + 127.5, (z - LOW) / SPAN * 255)):
            form[slice(r[0].start + i * H, r[0].stop + i * H), r[1]] = np.pad(np.clip(a + .5, 0, 255), pad, mode='edge')
        light = shade(z, k) ** HARD * (1 - SHADE * ground(z, k, 'high' in t))
        col[r[0], r[1], 3] = np.pad(255 * np.clip((light / BRIGHT - .05) / .95, 0, 1), pad, mode='edge')  # the viewer dims by .05 + .95 x this
        info[n] = {'uv': [round(v, 6) for v in ((x + pad) / W, (y + pad) / H, (x + pad + w) / W, (y + pad + h) / H)], 'm': [round(w / k, 3), t.get('high', HIGH)]}
        print(n, info[n]['m'], f'{z.min() * 1000:.1f} to {z.max() * 1000:.1f} mm, light {light.min():.2f} to {light.max():.2f}, mean {light.mean():.2f}', flush=True)
        if check:
            L = np.array([-.62, .52, .58])
            N = np.stack([-gx, gy, np.ones_like(z)], -1)
            lit = np.clip((N / np.linalg.norm(N, axis=-1, keepdims=True)) @ L, 0, 1) * light
            Image.fromarray(np.uint8(np.clip(lit[..., None] * STONE * 1.45, 0, 255))).save(os.path.join(check, f'panel-{n}.png'))
        x += w + 2 * pad
    print('used', bottom, 'of', H)
    Image.fromarray(col).save(os.path.join(OUT, 'relief-colour.webp'), quality=72, alpha_quality=70, method=4, exact=True)
    Image.fromarray(form).save(os.path.join(OUT, 'relief-form.webp'), quality=77, method=4)
    with open(os.path.join(OUT, 'reliefs.json'), 'w', encoding='utf-8') as fh:
        json.dump({'_doc': 'Written by tools/places/angkor-wat/reliefs.py. Do not edit.', 'size': [W, H], 'slope': SLOPE, 'low': LOW, 'span': SPAN, 'panels': info}, fh, indent=1)
        fh.write('\n')


if __name__ == '__main__':
    main(*sys.argv[1:4])
