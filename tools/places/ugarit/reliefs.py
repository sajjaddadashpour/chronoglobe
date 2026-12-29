#!/usr/bin/env python3
"""Draw the stelae and woven pieces of the Ugarit model, and the written tablets, with flat.py.

    python3 -m pip install numpy pillow scipy fonttools brotli
    UGARITIC_FONT=noto-sans-ugaritic-ugaritic-400-normal.woff2 python3 tools/places/ugarit/reliefs.py      # writes reliefs.json, relief-colour.webp, relief-form.webp

Drawn from the written descriptions of the stelae: who stands there, what is worn, what is held, and the size of the
stone. They are drawings in the manner of the carvings, not copies, and are left the colour of the stone.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flat as T  # noqa: E402

T.W, T.H, T.FINE = 4096, 2048, 1.6
STONE, RED_STONE, CLAY = (222, 211, 188), (168, 104, 84), (206, 170, 128)
# The alphabet in the order of the tablet RS 12.063 (Damascus 5018), as Unicode has it too. The shapes of the signs come from Noto Sans
# Ugaritic (OFL 1.1, npm @fontsource/noto-sans-ugaritic); give its woff2 file as UGARITIC_FONT. We press them into the clay.
ABC = dict(zip('a b g ḫ d h w z ḥ ṭ y k š l m ḏ n ẓ s ʿ p ṣ q r ṯ ġ t i u ś'.split(), range(0x10380, 0x1039E)), **{'.': 0x1039F})
TREE_AND_STONE = 'dm.rgm|iṯ.ly.w.argmk|hwt.w.aṯnyk|rgm.ʿṣ.w.lḫšt|abn.tant.šmm|ʿm.arṣ.thmt|ʿmn.kbkbm|abn.brq.dl|tdʿ.šmm'  # KTU 1.3 III 20-26, after the Ugarit-Portal, Göttingen (C. Steinberger, CC BY-SA 4.0)


def stone(c):
    for k in ('SKIN', 'HAIR', 'BLUE', 'RED', 'GOLD', 'WHITE', 'GREEN', 'PURPLE', 'OCHRE', 'BROWN', 'SKY'):
        setattr(T, k, c)


def god(P, c, crown='horned', arm='mace', left='spear'):
    """A god striding to the right in a short kilt, one arm lifted behind to strike. 1 unit = full height."""
    P.limb([(-.02, .47), (-.075, .27), (-.13, .035)], (.10, .066, .036), c, .016).part([(-.16, 0, 1), (-.05, 0, 1), (-.06, .02), (-.11, .045), (-.155, .05, 1)], c, .013, .012)
    P.limb([(.04, .47), (.095, .27), (.10, .035)], (.105, .070, .038), c, .02).part([(.07, 0, 1), (.20, 0, 1), (.185, .02), (.13, .045), (.075, .05, 1)], c, .015, .012)
    P.part([(-.085, .54, 1), (.075, .54, 1), (.135, .34, 1), (.03, .325), (-.11, .35, 1)], c, .012, .02)  # the kilt, with its fringe and stripes
    for i in range(8):
        P.groove([(-.07 + i * .02, .53), (-.095 + i * .031, .345)], .003, .004)
    P.part([(-.085, .525, 1), (.08, .525, 1), (.08, .56, 1), (-.085, .56, 1)], c, .030, .008)
    P.part([(-.075, .55), (-.10, .70), (-.115, .785), (.0, .825), (.115, .785), (.09, .68), (.075, .55)], c, .02, .05)
    P.limb([(.12, .50), (-.03, .555), (-.16, .60)], (.012, .028, .024), c, .016)  # dagger at the belt
    if arm == 'mace':
        P.limb([(-.09, .775), (-.20, .80), (-.215, .955)], (.060, .046, .034), c, .016).oval(-.215, .97, .022, .022, c, .016)
        P.limb([(-.25, .935), (-.13, 1.055)], .016, c, .013).oval(-.115, 1.07, .036, .030, c, .018, 45)
    else:
        P.limb([(-.09, .775), (-.14, .64), (-.10, .53)], (.056, .042, .032), c, .016)
    if left:
        P.limb([(.10, .765), (.17, .66), (.265, .70)], (.056, .044, .032), c, .018).oval(.275, .705, .022, .022, c, .014)
        P.limb([(.275, .02), (.275, .80)], .013, c, .012).part([(.262, .06, 1), (.288, .06, 1), (.275, .0, 1)], c, .013, .01)
        if left == 'spear':  # the point is down; the shaft ends above in a plant, or lightning
            for a, b, h in ((0, .0, 1.04), (-.035, -.05, .99), (.035, .05, 1.0), (-.03, -.075, .92), (.03, .07, .93)):
                P.limb([(.275, .78), (.275 + a, .86), (.275 + b, h)], (.012, .020, .005), c, .011)
    T.head(P, None, c)
    P.curls([(-.06, .95), (-.03, .84), (-.075, .74), (-.12, .75), (-.10, .86)], c, .013, .012)  # long locks
    if crown == 'horned':
        P.part([(-.055, .945, 1), (.055, .952, 1), (.045, 1.0), (.018, 1.06), (.0, 1.13, 1), (-.02, 1.06), (-.05, 1.0)], c, .02, .025)
        for s in (-1, 1):
            P.limb([(s * .015 + .01, .965), (s * .045 + .012, .985), (s * .055 + .012, 1.04)], (.014, .012, .004), c, .012)
    elif crown == 'plumes':
        P.part([(-.055, .945, 1), (.055, .952, 1), (.055, .985, 1), (-.055, .98, 1)], c, .02, .015)
        for i in range(7):
            a = (i - 3) * .15
            P.limb([(np.sin(a) * .05, .975), (np.sin(a) * .11, 1.05), (np.sin(a) * .16, 1.13 - abs(a) * .06)], (.012, .022, .010), c, .011)
    else:
        P.part([(-.052, .945, 1), (.054, .952, 1), (.045, 1.03), (.02, 1.13, 1), (-.02, 1.13, 1), (-.045, 1.03)], c, .02, .025)
        P.oval(.0, 1.145, .022, .022, c, .014)


def gown(P, c, hands='offer'):
    """A standing person in a long robe, seen from the side."""
    T.feet(P, c)
    P.part([(-.08, .035, 1), (.0, .025), (.085, .035, 1), (.075, .35), (.07, .56), (.095, .70), (.06, .80), (-.05, .80), (-.10, .72), (-.075, .55), (-.075, .3)], c, .022, .045)
    for y in (.06, .30, .44, .57):
        P.groove([(-.08, y + .05), (.0, y), (.08, y - .02)], .006, .005)
    P.limb([(.02, .75), (.07, .62), (.17, .70)], (.05, .042, .028), c, .016).oval(.18, .71, .018, .022, c, .012)
    if hands == 'staff':
        P.limb([(.185, .02), (.185, .93)], .010, c, .010).limb([(.185, .92), (.215, .95), (.235, .925)], (.012, .016, .006), c, .010)
    T.head(P, None, c, beard=hands != 'goddess')


def arch(P, w, h, c, r=.03):
    """A raised rim that follows the rounded top."""
    t = np.linspace(np.pi, 0, 24)
    e = [(w / 2 + (w / 2 - r) * np.cos(a), h - w / 2 + (w / 2 - r) * np.sin(a)) for a in t]
    P.at(0, 0).groove([(r, .04)] + e + [(w - r, .04)], .014, -.008, smooth=False)


def signs(P, x0, x1, y0, y1, n, c, seed, fine=1):
    """Rows of wedge marks. They are not a text."""
    rng = np.random.default_rng(seed)
    d = (y1 - y0) / n
    for j in range(n):
        y = y1 - (j + .5) * d
        x = x0
        while x < x1 - d * .5:
            for _ in range(rng.integers(2, 5)):
                a, b = x + rng.random() * d * .5, y + (rng.random() - .5) * d * .45
                v = rng.random() < .5
                P.part([(a, b + d * .13, 1), (a + (d * .09 if v else d * .34), b + (d * .13 if v else d * .03), 1), (a + (d * .045 if v else 0), b - (d * .24 if v else d * .08), 1)], c, -.006 * fine, .004 * fine, smooth=False)
            x += d * .85
        if j:
            P.groove([(x0, y + d / 2), (x1, y + d / 2)], .003 * fine, .002 * fine, smooth=False)


def written(P, lines, x0, y1, h, step, c, seed=1):
    """Lines of the Ugaritic alphabet, left to right, each sign pressed into the clay as its few wedges."""
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from fontTools.ttLib import TTFont
    font = TTFont(os.environ['UGARITIC_FONT'])
    glyphs, names, rng = font.getGlyphSet(), font.getBestCmap(), np.random.default_rng(seed)
    tall = font['hhea'].ascent * .72
    wide = max(sum(glyphs[names[ABC[q]]].width for q in line) for line in lines) * 1.02 / tall
    h = min(h, (P.w - 1.7 * x0) / wide)  # the longest line fills the tablet
    for j, line in enumerate(lines):
        x, y = x0, y1 - j * step - h
        for ch in line:
            name = names[ABC[ch]]
            pen = DecomposingRecordingPen(glyphs)
            glyphs[name].draw(pen)
            k, dx, dy, part = h / tall, rng.normal(0, .03) * h, rng.normal(0, .04) * h, []
            for op, a in pen.value + [('closePath', ())]:
                if op in ('moveTo', 'lineTo', 'qCurveTo', 'curveTo'):
                    part.append((x + dx + a[-1][0] * k, y + dy + a[-1][1] * k, 1))
                elif len(part) > 2:
                    P.part(part, c, -.0011 * h / .006, .0009 * h / .006, smooth=False)
                    part = []
                else:
                    part = []
            x += glyphs[name].width * k * 1.02
        if j and step > h * 1.3:
            P.groove([(x0, y + h * 1.18), (x, y + h * 1.18)], .0003, .0002, smooth=False)


def wool(P, seed):
    """Turn painted bands into cloth: threads of uneven dye, a ribbed weave, and colours that the sun has taken some of."""
    rng, (h, w, _) = np.random.default_rng(seed), P.c.shape
    y, x = np.mgrid[0:h, 0:w]
    n = 150  # threads each way in 1.2 m; whole numbers, so that the pattern still meets itself
    u, v = x / w * n, y / h * n
    weft, warp = rng.normal(0, 1, n)[v.astype(int) % n], rng.normal(0, 1, n)[u.astype(int) % n]
    slub = np.repeat(rng.normal(0, 1, (n, 24)), 1, 0)[v.astype(int) % n, (x * 24 // w) % 24]
    over = np.sin(np.pi * (v % 1)) * (.62 + .38 * np.where((u.astype(int) + v.astype(int)) % 2, np.sin(np.pi * (u % 1)), .55))
    grey = P.c @ np.array([.3, .5, .2], np.float32)
    P.c[:] = .74 * P.c + .26 * (.55 * grey[..., None] + .45 * np.array((196, 176, 140), np.float32))
    P.c *= (np.exp(.085 * weft + .035 * warp + .07 * slub) * (.62 + .46 * over))[..., None].astype(np.float32)
    np.clip(P.c, 0, 250, out=P.c)
    P.z += (.0016 * over).astype(np.float32)


def make():
    S = {}
    c = CLAY
    dark = type(c)(v * .52 for v in c) if isinstance(c, (tuple, list)) else c * .52  # shade and dust lie in the wedges
    stone(c)
    P = T.Panel(.056, .040, 11000, ground=c)
    abc = list(ABC)[:30]
    written(P, [abc[:8], abc[8:16], abc[16:24], abc[24:]], .0035, .037, .0062, .0088, dark)
    S['tablet-abc'] = P
    P = T.Panel(.13, .17, 4300, ground=c)
    written(P, [list(q) for q in TREE_AND_STONE.split('|')], .009, .160, .0118, .0166, dark, 2)
    S['tablet-baal'] = P
    P = T.Panel(.09, .12, 3800, ground=c)
    signs(P, .006, .085, .008, .112, 11, dark, 21, fine=.12)
    S['tablet-letter'] = P
    c = STONE
    stone(c)
    P = T.Panel(.575, 1.44, 560, ground=c)  # Baal with the lightning: size after the Louvre
    arch(P, .575, 1.44, c)
    god(P.at(.245, .275, .90), c)
    P.at(0, 0)
    for y, h in ((.235, .012), (.165, .020), (.085, .020)):  # the mountains, or the sea, under his feet
        x = np.linspace(.03, .545, 40)
        P.groove(np.stack([x, y + h * np.sin(x * 34 + y * 40) * (y < .23)], 1), .008, -.006, smooth=False)
    gown(P.at(.400, .315, .27), c, 'pray')  # the king, small, under the god's arm
    P.at(0, 0).part([(.36, .255, 1), (.475, .255, 1), (.475, .312, 1), (.36, .312, 1)], c, .012, .01)
    S['stela-baal'] = P
    P = T.Panel(.50, 1.18, 460, ground=c)
    arch(P, .50, 1.18, c)
    god(P.at(.235, .13, .84), c, 'tall', 'mace', 'plain')
    P.at(0, 0).groove([(.03, .115), (.47, .115)], .010, -.006, smooth=False)
    S['stela-cartouche'] = P
    P = T.Panel(.48, 1.10, 460, ground=c)
    arch(P, .48, 1.10, c)
    gown(P.at(.215, .12, .80), c, 'goddess')
    P.part([(-.05, .945, 1), (.052, .952, 1), (.04, 1.05), (.018, 1.13, 1), (-.02, 1.13, 1), (-.045, 1.04)], c, .02, .025)
    for i in range(6):  # wings folded round the hips
        P.groove([(-.085 + .01 * i, .56 - .02 * i), (.0 + .01 * i, .36 - .03 * i), (.08, .22 - .03 * i)], .006, .006)
    P.limb([(.185, .02), (.185, 1.04)], .013, c, .012).part([(.165, 1.02), (.185, 1.12, 1), (.205, 1.02)], c, .012, .01)
    P.at(0, 0).groove([(.03, .105), (.45, .105)], .010, -.006, smooth=False)
    S['stela-anat'] = P
    P = T.Panel(.48, 1.10, 460, ground=c)
    arch(P, .48, 1.10, c)
    god(P.at(.215, .12, .78), c, 'plumes', 'down', 'plain')
    P.at(0, 0).groove([(.03, .105), (.45, .105)], .010, -.006, smooth=False)
    S['stela-plumes'] = P
    for i, (w, h, n) in enumerate(((.33, .86, 4), (.32, .62, 5))):
        P = T.Panel(w, h, 420, ground=c)
        signs(P, .04, w - .03, h * .42, h * .78, n, c, 5 + i)
        S[f'stela-dagan{i + 1}'] = P
    c = RED_STONE
    stone(c)
    P = T.Panel(.25, .40, 900, ground=c)  # the Egyptian stela of Mamy, before Baal of Sapan
    arch(P, .25, .40, c, .012)
    god(P.at(.075, .125, .155), c, 'tall', 'down', 'plain')
    gown(P.at(.185, .125, .145).at(.185, .125, .145, True), c, 'pray')
    signs(P.at(0, 0), .03, .22, .31, .365, 2, c, 9)
    signs(P, .025, .225, .02, .11, 4, c, 10)
    P.groove([(.02, .118), (.23, .118)], .004, -.004, smooth=False)
    S['stela-mamy'] = P
    P = T.Panel(1.2, 1.2, 330, ground=(176, 62, 50))  # a woven band pattern for hangings and mats
    for y, h, col in ((.10, .05, (226, 208, 164)), (.20, .02, (60, 78, 112)), (.55, .22, (60, 78, 112)), (.92, .02, (226, 208, 164)), (1.05, .05, (60, 78, 112))):
        P.part([(0, y, 1), (1.2, y, 1), (1.2, y + h, 1), (0, y + h, 1)], col, .001, .004, smooth=False)
    for i in range(12):
        x = .05 + i * .1
        P.part([(x - .045, .66, 1), (x, .73, 1), (x + .045, .66, 1), (x, .59, 1)], (226, 208, 164) if i % 2 else (196, 130, 62), .001, .004, smooth=False)
        P.part([(x - .04, .32, 1), (x, .44, 1), (x + .04, .32, 1)], (226, 208, 164), .001, .004, smooth=False)
    wool(P, 3)
    S['textile'] = P
    P = T.Panel(1.2, 1.2, 330, ground=(222, 206, 172))  # a second cloth: undyed wool with purple and blue bands, rows of rosettes
    for y, h, col in ((.03, .07, (112, 44, 78)), (.13, .015, (60, 78, 112)), (.40, .02, (112, 44, 78)), (.45, .30, (58, 74, 108)), (.78, .02, (112, 44, 78)), (1.05, .015, (60, 78, 112)), (1.10, .07, (112, 44, 78))):
        P.part([(0, y, 1), (1.2, y, 1), (1.2, y + h, 1), (0, y + h, 1)], col, .001, .004, smooth=False)
    for i in range(6):
        x = .1 + i * .2
        for k in range(8):
            a = k * math.pi / 4
            P.part([(x + .075 * math.cos(a + d), .60 + .075 * math.sin(a + d), 1) for d in (-.28, 0, .28)] + [(x, .60, 1)], (226, 208, 164) if k % 2 else (206, 140, 66), .001, .004, smooth=False)
        for y in (.27, .92):
            P.part([(x - .06, y, 1), (x, y + .07, 1), (x + .06, y, 1), (x, y - .07, 1)], (112, 44, 78) if i % 2 else (60, 78, 112), .001, .004, smooth=False)
    wool(P, 4)
    S['textile2'] = P
    return S


T.make, T.REPEAT = make, {'textile', 'textile2'}
if __name__ == '__main__':
    T.main()
