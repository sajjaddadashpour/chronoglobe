"""Checks on public/data/leads.json: every lead has a label, a free source and a coarse location."""

import json
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = json.loads((ROOT / "public" / "data" / "leads.json").read_text(encoding="utf-8"))
LABELS = {"confirmed", "debated", "unconfirmed lead", "retracted claim"}
INDEX = (ROOT / "public" / "index.html").read_text(encoding="utf-8")
ABOUT = (ROOT / "public" / "about.html").read_text(encoding="utf-8")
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

    def test_known_before_and_mapping_checked(self):
        for e in DOC["items"]:
            with self.subTest(id=e["id"]):
                self.assertIsInstance(e["known_before"], bool)
                self.assertIsInstance(e["mapping_checked"], bool)
                if e["label"] == "unconfirmed lead":
                    # a lead is a new find, never a recorded site, and nothing about it is ground-checked
                    self.assertFalse(e["known_before"])
                    self.assertFalse(e["mapping_checked"])
                if e["label"] == "confirmed" and not e["known_before"]:
                    self.assertTrue(e["mapping_checked"])

    def test_checked_mapping_text_does_not_deny_a_ground_check(self):
        denial = r"no (new )?ground check|not (separately )?(ground|field)[- ]checked|no field (check|validation)"
        for e in DOC["items"]:
            if e["mapping_checked"]:
                with self.subTest(id=e["id"]):
                    self.assertNotRegex(e["why_label"].lower(), denial)

    def test_retracted_claim_cites_the_retraction(self):
        for e in DOC["items"]:
            if e["label"] == "retracted claim":
                with self.subTest(id=e["id"]):
                    self.assertTrue(any("retract" in s["title"].lower() for s in e["sources"]))
                    self.assertIn("retract", e["why_label"].lower())

    def test_dates_history_and_checker(self):
        for e in DOC["items"]:
            with self.subTest(id=e["id"]):
                date.fromisoformat(e["checked"])
                self.assertTrue(e["checked_by"])
                self.assertIn(e["found"], {s["year"] for s in e["sources"]})
                self.assertTrue(e["history"])
                for h in e["history"]:
                    date.fromisoformat(h["date"])
                    self.assertIn(h["label"], LABELS)
                    self.assertTrue(h["by"] and h["note"])
                self.assertEqual([h["date"] for h in e["history"]], sorted(h["date"] for h in e["history"]))
                self.assertEqual(e["history"][-1]["label"], e["label"])

    def test_legend_shows_every_ring(self):
        legend = ABOUT[ABOUT.index('id="marks"'):ABOUT.index("</ul>", ABOUT.index('id="marks"'))]
        for cls, label in (("confirmed", "confirmed"), ("debated", "debated"), ("unconfirmed", "unconfirmed lead"),
                           ("retracted", "retracted claim")):
            self.assertIn(f'class="mk lead {cls}"', legend)
            self.assertIn(label, legend)
            self.assertIn(f".mk.lead.{cls} .dot" if cls != "confirmed" else ".mk.lead .dot", INDEX)
            self.assertIn(f".mk.lead.{cls} .dot" if cls != "confirmed" else ".mk.lead .dot", ABOUT)


if __name__ == "__main__":
    unittest.main()
