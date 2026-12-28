# One confidence label system

Every state, ruler, capital, archaeological site, invention, cultural zone and lead that Chronoglobe
shows carries exactly one public confidence label. The labels, what they mean and the rules that
assign them live in one file, `public/data/labels.json`. The server (`labels.py`), the atlas build
(`tools/atlas/build.py`) and the page all read that file, so there is one vocabulary and one place
to change it.

## The labels

| Label | Meaning |
|---|---|
| confirmed | A scholarly or primary source that we opened supports this, and specialists do not dispute it. |
| debated | Published, but specialists or sources disagree about it. Every reading is kept, each with its sources. |
| unconfirmed lead | Not independently checked yet: a find seen only in imagery, maps or a model, or a figure known only from later tradition. |
| retracted claim | Published, then withdrawn by its publisher. Kept so the withdrawal is on record. |
| not yet checked | We have not yet read a scholarly or primary source for this. It comes from Wikipedia or Wikidata, so we do not give it a label we cannot stand behind. |

The first four are the labels the leads register already uses (`docs/leads.md`), with the same
meanings. **Not yet checked** is the honest answer when the evidence we hold does not settle a
label. It is never a guess in either direction: a record moves out of it only when someone reads a
source that supports another label and records that source.

Each label also carries a **basis** (where the record comes from, or the atlas's own detailed
label) and, where it helps, a **why** line. An atlas date that was worked out rather than read off a
source also says `dates: estimated` or `dates: reconstructed`. That is about the date, not about
whether the thing existed.

## How a record gets its label

### Chronoglobe Atlas records (Iran and Korea today)

The atlas keeps its own six labels (`attested`, `scholarly-consensus`, `estimate`, `reconstructed`,
`contested`, `legendary`). They stay as the basis. The public label follows from that label and
from the sources the record cites:

| Atlas label | Public label |
|---|---|
| contested | debated |
| legendary | unconfirmed lead (known only from later tradition) |
| attested, scholarly-consensus, estimate, reconstructed | confirmed, **if** at least one cited source counts as a checking source; otherwise not yet checked |
| any of those four, with alternative readings recorded | debated (the build already marks such a record contested) |

A source counts as a checking source when its atlas note says `Consulted: yes` and its tier is
scholarly, primary, reference or translation. A Wikipedia cross-check, a news report, a source we
did not open, or one we saw only as a landing page, an abstract or a search snippet
(`Consulted: yes - via web search result text`) does not count. A tier counts when it is one of
those words exactly, or that word followed by a note in brackets that does not point to Wikipedia;
the tier is read up to `. Consulted:`, so full stops inside it are kept. This is the
consulted-source rule of schema v0.2 proposal 12 (marked yes on 13 December 2026), applied to the
public label now; the atlas itself enforces it for new records when v0.2 lands.

The build reads `Tier:` and `Consulted:` from each source note at the pinned commit, carries both in
the chunk, and writes the label onto every polity, ruler, capital and governance row.

### The site's own data layer

Nothing here has a source we opened beyond Wikipedia or Wikidata yet, so every record is **not
yet checked**, with its basis:

| Record | Today's field | Basis |
|---|---|---|
| ruler | `structured` / `parsed-list` / `curated-verified` | Wikidata / Wikipedia list / Wikipedia article |
| ruler, looked up live | none | Wikidata (live) |
| capital | `parsed-infobox` / `curated-verified` | Wikipedia infobox / Wikipedia article |
| capital, looked up live | none | Wikidata (live) |
| polity in `data/polities.json` | none | Wikipedia |
| polity card looked up live | none | Wikipedia (live) |
| archaeological site | `approx: true` | Wikipedia |
| invention | `high` / `medium` | Wikipedia |
| cultural zone | `approximate-zone` | Wikipedia |
| Indigenous homeland marker | none | historical-basemaps |
| lead | its register label | the register's own sources |

The old fields stay in the data; they say where a record came from, not how well it is supported.

### Parts of a 3D place

Each part in `public/places/<slug>/place.json` names its public label directly, with the kind of
evidence behind it. `tests/test_places.py` refuses a label the evidence does not allow
(see `docs/places.md`).

## How the site shows it

- Each sourced fact on a card carries one small label chip: ruler rows, the capital line, the polity line under the card title, site, invention and lead cards, and every row of an atlas card. Hovering the chip shows its basis and why.
- A dynasty list whose rulers all share one label shows it once at the top, with how many rows come from each basis; a mixed list shows a chip on every row.
- On atlas cards the atlas wording (attested, contested, estimate and so on) stays beside the chip as the basis.
- The legend has a separate "Confidence labels" section with the five meanings, read from `public/data/labels.json`. The map-symbol part of the legend is unchanged.
- The look is deliberately plain; house style Option A is a separate item.

## Borders are not labelled here

Map shapes come from historical-basemaps and are approximate snapshots, as the page already says.
This system labels the claims on cards (that a state, ruler, capital or site existed, and when),
not the lines on the map.

## Checks

- `tests/test_labels.py` checks the rules above and that every record the site can show resolves
  to exactly one known label.
- `python3 tools/labels/report.py` prints the count of records per kind and label, and fails if
  any record carries a confidence value with no rule, or an atlas chunk whose labels are stale. It
  runs in CI and its table is added to the run summary.

The consistency checker's "needs a label" outcome (`docs/ci.md`) is a different thing: it asks
for a role or relation (regent, claimant, office in a predecessor state) that schema v0.2 proposal
10 adds. It does not change a record's confidence label.

## Changing a label or adding a vocabulary

- To move records out of **not yet checked**, cite a checking source for them (in the atlas, or in
  a future sourced pass of the site's data) and rebuild. Do not edit a label by hand.
- A new data source with its own confidence words needs a rule in `public/data/labels.json`
  before it can reach the site; the report fails until it has one.
- Changing what a label means, or a rule that moves many records, changes what visitors are told.
  It goes through the Board and needs Sajjad's yes.
