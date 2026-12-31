#!/usr/bin/env python3
"""Pictures of the people of a place, alone in plain light, before they go into the walk. Faults show here first.

    python3.13 tools/places/look.py vettii out/ host guest          # whole, from three sides (drapes the clothes, or reads them from the cache)
    python3.13 tools/places/look.py vettii out/ host guest --head   # only the head and hair, in seconds
"""
import importlib.util
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))


def scene(parts, mid, away, lens, size, angles, out):
    P.wipe()
    sc = bpy.context.scene
    for i, p in enumerate(parts):
        P.full(i, {k: v for k, v in p.items() if k != 'kind'})  # 'kind' glows, for the viewer's sake
    sc.render.engine, sc.cycles.samples, sc.cycles.use_denoising = 'CYCLES', 12, True
    w = sc.world = bpy.data.worlds.new('w')
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.75, .8, .9, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = .6
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sun.data.energy, sun.data.angle = 3, .1
    sun.rotation_euler = Vector((-.8, -.5, -.8)).to_track_quat('-Z', 'Y').to_euler()
    cam = sc.camera = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    cam.data.lens = lens
    for o in (sun, cam):
        sc.collection.objects.link(o)
    sc.render.resolution_x, sc.render.resolution_y = size
    sheet = Image.new('RGB', (size[0] * len(angles), size[1]))
    for i, a in enumerate(angles):
        cam.location = Vector(mid) + Vector((np.cos(a), np.sin(a), .08)) * away
        cam.rotation_euler = (Vector(mid) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = out + '.part.png'
        bpy.ops.render.render(write_still=True)
        sheet.paste(Image.open(sc.render.filepath).convert('RGB'), (i * size[0], 0))
        os.remove(sc.render.filepath)
    sheet.save(out, quality=88)
    print(out)


if __name__ == '__main__':
    head, crew = '--head' in sys.argv, next((a[7:] or 'treasury' for a in sys.argv if a.startswith('--crew')), None)  # --crew=mill: the company of mill_people.py
    place, out, *names = [a for a in sys.argv[1:] if not a.startswith('--')]
    sys.path.insert(0, HERE)
    spec = importlib.util.spec_from_file_location('people_here', os.path.join(HERE, place, f'{crew}_people.py' if crew else 'people.py'))
    M = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(M)
    P = getattr(M, 'T', M)  # the tools of Persepolis, which every people.py stands on
    U = getattr(M, 'U', M)
    os.makedirs(out, exist_ok=True)
    os.makedirs(P.WORK, exist_ok=True)
    for n in names or P.PEOPLE:
        who = P.PEOPLE[n]
        if head:
            b = U.make_body(who)
            end = P.pose(b, who, 1.)
            (eye, k), parts = U.head_of(end, b, end.posed(), who)
            scene(parts, P.follow_head(end, b, np.array([[eye[0] - .07, 0, eye[2] - .02]]))[0], 1.05, 85, (560, 560), (.45, 1.6, 3.5), os.path.join(out, f'head-{n}.jpg'))
        else:
            scene(P.build(n, who), (0, 0, .87), 3.2, 60, (460, 900), (.45, 1.6, 3.5), os.path.join(out, f'{n}.jpg'))
