# Checks on every pull request

`.github/workflows/checks.yml` runs on every pull request and on `main`. `main` deploys to
chronoglobe.si, so these checks see a change before it can go live. They do not replace Historian's
review of sources; they catch records that disagree with each other.

| Check | Command | Fails when |
|---|---|---|
| Unit tests | `python3 -m unittest discover -s tests` | a test fails |
| Consistency | `python3 tools/check/consistency.py --report consistency-report.md` | a contradiction appears that is not in `tools/check/consistency-baseline.json` |
| Geometry | `node tools/qa/geom_check.cjs` (needs `d3-geo`) | a shape covers more than a hemisphere, or a cultural zone leaves the Americas |

## Consistency outcomes

The checker reports consistency, never accuracy.

- **Contradiction:** a record that cannot be true as written, such as a ruler who ends before they
  start. The six known ones (starter task C01) are in the baseline, so they are reported without
  failing the run. Fix a record, then remove its line from the baseline. Never add a line just to
  make a run pass.
- **Possible:** may be fine, may not. A year 0 (Chronoglobe counts BC as negative years with no
  year 0), or a map name whose registry polities do not cover a snapshot year, so its card falls
  back to Wikipedia.
- **Needs a label:** a legal historical state the data cannot name yet. A ruler or capital outside
  its polity's span (a founder before the conventional start, a king in exile, a titular ruler), or
  two holders of one title at once (co-rule, regency, rival claimants, a council). Grouped by polity
  and title.
- **Registry and atlas differ:** where this site's hand-curated registry and the pinned Chronoglobe
  Atlas give a polity different dates, both are shown. Iran-lineage slices may differ on purpose.

Chronoglobe's own records give one start and one end, so every date here is a point. Ranges,
confidence labels and per-reading sources live in Chronoglobe Atlas, whose own checker
(`python3 -m verify.consistency` there) reads dates as intervals.

## Not yet checked

Overlapping polities without a contested label, borders over open sea, and a capital inside its
polity's border that year. These need capital coordinates and a land mask, which the data does not
have yet. `tools/qa/ci-geometry.yml` was an earlier, inactive copy of the geometry job;
`tools/qa/served_check.sh` and the browser checks need a running server and stay local.
