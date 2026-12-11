"""Checks on public/data/leads.json: every lead has a label, a free source and a coarse location."""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = json.loads((ROOT / "public" / "data" / "leads.json").read_text(encoding="utf-8"))
LABELS = {"confirmed", "debated", "unconfirmed lead"}
METHODS = {"lidar", "satellite", "corona", "drone", "ai-assisted", "survey", "other"}
REGIONS = {"Iran", "Korea", "South Asia", "Central Asia", "West Asia", "Europe", "Africa", "East Asia",
           "Southeast Asia", "Americas", "Oceania"}


class Leads(unittest.TestCase):
    def test_labels_documented(self):
        self.assertEqual(set(DOC["labels"]), LABELS)

    def test_every_entry(self):
        ids = set()
        for e in DOC["items"]:
            with self.subTest(id=e.get("id")):
                self.assertNotIn(e["id"], ids)
                ids.add(e["id"])
                self.assertIn(e["label"], LABELS)
                self.assertIn(e["region"], REGIONS)
                self.assertTrue(set(e["method"]) <= METHODS and e["method"])
                self.assertTrue(e["summary"] and e["why_label"] and e["title"])
                self.assertTrue(-90 <= e["lat"] <= 90 and -180 <= e["lng"] <= 180)
                self.assertIn(e["precision"], DOC["precision"])
                # coarse on purpose: no finer than 0.1 degree, and 0.5 degree at region precision
                step = 0.5 if e["precision"] == "region" else 0.1
                for v in (e["lat"], e["lng"]):
                    self.assertAlmostEqual(round(v / step) * step, v, places=6)
                if e["start"] is not None or e["end"] is not None:
                    self.assertIsInstance(e["start"], int)
                    self.assertIsInstance(e["end"], int)
                    self.assertLessEqual(e["start"], e["end"])
                    self.assertNotIn(0, (e["start"], e["end"]))
                self.assertTrue(e["sources"])
                for s in e["sources"]:
                    self.assertTrue(s["url"].startswith("https://"), s["url"])
                    self.assertNotIn(" ", s["url"])
                    self.assertIn(s["access"], {"open", "abstract only"})
                    self.assertTrue(s["title"] and s["publisher"] and isinstance(s["year"], int))

    def test_a_confirmed_lead_was_ground_checked(self):
        for e in DOC["items"]:
            if e["label"] == "confirmed":
                with self.subTest(id=e["id"]):
                    self.assertRegex(e["why_label"].lower(), r"excavat|survey|field|visit|ground|inspect")


if __name__ == "__main__":
    unittest.main()
