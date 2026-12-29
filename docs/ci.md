# Checks on every pull request

`.github/workflows/checks.yml` runs on every pull request and on `main`. `main` deploys to
chronoglobe.si, so these checks see a change before it can go live. They do not replace Historian's
review of sources; they catch records that disagree with each other.

| Check | Command | Fails when |
|---|---|---|
| Unit tests | `python3 -m unittest discover -s tests` | a test fails |
| Consistency | `python3 tools/check/consistency.py --report consistency-report.md` | a contradiction appears that is not in `tools/check/consistency-baseline.json` |
| Border overlaps | `python3 tools/check/overlaps.py --report overlaps-report.md` (needs `shapely`) | two differently named shapes in one snapshot share more than 0.05 square degrees and the pair is not in `tools/check/overlaps-baseline.json` |
| Border returns | `python3 tools/check/returns.py` | land goes back to an earlier name and the line is not in `tools/check/returns-baseline.json` |
| Anchors | `python3 tools/check/anchors.py` | a place in `tools/check/anchors.json` shows a holder that its source rules out, and the year is not listed under `known_wrong`; or a listed year reads right |
| Confidence labels | `python3 tools/labels/report.py --markdown labels-report.md` | a record carries a confidence value with no rule in `public/data/labels.json`, or an atlas chunk's labels are stale (see `docs/labels.md`) |
| Change log | `python3 tools/cite/changelog_check.py --base origin/main` | a pull request changes the history data (borders, records, sites, atlas; not leads, labels or docs) without adding a dated entry to `data/changelog.json`, removes an entry or a permanent page address, or a map name has no address (see `docs/citing.md`) |
| 3D places | in the unit tests, `tests/test_places.py` (see `docs/places.md`) | a part has no source, its label is higher than its evidence allows, a model is older than its place file, or the guided path is blocked |
| Main page | `node tools/qa/main_page.cjs` (needs Chrome, see `docs/main-page.md`) | at phone or computer size, parts of the page overlap, its foot takes too much of the screen, or a tap does not reach a 3D place |
| Geometry | `node tools/qa/geom_check.cjs` (needs `d3-geo`) | a shape covers more than a hemisphere, or a cultural zone leaves the Americas |

## Consistency outcomes

The checker reports consistency, never accuracy.

- **Contradiction:** a record that cannot be true as written, such as a ruler who ends before they
  start. The six known ones (starter task C01) are in the baseline, so they are reported without
  failing the run. Fix a record, then remove its line from the baseline. Never add a line just to
  make a run pass.
- **Possible:** may be fine, may not. A year 0 (Chronoglobe counts BC as negative years with no
  year 0), a map name whose registry polities do not cover a snapshot year, so its card falls
  back to Wikipedia, or a reign with no end given under a polity that has ended.
- **Needs a label:** a legal historical state the data cannot name yet. A ruler or capital outside
  its polity's span (proclaimed before the conventional start, an office in a predecessor state, in
  exile, titular, or the record belongs to another polity), or two holders of one title at once
  (co-rule, regency, an acting or interim holder, rival claimants, a council, approximate dates).
  Overlaps are grouped by polity and title. A date that is not a whole year is listed here too,
  because it cannot be checked.
- **Registry and atlas differ:** where this site's hand-curated registry and the pinned Chronoglobe
  Atlas give a polity different dates, both are shown. Iran-lineage slices may differ on purpose.

A missing end is open: for a polity it means ongoing ("to present"), for a ruler or capital it means
the end is not given. Neither is ever read as an end. Years have no year 0, so -1 to 1 is one year
apart.

Chronoglobe's own records give one start and one end, so every date here is a point. Ranges,
confidence labels and per-reading sources live in Chronoglobe Atlas, whose own checker
(`python3 -m verify.consistency` there) reads dates as intervals.

## Border overlaps

Every pair of differently named shapes in one snapshot is compared. An overlap can be a mistake (a
stale shape left on top of the state that absorbed it, a sliver where neighbours were digitised
separately) or a legal state the map cannot label yet (a real dispute, a fuzzy frontier zone, a
smaller polity drawn inside a wider grouping). Each baseline line says which it is believed to be.
Fix a shape, then remove its line; the run lists baseline lines it no longer sees. Never add a line
just to make a run pass. Areas are square degrees, for ranking only.

## Not yet checked

A contested label on overlapping polities, borders over open sea, and a capital inside its
polity's border that year. These need capital coordinates and a land mask, which the data does not
have yet. `tools/qa/ci-geometry.yml` was an earlier, inactive copy of the geometry job;
`tools/qa/served_check.sh` and the browser checks need a running server and stay local.
