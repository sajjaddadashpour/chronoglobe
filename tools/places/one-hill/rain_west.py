#!/usr/bin/env python3
"""Seven people of May 1865 in clothes with long sleeves: three men of the Ordnance Survey (at the theodolite, with a striped rod, at the camera), a water carrier, a cook, a child with a bowl, a boy with a book. Uses the processor only.

    python3.13 tools/places/one-hill/rain_west.py [name ...]      # writes into the same work folder as rain_people.py, which packs them

Known: soldiers of the Royal Engineers made the survey; red frock, dark blue trousers and a round cap without a peak were their working dress about 1860.
Ours: every face and body, how worn the clothes are, who stands where. Nobody's portrait: no likeness of Captain Wilson or Sergeant McDonald is attempted.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('later_people', os.path.join(HERE, '..', 'notre-dame', 'later_people.py'))
Q = importlib.util.module_from_spec(_s)
_s.loader.exec_module(Q)
P0, A, L, M = Q.P0, Q.A, Q.L, Q.M
_s = importlib.util.spec_from_file_location('rain_people', os.path.join(HERE, 'rain_people.py'))
R = importlib.util.module_from_spec(_s)
_s.loader.exec_module(R)
P0.WORK = A.WORK = L.A.WORK = os.environ.get('RAIN_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-rain')
os.makedirs(P0.WORK, exist_ok=True)
before = Q.cover


def cover(kind, col):
    """A round cloth cap without a peak, a coloured band and a small button on top, worn a little to one side."""
    if kind == 'small':  # a round cap of dark cloth on the crown
        a = np.linspace(-np.pi, np.pi, 73)
        rows = [np.stack([-.086 + np.cos(a) * .104 * k, np.sin(a) * .088 * k, z - .030 * np.cos(a) * -1 * (z < .1)], 1) for k, z in ((1.03, .066), (1.04, .072), (1.03, .100), (.93, .126), (.7, .142), (.35, .151), (.02, .153))]
        return Q.sheet(np.stack(rows), np.tile(np.array(col, float), (len(a) * len(rows), 1)))
    if kind != 'forage':
        return before(kind, col)
    a = np.linspace(-np.pi, np.pi, 97)
    rows, cols = [], []
    for k, z, tone in ((1.02, .046, .8), (1.03, .050, 1), (1.02, .078, 1), (1.015, .080, .9), (1.03, .084, 1), (1.045, .112, 1), (1.03, .134, 1), (.97, .143, 1), (.6, .146, 1), (.12, .147, 1), (.10, .154, 1.2), (.01, .157, 1.2)):
        rows.append(np.stack([-.072 + np.cos(a) * .120 * k, np.sin(a) * .098 * k, z + .020 * np.sin(a) * (z > .1) - .012 * np.cos(a) * (z < .1)], 1))
        cols.append(np.tile(np.array((150, 44, 38) if .048 < z < .079 else col, float) * tone, (len(a), 1)))
    return Q.sheet(np.stack(rows), np.concatenate(cols))


M.cover = cover
inner = P0.build


def build(name, who):
    parts = R.extras(inner(name, who), who)
    if who.get('rod'):  # a surveyor's rod in red and white feet
        hand = next(p for p in parts if p['name'] == 'hands')['v']
        hand = hand[hand[:, 1] < 0]
        x, y = hand[:, 0].mean() + .012, hand[:, 1].mean()
        for k in range(8):
            v, t = P0.rod((x, y, .25 * k), (x, y, .25 * k + .25), .0135, .0135, 12)
            parts.append(dict(v=v, t=t, rgb=np.full((len(v), 3), ((176, 58, 46), (226, 220, 206))[k % 2], float), name='carried'))
    return parts


P0.build = build
plain, face, L0 = Q.plain, Q.face, dict(long=.03, curl=.15, trim=.03, nape=-.06)
FROCK, BLUE = (158, 48, 40), (38, 42, 56)
SAPPER = dict(Q.MODERN, cloth=plain(*FROCK), trim=BLUE, legs=BLUE, hem=.50, belt=(196, 184, 156), locks=L0, cover=(('collar', BLUE), ('forage', BLUE)))
ROBE = dict(Q.MAN, foot=(.23, .25), flare=.014, fold=.036, folds=12, shoe=(118, 62, 44), locks=L0)
PEOPLE = {
    'sapper': dict(SAPPER, age=.20, build=(.3, -.05), skin=Q.YM, tall=1.74, arms=Q.SHOW, palm=A.CUP, grip={'L': .5, 'R': .5}, nod=.12, seed=931, beard=.25, hair=L.BROWN, face=face(head__oval=.3)),
    'rodman': dict(SAPPER, age=.34, build=(.35, .1), skin=Q.MM, tall=1.70, arms={'L': A.DOWN['L'], 'R': ((.04, -.12, -.26), (.26, -.20, 1.16))}, palm=M.FIST, grip={'L': .4, 'R': .95}, nod=.0, seed=933, beard=.55, hair=L.FAIR, rod=True, face=face(head__square=.3)),
    'photographer': dict(SAPPER, age=.48, build=(.1, .15), skin=Q.MM, tall=1.72, cloth=plain(206, 198, 180), trim=(190, 182, 164), arms=Q.SHOW, palm=A.INWARD if hasattr(A, 'INWARD') else A.CUP, grip={'L': .6, 'R': .6}, nod=.06, seed=935, beard=.6, hair=L.DARK, cover=(('collar', (212, 204, 186)), ('forage', BLUE)), face=face(head__rectangular=.3)),
    'carrier': dict(ROBE, age=.30, build=(.3, -.1), skin=Q.MM, tall=1.71, cloth=plain(92, 112, 132), trim=(196, 180, 146), hem=.36, belt=(140, 58, 46), arms=A.HOLD, palm=A.CUP, grip={'L': .6, 'R': .6}, nod=.10, seed=921, beard=.4, hair=L.DARK, fez=R.FEZ, jar=True, legs=(206, 196, 170), turban=(214, 200, 168), turns=5, high=.7, face=face(head__oval=.4)),
    'cook': dict(ROBE, age=.50, build=(.35, .45), skin=Q.MM, tall=1.69, cloth=plain(196, 182, 154), trim=(128, 112, 90), hem=.34, legs=(196, 184, 158), belt=(150, 128, 98), arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .4, 'R': .3}, nod=.16, seed=937, beard=.7, hair=L.DARK, turban=(206, 192, 162), high=.8, face=face(head__round=.5)),
    'child': dict(Q.LADY, age=.0, build=(-.25, -.2), skin=Q.YW, tall=1.16, cloth=plain(168, 104, 66), trim=(92, 62, 52), hem=.16, arms=A.HOLD, palm=A.CUP, grip={'L': .5, 'R': .5}, nod=.02, seed=939, hair=L.DARK, comb=dict(wave=.05), bowl=True, face=face(head__round=.5, eyes__scale_incr=.35)),
    'reader': dict(ROBE, age=.0, build=(-.15, -.2), skin=Q.YM, tall=1.40, cloth=plain(62, 68, 82), trim=(46, 50, 60), hem=.20, belt=(40, 40, 46), arms=Q.M.BOOK, palm=A.CUP, grip={'L': .4, 'R': .4}, nod=.20, seed=943, hair=L.BROWN, book=True, cover=(('collar', (226, 222, 210)), ('small', (40, 40, 50))), face=face(head__oval=.4, eyes__scale_incr=.2)),
}
P0.PEOPLE = A.PEOPLE = L.PEOPLE = M.PEOPLE = PEOPLE

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'] or list(PEOPLE))
