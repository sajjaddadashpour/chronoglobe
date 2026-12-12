#!/usr/bin/env python3
"""Consistency checks for Chronoglobe's own data: do the records agree with each other?

This reports consistency, never accuracy. It reads the generated files the site serves
(data/polities.json, data/rulers/, data/capitals/, public/data/*.json, public/atlas/) and the map
snapshots' polity names. It never edits them.

Three outcomes, as the Board review of the roadmap asked:

- contradiction: a record that cannot be true as written (it ends before it starts). Fails the run
  unless listed in tools/check/consistency-baseline.json.
- possible: may be fine, may not (a year 0; a map name the registry cannot match that year; a reign
  with no end given, under a polity that ended).
- needs a label: a legal historical state the data cannot name yet (a ruler or capital outside
  its polity's span: proclaimed before the conventional start, an office in a predecessor state, in
  exile, titular, or the record belongs to another polity; two holders of one title at once: co-rule,
  regency, an acting or interim holder, rival claimants, approximate dates), or a date that is not a
  whole year and so cannot be checked.

A missing end means open. For a polity it means ongoing ("to present"). For a ruler or capital it means
the end is not given; it is never read as ending in its start year. Years use historical numbering,
with no year 0, so -1 to 1 is one year apart.

A check that cannot see its own inputs fails closed: a missing or empty data/rulers or data/capitals
folder, a ruler or capital file without a "records" list, a map index or registry snapshot mapping that
is empty, snapshots in which no feature has a NAME, or a pinned atlas index without its "polities" and
"old_ids" mappings is an input problem, and any input problem fails the run (exit 1), baseline or not.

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
    outcome: str  # input | contradiction | possible | label-needed | report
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


ROLE_HINT = ("a label would say why: proclaimed before the conventional start, an office in a predecessor "
             "state, in exile, titular, or the record belongs to another polity")


def bad_year(v: object) -> bool:
    """A date that is given but is not a whole year (a string, a fraction)."""
    return v is not None and _int(v) is None


def years_between(a: int, b: int) -> int:
    """b - a in historical numbering, which has no year 0 (-1 is followed by 1)."""
    gap = b - a
    if a < 0 < b:
        gap -= 1
    elif b < 0 < a:
        gap += 1
    return gap


def covers(p: dict | None, year: int) -> bool:
    """Does a registry polity's span contain the year? A missing end means ongoing; an end that is
    not a whole year cannot be read, so it covers nothing (and is reported on its own)."""
    if not p or bad_year(p.get("end")):
        return False
    s, e = _int(p.get("start")), _int(p.get("end"))
    return s is not None and s <= year and (e is None or year <= e)


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _span(start, end, open_word: str = "present") -> str:
    return f"{start} to {end if end is not None else open_word}"


def check(root: Path, maps: bool = True) -> list[Finding]:
    out: list[Finding] = []
    reg = _load(root / "data" / "polities.json")
    polities = {p["id"]: p for p in reg["polities"]}

    def broken(where: str, message: str) -> None:
        out.append(Finding("input", "input", where, message, f"input:{where}:{message}"))

    def dated(where: str, key: str, name: str, start, end) -> None:
        for label, v in (("start", start), ("end", end)):
            if bad_year(v):
                out.append(Finding("bad-year", "label-needed", where,
                                   f"{name} has a {label} of {v!r}, which is not a whole year, so it cannot be checked",
                                   f"bad-year:{label}:{key}"))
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
        paths = sorted(folder.glob("*.json")) if folder.is_dir() else []
        if not paths:
            broken(f"data/{kind}/", f"data/{kind}/ is missing or holds no .json files, so none of its "
                                    "records can be checked")
        for path in paths:
            doc = _load(path)
            where = f"data/{kind}/{path.name}"
            records = doc.get("records") if isinstance(doc, dict) else None
            if not isinstance(records, list):
                broken(where, f"{where} has no \"records\" list, so its records cannot be checked")
                continue
            pid = doc.get("polity_id") or path.stem
            pol = polities.get(pid)
            for i, r in enumerate(records):
                if not isinstance(r, dict):
                    broken(where, f"{where} record {i} is not an object")
                    continue
                name = r.get("name", f"record {i}")
                key = f"{kind}:{pid}:{name}:{r.get('start')}:{r.get('end')}"
                dated(where, key, f"{name} ({kind[:-1]} of {pid})", r.get("start"), r.get("end"))
                if r.get("start") is None:
                    out.append(Finding("no-start", "label-needed", where,
                                       f"{name} ({kind[:-1]} of {pid}) has no start, so it cannot be checked",
                                       f"no-start:{key}"))
                if pol is None:
                    continue
                s, e = _int(r.get("start")), _int(r.get("end"))
                ps, pe = _int(pol.get("start")), _int(pol.get("end"))
                if s is None or ps is None or bad_year(r.get("end")) or bad_year(pol.get("end")):
                    continue  # reported as bad-year above
                ongoing = pol.get("end") is None
                if ongoing:
                    pe = 10**6
                if e is not None and e < s:
                    continue  # already a contradiction
                pspan = _span(ps, pol.get("end"))
                if e is None:
                    # The end is not given: open, never "ended the year it started".
                    if s < ps or s > pe:
                        how = "starts outside"
                    elif not ongoing:
                        out.append(Finding(
                            f"{kind[:-1]}-open-end", "possible", where,
                            f"{name} ({_span(s, None, 'end not given')}) starts inside {pid} ({pspan}) but has no "
                            f"end, so it may run past the polity's end in {pe}",
                            f"open-end:{key}"))
                        continue
                    else:
                        continue
                elif s < ps or e > pe:
                    how = "partly outside" if min(e, pe) >= max(s, ps) else "wholly outside"
                else:
                    continue
                out.append(Finding(
                    f"{kind[:-1]}-outside-polity", "label-needed", where,
                    f"{name} ({_span(s, e, 'end not given')}) {'is ' if how != 'starts outside' else ''}{how} "
                    f"{pid} ({pspan}); {ROLE_HINT}",
                    f"outside:{key}"))
            # two holders of one title at once
            by_title: dict[str, list[dict]] = {}
            if kind == "rulers":
                for r in records:
                    if isinstance(r, dict) and _int(r.get("start")) is not None and _int(r.get("end")) is not None and r.get("title"):
                        r = dict(r, start=_int(r["start"]), end=_int(r["end"]))
                        by_title.setdefault(r["title"], []).append(r)
            for title, group in by_title.items():
                group.sort(key=lambda r: (r["start"], r.get("name", "")))
                pairs = []
                for i, a in enumerate(group):
                    for b in group[i + 1:]:
                        if b["start"] > a["end"]:
                            break
                        years = years_between(max(a["start"], b["start"]), min(a["end"], b["end"]))
                        if years > 1 and a["end"] >= a["start"] and b["end"] >= b["start"]:
                            pairs.append(f"{a.get('name')} and {b.get('name')} ({years} years)")
                if pairs:
                    eg = "; ".join(pairs[:3]) + ("; ..." if len(pairs) > 3 else "")
                    out.append(Finding(
                        "reign-overlap", "label-needed", where,
                        f"{len(pairs)} {'pair' if len(pairs) == 1 else 'pairs'} of holders of '{title}' of {pid} "
                        f"overlap by more than a year (co-rule, regency, an acting or interim holder, rival "
                        f"claimants, a council with several members, approximate dates, or a parsing slip). "
                        f"For example: {eg}",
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
        if not isinstance(idx, dict) or not isinstance(idx.get("polities"), dict) \
                or not isinstance(idx.get("old_ids"), dict):
            broken("public/atlas/index.json", "public/atlas/index.json has no \"polities\" or \"old_ids\" "
                                              "mapping, so the registry/atlas comparison cannot run")
            idx = {}
        lineage_members = {m for ms in reg.get("lineages", {}).values() for m in ms}
        commit = str(idx.get("commit", ""))[:7]
        for old, new in sorted(idx.get("old_ids", {}).items()):
            p, a = polities.get(old), idx.get("polities", {}).get(new)
            if not p or not a:
                continue
            a_end = None if a.get("ongoing") else a.get("latest")  # 2026 is the atlas's placeholder for ongoing
            if (p.get("start"), p.get("end")) != (a.get("earliest"), a_end):
                slice_note = (" This registry entry is an Iran-lineage slice, so a narrower span may be on purpose."
                              if old in lineage_members else "")
                end_a = "present" if a.get("ongoing") else a.get("latest")
                out.append(Finding(
                    "source-agreement", "report", "data/polities.json",
                    f"{old}: site registry {_span(p.get('start'), p.get('end'))} (hand-curated in this repo); "
                    f"Chronoglobe Atlas {new} {a.get('earliest')} to {end_a} (pinned {commit}, sourced in the atlas)."
                    + slice_note,
                    f"source-agreement:{old}"))

    if maps:
        snaps = reg.get("snapshots")
        idx = _load(root / "public" / "data" / "index.json")
        if not isinstance(snaps, dict) or not snaps:
            broken("data/polities.json", "the registry's \"snapshots\" mapping is missing or empty, so no map "
                                         "name can be matched")
            snaps = {}
        if not isinstance(idx, list) or not idx:
            broken("public/data/index.json", "public/data/index.json lists no snapshots, so no map was read")
            idx = []
        missing: dict[str, list[int]] = {}
        named = 0
        for e in idx:
            year = e["year"]
            gj = _load(root / "public" / "data" / e["file"])
            for ft in gj.get("features", []):
                name = (ft.get("properties") or {}).get("NAME")
                if name is not None:
                    named += 1
                cands = snaps.get(name)
                if not isinstance(cands, list) or not cands:
                    continue
                if not any(covers(polities.get(c), year) for c in cands):
                    missing.setdefault(name, []).append(year)
        if idx and not named:
            broken("public/data/index.json", f"no feature in the {len(idx)} snapshots has a NAME, so no map "
                                             "name was checked")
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
    "input": "Input problems (the check cannot see data it claims to check; always fails)",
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
    for f in findings:
        if f.outcome == "input":
            print(f"INPUT PROBLEM {f.where}: {f.message}")
    print(f"consistency: {c['input']} input problems, {c['contradiction']} contradictions, {c['possible']} possible, "
          f"{c['label-needed']} to label, {c['report']} registry/atlas date differences")
    new = [f for f in findings if f.outcome == "contradiction" and f.key not in base]
    for f in new:
        print(f"NEW CONTRADICTION {f.where}: {f.message}")
    return 1 if new or c["input"] else 0


if __name__ == "__main__":
    sys.exit(main())
