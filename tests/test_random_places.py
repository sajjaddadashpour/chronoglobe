"""The places drawn by chance (tools/check/random_places.py) still read as they did when they were judged."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools' / 'check'))
import random_places  # noqa: E402


class RandomPlaces(unittest.TestCase):
    def test_each_verdict_is_about_the_map_as_it_is(self):
        places = json.loads(random_places.FILE.read_text(encoding='utf-8'))['places']
        self.assertEqual([], random_places.problems(places))

    def test_the_same_word_draws_the_same_places(self):
        places = json.loads(random_places.FILE.read_text(encoding='utf-8'))['places']
        self.assertEqual([(p['lat'], p['lon'], p['year']) for p in places], random_places.draw(48, '2026-12-27'))
