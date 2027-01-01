#!/usr/bin/env python3
"""The animals of the lake works, and the god at the sluice, sculpted in code.

    python3 -m pip install numpy scikit-image fast-simplification embreex
    python3 tools/places/hampi/sculptures.py [name ...]    # writes public/places/hampi/sculptures.glb

Nuniz says that everything came to the city on pack oxen, two thousand a day. Cattle here have a hump, a deep dewlap and long ears. Buffaloes are named by
Paes and Nuniz. The god with the head of an elephant, Ganesha, who clears obstacles, is carved on a sluice of the dam (Archaeology, 2009); that carving itself we know only
from one picture, so the one here is ours, in the plain manner of village shrines. x is the way a figure looks, y its left, z up, in metres.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('korean', os.path.join(HERE, '..', 'hwaseong', 'sculptures.py'))
K = importlib.util.module_from_spec(_s)
_s.loader.exec_module(K)
E = K.E
sys.path.append(HERE)
import court_beasts  # noqa: E402
from sculpt import chain, egg, join, mirror, moved, ridges, write  # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'hampi', 'sculptures.glb')
PALE, SMOKE, DARK, HORN, SACK, ROPE, STONE, BLACK = (206, 198, 184), (150, 142, 132), (44, 38, 36), (92, 84, 76), (172, 142, 98), (150, 122, 80), (142, 130, 116), (62, 56, 54)


def zebu(pack=False, tone=PALE, shade=SMOKE):
    def f(G):
        M = mirror(G)
        rough = .003 * ridges(G.x + G.z * .6, .03)
        trunk = join(join(egg(G, (.36, 0, .93), (.40, .235, .31)), egg(G, (-.36, 0, .93), (.52, .245, .285)), .16), egg(G, (-.62, 0, 1.12), (.24, .15, .12)), .10) - rough
        hump = join(egg(G, (.44, 0, 1.30), (.20, .095, .155)), egg(G, (.36, 0, 1.38), (.12, .070, .095)), .08)
        a, b, hoof = E.four(M, (.48, .82), (-.72, .86), .120, .048)
        neck = chain(G, [(.62, 0, 1.06, .20), (.86, 0, 1.18, .145), (1.00, 0, 1.25, .115)], .60, k=.08)
        fold = .010 * np.sin(G.x * 42 + G.z * 18)
        dewlap = chain(G, [(.44, 0, .66, .060), (.66, 0, .66, .075), (.86, 0, .86, .065), (1.02, 0, 1.06, .035)], .30, k=.05) + fold * .5
        skull = join(chain(G, [(1.02, 0, 1.29, .112), (1.17, 0, 1.19, .088), (1.38, 0, 1.00, .058)], .80, k=.05), egg(G, (1.395, 0, .982), (.052, .056, .046)), .03)
        ear = egg(moved(M, (.99, .165, 1.20), pitch=10, roll=-48), (0, 0, 0), (.030, .115, .042))
        horn = chain(M, [(1.00, .070, 1.38, .036), (.97, .135, 1.50, .032), (.93, .185, 1.66, .024), (.95, .190, 1.82, .008)])
        eye = egg(M, (1.145, .080, 1.245), (.020, .012, .015))
        nose = egg(M, (1.438, .024, 1.000), (.012, .012, .010))
        tail = chain(G, [(-.86, 0, 1.10, .026), (-.95, 0, .84, .017), (-.95, 0, .52, .034), (-.94, 0, .36, .018)])
        parts = [(trunk, tone, .08), (hump, shade, .07), (a, tone, .08), (b, tone, .10), (hoof, DARK, .02), (neck, shade, .12), (dewlap, tone, .05), (skull, tone, .06), (ear, tone, .015), (horn, HORN, .01), (eye, DARK, .004), (nose, DARK, .003), (tail, DARK, .02)]
        if pack:  # two sacks of grain on a pad, tied under the belly
            bag = egg(M, (-.12, .33, .98), (.40, .165, .27)) + .010 * np.sin(G.x * 30 + 4 * np.sin(G.z * 9)) * np.sin(G.z * 22)
            pad = np.maximum(np.abs(trunk - .022) - .020, np.abs(G.x + .12) - .42) + 1e3 * (G.z < .95)
            girth = np.maximum(np.abs(np.minimum(trunk, bag) - .010) - .011, np.minimum(np.abs(G.x + .32), np.abs(G.x - .08)) - .016)
            parts += [(pad, (134, 64, 50), .006), (bag, SACK, .01), (girth, ROPE, .003)]
        return parts
    return f


def buffalo(G):
    M = mirror(G)
    trunk = join(join(egg(G, (.36, 0, .88), (.44, .30, .36)), egg(G, (-.38, 0, .88), (.58, .33, .35)), .16), egg(G, (.20, 0, 1.16), (.44, .13, .10)), .10) - .004 * ridges(G.x + G.z * .6, .035)
    a, b, hoof = E.four(M, (.50, .76), (-.74, .80), .150, .064)
    neck = chain(G, [(.62, 0, 1.00, .25), (.90, 0, 1.06, .18), (1.06, 0, 1.08, .145)], .68, k=.08)
    skull = join(chain(G, [(1.06, 0, 1.12, .140), (1.24, 0, 1.00, .110), (1.46, 0, .84, .080)], .82, k=.05), egg(G, (1.47, 0, .825), (.060, .076, .058)), .03)
    ear = egg(moved(M, (1.02, .215, 1.06), roll=-14), (0, 0, 0), (.028, .110, .048))
    horn = chain(M, [(1.06, .10, 1.22, .056), (.96, .26, 1.24, .050), (.74, .40, 1.27, .040), (.52, .42, 1.36, .026), (.40, .36, 1.44, .009)], .6)
    eye = egg(M, (1.20, .108, 1.075), (.020, .012, .016))
    tail = chain(G, [(-.94, 0, 1.02, .032), (-1.02, 0, .76, .020), (-1.01, 0, .48, .034), (-1.0, 0, .36, .020)])
    return [(trunk, BLACK, .08), (a, BLACK, .08), (b, BLACK, .10), (hoof, DARK, .02), (neck, BLACK, .12), (skull, BLACK, .06), (ear, BLACK, .015), (horn, HORN, .012), (eye, (20, 16, 14), .004), (tail, DARK, .02)]


def egret(G):
    """The white heron that follows cattle and diggers."""
    W = (236, 234, 226)
    feather = .0016 * ridges(G.x + .35 * G.z, .018)
    M = mirror(G)
    trunk = join(egg(moved(G, (0, 0, .27), pitch=-24), (0, 0, 0), (.135, .056, .060)), egg(G, (.06, 0, .30), (.06, .048, .055)), .04) - feather
    neck = chain(G, [(.08, 0, .31, .030), (.145, 0, .36, .019), (.100, 0, .42, .016), (.135, 0, .475, .018)], 1., k=.02)
    skull = egg(G, (.155, 0, .485), (.034, .018, .018))
    bill = chain(G, [(.180, 0, .483, .0085), (.245, 0, .470, .003)])
    leg = chain(M, [(-.01, .026, .24, .010), (.012, .028, .13, .0055), (-.004, .028, .010, .0050)])
    toes = np.minimum(chain(M, [(-.004, .028, .007, .005), (.050, .036, .005, .004)]), chain(M, [(-.004, .028, .007, .005), (-.030, .028, .005, .004)]))
    tail = chain(G, [(-.10, 0, .23, .030), (-.175, 0, .19, .010)], .8)
    return [(trunk, W, .01), (neck, W, .012), (skull, (238, 214, 168), .01), (bill, (214, 160, 62), .003), (np.minimum(leg, toes), (70, 66, 58), .003), (tail, W, .01)]


def ganesha(G):
    """The seated god in high relief on a slab, its back at x = 0."""
    M = mirror(G)
    n = .0035 * np.sin(G.y * 61 + 2 * np.sin(G.z * 43)) * np.sin(G.z * 57)
    slab = K.slab(G, (-.05, 0, .58), (.055, .43, .58), .03)
    arch = np.hypot(G.y, np.maximum(G.z - .68, 0))
    rim = np.maximum(np.abs(arch - .375) - .030, np.abs(G.x - .012) - .030) + 1e3 * (G.z < .10)
    beads = np.where(G.z > .10, np.hypot(np.hypot(G.x - .040, arch - .375), .022 * np.sin(np.where(G.z > .68, np.arctan2(G.z - .68, G.y) * 20, G.z * 54))) - .016, 9)
    seat = join(K.slab(G, (.06, 0, .085), (.10, .36, .05), .015), K.slab(G, (.05, 0, .15), (.085, .31, .028), .02), .01) + .006 * np.sin(G.y * 46) * (G.z < .135)
    belly = join(egg(G, (.10, 0, .44), (.135, .175, .165)), egg(G, (.07, 0, .60), (.10, .165, .11)), .06)
    leg = join(chain(M, [(.05, .12, .26, .075), (.13, .27, .24, .068)]), chain(M, [(.13, .27, .23, .060), (.165, .10, .205, .045), (.17, .02, .195, .035)]), .03)
    head = join(egg(G, (.11, 0, .80), (.105, .125, .115)), egg(M, (.10, .050, .875), (.075, .062, .055)), .04)
    ear = join(egg(M, (.050, .205, .79), (.026, .095, .115)), egg(M, (.045, .235, .73), (.022, .055, .075)), .03) + .004 * np.sin(G.y * 50)
    trunk = chain(G, [(.185, 0, .775, .058), (.225, .0, .67, .048), (.225, .012, .56, .041), (.215, .055, .47, .035), (.205, .115, .440, .029), (.20, .150, .475, .022)], 1., k=.03) + .0035 * np.sin(G.z * 190) * (G.z < .74)
    tusk = chain(M, [(.175, .060, .735, .018), (.215, .085, .700, .009)])
    arm1 = chain(M, [(.05, .165, .625, .050), (.06, .290, .600, .042), (.085, .315, .720, .032), (.085, .300, .770, .034)], 1., k=.03)
    arm2 = chain(M, [(.07, .165, .600, .048), (.115, .255, .470, .040), (.170, .200, .400, .032), (.185, .170, .395, .034)], 1., k=.03)
    crown = join(chain(G, [(.07, 0, .915, .105), (.06, 0, .975, .080), (.055, 0, 1.03, .050), (.05, 0, 1.075, .022)], 1., k=.02), egg(G, (.15, 0, .925), (.025, .040, .035)), .01) + .005 * np.sin(G.z * 130)
    eye = egg(M, (.196, .058, .818), (.014, .019, .009))
    cord = np.maximum(np.abs(belly - .004) - .008, np.abs((G.y + .9 * (G.z - .50))) - .010)
    neckl = np.maximum(np.abs(np.hypot(G.y, (G.z - .72) * 1.1) - .135) - .012, np.abs(belly - .006) - .010)
    fig = np.minimum.reduce([belly, leg, ear, arm1, arm2])
    body = join(join(fig, head, .02), trunk, .012) - n
    parts = [(slab - n, STONE, .004), (np.minimum(rim, beads), STONE, .004), (seat, STONE, .004), (body, STONE, .006), (crown, STONE, .006), (tusk, STONE, .004), (np.minimum(cord, neckl), STONE, .002), (eye, (96, 84, 76), .002)]
    return parts


# Small reliefs for the blocks of the pillars, in the manner of the temples of this city: about one unit high, the stone behind them at x = 0. None copies a real one.
def relief(fig, carved=.0):
    """A figure sunk half into the stone: rounded in front, with a deep edge."""
    return lambda G: [(fig(G), STONE, .004)]


def person(G, hip, chest, head, legs, arms, cap=.10, skirt=None):
    (hy, hz), (cy, cz), (ky, kz) = hip, chest, head
    hips = egg(G, (.045, hy, hz), (.070, .092, .066))
    trunk = join(join(egg(G, (.050, cy, cz), (.070, .100, .088)), chain(G, [(.045, cy, cz - .04, .066), (.045, hy, hz + .03, .060)]), .04), hips, .035)
    neck = chain(G, [(.045, cy, cz + .07, .036), (.055, ky, kz - .05, .033)])
    face = join(egg(G, (.066, ky, kz), (.058, .052, .066)), egg(G, (.118, ky, kz - .010), (.016, .011, .022)), .012)
    crown = np.minimum(chain(G, [(.055, ky, kz + .045, .052), (.050, ky, kz + .045 + cap * .6, .034), (.045, ky, kz + .045 + cap, .014)]) + .004 * np.sin(G.z * 210), egg(G, (.050, ky, kz + .035), (.050, .068, .016)))
    M = moved(G, (0, ky, 0))
    rings = egg(mirror(M), (.050, .066, kz - .038), (.018, .014, .026))
    d = join(join(trunk, neck, .03), np.minimum(np.minimum(face, rings), crown), .008)
    for a in legs:
        d = join(d, chain(G, [(x, y, z, r) for (x, y, z), r in zip(a, (.056, .044, .029, .024))], 1., k=.018), .020)
    for a in arms:
        d = join(d, chain(G, [(x, y, z, r) for (x, y, z), r in zip(a, (.034, .028, .021, .024))], 1., k=.014), .016)
        for x, y, z in (a[0], a[2]):
            d = np.minimum(d, egg(G, (x, y, z - .012), (.040, .038, .010)))  # armlet and bracelet
    collar = np.maximum(np.abs(np.hypot(G.y - cy, (G.z - cz - .085) * 1.15) - .060) - .011, np.abs(trunk - .003) - .010)
    belt = np.maximum(np.abs(G.z - hz - .030 - .25 * (G.y - hy) ** 2) - .012, np.abs(trunk - .004) - .011)
    drop = np.maximum(np.maximum(np.abs(G.y - hy) - .020, np.abs(G.z - hz + .075) - .085), np.abs(G.x - .095) - .016) + .004 * np.sin(G.z * 150)
    d = np.minimum.reduce([d, collar, belt, drop])
    if skirt is not None:
        low, wide = skirt
        k = np.clip((hz - G.z) / (hz - low), 0, 1)
        cloth = np.maximum(np.hypot((G.x - .03) / .075, (G.y - hy) / (.088 + wide * k)) - 1, 0 * k) * .06 - .004
        cloth = np.maximum(np.maximum(cloth + .007 * np.sin((G.y - hy) * 95 / (1 + k)), G.z - hz), low - G.z)
        d = join(d, cloth, .012)
    return d


def dancer(G):
    d = person(G, (-.035, .49), (.010, .675), (.050, .835),
               [[(.045, .020, .46), (.085, .190, .345), (.060, .060, .120), (.080, .140, .045)], [(.045, -.085, .46), (.085, -.215, .330), (.050, -.110, .095), (.075, -.200, .040)]],
               [[(.045, .100, .735), (.055, .235, .715), (.065, .215, .860), (.070, .275, .915)], [(.045, -.085, .725), (.060, -.215, .650), (.085, -.290, .760), (.085, -.235, .800)]])
    for s in (-1, 1):  # ends of the sash, blown out by the turn
        d = np.minimum(d, chain(G, [(.03, -.035 + s * .08, .50, .016), (.03, -.035 + s * .25, .47, .020), (.03, -.035 + s * .33, .36, .017), (.03, -.035 + s * .30, .25, .024)], .8, k=.01) + .003 * np.sin(G.z * 160))
    return d


def drummer(G):
    d = person(G, (.020, .47), (-.005, .665), (-.045, .825),
               [[(.045, .070, .44), (.070, .135, .260), (.050, .100, .080), (.075, .180, .040)], [(.045, -.035, .44), (.070, -.085, .255), (.050, -.060, .080), (.075, -.140, .040)]],
               [[(.045, .095, .725), (.065, .225, .630), (.110, .215, .530), (.120, .190, .515)], [(.045, -.105, .725), (.065, -.245, .640), (.110, -.215, .545), (.120, -.190, .530)]])
    drum = turned_side(G, (.115, 0, .52), [(-.185, .050), (-.15, .062), (0, .086), (.15, .062), (.185, .050)])
    straps = np.maximum(np.abs(drum - .003) - .005, np.abs(np.abs(np.mod(G.y / .062, 1) - .5) - .25) * .062 - .008)
    return np.minimum.reduce([d, drum, straps])


def turned_side(G, c, prof):
    y, r = np.array(prof, float).T
    return np.maximum(np.hypot(G.x - c[0], G.z - c[2]) - np.interp(G.y - c[1], y, r), np.abs(G.y - c[1]) - y[-1]) * .9


def worshipper(G):
    d = person(G, (0, .47), (0, .665), (0, .825), [], [[(.045, s * .100, .730), (.065, s * .165, .610), (.120, s * .060, .660), (.140, s * .014, .720)] for s in (-1, 1)], .15, (.075, .050))
    return np.minimum(d, chain(mirror(G), [(.04, .050, .070, .026), (.085, .085, .042, .022)]))


def elephant(G):
    wrinkle = .0025 * np.sin(G.z * 130 + 9 * G.y)
    trunk = join(egg(G, (.045, -.060, .560), (.105, .270, .215)), egg(G, (.045, -.250, .530), (.095, .130, .190)), .06)
    legs = np.minimum.reduce([chain(G, [(x, y, .44, .085), (x + .01, y + b, .22, .066), (x + .01, y, .055, .070)], 1., k=.03) for x, y, b in ((.070, .085, .02), (.030, .190, .05), (.070, -.255, -.02), (.030, -.140, .02))])
    head = join(egg(G, (.070, .260, .690), (.100, .125, .140)), egg(G, (.075, .245, .800), (.075, .085, .050)), .04)
    nose = chain(G, [(.085, .350, .690, .070), (.090, .420, .540, .056), (.090, .425, .380, .044), (.090, .400, .250, .036), (.090, .440, .180, .031), (.090, .485, .215, .024)], 1., k=.03) + .005 * np.sin(G.z * 170)
    ear = egg(G, (.140, .155, .660), (.028, .085, .125)) + .004 * np.sin(G.y * 90 + G.z * 30)
    tusk = chain(G, [(.150, .325, .600, .020), (.165, .410, .575, .010)])
    tail = chain(G, [(.04, -.37, .60, .018), (.04, -.415, .42, .012), (.04, -.400, .30, .022)])
    rug = np.maximum(np.maximum(np.abs(G.y + .065) - .130, .50 - G.z), np.abs(trunk - .008) - .010) + .003 * np.sin(G.y * 120) * np.sin(G.z * 120)
    hem = np.maximum(np.maximum(np.abs(G.y + .065) - .140, np.abs(G.z - .500) - .014), np.abs(trunk - .012) - .014)
    eye = np.abs(egg(G, (.158, .300, .720), (.016, .020, .014)) - .002) - .002
    band = np.maximum(np.abs(G.z - .780 + .5 * (G.y - .25)) - .012, np.abs(head - .004) - .010)
    bell = egg(G, (.150, .130, .420), (.024, .024, .030))
    return np.minimum.reduce([join(join(join(trunk, legs, .035), head, .05), nose, .03) - wrinkle, ear, tusk, tail, rug, hem, eye, band, bell])


def yali(G):
    """The lion of the temples, risen on its hind legs."""
    mane = .010 * ridges(np.hypot(G.y - .16, G.z - .80) * 1. + .03 * np.sin(np.arctan2(G.z - .80, G.y - .16) * 9), .045)
    trunk = chain(G, [(.045, -.150, .370, .125), (.055, -.035, .560, .092), (.060, .060, .700, .118)], 1., k=.06)
    ruff = egg(G, (.060, .105, .800), (.085, .150, .165)) - mane
    head = join(egg(G, (.095, .175, .845), (.085, .100, .085)), egg(G, (.100, .270, .810), (.060, .070, .050)), .03)
    jaw = np.minimum(egg(G, (.100, .255, .745), (.042, .070, .020)), chain(G, [(.135, .300, .790, .012), (.135, .302, .755, .006)]))
    brow = egg(G, (.155, .215, .890), (.022, .042, .018))
    eye = egg(G, (.165, .215, .858), (.018, .020, .016))
    ear = chain(G, [(.10, .120, .915, .026), (.10, .075, .965, .010)])
    horn = chain(G, [(.09, .270, .865, .024), (.09, .325, .905, .018), (.09, .315, .955, .010)])
    a = chain(G, [(.085, .080, .690, .062), (.110, .235, .660, .045), (.105, .300, .540, .032), (.110, .345, .530, .036)], 1., k=.02)
    b = chain(G, [(.040, .100, .660, .055), (.050, .250, .560, .040), (.050, .260, .450, .030), (.055, .305, .430, .032)], 1., k=.02)
    c = chain(G, [(.090, -.140, .360, .100), (.110, .040, .285, .064), (.085, -.060, .130, .036), (.095, .040, .050, .038)], 1., k=.03)
    e = chain(G, [(.030, -.180, .330, .090), (.045, -.060, .230, .055), (.035, -.190, .115, .034), (.045, -.110, .048, .036)], 1., k=.03)
    tail = chain(G, [(.04, -.255, .360, .028), (.04, -.385, .400, .022), (.04, -.400, .560, .020), (.04, -.310, .660, .020), (.04, -.330, .770, .040), (.04, -.300, .850, .014)], 1., k=.02)
    collar = np.maximum(np.abs(np.hypot(G.y - .10, G.z - .80) - .185) - .012, np.abs(G.x - .09) - .035) + 1e3 * (G.z > .76)
    return np.minimum.reduce([join(join(trunk, np.minimum(np.minimum(a, b), np.minimum(c, e)), .025), ruff, .02), head, jaw, brow, eye, ear, horn, tail, collar])


def goose(G):
    """The hamsa, a wild goose with a tail like leaves."""
    trunk = egg(moved(G, (.050, .020, .420), roll=12), (0, 0, 0), (.095, .205, .150))
    neck = chain(G, [(.055, .150, .470, .080), (.060, .235, .620, .050), (.060, .150, .730, .042), (.065, .185, .840, .044)], 1., k=.03)
    head = join(egg(G, (.070, .215, .865), (.055, .062, .050)), chain(G, [(.070, .260, .860, .028), (.070, .345, .825, .014)]), .02)
    crest = chain(G, [(.060, .180, .905, .020), (.060, .115, .945, .014), (.060, .090, .915, .010)])
    wing = egg(moved(G, (.115, -.030, .450), roll=18), (0, 0, 0), (.045, .170, .095)) - .010 * ridges(G.z + .35 * G.y + .25 * (G.y + .03) ** 2, .038)
    plume = [chain(G, [(.045, -.140, .430, .050), (.045, -.300, z, .042), (.045, -.390, z + .10, .032), (.045, -.340, z + .17, .030), (.045, -.300, z + .12, .014)], 1., k=.03) + .004 * np.sin(G.y * 110 + G.z * 60) for z in (.300, .470, .640)]
    legs = np.minimum.reduce([chain(G, [(.055, y, .310, .034), (.060, y + .02, .170, .017), (.060, y, .060, .016), (.075, y + .075, .045, .014)], 1., k=.01) for y in (-.030, .080)])
    eye = egg(G, (.122, .225, .875), (.010, .013, .011))
    pearls = np.maximum(np.abs(G.z - .560 - .5 * (G.y - .22)) - .012, np.abs(neck - .004) - .010)
    return np.minimum.reduce([join(trunk, neck, .05), head, crest, wing, legs, eye, pearls, *plume])


def lotus(G):
    """An open lotus seen from above: three rings of pointed petals round the seed head."""
    y, z = G.y, G.z - .50
    r, a = np.hypot(y, z), np.arctan2(z, y)
    d = np.maximum(r - .47, np.abs(G.x) - .012)
    for n, far, wide, high, off in ((16, .455, .098, .030, 0), (12, .345, .092, .062, .5), (8, .225, .084, .092, 0)):
        u = (np.mod(a / (2 * np.pi) * n + off, 1) - .5) * 2 * np.pi / n * r  # across one petal
        t = np.clip(r / far, 0, 1)
        w = wide * np.clip(np.sin(np.pi * t ** 1.25), 0, 1) ** .8 + 1e-3
        top = high * (.45 + .55 * t) * np.sqrt(np.clip(1 - (u / w) ** 2, 0, 1)) + .012 * np.exp(-(u / .010) ** 2)
        d = np.minimum(d, np.maximum(np.maximum((G.x - top) * .7, (np.abs(u) - w) * .8), r - far))
    seed = egg(G, (.060, 0, .50), (.055, .082, .082)) - .004 * np.sin(G.y * 130) * np.sin(G.z * 130)
    return np.minimum(d, seed)


RELIEFS = dict(lotus=lotus, dancer=dancer, drummer=drummer, worshipper=worshipper, elephant=elephant, yali=yali, goose=goose)

SHAPES = E.SHAPES = {
    'zebu': (zebu(), (-1.05, -.45, -.01), (1.50, .45, 1.88), .0095, (10000, 800)),
    'zebu-pack': (zebu(True, (188, 166, 140), (128, 108, 92)), (-1.05, -.56, -.01), (1.50, .56, 1.88), .0100, (11000, 900)),
    'buffalo': (buffalo, (-1.10, -.50, -.01), (1.58, .50, 1.50), .0100, (9000, 800)),
    'egret': (egret, (-.20, -.09, -.01), (.27, .09, .53), .0030, (2600, 260)),
    'dog': (K.dog, (-.55, -.17, -.01), (.65, .17, .80), .0050, (5000, 450)),
    'ganesha': (ganesha, (-.12, -.46, -.01), (.30, .46, 1.18), .0062, (26000, 2400)),
    **{'relief-' + k: (relief(f), (-.02, -.56, -.01), (.23, .56, 1.06), .0058, (5200, 420)) for k, f in RELIEFS.items()},
    **court_beasts.TALL,
}

if __name__ == '__main__':
    made = E.main(sys.argv[1:])
    for name, mine in (('crew-beasts', ('tusker', 'charger')), ('crew-bands', ('band-',)), ('sculptures', ())):  # the beasts and the carved bands of the court come apart (`crews` in place.json)
        take = {k: made.pop(k) for k in list(made) if k.startswith(mine)} if mine else made
        to = os.path.join(os.path.dirname(OUT), name + '.glb')
        write(to, take, 'Chronoglobe, CC BY-SA 4.0')
        print(name, os.path.getsize(to) / 1e6, 'MB')
