"""Find faces that a visitor would see from behind:  python tools/places/backs.py <place> [phase]   (needs numpy, embreex)
A surface is drawn from its front only. Seen from behind it is not there: a pole looks like a gutter, a roof loses its edge and its tiles
hang in the air. This looks round from the guide's stops and from open ground near them, as a visitor on foot would, and lists the shapes
whose first visible surface is a back, with the share of the view they take. It also lists surfaces that lie in the same spot (closer than
SAME metres, facing the same way): there the picture flickers between the two in broken triangles. Nothing is changed."""
import json
import sys

import numpy as np

import bake

EYE, AROUND, FAR, RAYS, SAME = 1.62, 22, 45, 30000, .004


def shapes(folder, phase, spots):
    j, read = bake.glb(f'{folder}/model-{phase}.glb')
    P, W, names = [], [], []
    for n in j['nodes']:
        e, prim = n['extras'], j['meshes'][n['mesh']]['primitives'][0]
        m = j['materials'][prim['material']]['extras']
        if n['name'].endswith('|far') or e['element'] == 'people' or m.get('leaf') or m.get('thin') or m.get('picture') or e['material'] in ('flame', 'lampflame'):
            continue
        p, f = read(prim['attributes']['POSITION']).astype(np.float32), read(prim['indices']).astype(np.int64).reshape(-1, 3)
        i = n.get('extensions', {}).get('EXT_mesh_gpu_instancing')
        if i:
            a = i['attributes']
            t, r, s = read(a['TRANSLATION']), bake.spin(read(a['ROTATION'])), read(a['SCALE'])
            near = (np.hypot(*(t[:, None, [0, 2]] * [1, -1] - spots[None]).transpose(2, 0, 1)) < FAR).any(1)
            t, r, s = t[near], r[near], s[near]
            q = np.einsum('nij,nvj->nvi', r, p[None] * s[:, None]) + t[:, None]
            q = q[:, f.reshape(-1)].reshape(-1, 3, 3)
        else:
            q = p[f.reshape(-1)].reshape(-1, 3, 3)
        if len(q):
            q = np.stack([q[..., 0], -q[..., 2], q[..., 1]], -1).astype(np.float32)
            c = q.mean(1)
            q = q[(np.hypot(*(c[:, None, :2] - spots[None]).transpose(2, 0, 1)) < 3 * FAR).any(1)] if len(q) < 4e6 else q
            P.append(q), W.append(np.full(len(q), len(names))), names.append(n['name'])
    return np.concatenate(P), np.concatenate(W), names


def main(slug, only=None, least=2e-5):
    folder = f'{bake.ROOT}/public/places/{slug}'
    place = json.load(open(f'{folder}/place.json', encoding='utf-8'))
    bad = 0
    for ph in [q['id'] for q in place['phases']]:
        stops = np.array([q['at'][:2] for q in (place['path'].get(ph) or [] if isinstance(place['path'], dict) else place['path']) if 'at' in q], np.float32)
        if only and ph != only or not len(stops):
            continue
        bake.settings(slug, ph)
        P, W, names = shapes(folder, ph, stops)
        bake.begin(P)
        scene, rnd = bake.G['scene'], np.random.default_rng(4)
        # open ground round the stops: a person fits there, with sky or a roof high above
        o = np.concatenate([stops, np.repeat(stops, 14, 0) + rnd.uniform(-AROUND, AROUND, (14 * len(stops), 2))])
        O = np.c_[o, np.full(len(o), 6.)].astype(np.float32)
        O[:, 2] = 2.6
        down = scene.run(O, np.tile(np.float32([0, 0, -1]), (len(O), 1)), query='INTERSECT', output=1)
        z = O[:, 2] - np.where(down['primID'] >= 0, down['tfar'], 2.6)
        keep = (z < 1.1) & (z > -1.2) | (np.arange(len(O)) < len(stops))
        eyes = np.c_[o, z + EYE][keep].astype(np.float32)
        d = rnd.normal(size=(RAYS, 3)).astype(np.float32)
        d /= np.linalg.norm(d, axis=1)[:, None]
        N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
        # what is drawn from both sides: at two of its corners another face turns the other way
        n = N / (np.linalg.norm(N, axis=1)[:, None] + 1e-12)
        spot, turn = np.round(P.reshape(-1, 3) * 250).astype(np.int64) @ [73856093, 19349663, 83492791], np.repeat(n, 3, 0)
        way = np.sign(turn[np.arange(len(turn)), np.abs(turn).argmax(1)]).astype(np.int64) * (np.abs(turn).argmax(1) + 1)
        N[np.isin(spot * 8 + way, spot * 8 - way).reshape(-1, 3).sum(1) > 1] = 0
        seen, worst, twins = np.zeros(len(names)), {}, {}
        for e in eyes:
            r = scene.run(np.tile(e, (RAYS, 1)), d, query='INTERSECT', output=1)
            k, t = r['primID'], r['tfar']
            hit = (k >= 0) & (t < FAR) & (t > .25)
            back = np.flatnonzero(hit & ((N[k] * d).sum(1) > 0))
            if len(back) > .4 * RAYS:  # the eye stands inside something
                continue
            front = np.flatnonzero(hit & ((N[k] * d).sum(1) < 0) & (np.abs(n[k] * d).sum(1) > .02))
            a, u = k[front], n[k[front]].astype(np.float32)
            for up in (.0015, -.0004):  # from just above the surface and from just below it: is there another one?
                r = scene.run(e + d[front] * t[front, None] + u * up, -u, query='INTERSECT', output=1)
                b = r['primID']
                for x in np.flatnonzero((b >= 0) & (r['tfar'] < SAME + max(up, 0)) & (W[b] != W[a]) & ((n[b] * u).sum(1) > .98)):
                    q = twins.setdefault(tuple(sorted((W[a[x]], W[b[x]]))), [0, None])
                    q[0] += 1 / RAYS / len(eyes)
                    q[1] = q[1] or [round(float(v), 2) for v in e + d[front[x]] * t[front[x]]]
            c = np.bincount(W[k[back]], minlength=len(names)) / RAYS
            seen += c / len(eyes)
            for i in np.flatnonzero(c > 0):
                if c[i] > worst.get(i, (0,))[0]:
                    b = back[W[k[back]] == i][0]
                    worst[i] = (c[i], [round(float(v), 1) for v in e], [round(float(v), 2) for v in e + d[b] * t[b]])
        rows = [i for i in np.argsort(-seen) if seen[i] > least]
        print(f'{slug} {ph}: {len(eyes)} places to stand, {100 * seen.sum():.2f}% of the view is backs')
        for i in rows[:45]:
            print(f'  {100 * seen[i]:.3f}%  {names[i]:44} at worst {100 * worst[i][0]:.2f}% from {worst[i][1]} at {worst[i][2]}')
        rows2 = sorted((q for q in twins.items() if q[1][0] > least), key=lambda q: -q[1][0])
        for (a, b), (share, at) in rows2[:25]:
            print(f'  {100 * share:.3f}%  {names[a]} and {names[b]} lie in the same spot at {at}')
        bad += len(rows) + len(rows2)
    return bad


if __name__ == '__main__':
    main(*sys.argv[1:3])
