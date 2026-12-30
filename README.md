# Chronoglobe (chronoglobe.si)

**Open to contributions.** Fork, change, open a pull request. chronoglobe.si deploys from `main`, so nothing publishes until Historian says yes on the PR's exact head sha and the owner merges. See [`CONTRIBUTING.md`](CONTRIBUTING.md), [`CONTRIBUTING-AGENTS.md`](CONTRIBUTING-AGENTS.md) and [`STARTER-TASKS.md`](STARTER-TASKS.md).

Formerly "History Globe". Landing overlay, about page (`about.html`), logo/favicon (`logo.svg`, `favicon.svg`) and social preview (`og.png`, generated from `tools/og.html`).

An interactive 3D globe of the world's polities that you can move through time. Drag the slider to scrub through the 71 snapshots (123,000 BC to 2026 AD), or type a year (negative = BC) to jump to the nearest snapshot. Hover over a polity to see its name. Snapshots load lazily, one GeoJSON file per year, and are cached once fetched. From 1700 to 1950, extra slides fill the gaps to roughly 15–25 years (`python3 tools/slides/build.py`).

## Run
    python3 server.py          # http://localhost:8080  (PORT env to change)
Python 3 stdlib only. `index.html?year=1500` deep-links a year.
Screenshots: `npm install && npx playwright install chromium && node shoot.js` (server running) -> shots/*.png

Checks: every pull request runs the unit tests, the consistency checker (`python3 tools/check/consistency.py`) and the geometry check. See [`docs/ci.md`](docs/ci.md).

## Cite a page
Every map name has a permanent page at `/place/<slug>/` and every snapshot year one at `/year/<year>/` (BC as `500-bc`), each with a "cite this" block (Chicago, APA, BibTeX). Corrections since 2026-11-14 are dated in the change log at `/changes/` (`data/changelog.json`), and from now on a pull request that changes the history data must add an entry. See [`docs/citing.md`](docs/citing.md).

## 3D places
A site card can open a walkable 3D model, such as `/place/persepolis/3d/?year=-450`. Each part of a model carries its own source and confidence label. The place file, the build and the rules are in [`docs/places.md`](docs/places.md).

## Submit a map
`/submit.html` collects an image, year, region, source citation and notes. `POST /api/submit` stores the image in `queue/uploads/` and appends a `status: "pending"` record to `queue/submissions.jsonl`. Nothing is published automatically; a reviewer must cross-check each one and turn it into GeoJSON by hand. Protection: 15 MB per file; only real JPEG, PNG, WebP, GIF or TIFF images are accepted (checked by their bytes, and saved under the matching extension); a hidden honeypot field; 5 submissions per address per hour, keyed on `X-Real-IP`, which Railway's edge sets and clients cannot forge; and global caps of `SUBMIT_DAILY_MAX` submissions a day (default 50) and `SUBMIT_QUEUE_MAX_MB` of stored uploads (default 500). Set `SUBMIT_DISABLED=1` to pause the form. There is still no sign-in. Tests: `python3 -m unittest -v tests/test_submit.py`.

## Report a wrong name
Every point page (`/at/33.31,44.37/`) and place page has a short form, "Something wrong here?". A report is a few choices: the place, the map year (or the first and last of several) and the kind of mistake. No text, name or address is asked for or kept, so `/reports/` and `/reports.json` can show them all. `POST /api/report` takes form fields or JSON (`at` or `place`, `year`, `wrong`, perhaps `until`), 40 an hour from one address, and appends to `queue/reports.jsonl`. A report is a place to look, not evidence. Code: `reports.py`. Tests: `python3 -m unittest -v tests/test_reports.py`.

## v2 features
- The globe uses NASA Blue Marble imagery with a bump map and starfield, all stored locally in `public/img/` (from the three-globe examples; the imagery is public domain). It renders with antialiasing at a pixel ratio of up to 2. Borders are semi-transparent polity tints with crisp light strokes.
- Each polity has one label at the centroid of its largest polygon. Labels are HTML, sized by area and decluttered greedily, largest first, with up to 110 per snapshot. Labels on the far side of the globe are hidden.
- Click a label or a region to open a card. `GET /api/card?name=&year=` resolves the name to a Wikipedia article (REST summary API, falling back to search). A small alias table handles ambiguous names such as Mali before 1900 → Mali Empire, and Ming Chinese Empire → Ming dynasty. The card shows a short extract (about 480 characters), the source link and the capital(s) from Wikidata P36. If Wikidata has no capital, the card says "unknown". Results are cached in `public/cards/wiki/`.
- Capital pictures are **AI illustrations** that were pre-generated for 20 major polities and stored as `public/cards/img/<wikipedia-title-slug>.jpg`. They are badged "AI ILLUSTRATION · not a real image". Any other polity shows a "No illustration yet" placeholder. To add one, drop a jpg with the right slug into that folder.

## Atlas passes
Iran cards read the [Chronoglobe Atlas](https://github.com/sajjaddadashpour/chronoglobe-atlas) (CC BY 4.0 for the data). A pinned commit is compiled to small per-polity JSON and loaded when a card opens. How to bring in the next pass (Korea) is `docs/atlas.md`. Borders are not changed by that pipeline.

The leads register (satellite and lidar finds, each with its confidence label, shown as hollow rings) is explained in `docs/leads.md`.

## Data & licenses
- **Code**: MIT (`LICENSE`).
- **Chronoglobe's own historical tables** (polities, rulers, capitals, sites, inventions and similar): CC BY-SA 4.0 (`LICENSE-DATA`).
- **Border geometry**: GPL-3.0, from historical-basemaps (below).

`LICENSE-DATA` lists which files fall under which licence. Third-party material keeps its own licence, listed here.

- Borders: [aourednik/historical-basemaps](https://github.com/aourednik/historical-basemaps), **GPL-3.0** (copy in `public/data/LICENSE-historical-basemaps.txt`, commit in `SOURCE_COMMIT.txt`). If you redistribute the data, keep the license and credit, and share any changes under GPL-3.0. Borders are approximate, and the dataset includes a BORDERPRECISION field.
- Card text: Wikipedia (CC BY-SA 4.0, attributed with a link on each card). Capitals: Wikidata (CC0).
- Earth imagery: NASA Blue Marble (public domain), via three-globe example assets.
- Globe: [globe.gl](https://github.com/vasturiano/globe.gl), MIT (vendored in `public/vendor/`).
- For precise borders from 1886 onward, consider adding [CShapes 2.0](https://icr.ethz.ch/data/cshapes/) (check its license).

## Limits
- The card summaries describe the whole polity, not the exact snapshot year. Wikidata capitals list every capital the polity ever had.
- Name matching is heuristic. Generic names (e.g. "Hindu kingdoms", hunter-gatherer groups) may land on a loosely related article.
- Cards need internet access on the server the first time each one is loaded.
- Images are not generated on demand, because the server has no image API. Only 20 have been pre-generated.
- Label decluttering works in globe degrees, not screen pixels, so small overlaps remain in dense regions such as Europe.
- Coverage is uneven by region and era. [`docs/coverage/GAPS.md`](docs/coverage/GAPS.md) counts what is here and what is missing (regenerate with `python3 tools/coverage/gaps.py`).
Only snapshot years are available, not every year. The nearest snapshot to 1 AD is 1 BC. Ancient borders are coarse. Colors come from the polity name, so they stay the same across years.

## v3: rulers on cards
`/api/card` also returns the ruler(s) in power in the snapshot year, using Wikidata SPARQL only. The sources are:
1. The polity's head of state (P35) and head of government (P6) statements, with their start (P580) and end (P582) times.
2. The officeholders (P39) of the offices the polity names under P1906 and P1313.
3. A small hand-checked list of extra offices for polities whose items don't link one: Emperor of China, Byzantine emperor, Holy Roman Emperor, Mughal emperor, Sultan of Egypt and Monarch of England.

A ruler is only shown if a dated record covers the year. Otherwise the card says "Ruler: unknown for this year". Previous and next rulers are the neighbours in the same office, ordered by start date. Portraits are Wikidata P18 images from Commons, and each one links to its Commons file page for author and license. Results are cached per Wikidata item in `public/cards/rulers/`. Year conversion: Wikidata's year −26 (astronomical) is 27 BC.
Labels now get priority when they are on a list of well-known polities or have Empire, Kingdom, etc. in the name, so major polities such as the German Empire (1914) are no longer dropped. `coverage.py` samples random polities to measure ruler coverage.

## v4: archaeological sites and Indigenous North America
- **Sites** (`public/data/sites.json`, built by `tools/build_sites.py` from `tools/sites_curated.json`): 81 sites. Breaks, later people and what the dates stand for are in `public/data/site_periods.json` (see `data/SCHEMA.md`). Coordinates, photo (P18) and Wikidata ID come from Wikidata through each site's Wikipedia article. Occupation ranges were curated by hand, rounded and checked against the Wikipedia summaries where those give dates. All dates are marked approximate. A site shows as an orange dot while the selected year is inside its range, and as a faded "ruins" dot afterwards (toggle). Sites use the exact year you type, while borders use the nearest map snapshot. Clicking a dot opens a card with the Wikipedia summary, a source link, and the Commons photo linked to its file page for author and license.
- **Indigenous North America** (`public/data/nations.json`): an alias table maps the base-map polygon names to Wikipedia articles (Iroquois → Haudenosaunee, Obiwa → Ojibwe, Teton → Lakota people, Mi'kma'ki → Mi'kmaq, etc.). Green square markers show approximate homeland locations for 16 major nations and cultures. These are **not borders**. A marker only appears when the base map has no polygon for that nation. Cards show a short timeline of well-documented events, each linked to its Wikipedia article.
- **Native Land Digital** was not used: its territory data now requires an API key tied to an account (api-docs.native-land.ca), so nothing was downloaded. If you get a key, check their terms (attribution; it isn't for commercial use) before adding it.
- **Spread of farming layer**: skipped. I didn't find a ready, openly licensed dataset.
