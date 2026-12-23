"""From a full 3D figure to a low carved relief, for the pictures of 3D places. Needs numpy, scipy and embreex."""
import numpy as np
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
from scipy import ndimage as nd


def point_normals(v, t):
    n = np.zeros_like(v, dtype=np.float64)
    f = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    for k in range(3):
        np.add.at(n, t[:, k], f)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)


def side(v, t, c, n, k, box, yaw=0):
    """Straight view of a figure that faces +x, from its right hand (-y). box: x0, z0, width, height; k: pixels to the metre.
    c: colour at each corner of each triangle. Gives depth, slope across, slope up, colour and what is covered."""
    a = np.radians(yaw)
    R = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    v, n = (v @ R.T).astype(np.float32), n @ R.T
    s = rtcs.EmbreeScene()
    TriangleMesh(s, v[t])
    x0, z0, w, h = box
    W, H = int(round(w * k)), int(round(h * k))
    X, Z = np.meshgrid(x0 + (np.arange(W) + .5) / k, z0 + h - (np.arange(H) + .5) / k)
    o = np.stack([X, X * 0 - 9, Z], -1).reshape(-1, 3).astype(np.float32)
    r = s.run(o, np.broadcast_to(np.array([0, 1, 0], np.float32), o.shape).copy(), query='INTERSECT', output=1)
    p = r['primID'].reshape(-1)
    m, p = p >= 0, np.maximum(p, 0)
    u, q = r['u'].reshape(-1), r['v'].reshape(-1)
    b = np.stack([1 - u - q, u, q], 1)[..., None]
    N = (n[t[p]] * b).sum(1)
    N[N[:, 1] > 0] *= -1  # the back of a cloth
    d = np.maximum(-N[:, 1], .12)
    f = lambda a: np.where(m, a, 0).reshape(H, W)
    small = nd.binary_opening(m.reshape(H, W), iterations=2)
    m = m & nd.binary_dilation(small, iterations=3).ravel()
    return f(9 - r['tfar'].reshape(-1)), f(N[:, 0] / d), f(-N[:, 2] / d), ((c[p] * b).sum(1) * m[:, None]).reshape(H, W, 3), m.reshape(H, W)


def press(d, gx, gy, m, k, deep=.035, soft=.55, edge=.012, reach=.06, step=.03):
    """Height of a low relief: steep slopes are squeezed and fine ones kept, edges between parts stay as small steps, and
    the whole is summed up again without wandering far from one level. Slopes run right and down the picture."""
    f = 1 / (1 + np.hypot(gx, gy) / soft)
    gx, gy = -gx * f, -gy * f
    ex, ey = np.diff(d, axis=1, append=d[:, -1:]), np.diff(d, axis=0, append=d[-1:])
    mx, my = m & np.roll(m, -1, 1), m & np.roll(m, -1, 0)
    gx = np.where(mx, np.where(np.abs(ex) > step, np.sign(ex) * deep * .16 * k, gx), 0)
    gy = np.where(my, np.where(np.abs(ey) > step, np.sign(ey) * deep * .16 * k, gy), 0)
    div = (gx - np.roll(gx, 1, 1) + gy - np.roll(gy, 1, 0)) / k
    H, W = d.shape
    y, x = np.meshgrid(np.fft.fftfreq(H), np.fft.rfftfreq(W), indexing='ij')
    q = np.fft.irfft2(np.fft.rfft2(div) / (2 * np.cos(2 * np.pi * x) + 2 * np.cos(2 * np.pi * y) - 4 - (1 / (reach * k)) ** 2), s=d.shape)
    if m.any():
        q = q - np.median(q[m])
        q = np.tanh(q / (np.percentile(np.abs(q[m]), 97) * 1.6 + 1e-9)) * deep * .42
    t = np.clip(nd.distance_transform_edt(m) / k / edge, 0, 1)
    return np.where(m, (deep * .6 + q) * np.sqrt(1 - (1 - t) ** 2), 0)
