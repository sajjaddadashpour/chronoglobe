#!/usr/bin/env python3
"""The stone people of Notre-Dame and the animals of the square, sculpted in code.

    python3 -m pip install numpy scikit-image fast-simplification embreex
    python3 tools/places/notre-dame/sculptures.py [name ...] [--join]    # writes public/places/notre-dame/sculptures.glb

No statue is copied: each is a type of the years 1200 to 1258 (a king, an apostle with a book, a bishop, the Virgin with her child), long and narrow,
with straight deep folds and small heads, as those of the front are described. They were painted: traces found on the fragments of the statues
show blue, red, green, yellow and gold. Which garment had which colour here is our choice. x is the way a figure looks, y its left, z up, in metres.
"""
import importlib.util
import os
import pickle
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', 'persepolis')]
from sculpt import Grid, Points, box, carve, chain, cut, egg, join, mirror, moved, near, ridges, tube, turned, write  # noqa: E402
from sculptures import Shape  # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'notre-dame', 'sculptures.glb')
WORK = os.path.join(os.path.expanduser('~'), '.cache', 'chronoglobe-places', 'sculptures-notre-dame')
BLUE, RED, GREEN, OCHRE, GOLD, WHITE = (58, 84, 142), (156, 46, 38), (62, 104, 74), (196, 146, 66), (214, 168, 70), (226, 216, 192)
FLESH, BROWN, GREY, DARK, STONE, ROSE, VIOLET = (214, 170, 138), (104, 70, 44), (150, 140, 128), (52, 38, 32), (206, 196, 176), (182, 104, 96), (104, 72, 112)


def standing(robe, cloak, hem=GOLD, head='beard', crown=None, hold=None, arms='book', turn=1, hair=BROWN, wings=False, child=False, halo=False, veil=None, lean=0., seated=False, seed=0):
    """A figure of a column: 1.8 m with its head. Folds run straight from the belt to the feet; the cloak lies over one arm in slanting folds."""
    def f(G0):
        G = Points.__new__(Points)  # narrow in the shoulders, as the figures of a door are
        G.x, G.y, G.z = G0.x, G0.y * (1.06 if seated or wings else 1.17), G0.z
        if hasattr(G0, 'shape'):
            G.shape = G0.shape
        M, T = mirror(G), moved(G, (0, 0, 0)) if turn > 0 else None
        if turn < 0:
            T = Points.__new__(Points)
            T.x, T.y, T.z = G.x, -G.y, G.z
        a = np.arctan2(G.y, G.x + .02)
        low = np.clip((.98 - G.z) / .9, 0, 1)
        pleat = ridges(a * 1.0 + .06 * np.sin(G.z * 5 + seed), .30, .75) * (.006 + .020 * low) * np.clip(G.z / .06, 0, 1)
        P = []
        if seated:
            body = turned(G, [(.60, .155), (.72, .150), (.92, .165), (1.12, .175), (1.32, .165), (1.42, .10), (1.47, .06)], (-.10, 0), .78, 1.12)
            lap = chain(M, [(-.08, .10, .62, .13), (.22, .13, .60, .115), (.27, .13, .30, .095), (.29, .13, .06, .085)], k=.05)
            drape = np.maximum(box(G, (.12, 0, .33), (.17, .21, .31), .06), -G.z)
            P += [(body - .008 * ridges(a, .22), robe, .03), (join(lap, drape, .06) - .016 * ridges(G.y + .05 * np.sin(G.z * 7), .075), robe, .06), (box(G, (-.10, 0, .29), (.24, .33, .29), .015), STONE, .01)]
            up = -.02
        else:
            body = turned(G, [(.02, .205), (.10, .190), (.45, .168), (.80, .150), (1.00, .138), (1.18, .158), (1.34, .160), (1.42, .105), (1.47, .058)], (0, 0), .74, 1.10)
            P += [(body - pleat, robe, .02), (np.maximum(np.abs(body - .006) - .010, np.abs(G.z - 1.015) - .018), hem, .006), (np.maximum(body - pleat - .004, np.abs(G.z - .075) - .030), hem, .004)]
            shoe = egg(M, (.13, .075, .028), (.085, .040, .034))
            P.append((shoe, DARK, .008))
            up = 0
        X = G.x + (.10 if seated else 0)
        g = moved(G, (-.10 if seated else 0, 0, up))
        gm = mirror(g)
        # the cloak: a shell behind and on the shoulders, open in front, with an apron of slanting folds
        shell = turned(g, [(.10 if not seated else .60, .225), (.5 if not seated else .7, .205), (.95, .185), (1.25, .200), (1.36, .185), (1.44, .100), (1.48, .070)], (-.012, 0), .82, 1.14)
        gap = np.abs(np.arctan2(g.y, g.x + .03)) - (.62 + .25 * np.clip(1.3 - g.z, 0, 1))
        P.append((np.maximum(shell - .010 * ridges(a + .3, .24), -gap * .16), cloak, .012))
        slant = T.z - 1.02 + .55 * T.y
        P.append((np.maximum(np.maximum(shell + .004 - .011 * ridges(slant + .4 * T.x, .085), np.abs(slant + .16) - .20), -T.x), cloak, .02))
        # arms and what they hold
        if arms == 'book':
            P += [(chain(gm, [(-.01, .185, 1.33, .066), (.02, .215, 1.10, .056), (.16, .10, 1.06, .042)], k=.03) - .004 * ridges(g.x + g.z, .05), robe, .03), (egg(moved(g, (.20, -.035 * turn, 1.09)), (0, 0, 0), (.045, .032, .055)), FLESH, .008), (box(moved(g, (.205, .055 * turn, 1.13), pitch=-14), (0, 0, 0), (.026, .070, .095), .006), hem if robe != hem else RED, .004)]
        elif arms == 'bless':
            P += [(chain(T if not seated else moved(T, (-.10, 0, up)), [(-.01, -.185, 1.33, .066), (.06, -.230, 1.12, .056), (.19, -.20, 1.27, .038)], k=.03), robe, .03), (chain(moved(T, (-.10 if seated else 0, 0, up)), [(.19, -.20, 1.29, .032), (.20, -.20, 1.40, .017)]), FLESH, .008), (chain(moved(T, (-.10 if seated else 0, 0, up)), [(-.01, .185, 1.33, .066), (.02, .215, 1.10, .056), (.17, .12, 1.05, .042)], k=.03), robe, .03), (box(moved(T, (.20 - (.10 if seated else 0), .10, 1.12 + up), pitch=-14), (0, 0, 0), (.026, .070, .095), .006), GOLD, .004)]
        elif arms == 'pray':
            P += [(chain(gm, [(-.01, .185, 1.33, .064), (.04, .205, 1.12, .054), (.17, .045, 1.17, .036)], k=.03), robe, .03), (chain(gm, [(.175, .016, 1.17, .028), (.20, .010, 1.27, .015)]), FLESH, .008)]
        elif arms == 'raise':
            P += [(chain(gm, [(-.01, .185, 1.33, .064), (.05, .30, 1.20, .052), (.10, .33, 1.38, .036)], k=.03), robe, .03), (egg(gm, (.10, .335, 1.45), (.020, .038, .055)), FLESH, .008)]
        else:  # one arm down with the edge of the cloak, one holding a staff or a sceptre
            P += [(chain(T, [(-.01, .185, 1.33, .066), (.0, .235, 1.08, .056), (.12, .20, .98, .042)], k=.03), robe, .03), (chain(T, [(-.01, -.185, 1.33, .066), (.05, -.235, 1.10, .056), (.17, -.19, 1.12, .042)], k=.03), robe, .03), (egg(T, (.20, -.19, 1.13), (.042, .036, .045)), FLESH, .008), (egg(T, (.15, .20, .985), (.042, .036, .042)), FLESH, .008)]
        if hold == 'sceptre':
            P += [(chain(T, [(.215, -.19, .86, .011), (.215, -.19, 1.44, .011)]), GOLD, .003), (egg(T, (.215, -.19, 1.48), (.030, .030, .045)), GOLD, .004)]
        if hold == 'crozier':
            t = np.linspace(0, 5.2, 14)
            P += [(np.minimum(chain(T, [(.225, -.19, .02, .012), (.225, -.19, 1.52, .012)]), chain(T, [(.225 + .0 * q, -.19 + .085 * (1 - q / 6.5) * np.cos(np.pi - q) + .085, 1.52 + .085 * (1 - q / 6.5) * np.sin(q), .012) for q in t])), GOLD, .003)]
        if hold == 'trumpet':
            P.append((chain(T, [(.10, -.08, 1.60, .010), (.34, -.20, 1.52, .013), (.44, -.25, 1.485, .034)]), GOLD, .003))
        if child:
            c = moved(T, (.13, .15, 1.10))
            P += [(egg(c, (0, 0, .06), (.075, .070, .13)) - .005 * ridges(c.y + c.z * .4, .04), OCHRE, .015), (egg(c, (.01, 0, .235), (.050, .046, .056)), FLESH, .008), (egg(c, (-.012, 0, .25), (.052, .051, .052)), BROWN, .004), (chain(c, [(.03, -.05, .13, .024), (.11, -.09, .17, .016)]), FLESH, .008)]
        # the head
        h = moved(g, (.018 + lean, 0, 1.60))
        hm = mirror(h)
        P.append((chain(g, [(0, 0, 1.42, .050), (.01, 0, 1.52, .044)]), FLESH, .02))
        skull = join(egg(h, (.0, 0, .018), (.080, .066, .092)), egg(h, (.022, 0, -.045), (.054, .046, .052)), .03)
        nose = chain(h, [(.076, 0, .022, .007), (.094, 0, -.018, .011)])
        brow = chain(hm, [(.074, .012, .030, .009), (.064, .042, .028, .008)])
        P += [(skull, FLESH, .012), (nose, FLESH, .010), (brow, FLESH, .010), (egg(hm, (.071, .026, .010), (.010, .014, .008)), WHITE, .003), (egg(hm, (.0785, .026, .010), (.004, .006, .006)), DARK, .001), (egg(h, (.074, 0, -.046), (.010, .020, .006)), ROSE, .004)]
        wave = .006 * ridges(h.z + .4 * np.abs(h.y) + .15 * h.x, .024)
        if veil:
            v = join(egg(h, (-.014, 0, .022), (.096, .084, .104)), chain(hm, [(-.03, .070, -.02, .034), (-.02, .100, -.16, .040), (.0, .13, -.24, .030)], .8, k=.04), .03)
            P.append((np.maximum(v - .3 * wave, -(egg(h, (.075, 0, -.01), (.070, .052, .095)))), veil, .004))
        elif head != 'bald':
            hair_ = join(egg(h, (-.018, 0, .030), (.084, .076, .088)), chain(hm, [(-.02, .066, .0, .026), (-.030, .076, -.085, .026), (-.020, .072, -.135, .018)], k=.03), .03) - wave
            P.append((np.maximum(hair_, h.x - .034 - .25 * np.maximum(h.z - .05, 0)), hair, .008))
        if head == 'beard':
            P.append((np.maximum(join(egg(h, (.036, 0, -.080), (.046, .046, .050)), chain(h, [(.045, 0, -.10, .036), (.050, 0, -.165, .014)]), .02) - .005 * ridges(h.y + .01 * np.sin(h.z * 40), .016), -(egg(h, (.088, 0, -.045), (.026, .022, .012)))), hair, .006))
        if crown == 'crown':
            r = np.hypot(h.x + .008, h.y)
            top = .088 + .030 * np.maximum(0, np.cos(np.arctan2(h.y, h.x + .008) * 8)) ** 2
            P.append((np.maximum(np.maximum(np.abs(r - .084) - .008, .058 - h.z), h.z - top), GOLD, .003))
        if crown == 'mitre':
            P.append((np.maximum(turned(h, [(.055, .086), (.11, .080), (.225, .004)], (-.006, 0), 1.0, .92), -np.maximum(np.abs(h.x + .006) - .012, .13 - h.z)), WHITE, .004))
            P.append((np.maximum(turned(h, [(.055, .090), (.082, .088)], (-.006, 0), 1.0, .92), -1), GOLD, .003))
        if halo:
            d = np.hypot(h.y, h.z)
            P.append((np.maximum(np.abs(h.x + .070) - .012, d - .165 + .006 * np.cos(np.arctan2(h.z, h.y) * 24)), GOLD, .003))
        if wings:
            w = gm
            u, v = w.y - .10, w.z - 1.34
            plate = np.maximum(np.maximum(np.abs(w.x + .12 + .25 * u * u) - .022 - .006 * ridges(u + .22 * v, .052), np.hypot(np.maximum(u, 0) / .30, np.minimum(v, 0) / .72 + np.maximum(v, 0) / .24) - 1), -u) * .7
            P.append((plate, OCHRE if robe != OCHRE else WHITE, .010))
        return P
    return f


def risen(kind):
    """One of the dead who rises: half a body, out of an open grave."""
    def f(G):
        M = mirror(G)
        P = [(np.maximum(box(G, (.02, 0, .26), (.24, .36, .26), .01), -box(G, (.02, 0, .44), (.18, .30, .26), .01)), STONE, .01),
             (turned(G, [(.30, .13), (.70, .135), (1.05, .17), (1.18, .11), (1.26, .06)], (0, 0), .75, 1.1) - .006 * ridges(G.y + .2 * G.z, .06), WHITE if kind else ROSE, .03)]
        P.append((chain(M, [(0, .18, 1.10, .055), (.10, .24, .95, .045), (.20, .07 if kind else .22, 1.05 if kind else 1.25, .032)], k=.03), FLESH, .03))
        h = moved(G, (.02, 0, 1.40), yaw=18 if kind else -22)
        P += [(chain(G, [(0, 0, 1.2, .05), (.01, 0, 1.32, .045)]), FLESH, .02), (join(egg(h, (0, 0, .018), (.080, .066, .092)), egg(h, (.022, 0, -.045), (.054, .046, .052)), .03), FLESH, .012), (chain(h, [(.076, 0, .022, .007), (.094, 0, -.018, .011)]), FLESH, .01), (np.maximum(egg(h, (-.018, 0, .030), (.086, .078, .090)) - .005 * ridges(h.z, .024), h.x - .034), BROWN if kind else OCHRE, .008), (egg(mirror(h), (.074, .026, .010), (.008, .012, .007)), DARK, .003)]
        if not kind:
            P.append((box(moved(G, (.05, .10, .62), roll=24), (0, 0, 0), (.27, .40, .035), .01), STONE, .005))
        return P
    return f


def crucified(G0):
    """Christ on the cross, as the carvers of the 13th century made him: the head sunk to one side, one foot over the other. 1.9 m, looks to x."""
    G = moved(G0, (0, 0, 0))
    M = mirror(G)
    bend = .035 * np.sin(np.clip(G.z / 1.4, 0, 1) * np.pi)
    B = Points.__new__(Points)
    B.x, B.y, B.z = G.x, G.y - bend, G.z
    m = mirror(B)
    ribs = .004 * ridges(B.z + .25 * np.abs(B.y), .045) * np.clip((B.z - 1.02) / .06, 0, 1) * np.clip((1.30 - B.z) / .06, 0, 1)
    P = [(turned(B, [(.80, .105), (.92, .118), (1.04, .105), (1.20, .142), (1.34, .150), (1.42, .085), (1.47, .05)], (0, 0), .66, 1.10) - ribs, FLESH, .02),
         (chain(m, [(.0, .065, .86, .082), (.075, .035, .47, .055), (.0, .020, .12, .036)], k=.03), FLESH, .02), (chain(m, [(.0, .015, .12, .032), (.075, .008, .045, .022)]), FLESH, .01),
         (chain(M, [(0, .15, 1.37, .058), (-.02, .43, 1.475, .042), (-.035, .74, 1.60, .030)], k=.02), FLESH, .02), (egg(M, (-.03, .80, 1.625), (.016, .052, .030)), FLESH, .008), (egg(M, (-.008, .785, 1.62), (.014, .009, .009)), DARK, .002), (egg(G, (.085, .008, .075), (.014, .010, .010)), DARK, .002)]
    a = np.arctan2(B.y, B.x)
    cloth = turned(B, [(.50, .165), (.62, .155), (.80, .135), (.95, .128), (1.00, .118)], (.015, 0), .82, 1.06)
    P += [(cloth - .010 * ridges(a * .16 + .5 * B.z, .035), WHITE, .006), (chain(moved(B, (.06, -.13, .90)), [(0, 0, 0, .030), (.02, -.03, -.13, .034), (.0, -.03, -.30, .024)]) - .004 * ridges(B.y, .02), WHITE, .01)]
    P.append((chain(G, [(0, .02, 1.42, .046), (.05, -.01, 1.52, .040)]), FLESH, .02))
    h = moved(G, (.075, -.035, 1.575), pitch=22, roll=20)
    hm = mirror(h)
    P += [(join(egg(h, (0, 0, .018), (.080, .066, .092)), egg(h, (.022, 0, -.045), (.054, .046, .052)), .03), FLESH, .012), (chain(h, [(.076, 0, .022, .007), (.094, 0, -.018, .011)]), FLESH, .01), (chain(hm, [(.074, .012, .030, .009), (.064, .042, .028, .008)]), FLESH, .01), (egg(hm, (.076, .026, .006), (.006, .013, .0025)), DARK, .001), (egg(h, (.074, 0, -.046), (.010, .018, .005)), ROSE, .003)]
    wave = .006 * ridges(h.z + .4 * np.abs(h.y) + .15 * h.x, .024)
    P += [(np.maximum(join(egg(h, (-.018, 0, .030), (.086, .078, .090)), chain(hm, [(-.02, .066, .0, .026), (-.025, .078, -.09, .026), (.0, .080, -.18, .018)], k=.03), .03) - wave, h.x - .036), BROWN, .008), (np.maximum(egg(h, (.036, 0, -.080), (.046, .046, .050)) - .004 * ridges(h.y, .014), -egg(h, (.088, 0, -.045), (.026, .022, .012))), BROWN, .006)]
    P.append((np.maximum(np.abs(np.hypot(np.hypot(h.x + .004, h.y) - .082, h.z - .066 - .006 * np.sin(np.arctan2(h.y, h.x) * 7)) - .004) - .008, -1), GREEN, .002))
    # the cross, with ends that widen
    y, z = np.abs(G.y), np.abs(G.z - 1.62)
    up = np.maximum(np.maximum(np.abs(G.x + .105) - .035, y - .085 - .05 * np.clip((np.abs(G.z - 1.0) - .80) / .12, 0, 1)), np.abs(G.z - 1.0) - 1.0)
    arm = np.maximum(np.maximum(np.abs(G.x + .105) - .035, z - .085 - .05 * np.clip((y - .82) / .12, 0, 1)), y - 1.0)
    P += [(np.minimum(up, arm), GREEN, .004), (np.maximum(np.minimum(up, arm) - .012, G.x + .100), GOLD, .003), (box(G, (-.02, 0, .035), (.05, .06, .03), .008), GOLD, .004)]
    return P


def chimera(G):
    """The winged thinker on the high gallery: a type of the restoration of the 1840s, not of the Middle Ages."""
    M = mirror(G)
    fur = .008 * ridges(G.z + .5 * G.x + .1 * np.sin(G.y * 18), .05)
    P = [(join(egg(G, (-.05, 0, .55), (.24, .24, .42)), egg(G, (.02, 0, .88), (.20, .28, .18)), .10) - fur, STONE, .05), (chain(M, [(.0, .27, .90, .085), (.20, .26, .52, .065), (.26, .10, .78, .050)], k=.05) - fur * .6, STONE, .05), (egg(M, (.27, .06, .86), (.06, .045, .09)), STONE, .03)]
    h = moved(G, (.16, 0, 1.08), pitch=-12)
    m = mirror(h)
    P += [(join(egg(h, (0, 0, .03), (.15, .125, .15)), chain(h, [(.08, 0, -.04, .085), (.18, 0, -.06, .055)]), .05), STONE, .06), (chain(m, [(.02, .07, .15, .035), (-.04, .10, .27, .010)]), STONE, .02), (egg(m, (-.01, .15, .05), (.02, .05, .07)), STONE, .015), (egg(m, (.135, .05, .045), (.022, .024, .018)), DARK, .006), (chain(m, [(.10, .015, .085, .016), (.13, .075, .075, .020)]), STONE, .012), (egg(h, (.225, 0, -.075), (.025, .055, .018)), DARK, .006)]
    u, v = M.y - .16, M.z - .95
    P.append((np.maximum(np.maximum(np.abs(M.x + .22 + .3 * u * u) - .03 - .010 * ridges(u + .3 * v, .09), np.hypot(np.maximum(u, 0) / .36, np.minimum(v, 0) / .75 + np.maximum(v, 0) / .42) - 1), -u - .04) * .7, STONE, .02))
    P.append((box(G, (0, 0, .06), (.30, .30, .08), .01), STONE, .02))
    return P


def hen(tone, cock=False):
    def f(G):
        M = mirror(G)
        feather = .0025 * ridges(G.x + .5 * G.z + .1 * np.sin(G.y * 60), .018)
        P = [(join(egg(G, (0, 0, .20), (.125, .078, .085)), egg(G, (.07, 0, .215), (.065, .062, .075)), .04) - feather, tone, .02), (chain(G, [(.09, 0, .25, .042), (.125, 0, .335, .026)]), tone, .03), (egg(G, (.140, 0, .358), (.030, .022, .024)), tone, .012), (chain(G, [(.165, 0, .355, .010), (.190, 0, .346, .003)]), OCHRE, .004), (np.maximum(np.abs(G.y) - .006, egg(G, (.135, 0, .388), (.030 if cock else .020, .02, .022 if cock else .013))), RED, .003), (egg(G, (.160, 0, .335), (.007, .010, .014)), RED, .003), (egg(M, (.154, .020, .364), (.004, .003, .004)), DARK, .001), (chain(M, [(.01, .035, .13, .012), (.02, .037, .012, .007)]), OCHRE, .006), (np.minimum(chain(M, [(.02, .037, .008, .006), (.065, .037, .005, .004)]), chain(M, [(.02, .037, .008, .006), (.050, .064, .005, .004)])), OCHRE, .004)]
        P.append((chain(G, [(-.09, 0, .235, .042), (-.17, 0, .31, .030), (-.21, 0, .38 if cock else .33, .012)], .5), (40, 58, 52) if cock else tone, .02))
        if cock:
            P.append((chain(G, [(-.17, 0, .33, .022), (-.25, 0, .36, .020), (-.29, 0, .27, .008)], .5), (40, 58, 52), .02))
        return P
    return f


def pigeon(G):
    M = mirror(G)
    return [(join(egg(G, (0, 0, .105), (.105, .050, .050)), egg(G, (.055, 0, .118), (.052, .045, .050)), .03), (118, 124, 136), .01), (chain(G, [(.075, 0, .135, .032), (.095, 0, .185, .019)]), (74, 96, 92), .02), (egg(G, (.105, 0, .200), (.023, .017, .018)), (92, 100, 114), .008), (chain(G, [(.125, 0, .198, .006), (.143, 0, .192, .002)]), DARK, .003), (chain(G, [(-.08, 0, .10, .030), (-.18, 0, .085, .018)], 1.4), (84, 90, 102), .02), (np.maximum(egg(M, (-.01, .042, .115), (.090, .016, .032)), -1), (150, 154, 160), .004), (chain(M, [(.0, .018, .07, .007), (.008, .020, .005, .004)]), (178, 84, 78), .004), (egg(M, (.114, .015, .204), (.003, .002, .003)), (200, 90, 40), .001)]


V = .0072
S = lambda fn, lo=(-.34, -.36, -.005), hi=(.34, .36, 1.84), v=V, tris=(8000, 700): (fn, lo, hi, v, tris)
SHAPES = {
    'apostle': S(standing(BLUE, RED, halo=True)),
    'apostle2': S(standing(GREEN, OCHRE, hem=RED, arms='staff', hold='sceptre', turn=-1, hair=GREY, halo=True, seed=2)),
    'king': S(standing(RED, BLUE, crown='crown', arms='staff', hold='sceptre', seed=1)),
    'king2': S(standing(OCHRE, GREEN, crown='crown', arms='book', turn=-1, hair=GREY, seed=3)),
    'king3': S(standing(BLUE, ROSE, crown='crown', arms='staff', hold='sceptre', turn=-1, seed=5)),
    'elder': S(standing(WHITE, RED, crown='crown', arms='book', hair=WHITE, seed=4), tris=(2600, 260)),
    'bishop': S(standing(WHITE, RED, head='', crown='mitre', arms='staff', hold='crozier', seed=2), hi=(.36, .36, 1.88)),
    'angel': S(standing(WHITE, BLUE, head='', arms='pray', wings=True, hair=OCHRE, halo=False, seed=1), lo=(-.36, -.46, -.005), hi=(.34, .46, 1.84), tris=(3600, 320)),
    'virgin': S(standing(RED, BLUE, head='', crown='crown', arms='staff', child=True, veil=WHITE, seed=6)),
    'christ': S(standing(RED, BLUE, arms='bless', halo=True, seed=7)),
    'judge': S(standing(WHITE, RED, arms='raise', halo=True, seated=True), lo=(-.42, -.44, -.005), hi=(.44, .44, 1.80)),
    'blessed': S(standing(GREEN, WHITE, head='', arms='pray', crown='crown', hair=OCHRE, seed=8), tris=(2400, 240)),
    'risen': S(risen(0), lo=(-.32, -.48, -.005), hi=(.34, .48, 1.56), tris=(2400, 240)),
    'risen2': S(risen(1), lo=(-.32, -.40, -.005), hi=(.32, .40, 1.56), tris=(2400, 240)),
    'chimera': S(chimera, lo=(-.5, -.58, -.02), hi=(.46, .58, 1.42), v=.011, tris=(6000, 500)),
    'crucified': S(crucified, lo=(-.18, -1.04, -.02), hi=(.22, 1.04, 2.04), v=.0078, tris=(9000, 900)),
    'hen': S(hen((150, 98, 62)), lo=(-.26, -.10, -.003), hi=(.22, .10, .42), v=.0032, tris=(2600, 260)),
    'cock': S(hen((172, 92, 46), True), lo=(-.32, -.10, -.003), hi=(.22, .10, .45), v=.0032, tris=(2800, 260)),
    'pigeon': S(pigeon, lo=(-.21, -.075, -.003), hi=(.155, .075, .23), v=.0026, tris=(1800, 180)),
}


def borrowed(place, names):
    """Animals of other places: the same shapes."""
    s = importlib.util.spec_from_file_location('beasts_' + place.replace('-', '_'), os.path.join(HERE, '..', place, 'sculptures.py'))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return {b: m.SHAPES[a] for a, b in names.items()}


def main(names):
    ALL = {**SHAPES, **borrowed('stonehenge', {'pig': 'pig', 'pig-pale': 'pig-pale', 'ox': 'ox', 'dog': 'dog'}), **borrowed('carthage', {'donkey': 'donkey'})}
    os.makedirs(WORK, exist_ok=True)
    for name in names or ALL:
        fn, lo, hi, step, tris = ALL[name][:5]
        s = Shape(fn)
        m = carve(Grid(lo, hi, step), s.dist, s.paint, tris, far=(hi[2] - lo[2]) * .35)
        pickle.dump(m, open(os.path.join(WORK, name + '.pkl'), 'wb'))
        print(name, [len(q['f']) for q in m], flush=True)
    if not names or '--join' in sys.argv:
        done = {n + t: q for n in ALL for q, t in zip(pickle.load(open(os.path.join(WORK, n + '.pkl'), 'rb')), ('', '_far'))}
        write(OUT, done, 'Chronoglobe, CC BY-SA 4.0')
        print(os.path.getsize(OUT) / 1e6, 'MB')


if __name__ == '__main__':
    main([a for a in sys.argv[1:] if not a.startswith('-')])
