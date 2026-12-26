"""Turn a distance function into a very fine mesh, block by block, with Blender's own openvdb and numpy."""
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import openvdb as vdb

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [TOOLS, os.path.join(TOOLS, 'persepolis')]
F = np.float32


class Block:
    def __init__(self, x, y, z):
        self.x, self.y, self.z = x[:, None, None].astype(F), y[None, :, None].astype(F), z[None, None, :].astype(F)
        self.shape = (len(x), len(y), len(z))


def full(d, shape):
    return np.ascontiguousarray(np.broadcast_to(d, shape), dtype=F)


def mesh(dist, lo, hi, step, n=48, reach=.16, workers=6):
    """dist(G) -> distance. Returns vertices (metres) and quads."""
    t0 = time.time()
    lo, hi = np.array(lo, float), np.array(hi, float)
    count = np.ceil((hi - lo) / (step * n)).astype(int)
    size = step * n
    c = [lo[i] + (np.arange(count[i]) + .5) * size for i in range(3)]
    # only blocks near the surface: sample each block coarsely, 5 points a side
    k = 5
    ax = [np.concatenate([q + np.linspace(-.5, .5, k) * size for q in c[i]]) for i in range(3)]
    coarse = np.empty([len(a) for a in ax], F)
    for i in range(0, len(ax[0]), k):
        g = Block(ax[0][i:i + k], ax[1], ax[2])
        coarse[i:i + k] = full(dist(g), g.shape)
    b = coarse.reshape(count[0], k, count[1], k, count[2], k)
    a = np.abs(b).min(axis=(1, 3, 5))
    signs = (b.min(axis=(1, 3, 5)) < 0) & (b.max(axis=(1, 3, 5)) > 0)
    todo = np.argwhere(signs | (a < reach))
    grid = vdb.FloatGrid(3 * step)
    band = 3 * step

    def one(ijk):
        s = ijk * n
        g = Block(*[lo[i] + (s[i] + np.arange(n)) * step for i in range(3)])
        return s, np.clip(full(dist(g), g.shape), -band, band)
    # inside blocks that hold no surface must be marked as solid, so the mesh has no false walls
    solid = np.argwhere((b.max(axis=(1, 3, 5)) < 0) & ~(signs | (a < reach)))
    for ijk in solid:
        s = ijk * n
        grid.fill(tuple(int(v) for v in s), tuple(int(v) for v in s + n - 1), -band)
    with ThreadPoolExecutor(workers) as ex:
        for s, d in ex.map(one, todo):
            grid.copyFromArray(d, ijk=tuple(int(v) for v in s), tolerance=0)
    v, q = grid.convertToQuads(isovalue=0)
    v = (v * step + lo).astype(F)
    print(f'mesh: {len(todo)} of {count.prod()} blocks, {len(v)} points, {len(q)} quads, {time.time() - t0:.0f} s', flush=True)
    return v, q.astype(np.int32)


if __name__ == '__main__':
    import sculptures as S
    name, step, out = sys.argv[sys.argv.index('--') + 1:][:3]
    sh = S.Shape(getattr(S, name))
    v, q = mesh(sh.dist, (-4.3, -1.5, -.02), (2.0, 1.5, 6.3), float(step))
    np.savez(out, v=v, q=q)
