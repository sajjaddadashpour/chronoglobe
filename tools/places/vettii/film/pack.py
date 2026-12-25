#!/usr/bin/env python3
"""Put the baked corner where the viewer finds it: python3 tools/places/vettii/film/pack.py WORK
Writes corner.glb (shapes), corner-<group>.webp and small/ (light), and corner.json (what goes where), all in public/places/vettii."""
import json
import os
import re
import struct
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..', '..', '..')
OUT = os.path.join(ROOT, 'public', 'places', 'vettii')
GROUPS = ['boys', 'columns', 'ground', 'wall', 'statues', 'posts']
# which card opens on a tap, by group and surface
ELEMENT = {'boys': lambda m: 'statuettes', 'statues': lambda m: 'statuettes', 'posts': lambda m: 'garden-marbles' if m == 'trough' else 'statuettes', 'columns': lambda m: 'colonnade', 'wall': lambda m: 'peristyle-paintings',
           'ground': lambda m: 'garden-marbles' if m == 'trough' else 'garden' if m == 'soil' else 'colonnade'}
LEN = .55
# our choice: white pieces in full sun stand a little darker, or the walk's exposure would wash out their stains and folds
GAIN = {'boys': .74, 'columns': .72, 'statues': .74, 'posts': .74, 'garden-marbles': .76}
DULL = {'statues': ('bronze', .5)}          # and wiped bronze would look like sand


# on the capitals, light below this is a ray that met the back of a thin leaf, not shade: open air reaches every part of them
MISSED = {'columns': .02}


def fill(a, missed):
    """Places no ray reached take the colour of what is next to them, so that no dark lines show at the seams."""
    ok = a.max(2) > missed if missed else a.sum(2) > .0004
    if missed:                                                  # and the soft edge round them
        for _ in range(3):
            q = np.pad(ok, 1, mode='edge')
            ok = q[1:-1, 1:-1] & q[:-2, 1:-1] & q[2:, 1:-1] & q[1:-1, :-2] & q[1:-1, 2:]
    ok = ok.astype(np.float32)
    lv = [(a * ok[..., None], ok)]
    while lv[-1][1].shape[0] > 4:
        c, w = lv[-1]
        n = w.shape[0] // 2
        c2, w2 = c.reshape(n, 2, n, 2, 3).sum((1, 3)), w.reshape(n, 2, n, 2).sum((1, 3))
        s = np.maximum(w2, 1)
        lv.append((c2 / s[..., None], w2 / s))
    up = lv[-1][0] / np.maximum(lv[-1][1], 1e-6)[..., None]
    for c, w in reversed(lv[:-1]):
        up = up.repeat(2, 0).repeat(2, 1)
        up = np.where(w[..., None] > 0, c / np.maximum(w, 1e-6)[..., None], up)
    return up


def main(work):
    src = open(os.path.join(HERE, 'corner.py'), encoding='utf-8').read()
    span = eval(re.search(r'^SPAN = (\(.*?\))', src, re.M)[1])
    parts, meshes, nodes, access, views, blob = [], [], [], [], [], b''

    def add(a, kind, target):
        nonlocal blob
        a = np.ascontiguousarray(a)
        views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': a.nbytes, 'target': target})
        blob += a.tobytes() + b'\0' * (-a.nbytes % 4)
        e = {'bufferView': len(views) - 1, 'componentType': 5126 if a.dtype == np.float32 else 5125, 'count': len(a), 'type': kind}
        if kind == 'VEC3':
            e.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        access.append(e)
        return len(access) - 1

    for g in GROUPS:
        raw = os.path.join(work, f'raw-{g}.npy')
        if not os.path.exists(raw):
            print('no light yet for', g)
            continue
        a = fill(np.load(raw).astype(np.float32), MISSED.get(g, 0))
        d = np.load(os.path.join(work, f'low-{g}.npz'))
        names = [str(n).split('.')[0] for n in d['names']]
        if g in DULL:
            what, much = DULL[g]
            n, mask = a.shape[0], Image.new('L', a.shape[:2])
            draw = ImageDraw.Draw(mask)
            for t in d['uv'][d['t'][d['m'] == names.index(what)]]:
                draw.polygon([(float(u) * n, (1 - float(v)) * n) for u, v in t], fill=1, outline=1, width=3)
            a = np.where(np.asarray(mask)[..., None] > 0, a * much, a)
        top = float(np.percentile(a.max(2), 99.8))
        q = np.clip(a / top, 0, 1)
        q = np.where(q <= .0031308, q * 12.92, 1.055 * q ** (1 / 2.4) - .055)
        im = Image.fromarray((q * 255 + .5).astype(np.uint8))
        for size, to, quality in ((im.width, OUT, 86), (im.width // 2, os.path.join(OUT, 'small'), 82)):
            f = os.path.join(to, f'corner-{g}.webp')
            (im if size == im.width else im.resize((size, size), Image.LANCZOS)).save(f, quality=quality, method=6)
            print(f'corner-{g}.webp', size, os.path.getsize(f) // 1000, 'KB, brightest', round(top, 2))
        own = np.array([ELEMENT[g](n) for n in names])[d['m']]
        for e in sorted(set(own)):
            t = d['t'][own == e].reshape(-1)
            v = np.column_stack([np.round(d['p'][t], 4), np.round(d['uv'][t], 5)])
            v, i = np.unique(v, axis=0, return_inverse=True)
            name = f'corner-{g}' + ('' if len(set(own)) == 1 else '-' + e)
            pos = np.column_stack([v[:, 0], v[:, 2], -v[:, 1]]).astype(np.float32)
            uv = np.column_stack([v[:, 3], 1 - v[:, 4]]).astype(np.float32)
            meshes.append({'name': name, 'primitives': [{'attributes': {'POSITION': add(pos, 'VEC3', 34962), 'TEXCOORD_0': add(uv, 'VEC2', 34962)}, 'indices': add(i.reshape(-1).astype(np.uint32), 'SCALAR', 34963)}]})
            nodes.append({'name': name, 'mesh': len(meshes) - 1})
            p = {'name': name, 'element': e, 'picture': f'corner-{g}.webp', 'top': round(top * GAIN.get(g, GAIN.get(e, 1.)), 4)}
            if g == 'wall' or (g == 'ground' and e != 'garden-marbles'):
                p['fade'] = [span[0], span[1], LEN, -17.36 if e == 'garden' else 0]
            parts.append(p)
            print(name, len(t) // 3, 'triangles')
    j = {'asset': {'version': '2.0', 'generator': 'tools/places/vettii/film/pack.py'}, 'scene': 0, 'scenes': [{'nodes': list(range(len(nodes)))}], 'nodes': nodes, 'meshes': meshes, 'accessors': access, 'bufferViews': views, 'buffers': [{'byteLength': len(blob)}]}
    J = json.dumps(j).encode()
    J += b' ' * (-len(J) % 4)
    f = os.path.join(OUT, 'corner.glb')
    with open(f, 'wb') as fh:
        fh.write(struct.pack('<III', 0x46546C67, 2, 28 + len(J) + len(blob)) + struct.pack('<II', len(J), 0x4E4F534A) + J + struct.pack('<II', len(blob), 0x004E4942) + blob)
    subprocess.run(['node', os.path.join(HERE, '..', '..', 'pack.mjs'), f], check=True)
    with open(os.path.join(OUT, 'corner.json'), 'w', encoding='utf-8') as fh:
        json.dump({'_doc': 'Written by tools/places/vettii/film/pack.py. Do not edit. instead: boxes in which the plain pieces are left out (x, x, y, y, z, z).', 'instead': json.load(open(os.path.join(work, 'gone.json'))), 'parts': parts}, fh, indent=1)


if __name__ == '__main__':
    main(sys.argv[1])
