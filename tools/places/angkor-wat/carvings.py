"""The carved walls of Angkor Wat, carved anew in code. Needs numpy, scipy, embreex, scikit-image and pillow.

    python carvings.py <sheet> [panel ...]      draws the panels of a sheet (all, or the ones named) into the work folder
    python carvings.py pack <sheet>             puts them together for the site

Who stands where, what they wear and hold follows the real walls as Coedes (1911), Glaize and the photographs of the ISEAS archive show them;
every figure is posed and dressed by us, so faces, folds and jewels are ours. Work folder: $CARVINGS or /tmp/carvings.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..'), HERE]
import frieze  # noqa: E402
import herd  # noqa: E402
from frieze import *  # noqa: E402,F403
from frieze import V, Wall, ball, bend, crown, dressed, eyes, extra_arms, flap, hand, jewels, lathe, leaf, line, merge, on_head, posed, sheet, skin, skirt, stamp, write, SLOPE, LOW, SPAN  # noqa: E402

WORK = os.environ.get('CARVINGS', '/tmp/carvings')
OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'angkor-wat')
KS = {'milk': 560, 'hells': 560, 'battles': 416, 'later': 480}  # pixels to the metre
STAND = dict(feet=((.02, .09, -.79), (-.02, -.09, -.79)))


# ---------- what people hold ----------
def spear(h, tilt=.42, up=1.05, down=.75, r=.013):
    d = V([np.sin(tilt), 0, np.cos(tilt)])
    p = h + d * up
    return [line([h - d * down, p], r), lathe([(.012, 0), (.032, .04), (.026, .12), (.001, .22)], p, d, 8)]


def axe(h, tilt=.3, up=.62, down=.40):
    """The phkak: a long haft, curved at the head, with a blade set across it."""
    d, n = V([np.sin(tilt), 0, np.cos(tilt)]), V([np.cos(tilt), 0, -np.sin(tilt)])
    p = [h + d * t for t in np.linspace(-down, up, 6)] + [h + d * (up + .10) - n * .03, h + d * (up + .17) - n * .10, h + d * (up + .19) - n * .19]
    b = h + d * (up - .02)
    return [line(p, .015), leaf(b - n * .07, n + d * .25, .30, .045), leaf(b - n * .05, n - d * .1, .24, .035)]


def sword(h, tilt=.9, long=.72):
    d, n = V([np.sin(tilt), 0, np.cos(tilt)]), V([np.cos(tilt), 0, -np.sin(tilt)])
    return [line([h - d * .10, h + d * .08], .016), line([h + d * .08 - n * .04, h + d * .08 + n * .04], .014), sheet(np.stack([[h + d * (.08 + long * t) + n * w * (.022 + .014 * t) * (1 - t ** 8) + V([0, -.008 * (1 - abs(w)), 0]) for w in (-1, 0, 1)] for t in np.linspace(0, 1, 14)]))]


def bow(h, string, big=.62):
    a = np.linspace(-1, 1, 21)
    x = .16 * (1 - a * a) + .06 * np.abs(a) ** 6 * 2
    L = np.stack([h[0] + x - .16, 0 * a + h[1], h[2] + a * big], 1)
    out = [line(L, .012 + .010 * (1 - np.abs(a)))]
    s = V(string, float) if string is not None else L[[0, -1]].mean(0)
    return out + [line([L[0], s, L[-1]], .006), line([s, h + [.16, 0, 0]], .007)] if string is not None else out + [line(L[[0, -1]], .006)]


def shield(c, r=.27, long=1.0, tilt=0.):
    """Round or long, domed, with a studded rim and a star."""
    out = [lathe([(.001, .10), (r * .16, .095), (r * .20, .072), (r * .62, .055), (r * .70, .062), (r * .78, .045), (r * .95, .02), (r, .03), (r * 1.04, 0)], (0, 0, 0), (0, -1, 0), 40)]
    a = np.arange(16) / 16 * 2 * np.pi
    out += [ball((np.cos(t) * r * .87, -.045, np.sin(t) * r * .87), .015, 5) for t in a]
    out += [leaf((np.cos(t) * r * .18, -.07, np.sin(t) * r * .18), (np.cos(t), 0, np.sin(t)), r * .42, r * .07) for t in a[::2]]
    v, f = merge(out)
    v = v * [1, 1, long]
    R = np.array([[np.cos(tilt), 0, np.sin(tilt)], [0, 1, 0], [-np.sin(tilt), 0, np.cos(tilt)]])
    return [(v @ R.T + V(c, float), f)]


def parasol(r=.42, staff=1.5, tiers=1, at=(0, 0, 0), lean=0.):
    """Ribbed silk on a tall staff, with a hem that hangs and a pointed top. at: the foot of the staff."""
    g = r / .42
    out = [line([(0, 0, 0), (0, 0, staff + .1 * g)], .014 * g + .002)]
    for i in range(tiers):
        q, z = r * (1 - .24 * i), staff + i * .17 * r / .42
        k = r / .42
        rib = lambda t: .022 * np.cos(t * 26)
        out.append(lathe([(.012, z + .150 * k), (q * .30, z + .118 * k), (q * .66, z + .062 * k), (q * .97, z)], n=104, wave=rib))
        out.append(lathe([(q * .98, z + .006), (q * 1.02, z - .008), (q * 1.0, z - .02), (q * .985, z - .075 * k), (q * 1.0, z - .085 * k), (q * .97, z - .09 * k)], n=104, wave=lambda t: .010 * np.cos(t * 26)))
        a = np.arange(26) / 26 * 2 * np.pi
        out += [ball((q * .985 * np.cos(t), q * .985 * np.sin(t), z - .10 * k), (.012, .012, .020), 5) for t in a if np.sin(t) < .2]
    top = staff + (tiers - 1) * .17 * r / .42 + .150 * r / .42
    out.append(lathe([(.034 * g, -.01 * g), (.026 * g, .02 * g), (.040 * g, .045 * g), (.018 * g, .08 * g), (.022 * g, .10 * g), (.001, .18 * g)], (0, 0, top), n=10))
    v, f = merge(out)
    c, s = np.cos(lean), np.sin(lean)
    return [(v @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]).T + V(at, float), f)]


def fan(staff=1.1, at=(0, 0, 0), lean=0., kind='palm'):
    """Tall court fans: a pleated leaf, a round of peacock feathers, or a fly whisk that bends over."""
    s = staff
    out = [line([(0, 0, 0), (0, 0, s)], .012)]
    if kind == 'whisk':
        t = np.linspace(0, 1, 16)
        for i in range(7):
            q = (i - 3) / 3
            L = herd.smooth([(0, 0, s - .02, .02), (.05, 0, s + .13, .02), (.17, 0, s + .17 + .02 * q, .02), (.27 + .02 * q, 0, s + .03, .02), (.30 + .06 * q, 0, s - .20 - .05 * (1 - q * q), .02)], 4)[:, :3]
            out.append(line(L - [0, .03 * (1 - abs(q)), 0], .016 * np.sin(np.pi * (np.linspace(0, 1, len(L)) * .8 + .15)) + .004, 6))
    else:
        w, h = (.13, .34) if kind == 'palm' else (.20, .36)
        a, q = np.meshgrid(np.linspace(-1, 1, 49), np.linspace(0, 1, 16))
        ang = a * (1.25 if kind == 'palm' else 1.5)
        rr = q * (h if kind == 'palm' else h * .92)
        out.append(sheet(np.stack([np.sin(ang) * rr * (w / h * 1.6 if kind == 'palm' else 1), -.014 * np.abs(np.sin(a * 17)) * q - .012 * (q > .88) - .01, s + np.cos(ang) * rr + .05], 2)))
        out.append(ball((0, -.02, s + .03), (.035, .02, .035), 6))
        if kind != 'palm':
            out += [ball((np.sin(t) * h * .80, -.035, s + .05 + np.cos(t) * h * .80), .018, 6) for t in np.linspace(-1.35, 1.35, 9)]
    v, f = merge(out)
    c, n = np.cos(lean), np.sin(lean)
    return [(v @ np.array([[c, 0, n], [0, 1, 0], [-n, 0, c]]).T + V(at, float), f)]


def banner(staff=1.5, at=(0, 0, 0), lean=0., long=.42):
    u, h = np.meshgrid(np.linspace(0, 1, 24), np.linspace(-1, 1, 9))
    out = [line([(0, 0, 0), (0, 0, staff)], .012), lathe([(.012, 0), (.03, .03), (.001, .16)], (0, 0, staff), n=8)]
    for k in range(2):
        z = staff - .12 - .22 * k
        out.append(sheet(np.stack([-u * long, -.015 - .02 * np.sin(u * 9), z + h * .09 * (1 - u) + .05 * np.sin(u * 5) - .10 * u], 2)))
    v, f = merge(out)
    c, n = np.cos(lean), np.sin(lean)
    return [(v @ np.array([[c, 0, n], [0, 1, 0], [-n, 0, c]]).T + V(at, float), f)]


# ---------- people ----------
def person(kind='man', wear='short', head='crop', rich=False, hold=None, wild=False, seed=0, sit=False, **pose):
    """One dressed figure, ready for stamp(). hold(b): what is in the hands, as a list of shapes."""
    b = posed(kind, **pose)
    parts = [skin(b), eyes(b, wild)] + crown(b, kind=head) + (jewels(b) if kind != 'thin' else [])
    if wear == 'short':
        parts += [dressed(b), flap(b, seed=seed), flap(b, front=False, wide=.05, long=.30, seed=seed + 2)]
    elif wear == 'long':
        parts += [skirt(b), flap(b, seed=seed, long=.52, wide=.06)]
    elif wear == 'bell':  # the Syam Kuk: a skirt that swings out like a bell
        parts += [skirt(b, low=.30, high=.70, flare=.16, folds=34)] + belts(b)
    if rich:
        parts += chains(b)
    if hold:
        parts += hold(b)
    if sit:  # whoever sits is placed by the seat, not by the feet
        v, f = merge(parts)
        return [(v - b.hip + [0, 0, .10], f)], b
    return parts, b


def belts(b):
    c = b.at('spine05') + [0, 0, .08]
    out = [lathe([(.150, -.02), (.168, 0), (.150, .02)], c, n=30)]
    for t in np.linspace(-1.2, 1.2, 9):
        out.append(line([c + V([np.sin(t) * .17, -np.cos(t) * .30, -.01]), c + V([np.sin(t) * .24, -np.cos(t) * .36, -.30])], [.012, .020], 6))
        out.append(ball(c + V([np.sin(t) * .245, -np.cos(t) * .37, -.33]), .024, 6))
    return out


def chains(b):
    """Two jewelled strings that cross on the chest, and a belt with pendants."""
    L, R, c = b.at('upperarm01.L') + [0, 0, .04], b.at('upperarm01.R') + [0, 0, .04], b.at('spine03')
    f = np.cross(R - L, [0, 0, 1.])
    f /= -np.linalg.norm(f) or 1
    f = f if f @ (b.at('jaw') - b.at('neck03')) > 0 else -f
    t = np.linspace(0, 1, 12)[:, None]
    side_ = (R - L) / np.linalg.norm(R - L)
    out = []
    for s, a in ((1, L), (-1, R)):
        q = c + side_ * s * .13 + f * .10 - [0, 0, .06]
        p = a + (q - a) * t + f * (.05 + .13 * np.sin(np.pi * t ** .8))
        out.append(line(p, .010, 6))
    out.append(ball(c + f * .19 + [0, 0, .06], (.024, .024, .030), 7))
    return out


WALK = lambda p, big=.30: dict(feet=((.04 + big * np.sin(p), .09, -.765 + .035 * (np.sin(p) < 0)), (.02 - big * np.sin(p), -.09, -.765 + .035 * (np.sin(p) > 0))), toes=(.0 if np.sin(p) > 0 else .5, .0 if np.sin(p) < 0 else .5))


def soldier(p=1.0, head='helmet', arm='spear', kind='strong', wear='short', seed=0, nod=.0, tilt=.42, look=.55):
    """One of the ranks, in step with the others."""
    rng = np.random.default_rng(seed)
    j = lambda k: rng.normal(0, k)
    arms = ((.30 + j(.02), .08, .40 + j(.02)), (.22 + j(.02), -.27, .20 + j(.03)))
    hold = {'spear': lambda b: spear(hand(b, 'R'), tilt), 'axe': lambda b: axe(hand(b, 'R'), tilt), 'sword': lambda b: sword(hand(b, 'R'), -.2), 'bow': lambda b: bow(hand(b, 'R'), None),
            'shield': lambda b: spear(hand(b, 'R'), tilt) + shield(b.at('spine02') + V([-.12, -.40, -.02]), .24, 1.25, .1)}[arm]
    return person(kind, wear, head, hold=hold, seed=seed, lean=.05 + j(.02), twist=.7, look=look + j(.08), nod=nod + j(.03), arms=arms, **WALK(p))[0]


# ---------- things in the background ----------
def tree(W, x, z, wide, high, kind=0, up=.009, seed=0):
    """A tree as the carvers drew it: a trunk, a pointed crown packed with leaves or fronds."""
    k = W.k
    X = (np.arange(W.w) + .5) / k - x
    Y = W.high - (np.arange(W.h) + .5) / k - z
    c0 = max(0, int((x - wide) * k)), min(W.w, int((x + wide) * k))
    r0 = max(0, int((W.high - z - high * 1.05) * k)), min(W.h, int((W.high - z) * k))
    if c0[0] >= c0[1] or r0[0] >= r0[1]:
        return W
    X, Y = np.meshgrid(X[c0[0]:c0[1]], Y[r0[0]:r0[1]])
    b = .30 * high
    t = np.clip((Y - b) / (high - b), 0, 1)
    half = wide / 2 * np.sin(np.pi * np.clip(t * .82 + .18, 0, 1)) ** .8
    inside = (Y > b) & (np.abs(X) < half) & (t < 1)
    if kind == 0:  # leaves in rows that point away from the heart of the tree, between branches
        s = wide * .085
        y0 = Y - b + .16 * high
        r, a = np.hypot(X, y0), np.arctan2(X, y0)
        q = r / (s * .85)
        row = np.floor(q)
        n = np.maximum(np.round((row + .6) * 8.4), 5)  # leaves in a full round of this row
        u = a / (2 * np.pi) * n + .5 * (row % 2)
        c, d = u - np.floor(u) - .5, q - row
        w = .46 * np.sin(np.pi * np.clip(d * .86 + .10, 0, 1)) ** .7
        h = np.sqrt(np.clip(1 - (c / w) ** 2, 0, 1)) * (.55 + .45 * d) - .30 * np.exp(-(c / .07) ** 2) * (np.abs(c) < w)
        h = np.where(np.abs(X) < wide * .012, 1.05, h)
    else:  # fronds that rise from the trunk like feathers
        a = np.arctan2(np.abs(X), Y - b * .9)
        r = np.hypot(X, Y - b * .9)
        f = np.abs(np.sin(a * 11 + 1.5 * r / high))
        h = np.clip(.15 + .85 * f ** .7, 0, 1) * (.72 + .28 * np.cos(r / wide * 95 + f * 9)) + .25 * np.clip((f - .975) / .025, 0, 1)
    edge = np.clip((half - np.abs(X)) / .008, 0, 1) * np.clip((Y - b) / .008, 0, 1)
    trunk = np.clip(1 - np.abs(X + .01 * np.sin(Y * 20)) / (wide * .055), 0, 1) ** .5 * (Y < b + .12 * high) * (.85 + .15 * np.sin(Y * 160))
    z1 = np.where(inside, up * (.35 + .65 * h) * np.sqrt(edge), 0)
    z1 = np.maximum(z1, up * 1.05 * trunk)
    W.z[r0[0]:r0[1], c0[0]:c0[1]] = np.where(z1 > 0, np.maximum(W.z[r0[0]:r0[1], c0[0]:c0[1]], .002 + z1), W.z[r0[0]:r0[1], c0[0]:c0[1]])
    return W


# ---------- the king's wall: the march to Mount Shivapada ----------
K = 620
_kept = {}


def kept(name, make, size, k, **kw):
    """A stamp is pressed once and used again wherever the ranks repeat it."""
    key = name, size, k, tuple(sorted(kw.items()))
    if key not in _kept:
        s = stamp(make(), size, k, **kw)
        _kept[key] = s
    return _kept[key]


def rank(W, x0, x1, z, step, size, who, base, deep=.017, wrap=False):
    n = max(1, round((x1 - x0) / step))
    for i in range(n):
        name, make = who[i % len(who)]
        W.put(kept(name, make, size, W.k, deep=deep), x0 + (i + .5) * (x1 - x0) / n, z, base, wrap=wrap)


HEADS = ('helmet', 'helmet', 'knot', 'crop')


def men(arm, head, p, n=4, tilt=.42, wear='short', at=0):
    return [(f'{arm}-{head}-{i}-{p}-{tilt}-{wear}', (lambda i=i: soldier(p, head, arm, seed=at + i, tilt=tilt, wear=wear))) for i in range(n)]


def chief(W, x, z=.38, size=.335, trunk='up', stride=.5, pose=0, parasols=5, head='cone', seed=0, fans=True):
    """A commander on a war elephant, the driver before them, parasols, fans and banners behind."""
    g = lambda u, v: (x + u * size, z + v * size)
    foot_ = .42
    rows = {5: [(-.62, 1.62), (-.34, 1.76), (.0, 1.86), (.42, 1.74), (.80, 1.60)], 3: [(-.40, 1.64), (.05, 1.80), (.48, 1.62)],
            15: [(-.80, 1.38), (-.90, 1.54), (-.76, 1.68), (-.58, 1.52), (-.44, 1.72), (-.22, 1.62), (-.14, 1.82), (.12, 1.70), (.22, 1.86), (.42, 1.62), (.56, 1.78), (.70, 1.50), (.86, 1.66), (.96, 1.46), (1.06, 1.60)]}[parasols]
    r = .16 if parasols < 15 else .135
    for u, top in rows:
        W.put(kept(f'parasol{round(top - foot_, 2)}{r}', lambda: parasol(r, top - foot_ - z * 0), 1., W.k, deep=.011), x + u * .62, foot_ + .0, .002)
    if fans:
        for u, kind, top in ((-.70, 'palm', 1.10), (-.86, 'whisk', 1.02), (.78, 'round', 1.12)):
            W.put(kept('fan' + kind, lambda: fan((top - foot_) / .36, kind=kind), .36, W.k, deep=.010), x + u, foot_, .002)
    e = kept(f'elephant-{trunk}-{stride}', lambda: herd.elephant(trunk, stride), size, W.k, deep=.032)
    W.put(e.fade(.10 * W.k, .40 * W.k, .25), x, z, .005)
    # the driver on the neck
    drive = lambda: person('man', 'short', 'knot', sit=True, hold=lambda b: hook(b), lean=.35, twist=.6, look=.7, arms=((.38, .08, .20), (.30, -.25, .38)), feet=((.10, .30, -.55), (.10, -.30, -.55)), knees=((1, .6, -.2), (1, -.6, -.2)), toes=(.7, .7))[0]
    W.put(kept('driver', drive, size * .95, W.k, deep=.020), *g(.98, 2.26), .022)
    W.put(kept('howdah', lambda: herd.howdah((0, 0, 0)), size, W.k, deep=.017), *g(-.05, 2.14), .021)
    P = [  # three ways a commander stands: bow drawn, spear raised, axe on the shoulder
        dict(feet=((.36, .10, -.60), (-.22, -.10, -.76)), arms=((.46, .02, .46), (.02, -.42, .44)), elbows=((.2, .5, -.6), (-1, -.4, .2)), lean=.05, twist=1.0, look=.5),
        dict(feet=((.42, .10, -.46), (-.12, -.10, -.78)), arms=((.40, .10, .30), (.16, -.36, .74)), elbows=((0, .5, -1), (-.8, -.6, -.2)), lean=-.05, twist=1.1, look=.45),
        dict(feet=((.18, .10, -.78), (-.30, -.10, -.72)), arms=((.34, .16, .16), (-.10, -.40, .10)), elbows=((0, .6, -1), (-1, -.8, 0)), lean=.0, twist=.95, look=.6)][pose]
    H = [lambda b: bow(hand(b, 'L'), hand(b, 'R'), .55), lambda b: spear(hand(b, 'R'), 1.25, .62, .62) + shield(hand(b, 'L') + V([.06, .05, 0]), .20), lambda b: axe(hand(b, 'R'), -.35, .72, .45) + shield(hand(b, 'L') + V([.05, .05, 0]), .20)][pose]
    c = kept(f'chief-{pose}-{head}', lambda: person('strong', 'short', head, rich=True, hold=H, seed=seed, **P)[0], size * 1.04, W.k, deep=.028)
    W.put(c, *g(-.10, 2.20), .024)
    return W


def hook(b):
    h = hand(b, 'R')
    return [line([h + V([-.05, 0, -.18]), h + V([.10, 0, .34])], .013), line([h + V([.10, 0, .34]) + .07 * V([np.sin(t), 0, 1 - np.cos(t)]) for t in np.linspace(0, 3.6, 9)], .011)]


def march(wide, seed, arm='spear', heads=('helmet', 'knot'), p=1.15, tilt=.42, small=.295, step=.155, back=True):
    """The ground of leaves and two or three ranks of men in step."""
    W = Wall(wide, 2.0, K)
    W.leaves(0, 2.0, .10, .0022, seed)
    rng = np.random.default_rng(seed)
    x = -.1
    while x < wide + .1:  # the wood the army marches through
        w = rng.uniform(.34, .50)
        tree(W, x, .40, w, rng.uniform(1.15, 1.55), int(rng.random() < .4), .0075)
        x += w * .86
    W.band(.022, .044, .012)
    return W


def foot(W, x0, x1, arm, heads, p=1.15, tilt=.42, size=.295, step=.150, ranks=3):
    for r in range(ranks)[::-1]:
        rank(W, x0 + step * .5 * (r % 2), x1 + step * .5 * (r % 2), .035 + .062 * r, step, size * (1 - .02 * r), men(arm, heads[r % len(heads)], p + (.0 if r % 2 == 0 else np.pi), 4, tilt), .013 - .0045 * r, .018, wrap=False)
    return W


def chief_a():
    W = march(2.633, 1)
    chief(W, 1.12, pose=0, trunk='grab')
    return foot(W, -.1, 2.75, 'spear', ('helmet', 'helmet', 'crop'))


def chief_b():
    W = march(2.65, 2)
    chief(W, 1.18, pose=1, trunk='up', stride=-.5)
    return foot(W, -.1, 2.75, 'axe', ('crop', 'crop', 'helmet'), tilt=.25)


def chief_c():
    W = march(2.102, 3)
    chief(W, .92, pose=2, trunk='curl', stride=-.5, parasols=3)
    return foot(W, -.1, 2.2, 'shield', ('helmet', 'knot', 'helmet'), tilt=.5)


def chief_d():  # the king: fifteen parasols
    W = march(2.871, 4)
    chief(W, 1.55, pose=2, trunk='low', parasols=15, size=.345, fans=True)
    return foot(W, -.1, 2.98, 'spear', ('knot', 'helmet', 'knot'), tilt=.35)


def rider(W, x, z, size, gait, up, pose, base=.016):
    s = herd.seat_of(up)
    W.put(kept(f'horse-{gait}-{up}', lambda: herd.horse(gait, up), size, W.k, deep=.030), x, z, base)
    P = dict(feet=((.22, .28, -.50), (.20, -.28, -.52)), knees=((1, .5, 0), (1, -.5, 0)), toes=(.4, .4), lean=.0, twist=.9, look=.6)
    A = [dict(arms=((.40, .10, .16), (.04, -.40, .74)), elbows=((0, .5, -1), (-1, -.5, .2))), dict(arms=((.38, .08, .14), (.30, -.30, .12)))][pose]
    H = [lambda b: sword(hand(b, 'R'), 1.1, .60), lambda b: axe(hand(b, 'R'), .2, .55, .2)][pose]
    W.put(kept(f'rider-{pose}', lambda: person('strong', 'short', ('cone', 'helmet')[pose], rich=True, sit=True, hold=H, **P, **A)[0], size * 1.02, W.k, deep=.024), x + s[0] * size, z + (s[2] - .10) * size, base + .020)


def riders(wide, seed, spots):
    W = march(wide, seed)
    foot(W, -.1, wide + .1, 'spear', ('helmet', 'crop', 'helmet'), tilt=.3)
    for i, (x, gait, up, pose) in enumerate(spots):
        for u in (-.16, .10):
            W.put(kept(f'parasol-r{u}', lambda: parasol(.17, .62 + .1 * (u > 0)), 1., W.k, deep=.011), x + u, .62, .010)
    for x, gait, up, pose in spots:
        rider(W, x, .055, .47, gait, up, pose)
    return W


def riders_a():
    return riders(1.981, 5, [(.72, 'run', 12, 0), (1.50, 'rear', 22, 1)])


def riders_b():
    return riders(1.775, 6, [(.60, 'rear', 20, 1), (1.32, 'run', 12, 0)])


def officer():
    """The Syam Kuk at the head of the army: feathers in rows on their heads, skirts like bells, spears held anyhow."""
    W = march(2.202, 7)
    chief(W, .85, pose=1, trunk='curl', parasols=3, head='three', size=.325)
    rng = np.random.default_rng(3)
    n = 13
    for r in (1, 0):
        for i in range(n):
            q = (i * 5 + r * 3) % 6
            make = lambda: soldier(.7 + .5 * (q % 3) - 1.4 * (q % 2), 'plume', ('spear', 'spear', 'shield')[q % 3], ('strong', 'man')[q % 2], 'bell', q, tilt=.1 + .16 * (q % 4), look=.35 + .25 * (q % 3))
            W.put(kept(f'syam{q}', make, .315, W.k, deep=.019), (i + .5 + .5 * r) * 2.202 / n + rng.normal(0, .008), .035 + .065 * r, .014 - .006 * r)
    return W


def women():
    """Ladies of the palace under the trees, on foot and in a covered litter."""
    W = Wall(1.789, 1.25, K)
    W.leaves(0, 1.25, .08, .0018, 8)
    for i, x in enumerate((.06, .36, .68, .98, 1.30, 1.62)):
        tree(W, x, .30, .33, .93, i % 2, .010)
    W.band(.022, .044, .012)
    G = [((.30, .12, .30), (.30, -.18, .28)), ((.34, .06, .46), (.12, -.30, .02)), ((.26, .16, .20), (.32, -.22, .52))]
    hold = [lambda b: tray(b), lambda b: flower(b), lambda b: flower(b, 'R')]
    lady = lambda i: person('woman', 'long', ('plume3', 'knot', 'three')[i % 3], hold=hold[i % 3], look=(.7, 1.2, .3)[i % 3], twist=.9, lean=.02, arms=G[i % 3], grip=(.45, .45), feet=((.14, .08, -.77), (-.12, -.08, -.77)))[0]
    for i in range(9):
        if i not in (5, 6):
            W.put(kept(f'lady-{i % 3}-b', lambda: lady(i + 1), .330, W.k, deep=.018), .16 + i * .195, .115, .004)
    # the litter: a pole on two shoulders, a carved seat under a roof, a princess looking out
    bear = lambda q: person('strong', 'short', 'crop', arms=((.30, .10, .62), (.12, -.20, .60)), look=.5, twist=.6, lean=.08, **WALK(q))[0]
    for x, q in ((.90, 1.1), (1.50, 1.1), (1.02, -1.1), (1.62, -1.1)):
        W.put(kept(f'bearer{q}', lambda: bear(q), .345, W.k, deep=.018), x, .045, .008)
    pole = [line([(-.42, 0, .02), (.42, 0, .02)], .014)] + herd.naga((.42, 0, .03), 3, .10, .024, -.6)
    seat = [line(np.stack([t * .20, 0 * t - .05, .0 + .05 * t * t], 1), .013) for t in [np.linspace(-1, 1, 11)]] + [line([(s * .19, -.05, .04), (s * .19, -.05, .29)], .009) for s in (-1, 1)]
    roof = [sheet(np.stack([X_ * (.27 - .16 * h), -.08 + .03 * h - .006 * np.abs(np.sin(X_ * 26)), .28 + .15 * h ** .7 - .02 * X_ ** 2 * (1 - h)], 2)) for X_, h in [np.meshgrid(np.linspace(-1, 1, 81), np.linspace(0, 1, 14))]] + [leaf((x, -.08, .42), (0, 0, 1), .05, .014) for x in np.linspace(-.10, .10, 6)]
    W.put(stamp(pole + seat + roof, 1., W.k, deep=.018), 1.24, .47, .018)
    sit = lambda: person('woman', 'short', 'three', sit=True, rich=True, look=1.1, twist=1.2, arms=((.26, .20, .10), (.06, -.40, .05)), feet=SIT[0], knees=SIT[1], toes=(.8, .2), grip=(.4, .3))[0]
    W.put(kept('princess', sit, .235, W.k, deep=.018), 1.22, .49, .022)
    for i in (1, 2, 4):
        W.put(kept(f'lady-{i % 3}', lambda: lady(i), .350, W.k, deep=.021), (.10, .30, 0, 0, .56)[i], .035, .012)
    W.put(kept('fanpalm-l', lambda: fan(1.35, kind='palm', lean=.12), .36, W.k, deep=.012), .60, .30, .014)
    return W


SIT = (((.30, .12, -.10), (.22, -.12, -.06)), ((.2, .3, 1), (.3, -1, .05)))  # the ease of kings: one knee up, the other on the seat


def tray(b):
    c = (hand(b, 'L') + hand(b, 'R')) / 2 + [.03, 0, .05]
    return [lathe([(.02, -.04), (.05, -.03), (.13, 0), (.14, .012), (.02, .014)], c, n=20)] + [ball(c + V(o), .038, 7) for o in ((-.05, -.04, .04), (.05, -.04, .04), (0, -.02, .08))]


def flower(b, s='L'):
    h = hand(b, s)
    t = np.linspace(0, 1, 8)
    e = h + V([.05, 0, .26])
    return [line(np.stack([h[0] - .04 + .09 * t + .04 * np.sin(t * 3), 0 * t + h[1], h[2] - .10 + .36 * t], 1), .009, 6)] + [leaf(e, (np.sin(a), -.2, np.cos(a)), .11, .026) for a in (-.8, -.4, 0, .4, .8)]


def seated(head='knot', kind='man', look=.6, arms=None, rich=False, hold=None, wear='short', flat=False, **kw):
    f, k = SIT if not flat else (((.20, .16, -.06), (.24, -.14, -.05)), ((.5, 1, .05), (.5, -1, .05)))
    return person(kind, wear, head, sit=True, rich=rich, hold=hold, look=look, twist=kw.pop('twist', .9), feet=f, knees=k, toes=(.6, .2), arms=arms or ((.24, .14, .26), (.24, -.18, .24)), **kw)[0]


def king(size_name='king'):
    return seated('cone', 'strong', .95, ((.40, .16, .34), (.18, -.42, .06)), True, lambda b: [line([hand(b, 'L') + V([0, 0, .10]) + .07 * V([np.sin(t), 0, -np.cos(t)]) for t in np.linspace(0, 5.4, 12)], [.010] * 9 + [.018, .014, .004])], twist=1.25, grip=(.6, .25), lean=.0)


def throne(w=.62, h=.26):
    """A low seat on lion legs with snake heads at its ends."""
    t = np.linspace(-1, 1, 21)
    out = [line(np.stack([t * w, 0 * t - .05, z + .05 * np.abs(t) ** 3], 1), r) for z, r in ((h, .034), (h - .06, .020), (.05, .030))]
    out += [leaf((x, -.06, h - .09), (0, 0, -1), .09, .034) for x in np.linspace(-w * .86, w * .86, 11)]
    out += [lathe([(.05, 0), (.036, .03), (.05, .07), (.03, .10)], (x, -.03, .05), n=12) for x in np.linspace(-w * .85, w * .85, 7)]
    for s in (-1, 1):
        out += herd.naga((s * w * .98, -.04, h), 5, .20, .045, -s * .35)
    return out


def audience():
    """King Suryavarman on Mount Shivapada, among fans and parasols, his ministers on their knees with a hand on the heart."""
    W = Wall(1.525, .75, K)
    W.leaves(0, .75, .07, .0018, 9)
    tree(W, 1.48, .20, .26, .56, 1, .008)
    for i, (x, top, r) in enumerate(((.42, .62, .11), (.56, .55, .10), (.68, .645, .12), (.98, .645, .12), (1.10, .55, .10), (1.22, .62, .11), (1.34, .52, .10), (.83, .665, .13))):
        W.put(kept(f'aparasol{top}{r}', lambda: parasol(r, top - .16 - .035), 1., W.k, deep=.009), x, .16, .002)
    for x, kind, l in ((.40, 'round', -.10), (.55, 'whisk', -.05), (.64, 'palm', -.16), (1.08, 'palm', .16), (1.20, 'round', .06)):
        W.put(kept(f'afan{kind}{l}', lambda: fan(1.35, kind=kind, lean=l), .23, W.k, deep=.009), x, .19, .006)
    bow_ = ((.26, .06, .34), (.22, -.10, .32))
    for i, x in enumerate((.09, .22, .35, .48)):  # the words of the king's order stand in the clear place at the upper left
        if x > .3:
            W.put(kept(f'min{i % 2}', lambda: seated(('knot', 'crop')[i % 2], 'man', .7 + .3 * (i % 2), bow_, lean=.10, flat=True), .215, W.k, deep=.015), x, .245, .008)
        W.put(kept(f'min2{i % 2}', lambda: seated(('crop', 'helmet')[i % 2], 'man', .5, bow_, lean=.14, flat=True), .225, W.k, deep=.017), x + .06, .075, .014)
    for i, x in enumerate((1.17, 1.30, 1.43)):
        W.put(kept(f'min{i % 2}', lambda: None, .215, W.k, deep=.015).flip(), x, .245, .008)
        W.put(kept(f'min2{i % 2}', lambda: None, .225, W.k, deep=.017).flip(), x - .02, .075, .014)
    W.put(stamp(throne(.60, .30), .40, W.k, deep=.018), .83, .045, .010)
    W.put(kept('king', king, .385, W.k, deep=.028), .81, .185, .020)
    return W.band(.018, .036, .010)


# ---------- people who fight, fly, pull and suffer ----------
def heads(b, n=5, tiers=1, gap=.15):
    """Further heads of a demon or a god beside and above the first, for those the stories give more than one."""
    m = b.part == 'head'
    v, f = merge([skin(b, m), eyes(b, True)] + crown(b, kind='helmet'))
    out, c = [], b.at('head')
    for t in range(tiers):
        k = .92 * .80 ** t
        for i in range(1, n // 2 + 1 - t // 2):
            for s in (-1, 1):
                p = (v[:, :] - c) * k * [.9, 1, 1] + c + [s * i * gap * .80 ** t, .12 * i + .05, .24 * t]
                out.append((p, f))
        if t:
            out.append(((v - c) * k + c + [0, .05, .24 * t], f))
    return out


def monkey(b):
    """Muzzle, round ears, crest and tail for a warrior of the monkey army."""
    c, face = b.at('head'), b.at('jaw')
    p = b.v[:frieze.SKIN][b.part == 'head']
    x1, top = p[:, 0].max(), p[:, 2].max()
    z = b.eyes[0][:, 2].mean() - .085
    g = lambda v, f: (on_head(b, v), f)
    t = np.linspace(0, 1, 14)
    h = b.at('spine05')
    out = [g(*ball((x1 - .035, 0, z + .035), (.075, .062, .055), 10)), g(*line([(x1 + .035, -.030, z + .034), (x1 + .010, -.062, z + .022), (x1 - .035, -.070, z + .026)], .006, 6))]
    out += [g(*ball((x1 - .115, s * .105, z + .11), (.040, .018, .048), 8)) for s in (-1, 1)]
    out += [g(*leaf((x1 - .10 - .035 * i, 0, top - .02 - .012 * i * i * .5), (-.35 - .1 * i, 0, 1), .10, .024)) for i in range(5)]
    out.append(line(h + np.stack([-.12 - .32 * np.sin(t * 2.6), 0 * t - .02, .04 + .30 * t + .22 * np.sin(t * 5)], 1), .022 - .010 * t, 8))
    return out


def wings(b, r=.62):
    """Garuda: beak, crest, wings in three rows of feathers, tail."""
    p = b.v[:frieze.SKIN][b.part == 'head']
    x1 = p[:, 0].max()
    z = b.eyes[0][:, 2].mean() - .050
    out = [(on_head(b, v), f) for v, f in (line([(x1 - .03, 0, z + .03), (x1 + .05, 0, z + .02), (x1 + .085, 0, z - .025)], [.045, .030, .004], 10),)]
    for s in (-1, 1):
        o = b.at('spine01') + [s * .10, .12, .02]
        for row, (l, w, n) in enumerate(((1.0, .055, 9), (.70, .05, 8), (.42, .045, 7))):
            for i in range(n):
                a = -1.9 + 2.5 * i / (n - 1)
                d = V([s * np.cos(a * .8), 0, -np.sin(-a) if a < 0 else np.sin(a) * .8])
                out.append(leaf(o + [0, -.03 * row, 0], d, r * l * (1 - .12 * abs(i / (n - 1) - .5)), w))
    c = b.at('spine05')
    out += [leaf(c + [0, .15, 0], (np.sin(a), 0, -np.cos(a)), r * .8, .05) for a in np.linspace(-1.1, 1.1, 9)]
    return out


F = {  # poses for crowds; feet, arms and so on as posed() takes them
    'lunge': dict(feet=((.42, .10, -.62), (-.40, -.10, -.66)), arms=((.44, .06, .30), (-.05, -.40, .70)), elbows=((0, .5, -1), (-1, -.5, .2)), lean=.15, twist=.9, look=.45, toes=(0, .6)),
    'strike': dict(feet=((.36, .10, -.50), (-.22, -.10, -.76)), arms=((.30, .14, .50), (.12, -.34, .82)), elbows=((.2, .7, -.6), (-1, -.4, .5)), lean=.05, twist=1.0, look=.5),
    'shoot': dict(feet=((.40, .10, -.58), (-.36, -.10, -.66)), arms=((.50, .02, .48), (.02, -.42, .46)), elbows=((.2, .5, -.6), (-1, -.4, .2)), lean=-.03, twist=1.1, look=.4, toes=(0, .5)),
    'guard': dict(feet=((.34, .10, -.60), (-.30, -.10, -.70)), arms=((.38, .12, .38), (.30, -.22, .06)), lean=.12, twist=.7, look=.5, toes=(0, .5)),
    'leap': dict(feet=((.40, .10, -.28), (-.48, -.10, -.50)), arms=((.40, .10, .56), (-.14, -.40, .64)), elbows=((.2, .5, -.8), (-1, -.6, .1)), lean=.25, twist=.9, look=.5, toes=(.5, 1.0)),
    'kneel': dict(feet=((.34, .10, -.40), (-.36, -.10, -.36)), knees=((1, .3, .8), (.5, -.3, -1)), arms=((.40, .10, .40), (.16, -.34, .60)), elbows=((0, .5, -1), (-1, -.5, 0)), lean=.0, twist=.9, look=.5, toes=(0, 1.2)),
    'fall': dict(feet=((.44, .10, -.40), (.10, -.10, -.70)), arms=((.10, .30, .66), (-.40, -.36, .12)), elbows=((0, .6, .3), (-1, -.5, 0)), lean=-.75, twist=1.0, look=.6, nod=-.2, toes=(-.3, -.3)),
    'fly': dict(feet=((.30, .10, -.22), (-.46, -.10, -.24)), knees=((1, .4, -.3), (.2, -.5, -1)), arms=((.34, .20, .62), (-.10, -.42, .62)), elbows=((.5, .6, -.5), (-1, -.5, -.4)), lean=.12, twist=1.2, look=.9, toes=(.9, 1.3), grip=(.3, .3)),
    'walk': dict(feet=((.24, .09, -.76), (-.20, -.09, -.74)), arms=((.28, .10, .34), (.24, -.20, .30)), lean=.03, twist=.8, look=.6, toes=(0, .4)),
    'stand': dict(feet=((.10, .08, -.79), (-.08, -.08, -.79)), arms=((.26, .06, .36), (.24, -.12, .33)), lean=.02, twist=.8, look=.8, toes=(0, 0)),
    'drag': dict(feet=((.36, .10, -.62), (-.34, -.10, -.70)), arms=((-.20, .10, .46), (-.30, -.34, .40)), elbows=((-.2, .5, -1), (.4, -.8, -.6)), lean=.32, twist=.9, look=.5, toes=(0, .6)),
    'beaten': dict(feet=((.10, .10, -.66), (-.16, -.10, -.64)), arms=((.30, .10, -.10), (.34, -.12, -.12)), lean=.85, twist=.7, look=.5, nod=.35, toes=(0, .3)),
    'thrown': dict(feet=((-.40, .10, .30), (-.10, -.10, .55)), knees=((-1, .4, 0), (0, -.5, 1)), arms=((.34, .24, .50), (.30, -.30, .62)), lean=.2, tilt=1.7, twist=.9, look=.3, toes=(.5, .5), grip=(.1, .1)),
}


def fig(W, name, x, z, size, pose, head='helmet', kind='strong', wear='short', arm=None, more=None, base=.010, deep=.018, flip=False, yaw=0, rich=False, wild=False, rot=0, **kw):
    """Puts one figure of the crowd on the wall, pressed once for each combination."""
    H = {None: None, 'spear': lambda b: spear(hand(b, 'R'), 1.15, .75, .6), 'sword': lambda b: sword(hand(b, 'R'), .3, .62), 'club': lambda b: [line([hand(b, 'R') + V(p) for p in ((-.12, 0, -.10), (.08, 0, .10), (.40, 0, .34))], [.018, .028, .052], 9)],
         'bow': lambda b: bow(hand(b, 'L'), hand(b, 'R'), .52), 'shield': lambda b: sword(hand(b, 'R'), .3, .6) + shield(hand(b, 'L') + V([.05, .04, 0]), .24), 'tray': tray, 'flower': flower, 'axe': lambda b: axe(hand(b, 'R'), .5, .5, .3),
         'rock': lambda b: [ball(hand(b, 'R') + [.02, 0, .12], (.16, .10, .12), 9)], 'branch': lambda b: [line([hand(b, 'R') + V(p) for p in ((-.10, 0, -.2), (.05, 0, .15), (.10, 0, .5))], .018)] + [leaf(hand(b, 'R') + V([.06, 0, .15 + .05 * i]), (np.cos(i * 2.4), -.1, .9), .17, .04) for i in range(8)]}[arm]

    def hold(b):
        return (H(b) if H else []) + (sum((m(b) for m in more), []) if more else [])
    key = f'{name}|{pose}|{head}|{kind}|{wear}|{arm}|{sorted(kw.items())}'
    P = {**F[pose], **kw}
    s = kept(key, lambda: person(kind, wear, head, rich=rich, wild=wild, hold=hold, **P)[0], size, W.k, deep=deep, yaw=yaw)
    if rot:
        s = turned(s, rot)
    return W.put(s.flip() if flip else s, x, z, base)


def turned(s, deg):
    """A stamp turned in the plane of the wall about its middle."""
    from scipy import ndimage as nd
    z = nd.rotate(s.z, deg, order=1)
    m = nd.rotate(s.m.astype(float), deg, order=1) > .5
    a = np.radians(deg)
    h, w = s.m.shape
    dx, dz = s.ox - w / 2, s.oz - h / 2
    return frieze.Stamp(z, m, m.shape[1] / 2 + dx * np.cos(a) + dz * np.sin(a), m.shape[0] / 2 - dx * np.sin(a) + dz * np.cos(a))


# ---------- the Sea of Milk ----------
ROPE = 1.235  # how high the snake runs


def fish(l=.30, seed=0):
    f = lambda G: np.minimum(herd.join(herd.egg(G, (0, 0, 0), (l * .5, .05, l * .20)), herd.egg(G, (l * .30, 0, 0), (l * .22, .045, l * .15)), .03), 9) - .003 * np.abs(np.sin((G.x + G.z) * 90)) * np.abs(np.sin((G.x - G.z) * 90)) * (G.x < l * .25)
    out = [herd.mesh(f, (-l * .6, -.08, -l * .3), (l * .6, .08, l * .3), .006)]
    out += [leaf((-l * .44, -.01, 0), (-1, 0, d), l * .32, l * .07) for d in (-.6, -.2, .2, .6)] + [leaf((l * .1 - i * l * .1, 0, l * .14), (-.6, 0, 1), l * .18, l * .05) for i in range(4)]
    return out + [ball((l * .36, -.05, l * .04), .010, 6), line([(l * .46, -.045, -l * .02), (l * .36, -.05, -l * .06)], .004, 5)]


def crocodile(l=.9):
    f = lambda G: herd.join(herd.chain(G, [(-l * .6, 0, .02, .012), (-l * .35, 0, .0, .04), (-l * .1, 0, 0, .075), (l * .12, 0, 0, .07), (l * .24, 0, .015, .055), (l * .42, 0, .0, .028)], k=.03), herd.chain(G, [(l * .1, -.05, -.02, .035), (l * .15, -.07, -.09, .02), (l * .2, -.07, -.10, .014)], k=.02), .02) - .006 * np.abs(np.sin(G.x * 60)) * (G.z > .0) * (G.x < l * .2)
    return [herd.mesh(f, (-l * .7, -.12, -.14), (l * .5, .12, .14), .006), ball((l * .25, -.05, .055), .012, 6), line([(l * .42, -.03, -.004), (l * .2, -.055, -.008)], .004, 5)]


def water(W, z0=.05, z1=.47, seed=0):
    k = W.k
    Y, X = np.mgrid[0:W.h, 0:W.w] / k
    Y = W.high - Y
    w = np.sin(Y * 95 + 1.3 * np.sin(X * 2 * np.pi / W.wide * round(W.wide / .32)) + .5 * np.sin(X * 2 * np.pi / W.wide * round(W.wide / .11)))
    W.z += np.where((Y > z0) & (Y < z1), .0022 * np.abs(w) ** .7, 0).astype(np.float32)
    rng = np.random.default_rng(seed)
    n = max(2, round(W.wide / .27))
    for i in range(n):
        for r in range(2):
            x, z = (i + .5 * r + rng.uniform(.1, .4)) * W.wide / n, z0 + .10 + r * .18 + rng.uniform(-.02, .03)
            if (i + r) % 5 == 2 and .5 < x < W.wide - .5:
                s = kept('croc', crocodile, .85, k, deep=.013, over=1)
            else:
                q = (i * 3 + r) % 3
                s = kept(f'fish{q}', lambda: fish((.24, .32, .19)[q]), 1, k, deep=.012)
            W.put(s.flip() if rng.random() < .5 else s, x, z, .004, wrap=True)
    return W


PULL = dict(feet=((.40, .10, -.58), (.02, -.10, -.66)), knees=((1, .3, .6), (1, -.3, .5)), arms=((.44, .10, .34), (.34, -.30, .32)), elbows=((-.2, .6, -1), (-.3, -.6, -1)), lean=-.30, twist=.75, look=.5, toes=(-.1, -.1), grip=(1, 1))


def pullers(W, demons, x0=0, x1=None, wrap=True, size=.60, step=.19, skip=()):
    """The row that pulls the snake. Demons (facing right) wear crested helmets, gods (facing left) tall crowns."""
    x1 = x1 or W.wide
    n = round((x1 - x0) / step)
    H, kind = ('helmet', 'demon') if demons else ('cone', 'strong')
    make = lambda i, arms=False: puller(H, kind, demons, i, arms)
    k = W.k
    spots = [(x0 + (i + .5) * (x1 - x0) / n, i % 3) for i in range(n)]
    spots = [(x, i) for x, i in spots if not any(a < x < b for a, b in skip)]
    z = ROPE - .32 * size - .86 * size
    for x, i in spots if demons else spots[::-1]:
        s = kept(f'pull{demons}{i}', lambda: make(i), size, k, deep=.021)
        W.put(s if demons else s.flip(), x, z, .008, wrap=wrap)
    return spots, make, z, size


def puller(H, kind, demons, i, arms):
    rng = np.random.default_rng(i + 7)
    P = {**PULL, 'lean': PULL['lean'] + rng.normal(0, .02), 'look': .55 + rng.normal(0, .08)}
    if arms:
        b = posed(kind, **P)
        m = np.array([n.endswith('.R') and n.startswith(('lowerarm', 'wrist', 'finger', 'metacarpal')) for n in b.part])
        return [skin(b, m), frieze.on_bone(b, 'lowerarm01.R', 'wrist.R', .88, .031, .014)]
    return person(kind, 'short', H, wild=demons, seed=i, **P)[0]


def snake(W, x0, x1, base=.012, r=.066, z=ROPE):
    """The body of the snake Vasuki, with its scales."""
    k = W.k
    a, b = max(0, round(x0 * k)), min(W.w, round(x1 * k))
    y = (W.high - (np.arange(W.h) + .5) / k)[:, None] - z
    x = (np.arange(a, b) + .5)[None] / k
    q = np.clip(1 - (y / r) ** 2, 0, 1)
    c = r * .52
    row = np.floor(y / c)
    u = x / c + .5 * (row % 2)
    d = np.hypot(u - np.floor(u) - .5, y / c - row - .5)
    belly = np.abs(np.sin(x * 60)) * (y < -r * .55)
    h = base + .016 * np.sqrt(q) + np.where(y > -r * .5, .0032 * np.clip(1 - (d / .52) ** 3, 0, 1), .002 * belly)
    W.z[:, a:b] = np.where(np.abs(y) < r, h, W.z[:, a:b] - .005 * np.exp(-((np.abs(y) - r) / .008) ** 2))
    return W


def hands_on(W, got, demons, wrap=True):
    spots, make, z, size = got
    for x, i in spots:
        s = kept(f'grip{demons}{i}', lambda: make(i, True), size, W.k, deep=.014)
        W.put(s if demons else s.flip(), x, z, .026, wrap=wrap)


def dancers(W, seed=0, z=1.70, skip=()):
    """Apsaras, born from the foam, dancing in the air in two rows."""
    n = round(W.wide / .245)
    for r in range(2):
        for i in range(n):
            x = (i + .5 * r + .25) * W.wide / n
            if any(a < x < b for a, b in skip):
                continue
            q = (i + r) % 3
            arms = [((.34, .20, .62), (-.10, -.42, .62)), ((.40, .18, .30), (.10, -.36, .78)), ((.20, .26, .74), (-.24, -.40, .24))][q]
            s = kept(f'apsara{q}', lambda: person('woman', 'short', 'three', rich=True, hold=lambda b: [flap(b, long=.55, wide=.05, blow=-1.2)], **{**F['fly'], 'arms': arms})[0], .245, W.k, deep=.015, yaw=-25)
            W.put(s.flip() if (i + r) % 2 else s, x, z + .28 * r, .005, wrap=True)
    return W


def sea(wide, demons, seed, giants=(), snake_to=None, rope=True, pull=True):
    W = Wall(wide, 2.4, KS['milk'])
    water(W, seed=seed)
    W.band(.022, .044, .012).band(.505, .05, .010)
    dancers(W, seed)
    skip = [(x - w, x + w) for x, w in giants]
    got = pullers(W, demons, skip=skip, wrap=not giants) if pull else None
    return W, got


def giant(W, x, name, demons, head, z=None, size=.86, more=None, flip=None, base=.016, kind=None, **kw):
    z = ROPE - .30 * size - .84 * size if z is None else z
    P = {**PULL, 'twist': 1.0, 'look': .8, 'lean': -.12, 'feet': ((.44, .16, -.56), (-.36, -.16, -.58)), 'knees': ((1, .5, .3), (-1, -.5, .3)), 'arms': ((.52, .10, .30), (-.40, -.30, .28)), 'elbows': ((0, .5, -1), (0, -.6, -1)), **kw}
    make = lambda: person(kind or ('demon' if demons else 'strong'), 'short', head, rich=True, wild=demons, hold=(lambda b: sum((m(b) for m in more), [])) if more else None, **P)[0]
    s = kept('giant' + name, make, size, W.k, deep=.032)
    return W.put(s if demons else s.flip(), x, z, base)


def asuras():
    W, got = sea(1.9, True, 1)
    snake(W, 0, 9)
    hands_on(W, got, True)
    return W


def devas():
    W, got = sea(1.8, False, 2)
    snake(W, 0, 9)
    hands_on(W, got, False)
    return W


def many_heads():
    W, got = sea(2.32, True, 3, [(1.16, .36)])
    snake(W, 0, 9)
    hands_on(W, got, True, False)
    giant(W, 1.10, 'many', True, 'helmet', more=[lambda b: heads(b, 5, 3)])
    return W


def ravana():
    W, got = sea(1.976, True, 4, [(.65, .72)])
    snake(W, .50, 9)
    hands_on(W, got, True, False)
    W.put(stamp(herd.naga((0, 0, 0), 5, .62, .115, .55), 1., W.k, deep=.030), .46, ROPE - .02, .016)
    giant(W, .92, 'ravana', True, 'cone', size=.92, more=[lambda b: heads(b, 5, 3)], base=.020)
    return W


def brahma():
    W, got = sea(2.16, False, 5, [(1.08, .36)])
    snake(W, 0, 9)
    hands_on(W, got, False, False)
    giant(W, 1.14, 'brahma', False, 'cone', more=[lambda b: heads(b, 3, 1, .13)])
    return W


def shiva():
    W, got = sea(1.2, False, 6, [(.6, .36)])
    snake(W, 0, 9)
    hands_on(W, got, False, False)
    giant(W, .66, 'shiva', False, 'cone', size=.88)
    return W


def hanuman():
    W, got = sea(1.337, False, 7, [(.62, .80)])
    snake(W, 0, .80)
    hands_on(W, got, False, False)
    t = np.linspace(0, 1, 20)
    tail = np.stack([.78 + .34 * np.sin(t * 2.4), 0 * t, ROPE + .85 * t - .10 * np.sin(t * 6)], 1)
    W.put(stamp([line(tail, .066 * (1 - .75 * t), 12)] + [leaf(tail[-1], (np.sin(a), 0, np.cos(a)), .14, .03) for a in (-.6, -.2, .2, .6)], 1., W.k, deep=.020), 0, 0, .012)
    giant(W, .62, 'hanuman', False, 'helmet', size=.90, more=[monkey], kind='strong')
    return W


def vishnu():
    """In the middle: Vishnu with four arms, before the mountain that turns on the back of a turtle."""
    W = Wall(1.946, 2.4, KS['milk'])
    water(W, seed=8)
    W.band(.022, .044, .012)
    dancers(W, 1, skip=[(.55, 1.40)])
    m = .973
    y, x = np.meshgrid(np.linspace(0, 1, 60), np.linspace(-1, 1, 60), indexing='ij')
    rock = .33 - .07 * np.sin(np.pi * y) + .05 * y ** 4
    W.put(stamp([sheet(np.stack([x * rock, -.10 * np.sqrt(1 - x * x + 1e-6) - .012 * np.abs(np.sin(x * 9 + 2 * np.sin(y * 9))) * np.abs(np.sin(y * 24 + x * 3)), y * 1.52 - .30 * np.abs(x) ** 1.5 * y ** 6], 2))], 1., W.k, deep=.014), m, .42, .002)
    W.put(kept('turtle', herd.turtle, .46, W.k, deep=.030), m - .08, .10, .012)
    snake(W, 0, 9)
    P = dict(feet=((.10, .42, -.56), (.04, -.36, -.60)), knees=((.3, 1, .3), (.3, -1, .3)), arms=((.16, .56, .30), (.16, -.56, .30)), elbows=((-.4, .5, -.8), (-.4, -.5, -.8)), lean=.0, twist=0., look=-.30, toes=(.2, .2), grip=(.9, .9))

    def make():
        b = posed('strong', **P)
        four, H = extra_arms('strong', [((-.02, .46, .86), (-.02, -.46, .86))], [((-.2, 1, -.2), (-.2, -1, -.2))], twist=0.)
        parts = [skin(b), eyes(b), dressed(b), flap(b, long=.42)] + crown(b, .24, 'cone') + jewels(b) + chains(b) + four
        disc = [lathe([(.001, .015), (.05, .015), (.055, .008), (.10, .008), (.115, 0)], H[0] + [0, 0, .12], (1, 0, 0), 24)]
        club = [line([H[1] + [0, 0, -.05], H[1] + [0, 0, .20]], [.018, .045], 10)]
        return parts + disc + club
    W.put(kept('vishnu', make, .92, W.k, deep=.034, yaw=-90), m, .30, .024)
    fig(W, 'indra', m - .10, 1.86, .34, 'fly', 'cone', 'man', base=.014, rich=True, arms=((.44, .10, .10), (.40, -.12, .02)), lean=.9)
    return W.band(.022, .044, .012)


# ---------- heavens and hells ----------
GUARD = dict(kind='demon', wild=True)


def row_of(W, z, size, who, step, x0=0, x1=None, seed=0, base=.008, deep=.016, flip=False):
    """A row of walkers: who lists (pose, head, kind, wear, arm)."""
    x1 = x1 or W.wide
    n = max(1, round((x1 - x0) / step))
    rng = np.random.default_rng(seed)
    for i in range(n):
        p, h, k, w, a = who[i % len(who)]
        fig(W, f'row{size}', x0 + (i + .5) * (x1 - x0) / n + rng.normal(0, .006), z, size, p, h, k, w, a, base=base + .003 * (i % 2), deep=deep, flip=flip)
    return W


SOULS = [('walk', 'knot', 'man', 'short', None), ('stand', 'knot', 'woman', 'long', 'tray'), ('walk', 'crop', 'man', 'short', None), ('walk', 'plume3', 'woman', 'long', 'flower'), ('stand', 'crop', 'man', 'long', None)]


def fans_over(W, z, xs, size=.30):
    for i, x in enumerate(xs):
        kind = ('palm', 'round', 'whisk')[i % 3]
        W.put(kept(f'hfan{kind}{size}', lambda: fan(1.55, kind=kind), size, W.k, deep=.009), x, z, .003)
    return W


def dragged(W, x0, x1, z, size=.36, seed=0):
    """Guards pull and drive the damned along; ropes run from hand to neck."""
    n = max(1, round((x1 - x0) / .62))
    w = (x1 - x0) / n
    for i in range(n):
        x = x0 + i * w
        rope = [line(np.stack([np.linspace(0, .36, 9), 0 * np.arange(9.), .02 * np.sin(np.linspace(0, np.pi, 9)) * -1], 1), .006)]
        W.put(kept('rope', lambda: rope, 1, W.k, deep=.008), x + w * .28, z + .42, .010)
        fig(W, 'soul', x + w * .33, z, size, 'beaten', 'crop', 'thin', base=.010)
        fig(W, 'soul', x + w * .58, z, size, 'beaten', 'crop', 'man', base=.012, lean=.6)
        fig(W, 'guard', x + w * .92, z, size * 1.10, 'drag', 'helmet', base=.016, deep=.022, **GUARD)
        if i % 2 == seed % 2:
            fig(W, 'guard', x + w * .08, z, size * 1.08, 'strike', 'helmet', arm='club', base=.014, deep=.022, **GUARD)
    return W


def two_roads():
    W = Wall(3.28, 2.4, KS['hells'])
    W.leaves(0, 2.4, .10, .0014, 11)
    for x in (.25, .8, 1.35, 1.9, 2.45, 3.0):
        tree(W, x, .05, .36, .74, int(x * 3) % 2, .006)
    fans_over(W, 1.62, np.linspace(.15, 3.1, 9), .40)
    row_of(W, 1.62, .40, SOULS, .205, seed=1, base=.007)
    W.band(1.59, .05, .012)
    fans_over(W, .845, np.linspace(.3, 3.0, 8), .38)
    row_of(W, .845, .40, SOULS[2:] + SOULS[:2], .205, seed=2, base=.007)
    W.band(.815, .05, .012)
    dragged(W, .05, 3.23, .045, .37, 1)
    return W.band(.022, .044, .012)


def pavilion(W, x, z, wide, high, who='lord', seed=0):
    """A heavenly palace: pillars, a stepped roof with leaves, a seated lord or lady and attendants."""
    p = [line([(s * wide * .46, 0, 0), (s * wide * .46, 0, high * .66)], wide * .026) for s in (-1, 1)]
    for i in range(3):
        w, y = wide * (.56 - .13 * i), high * (.66 + .095 * i)
        q, h = np.meshgrid(np.linspace(-1, 1, 61), np.linspace(0, 1, 7))
        p.append(sheet(np.stack([q * w * (1 - .16 * h), -.02 - .02 * (1 - h) - .003 * np.abs(np.sin(q * 26)), y + h * high * .085], 2)))
        p += [leaf((s * w, -.03, y + .01), (s * .5, 0, 1), high * .11, wide * .035) for s in (-1, 1)]
    p.append(leaf((0, -.03, high * .93), (0, 0, 1), high * .13, wide * .05))
    p.append(line([(-wide * .56, -.02, .012), (wide * .56, -.02, .012)], .012))
    W.put(kept(f'pav{wide}{high}', lambda: p, 1, W.k, deep=.014), x, z, .004)
    s = high * .50
    make = {'lord': lambda: seated('cone', 'strong', .9, ((.36, .20, .30), (.18, -.40, .06)), True, twist=1.2), 'lady': lambda: seated('three', 'woman', 1.0, ((.30, .22, .40), (.10, -.40, .06)), True, twist=1.2)}[who]
    W.put(kept('in' + who, make, s, W.k, deep=.018), x, z + .03, .014)
    for a in (-1, 1):
        q = kept('maid', lambda: seated('knot', 'woman', .6, ((.28, .08, .34), (.26, -.12, .32)), lean=.05, flat=True), s * .70, W.k, deep=.013)
        W.put(q if a < 0 else q.flip(), x + a * wide * .30, z + .02, .012)
    return W


def to_heaven():
    W = Wall(3.25, 2.4, KS['hells'])
    W.leaves(0, 2.4, .10, .0014, 12)
    fans_over(W, 1.62, np.linspace(.2, 3.1, 7), .42)
    row_of(W, 1.62, .33, SOULS, .17, seed=3)
    for x, w in ((.55, 'lord'), (1.62, 'lady'), (2.70, 'lord')):
        litter(W, x, 1.62, .40, w)
    W.band(1.59, .05, .012)
    fans_over(W, .845, np.linspace(.1, 3.2, 8), .42)
    row_of(W, .845, .34, SOULS[::-1], .17, seed=4)
    for x, w in ((.30, 'lady'), (1.10, 'lord'), (2.15, 'lord'), (2.95, 'lady')):
        litter(W, x, .845, .40, w)
    W.band(.815, .05, .012)
    for x in (.2, .7, 1.25, 1.8, 2.4, 2.95):
        tree(W, x, .05, .36, .72, int(x * 5) % 2, .006)
    dragged(W, .02, 3.22, .045, .37, 0)
    return W.band(.022, .044, .012)


def litter(W, x, z, size, who):
    """A lord or lady carried on men's shoulders."""
    for i, u in enumerate((-.36, -.24, .24, .36)):
        fig(W, 'bear', x + u, z, size * .92, 'walk', 'crop', 'strong', arms=((.28, .10, .62), (.12, -.20, .60)), base=.012 - .003 * (i % 2), deep=.017)
    p = [line(np.stack([np.linspace(-.46, .46, 15), 0 * np.arange(15.), .03 * np.linspace(-1, 1, 15) ** 4], 1), .013), line([(-.17, -.03, .035), (.17, -.03, .035)], .018)] + [leaf((s * .47, 0, .03), (s, 0, .8), .09, .02) for s in (-1, 1)] + [leaf((u, -.03, .03), (0, 0, -1), .05, .016) for u in np.linspace(-.14, .14, 6)]
    W.put(kept('litter', lambda: p, 1, W.k, deep=.014), x, z + .555, .018)
    make = {'lord': lambda: seated('cone', 'strong', .9, ((.36, .20, .30), (.18, -.40, .06)), True, twist=1.2), 'lady': lambda: seated('three', 'woman', 1.0, ((.30, .22, .40), (.10, -.40, .06)), True, twist=1.2)}[who]
    W.put(kept('lit' + who, make, size * .80, W.k, deep=.018), x, z + .600, .018)


def yama():
    """Yama, judge of the dead, with many arms on a buffalo; below him Dharma and Chitragupta; the damned fall through the floor."""
    W = Wall(3.9, 2.4, KS['hells'])
    W.leaves(0, 2.4, .10, .0014, 13)
    fans_over(W, 1.50, (.3, .6, .95, 2.6, 2.95, 3.3, 3.6), .50)
    for i, (u, t) in enumerate(((-.42, .66), (-.16, .80), (.18, .80), (.44, .66))):
        W.put(kept(f'yp{t}', lambda: parasol(.15, t - .1), 1, W.k, deep=.010), 1.92 + u, 1.52, .003)
    row_of(W, 1.50, .37, [('stand', 'cone', 'man', 'short', 'club'), ('stand', 'helmet', 'strong', 'short', 'spear'), ('walk', 'crop', 'man', 'short', None)], .19, .05, 1.20, 5)
    row_of(W, 1.50, .37, [('stand', 'cone', 'man', 'short', 'club'), ('walk', 'crop', 'thin', 'short', None), ('stand', 'helmet', 'strong', 'short', 'spear')], .19, 2.70, 3.86, 6, flip=True)
    W.put(kept('buffalo', herd.buffalo, .31, W.k, deep=.028), 1.93, 1.50, .012)

    def make():
        P = dict(twist=1.15, look=.9, feet=((.26, .26, -.44), (.20, -.30, -.46)), knees=((1, .5, 0), (1, -.5, 0)), toes=(.5, .5))
        E = [((.2, 1, -.4), (.2, -1, -.4))]
        G = [((.36 * np.cos(a) + .06, .40, .42 + .42 * np.sin(a)), (-.40 * np.cos(a) - .02, -.40, .42 + .42 * np.sin(a))) for a in (-.35, .05, .45, .85)]
        b = posed('strong', arms=((.44, .20, .02), (-.36, -.40, .0)), **P)
        more, H = extra_arms('strong', G, E * 4, twist=1.15)
        parts = [skin(b), eyes(b, True), dressed(b), flap(b)] + crown(b, .22, 'cone') + jewels(b) + chains(b) + more
        for i, h in enumerate(H + [hand(b, 'L'), hand(b, 'R')]):
            parts.append(line([h - [.04, .02, .12], h + [.05, -.02, .20]], [.014, .034], 8))
        v, f = merge(parts)
        return [(v - b.hip + [0, 0, .10], f)]
    W.put(kept('yama', make, .40, W.k, deep=.030), 1.90, 1.90, .024)
    W.band(1.47, .05, .012)
    # the two helpers point the way; between them the floor opens
    fans_over(W, .80, (1.05, 1.42, 2.46, 2.85), .40)
    row_of(W, .80, .36, [('stand', 'knot', 'woman', 'long', 'tray'), ('stand', 'crop', 'man', 'short', None), ('walk', 'knot', 'man', 'short', None)], .185, .05, .95, 7)
    row_of(W, .80, .36, [('stand', 'plume3', 'woman', 'long', 'flower'), ('stand', 'knot', 'man', 'short', None)], .185, 2.95, 3.86, 8, flip=True)
    for x, fl in ((1.22, False), (2.66, True)):
        W.put(kept('yseat', lambda: throne(.36, .16), 1 * .55, W.k, deep=.014), x, .80, .008)
        q = kept('helper', lambda: seated('cone', 'stout', .7, ((.52, .10, .20), (.16, -.40, .10)), True, lambda b: [line([hand(b, 'L') - [.10, 0, -.05], hand(b, 'L') + [.35, 0, -.16]], .014)], twist=.9), .44, W.k, deep=.026)
        W.put(q.flip() if fl else q, x, .895, .020)
    for i, (x, z, r) in enumerate(((1.75, 1.02, 0), (2.10, .98, 20), (1.92, .66, -10), (2.22, .62, 15), (1.66, .60, 5))):
        fig(W, 'thrown', x, z, .34, 'thrown', 'crop', 'thin', base=.012, rot=r)
    fig(W, 'guard', 1.56, .80, .42, 'strike', 'helmet', arm='club', base=.016, deep=.022, **GUARD)
    fig(W, 'guard', 2.40, .80, .42, 'strike', 'helmet', arm='club', base=.016, deep=.022, flip=True, **GUARD)
    a, b = round(1.70 * W.k), round(2.22 * W.k)
    keep = W.z[:, a:b].copy()
    W.band(.77, .05, .012)
    W.z[:, a:b] = keep  # the trapdoor
    dragged(W, .03, 1.62, .045, .37, 0)
    dragged(W, 2.35, 3.87, .045, .37, 1)
    for x in (1.80, 2.08):
        fig(W, 'soulfall', x, .10, .33, 'beaten', 'crop', 'thin', base=.010)
    return W.band(.022, .044, .012)


def hell(W, x0, x1, z, what, seed=0):
    """One hell, about a metre high, between two trees or posts."""
    m, w = (x0 + x1) / 2, x1 - x0
    soul = lambda x, zz, pose='beaten', **k: fig(W, 'hs', x, zz, .37, pose, 'crop', k.pop('kind', 'thin'), base=k.pop('base', .010), **k)
    guard = lambda x, pose='strike', arm='club', **k: fig(W, 'hg', x, z, .47, pose, 'helmet', arm=arm, base=.016, deep=.024, **GUARD, **k)
    if what == 'stake':  # the breaking of bones: souls bound to a post, struck with clubs
        W.put(kept('post', lambda: [line([(0, .1, 0), (0, .1, .92)], [.034, .028], 12), leaf((0, .1, .92), (0, 0, 1), .10, .03)], 1, W.k, deep=.014), m, z, .004)
        soul(m - .06, z + .02, 'stand', kind='man', arms=((-.12, .10, .10), (-.14, -.10, .08)), lean=-.1, nod=.3), soul(m + .11, z + .02, 'stand', flip=True, arms=((-.12, .10, .10), (-.14, -.10, .08)), lean=-.1, nod=.3)
        W.put(kept('bind', lambda: [line([(-.13, -.1, q), (.13, -.1, q + .02)], .009) for q in (.20, .23, .40, .43)], 1, W.k, deep=.007), m, z, .024)
        guard(m - .50), guard(m + .52, flip=True), soul(m - .78, z, flip=True), soul(m + .80, z)
    elif what == 'net':  # a net that holds the thief
        guard(m - .56, 'drag', None, flip=True), guard(m + .58, 'drag', None)
        for i, (u, v, p) in enumerate(((-.20, .06, 'beaten'), (.12, .10, 'thrown'), (.02, .02, 'beaten'), (.28, .04, 'beaten'))):
            soul(m + u, z + v, p, flip=bool(i % 2))
        k = W.k
        Y, X = np.mgrid[0:W.h, 0:W.w] / k
        X, Y = X - m, W.high - Y - z - .36
        d = np.hypot(X / .44, Y / .38)
        mesh_ = np.minimum(np.abs((X + Y) / .055 % 1 - .5), np.abs((X - Y) / .055 % 1 - .5)) * .055
        W.z = np.where((d < 1) & (mesh_ < .0045), W.z + .006, W.z)
        W.z = np.where(np.abs(d - 1) < .03, np.maximum(W.z, .018), W.z)
    elif what == 'nails':  # a frame set with nails
        W.put(kept('rack', lambda: [line([(s * .46, .1, 0), (s * .46, .1, .90)], .026, 10) for s in (-1, 1)] + [line([(-.54, .1, q), (.54, .1, q)], .024, 10) for q in (.86, .12)] + [ball((.46 * s, 0, q), .02, 6) for s in (-1, 1) for q in np.linspace(.2, .8, 6)], 1, W.k, deep=.014), m, z, .004)
        for u, f in ((-.20, False), (.20, True)):
            soul(m + u, z + .06, 'stand', kind='man', flip=f, arms=((.24, .30, .86), (-.24, -.34, .86)), twist=1.3, look=.8, nod=.25)
        W.put(kept('nail', lambda: [lathe([(.001, .03), (.016, .024), (.018, .012), (.010, 0)], (u, -.1, q), (0, -1, 0), 8) for u in (-.23, -.17, .17, .23) for q in (.16, .30, .36, .42, .48)], 1, W.k, deep=.008), m, z, .026)
        guard(m - .66), guard(m + .68, flip=True)
    elif what == 'raurava':  # the wailing: fire under a heap of people
        for i, (u, v, p, r) in enumerate(((-.36, .10, 'thrown', 0), (.34, .10, 'thrown', 30), (-.12, .22, 'fall', 0), (.16, .20, 'fall', 0), (0, .08, 'beaten', 0), (-.26, .06, 'beaten', 0), (.28, .05, 'beaten', 0))):
            soul(m + u, z + v, p, flip=bool(i % 2), rot=r, base=.009 + .002 * i)
        flame = lambda: [leaf((u, -.02 * (i % 3), 0), (.35 * np.sin(i * 2.1), 0, 1), .16 + .10 * abs(np.sin(i * 1.7)), .035) for i, u in enumerate(np.linspace(-.60, .60, 27))]
        W.put(kept('flame', flame, 1, W.k, deep=.012), m, z, .020)
        guard(m - .68), guard(m + .70, 'strike', 'spear', flip=True)
    else:  # a press for those who stole from the poor
        W.put(kept('jar', lambda: [lathe([(.10, 0), (.20, .05), (.27, .16), (.27, .26), (.20, .36), (.22, .40), (.24, .42), (.20, .43)], n=40)], 1, W.k, deep=.030), m, z + .05, .008)
        soul(m - .06, z + .36, 'thrown', base=.004), soul(m + .12, z + .40, 'fall', base=.004)
        flame = lambda: [leaf((u, -.02 * (i % 3), 0), (.3 * np.sin(i * 2.1), 0, 1), .10 + .06 * abs(np.sin(i * 1.7)), .025) for i, u in enumerate(np.linspace(-.30, .30, 15))]
        W.put(kept('flame2', flame, 1, W.k, deep=.012), m, z, .022)
        guard(m - .52, 'strike', 'spear'), guard(m + .56, 'drag', None), soul(m - .86, z), soul(m + .90, z, flip=True), soul(m + 1.25, z), guard(m - 1.22), guard(m + 1.60, flip=True), soul(m - 1.55, z, flip=True)
    return W


def hell_of(what, wide):
    def make():
        W = Wall(wide, 1.1, KS['hells'])
        W.leaves(0, 1.1, .10, .0014, 14)
        tree(W, .10, .04, .32, .98, 0, .007), tree(W, wide - .10, .04, .32, .98, 1, .007)
        hell(W, 0, wide, .045, what)
        return W.band(.022, .044, .012)
    return make


def garudas(W, z, high, n):
    for i in range(n):
        s = kept('garuda-row', lambda: person('strong', 'short', 'helmet', hold=lambda b: wings(b, .50), **{**F['stand'], 'arms': ((.20, .40, .92), (.16, -.42, .92)), 'twist': 1.25, 'look': 1.0, 'feet': ((.26, .22, -.52), (.0, -.24, -.52))})[0], high / 1.62, W.k, deep=.016, yaw=-15)
        W.put(s, (i + .5) * W.wide / n, z - .20 * high, .004, wrap=True)
    return W


def heaven_hell():
    W = Wall(3.75, 2.4, KS['hells'])
    W.leaves(0, 2.4, .10, .0014, 15)
    for i, x in enumerate((.47, 1.41, 2.34, 3.28)):
        pavilion(W, x, 1.56, .74, .80, ('lord', 'lady')[i % 2])
        fig(W, 'aps', x + .47, 1.60, .30, 'fly', 'three', 'woman', base=.006, rich=True)
    W.band(1.53, .05, .012)
    garudas(W, 1.075, .45, 9)
    W.band(1.055, .05, .012)
    for x in (.12, 3.63):
        tree(W, x, .04, .34, .94, 1, .007)
    hell(W, 0, 3.75, .045, 'jar')
    return W.band(.022, .044, .012)


# ---------- two battles ----------
def wheel(r=.30):
    a = np.arange(16) / 16 * 2 * np.pi
    t = np.linspace(0, 2 * np.pi, 49)
    out = [line(np.stack([q * np.cos(t), 0 * t, q * np.sin(t)], 1), w, 8) for q, w in ((r, .022), (r * .86, .010), (r * .20, .016))]
    out += [line([(np.cos(s) * r * .2, 0, np.sin(s) * r * .2), (np.cos(s) * r * .52, -.01, np.sin(s) * r * .52), (np.cos(s) * r * .86, 0, np.sin(s) * r * .86)], [.007, .011, .007], 6) for s in a]
    return out + [ball((0, -.03, 0), (.045, .03, .045), 10)]


def chariot(W, x, z, size, lord, horses=2, gait='run', up=8, flip=False):
    """A war chariot: horses, wheel, curved platform with snake ends, a lord above. size: metres of wall for one of life."""
    s, d = size, -1 if flip else 1
    turn_ = lambda q: q.flip() if flip else q
    for i in range(horses)[::-1]:
        W.put(turn_(kept(f'horse-{gait}-{up}', lambda: herd.horse(gait, up), s, W.k, deep=.026)), x + d * (1.42 + .26 * i) * s, z + .10 * i * s, .012 - .004 * i)
    W.put(turn_(kept('platform', lambda: herd.howdah((0, 0, 0), .78, .3) + [line([(.5, 0, .05), (1.1, 0, .02), (1.55, 0, .35), (1.9, 0, .55)], .035)], s, W.k, deep=.018)), x, z + .62 * s, .014)
    W.put(kept('wheel', lambda: wheel(.52), s, W.k, deep=.020), x, z + .52 * s, .018)
    lord(x, z + .74 * s)
    return W


def crowd(W, z0, z1, armies, seed, step=.30, size=.40, keep=(), up=.30):
    """A fight: pairs of enemies in rows that overlap, drawn from the back to the front. keep: places left free (x0, x1, z0, z1)."""
    rng = np.random.default_rng(seed)
    for r, z in enumerate(np.linspace(z1, z0, max(1, round((z1 - z0) / up) + 1))):
        n = round(W.wide / step)
        for i in range(n):
            x = (i + .5 * (r % 2) + .25) * W.wide / n + rng.normal(0, .02)
            if any(a < x < b and c < z + .25 < e for a, b, c, e in keep):
                continue
            left = i % 2 == 0
            who = armies[0 if left else 1]
            p, h, k, a, more = who[rng.integers(len(who))]
            fig(W, 'cr' + ('m' if more else ''), x, z + rng.normal(0, .02), size, p, h, k, 'short', a, more, base=.006 + .002 * r + .003 * (i % 2), deep=.020, flip=not left, wild=k == 'demon')
    return W


KURU = [[('lunge', 'helmet', 'strong', 'shield', None), ('strike', 'cone', 'strong', 'axe', None), ('shoot', 'helmet', 'man', 'bow', None), ('kneel', 'knot', 'man', 'bow', None), ('leap', 'helmet', 'strong', 'sword', None)],
        [('lunge', 'knot', 'strong', 'shield', None), ('strike', 'helmet', 'strong', 'spear', None), ('fall', 'crop', 'man', None, None), ('guard', 'cone', 'strong', 'shield', None), ('shoot', 'knot', 'man', 'bow', None)]]
LANKA = [[('leap', 'crop', 'strong', 'rock', [monkey]), ('lunge', 'crop', 'man', 'branch', [monkey]), ('strike', 'helmet', 'strong', 'branch', [monkey]), ('kneel', 'crop', 'strong', 'rock', [monkey]), ('leap', 'helmet', 'man', None, [monkey])],
         [('strike', 'helmet', 'demon', 'club', None), ('lunge', 'helmet', 'demon', 'shield', None), ('fall', 'helmet', 'demon', None, None), ('guard', 'cone', 'demon', 'sword', None)]]


def ranks(W, z, size, arm, hs, step=.165, n=2, flip=False, tilt=.42):
    for r in range(n)[::-1]:
        m = max(1, round(W.wide / step))
        for i in range(m):
            q = i % 4
            s = kept(f'bs-{arm}-{hs[r % len(hs)]}-{q}-{r}', lambda: soldier(1.15 + (np.pi if r % 2 else 0), hs[r % len(hs)], arm, seed=q, tilt=tilt), size, W.k, deep=.016)
            W.put(s.flip() if flip else s, (i + .5 + .5 * (r % 2)) * W.wide / m, z + .06 * r, .013 - .005 * r, wrap=True)
    return W


def field(wide, seed):
    W = Wall(wide, 2.4, KS['battles'])
    W.leaves(0, 2.4, .10, .0016, seed)
    rng = np.random.default_rng(seed)
    for i in range(round(wide / .42)):
        tree(W, (i + rng.uniform(.3, .7)) * .42, rng.uniform(.75, 1.0), rng.uniform(.34, .44), rng.uniform(1.1, 1.38), int(rng.random() < .4), .006)
    return W


def lord(kind='bow', head='cone', size=.50, flip=False, W=None, more=None, who='strong'):
    P = dict(bow='shoot', sword='strike', spear='lunge')[kind]
    return lambda x, z: fig(W, 'lord', x, z, size, P, head, who, arm=kind, base=.024, deep=.026, flip=flip, rich=True, more=more, wild=who == 'demon')


def over(W, x, z, tops, r=.15, foot_=.0):
    for u, t in tops:
        W.put(kept(f'bp{t}{r}', lambda: parasol(r, t), 1, W.k, deep=.010), x + u, z, .003)
    return W


def kuru_march():
    W = field(3.79, 21)
    over(W, 1.0, 1.0, ((-.2, .85), (.15, 1.0), (.45, .82))), over(W, 2.75, 1.0, ((-.2, .9), (.2, 1.05)))
    crowd(W, 1.28, 1.72, [KURU[0][:3], KURU[0][2:]], 31, .30, .38, [(.55, 1.05, 1, 3), (2.25, 2.85, 1, 3)], .44)
    chariot(W, .75, .66, .50, lord('bow', W=W))
    W.put(kept('elephant-curl-0.5', lambda: herd.elephant('grab', .5), .34, W.k, deep=.030).fade(20, 150, .4), 2.55, .62, .008)
    W.put(kept('howdah', lambda: herd.howdah((0, 0, 0)), .34, W.k, deep=.016), 2.53, .62 + 2.14 * .34, .024)
    lord('spear', W=W, size=.40)(2.52, .62 + 2.20 * .34)
    ranks(W, .055, .38, 'spear', ('helmet', 'knot'), .20)
    return W.band(.022, .044, .012)


def kuru_chariot():
    W = field(3.77, 22)
    over(W, .9, 1.0, ((-.35, .95), (0, 1.12), (.35, .95)))
    crowd(W, 1.38, 1.80, [KURU[0], KURU[1]], 32, .30, .38, [(.65, 1.30, 0, 2.6), (1.75, 2.65, 1.2, 2.6)], .42)
    chariot(W, .95, .62, .66, lord('bow', W=W, size=.62), 2, 'rear', 16)
    ranks(W, .055, .38, 'axe', ('crop', 'helmet'), .20, tilt=.25)
    return W.band(.022, .044, .012)


def kuru_elephant():
    W = field(2.45, 23)
    crowd(W, 1.32, 1.74, [KURU[0], KURU[1]], 33, .30, .38, [(.75, 1.40, 0, 3)], .42)
    W.put(kept('elephant-up-0.5', lambda: herd.elephant('up', .5), .42, W.k, deep=.034).fade(30, 180, .35), 1.10, .58, .008)
    W.put(kept('howdahb', lambda: herd.howdah((0, 0, 0)), .42, W.k, deep=.018), 1.08, .58 + 2.14 * .42, .024)
    lord('spear', W=W, size=.44)(1.06, .58 + 2.20 * .42)
    ranks(W, .055, .38, 'shield', ('helmet', 'knot'), .204, tilt=.5)
    return W.band(.022, .044, .012)


def kuru_fight():
    W = field(2.18, 24)
    crowd(W, .055, 1.72, KURU, 34, .31, .43, up=.42)
    return W.band(.022, .044, .012)


def lanka_monkeys():
    W = field(3.79, 25)
    crowd(W, .055, 1.74, LANKA, 35, .30, .43, up=.42)
    return W.band(.022, .044, .012)


def lanka_fight():
    W = field(4.0, 26)
    crowd(W, .055, 1.70, LANKA, 36, .36, .52, up=.55)
    return W.band(.022, .044, .012)


def lanka_chariot():
    W = field(4.0, 27)
    crowd(W, .055, 1.74, LANKA, 37, .30, .43, [(.75, 1.45, .70, 2.2)], .42)
    chariot(W, 1.10, .70, .62, lord('sword', 'helmet', .58, W=W, who='demon'), 2, 'run', 8)
    return W.band(.022, .044, .012)


def rama():
    """Prince Rama stands on the shoulders of Hanuman and draws his bow; his brother Lakshmana and Vibhishana stand behind him."""
    W = field(2.15, 28)
    crowd(W, .055, 1.80, LANKA, 38, .30, .40, [(.15, 1.45, .55, 2.6)], .42)
    fig(W, 'laksh', .36, .62, .56, 'stand', 'cone', 'strong', arm=None, base=.012, deep=.024, rich=True), fig(W, 'vibhi', .66, .62, .56, 'stand', 'helmet', 'demon', base=.014, deep=.024, rich=True, wild=True)
    fig(W, 'hanu', 1.16, .60, .62, 'lunge', 'cone', 'strong', more=[monkey], base=.016, deep=.030, arms=((.30, .20, .72), (-.05, -.36, .74)))
    fig(W, 'rama', 1.12, 1.30, .56, 'shoot', 'cone', 'strong', arm='bow', base=.026, deep=.028, rich=True)
    return W.band(.022, .044, .012)


def ravana_chariot():
    """Ravana with ten heads and twenty arms on his war chariot."""
    W = field(3.17, 29)
    crowd(W, .055, 1.78, LANKA, 39, .30, .40, [(.55, 1.55, .80, 2.6)], .42)

    def king_(x, z):
        def make():
            E = [((.1, 1, -.4), (.1, -1, -.4))]
            A = np.linspace(-.55, 1.25, 9)
            G = [((.46 * np.cos(a), .40, .40 + .46 * np.sin(a)), (-.46 * np.cos(a), -.40, .40 + .46 * np.sin(a))) for a in A]
            b = posed('demon', feet=((.26, .30, -.62), (.0, -.34, -.62)), knees=((.6, 1, 0), (.6, -1, 0)), arms=((.50, .2, .10), (-.46, -.40, .06)), twist=1.35, look=.7)
            more, H = extra_arms('demon', G, E * 9, twist=1.35)
            parts = [skin(b), eyes(b, True), dressed(b), flap(b)] + crown(b, .2, 'cone') + jewels(b) + chains(b) + more + heads(b, 5, 3)
            for i, h in enumerate(H):
                d = V([.6 if i % 2 == 0 else -.6, 0, 1.])
                parts.append(line([h - d * .06, h + d * .24], [.010, .016], 6) if i % 3 else leaf(h, d, .26, .035))
            return parts
        W.put(kept('ravana20', make, .62, W.k, deep=.034, yaw=-25), x, z, .024)
    chariot(W, 1.05, .52, .62, king_, 2, 'run', 8)
    return W.band(.022, .044, .012)


# ---------- the two walls of 1546 to 1564 ----------
def later(wide, seed):
    W = Wall(wide, 2.4, KS['later'])
    return W.leaves(0, 2.4, .13, .0022, seed)


def on_garuda(W, x, z, size, name, hd='cone', more=None):
    """A god on the shoulders of Garuda, half man, half bird."""
    fig(W, 'gar', x, z, size, 'lunge', 'helmet', 'strong', more=[lambda b: wings(b, .85)], base=.012, deep=.026, arms=((.40, .30, .74), (-.30, -.40, .74)), twist=1.2, look=.8, wild=True)

    def make():
        b = posed('strong', **{**F['shoot'], 'feet': ((.20, .16, -.62), (-.16, -.16, -.62))})
        a, H = extra_arms('strong', [((.40, .30, .82), (-.30, -.42, .84))], [((.1, 1, -.2), (-.1, -1, -.2))], twist=1.1)
        parts = [skin(b), eyes(b), dressed(b), flap(b)] + crown(b, .22, hd) + jewels(b) + chains(b) + a + bow(hand(b, 'L'), hand(b, 'R'), .5)
        parts += [lathe([(.001, .015), (.05, .015), (.10, .008), (.115, 0)], H[0] + [0, 0, .12], (0, -1, 0), 24), line([H[1] - [0, 0, .06], H[1] + [0, 0, .24]], [.016, .040], 9)]
        return parts + (more(b) if more else [])
    W.put(kept('ong' + name, make, size * .92, W.k, deep=.028), x + .02, z + 1.06 * size, .026)
    return W


def garuda_vishnu():
    """Vishnu on Garuda among the demons, who come from both sides."""
    W = later(3.2, 51)
    crowd(W, .055, 1.78, [LANKA[1], LANKA[1]], 61, .31, .42, [(.90, 2.25, .55, 2.6)], .43)
    on_garuda(W, 1.58, .40, .66, 'vishnu')
    return W.band(.022, .044, .010)


def demon_riders():
    W = later(3.6, 52)
    crowd(W, 1.70, 1.70, [LANKA[1], LANKA[1]], 62, .31, .40, [(.45, .95, 0, 3), (2.30, 2.90, 0, 3)])
    chariot(W, .70, .66, .54, lord('sword', 'helmet', .50, W=W, who='demon'), 2, 'run', 8)
    W.put(kept('elephant-up-0.5', lambda: herd.elephant('up', .5), .36, W.k, deep=.028).fade(20, 150, .4), 2.60, .62, .008)
    lord('bow', 'helmet', .44, W=W, who='demon')(2.58, .62 + 2.08 * .36)
    ranks(W, .055, .38, 'spear', ('helmet', 'helmet'), .20)
    return W.band(.022, .044, .010)


def krishna():
    """Krishna on Garuda before the city of Bana, which stands in fire; Garuda puts the fire out."""
    W = later(3.4, 53)
    crowd(W, .055, 1.75, [KURU[0], LANKA[1]], 63, .31, .40, [(.60, 1.90, .4, 2.6), (2.35, 3.4, .55, 1.9)], .43)
    p = [line([(u, 0, 0), (u, 0, 1.10)], .030, 10) for u in np.linspace(0, .84, 7)] + [line([(-.06, -.02, q), (.92, -.02, q)], .034, 10) for q in (0, .55, 1.12)] + [leaf((u, -.02, 1.14), (0, 0, 1), .16, .05) for u in np.linspace(0, .84, 8)]
    W.put(stamp(p, 1, W.k, deep=.014), 2.42, .52, .004)
    flame = lambda: [leaf((u, -.02 * (i % 3), .02 * (i % 4)), (.35 * np.sin(i * 2.1), 0, 1), .34 + .26 * abs(np.sin(i * 1.7)), .055) for i, u in enumerate(np.linspace(-.45, .55, 22))]
    W.put(kept('cityfire', flame, 1, W.k, deep=.016), 2.80, .62, .010)
    on_garuda(W, 1.25, .40, .66, 'krishna', more=lambda b: heads(b, 5, 2))
    return W.band(.022, .044, .010)


def bana():
    """The demon Bana with his many arms, on a chariot drawn by lions; ours are horses with manes."""
    W = later(3.0, 54)
    crowd(W, .055, 1.75, [LANKA[1], KURU[1]], 64, .31, .40, [(.5, 1.5, .8, 2.6)], .43)

    def king_(x, z):
        def make():
            E = [((.1, 1, -.4), (.1, -1, -.4))]
            G = [((.44 * np.cos(a), .40, .40 + .44 * np.sin(a)), (-.44 * np.cos(a), -.40, .40 + .44 * np.sin(a))) for a in np.linspace(-.4, 1.2, 5)]
            b = posed('demon', feet=((.26, .30, -.62), (.0, -.34, -.62)), knees=((.6, 1, 0), (.6, -1, 0)), arms=((.50, .2, .10), (-.46, -.40, .06)), twist=1.3, look=.6)
            more, H = extra_arms('demon', G, E * 5, twist=1.3)
            return [skin(b), eyes(b, True), dressed(b), flap(b)] + crown(b, .2, 'helmet') + jewels(b) + chains(b) + more + [leaf(h, (.4 if i % 2 == 0 else -.4, 0, 1), .30, .035) for i, h in enumerate(H)]
        W.put(kept('bana', make, .62, W.k, deep=.032, yaw=-25), x, z, .024)
    chariot(W, 1.0, .52, .60, king_, 2, 'rear', 16)
    return W.band(.022, .044, .010)


PANELS = {'relief': {'chief-a': chief_a, 'chief-d': chief_d, 'chief-b': chief_b, 'riders-a': riders_a, 'women': women, 'audience': audience, 'chief-c': chief_c, 'riders-b': riders_b, 'officer': officer},
          'milk': {'ravana': ravana, 'asuras': asuras, 'many-heads': many_heads, 'vishnu': vishnu, 'devas': devas, 'brahma': brahma, 'shiva': shiva, 'hanuman': hanuman},
          'hells': {'yama': yama, 'two-roads': two_roads, 'heaven-hell': heaven_hell, 'to-heaven': to_heaven, **{f'hell-{n}' if n != 'raurava' else n: hell_of(n, w) for n, w in (('stake', 1.79), ('net', 1.74), ('nails', 1.70), ('raurava', 1.67))}},
          'battles': {'kuru-march': kuru_march, 'kuru-chariot': kuru_chariot, 'lanka-monkeys': lanka_monkeys, 'lanka-chariot': lanka_chariot, 'lanka-fight': lanka_fight, 'kuru-elephant': kuru_elephant, 'rama': rama, 'ravana-chariot': ravana_chariot, 'kuru-fight': kuru_fight},
          'later': {'garuda-vishnu': garuda_vishnu, 'demon-riders': demon_riders, 'krishna': krishna, 'bana': bana}}


def pack(name):
    """All panels of a sheet beside each other, with the light that falls between the figures."""
    if name == 'relief':
        info = write([(n, np.load(os.path.join(WORK, f'relief-{n}.npy')), K, *(['under'] if n == 'audience' else [])) for n in PANELS[name]], os.path.join(OUT, 'relief'), 44, os.path.join(OUT, 'small', 'relief'), form_quality=40)
        head = {'size': [4096, 4096], 'slope': SLOPE, 'low': LOW, 'span': SPAN}
        to = os.path.join(OUT, 'reliefs.json')
    else:
        info = write([(n, np.load(os.path.join(WORK, f'{name}-{n}.npy')), KS[name]) for n in PANELS[name]], os.path.join(OUT, f'piece-{name}'), 34, os.path.join(OUT, 'small', f'piece-{name}'), form_quality=28)
        head, to = {}, os.path.join(HERE, f'walls-{name}.json')
    with open(to, 'w', encoding='utf-8') as fh:
        json.dump({'_doc': 'Written by tools/places/angkor-wat/carvings.py. Do not edit.', **head, 'panels': info}, fh, indent=1)
        fh.write('\n')


if __name__ == '__main__' and sys.argv[1] == 'pack':
    pack(sys.argv[2])
elif __name__ == '__main__':
    sheet_, names = sys.argv[1], sys.argv[2:]
    os.makedirs(WORK, exist_ok=True)
    for n in names or PANELS[sheet_]:
        W = PANELS[sheet_][n]()
        np.save(os.path.join(WORK, f'{sheet_}-{n}.npy'), W.z.astype(np.float32))
        print(n, W.z.shape, f'{W.z.min() * 1000:.1f} to {W.z.max() * 1000:.1f} mm', flush=True)
