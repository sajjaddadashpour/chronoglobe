# Chronoglobe data layer (rulers & capitals)

Everything here is plain, versioned JSON, rebuilt by scripts; nothing is hand-edited except `polities.json`.

| File | What | Written by |
|---|---|---|
| `polities.json` | Registry: one entry per polity/dynasty (`id`, `label`, `start`, `end`, `article`, `sources[]`, optional `capitals_manual[]`, `capital_articles[]`), plus `snapshots` (historical-basemaps `NAME` -> polity ids or `lineage:<id>`) and `lineages` (ordered successions, e.g. Iran). | hand-curated |
| `rulers/<polity_id>.json` | `{schema, polity_id, label, records[]}` | `tools/build_rulers.py` |
| `capitals/<polity_id>.json` | same envelope, capital records | `tools/build_rulers.py` |
| `portraits.json` | ruler article URL -> `{src, commons_url, file, artist, license}`; images in `public/portraits/` | `tools/build_media.py` |
| `descriptions.json` | polity id -> `{text, source_url, source_name}` (Wikipedia summary, CC BY-SA) | `tools/build_media.py` |

## Ruler record
`{polity_id, name, title, start, end, article, source_url, source_name, confidence, wikidata?}`
Years are integers, BC negative (no year 0 handling beyond source). `end: null` = still in office / unknown.

## Capital record
`{name, start, end, source_url, source_name, confidence}`

## Confidence values
These say where a record came from (its provenance). The public confidence label a visitor sees (confirmed, debated, unconfirmed lead, retracted claim, or not yet checked) is assigned from them by `labels.py` and `public/data/labels.json`; today every record below is **not yet checked**. See `docs/labels.md`.

- `structured` - Wikidata P39 (position held) with P580/P582 qualifiers.
- `parsed-list` - parsed from a Wikipedia list table (page given in `source_url`).
- `parsed-infobox` - parsed from the polity article's infobox "Capital" row.
- `curated-verified` - entered in `polities.json`; the build keeps it only if the cited Wikipedia article contains the start and end years (it drops it otherwise and logs `! not verified`).

## Rules
- Never invent: every record carries a source URL that the build fetched.
- New source or dataset = new `sources[]` entry (new type in the builder), never edits to built files.
- Raw downloads are cached in `tools/.cache/` (gitignored) so rebuilds are reproducible offline.
- The server (`rulers_db.py`) only reads these files; if no polity matches, the card falls back to live Wikidata and says so.
- Where `public/atlas/` has a polity for the same map name and year, that pinned Chronoglobe Atlas chunk supersedes these files. See `docs/atlas.md`. Borders are not part of that swap.

Rebuild: `python3 tools/build_rulers.py [ids...] && python3 tools/build_media.py [ids...]`; audit: `python3 tools/audit_rulers.py`.

## Earth history (public/data/earth-history.json)

Hand-authored format 1. Each event has a permanent id used by ?earth=id, title,
place, story, source_name, source_url, accessed (edition consulted), and confidence
(public label key unchecked until independently checked). The source applies to
the entire slide. Each view is a rounded modern regional camera target [lat, lng]
or null for a wide view. Never use it as a findspot or historic coastline.

older and younger are positive years ago as reported, independent of map years.
For age_type approximate, equal endpoints mean one estimate. For minimum,
repeat the lower bound and display "at least". Sort by descending midpoint
for navigation only. Overlapping intervals do not establish a sequence.
