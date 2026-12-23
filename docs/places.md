# 3D places

A 3D place is a walkable model of a historical site. It opens from the site's card on the globe with
**Enter in 3D**, at the phase that covers the slider year, and has a permanent address:
`/place/<slug>/3d/?year=<year>`. The first place is Persepolis.

## Files

| File | What it is |
|---|---|
| `public/places/index.json` | the places, and the site card each one opens from |
| `public/places/<slug>/place.json` | **the shared place file**: phases, parts, labels, sources, guided path. Hand-edited |
| `public/places/<slug>/model-<phase>.glb` | the model of one phase, glTF binary. Built |
| `public/places/<slug>/walk-<phase>.json` | floors and walls, for walking. Built |
| `public/places/<slug>/build.json` | what was built from what. Built |
| `public/places/<slug>/light-<phase>.bin.gz`, `light.json` | the light in every corner: sky, bounce and lamps. Built by `bake.py` |
| `public/places/<slug>/sculptures.glb` | guardians, capitals and other statues, each in a near and a far version. Built by `sculptures.py` |
| `public/places/<slug>/people.glb`, `people-*.webp` | the people, near and far, with one picture for their colours and one for their folds. Built by `people.py` |
| `public/places/<slug>/relief-*.webp`, `reliefs.json` | carved and painted panels. Drawn by `reliefs.py` |
| `public/places/surfaces/` | stone, plaster, brick, wood, earth and cloth, for every place. Made by `tools/places/textures.py` from CC0 scans |
| `tools/places/<slug>/model.mjs` | the building code: measurements in, shapes out |
| `tools/places/<slug>/terrain.json` | the ground, cut once from Copernicus DEM by `terrain.py` |
| `public/places/viewer.mjs`, `walk.mjs`, `viewer.css` | the viewer, the same for every place |
| `public/places/render.mjs` | how it is drawn: sun, shadows, baked light, sky, haze and finish |
| `places3d.py` | the page, with the list of parts and sources as plain HTML |

After changing `place.json` or the building code:

    node tools/places/build.mjs persepolis     # Node 18 or later, no packages, no network
    node tools/places/check.mjs persepolis     # walks the guided path with the visitor's own rules
    python3 tools/places/bake.py persepolis complete   # only if a model changed; once for each phase
    python3 -m unittest -v tests/test_places.py

The baking, texture, sculpture and relief tools need numpy, and some of them pillow, scipy, trimesh or
embreex. The head of each file says which. `people.py` needs Python 3.13 and Blender's own module (`bpy`).
No published plate or photograph of the site is copied: sculptures and reliefs are drawn by code from
measurements and descriptions.

Two things come from outside, both given to the public domain (CC0). The grain of stone, soil and wood
comes from scans by Poly Haven and ambientCG, recoloured to what the sources describe. The bodies of the
people start from the MakeHuman base mesh. Their dress is cut and draped in Blender, their hair and beards
are sculpted here, and their faces are nobody's portrait. The tools download both packs once and check them.

## Size and speed

Opening one phase stays under 25 MB as sent (the server compresses models), the place's own files taken
together; the test counts it. Flames and birds keep moving while a visitor stands still, unless their device asks for
less motion. Phones get shorter shadows,
smaller surfaces, fewer blades of grass and simpler shapes sooner. The viewer lowers its resolution
when frames get slow. `?tier=1` shows the phone version on a computer, `?tier=2` the full one. While a
visitor stands still, the picture is refined over about 20 frames.

## The place file

It is made to be shared: a video story and the 3D place about one site should read the same dates,
phases and sources from it, so a correction shows in both.

- `phases`: each has `from` and `to` (BCE is negative, no year 0, `null` is open), the `year` it
  shows, and a sentence about it.
- `elements`: one record per part of the place.
  - `evidence`: `survives`, `excavated`, `reconstructed`, `disagree` or `illustration`
  - `label`: one key from `public/data/labels.json`
  - `what`, and `sources`: each source with what it says about this part
  - `assumed`: what the model had to choose that no source gives. Visitors see this list.
  - `readings`: rival versions, each with its sources. The first is shown; a visitor can switch.
  - `phases`: `absent`, `started`, `standing` or `ruin` in each phase
- `sources`: `opened` is `yes`, `excerpt` or `no`.
- `path`: guided stops for each phase. `via` points are the way there, in plan metres.
- `stories`: videos about a phase, as `{"phase": "complete", "url": "..."}`. The start card then
  offers **Watch the story**. Link to a phase from a story with the permanent address.
- `frame`: plan metres, x to plan east, y to plan north, z up from the court, with the origin in
  latitude and longitude and the turn from true north.

## Labels

| Evidence | Labels allowed |
|---|---|
| survives, excavated | confirmed (needs an opened reference, scholarly or primary source), debated, not yet checked |
| reconstructed | debated or not yet checked, and `dates: reconstructed` |
| disagree | debated, with at least two readings |
| illustration | unconfirmed lead |

`confirmed` says that the part existed as described. It does not cover the points under `assumed`, or
the exact position. Where buildings stand is labelled once for the whole place, in `frame.placement`.

## Persepolis: sources and what still needs checking

- The plan, sizes and carvings follow Schmidt, *Persepolis I* (1953), which its publisher offers free
  as a PDF (CC BY-NC-ND). We read and measure it. We do not copy its pictures.
- Read, but not yet used room by room: *Persepolis II* and *III*, and *The Ritual Landscape at
  Persepolis* (SAOC 72, 2017). The buildings on the plain and the garrison quarter are not modelled.
- The sculptures and reliefs are our own, in the manner of the originals. A comparison with museum
  photographs by a specialist would improve them.
- Gardens and water (`tools/places/persepolis/garden.mjs`): no garden bed has been found on the terrace.
  Schmidt was sure that gardens existed there (p. 42) and leaves open whether the courts by the Harem were
  gardens (p. 255). Their stone channels copy the garden of Pasargadae. On the plain, the ditch grid follows the
  magnetic survey by Boucharlat, De Schacht and Gondet in kind, direction and plot size, not line by line. Plants come
  from the carvings, the seedling tablet PFa 33 and lake pollen. To check: Mousavi 1992 on the pool garden
  south of the terrace, read only through Garrison 2017, and which birds the tablets name.
- No qanat is shown, because none is proven at Persepolis. The place file says so under `not_shown`.
- Wall heights, the high windows and most colours are estimates. Each is listed under `assumed`.
