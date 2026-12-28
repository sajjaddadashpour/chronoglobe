"""The painted bands and panels of Nakht's house:  python3 tools/places/amarna/paint.py   (needs pillow)

Every pattern is drawn here from the words of Peet and Woolley 1923 (pp. 5-7, 41-44). No plate or photograph is copied. The writing comes from signs.py.
Writes relief-colour.webp, relief-form.webp (only the writing is cut in) and reliefs.json, where each panel has its place.
"""
import json
import math
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

import signs

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'amarna')
N, K, GAP = 2048, 3, 8  # size of the picture, how much finer it is drawn, room round each panel
WHITE, CREAM, BLUE, PALE, GREEN, RED, DARK, YELLOW, BLACK, SKIN = (238, 231, 214), (226, 212, 180), (38, 84, 158), (120, 164, 196), (92, 138, 92), (158, 52, 38), (112, 34, 28), (212, 164, 68), (46, 38, 34), (150, 74, 48)


class Panel:
    def __init__(self, w, h, back):
        self.w, self.h = w, h
        self.im = Image.new('RGB', (w * K, h * K), back)
        self.d = ImageDraw.Draw(self.im)

    def box(self, x0, y0, x1, y1, c):
        self.d.rectangle([x0 * K, y0 * K, x1 * K - 1, y1 * K - 1], fill=c)

    def poly(self, pts, c):
        self.d.polygon([(x * K, y * K) for x, y in pts], fill=c)

    def oval(self, x, y, rx, ry, c):
        self.d.ellipse([(x - rx) * K, (y - ry) * K, (x + rx) * K, (y + ry) * K], fill=c)

    def line(self, pts, w, c):
        self.d.line([(x * K, y * K) for x, y in pts], fill=c, width=round(w * K), joint='curve')

    def petal(self, x, y, long, wide, a, c):
        """A pointed petal from its foot (x, y); a = 0 points up, and grows clockwise."""
        s, k, side = math.sin(a), math.cos(a), []
        for i in range(25):
            t = i / 24
            side.append((t * long, wide * math.sin(math.pi * t ** .75) * (1 - .25 * t)))
        pts = [(u, v) for u, v in side] + [(u, -v) for u, v in reversed(side)]
        self.poly([(x + u * s + v * k, y - u * k + v * s) for u, v in pts], c)

    def done(self, seed):
        """Brushed, not printed: a little uneven in tone."""
        im = self.im.resize((self.w, self.h), Image.LANCZOS)
        r = random.Random(seed)
        small = Image.new('L', (self.w // 10 + 2, self.h // 10 + 2))
        small.putdata([r.randint(226, 255) for _ in range(small.width * small.height)])
        tone = small.filter(ImageFilter.GaussianBlur(1)).resize((self.w, self.h), Image.BICUBIC)
        dark = Image.new('RGB', im.size, (0, 0, 0))
        return Image.composite(im, dark, tone)


def frieze():
    """North Loggia: blue lotus petals on green, a red band above."""
    p = Panel(1024, 256, GREEN)
    p.box(0, 0, 1024, 62, RED)
    p.box(0, 62, 1024, 72, WHITE)
    p.box(0, 246, 1024, 256, WHITE)
    for i in range(-1, 17):
        x = i * 64 + 32
        p.petal(x, 244, 158, 27, 0, WHITE)
        p.petal(x, 244, 146, 21, 0, BLUE)
        p.petal(x, 244, 96, 8, 0, PALE)
        p.petal(x + 32, 244, 92, 12, 0, WHITE)
        p.petal(x + 32, 244, 84, 8, 0, YELLOW)
    return p.done(1)


def garland():
    """Central Hall: hanging strings of petals and flowers, after the restoration made for house N.49.18."""
    p = Panel(1024, 384, WHITE)
    for y0, y1, c in ((0, 26, BLUE), (26, 32, WHITE), (32, 58, RED), (58, 64, WHITE), (64, 84, GREEN)):
        p.box(0, y0, 1024, y1, c)
    for i in range(-1, 5):
        a, b = i * 256, i * 256 + 256
        for ring, (drop, c, size) in enumerate(((96, GREEN, 40), (134, BLUE, 40), (172, RED, 36), (206, YELLOW, 32))):
            for j in range(29):
                t = j / 28
                x, y = a + (b - a) * t, 84 + drop * (1 - (2 * t - 1) ** 2)
                lean = -math.atan(drop * 4 * (1 - 2 * t) / 256)
                p.petal(x, y, size + 3, 7.5, math.pi + lean, WHITE)
                p.petal(x, y, size, 6, math.pi + lean, c)
        p.petal(a, 84, 190, 34, math.pi, GREEN)
        for q in range(-3, 4):
            p.petal(a, 250, 86 - abs(q) * 5, 11, math.pi + q * .30, WHITE)
            p.petal(a, 250, 80 - abs(q) * 5, 8.5, math.pi + q * .30, BLUE if q % 2 else PALE)
        p.oval(a, 252, 15, 12, YELLOW)
    return p.done(2)


def niche():
    """The red niche: a yellow panel where the king worships the names of the Aten. The writing on its frame is laid on by model.mjs."""
    w, h = 384, 900
    p = Panel(w, h, DARK)
    p.box(16, 16, w - 16, h, RED)
    p.box(26, 26, w - 26, h, DARK)
    p.box(100, 60, w - 100, h - 60, YELLOW)
    p.oval(192, 150, 40, 40, RED)
    for i in range(-5, 6):  # rays that end in hands
        a = i * .16
        x, y = 192 + math.sin(a) * 215, 150 + math.cos(a) * 215
        p.line([(192 + math.sin(a) * 42, 150 + math.cos(a) * 42), (x, y)], 2.6, RED)
        p.oval(x, y, 4.5, 6, SKIN)
    for x in (232, 262):  # the two name rings, left empty
        p.d.rounded_rectangle([(x - 12) * K, 372 * K, (x + 12) * K, 450 * K], 12 * K, fill=BLUE)
        p.d.rounded_rectangle([(x - 8) * K, 376 * K, (x + 8) * K, 446 * K], 8 * K, fill=CREAM)
    x, y = 158, 395  # the king, arms raised, facing the names
    p.poly([(x - 8, y - 30), (x + 6, y - 32), (x + 12, y - 6), (x + 11, y + 52), (x - 12, y + 52), (x - 15, y - 4)], SKIN)
    p.oval(x + 2, y - 43, 11, 13, SKIN)
    p.poly([(x - 12, y - 46), (x - 9, y - 72), (x + 4, y - 80), (x + 14, y - 58), (x + 12, y - 48)], BLUE)
    for dy in (0, 9):
        p.line([(x + 6, y - 20 + dy), (x + 28, y - 14 + dy), (x + 44, y - 38 + dy)], 6, SKIN)
    p.poly([(x - 14, y + 34), (x + 13, y + 30), (x + 25, y + 88), (x - 17, y + 88)], WHITE)
    for dx in (-8, 10):
        p.box(x + dx - 5, y + 88, x + dx + 5, y + 138, SKIN)
        p.box(x + dx - 5, y + 136, x + dx + 17, y + 143, SKIN)
    p.box(112, 540, w - 112, 546, DARK)
    for i in range(6):
        p.petal(126 + i * 26, 836, 150, 11, 0, BLUE if i % 2 else GREEN)
    return p.done(3)


def mat():
    """Reed matting: bundles tied with string."""
    r = random.Random(4)
    p = Panel(512, 512, (188, 156, 98))
    for i in range(64):
        g = r.randint(-20, 16)
        p.box(i * 8, 0, i * 8 + 7, 512, (194 + g, 162 + g, 104 + g))
        p.box(i * 8 + 7, 0, i * 8 + 8, 512, (118, 92, 54))
    for j in range(8):
        for i in range(64):
            y = j * 64 + 28 + (3 if i % 2 else -3)
            p.box(i * 8 + 1, y, i * 8 + 7, y + 5, (112, 82, 50))
    return p.done(4)


def cloth():
    """A cushion cover in stripes and chequers."""
    p = Panel(256, 256, CREAM)
    for i in range(8):
        p.box(0, i * 32, 256, i * 32 + 9, (RED, BLUE)[i % 2])
        for j in range(16):
            if (i + j) % 2:
                p.box(j * 16, i * 32 + 14, j * 16 + 16, i * 32 + 24, GREEN if i % 2 else YELLOW)
    return p.done(5)


def bands():
    """The anteroom's door frames: white below, then red, blue, yellow and green."""
    p = Panel(128, 640, WHITE)
    for i, c in enumerate((GREEN, YELLOW, BLUE, RED)):
        p.box(0, i * 62, 128, i * 62 + 54, c)
    return p.done(6)


INLAY = (30, 88, 178)


def written(mask, back, ink, seed, cut=True):
    """Signs cut into painted stone and filled with paste; or, on a plaster niche, only painted."""
    r = random.Random(seed)
    small = Image.new('L', (mask.width // 12 + 2, mask.height // 12 + 2))
    small.putdata([r.randint(222, 255) for _ in range(small.width * small.height)])
    tone = small.filter(ImageFilter.GaussianBlur(1)).resize(mask.size, Image.BICUBIC)
    im = Image.composite(Image.new('RGB', mask.size, ink), Image.new('RGB', mask.size, back), mask)
    if cut:  # a thin dark line where the paste meets the stone
        rim = ImageChops.subtract(mask.filter(ImageFilter.MaxFilter(3)), mask.filter(ImageFilter.MinFilter(3))).point(lambda v: v // 3)
        im = Image.composite(Image.new('RGB', mask.size, (58, 44, 30)), im, rim)
    return Image.composite(im, Image.new('RGB', mask.size, (0, 0, 0)), tone)


def slopes(mask):
    """How the cut edges tilt: across and up, both 128 where the stone is flat."""
    m = mask.filter(ImageFilter.GaussianBlur(1.1))
    x = ImageChops.subtract(ImageChops.offset(m, 1, 0), ImageChops.offset(m, -1, 0), 2.2, 128)
    y = ImageChops.subtract(ImageChops.offset(m, 0, -1), ImageChops.offset(m, 0, 1), 2.2, 128)
    return x, y


def main():
    sheet, form, panels = Image.new('RGB', (N, N), WHITE), Image.new('RGB', (N, N * 3), (128, 128, 128)), {}
    form.paste((0, 0, 0), (0, N * 2, N, N * 3))
    x = y = tall = 0
    for name, im in (('garland', garland()), ('niche', niche()), ('mat', mat()), ('frieze', frieze()), ('cloth', cloth()), ('bands', bands())):
        w, h = im.width + 2 * GAP, im.height + 2 * GAP
        if x + w > N:
            x, y, tall = 0, y + tall, 0
        assert y + h <= N, name
        edge = im.resize((w, h))  # the rim repeats the panel's edge, so that no other colour bleeds in
        if name in ('frieze', 'garland', 'mat', 'cloth'):
            edge.paste(im, (GAP - im.width, GAP))
            edge.paste(im, (GAP + im.width, GAP))
        edge.paste(im, (GAP, GAP))
        sheet.paste(edge, (x, y))
        panels[name] = {'uv': [round(v / N, 6) for v in (x + GAP, y + GAP, x + GAP + im.width, y + GAP + im.height)]}
        x, tall = x + w, max(tall, h)
    down = lambda name, w, h: signs.line(name, w, h).rotate(90, expand=True)  # lies on its side: the top of the line is on the left
    for name, mask, back, ink, x, y, cut in (
            ('works', down('works', 112, 2016), YELLOW, INLAY, 8, 1580, True), ('favourite', down('favourite', 112, 2016), YELLOW, INLAY, 8, 1708, True), ('lintel', signs.lintel(2016, 188), YELLOW, INLAY, 8, 1838, True),
            ('works-niche', down('works', 57, 1024), DARK, YELLOW, 8, 430, False), ('favourite-niche', down('favourite', 57, 1024), DARK, YELLOW, 8, 510, False)):
        im = written(mask, back, ink, len(panels), cut)
        sheet.paste(im.resize((im.width + 8, im.height + 8)), (x - 4, y - 4))
        sheet.paste(im, (x, y))
        if cut:
            for i, s in enumerate(slopes(mask)):
                form.paste(Image.merge('RGB', [s] * 3), (x, y + i * N))
        assert x + im.width <= N and y + im.height <= N, name
        panels[name] = {'uv': [round(v / N, 6) for v in (x, y, x + im.width, y + im.height)]}
    sheet.save(os.path.join(OUT, 'relief-colour.webp'), quality=90, method=6)
    form.save(os.path.join(OUT, 'relief-form.webp'), quality=82, method=6)
    with open(os.path.join(OUT, 'reliefs.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'_doc': 'Written by tools/places/amarna/paint.py. Do not edit.', 'size': [N, N], 'slope': 1.0, 'low': 0, 'span': 0.2, 'panels': panels}, fh, indent=1)
        fh.write('\n')
    print({k: v['uv'] for k, v in panels.items()})


if __name__ == '__main__':
    main()
