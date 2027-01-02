"""The writing inside the Dome of the Rock, as flat letters for dome.mjs. Writes writing.json.

    python tools/places/one-hill/writing.py <ReemKufi.ttf>      # fonttools, uharfbuzz, mapbox_earcut, numpy

The words: both faces of the inner octagon, side by side, as they are published (Kessler 1970; van Berchem; Combe, Sauvaget and Wiet, Repertoire 1, no. 9). Long vowels are left
out where the mosaic leaves them out (الكتب, ملئكته, السموت). One change, and the place file says so: where al-Mamun put his own name about 831, we write the builder's, Abd al-Malik.
The letters: early Kufic has no dots worth the name, so dotted letters are written with their bare form. Shapes come from the free font Reem Kufi (SIL Open Font License 1.1),
which follows Kufic writing but is not a copy of this mosaic. A reader of old Arabic should check all of it before it goes live.
"""
import json
import os
import sys

import mapbox_earcut as earcut
import numpy as np
import uharfbuzz as hb
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = os.path.dirname(os.path.abspath(__file__))
B = 'بسم الله الرحمن الرحيم لا اله الا الله وحده لا شريك له'
# S, SE, E, NE, N, NW, W, SW: the order of the sides in dome.mjs
INNER = [
    B + ' له الملك وله الحمد يحيي ويميت وهو على كل شي قدير محمد عبد الله ورسوله',
    'ان الله وملئكته يصلون على النبي يايها الذين امنوا صلوا عليه وسلموا تسليما صلى الله عليه والسلم عليه ورحمت الله ياهل الكتب لا تغلوا في دينكم',
    'ولا تقولوا على الله الا الحق انما المسيح عيسى ابن مريم رسول الله وكلمته القيها الى مريم وروح منه فامنوا بالله ورسله ولا تقولوا ثلثة انتهوا',
    'خيرا لكم انما الله اله وحد سبحنه ان يكون له ولد له ما في السموت وما في الارض وكفى بالله وكيلا لن يستنكف المسيح ان يكون',
    'عبدا لله ولا الملئكة المقربون ومن يستنكف عن عبدته ويستكبر فسيحشرهم اليه جميعا اللهم صلي على رسولك وعبدك عيسى',
    'ابن مريم والسلم عليه يوم ولد ويوم يموت ويوم يبعث حيا ذلك عيسى ابن مريم قول الحق الذي فيه تمترون ما كان لله ان يتخذ من ولد سبحنه',
    'اذا قضى امرا فانما يقول له كن فيكون ان الله ربي وربكم فاعبدوه هذا صرط مستقيم شهد الله انه لا اله الا هو والملئكة واولوا العلم',
    'قيما بالقسط لا اله الا هو العزيز الحكيم ان الدين عند الله الاسلم وما اختلف الذين اوتوا الكتب الا من بعد ما جاهم العلم بغيا بينهم ومن يكفر بايت الله فان الله سريع الحساب']
OUTER = [
    B + ' قل هو الله احد الله الصمد لم يلد ولم يولد ولم يكن له كفوا احد محمد رسول الله صلى الله عليه',
    'الملك امير المومنين في سنة اثنتين وسبعين تقبل الله منه ورضي عنه امين رب العلمين لله الحمد',
    B + ' محمد رسول الله صلى الله عليه بنى هذه القبة عبد الله عبد',
    'له الملك وله الحمد يحيي ويميت وهو على كل شي قدير محمد رسول الله صلى الله عليه وتقبل شفعته يوم القيمة في امته',
    'الله صلى الله عليه وملئكته ورسله والسلم عليه ورحمت الله ' + B,
    'الحمد لله الذي لم يتخذ ولدا ولم يكن له شريك في الملك ولم يكن له ولي من الذل وكبره تكبيرا محمد رسول',
    'يايها الذين امنوا صلوا عليه وسلموا تسليما بسم الله الرحمن الرحيم لا اله الا الله وحده',
    B + ' محمد رسول الله ان الله وملئكته يصلون على النبي']
# the great mosque, 426 of the Muslim calendar (1035): the first words over the arch before the dome, as they are published (van Berchem; Hamilton 1949). Used by traveller.mjs
MOSQUE = ['بسم الله الرحمن الرحيم سبحن الذي اسرى بعبده ليلا من المسجد الحرام الى المسجد الاقصى الذي باركنا حوله']
BARE = dict(zip('بتثنيجخذزشضظغةأإآؤئفقى', 'ٮٮٮٮٮححدرسصطعهاااوٮڡٯى'))


def bare(text):
    out = []
    for w in text.split():
        q = [BARE.get(c, c) for c in w]
        last = w[-1]
        if last == 'ن':
            q[-1] = 'ں'
        if last in 'يى':
            q[-1] = 'ى'
        q = ['ٮ' if c == 'ى' and i < len(q) - 1 else c for i, c in enumerate(q)]
        out.append(''.join(q))
    return ' '.join(out)


class Flat(BasePen):
    def __init__(self, gs):
        super().__init__(gs)
        self.rings = []

    def _moveTo(self, p):
        self.rings.append([p])

    def _lineTo(self, p):
        self.rings[-1].append(p)

    def _curveToOne(self, a, b, c):
        p = self.rings[-1][-1]
        for t in (.25, .5, .75, 1):
            self.rings[-1].append(tuple((1 - t) ** 3 * p[k] + 3 * (1 - t) ** 2 * t * a[k] + 3 * (1 - t) * t * t * b[k] + t ** 3 * c[k] for k in (0, 1)))

    def _qCurveToOne(self, a, c):
        p = self.rings[-1][-1]
        for t in (1 / 3, 2 / 3, 1):
            self.rings[-1].append(tuple((1 - t) ** 2 * p[k] + 2 * (1 - t) * t * a[k] + t * t * c[k] for k in (0, 1)))


def area(r):
    a = np.array(r)
    b = np.roll(a, -1, 0)
    return float((a[:, 0] * b[:, 1] - b[:, 0] * a[:, 1]).sum() / 2)


def inside(p, ring):
    c, n = False, len(ring)
    for i in range(n):
        (x0, y0), (x1, y1) = ring[i], ring[(i + 1) % n]
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < (x1 - x0) * (p[1] - y0) / (y1 - y0) + x0:
            c = not c
    return c


def main():
    font = instantiateVariableFont(TTFont(sys.argv[1]), {'wght': 600})
    at = os.path.join(os.environ.get('TMPDIR', '/tmp'), 'kufi.ttf')
    font.save(at)
    face = hb.Face(hb.Blob.from_file_path(at))
    hf, gs, order, upm = hb.Font(face), font.getGlyphSet(), font.getGlyphOrder(), font['head'].unitsPerEm
    forms, sides, lost = {}, {'inner': [], 'outer': [], 'mosque': []}, set()
    for name, lines in (('inner', INNER), ('outer', OUTER), ('mosque', MOSQUE)):
        for text in lines:
            buf = hb.Buffer()
            buf.add_str(bare(text))
            buf.direction, buf.script, buf.language = 'rtl', 'arab', 'ar'
            hb.shape(hf, buf, {'liga': True, 'calt': True})
            x, out = 0, []
            for g, p in zip(buf.glyph_infos, buf.glyph_positions):
                n = order[g.codepoint]
                if g.codepoint == 0:
                    lost.add(text[g.cluster:g.cluster + 1])
                if n not in forms:
                    pen = Flat(gs)
                    gs[n].draw(pen)
                    R = [r[:-1] if len(r) > 1 and np.allclose(r[0], r[-1]) else r for r in pen.rings]
                    R = [r for r in R if len(r) > 2 and abs(area(r)) > 30]
                    big = [r for r in R if not any(inside(r[0], o) for o in R if o is not r)]
                    v, f = [], []
                    for o in big:
                        rings = [o] + [h for h in R if h is not o and inside(h[0], o)]
                        pts = np.array([p for r in rings for p in r], np.float64)
                        ends = np.cumsum([len(r) for r in rings]).astype(np.uint32)
                        tri = earcut.triangulate_float64(pts, ends)
                        f += [int(i) + len(v) for i in tri]
                        v += [[round(a / upm, 4), round(b / upm, 4)] for a, b in pts]
                    forms[n] = {'v': v, 'f': f}
                if forms[n]['f']:
                    out.append([n, round((x + p.x_offset) / upm, 4), round(p.y_offset / upm, 4)])
                x += p.x_advance
            sides[name].append({'wide': round(x / upm, 3), 'at': out})
    used = {g[0] for s in sides.values() for q in s for g in q['at']}
    tops = [y for n in used for _, y in forms[n]['v']]
    with open(os.path.join(HERE, 'writing.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'_doc': 'Written by tools/places/one-hill/writing.py. Letter shapes from Reem Kufi, SIL Open Font License 1.1, (c) The Reem Kufi Project Authors. Do not edit.', 'forms': {n: forms[n] for n in sorted(used)}, **sides}, fh, ensure_ascii=False, separators=(',', ':'))
        fh.write('\n')
    print('missing', lost, 'forms', len(used), 'heights', min(tops), max(tops), {k: [q['wide'] for q in v] for k, v in sides.items()}, sum(len(q['at']) for v in sides.values() for q in v))


main()
