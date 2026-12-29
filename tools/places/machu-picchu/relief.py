"""Shape the mountains round Machu Picchu: relief.json (heights for the model) and relief.webp (light and slope for the viewer).

    python3 tools/places/machu-picchu/relief.py dem.tif water.json      # needs numpy, scipy, rasterio, opencv, pillow

dem.tif is the tile terrain.py uses (Copernicus DEM GLO-30); water.json holds the water of the Overture release 2026-12-16 ((c)
OpenStreetMap contributors, ODbL). The results are committed, so the model needs no network.

Measured: every form wider than about 60 m. Mapped: the heights of four summits, which the 30 m grid cuts off (PEAKS), and the river.
Ours: how steeply those summits rise, and every gully and crag narrower than 60 m. Rain cuts the gullies here by the usual rule
(more water and more slope cut deeper), so they run where water would run, but no single one of them is recorded.

relief.webp holds, one below the other: slope east and north of the land within 2 km; the same within 15 km; then sun, open sky for both,
and the river for both. The sun is the one of site.json: whoever changes it must run this again.
"""
import json
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates, zoom

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from terrain import BOX, HERE, KX, KY, LAT, LNG, ZERO, surface  # noqa: E402

# summit, height above the sea on the map, how far its rise reaches east and north, how blunt it is (ours)
PEAKS = [('Huayna Picchu', -53, 778, 2693, 150, 165, 2.3), ('Huchuy Picchu', -131, 302, 2479, 62, 58, 2), ('Putucusi', 1165, 712, 2620, 250, 260, 1.8), ('Machu Picchu mountain', 393, -1220, 3061, 230, 210, 1.9)]
RINGS = [(960, 12), (1872, 24), (6048, 72), (15120, 216)]  # half width and step; each edge lies on the next ring's lines
NEAR, WIDE, N = 2048, 15360, 1024


def ease(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def outside(x, y):
    """How far a spot lies outside the box that terrain.py shapes."""
    return np.maximum.reduce([BOX[0] - x, x - BOX[1], BOX[2] - y, y - BOX[3], np.zeros(np.shape(x))])


def lattice(shape, cell, seed):
    r = np.random.default_rng(seed)
    n = (int(shape[0] / cell) + 4, int(shape[1] / cell) + 4)
    j, i = np.mgrid[:shape[0], :shape[1]] / cell + 1
    return map_coordinates(r.uniform(-1, 1, n), [j, i], order=3)


def gullies(z, step, rounds=46):
    """Let rain run over the land: returns how much it takes away, spread so that the wide forms stay as measured."""
    h, (ny, nx) = z.copy(), z.shape
    near = [(-1, -1, 1.4142), (-1, 0, 1), (-1, 1, 1.4142), (0, -1, 1), (0, 1, 1), (1, -1, 1.4142), (1, 0, 1), (1, 1, 1.4142)]
    idx = np.arange(ny * nx).reshape(ny, nx)
    dice = np.random.default_rng(7)
    for k in range(rounds):
        p = np.pad(h, 1, constant_values=1e9)
        drop = np.stack([(h - p[1 + a:ny + 1 + a, 1 + b:nx + 1 + b]) / (d * step) for a, b, d in near])
        s = np.maximum(drop.max(0), 0)
        best = (drop * dice.uniform(.35, 1, drop.shape)).argmax(0)  # water wavers: always the steepest of eight ways would give a fan of straight lines
        off = np.array([a * nx + b for a, b, _ in near])
        to = np.where(np.take_along_axis(drop, best[None], 0)[0] > 0, idx + off[best], -1).ravel().tolist()
        water = [1.] * (nx * ny)
        for c in np.argsort(-h, axis=None).tolist():  # from the highest spot to the lowest
            t = to[c]
            if t >= 0:
                water[t] += water[c]
        q = np.array(water).reshape(ny, nx)
        cut = .12 * np.minimum(q, 700) ** .42 * np.minimum(s, 1.6)
        h -= np.minimum(cut, .45 * s * step)
        h += .16 * (gaussian_filter(h, .8) - h)  # earth creeps
    d = h - z
    return d - gaussian_filter(d, 58 / step)


def land(dem):
    at = surface(dem)

    def coarse(x, y):
        z = at(x, y)
        out = ease(0, 45, outside(x, y))
        for _, px, py, top, rx, ry, dome in PEAKS:
            up = top - ZERO - float(at([px], [py])[0]) - 8
            r = np.sqrt(((x - px) / rx) ** 2 + ((y - py) / ry) ** 2)
            a = np.arctan2(y - py, x - px)
            r = r * (1 + ease(.1, .6, r) * (.13 * np.sin(3 * a + px) + .09 * np.sin(5 * a + py) + .05 * np.sin(11 * a + 2 * px)))  # buttresses, not a cone
            z = z + out * (up * np.exp(-r ** dome) + 8 * np.exp(-(r * 5) ** 2))
            lid = top - ZERO
            here = np.exp(-(r / 1.6) ** 4)
            over = np.maximum(z - (lid - 6), 0)  # nothing beside a summit stands higher than it
            z = z - here * out * np.where(r > .12, over * .75, 0)
        return z
    step = 8
    g = np.arange(-2240, 2241, step, float)
    X, Y = np.meshgrid(g, g)
    z = coarse(X, Y)
    rough = z + 9 * lattice(z.shape, 9, 1) + 5 * lattice(z.shape, 4, 2)
    d = gullies(rough, step) + (rough - z)
    d -= gaussian_filter(d, 9)
    gy, gx = np.gradient(gaussian_filter(z, 2), step)
    steep = np.hypot(gx, gy)
    # bare granite breaks unevenly
    ledge = ease(.8, 1.3, steep) * (11 * lattice(z.shape, 9, 3) + 7 * lattice(z.shape, 4.5, 5) + 3 * lattice(z.shape, 2.5, 4))
    d = (gaussian_filter(np.clip(d, -20, 16), .7) * ease(.12, .6, steep) + ledge) * ease(4, 70, outside(X, Y)) * ease(2230, 2000, np.maximum(abs(X), abs(Y)))
    print('gullies', np.percentile(d, [1, 10, 50, 90, 99]).round(1))

    def fine(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        return coarse(x, y) + map_coordinates(d, [(y + 2240) / step, (x + 2240) / step], order=3, mode='constant')
    return fine


def light(f, r, sun):
    """Slope, sunlight past the mountains, and how much sky each spot sees, on N by N spots within r metres. First row in the north."""
    p = 2 * r / N
    g = -r + (np.arange(N) + .5) * p
    X, Y = np.meshgrid(g, -g)
    z = f(X, Y)
    gy, gx = np.gradient(z, p)
    k = np.sqrt(gx ** 2 + gy ** 2 + 1)
    nx, ny = -gx / k, gy / k
    # one large table to look along
    R = min(r * 2, 16000)
    q = 2 * R / 2048
    G = -R + (np.arange(2048) + .5) * q
    T = cv2.GaussianBlur(f(*np.meshgrid(G, -G)), (0, 0), .6).astype(np.float32)
    look = lambda x, y: cv2.remap(T, ((x + R) / q - .5).astype(np.float32), ((R - y) / q - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    flat = math.hypot(sun[0], sun[1])
    e, (sx, sy) = sun[2] / flat, (sun[0] / flat, sun[1] / flat)
    clear = np.full(z.shape, 9.)
    t = p * 2.5
    while t < 6500:
        clear = np.minimum(clear, (z + 1.5 + t * e - look(X + sx * t, Y + sy * t)) / t)
        t *= 1.09
    s = cv2.GaussianBlur(ease(-.012, .035, clear), (0, 0), .8)
    sky = np.zeros(z.shape)
    for a in np.arange(16) * np.pi / 8 + .1:
        up, t = np.zeros(z.shape), p * 2
        while t < 3200:
            up = np.maximum(up, (look(X + math.cos(a) * t, Y + math.sin(a) * t) - z) / t)
            t *= 1.35
        sky += 1 / (1 + up ** 2) / 16
    sky *= .5 + .5 / k
    return z, nx, ny, s, np.clip(sky, 0, 1)


def river(water, r):
    im, big = np.zeros((N * 2, N * 2), np.uint8), N * 2 / (2 * r)
    for o in json.load(open(water, encoding='utf-8')):
        if o.get('class') != 'river':
            continue
        c = o['geometry']['coordinates']
        px = lambda l: np.round([(((a[0] - LNG) * KX + r) * big * 16, (r - (a[1] - LAT) * KY) * big * 16) for a in l]).astype(np.int32)
        if o['geometry']['type'] == 'Polygon':
            cv2.fillPoly(im, [px(l) for l in c], 255, cv2.LINE_AA, 4)
        elif o['geometry']['type'] == 'LineString':
            cv2.polylines(im, [px(c)], False, 255, max(1, round(26 * big)), cv2.LINE_AA, 4)
    return im


def main():
    f = land(sys.argv[1])
    sun = json.load(open(os.path.join(HERE, 'site.json'), encoding='utf-8'))['light']['sun']
    rings = []
    for r, st in RINGS:
        g = np.arange(-r, r + 1, st, float)
        rings.append({'r': r, 'step': st, 'h': np.round(f(*np.meshgrid(g, g)), 1).ravel().tolist()})
    json.dump({'_doc': __doc__.split('\n')[0], 'rings': rings}, open(os.path.join(HERE, 'relief.json'), 'w', encoding='utf-8'), separators=(',', ':'))
    pic, half = np.zeros((N * 3, N * 2), np.uint8), N // 2
    to8 = lambda a: np.clip(np.round(a * 255), 0, 255).astype(np.uint8)
    for k, r in enumerate((NEAR, WIDE)):
        z, nx, ny, s, sky = light(f, r, sun)
        pic[k * N:(k + 1) * N] = np.hstack([to8(nx * .5 + .5), to8(ny * .5 + .5)])
        for m, a in enumerate((to8(s), to8(sky))):
            i = (k * 2 + m) * half
            pic[2 * N:2 * N + half, i:i + half] = cv2.resize(a, (half, half), interpolation=cv2.INTER_AREA)
        w = river(sys.argv[2], r)
        pic[2 * N + half:, k * half:(k + 1) * half] = cv2.resize(w, (half, half), interpolation=cv2.INTER_AREA)
        print(r, 'sunlit', round(float(s.mean()), 2), 'sky', round(float(sky.mean()), 2))
    out = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'machu-picchu', 'relief.webp')
    Image.fromarray(pic).convert('RGB').save(out, quality=int(sys.argv[3]) if len(sys.argv) > 3 else 62, method=6)
    print(os.path.getsize(out), os.path.getsize(os.path.join(HERE, 'relief.json')), [(n, round(float(f(np.array([x * 1.]), np.array([y * 1.]))[0]) + ZERO)) for n, x, y, *_ in PEAKS])


if __name__ == '__main__':
    main()
