# How an atlas pass reaches the site

Iran cards read [chronoglobe-atlas](https://github.com/sajjaddadashpour/chronoglobe-atlas). The site does not call that repo at request time. A build copies one pinned commit into small JSON files, and a card loads only the polity it needs. The next pass (Korea) uses the same path.

## The pin

`data/atlas/PIN.json` is the only hand-edited atlas setting:

- `repo` and `commit` are the exact tree to compile.
- `expect` is the record counts that tree must have. A pass that adds Korea changes these numbers on purpose.

`public/atlas/` is generated. Do not edit it by hand.

## Build

From the site repo, with `ruamel.yaml` installed (the running server does not need it):

```
python3 tools/atlas/build.py
```

That fetches the pinned commit, runs `python3 -m verify` inside it, and replaces `public/atlas/`. Nothing is kept between runs. `--root PATH` uses a checkout you already have, and refuses it unless `HEAD` is the pin. `--check` counts and writes nothing.

Commit the pin and `public/atlas/` together. The Docker image copies those files; deploy does not fetch the atlas.

## Confidence labels

The build also carries each source's `tier` and `consulted` (read from its note) and writes a public `label` onto the polity and every ruler, capital and governance row, using `public/data/labels.json`. A change to that file means rerunning the build. See `docs/labels.md`.

## What the browser loads

The globe's startup requests are unchanged. `atlas-card.js` and `public/atlas/p/<id>.json` are fetched only when a card resolves to an atlas polity. `public/atlas/index.json` stays on the server.

`/api/card` still answers every other name as before. For a mapped polity it returns `source: "atlas"` and `atlas_url`, and it does not send the old ruler or capital list.

## Which shape opens which card

Borders are not part of this pipeline. The basemap name and year still go through `data/polities.json` (`snapshots` and `lineages`), so the polygon that was clicked still selects the same site polity id.

That id is then translated:

- `docs/<region>/POLITIES.md`, column "old chronoglobe id", maps ids such as `safavid-iran`, `alexander`, and `in-ghaznavid` onto atlas ids such as `safavid`, `argead`, and `ghaznavid`.
- `docs/<region>/ID_MAP.md` maps draft ids (`polity/safavid`) onto the same atlas ids. Rows marked dropped are ignored.

A name with no mapped polity keeps today's card. A different basemap shape, such as "Empire of Alexander", is not redirected onto the Iran Argead card.

## Dates, including "present"

The atlas v0 schema has no open-ended year. The Iran pass stores `latest: 2026` on records that are still going, and says in the note that this is the year of the pass, not an end (`not an end date`, `end ongoing`, `Ongoing`, or `End: present`). The build sets `ongoing: true` and `end_display: "present"` for those. The card shows that wording, including AH dates and slashes such as `749/750` and `632/633`.

A `latest` of 2026 without that note is a real end. Ali Khamenei's reign and the 2026 interim Leadership Council stay 2026. The site does not treat every 2026 as present. If a later schema adds `ongoing: true`, the build honours that field.

## Korea, and the pass after it

1. Land the records in chronoglobe-atlas, with `docs/korea/POLITIES.md` (same columns, including "old chronoglobe id" — the site's `kr-joseon` and the rest) and `docs/korea/ID_MAP.md` (same `polity/…` table, if the pass uses draft ids).
2. Put the new commit and the new counts in `data/atlas/PIN.json`.
3. Run `python3 tools/atlas/build.py`, then `python3 tools/atlas/test_bridge.py`.
4. Commit the pin and `public/atlas/`.

Map labels that already point at `kr-*` ids in `data/polities.json` will open the new cards. Labels that point nowhere still need a snapshot entry there. This build does not draw or replace borders; that stays a separate change.

Checks worth keeping: an old id must not point at two atlas ids (the build stops), every cited source must exist, and `expect` must match the tree.
