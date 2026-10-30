# Modern snapshots (2015 →)

`python3 tools/modern/build.py 2015 2020 2025 2026` (add the new year, e.g. `2027`, for a yearly update). It needs `pip install shapely`.

- **Source:** Natural Earth, *1:50m Cultural Vectors › Admin 0 – Countries*, release **v5.1.2** (pinned in `build.py`, `NE_TAG`). Downloaded from github.com/nvkelso/natural-earth-vector and cached in `tools/modern/.cache/`.
- **License:** public domain (https://www.naturalearthdata.com/about/terms-of-use/).
- **Output:** `public/data/world_<year>.geojson` with the historical-basemaps properties (`NAME, ABBREVN, SUBJECTO, BORDERPRECISION, PARTOF`), simplified to about 0.01° and rounded to 3 decimals, so the detail matches the other snapshots. The year is also upserted into `public/data/index.json`, which drives the time slider.
- **Year-aware fixes:**
  - Names: Swaziland → Eswatini (2018), Czech Republic → Czechia (2016), Macedonia → North Macedonia (2019), Turkey → Türkiye (2022).
  - South Sudan is merged back into Sudan for years before 2011.
  - Crimea (from 2014) is cut out of Russia, where Natural Earth's default view draws it, and becomes its own feature with `DISPUTED` set. The site draws it grey and labels it "(disputed)". The cut follows lat 46.05°N, an approximation of the Perekop isthmus.
  - Other features flagged as disputed (Kosovo, Western Sahara, Falklands, BIOT) also carry `DISPUTED`.
- Afterwards run `cd tools/geofix && node scan.mjs`, which checks winding.
