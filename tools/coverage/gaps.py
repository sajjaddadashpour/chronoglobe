#!/usr/bin/env python3
"""Gap audit: what Chronoglobe covers, and what it is missing, by region and era.

Writes docs/coverage/GAPS.md and docs/coverage/gaps.json from the files the site serves. It measures
this repository's coverage, not history: a region with few polities here may simply be one the data
has not reached yet. Regions are listed in the order Sajjad set for growing the data: Iran, Korea,
South Asia, then the rest.

How a polity gets a region, in this order:
1. set by hand in BY_HAND, each with its reason;
2. a member of the Iran lineage is Iran (Rashidun, Umayyad and Abbasid entries there are Iran slices,
   each counted once);
3. the id prefix sea-, ca-, kr- or in- (Southeast Asia, Central Asia, Korea, South Asia); ca- ids
   include the steppe peoples, so the Central Asia row means Central Asia and the steppe;
4. the area-weighted centre of all its map polygons, over every snapshot year inside its span,
   placed with coarse outlines and boxes (below), so an empire lands where most of its drawn area lies;
5. the other id prefixes (eu-, af-, am-; af- is Africa except the Afghanistan ids in AFGHANISTAN), and
   otherwise "not placed". The boxes are rough on purpose; borderlands such as
Afghanistan land in South Asia and the Caucasus in West Asia.

Usage: python3 tools/coverage/gaps.py [--check]   (--check fails if the committed files are stale)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "coverage"

REGIONS = [
    "Iran", "Korea", "South Asia", "Central Asia", "West Asia", "Europe", "Africa",
    "East Asia", "Southeast Asia", "North Asia", "Americas", "Oceania", "Not placed",
]
ERAS = [
    ("before 3000 BC", -10**7, -3000), ("3000-1000 BC", -3000, -1000), ("1000 BC-AD 1", -1000, 1),
    ("1-500", 1, 500), ("500-1000", 500, 1000), ("1000-1500", 1000, 1500), ("1500-1700", 1500, 1700),
    ("1700-1800", 1700, 1800), ("1800-1900", 1800, 1900), ("1900-2026", 1900, 2027),
]
# Set by hand where the map gives no answer or a misleading one; each with its reason.
BY_HAND = {
    "c-burma": ("Southeast Asia", "Burma, drawn mostly inside the South Asia box"),
    "burma-konbaung": ("Southeast Asia", "Burma, drawn mostly inside the South Asia box"),
    "burma-toungoo": ("Southeast Asia", "Burma, drawn mostly inside the South Asia box"),
    "in-mrauk-u": ("Southeast Asia", "Arakan; its in- id would say South Asia"),
    "ca-tibetan-empire": ("East Asia", "Tibet; its ca- id would say Central Asia"),
    "ca-zhangzhung": ("East Asia", "Tibet; its ca- id would say Central Asia"),
    "tibet-ganden": ("East Asia", "Tibet, drawn mostly inside the South Asia box"),
    "ca-saffarid": ("Iran", "Sistan; its ca- id would say Central Asia"),
    "france-republic": ("Europe", "drawn area is mostly its colonial empire in Africa"),
    "denmark-monarchy": ("Europe", "drawn area is mostly Greenland"),
    "bukhara": ("Central Asia", "drawn under the shared 'central Asian khanates' shape"),
    "c-malta": ("Europe", "island south of the Europe box"),
    "c-sierra-leone": ("Africa", "not drawn on any snapshot"),
    "israel-and-judah": ("West Asia", "not drawn on any snapshot"),
}
STRONG_PREFIX = {"sea": "Southeast Asia", "ca": "Central Asia", "kr": "Korea", "in": "South Asia"}
PREFIX = dict(STRONG_PREFIX, eu="Europe", af="Africa", am="Americas")
# Two registry entries that look like one empire; both are kept and shown so the duplicate is not hidden.
POSSIBLE_DUPLICATES = [("ca-khwarazm", "khwarazmian")]
# af- is used for Afghanistan as well as Africa. These Afghanistan ids never fall back to Africa.
AFGHANISTAN = {"af-durrani", "af-emirate"}
NOT_A_STATE = re.compile(r"civili[sz]ation|culture|\bperiod\b|city-states", re.I)
# Labelled as a culture, but one kingdom with a remembered line of rulers, so a missing ruler list is a
# real gap. Moche keeps the flag: whether it was one polity or two is debated.
ONE_STATE = {
    "am-chimu": "Chimor, one kingdom whose rulers run from Taycanamo to Minchançaman until the Inca conquest c. 1470, per Rowe 1948",
}


def not_a_single_state(pid: str, label: str) -> bool:
    return pid not in ONE_STATE and bool(NOT_A_STATE.search(label))


def place(pid: str, iran: set, weight: dict) -> tuple[str, str]:
    """Region and how it was chosen, in the order given in the module notes."""
    prefix = pid.split("-")[0]
    if pid in BY_HAND:
        return BY_HAND[pid][0], "by hand: " + BY_HAND[pid][1]
    if pid in iran:
        return "Iran", "Iran lineage"
    if prefix in STRONG_PREFIX:
        return STRONG_PREFIX[prefix], "id prefix"
    if weight.get(pid, [0])[0] > 0:
        w = weight[pid]
        return region_of(w[1] / w[0], w[2] / w[0]), "map polygons"
    if pid in AFGHANISTAN:
        return "South Asia", "id prefix (af- here means Afghanistan)"
    region = PREFIX.get(prefix, "Not placed")
    return region, "id prefix" if region != "Not placed" else "none"


def in_iran(lon: float, lat: float) -> bool:
    """Rough outline of Iran's present territory: Zagros edge in the west, Gulf coast in the south,
    Turkmen border in the north-east. Keeps Mesopotamia, the Gulf states and Turkmenistan out."""
    if not (25 <= lat <= 40 and lon <= 61.7):
        return False
    west = 44.5 if lat >= 35 else 46 + (35 - lat) * 0.4 if lat >= 30 else 48.5
    south = 27.5 - (lon - 50) * 0.25 if 50 <= lon < 57 else 25 if lon >= 57 else 28.5
    north = 40 if lon < 48 else 37.6 if lon >= 56 else 38.0 if lon >= 53 else 40 - (lon - 48) * 0.4
    return west <= lon and south <= lat <= north


def in_africa(lon: float, lat: float) -> bool:
    """Africa west of the Red Sea line (Suez to Bab el-Mandeb), so Ethiopia is Africa and Yemen is not."""
    if not (-20 <= lon <= 52 and -36 <= lat < 37.5):
        return False
    if lat < 12:
        return True
    if lat >= 30:  # Mediterranean coast: Egypt and Libya, or the Maghreb, not Anatolia
        return (lon < 34 and lat < 33.5) or lon < 11.5
    return lon < 32.5 + (30 - lat) * 0.617


def region_of(lon: float, lat: float) -> str:
    if in_iran(lon, lat):
        return "Iran"
    if 124 <= lon <= 131 and 33 <= lat <= 43.5:
        return "Korea"
    if lon < -30:
        return "Americas"
    if 60 <= lon <= 97 and 5 <= lat < 37:
        return "South Asia"
    if 50 <= lon <= 90 and 37 <= lat < 55:
        return "Central Asia"
    if in_africa(lon, lat):
        return "Africa"
    if (26.5 if lat >= 40 else 25) <= lon <= 63 and 12 <= lat < 43:
        return "West Asia"
    if -25 <= lon <= 60 and 36 <= lat <= 72:
        return "Europe"
    if 60 <= lon <= 180 and lat >= 55:
        return "North Asia"
    if 92 <= lon <= 155 and -11 <= lat < 22:
        return "Southeast Asia"
    if 73 <= lon <= 150 and 18 <= lat < 55:
        return "East Asia"
    if lon >= 110 or lon <= -150:
        return "Oceania"
    return "Not placed"


def _ring_area_centroid(ring):
    a = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(ring, ring[1:]):
        f = x0 * y1 - x1 * y0
        a += f
        cx += (x0 + x1) * f
        cy += (y0 + y1) * f
    if abs(a) < 1e-12:
        xs = [p[0] for p in ring]
        ys = [p[1] for p in ring]
        return 0.0, (sum(xs) / len(xs), sum(ys) / len(ys))
    return abs(a) / 2, (cx / (3 * a), cy / (3 * a))


def polygon_parts(geom):
    """(area, centroid) for each outer ring of a Polygon or MultiPolygon."""
    if not geom:
        return []
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]] if geom["type"] == "Polygon" else []
    return [_ring_area_centroid([p[:2] for p in poly[0]]) for poly in polys if poly and len(poly[0]) >= 3]


def overlaps(span_lo, span_hi, lo, hi) -> bool:
    end = span_hi if span_hi is not None else 10**6
    return span_lo < hi and end >= lo


def audit(root: Path) -> dict:
    reg = json.loads((root / "data" / "polities.json").read_text(encoding="utf-8"))
    polities = {p["id"]: p for p in reg["polities"]}
    lineages = reg.get("lineages", {})
    iran = set(lineages.get("iran", []))
    snaps = reg.get("snapshots", {})
    index = json.loads((root / "public" / "data" / "index.json").read_text(encoding="utf-8"))

    def resolve(name, year):
        cands = snaps.get(name)
        if isinstance(cands, str) and cands.startswith("lineage:"):
            members = [polities[m] for m in lineages.get(cands[8:], []) if m in polities]
            hits = [m for m in members if m["start"] <= year and (m.get("end") is None or year <= m["end"])]
            return [max(hits, key=lambda m: m["start"])["id"]] if hits else []
        if isinstance(cands, list):
            return [c for c in cands if c in polities and polities[c]["start"] <= year
                    and (polities[c].get("end") is None or year <= polities[c]["end"])]
        return []

    weight: dict[str, list] = {}  # id -> [sum of area, sum of area*lon, sum of area*lat]
    for e in index:
        year = e["year"]
        gj = json.loads((root / "public" / "data" / e["file"]).read_text(encoding="utf-8"))
        for ft in gj.get("features", []):
            name = (ft.get("properties") or {}).get("NAME")
            if not name:
                continue
            parts = polygon_parts(ft.get("geometry"))
            for pid in resolve(name, year):
                w = weight.setdefault(pid, [0.0, 0.0, 0.0])
                for area, (x, y) in parts:
                    w[0] += area
                    w[1] += area * x
                    w[2] += area * y

    atlas_ids = set()
    ai = root / "public" / "atlas" / "index.json"
    if ai.is_file():
        atlas_ids = set(json.loads(ai.read_text(encoding="utf-8")).get("old_ids", {}))

    def empty(kind, pid):
        f = root / "data" / kind / f"{pid}.json"
        if not f.is_file():
            return True
        return not json.loads(f.read_text(encoding="utf-8")).get("records")

    rows = []
    for pid, p in polities.items():
        region, how = place(pid, iran, weight)
        rows.append({
            "id": pid, "label": p.get("label", pid), "region": region,
            "not_a_single_state": not_a_single_state(pid, p.get("label", "")), "placed_by": how, "start": p.get("start"), "end": p.get("end"),
            "no_sources": not p.get("sources"), "rulers_empty": empty("rulers", pid),
            "capitals_empty": empty("capitals", pid), "atlas": pid in atlas_ids,
        })

    sites = json.loads((root / "public" / "data" / "sites.json").read_text(encoding="utf-8"))
    sites = sites.get("sites", sites) if isinstance(sites, dict) else sites
    inv = json.loads((root / "public" / "data" / "inventions.json").read_text(encoding="utf-8")).get("items", [])

    def point_rows(items, start_key):
        out = []
        for it in items:
            if it.get("lat") is None or it.get("lng") is None:
                continue
            out.append({"region": region_of(it["lng"], it["lat"]), "start": it.get(start_key)})
        return out

    site_rows = point_rows(sites, "start")
    inv_rows = point_rows(inv, "year")

    by_region = []
    for r in REGIONS:
        ps = [x for x in rows if x["region"] == r]
        by_region.append({
            "region": r, "polities": len(ps),
            "no_sources": sum(x["no_sources"] for x in ps),
            "rulers_empty": sum(x["rulers_empty"] for x in ps),
            "capitals_empty": sum(x["capitals_empty"] for x in ps),
            "atlas": sum(x["atlas"] for x in ps),
            "sites": sum(1 for s in site_rows if s["region"] == r),
            "inventions": sum(1 for s in inv_rows if s["region"] == r),
        })

    grid = []
    for r in REGIONS:
        cells = []
        for label, lo, hi in ERAS:
            ps = [x for x in rows if x["region"] == r and x["start"] is not None and overlaps(x["start"], x["end"], lo, hi)]
            cells.append({
                "era": label, "polities": len(ps), "no_sources": sum(x["no_sources"] for x in ps),
                "rulers_empty": sum(x["rulers_empty"] for x in ps),
                "sites": sum(1 for s in site_rows if s["region"] == r and s["start"] is not None and lo <= s["start"] < hi),
            })
        grid.append({"region": r, "eras": cells})

    years = [e["year"] for e in index]
    snap_eras = [{"era": label, "snapshots": sum(1 for y in years if lo <= y < hi)} for label, lo, hi in ERAS]
    gaps = sorted(((b - a, a, b) for a, b in zip(years, years[1:])), reverse=True)[:8]

    return {
        "generated_from": "data/polities.json, data/rulers, data/capitals, public/data (snapshots, sites, inventions), public/atlas/index.json",
        "regions_in_order": REGIONS, "eras": [e[0] for e in ERAS],
        "by_region": by_region, "by_region_and_era": grid, "snapshots_by_era": snap_eras,
        "largest_snapshot_gaps": [{"from": a, "to": b, "years": n} for n, a, b in gaps],
        "possible_duplicates": [list(pair) for pair in POSSIBLE_DUPLICATES
                                if all(x in polities for x in pair)],
        "polities": sorted(rows, key=lambda x: (REGIONS.index(x["region"]), x["id"])),
    }


def yr(y: int) -> str:
    return f"{-y} BC" if y < 0 else f"AD {y}"


def markdown(a: dict) -> str:
    total = sum(r["polities"] for r in a["by_region"])
    L = [
        "# Chronoglobe gap audit",
        "",
        "Generated by `python3 tools/coverage/gaps.py`. Do not edit by hand.",
        "",
        "This measures what this repository holds, not what history holds. A thin cell means the data has",
        "not reached it yet. Regions follow the order set for growing the data: Iran, Korea, South Asia,",
        "then the rest. How each polity was placed is in `gaps.json` (`placed_by`); the region boxes are",
        "coarse, and the method is at the top of `tools/coverage/gaps.py`.",
        "",
        "Region notes: Afghanistan (Durrani Empire, Emirate, the modern state) counts under South Asia and",
        "the Caucasus under West Asia; both are borderland choices. Central Asia includes the steppe peoples.",
        "Tibet and Burma are set by hand to East Asia and Southeast Asia. Iran-lineage slices of larger",
        "empires (Rashidun, Umayyad, Abbasid) are counted once each, under Iran.",
        "",
        f"{total} polities in `data/polities.json`.",
        "",
        "## By region",
        "",
        "| Region | Polities | No source | No rulers | No capitals | From Chronoglobe Atlas | Sites | Inventions |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in a["by_region"]:
        L.append(f"| {r['region']} | {r['polities']} | {r['no_sources']} | {r['rulers_empty']} | "
                 f"{r['capitals_empty']} | {r['atlas']} | {r['sites']} | {r['inventions']} |")
    L += ["", "- **No source:** the registry entry has an empty `sources` list, so no ruler list was built from it.",
          "- **No rulers / No capitals:** the generated file has no records.",
          "- **From Chronoglobe Atlas:** cards for this polity read the pinned atlas (sourced, with confidence labels).",
          "- **Sites / Inventions:** markers on the globe whose coordinates fall in the region. 0 means no",
          "  marker in this data yet, not none in history.",
          "", "## Polities by region and era", "",
          "Each cell: polities active in that era / of those, with no source. A polity counts in every era its span touches.",
          "", "| Region | " + " | ".join(a["eras"]) + " |", "|---|" + "---:|" * len(a["eras"])]
    for row in a["by_region_and_era"]:
        L.append(f"| {row['region']} | " + " | ".join(
            f"{c['polities']} / {c['no_sources']}" if c["polities"] else "0" for c in row["eras"]) + " |")
    L += ["", "## Archaeological sites by region and era (by start date)", "",
          "| Region | " + " | ".join(a["eras"]) + " |", "|---|" + "---:|" * len(a["eras"])]
    for row in a["by_region_and_era"]:
        L.append(f"| {row['region']} | " + " | ".join(str(c["sites"]) for c in row["eras"]) + " |")
    L += ["", "0 means no site in this data yet, not none in history.",
          "", "## Polities with no source, by region", "",
          "These cards fall back to Wikipedia and have no ruler list. Fixing them is the most direct way to",
          "close a gap.", ""]
    for r in a["regions_in_order"]:
        ps = [x for x in a["polities"] if x["region"] == r and x["no_sources"]]
        if ps:
            L.append(f"- **{r} ({len(ps)}):** " + "; ".join(
                f"{x['label']} (`{x['id']}`{', not a single state' if x['not_a_single_state'] else ''})"
                for x in ps))
    L += ["", "Entries marked \"not a single state\" are a civilisation, culture, period or group of city-states,",
          "so a missing ruler list there is not a missing line of kings.",
          "The flag reads the label, with exceptions made by hand: "
          + "; ".join(f"`{k}` ({v})" for k, v in sorted(ONE_STATE.items())) + "."]
    if a["possible_duplicates"]:
        L += ["", "## Possible duplicates", "",
              "These registry entries look like the same polity. Both are counted above, so the audit shows",
              "the duplicate rather than hiding it.", ""]
        by_id = {x["id"]: x for x in a["polities"]}
        for pair in a["possible_duplicates"]:
            L.append("- " + " and ".join(
                f"{by_id[i]['label']} (`{i}`, {by_id[i]['start']} to {by_id[i]['end']}, {by_id[i]['region']})"
                for i in pair))
    L += ["", "## Map snapshots by era", "", "| Era | Snapshots |", "|---|---:|"]
    for s in a["snapshots_by_era"]:
        L.append(f"| {s['era']} | {s['snapshots']} |")
    L += ["", "Largest jumps between snapshots:", ""]
    for g in a["largest_snapshot_gaps"]:
        L.append(f"- {yr(g['from'])} to {yr(g['to'])}: {g['years']:,} years with no map")
    return "\n".join(L) + "\n"


def to_json(a: dict) -> str:
    """One line per row, so a data change shows as a small diff."""
    def rows(items):
        return "[\n" + ",\n".join("  " + json.dumps(x, ensure_ascii=False) for x in items) + "\n ]"
    parts = [f" {json.dumps(k)}: " + (rows(v) if isinstance(v, list) and v and isinstance(v[0], dict)
                                       else json.dumps(v, ensure_ascii=False)) for k, v in a.items()]
    return "{\n" + ",\n".join(parts) + "\n}\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Chronoglobe gap audit by region and era")
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--check", action="store_true", help="fail if docs/coverage is out of date")
    args = ap.parse_args(argv)
    a = audit(args.root.resolve())
    md = markdown(a)
    js = to_json(a)
    out = args.root.resolve() / "docs" / "coverage"
    if args.check:
        same = (out / "GAPS.md").is_file() and (out / "GAPS.md").read_text(encoding="utf-8") == md \
            and (out / "gaps.json").read_text(encoding="utf-8") == js
        print("gap audit up to date" if same else "gap audit is stale: run python3 tools/coverage/gaps.py")
        return 0 if same else 1
    out.mkdir(parents=True, exist_ok=True)
    (out / "GAPS.md").write_text(md, encoding="utf-8")
    (out / "gaps.json").write_text(js, encoding="utf-8")
    print(f"wrote {out / 'GAPS.md'} and gaps.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
