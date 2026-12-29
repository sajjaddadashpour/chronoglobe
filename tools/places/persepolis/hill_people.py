#!/usr/bin/env python3
"""The men on the bare hill, about 520 BCE: a herder with his staff, two men who lay out a line with a stake and a cord, and the
man in court dress who shows them where.

    python3.13 tools/places/persepolis/hill_people.py [name ... | pack]   # writes crew-hill.glb, -colour.webp, -form.webp

What is known. Persians were farmers and herders, by tribe (Herodotus 1.125). The coat, trousers and felt cap, and the pleated robe of
the court, follow the carvings of Persepolis. What is ours: the moment itself, the work with stake and cord, and every face. No
picture of men laying out the terrace is known.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for p in ('..', '.'):
    sys.path.insert(0, os.path.join(HERE, p))
import people as P  # noqa: E402
from people import BASE, FACE, rod, smooth_noise, tris  # noqa: E402

P.STEM = 'crew-hill'
P.WORK = os.environ.get('PEOPLE_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-hill')
CORD, WOOD = (206, 184, 140), (128, 88, 54)
plain = P.build


def bar(points, r, rgb, name=None):
    v, t, n = [], [], 0
    for a, b in zip(points, points[1:]):
        q, f = rod(a, b, r, r, 8)
        v.append(q)
        t.append(f + n)
        n += len(q)
    v = np.concatenate(v)
    return dict(v=v, t=np.concatenate(t), rgb=np.array(rgb, float) * (1 + .10 * np.sin(v @ [700, 500, 900]))[:, None], **({'name': name} if name else {}))


def build(name, who):
    parts = plain(name, who)
    B = P.make_body(who)
    end = P.pose(B, who, 1.)
    fist = {s: (end.at('finger3-2.' + s) + end.at('finger3-3.' + s) + end.at('wrist.' + s) * .6 + end.at('finger2-2.' + s) * .8 + end.at('finger1-3.' + s) * .6) / 4 for s in 'LR'}
    print(name, {s: q.round(3).tolist() for s, q in fist.items()}, flush=True)
    if who.get('holds') == 'cord':  # it runs through both fists; the rest hangs in a coil from the hand at the back
        a, b = fist['L'], fist['R']
        parts.append(bar([a - (b - a) * .25, a, b, b + (b - a) * .30], .0045, CORD, 'cord'))
        s = np.linspace(0, 5 * 2 * np.pi, 150)
        c = a - (b - a) * .25
        ring = np.stack([c[0] + .012 * np.sin(s * .2) - .01, c[1] + .075 * np.sin(s) * (1 + .05 * np.sin(s * .37)), c[2] - .125 + .125 * np.cos(s) * (1 + .06 * np.sin(s * .23))], 1)
        parts.append(bar([tuple(q) for q in ring], .0045, CORD, 'coil'))
    elif who.get('holds') == 'mallet':
        h, d = fist['R'], np.array([.90, .10, .30])
        d /= np.linalg.norm(d)
        parts.append(bar([h - d * .13, h + d * .27], .013, WOOD, 'handle'))
        m, u = h + d * .27, np.cross(d, [0, 1, 0])
        u /= np.linalg.norm(u)
        v, t = rod(m - u * .085, m + u * .085, .050, .050, 28)
        parts.append(dict(v=v, t=t, rgb=np.array((112, 76, 46), float) * (1 + .08 * smooth_noise(v * [1, 1, .2], 60, 4))[:, None], name='mallet'))
        g = fist['L']
        v, t = rod((g[0], g[1], -.02), (g[0], g[1], m[2] - .09), .019, .022, 18)
        parts.append(dict(v=v, t=t, rgb=np.array((168, 128, 84), float) * (1 + .10 * smooth_noise(v * [1, 1, .1], 50, 7))[:, None], name='stake'))
    return parts


P.LOW.update(cord=90, coil=900, handle=40, mallet=220, stake=60)
WOOL = dict(BASE, dress='tunic', sword=False, front=False, step=.05)
PEOPLE = {
    'herder': dict(WOOL, age=.75, build=(.05, -.25), face=FACE(('cheek', 'cheek-inner-decr', .5), ('eyes', 'eye-bag-incr', .4), nose__nose_hump_incr=.7, head__head_rectangular=.4), cloth=((136, 112, 84), (96, 70, 50), (180, 160, 126)), trim=(92, 66, 48), legs=(104, 88, 70), hat='hood',
                   arms={'L': ((-.02, .10, -.27), (.10, .245, .90)), 'R': ((.03, -.13, -.24), (.30, -.16, 1.12))}, grip={'L': .3, 'R': .75}, carry='staff', groom=dict(tip=.045, wavy=True, size=.0074), grey=.45, hair=(58, 44, 36), tall=1.67, seed=31, tan=(.60, .48, .38)),
    'cordman': dict(WOOL, age=.20, build=(.35, .05), kin={'caucasian': .9, 'asian': .1}, skin='skin_young_caucasian_male.jpg', face=FACE(('cheek', 'cheek-bones-incr', .5), nose__nose_greek_incr=.3, head__head_oval=.6), cloth=((172, 150, 112), (120, 70, 46), (210, 190, 150)), trim=(128, 62, 46), legs=(120, 72, 54), hat='round',
                    arms={'L': ((.00, .085, -.27), (.170, .060, 1.00)), 'R': ((.05, -.07, -.26), (.340, -.030, 1.055))}, grip={'L': .85, 'R': .85}, palm={'L': (1, 0, .2), 'R': (1, 0, .2)}, holds='cord', nod=.10, groom=dict(tip=.020, size=.0066), hair=(60, 44, 34), tall=1.72, seed=32, tan=(.68, .55, .45)),
    'hammerer': dict(WOOL, age=.45, build=(.65, .15), face=FACE(('cheek', 'cheek-volume-incr', .3), nose__nose_volume_incr=.5, head__head_square=.5), cloth=((104, 98, 96), (150, 60, 46), (180, 160, 126)), trim=(170, 134, 78), legs=(150, 128, 96), hat='round',
                     arms={'L': ((.05, .06, -.27), (.395, .070, .90)), 'R': ((.02, -.14, -.22), (.245, -.105, 1.175))}, grip={'L': .85, 'R': .85}, palm={'L': (0, 0, 1), 'R': (.3, 0, 1)}, holds='mallet', nod=.22, turn=.05, groom=dict(tip=.034, wavy=True, size=.0070), hair=(48, 36, 30), tall=1.70, seed=33, tan=(.62, .50, .40)),
    'planner': dict(BASE, age=.60, build=(-.05, .30), face=FACE(('cheek', 'cheek-volume-decr', .2), nose__nose_hump_incr=.6, nose__nose_point_down=.3, head__head_oval=.5), dress='robe', weave='plain', cloth=((206, 188, 150), (168, 62, 48), (60, 84, 128)), trim=(128, 52, 44), hat='fluted', dagger=True,
                    arms={'L': ((.03, .12, -.26), (.205, .055, 1.02)), 'R': ((.17, -.11, -.18), (.52, -.20, 1.33))}, grip={'L': .30, 'R': .12}, palm={'L': (0, .3, 1), 'R': (0, .5, 1)}, turn=-.12, groom=dict(tip=.065, wavy=True, size=.0072), grey=.35, hair=(56, 42, 34), tall=1.73, seed=34, tan=(.74, .62, .53)),
}
P.PEOPLE, P.build = PEOPLE, build

if __name__ == '__main__':
    P.main(sys.argv[1:])
