"""The people of the two oldest dates: flint workers south of the hill, about 250,000 years ago, and the neighbours at Motza, about 8400 BCE. Uses the processor only.

    python3.13 tools/places/one-hill/early_people.py [name ... | pack]           # writes crew-flint.glb, -colour.webp, -form.webp
    CREW=motza python3.13 tools/places/one-hill/early_people.py [name ... | pack]  # the same for crew-motza

What is known. No human bone of the flint workers' time has been found in Jerusalem, so what people they were is not known; of their things only stone is left.
At Motza nine graves of about 8600 to 8200 BCE were opened; of clothes nothing is left there.
What is ours. Every face, body, pose, hide and hair. Nobody here is a portrait.
"""
import importlib.util
import os
import sys

import numpy as np
from scipy.ndimage import gaussian_filter

HERE = os.path.dirname(os.path.abspath(__file__))
CREW = os.environ.get('CREW', 'flint')


def load(name, *path):
    s = importlib.util.spec_from_file_location(name, os.path.join(HERE, *path))
    m = importlib.util.module_from_spec(s)
    sys.modules[name] = m
    s.loader.exec_module(m)
    return m


C = load('letters_people', 'letters_people.py')
N, A, P0, rod = C.N, C.A, C.P0, C.rod
T = P0
P0.STEM = 'crew-' + CREW
P0.WORK = A.WORK = os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-' + CREW)
os.makedirs(P0.WORK, exist_ok=True)
before, cloth = C.build, A.woven


def woven(ground, stripe=None, coarse=70):
    """('hide', tone): scraped skin with patches, creases and short hair left on it, in place of cloth."""
    if not (stripe and stripe[0] == 'hide'):
        return cloth(ground, stripe, coarse)
    c = cloth(ground, None, coarse)
    n, q = len(c), np.random.default_rng(int(sum(ground)))
    soft = lambda s: (lambda g: (g - g.mean()) / g.std())(gaussian_filter(q.standard_normal((n, n)), s, mode='wrap'))  # noqa: E731
    k = np.clip(.5 + .5 * soft(n / 14), 0, 1)[..., None]
    light = 1 + .10 * soft((n / 60, n / 90)) + .09 * soft((5, .8)) - .22 * np.exp(-(soft((n / 40, n / 16)) / .07) ** 2)
    return np.clip((np.array(ground, float) * (1 - k) + np.array(stripe[1], float) * k) * light[..., None], 0, 255)


def lump(at, size, rgb, seed=1, turn=0.):
    """A piece of stone with flat, struck faces."""
    q = np.random.default_rng(seed)
    a, b = np.meshgrid(np.linspace(0, 2 * np.pi, 20, endpoint=False), np.linspace(-np.pi / 2, np.pi / 2, 12))
    d = np.stack([np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)], 2).reshape(-1, 3)
    f = q.standard_normal((16, 3))
    f /= np.linalg.norm(f, axis=1, keepdims=True)
    r = np.min(np.where(d @ f.T > .05, q.uniform(.72, 1., 16) / np.maximum(d @ f.T, .05), 9), 1)
    v = d * np.minimum(r, 1.15)[:, None] * size
    c, s = np.cos(turn), np.sin(turn)
    v = np.stack([v[:, 0] * c - v[:, 2] * s, v[:, 1], v[:, 0] * s + v[:, 2] * c], 1)
    i = np.arange(20 * 11)
    e = i // 20 * 20 + (i + 1) % 20
    tone = np.array(rgb, float) * (.85 + .3 * q.random(len(v)))[:, None]
    return dict(v=v + at, t=A.tris(np.stack([i, e, e + 20, i + 20], 1)), rgb=tone, name='carried')


FLINT, CRUST, COBBLE, GREENSTONE = (64, 54, 48), (196, 186, 166), (150, 138, 120), (92, 128, 104)


def build(name, who):
    parts = before(name, who)
    hands = next(p for p in parts if p['name'] == 'hands')['v']
    left, right = hands[hands[:, 1] > 0].mean(0), hands[hands[:, 1] < 0].mean(0)
    what = who.get('stone')
    if what == 'knap':  # the core in the left hand, a round cobble in the right
        parts.append(lump(left + [.045, -.03, .035], (.070, .062, .050), FLINT, 4, .3))
        parts.append(lump(right + [.035, .015, .0], (.042, .038, .042), COBBLE, 5))
    if what == 'block':
        parts.append(lump((left + right) / 2 + [.05, 0, .05], (.13, .17, .10), CRUST, 6))
    if what == 'scraper':
        parts.append(lump((left + right) / 2 + [.035, 0, -.015], (.040, .030, .014), FLINT, 7, .5))
    if what == 'flake':
        parts.append(lump(right + [.055, .01, .012], (.040, .022, .008), FLINT, 8, .4))
    if what == 'polisher':
        parts.append(lump((left + right) / 2 + [.03, 0, -.03], (.052, .060, .026), COBBLE, 9))
    if what == 'green':
        parts.append(lump(right + [.05, .0, .012], (.022, .016, .010), GREENSTONE, 10))
    if who.get('point'):  # the tip of a spear of wood, burned hard
        x, y = hands[hands[:, 1] < 0][:, 0].mean() + .012, hands[hands[:, 1] < 0][:, 1].mean()
        parts.append(rod([[x, y, who['staff'] - .02], [x, y, who['staff'] + .10], [x + .002, y, who['staff'] + .20]], [.0135, .010, .002], (74, 56, 42)))
    return parts


C.A.woven = C.N.A.woven = C.N.M.A.woven = woven
C.A.build = build
face, WOMAN, MAN = N.face, N.WOMAN, N.MAN
FAWN, UMBER, GREY, PALE, RUST, CREAM = (150, 116, 82), (104, 76, 54), (122, 110, 96), (190, 164, 128), (140, 84, 54), (212, 196, 164)
hide = lambda a, b: dict(tunic=a, tstripe=('hide', b), trim=b, belt=(b, a))  # noqa: E731
TAN = (.66, .53, .43)
WILD = dict(long=.105, curl=.85, trim=.085, nape=-.15)
OPEN = {'L': .30, 'R': .30}
STRIKE = {'L': ((.05, .03, -.25), (.33, .07, .56)), 'R': ((.02, -.12, -.20), (.30, -.10, .80))}
REST = {'L': ((.06, .06, -.25), (.30, .10, .52)), 'R': ((.06, -.06, -.25), (.30, -.10, .52))}
OLDMAN, OLDWOMAN = dict(MAN, tan=TAN, locks=WILD), dict(WOMAN, tan=TAN, comb=dict(wave=.09))
low = lambda a, b: dict(dress='skirt', kneel=True, cloth=a, stripe=b, trim=b, under=True, long=.52, tunic=a, tstripe=('hide', b))  # noqa: E731
ALL = {'flint': {
    'knapper': dict(OLDMAN, age=.46, build=(.75, .1), skin=N.middle('male'), tall=1.64, **low(UMBER, FAWN), arms=STRIKE, palm={'L': (0, -.2, 1), 'R': (0, .6, -.6)}, grip={'L': .45, 'R': .70}, stone='knap', hair=(48, 36, 29), beard=1.0, seed=201, nod=.30,
        face=face(nose__hump_incr=.5, head__rectangular=.5, cheek__bones_incr=.5)),
    'watcher': dict(OLDWOMAN, age=.0, build=(-.1, -.3), skin=N.young('female'), tall=1.14, **low(FAWN, PALE), arms=REST, palm=A.INWARD, grip=OPEN, hair=(74, 52, 38), seed=203, nod=.24, turn=.10,
        face=face(head__round=.5, eyes__scale_incr=.4)),
    'scraper': dict(OLDWOMAN, age=.38, build=(.45, .2), skin=N.middle('female'), tall=1.55, **low(RUST, UMBER), arms=A.GRIND, palm=A.INWARD, grip={'L': .7, 'R': .7}, stone='scraper', hair=(56, 42, 33), seed=205, nod=.10,
        face=face(cheek__bones_incr=.5, head__rectangular=.3)),
    'carrier': dict(OLDMAN, bare=.66, age=.14, build=(.55, -.3), skin=N.young('male'), tall=1.68, long=.74, **hide(FAWN, UMBER), arms=A.HOLD, palm=A.CUP, grip={'L': .6, 'R': .6}, stone='block', hair=(50, 36, 27), beard=.5, step=.10, seed=207, nod=.06,
        face=face(nose__hump_incr=.3, head__square=.4)),
    'grandmother': dict(OLDWOMAN, age=.90, build=(-.1, .1), skin=N.old('female'), tall=1.48, **low(GREY, UMBER), arms=REST, palm=A.INWARD, grip=OPEN, hair=(146, 138, 128), seed=209, nod=.08, turn=-.12,
        face=face(head__age_incr=.6, cheek__volume_decr=.5, nose__hump_incr=.4)),
    'lookout': dict(OLDWOMAN, bare=.66, age=.16, build=(.35, -.3), skin=N.young('female'), tall=1.62, long=.80, **hide(UMBER, FAWN), arms={'L': A.DOWN['L'], 'R': ((.04, -.12, -.26), (.26, -.21, 1.10))}, palm={'L': (1, 0, .1), 'R': (0, 1, 0)}, grip={'L': .35, 'R': .92}, staff=1.90, point=True, hair=(58, 40, 30), seed=211, step=.03,
        face=face(cheek__bones_incr=.5, head__oval=.3)),
}, 'motza': {
    'plasterer': dict(MAN, age=.30, build=(.45, -.2), skin=N.young('male'), tall=1.64, **low(PALE, FAWN), arms=A.GRIND, palm=A.INWARD, grip={'L': .7, 'R': .7}, stone='polisher', beard=.5, band=CREAM, seed=221, nod=.10,
        face=face(nose__hump_incr=.6, head__oval=.3)),
    'grinder': dict(WOMAN, age=.34, build=(.2, .1), skin=N.middle('female'), tall=1.53, **low(CREAM, PALE), arms=A.GRIND, palm=A.INWARD, grip={'L': .75, 'R': .75}, carry='mano', comb=dict(wave=.05), knot=.95, band=RUST, seed=223, nod=.08,
        face=face(nose__hump_incr=.4, cheek__bones_incr=.3)),
    'hunter': dict(MAN, bare=.70, age=.24, build=(.5, -.3), skin=N.young('male'), tall=1.67, long=.78, **hide(FAWN, RUST), arms={'L': A.DOWN['L'], 'R': ((.02, -.11, -.27), (.20, -.27, .98))}, palm={'L': (1, 0, .1), 'R': (0, 1, 0)}, grip={'L': .35, 'R': .92}, bow=True, beard=.5, seed=225, step=.08,
        face=face(nose__hump_incr=.5, head__rectangular=.3)),
    'daughter': dict(WOMAN, age=.28, build=(.0, .0), skin=N.young('female'), tall=1.56, long=1.02, wide=.37, **hide(CREAM, FAWN), arms=A.HOLD, palm=A.INWARD, grip={'L': .45, 'R': .45}, bundle=(206, 190, 158), band=RUST, comb=dict(wave=.06), seed=227, nod=.16,
        face=face(head__oval=.5, nose__hump_incr=.4)),
    'beadmaker': dict(MAN, age=.90, build=(-.2, -.1), skin=N.old('male'), tall=1.58, **low(GREY, UMBER), arms=REST, palm=A.INWARD, grip={'L': .35, 'R': .60}, stone='green', hair=(170, 164, 154), beard=.9, seed=229, nod=.22,
        face=face(head__age_incr=.5, nose__hump_incr=.7)),
    'girl': dict(WOMAN, age=.0, build=(-.2, -.3), skin=N.young('female'), tall=1.18, **low(FAWN, CREAM), arms=REST, palm=A.INWARD, grip=OPEN, band=RUST, comb=dict(wave=.06), seed=231, nod=.14,
        face=face(head__round=.4, eyes__scale_incr=.3)),
}}
PEOPLE = ALL[CREW]
A.PEOPLE = P0.PEOPLE = N.PEOPLE = C.PEOPLE = PEOPLE
pose, head_of = A.pose, A.head_of
P0.build, P0.pose = build, pose

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
