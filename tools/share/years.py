#!/usr/bin/env python3
"""Draws the picture that X, WhatsApp and the like show when somebody shares a year page: public/img/share/year-<year>.jpg.

    python3 tools/share/years.py            # every year
    python3 tools/share/years.py 500-bc 1500

The whole world on one flat map, so that no part of it is the front. The shapes come from public/data/world_*.geojson and
the colours are worked out as on the globe (hue() in public/index.html). Needs Pillow. The fonts are the Liberation ones.
Run it again for the years whose borders changed. See docs/share-pictures.md.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import cite  # noqa: E402

W, H, UP = 1200, 630, 2            # drawn at twice the size, then made smaller, so that lines are smooth
TOP, BOTTOM = 83.0, -57.0          # Antarctica has no names on any map
PX = W * UP / 360                  # points of the picture for one degree
MAP_H = int((TOP - BOTTOM) * PX)
OUT = os.path.join(ROOT, 'public', 'img', 'share')
FONTS = os.environ.get('FONTS', '/usr/share/fonts/truetype/liberation')


def hue(name):
    """The same sum as hue() in public/index.html, which counts UTF-16 units."""
    h, units = 0, (name or '?').encode('utf-16-le')
    for lo, hi in zip(units[::2], units[1::2]):
        h = (h * 31 + lo + 256 * hi) % 360
    return h


def paint(p):
    """Fill of one shape, as (hue, saturation, lightness, how strong). The globe tints a little less, because it is lit and large."""
    if p.get('CULTURE'):
        return 40, 70, 69, .16
    if p.get('DISPUTED'):
        return 0, 0, 72, .34
    return (hue(p['NAME']), 70, 55, .46) if p.get('NAME') else None


def rings(geometry):
    if not geometry:
        return
    for poly in [geometry['coordinates']] if geometry['type'] == 'Polygon' else geometry['coordinates']:
        yield [[((x + 180) * PX, (TOP - y) * PX) for x, y, *_ in ring] for ring in poly]


def earth():
    im = Image.open(os.path.join(ROOT, 'public', 'img', 'earth-blue-marble.jpg')).convert('RGB')
    w, h = im.size
    return im.resize((W * UP, MAP_H), Image.LANCZOS, box=(0, (90 - TOP) / 180 * h, w, (90 - BOTTOM) / 180 * h))


def draw(year, base):
    file = next(x['file'] for x in json.load(open(os.path.join(ROOT, 'public', 'data', 'index.json'), encoding='utf-8')) if x['year'] == year)
    shapes = json.load(open(os.path.join(ROOT, 'public', 'data', file), encoding='utf-8'))['features']
    im = base.copy()
    lines = Image.new('L', im.size, 0)
    pen = ImageDraw.Draw(lines)
    for f in shapes:
        look = paint(f['properties'])
        if not look:
            continue
        mask = Image.new('L', im.size, 0)
        fill = ImageDraw.Draw(mask)
        for poly in rings(f.get('geometry')):
            fill.polygon(poly[0], fill=int(255 * look[3]))
            for hole in poly[1:]:
                fill.polygon(hole, fill=0)
            for ring in poly:
                pen.line(ring + ring[:1], fill=170, width=UP)
        im.paste(Image.new('RGB', im.size, f'hsl({look[0]},{look[1]}%,{look[2]}%)'), (0, 0), mask)
    im.paste(Image.new('RGB', im.size, '#fff4d6'), (0, 0), lines)
    card = Image.new('RGB', (W * UP, H * UP), '#05070d')
    card.paste(im, (0, 0))
    d = ImageDraw.Draw(card)
    d.line([(0, MAP_H), (W * UP, MAP_H)], fill='#e8c27a', width=UP * 2)
    font = lambda name, size: ImageFont.truetype(os.path.join(FONTS, f'Liberation{name}.ttf'), size * UP)  # noqa: E731
    mid = (MAP_H + H * UP) // 2
    d.text((40 * UP, mid), f'The world in {cite.fmt_year(year)}', font=font('Serif-Regular', 66), fill='#f3dfb0', anchor='lm')
    d.text(((W - 40) * UP, mid - 18 * UP), 'Chronoglobe', font=font('Serif-Regular', 34), fill='#e8c27a', anchor='rm')
    d.text(((W - 40) * UP, mid + 20 * UP), 'Borders are approximate', font=font('Sans-Regular', 21), fill='#b9b09a', anchor='rm')
    return card.resize((W, H), Image.LANCZOS)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    want = [cite.parse_year_slug(a) for a in sys.argv[1:]] or cite.YEARS
    base = earth()
    for y in want:
        draw(y, base).save(os.path.join(OUT, f'year-{cite.year_slug(y)}.jpg'), quality=80, optimize=True, progressive=True)
    print(len(want), 'pictures')
