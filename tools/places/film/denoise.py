"""Take the speckle out of a stored light picture with the denoiser that comes with Blender. Baking itself never does this."""
import os

import bpy
import numpy as np


def denoise(px, size, folder):
    """px: size x size x 4 floats, rows from the bottom as Blender keeps them. Returns the same shape."""
    S = bpy.context.scene
    im = bpy.data.images.new('noisy', size, size, float_buffer=True)
    im.pixels.foreach_set(px.astype(np.float32).ravel()); im.update()
    t = bpy.data.node_groups.new('denoise', 'CompositorNodeTree')
    t.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    a, d, o = (t.nodes.new(k) for k in ('CompositorNodeImage', 'CompositorNodeDenoise', 'NodeGroupOutput'))
    a.image = im
    t.links.new(a.outputs['Image'], d.inputs['Image']); t.links.new(d.outputs['Image'], o.inputs[0])
    r, f = S.render, S.render.image_settings
    was = (S.compositing_node_group, r.use_compositing, r.resolution_x, r.resolution_y, r.filepath, f.file_format, f.color_mode, f.color_depth)
    hidden = [q for q in bpy.data.objects if not q.hide_render]
    samples = S.cycles.samples if S.render.engine == 'CYCLES' else None
    for q in hidden:
        q.hide_render = True
    if samples:
        S.cycles.samples = 1
    path = os.path.join(folder, 'denoised.exr')
    S.compositing_node_group, r.use_compositing, r.resolution_x, r.resolution_y, r.resolution_percentage, r.filepath = t, True, size, size, 100, path
    f.file_format, f.color_mode, f.color_depth = 'OPEN_EXR', 'RGB', '32'
    bpy.ops.render.render(write_still=True)
    S.compositing_node_group, r.use_compositing, r.resolution_x, r.resolution_y, r.filepath, f.file_format, f.color_mode, f.color_depth = was
    for q in hidden:
        q.hide_render = False
    if samples:
        S.cycles.samples = samples
    back = bpy.data.images.load(path); back.colorspace_settings.name = 'Non-Color'
    out = np.empty(size * size * 4, np.float32); back.pixels.foreach_get(out)
    bpy.data.images.remove(back); bpy.data.images.remove(im); bpy.data.node_groups.remove(t); os.remove(path)
    return out.reshape(size, size, 4)
