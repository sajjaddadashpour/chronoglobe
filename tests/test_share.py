"""Tests for the pictures and words that X, WhatsApp and the like show for a shared page (docs/share-pictures.md).
Run: python3 -m unittest -v tests/test_share.py (stdlib only, no network)."""
import html
import os
import re
import struct
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import cite  # noqa: E402
import places3d  # noqa: E402


def tags(page):
    return {k: html.unescape(v) for k, v in re.findall(r'<meta (?:property|name)="((?:og|twitter):[^"]+)" content="([^"]*)">', page.split('<body')[0])}


def file_of(address):
    m = re.fullmatch(re.escape(cite.SITE) + r'/([\w./-]+)\?v=[0-9a-f]{8}', address)
    return os.path.join(ROOT, 'public', m.group(1)) if m else None


def jpeg_size(path):
    with open(path, 'rb') as fh:
        b = fh.read()
    i = 2
    while b[i] == 0xff:
        if b[i + 1] in (0xc0, 0xc1, 0xc2):
            h, w = struct.unpack_from('>HH', b, i + 5)
            return w, h
        i += 2 + struct.unpack_from('>H', b, i + 2)[0]


class Share(unittest.TestCase):
    def check(self, page, title):
        t = tags(page)
        self.assertEqual(t['twitter:card'], 'summary_large_image')
        self.assertEqual(t['og:title'], title)
        self.assertTrue(t['og:description'] and t['og:image:alt'])
        self.assertNotIn('og:url', t)                       # it would drop ?year= from a shared link
        self.assertEqual(page.count('property="og:image"'), 1)
        path = file_of(t['og:image'])
        self.assertTrue(path and os.path.isfile(path), t['og:image'])
        return path

    def test_every_3d_place_has_a_preview(self):
        for p in places3d.INDEX:
            path = self.check(places3d.page(p['slug']), f'Walk through {p["site"]} in 3D')
            self.assertIn(p['slug'], path)                  # its own picture: the large one, or else the one from the main page

    def test_every_year_has_a_preview(self):
        for y in cite.YEARS:
            self.check(cite.year_page(y), f'The world in {cite.fmt_year(y)}')

    def test_share_pictures_have_the_right_size(self):
        d = os.path.join(ROOT, 'public', 'img', 'share')
        known = {f'place-{s}.jpg' for s in places3d.SLUGS} | {f'year-{cite.year_slug(y)}.jpg' for y in cite.YEARS}
        for f in os.listdir(d):
            self.assertIn(f, known, 'belongs to no page')
            self.assertEqual(jpeg_size(os.path.join(d, f)), (1200, 630), f)
            self.assertLess(os.path.getsize(os.path.join(d, f)), 400_000, f)

    def test_a_missing_picture_falls_back(self):
        self.assertIn('/img/places/persepolis.webp?v=', cite.share_picture('img/share/nothing.jpg', 'img/places/persepolis.webp'))
        self.assertIn('/og.png?v=', cite.share_picture('img/share/nothing.jpg'))


if __name__ == '__main__':
    unittest.main()
