"""Shrink and convert pictures to WebP with Blender's own image library: baked light, stills and the grain tile."""
import os
import sys

import numpy as np
import OpenImageIO as oiio

ROOT = os.path.abspath(os.environ.get('FILM_WORK', 'film-work'))   # downloads, results and pictures; not part of the repository
os.chdir(ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from images import fill, fit, read, save  # noqa: E402


def film(path):
    """What a lens and film add: a slight fall-off to the corners, a soft glow round the brightest parts, and grain."""
    a = read(path).get_pixels(oiio.FLOAT)
    h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    r2 = ((x - w / 2) ** 2 + (y - h / 2) ** 2) / ((w / 2) ** 2 + (h / 2) ** 2)
    g = np.random.default_rng(3).normal(0, 1, (h, w)).astype(np.float32)
    g = (g + np.roll(g, 1, 0) + np.roll(g, 1, 1)) / 1.7
    hot = np.clip(a - .72, 0, 1)
    k = 24
    for ax in (0, 1):
        c = np.cumsum(np.concatenate([np.repeat(hot.take([0], ax), k, ax), hot, np.repeat(hot.take([-1], ax), k, ax)], ax), ax)
        hot = (c.take(range(2 * k, 2 * k + a.shape[ax]), ax) - c.take(range(0, a.shape[ax]), ax)) / (2 * k)
    a = (a + .35 * hot) * (1 - .16 * r2)[..., None] + (g * .011)[..., None]
    b = oiio.ImageBuf(oiio.ImageSpec(w, h, 3, oiio.FLOAT))
    b.set_pixels(oiio.ROI(0, w, 0, h, 0, 1, 0, 3), np.ascontiguousarray(np.clip(a, 0, 1), np.float32))
    return b


what = sys.argv[sys.argv.index('--') + 1:]
if 'stills' in what:
    for n in ('sunset', 'sunrise', 'face'):
        b = film(f'out/film_{n}.png')
        b.set_write_format('uint8'); b.write(f'out/final_{n}.png')
        save(fit(film(f'out/film_{n}.png'), 1200), f'web/img/{n}.webp', 88)
if 'light' in what:
    for light in ('sunset', 'sunrise'):
        for p, full, small in (('bullL', 4096, 3072), ('bullR', 4096, 3072), ('door', 4096, 3072), ('walls', 2048, 2048)):
            b = read(f'out/bake/{light}-{p}.png')
            b = b if p == 'walls' else fill(b)
            save(fit(b, full), f'web/light/full/{light}-{p}.webp', 92)
            save(fit(b, small), f'web/light/phone/{light}-{p}.webp', 90)
        save(fit(read(f'out/bake/{light}-sky.png'), 3072), f'web/light/{light}-sky.webp', 86)
if 'grain' in what:
    a = fit(read('downloads/scans/dry_riverbed_rock/Diffuse.jpg'), 1024).get_pixels(oiio.FLOAT).mean(-1)
    f = np.fft.rfft2(a)
    fy, fx = np.fft.fftfreq(a.shape[0])[:, None], np.fft.rfftfreq(a.shape[1])[None]
    a = np.fft.irfft2(f * (1 - np.exp(-(fx ** 2 + fy ** 2) / (2 * .02 ** 2))), a.shape)
    a = np.clip(.5 + a / a.std() * .11, 0, 1).astype(np.float32)
    b = oiio.ImageBuf(oiio.ImageSpec(1024, 1024, 3, oiio.FLOAT))
    b.set_pixels(oiio.ROI(0, 1024, 0, 1024, 0, 1, 0, 3), np.ascontiguousarray(np.repeat(a[..., None], 3, -1)))
    save(b, 'web/light/grain.webp', 80)
