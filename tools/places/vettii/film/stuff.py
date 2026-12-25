"""Surfaces of the garden court for Cycles, written as formulas: aged marble, stucco, paint on stucco, floors and soil.

They use no photographs: marks follow what weather and use do. Splashed lime sits near water, dirt in hollows, wear on edges.
"""
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'film'))
from surfaces import Nodes  # noqa: E402


class Stuff(Nodes):
    def start(self, warp=0.):
        self.geo = self.n('ShaderNodeNewGeometry')
        self.P = self.geo.outputs['Position']
        self.x, self.y, self.z = self.n('ShaderNodeSeparateXYZ', {0: self.P}).outputs[:3]
        self.up = self.n('ShaderNodeSeparateXYZ', {0: self.geo.outputs['Normal']}).outputs[2]
        return self.P

    def part(self, f, k):
        return self.math('MULTIPLY', f, k)

    def streaks(self, wide=9., long=.55):
        return self.noise(self.n('ShaderNodeMapping', {'Vector': self.P, 'Scale': (wide, wide, long)}).outputs[0], 2.0, 7, .62)

    def cracks(self, scale, width, patchy=.9):
        w = self.n('ShaderNodeVectorMath', {0: self.P, 1: self.n('ShaderNodeVectorMath', {0: self.n('ShaderNodeTexNoise', {'Vector': self.P, 'Scale': scale * 1.6, 'Detail': 6.}).outputs[1], 1: (.6 / scale,) * 3}, operation='MULTIPLY').outputs[0]}, operation='ADD').outputs[0]
        e = self.n('ShaderNodeTexVoronoi', {'Vector': w, 'Scale': scale}, feature='DISTANCE_TO_EDGE').outputs[0]
        return self.part(self.ramp(e, width, width * .15), self.ramp(self.noise(self.P, patchy, 4), .50, .62))

    def hollow(self, reach=.04, lo=.35, hi=.85):
        """1 in corners and deep folds."""
        ao = self.n('ShaderNodeAmbientOcclusion', {'Distance': reach}, samples=8, only_local=True).outputs['AO']
        return self.ramp(ao, hi, lo)


def marble(name='marble', lime=None):
    """White marble of a garden statue after a century outdoors: warm skin, grey veins, dirt in the folds, rubbed heights."""
    N = Stuff(name)
    P = N.start()
    c = N.mix(N.ramp(N.noise(P, 5., 6, .6, .5), .35, .68), (.60, .555, .475), (.735, .70, .625))
    vein = N.ramp(N.noise(N.n('ShaderNodeMapping', {'Vector': P, 'Rotation': (.5, .3, .2), 'Scale': (3., 3., 9.)}).outputs[0], 2.2, 9, .68, 1.6), .56, .72)
    c = N.mix(N.part(vein, .30), c, (.50, .505, .50))
    c = N.mix(N.part(N.ramp(N.noise(P, 24., 7, .7), .46, .70), .42), c, (.54, .43, .29))          # the yellow skin of old marble
    c = N.mix(N.part(N.ramp(N.streaks(16., 1.2), .48, .68), .48), c, (.33, .30, .24))             # rain
    c = N.mix(N.part(N.hollow(.022, .30, .92), .62), c, (.225, .185, .135))                          # dirt in the folds
    c = N.mix(N.part(N.ramp(N.geo.outputs['Pointiness'], .52, .60), .45), c, (.86, .84, .79))
    spot = N.part(N.ramp(N.noise(P, 60., 5, .7), .62, .70), N.ramp(N.noise(P, 6., 4), .52, .66))
    c = N.mix(N.part(spot, .5), c, (.27, .26, .20))                                                    # lichen
    if lime is not None:       # hard water leaves a pale crust and a green edge
        band = N.ramp(N.math('ADD', N.math('ABSOLUTE', N.math('SUBTRACT', N.z, lime)), N.part(N.noise(P, 14., 5), .05)), .065, .02)
        c = N.mix(N.part(band, .55), c, (.23, .25, .15))
    h = N.math('ADD', N.part(N.noise(P, 90., 7, .72), .6), N.part(N.noise(P, 420., 4, .7), .25))
    pit = N.part(N.ramp(N.n('ShaderNodeTexVoronoi', {'Vector': P, 'Scale': 130.}).outputs[0], .20, .05), N.ramp(N.noise(P, 11., 4), .52, .66))
    h = N.math('SUBTRACT', h, pit)
    return N.finish(c, .55, h, .0016, 1., .4)


def stucco(name='stucco', colour=(.80, .765, .69), paint=0., low=.9):
    """White stucco, smoothed by hand: brush marks, hairline cracks, small falls that show the pink coat below, splashes at the foot."""
    N = Stuff(name)
    P = N.start()
    dark = tuple(q * .84 for q in colour)
    c = N.mix(N.ramp(N.noise(P, 2.6, 8, .62, .6), .34, .68), dark, colour)
    if paint:          # colour rubbed off the heights and grown patchy
        worn = N.math('ADD', N.part(N.ramp(N.noise(P, 26., 8, .7), .54, .68), .75), N.part(N.ramp(N.geo.outputs['Pointiness'], .53, .62), .55), True)
        c = N.mix(N.part(worn, paint), c, (.74, .70, .62))
    c = N.mix(N.part(N.ramp(N.streaks(11., .32), .45, .68), .55), c, tuple(q * .60 for q in colour))
    c = N.mix(N.part(N.ramp(N.noise(P, 19., 8, .72, .3), .48, .70), .34), c, (.66, .57, .43))
    c = N.mix(N.part(N.hollow(.03, .32, .92), .58), c, (.24, .19, .135))
    crack = N.cracks(1.7, .0042)
    fine_ = N.cracks(7., .010, 1.9)
    c = N.mix(N.part(N.math('MAXIMUM', crack, N.part(fine_, .40)), .62), c, (.17, .13, .095))
    # small falls
    q = N.noise(P, 5.2, 8, .66, .4)
    fall = N.ramp(q, .705, .720)
    foot = N.ramp(N.math('ADD', N.z, N.part(N.noise(P, 9., 6), .7)), low * .85, .30)
    fall2 = N.part(N.ramp(q, .610, .625), N.ramp(N.z, .75, .30))
    fall = N.math('MAXIMUM', fall, fall2)
    rim = N.math('MAXIMUM', N.ramp(q, .68, .71), N.part(N.ramp(q, .585, .615), N.ramp(N.z, .75, .30)))
    c = N.mix(N.part(rim, .35), c, (.86, .83, .76))
    c = N.mix(N.part(fall, .92), c, N.mix(N.ramp(N.noise(P, 70., 6, .7), .4, .62), (.42, .26, .19), (.58, .42, .32)))
    c = N.mix(N.part(foot, .50), c, (.40, .30, .21))                                                  # splashed earth
    h = N.math('ADD', N.part(N.noise(P, 7., 6, .6), 1.6), N.part(N.noise(N.n('ShaderNodeMapping', {'Vector': P, 'Scale': (1., 1., 7.)}).outputs[0], 24., 5, .65), .35))
    h = N.math('ADD', h, N.part(N.noise(P, 170., 5, .7), .22))
    h = N.math('SUBTRACT', h, N.part(N.math('MAXIMUM', crack, N.part(fine_, .4)), .7))
    h = N.math('SUBTRACT', h, N.part(fall, .9))
    return N.finish(c, .74, h, .0040, 1., .28)


def floor():
    """The covered walk: a dark mass of crushed lava in mortar with rows of small white marble pieces (Mau 1896, p. 31)."""
    N = Stuff('floor')
    P = N.start()
    grit = N.n('ShaderNodeTexVoronoi', {'Vector': P, 'Scale': 95.})
    tone = N.n('ShaderNodeSeparateColor', {0: grit.outputs['Color']}).outputs[0]
    c = N.mix(N.ramp(N.noise(P, 1.3, 7, .6, .4), .35, .66), (.070, .060, .058), (.118, .098, .090))
    c = N.mix(N.part(N.ramp(tone, .62, .95), .55), c, (.21, .175, .155))
    c = N.mix(N.part(N.ramp(tone, .20, .02), .6), c, (.030, .027, .028))
    c = N.mix(N.part(N.ramp(tone, .90, .93), .55), c, (.30, .135, .085))                                  # crumbs of tile
    # rows of white pieces, a little uneven
    step = .125
    jig = N.n('ShaderNodeSeparateXYZ', {0: N.n('ShaderNodeVectorMath', {0: N.n('ShaderNodeTexNoise', {'Vector': P, 'Scale': 5.}).outputs[1], 1: (.030, .030, 0)}, operation='MULTIPLY').outputs[0]}).outputs
    u = N.math('SUBTRACT', N.math('FRACT', N.math('DIVIDE', N.math('ADD', N.x, jig[0]), step)), .5)
    v = N.math('SUBTRACT', N.math('FRACT', N.math('DIVIDE', N.math('ADD', N.y, jig[1]), step)), .5)
    cell = N.n('ShaderNodeCombineXYZ', {0: N.math('FLOOR', N.math('DIVIDE', N.math('ADD', N.x, jig[0]), step)), 1: N.math('FLOOR', N.math('DIVIDE', N.math('ADD', N.y, jig[1]), step))}).outputs[0]
    rnd = N.n('ShaderNodeTexWhiteNoise', {'Vector': cell}, noise_dimensions='3D')
    one, two, three = N.n('ShaderNodeSeparateColor', {0: rnd.outputs['Color']}).outputs[:3]
    d = N.math('MAXIMUM', N.math('ABSOLUTE', u), N.math('ABSOLUTE', v))
    d = N.math('ADD', d, N.part(N.noise(P, 60., 3), .035))
    big = N.math('ADD', .080, N.part(one, .028))
    white = N.math('LESS_THAN', d, big)
    white = N.part(white, N.math('GREATER_THAN', two, .045))         # some are lost
    lost = N.part(N.math('LESS_THAN', d, big), N.math('LESS_THAN', two, .045))
    c = N.mix(white, c, N.mix(three, (.56, .52, .45), (.76, .73, .66)))
    c = N.mix(lost, c, (.035, .030, .028))
    # dust, thickest along the wall and the step; a path rubbed smooth down the middle
    dust = N.part(N.ramp(N.noise(P, 2.1, 8, .68, .4), .42, .74), .34)
    edge = N.math('MAXIMUM', N.ramp(N.x, -21.75, -22.38), N.ramp(N.x, -19.65, -19.27))
    c = N.mix(N.math('ADD', dust, N.part(edge, .28), True), c, (.36, .285, .205))
    crack = N.cracks(1.1, .004, .7)
    c = N.mix(N.part(crack, .8), c, (.02, .018, .016))
    h = N.math('ADD', N.part(tone, .30), N.part(N.noise(P, 120., 5, .7), .35))
    h = N.math('ADD', h, N.part(white, .40))
    h = N.math('SUBTRACT', h, N.math('ADD', lost, crack))
    return N.finish(c, .50, h, .0016, 1., .45)


def signinum(ornament=True):
    """The step and the gutter: crushed tile in lime under a thin rose coat; on the step small white stones in a pattern."""
    N = Stuff('signinum' if ornament else 'gutter')
    P = N.start()
    c = N.mix(N.ramp(N.noise(P, 1.9, 8, .62, .5), .33, .68), (.36, .150, .105), (.47, .225, .160))
    grit = N.n('ShaderNodeSeparateColor', {0: N.n('ShaderNodeTexVoronoi', {'Vector': P, 'Scale': 120.}).outputs['Color']}).outputs[0]
    bare = N.ramp(N.noise(P, 4.6, 8, .68, .3), .52, .62)
    under = N.mix(N.ramp(grit, .3, .8), (.42, .29, .215), (.56, .43, .34))
    under = N.mix(N.math('GREATER_THAN', grit, .84), under, (.38, .135, .080))
    c = N.mix(N.part(bare, .75), c, under)
    h = N.math('ADD', N.part(N.noise(P, 90., 6, .7), .4), N.part(grit, .2))
    if ornament:        # a running row of lozenges, 0.21 m each; the report names the ornaments but does not draw them
        L = .21
        u = N.math('SUBTRACT', N.math('FRACT', N.math('DIVIDE', N.y, L)), .5)
        v = N.math('DIVIDE', N.math('SUBTRACT', N.x, -18.935), L)
        r = N.math('ADD', N.math('ABSOLUTE', u), N.math('ABSOLUTE', v))
        line = N.math('LESS_THAN', N.math('ABSOLUTE', N.math('SUBTRACT', r, .5)), .042)
        dot = N.math('LESS_THAN', r, .075)
        side = N.math('LESS_THAN', N.math('ABSOLUTE', N.math('SUBTRACT', N.math('ABSOLUTE', v), .86)), .030)
        k = 1 / .0155                     # the single stones
        q = [N.math('SUBTRACT', N.math('FRACT', N.math('MULTIPLY', N.math(op, N.x, N.y), k * .7071)), .5) for op in ('ADD', 'SUBTRACT')]
        s = [N.math('SUBTRACT', N.math('FRACT', N.math('MULTIPLY', w, k)), .5) for w in (N.x, N.y)]
        gap = lambda e: N.math('LESS_THAN', N.math('ADD', N.math('MAXIMUM', N.math('ABSOLUTE', e[0]), N.math('ABSOLUTE', e[1])), N.part(N.noise(P, 150., 2), .10)), .44)
        stone = N.math('MAXIMUM', N.part(N.math('MAXIMUM', line, dot), gap(q)), N.part(side, gap(s)))
        stone = N.part(stone, N.math('SUBTRACT', 1., N.ramp(N.noise(P, 7., 5), .60, .64)))
        c = N.mix(stone, c, N.mix(N.ramp(N.noise(P, 60., 3), .35, .65), (.55, .50, .43), (.76, .72, .65)))
        h = N.math('ADD', h, N.part(stone, .5))
    c = N.mix(N.part(N.ramp(N.noise(P, 2.7, 8, .7, .4), .46, .74), .42), c, (.35, .275, .195))
    c = N.mix(N.part(N.hollow(.06, .35, .92), .6), c, (.15, .115, .080))
    if not ornament:      # damp and green where the water runs
        c = N.mix(N.part(N.ramp(N.math('ADD', N.z, N.part(N.noise(P, 8., 6), .10)), -.02, -.10), .62), c, (.100, .092, .058))
    crack = N.cracks(1.7, .005, .8)
    c = N.mix(N.part(crack, .75), c, (.07, .045, .035))
    h = N.math('SUBTRACT', h, crack)
    return N.finish(c, .72, h, .0022, 1., .30)


def soil():
    """Trodden earth of the paths, with crumbs and small stones."""
    N = Stuff('soil')
    P = N.start()
    c = N.mix(N.ramp(N.noise(P, 1.7, 8, .65, .5), .33, .68), (.245, .165, .100), (.385, .285, .185))
    g = N.n('ShaderNodeTexVoronoi', {'Vector': P, 'Scale': 46.})
    tone = N.n('ShaderNodeSeparateColor', {0: g.outputs['Color']}).outputs[0]
    peb = N.part(N.ramp(g.outputs[0], .42, .30), N.math('GREATER_THAN', tone, .70))
    c = N.mix(N.part(peb, .8), c, N.mix(N.ramp(tone, .72, 1.), (.30, .26, .215), (.55, .49, .41)))
    c = N.mix(N.part(N.ramp(N.noise(P, 34., 7, .72), .50, .72), .45), c, (.165, .110, .066))
    h = N.math('ADD', N.part(N.noise(P, 9., 8, .70), 2.2), N.part(N.noise(P, 75., 6, .72), .55))
    h = N.math('ADD', h, N.part(peb, .55))
    return N.finish(c, .95, h, .0100, 1., .12)


def fresco(im, uv='UVMap'):
    """The photographed wall, as it is in the walk, with the slight waves of a plastered wall and dust at its foot."""
    N = Stuff('fresco')
    P = N.start()
    t = N.n('ShaderNodeTexImage', {'Vector': N.n('ShaderNodeUVMap', uv_map=uv).outputs[0]}, interpolation='Cubic')
    t.image = im
    c = t.outputs[0]
    low = N.ramp(N.math('ADD', N.z, N.part(N.noise(P, 5., 6), .5)), .55, .20)
    c = N.mix(N.part(low, .42), c, (.30, .235, .165))
    c = N.mix(N.part(N.ramp(N.streaks(5., .22), .55, .74), .16), c, (.42, .36, .28))
    h = N.math('ADD', N.part(N.noise(P, 3.2, 7, .60), 3.), N.part(N.noise(P, 120., 5, .7), .16))
    return N.finish(c, .52, h, .0035, 1., .34)


def bronze(name='bronze'):
    """Bronze that is wiped now and then: brown and dull, bright on the heights, green in the folds and under the drip of the jet."""
    N = Stuff(name)
    P = N.start()
    c = N.mix(N.ramp(N.noise(P, 7., 6, .6, .5), .34, .68), (.105, .062, .030), (.190, .112, .050))
    c = N.mix(N.part(N.ramp(N.geo.outputs['Pointiness'], .515, .60), .75), c, (.46, .285, .115))
    c = N.mix(N.part(N.hollow(.020, .30, .92), .70), c, (.060, .085, .062))
    c = N.mix(N.part(N.ramp(N.streaks(18., 1.2), .56, .74), .40), c, (.13, .21, .155))
    h = N.math('ADD', N.part(N.noise(P, 120., 6, .7), .5), N.part(N.noise(P, 520., 4, .7), .2))
    return N.finish(c, .36, h, .0007, 1., .5)


def flat(colour):
    N = Nodes('flat')
    b = N.n('ShaderNodeBsdfDiffuse', {'Color': (*colour, 1)})
    N.t.links.new(b.outputs[0], N.n('ShaderNodeOutputMaterial').inputs[0])
    return N.m
