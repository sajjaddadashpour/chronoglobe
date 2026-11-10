# Border slides, 1700–1950

`python3 tools/slides/build.py` rebuilds the snapshots and refuses to write them if the city checks fail.

The historical-basemaps years are the base. For each new or patched year the script copies that base, then:

- **South Asia** is dissolved inside a box and reassigned from rings in `south_asia.py`. The first claim that covers a place wins, and what remains goes to the Mughal Empire, the Marathas, Company rule, or the British Raj. Rings are approximate (`BORDERPRECISION` 1) and clipped to the basemap coastline. Each new feature stores a Wikipedia `SOURCE`.
- **Other regions** are carved, not redrawn: Napoleonic Europe in 1810, Latin American independence, the United States growing west, the scramble for Africa in 1890 and 1900, Outer Manchuria returned to Qing control before 1860, Burma independent until 1885.

A fresh run is safe on maps this script already wrote: the same claims produce the same borders. `public/data/detail/slides_base/` is a local cache of the pre-slide files and is gitignored.

Polities and their rulers live in `data/polities.json` (see `registry.py` and `tools/india/spec.py`). Rebuild cards with `python3 tools/build_rulers.py` and `python3 tools/build_media.py`, then `python3 tools/search/build.py`.
