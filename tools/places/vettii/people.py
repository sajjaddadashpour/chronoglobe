#!/usr/bin/env python3
"""The people of the House of the Vettii, with the tools made for Persepolis and Ugarit.

    python3.13 -m pip install bpy numpy pillow scipy
    python3.13 tools/places/vettii/people.py [name ...]  # writes people.glb, people-colour.webp, people-form.webp

At home and at work Romans wore a belted tunic: to the knee for men, to the ankle for women, who laid a cloak over the head
outdoors and wore their hair in a knot. Men of these years went shaven, with short hair. The colours are ours, taken from the clothes painted on the walls of
the house. Only the guest has two narrow purple stripes, the mark of a knight; working people wear plain, coarser wool. No toga is shown, because we could not drape one well. Everyone here is an illustration and nobody's portrait.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('ugarit_people', os.path.join(HERE, '..', 'ugarit', 'people.py'))
U = importlib.util.module_from_spec(spec)  # the tools, not the people
spec.loader.exec_module(U)
T = U.T
T.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'vettii')
T.WORK = os.environ.get('PEOPLE_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-vettii')
DARK, GREY = (58, 38, 26), (128, 118, 108)
MAN = dict(U.MAN, crop=True, dress='short', hair=DARK, tunic={})
WOMAN = dict(U.WOMAN, crop=True, tunic=dict(half=.38, sleeve=.43, blouse=.05), band=.035)
LINEN, WINE, SEA, GREEN, OCHRE = (232, 224, 204), (122, 42, 52), (92, 128, 146), (104, 124, 84), (206, 162, 84)
SIDE = {'L': ((-.02, .10, -.28), (.06, .30, .90)), 'R': ((-.02, -.10, -.28), (.06, -.30, .90))}  # clear of the skirt
READ = {'L': ((.03, .11, -.26), (.30, .055, 1.10)), 'R': ((.03, -.12, -.25), (.27, -.075, 1.16))}
T.PEOPLE = {
    'host': dict(MAN, age=.5, build=(0, .55), length=.33, cloth=(LINEN, WINE, WINE), trim=WINE, belt=(110, 72, 44), locks=dict(recede=.010, trim=.050), tall=1.69, arms=T.FOLDED, grip={'L': .25, 'R': .45}, palm={'L': (0, .3, 1), 'R': (0, -.3, 1)}, seed=5,
        face={'nose/nose-hump-incr': .7, 'nose/nose-width2-incr': .4, 'head/head-square': .5, 'head/head-fat-incr': .5, 'neck/neck-double-incr': .6, 'chin/chin-width-incr': .4, 'cheek/l-cheek-volume-incr': 0.4, 'cheek/r-cheek-volume-incr': 0.4}),
    'matron': dict(WOMAN, age=.3, dress='long', cloth=(SEA, (226, 214, 184), WINE), trim=(214, 176, 96), belt=(150, 58, 48), bun=True, curls=True, hair=(92, 60, 38), mantle=(176, 72, 58), mantle_long=.90, edge=(222, 184, 100), arms=T.HOLD, grip={'L': .3, 'R': .3}, palm=T.UPTURNED, tall=1.57, seed=12),
    'maid': dict(WOMAN, age=.1, dress='long', cloth=(OCHRE, (236, 220, 170), WINE), trim=(166, 96, 52), belt=(110, 72, 50), bun=True, arms=T.HOLD, grip={'L': .5, 'R': .5}, palm={'L': (0, 0, 1), 'R': (0, 0, 1)}, carry='jug', tall=1.55, seed=14, skin='skin_young_caucasian_female2.jpg'),
    'secretary': dict(MAN, age=.05, build=(-.5, -.5), hair=(74, 50, 34), length=.34, cloth=(GREEN, (222, 206, 160), (222, 206, 160)), trim=(222, 206, 160), belt=(92, 60, 40), skin='skin_young_caucasian_male.jpg', tall=1.72, locks=dict(long=.048, trim=.036, nape=-.074), arms=READ, grip={'L': .35, 'R': .6}, palm={'L': (0, 1, .35), 'R': (.2, 0, 1)}, carry='tablet', nod=.22, seed=7,
        face={'head/head-oval': .8, 'head/head-scale-horiz-decr': .5, 'nose/nose-curve-concave': .4, 'nose/nose-point-up': .4, 'nose/nose-scale-horiz-decr': .3, 'chin/chin-width-decr': .5, 'eyes/l-eye-scale-incr': 0.35, 'eyes/r-eye-scale-incr': 0.35}),
    'porter': dict(MAN, bare=.15, age=.15, build=(.8, .05), kin={'caucasian': .55, 'african': .45}, length=.38, cloth=((186, 160, 120), (120, 80, 50), (120, 80, 50)), trim=(136, 100, 66), belt=(110, 74, 46), skin='skin_young_caucasian_male2.jpg', tall=1.74, tan=(.62, .50, .41), hair=(34, 25, 21), locks=dict(long=.020, wide=.0085, lift=.0035, body=.0030, trim=.052, curl=1.4), arms={'L': SIDE['L'], 'R': ((.08, -.25, -.06), (.17, -.25, 1.52))}, grip={'L': .35, 'R': .35}, palm={'L': (1, 0, .1), 'R': (0, -1, .35)}, carry='jar', step=.07, seed=6,
        face={'head/head-round': .3, 'chin/chin-prominent-incr': .4, 'chin/chin-width-incr': .4, 'neck/neck-scale-horiz-incr': .5, 'nose/nose-width3-incr': .3}),
    'cook': dict(MAN, age=.6, build=(.2, .8), length=.36, cloth=((160, 78, 56), (214, 176, 120), (214, 176, 120)), trim=(214, 176, 120), belt=(226, 214, 184), locks=dict(long=.028, recede=.028, trim=.070), tall=1.60, tan=(.84, .68, .58), arms=T.HOLD, grip={'L': .35, 'R': .35}, palm=T.UPTURNED, carry='bowl', hair=GREY, skin='skin_old_caucasian_male.jpg', seed=9,
        face={'head/head-round': .7, 'head/head-fat-incr': .7, 'neck/neck-double-incr': .9, 'nose/nose-volume-incr': .6, 'nose/nose-scale-vert-decr': .3, 'ears/l-ear-scale-incr': 0.4, 'ears/r-ear-scale-incr': 0.4, 'cheek/l-cheek-volume-incr': 0.6, 'cheek/r-cheek-volume-incr': 0.6}),
    'gardener': dict(MAN, age=.55, build=(.45, -.6), hair=(84, 58, 38), length=.37, cloth=((120, 100, 70), (170, 140, 96), (170, 140, 96)), trim=(150, 124, 84), belt=(80, 54, 36), stubble=.45, tall=1.66, locks=dict(long=.034, trim=.050, recede=.006), arms=dict(U.STAFF, L=SIDE['L']), grip={'L': .3, 'R': .75}, carry='staff', palm={'L': (1, 0, .1), 'R': (0, 0, 1)}, step=.04, seed=4, tan=(.74, .62, .52),
        face={'nose/nose-hump-incr': 1.0, 'nose/nose-scale-depth-incr': .5, 'head/head-rectangular': .7, 'chin/chin-prominent-incr': .5, 'chin/chin-height-incr': .4, 'cheek/l-cheek-volume-decr': 0.8, 'cheek/r-cheek-volume-decr': 0.8, 'cheek/l-cheek-bones-incr': 0.5, 'cheek/r-cheek-bones-incr': 0.5, 'eyes/l-eye-bag-incr': 0.5, 'eyes/r-eye-bag-incr': 0.5}),
    'guest': dict(MAN, age=.9, build=(-.4, -.2), dress='long', cloth=(LINEN, (196, 186, 160), (196, 186, 160)), stripes=.022, band=0, trim=(112, 40, 74), belt=(150, 96, 58), locks=dict(recede=.018, trim=.060, wide=.011), hair=(172, 166, 158), tall=1.70, arms=SIDE, grip={'L': .3, 'R': .3}, palm={'L': (1, 0, .1), 'R': (1, 0, .1)}, skin='skin_old_caucasian_male.jpg', seed=2,
        face={'head/head-age-incr': .6, 'head/head-invertedtriangular': .5, 'forehead/forehead-scale-vert-incr': .5, 'nose/nose-point-down': .6, 'nose/nose-scale-vert-incr': .5, 'mouth/mouth-scale-horiz-incr': .3, 'ears/l-ear-scale-incr': 0.5, 'ears/r-ear-scale-incr': 0.5}),
}

if __name__ == '__main__':
    os.makedirs(T.WORK, exist_ok=True)
    T.main(sys.argv[1:])
