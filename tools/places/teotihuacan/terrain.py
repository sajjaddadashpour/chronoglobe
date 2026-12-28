"""Cut the ground around Tepantitla from the open Copernicus DEM (30 m) into terrain.json.

Run once; the result is committed, so the model build needs no network. Needs only numpy, and the tile as a file:
    https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N19_00_W099_00_DEM/Copernicus_DSM_COG_10_N19_00_W099_00_DEM.tif
    python3 tools/places/teotihuacan/terrain.py TILE.tif

Heights are metres above the main court's floor, on the plan's axes. The DEM is a modern surface: it holds the ruins, today's
buildings and trees. So the ground within 1.5 km is smoothed until they are gone, and the ground round the house is made level.
"""
import json
import math
import os
import struct
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PLACE = json.load(open(os.path.join(HERE, '..', '..', '..', 'public', 'places', 'teotihuacan', 'place.json'), encoding='utf-8'))
NORTH, WEST = 20, -99  # the tile's corner
LEVEL = -.32           # the ground beside the house, as G0 in model.mjs


def tile(path):
    """One band of 32-bit floats from a tiled, deflated TIFF."""
    b = open(path, 'rb').read()
    assert b[:4] == b'II*\0', 'not a little-endian TIFF'
    at, tags = struct.unpack_from('<I', b, 4)[0], {}
    for i in range(struct.unpack_from('<H', b, at)[0]):
        tag, kind, n = struct.unpack_from('<HHI', b, at + 2 + 12 * i)
        size, code = {3: (2, 'H'), 4: (4, 'I')}.get(kind, (0, ''))
        if size:
            p = at + 10 + 12 * i
            tags[tag] = struct.unpack_from(f'<{n}{code}', b, p if n * size <= 4 else struct.unpack_from('<I', b, p)[0])
    w, h, tw, th = (tags[k][0] for k in (256, 257, 322, 323))
    assert tags[259][0] in (8, 32946) and tags[258][0] == 32, 'another kind of TIFF'
    out, across = np.zeros((-(-h // th) * th, -(-w // tw) * tw), np.float32), -(-w // tw)
    for i, (o, n) in enumerate(zip(tags[324], tags[325])):
        raw = np.frombuffer(zlib.decompress(b[o:o + n]), np.uint8).reshape(th, -1)
        if tags.get(317, (1,))[0] == 3:  # differences of bytes, the four bytes of each number kept apart
            q = np.cumsum(raw, 1, dtype=np.uint8).reshape(th, 4, tw)[:, ::-1].transpose(0, 2, 1)
            a = np.ascontiguousarray(q).view('<f4')[..., 0]
        else:
            a = raw.reshape(th, tw * 4).view('<f4')
        r, c = divmod(i, across)
        out[r * th:(r + 1) * th, c * tw:(c + 1) * tw] = a
    return out[:h, :w].astype(float)


def blur(a, n):
    for _ in range(n):
        p = np.pad(a, 1, mode='edge')
        a = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 4 * a) / 8
    return a


def least(a, n):
    """The lowest ground within n cells: takes buildings and mounds away."""
    for _ in range(n):
        p = np.pad(a, 1, mode='edge')
        a = np.min([p[1:-1, 1:-1], p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]], 0)
    return a


def axis():
    near, far, v, step = list(np.arange(-600, 601, 60.)), [], 600., 60.
    while v < 15000:
        step *= 1.17
        v += step
        far.append(round(v))
    return np.array([-q for q in reversed(far)] + near + far, float)


def main():
    dem, fr = tile(sys.argv[1]), PLACE['frame']
    lat0, lng0, rot = fr['origin']['lat'], fr['origin']['lng'], math.radians(fr['plan_north_west_of_true_north_deg'])
    kx, ky, n = 111320 * math.cos(math.radians(lat0)), 110700, dem.shape[0]
    r0, c0, k = int((NORTH - lat0) * n), int((lng0 - WEST) * dem.shape[1]), 130
    part = dem[r0 - k:r0 + k, c0 - k:c0 + k]
    clean = blur(least(part, 7), 60)
    y, x = np.mgrid[-k:k, -k:k]
    far = np.clip((np.hypot(x, y) * 30 - 1500) / 1500, 0, 1)
    dem[r0 - k:r0 + k, c0 - k:c0 + k] = clean * (1 - far) + part * far
    low = [dem]
    while low[-1].shape[0] > 450:
        a = low[-1]
        low.append(a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2).mean((1, 3)))

    def sample(x, y):
        e, u = x * math.cos(rot) - y * math.sin(rot), x * math.sin(rot) + y * math.cos(rot)
        i = int(max(0, min(len(low) - 1, math.log2(max(1, math.hypot(x, y) * .12 / 30)))))
        a = low[i]
        c, r = (lng0 + e / kx - WEST) * a.shape[1] - .5, (NORTH - lat0 - u / ky) * a.shape[0] - .5
        c, r = min(max(c, 0), a.shape[1] - 2.001), min(max(r, 0), a.shape[0] - 2.001)
        i, j = int(r), int(c)
        u, v = c - j, r - i
        return (a[i, j] * (1 - u) + a[i, j + 1] * u) * (1 - v) + (a[i + 1, j] * (1 - u) + a[i + 1, j + 1] * u) * v

    xs, base = axis(), sample(0, 0)
    h = np.array([[sample(x, y) - base for x in xs] for y in xs])
    X, Y = np.meshgrid(xs, xs)
    h = LEVEL + h * np.clip((np.maximum(abs(X), abs(Y)) - 120) / 180, 0, 1)
    json.dump({'_doc': 'Made by tools/places/teotihuacan/terrain.py from Copernicus DEM GLO-30. Metres above the main court, plan axes.',
               'xs': xs.tolist(), 'ys': xs.tolist(), 'h': [[round(float(v), 2) for v in r] for r in h]}, open(os.path.join(HERE, 'terrain.json'), 'w', encoding='utf-8'), separators=(',', ':'))
    i, j = np.unravel_index(h.argmax(), h.shape)
    print('house', round(base, 1), 'm above the sea; grid', h.shape, 'highest', round(h.max()), 'at', xs[j], xs[i], 'lowest', round(h.min()), 'pyramid', round(float(sample(-518, -292) - base), 1), 'within 300 m', np.ptp(h[(abs(X) < 301) & (abs(Y) < 301)]).round(1))


if __name__ == '__main__':
    main()
