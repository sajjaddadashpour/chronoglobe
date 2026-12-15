"""Tests for tools/check/overlaps.py on tiny synthetic snapshots (no real data needed)."""

import importlib.util
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

try:
    import shapely  # noqa: F401
    HAVE_SHAPELY = True
except ImportError:  # CI installs it and must not skip; a local run without it skips these tests
    if os.environ.get("CI"):
        raise
    HAVE_SHAPELY = False

if HAVE_SHAPELY:
    spec = importlib.util.spec_from_file_location("overlaps", ROOT / "tools" / "check" / "overlaps.py")
    overlaps = importlib.util.module_from_spec(spec)
    sys.modules["overlaps"] = overlaps
    spec.loader.exec_module(overlaps)


def square(name, x0, y0, size=2.0):
    ring = [[x0, y0], [x0 + size, y0], [x0 + size, y0 + size], [x0, y0 + size], [x0, y0]]
    return {"type": "Feature", "properties": {"NAME": name}, "geometry": {"type": "Polygon", "coordinates": [ring]}}


def tree(root: Path, snapshots: dict) -> None:
    data = root / "public" / "data"
    data.mkdir(parents=True)
    index = []
    for year, feats in snapshots.items():
        f = f"world_{year}.geojson"
        index.append({"year": year, "file": f})
        (data / f).write_text(json.dumps({"features": feats}))
    (data / "index.json").write_text(json.dumps(index))


@unittest.skipUnless(HAVE_SHAPELY, "shapely is not installed")
class OverlapTests(unittest.TestCase):
    def run_check(self, snapshots, baseline=None):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            tree(root, snapshots)
            base = root / "baseline.json"
            base.write_text(json.dumps({"overlaps": baseline or []}))
            return overlaps.main(["--root", str(root), "--baseline", str(base)]), overlaps.check(root)

    def test_neighbours_that_touch_do_not_overlap(self):
        code, found = self.run_check({1900: [square("A", 0, 0), square("B", 2, 0)]})
        self.assertEqual(found, [])
        self.assertEqual(code, 0)

    def test_new_overlap_fails_the_run(self):
        code, found = self.run_check({1900: [square("A", 0, 0), square("B", 1, 0)]})
        self.assertEqual(len(found), 1)
        o = found[0]
        self.assertEqual((o.year, o.a, o.b, o.area, o.share), (1900, "A", "B", 2.0, 0.5))
        self.assertEqual(code, 1)

    def test_overlap_in_baseline_passes(self):
        code, _ = self.run_check({1900: [square("A", 0, 0), square("B", 1, 0)]},
                                 baseline=[{"key": "1900|A|B", "kind": "real dispute"}])
        self.assertEqual(code, 0)

    def test_baseline_is_per_year(self):
        code, _ = self.run_check({1900: [square("A", 0, 0), square("B", 1, 0)]},
                                 baseline=[{"key": "1800|A|B", "kind": "real dispute"}])
        self.assertEqual(code, 1)

    def test_sliver_below_threshold_is_ignored(self):
        code, found = self.run_check({1900: [square("A", 0, 0), square("B", 1.99, 0)]})
        self.assertEqual(found, [])
        self.assertEqual(code, 0)

    def test_parts_with_one_name_are_merged_not_compared(self):
        code, found = self.run_check({1900: [square("A", 0, 0), square("A", 1, 0)]})
        self.assertEqual(found, [])
        self.assertEqual(code, 0)

    def test_missing_index_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(overlaps.main(["--root", d]), 1)

    def test_listed_snapshot_missing_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            tree(root, {1900: [square("A", 0, 0)]})
            (root / "public" / "data" / "world_1900.geojson").unlink()
            self.assertEqual(overlaps.main(["--root", d]), 1)

    def test_no_named_geometry_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            tree(root, {1900: [{"type": "Feature", "properties": {"NAME": "A"}, "geometry": None}]})
            self.assertEqual(overlaps.main(["--root", d]), 1)

    def test_real_baseline_lines_have_a_kind(self):
        data = json.loads((ROOT / "tools" / "check" / "overlaps-baseline.json").read_text(encoding="utf-8"))
        self.assertTrue(data["overlaps"])
        for o in data["overlaps"]:
            self.assertTrue(o.get("kind"), o["key"])


if __name__ == "__main__":
    unittest.main()
