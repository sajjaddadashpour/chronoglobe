"""The surfaces of Ayutthaya: thin red bricks in lime, lime stucco, teak, palm thatch, woven bamboo, tiles of red clay, lacquer with gold, grey river mud.

    python3 tools/places/ayutthaya/surfaces.py [picture to look at]      # numpy, pillow

Writes public/places/ayutthaya/surfaces/*.webp and surfaces.json. The grain comes from the CC0 scans that textures.py downloads and checks; bricks, tiles, weaving, leaves
and the gold pattern are drawn here, and no photograph of Ayutthaya is in them. The brick format (about 30 by 15 by 5 cm) is a usual one, the pattern of the gold is ours.
"""
import importlib.util
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    s = importlib.util.spec_from_file_location(name + '_surfaces', os.path.join(HERE, '..', name, 'surfaces.py'))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


C, H = load('changan'), load('hwaseong')
T, N, U, V, cells, noise, paint, shade, slopes, step = C.T, C.N, C.U, C.V, C.cells, C.noise, C.paint, C.shade, C.slopes, C.step
C.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'ayutthaya', 'surfaces')
LIME, MUD = (226, 214, 192), (150, 128, 98)


def red(S, rng, lv):
    """Fired river clay: orange red to brown, each brick another tone, some burnt dark."""
    c = S['rock'].coat((176, 92, 60), .42, .30)
    pit = step(1.8, 2.6, noise(rng, 40, 300, .5))
    c = shade(c, np.exp(.15 * lv), 1 - .30 * pit)
    c = paint(c, (206, 138, 92), .30 * step(.2, 1.6, lv))
    return paint(c, (104, 62, 50), .45 * step(1.1, 2.0, -lv)), pit


def bond(rng, rows, cols, size, gap, lime, S, edge=.5):
    y = V * rows + .10 * noise(rng, 2, 7)
    r = np.floor(y).astype(int) % rows
    x = U * cols + edge * (r % 2) + .05 * noise(rng, 3, 20)
    k = np.floor(x).astype(int) % cols
    d = np.minimum(np.minimum(x % 1, 1 - x % 1) * size / cols, np.minimum(y % 1, 1 - y % 1) * size / rows) + .0022 * noise(rng, 14, 200, .8)
    lv, out = rng.normal(0, 1, (rows, cols))[r, k], rng.normal(0, 1, (rows, cols))[r, k]
    c, pit = red(S, rng, lv)
    g, soft = 1 - step(gap * .6, gap * 1.5, d), 1 - step(0, .016, d)
    chip = step(1.0, 2.0, noise(rng, 12, 80, .9)) * (1 - step(0, .035, d))
    c = paint(c, LIME, lime * g * (.75 + .2 * noise(rng, 4, 30, 1)) + .10 * soft)
    c = paint(c, (88, 92, 62), .22 * step(.6, 2.2, noise(rng, 2, 18, 1)))
    a, b = slopes(-.0075 * g - .004 * soft ** 2 - .009 * chip + .0030 * out - .002 * pit, size)
    T.STONES.append((r * cols + k) * 5 + 4)
    return c, a + .25 * S['sand'].sx, b + .25 * S['sand'].sy, np.clip(1 - .7 * g - .2 * soft - .3 * chip, 0, 1), size


def masonry(S, rng):  # its name in the viewer; here the pavement: bricks laid on edge, in squares of four turned against each other
    size, n = 2.56, 8
    x, y = U * n + .012 * noise(rng, 3, 20), V * n + .012 * noise(rng, 3, 20)
    i, j = np.floor(x).astype(int) % n, np.floor(y).astype(int) % n
    turn = (i + j) % 2 > 0
    p, q = np.where(turn, y % 1, x % 1), np.where(turn, x % 1, y % 1) * 5
    m = np.floor(q).astype(int) % 5
    d = np.minimum(np.minimum(p, 1 - p) * size / n, np.minimum(q % 1, 1 - q % 1) * size / n / 5) + .002 * noise(rng, 14, 200, .8)
    lv = rng.normal(0, 1, (n, n, 5))[j, i, m]
    c, pit = red(S, rng, lv)
    g, soft = 1 - step(.002, .007, d), 1 - step(0, .02, d)
    worn = step(-.4, 1.6, noise(rng, 2, 14, 1))
    c = paint(shade(c, 1 - .12 * soft), MUD, .8 * g + .18 * soft + .16 * worn)
    a, b = slopes(-.007 * g - .004 * soft ** 2 + .0028 * lv - .002 * pit, size)
    T.STONES.append((j * n + i) * 3 + 4)
    return c, a + .25 * S['sand'].sx, b + .25 * S['sand'].sy, 1 - .7 * g - .2 * soft, size


def ashlar(S, rng):  # its name in the viewer; here the thin bricks of the city's walls, 30 by 6 cm with their lime
    return bond(rng, 30, 6, 1.9, .0045, .85, S)


def rooftile(S, rng):  # rows of flat tiles of red clay with pointed tips, each row over the joints of the one below
    size, rows, cols = 1.6, 12, 12
    y = V * rows
    r = np.floor(y).astype(int) % rows
    x = U * cols + .5 * (r % 2)
    k = np.floor(x).astype(int) % cols
    fx, fy = x % 1 - .5, y % 1
    tip = np.abs(fx) * .62  # the tile ends in a point; beside it the next row shows
    under = step(.02, -.02, fy - tip)
    lv = np.where(under > .5, rng.normal(0, 1, (rows, cols))[(r - 1) % rows, k], rng.normal(0, 1, (rows, cols))[r, k])
    c, pit = red(S, rng, lv * .9)
    gap = 1 - step(.01, .05, .5 - np.abs(fx))
    edge = np.exp(-((fy - tip) / .05) ** 2)
    moss = step(.5, 2.0, noise(rng, 3, 40, .9))
    c = shade(c, 1 - .42 * under * step(-.35, 0, fy - tip), 1 - .5 * gap)
    c = paint(c, (74, 70, 52), .38 * moss + .15 * step(0, 1.8, noise(rng, 2, 9, 1)))
    a, b = slopes(.011 * (1 - under) * (1 - fy) * 1.0 - .004 * gap + .0016 * lv - .0012 * pit, size)
    return c, a + .2 * S['sand'].sx, b + .2 * S['sand'].sy, np.clip(1 - .6 * gap - .5 * under - .2 * edge, 0, 1), size


def stencil(S, rng):  # a net of gold on lacquer: lozenges with a flower in each, as later Ayutthaya interiors have them. The drawing is ours
    size = 1.2
    x, y = U * 2, V * 2
    p, q = (x + y) % 1 - .5, (x - y) % 1 - .5
    net = step(.030, .018, .5 - np.maximum(np.abs(p), np.abs(q)))
    r, a_ = np.hypot(p, q), np.arctan2(q, p)
    flower = step(.02, -.01, r - .215 * (.62 + .38 * np.abs(np.cos(2 * a_)) ** .7)) * step(-.01, .02, np.abs(r - .10) - .016)
    bud = step(.01, -.01, np.hypot(np.abs(p) - .32, np.abs(q) - .32) - .055)
    ring = step(.012, .002, np.abs(r - .30) - .008)
    lost = step(1.1, 1.9, noise(rng, 6, 160, .7))
    g = np.clip(net + flower + bud + ring, 0, 1) * (1 - .8 * lost)
    base = np.ones((N, N, 3)) * np.array((.30, .035, .025)) * (1 + .10 * noise(rng, 2, 60, 1))[..., None]
    c = base * (1 - g[..., None]) + np.array((.86, .55, .16)) * (1 + .08 * noise(rng, 6, 200, .6))[..., None] * g[..., None]
    a, b = slopes(.0010 * g + .0006 * noise(rng, 2, 30, 1.1), size)
    return c, a, b, .85 + .15 * g, size


def bamboo(S, rng):  # split bamboo, flattened and woven over and under in broad strips: the walls of ordinary houses
    size, n = 1.2, 12
    i, j = np.floor(U * n).astype(int), np.floor(V * n).astype(int)
    up = ((i + j) // 2) % 2 == 0
    along, across = np.where(up, V * n % 1, U * n % 1), np.where(up, U * n % 1, V * n % 1)
    lv = np.where(up, rng.normal(0, 1, n)[i], rng.normal(0, 1, n)[j])
    fibre = np.where(up, noise(rng, 30, 400, .5, 1, .05), noise(rng, 30, 400, .5, .05, 1))
    c = np.ones((N, N, 3)) * np.array((.52, .39, .21)) * (1 + .11 * lv + .10 * fibre)[..., None]
    gap = 1 - step(.0, .09, np.minimum(across, 1 - across))
    c = shade(np.clip(c, .02, 1), 1 - .65 * gap)
    c = paint(c, (118, 104, 84), .35 * step(.2, 1.8, noise(rng, 1, 9, 1)))
    a, b = slopes(.0035 * np.sin(np.pi * along) * np.sin(np.pi * across) ** .4 + .0004 * fibre - .002 * gap, size)
    return c, a, b, np.clip(1 - .8 * gap, 0, 1), size


C.TONE = {'earth': (.36, .30, .225), 'mudbrick': (.40, .32, .24), 'plaster': (.78, .745, .67), 'cedar': (.43, .30, .205), 'steppe': (.36, .37, .17)}  # river mud; lime stucco; teak
C.KINDS = [C.limestone, C.polished, masonry, ashlar, C.plaster, stencil, C.cedar, C.earth, C.steppe, C.rock, C.cloth, rooftile, H.thatch, bamboo]
C.QUALITY = [72, 50, 50, 34]  # the halls and the town of today are large models, so the pictures are packed harder
# fifteen layers of 1,024 dots are the most that one picture can hold

if __name__ == '__main__':
    C.main()
    p = os.path.join(C.OUT, 'surfaces.json')
    t = open(p, encoding='utf-8').read().replace('changan/surfaces', 'ayutthaya/surfaces')
    open(p, 'w', encoding='utf-8', newline='\n').write(t)
