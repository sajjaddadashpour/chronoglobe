"""Further carved walls of Angkor Wat, from photographs of the real walls. Needs numpy, scipy and pillow.

    python3 tools/places/angkor-wat/walls.py <sheet> <folder with the photographs> <folder that depth.py wrote> [folder for check pictures]

Works as reliefs.py does, but a panel may be put together from several photographs, each laid straight by its four corners (walls.json).
Writes piece-<sheet>-colour.webp and piece-<sheet>-form.webp with half-size copies in small/, and the places of the panels into walls-<sheet>.json.
The viewer fetches a sheet only when the visitor comes near its wall. With "look" instead of the depth folder it only lays the photographs.
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd

import reliefs

W = H = 4096
SPEC = os.path.join(reliefs.HERE, 'walls.json')
seen = {}


def photo(path):
    if path not in seen:
        if len(seen) > 2:
            seen.clear()
        seen[path] = np.asarray(Image.open(path).convert('RGB'), np.float32) / 255
    return seen[path]


def plane(src, dst):
    """The nine numbers that carry four corners of the panel onto four corners in the photograph."""
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        b += [u, v]
    return np.append(np.linalg.solve(np.array(A, float), np.array(b, float)), 1)


def straight(folder, t):
    """The whole panel, K pixels to the metre, evenly lit; bare stone where no photograph reaches."""
    k, (wide, high) = t['k'], t['m']
    w, h = round(wide * k), round(high * k)
    X, Y = np.meshgrid((np.arange(w) + .5) / k, high - (np.arange(h) + .5) / k)
    out = np.full((h, w, 3), .45, np.float32)
    for p in t['parts']:
        im = photo(os.path.join(folder, p['photo']))
        (x0, x1), (z0, z1) = p['x'], p['z']
        q = [[a / 1000 * im.shape[1], b / 1000 * im.shape[0]] for a, b in p['quad']]
        m = plane(q, [[x0, z1], [x1, z1], [x1, z0], [x0, z0]])
        d = m[6] * X + m[7] * Y + m[8]
        U, V = (m[0] * X + m[1] * Y + m[2]) / d, (m[3] * X + m[4] * Y + m[5]) / d
        s = np.hypot(q[1][0] - q[0][0], q[1][1] - q[0][1]) / ((x1 - x0) * k)  # photograph's pixels for one of ours
        small = np.stack([nd.gaussian_filter(im[..., c], max(.3, abs(s) * .42)) for c in range(3)], -1)
        rgb = np.stack([nd.map_coordinates(small[..., c], [V - .5, U - .5], order=1, mode='mirror') for c in range(3)], -1)
        lum = rgb @ np.array([.3, .6, .1], np.float32)
        lo, hi = p.get('show', [z0, z1])
        soft = lambda v, a, b, end: np.clip((v - a) / .05, 0, 1) if a > 1e-6 else (v >= a) * 1.
        inside = soft(X, x0, 0, 0) * (np.clip((x1 - X) / .05, 0, 1) if x1 < wide - 1e-6 else (X <= x1) * 1.)
        inside = inside * soft(Y, lo, 0, 0) * (np.clip((hi - Y) / .05, 0, 1) if hi < high - 1e-6 else (Y <= hi) * 1.)
        # uneven light, stains and red paint go: only what is finer than a hand counts for the carving
        near = nd.gaussian_filter(np.where((X > x0) & (X < x1), 1., 0.), .16 * k) + 1e-6
        even = nd.gaussian_filter(lum * ((X > x0) & (X < x1)), .16 * k) / near
        flat = np.clip(rgb / (even[..., None] + .02) * .45, 0, 1.4)
        own = ((X > x0) & (X < x1) & (Y > max(lo, z0)) & (Y < min(hi, z1))).astype(float)
        spread = np.sqrt(nd.gaussian_filter((lum / (even + .02) - 1) ** 2 * own, .35 * k) / (nd.gaussian_filter(own, .35 * k) + 1e-3))
        flat = .45 + (flat - .45) * np.clip(.16 / (spread[..., None] + .02), .6, 2.2)  # a washed-out photograph is brought to the strength of the others
        a = (inside ** 2 * (3 - 2 * inside))[..., None].astype(np.float32)
        out = out * (1 - a) + flat.astype(np.float32) * a
    return np.clip(out, 0, 1), X, Y


def panels(sheet):
    s = json.load(open(SPEC, encoding='utf-8'))['sheets'][sheet]
    return s['k'], {n: {'k': s['k'], **t} for n, t in s['panels'].items()}


def main(sheet, photos, depth, check=None):
    k, T = panels(sheet)
    if depth == 'look':
        for n, t in T.items():
            Image.fromarray(np.uint8(straight(photos, t)[0] * 255)).save(os.path.join(check, f'laid-{n}.png'))
        return
    form, col, info = np.full((3 * H, W), 128, np.uint8), np.zeros((H, W, 4), np.uint8), {}
    form[2 * H:] = round(-reliefs.LOW / reliefs.SPAN * 255)
    col[..., :3], col[..., 3] = reliefs.STONE, 255
    x = y = bottom = 0
    pad = 12
    for n, t in T.items():
        rgb, X, Y = straight(photos, t)
        z = reliefs.carve(None, {'grain': .45 if t.get('dark') == 'deep' else .25, **t, 'parasols': [], 'shapes': [], 'touched_below': 4000 if t.get('dark') == 'deep' else -4000}, np.load(os.path.join(depth, n + '.npy')), (rgb, X, Y)) / 1000
        h, w = z.shape
        gy, gx = np.gradient(z, 1 / k)
        if x + w + 2 * pad > W:
            x, y = 0, bottom
        bottom = max(bottom if x else 0, y + h + 2 * pad)
        if y + h + 2 * pad > H:
            raise SystemExit(f'the sheet is full at {n}')
        r = (slice(y, y + h + 2 * pad), slice(x, x + w + 2 * pad))
        for i, a in enumerate((gx / reliefs.SLOPE * 127.5 + 127.5, -gy / reliefs.SLOPE * 127.5 + 127.5, (z - reliefs.LOW) / reliefs.SPAN * 255)):
            form[slice(r[0].start + i * H, r[0].stop + i * H), r[1]] = np.pad(np.clip(a + .5, 0, 255), pad, mode='edge')
        light = reliefs.shade(z, k) ** reliefs.HARD * (1 - reliefs.SHADE * reliefs.ground(z, k, True))
        col[r[0], r[1], 3] = np.pad(255 * np.clip((light / reliefs.BRIGHT - .05) / .95, 0, 1), pad, mode='edge')
        info[n] = {'uv': [round(v, 6) for v in ((x + pad) / W, (y + pad) / H, (x + pad + w) / W, (y + pad + h) / H)], 'm': t['m']}
        print(n, info[n]['m'], f'{z.min() * 1000:.1f} to {z.max() * 1000:.1f} mm, light mean {light.mean():.2f}', flush=True)
        if check:
            N = np.stack([-gx, gy, np.ones_like(z)], -1)
            lit = np.clip((N / np.linalg.norm(N, axis=-1, keepdims=True)) @ np.array([-.62, .52, .58]), 0, 1) * light
            Image.fromarray(np.uint8(np.clip(lit[..., None] * reliefs.STONE * 1.45, 0, 255))).save(os.path.join(check, f'panel-{n}.png'))
        x += w + 2 * pad
    print('used', bottom, 'of', H)
    os.makedirs(os.path.join(reliefs.OUT, 'small'), exist_ok=True)
    for name, a, q in (('colour', col, 46 if sheet == 'battles' else 48), ('form', form, 48 if sheet == 'battles' else 52)):  # the crowded battles take the most room
        im = Image.fromarray(a)
        im.save(os.path.join(reliefs.OUT, f'piece-{sheet}-{name}.webp'), quality=q, alpha_quality=50, method=6, exact=True)
        im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(os.path.join(reliefs.OUT, 'small', f'piece-{sheet}-{name}.webp'), quality=64, alpha_quality=62, method=6, exact=True)
    with open(os.path.join(reliefs.HERE, f'walls-{sheet}.json'), 'w', encoding='utf-8') as fh:
        json.dump({'_doc': 'Written by tools/places/angkor-wat/walls.py. Do not edit.', 'panels': info}, fh, indent=1)
        fh.write('\n')


if __name__ == '__main__':
    main(*sys.argv[1:5])
