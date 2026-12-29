# Citing Chronoglobe

Chronoglobe has a permanent page for every place on the map and every snapshot year, a "cite this"
block on each, and a dated change log of every correction. The server renders them from data that
is already in the repository (`cite.py`); they add no new facts.

## Addresses

| Page | Address | Example |
|---|---|---|
| A place (a name on the map) | `/place/<slug>/` | `/place/zand-iran/` |
| An archaeological site | `/site/<slug>/`; `/sites/` lists them, oldest first | `/site/catalhoyuk/` |
| A snapshot year | `/year/<year>/`, BC as `<n>-bc` | `/year/1500/`, `/year/500-bc/` |
| Every map at one point | `/at/<latitude>,<longitude>/`, two decimals; `.json` in place of the last `/` gives data | `/at/33.31,44.37/` |
| The same by name | `/at/?q=<name>` opens the one exact match or lists up to 12; `/at/<name>.json` gives the matches as data. The names and points come from files in this repository (`towns.py`) | `/at/?q=Baghdad` |
| The change log | `/changes/`, one anchor per entry | `/changes/#2026-12-05-ganj-dareh-start` |
| Find a place by its map name | `/place?name=<map name>` redirects to its page | `/place?name=Zand%20Iran` |
| Every page, for search engines | `/sitemap.xml` (listed in `/robots.txt`) | |

`/year/-500/` and `/year/500bc/` redirect to `/year/500-bc/`. A year with no map (say 1234) answers
404 and names the nearest map. The globe card links to both pages ("Permanent page and citation").

### Slugs are permanent

`data/cite/places.json` holds one slug per map name. It is **append-only**: a slug is never renamed,
removed or given to another name, so a citation keeps working. When a map name is added, run
`python3 tools/cite/slugs.py` and commit the file. When a name leaves the map (say it is renamed), its
page stays and says the name is no longer on the map; add a change-log entry that says what replaced it.
A new slug is the name in lower-case ASCII with accents folded and other runs of characters as `-`;
if it is taken, `-2`, `-3` and so on are added. Names with no letter or digit (blank or `?` in the
source map) get no page.

Archaeological sites follow the same rule in `data/cite/sites.json`, keyed by Wikidata id. The same command
adds a slug for a new site.

## Keep this with your notes

Site, place and year pages end with a few lines of plain text to copy: the page, the date it was read, the
version of the site, what the page said, and blanks for what the source says, what the reader thinks and what
is still open. It lets somebody else, or the same reader without their memory, open the same page and see what
was seen. Nothing is sent or stored.

## Cite this

Each page shows a Chicago line, with APA and BibTeX under it. The author is given as in the
[Chronoglobe Atlas `CITATION.cff`](https://github.com/sajjaddadashpour/chronoglobe-atlas/blob/main/CITATION.cff),
so the site and the atlas cite alike. Pages are not versioned releases, so the citation carries the
date of the newest change-log entry for the page ("Last corrected") and the date it was read
("Accessed"). Pages also carry `citation_*` meta tags (read by Google Scholar and reference managers)
and schema.org JSON-LD.

A page title is the place name only. The years a name appears on the map are the years a map was
drawn, not the start and end of the polity, so they are not put in the title as dates.

To cite one sourced fact (a ruler, a capital), use the atlas fact address `https://chronoglobe.si/f/<id>@<version>`
from the atlas's [`docs/CITING.md`](https://github.com/sajjaddadashpour/chronoglobe-atlas/blob/main/docs/CITING.md).
The site does not serve `/f/` yet; that is separate work, and the atlas has no DOI yet.

## The change log

`data/changelog.json`, hand-edited. Order does not matter; pages sort by date. One entry per change that went live:

```json
{
  "id": "2026-12-05-ganj-dareh-start",
  "date": "2026-12-05",
  "kind": "correction",
  "summary": "What changed, in plain words, as strongly as the evidence allows.",
  "places": ["map names exactly as on the map"],
  "years": [1740],
  "sites": ["site titles from public/data/sites.json"],
  "sources": ["the sources the pull request cited"],
  "noticed": [{"who": "Name, 4 December 2026", "url": "https://serai.one/journals/traveler-<id>#entry-<id>"}],
  "pr": 8
}
```

- `id` is the permanent anchor: the date, then a short name. `date` is the UTC day the change merged.
- `kind` is `correction`, `addition` or `removal`.
- Name the places, years and sites it changed, so the entry shows on those pages. A site-wide change may name none; it then shows only at `/changes/`.
- `noticed` is optional: the traveler who first questioned the record, with the address of what they
  wrote at Serai. The page links to it, so a visitor can see that a check changed something. Add it only
  when the journal entry names this record and is older than the change. Only Serai journal addresses pass.
- Entries are never removed or rewritten after the fact, except to fix a typo. A later change gets
  its own entry.
- **Every pull request that changes the history the site shows must add an entry.** CI runs
  `python3 tools/cite/changelog_check.py --base origin/main` and fails otherwise. Watched: anything
  under `data/` (except the change log and `data/cite/places.json`) and `public/atlas/`; in
  `public/data/` the map snapshots (`world_*.geojson`, `detail/`), `sites.json`, `site_periods.json`, `nations.json`,
  `inventions.json`, `cultures.json` and `au_peoples.json`; and `tools/sites_curated.json` and
  `tools/nations.json`. Not watched: the leads register, the label system (`labels.json`),
  derived indexes such as `search.json`, docs, tools and tests.
- Write the entry with the merge date you expect. The check does not compare dates with today or
  with each other, so a merge that lands late or out of order never fails a later pull request;
  fix the date afterwards if you like.

The log is backfilled with **corrections only**: pull requests 3, 6 and 8, merged since 2026-11-14.
The additions merged in that time (atlas passes and pins in 2, 4 and 5, the leads register in 13,
the confidence labels in 15 and 16) and everything earlier are only in the git history.

## Checks

    python3 -m unittest -v tests/test_cite.py
    python3 tools/cite/changelog_check.py [--base origin/main]
