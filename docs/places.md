# 3D places

A 3D place is a walkable model of a historical site. It opens from the site's card on the globe with
**Enter in 3D**, at the phase that covers the slider year, and has a permanent address:
`/place/<slug>/3d/?year=<year>`. The first place is Persepolis.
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
| `public/places/<slug>/fine-<phase>.webp` | the same light, stored for every spot on walls, floors and columns. Optional. Built by `fine.py` |
| `public/places/<slug>/sculptures.glb` | guardians, capitals and other statues, each in a near and a far version. Built by `sculptures.py` |
| `public/places/<slug>/piece-*` | showpieces sculpted finer than the rest. Optional. Built by `pieces.py` from `pieces.json` |
| `public/places/<slug>/crew-*` | figures that belong to one building, with pictures of their own. Optional. Listed as `crews` in place.json and fetched when a visitor is within `near` metres: `who` holds shape, x, y, z, turn and size, `things` the shapes that are no people, `solids` what blocks the way. The model and its stored light stay as they are. Example: `persepolis/treasury_people.py` |
| `public/places/<slug>/people.glb`, `people-*.webp` | the people, near and far, with one picture for their colours and one for their folds. Built by `people.py` |
| `public/places/<slug>/relief-*.webp`, `reliefs.json` | carved and painted panels. Built by `reliefs.py`: figures are shaped in 3D (`relief_people.py`, `relief_court.py`, `relief_furniture.py`, `relief_beasts.py`), then pressed flat (`press.py`) |
| `public/places/surfaces/` | stone, plaster, brick, wood, earth and cloth, for every place. Made by `tools/places/textures.py` from CC0 scans |
| `public/places/nature.mjs`, `tools/places/nature.mjs` | living nature: grass, mud, shingle, water and solid wood (see below) |
| `public/places/<slug>/nature-<phase>.bin.gz` | how bare, wet, grown and stony the ground is. Optional. Built |
| `public/places/strands.mjs` | hair on animals and straw on roofs, grown on their shapes when the place loads (see below) |
| `tools/places/<slug>/model.mjs` | the building code: measurements in, shapes out. `materials` are for every phase; `added` (`{ phase: { name: ... } }`, optional) for one alone, so that the other phases, and the light stored for them, stay as they are |
| `tools/places/<slug>/terrain.json` | the ground, cut once from Copernicus DEM by `terrain.py` |
| `tools/places/<slug>/site.json` | the place's settings: ground, hour, sun, sky, haze, colour, exposure. `terrain.py` and `bake.py` read it, and `bake.py` copies the light into `light.json` |
| `tools/places/plants.mjs` | trees, vines and palms for any place |
| `public/places/viewer.mjs`, `walk.mjs`, `viewer.css` | the viewer, the same for every place |
| `public/places/walkers.mjs` | people and animals that walk along a line, listed in the building code with `S.troupes.push` |
| `public/places/sound.mjs` | wind, leaves, birds, the animals of the place, water, fire and footsteps, made in the browser, plus any recorded `voices` the place lists |
| `public/places/render.mjs` | how it is drawn: sun, shadows, baked light, sky, haze and finish |
| `public/places/edges.mjs` | soft edges for walls that are stored as plain boxes, worked out while a place opens |
| `public/places/nature.mjs`, `tools/places/nature.mjs` | living nature: grass, mud, shingle, water and solid wood (see below) |
| `public/places/<slug>/nature-<phase>.bin.gz` | how bare, wet, grown and stony the ground is. Optional. Built |
| `public/places/marks.mjs` | the glowing line on the ground round buildings that stood right there |
| `public/places/<slug>/small/`, `surfaces/small/` | the same pictures at half size, for phones. Made by `tools/places/phones.py` |
| `tools/places/pack.mjs` | packs a model for download, and unpacks it again |
| `places3d.py` | the page, with the list of parts and sources as plain HTML |

After changing `place.json` or the building code (`build.mjs` packs the models itself):

    node tools/places/build.mjs persepolis     # Node 18 or later, no packages, no network
    node tools/places/check.mjs persepolis     # walks from stop to stop just as the viewer does; fails if one is not reached
    python3 tools/places/bake.py persepolis complete   # only if a model changed; once for each phase
    python3 tools/places/fine.py persepolis complete   # after bake.py, for a place whose model.mjs exports `fine`; about 12 minutes
    node tools/places/pack.mjs public/places/persepolis/people.glb   # only after people.py or sculptures.py wrote the file anew
    python3 tools/places/phones.py surfaces persepolis   # only if a .webp changed; needs pillow
    python3 -m unittest -v tests/test_places.py

The baking, texture, sculpture and relief tools need numpy, and some of them pillow, scipy, trimesh or
embreex. The head of each file says which. `people.py` needs Python 3.13 and Blender's own module (`bpy`). How to make people who hold up close by: [people.md](people.md).
At Persepolis no published plate or photograph of the site is copied: sculptures and reliefs are drawn by code from
measurements and descriptions. The carved wall of Angkor Wat is different, see below.

Two things come from outside, both given to the public domain (CC0). The grain of stone, soil and wood
comes from scans by Poly Haven and ambientCG, recoloured to what the sources describe. The bodies of the
people start from the MakeHuman base mesh. Their dress is cut and draped in Blender, their hair and beards
are sculpted here, and their faces are nobody's portrait. The tools download both packs once and check them.


A place may bring its own surfaces: write `"surfaces": true` under `view` in its `site.json` and put the same files in
`public/places/<slug>/surfaces/`. The first ten layers must keep their order, because the shader knows them by number. Phone
copies are made with `phones.py <slug>`, and the size test counts the place's own set instead of the shared one.

`"sight": true` under `view` stops the eye from measuring light that lies behind a wall. Without it, a visitor who faces a wall in a
shaded gallery sees it too dark whenever the far side of the wall is in the sun.

### The picture on the main page

**A place is not finished without `public/img/places/<slug>.webp`.** It is what people see on the main page before they go in:
480 by 300, under 60 KB, drawn from our own model, with no button, label or text of the page on it, and light enough in the
middle to be told apart at the size of a stamp. `test_every_place_brings_its_picture` fails without it. To make one, open the
place with `window.__hold = true`, hide everything but the canvas, stand somewhere good with `__stand(x, y, [x, y, z], true, 20)` or
fly there with `__fly(t, 20)`, take a picture of the page and scale it.

### A place inside a larger site

`"near": "Pompeii"` in `index.json` names a larger site round this one, whose own card then leads here too ("Enter the House of the Vettii
in 3D"), while this place's card leads back to it. Use it when we built one part and the famous name means the whole. A site without
a photo on Wikidata shows the place's own picture on its card. `placed` in `sites.json` names the source of its position when that is not Wikidata.

### Light stored for every spot

`bake.py` stores light on a grid of points two metres apart. That is too coarse for corners and doorways. A place can ask for more:
its `model.mjs` exports `fine(phase)`, which answers, for each element and material, how many metres one stored point may cover
(0: the grid is enough). `build.mjs` then lays those surfaces out flat (`spread.mjs`), and `fine.py` looks out from every spot and
stores what light arrives there. No graphics card and no Blender are needed. The direct sun is not stored: the viewer draws it, so
its edge stays sharp and people throw shadows. The picture loads after the model, so nobody waits for it, and a far copy of a shape
falls back to the grid, which was worked out from the same sun and sky and so matches. Where a near copy hands over
to its simple twin, the stored light fades out first and the two then share the picture's points for a stretch, so nothing jumps. For
rooms lit by small windows, more rays (`spots` in `site.json`, such as 512) take away streaks and give fires soft shadows; the work takes about eight times as long. `docs/film-light.md` is the other method,
for a few showpieces that are looked at from close by.

Showpieces, such as the man-headed bulls of the gate, are sculpted in Blender and come as a light shape with two pictures: the
stone's own colour and the fine carving. `tools/places/<slug>/pieces.json` says where they stand and which of our own statues they
stand in for; `pieces.py` packs them and stores their light. The viewer fetches them when a visitor comes near.
They are bare stone only: where a part is painted (its material is not under `bare` in place.json), our own painted statue stands there
while the visitor has colour switched on. The source folders for the gate's bulls are kept with the project
(`persepolis-bulls-surface.zip`, `persepolis-west-bulls-surface.zip`), because they are too large for the repository; `pieces.py` takes one
folder at a time and leaves the other pieces alone.

A piece can also stand many times, like the column capitals: give `copies` (the name of one of our shapes) in place of `at`. One model
in two sizes and one set of pictures then serve every copy, near and far, and the place's own light grid lights them. Such a piece
can be painted: `paint` names a file beside `pieces.json` whose rules colour the shape by place (`capitals.py`), and the visitor can
still switch to bare stone. `thin.mjs` takes away triangles whose detail is in the pictures anyway, but never moves the surface more
than 4 cm. The sources are kept with the project (`persepolis-capital-bull.zip`, `-man.zip` and `-lion-v2.zip`, each in two parts).

### Soft edges and hand-laid plaster

Our walls are built from boxes, and a box has knife edges and perfectly flat sides. Nothing made by hand looks like that. A place can ask
the viewer to change it, in `site.json` under `view`:

    "edges": { "plaster": [0.035, 0.055, 0], "limestone": [0.012, 0, 0] }

For each material: how round its edges are (metres), how much its upright faces lean this way and that (a slope: 0.055 is about 3 degrees), and
how much of the clay beneath shows at a worn edge (0 to 1). When a place opens, `edges.mjs` finds every side of a wall face where another face goes round the corner and
the wall does not simply go on, and tells the picture how far each spot lies from it. The shader then turns the light round the edge, with small
irregular knocks. Nothing is added to the download, the shapes stay as they are, and the stored light stays valid.
Outlines against the sky stay straight. A place whose walls really bend needs real shapes (see `hand.mjs` of Teotihuacan).

Use it as the sources allow. At Persepolis, mud-brick walls carry mud plaster that was laid on and renewed by hand, so they are uneven; finely cut stone
keeps flat faces and only loses its knife edge. `bake.py` copies `view` into `light.json`.

A material with `stone` gets the beds, stains and healed cracks of the local limestone, worked out in the shader; `courses` adds the
joints of large blocks of that height, in metres.

Walls cut into many small triangles, as in Teotihuacan, are taken for slim things, and light leaks through them. Set `slim` under
`light` in `site.json` to about .03 for such a place (the default is .4). Teotihuacan's `surfaces.py` makes a place's own surfaces
from CC0 scans, and its `hand.mjs` bends walls and roughens paint edges: both can be reused. `bar()` in `lib.mjs` turns its faces
inwards; `outward()` in Teotihuacan's `model.mjs` turns them round. Changing `bar()` itself would put the stored light of other
places out of date.

### Living nature

Grass, herbs, mud, peat, shingle, sea, brooks, pools and solid wood, for any place. `public/places/nature.mjs` draws them and
`tools/places/nature.mjs` stores the map they need. L'Anse aux Meadows was the first to use it. A place that does not ask for it
stays exactly as it was.

1. In `site.json`, under `view`, write `"nature": true`, or an object with your own settings (the list is below).
2. In `model.mjs`, `import { chart } from '../nature.mjs'` and give the scene a map of its ground, in plan metres:

       S.nature = chart([x0, y0, x1, y1], .5, (x, y) => [bare, wet, growth, shingle]);   // each from 0 to 1

   `bare` is trodden or open soil. `wet` of .3 is damp; from about .5 puddles stand in the mud and sedge takes the place of grass. `growth` is how high
   things grow: put 0 inside houses and in water. `shingle` is beach stones. Outside the map the ground counts as plain heath. `soil()` in
   L'Anse aux Meadows' `land.mjs` shows how paths, doorways, yards, banks and a beach become such a map.
3. Name the ground's material `ground`. Name water `sea` (waves, swash and foam at the shore), `water` (flowing: give it `uv`, metres along the stream and -1 to 1
   across it) or `pool` (still, brown). The land has to go on under the water, because the visitor sees the bed.
4. For wood, add `wood: [pith, grey, axe, ring]` to a material: how far the heart of the tree lies from the middle of the piece (metres; .09 for a
   board, .004 for a whole pole), how grey the weather made it (0 to 1), how deep the axe marks are (0 to 1) and how wide a year ring is (metres, .003). Rings,
   knots and cracks then run through each piece and show on its ends. Model each board as a piece of its own.
5. For turf that was laid and goes on growing (roofs, banks, what is left of old walls), add `grows: 1` to the material. Its surface then takes the colours
   of the meadow, and the living grass stands on it too, leaning downhill. Nothing is added to the download: the viewer reads height and slope from the shape.
6. For walls of cut sods, add `sods: [length, growth]` to a material: the length of a sod in metres, and 1 where grass and moss live on it or 0 indoors. Give each
   corner `uv` as metres along the wall and courses up (13 cm each). Earth, roots, joints and the grass side that hangs over each joint are then drawn for every
   sod. `walls()` in L'Anse aux Meadows' `turf.mjs` also pushes each sod in or out in the shape itself, and `fringe()` hangs real blades out of joints and eaves.
7. Run `build.mjs`, which writes `nature-<phase>.bin.gz`, and `bake.py`, which copies the settings into `light.json`.

| Setting | What it does | Default |
|---|---|---|
| `growth` | height in metres of low turf, tall grass and sedge | `[.11, .40, .34]` |
| `green`, `straw`, `sedge` | colours of fresh, dry and bog growth. Change these first for another climate | late summer in the north |
| `gust` | strength of the wind | `1` |
| `sea` | height of the sea in metres. Without it no beach gets wet | none |
| `waves` | length (smaller is longer), steepness, unused, how far the swash climbs | `[.62, .30, 0, .10]` |
| `brook`, `pool` | the same for flowing water (unused, steepness, speed, fineness across) and still water | |
| `soak`, `deep` | what sea water swallows of red, green and blue in a metre, and its own colour | clear and cold |
| `only` | `"water"`: only the water comes alive; the ground stays as the place draws it and no grass grows. The map of the ground can then be a stub | none |
| `calm` | from 0 to 1, for harbours and lakes: no glitter far away, softer mirror images, hardly any foam | `0` |
| `lanes` | from 0 to 1: seen from high up, lanes of wind on the water and sparks of sun that swell and fade | `0` |
| `peat`, `peatdeep` | the same for brook and pools. Lower numbers give clear water | brown bog water |

Cost: the code is about 30 KB (11 KB as sent), and the map 0.13 to 0.15 MB for each phase at 280 by 250 m. No pictures are added. The blades are worked out by the graphics
card, in three rings round the visitor: about 0.6 million triangles near the feet are redrawn as the wind moves (0.07 million on a phone), and the
rest belongs to the picture that is refined while the visitor stands still. Water also reads the finished picture, for the bed and the reflections. These counts are
worked out, not measured: nobody has timed it on a real phone yet.

With `steady: true` under `view`, a dark wall nearby does not open the eye while the visitor stands outdoors; without it the meadow beside our turf walls turned white. `glow` under `marks` also sets how bold the line itself is.

Things to know: grass wants more than 500 blades to the square metre near the feet, or it looks like moss with hairs. Mud and wood look wrong as soon as they are too pale. A puddle
needs a sharp edge and a dark rim. The glow beside the lines on the ground is weaker in such a place, so that it does not look like coloured earth.

## Size and speed

A place costs the globe nothing: its files are fetched when a visitor opens it. Opening one phase stays under
19 MB on a computer and 11 MB on a phone as sent, the place's own files taken together; the test counts it. Four things
keep it small:

- Models are packed with meshopt (`EXT_meshopt_compression`, MIT), in steps of about 1 mm. The scene's extras and every
  extra vertex attribute are kept. `build.json` records the hash of the unpacked shape, so packing never asks for a new bake.
- The baked light is stored as differences between layers (`fold()` in `bake.py`), without loss.
- Phones get the pictures at half size, from `small/`.
- Every file is asked for with a stamp of its folder's content (`?v=...`), and the server lets browsers keep it for a year.
  A second visit downloads almost nothing, and a changed file gets a new address.

 Flames, birds and walkers keep moving while a visitor stands still, unless their device
asks for less motion. Sound is off until the visitor turns it on. Phones get shorter shadows,
smaller surfaces, fewer blades of grass and simpler shapes sooner. The viewer lowers its resolution
when frames get slow. `?tier=1` shows the phone version on a computer, `?tier=2` the full one. While a
visitor stands still, the picture is refined over about 20 frames.

The menu has a slider, "Width of view" (70 to 150 percent of the usual view), for every place. The choice is kept on the
visitor's device (`cg_wide`) and nowhere else. A guided stop's own `lens` still works on top of it. While the slider moves,
the rest of the menu steps aside so the change can be seen.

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
  - `bare`: optional list of materials that stay unpainted on this part even when the visitor has colour switched on.
  - `readings`: rival versions, each with its sources. The first is shown; a visitor can switch.
  - `phases`: `absent`, `started`, `standing` or `ruin` in each phase
- `sources`: `opened` is `yes`, `excerpt` or `no`.
- A visit opens at the phase of the globe's year. If that phase has no guided path, or is the last one (`to` is `null`), it opens at the phase with the most stops,
  unless the year is exactly the phase's own `year` (picked on the time line). "Guided path" leads there from a phase without stops.
- At every phase the guided path starts at its first stop, also when the visitor changed the time in the middle of the place. Once begun, it picks up at the nearest stop; after its last stop it starts anew.
- `path`: guided stops for each phase. `via` points are the way there, in plan metres. `lens` (1 to 2) narrows the
  view at a stop, like a longer lens. `text` tells it and `know` says how we know it, in a sentence or two. `shows` (optional)
  is what the guide turns to while it speaks: `on` (how the sentence begins), `look`, `lens`, and `find`, the id of a museum
  piece or a text, which then appears on the caption.
  A stop with `far: true` lies too far off to walk to: the guide sets the visitor down there, and the way goes on from there. A visitor can walk
  1,100 m from the middle of the plan; `S.nav.reach` in the building code sets another limit.
- `guide` (optional): the spoken guide. `voice`, `pace` (.84 is calm), `credit` (it must say that this is a computer voice) and
  `respell`, how to say numbers, dates and names. After any change of words run
  `python3 tools/places/narrate.py <models> <slug>`; a test compares the clips with the text. The clips are fetched one at a
  time, and only after the visitor asked for the guide. Without sound, on "Read instead", or if a clip fails, the page shows the
  whole text. The guide also reads the cards of the `roads`; `tools/places/guide.py` lists every clip.
- `marks` (optional): the line on the ground. Each has a `name`, an `outline` in plan metres, the `elements` it stands for,
  `phases`, and `found`: `true` draws an unbroken line (the building stood right here, by the plan of the dig), `false` a broken
  one (it stood about here). Everything else a visitor sees without a line is an educated guess; list those parts in `guessed`,
  and their cards say so. For what is not built yet, give `to_come: true` and `rise`: thin lines of light in the air, upright at
  `posts` (`[[x, y], ...]`) between the heights `from` and `to`, and along the outline at each height in `rings`. They fade within 125 m,
  and nothing is drawn on the ground. Persepolis shows its terrace and great hall this way about 520 BCE.
- `voices` (optional): recorded voices, played only when sound is on. Each has `file` (in the place's folder), `at`
  (plan metres), `reach` (metres) and `element`, the record that gives its sources, its label and, for a synthetic voice,
  says so. It may have `volume` (.5), `pause` (12 seconds between plays; less than 0 lets a murmur overlap itself), `phases`,
  `inside` (`[x0, x1, y0, y1]`: heard only within that room, from the start each time the visitor steps in) and `text`, shown
  while the visitor is near. `at` may be a list of points; the nearest counts. A file is fetched the first time the visitor comes within its reach.
- `calls` (optional): `[how loud, how many times rarer, quiet seconds at the start]` for the animals, birds and hooves, when they get in the way. Carthage uses `[0.28, 6, 45]`.
- `music` (optional): a quiet piece under everything, as `{"file", "element", "volume", "phases", "where"}`, or a list of them.
  `where` may be `indoors` or `outdoors`; one gives way to the other at the door. It loops, and drops while a voice speaks in a
  room. Its record says what is known of the music and that ours is invented. Under a roof the wind, leaves, animals and the
  crowd fall silent; footsteps, flames and the ring of the hall stay.
- `finds` (optional): marks in the scene that open a card. Each has `name`, `at` (x, y, z in plan metres), `face` (the way the
  mark looks, so that it is not seen through its wall), `reach` in metres, `phases`, `text` and `sources`. A museum piece has
  `museum`: what it is, its date, holder, number, credit line, rights, page and picture. Use only pictures the museum gives away
  free. If the picture does not load, the card links to the museum. A text to read has `kind: "text"` and `lines`, pairs of the
  original and its translation, with a language code as a third entry when it is not Old Persian (`fa`, `grc`), or `lang` for the whole text. Give it a `label`
  when it makes a claim that can be doubted.
- `roads` (optional): a walk that starts from one question about one thing. Each has `id`, `name`, `phase`, and
  - `mark`: the question mark in the scene that opens it (`name`, `at`, `face`, `reach`);
  - `lead`: the stops on the way there, written like those of `path`, each also with a `label` and `sources`;
  - `hub`: the thing itself, with `asks`: questions a visitor may put to it, each with its answer (`text`), `label` and `sources`;
  - `ways`: the roads onward, each with `name`, `hint` and its own stops. A stop may name another `phase`: the road then jumps in time;
  - `peoples` (optional): the groups of figures on a carving, by their number `d`. The model gives their places as `groups` in
    `walk-<phase>.json`, so a tap on the carving finds the group. `peoples_sources` is the source they share.
    A place may have several roads; the menu lists them all. Each group belongs to one road only.
  All of it speaks through the one caption at the foot of the picture; never add a second panel. The address
  `/place/<slug>/3d/?year=<year>&road=<id>` opens the road at its first stop without the start card, so a film can end on that same view.
- A phase with `bare: true` shows the carvings without paint.
- `stories`: videos about a phase, as `{"phase": "complete", "url": "..."}`. The start card then
  offers **Watch the story**. Link to a phase from a story with the permanent address.
- `frame`: plan metres, x to plan east, y to plan north, z up from the court, with the origin in
  latitude and longitude and the turn from true north.

### The first stops

Nobody has to know the place already. The first one or two stops say where on earth this is, in which year, who the people are, where they came from
and why they are here, in plain words and before any story starts. Say what they did not come for as well, if visitors are likely to think so.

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

What makes the next place quicker? This is the order that worked.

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
7. **Build, check, bake, look.** The phases of a place can bake side by side. Then look at every
   stop in a browser. The tests cannot see these, and we met them all:
   - a flat lid left inside a hall by a skin that was not cut through: stand in every room;
   - black blots in the sky: a point with no normal, where a round sheet closes to a point. Close ends with triangles;
   - blank house walls towards a square: ask which side is open, not which side is the edge of the block;
   - cloth that blows off a head: start it in its final shape and pin the crown;
   - a basin that shows sand instead of water: the solid under the floor has to be cut out too.
8. **Check the numbers of the bake.** `bake.py` prints how much of the grid lies inside walls. Around 20% is right for a house;
   half means that a shape was read at the wrong size.

### Walking on several floors and along slanting walls

`S.nav.floors` entries may carry `u`, the thickness of the floor: a visitor can then walk below it. `S.nav.bars`
are walls in any direction, `{ l: [x0, y0, x1, y1, r], z, h }`. A path stop is reached on foot from the start, so
stops on upper floors need the stairs in `via`.

### Settings of the view

`light.view` in `site.json` sets how clear the air is (`air`, 1 is a hazy plain), how far one sees (`far`), where shadows
are drawn (`shadow`), and the ground: `worn` (where grass is trodden), `fields` (where farmland starts), `wooded`
(scrub on slopes), `bare` (no grass), `mountain` ([x, y, radius, height]: plots of vines below that height, woods above, a bare top). A material with `water: 2` is open sea. `light.lamp` dims or
brightens the fires. `volcano` (x, y) says where the glow of an eruption stands.

A phase may stand in another light (`hours` in `site.json`, see [Stonehenge](#new-in-the-shared-viewer-with-stonehenge)). With `view.ash: 1` the sky is a volcano's cloud, stones and ash fall
wherever the sky is open, birds fall silent, and the mountain rumbles.

A material with `clean: 1` loses the stains of the scanned surface: for fresh plaster and paint. An atlas of flat paintings
needs no relief: `form` in the picture settings gives the size of a small form map.

### Walls from photographs

Where a painted wall survives, use it (see `tools/places/vettii/photos.py`, which is short enough to copy):

1. Pick photographs with a clear author and licence, taken straight on or at a mild angle, and evenly lit. Fetch each once, slowly.
2. For every piece of wall write down its four corners in the photograph and its size in metres. A picture of known size on the
   same wall gives the scale of the rest.
3. Fill lost plaster: `twin` copies the mirror image, `clone` sound plaster nearby. Never invent a figure; leave it out and say so.
4. `even` takes out sunlight and stains across a plain field, `tone` evens the colours between photographers.
5. In `walls.mjs`, `by` names the panels of one wall from left to right (`~` mirrors, `*1.4` widens). Lay the framed picture
   again on top from a closer photograph. Then credit everybody: in `sources`, on the cards, and in `photos/CREDITS.md`.

### Light stored for every spot

`bake.py` stores light on a grid of points two metres apart. That is too coarse for corners and doorways. A place can ask for more:
its `model.mjs` exports `fine(phase)`, which answers, for each element and material, how many metres one stored point may cover
(0: the grid is enough). `build.mjs` then lays those surfaces out flat (`spread.mjs`), and `fine.py` looks out from every spot and
stores what light arrives there. No graphics card and no Blender are needed. Rooms with small windows come out
streaky with the usual 64 rays: use `FINE_RAYS=512 FINE_QUALITY=99` before the command for the version that is published. The direct sun is not stored: the viewer draws it, so
its edge stays sharp and people throw shadows. The picture loads after the model, so nobody waits for it, and a far copy of a shape
falls back to the grid, which was worked out from the same sun and sky and so matches. The next section is the other
method, for what is looked at from close by.

A material with `stone` gets the beds, stains and healed cracks of the local limestone, worked out in the shader; `courses` adds the
joints of large blocks of that height, in metres.

### Film light for a corner

Where visitors stand close, plain surfaces and the grid of light are not enough. A corner can carry finished light, computed by
Blender (Cycles) from finely shaped pieces. In the House of the Vettii that is one bay of the
colonnade, and every statuette, post and trough round the garden, about 78 CE.

- `tools/places/vettii/film/boy.py`, `statues.py` and `column.py` shape the pieces; `stuff.py` holds the surfaces, written as formulas; `corner.py`
  puts them in the built house, under the same sun and sky as the walk, and computes one picture for each group; `pack.py` writes
  `corner.glb`, `corner-*.webp` and `corner.json`. Run them in that order, each with one work folder outside the repository:
  `python3 boy.py W`, `python3 statues.py W`, `python3 corner.py W bake columns 2048 16` (then `boys`, `ground`, `wall`, `statues`,
  `posts`), `python3 pack.py W`. It needs `pip install bpy xatlas`, and no graphics card: a group takes about ten minutes on four cores.
- The pictures hold the light that leaves the surface, not a finished photograph. The walk adds its own exposure and tone, so the
  corner fits the rooms round it at any brightness.
- `site.json`, `view.film`, names the corner for a phase. It loads after the rest and then takes the place of the plain pieces
  in the boxes under `instead` in `corner.json`. If it does not load, the plain pieces stay.
- Floor and wall lie as a thin sheet over the plain ones and fade out at their ends (`fade`), so that no edge shows.
- Look at every scroll and leaf against the light: a shape built inside out comes out black, because the light is taken from its back.
- Compute it again after any change of the house near the corner, of the sun, or of the shapes.

### People who may be seen from close by

The first people looked wrong before anyone could say why. Rendered alone, from three sides (`look.py`), the faults were plain: hair like a
striped cap with a ring round it, a neck hole with a torn edge, a jacket and a skirt instead of one garment, a belt that stood
off the body like a hoop, bare feet, and skin lit like cloth. What replaced them, in the order of what it gained:

- **Bodies that differ** (`body.frame`). `build=(muscle, weight)`, each from -1 to 1, `age` from 0 to 1, `tall` in metres, and `kin`, the shares of
  MakeHuman's three basic heads, give the large shapes; about five small ones under `face` make the person. Pick opposites who stand together:
  a stout man beside a thin one. The waist and the girdle are measured on the body. `stubble` darkens the jaw (.13 for a shaven man, .45 for days without a razor).
- **One cloth from shoulder to hem** (`dress.tunic`). It is woven flat, longer than the wearer and gathered by a cord, and it starts
  as a tube already laid in uneven folds below the arms. A cloth that starts smooth ends as a sack. Let the seams close for about
  30 frames before the arms come down (`wait` in `drape.fall`), or an arm slips out of its sleeve. `folds`, `half` (width) and
  `blouse` (cloth above the girdle) change the character. Keep hanging hands clear of the skirt, or they lift it.
- **Hair by locks** (`hair.py`). `locks` lays tapering strips from the crown outwards, each with its own bend, length and shade. Their
  tips make the hairline, and `trim` and `nape` say where the scissors stopped. `combed` draws long hair back to a knot, and
  `curls` adds the raised front of the Flavian ladies. For another people, change the crown, the length and the trim before writing anything new.
- **A girdle that follows the cloth** (`dress.girdle`): its size is read from the draped cloth at that height.
- **Sandals** (`dress.sandals`): straps raised out of the foot itself, about 3 mm.
- **A cloak that lies on the clothes, not in them** (`dress.around`): its points start outside everything worn below. The cloth below must
  have its faces turned outward, because the solver pushes to that side only.
- **Skin.** `people.py` bakes how much of the picture is skin or eye into the alpha of `people-colour.webp`, when a part has `kind`. The viewer
  gives skin a soft sheen and a warm edge between light and shade, and eyes a glint. Pictures without alpha look as before.

A part switches these on with `crop=True` and `tunic={}`; Persepolis keeps its figures until somebody rebuilds them.
Making one person takes 2 to 4 minutes on four cores. Run two at a time: a head in full detail needs about 2 GB of memory.
Ask what dress meant before decorating it: two narrow purple stripes marked a knight, so here only the visitor has them.

### The spoken guide, people at work and moving water

- **Guide.** Give every stop of `path` a `text` and a `know` (one or two sentences on how we know it). Then add
  `guide: { voice, pace, credit, respell }` and run `python3 tools/places/narrate.py <models> <slug>`. It writes one clip per
  stop and the second at which each sentence starts, for the captions. Run it again after a text changes; a test compares the
  words with the clips. The guide speaks only after the visitor chose it, can be paused, and gives way to plain text when the
  sound is off, when a clip does not load, or on "Read instead". With "reduced motion" set, it does not walk on by itself.
- **People.** `S.troupes.push({ path, speed, who })` for those who walk; let a path begin and end in a room that visitors do not
  enter, because people fade in and out there. With a single point it is someone who stays:
  `{ path: [[x, y, z]], face, bow, who }`; `bow: 0` stands and shifts weight, `.7` bends and works. Add `S.post` for them.
- **Water.** `S.jets.push([x, y, z, dx, dy, rise, level, width, ring])`: a thread of drops that flies from the mouth and falls into
  water at `level`, with rings there. The viewer draws it, so it costs no file size.
- **Three levels.** The evidence view shows *Found*, *Plausible* and *Imagined*. They follow from `evidence`: survives and excavated;
  reconstructed and disagree; illustration. The label of the site (confirmed, debated, unchecked, lead) stays on each card.
- **Rulers and time.** `phases[].rulers` and `civilization` put the moment into Chronoglobe: they show in the menu and on the
  sources page, with a way back to the globe in that year.

## The ruler: how good is a place?

The House of the Vettii was built to be measured against. Few places have better records: one excavator wrote down
nearly every room, height, painting and statue, and the house still stands. Use the same questions for every place.

| Question | What to aim for | House of the Vettii |
|---|---|---|
| Can each part be traced? | every part has a source, a label and a list of what we assumed | 40 parts, 20 sources, 102 written assumptions |
| Is it the right size? | rooms within half a metre of the best plan | rooms are read from the city map and set square, which moves a wall by up to half a metre |
| How much is known, not guessed? | say it in numbers | 24 of 40 parts survive or were dug out, 4 are reconstructed, 1 is argued over, 11 are illustration |
| Does it look like the best? | stand beside the Getty's Persepolis (persepolis.getty.edu) without looking poor | the rooms with the real walls and the garden court stand beside it; people come close, but their clothes do not move |
| Is there life? | people, plants, water, sound, a language | all five; the Latin is a computer voice |
| Can one touch the real thing? | two or more museum pieces, and one text in the original | three pieces, two texts |
| Can a child follow it? | a guided path of ten stops or fewer for the main date, in short sentences, read aloud slowly | ten stops, each about 20 seconds |
| Does it load fast? | under 19 MB on a computer, 11 MB on a phone, for one date | 18.9 MB, on a phone 7.8 MB |
| Does it run well on a phone? | 30 pictures a second on a real phone | **not measured yet** |
| Has someone who knows looked at it? | one specialist per place | **not yet** |

Then ask the last question alone: **would you send a student, a historian and a curious traveller there?** We took one small
area, the garden court of the Vettii, and answered it part by part.

| Part of the garden court | Verdict | Why |
|---|---|---|
| Plan, columns, basins, tables, statue places | ready | each piece now stands where Mau's list puts it (1896, pp. 36 to 41) |
| Water | ready | thin threads from pipes of known width; the height of the jets is ours |
| Planting | good, labelled as imagined | shoots with single, veined leaves, drawn by rule; nobody knows which plants stood in which bed |
| People | good at arm's length, still not portraits | hair, clothes and sandals were remade; clothes do not swing in walking, and faces do not move |
| Spoken guide | ready after one person has listened to it | checked by machine only |
| Walls of the colonnade | ready after a specialist has looked | photographs of the real panels; one design repeats, and the plants below are ours |
| The west bay, with the two boys, a trough and two columns | ready after a specialist has looked | finely shaped, with film light; posts, troughs and the pose of the boys follow a photograph of about 1896. The real boys are nude; ours wear a tunic |
| The other seven statuettes, all posts and troughs | ready after a specialist has looked | shaped after Mau's words, one by one, with film light like the west bay. Faces, folds and the stumps behind them are ours |
| Round basins, tables, double busts | good | right size and place, simple shapes, plain light |
| Speed on an ordinary computer and phone | **not measured** | we only have a machine without a graphics card |

What this place taught us:

- **Look for the first photographs, not only today's.** Brogi photographed the court soon after it was dug out, with statues and troughs
  in their places. His picture corrected us in minutes: our statues stood on round drums a little way off, the troughs were
  boxes in the wrong place, the boys looked past each other, and the lower third of the columns was smooth. Commons keeps such pictures in
  a category of historical images; browse categories there, because its search is often too busy.
- **Use the real thing where it survives.** We first painted every wall anew by code. Nineteen free photographs of the real walls,
  straightened by `photos.py`, did more for the house than all other work on it together.
- **A written description and photographs check each other.** Mau's report gives the size and the order of every picture, and says
  which hand it is on; the photographs show how the wall was divided. Side by side they showed that we had hung Hercules, Dirce,
  Hero and Ariadne on each other's walls, and Cyparissus on the wrong one.
- **Read the list again before calling a room finished.** The first version had the right statues at the wrong columns and six-armed
  fountains that never existed. The positions were in the report all along.
- **Ten good pieces beside one very good piece look bad.** When one corner had film light, everything round it looked unfinished at once. Raise
  a whole view together, and give the plain pieces the colour of the finished ones.
- **Let nothing cut a leaf.** Our leaves looked like torn paper, because the pattern on each card changed at an invisible line in the
  room. One number for each card, a stem, a midrib and a tilt for each leaf cured it, at no cost in file size.
- **Movement does more than detail.** A lady walking past, a gardener who bends and a thread of falling water changed the court
  more than any new surface.
- **Beside a real wall, our own painting looks like a poster.** What we still paint ourselves is made quieter and stained
  (`aged` in `paintings.py`), so that the eye is not pulled to the invented parts.
  It now also takes the grain of a photographed wall (`plaster`), and where a painted building is needed, one photographed in
  another room of the same house stands in for our own drawing (`Wall.seen`). The card says so.
- **Furniture counts as much as walls.** Plain couches made the best frescoed room look unfinished. The covers are laid by a
  cloth solver once (`vettii/couches.py`) and cost about 0.1 MB; pots, tables and the hearth are smooth curves in `vettii/vessels.mjs`.
  Read the excavator before drawing: Mau gives the raised ends of the outer couches and the one arched fuel store of this very hearth.
- **One phase may need its own weather.** The day of the eruption is the same house under another sky, and that was cheaper
  than new models.
- **Tell a tragedy by an empty room.** No bodies are shown. An eyewitness speaks instead.
- **Check a tool on a second and a third place.** The bake had read packed statues far too large. Nobody
  saw it before, but it spoiled every room here. It is fixed, and Persepolis has been baked again.

## House of the Vettii: sources and what still needs checking

- Rooms, heights, roofs, paintings and statues follow August Mau's report of 1896, which we read as scanned text. **Sogliano's
  full publication (1898) was not opened.**
- The plan is measured from the map of the Pompeii Bibliography and Mapping Project. We drew our own and copied nothing, but
  found no licence for the data. Asking its makers would be good manners.
- The walls of the yellow room, the room of Ixion, the great dining room (its lower part), the colonnade and the house shrine, and
  the picture of Ariadne in room d, are photographs of the real walls by three people on Wikimedia Commons, all CC BY-SA 4.0:
  see `tools/places/vettii/photos/CREDITS.md`. The pictures made from them, `relief-colour.webp` and `corner-wall.webp`, are under the same licence. All
  other paintings are ours, made by `tools/places/fresco.py` from the description.
- Filled in by us: lost plaster (from the mirror image of the same wall), the lost sky above Dirce, the plain top of the shrine.
  Left out: the other floating couples of the great room. A specialist should look at all of it.
- **Italy has its own rules for commercial pictures of state monuments** (the code of cultural heritage). The photographers' licence
  does not settle them. We read article 108, paragraph 3-bis, and decree 108 of 21 March 2024 on 28 December 2026 (not legal advice):
  sharing such pictures to spread knowledge is free where nobody earns from it, and no fee is due for publications open to all without
  payment. The ministry's own guidelines (Piano nazionale di digitalizzazione, circulation and reuse, 4.2.1) name websites with free
  access, without permission. The park's page is stricter: it speaks of permission for every reproduction. The law also wants such
  pictures shared so that others do not earn from them, so the source list says that commercial use needs the park's permission.
  Chronoglobe is free and earns nothing. **Before that changes, get the park's permission** (pa-pompei@cultura.gov.it), or take
  this place down. If the park asks us to take it down earlier, we do.
- Our choices for a map that children visit: the photographed walls are shown as they are, so gods, heroes and Cupids are nude as in
  any museum. Cupids and child statues that we made ourselves wear clothes, the Priapus by the door is covered, and the
  erotic pictures in the cook's room are left out. The cards say so.
- The neighbours, the furniture, the plants and all people are illustrations. Real plans of the neighbouring houses exist.
- Vesuvius has today's shape. The pumice depth at this hour is an estimate; the final depth is measured.
- The tune of Seikilos was written down from the usual modern reading, not checked sign by sign with the stone.
- The Latin follows the restored classical pronunciation. The voice is Italian. A Latinist should listen.

## Persepolis: sources and what still needs checking

- The plan, sizes and carvings follow Schmidt, *Persepolis I* (1953), which its publisher offers free
  as a PDF (CC BY-NC-ND). We read and measure it. We do not copy its pictures.
- Read, but not yet used room by room: *Persepolis II* and *III*, and *The Ritual Landscape at
  Persepolis* (SAOC 72, 2017). The buildings on the plain and the garrison quarter are not modelled.
- The sculptures and reliefs are our own, in the manner of the originals. A comparison with museum
  photographs by a specialist would improve them.
- Colour of the carvings: Schmidt (p. 82) left the background open; Ebbinghaus and others (2024) read Egyptian blue on
  the Apadana and the Palace of Darius, and no paint on the background of the doors of the Hundred Column Hall. We
  follow that. Blue paint is also known on a stone bull of the Hundred Column Hall. For columns, capitals, horns and cornices
  we found no statement in what we read. They are painted here as a guess, their cards say so, and the menu can turn all paint off.
- The text on the stairs of the Apadana (XPb) is the real one, in the signs of Noto Sans Old Persian (SIL Open Font License),
  spelled out by the usual rules of the script. The breaks between lines are ours. A scholar should check the spelling.
- The garden before the stairway is our own idea. Nothing has been dug up there.
- The heads of the gate's bulls are lost. Ours follow the bull heads that survive on capitals and at other doors.
- The hour is our choice: a summer evening, about a quarter to six, with the sun placed by the site's latitude. The
  carvings give no hour.
- The procession with gifts is an illustration. Dress, gifts and animals follow the Apadana stairway (Schmidt,
  pp. 85-90). Its way, pace and size are ours.
- The gift-bearers: groups 4 to 18 of the 23 stand on the main wall in Schmidt's order (pp. 84-90), with fewer people than
  the originals and without lances, shields and skins. Not made: groups 1 to 3 on the inner wall of the outer stair and 19 to
  23 on the front of the inner stair. The quarry's place and shape are ours; how it was worked follows Schmidt p. 57.
- To check: whether the unfinished double-bull capital that Schmidt saw northeast of the terrace is still there, and the
  wages in tablet 24 against newer readings than Cameron's (1948).
- Gardens and water (`tools/places/persepolis/garden.mjs`): no garden bed has been found on the terrace.
  Schmidt was sure that gardens existed there (p. 42) and leaves open whether the courts by the Harem were
  gardens (p. 255). Their stone channels copy the garden of Pasargadae. On the plain, the ditch grid follows the
  magnetic survey by Boucharlat, De Schacht and Gondet in kind, direction and plot size, not line by line. Plants come
  from the carvings, the seedling tablet PFa 33 and lake pollen. To check: Mousavi 1992 on the pool garden
  south of the terrace, read only through Garrison 2017, and which birds the tablets name.
- No qanat is shown, because none is proven at Persepolis. The place file says so under `not_shown`.
- The voices (`tools/places/persepolis/voices.py`): the texts of Xerxes' gate inscription (XPa) and Darius' tablets from the
  Apadana (DPh) follow Livius, and their sounds follow de Vaan and Lubotsky (2011),
  typed in phonetic script and spoken by Piper with the voice `fa_IR-ganji` (trained on CC0 recordings). Stress is our guess.
  A scholar of Old Iranian should listen to it before we call it more than an attempt. The crowd is an
  illustration: shuffled syllables of the inscriptions, with no meaning.
- Wall heights, the high windows and most colours are estimates. Each is listed under `assumed`.

A place may ask `fine.py` for more in the `light` part of its `site.json`: `"spots": {"rays": 512, "quality": [100, 100]}`. Quality 100 packs the light without loss; below that, dim walls show faint coloured patches, because the viewer brightens them. Rooms lit
only by small windows come out streaky at the usual 64 rays. Above 64, each fire also gets a width, so its shadows are soft.
`FINE_WORKERS` (4) sets how many jobs run side by side. In the same part, `fine` is the number of rays `bake.py` sends from points
indoors, and `flame` under `view` is the size of a flame (1 for a brazier, .13 for a lamp).

## Teotihuacan: sources and what still needs checking

- Sources, labels and assumptions of the painted house of Tepantitla are in its `place.json`. The heights of walls, doors and roofs are our guess.
- The walls carry photographs of the real paintings: see `public/places/teotihuacan/photos/CREDITS.md`.
- **Mexico asks for a permit for commercial reproduction of its monuments** (federal law on monuments, article 17). Chronoglobe is free
  and earns nothing, so we read this as not asking for one (28 December 2026, not legal advice). Congress passed a new version of the
  law in December 2026: check it once it is in force. **Before the site earns money, get INAH's permit** (form INAH-01-004,
  tramites@inah.gob.mx), or take this place down. If INAH asks us to take it down earlier, we do.
- Nobody has listened to the whole guide, and no real phone was used.

## Amarna: sources and what still needs checking

The house of the vizier Nakht, K.50.1, after the report of the dig of 1922 (*The City of Akhenaten* I, 1923).

- The plan is measured from the printed drawing. Heights are estimates, except where a record says otherwise.
- The position on the globe is unchecked: it is a ruin marked "House" on OpenStreetMap that fits the description but not the size.
- The upper floor can be switched on and off, because the report itself gives both opinions.
- The garden is a guess after another great house. We found no list of plants dug up in a house garden at Amarna.
- The house was dug again in 2024-26. We could not open those reports; they may correct the plan.
- The music (`music.py`) is invented. The three Egyptian words (`words.py`) follow cuneiform spellings found at Amarna. Neither
  clip, nor the guide, has been listened to by a person yet.

## New in the shared viewer with Machu Picchu

All of it is optional: a place that does not ask for it looks as before.

- `forest` under `view.ground`, `[x, y, clear radius, height where the trees stop]`: cloud forest on far slopes, with crowns shaded towards the sun and bare, streaked cliffs where the land is steep.
- `S.nav.mask` in a model, `{ x0, y0, step, rows }`: where no tufts of grass grow (one bit a point, four to a letter), for places with many houses and ways on grass.
- `llama`, `llama-load` and `llama-brown` can walk in a `troupes` group.
- Terraced land: `terrain.py` keeps the lines where the ground may jump, and `land.mjs` puts a leaning stone face on each. Where two such lines meet, a sheet of earth lies below, or the sky would show through.
- `relief` under `view`, `{"box": [west, east, south, north], "mist": [how thick, height, how fast it thins above, how uneven]}`: real mountains round a place. The viewer then loads
  `relief.webp` (0.44 MB, 0.22 MB for phones), which holds the slope of the land within 2 and 15 km, the shadows the mountains throw, how much open sky each spot sees, and the river; outside `box`, where the
  model's own ground ends, land and trees take their light from it. With `forest` the slopes also get rounded tree crowns (drawn when the page loads, no download), streaked cliffs with scrub on the
  ledges, and mountain grass above the trees. `machu-picchu/relief.py` makes the file, and the heights for the model, from Copernicus DEM and the rivers of OpenStreetMap. It also shows two traps: a
  30 m height grid cuts sharp summits off (Huayna Picchu by 140 m), and water that always takes the steepest of eight ways leaves a fan of straight gullies. Run it again when the hour changes.
- `fitted()` in `machu-picchu/masonry.mjs`: large stones cut to fit one another, each a shape of its own with crooked joints and rounded rims. For walls a visitor walks up to.
- `start.above` on a phase in `place.json`: the visit opens with a flight. `{"from": [x, y, z], "look": [x, y, z], "secs": 12}` in plan metres: the picture starts at `from`, looks at `look`, and
  sinks to the eyes of the visitor, who already stands at the start. While the start card is open the place is seen from above and the card sits low; the flight begins when the card closes, and the guide speaks
  on the way down. A tap or a key makes it quicker. Optional: `over`, the middle of the shadows during the flight, and `r`, how many metres round it they reach (250). Visitors who asked their device for less movement stand on
  the ground at once. The viewer keeps the flight steady: each picture is laid over the last ones (`GLIDE` in `render.mjs`), shadows and grass at the landing are made ready before it starts, and the
  sharpness is tried behind the start card and then kept. `__film(t, dt)` draws the next picture of the flight, to compare neighbours. Choose `from` so that the whole place fits in the picture, and look at it with `__fly(t, n)` in the console (`t` from 0 to 1).
  `by`, `[[x, y, z], ...]`: way-points for a long flight; it then follows a curve through them and no longer keeps clear of roofs by itself, so look at it along the whole way. `then`: what the eyes turn to during the first half, if the flight starts with a wide view (`look`) and goes on to a smaller thing. `turn`, `[.25, .92]`: from when to when the eyes turn from there to where the visitor will look on the ground. Every time of every place needs a flight (a test asks for it).
- `aloft` under `view` in `site.json` (and the same in `light.json`, since `bake.py` copies it): the look from high above. It is full at 50 m over the ground, gone at 5 m, so the walk stays as it was made.
  `clouds`, `sea`, `fields`, `roofs`, `town`, `horizon`, `zenith` as in `vista`; `air`, `mood`, `cloud`, `exposure`, `fill` (strength of the drawn sky's light beyond the stored light) are what these become up there;
  `land` `[lowest, highest]` ground that has fields; `green` 0 to 1, how lush; `life` 0 to 1, how much lies on roofs and open ground; `tops` `{"plaster": 1, "ground": 2, "street": 3}`: which materials
  carry it (1 a flat roof, 2 open ground, 3 a paved street with people, 4 the painted slopes of a pyramid, 5 a tiled roof); `more`: the times that have an `afar-<time>.glb`. A place that already has `vista` needs no `aloft`.
  Air to look through: `low` [how thick, how high it reaches, height of the ground], a mist in the low places; `wisps` [how thick, their height], thin cloud below the camera's start;
  `clear` [x, y, how far], a spot that both leave clear, so that the place itself is always sharp. `hearths` [how many, how high, how thick]: smoke over houses marked `neighbours` whose
  material is a flat roof. Mist and smoke are guesses: say so under `assumed`. Look at the result: L'Anse aux Meadows, Machu Picchu and Stonehenge looked better without more mist.
- `tools/places/<slug>/afar.mjs`, if a place has one, builds what is seen only from the air: the rest of a city, a river, the far side of a pyramid. It exports `materials` and `build(S, place)` like `model.mjs`.
  `build.mjs` writes it to `afar-<time>.glb`, apart from the model, so the stored light stays valid and nothing has to be baked again. New elements there carry `"afar": true` in `place.json`, with sources and `assumed` like
  any other. The viewer hides them below 3 m. Examples: `amarna/afar.mjs` (the Nile, more houses), `teotihuacan/afar.mjs` (the great street, the Pyramid of the Moon).
- `deep` on a layer in a place's `surfaces.json`, in metres: the joints of that wall lie so far behind its stones. The height of the stones is the blue channel of the layer's form picture. Only faces that look along
  one of the axes of the shape get it, it fades beyond 11 to 22 metres, and phones take fewer steps.
- `tilt` on a copy (`S.put`): leans it before it is turned, for things that lie on a roof. `bake.py` follows it.
- `node tools/places/overlaps.mjs <slug> <phase>` lists where one material runs into another. `apart` in `model.mjs` says which may not meet, `allowed` takes out what is meant (a peg in its wall).
- `build.mjs` stops with an error when a shape holds a corner that is not a number: such a shape is silently not drawn.
- `nav.falls` and `nav.rills` in a model: water that falls into basins and runs on in channels (`falls.mjs`). A fall is `[x, y, floor of the basin, direction the
  water runs, height of the spout]`, a rill a line of `[x, y, z]`. Jet, basin, drops and wet stone are made in the browser and cost no download. They are drawn
  over the finished picture, within 60 m and only while in sight. The same list feeds the sound (`water()` in `sound.mjs`): the nearest fall by itself, the others behind it.
- `streak: 1` in a material of `site.json`: rain streaks and lichen on bare rock.
- `crag()` in `machu-picchu/rocks.mjs`: a mass of split granite from its outline seen from the front. `mason()` there lays fitted stones against it.
- `row` in `machu-picchu/land.mjs`: one even fall for a row of basins; walls and kerbs stop short of it and each basin gets a sunk place in the ground.

## Machu Picchu: sources and what still needs checking

A morning in June, about 1450 (16 guided stops; the first two say where this is and why it was built), and the ruin of today (4 stops).

- Plan: footprints of the buildings, ways and walls from Overture Maps and OpenStreetMap (© OpenStreetMap contributors, ODbL). Heights: Copernicus DEM GLO-30. The 30 m grid is too coarse for terraces, so `terrain.py` works out their steps from the mapped lines; single heights are therefore ours.
- Everything is modelled by us. There is no photograph and no scan in the model, and none was traced. The four museum pieces are public domain pictures of The Met. We found no rule in Peruvian law, or in the ministry's published lists of permits and fees, that covers a model of our own (28 December 2026, not legal advice).
- Measures of the fine buildings: Bingham 1913. Water, terraces and drains: the papers of the Wrights and later engineers. People: Salazar and others 2023, Burger and others 2021. All sources, with what each supports, are in `public/places/machu-picchu/place.json`.
- Guesses: roofs, their poles, ropes and heights, where each single stone lies, which house was used for what, crops on each terrace, clothes, colours, where people and animals stand, the block on its rollers, the jars and offerings, and the roof of the tower, which stands on posts here so that light comes in.
- Debated, and said so in the guide: the season of the king's visits, the two basins, the Intihuatana, the Sacred Rock as a likeness, the condor, the tower and the sun, the original name of the town.
- The mother and her daughter are real people from one grave; that they lived in this house is our invention, and the guide says so.
- Simplified: the sixteen fountains stand at even distances, the cave, the condor rocks and the basins are built after the look of the real ones, without measurements, the sound of the water is made by computer, the ruin of today is not a survey of each wall, and what was rebuilt in modern times is not marked.
- The murmur (`voices.py`) shuffles syllables of Quechua words. No speaker of Quechua has heard it. The music is ours.
- To check: no specialist has read the texts, nobody has listened to the whole guide, and no real phone was used.

## L'Anse aux Meadows: sources and what still needs checking

The Norse camp in Newfoundland in 1021 CE, with the empty terrace of about 1000 CE before it and the grown-over walls of 1960 after it.
`plan.py` reads the plan of the buildings, `terrain.py` makes the land, `turf.mjs` the turf walls and roofs, `things.mjs` and `boats.mjs`
the loose things, `soil()` in `land.mjs` the map for the living nature, `life.mjs` who stands where, `people.py` the eight people in Norse dress and `voice.py` the verse.

- The year comes from three pieces of wood cut in 1021 (Kuitems and others, 2022, CC BY 4.0). `plan.py` traces the site plan printed
  with that paper. To run it again, put the picture `41586_2021_3972_Fig4_ESM.jpg` in its work folder first.
- The plan is accurate to about 10 m on the globe. Doorways are cut to 1.1 m so that a visitor fits through.
- Only the lowest courses of the walls were found. All heights, roofs and frames are our guess, after the reports and Icelandic turf houses.
- Which plants grew where, the ships, the drying racks and the log bridge are guesses. The loose things are common Norse goods, except
  the few that were really found here, which are marked as finds.
- That the camp was a base for exploring and for fetching wood, and not a farm, is Birgitta Wallace's reading: no barns were found.
- The brown pools in the bog, and every plant, puddle and footprint, are placed by us.
- The verse is Hávamál 68, written down some 250 years later. A computer speaks it with a modern Icelandic voice (Piper, "steinn", trained on
  Talrómur, CC BY 4.0) from a phonetic text of ours. No specialist has checked the sounds.
- Parks Canada lets its web texts and pictures be reproduced for non-commercial use. We copy none of them, and use no official symbol. We
  found no rule that asks permission for a model built from published research (28 December 2026, not legal advice).
- Nobody has listened to the whole guide, and no real phone was used.

## New in the shared viewer with Stonehenge

All of these are optional. A place that does not ask for them looks as before (checked against Persepolis, Amarna and Teotihuacan).

- `hours` in `site.json`: another hour of the day for one phase, `{ "<phase>": { "light": {...}, "view": {...} } }`. Only what differs is written; `bake.py`
  and `fine.py` compute that phase with its own sun, sky, light box and lamps, and the viewer changes to it.
- `onward` in a phase of `place.json`: at the end of its guided path a button leads to the next phase, `{ "to": "<phase>", "say": "Go on to the stones" }`. The
  phase that has `onward` is where the place opens, so one story can run through two times.
- `turf` and `tufts` under `view.ground`: grass that covers open land, with bent, dry blades. Boxes in `bare` keep paths and yards free of it.
- `S.nav.smoke` in a model: smoke over fires and out of roofs, a list of `[x, y, z, height, how thick]`.
- `lamp` in `site.json` may be three numbers (red, green, blue), for firelight that would otherwise turn a room red.
- What a place is famous for belongs in the first stop of the guide. The walk opened in the village at first, and visitors missed the stones.
- `strands.mjs`: hair and straw as real strands, grown on a shape when the place loads, so nothing is downloaded for them. For animals: `view.fur` in `site.json`, by shape: `n` strands, `long`, `wide` (metres), `lift` (how far they
  stand off the skin), `stray`, `tone` [darkest, brightest], `mane` [half width along the back, how much longer], `clear` (no hair below this height), `nose` (none in front of this). For roofs: `strands: {...}` on a material in `model.mjs`,
  with `blunt` and `down` for cut straw that points down the slope. Phones grow half of them.
- `view.hearth: true`: outdoor wood fires with several tongues, and smoke without bands. `pebble` in the settings of the living nature: `[layer, metres, how pale the soil, how much broken chalk lies in it]`.
- `start.above` on a phase in `place.json`: the visit opens with a flight. `{"from": [x, y, z], "look": [x, y, z], "secs": 12}` in plan metres: the picture starts at `from`, looks at `look`, and
  sinks to the eyes of the visitor, who already stands at the start. While the start card is open the place is seen from above and the card sits low; the flight begins when the card closes, and the guide speaks
  on the way down. A tap or a key makes it quicker. Optional: `over`, the middle of the shadows during the flight, and `r`, how many metres round it they reach (250). Visitors who asked their device for less movement stand on
  the ground at once. The viewer keeps the flight steady: each picture is laid over the last ones (`GLIDE` in `render.mjs`), shadows and grass at the landing are made ready before it starts, and the
  sharpness is tried behind the start card and then kept. `__film(t, dt)` draws the next picture of the flight, to compare neighbours. Choose `from` so that the whole place fits in the picture, and look at it with `__fly(t, n)` in the console (`t` from 0 to 1).
- `public/places/<slug>/surfaces`: a place's own materials (`tools/places/stonehenge/surfaces.py`), beside the shared ones.

## Stonehenge: sources and what still needs checking

The finished stones at midwinter sunset, where the walk opens, and the village at Durrington Walls on the morning of the same day, about 2500 BCE; also the first ring (about 2900 BCE) and today's ruin.

- Everything is modelled by us from published plans, measures and reports. There is no photograph and no scan in it, neither from English Heritage nor from anybody
  else, and none was traced. English Heritage asks for consent before photographs taken at its sites are used commercially; that does not touch this work (28 December 2026, not legal advice).
- Land: open elevation data (`terrain.py`). The village and the stones stand about three kilometres apart; the visitor goes from one to the other with a button.
- Guesses: heights of the timber posts, roofs, clothes, colours, hair, the number of houses in view, where people and animals stand, and the music. Each is listed under `assumed`.
- Debated, and said so in the guide: stones or posts in the Aubrey Holes, when the bluestones were set in the double arc, whether the circle was ever complete, and the idea that wood stood for the living and stone for the dead.
- The fallen stones of today are placed by eye, not from a survey.
- Nobody knows the language. The murmur (`voices.py`) is made of invented syllables.
- To check: the volume on Durrington Walls that is announced for 2027. No specialist has read the texts, nobody has listened to the whole guide, and no real phone was used.


## Carthage: sources and what still needs checking

The two harbours on a morning about 150 BCE, the town and the hill Byrsa on the afternoon of the same day (149), the siege (147), the channel with
slips about 300 BCE, and today. It opens at the merchants' quay; buttons lead on to the town and to the siege.

- Everything is modelled by us from published measures and descriptions. There is no photograph, scan or traced plan in it, except two museum pictures
  behind the `finds` marks, which The Met gives away free. Tunisia's heritage code (law 94-35) was read in 2026: we found no rule that holds back a free site
  with its own models. This is our reading, not legal advice; read it again before the site earns money.
- Main sources: Appian, Punic Wars 93 to 131, who used Polybius, an eyewitness; what the British dig of the 1970s published about the island (Hurst); the French
  dig on Byrsa (Lancel); the wreck of Marsala. `place.json` lists all of them with what each one supports.
- Measured: the size of the ring and the island, the width of the berths, the slope of the ramps, the outline of the admiral's building, the plan of the houses.
- Guessed: where the square and the temples stood, the pattern of the town, which house stood where, heights and roofs of the sheds, the double wall, the ships' colours,
  the lie of the old shore and of the mouth dug in 147. Each is listed under `assumed`.
- Debated, and said so in the guide: whether the stone sheds are older or younger than the war with Hannibal, how many ships they held, houses of six floors, the
  tale of the oxhide, and above all the Tophet, where both readings are told and nothing is acted out.
- Land: open elevation data (`terrain.py`), changed by hand near the old shore.
- The Punic line is from the comedy Poenulus of Plautus (`voices.py`). Copyists handed it down badly; no specialist has checked our sounds.
- `tools/places/carthage`: `terrain.py`, `surfaces.py`, `sculptures.py`, `people.py`, `voices.py` and `music.py` write what `build.mjs` does not.
- To check: Hurst and Stager's paper of 1978 could not be opened by us, so measures come from later summaries. No specialist has read the texts, nobody has listened to the
  whole guide, and no real phone was used.
- After Sajjad's walk (29 December 2026) the houses, storehouses, walls and towers were built again (`facade.mjs`): uprights with small stones between, deep windows, framed doors,
  beam ends, rooms to look into. Doors, thresholds, hollow cornices and this way of building a wall are known from digs; windows, shutters, balconies, lofts and hoists are ours.
- `hammers.py` makes the hammering heard near the new ships in 147 BCE (Appian, section 121). Nothing was recorded.
- Quays and the feet of the sheds go down to the bed of the harbour, because the water is clear enough to see them. A sheet that ends in the air shows at once: run `floating.py` (Petra's branch) here too.
- The houses round the square have windows, floors, balconies and stone feet on every side, and broad kerbs lie on the slope below them. All of this is our guess, as is the clay on the roofs of the ship sheds.
- `vista` under `view` in `site.json` is the look from afar: shadows of clouds that drift, fields, orchards and hedges outside `town` (Appian, section 117, tells of the gardens and hedges of Megara; where each one
  lies is invented), roofs that differ, and a `horizon` and `zenith` of its own for a clearer sky. A place that doesn't set it stays as it was.
- On a phone the card before the walk stands above the row of dates (`--years` in `viewer.css`), for every place that opens with a flight.
