"""Cloth for the people of a place: garments cut flat, sewn, put on a posed body and left to fall, in Blender's cloth solver.

Needs Blender as a Python module (pip install bpy). Coordinates as in body.py.
"""
import bpy
import numpy as np


def wipe():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def thing(name, v, f, edges=()):
    m = bpy.data.meshes.new(name)
    m.from_pydata(np.asarray(v, float).tolist(), [tuple(map(int, e)) for e in edges], [tuple(int(i) for i in q) for q in f])
    m.update()
    o = bpy.data.objects.new(name, m)
    bpy.context.collection.objects.link(o)
    return o


def points(o):
    dg = bpy.context.evaluated_depsgraph_get()
    e = o.evaluated_get(dg)
    m = e.to_mesh()
    v = np.empty(len(m.vertices) * 3)
    m.vertices.foreach_get('co', v)
    e.to_mesh_clear()
    return v.reshape(-1, 3)


def fall(body_steps, body_faces, v, f, sew=(), pins=None, frames=150, move=60, mass=.35, stiff=12, bend=.6, gap=.006, selfgap=.004, pull=18, quality=7, friction=12, wait=8, log=None):
    """Drop a garment on a body. body_steps: the body's points from the first pose to the last; the body moves through
    them during `move` frames. pins: points held in place (moving with nothing). `wait` frames pass before, for the seams to close. Returns the garment's points."""
    wipe()
    sc = bpy.context.scene
    b = thing('body', body_steps[0], body_faces)
    b.shape_key_add(name='0')
    n = len(body_steps) - 1
    for i, s in enumerate(body_steps[1:], 1):
        k = b.shape_key_add(name=str(i))
        k.data.foreach_set('co', np.asarray(s, float).ravel())
        for q, val in ((i - 1, 0), (i, 1), (i + 1, 0)):
            if q <= n:
                k.value = val
                k.keyframe_insert('value', frame=wait + move * q / n)
        a = b.data.shape_keys.animation_data.action
    for layer in a.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for c in bag.fcurves:
                    for p in c.keyframe_points:
                        p.interpolation = 'LINEAR'
    b.modifiers.new('hit', 'COLLISION')
    b.collision.thickness_outer, b.collision.thickness_inner, b.collision.cloth_friction = gap, .1, friction
    g = thing('cloth', v, f, sew)
    m = g.modifiers.new('cloth', 'CLOTH')
    s, c = m.settings, m.collision_settings
    s.quality, s.mass, s.air_damping = quality, mass * .02, 1.2
    s.tension_stiffness = s.compression_stiffness = stiff
    s.shear_stiffness, s.bending_stiffness = stiff * .4, bend
    s.tension_damping = s.compression_damping = s.shear_damping = 5
    s.bending_damping = .5
    if len(sew):
        s.use_sewing_springs, s.sewing_force_max = True, pull
    if pins is not None:
        q = g.vertex_groups.new(name='pin')
        q.add([int(i) for i in pins], 1, 'ADD')
        s.vertex_group_mass = 'pin'
    c.collision_quality, c.distance_min = 3, gap * .5
    c.use_self_collision, c.self_distance_min, c.self_friction = selfgap > 0, max(selfgap, .001), 4
    m.point_cache.frame_end = frames
    sc.frame_end = frames
    for i in range(1, frames + 1):
        sc.frame_set(i)
        if log and i % 30 == 0:
            p = points(g)
            print(log, i, p.min(0).round(2), p.max(0).round(2), flush=True)
    return points(g)
