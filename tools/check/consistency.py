#!/usr/bin/env python3
"""Consistency checks for Chronoglobe's own data: do the records agree with each other?

This reports consistency, never accuracy. It reads the generated files the site serves
(data/polities.json, data/rulers/, data/capitals/, public/data/*.json, public/atlas/) and the map
snapshots' polity names. It never edits them.

Three outcomes, as the Board review of the roadmap asked:

- contradiction: a record that cannot be true as written (it ends before it starts). Fails the run
  unless listed in tools/check/consistency-baseline.json.
- possible: may be fine, may not (a year 0; a map name the registry cannot match that year).
- needs a label: a legal historical state the data cannot name yet (a ruler or capital outside
  its polity's span: a founder before the conventional start, a king in exile, a titular ruler;
  two holders of one title at once: co-rule, regency, rival claimants).

And one report: where this site's registry and the pinned Chronoglobe Atlas give a polity different
dates, both are shown with where they come from, so a disagreement is never picked silently.

Chronoglobe's records give one start and one end, with no stated range, so every date here is a point
interval. When the site reads its dates from Chronoglobe Atlas, the atlas checker
(chronoglobe-atlas: python3 -m verify.consistency) applies its ranges and labels.

Usage:
    python3 tools/check/consistency.py                  # summary; exit 1 on a new contradiction
    python3 tools/check/consistency.py --report r.md    # also write the full Markdown report
    python3 tools/check/consistency.py --no-maps        # skip reading the snapshot GeoJSON
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASELINE = Path(__file__).resolve().parent / "consistency-baseline.json"


@dataclass
class Finding:
    check: str
    outcome: str  # contradiction | possible | label-needed | report
    where: str
    message: str
    key: str


def _int(v: object) -> int | None:
    if isinstance(v, bool):
        return None
    if isinstance(v, int):
        return v
    if isinstance(v, float) and v.is_integer():
        return int(v)
    return None


def covers(p: dict | None, year: int) -> bool:
    """Does a registry polity's span contain the year? A missing end means ongoing."""
    if not p:
        return False
    s, e = _int(p.get("start")), _int(p.get("end"))
    return s is not None and s <= year and (e is None or year <= e)


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _span(start, end) -> str:
    return f"{start} to {end if end is not None else 'unknown'}"


def check(root: Path, maps: bool = True) -> list[Finding]:
    out: list[Finding] = []
    reg = _load(root / "data" / "polities.json")
    polities = {p["id"]: p for p in reg["polities"]}

    def dated(where: str, key: str, name: str, start, end) -> None:
        s, e = _int(start), _int(end)
        if s is not None and e is not None and e < s:
            out.append(Finding("start-after-end", "contradiction", where,
                               f"{name} ends before it starts ({s} to {e})", f"start-after-end:{key}"))
        if s == 0 or e == 0:
            out.append(Finding("year-zero", "possible", where,
                               f"{name} uses year 0; Chronoglobe counts BC as negative years with no year 0, "
                               "so check whether 1 BC (-1) or AD 1 is meant", f"year-zero:{key}"))

    for pid, p in polities.items():
        dated("data/polities.json", f"polity:{pid}", f"polity {pid}", p.get("start"), p.get("end"))

    for kind in ("rulers", "capitals"):
        folder = root / "data" / kind
        for path in sorted(folder.glob("*.json")):
            doc = _load(path)
            pid = doc.get("polity_id") or path.stem
            pol = polities.get(pid)
            records = doc.get("records") or []
            where = f"data/{kind}/{path.name}"
            for i, r in enumerate(records):
                name = r.get("name", f"record {i}")
                key = f"{kind}:{pid}:{name}:{r.get('start')}:{r.get('end')}"
                dated(where, key, f"{name} ({kind[:-1]} of {pid})", r.get("start"), r.get("end"))
                if pol is None:
                    continue
                s, e = _int(r.get("start")), _int(r.get("end"))
                ps, pe = _int(pol.get("start")), _int(pol.get("end"))
                if s is None or ps is None:
                    continue
                if pe is None:
                    pe = 10**6  # ongoing polity
                e_eff = e if e is not None else s
                if e_eff < s:
                    continue  # already a contradiction
                if s < ps or e_eff > pe:
                    overlap = min(e_eff, pe) - max(s, ps)
                    how = "partly outside" if overlap >= 0 else "wholly outside"
                    out.append(Finding(
                        f"{kind[:-1]}-outside-polity", "label-needed", where,
                        f"{name} ({_span(s, e)}) is {how} {pid} ({_span(ps, pol.get('end'))}); a role label "
                        "(founder before the start, in exile, titular) would say why",
                        f"outside:{key}"))
            # two holders of one title at once
            by_title: dict[str, list[dict]] = {}
            if kind == "rulers":
                for r in records:
                    if _int(r.get("start")) is not None and _int(r.get("end")) is not None and r.get("title"):
                        by_title.setdefault(r["title"], []).append(r)
            for title, group in by_title.items():
                group.sort(key=lambda r: (r["start"], r.get("name", "")))
                pairs = []
                for i, a in enumerate(group):
                    for b in group[i + 1:]:
                        if b["start"] > a["end"]:
                            break
                        years = min(a["end"], b["end"]) - max(a["start"], b["start"])
                        if years > 1 and a["end"] >= a["start"] and b["end"] >= b["start"]:
                            pairs.append(f"{a.get('name')} and {b.get('name')} ({years} years)")
                if pairs:
                    eg = "; ".join(pairs[:3]) + ("; ..." if len(pairs) > 3 else "")
                    out.append(Finding(
                        "reign-overlap", "label-needed", where,
                        f"{len(pairs)} pairs of holders of '{title}' of {pid} overlap by more than a year "
                        f"(co-rule, regency, rival claimants or a council with several members, or a parsing "
                        f"slip). For example: {eg}",
                        f"overlap:{pid}:{title}"))

    sites = _load(root / "public" / "data" / "sites.json")
    sites = sites.get("sites", sites) if isinstance(sites, dict) else sites
    for s in sites:
        dated("public/data/sites.json", f"site:{s.get('qid') or s.get('title')}", f"site {s.get('title')}",
              s.get("start"), s.get("end"))

    inv = _load(root / "public" / "data" / "inventions.json")
    for it in inv.get("items", []):
        t = it.get("title")
        dated("public/data/inventions.json", f"invention:{t}", f"invention {t}", it.get("year"), it.get("to"))
        frm, yr = _int(it.get("from")), _int(it.get("year"))
        if frm is not None and yr is not None and frm > yr:
            out.append(Finding("start-after-end", "contradiction", "public/data/inventions.json",
                               f"invention {t}: earliest evidence 'from' {frm} is after 'year' {yr}",
                               f"start-after-end:invention-from:{t}"))

    cultures = _load(root / "public" / "data" / "cultures.json")
    for ft in cultures.get("features", []):
        pr = ft.get("properties", {})
        dated("public/data/cultures.json", f"culture:{pr.get('NAME')}", f"cultural zone {pr.get('NAME')}",
              pr.get("from"), pr.get("to"))

    # The site's registry and the pinned Chronoglobe Atlas, side by side.
    atlas_index = root / "public" / "atlas" / "index.json"
    if atlas_index.is_file():
        idx = _load(atlas_index)
        lineage_members = {m for ms in reg.get("lineages", {}).values() for m in ms}
        commit = str(idx.get("commit", ""))[:7]
        for old, new in sorted(idx.get("old_ids", {}).items()):
            p, a = polities.get(old), idx.get("polities", {}).get(new)
            if not p or not a:
                continue
            if (p.get("start"), p.get("end")) != (a.get("earliest"), a.get("latest")):
                slice_note = (" This registry entry is an Iran-lineage slice, so a narrower span may be on purpose."
                              if old in lineage_members else "")
                end_a = "present" if a.get("ongoing") else a.get("latest")
                out.append(Finding(
                    "source-agreement", "report", "data/polities.json",
                    f"{old}: site registry {p.get('start')} to {p.get('end')} (hand-curated in this repo); "
                    f"Chronoglobe Atlas {new} {a.get('earliest')} to {end_a} (pinned {commit}, sourced in the atlas)."
                    + slice_note,
                    f"source-agreement:{old}"))

    if maps:
        snaps = reg.get("snapshots", {})
        idx = _load(root / "public" / "data" / "index.json")
        missing: dict[str, list[int]] = {}
        for e in idx:
            year = e["year"]
            gj = _load(root / "public" / "data" / e["file"])
            for ft in gj.get("features", []):
                name = (ft.get("properties") or {}).get("NAME")
                cands = snaps.get(name)
                if not isinstance(cands, list) or not cands:
                    continue
                if not any(covers(polities.get(c), year) for c in cands):
                    missing.setdefault(name, []).append(year)
        for name, years in sorted(missing.items()):
            ys = sorted(set(years))
            out.append(Finding(
                "map-registry", "possible", "data/polities.json (snapshots)",
                f"the map draws '{name}' in {', '.join(map(str, ys))}, but none of its registry polities "
                f"({', '.join(snaps[name])}) covers that year, so its card falls back to Wikipedia",
                f"map-registry:{name}"))
    return out


def load_baseline(path: Path) -> set[str]:
    if not path.is_file():
        return set()
    return {c["key"] for c in _load(path).get("contradictions", [])}


TITLES = {
    "contradiction": "Contradictions (a record that cannot be true as written)",
    "possible": "Possible problems",
    "label-needed": "Needs a label (legal states the data cannot name yet)",
    "report": "Site registry and Chronoglobe Atlas give different dates",
}


def markdown(findings: list[Finding], baseline: set[str]) -> str:
    lines = ["# Chronoglobe consistency report", "",
             "Generated by `python3 tools/check/consistency.py`. It reports whether records agree with each",
             "other, never whether they are accurate.", "", "| Outcome | Count |", "|---|---:|"]
    for k, t in TITLES.items():
        lines.append(f"| {t.split(' (')[0]} | {sum(1 for f in findings if f.outcome == k)} |")
    for k, t in TITLES.items():
        items = [f for f in findings if f.outcome == k]
        lines += ["", f"## {t}", ""]
        if not items:
            lines.append("None.")
        for f in items:
            known = " (known, in baseline)" if k == "contradiction" and f.key in baseline else ""
            lines.append(f"- `{f.where}`: {f.message}{known}")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Chronoglobe consistency checks (consistency, never accuracy)")
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--baseline", type=Path, default=BASELINE)
    ap.add_argument("--report", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--no-maps", action="store_true", help="skip reading the snapshot GeoJSON files")
    a = ap.parse_args(argv)
    findings = check(a.root.resolve(), maps=not a.no_maps)
    base = load_baseline(a.baseline)
    if a.report:
        a.report.write_text(markdown(findings, base), encoding="utf-8")
    if a.json:
        a.json.write_text(json.dumps([asdict(f) for f in findings], indent=1, ensure_ascii=False) + "\n",
                          encoding="utf-8")
    c = {k: sum(1 for f in findings if f.outcome == k) for k in TITLES}
    print(f"consistency: {c['contradiction']} contradictions, {c['possible']} possible, "
          f"{c['label-needed']} to label, {c['report']} registry/atlas date differences")
    new = [f for f in findings if f.outcome == "contradiction" and f.key not in base]
    for f in new:
        print(f"NEW CONTRADICTION {f.where}: {f.message}")
    return 1 if new else 0


if __name__ == "__main__":
    sys.exit(main())
