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

## Site periods (`public/data/site_periods.json`)
`sites.json` gives each archaeological site one start and one end. This file, keyed by Wikidata id, holds what
those two years cannot say. A site may have `periods`, `dates_from` or both.

Each period has `kind`, `from`, `to`, `text` (one or two plain sentences) and `sources` (`title`, `url`, and
`opened`, the day somebody read it).

- `empty`: the sources agree that nobody lived there. Inside the main dates. The marker goes dim.
- `disputed`: the sources disagree, or one source weighs a break against something else. Inside the main dates.
- `sporadic`: people came now and then after the main dates. The marker is dotted.
- `later`: people lived there after the main dates. `from` and `to` may be `null` when the source gives no year.

Two fields are optional. `still: true` on a `later` period without an end says that people live there today.
`label` replaces the first words when they do not fit, such as "Nobody hunted here" for a buffalo jump.

`dates_from` has `text` and `sources`: what the two main years stand for, such as a kingdom, a building or a
radiocarbon model. Draw the shorter break when sources differ, and say so in the text. Open every source you list.
`position_from` has `text` and `sources` too. A site needs it only when its point on the globe is not Wikidata's: it
follows the numbers on the site page, in place of "from Wikidata".
Check the file with `python3 tools/check/site_periods.py`. A change needs an entry in `data/changelog.json`.
