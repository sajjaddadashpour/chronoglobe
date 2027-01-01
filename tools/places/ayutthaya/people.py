"""The people of Ayutthaya, made with workshop.py.

    python3.13 tools/places/ayutthaya/people.py [name ... | pack]    # writes people.glb, people-colour.webp, people-form.webp

The first sixteen are used in 1324, 1685 and 1767. Simon de La Loubere, who was in Siam in 1687-88, says that men and women wrapped one painted cloth round
the hips, went barefoot and bareheaded, and cut their hair so short that it reached only the top of the ears; officials wore a white muslin
shirt and a high white pointed hat on days of state; women could lay a cloth over the breast and shoulders. For 1324 nothing is described:
the same cloth is our guess. Monks go in yellow-brown, one shoulder bare.
The last four are people of today, none of them a real person.
Guesses: heights, skin, every colour and pattern, and what they carry. Faces are nobody's portrait, also that of the ambassador.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import workshop as W  # noqa: E402

P0, BASE, FLAT, UPR, CUP, DOWN = W.P0, W.BASE, W.FLAT, W.UPR, W.CUP, W.DOWN
YM, MM, OM, YF, OF = W.YM, W.MM, W.OM, W.YF, W.OF
MF = W.SKIN.format('middleage', 'female')
M, F, K = dict(BASE, sex='male', crop=1), dict(BASE, sex='female', crop=1, palm=UPR), dict(kneel=True, lean=.05, low=.10)
ROW = {'L': ((.10, .13, -.22), (.33, .33, .93)), 'R': ((.10, -.06, -.20), (.34, .07, 1.28))}
PUNT = {'L': ((.18, .04, -.10), (.36, .03, 1.52)), 'R': ((.10, -.06, -.24), (.35, -.01, 1.08))}
YOKE = {'L': DOWN['L'], 'R': ((.14, -.07, -.20), (.36, -.09, 1.40))}
PRAY = {'L': ((.06, .11, -.24), (.24, .018, 1.22)), 'R': ((.06, -.11, -.24), (.24, -.018, 1.22))}
LAP = {'L': ((.05, .10, -.26), (.24, .05, .92)), 'R': ((.05, -.10, -.26), (.25, -.05, .93))}
REST = {'L': ((.06, .10, -.25), (.30, .12, .82)), 'R': ((.06, -.10, -.25), (.30, -.12, .82))}
SELL = {'L': REST['L'], 'R': ((.10, -.10, -.23), (.40, -.10, 1.04))}
SPEAR = {'L': DOWN['L'], 'R': ((.06, -.14, -.22), (.24, -.24, 1.16))}
STAFF = {'L': ((.10, .05, -.20), (.24, -.19, 1.34)), 'R': ((.06, -.14, -.22), (.25, -.23, 1.02))}
LIFT = {'L': ((.16, .08, .06), (.36, .12, 1.72)), 'R': ((.16, -.08, .06), (.36, -.12, 1.72))}
FIST, SOFT, CALM = {'L': .9, 'R': .9}, {'L': .05, 'R': .05}, {'L': (1, 0, .1), 'R': (1, 0, .1)}
RED, INDIGO, OCHRE, GOLD, RAW = (150, 44, 38), (58, 72, 96), (188, 112, 42), (206, 164, 88), (200, 184, 150)
LEAF = ('leaf', (196, 176, 122))

PEOPLE = {
    # the market
    'seller': dict(F, **K, skin=MF, tall=1.53, age=.45, build=(.0, .25), dress='wrap', cloth=(112, 48, 46), flower=(206, 168, 108), trim=GOLD, wrap=(206, 184, 142), sash=(206, 150, 62), arms=SELL, palm={'L': (0, 0, 1), 'R': CUP['R']}, grip={'L': .2, 'R': .2}, nod=.06, turn=.1, seed=61, tan=(.72, .56, .45), face={'head/head-round': .6, 'cheek/volume-incr': .4, 'mouth/mouth-angles-up': .3, 'nose/nose-width3-incr': .3}),
    'hatted': dict(F, **K, skin=YF, tall=1.52, age=.15, build=(-.05, -.10), dress='wrap', cloth=INDIGO, band=(196, 178, 138), trim=(196, 178, 138), wrap=(176, 72, 60), sash=(228, 212, 180), hat=LEAF, arms=ROW, grip=FIST, carry='pole', reach=(.10, .42), thick=.016, stick=(150, 116, 78), blade=True, nod=.0, seed=62, tan=(.76, .60, .48), face={'head/head-oval': .6, 'eyes/scale-incr': .2, 'mouth/mouth-lowerlip-volume-incr': .4}),
    'granny': dict(F, **K, skin=OF, tall=1.46, age=.85, build=(-.25, -.30), hair=(168, 162, 156), dress='wrap', cloth=(84, 74, 66), flower=(178, 158, 118), trim=(150, 128, 92), wrap=(226, 216, 192), sash=(236, 228, 208), arms=PRAY, palm=UPR, grip=SOFT, nod=.14, seed=63, tan=(.74, .58, .47), face={'head/head-age-incr': .4, 'cheek/volume-decr': .5, 'cheek/bones-incr': .4, 'eyes/bag-incr': .4}),
    'boatman': dict(M, skin=MM, tall=1.62, age=.50, build=(.45, -.30), hair=(58, 52, 50), dress='hips', cloth=(146, 128, 98), trim=(96, 62, 48), arms=PUNT, palm=UPR, grip=FIST, carry='pole', reach=(2.4, 1.0), thick=.024, step=.10, nod=.05, seed=64, tan=(.56, .42, .33), stubble=.10, face={'head/head-triangular': .3, 'cheek/volume-decr': .5, 'nose/nose-width3-incr': .4}),
    'porter': dict(M, skin=YM, tall=1.60, age=.25, build=(.50, -.20), dress='hips', cloth=INDIGO, trim=(188, 168, 126), arms=YOKE, palm={'L': (1, 0, .1), 'R': (0, 0, 1)}, grip={'L': .4, 'R': .8}, carry='yoke', step=.08, seed=65, tan=(.60, .45, .35), face={'head/head-square': .4, 'nose/nose-width3-incr': .5, 'mouth/mouth-lowerlip-volume-incr': .4}),
    'resting': dict(M, **K, skin=OM, tall=1.58, age=.75, build=(-.10, -.10), hair=(140, 134, 128), dress='wrap', cloth=(128, 92, 62), band=(206, 184, 138), trim=(176, 148, 100), arms=REST, palm={'L': (0, 0, 1), 'R': (0, 0, 1)}, nod=.0, turn=-.15, seed=66, tan=(.64, .50, .40), stubble=.10, face={'head/head-oval': .3, 'head/head-age-incr': .3, 'mouth/mouth-angles-up': .3, 'eyes/bag-incr': .3}),
    # the king's river
    'oarsman': dict(M, **K, skin=YM, tall=1.65, age=.20, build=(.60, -.10), dress='sewn', sarong=True, top=RED, cloth=RED, trim=GOLD, sleeve=.32, shirt=.52, arms=ROW, palm=UPR, grip=FIST, carry='pole', reach=(.10, .40), thick=.016, stick=(196, 150, 66), blade=True, nod=-.05, seed=67, tan=(.62, .47, .37), face={'head/head-rectangular': .4, 'nose/nose-width3-incr': .4, 'chin/chin-width-incr': .3}),
    'envoy': dict(M, skin=MM, tall=1.66, age=.55, build=(.0, .25), hair=(52, 46, 44), dress='sewn', sarong=True, low=.22, folds=6, top=(238, 232, 216), cloth=(126, 42, 44), flower=GOLD, trim=GOLD, sleeve=.72, shirt=.50, hat=('tall', (240, 234, 218)), arms={'L': ((-.02, .10, -.28), (.10, .24, .95)), 'R': ((.05, -.10, -.25), (.28, -.13, 1.10))}, palm={'L': (1, 0, .1), 'R': (0, 1, .4)}, grip={'L': .35, 'R': .4}, nod=.0, seed=68, tan=(.72, .57, .46), stubble=.03, face={'head/head-oval': .5, 'cheek/bones-incr': .4, 'mouth/mouth-angles-up': .15, 'eyes/bag-incr': .3}),
    'soldier': dict(M, skin=YM, tall=1.66, age=.30, build=(.50, -.05), dress='hips', cloth=RED, trim=(208, 186, 138), arms=SPEAR, palm={'L': (1, 0, .1), 'R': (0, 0, 1)}, grip={'L': .35, 'R': .9}, carry='pike', step=.05, nod=-.03, seed=69, tan=(.60, .46, .36), face={'head/head-square': .5, 'chin/chin-prominent-incr': .3, 'nose/nose-width3-incr': .4}),
    # the temple
    'monk': dict(M, crop=0, skin=MM, tall=1.64, age=.45, build=(.0, .0), dress='wrap', low=.17, folds=6, cloth=OCHRE, trim=(168, 96, 34), shoulder=True, over=.004, sash=(198, 120, 46), wide=.150, arms=LAP, palm=CUP, carry='bowl', nod=.05, seed=70, tan=(.70, .55, .44), stubble=0, face={'head/head-round': .4, 'nose/nose-width3-incr': .4, 'mouth/mouth-lowerlip-volume-incr': .4}),
    'monksit': dict(M, **K, crop=0, skin=OM, tall=1.60, age=.85, build=(-.30, -.30), hair=(150, 144, 138), dress='wrap', cloth=(178, 102, 38), trim=(160, 88, 32), shoulder=True, over=.004, sash=(188, 110, 42), wide=.150, arms=PRAY, palm=UPR, grip=SOFT, nod=.12, seed=71, tan=(.68, .54, .44), stubble=0, face={'head/head-oval': .4, 'head/head-age-incr': .5, 'cheek/volume-decr': .5, 'ears/scale-incr': .4}),
    # the makers of 1324, and the last spring
    'carrier': dict(M, skin=YM, tall=1.61, age=.15, build=(.45, -.30), dress='hips', cloth=RAW, trim=(128, 60, 44), arms=W.HOLD, palm=CUP, grip={'L': .35, 'R': .35}, carry='basket', step=.08, lean=.03, seed=72, tan=(.58, .44, .34), face={'head/head-oval': .5, 'nose/nose-width2-incr': .4}),
    'plasterer': dict(M, skin=MM, tall=1.60, age=.55, build=(.25, -.10), hair=(84, 78, 74), dress='hips', cloth=(168, 146, 110), trim=(104, 78, 60), arms=W.CARVE2, palm=UPR, grip={'L': .7, 'R': .8}, carry='brush', step=.05, nod=-.10, seed=73, tan=(.62, .48, .38), stubble=.1, face={'head/head-rectangular': .4, 'nose/nose-width3-incr': .5, 'eyes/bag-incr': .3}),
    'mother': dict(F, skin=MF, tall=1.53, age=.35, build=(-.15, -.20), dress='wrap', low=.16, cloth=(74, 62, 66), band=(168, 148, 112), trim=(168, 148, 112), wrap=(190, 172, 136), sash=(206, 192, 162), arms=LAP, palm=CUP, grip={'L': .35, 'R': .35}, carry='bundle', nod=.10, step=.04, seed=74, tan=(.72, .56, .46), face={'head/head-oval': .5, 'cheek/volume-decr': .3, 'mouth/mouth-angles-down': .2}),
    'child': dict(M, skin=YM, tall=1.16, age=-.60, build=(-.10, -.10), dress='hips', cloth=(160, 84, 58), trim=(206, 182, 134), arms=DOWN, palm=CALM, nod=-.10, seed=75, tan=(.68, .53, .42), stubble=0, face={'head/head-round': .8, 'eyes/scale-incr': .4}),
    'leaving': dict(M, skin=MM, tall=1.63, age=.45, build=(.10, -.35), dress='wrap', low=.24, cloth=(104, 88, 72), trim=(150, 126, 90), shoulder=True, over=.002, sash=(184, 168, 136), wide=.060, arms=DOWN, palm=CALM, nod=.16, turn=.3, step=.06, seed=76, tan=(.63, .49, .39), stubble=.12, face={'head/head-rectangular': .4, 'cheek/volume-decr': .5, 'eyes/bag-incr': .3, 'mouth/mouth-angles-down': .2}),
    # today
    'helper': dict(M, skin=MM, tall=1.68, age=.40, build=(.10, .15), crop=.8, dress='sewn', top=(240, 238, 232), cloth=(52, 54, 62), sleeve=.42, leg=.07, arms=LIFT, palm=FLAT, grip={'L': .7, 'R': .7}, nod=-.30, step=.05, seed=81, tan=(.72, .56, .45), stubble=.05, face={'head/head-round': .4, 'nose/nose-width3-incr': .3}),
    'pilgrim': dict(F, **K, skin=MF, tall=1.56, age=.45, build=(.0, .15), crop=None, dress='sewn', sarong=True, top=(232, 214, 200), cloth=(96, 66, 110), band=(206, 164, 90), trim=(206, 164, 90), sleeve=.60, shirt=.50, arms=PRAY, palm=UPR, grip={'L': .1, 'R': .1}, carry='incense', knot=.8, knot_at=(-.075, 0, .045), nod=.10, seed=82, tan=(.80, .64, .54), face={'head/head-round': .4, 'cheek/volume-incr': .3}),
    'visitor': dict(F, skin=YF, tall=1.62, age=.15, build=(.0, -.15), crop=None, dress='sewn', top=(196, 214, 222), cloth=(74, 84, 108), sleeve=.45, leg=.10, arms={'L': DOWN['L'], 'R': ((.05, -.10, -.25), (.26, -.10, 1.10))}, palm={'L': (1, 0, .1), 'R': (0, 1, .4)}, grip={'L': .3, 'R': .45}, knot=.8, knot_at=(-.085, 0, .02), nod=-.06, turn=.1, step=.03, seed=83, tan=(.84, .70, .60), face={'head/head-oval': .5, 'eyes/scale-incr': .2}),
    'pupil': dict(M, skin=YM, tall=1.28, age=-.45, build=(-.10, .0), crop=.9, dress='sewn', top=(242, 240, 236), cloth=(54, 66, 110), sleeve=.42, leg=.30, arms=PRAY, palm=UPR, grip=SOFT, nod=.04, seed=84, tan=(.76, .60, .49), stubble=0, face={'head/head-round': .7, 'eyes/scale-incr': .3}),
}
P0.PEOPLE = W.PEOPLE = PEOPLE
P0.LOW.update(shirt=2300, trousers=1900, hat=420, shoes=500)
P0.WORK = W.WORK = os.path.join(os.environ.get('PEOPLE_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places'), 'people-ayutthaya-river')

if __name__ == '__main__':
    P0.main(sys.argv[1:])
