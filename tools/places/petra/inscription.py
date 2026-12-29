#!/usr/bin/env python3
"""The carved writing of Petra: python3 tools/places/petra/inscription.py   (needs numpy, pillow, scipy)

One real text, a prayer to be remembered that a dining society scratched into the rock near ed-Deir (Dalman 1912, no. 73; read here after
P. Harland's page AGRW 9531). Its words and its three lines are as published. The letters are drawn with Noto Sans Nabataean (SIL Open Font
Licence, nabataean-LICENSE.txt), so they are the signs of the script and not the hand of the man who cut them.
Writes relief-colour.webp, relief-form.webp and reliefs.json.
"""
import json
import os
import unicodedata

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'petra')
W, H, N = 2032, 1016, 2048
STONE = (205, 198, 180)  # the viewer takes this colour for bare stone
NAMES = dict(zip('אבגדהוזחטיכלמנסעפצקרשת', 'ALEPH BETH GIMEL DALETH HE WAW ZAYIN HETH TETH YODH KAPH LAMEDH MEM NUN SAMEKH AYIN PE SADHE QOPH RESH SHIN TAW'.split()))
LINES = ['דכיר עבידו בר וקיהאל', 'וחברוהי מרזח עבדת', 'אלהא']


def sign(c, last):
    for kind in ('FINAL ', '') if last else ('',):  # some letters have another shape at the end of a word
        try:
            return unicodedata.lookup(f'NABATAEAN LETTER {kind}{NAMES[c]}')
        except KeyError:
            continue
    raise KeyError(c)


def written(line):
    words = [''.join(sign(c, i == len(w) - 1) for i, c in enumerate(w)) for w in line.split()]
    return ' '.join(words)[::-1]  # the script runs from right to left


def main():
    font, rng = ImageFont.truetype(os.path.join(HERE, 'nabataean.ttf'), 196, layout_engine=ImageFont.Layout.BASIC), np.random.default_rng(73)
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    for i, line in enumerate(LINES):
        t = written(line)
        d.text((W - 110 - d.textlength(t, font=font), 80 + i * 285), t, font=font, fill=255, stroke_width=3, stroke_fill=255)
    a = np.asarray(im).astype(float) / 255
    y, x = np.mgrid[0:H, 0:W].astype(float)
    wave = [gaussian_filter(rng.normal(size=(H, W)), 26) * 26 * 5 for _ in range(2)]  # a hand is never quite steady
    a = map_coordinates(a, [y + wave[0], x + wave[1]], order=1)
    pits = gaussian_filter(rng.normal(size=(H, W)), 2.2)
    a = a > .5 + .9 * pits
    depth = np.minimum(distance_transform_edt(a), 13) / 13  # a groove with sloping sides
    depth = gaussian_filter(depth, 1.6) * (1 + .5 * pits)
    ground = gaussian_filter(rng.normal(size=(H, W)), 9) * 9 * .10 + gaussian_filter(rng.normal(size=(H, W)), 3) * 3 * .04
    h = -depth * 16 + ground * 4
    gy, gx = np.gradient(h)
    fade = np.minimum(1, np.minimum(np.minimum(x, W - x), np.minimum(y, H - y)) / 90)
    form = Image.new('L', (N, N * 3), 128)
    form.paste(230, (0, N * 2, N, N * 3))
    for k, s in enumerate((gx * .42 * fade, -gy * .42 * fade)):
        form.paste(Image.fromarray((np.clip(.5 - .5 * s, 0, 1) * 255).astype(np.uint8)), (8, 8 + k * N))
    form.paste(Image.fromarray((np.clip(.9 - .5 * depth, 0, 1) * 255).astype(np.uint8)), (8, 8 + 2 * N))
    shade = Image.new('L', (N, N), 255)
    shade.paste(Image.fromarray(((1 - .62 * np.clip(depth, 0, 1)) * 255).astype(np.uint8)), (8, 8))
    sheet = Image.new('RGB', (N, N), STONE)
    sheet.putalpha(shade)
    sheet.save(os.path.join(OUT, 'relief-colour.webp'), quality=80, alpha_quality=80, exact=True, method=6)
    form.convert('RGB').save(os.path.join(OUT, 'relief-form.webp'), quality=84, method=6)
    with open(os.path.join(OUT, 'reliefs.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'_doc': 'Written by tools/places/petra/inscription.py. Do not edit.', 'size': [N, N], 'slope': 1.0, 'low': 0, 'span': .2, 'panels': {'society': {'uv': [round(v / N, 6) for v in (8, 8, 8 + W, 8 + H)]}}}, fh, indent=1)
        fh.write('\n')


if __name__ == '__main__':
    main()
