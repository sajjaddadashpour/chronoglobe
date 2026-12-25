# Border slides, 1700–1950

`python3 tools/slides/build.py` rebuilds the snapshots and refuses to write them if the city checks fail.

The historical-basemaps years are the base and are never rewritten. A new year is a copy of the nearest original snapshot. A polity is added by cutting that snapshot's own polygons:

- along a Natural Earth river (the Sutlej and the Indus for the Sikh Empire), or a short mountain line
- or by laying in another basemap polygon (the 1783 Mysore shape, the 1914 colonial shapes, the 1878 countries)

The coast and every border that was not cut stay as the basemap drew them. Each new feature stores a Wikipedia `SOURCE`. The build refuses to write if two polities overlap by more than a sliver, if a new ring is wound so it would paint the ocean, or if a new polygon contains an open-ocean point.

`latin_america.py`, `around_1910.py`, `africa_1900.py` and `lost_land.py` run last, in that order. `lost_land.py` brings back Haiti, Corsica, Sardinia and shapes that had lost their name, and mends the southern Balkans from 1871 to 1890. `africa_1900.py` gives 1900 and 1910 the colonial borders of the 1914 basemap, with what was still different then, and puts right two Somaliland names on 1914. `around_1910.py` separates Panama and Norway in 1910, takes Cuba and Puerto Rico from Spain in 1900 and 1910, and names Switzerland on the last three maps. `latin_america.py` gives 1849 and 1857 the independent states that 1840 has, cuts Mexico from Central America, and puts Marajó with Brazil. None of them needs a geometry library, so each also runs on its own, such as `python3 tools/slides/latin_america.py`.

A fresh run is safe on maps this script already wrote: the same claims produce the same borders. `public/data/detail/slides_base/` is a local cache of the pre-slide files and is gitignored.

Polities and their rulers live in `data/polities.json` (see `registry.py` and `tools/india/spec.py`). Rebuild cards with `python3 tools/build_rulers.py` and `python3 tools/build_media.py`, then `python3 tools/search/build.py`.
