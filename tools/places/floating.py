"""Finds parts of a place that hang in the air: python3 tools/places/floating.py <slug> <phase> [how many to list]

Builds groups of triangles that touch each other (rays of 45 cm along the axes, from four points of every triangle) and lists each group that is not
joined to the land, the largest first: which element, how many triangles, and its lowest and highest corner in plan metres. It is a list to look at,
not a verdict: a slab with a gap round it or a column shaft inside a hollow base is listed too. People, plants and far shapes are left out as in bake.py.
"""
import sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

import bake

REACH = .45


def triangles(folder, phase):
    """All triangles of a phase with the element of each: bake.triangles, one element at a time."""
    read, seen = bake.glb, {}

    def once(path):
        if path not in seen:
            seen[path] = read(path)
        return seen[path]

    def only(element):
        def glb(path):
            j, rest = once(path)
            if 'model-' in path:
                scene = j['scenes'][0]
                props = [q for q in scene['extras']['props'] if q['element'] == element]
                nodes = [n for n in j['nodes'] if n['extras']['element'] == element and 'far' not in n['name'].split('|')[1:]]
                j = {**j, 'nodes': nodes, 'scenes': [{**scene, 'extras': {**scene['extras'], 'props': props}}]}
            return j, rest
        return glb

    j, _ = once(f'{folder}/model-{phase}.glb')
    parts, names = [], []
    for e in sorted({n['extras']['element'] for n in j['nodes']} | {q['element'] for q in j['scenes'][0]['extras']['props']}):
        bake.glb = only(e)
        try:
            found = bake.triangles(folder, phase, close=False)[0]
        except ValueError:  # an element without solid triangles
            continue
        parts.append(found)
        names += [e] * len(found)
    bake.glb = read
    return np.concatenate(parts), np.array(names)


def groups(tri):
    """A number for every triangle: the same for all that touch, by a shared corner or a gap of less than REACH."""
    _, corner = np.unique(np.round(tri.reshape(-1, 3) * 200).astype(np.int64), axis=0, return_inverse=True)
    corner = corner.reshape(-1, 3)
    n = corner.max() + 1
    joined = coo_matrix((np.ones(len(corner) * 2), (np.r_[corner[:, 0], corner[:, 1]], np.r_[corner[:, 1], corner[:, 2]])), (n, n))
    count, piece = connected_components(joined, directed=False)
    piece = piece[corner[:, 0]]
    bake.begin(tri)
    scene, one, two = bake.G['scene'], [], []

    def shoot(start, d):
        hit = scene.run(start.astype(np.float32), np.tile(d, (len(start), 1)), query='INTERSECT', output=1)
        return hit['primID'].reshape(-1), hit['tfar'].reshape(-1)

    middle = tri.mean(1)
    for start in [middle, *(tri[:, i] * .96 + middle * .04 for i in range(3))]:
        for d in np.vstack([np.eye(3), -np.eye(3)]).astype(np.float32):
            hit, far = shoot(start - d * .02, d)
            near = (hit >= 0) & (far < REACH)
            one.append(piece[near])
            two.append(piece[hit[near]])
            own = np.flatnonzero(near & (piece[hit] == piece))  # it met itself: once more, past that surface
            hit, far = shoot(start[own] + d * (far[own, None] + .005), d)
            near = (hit >= 0) & (far < REACH)
            one.append(piece[own][near])
            two.append(piece[hit[near]])
    one, two = np.concatenate(one), np.concatenate(two)
    return connected_components(coo_matrix((np.ones(len(one)), (one, two)), (count, count)), directed=False)[1][piece]


def main(slug, phase, most=40):
    bake.settings(slug)
    tri, names = triangles(f'{bake.ROOT}/public/places/{slug}', phase)
    group = groups(tri)
    land = np.bincount(group[names == 'land']).argmax()
    order = np.argsort(group, kind='stable')
    first = np.r_[0, np.flatnonzero(np.diff(group[order])) + 1]
    low, high = np.minimum.reduceat(tri.min(1)[order], first), np.maximum.reduceat(tri.max(1)[order], first)
    size = np.diff(np.r_[first, len(order)])
    loose = [i for i in np.argsort(-np.prod(np.maximum(high - low, .1), 1)) if group[order[first[i]]] != land]
    print(f'{phase}: {len(loose)} parts are not joined to the land')
    for i in loose[:most]:
        print(f'{names[order[first[i]]]}: {size[i]} triangles, from {low[i].round(1).tolist()} to {high[i].round(1).tolist()}')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], *map(int, sys.argv[3:4]))
