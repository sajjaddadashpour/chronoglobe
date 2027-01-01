"""A human body from the MakeHuman base mesh (CC0), shaped and posed in code. Used by people.py.

Coordinates: x forward, y left, z up, metres, feet at z = 0.
"""
import gzip
import hashlib
import io
import json
import os
import struct
import tarfile
import urllib.request

import numpy as np

PACK = 'https://registry.npmjs.org/ara3d-data/-/ara3d-data-1.4.0.tgz'  # MakeHuman's base mesh, shapes and skins, all CC0
PACK_SHA = '31493adf286a733f5c066eef152b1ce3c6e616f2e6a99041e69ab7a33caabb1e'
STORE = os.environ.get('HUMAN_PACK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'human.tgz')
_tar = None


def data(name):
    global _tar
    if _tar is None:
        if not os.path.exists(STORE):
            os.makedirs(os.path.dirname(STORE), exist_ok=True)
            with urllib.request.urlopen(PACK) as r:
                blob = r.read()
            if hashlib.sha256(blob).hexdigest() != PACK_SHA:
                raise SystemExit('The body data is not the version this tool was written for.')
            with open(STORE, 'wb') as fh:
                fh.write(blob)
        _tar = tarfile.open(STORE)
    return _tar.extractfile('package/assets/' + name).read()


def pack(name):
    b = gzip.decompress(data(name))
    n = struct.unpack('<I', b[4:8])[0]
    head, b = json.loads(b[8:8 + n]), b[8 + n:]
    kind = {'Uint32Array': '<u4', 'Uint16Array': '<u2', 'Uint8Array': 'u1', 'Float32Array': '<f4'}
    return head['meta'], {a['name']: np.frombuffer(b, kind[a['type']], a['length'], a['offset']) for a in head['arrays']}


def frame(sex, age, kin=None, muscle=0., weight=0., proportions=.6):
    """The large shapes of one person: age -1 a child of about ten, 0 young .. 1 old; kin: shares of MakeHuman's three heads, as {'caucasian': .7, 'african': .3};
    muscle and weight from -1 (little) to 1 (much), 0 is average. For Body(), together with the small shapes of the face."""
    kin = kin or {'caucasian': 1}
    ages = (('young', 1 - age), ('old', age)) if age >= 0 else (('young', 1 + age), ('child', -age))
    out = {f'macrodetails/{k}-{sex}-{a}': v * w for k, v in kin.items() for a, w in ages}
    three = lambda x, word: {'min' + word: max(0, -x), 'average' + word: 1 - abs(x), 'max' + word: max(0, x)}
    for a, wa in ages:
        for m, wm in three(muscle, 'muscle').items():
            for w, ww in three(weight, 'weight').items():
                k = wa * wm * ww
                if k > 0:
                    out[f'macrodetails/universal-{sex}-{a}-{m}-{w}'] = k
                    out[f'macrodetails/proportions/{sex}-{a}-{m}-{w}-idealproportions'] = k * proportions
    return out


def turn(axis, a):
    x, y, z = np.asarray(axis, float) / (np.linalg.norm(axis) + 1e-12)
    c, s, k = np.cos(a), np.sin(a), 1 - np.cos(a)
    return np.array([[c + x * x * k, x * y * k - z * s, x * z * k + y * s], [y * x * k + z * s, c + y * y * k, y * z * k - x * s], [z * x * k - y * s, z * y * k + x * s, c + z * z * k]])


def onto(a, b):
    """The smallest turn that takes direction a to direction b."""
    a, b = a / np.linalg.norm(a), np.asarray(b, float) / np.linalg.norm(b)
    ax = np.cross(a, b)
    return turn(ax, np.arctan2(np.linalg.norm(ax), a @ b)) if np.linalg.norm(ax) > 1e-9 else np.eye(3)


class Body:
    def __init__(self, shape):
        """shape: name of a MakeHuman target -> strength."""
        self.meta, A = pack('base.pack')
        tm, T = pack('targets.pack')
        v = A['positions'].reshape(-1, 3).astype(float).copy()
        for name, k in shape.items():
            at, n, unit = tm['targets'][name]
            d = np.stack([np.cumsum(T[c + 'lo'][at:at + n].astype(np.int64) | T[c + 'hi'][at:at + n].astype(np.int64) << 8).astype(np.int16) for c in 'xyz'], 1)
            v[np.cumsum(T['idx'][at:at + n].astype(np.int64)) & 65535] += d * unit * k
        self.raw = v
        self.faces, self.fuv, self.uv = A['faceVerts'].reshape(-1, 4), A['faceUVs'].reshape(-1, 4), A['uvs'].reshape(-1, 2)
        self.low = v[np.unique(self.faces), 1].min()
        self.v = self.place(v)
        self.off, self.bone, self.val = A['wOff'].astype(np.int64), A['wBone'], A['wVal']
        self.names = [b['name'] for b in self.meta['bones']]
        self.parent = [self.names.index(b['parent']) if b['parent'] else -1 for b in self.meta['bones']]
        self.head = np.array([self.v[self.meta['joints'][b['head']]].mean(0) for b in self.meta['bones']])
        self.tail = np.array([self.v[self.meta['joints'][b['tail']]].mean(0) for b in self.meta['bones']])
        self.kids = [[j for j, p in enumerate(self.parent) if p == i] for i in range(len(self.names))]
        self.R = np.repeat(np.eye(3)[None], len(self.names), 0)

    def place(self, v):
        return np.stack([v[:, 2], v[:, 0], v[:, 1] - self.low], 1) * .1

    def at(self, name):  # where a joint is now
        R, t = self.world()
        i = self.names.index(name)
        return R[i] @ self.head[i] + t[i]

    def world(self):
        n = len(self.names)
        R, t, done = np.zeros((n, 3, 3)), np.zeros((n, 3)), set()

        def go(i):
            if i in done:
                return
            p = self.parent[i]
            if p < 0:
                R[i], P = self.R[i], self.head[i]
            else:
                go(p)
                R[i], P = self.R[i] @ R[p], R[p] @ self.head[i] + t[p]
            t[i] = P - R[i] @ self.head[i]
            done.add(i)
        for i in range(n):
            go(i)
        return R, t

    def rotate(self, name, M):  # turn a joint, and all that hangs on it, in the axes of the room
        i = self.names.index(name)
        self.R[i] = M @ self.R[i]

    def aim(self, joint, end, goal):
        """Turn a joint so that the joint `end` lies in the direction of `goal` (a point)."""
        a = self.at(joint)
        self.rotate(joint, onto(self.at(end) - a, np.asarray(goal, float) - a))

    def posed(self):
        R, t = self.world()
        rows = np.repeat(np.arange(len(self.v)), np.diff(self.off))
        p = np.einsum('kij,kj->ki', R[self.bone], self.v[rows]) + t[self.bone]
        out = np.zeros_like(self.v)
        w = np.zeros(len(self.v))
        np.add.at(out, rows, p * self.val[:, None])
        np.add.at(w, rows, self.val)
        return out / np.maximum(w, 1e-9)[:, None]

    def worn(self, name, scale_ref=True):
        """Eyes, brows and the like, fitted to this body in its first pose: points, faces, uv, and the points they follow."""
        m, A = pack(f'proxies/{name}.pack')
        ref, w = A['refs'].reshape(-1, 3), A['weights'].reshape(-1, 3)
        s = np.array([abs(self.raw[a, k] - self.raw[b, k]) / d for k, (a, b, d) in enumerate(m['scale'])])
        v = (self.raw[ref] * w[..., None]).sum(1) + A['offsets'].reshape(-1, 3) * s
        n = A['faceSizes']
        return self.place(v), A['faceVerts'].reshape(len(n), -1), A['faceUVs'].reshape(len(n), -1), A['uvs'].reshape(-1, 2), ref[:, 0], m

    def follow(self, v, ref):  # move worn parts with the points they follow
        R, t = self.world()
        i = np.array([self.bone[self.off[r]:self.off[r + 1]][self.val[self.off[r]:self.off[r + 1]].argmax()] for r in ref])
        return np.einsum('kij,kj->ki', R[i], v) + t[i]


def face_image(name):
    from PIL import Image
    return Image.open(io.BytesIO(data('textures/' + name)))
