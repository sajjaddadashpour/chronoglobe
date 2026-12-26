"""Read, shrink and write pictures with Blender's own image library."""
import os

import numpy as np
import OpenImageIO as oiio


def read(path):
    b = oiio.ImageBuf(path)
    if b.has_error:
        raise SystemExit(b.geterror())
    return oiio.ImageBufAlgo.channels(b, (0, 1, 2))


def save(buf, path, q=82):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    buf.specmod().attribute('compression', f'webp:{q}')
    buf.set_write_format('uint8')
    if not buf.write(path):
        raise SystemExit(buf.geterror())
    print(path, buf.spec().width, buf.spec().height, round(os.path.getsize(path) / 1e6, 2), 'MB', flush=True)


def fill(buf):
    """Spots no light ray reached are black; give them the colour of what is next to them, so no dark hairlines show at the seams."""
    a = buf.get_pixels(oiio.FLOAT)[..., :3]
    out = spread(a, a.sum(2) > .006)
    b = oiio.ImageBuf(oiio.ImageSpec(a.shape[1], a.shape[0], 3, oiio.FLOAT))
    b.set_pixels(b.roi, out)
    return b


def reached(a, covered):
    """Where light was worked out: covered by the model, and not deep inside a part that no light reaches (all black for 5 pixels around)."""
    v = a.max(2)
    near = np.zeros_like(v)
    for i in range(-2, 3):
        for j in range(-2, 3):
            near = np.maximum(near, np.roll(v, (i, j), (0, 1)))
    return covered & (near > 0)


def spread(a, good):
    """Keep the good pixels and fill the others from the good ones around them."""
    ok = good.astype(np.float32)
    lv = [(a * ok[..., None], ok)]
    while lv[-1][1].shape[0] > 4:
        c, w = lv[-1]
        w2 = sum(w[i::2, j::2] for i in (0, 1) for j in (0, 1))
        c2 = sum(c[i::2, j::2] for i in (0, 1) for j in (0, 1))
        k = np.maximum(w2, 1e-9)
        lv.append((c2 / k[..., None] * (w2 > 0)[..., None], (w2 > 0).astype(np.float32)))
    out = lv[-1][0]
    for c, w in lv[-2::-1]:
        up = out.repeat(2, 0).repeat(2, 1)
        out = np.where(w[..., None] > 0, c, up)
    return out.astype(np.float32)


def fit(buf, w):
    s = buf.spec()
    return buf if s.width <= w else oiio.ImageBufAlgo.resize(buf, filtername='lanczos3', roi=oiio.ROI(0, w, 0, round(s.height * w / s.width), 0, 1, 0, 3))


def write(a, path):
    """An array of 0..1 rows from the top, as an 8-bit file."""
    b = oiio.ImageBuf(oiio.ImageSpec(a.shape[1], a.shape[0], 3, oiio.FLOAT))
    b.set_pixels(b.roi, np.ascontiguousarray(a, np.float32))
    b.set_write_format('uint8')
    if not b.write(path):
        raise SystemExit(b.geterror())
