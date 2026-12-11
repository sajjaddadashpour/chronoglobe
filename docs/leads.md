# Leads register

`public/data/leads.json` lists finds made with satellite imagery, lidar, old maps
and similar remote methods, plus overlooked or unconfirmed discoveries. The globe
shows each one as a hollow ring. Click a ring to see how it was found, the
source and its confidence label.

## Labels

| Label | Meaning | Ring |
|---|---|---|
| confirmed | Found remotely, then checked on the ground (excavation, field survey or site visit) and published. | solid |
| debated | Published and checked, but specialists disagree on what it is or how old it is. | dashed |
| unconfirmed lead | Seen in imagery, maps or a model's output, with no published ground check yet. | dotted |

An unconfirmed lead is not a site. It is a place where a published study says
something may be worth checking. The card says so.

## Locations are coarse on purpose

Remote finds are often unprotected, and exact points help looters. So:

- `site`: a coordinate printed in the source, rounded to 0.1 degree.
- `area`: the area the source names, rounded to 0.1 degree.
- `region`: the nearest town, district or basin the source names, rounded to 0.5 degree.

We never work out a finer location from a figure or a map in a paper. When two
entries share a point, the globe nudges one ring sideways for display only.

## Time

`start` and `end` are the period the source gives, in historical years
(negative for BCE, no year 0). The ring is dimmed when the slider is outside
that period. When the date itself is disputed, both are `null`, the period text
says why, and the ring is always shown.

## Sources

Only free, openly published sources go in: open-access papers, official survey
reports and public datasets. A source marked `abstract only` is a paper whose
abstract is free and whose full text is not. Two entries rest on an abstract
alone (Yesan and Gyeongju); their label goes no further than the abstract states.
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
   `confirmed` entry names its ground check there.
3. Round the location as above.
4. Run `python3 -m unittest tests/test_leads.py`.
