"""The writing on Nakht's doors and niches, drawn for paint.py.

The words are those of Peet and Woolley 1923: the restored niche texts (p. 145, fig. 29) and the great door jamb (pl. VII, fig. 4).
The signs come from the font Noto Sans Egyptian Hieroglyphs (hieroglyphs.ttf, SIL Open Font License); no figure is copied.
Every line looks to the left here. The house turns a line over where it has to look to the right.

    works      n kA n imy-r kAwt m Axt-itn, imy-r niwt, TAty, Nxt, mAa-xrw
               For the ka of the Overseer of Works in Akhetaten, Overseer of the City, the Vizier, Nakht, justified
    favourite  n kA n Hsy n nb.f, imy-r niwt, TAty, Nxt, mAa-xrw
               For the ka of the favourite of his lord, Overseer of the City, the Vizier, Nakht, justified

"For the ka of" is the report's own proposal for this door (p. 145); it stands on the door of another house, N.49.18 (p. 9).
"""
import os

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

FONT = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hieroglyphs.ttf'), 400)
S = {  # Gardiner's names
    'n': 0x13216, 'ka': 0x13093, 'tongue': 0x13113, 'plural': 0x133E5, 't': 0x133CF, 'm': 0x1341D, 'horizon': 0x1320C, 'house': 0x13250, 'reed': 0x131CB,
    'sun': 0x131F3, 'city': 0x13296, 'duckling': 0x13177, 'one': 0x133E4, 'branch': 0x131B1, 'kh': 0x1340D, 'arm': 0x130A1, 'noble': 0x1303C, 'maa': 0x13419,
    'oar': 0x132A4, 'hes': 0x133BF, 'basket': 0x1339F, 'viper': 0x13191,
}
# A row: signs side by side, each (name, height). A tuple inside a row is a small stack. Heights and widths count in columns of writing.
KA = [[('n', .16)], [('ka', .42)], [('n', .16)]]
NAME = [
    [('tongue', .36)], [('city', .42), ('t', .18)], [('duckling', .74)], [('t', .18), ('one', .32)], [('n', .16)], [('branch', .24)], [('kh', .36), ('t', .18)], [('arm', .26)],
    [('noble', .84)], [('maa', .14)], [('oar turned', .15)]]
WORKS = [[('tongue', .36)], [('ka', .42)], [('plural', .22), ('t', .18)], [('m', .15)], [('horizon', .36)], [('t', .18)], [('house', .26)], [('reed', .76), (('t', .16), ('n', .15), ('sun', .33))]]
FAVOURITE = [[('hes', .72), ('reed', .72), ('reed', .72)], [('n', .16)], [('basket', .24)], [('viper', .24)]]
LINES = {'works': KA + WORKS + NAME, 'favourite': KA + FAVOURITE + NAME}
# The same name along a lintel, in squares.
LINTEL = [[[('tongue', .40)], [('city', .46), ('t', .2)]], [[('duckling', .9)]], [[('t', .24), ('one', .46)]], [[('n', .15)], [('branch', .22)], [('kh', .3), ('t', .18)], [('arm', .2)]], [[('noble', .95)]], [[('maa', .3)], [('oar turned', .25)]]]


def solid(m):
    """The font draws outlines. The signs were cut out whole and filled with paste, so the inside is filled; the inner lines stay as thin ridges."""
    out = m.point(lambda v: 255 if v > 90 else 0)
    ImageDraw.floodfill(out, (0, 0), 128)
    whole = out.point(lambda v: 0 if v == 128 else 255)
    inner = whole.filter(ImageFilter.MinFilter(17))  # away from the rim, a drawn line is a ridge
    ridge = Image.new('L', m.size)
    ridge.paste(m, (0, 0), inner)
    return ImageChops.subtract(whole, ridge.filter(ImageFilter.MaxFilter(3)).point(lambda v: v * 3 // 4))


def glyph(name, h, wide, px):
    """One sign as a mask, h columns high and at most `wide` broad."""
    turned = name.endswith(' turned')
    c = chr(S[name.split()[0]])
    x0, y0, x1, y1 = FONT.getbbox(c)
    m = Image.new('L', (x1 - x0 + 8, y1 - y0 + 8))
    d = ImageDraw.Draw(m)
    d.text((4 - x0, 4 - y0), c, 255, font=FONT)
    if name == 'm':  # the font leaves its end open
        x0, y0, x1, y1 = m.getbbox()
        d.rectangle([x1 - 8, y0, x1 - 1, y1 - 1], fill=255)
    m = solid(m)
    m = m.crop(m.getbbox())
    if turned:
        m = m.rotate(90, expand=True)
    k = min(h * px / m.height, wide * px / m.width)
    if name in ('n', 'm', 'maa', 'oar turned', 'arm', 'branch', 'house', 'basket', 'viper', 'tongue'):  # lying signs fill the line
        return m.resize((round(wide * px), max(2, round(min(h * px, m.height * wide * px / m.width * 1.25)))), Image.LANCZOS)
    return m.resize((max(2, round(m.width * k)), max(2, round(m.height * k))), Image.LANCZOS)


def row(parts, px, wide=.8):
    """Signs side by side, as one mask as broad as the line."""
    out, n = [], len(parts)
    for p in parts:
        if isinstance(p[0], tuple):
            out.append(stack([glyph(a, h, wide * .5, px) for a, h in p], px))
        else:
            out.append(glyph(p[0], p[1], wide if n == 1 else wide * (.5 if n == 2 else .28), px))
    h = max(m.height for m in out)
    im, W = Image.new('L', (round(wide * px), h)), sum(m.width for m in out)
    gap = (im.width - W) / (n + 1) if n > 1 else (im.width - W) / 2
    x = gap
    for m in out:
        im.paste(m, (round(x), (h - m.height) // 2))
        x += m.width + gap
    return im


def stack(ms, px, gap=.05):
    im = Image.new('L', (max(m.width for m in ms), sum(m.height for m in ms) + round(gap * px) * (len(ms) - 1)))
    y = 0
    for m in ms:
        im.paste(m, ((im.width - m.width) // 2, y))
        y += m.height + round(gap * px)
    return im


def line(name, w, h):
    """A standing line of writing, w by h pixels, as a mask with its two border rules."""
    px, rows = w, [row(r, w) for r in LINES[name]]
    free = h - sum(r.height for r in rows)
    assert free > 0, (name, free)
    gap = min(free / (len(rows) + 1), .5 * px)
    im, y = Image.new('L', (w, h)), h - gap  # the line ends at the foot of the door, as on the great jamb
    for r in reversed(rows):
        y -= r.height
        im.paste(r, ((w - r.width) // 2, round(y)))
        y -= gap
    rules(im, True)
    return im


def rules(im, standing):
    d, t = ImageDraw.Draw(im), max(2, round(min(im.size) * .035))
    for a in (0, (im.width if standing else im.height) - t):
        d.rectangle([a, 0, a + t - 1, im.height] if standing else [0, a, im.width, a + t - 1], fill=255)


def lintel(w, h):
    """The name twice, each half looking to the middle of the door."""
    px, half = h * .84, Image.new('L', (w // 2, h))
    cells = [stack([row(r, px, .5 if c[0][0][0] == 't' else .95) for r in c], px, .06) for c in LINTEL]
    cells = [c.crop((c.getbbox()[0], 0, c.getbbox()[2], c.height)) for c in cells]
    gap = min((half.width - sum(c.width for c in cells)) / (len(cells) + 1), .22 * px)
    x = gap * 1.5
    for c in cells:
        half.paste(c, (round(x), (h - c.height) // 2))
        x += c.width + gap
    im = Image.new('L', (w, h))
    im.paste(half, (w // 2, 0))
    im.paste(half.transpose(Image.FLIP_LEFT_RIGHT), (0, 0))
    rules(im, False)
    return im
