import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("gaps", ROOT / "tools" / "coverage" / "gaps.py")
gaps = importlib.util.module_from_spec(spec)
sys.modules["gaps"] = gaps
spec.loader.exec_module(gaps)


class RegionTests(unittest.TestCase):
    def test_landmarks(self):
        cases = {
            "Iran": [(48.26, 32.19), (51.4, 35.7), (59.6, 36.3), (46.3, 38.08), (60.86, 29.5)],
            "West Asia": [(46.1, 30.96), (44.42, 32.54), (50.5, 26.0), (49.87, 40.4), (32.5, 37.9), (44.2, 15.35)],
            "Korea": [(126.98, 37.57), (129.07, 35.18)],
            "South Asia": [(77.2, 28.6), (62.2, 34.3), (67.0, 24.9)],
            "Central Asia": [(58.4, 38.4), (66.96, 39.65), (76.9, 43.25)],
            "Africa": [(38.73, 14.12), (31.2, 30.0), (3.05, 36.75), (45.3, 2.0)],
            "Europe": [(2.35, 48.85), (25.2, 42.7), (12.5, 41.9)],
        }
        for region, points in cases.items():
            for lon, lat in points:
                with self.subTest(region=region, point=(lon, lat)):
                    self.assertEqual(gaps.region_of(lon, lat), region)

    def test_committed_audit_is_current(self):
        a = gaps.audit(ROOT)
        md = (ROOT / "docs" / "coverage" / "GAPS.md").read_text(encoding="utf-8")
        self.assertEqual(md, gaps.markdown(a), "run python3 tools/coverage/gaps.py")

    def test_every_polity_placed_once(self):
        a = gaps.audit(ROOT)
        reg = json.loads((ROOT / "data" / "polities.json").read_text(encoding="utf-8"))
        self.assertEqual(len(a["polities"]), len(reg["polities"]))
        self.assertEqual(sum(r["polities"] for r in a["by_region"]), len(reg["polities"]))
        self.assertEqual(a["regions_in_order"][:3], ["Iran", "Korea", "South Asia"])


class FlagAndPrefixTests(unittest.TestCase):
    def test_chimor_is_one_state_moche_stays_flagged(self):
        self.assertFalse(gaps.not_a_single_state("am-chimu", "Chimú culture"))
        self.assertTrue(gaps.not_a_single_state("am-moche", "Moche culture"))
        self.assertTrue(gaps.not_a_single_state("x-indus", "Indus civilisation"))

    def test_afghanistan_ids_never_fall_back_to_africa(self):
        for pid in gaps.AFGHANISTAN:
            with self.subTest(pid=pid):
                self.assertEqual(gaps.place(pid, set(), {})[0], "South Asia")
        self.assertEqual(gaps.place("af-benin", set(), {})[0], "Africa")


if __name__ == "__main__":
    unittest.main()
