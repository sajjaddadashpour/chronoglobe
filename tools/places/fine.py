"""Store the light on every wall, floor and column:  python tools/places/fine.py persepolis complete   (numpy, pillow, embreex)

Run it after build.mjs and bake.py. bake.py works out how light passes from surface to surface, on a grid of points two metres
apart. This goes to every spot on the walls and floors themselves (spread.mjs laid them out flat), looks out from there in all
directions, and adds up the sky, the lit surfaces and the fires it sees. So corners, doorways and the foot of a wall darken as
they do in reality. The direct sun is left out: the viewer draws it, sharp and with the shadows of those who walk.
Writes fine-<phase>.webp and small/fine-<phase>.webp: pages of 2048 points one above the other, each value to the power of 1/4.
"""
import fcntl
import gzip
import json
import multiprocessing as mp
import os
import sys
import time

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bake  # noqa: E402

PAGE, RAYS, QUALITY = 2048, 64, (92, 90)  # a place may ask for more in site.json: "spots": { "rays": 512, "quality": [100, 100] }; 100 packs without loss
Image.MAX_IMAGE_PIXELS = None
W = {}


def spots(folder, phase):
    """Every point of the pictures that lies on a surface: where in the picture, where in the place, and which way it faces."""
    j, read = bake.glb(f'{folder}/model-{phase}.glb')
    pages = j['scenes'][0]['extras']['pages']
    out = []
    for n in j['nodes']:
        prim = j['meshes'][n['mesh']]['primitives'][0]
        if 'TEXCOORD_1' not in prim['attributes']:
            continue
        a = prim['attributes']
        p, f, t = read(a['POSITION']).astype(np.float64), read(prim['indices']).astype(np.int64).reshape(-1, 3), read(a['TEXCOORD_1']).astype(np.float64)
        nm = read(a['NORMAL'])[:, :3].astype(np.float64) / 127
        page = np.floor(t[f[:, 0], 0])
        px = np.stack([(t[f][..., 0] - page[:, None]) * PAGE, t[f][..., 1] * PAGE], -1)
        P, X = p[f], []
        area = (px[:, 1, 0] - px[:, 0, 0]) * (px[:, 2, 1] - px[:, 0, 1]) - (px[:, 1, 1] - px[:, 0, 1]) * (px[:, 2, 0] - px[:, 0, 0])
        for k in np.flatnonzero(np.abs(area) > 1e-6):
            q = px[k]
            lo, hi = np.floor(q.min(0) - .5).astype(int), np.ceil(q.max(0) + .5).astype(int)
            x, y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
            x, y = x.ravel(), y.ravel()
            u, v = x + .5 - q[0, 0], y + .5 - q[0, 1]
            b = (u * (q[2, 1] - q[0, 1]) - v * (q[2, 0] - q[0, 0])) / area[k]
            c = (v * (q[1, 0] - q[0, 0]) - u * (q[1, 1] - q[0, 1])) / area[k]
            # points just outside the face count too, held to its edge: the picture is read between points
            miss = np.maximum(0, np.maximum(-b, np.maximum(-c, b + c - 1)))
            b, c = np.maximum(b, 0), np.maximum(c, 0)
            s = np.maximum(b + c, 1)
            b, c = b / s, c / s
            at = (P[k, 0] * (1 - b - c)[:, None] + P[k, 1] * b[:, None] + P[k, 2] * c[:, None])
            d = np.hypot((q[0, 0] * (1 - b - c) + q[1, 0] * b + q[2, 0] * c) - x - .5, (q[0, 1] * (1 - b - c) + q[1, 1] * b + q[2, 1] * c) - y - .5)
            keep = d < 1.0
            if keep.any():
                X.append((x[keep], y[keep], np.full(keep.sum(), k), d[keep], at[keep], (nm[f[k, 0]] * (1 - b - c)[:, None] + nm[f[k, 1]] * b[:, None] + nm[f[k, 2]] * c[:, None])[keep]))
            del miss
        if not X:
            continue
        x, y, k, d, at, nn = (np.concatenate([q[i] for q in X]) for i in range(6))
        y = y + (page[k] * PAGE).astype(np.int64)
        order = np.lexsort((d, y * PAGE + x))  # of several faces, the nearest keeps the point
        x, y, d, at, nn = x[order], y[order], d[order], at[order], nn[order]
        first = np.concatenate([[True], (np.diff(y * PAGE + x) != 0)])
        x, y, at, nn = x[first], y[first], at[first], nn[first]
        i = n.get('extensions', {}).get('EXT_mesh_gpu_instancing')
        if not i:
            out.append((x, y, at, nn))
            continue
        g = i['attributes']
        T, R, S, spot = read(g['TRANSLATION']), bake.spin(read(g['ROTATION'])), read(g['SCALE']), np.array(n['extras']['spots']).reshape(-1, 2)
        for t0, r, s, o in zip(T, R, S, spot):
            pg = int(np.floor(o[0]))
            out.append((x + round((o[0] - pg) * PAGE), y + round(o[1] * PAGE) + pg * PAGE, (at * s) @ r.T + t0, (nn / s) @ r.T))
    x, y, at, nn = (np.concatenate([q[i] for q in out]) for i in range(4))
    at, nn = np.stack([at[:, 0], -at[:, 2], at[:, 1]], 1), np.stack([nn[:, 0], -nn[:, 2], nn[:, 1]], 1)
    nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
    ok = (x >= 0) & (x < PAGE) & (y >= 0) & (y < pages * PAGE)
    return pages, x[ok], y[ok], at[ok].astype(np.float32), nn[ok].astype(np.float32)


def grid(folder, phase):
    """The light bake.py stored, as light and its lean."""
    j = json.load(open(f'{folder}/light.json'))
    box = j['phases'][phase]
    nx, ny, nz = box['size']
    a = np.frombuffer(gzip.decompress(open(f'{folder}/light-{phase}.bin.gz', 'rb').read()), np.uint8).reshape(7, nz, ny, nx).copy()
    for k in range(1, nz):
        a[:, k] += a[:, k - 1]
    a[0] += a[1]
    a[2] += a[1]
    return (a[:3] / 255.) .astype(np.float32) ** 4 * j['scale'], (a[4:] / 255. * 2 - 1).astype(np.float32) * 2, np.array(box['origin'], np.float32), j['step']


def ways():
    """Sixteen sets of directions round the upright, more of them near it, as light falls on a flat piece."""
    n = RAYS * 16
    i = np.arange(n) + .5
    r, a = np.sqrt(i / n), i * np.pi * (1 + 5 ** .5)
    d = np.stack([r * np.cos(a), r * np.sin(a), np.sqrt(1 - i / n)], 1).astype(np.float32)
    return np.stack([d[k::16] for k in range(16)])


def look(job):
    """Light that reaches some spots from everything but the sun itself, and whether a spot lies inside something."""
    at, nn, which = job
    r = bake.G['scene'].run((at + nn * .012).astype(np.float32), nn.astype(np.float32), query='INTERSECT', output=1)
    k = r['primID'].reshape(-1)
    inside = (k >= 0) & ((W['N'][k] * nn).sum(1) > 0) & ~W['thin'][k] & (r['tfar'].reshape(-1) < 3)
    if inside.any():  # most of these are faces buried in a wall: nobody sees them
        light = np.zeros((len(at), 3), np.float32)
        if not inside.all():
            light[~inside], bad = look((at[~inside], nn[~inside], which[~inside]))
            inside[~inside] = bad
        return light, inside
    n, D = len(at), W['ways'][which]
    side = np.where(np.abs(nn[:, 2:3]) > .9, np.array([[1, 0, 0]], np.float32), np.array([[0, 0, 1]], np.float32))
    u = np.cross(side, nn)
    u /= np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-9)
    v = np.cross(nn, u)
    d = (D[..., :1] * u[:, None] + D[..., 1:2] * v[:, None] + D[..., 2:] * nn[:, None]).reshape(-1, 3).astype(np.float32)
    o = np.repeat(at + nn * .012, RAYS, 0).astype(np.float32)
    S = bake.G['scene']
    r = S.run(o, d, query='INTERSECT', output=1)
    t, prim = r['tfar'].reshape(-1), r['primID'].reshape(-1)
    hit = prim >= 0
    out = np.empty((len(o), 3), np.float32)
    out[~hit] = bake.sky(d[~hit])
    h = np.flatnonzero(hit)
    q, m = o[h] + d[h] * t[h, None], W['N'][prim[h]]
    behind = (m * d[h]).sum(1) > 0
    m = np.where(behind[:, None], -m, m)
    sun = np.array(bake.LIGHT['sun'], np.float32)
    lit = np.clip(m @ sun, 0, 1)
    k = np.flatnonzero(lit > 0)
    lit[k] *= S.run(q[k] + m[k] * .02, np.broadcast_to(sun, (len(k), 3)).copy(), query='OCCLUDED') < 0
    E, lean, lo, step = W['grid']
    c = (q + m * step * .5 - lo) / step
    i = np.clip(np.rint(c).astype(np.int32), 0, np.array(E.shape[:0:-1]) - 1)
    near = E[:, i[:, 2], i[:, 1], i[:, 0]].T * np.clip(1 + (lean[:, i[:, 2], i[:, 1], i[:, 0]].T * m).sum(1, keepdims=True), .06, 2.4)
    out[h] = W['C'][prim[h]] * (lit[:, None] * np.array(bake.LIGHT['sun_colour'], np.float32) + near)
    hidden = np.zeros(len(o), bool)
    hidden[h] = behind & ~W['thin'][prim[h]] & (t[h] < 3)
    hidden, light = hidden.reshape(n, RAYS).mean(1) > .3, out.reshape(n, RAYS, 3).mean(1)
    # a fire has a width, so its shadows have soft edges: neighbouring spots look at different places in it
    turn = which[:, None] * 2.4 + np.arange(4) * np.pi / 2 if RAYS > 64 else np.zeros((n, 1))
    for p, power, reached, k0 in ((q[:3], q[3], q[4], k0) for q in W['lamps'] for k0 in range(turn.shape[1])):
        share, size = 1 / turn.shape[1], 0 if turn.shape[1] == 1 else .22 if p[2] < 1.2 else .04
        reach = size * np.sqrt((which + .5) / 16)
        w = p + np.stack([np.cos(turn[:, k0]) * reach, np.sin(turn[:, k0]) * reach, np.zeros(n)], 1) - at
        far = np.linalg.norm(w, axis=1)
        k = np.flatnonzero((far < reached) & ((w * nn).sum(1) > 0))
        if len(k):
            way = (w[k] / far[k, None]).astype(np.float32)
            g = S.run(at[k] + nn[k] * .012, way, query='INTERSECT', output=1)
            free = (g['primID'].reshape(-1) < 0) | (g['tfar'].reshape(-1) > far[k] - .5)
            light[k] += (share * free * 4 * np.clip((way * nn[k]).sum(1), 0, 1) / (far[k] ** 2 + 1) * np.clip(1 - (far[k] / reached) ** 4, 0, 1) ** 2 * power)[:, None] * bake.LAMP
    return light, hidden


def smooth(L, ok, at, nn, idx):
    """Neighbours looked in different directions: average four by four of them, but only over one surface."""
    H, w = ok.shape
    s, c = L * ok[..., None], ok.astype(np.float32)
    P, N = np.zeros((H, w, 3), np.float32), np.zeros((H, w, 3), np.float32)
    P[idx], N[idx] = at, nn
    for dy in range(-2, 2):
        for dx in range(-2, 2):
            if dx or dy:
                r = lambda q: np.roll(q, (dy, dx), (0, 1))
                k = (r(ok) & ok & ((r(N) * N).sum(-1) > .8) & (np.abs(((r(P) - P) * N).sum(-1)) < .08) & (np.linalg.norm(r(P) - P, axis=-1) < 2.5)).astype(np.float32)
                s += r(L) * k[..., None]
                c += k
    return s / np.maximum(c, 1)[..., None]


def spill(L, ok, turns=6):
    """Carry the light a few points past the edge of each piece."""
    for _ in range(turns):
        s, c = np.zeros_like(L), np.zeros(ok.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            r = np.roll(ok, (dy, dx), (0, 1))
            s += np.roll(L, (dy, dx), (0, 1)) * r[..., None]
            c += r
        new = ~ok & (c > 0)
        L[new] = s[new] / c[new][:, None]
        ok = ok | new
    return L


def around(L, ok, at, nn, idx, reach=5):
    """The mean of the neighbours, each piece of the picture for itself: the piece beside it may belong to another wall in other light."""
    piece = ndimage.label(ok)[0].astype(np.int32)
    P, N = np.zeros(L.shape, np.float32), np.zeros(L.shape, np.float32)  # pieces lie so close that they touch: only spots near each other in the place count
    P[idx], N[idx] = at, nn
    s, c = L * ok[..., None], ok.astype(np.float32)
    for axis in (0, 1):
        s0, c0, s, c = s, c, s.copy(), c.copy()
        for d in (*range(-reach, 0), *range(1, reach + 1)):
            k = (np.roll(piece, d, axis) == piece) & ok & (np.abs(np.roll(P, d, axis) - P).max(-1) < 1.2) & ((np.roll(N, d, axis) * N).sum(-1) > .3)
            s += np.roll(s0, d, axis) * k[..., None]
            c += np.roll(c0, d, axis) * k
    return s / np.maximum(c, 1)[..., None]


def store(folder, phase, L, ok, at, nn, idx):
    # brightness changes from spot to spot, colour hardly: colour is averaged over a wider patch, or the packing would leave coloured blotches
    wide = around(L, ok, at, nn, idx)
    grey = np.array([.3, .5, .2], np.float32)
    L = np.where((wide @ grey > 1e-6)[..., None], wide * ((L @ grey) / np.maximum(wide @ grey, 1e-6))[..., None], L)
    L = spill(L, ok)
    img = Image.fromarray(np.round(np.clip(L / bake.SCALE, 0, 1) ** .25 * 255).astype(np.uint8))
    os.makedirs(f'{folder}/small', exist_ok=True)
    img.save(f'{folder}/fine-{phase}.webp', quality=QUALITY[0], lossless=QUALITY[0] == 100, method=6 if QUALITY[0] == 100 else 4)  # dim rooms: packing with loss leaves coloured patches
    img.resize((img.width // 2, img.height // 2), Image.BOX).save(f'{folder}/small/fine-{phase}.webp', quality=QUALITY[1], lossless=QUALITY[1] == 100, method=6 if QUALITY[1] == 100 else 4)
    print({f: round(os.path.getsize(f'{folder}/{f}fine-{phase}.webp') / 1e6, 2) for f in ('', 'small/')})


def main(slug, phase, part=''):
    global RAYS, QUALITY
    t0 = time.time()
    folder = f'{bake.ROOT}/public/places/{slug}'
    bake.settings(slug, phase)
    s = bake.SITE['light'].get('spots', {})
    RAYS, QUALITY = s.get('rays', RAYS), s.get('quality', QUALITY)
    pages, x, y, at, nn = spots(folder, phase)
    print(phase, pages, 'pages', len(x), 'spots', round(time.time() - t0), 's', flush=True)
    if part:  # for trying things out: only spots inside x0,x1,y0,y1
        a = [float(v) for v in part.split(',')]
        k = (at[:, 0] > a[0]) & (at[:, 0] < a[1]) & (at[:, 1] > a[2]) & (at[:, 1] < a[3])
        x, y, at, nn = x[k], y[k], at[k], nn[k]
    P, C, lamps = bake.triangles(folder, phase, close=True)
    N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    size = np.linalg.norm(N, axis=1)
    keep = size > 1e-7
    W.update(N=(N[keep] / size[keep, None]).astype(np.float32), C=C[keep].astype(np.float32), thin=size[keep] < bake.slim(), lamps=lamps, ways=ways(), grid=grid(folder, phase))
    P = P[keep]
    order = np.lexsort((x // 64, y // 64))
    x, y, at, nn = x[order], y[order], at[order], nn[order]
    which, B = (x % 4) + (y % 4) * 4, max(500, 6000 * 64 // RAYS)
    with mp.get_context('fork').Pool(int(os.environ.get('FINE_WORKERS', 4)), bake.begin, (P,)) as pool:
        out = pool.map(look, [(at[k:k + B], nn[k:k + B], which[k:k + B]) for k in range(0, len(x), B)], chunksize=1)
    print('traced', round(time.time() - t0), 's', flush=True)
    light, bad = (np.concatenate([q[k] for q in out]) for k in range(2))
    L, ok = np.zeros((pages * PAGE, PAGE, 3), np.float32), np.zeros((pages * PAGE, PAGE), bool)
    L[y, x], ok[y, x] = light, ~bad
    L = smooth(L, ok, at, nn, (y, x))
    if os.environ.get('FINE_KEEP'):  # to try other ways of storing it without tracing again
        np.savez(f"{os.environ['FINE_KEEP']}-{phase}.npz", L=L.astype(np.float16), ok=ok)
    store(folder, phase, L, ok, at, nn, (y, x))
    if not part:
        with open(f'{folder}/light.json', 'a+', encoding='utf-8') as fh:
            fcntl.flock(fh, fcntl.LOCK_EX)
            fh.seek(0)
            j = json.load(fh)
            j['fine'] = {**j.get('fine', {}), phase: json.load(open(f'{folder}/build.json'))['phases'][phase]['shape']}
            fh.seek(0)
            fh.truncate()
            json.dump(j, fh, indent=1)
    print(f'{bad.mean():.1%} hidden, mean {light[~bad].mean(0).round(3)}', round(time.time() - t0), 's')


if __name__ == '__main__':
    main(*sys.argv[1:4])
