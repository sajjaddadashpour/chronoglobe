"""The companies of the other three dates of Angkor Wat, made with the workshop of people.py.

    python3.13 tools/places/angkor-wat/crowd.py builders|court|now [name ... | pack]    # writes crew-<company>.glb, -colour.webp, -form.webp

builders, about 1130. Nobody wrote down who raised the temple. That they went barefoot in a hip cloth follows the carved walls and Zhou
Daguan (1296). Their number, tools, ages and faces are ours.
court, 1577. The queen mother says in her inscription that she cut off her topknot. That she wears white and that the monks go in ochre with one
shoulder bare is our choice after later custom in Cambodia. No portrait of her is known.
now. Ordinary people of today, none of them a real person: workers in helmets, a gardener with a checked scarf (krama), pilgrims and visitors.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import importlib.util  # noqa: E402

spec = importlib.util.spec_from_file_location('khmer', os.path.join(HERE, 'people.py'))
W = importlib.util.module_from_spec(spec)
spec.loader.exec_module(W)
P0, BASE, FLAT, UPR, CUP, DOWN = W.P0, W.BASE, W.FLAT, W.UPR, W.CUP, W.DOWN
YM, MM, OM, YF, OF = W.YM, W.MM, W.OM, W.YF, W.OF
MF = W.SKIN.format('middleage', 'female')
PULL_R = {'L': ((.20, -.02, -.20), (.50, -.17, .98)), 'R': ((.02, -.08, -.27), (.14, -.20, .93))}
PULL_L = {'L': ((.02, .08, -.27), (.14, .20, .93)), 'R': ((.20, .02, -.20), (.50, .17, .98))}
PUSH = {'L': ((.10, .12, -.22), (.42, .36, 1.16)), 'R': ((.10, -.12, -.22), (.42, -.36, 1.16))}
PRY = {'L': ((.17, .06, -.20), (.44, .02, 1.02)), 'R': ((.08, -.10, -.25), (.24, -.03, 1.16))}
PUNT = {'L': ((.18, .04, -.10), (.36, .03, 1.52)), 'R': ((.10, -.06, -.24), (.35, -.01, 1.08))}
YOKE = {'L': DOWN['L'], 'R': ((.14, -.07, -.20), (.36, -.09, 1.40))}
POINT = {'L': ((-.02, .10, -.27), (.10, .27, .92)), 'R': ((.18, -.10, -.14), (.52, -.16, 1.33))}
PRAY = {'L': ((.06, .11, -.24), (.24, .018, 1.22)), 'R': ((.06, -.11, -.24), (.24, -.018, 1.22))}
LAP = {'L': ((.05, .10, -.26), (.24, .05, .92)), 'R': ((.05, -.10, -.26), (.25, -.05, .93))}
BRUSH = W.CARVE2
SWEEP = {'L': ((.10, .10, -.25), (.36, .06, .92)), 'R': ((.14, -.09, -.19), (.33, -.06, 1.26))}
CALM = {'L': (1, 0, .1), 'R': (1, 0, .1)}
IN = UPR  # the thumb side of the hand up
FIST = {'L': .9, 'R': .9}
RAW, RUSSET, INDIGO, OCHRE = (196, 178, 142), (128, 72, 52), (74, 84, 100), (196, 112, 38)

COMPANIES = {
    'builders': {
        'hauler': dict(BASE, sex='male', skin=YM, tall=1.63, age=.20, build=(.70, -.10), dress='hips', cloth=RAW, trim=(120, 60, 44), arms=PULL_R, palm=IN, grip=FIST, lean=.22, step=.22, nod=-.40, seed=21, tan=(.58, .43, .34), knot=.95, face={'head/head-square': .4, 'nose/nose-width3-incr': .5, 'mouth/mouth-lowerlip-volume-incr': .4}),
        'haulerb': dict(BASE, sex='male', skin=MM, tall=1.60, age=.45, build=(.55, .05), hair=(44, 38, 36), dress='hips', cloth=RUSSET, trim=(196, 172, 126), arms=PULL_L, palm=IN, grip=FIST, lean=.20, step=-.21, nod=-.36, seed=22, tan=(.62, .47, .37), knot=.85, recede=.018, stubble=.10, face={'head/head-rectangular': .5, 'cheek/volume-decr': .4, 'nose/nose-width3-incr': .4}),
        'lever': dict(BASE, sex='male', skin=MM, tall=1.66, age=.40, build=(.60, .10), dress='hips', cloth=INDIGO, trim=(190, 160, 110), arms=PRY, palm=IN, grip=FIST, carry='pole', reach=(.62, 1.05), thick=.030, lean=.08, step=.12, nod=.12, seed=23, tan=(.60, .45, .35), knot=.9, face={'head/head-round': .4, 'chin/chin-width-incr': .4, 'nose/nose-volume-incr': .3}),
        'rubber': dict(BASE, sex='male', skin=YM, tall=1.61, age=.10, build=(.45, -.25), dress='hips', cloth=(176, 150, 108), trim=(92, 70, 58), arms=PUSH, palm=IN, grip=FIST, lean=.05, step=.13, nod=.14, seed=24, tan=(.63, .48, .38), knot=1.0, face={'head/head-oval': .5, 'nose/nose-width2-incr': .4, 'mouth/mouth-cupidsbow-incr': .3}),
        'yoke': dict(BASE, sex='female', skin=MF, tall=1.51, age=.40, build=(.30, -.15), hair=(40, 34, 32), dress='wrap', low=.24, cloth=(104, 72, 58), band=(186, 160, 116), trim=(170, 140, 96), wrap=(188, 164, 122), sash=(142, 96, 66), arms=YOKE, palm={'L': (1, 0, .1), 'R': (0, 0, 1)}, grip={'L': .4, 'R': .8}, carry='yoke', step=.07, seed=25, tan=(.66, .50, .40), knot=.95, face={'head/head-round': .4, 'cheek/bones-incr': .5, 'nose/nose-width3-incr': .3}),
        'raftman': dict(BASE, sex='male', skin=MM, tall=1.62, age=.55, build=(.40, -.40), hair=(70, 62, 58), dress='hips', cloth=(150, 134, 104), trim=(90, 60, 48), arms=PUNT, palm=IN, grip=FIST, carry='pole', reach=(2.6, 1.05), thick=.026, step=.10, nod=.05, seed=26, tan=(.55, .41, .32), knot=.8, recede=.02, stubble=.10, face={'head/head-triangular': .3, 'cheek/volume-decr': .5, 'eyes/bag-incr': .4}),
        'hewer': dict(BASE, sex='male', skin=YM, tall=1.60, age=.25, build=(.35, -.10), dress='hips', kneel=True, lean=.10, cloth=(166, 142, 108), trim=(122, 56, 42), arms=W.CARVE2, palm=UPR, grip={'L': .85, 'R': .85}, carry='tools', nod=.20, seed=27, tan=(.62, .47, .37), knot=.95, face={'head/head-square': .4, 'nose/nose-width3-incr': .6, 'chin/chin-prominent-incr': .3}),
        'foreman': dict(BASE, sex='male', skin=OM, tall=1.65, age=.70, build=(.05, .20), hair=(128, 120, 114), dress='wrap', low=.26, folds=6, cloth=(206, 194, 166), band=(120, 52, 44), trim=(148, 60, 46), shoulder=True, end=.42, sash=(170, 146, 104), arms=POINT, palm={'L': (1, 0, .1), 'R': (0, 1, .2)}, grip={'L': .35, 'R': .55}, turn=.05, seed=28, tan=(.70, .55, .45), knot=.82, tight=1.2, recede=.022, stubble=.06, face={'head/head-oval': .3, 'head/head-age-incr': .3, 'eyes/bag-incr': .4, 'nose/nose-width3-incr': .4}),
    },
    'court': {
        'sujata': dict(BASE, sex='female', skin=OF, tall=1.54, age=.62, build=(-.15, -.10), hair=(104, 98, 96), crop=.45, dress='wrap', low=.05, folds=6, cloth=(236, 230, 216), trim=(222, 208, 176), wrap=(234, 228, 214), sash=(240, 234, 220), wide=.105, arms=W.OFFER, palm=CUP, grip={'L': .15, 'R': .15}, carry='casket', nod=.12, seed=31, tan=(.80, .66, .56), face={'head/head-oval': .6, 'cheek/bones-incr': .5, 'mouth/mouth-angles-up': .15, 'eyes/bag-incr': .3, 'chin/chin-width-decr': .2}),
        'maid': dict(BASE, sex='female', skin=YF, tall=1.52, age=.12, build=(-.20, -.15), dress='wrap', low=.05, folds=6, end=.5, cloth=(118, 50, 62), flower=(214, 178, 108), trim=(214, 176, 104), wrap=(206, 178, 120), sash=(80, 98, 84), arms=PRAY, palm=IN, grip={'L': .05, 'R': .05}, rings=(214, 172, 88), pin=(214, 172, 88), bracelets='LR', knot=1.0, nod=.10, seed=32, tan=(.78, .63, .52), face={'head/head-round': .5, 'eyes/scale-incr': .2, 'mouth/mouth-lowerlip-volume-incr': .4}),
        'monk': dict(BASE, sex='male', skin=MM, tall=1.64, age=.45, build=(.0, .0), crop=0, dress='wrap', low=.17, folds=6, cloth=OCHRE, trim=(178, 98, 34), shoulder=True, over=.004, sash=(204, 120, 42), wide=.150, arms=LAP, palm=CUP, grip={'L': .3, 'R': .3}, carry='bowl', nod=.05, seed=33, tan=(.70, .55, .44), stubble=0, face={'head/head-round': .4, 'nose/nose-width3-incr': .4, 'mouth/mouth-lowerlip-volume-incr': .4}),
        'monksit': dict(BASE, sex='male', skin=OM, tall=1.60, age=.85, build=(-.30, -.30), crop=0, hair=(150, 144, 138), dress='wrap', kneel=True, lean=.05, low=.10, cloth=(186, 104, 36), trim=(168, 90, 32), shoulder=True, over=.004, sash=(196, 112, 40), wide=.150, arms=PRAY, palm=IN, grip={'L': .05, 'R': .05}, nod=.12, seed=34, tan=(.68, .54, .44), stubble=0, face={'head/head-oval': .4, 'head/head-age-incr': .5, 'cheek/volume-decr': .5, 'ears/scale-incr': .4}),
        'novice': dict(BASE, sex='male', skin=YM, tall=1.42, age=-.10, build=(-.30, -.30), crop=0, dress='wrap', kneel=True, lean=.04, low=.10, cloth=(210, 128, 44), trim=(188, 108, 38), shoulder=True, over=.004, sash=(216, 134, 50), wide=.095, arms=PRAY, palm=IN, grip={'L': .05, 'R': .05}, nod=.10, seed=35, tan=(.72, .56, .45), stubble=0, face={'head/head-round': .7, 'eyes/scale-incr': .3}),
        'gilder': dict(BASE, sex='male', skin=MM, tall=1.59, age=.50, build=(.10, -.10), hair=(62, 56, 54), dress='wrap', kneel=True, lean=.06, low=.10, cloth=(92, 84, 78), trim=(150, 110, 70), arms=BRUSH, palm=UPR, grip={'L': .7, 'R': .8}, carry='brush', nod=.06, seed=36, tan=(.66, .51, .41), knot=.85, recede=.02, stubble=.1, face={'head/head-rectangular': .4, 'nose/nose-width3-incr': .5, 'eyes/bag-incr': .3}),
    },
    'now': {
        'worker': dict(BASE, sex='male', skin=MM, tall=1.67, age=.40, build=(.25, .10), crop=.7, dress='sewn', top=(66, 92, 132), cloth=(74, 76, 80), sleeve=.92, shoes=(58, 52, 48), hat=('helmet', (232, 226, 210)), arms=PRY, palm=IN, grip=FIST, carry='pole', reach=(.40, .75), thick=.016, stick=(96, 98, 102), step=.05, nod=.10, seed=41, tan=(.68, .52, .42), stubble=.05, face={'head/head-round': .4, 'nose/nose-width3-incr': .4}),
        'setter': dict(BASE, sex='male', skin=YM, tall=1.64, age=.20, build=(.30, -.10), crop=.8, dress='sewn', kneel=True, lean=.10, top=(196, 188, 170), cloth=(62, 70, 88), sleeve=.45, krama=(170, 44, 48), shoes=(70, 58, 46), hat=('helmet', (214, 164, 48)), arms={'L': W.CARVE2['L'], 'R': ((.08, -.21, -.17), (.30, -.27, 1.14))}, palm=UPR, grip={'L': .85, 'R': .85}, carry='tools', nod=.16, seed=42, tan=(.64, .49, .39), face={'head/head-oval': .4, 'nose/nose-width3-incr': .5}),
        'gardener': dict(BASE, sex='male', skin=OM, tall=1.60, age=.85, build=(-.15, -.35), crop=.8, hair=(168, 164, 160), dress='sewn', top=(214, 208, 192), cloth=(92, 84, 72), sleeve=.42, krama=(150, 40, 46), hat=('straw', (206, 182, 128)), arms=SWEEP, palm=IN, grip=FIST, carry='pole', reach=(.40, .55), broom=True, thick=.013, step=.07, lean=.03, nod=.14, seed=43, tan=(.60, .46, .37), stubble=.05, face={'head/head-age-incr': .4, 'cheek/volume-decr': .5, 'mouth/mouth-angles-up': .3}),
        'pilgrim': dict(BASE, sex='female', skin=MF, tall=1.54, age=.45, build=(.0, .15), hair=(44, 38, 36), dress='sewn', sarong=True, kneel=True, lean=.05, low=.08, top=(238, 234, 226), cloth=(120, 44, 78), band=(206, 164, 90), sleeve=.90, shirt=.50, arms=PRAY, palm=IN, grip={'L': .1, 'R': .1}, carry='incense', knot=.8, knot_at=(-.075, 0, .045), nod=.10, seed=44, tan=(.78, .63, .53), face={'head/head-round': .4, 'cheek/volume-incr': .3}),
        'visitor': dict(BASE, sex='female', skin=YF, tall=1.62, age=.15, build=(.0, -.15), dress='sewn', top=(224, 200, 168), cloth=(108, 122, 112), sleeve=.60, leg=.12, shoes=(190, 182, 170), hat=('straw', (222, 204, 160)), arms={'L': DOWN['L'], 'R': ((.05, -.10, -.25), (.26, -.10, 1.10))}, palm={'L': (1, 0, .1), 'R': (0, 1, .4)}, grip={'L': .3, 'R': .45}, knot=.8, knot_at=(-.085, 0, .02), nod=-.06, turn=.1, step=.03, seed=45, tan=(.86, .72, .62), face={'head/head-oval': .5, 'eyes/scale-incr': .2}),
        'visitorm': dict(BASE, sex='male', skin=MM, tall=1.74, age=.35, build=(.10, .20), crop=1, dress='sewn', top=(150, 162, 170), cloth=(168, 152, 124), shoes=(84, 66, 52), sleeve=.42, arms=dict(DOWN), palm=CALM, grip={'L': .3, 'R': .35}, nod=-.10, turn=-.1, step=.04, seed=46, tan=(.84, .70, .60), stubble=.16, face={'head/head-rectangular': .4, 'nose/nose-scale-vert-incr': .2}),
        'child': dict(BASE, sex='female', skin=YF, tall=1.22, age=-.55, build=(-.20, -.10), dress='sewn', top=(212, 96, 84), cloth=(84, 96, 128), sleeve=.42, leg=.20, shoes=(222, 214, 204), arms={'L': DOWN['L'], 'R': POINT['R']}, palm={'L': (1, 0, .1), 'R': (0, 1, .2)}, grip={'L': .3, 'R': .5}, knot=.75, knot_at=(-.06, 0, .07), nod=-.12, seed=47, tan=(.76, .60, .50), face={'head/head-round': .8, 'eyes/scale-incr': .4}),
        'keeper': dict(BASE, sex='female', skin=OF, tall=1.50, age=.80, build=(-.20, -.10), hair=(176, 172, 168), crop=.5, dress='sewn', sarong=True, low=.10, top=(240, 238, 230), cloth=(232, 226, 212), sleeve=.92, shirt=.60, arms=W.OFFER, palm=UPR, grip={'L': .75, 'R': .75}, carry='lotus', nod=.10, seed=48, tan=(.74, .60, .50), face={'head/head-oval': .4, 'head/head-age-incr': .3, 'mouth/mouth-angles-up': .3}),
    },
}

if __name__ == '__main__':
    name, *rest = sys.argv[1:]
    P0.STEM = 'crew-' + name
    P0.WORK = W.WORK = os.path.join(os.environ.get('PEOPLE_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places'), 'people-angkor-' + name)
    P0.LOW.update(shirt=2300, trousers=1900, hat=420, shoes=500)
    P0.PEOPLE = W.PEOPLE = COMPANIES[name]
    P0.main(rest)
