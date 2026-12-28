"""The people of Petra, about 30 CE: bodies from MakeHuman (CC0), dress cut and draped in Blender. Uses the processor only.

    python3.13 -m pip install bpy numpy pillow scipy
    python3.13 tools/places/petra/people.py [name ... | pack]      # writes people.glb, people-colour.webp, people-form.webp
    python3.13 tools/places/look.py petra out/ guide --head        # a quick look at one head

Strabo (16.4.26), after his friend Athenodorus who lived in Petra: they go out without tunics, with girdles about their loins and
slippers on their feet, and purple is for the king. Tomb figures and coins show long dress and cloaks as well. So the labourers here
wear the hip cloth, the others a long shirt, some with a cloak. Every colour, face, build and pose is a guess, and nobody's portrait.
The cutting, posing and draping are those of the Teotihuacan model; the beards are here.
PEOPLE_WORK: folder for unfinished work. HUMAN_PACK: a copy of the body data, if it is already on this computer.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('PEOPLE_WORK', os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-petra'))
import numpy as np  # noqa: E402

_s = importlib.util.spec_from_file_location('draped', os.path.join(HERE, '..', 'teotihuacan', 'people.py'))
A = importlib.util.module_from_spec(_s)
sys.modules['draped'] = A
_s.loader.exec_module(A)
P0 = T = A.P0  # T: the name look.py asks for
P0.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'petra')
P0.WORK = A.WORK = os.environ['PEOPLE_WORK']
plain_head = A.head


def make_body(who):
    b = A.Body({**A.frame(who['sex'], who['age'], {'caucasian': .82, 'african': .10, 'asian': .08}, *who.get('build', (0, 0)), proportions=.35), **who.get('face', {})})
    b.v *= who['tall'] / b.v[np.unique(b.faces), 2].max()
    b.head = np.array([b.v[b.meta['joints'][k['head']]].mean(0) for k in b.meta['bones']])
    return b


def head(b, B, P, who):
    """The head of the other model, with a short full beard grown out of the skin."""
    parts, E, k = plain_head(b, B, P, who)
    if not who.get('beard'):
        return parts, E, k
    f, fuv, keep = B.faces, B.fuv, A.head_skin(B, who)
    rest, t, _ = A.refine(B.v, f[keep], B.uv[fuv[keep]], 3)
    q = (rest - E) / k
    x, y, z = q[:, 0], np.abs(q[:, 1]), q[:, 2]
    step, fine, soft = A.step, A.smooth_noise(q * [1, 1, .35], 190, 5), A.smooth_noise(q, 28, who['seed'])
    ear = np.exp(-(((x + .073) / .026) ** 2 + ((z + .016) / .035) ** 2) ** 3) * step(.058, .066, y)
    cheek = -.036 - .030 * step(-.058, .010, x) + .0016 * soft
    lips = np.exp(-(((z + .0635) / .0100) ** 4 + (y / .0250) ** 4)) * step(-.005, .005, x)
    grown = step(.006, -.008, z - cheek) * step(-.150, -.122, z + .10 * np.maximum(0, -x)) * step(-.084, -.066, x) * (1 - lips) * (1 - ear)
    N = A.normals(rest, t)
    lip = np.exp(-(((z + .0515 + .12 * np.maximum(0, y - .012)) / .0050) ** 4 + (np.maximum(0, y - .020) / .010) ** 4)) * step(.004, .014, x) * (1 - .8 * lips) * step(-.80, -.50, N[:, 2])
    low = grown * step(-.074, -.112, z) * step(-.050, .004, x)
    p, L = parts[0], who['beard']
    n = A.normals(p['v'], p['t'])
    tuft = .5 + .5 * np.sin((y * 1.3 + x * .5) * 900 + 3 * fine)
    p['v'] = p['v'] + n * ((grown * (.0035 + .006 * L) + lip * .0038) * k * (.80 + .30 * tuft))[:, None] + (low * L * .022 * k)[:, None] * np.array([.25, 0, -1.])
    have, col = p['over']
    mine = np.clip(np.maximum(grown, lip * .9) * (.86 + .14 * np.clip(fine, -1, 1)), 0, 1)
    shade = np.array(who['hair'], float) * (.44 + .55 * tuft)[:, None]
    p['over'] = (np.maximum(have, mine), np.where((mine > have)[:, None], shade, col))
    return parts, E, k


plain_fall, plain_tunic, under = A.fall, A.D.tunic, {}


def tunic(*a, **k):
    out = plain_tunic(*a, **k)
    under['f'] = out[1]
    return out


def fall(steps, faces, v, f, *a, log='', **k):
    """The shoulder cloth falls on the shirt that is worn, not only on the body, or the shirt shows through it."""
    if log.endswith('shawl'):
        shirt = np.load(os.path.join(A.WORK, f'teo-{log.split()[0]}-tunic.npy'))
        solid = np.concatenate([steps[-1], shirt])
        steps, faces, k['gap'], k['move'] = [solid, solid], np.concatenate([A.tris(faces), A.tris(under['f']) + len(steps[-1])]), .011, 2
    return plain_fall(steps, faces, v, f, *a, log=log, **k)


A.make_body, A.head, A.fall, A.D.tunic = make_body, head, fall, tunic
SKIN = 'skin_{}_caucasian_{}.jpg'
LEAD = {'L': ((-.06, .10, -.27), (.02, .275, .88)), 'R': ((.03, -.10, -.26), (.24, -.22, 1.02))}  # one hand on the rope
BASE = dict(hair=(34, 26, 22), grip={'L': .3, 'R': .3}, palm=A.FLAT, seed=1, tan=(.80, .64, .52), age=.3)
LOCKS = dict(long=.044, curl=.55, trim=.040, nape=-.080)
CREAM, WHITE, MADDER, INDIGO, OCHRE, BROWN, GREEN = (222, 206, 172), (236, 230, 214), (150, 58, 44), (62, 78, 112), (190, 146, 80), (112, 82, 60), (98, 108, 78)
face = A.face
PEOPLE = {
    'leader': dict(BASE, sex='male', age=.22, build=(.35, -.45), skin=SKIN.format('young', 'male'), tall=1.68, dress='tunic', long=1.02, tunic=CREAM, tstripe=MADDER, trim=MADDER, band=(214, 198, 160), arms=LEAD, grip={'L': .35, 'R': .85}, palm={'L': (1, 0, .1), 'R': (0, 1, .1)}, step=.05, seed=2, beard=.5, tan=(.70, .54, .43), locks=LOCKS,
        face=face(nose__hump_incr=.6, nose__scale_vert_incr=.3, cheek__bones_incr=.5, head__rectangular=.4)),
    'trader': dict(BASE, sex='male', age=.52, build=(.05, .45), skin=SKIN.format('middleage', 'male'), tall=1.66, dress='tunic', long=1.20, tunic=WHITE, tstripe=INDIGO, trim=INDIGO, trim2=OCHRE, shawl=INDIGO, sstripe=OCHRE, arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, seed=4, turn=.14, beard=1., locks=dict(LOCKS, long=.040, recede=.008),
        face=face(nose__hump_incr=.4, nose__volume_incr=.4, head__square=.4, cheek__volume_incr=.3)),
    'porter': dict(BASE, sex='male', age=.08, build=(.7, -.45), skin=SKIN.format('young', 'male'), tall=1.64, dress='kilt', cloth=OCHRE, trim=MADDER, band=MADDER, arms=A.HOLD, palm=A.CUP, grip={'L': .35, 'R': .35}, carry='jar', step=.05, seed=6, tan=(.62, .47, .37), locks=dict(LOCKS, long=.050),
        face=face(nose__scale_vert_incr=.3, chin__prominent_incr=.4, head__oval=.4)),
    'elder': dict(BASE, sex='male', age=.93, build=(-.35, -.4), skin=SKIN.format('old', 'male'), tall=1.60, dress='tunic', long=1.22, tunic=(226, 214, 186), tstripe=BROWN, trim=BROWN, trim2=CREAM, shawl=BROWN, arms=A.DOWN, hair=(156, 150, 142), seed=5, nod=.05, beard=1.5, tan=(.76, .64, .54), locks=dict(LOCKS, long=.036, recede=.014),
        face=face(head__age_incr=.6, nose__hump_incr=.8, cheek__volume_decr=.6, ears__scale_incr=.4)),
    'priest': dict(BASE, sex='male', age=.42, build=(.0, -.1), skin=SKIN.format('middleage', 'male'), tall=1.70, dress='tunic', long=1.24, tunic=WHITE, trim=OCHRE, band=OCHRE, arms=A.HOLD, palm=A.CUP, grip={'L': .3, 'R': .3}, carry='bowl', seed=8, beard=.8, locks=LOCKS,
        face=face(head__oval=.5, nose__hump_incr=.5, eyes__scale_incr=.2)),
    'wife': dict(BASE, sex='female', age=.35, build=(-.1, .2), skin=SKIN.format('young', 'female'), tall=1.57, dress='tunic', long=1.16, wide=.39, tunic=MADDER, tstripe=OCHRE, trim=OCHRE, trim2=MADDER, shawl=CREAM, sstripe=MADDER, arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, seed=9, turn=-.12, tan=(.84, .69, .58), comb=dict(wave=.06), knot=1.05,
        face=face(head__oval=.4, nose__hump_incr=.3, eyes__scale_incr=.2)),
    'girl': dict(BASE, sex='female', age=.05, build=(-.2, -.3), skin=SKIN.format('young', 'female'), tall=1.54, dress='tunic', long=1.12, tunic=INDIGO, tstripe=CREAM, trim=CREAM, arms=A.HOLD, palm=A.CUP, grip={'L': .3, 'R': .3}, carry='jar', step=.03, seed=11, tan=(.76, .60, .49), comb=dict(wave=.04),
        face=face(head__oval=.6, chin__width_decr=.3)),
    'mason': dict(BASE, sex='male', age=.45, build=(.6, .05), skin=SKIN.format('middleage', 'male'), tall=1.63, dress='kilt', cloth=(196, 176, 142), trim=BROWN, arms=A.DOWN, seed=13, beard=.6, tan=(.64, .49, .39), step=.02, locks=LOCKS,
        face=face(nose__width3_incr=.3, head__square=.5, chin__width_incr=.3)),
}
A.PEOPLE = P0.PEOPLE = PEOPLE
build, pose, head_of = A.build, A.pose, A.head_of
P0.build, P0.pose = build, pose

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
