"""Surfaces for Cycles, written as formulas over CC0 scans: limestone, plaster, bare ground, and a plain one that keeps a model's own colour."""
import os

import bpy

ROOT = os.path.abspath(os.environ.get('FILM_WORK', 'film-work'))   # downloads, results and pictures; not part of the repository
SCANS = os.path.join(ROOT, 'downloads', 'scans')


def image(path, colour):
    im = bpy.data.images.load(os.path.join(ROOT, path), check_existing=True)
    im.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'
    return im


class Nodes:
    """Small helper to write shaders as formulas."""
    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        self.t = self.m.node_tree
        self.t.nodes.clear()

    def n(self, kind, inputs=None, **attrs):
        x = self.t.nodes.new(kind)
        for k, v in attrs.items():
            setattr(x, k, v)
        for k, v in (inputs or {}).items():
            s = x.inputs[k]
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, s)
            else:
                s.default_value = v
        return x

    def math(self, op, a, b=0.0, clamp=False):
        return self.n('ShaderNodeMath', {0: a, 1: b}, operation=op, use_clamp=clamp).outputs[0]

    def mix(self, f, a, b, mode='MIX'):
        x = self.n('ShaderNodeMix', data_type='RGBA', blend_type=mode)
        for s, v in ((x.inputs[0], f), (x.inputs[6], a), (x.inputs[7], b)):
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, s)
            else:
                s.default_value = v if not isinstance(v, tuple) or len(v) == 4 else (*v, 1)
        return x.outputs[2]

    def ramp(self, v, lo, hi):
        return self.n('ShaderNodeMapRange', {0: v, 1: lo, 2: hi, 3: 0., 4: 1.}, interpolation_type='SMOOTHSTEP').outputs[0]

    def noise(self, vec, scale, detail=6., rough=.55, dist=0.):
        return self.n('ShaderNodeTexNoise', {'Vector': vec, 'Scale': scale, 'Detail': detail, 'Roughness': rough, 'Distortion': dist}).outputs[0]

    def scan(self, vec, name, what, size, colour=False, shift=(0, 0, 0)):
        """A scan laid on from three sides, size metres a tile."""
        p = self.n('ShaderNodeMapping', {'Vector': vec, 'Location': shift, 'Scale': (1 / size,) * 3}).outputs[0]
        x = self.n('ShaderNodeTexImage', {'Vector': p}, projection='BOX', projection_blend=.25)
        x.image = image(os.path.join(SCANS, name, what), colour)
        return x.outputs[0]

    def finish(self, colour, rough, height, dist, strength=1.0, spec=.35):
        b = self.n('ShaderNodeBump', {'Height': height, 'Distance': dist, 'Strength': strength}).outputs[0]
        p = self.n('ShaderNodeBsdfPrincipled', {'Base Color': colour, 'Roughness': rough, 'Normal': b, 'Specular IOR Level': spec})
        o = self.n('ShaderNodeOutputMaterial')
        self.t.links.new(p.outputs[0], o.inputs[0])
        return self.m


def limestone(name='limestone', joints=True, wear=1.0):
    """Grey limestone of the Kuh-e Rahmat: cloudy beds, ochre stain, white calcite veins, dust in the hollows, rubbed edges."""
    N = Nodes(name)
    geo = N.n('ShaderNodeNewGeometry')
    P = geo.outputs['Position']
    rnd = N.n('ShaderNodeObjectInfo').outputs['Random']
    P = N.n('ShaderNodeVectorMath', {0: P, 1: N.n('ShaderNodeCombineXYZ', {0: N.math('MULTIPLY', rnd, 13.), 2: N.math('MULTIPLY', rnd, 5.)}).outputs[0]}, operation='ADD').outputs[0]
    bed = N.n('ShaderNodeMapping', {'Vector': P, 'Rotation': (.05, .09, 0), 'Scale': (.35, .35, 1.5)}).outputs[0]
    big, mid = N.noise(bed, .55, 5, .6, .8), N.noise(bed, 2.1, 7, .62, .5)
    fine_ = N.noise(P, 46., 8, .7)
    fine2 = N.noise(P, 210., 4, .7)
    a = N.scan(P, 'concrete_wall_007', 'Diffuse.jpg', 1.9, True)
    grey = N.n('ShaderNodeRGBToBW', {0: a}).outputs[0]
    c = N.mix(N.ramp(big, .36, .64), (.185, .172, .158), (.385, .345, .290))
    c = N.mix(N.math('MULTIPLY', N.ramp(mid, .52, .70), .55), c, (.300, .292, .285))
    # ochre stain, from the scan of a bedded cliff
    o = N.mix(.45, N.scan(P, 'cliff_side', 'Diffuse.jpg', 3.1, True), (.42, .27, .145))
    stain = N.math('MULTIPLY', N.ramp(N.noise(bed, .9, 6, .66, 1.2), .53, .70), .62 * wear)
    c = N.mix(stain, c, o)
    c = N.mix(.72, c, N.n('ShaderNodeCombineColor', {0: N.math('MULTIPLY', grey, 3.1), 1: N.math('MULTIPLY', grey, 3.1), 2: N.math('MULTIPLY', grey, 3.1)}).outputs[0], 'MULTIPLY')
    c = N.mix(N.math('MULTIPLY', N.ramp(fine_, .35, .75), .30), c, (.46, .43, .39))
    # veins: thin cracks healed with white calcite
    warp = N.n('ShaderNodeVectorMath', {0: P, 1: N.n('ShaderNodeVectorMath', {0: N.n('ShaderNodeTexNoise', {'Vector': P, 'Scale': 1.7, 'Detail': 6.}).outputs[1], 1: (.55, .55, .55)}, operation='MULTIPLY').outputs[0]}, operation='ADD').outputs[0]
    vor = lambda sc: N.n('ShaderNodeTexVoronoi', {'Vector': N.n('ShaderNodeMapping', {'Vector': warp, 'Scale': (sc, sc, sc * 1.6)}).outputs[0], 'Scale': 1.}, feature='DISTANCE_TO_EDGE').outputs[0]
    v1 = N.math('MULTIPLY', N.ramp(vor(.95), .009, .001), N.ramp(N.noise(P, .8, 5), .47, .60))
    v2 = N.math('MULTIPLY', N.ramp(vor(3.1), .014, .002), N.ramp(N.noise(P, 1.3, 5), .50, .64))
    vein = N.math('MAXIMUM', v1, N.math('MULTIPLY', v2, .6))
    c = N.mix(N.math('MULTIPLY', vein, .50), c, (.54, .50, .44))
    # dust and grime sit in hollows, edges are rubbed pale
    ao = N.n('ShaderNodeAmbientOcclusion', {'Distance': .07}, samples=6, only_local=True).outputs['AO']
    point = geo.outputs['Pointiness']
    c = N.mix(N.math('MULTIPLY', N.ramp(ao, .72, .25), .60), c, (.145, .118, .090))
    c = N.mix(N.math('MULTIPLY', N.ramp(point, .515, .60), .38 * wear), c, (.52, .475, .41))
    # mottling at the size of a hand, and dust thrown up from the ground
    c = N.mix(N.math('MULTIPLY', N.ramp(N.noise(P, 7.5, 9, .72, .4), .42, .66), .42), c, (.200, .180, .160))
    c = N.mix(N.math('MULTIPLY', N.ramp(N.noise(P, 13., 9, .74, .2), .54, .70), .40), c, (.47, .41, .33))
    zz = N.math('SUBTRACT', N.n('ShaderNodeSeparateXYZ', {0: geo.outputs['Position']}).outputs[2], N.n('ShaderNodeAttribute', attribute_name='stone_base').outputs['Fac'])   # height above the foot of the building
    c = N.mix(N.math('MULTIPLY', N.ramp(N.math('ADD', zz, N.math('MULTIPLY', N.noise(P, 1.4, 6), 1.6)), 1.9, .5), .55), c, (.36, .27, .175))
    # rain streaks
    st = N.noise(N.n('ShaderNodeMapping', {'Vector': P, 'Scale': (3.2, 3.2, .16)}).outputs[0], 1.6, 6, .6)
    c = N.mix(N.math('MULTIPLY', N.ramp(st, .56, .72), .30 * wear), c, (.14, .125, .115))
    h = N.math('ADD', N.math('MULTIPLY', fine_, .55), N.math('MULTIPLY', fine2, .18))
    h = N.math('ADD', h, N.math('MULTIPLY', N.scan(P, 'dry_riverbed_rock', 'Displacement.png' if os.path.exists(os.path.join(SCANS, 'dry_riverbed_rock', 'Displacement.png')) else 'Displacement.jpg', 1.1), .8 * wear))
    pit = N.ramp(N.n('ShaderNodeTexVoronoi', {'Vector': P, 'Scale': 38.}).outputs[0], .26, .08)
    h = N.math('SUBTRACT', h, N.math('MULTIPLY', N.math('MULTIPLY', pit, N.ramp(N.noise(P, 4., 4), .55, .72)), .9))
    h = N.math('SUBTRACT', h, N.math('MULTIPLY', vein, -.25))
    rough = N.n('ShaderNodeMapRange', {0: fine_, 1: .3, 2: .7, 3: .52, 4: .80}).outputs[0]
    return N.finish(c, rough, h, .0085, 1., .34)


def plaster():
    N = Nodes('plaster')
    P = N.n('ShaderNodeNewGeometry').outputs['Position']
    c = N.mix(N.ramp(N.noise(P, .5, 7, .65, .6), .35, .68), (.30, .215, .135), (.42, .325, .215))
    g = N.n('ShaderNodeRGBToBW', {0: N.scan(P, 'concrete_wall_007', 'Diffuse.jpg', 2.6, True, (.3, .7, .2))}).outputs[0]
    c = N.mix(.6, c, N.n('ShaderNodeCombineColor', {i: N.math('MULTIPLY', g, 3.2) for i in range(3)}).outputs[0], 'MULTIPLY')
    c = N.mix(N.math('MULTIPLY', N.ramp(N.noise(P, 5.5, 9, .72, .4), .42, .68), .45), c, (.24, .165, .10))
    c = N.mix(N.math('MULTIPLY', N.ramp(N.noise(P, 1.1, 8, .7, .8), .55, .68), .5), c, (.52, .42, .30))
    st = N.noise(N.n('ShaderNodeMapping', {'Vector': P, 'Scale': (2.4, 2.4, .12)}).outputs[0], 1.4, 6, .6)
    c = N.mix(N.math('MULTIPLY', N.ramp(st, .52, .72), .35), c, (.30, .22, .15))
    crack = N.math('MULTIPLY', N.ramp(N.n('ShaderNodeTexVoronoi', {'Vector': N.n('ShaderNodeVectorMath', {0: P, 1: N.n('ShaderNodeTexNoise', {'Vector': P, 'Scale': 2.2, 'Detail': 5.}).outputs[1]}, operation='ADD').outputs[0], 'Scale': 1.5}, feature='DISTANCE_TO_EDGE').outputs[0], .010, .001), N.ramp(N.noise(P, .9, 4), .50, .60))
    c = N.mix(N.math('MULTIPLY', crack, .7), c, (.09, .06, .04))
    h = N.math('ADD', N.math('MULTIPLY', N.noise(P, 3., 8, .65), 2.2), N.math('MULTIPLY', N.noise(P, 60., 6, .7), .35))
    h = N.math('SUBTRACT', h, N.math('MULTIPLY', crack, .5))
    return N.finish(c, .92, h, .035, 1., .12)


def ground():
    N = Nodes('ground')
    P = N.n('ShaderNodeNewGeometry').outputs['Position']
    c = N.mix(.35, N.scan(P, 'dry_ground_rocks', 'Diffuse.jpg', 2.4, True), (.33, .245, .165))
    c = N.mix(N.math('MULTIPLY', N.ramp(N.noise(P, .35, 5), .4, .7), .4), c, (.40, .32, .23))
    d = 'Displacement.png' if os.path.exists(os.path.join(SCANS, 'dry_ground_rocks', 'Displacement.png')) else 'Displacement.jpg'
    return N.finish(c, .95, N.scan(P, 'dry_ground_rocks', d, 2.4), .05, .9, .15)


def plain(name, colour, rough=.8):
    """The model's own flat colour, broken up a little so that it does not look like plastic."""
    N = Nodes('film_' + name)
    P = N.n('ShaderNodeNewGeometry').outputs['Position']
    dark, light = tuple(q * .72 for q in colour[:3]), tuple(min(1, q * 1.18) for q in colour[:3])
    c = N.mix(N.ramp(N.noise(P, 1.7, 8, .68, .5), .32, .68), dark, light)
    return N.finish(c, rough, N.noise(P, 34., 7, .7), .004, 1., .3)
