"""Bring a finely sculpted showpiece into a place:  python tools/places/pieces.py persepolis <folder with note.json>   (numpy, pillow, scipy, embreex)

The folder comes from Blender (docs/film-light.md): model.glb with one mesh for each group, and for each group <group>-colour.webp
(the stone's own colour, no light) and <group>-normal.png (the fine carving, in the axes of the model). It is too large for the
repository. tools/places/<slug>/pieces.json says which groups to take, which of our statues each stands in for, and where.
Writes piece-<name>.glb and, for each group, piece-<group>-colour.webp, -form.webp (the carving: three grey layers, one above the
other) and -light-<phase>.webp (light from everywhere but the sun), with half-size copies for phones. The viewer loads them only when a visitor comes near.
"""
import json
import multiprocessing as mp
import os
import struct
import subprocess
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bake  # noqa: E402
import fine  # noqa: E402

LIGHT = 512


def write_glb(path, meshes):
    chunks, views, acc, nodes, ms, off = [], [], [], [], [], 0
    for name, prim in meshes:
        a = {}
        for k, v in prim.items():
            b = v.tobytes()
            b += b'\0' * (-len(b) % 4)
            views.append({'buffer': 0, 'byteOffset': off, 'byteLength': len(b), **({'byteStride': v.itemsize * v.shape[1]} if k != 'index' else {})})
            chunks.append(b)
            off += len(b)
            acc.append({'bufferView': len(views) - 1, 'componentType': {'f': 5126, 'b': 5120, 'B': 5121, 'I': 5125}[v.dtype.char if v.dtype.char != 'L' else 'I'], 'count': len(v), 'type': {1: 'SCALAR', 2: 'VEC2', 3: 'VEC3', 4: 'VEC4'}[v.shape[1]],
                        **({'normalized': True} if v.dtype.char in 'bB' else {}), **({'min': v.min(0).tolist(), 'max': v.max(0).tolist()} if k == 'POSITION' else {})})
            a[k] = len(acc) - 1
        i = a.pop('index')
        ms.append({'name': name, 'primitives': [{'attributes': {k: v for k, v in a.items()}, 'indices': i, 'material': 0}]})
        nodes.append({'name': name, 'mesh': len(ms) - 1})
    j = {'asset': {'version': '2.0', 'generator': 'Chronoglobe tools/places/pieces.py', 'copyright': 'Chronoglobe, CC BY-SA 4.0'}, 'extensionsUsed': ['KHR_mesh_quantization'], 'extensionsRequired': ['KHR_mesh_quantization'], 'scene': 0,
         'scenes': [{'nodes': list(range(len(nodes)))}], 'nodes': nodes, 'meshes': ms, 'materials': [{'name': 'statue'}], 'accessors': acc, 'bufferViews': views, 'buffers': [{'byteLength': off}]}
    J = json.dumps(j).encode()
    J += b' ' * (-len(J) % 4)
    B = b''.join(chunks)
    open(path, 'wb').write(struct.pack('<4sIIII', b'glTF', 2, 28 + len(J) + len(B), len(J), 0x4E4F534A) + J + struct.pack('<II', len(B), 0x004E4942) + B)
    subprocess.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pack.mjs'), path], check=True)


def light(folder, phase, piece, meshes):
    """What fine.py does for walls, on the piece's own pictures, with the piece itself in the scene."""
    P, C, lamps = bake.triangles(folder, phase, close=True, without={piece['instead']})
    x, y, z = piece['at']
    own = {n: np.stack([m['POSITION'][:, 0] + x, y - m['POSITION'][:, 2], m['POSITION'][:, 1] + z], 1).astype(np.float32) for n, m in meshes}
    for n, m in meshes:
        t = own[n][m['index'].reshape(-1, 3)]
        P, C = np.concatenate([P, t]), np.concatenate([C, np.full((len(t), 3), .30, np.float32)])
    N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    size = np.linalg.norm(N, axis=1)
    keep = size > 1e-9
    fine.W.update(N=(N[keep] / size[keep, None]).astype(np.float32), C=C[keep].astype(np.float32), thin=np.zeros(keep.sum(), bool), lamps=lamps, ways=fine.ways(), grid=fine.grid(folder, phase))
    P = P[keep]
    for n, m in meshes:
        f, uv = m['index'].reshape(-1, 3), m['TEXCOORD_0'] * LIGHT
        best, at, nn = np.full((LIGHT, LIGHT), 9.), np.zeros((LIGHT, LIGHT, 3), np.float32), np.zeros((LIGHT, LIGHT, 3), np.float32)
        nm = m['NORMAL'][:, :3] / 127.
        nm = np.stack([nm[:, 0], -nm[:, 2], nm[:, 1]], 1)
        for t in f:  # small faces: the few points round each
            q = uv[t]
            lo, hi = np.floor(q.min(0) - .5).astype(int), np.ceil(q.max(0) + .5).astype(int)
            det = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[1, 1] - q[0, 1]) * (q[2, 0] - q[0, 0])
            if abs(det) < 1e-9:
                continue
            for Y in range(max(lo[1], 0), min(hi[1], LIGHT)):
                for X in range(max(lo[0], 0), min(hi[0], LIGHT)):
                    u, v = X + .5 - q[0, 0], Y + .5 - q[0, 1]
                    b, c = max((u * (q[2, 1] - q[0, 1]) - v * (q[2, 0] - q[0, 0])) / det, 0), max((v * (q[1, 0] - q[0, 0]) - u * (q[1, 1] - q[0, 1])) / det, 0)
                    s = max(b + c, 1)
                    b, c = b / s, c / s
                    d = np.hypot(*(q[0] * (1 - b - c) + q[1] * b + q[2] * c - (X + .5, Y + .5)))
                    if d < min(best[Y, X], 1.):
                        best[Y, X], at[Y, X], nn[Y, X] = d, own[n][t[0]] * (1 - b - c) + own[n][t[1]] * b + own[n][t[2]] * c, nm[t[0]] * (1 - b - c) + nm[t[1]] * b + nm[t[2]] * c
        ys, xs = np.nonzero(best < 1)
        A, B = at[ys, xs], nn[ys, xs] / np.maximum(np.linalg.norm(nn[ys, xs], axis=1, keepdims=True), 1e-6)
        which = (xs % 4) + (ys % 4) * 4
        with mp.get_context('fork').Pool(4, bake.begin, (P,)) as pool:
            out = pool.map(fine.look, [(A[k:k + 4000], B[k:k + 4000], which[k:k + 4000]) for k in range(0, len(A), 4000)], chunksize=1)
        L, ok = np.zeros((LIGHT, LIGHT, 3), np.float32), np.zeros((LIGHT, LIGHT), bool)
        l, bad = (np.concatenate([q[k] for q in out]) for k in range(2))
        L[ys, xs], ok[ys, xs] = l, ~bad
        L = fine.spill(fine.smooth(L, ok, A, B, (ys, xs)), ok, 12)
        save(np.round(np.clip(L / bake.SCALE, 0, 1) ** .25 * 255).astype(np.uint8), folder, f'piece-{n}-light-{phase}.webp', 88)


def save(px, folder, name, quality):
    i = Image.fromarray(px)
    i.save(f'{folder}/{name}', quality=quality, method=6)
    i.resize((i.width // 2, i.height // 2), Image.BOX).save(f'{folder}/small/{name}', quality=quality, method=6)


def main(slug, raw, only=''):
    folder = f'{bake.ROOT}/public/places/{slug}'
    bake.settings(slug)
    for piece in json.load(open(f'{bake.ROOT}/tools/places/{slug}/pieces.json', encoding='utf-8'))['pieces']:
        j, read = bake.glb(f'{raw}/model.glb')
        if not {n['name'] for n in j['nodes']} & set(piece['groups']):
            continue  # another piece's folder
        meshes = []
        for n in j['nodes']:
            if n['name'] not in piece['groups']:
                continue
            q = j['meshes'][n['mesh']]['primitives'][0]
            p = read(q['attributes']['POSITION']) * np.array(n.get('scale', [1, 1, 1])) + np.array(n.get('translation', [0, 0, 0]))
            nm = np.concatenate([np.round(read(q['attributes']['NORMAL']) * 127), np.zeros((len(p), 1))], 1).astype(np.int8)
            meshes.append((n['name'], {'POSITION': p.astype(np.float32), 'NORMAL': nm, 'TEXCOORD_0': read(q['attributes']['TEXCOORD_0']).astype(np.float32), 'index': read(q['indices']).astype(np.uint32).reshape(-1, 1)}))
        if only != 'light':
            write_glb(f"{folder}/piece-{piece['name']}.glb", [(a, dict(b)) for a, b in meshes])
            for n, _ in meshes:
                px = piece['pixels']
                save(np.array(Image.open(f'{raw}/{n}-colour.webp').convert('RGB').resize((px, px), Image.LANCZOS)), folder, f'piece-{n}-colour.webp', 84)
                f = np.array(Image.open(f'{raw}/{n}-normal.png').convert('RGB').resize((px, px), Image.LANCZOS))
                save(np.concatenate([f[..., k] for k in range(3)]), folder, f'piece-{n}-form.webp', 72)
        for ph in piece['phases']:
            light(folder, ph, piece, meshes)


if __name__ == '__main__':
    main(*sys.argv[1:4])
