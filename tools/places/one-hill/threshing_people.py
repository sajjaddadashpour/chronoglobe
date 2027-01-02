"""People of the hill about 1000 BCE: a farmer and his company at the threshing floor, a poor man, a girl and her lamb, an ox. Uses the processor only.

    python3.13 tools/places/one-hill/threshing_people.py [name ... | pack]      # writes crew-threshing.glb, -colour.webp, -form.webp

They are fetched only near the threshing floor and the lane (`crews` in place.json).
What is known. Cloth of about 1000 BCE from the copper mines at Timna is wool, dyed red and blue with plants, some with tassels. The books of Samuel
and Chronicles tell of Araunah the Jebusite (Ornan), who threshed wheat with his four sons and with oxen; and of a poor man's lamb.
What is ours. Every face, body, pose and colour. Nobody here is a portrait. King David is not shown, here or anywhere in this place.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name, *path):
    s = importlib.util.spec_from_file_location(name, os.path.join(HERE, *path))
    m = importlib.util.module_from_spec(s)
    sys.modules[name] = m
    s.loader.exec_module(m)
    return m


C = load('letters_people', 'letters_people.py')
H = load('stonehenge_beasts', '..', 'stonehenge', 'sculptures.py')
N, A, P0, rod = C.N, C.A, C.P0, C.rod
T = P0
P0.STEM = 'crew-threshing'
P0.WORK = A.WORK = os.environ.get('THRESHING_WORK') or os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'people-threshing')
P0.LOW.update(ox=4600, lamb=2600)
os.makedirs(P0.WORK, exist_ok=True)
court_build = C.build
WOOL, SHADE, NOSE = (206, 192, 166), (150, 136, 114), (92, 74, 66)
DUN, DUSK, PALE = (134, 104, 76), (92, 68, 50), (186, 164, 134)
TIMBER, STRAW = (124, 90, 58), (206, 176, 112)


def lamb(G):
    """A lamb of about two months, lying with its legs folded, head up."""
    M = H.mirror(G)
    curl = .0035 * np.sin(G.x * 210 + 2 * np.sin(G.z * 150)) * np.sin(G.y * 230 + 2 * np.sin(G.x * 130))
    trunk = H.join(H.egg(G, (.07, 0, .12), (.125, .078, .092)), H.egg(G, (-.09, 0, .115), (.15, .090, .095)), .05) - .004 * H.ridges(G.x * .7 + G.y + G.z * .4, .022) - curl
    fore = H.chain(M, [(.14, .055, .085, .030), (.235, .060, .030, .017), (.12, .066, .020, .013), (.055, .066, .018, .012)], k=.012)
    hind = H.chain(M, [(-.15, .075, .085, .045), (-.03, .105, .040, .024), (-.14, .112, .022, .014), (-.04, .118, .018, .012)], k=.012)
    neck = H.chain(G, [(.13, 0, .155, .062), (.185, 0, .235, .048), (.205, 0, .285, .041)], .9, k=.03) - curl
    skull = H.join(H.chain(G, [(.200, 0, .305, .044), (.255, 0, .290, .034), (.305, 0, .270, .023)], .86, k=.02), H.egg(G, (.208, 0, .318), (.038, .036, .034)), .02)
    ear = H.egg(H.moved(M, (.190, .062, .302), roll=-26), (0, 0, 0), (.013, .036, .017))
    eye = H.egg(M, (.243, .0335, .305), (.0085, .005, .0075))
    nose = H.egg(G, (.322, 0, .262), (.008, .012, .008))
    tail = H.chain(G, [(-.23, 0, .13, .022), (-.275, .02, .07, .020), (-.285, .03, .03, .012)])
    return [(trunk, WOOL, .03), (np.maximum(fore, -G.z), SHADE, .02), (np.maximum(hind, -G.z), SHADE, .03), (neck, WOOL, .03), (skull, WOOL, .02), (ear, SHADE, .006), (eye, H.DARK, .002), (nose, NOSE, .003), (tail, WOOL, .015)]


def ox(G):
    """A small working ox of the hills, about 1.25 m at the shoulder: level back, deep chest, lowered head, short horns that curve up."""
    M = H.mirror(G)
    j, e, c, near = H.join, H.egg, H.chain, lambda d, w: np.clip(.5 - d / w, 0, 1)
    hair = .0022 * np.sin(G.x * 95 + G.z * 40 + 2.5 * np.sin(G.z * 31 + G.y * 17)) * np.sin(G.z * 70 + 2 * np.sin(G.x * 23))
    trunk = j(j(e(G, (.40, 0, .86), (.34, .235, .345)), e(G, (-.10, 0, .85), (.50, .285, .325)), .14), j(e(G, (-.56, 0, .92), (.30, .235, .285)), e(G, (.36, 0, 1.10), (.30, .115, .145)), .12), .16)
    trunk = j(trunk, c(G, [(.50, 0, 1.13, .085), (.0, 0, 1.12, .080), (-.50, 0, 1.13, .085), (-.74, 0, 1.08, .070)]), .10) - hair
    hip = e(M, (-.52, .150, 1.10), (.085, .055, .060))
    shoulder = e(M, (.40, .160, .86), (.150, .085, .270))
    trunk = j(j(trunk, hip, .10), shoulder, .08)
    a, b, hoof = H.four(M, (.44, .78), (-.62, .84), .130, .047)
    neck = c(G, [(.58, 0, .98, .215), (.82, 0, 1.03, .155), (.98, 0, 1.06, .125)], .62, k=.09) - hair
    dewlap = c(G, [(.58, 0, .66, .050), (.80, 0, .80, .042), (.94, 0, .93, .030)], .36)
    skull = j(c(G, [(1.00, 0, 1.10, .118), (1.15, 0, .97, .095), (1.31, 0, .82, .066)], .84, k=.05), e(G, (1.335, 0, .795), (.058, .066, .054)), .035) - hair * .5
    cheek = e(M, (1.10, .055, .965), (.075, .030, .075))
    skull = j(skull, cheek, .04)
    ear = e(H.moved(M, (.985, .175, 1.085), roll=-22), (0, 0, 0), (.020, .080, .038))
    horn = c(M, [(1.00, .070, 1.185, .033), (1.025, .170, 1.225, .029), (1.075, .245, 1.300, .020), (1.085, .240, 1.385, .007)])
    eye, nose = e(M, (1.125, .090, 1.03), (.018, .011, .014)), e(M, (1.385, .027, .805), (.012, .011, .010))
    tail = c(G, [(-.83, 0, 1.06, .026), (-.90, 0, .80, .017), (-.89, 0, .52, .030), (-.88, 0, .40, .018)])
    over = lambda d, w, tone, up: (d + 9. * (w < .5) + .0005, tone, 1e-4, -.02 - up)
    belly, muzzle = near(G.z - .60 - .05 * np.sin(G.x * 7), .10), near(np.hypot(G.x - 1.36, G.z - .79) - .095, .03)
    back = near(1.10 - G.z, .08) * near(np.abs(M.y) - .09, .05)
    return [(trunk, DUN, .07), (a, DUSK, .06), (b, DUSK, .08), (hoof, H.DARK, .02), (neck, DUN, .11), (dewlap, DUN, .05), (skull, DUN, .06), over(trunk, belly, PALE, .001), over(trunk, back, DUSK, .002), over(skull, muzzle, (164, 140, 112), .001),
            (ear, DUSK, .015), (horn, H.HORN, .01), (eye, H.DARK, .004), (nose, H.DARK, .003), (tail, DUSK, .02)]


BEASTS = {'ox': (ox, (-.98, -.36, -.01), (1.46, .36, 1.43), .0085), 'lamb': (lamb, (-.33, -.17, -.01), (.36, .17, .40), .0034)}


def beast(name):
    fn, lo, hi, step = BEASTS[name]
    s = H.Shape(fn)
    m = H.carve(H.Grid(lo, hi, step), s.dist, s.paint, (90000, 900), far=1)[0]
    rgb = np.asarray(m['rgb'], float)[:, :3]
    return [dict(v=np.asarray(m['v'], float), t=np.asarray(m['f']), rgb=np.clip(rgb, 0, 255), name=name)]


def build(name, who):
    if name in BEASTS:
        return beast(name)
    parts = court_build(name, who)
    hands = next(p for p in parts if p['name'] == 'hands')['v']
    left, right = hands[hands[:, 1] > 0].mean(0), hands[hands[:, 1] < 0].mean(0)
    if who.get('fork'):  # a winnowing fork of wood: a forked branch, held in both hands
        d = (left - right) / np.linalg.norm(left - right)
        end, up = left + d * .62, np.array([0, 0, 1.])
        side = np.cross(d, up)
        side /= np.linalg.norm(side)
        parts.append(rod([right - d * .55, right, (left + right) / 2, left, end], .0150, TIMBER))
        for k in (-1.5, -.5, .5, 1.5):
            parts.append(rod([end - d * .04, end + d * .10 + side * k * .045, end + d * .24 + side * k * .060 + up * .02, end + d * .40 + side * k * .062 + up * .07], [.012, .011, .009, .004], TIMBER, 7))
    if who.get('sieve'):  # a round sieve of wood and gut, with grain in it
        c = (left + right) / 2 + [.10, 0, .03]
        ring = [(.205, 0), (.215, 0), (.218, .075), (.206, .078), (.204, .012), (.10, .010), (.001, .010)]
        parts.append(P0.A.turned(ring, c, TIMBER) if hasattr(P0, 'A') else A.turned(ring, c, TIMBER))
        parts.append(A.turned([(.16, .012), (.12, .030), (.06, .042), (.001, .046)], c, STRAW))
    return parts


C.A.build = build
face, WOMAN, MAN = N.face, N.WOMAN, N.MAN
MADDER, INDIGO, CREAM, UNDYED, BROWN = (150, 56, 44), (58, 76, 112), (222, 210, 182), (188, 168, 134), (110, 82, 60)
GRIP = {'L': .9, 'R': .9}
PEOPLE = {
    'farmer': dict(MAN, age=.74, build=(.15, .2), skin=N.middle('male'), tall=1.66, long=1.06, wide=.40, tunic=INDIGO, tstripe=(222, 210, 182), trim=MADDER, belt=(MADDER, CREAM), arms=A.TALK, palm={'L': (1, 0, .1), 'R': (.3, .4, 1)}, grip={'L': .3, 'R': .10}, hair=(122, 114, 106), seed=41, beard=1.0, band=CREAM,
        face=face(nose__hump_incr=.6, head__oval=.4, cheek__bones_incr=.3)),
    'winnower': dict(MAN, bare=.74, age=.22, build=(.6, -.2), skin=N.young('male'), tall=1.62, long=.80, tunic=UNDYED, tstripe=BROWN, trim=BROWN, belt=(BROWN, CREAM), arms={'L': ((.05, .03, -.25), (.40, .16, 1.30)), 'R': ((.03, -.10, -.26), (.24, -.16, .98))}, palm={'L': (0, -.3, 1), 'R': (0, .4, 1)}, grip=GRIP, fork=True, step=.10, seed=43, beard=.35, band=MADDER,
        face=face(nose__hump_incr=.5, head__rectangular=.3)),
    'driver': dict(MAN, bare=.62, age=.0, build=(-.05, -.4), skin=N.young('male'), tall=1.44, long=.74, tunic=MADDER, tstripe=CREAM, trim=CREAM, belt=(CREAM, INDIGO), arms={'L': A.DOWN['L'], 'R': ((.04, -.12, -.26), (.26, -.20, .98))}, palm={'L': (1, 0, .1), 'R': (0, 1, 0)}, grip={'L': .35, 'R': .92}, staff=1.55, seed=45, step=.08,
        face=face(head__oval=.6, eyes__scale_incr=.3)),
    'sifter': dict(WOMAN, age=.34, build=(.15, .1), skin=N.young('female'), tall=1.57, long=1.10, wide=.38, tunic=CREAM, tstripe=('town', MADDER, INDIGO), trim=MADDER, band=MADDER, belt=(MADDER, CREAM), arms=A.HOLD, palm=A.CUP, grip={'L': .35, 'R': .35}, sieve=True, seed=47, nod=.22,
        face=face(cheek__bones_incr=.3, nose__hump_incr=.4)),
    'father': dict(MAN, age=.44, build=(-.45, -.3), skin=N.middle('male'), tall=1.63, long=.92, tunic=UNDYED, trim=BROWN, belt=(BROWN, UNDYED), arms=A.DOWN, seed=49, beard=.6, nod=.16, turn=.10,
        face=face(cheek__volume_decr=.6, nose__hump_incr=.4, head__oval=.4)),
    'girl': dict(WOMAN, age=.0, build=(-.3, -.35), skin=N.young('female'), tall=1.26, dress='skirt', kneel=True, cloth=MADDER, stripe=CREAM, trim=CREAM, under=True, long=.52, tunic=CREAM, tstripe=(150, 56, 44), arms=A.HOLD, palm=A.INWARD, grip={'L': .25, 'R': .25}, seed=51, nod=.26, comb=dict(wave=.05),
        face=face(head__round=.4, eyes__scale_incr=.4)),
    'ox': dict(beast=True), 'lamb': dict(beast=True),
}
A.PEOPLE = P0.PEOPLE = N.PEOPLE = C.PEOPLE = PEOPLE
pose, head_of = A.pose, A.head_of
P0.build, P0.pose = build, pose

if __name__ == '__main__':
    P0.main([a for a in sys.argv[1:] if a != '--'])
