"""Tests for tools/check/consistency.py on a tiny synthetic tree (no real data needed)."""

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("consistency", ROOT / "tools" / "check" / "consistency.py")
consistency = importlib.util.module_from_spec(spec)
sys.modules["consistency"] = consistency
spec.loader.exec_module(consistency)


def tree(root: Path, rulers=None, capitals=None, sites=None, snapshots=None, maps=None, polity_end=200) -> None:
    (root / "data" / "rulers").mkdir(parents=True)
    (root / "data" / "capitals").mkdir(parents=True)
    (root / "public" / "data").mkdir(parents=True)
    reg = {"polities": [{"id": "p", "label": "P", "start": 100, "end": polity_end, "sources": []}],
           "snapshots": snapshots or {}, "lineages": {}}
    (root / "data" / "polities.json").write_text(json.dumps(reg))
    (root / "data" / "rulers" / "p.json").write_text(json.dumps({"polity_id": "p", "records": rulers or []}))
    (root / "data" / "capitals" / "p.json").write_text(json.dumps({"polity_id": "p", "records": capitals or []}))
    (root / "public" / "data" / "sites.json").write_text(json.dumps(sites or []))
    (root / "public" / "data" / "inventions.json").write_text(json.dumps({"items": []}))
    (root / "public" / "data" / "cultures.json").write_text(json.dumps({"features": []}))
    index = []
    for year, names in (maps or {}).items():
        f = f"world_{year}.geojson"
        index.append({"year": year, "file": f})
        feats = [{"type": "Feature", "properties": {"NAME": n}, "geometry": None} for n in names]
        (root / "public" / "data" / f).write_text(json.dumps({"features": feats}))
    (root / "public" / "data" / "index.json").write_text(json.dumps(index))


def ruler(name, start, end, title="King"):
    return {"name": name, "title": title, "start": start, "end": end}


class Consistency(unittest.TestCase):
    def run_check(self, **kw):
        with tempfile.TemporaryDirectory() as d:
            tree(Path(d), **kw)
            return consistency.check(Path(d))

    def test_ongoing_polity_with_later_ruler_capital_and_map_year(self):
        f = self.run_check(polity_end=None, rulers=[ruler("now", 2020, 2030)],
                           capitals=[{"name": "c", "start": 100, "end": 3000}],
                           snapshots={"P": ["p"]}, maps={3000: ["P"]})
        self.assertEqual(f, [])

    def test_ongoing_polity_prints_present(self):
        f = self.run_check(polity_end=None, rulers=[ruler("early", 50, 120)])
        self.assertIn("(100 to present)", f[0].message)

    def test_end_of_zero_is_flagged_once_as_year_zero(self):
        f = self.run_check(rulers=[ruler("z", -5, 0)])
        self.assertIn(("year-zero", "possible"), [(x.check, x.outcome) for x in f])
        self.assertNotIn("contradiction", [x.outcome for x in f])

    def test_open_ruler_end_is_not_read_as_ended(self):
        f = self.run_check(rulers=[ruler("open", 150, None)])
        self.assertEqual([(x.check, x.outcome) for x in f], [("ruler-open-end", "possible")])
        self.assertEqual(self.run_check(polity_end=None, rulers=[ruler("open", 150, None)]), [])

    def test_open_ruler_end_starting_outside_needs_a_label(self):
        f = self.run_check(rulers=[ruler("late", 250, None)])
        self.assertEqual([(x.check, x.outcome) for x in f], [("ruler-outside-polity", "label-needed")])

    def test_non_integer_end_is_a_finding_not_ongoing(self):
        f = self.run_check(polity_end="1990", snapshots={"P": ["p"]}, maps={150: ["P"]})
        checks = [(x.check, x.outcome) for x in f]
        self.assertIn(("bad-year", "label-needed"), checks)
        self.assertIn(("map-registry", "possible"), checks)
        f = self.run_check(rulers=[ruler("r", 150, 160.5)])
        self.assertEqual([(x.check, x.outcome) for x in f], [("bad-year", "label-needed")])

    def test_overlap_across_era_boundary_has_no_year_zero(self):
        f = self.run_check(polity_end=None, rulers=[ruler("a", -2, 1), ruler("b", -1, 3)])
        self.assertEqual([x for x in f if x.check == "reign-overlap"], [])

    def test_one_overlapping_pair_reads_pair(self):
        f = self.run_check(rulers=[ruler("a", 110, 150), ruler("b", 120, 160)])
        self.assertIn("1 pair of holders", f[0].message)

    def test_clean_tree_has_no_findings(self):
        self.assertEqual(self.run_check(rulers=[ruler("a", 110, 150), ruler("b", 150, 190)]), [])

    def test_planted_contradiction(self):
        f = self.run_check(rulers=[ruler("broken", 180, 150)])
        self.assertEqual([x.outcome for x in f], ["contradiction"])

    def test_ruler_outside_polity_needs_a_label(self):
        f = self.run_check(rulers=[ruler("exile", 210, 230)])
        self.assertEqual([(x.check, x.outcome) for x in f], [("ruler-outside-polity", "label-needed")])
        self.assertIn("wholly outside", f[0].message)

    def test_capital_partly_outside_needs_a_label(self):
        f = self.run_check(capitals=[{"name": "Old seat", "start": 90, "end": 120}])
        self.assertEqual([(x.check, x.outcome) for x in f], [("capital-outside-polity", "label-needed")])

    def test_overlap_grouped_and_one_year_handover_ignored(self):
        f = self.run_check(rulers=[ruler("a", 110, 150), ruler("b", 150, 170), ruler("c", 160, 190)])
        self.assertEqual(len(f), 1)
        self.assertEqual(f[0].check, "reign-overlap")
        self.assertIn("b and c (10 years)", f[0].message)

    def test_year_zero_is_possible(self):
        f = self.run_check(sites=[{"title": "S", "qid": "Q1", "start": -50, "end": 0}])
        self.assertEqual([(x.check, x.outcome) for x in f], [("year-zero", "possible")])

    def test_map_name_the_registry_cannot_match(self):
        f = self.run_check(snapshots={"Pland": ["p"]}, maps={150: ["Pland"], 300: ["Pland"]})
        self.assertEqual([(x.check, x.outcome) for x in f], [("map-registry", "possible")])
        self.assertIn("300", f[0].message)
        self.assertNotIn("150", f[0].message)

    def test_baseline_known_passes_new_fails(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            tree(root, rulers=[ruler("broken", 180, 150)])
            empty = root / "empty.json"
            empty.write_text(json.dumps({"contradictions": []}))
            self.assertEqual(consistency.main(["--root", d, "--baseline", str(empty)]), 1)
            key = consistency.check(root)[0].key
            known = root / "known.json"
            known.write_text(json.dumps({"contradictions": [{"key": key}]}))
            self.assertEqual(consistency.main(["--root", d, "--baseline", str(known)]), 0)

    def test_repository_has_no_new_contradictions(self):
        self.assertEqual(consistency.main(["--root", str(ROOT)]), 0)


if __name__ == "__main__":
    unittest.main()
