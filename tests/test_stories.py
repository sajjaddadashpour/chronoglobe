"""The Stories: every claim is labelled and sourced, and every file a story needs is there."""
import json
import unittest
from pathlib import Path

PUBLIC = Path(__file__).resolve().parents[1] / "public"
LABELS = {x["name"] for x in json.loads((PUBLIC / "data/labels.json").read_text())["labels"]}
DATA = json.loads((PUBLIC / "data/stories.json").read_text())
EVENTS = {e["id"]: e for e in json.loads((PUBLIC / "data/earth-history.json").read_text())["events"]}


class Stories(unittest.TestCase):
    def test_claims_have_a_label_and_a_source(self):
        used = set()
        for story in DATA["stories"]:
            for claim in story["claims"]:
                with self.subTest(story=story["id"], claim=claim["text"]):
                    if claim["label"] == "drawn":
                        self.assertTrue(claim["why"])
                    else:
                        self.assertIn(claim["label"], LABELS)
                        self.assertTrue(claim["sources"])
                    if claim["label"] == "debated":
                        self.assertTrue(claim["why"])
                    used.update(claim["sources"])
        self.assertEqual(used, set(DATA["sources"]))
        for source in DATA["sources"].values():
            self.assertTrue(source["name"] and source["opened"] and source["url"].startswith("https://"))

    def test_confirmed_never_rests_on_wikipedia(self):
        for story in DATA["stories"]:
            for claim in story["claims"]:
                if claim["label"] == "confirmed":
                    self.assertFalse(all("wikipedia.org" in DATA["sources"][s]["url"] for s in claim["sources"]))

    def test_story_and_tour_point_at_each_other(self):
        plates = {e["plate"]: e["id"] for e in EVENTS.values() if e.get("plate")}
        self.assertEqual(plates, {s["id"]: s["earth"] for s in DATA["stories"] if "earth" in s})
        for story in DATA["stories"]:  # a story belongs to the tour, or leads into a 3D place
            self.assertNotEqual("earth" in story, "enter" in story)
            if "enter" in story:
                self.assertRegex(story["enter"], r"^/place/[a-z-]+/3d/")

    def test_files_and_timeline(self):
        scripts = json.loads((PUBLIC.parent / "tools/stories/scripts.json").read_text())
        for story in DATA["stories"]:
            folder = PUBLIC / "stories" / story["id"]
            for name in ("story.mjs", "words.json", "film-wide.mp4", "film-tall.mp4", "poster.jpg", "poster-tall.jpg"):
                self.assertTrue((folder / name).is_file(), f"{story['id']}/{name}")
            words, last = json.loads((folder / "words.json").read_text()), 0
            for line in words["lines"]:
                self.assertTrue(last <= line["start"] < line["end"] <= words["duration"])
                last = line["end"]
            self.assertEqual(words["light"], sorted(words["light"]))
            self.assertEqual([x["text"] for x in words["lines"]], [x["text"] for x in scripts[story["id"]]["lines"]])


if __name__ == "__main__":
    unittest.main()
