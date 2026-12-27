"""The Old Khmer captions on the wall, as outlines of letters:  python tools/places/angkor-wat/captions.py <Moul-Regular.ttf>
Needs uharfbuzz. Writes captions.json, which model.mjs turns into cut letters.

The words and their lines are those of the edition of K. 298 by Kunthea Chhom (DHARMA project), from rubbings kept by the EFEO,
and of K. 299 by the same editor. The mark between the parts of a text of K. 299 is a spiral on the wall; the typeface has none, so two dots stand for it.
The shapes of the letters are NOT those of the wall: they come from Moul, a present-day Khmer typeface (SIL Open Font License),
whose round letters go back to the script of inscriptions. Signs the editor supplied stand in the texts without brackets.
"""
import json
import os
import re
import sys

import uharfbuzz as hb

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTS = {  # number in K. 298, or 299- and the number in K. 299: lines on the stone. - at the end of a line: the word runs on
    2: ['saṁtac vraḥ pāda', 'kamrateṅ Añ parama', 'viṣṇuloka nā stac', 'nau vnaṁ śivapāda', 'pi pañcuḥ vala'],  # our lines: on the wall it is longer
    10: ['vraḥ kamrateṅ· Añ·', 'śrī mahīpatīndravarmma ca', 'nlattai .'],
    12: ['⦿ qnak sañja', 'k· vīrajaya', 'ti hau vraḥ', 'kamrateṅ·', 'Añ· śrī', 'rājasiṅhava', 'rmma .'],
    17: ['⦿ vraḥ pāda', 'kamrateṅ·', 'Añ· parama', 'viṣṇuloka .'],
    23: ['⦿ qnak sañjak· travāṅ·', 'svāy· ti hau vraḥ ka', 'mrateṅ· Añ· śrī pr̥', 'thivīnarendra .'],
    27: ['⦿ neḥ', 'syāṁ', 'kuk· .'],
    28: ['⦿ qnak· rājakāryya', 'bhāga pamañ·', 'jeṅ· jhāla ta', 'nāṁ syāṁ kuk· .'],
    '299-1': ['⦿ neḥ ti karoma phlū naraka .'],  # K. 299, on the wall of heavens and hells; each is one line there
    '299-2': ['⦿ neḥ ta vyara ti le phlū svargga .'],
    '299-3': ['⦿ vraḥ yama .'],
    '299-4': ['⦿ vraḥ dharmma .', '⦿ vraḥ citragupta .'],
    '299-14': ['⦿ Asthibhaṅga ꩜ qnak ta kap· ypar· padaḥ travāṅa Añcan· Antvaṅ· sabhāsthāna phoṅ· ꩜ qnak ta paṁpat· tīrtta qnak· ꩜ vidharmma .'],
    '299-15': ['⦿ krakaccheda ꩜ qnak ta luvdha ta Āmiṣa .'],
    '299-22': ['⦿ kumbhīpāka ꩜ qnak ti kamrateṅ· phdai karoṁ pre ta kāryya pi krūra ꩜ lvac· dravya guru ꩜ qras· nu Adhamakarmma ꩜ lvac· dravya nai qnak ta dīna ꩜ nai qnak· ta rac· ꩜ nai śrotriya .'],
    '299-29': ['⦿ padma ꩜ qnak· ta lvac· vṅya ꩜ peḥ vṅya ta śivārāma ꩜ duk· jey· sin· .'],
    '299-36': ['⦿ raurava ꩜ qnak· ta patita ꩜ qnak· ta qras· nu paṁroḥha ꩜ dāradāna ta reḥ ta hoc· ꩜ vvaṁ pros· R̥ṇa qnak· .'],
}
C = dict(zip('k kh g gh ṅ c ch j jh ñ ṭ ṭh ḍ ḍh ṇ t th d dh n p ph b bh m y r l v ś ṣ s h ḷ q'.split(), 'កខគឃងចឆជឈញដឋឌឍណតថទធនបផពភមយរលវឝឞសហឡអ'))
V = {'a': '', 'ā': 'ា', 'i': 'ិ', 'ī': 'ី', 'u': 'ុ', 'ū': 'ូ', 'e': 'េ', 'ai': 'ៃ', 'o': 'ោ', 'au': 'ៅ', 'r̥': '\u17d2\u17ab'}
END = {'ṁ': 'ំ', 'ḥ': 'ះ'}
COENG, ROBAT, VIRIAM = '\u17d2', '\u17cc', '\u17d1'
cons, vow = '|'.join(sorted(C, key=len, reverse=True)), '|'.join(sorted(V, key=len, reverse=True))


def khmer(line):
    """Letters of the edition back into Khmer signs."""
    out = ''
    for w in line.split():
        if w in '⦿.꩜':
            out += {'⦿': '៙', '.': '។', '꩜': '៖'}[w] + ' '
            continue
        while w:
            m = re.match('Ā|A|U|R̥', w)
            if m:  # a vowel that stands by itself
                out, w = out + {'A': 'អ', 'Ā': 'អា', 'U': 'ឧ', 'R̥': 'ឫ'}[m[0]], w[m.end():]
                continue
            m = re.match(rf'((?:{cons})+?)({vow})([ṁḥ]?)', w)
            if m and re.fullmatch(rf'(?:{cons})+', m[1]):
                k = re.findall(cons, m[1])
                r = len(k) > 1 and k[0] == 'r'
                k = k[1:] if r else k
                out += C[k[0]] + (ROBAT if r else '') + ''.join(COENG + C[q] for q in k[1:]) + V[m[2]] + END.get(m[3], '')
                w = w[m.end():]
                continue
            m = re.match(rf'({cons})(·?)', w)
            assert m, (line, w)
            out += C[m[1]] + (VIRIAM if m[2] else '')
            w = w[m.end():]
        out += ' '
    return out.strip()


def flat(font, gid, tol):
    """Outlines of one glyph with curves cut into straight pieces."""
    rings, now = [], []

    def curve(*p):
        a = now[-1]
        n = max(2, min(7, int(((p[-1][0] - a[0]) ** 2 + (p[-1][1] - a[1]) ** 2) ** .5 / tol)))
        for i in range(1, n + 1):
            t, q = i / n, [a, *p]
            while len(q) > 1:
                q = [((1 - t) * u[0] + t * v[0], (1 - t) * u[1] + t * v[1]) for u, v in zip(q, q[1:])]
            now.append(q[0])

    def close(_):
        if len(now) > 2:
            rings.append(now[:-1] if now[0] == now[-1] else list(now))
        now.clear()
    f = hb.DrawFuncs()
    f.set_move_to_func(lambda x, y, _: now.append((x, y)))
    f.set_line_to_func(lambda x, y, _: now.append((x, y)))
    f.set_quadratic_to_func(lambda a, b, x, y, _: curve((a, b), (x, y)))
    f.set_cubic_to_func(lambda a, b, c, d, x, y, _: curve((a, b), (c, d), (x, y)))
    f.set_close_path_func(close)
    font.draw_glyph(gid, f, None)
    return rings


def main(ttf):
    face = hb.Face(hb.Blob.from_file_path(ttf))
    font, em, out = hb.Font(face), face.upem, {}
    for n, lines in TEXTS.items():
        rows = []
        for line in lines:
            b = hb.Buffer()
            b.add_str(khmer(line))
            b.guess_segment_properties()
            hb.shape(font, b)
            assert all(g.codepoint for g in b.glyph_infos), (line, khmer(line), 'the font lacks a sign')
            x, rings = 0, []
            for g, p in zip(b.glyph_infos, b.glyph_positions):
                rings += [[[round((x + p.x_offset + u) / em, 4), round((p.y_offset + v) / em, 4)] for u, v in r] for r in flat(font, g.codepoint, em * .09)]
                x += p.x_advance
            rows.append({'wide': round(x / em, 3), 'rings': rings})
        out[n] = {'latin': lines, 'khmer': [khmer(q) for q in lines], 'rows': rows}
        print(n, out[n]['khmer'], [r['wide'] for r in rows], sum(len(q) for r in rows for q in r['rings']), 'points')
    with open(os.path.join(HERE, 'captions.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(out, fh, ensure_ascii=False, separators=(',', ':'))


main(sys.argv[1])
