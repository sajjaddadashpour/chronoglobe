"""Looks for missing halves: surfaces that a visitor sees from behind, where the viewer draws nothing.

    python tools/places/halves.py shushtar [phase] [metres]

From many spots around the guided stops it looks in all directions. Where the first thing met is the back of a one-sided surface, a visitor sees a hole or only half of a thing,
such as the far slope of a tent. Cloth and other thin things need `thin: true` in the place's materials; walls and rock need their other side. (numpy, trimesh, embreex)
"""
import json
import sys
from collections import defaultdict

import numpy as np
import trimesh

import bake

slug, only, reach = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '', float(sys.argv[3]) if len(sys.argv) > 3 else 40
folder = f'public/places/{slug}'
rnd, bad = np.random.default_rng(3), 0
place = json.load(open(f'{folder}/place.json', encoding='utf-8'))
for ph in place['phases']:
    if only and ph['id'] != only:
        continue
    j, read = bake.glb(f"{folder}/model-{ph['id']}.glb")
    T, name = [], []
    for n in j['nodes']:
        x, prim = j['materials'][j['meshes'][n['mesh']]['primitives'][0]['material']]['extras'], j['meshes'][n['mesh']]['primitives'][0]
        if n['name'].endswith('|far') or n['extras']['element'] == 'people' or n['extras']['material'] in ('person', 'flame', 'water', 'sea', 'pool') or x.get('leaf'):
            continue
        p, f = read(prim['attributes']['POSITION']).astype(np.float32), read(prim['indices']).astype(np.int64).reshape(-1, 3)
        p = p * np.array(n.get('scale', [1, 1, 1]), np.float32) + np.array(n.get('translation', [0, 0, 0]), np.float32)
        i = n.get('extensions', {}).get('EXT_mesh_gpu_instancing')
        q = np.einsum('nij,nvj->nvi', bake.spin(read(i['attributes']['ROTATION'])), p[None] * read(i['attributes']['SCALE'])[:, None]) + read(i['attributes']['TRANSLATION'])[:, None] if i else p[None]
        t = q[:, f].reshape(-1, 3, 3)
        T.append(np.stack([t[..., 0], -t[..., 2], t[..., 1]], -1))
        name += [(n['name'], bool(x.get('thin')))] * len(t)
    T = np.concatenate(T)
    stops = np.array([s['at'][:2] for s in place['path'][ph['id']]], np.float32)
    keep = np.min([np.linalg.norm(T.mean(1)[:, :2] - s, axis=1) for s in stops], 0) < reach + 150
    T, name = T[keep], [m for m, k in zip(name, keep) if k]
    mesh = trimesh.Trimesh(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3), process=False)
    normal = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    a, r = rnd.uniform(0, 6.283, (len(stops), 60)), reach * np.sqrt(rnd.uniform(0, 1, (len(stops), 60)))
    spots = (stops[:, None] + np.stack([np.cos(a) * r, np.sin(a) * r], -1)).reshape(-1, 2)
    down, ray, _ = mesh.ray.intersects_location(np.c_[spots, np.full(len(spots), 200.)], np.tile([0, 0, -1.], (len(spots), 1)), multiple_hits=True)
    eyes = []
    for k in range(len(spots)):
        z = np.sort(down[ray == k, 2])
        if len(z):
            eyes += [[*spots[k], q + 1.6] for q in {float(z[0]), float(z[-1])}]
    eyes, seen = np.array(eyes), defaultdict(lambda: [0, None])
    n = 700
    u = rnd.normal(size=(n, 3)) * [1, 1, .45]
    u /= np.linalg.norm(u, axis=1)[:, None]
    for e in eyes:
        hit = mesh.ray.intersects_first(np.tile(e, (n, 1)), u)
        back = (hit >= 0) & (np.einsum('ij,ij->i', normal[hit], u) > 0)
        if back.sum() > .25 * n:
            continue  # inside a wall or under the ground
        for k in np.nonzero(back)[0]:
            m, thin = name[hit[k]]
            d = float(np.linalg.norm(mesh.triangles_center[hit[k]] - e))
            if not thin and d < reach:
                seen[m][0] += 1
                seen[m][1] = min(seen[m][1] or (9e9,), (round(d, 1), *e.round(1).tolist(), *mesh.triangles_center[hit[k]].round(1).tolist()))
    print(f"{ph['id']}: {len(eyes)} spots, {sum(v[0] for v in seen.values())} looks at the back of something")
    for m, (c, w) in sorted(seen.items(), key=lambda q: -q[1][0])[:16]:
        print(f'   {c:5} {m}   nearest {w[0]} m, eye {w[1:4]}, there {w[4:]}')
