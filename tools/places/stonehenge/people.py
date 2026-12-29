"""The people of Stonehenge and Durrington Walls, about 2500 BCE: bodies from MakeHuman (CC0), dress cut and draped in Blender. Uses the processor only.

    python3.13 -m pip install bpy numpy pillow scipy
    python3.13 tools/places/stonehenge/people.py [name ... | pack]      # writes people.glb, people-colour.webp, people-form.webp
    python3.13 tools/places/look.py stonehenge out/ guide --head        # a quick look at one head

No garment of this time survives in Britain. Bone pins and belt sliders do, and there were skins and plant fibre in plenty, so everybody
wears a long shirt of skin or of coarse plant cloth, and skins bound round the legs. Cut, colours, faces, builds and poses are guesses, and nobody's portrait.
Ancient DNA gives most of them dark hair and brown eyes. The cutting, posing and draping are those of the Teotihuacan model; the beards are those of Petra.
PEOPLE_WORK: folder for unfinished work. HUMAN_PACK: a copy of the body data, if it is already on this computer.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('PEOPLE_WORK', os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-stonehenge'))
import numpy as np  # noqa: E402

_s = importlib.util.spec_from_file_location('draped', os.path.join(HERE, '..', 'teotihuacan', 'people.py'))
A = importlib.util.module_from_spec(_s)
sys.modules['draped'] = A
_s.loader.exec_module(A)
P0 = T = A.P0  # T: the name look.py asks for
P0.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'stonehenge')
P0.WORK = A.WORK = os.environ['PEOPLE_WORK']
plain_head = A.head


def make_body(who):
    b = A.Body({**A.frame(who['sex'], who['age'], {'caucasian': 1.}, *who.get('build', (0, 0)), proportions=.35), **who.get('face', {})})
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


A.make_body, A.head = make_body, head
P0.LOW.update(boots=700)


def woven(ground, stripe=None, coarse=70):
    """Skin, soft and blotched, with seams where the pieces are sewn; or, with `coarse` cloth asked for by a stripe, plain plant fibre."""
    if stripe:
        return cloth(ground, None, 46)
    n = 512
    q = np.stack(np.mgrid[0:n, 0:n], -1).reshape(-1, 2) / n
    p = np.stack([np.cos(q[:, 0] * 2 * np.pi), np.sin(q[:, 0] * 2 * np.pi), np.cos(q[:, 1] * 2 * np.pi), np.sin(q[:, 1] * 2 * np.pi)], 1) / (2 * np.pi)
    big, mid, fine = (A.smooth_noise(np.stack([p[:, 0] + .7 * p[:, 3], p[:, 1] - .6 * p[:, 2], p[:, 2] + .3 * p[:, 1]], 1), f, s).reshape(n, n) for f, s in ((2.2, 1), (8, 2), (60, 3)))
    y, x = np.mgrid[0:n, 0:n]
    seam = np.minimum(np.abs((x + 6 * np.sin(y / 40)) % 256 - 128), np.abs((y + 5 * np.sin(x / 31)) % 512 - 300))
    stitch = (seam < 5) & ((x + y) % 14 < 5)
    c = np.array(ground, float) * (1 + .13 * big + .06 * mid + .035 * fine - .22 * np.exp(-(seam / 2.2) ** 2))[..., None]
    c[stitch] = np.array(ground, float) * .55 + 60
    return np.clip(c, 0, 255)


cloth, A.woven = A.woven, woven
plain_build = A.build


def build(name, who):
    """The same, with skins bound round the feet and the lower legs."""
    parts = plain_build(name, who)
    b = next(p for p in parts if p['name'] == 'body')
    v, t = b['v'], np.asarray(b['t'])
    low = (v[t, 2].max(1) < .44) & (np.abs(v[t, 1]).max(1) < .5)
    ids, inv = np.unique(np.round(v[np.unique(t[low])], 5), axis=0, return_inverse=True)  # one point where the skin's picture is cut
    back = np.full(len(v), -1)
    back[np.unique(t[low])] = inv.reshape(-1)
    f = back[t[low]]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    n, z = A.normals(ids, f), ids[:, 2]
    wrap = np.abs(((z * 9 + .35 * np.arctan2(ids[:, 1] - np.sign(ids[:, 1]) * .09, ids[:, 0])) % 1) - .5) < .07  # thongs wound round the leg
    out = ids + n * (.011 + .004 * A.smooth_noise(ids, 14, who['seed']) - .005 * wrap + .010 * A.step(.40, .43, z))[:, None]
    foot = z < .075
    out[foot, 0] += .010 * np.sign(out[foot, 0] - .02)
    out[:, 2] = np.maximum(out[:, 2], .001)
    tone = np.array(who.get('hide', (104, 76, 54)), float)
    rgb = tone * (1 + .14 * A.smooth_noise(ids, 20, 4) + .07 * A.smooth_noise(ids, 90, 5))[:, None]
    rgb[wrap & ~foot] = tone * .5
    parts.append(dict(v=out, t=f, rgb=np.clip(rgb, 0, 255), name='boots'))
    return parts


A.build = build
SKIN = 'skin_{}_caucasian_{}.jpg'
BASE = dict(hair=(44, 32, 25), grip={'L': .3, 'R': .3}, palm=A.FLAT, seed=1, tan=(.86, .74, .66), age=.3, dress='tunic', long=1.02)
LOCKS = dict(long=.050, curl=.3, trim=.050, nape=-.100)
TAWNY, DEER, DARK, PALE, FLAX, GREY, RUST = (150, 108, 72), (122, 84, 58), (82, 60, 46), (186, 156, 120), (190, 176, 146), (130, 118, 102), (138, 78, 48)
STAFF = {'L': ((-.02, .10, -.28), (.07, .285, .87)), 'R': ((.05, -.10, -.22), (.30, -.24, 1.10))}
PULL = {'L': ((.10, .05, -.20), (.40, .10, 1.02)), 'R': ((.10, -.05, -.20), (.40, -.10, 1.00))}
face = A.face
PEOPLE = {
    'herder': dict(BASE, sex='male', age=.24, build=(.3, -.4), skin=SKIN.format('young', 'male'), tall=1.68, tunic=TAWNY, trim=DARK, arms=STAFF, grip={'L': .3, 'R': .8}, palm={'L': (1, 0, .1), 'R': (0, 1, .1)}, step=.05, seed=2, beard=.5, locks=dict(LOCKS, long=.055),
        face=face(nose__scale_vert_incr=.3, cheek__bones_incr=.4, head__rectangular=.3)),
    'elder': dict(BASE, sex='male', age=.92, build=(-.3, -.35), skin=SKIN.format('old', 'male'), tall=1.62, long=1.14, tunic=GREY, trim=DARK, arms=A.DOWN, hair=(150, 144, 136), seed=5, nod=.05, beard=1.3, hide=(92, 74, 60), locks=dict(LOCKS, long=.050, recede=.014),
        face=face(head__age_incr=.6, nose__hump_incr=.6, cheek__volume_decr=.5, ears__scale_incr=.4)),
    'mason': dict(BASE, sex='male', age=.45, build=(.65, .05), skin=SKIN.format('middleage', 'male'), tall=1.66, long=.94, tunic=DEER, trim=DARK, arms=PULL, palm=A.CUP, grip={'L': .8, 'R': .8}, step=.06, seed=13, beard=.9, band=(150, 128, 96), locks=LOCKS,
        face=face(nose__width3_incr=.3, head__square=.5, chin__width_incr=.3)),
    'archer': dict(BASE, sex='male', age=.10, build=(.35, -.45), skin=SKIN.format('young', 'male'), tall=1.70, long=.90, tunic=RUST, trim=PALE, arms=A.DOWN, seed=8, turn=.12, locks=dict(LOCKS, long=.060, curl=.5),
        face=face(chin__prominent_incr=.3, head__oval=.4)),
    'woman': dict(BASE, sex='female', age=.36, build=(-.05, .1), skin=SKIN.format('young', 'female'), tall=1.57, long=1.18, wide=.39, tunic=FLAX, tstripe=True, trim=DEER, arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, seed=9, turn=-.12, comb=dict(wave=.06),
        face=face(head__oval=.3, eyes__scale_incr=.2)),
    'cook': dict(BASE, sex='female', age=.55, build=(.1, .35), skin=SKIN.format('middleage', 'female'), tall=1.55, long=1.10, tunic=PALE, trim=DARK, arms=A.HOLD, palm=A.CUP, carry='jar', hair=(70, 52, 40), seed=11, comb=dict(wave=.05),
        face=face(cheek__volume_incr=.3, head__round=.3)),
    'girl': dict(BASE, sex='female', age=.03, build=(-.25, -.3), skin=SKIN.format('young', 'female'), tall=1.50, long=1.08, tunic=TAWNY, trim=PALE, arms=A.HOLD, palm=A.CUP, carry='bowl', step=.03, hair=(58, 40, 28), seed=14, comb=dict(wave=.04),
        face=face(head__oval=.5, chin__width_decr=.3)),
    'traveller': dict(BASE, sex='male', age=.55, build=(.1, .2), skin=SKIN.format('middleage', 'male'), tall=1.67, long=1.16, tunic=FLAX, tstripe=True, trim=RUST, arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .12}, seed=4, turn=.14, beard=1., hair=(64, 48, 36), locks=dict(LOCKS, long=.052, recede=.006),
        face=face(nose__hump_incr=.4, head__square=.3)),
}
A.PEOPLE = P0.PEOPLE = PEOPLE
pose, head_of = A.pose, A.head_of
P0.build, P0.pose = build, pose

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
