"""Shape the mountains round Machu Picchu: hills.glb (the land itself), relief.webp (light, slope and cover for the viewer), relief.json (heights near the town, for trees).

    python3 tools/places/machu-picchu/relief.py water.json tile.tif ...      # needs numpy, scipy, rasterio, opencv, pillow, node

The tiles are S14 W073 (the one terrain.py uses) and S13 W073 of Copernicus DEM GLO-30 ((c) DLR e.V. 2010-2014 and (c) Airbus Defence and Space GmbH
2014-2018, provided under COPERNICUS by the European Union and ESA; all rights reserved). water.json holds the water of the Overture release
2026-12-16 ((c) OpenStreetMap contributors, ODbL). The results are committed, so the model needs no network. All times of the place share them.

Measured: every form wider than about 60 m, out to 30 km, with the snow mountains. Mapped: the heights of four summits, which the 30 m grid cuts off
(PEAKS), and the river. Ours, after photographs: how those summits rise (the grid misses up to 200 m of them), and every rib, ledge and gully narrower
than 60 m. Rain cuts the gullies here by the usual rule (more water and more slope cut deeper), so they run where water would run, but no single one
of them is recorded.

relief.webp holds three squares, one below the other: the land within 1.5 km, within 6 km, within 30 km. Each square is four wide: slope east, slope
north, sun and open sky (half size, one above the other), river and bare rock (the same). Land that no visitor can see is left smooth. The sun is the one of
site.json: whoever changes it must run this again.
"""
import json
import math
import os
import subprocess
import sys
import tempfile

import cv2
import numpy as np
import rasterio
from PIL import Image
from rasterio.merge import merge
from scipy.ndimage import gaussian_filter, map_coordinates

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from terrain import BOX, HERE, KX, KY, LAT, LNG, ZERO, surface  # noqa: E402

# summit, height above the sea on the map, and how steeply it falls (metres down for each metre out) to the east, north, west and south: ours, after photographs
PEAKS = [('Huayna Picchu', -53, 778, 2693, (1.3, 1.5, 2.6, 2.0), 9), ('Huchuy Picchu', -131, 302, 2479, (1.35, 1.7, 2.3, 1.25), 5),
         ('Putucusi', 1165, 712, 2620, (1.7, 1.5, 1.9, 1.7), 26), ('Machu Picchu mountain', 393, -1220, 3061, (1.3, 1.25, 1.5, 1.15), 16)]
LEVELS = [(1536, 3), (6144, 12), (30720, 60)]  # half width and step
BALL = 2 * 6371000 / (1 - .13)  # the earth curves away, and the air bends the view a little back


def ease(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def outside(x, y):
    """How far a spot lies outside the box that terrain.py shapes."""
    return np.maximum.reduce([BOX[0] - x, x - BOX[1], BOX[2] - y, y - BOX[3], np.zeros(np.shape(x))])


def lattice(shape, cell, seed):
    r = np.random.default_rng(seed)
    n = (int(shape[0] / cell) + 4, int(shape[1] / cell) + 4)
    j, i = np.mgrid[:shape[0], :shape[1]].astype(np.float32) / cell + 1
    return cv2.remap(cv2.resize(r.uniform(-1, 1, n).astype(np.float32), (n[1], n[0])), i.astype(np.float32), j.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(float)


def ridged(shape, cell, seed):
    """Sharp crests with round hollows between them, about -1 to 1."""
    return 1 - 2.6 * np.abs(lattice(shape, cell, seed))


def gullies(z, step, rounds, k0=.12):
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
        cut = k0 * np.minimum(q, 700) ** .42 * np.minimum(s, 1.6)
        h -= np.minimum(cut, .45 * s * step)
        h += .16 * (gaussian_filter(h, .8) - h)  # earth creeps
    d = h - z
    return d - gaussian_filter(d, 58 / step if step < 20 else 4)


def grid(r, step):
    g = np.arange(-r, r + step / 2, step, float)
    return np.meshgrid(g, g)


def look(T, r, step):
    """A table of heights as a function of the place."""
    T = T.astype(np.float32)
    return lambda x, y: cv2.remap(T, ((np.asarray(x) + r) / step).astype(np.float32), ((np.asarray(y) + r) / step).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(float)


def horns(at, x, y):
    """The land as measured, with the four summits put back."""
    z = at(x, y)
    out = ease(0, 40, outside(x, y))
    for name, px, py, top, (e, n, w, s), blunt in PEAKS:
        dx, dy = x - px, y - py
        r = np.hypot(dx, dy)
        c, q = dx / np.maximum(r, 1e-6), dy / np.maximum(r, 1e-6)
        k = np.where(c > 0, e, w) * c ** 2 + np.where(q > 0, n, s) * q ** 2
        a = np.arctan2(dy, dx)
        k = k * (1 + ease(4, 40, r) * (.14 * np.sin(3 * a + px) + .10 * np.sin(5 * a + py) + .06 * np.sin(9 * a + 2 * px)))
        up = top - ZERO - k * (np.sqrt(r * r + blunt * blunt) - blunt) * (1 - .22 * ease(60, 330, r))
        here = ease(520, 380, r)
        soft = 14.
        d = np.clip(up - z, -80, 80) / soft
        z = z + out * here * np.where(up - z > 80, up - z, np.where(up - z < -80, 0, soft * np.logaddexp(0, d)))
        lid = top - ZERO - .5 * r  # nothing beside a summit stands higher than it
        z = z - out * np.maximum(z - lid, 0) * ease(160, 120, r)
    return z


def crags(z0, x, y, step, r, big, seed, tall, bed):
    """Steep land breaks into ribs, chimneys and ledges. big: width of the widest ribs."""
    f = look(z0, r, step)
    gy, gx = np.gradient(gaussian_filter(z0, big / 5 / step), step)
    steep = ease(.55, 1.35, np.hypot(gx, gy)) * ease(6, 70, outside(x, y))
    for _, px, py, *_ in PEAKS:
        steep = steep * (.35 + .65 * ease(4, 45, np.hypot(x - px, y - py)))  # a summit stays where it is mapped
    sh = z0.shape
    wx, wy = np.zeros(sh), np.zeros(sh)
    for k, (cell, amp) in enumerate(((big, .21 * big), (big * .43, .10 * big), (big * .19, .045 * big))):
        if cell / step < 1.6:
            break
        wx += amp * ridged(sh, cell / step, seed + 2 * k)
        wy += amp * ridged(sh, cell / step, seed + 1 + 2 * k)
    z = f(x + wx * steep, y + wy * steep)
    # ledges: every so often the wall steps back
    t = (z + tall * .9 * lattice(sh, big * 1.3 / step, seed + 9) + tall * .45 * lattice(sh, big * .4 / step, seed + 10)) / tall
    u = t - np.floor(t)
    bed = bed * ease(-.6, .5, lattice(sh, big * 1.9 / step, seed + 13))  # some walls fall in one sweep
    z = z + bed * steep * tall * (ease(.30, 1., u) - u)
    if step < 5:
        z += steep * (2.6 * lattice(sh, 12 / step, seed + 11) + 1.5 * ridged(sh, 7 / step, seed + 12))
    return z


def land(tiles):
    """Heights on the three grids, each made on top of the wider one."""
    with tempfile.TemporaryDirectory() as tmp:
        src = [rasterio.open(p) for p in tiles]
        a, T = merge(src)
        path = os.path.join(tmp, 'all.tif')
        with rasterio.open(path, 'w', driver='GTiff', width=a.shape[2], height=a.shape[1], count=1, dtype=a.dtype, transform=T, crs=src[0].crs) as o:
            o.write(a)
        at = surface(path)
    out = {}
    # far: the measured grid itself; frost breaks the high crests
    r, st = LEVELS[2]
    x, y = grid(r, st)
    z = at(x, y)
    relief = z - gaussian_filter(z, 6)
    z = z + .30 * np.clip(relief, -60, 160) + ease(900, 2200, z) * (26 * ridged(z.shape, 5, 41) + 14 * ridged(z.shape, 2.2, 42)) * ease(-10, 60, relief)
    out[2] = z - (x * x + y * y) / BALL
    # middle
    r, st = LEVELS[1]
    x, y = grid(r, st)
    z = horns(at, x, y)
    X, Y = grid(r, 24)
    d = gullies(horns(at, X, Y) + 12 * lattice(X.shape, 7, 31) + 7 * lattice(X.shape, 3, 32), 24, 30, .5)
    z = z + look(np.clip(d, -40, 26), r, 24)(x, y) * ease(20, 160, outside(x, y))
    z = crags(z, x, y, st, r, 150, 51, 90, .55)
    k = ease(6100, 5300, np.maximum(abs(x), abs(y)))
    out[1] = (z - (x * x + y * y) / BALL) * k + (1 - k) * look(out[2], *LEVELS[2])(x, y)
    # near
    r, st = LEVELS[0]
    x, y = grid(r, st)
    X, Y = grid(1728, 8)
    c = horns(at, X, Y)
    d = gullies(c + 9 * lattice(X.shape, 9, 1) + 5 * lattice(X.shape, 4, 2), 8, 40)
    z = horns(at, x, y) + look(np.clip(d, -20, 14), 1728, 8)(x, y) * ease(8, 80, outside(x, y))
    z = crags(z, x, y, st, r, 74, 11, 44, .62)
    for _, px, py, top, *_ in PEAKS:  # exactly as high as mapped
        z = z + (top - ZERO - z[(np.hypot(x - px, y - py) < 30)].max()) * np.exp(-((x - px) ** 2 + (y - py) ** 2) / 28 ** 2)
    k = ease(1520, 1250, np.maximum(abs(x), abs(y)))
    out[0] = z * k + (1 - k) * look(out[1], *LEVELS[1])(x, y)
    return out, at


def heights(Z):
    """One function for all the land: the finest grid that knows the spot."""
    f = [look(Z[k], *LEVELS[k]) for k in range(3)]

    def h(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        m = np.maximum(abs(x), abs(y))
        return np.where(m < 1500, f[0](x, y), np.where(m < 6000, f[1](x, y), f[2](x, y)))
    return h


def seen(h, r, eyes):
    """Which part of a square a visitor can see, from the ground or from the opening flight."""
    n = 512
    p = 2 * r / n
    g = -r + (np.arange(n) + .5) * p
    X, Y = np.meshgrid(g, -g)
    z = h(X, Y) + .004 * r
    ok = np.zeros(z.shape, bool)
    for ex, ey, ez in eyes:
        free = np.ones(z.shape, bool)
        d = np.hypot(X - ex, Y - ey)
        for t in 1 - np.geomspace(.004, .97, 34):
            free &= (h(ex + (X - ex) * t, ey + (Y - ey) * t) < ez + (z - ez) * t) | (d * t < 60)
        ok |= free
    return cv2.dilate(ok.astype(np.uint8), np.ones((9, 9))) > 0


def spots(h):
    """Where eyes may be: spread over the town, and along the opening flight."""
    e = [(x, y, float(h(np.array([[x]]), np.array([[y]]))[0, 0]) + 5) for x in np.linspace(-60., 210, 4) for y in np.linspace(-185., 235, 5)]
    a, b = np.array([86., -112, 425]), np.array([131.4, -179.2, 60])
    return e + [tuple(a + (b - a) * t) for t in (0, .3, .55, .8)]


def light(h, r, n, sun):
    """Sunlight past the mountains, and how much sky each spot sees, on n by n spots within r metres. First row in the north."""
    p = 2 * r / n
    g = -r + (np.arange(n) + .5) * p
    X, Y = np.meshgrid(g, -g)
    z = h(X, Y)
    gy, gx = np.gradient(z, p)
    flat = math.hypot(sun[0], sun[1])
    e, (sx, sy) = sun[2] / flat, (sun[0] / flat, sun[1] / flat)
    clear = np.full(z.shape, 9.)
    t = p * 1.6
    while t < 6500:
        clear = np.minimum(clear, (z + .3 * p + t * e - h(X + sx * t, Y + sy * t)) / t)
        t *= 1.12
    s = cv2.GaussianBlur(ease(-.012, .035, clear), (0, 0), .6)
    sky = np.zeros(z.shape)
    for a in np.arange(12) * np.pi / 6 + .1:
        up, t = np.zeros(z.shape), p * 1.5
        while t < 3200:
            up = np.maximum(up, (h(X + math.cos(a) * t, Y + math.sin(a) * t) - z) / t)
            t *= 1.5
        sky += 1 / (1 + up ** 2) / 12
    sky *= .5 + .5 / np.sqrt(gx ** 2 + gy ** 2 + 1)
    hollow = (cv2.GaussianBlur(z, (0, 0), 26 / 4) - z) / (9 * p / 4)  # above .5: a hollow, below: a rib
    return s, np.clip(sky, 0, 1), np.clip(.5 + .5 * hollow, 0, 1)


def slopes(h, r, n):
    p = 2 * r / n
    g = -r + (np.arange(n) + .5) * p
    gy, gx = np.gradient(h(*np.meshgrid(g, -g)), p)
    k = np.sqrt(gx ** 2 + gy ** 2 + 1)
    return -gx / k, gy / k


def river(water, r, n):
    big = n * 4 / (2 * r)
    im = np.zeros((n * 4, n * 4), np.uint8)
    for o in json.load(open(water, encoding='utf-8')):
        if o.get('class') != 'river':
            continue
        c = o['geometry']['coordinates']
        px = lambda l: np.round([(((a[0] - LNG) * KX + r) * big * 16, (r - (a[1] - LAT) * KY) * big * 16) for a in l]).astype(np.int32)
        if o['geometry']['type'] == 'Polygon':
            cv2.fillPoly(im, [px(l) for l in c], 255, cv2.LINE_AA, 4)
        elif o['geometry']['type'] == 'LineString':
            cv2.polylines(im, [px(c)], False, 255, max(1, round(26 * big)), cv2.LINE_AA, 4)
    return cv2.resize(im, (n, n), interpolation=cv2.INTER_AREA)


def calm(a, ok):
    """What nobody sees is left smooth, so that it costs nothing."""
    k = cv2.resize(ok.astype(np.float32), a.shape[::-1], interpolation=cv2.INTER_LINEAR)
    a = a.astype(np.float32)
    w = cv2.GaussianBlur(k, (0, 0), 24) + 1e-3
    return np.where(k > .02, a, (cv2.GaussianBlur(a * k, (0, 0), 24) + 1e-3 * float((a * k).sum() / max(k.sum(), 1))) / w)


def square(k):
    r, h, m = LEVELS[k][0], JOB['h'], N // 2
    ok = seen(h, r, JOB['eyes'])
    s, sky, hollow = light(h, r, m, JOB['sun'])
    nx, ny = slopes(h, r, N)
    w = river(JOB['water'], r, m) / 255.
    to8 = lambda a: np.clip(np.round(calm(a, ok) * 255), 0, 255).astype(np.uint8)
    print(r, 'seen', round(float(ok.mean()), 2), 'sunlit', round(float(s.mean()), 2), 'sky', round(float(sky.mean()), 2), flush=True)
    return ok, np.hstack([to8(nx * .5 + .5), to8(ny * .5 + .5), np.vstack([to8(s), to8(sky)]), np.vstack([to8(w), to8(hollow)])])


N, JOB = 1536, {}


def main():
    from multiprocessing import get_context
    Z, _ = land(sys.argv[2:])
    h = heights(Z)
    JOB.update(h=h, eyes=spots(h), water=sys.argv[1], sun=json.load(open(os.path.join(HERE, 'site.json'), encoding='utf-8'))['light']['sun'])
    cv2.setNumThreads(1)
    with get_context('fork').Pool(3) as pool:
        parts = pool.map(square, range(3))
    out = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'machu-picchu')
    pic = Image.fromarray(np.vstack([p for _, p in parts])).convert('RGB')
    os.makedirs(os.path.join(out, 'small'), exist_ok=True)
    pic.save(os.path.join(out, 'relief.webp'), quality=46, method=6)
    pic.resize((pic.width // 2, pic.height // 2), Image.BOX).save(os.path.join(out, 'small', 'relief.webp'), quality=46, method=6)
    st = 6
    x, y = grid(660, st)
    json.dump({'_doc': __doc__.split('\n')[0], 'r': 660, 'step': st, 'h': np.round(h(x, y), 1).ravel().tolist()}, open(os.path.join(HERE, 'relief.json'), 'w', encoding='utf-8'), separators=(',', ':'))
    # the land itself, as triangles: hills.mjs leaves out what nobody sees and what no eye can tell apart
    with tempfile.TemporaryDirectory() as tmp:
        for k, (r, st) in enumerate(LEVELS):
            Z[k].astype(np.float32).tofile(os.path.join(tmp, f'h{k}'))
            cv2.resize(parts[k][0][::-1].astype(np.uint8), Z[k].shape[::-1], interpolation=cv2.INTER_NEAREST).tofile(os.path.join(tmp, f's{k}'))
        subprocess.run(['node', os.path.join(HERE, 'hills.mjs'), tmp, json.dumps(LEVELS), json.dumps(BOX), out], check=True)
    for f in ('relief.webp', 'small/relief.webp', 'hills.glb', 'small/hills.glb'):
        print(f, os.path.getsize(os.path.join(out, f)))


if __name__ == '__main__':
    main()
