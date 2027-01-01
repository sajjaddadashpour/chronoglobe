"""Bake the soft light of a place:  python tools/places/bake.py persepolis   (needs numpy, scipy, embreex)

Run it after build.mjs. The sun and the sky never move, so everything the light does after its first hit is worked out
once: rays are traced from a grid of points through the finished model, and light is passed from surface to surface.
Writes light-<phase>.bin.gz beside each model and light.json (grid, sun and sky). The viewer draws direct sun itself.
"""
import fcntl
import gzip
import json
import multiprocessing as mp
import os
import struct
import subprocess
import sys
import tempfile

import numpy as np
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAMP, REACH = np.array([1.0, .56, .24], np.float32) * .42, 17.  # a bowl of burning oil or charcoal
LIGHT = {
    # Our choice: about 4.45 pm at midsummer, when low sun rakes across the north stairway of the Apadana.
    'sun': [-0.7574, 0.4696, 0.4540], 'sun_colour': [3.55, 2.95, 2.2],
    'zenith': [0.20, 0.36, 0.72], 'horizon': [0.74, 0.76, 0.76], 'ground': [0.30, 0.25, 0.19],
}
STEP, LOW, HIGH, RAYS, FINE, BOUNCES = 2.0, -14.0, 28.0, 80, 640, 4
SCALE = 1.6  # brightest value that fits


SITE = {}  # tools/places/<slug>/site.json, where a place sets its own hour, grid and view


OIL = LAMP.copy()


def settings(slug, phase=None):
    """The place's own hour, grid and view; and those of one phase, if site.json gives it an hour of its own ("hours")."""
    global STEP, LOW, HIGH, FINE
    f = f'{ROOT}/tools/places/{slug}/site.json'
    if os.path.exists(f):
        SITE.update(json.load(open(f, encoding='utf-8')))
        own = SITE.get('hours', {}).get(phase, {})
        SITE['light'] = {**SITE['light'], **own.get('light', {})}
        SITE['view'] = {**SITE['view'], **own.get('view', {})}
        s = SITE['light']
        LIGHT.update({k: s[k] for k in LIGHT})
        STEP, LOW, HIGH, FINE = s['step'], s['low'], s['high'], s.get('fine', FINE)  # fine: rays from points indoors
        LAMP[:] = OIL * s.get('lamp', 1.)


def fold(raw):
    """The same numbers, easier to compress: red and blue as differences from green, and each layer as its difference from the one
    below. render.mjs unfolds them. Nothing is lost; bytes wrap round."""
    a = raw.copy()
    a[0] -= raw[1]
    a[2] -= raw[1]
    b = a.copy()
    b[:, 1:] -= a[:, :-1]
    return b


def glb(path):
    with tempfile.TemporaryDirectory() as t:  # models travel packed: pack.mjs opens them again
        subprocess.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pack.mjs'), '--open', path, f'{t}/m.glb'], check=True)
        b = open(f'{t}/m.glb', 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    j, at = json.loads(b[20:20 + n]), 28 + n
    kind = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
    wide = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}

    def read(i):
        a = j['accessors'][i]
        v, t, w = j['bufferViews'][a['bufferView']], np.dtype(kind[a['componentType']]), wide[a['type']]
        s, o = v.get('byteStride') or t.itemsize * w, at + v.get('byteOffset', 0) + a.get('byteOffset', 0)
        out = np.ndarray((a['count'], w), t, b, o, (s, t.itemsize)).copy()
        return out.astype(np.float32) / np.iinfo(t).max if a.get('normalized') else out  # sculptures keep their points as whole numbers
    return j, read


def spin(q):
    """The turn of each copy as a matrix: about the upright axis, and tilted where build.mjs laid it on a slope."""
    x, y, z, w = np.asarray(q, np.float32).T
    return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1).reshape(-1, 3, 3)


def slim():
    """Twice the area below which a triangle counts as a slim thing, through which a wall's inside is not recognised. A place whose walls are cut finely sets it lower (site.json, light, slim)."""
    return (SITE or {}).get('light', {}).get('slim', .4)


WOOD = np.array([.52, .46, .395])  # what the viewer's drawn wood throws back on average, before the material's own colour (weathered boards, `aged`)


def triangles(folder, phase, close=False, without=(), glass=False):
    """Every triangle of a phase in plan axes, and the colour it throws back. close: shapes that store their own light in full detail."""
    j, read = glb(f'{folder}/model-{phase}.glb')
    layers = {q['name']: np.array(q['mean']) for q in json.load(open(f'{folder}/' + ('surfaces' if SITE.get('view', {}).get('surfaces') else '../surfaces') + '/surfaces.json'))['layers']}
    colour = [np.array(m['pbrMetallicRoughness']['baseColorFactor'][:3]) * (WOOD if m['extras'].get('aged') else layers[m['extras']['surface']] * (.5 if m['extras'].get('leaf') else 1) if not m['extras'].get('picture') else .42) for m in j['materials']]
    pale = (SITE or {}).get('light', {}).get('pale', 0)  # rooms of warm stone turn orange after many bounces, where the eye would grow used to it: how much of the colour is left out of the bounces
    colour = [c * 0 + 2. if m['extras'].get('stained') and glass else c for c, m in zip(colour, j['materials'])]  # marked: bake() takes the panes out of the walls
    colour = [c * (1 - pale) + pale * float(c @ [.3, .5, .2]) for c in colour]
    P, C = [], []

    def add(p, f, c):
        p = p[f.reshape(-1)].reshape(-1, 3, 3)
        P.append(np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1).astype(np.float32))
        C.append(np.broadcast_to(np.asarray(c, np.float32), (len(p), 3)))

    def place(p, f, c, t, r, s):
        q = np.einsum('nij,nvj->nvi', r, p[None] * s[:, None]) + t[:, None]  # its size along its own axes, then its turn
        add(q.reshape(-1, 3), (f[None] + (np.arange(len(t)) * len(p))[:, None, None]).reshape(-1), c)
    exact = {n['name'] for n in j['nodes'] if close and 'TEXCOORD_1' in j['meshes'][n['mesh']]['primitives'][0]['attributes']}
    for n in j['nodes']:
        if n['name'].removesuffix('|far') in exact and n['name'].endswith('|far'):
            continue
        e, prim = n['extras'], j['meshes'][n['mesh']]['primitives'][0]
        if 'near' in e and n['name'] not in exact or 'merlon' in n['name'] or 'brazier' in n['name'] or e['element'] == 'people' or e['material'] == 'flame' or j['materials'][prim['material']]['extras'].get('leaf') or (j['materials'][prim['material']]['extras'].get('slim') and not (glass and j['materials'][prim['material']]['extras'].get('stained'))):
            continue  # leaves let light through; their shadows are drawn by the viewer. slim: trunks, too thin for a grid this wide
        p, f, c = read(prim['attributes']['POSITION']).astype(np.float32), read(prim['indices']).astype(np.int64).reshape(-1, 3), colour[prim['material']]
        i = n.get('extensions', {}).get('EXT_mesh_gpu_instancing')
        if i:
            a = i['attributes']
            place(p, f, c, read(a['TRANSLATION']), spin(read(a['ROTATION'])), read(a['SCALE']))
        else:
            add(p, f, c)
    s, get = glb(f'{folder}/sculptures.glb')
    shapes = {n['name']: n for n in s['nodes']}
    mats = {m['name']: c for m, c in zip(j['materials'], colour)}
    for q in j['scenes'][0]['extras']['props']:
        if q['element'] in ('people', 'workers') or q['material'] == 'person' or q['shape'] in without:
            continue
        n = shapes[q['shape'] + '_far']
        prim, a = s['meshes'][n['mesh']]['primitives'][0], np.array(q['at'], np.float32)
        p = get(prim['attributes']['POSITION']).astype(np.float32) * np.array(n.get('scale', [1, 1, 1]), np.float32) + np.array(n.get('translation', [0, 0, 0]), np.float32)
        h = a[:, 3] / 2
        place(p, get(prim['indices']).astype(np.int64).reshape(-1, 3), mats[q['material']], a[:, [0, 2, 1]] * [1, 1, -1], spin(np.stack([h * 0, np.sin(h), h * 0, np.cos(h)], 1)), a[:, 4:5])
    lamps = [read(n['extensions']['EXT_mesh_gpu_instancing']['attributes']['TRANSLATION']) for n in j['nodes'] if n['extras']['material'] == 'flame']
    lamps = np.concatenate(lamps)[:, [0, 2, 1]] * [1, -1, 1] + [0, 0, 1.45] if lamps else np.zeros((0, 3))
    # LIGHT['beacons'], [x, y, z, strength, reach]: light of many small lamps that hang close together, gathered in a few spots where nothing else is drawn
    lamps = np.concatenate([np.concatenate([lamps, np.tile([1., REACH], (len(lamps), 1))], 1), np.array(((SITE or {}).get('light') or {}).get('beacons') or [], float).reshape(-1, 5)])
    return np.concatenate(P), np.concatenate(C), lamps.astype(np.float32)


def sky(d):
    up = np.clip(d[..., 2:3], 0, 1) ** .55
    z, h, g = (np.array(LIGHT[k]) for k in ('zenith', 'horizon', 'ground'))
    glow = np.clip(d @ np.array(LIGHT['sun']), 0, 1)[..., None] ** 6
    return np.where(d[..., 2:3] < 0, g, h + (z - h) * up + glow * np.array(SITE.get('view', {}).get('glow', [.55, .42, .25]))).astype(np.float32)


G = {}


def begin(P):
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    G['scene'] = rs.EmbreeScene()
    G['mesh'] = TriangleMesh(G['scene'], P)


GLASS = np.array([.15, .13, .24], np.float32)  # what stained glass lets through on average (material extra `stained`)


def through(o, sun):
    """How much of the sun reaches each point: 0 behind a wall, a coloured share behind one window of stained glass."""
    d = np.broadcast_to(sun, (len(o), 3)).copy()
    r = G['scene'].run(o, d, query='INTERSECT', output=1)
    prim, t = r['primID'].reshape(-1), r['tfar'].reshape(-1)
    out = (prim < 0).astype(np.float32)
    k = np.flatnonzero((prim >= 0) & G['glass'][prim])
    if len(k):
        out[k] = GLASS.mean() * (G['scene'].run(o[k] + d[k] * (t[k, None] + .05), d[k], query='OCCLUDED') < 0)
    return out


def trace(job):
    """For one batch of grid points: what each ray hits, how far, and whether the sun reaches that spot."""
    o, d = job
    n, N, C = len(o), G['N'], G['C']
    O, D = np.repeat(o, len(d), 0), np.tile(d, (n, 1))
    r = G['scene'].run(O, D, query='INTERSECT', output=1)
    t, prim = r['tfar'].reshape(-1), r['primID'].reshape(-1)
    hit = prim >= 0
    at = O + D * np.where(hit, t, 0)[:, None]
    nm = N[prim]
    behind = hit & ((nm * D).sum(1) > 0)
    back = behind & ~G['thin'][prim]
    nm = np.where(((nm * D).sum(1) > 0)[:, None], -nm, nm)
    sun = np.array(LIGHT['sun'], np.float32)
    cos = np.where(hit, np.clip(nm @ sun, 0, 1), 0)
    lit = np.zeros(len(O), np.float32)
    k = np.flatnonzero(cos > 0)
    if len(k):
        lit[k] = cos[k] * (G['scene'].run(at[k] + nm[k] * .03, np.broadcast_to(sun, (len(k), 3)).copy(), query='OCCLUDED') < 0) if G.get('glass') is None else cos[k] * through(at[k] + nm[k] * .03, sun)
    # where to look up the light of the last round, half a cell off the surface
    q = (at + nm * STEP * .5 - G['lo']) / STEP
    ijk = np.clip(np.rint(q), 0, np.array(G['dim']) - 1).astype(np.int32)
    cell = np.where(hit, ijk[:, 0] + G['dim'][0] * (ijk[:, 1] + G['dim'][1] * ijk[:, 2]), -1).astype(np.int32)
    col = np.where(hit[:, None], C[prim], 0 if G.get('glass') is None else 1)
    if G.get('glass') is not None:  # stained glass: the sky behind it, dimmed and coloured
        pane = hit & G['glass'][prim]
        cell[pane], col[pane], lit[pane] = -1, GLASS, 0
    return (cell.reshape(n, -1), np.round(col * 255).astype(np.uint8).reshape(n, -1, 3), np.round(lit * 255).astype(np.uint8).reshape(n, -1),
            np.round(nm * 100).astype(np.int8).reshape(n, -1, 3), np.maximum(back.reshape(n, -1).mean(1), behind.reshape(n, -1).mean(1) > .85).astype(np.float32))  # the second: inside a slim column


def directions(n):
    i = np.arange(n) + .5
    z, a = 1 - 2 * i / n, i * np.pi * (1 + 5 ** .5)
    return np.stack([np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z], 1).astype(np.float32)


def lamplight(job):
    """Light that comes straight from the lamps to a batch of grid points, and its mean direction. Close to a lamp the direction turns within one step
    of the grid, so there it counts for less: otherwise a column beside a fire is dark on the side that faces it."""
    o, lamps = job
    E, L = np.zeros((len(o), 3), np.float32), np.zeros((len(o), 3), np.float32)
    for *q, power, reach in lamps:
        v = np.array(q, np.float32) - o
        r = np.linalg.norm(v, axis=1)
        k = np.flatnonzero(r < reach)
        if not len(k):
            continue
        u = (v[k] / np.maximum(r[k], .01)[:, None]).astype(np.float32)
        hit = G['scene'].run(o[k], u, query='INTERSECT', output=1)
        far = np.where(hit['primID'].reshape(-1) < 0, 1e9, hit['tfar'].reshape(-1))
        f = (far > r[k] - .5) / (r[k] ** 2 + 1.) * np.clip(1 - (r[k] / reach) ** 4, 0, 1) ** 2 * power
        E[k] += f[:, None] * LAMP
        L[k] += (f * np.minimum(r[k] / (2 * STEP), 1))[:, None] * u * (LAMP @ np.array([.3, .5, .2], np.float32))
    return E, L


def E_dark(E, least):
    return E @ np.array([.3, .5, .2], np.float32) < least


def bake(folder, phase, place):
    P, C, lamps = triangles(folder, phase, glass=True)
    ring, room = (np.array(SITE['light']['box'], float).reshape(2, 2).T, 0) if SITE else (np.array(place['terrace_outline']), 24)
    lo = np.array([ring[:, 0].min() - room, ring[:, 1].min() - room, LOW])
    dim = [int(np.ceil((ring[:, k].max() + room - lo[k]) / STEP)) + 1 for k in (0, 1)] + [int((HIGH - LOW) / STEP) + 1]
    near = (np.abs(P[:, :, :2] - (lo[:2] + np.array(dim[:2]) * STEP / 2)).max(1) < 900).all(1)
    P, C = P[near], C[near]
    N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    size = np.linalg.norm(N, axis=1)
    keep = size > 1e-7
    P, C, N = P[keep], C[keep], (N[keep] / size[keep, None]).astype(np.float32)
    G.update(N=N, C=C.astype(np.float32), lo=lo, dim=dim, thin=(size[keep] < slim()), glass=(C[:, 0] > 1.5) if (C[:, 0] > 1.5).any() else None)
    d = directions(RAYS)
    g = np.stack(np.meshgrid(*[np.arange(n) for n in dim], indexing='ij'), -1).reshape(-1, 3, order='A')
    g = g[np.lexsort((g[:, 0], g[:, 1], g[:, 2]))]
    o = (lo + g * STEP + np.array([.013, .017, .011])).astype(np.float32)
    batch = 6000
    with mp.get_context('fork').Pool(4, begin, (P,)) as pool:
        out = pool.map(trace, [(o[k:k + batch], d) for k in range(0, len(o), batch)], chunksize=1)
    cell, alb, lit, nm, back = (np.concatenate([q[k] for q in out]) for k in range(5))
    bad, S, sunc = back > .22, sky(d), np.array(LIGHT['sun_colour'], np.float32)
    seen = cell < 0 if G['glass'] is None else (cell < 0) & (alb[..., 0] == 255)
    dim_ = np.flatnonzero(~bad & (seen.mean(1) < .2))
    fine_d = directions(FINE)
    with mp.get_context('fork').Pool(4, begin, (P,)) as pool:
        out = pool.map(trace, [(o[dim_[k:k + 800]], fine_d) for k in range(0, len(dim_), 800)], chunksize=1)
        direct = pool.map(lamplight, [(o[k:k + 20000], lamps) for k in range(0, len(o), 20000)])
    fine = [np.concatenate([q[k] for q in out]) for k in range(4)] if len(dim_) else None
    lampE, lampL = (np.concatenate([q[k] for q in direct]) for k in range(2))
    del out
    E, L1 = np.zeros((len(o), 3), np.float32), np.zeros((len(o), 3), np.float32)

    def heal(v):  # points inside walls take the light of the nearest free ones
        idx = ndimage.distance_transform_edt(bad.reshape(dim[::-1]), return_distances=False, return_indices=True)
        return v.reshape(*dim[::-1], -1)[tuple(idx)].reshape(len(o), -1)
    sealed = (SITE or {}).get('light', {}).get('sealed', 0)  # darker than this after two rounds: a closed pocket, which counts as wall. Unset: none
    for turn in range(BOUNCES):
        nE, nL = np.zeros_like(E), np.zeros_like(L1)
        def gather(rows, cell, alb, lit, nm, d, S):
            c = np.maximum(cell, 0)
            fall = E[c] * np.clip(1 + (L1[c] * nm / 100.).sum(-1, keepdims=True), 0, 2.5)
            rad = np.where((cell < 0)[..., None], S if G['glass'] is None else S * alb / 255., alb / 255. * (lit[..., None] / 255. * sunc + fall))
            nE[rows] = rad.mean(1)
            lum = rad @ np.array([.3, .5, .2], np.float32)
            nL[rows] = 2 * np.einsum('nr,rk->nk', lum, d) / len(d) / np.maximum(lum.mean(1), 1e-4)[:, None]
        for k in range(0, len(o), 20000):
            s = slice(k, k + 20000)
            gather(s, cell[s], alb[s], lit[s], nm[s], d, S)
        for k in range(0, len(dim_), 2500):
            s = slice(k, k + 2500)
            gather(dim_[s], *(q[s] for q in fine), fine_d, sky(fine_d))
        lum = np.maximum(nE @ np.array([.3, .5, .2], np.float32), 1e-5)[:, None]
        sumE = nE + lampE
        nL = (nL * lum + 2 * lampL) / np.maximum(sumE @ np.array([.3, .5, .2], np.float32), 1e-5)[:, None]
        nE = sumE
        if sealed and turn == 0:
            bad |= (seen & (d[:, 2] < -.1)).mean(1) > .2  # it looks down into nothing: under the ground
        if sealed and turn >= BOUNCES - 2:
            bad |= E_dark(nE, sealed)
        E, L1 = heal(nE), heal(nL)
    vis = heal(seen.mean(1).astype(np.float32)[:, None])[:, 0]
    a = np.concatenate([np.clip(E / SCALE, 0, 1) ** .25, np.clip(vis * 1.7, 0, 1)[:, None]], 1)
    b = np.concatenate([np.clip(L1 / 2 * .5 + .5, 0, 1), bad[:, None] * 0 + 1.], 1)[:, :3]
    raw = np.concatenate([np.round(a * 255).astype(np.uint8).T.reshape(-1), np.round(b * 255).astype(np.uint8).T.reshape(-1)])
    open(f'{folder}/light-{phase}.bin.gz', 'wb').write(gzip.compress(fold(raw.reshape(7, *dim[::-1])).tobytes(), 9, mtime=0))
    print(phase, dim, f'{len(P)} triangles, {bad.mean():.0%} inside walls, mean light {E[~bad].mean(0).round(3)}')
    return {'origin': [round(float(v), 3) for v in lo], 'size': dim}


def main(slug, only):
    folder = f'{ROOT}/public/places/{slug}'
    place = json.load(open(f'{folder}/place.json'))
    settings(slug)
    out = {'_doc': 'Written by tools/places/bake.py. Do not edit.', 'step': STEP, 'scale': SCALE, 'folded': True, **LIGHT, **({'view': SITE['view']} if SITE else {}), 'phases': {}, 'made_from': {}}
    for p in place['phases']:
        if only in (None, p['id']):
            settings(slug, p['id'])
            out['phases'][p['id']] = bake(folder, p['id'], place)
            if p['id'] in SITE.get('hours', {}):  # this phase is seen at another hour of the day
                out['phases'][p['id']]['hour'] = {'step': STEP, **LIGHT, 'view': SITE['view']}
            out['made_from'][p['id']] = json.load(open(f'{folder}/build.json'))['phases'][p['id']]['shape']
    with open(f'{folder}/light.json', 'a+', encoding='utf-8') as fh:  # phases may be baked side by side: one writes at a time
        fcntl.flock(fh, fcntl.LOCK_EX)
        fh.seek(0)
        old = fh.read()
        if only and old:
            old = json.loads(old)
            out['fine'] = old.get('fine', {})  # fine.py keeps its own note
            for k in ('phases', 'made_from'):
                out[k] = {p['id']: {**old[k], **out[k]}[p['id']] for p in place['phases'] if p['id'] in {**old[k], **out[k]}}
        fh.seek(0)
        fh.truncate()
        json.dump(out, fh, indent=1)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
