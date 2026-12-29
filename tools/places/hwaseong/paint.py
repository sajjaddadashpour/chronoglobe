"""Painted beams, doors, lattices and name boards of Hwaseong:  python3 tools/places/hwaseong/paint.py [look.jpg]   (needs pillow)

Every pattern is drawn here after descriptions of late Joseon painting: five colours on a green ground, lotus ends on the beams, flowers on the rafter ends,
beast faces on the shutters of the towers (all in the building record of 1801). No photograph is copied, and the colours are our guess.
The letters on the name boards are Noto Serif TC (SIL Open Font License, signs.ttf holds only these signs), roughened. They are NOT the hands of Yu Han-ji and
Cho Yun-hyeong, who wrote the real boards.
Writes relief-colour.webp, relief-form.webp (flat) and reliefs.json.
"""
import json
import math
import os
import random
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', '..', 'public', 'places', 'hwaseong')
N, K, GAP = 2048, 3, 8
GREEN, JADE, PALE, RED, ORANGE, YELLOW, BLUE, SKY, WHITE, BLACK, WINE, PINK = (30, 84, 70), (62, 134, 108), (156, 196, 166), (150, 48, 34), (206, 96, 44), (218, 170, 80), (34, 62, 122), (92, 138, 176), (238, 232, 216), (26, 24, 24), (98, 34, 32), (218, 146, 130)
WOOD, WOODL, WOODD, PAPER = (118, 74, 46), (142, 94, 60), (74, 46, 30), (236, 226, 202)


class Panel:
    def __init__(self, w, h, back):
        self.w, self.h = w, h
        self.im = Image.new('RGB', (w * K, h * K), back)
        self.d = ImageDraw.Draw(self.im)

    def box(self, x0, y0, x1, y1, c):
        self.d.rectangle([round(x0 * K), round(y0 * K), round(x1 * K) - 1, round(y1 * K) - 1], fill=c)

    def poly(self, pts, c):
        self.d.polygon([(x * K, y * K) for x, y in pts], fill=c)

    def oval(self, x, y, rx, ry, c):
        self.d.ellipse([(x - rx) * K, (y - ry) * K, (x + rx) * K, (y + ry) * K], fill=c)

    def line(self, pts, w, c):
        self.d.line([(x * K, y * K) for x, y in pts], fill=c, width=max(1, round(w * K)), joint='curve')

    def arc(self, x, y, r, a, b, w, c):
        self.d.arc([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], a, b, fill=c, width=round(w * K))

    def petal(self, x, y, long, wide, a, c):
        s, k, side = math.sin(a), math.cos(a), []
        for i in range(25):
            t = i / 24
            side.append((t * long, wide * math.sin(math.pi * t ** .75) * (1 - .25 * t)))
        self.poly([(x + u * s + v * k, y - u * k + v * s) for u, v in side + [(u, -v) for u, v in reversed(side)]], c)

    def flower(self, x, y, r, n, cs, heart=YELLOW):
        for ring, c in enumerate(cs):
            for i in range(n):
                a = (i + .5 * (ring % 2)) / n * 2 * math.pi
                self.petal(x, y, r * (1 - .22 * ring), r * 2.4 / n * (1 - .16 * ring), a, WHITE)
                self.petal(x, y, r * (1 - .22 * ring) - 1.2, r * 2.4 / n * (1 - .16 * ring) - 1.1, a, c)
        self.oval(x, y, r * .2, r * .2, heart)

    def done(self, seed, wear=.5):
        im = self.im.resize((self.w, self.h), Image.LANCZOS)
        r = random.Random(seed)
        for cells, lo in ((9, 222), (3, 236)):
            small = Image.new('L', (self.w // cells + 2, self.h // cells + 2))
            small.putdata([r.randint(lo, 255) for _ in range(small.width * small.height)])
            tone = small.filter(ImageFilter.GaussianBlur(1)).resize((self.w, self.h), Image.BICUBIC)
            im = Image.composite(im, Image.new('RGB', im.size, (30, 26, 20)), tone)
        return im


def scallops(p, x, h, side, cs):
    """The end of a painted beam: rows of clouds in steps of one colour, a lotus, then the bare green field."""
    w = 26
    for i, c in enumerate(cs):
        for j in range(5):
            y = (j + .5) * h / 4 - h / 8
            X = x + side * (len(cs) - i) * w * .62
            p.oval(X, y, w * .8, h / 7.6, WHITE)
            p.oval(X - side * 1.5, y, w * .8 - 1.6, h / 7.6 - 1.6, c)


def beam(field=GREEN, w=1024, h=128, seed=1):
    p = Panel(w, h, field)
    for side, x in ((1, 0), (-1, w)):
        scallops(p, x + side * 120, h, side, (PALE, JADE, SKY, BLUE, PINK, RED, YELLOW, ORANGE))
        a, b = sorted((x, x + side * 128))
        p.box(a, 0, b, h, JADE)
        p.flower(x + side * 64, h / 2, 56, 10, (RED, ORANGE, PINK))
        for q in (10, 14, 116, 121):
            a, b = sorted((x + side * q, x + side * (q + 2.5)))
            p.box(a, 0, b, h, WHITE if q % 4 else BLACK)
        a, b = sorted((x, x + side * 9))
        p.box(a, 0, b, h, RED)
    # the middle of the field: a panel with a spray
    c = w / 2
    p.poly([(c - 120, h / 2), (c - 96, 22), (c + 96, 22), (c + 120, h / 2), (c + 96, h - 22), (c - 96, h - 22)], WHITE)
    p.poly([(c - 116, h / 2), (c - 94, 25), (c + 94, 25), (c + 116, h / 2), (c + 94, h - 25), (c - 94, h - 25)], WINE)
    p.flower(c, h / 2, 30, 8, (PINK, ORANGE))
    for s in (-1, 1):
        p.line([(c + s * 26, h / 2), (c + s * 50, h / 2 - 12), (c + s * 74, h / 2 + 6), (c + s * 92, h / 2 - 6)], 2.4, JADE)
        for q, dy in ((44, -16), (58, 10), (74, -8), (86, 12)):
            p.petal(c + s * q, h / 2 + dy, 16, 5, s * 1.2, PALE)
    for y in (0, h - 8):
        p.box(0, y, w, y + 8, BLACK)
        p.box(0, y + 2, w, y + 5.4, WHITE)
    return p.done(seed)


def rosette():
    p = Panel(96, 96, JADE)
    p.oval(48, 48, 48, 48, GREEN)
    p.oval(48, 48, 45, 45, WHITE)
    p.oval(48, 48, 42.5, 42.5, JADE)
    for i in range(6):
        a = i / 6 * 6.2832
        p.oval(48 + 25 * math.cos(a), 48 + 25 * math.sin(a), 13.5, 13.5, WHITE)
        p.oval(48 + 25 * math.cos(a), 48 + 25 * math.sin(a), 11.5, 11.5, ORANGE if i % 2 else RED)
    p.oval(48, 48, 15, 15, WHITE)
    p.oval(48, 48, 13, 13, YELLOW)
    return p.done(3)


def rafterend():
    p = Panel(80, 80, GREEN)
    p.box(5, 5, 75, 75, WHITE)
    p.box(8, 8, 72, 72, RED)
    for a in range(4):
        p.petal(40, 40, 32, 13, a * math.pi / 2 + math.pi / 4, WHITE)
        p.petal(40, 40, 29.5, 10.5, a * math.pi / 2 + math.pi / 4, JADE)
    p.oval(40, 40, 9, 9, YELLOW)
    return p.done(4)


def lattice(w=256, h=512, cols=7, rows=((.03, .30), (.36, .60), (.66, .97)), foot=0, seed=5, colour=JADE):
    """A paper window: thin upright bars, three bands of cross bars (tti-sal), paper behind."""
    p = Panel(w, h, PAPER)
    dark, lit = tuple(int(v * .55) for v in colour), colour
    top = h * (1 - foot)
    for i in range(1, cols + 1):
        x = 16 + (w - 32) * i / (cols + 1)
        p.box(x - 1.2, 0, x + 5.6, top, (206, 194, 168))
        p.box(x - 3, 0, x + 3, top, lit)
        p.box(x + 1.6, 0, x + 3, top, dark)
    for a, b in rows:
        n = max(3, round((b - a) * top / 15))
        for j in range(n + 1):
            y = top * (a + (b - a) * j / n)
            p.box(0, y - 2.4, w, y + 2.4, lit)
            p.box(0, y + 1.2, w, y + 2.4, dark)
    if foot:
        p.box(0, top, w, h, lit)
        p.box(24, top + 16, w - 24, h - 22, dark)
        p.box(27, top + 19, w - 27, h - 25, tuple(int(v * .86) for v in colour))
    for x0, y0, x1, y1 in ((0, 0, 16, h), (w - 16, 0, w, h), (0, 0, w, 15), (0, h - 16, w, h)):
        p.box(x0, y0, x1, y1, lit)
    for x0, y0, x1, y1 in ((14.5, 15, 16.5, h - 16), (w - 16.5, 15, w - 14.5, h - 16), (16, 13.5, w - 16, 15.5), (0, h - 2, w, h)):
        p.box(x0, y0, x1, y1, dark)
    return p.done(seed)


def fret(w=256, h=256):
    """The dense crossed lattice of the pavilion: a woven key pattern, after the pattern the record names."""
    p = Panel(w, h, PAPER)
    s, c, dk = 32, JADE, tuple(int(v * .55) for v in JADE)
    def bar(x0, y0, x1, y1):
        a, b = sorted((x0, x1))
        e, f = sorted((y0, y1))
        p.box(a - 2.4 + 2, e - 2.4 + 2, b + 2.4 + 2, f + 2.4 + 2, (206, 194, 168))
        p.box(a - 2.4, e - 2.4, b + 2.4, f + 2.4, c)
        p.box(a - 2.4, f + 1.2, b + 2.4, f + 2.4, dk)
    for j in range(h // s):
        for i in range(w // s):
            x, y = i * s, j * s
            if (i + j) % 2:
                bar(x, y + s / 2, x + s, y + s / 2)
                bar(x + s / 2, y + s / 2, x + s / 2, y + s + s / 2)
            else:
                bar(x + s / 2, y, x + s / 2, y + s)
                bar(x + s / 2, y + s / 2, x + s + s / 2, y + s / 2)
    for x0, y0, x1, y1 in ((0, 0, 14, h), (w - 14, 0, w, h), (0, 0, w, 14), (0, h - 14, w, h)):
        p.box(x0, y0, x1, y1, c)
    for x0, y0, x1, y1 in ((13, 14, 15, h - 14), (w - 15, 14, w - 13, h - 14), (14, 13, w - 14, 15)):
        p.box(x0, y0, x1, y1, dk)
    return p.done(6)


def boards(p, w, h, n, c=WOOD, seed=7):
    r = random.Random(seed)
    for i in range(n):
        k = r.uniform(.86, 1.12)
        p.box(i * w / n, 0, (i + 1) * w / n, h, tuple(min(255, int(v * k)) for v in c))
        for _ in range(9):
            x = (i + r.random()) * w / n
            p.line([(x, 0), (x + r.uniform(-4, 4), h)], .7, tuple(int(v * k * r.uniform(.72, .95)) for v in c))
        p.box((i + 1) * w / n - 1.6, 0, (i + 1) * w / n, h, tuple(int(v * .4) for v in c))


def beast():
    """A shutter with the face of a beast, to frighten whoever comes."""
    w = h = 256
    p = Panel(w, h, WOOD)
    boards(p, w, h, 4, (104, 58, 40))
    c = 128
    p.oval(c, 134, 98, 92, BLACK)
    p.oval(c, 134, 94, 88, RED)
    for s in (-1, 1):
        for i in range(6):  # flames of hair
            p.petal(c + s * 60, 84, 78 - i * 6, 9, s * (.15 + i * .34), YELLOW if i % 2 else ORANGE)
        p.poly([(c + s * 20, 60), (c + s * 30, 14), (c + s * 46, 6), (c + s * 42, 40), (c + s * 44, 66)], WHITE)
        p.line([(c + s * 28, 52), (c + s * 42, 46)], 2, BLACK)
        p.oval(c + s * 40, 108, 27, 25, BLACK)
        p.oval(c + s * 40, 108, 24, 22, WHITE)
        p.oval(c + s * 38, 110, 15, 15, YELLOW)
        p.oval(c + s * 37, 111, 9, 9, BLACK)
        p.poly([(c + s * 8, 92), (c + s * 30, 72), (c + s * 72, 76), (c + s * 76, 86), (c + s * 34, 84)], BLACK)
        p.oval(c + s * 16, 150, 14, 11, BLACK)
        p.oval(c + s * 16, 149, 12, 9.5, ORANGE)
        p.oval(c + s * 16, 152, 5, 4, BLACK)
        for i in range(3):
            p.arc(c + s * 74, 150 + i * 15, 12, 0, 300, 4, YELLOW)
    p.oval(c, 142, 15, 16, ORANGE)
    p.poly([(c - 66, 172), (c - 40, 168), (c, 176), (c + 40, 168), (c + 66, 172), (c + 52, 206), (c + 26, 218), (c - 26, 218), (c - 52, 206)], BLACK)
    p.oval(c, 206, 24, 11, PINK)
    for i in range(-4, 5):
        p.box(c + i * 12 - 5, 173 + abs(i) * -.6, c + i * 12 + 5, 187, WHITE)
        if abs(i) < 4:
            p.box(c + i * 12 - 5, 204, c + i * 12 + 5, 214, WHITE)
    for s in (-1, 1):
        p.poly([(c + s * 46, 172), (c + s * 62, 171), (c + s * 57, 202)], WHITE)
    for x0, y0, x1, y1 in ((0, 0, w, 9), (0, h - 9, w, h), (0, 0, 9, h), (w - 9, 0, w, h)):
        p.box(x0, y0, x1, y1, WOODD)
    return p.done(8)


def taegeuk():
    w = h = 256
    p = Panel(w, h, WOOD)
    boards(p, w, h, 5, (134, 48, 36), 9)
    c, r = 128, 80
    p.oval(c, c, r + 5, r + 5, WHITE)
    p.d.pieslice([(c - r) * K, (c - r) * K, (c + r) * K, (c + r) * K], 180, 360, fill=RED)
    p.d.pieslice([(c - r) * K, (c - r) * K, (c + r) * K, (c + r) * K], 0, 180, fill=BLUE)
    p.oval(c - r / 2, c, r / 2, r / 2, RED)
    p.oval(c + r / 2, c, r / 2, r / 2, BLUE)
    return p.done(10)


def panel():
    """The solid foot of a paper door."""
    p = Panel(256, 200, JADE)
    p.box(16, 16, 240, 184, tuple(int(v * .55) for v in JADE))
    p.box(20, 20, 236, 180, GREEN)
    p.box(28, 28, 228, 172, (40, 98, 82))
    return p.done(41)


def gate(w=256, h=512):
    """A leaf of the great gate: iron plates nailed on wood."""
    p = Panel(w, h, (70, 66, 64))
    r = random.Random(11)
    for j in range(16):
        for i in range(5):
            x, y, k = (i - .5 * (j % 2)) * 51.2 + (25.6 if j % 2 else 0), j * 32, r.uniform(.72, 1.1)
            c = (int(82 * k + 16 * r.random()), int(74 * k), int(70 * k))
            p.box(x, y, x + 51.2, y + 32, (34, 30, 28))
            p.box(x + 1, y + 1, x + 50, y + 31, c)
            for dx in (6, 25, 45):
                for dy in (6, 26):
                    p.oval(x + dx, y + dy, 2.8, 2.8, (36, 32, 30))
                    p.oval(x + dx - .6, y + dy - .8, 1.8, 1.8, (136, 124, 114))
    for _ in range(70):
        x, y = r.random() * w, r.random() * h
        p.line([(x, y), (x + r.uniform(-1, 1), y + r.uniform(8, 50))], r.uniform(.6, 2), (112, 66, 44))
    return p.done(12)


def ceiling():
    p = Panel(256, 256, JADE)
    for b, c in ((0, RED), (14, WHITE), (17, GREEN), (30, WHITE)):
        p.box(b, b, 256 - b, 256 - b, c)
    p.box(33, 33, 223, 223, BLUE)
    p.flower(128, 128, 84, 12, (RED, PINK, ORANGE))
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        for d in (-.35, 0, .35):
            p.petal(128 + 78 * math.sin(a), 128 - 78 * math.cos(a), 40, 9, a + d, PALE)
    return p.done(13)


def spray(seed=14):
    """The plaster between the brackets: a pot of flowers on cream."""
    p = Panel(256, 160, (224, 208, 172))
    r = random.Random(seed)
    for i in range(7):
        a = (i - 3) * .36
        x, y = 128 + math.sin(a) * (74 + 16 * (i % 2)), 146 - math.cos(a) * (86 + 14 * (i % 2))
        p.line([(128, 146), (128 + (x - 128) * .4, 110), (x, y)], 2.4, GREEN)
        for t in (.4, .62):
            q = (128 + (x - 128) * t, 146 + (y - 146) * t)
            p.petal(*q, 24, 6, a + r.choice((-1, 1)) * .9, JADE)
        p.flower(x, y, 17 + r.random() * 5, 7, (RED if i % 2 else BLUE, PINK if i % 2 else SKY))
    return p.done(seed)


def board(text, w, h, back, ink, rim, seed, size=.62):
    """A name board, read from right to left. Drawn letters are roughened, so that they look brushed and not printed."""
    p = Panel(w, h, rim)
    for i in range(3):
        p.box(4 + i * 5, 4 + i * 5, w - 4 - i * 5, h - 4 - i * 5, (JADE, WHITE, rim)[i])
    p.box(20, 20, w - 20, h - 20, back)
    f = ImageFont.truetype(os.path.join(HERE, 'signs.ttf'), round(h * size * K))
    mask = Image.new('L', p.im.size, 0)
    d = ImageDraw.Draw(mask)
    step = (w - 48) / len(text)
    for i, ch in enumerate(reversed(text)):
        d.text(((24 + (i + .5) * step) * K, h * .5 * K), ch, font=f, fill=255, anchor='mm')
    r = random.Random(seed)
    small = Image.new('L', (w // 5, h // 5))
    small.putdata([r.randint(70, 186) for _ in range(small.width * small.height)])
    n = small.resize(mask.size, Image.BICUBIC)
    mask = ImageChops.add(mask.filter(ImageFilter.GaussianBlur(5)), n, 1, -128).point(lambda v: 255 if v > 118 else 0).filter(ImageFilter.GaussianBlur(1))
    p.im.paste(Image.new('RGB', p.im.size, ink), (0, 0), mask)
    return p.done(seed)


def banner(c, back):
    """A field flag: plain cloth with a border; the record's flags are not copied."""
    p = Panel(200, 256, back)
    p.box(0, 0, 200, 16, c)
    p.box(0, 240, 200, 256, c)
    p.box(184, 0, 200, 256, c)
    return p.done(20)


def main():
    os.makedirs(OUT, exist_ok=True)
    sheet, form, panels = Image.new('RGB', (N, N), GREEN), Image.new('RGB', (N, N * 3), (128, 128, 128)), {}
    form.paste((0, 0, 0), (0, N * 2, N, N * 3))
    wood = (112, 78, 52)
    todo = [('gate', gate()), ('lattice', lattice()), ('door', lattice(foot=.28, seed=21)), ('housedoor', lattice(foot=.2, seed=22, colour=wood)), ('housewindow', lattice(256, 256, 6, ((.04, .3), (.38, .62), (.7, .96)), 0, 23, wood)), ('fret', fret()), ('beast', beast()),
            ('beam', beam()), ('beamred', beam(JADE, seed=2)), ('taegeuk', taegeuk()), ('panel', panel()), ('ceiling', ceiling()), ('spray', spray()), ('spray2', spray(15)), ('rosette', rosette()), ('rafterend', rafterend()),
            ('hwahongmun', board('華虹門', 640, 224, WHITE, BLACK, WINE, 31)), ('janganmun', board('長安門', 512, 224, BLACK, WHITE, RED, 32)), ('pavilion', board('訪花隨柳亭', 720, 176, BLACK, WHITE, WINE, 33, .6)),
            ('flagred', banner(YELLOW, RED)), ('flagblue', banner(WHITE, BLUE)), ('flagyellow', banner(RED, YELLOW))]
    x = y = tall = 0
    for name, im in todo:
        w, h = im.width + 2 * GAP, im.height + 2 * GAP
        if x + w > N:
            x, y, tall = 0, y + tall, 0
        assert y + h <= N, name
        edge = im.resize((w, h))
        edge.paste(im, (GAP, GAP))
        sheet.paste(edge, (x, y))
        panels[name] = {'uv': [round(v / N, 6) for v in (x + GAP, y + GAP, x + GAP + im.width, y + GAP + im.height)]}
        x, tall = x + w, max(tall, h)
    sheet.save(os.path.join(OUT, 'relief-colour.webp'), quality=88, method=6)
    form.save(os.path.join(OUT, 'relief-form.webp'), quality=60, method=6)
    with open(os.path.join(OUT, 'reliefs.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'_doc': 'Written by tools/places/hwaseong/paint.py. Do not edit.', 'size': [N, N], 'slope': 1.0, 'low': 0, 'span': 0.2, 'panels': panels}, fh, indent=1)
        fh.write('\n')
    print('used to', y + tall, 'of', N)
    if len(sys.argv) > 1:
        sheet.resize((1400, 1400), Image.LANCZOS).save(sys.argv[1], quality=88)


if __name__ == '__main__':
    main()
