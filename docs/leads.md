# Leads register

`public/data/leads.json` lists finds made with satellite imagery, lidar, old maps
and similar remote methods, plus overlooked or unconfirmed discoveries. The globe
shows each one as a hollow ring. Click a ring to see how it was found, the
source and its confidence label.

## Labels

| Label | Meaning | Ring |
|---|---|---|
| confirmed | The place is checked on the ground (excavation, field survey or site visit) and published in a peer-reviewed venue or by the responsible heritage authority. | solid |
| debated | Published, but specialists openly dispute the date, the interpretation or whether it is a site at all. | dashed |
| unconfirmed lead | A new find seen in imagery, maps or a model's output, with no published ground check yet. | dotted |
| retracted claim | A claim that was published and then withdrawn by its publisher. The card names the retraction. | grey, double |

An unconfirmed lead is not a site. It is a place where a published study says
something may be worth checking. The card says so. A place that was already a
recorded site (a known fortress, a royal tomb) is never an unconfirmed lead,
however new its remote mapping is.

## What the label covers

Two fields say what exactly was checked, and the card shows them in a line of
its own ("What the label covers"):

- `known_before`: `true` when the place was a recorded site before the remote
  study, which then mapped it anew (Seseong, Yesan, the Gyeongju tomb groups, the
  Kaesong royal tombs, Casarabe, Tugunbulak, Tilaurakot, Upano, Gunung Padang).
  `false` when the remote study found it.
- `mapping_checked`: `true` when a source we read reports that the remote result
  itself was checked on the ground. A known site mapped anew can be `confirmed`
  with `mapping_checked: false`: the place is confirmed, the new map is not.

A new find (`known_before: false`) is `confirmed` only when `mapping_checked` is
`true`. An `unconfirmed lead` always has both fields `false`.

When `why_label` rests on a news release or an abstract rather than the paper
itself, it says so.

## Changing a label

A label can move down as well as up. Every entry keeps a `history` list: each
label it has had, with the date, who set it (`by`) and why. The last item is the
current label. Nothing is deleted: a lead that fieldwork disproves stays in the
register, relabelled, with the reason in `why_label` and in `history`; a claim
withdrawn by its publisher becomes `retracted claim`. `checked` is the date of
the last check against the sources and `checked_by` who made it.

## Locations are coarse on purpose

Remote finds are often unprotected, and exact points help looters. So:

- `site`: a coordinate printed in the source, rounded to 0.1 degree.
- `area`: the area the source names, rounded to 0.1 degree.
- `region`: the nearest town, district or basin the source names, rounded to 0.5 degree.

We never work out a finer location from a figure or a map in a paper. When two
entries share a point, the globe nudges one ring 0.25 degree east for display
only, and its card says it is drawn offset.

## Time

`start` and `end` are the period the source gives, in historical years
(negative for BCE, no year 0). The ring is dimmed when the slider is outside
that period. When the date itself is disputed or only a guess, or one end is open ("founded
before 150"), both are `null`, the period text says why, and the ring is always
shown. A range never carries a guess.

## Sources

Only free, openly published sources go in: open-access papers, official survey
reports and public datasets. A source marked `abstract only` is a paper whose
abstract is free and whose full text is not. Two entries rest on an abstract
alone (Yesan and Gyeongju); their label goes no further than the abstract
states, and both say only the place is confirmed, not the new lidar mapping.
`checked` is the date the entry was last checked against its
sources.

These looked useful but need payment, so they are not used:

- *Ancient Arms Race* (Oxbow, 2022), the monograph on the Gorgan Wall fortresses.
- The full text of the 2023 lidar paper on the Yesan mountain fortress (the abstract is used).

Open sources are thin for two areas: no open CORONA studies of Korea, and no open
lidar studies of India or Sri Lanka, turned up when this list was made.

## Adding an entry

1. Add an object to `items` with every field the others have. `method` uses the
   keys of `METHOD` in `public/index.html`.
2. Give the label that the source supports, and say why in `why_label`. A
   `confirmed` entry names its ground check there. Set `known_before`,
   `mapping_checked`, `checked_by` and a first `history` item.
3. Round the location as above.
4. Run `python3 -m unittest tests/test_leads.py`.

## Screenshots

`docs/leads-screenshots/` holds headless Chromium captures (Playwright, 1280x800,
software WebGL) taken on 2026-12-12: the legend (now on the About page) with the four rings, and the cards
for the Kaesong royal tombs (a known site mapped anew), Valeriana (drawn offset,
no date range) and Gunung Padang (retracted claim). A ring on the globe was also
clicked for real in that run and opened its card, with no console errors.
