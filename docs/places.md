# 3D places

A 3D place is a walkable model of a historical site. It opens from the site's card on the globe with
**Enter in 3D**, at the phase that covers the slider year, and has a permanent address:
`/place/<slug>/3d/?year=<year>`. The first place is Persepolis, the second is Ugarit.
To make another one, start with [How to make the next place](#how-to-make-the-next-place).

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
| `tools/places/<slug>/site.json` | the place's settings for `terrain.py` and `bake.py`: ground, hour, light and view. Persepolis is older and has none |
| `tools/places/plants.mjs` | trees, vines and palms for any place |
| `tools/places/ugarit/city.mjs`, `city.json` | rules that lay out a town, and what they follow from the plan |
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

## How to make the next place

Ugarit was a trial: could we start from somebody's open model, and what makes the next place quicker? This is
the order that worked.

1. **Look for an open plan or model first.** Check the licence on the file itself, not on the page around it. We
   may reuse CC0, CC BY and CC BY-SA with credit; not NC or ND. An open model is worth most as a set of
   measurements: read its corners, write them down in metres, and build again in `model.mjs`. That way each part gets
   its own source and label, and it can be cut into phases. Loading the file as it is gives neither.
2. **Read before building.** One article about the town told us more than the model did: who could enter, what
   stood where, what was sold, which hour and season matter.
3. **Decide what is exact and what is in kind.** The landmarks are built one by one. The rest of a town is laid
   out by rules, and says so in its record. The rules take from the plan what it can give (outline, direction of the
   walls, large buildings) and from the books what it cannot (width of lanes, size of houses, storeys). Rome Reborn
   works the same way with its two classes of buildings. No model, picture or code of theirs is used here.
4. **Write `site.json`**, then run `terrain.py <slug>`. Rings give fine ground near the visitor and coarse ground to the
   horizon. `refine` adds lines round a far mountain, which would otherwise be a single triangle. `level`
   flattens what people levelled; the ground before that is kept for the earliest phase.
5. **Write `place.json` beside `model.mjs`**, part by part. The build stops when a part has no shape or a
   shape has no part.
6. **Reuse:** `lib.mjs` (walls with openings by `carve`), `plants.mjs`, `body.py`, `drape.py`, and the figures
   and animals of the other places as a starting point.
7. **Build, check, bake, look.** The four phases of Ugarit bake side by side in under a minute. Then look at every
   stop in a browser. The tests cannot see these, and we met them all:
   - a flat lid left inside a hall by a skin that was not cut through: stand in every room;
   - black blots in the sky: a point with no normal, where a round sheet closes to a point. Close ends with triangles;
   - blank house walls towards a square: ask which side is open, not which side is the edge of the block;
   - cloth that blows off a head: start it in its final shape and pin the crown.

### Walking on several floors and along slanting walls

`S.nav.floors` entries may carry `u`, the thickness of the floor: a visitor can then walk below it. `S.nav.bars`
are walls in any direction, `{ l: [x0, y0, x1, y1, r], z, h }`. A path stop is reached on foot from the start, so
stops on upper floors need the stairs in `via`.

### Settings of the view

`light.view` in `site.json` sets how clear the air is (`air`, 1 is a hazy plain), how far one sees (`far`), where shadows
are drawn (`shadow`), and the ground: `worn` (where grass is trodden), `fields` (where farmland starts), `wooded`
(scrub on slopes), `bare` (no grass). A material with `water: 2` is open sea. `light.lamp` dims or
brightens the fires.

## Ugarit: sources and what still needs checking

- The temple follows the open model by František Válek (CC0), which follows Olivier Callot (2011). **Callot's book
  and Yon's guide (2006) were not opened.** Someone who has them should check the plan, the levels and the finds.
- The town, the squares, the stelae and the second temple follow Gilibert (2021).
- The plan is fitted to the mound by its outline, to about 30 m. A surveyed corner would fix it.
- The upper stairs, the gallery and the way to the roof are ours. They show that a person could climb the tower,
  not how it was done.
- The women's dress has the weakest basis. The men's follows pictures of Syrians in Egyptian tombs.
- Not shown, and why: see `not_shown` in the place file.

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
