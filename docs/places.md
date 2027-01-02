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
| `public/places/<slug>/fine-<phase>.webp` | the same light, stored for every spot on walls, floors and columns. Optional. Built by `fine.py` |
| `public/places/<slug>/sculptures.glb` | guardians, capitals and other statues, each in a near and a far version. Built by `sculptures.py` |
| `public/places/<slug>/piece-*` | showpieces sculpted finer than the rest. Optional. Built by `pieces.py` from `pieces.json` |
| `public/places/<slug>/crew-*` | figures that belong to one building, with pictures of their own. Optional. Listed as `crews` in place.json and fetched when a visitor is within `near` metres: `who` holds shape, x, y, z, turn and size, `things` the shapes that are no people, `reading` the reading they belong to, `solids` what blocks the way. The model and its stored light stay as they are. Example: `persepolis/treasury_people.py`. In the colour picture, alpha says what the surface is: 255 cloth and coat, about 180 skin, about 105 an eye, about 38 polished metal (`tools/places/amarna/royal.py`) |
| `public/places/<slug>/people.glb`, `people-*.webp` | the people, near and far, with one picture for their colours and one for their folds. Built by `people.py` |
| `public/places/<slug>/relief-*.webp`, `reliefs.json` | carved and painted panels. Built by `reliefs.py`: figures are shaped in 3D (`relief_people.py`, `relief_court.py`, `relief_furniture.py`, `relief_beasts.py`), then pressed flat (`press.py`) |
| `public/places/surfaces/` | stone, plaster, brick, wood, earth and cloth, for every place. Made by `tools/places/textures.py` from CC0 scans |
| `public/places/nature.mjs`, `tools/places/nature.mjs` | living nature: grass, mud, shingle, water and solid wood (see below) |
| `public/places/<slug>/nature-<phase>.bin.gz` | how bare, wet, grown and stony the ground is. Optional. Built |
| `public/places/strands.mjs` | hair on animals and straw on roofs, grown on their shapes when the place loads (see below) |
| `tools/places/<slug>/model.mjs` | the building code: measurements in, shapes out. `materials` are for every phase; `added` (`{ phase: { name: ... } }`, optional) for one alone, so that the other phases, and the light stored for them, stay as they are |
| `tools/places/<slug>/terrain.json` | the ground, cut once from Copernicus DEM by `terrain.py` |
| `tools/places/<slug>/site.json` | the hour and the light: sun, sky, haze, colour, exposure. `bake.py` copies it into `light.json`. `"solid": true` has `build.mjs` turn poles, trunks and rods right side out and close their ends (`solid.mjs`); bake the light again after setting it |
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
No published plate or photograph of the site is copied: sculptures and reliefs are drawn by code from
measurements and descriptions.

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

A face is drawn from its front only. Turned the wrong way, a pole is an open gutter and a roof loses its edge, so that its tiles hang in the
air. `python3 tools/places/backs.py <place> [phase]` (numpy, embreex) looks round from the guide's stops and from open ground near them and
lists every shape that a visitor would see from behind. It also lists surfaces that lie in the same spot, where the picture
flickers in broken triangles. Two switches in `site.json` repair most of it when the place is built (`solid.mjs`):
`"solid": true` turns poles, trunks and rods right side out and closes their ends, and `"both": ["element|material", ...]` gives thin things
that hang in the open a second face. Both change the model, so bake its light again afterwards.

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
7. Run `build.mjs`, which writes `nature-<phase>.bin.gz`, and `bake.py`, which copies the settings into `light.json`. A date with other land gives its own `nature` under `hours.<phase>.view` in `site.json`.

| Setting | What it does | Default |
|---|---|---|
| `soil` | tint of bare earth (red, green, blue), and how plain the prints of shoes in it are; `0` for a land without people | `[1, 1, 1, 1]` |
| `slope` | tint of the rock that shows on steep ground: takes the moss out of it in a dry season | `[1, 1, 1]` |
| `thick` | how many times more blades of grass a phone draws. Short spring grass on dark soil needs about 3 | `1` |
| `growth` | height in metres of low turf, tall grass and sedge | `[.11, .40, .34]` |
| `away` | height of the eye in metres from which no blade is drawn. From high up blades are smaller than a point and only sparkle | not set |
| `green`, `straw`, `sedge` | colours of fresh, dry and bog growth. Change these first for another climate | late summer in the north |
| `gust` | strength of the wind | `1` |
| `level` | how bright the place's own pictures of turf (number 8) and soil (number 7) are on average. A place with pale pictures of its own needs its own numbers, or its grass land turns yellow | `[.13, .075]` |
| `beyond` | how much of the grass goes on outside the map, 0 to 1. A map that ends above a deep valley needs `0`, or grass hangs in the air there | `1` |
| `sea` | height of the sea in metres. Without it no beach gets wet | none |
| `waves` | length (smaller is longer), steepness, unused, how far the swash climbs | `[.62, .30, 0, .10]` |
| `brook`, `pool` | the same for flowing water (unused, steepness, speed, fineness across) and still water | |
| `soak`, `deep` | what sea water swallows of red, green and blue in a metre, and its own colour | clear and cold |
| `only` | `"water"`: only the water comes alive; the ground stays as the place draws it and no grass grows. The map of the ground can then be a stub | none |
| `calm` | from 0 to 1, for harbours and lakes: no glitter far away, softer mirror images, hardly any foam | `0` |
| `smooth` | from 0 to 1: a far shore is mirrored in the water only faintly. Without it, a shore some 50 m away can show as torn grey bars | `0` |
| `lanes` | from 0 to 1: seen from high up, lanes of wind on the water and sparks of sun that swell and fade | `0` |
| `peat`, `peatdeep` | the same for brook and pools. Lower numbers give clear water. Give the bed shingle and not much wet in the map, or puddles are drawn under the water | brown bog water |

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
- A place opens as soon as its model, its light and its colours are there. The people and the grain of the surfaces come after that (`rest()` in `render.mjs`), and
  whoever lost the connection meanwhile gets them on the next try. On a phone that is 3 to 7.5 MB before the place opens.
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

## How the guide behaves

- **Picture, words and voice agree.** Choosing a stop shows its title at once, with "On the way there" and **Skip the walk**. The text and the voice
  begin when the visitor stands there and faces the thing. Choosing another stop on the way ends the earlier walk and its clip. A stop chosen while the
  opening flight is still in the air ends the flight; only the first stop is told on the way down. With reduced motion there is no walk at all.
- The guided walk and the flight go by the clock, so a slow computer shows fewer pictures of them but does not take longer.
- **Explore stories** on the start card and in the menu lists the `roads`. A guided stop within 18 m of a road's `mark` offers its question too.
  A road that was entered from the guide keeps a button back to the very stop the visitor left.
- **One guide leads through every date.** "Walk with the guide" starts at the time the place opens at, goes back to what came before and then on to what came after,
  so the whole picture grows round the place at its height. The last stop of each date has a button to the next one, and the voice goes there by itself. Each new date begins
  with its flight from above. The count says "9 of 9, part 1 of 4". Whoever begins at another date is led forward in time first, and then to the earlier dates not yet told (`following()`): from 2019 to today, not back to 1258.
- `story` in `place.json` sets another order, as a list of every phase's `id` (Stonehenge: the stones, then the village on the same day, then back to 2900 BCE). A `story` in order of time (One Hill) goes on from the date where a visitor came in, and only then back to the earlier ones.
- `invite` in a phase says in a few words what waits there ("the day the king founded this city"). The button puts the date before it. `onward.say` wins when the next date is the one it names.
  Never let a spoken line name "the next date": the two orders differ.
- **Start from the beginning** is always there: on the start card, and at the top right for the rest of the visit. It tells every date in order of time, from the earliest.
  Phases therefore stand in that order in `place.json`.
- A date without guided stops of its own still belongs to the story: it gets one stop, with the words of its date.
- A date left behind goes out of memory (`free()` in `render.mjs`): a phone keeps one, a computer two.
- **Listen, Read, Look** stand in every caption, always in sight. Listen: the words pass by as captions. Read: the whole text. Look: one line with the title, the voice goes on and the picture is free; from there
  "Hide everything" leaves the picture alone, with one button (or Escape) to bring all back. The line above the title counts: part 1 of 4, stop 3 of 12.
- **Lift the visitor within a stop** (Notre-Dame, last stop): an entry of `shows` with `from: [x, y, height]` raises the camera from the ground to that spot at its sentence, looking at `look`; `by` lists the points of the way from the top down, `secs` how long it takes, `offer` the words of the button
  for those who read instead of listening. The next entry without `from`, a step, or the button brings them down again. With reduced motion it is a cut. Check that nothing stands in the way.
- **Short years**: on a narrow screen a long date in the row shows only its year, if no other date there has the same one.
- **`sure` on a stop**: one short line under the title that says what is written down, what is rebuilt and what is imagined, such as "Documented event · Reconstructed hall · Imagined figure". A tap opens the `know` of the stop.
- **`welcome`** in place.json: `{text, guide, begin, free}`, the words of the first card and of its three buttons (the guide, all dates in order of time, walking freely).
- **`stay: true`** in place.json: who walks freely and taps another date stays on the spot and keeps the direction, and the old time melts into the new one. `Walk.kept(…, loose)` finds the ground of that date, at most six metres aside.
- **People who stay where they are but are alive**: `S.troupes.push({ path: [[x, y, z], [a step ahead]], speed: 0, idle, who: [[shape, 0, 0]] })`. idle 1: looks about; 2: treads a board; 3: works, bending; 4: dances. See `lively` in `todaiji/life.mjs`.
  They are drawn again in every frame: use it for those near the way, not for a crowd of hundreds.
- **Painted timber**: `wood: [...]` together with `paint: .34` on a material. The grain of the solid wood, along each beam, stands through the paint; `paint` says how strongly.
- **Smoothness while turning** (render.mjs, `draw`): a moving picture is blended with the one before it, moved to where it now belongs; near shadows are drawn round the visitor, not in front of the view, so that turning never draws them again; on a slow
  device the view first drops its costliest finish (`lean`) and only then its sharpness.
- The last stop (`cg_walk_<slug>`) and the wish to read rather than listen (`cg_read`) are kept on the visitor's device and nowhere else. The start card then
  offers to go on from there, and the menu can forget it.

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
  - `follows`: the id of a piece with readings. This piece then stands and goes with it, and has no switch of its own.
  - `unroof` on a reading that takes a building away: `boxes` [x0, x1, y0, y1] and `like` [x, y, z]. Light stored inside the building is replaced there by the light of that open spot. Flames and smoke
    (`[x, y, z, height, density, element, reading]`) go with their reading too.
  - `phases`: `absent`, `started`, `standing` or `ruin` in each phase
- `sources`: `opened` is `yes`, `excerpt` or `no`.
- A visit opens at the phase of the globe's year. If that phase has no guided path, or is the last one (`to` is `null`), it opens at the place's main phase: `complete`,
  or without one the first with `onward`, or else the one with the most stops,
  unless the year is exactly the phase's own `year` (picked on the time line). "Guided path" leads there from a phase without stops.
- At every phase the guided path starts at its first stop, also when the visitor changed the time in the middle of the place. Once begun, it picks up at the nearest stop; after its last stop it starts anew.
- `path`: guided stops for each phase. `via` points are the way there, in plan metres. `lens` (1 to 2) narrows the
  view at a stop, like a longer lens. `eye` (1.5 or so) brightens the picture at a stop whose dark painting must be read. `text` tells it and `know` says how we know it, in a sentence or two. `shows` (optional)
  is what the guide turns to while it speaks: `on` (how the sentence begins), `look`, `lens`, and `find`, the id of a museum
  piece or a text, which then appears on the caption.
  A stop with `far: true` lies too far off to walk to: the guide sets the visitor down there, and the way goes on from there. A visitor can walk
  1,100 m from the middle of the plan, and 500 m from where the date begins; `S.nav.reach` in the building code sets another limit.
- Changing the year keeps a visitor on the same spot, so that two dates can be compared. Is that spot more than 150 m from the start and every stop
  of the new date, in a wall, under the earth or on ground of another height, the visitor goes to that date's own start (`kept` in `walk.mjs`).
- `guide` (optional): the spoken guide. `voice`, `reader: "sentence"`, `pace` (.84 is calm), `credit` (it must say that this is a computer voice) and
  `respell`, how to say numbers, dates and names. After any change of words run
  `python3 tools/places/narrate.py <models> <slug>`; a test compares the clips with the text. The clips are fetched one at a
  time, and only after the visitor asked for the guide. Without sound, on "Read instead", or if a clip fails, the page shows the
  whole text. The guide also reads the cards of the `roads`; `tools/places/guide.py` lists every clip.
  `reader: "sentence"` means that `tools/places/speech.py` found the sound of each word from its sentence ("they live here", "live
  birds"; "one read it", "we can read it"). Guides recorded before 30 December 2026 lack it and say about one word in eight in the
  wrong form, mostly "the", "a" and "to". To mend one, add the line to its `guide` and record it again. Names go in
  `tools/places/pronounce.txt`; a word that still gets its other sound goes in `tools/places/phrases.txt`.
- `marks` (optional): the line on the ground. Each has a `name`, an `outline` in plan metres, the `elements` it stands for,
  `phases`, and `found`: `true` draws an unbroken line (the building stood right here, by the plan of the dig), `false` a broken
  one (it stood about here). Everything else a visitor sees without a line is an educated guess; list those parts in `guessed`,
  and their cards say so. For what is not built yet, give `to_come: true` and `rise`: thin lines of light in the air, upright at
  `posts` (`[[x, y], ...]`) between the heights `from` and `to`, and along the outline at each height in `rings`. They fade within 125 m (`near: [3, 9]` keeps them until 9 m, for a single house),
  and nothing is drawn on the ground. `lines` (`[[[x, y, z], ...], ...]`) adds lines of any shape, `far: [1100, 1900]` shows them from further away, and
  `near` and `far` count for each mark on its own. For a thing whose remains nobody can see at this date or this spot (a guessed tent, rings in a tree), add `gone: true`: its card then says so.
  `over` (0 to 1) says how strongly the lines show behind something close in front of them, such as trees: Machu Picchu's city before it was built is seen through the forest. Without it such lines are hidden.
  `aloft: true` shows them during the opening flight too: Teotihuacan draws the pyramid to come this way about 50 BCE. Persepolis shows its terrace and great hall this way about 520 BCE.
- `voices` (optional): recorded voices, played only when sound is on. Each has `file` (in the place's folder), `at`
  (plan metres), `reach` (metres) and `element`, the record that gives its sources, its label and, for a synthetic voice,
  says so. It may have `volume` (.5), `pause` (12 seconds between plays; less than 0 lets a murmur overlap itself), `phases`,
  `inside` (`[x0, x1, y0, y1]`: heard only within that room, from the start each time the visitor steps in) and `text`, shown
  while the visitor is near. `at` may be a list of points; the nearest counts. A file is fetched the first time the visitor comes within its reach.
- `calls` (optional): `[how loud, how many times rarer, quiet seconds at the start]` for the animals, birds and hooves, when they get in the way. Carthage uses `[0.28, 6, 45]`.
  While the guide speaks no animal calls at all, and birds and hooves sink to a third. A donkey in a troupe brays too: give the place `calls` if it passes by often.
- `music` (optional): a quiet piece under everything, as `{"file", "element", "volume", "phases", "where"}`, or a list of them.
  `where` may be `indoors` or `outdoors`; one gives way to the other at the door. It loops, and drops while a voice speaks in a
  room. Its record says what is known of the music and that ours is invented. Under a roof the wind, leaves, animals and the
  crowd fall silent; footsteps, flames and the ring of the hall stay.
- `finds` (optional): marks in the scene that open a card. Each has `name`, `at` (x, y, z in plan metres), `face` (the way the
  mark looks, so that it is not seen through its wall), `reach` in metres, `phases`, `text` and `sources`. A museum piece has
  `museum`: what it is, its date, holder, number, credit line, rights, page and picture. Use only pictures the museum gives away
  free. If the picture does not load, the card links to the museum. A text to read has `kind: "text"` and `lines`, pairs of the
  original and its translation, with a language code as a third entry when it is not Old Persian (`fa`, `grc`). Give it a `label`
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

### A dated record

A place whose story runs on to living people can end in a page to read instead of a scene. `record` in `place.json` names the time it follows (`after`), what the last button says (`go`) and
its tiles in the row of dates (`tiles`: page, date, name). The words lie in `record.json`, which is fetched only when a visitor opens it, by `record.mjs`: `title`, `intro`, `entries` (`when`, `title`,
`text`, `label`, `quiet` for a good or a quiet day, `sources` with `says`, `cite`, `url`, `tier`), `until`, and `today` (`title`, `text`, `ask`, `hint`, and `lines`, the thin drawing under the blank sheet).
The page without 3D prints the entries too. A place without `record` is not changed by any of this.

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
indoors, and `flame` under `view` is the size of a flame (1 for a brazier, .13 for a lamp). `flames`
gives an element its own size, where small lamps and a great fire burn in the same age. A flame is drawn 1.4 m above the foot of its shape if it is small.

## Teotihuacan: sources and what still needs checking

- Sources, labels and assumptions of the painted house of Tepantitla are in its `place.json`. The heights of walls, doors and roofs are our guess.
- The walls carry photographs of the real paintings: see `public/places/teotihuacan/photos/CREDITS.md`.
- **Mexico asks for a permit for commercial reproduction of its monuments** (federal law on monuments, article 17). Chronoglobe is free
  and earns nothing, so we read this as not asking for one (28 December 2026, not legal advice). Congress passed a new version of the
  law in December 2026: check it once it is in force. **Before the site earns money, get INAH's permit** (form INAH-01-004,
  tramites@inah.gob.mx), or take this place down. If INAH asks us to take it down earlier, we do.
- **The Pyramid of the Sun from close by** (about 500 CE; `sun.mjs`, the priests in `priests.py`): the guide flies there from the porch of the house and back.
  Sizes, four stages, plaster, the west stair and the platforms with stone heads follow Sarabia (2020); the offerings and the god of fire follow Sarabia and Sugiyama (2013) and news reports of the dig.
  Guesses, labelled so: the red, the shape and size of the temple on top, how the heads were set, the fire on top, all people and their dress (after the painted priests of Room 2).
  The find on top suggests the base of a temple, not its plan. "Pyramid of the Sun" is the Aztecs' name, not the builders'.
- `settle()` in `sun.mjs` levels the ground under the square, for the walk and for the view from above alike: use the same land in `model.mjs` and `afar.mjs`.
- `aloft.seen: [x, y, metres]`: within that ring the parts of `afar-<time>.glb` show for a walker too, so that one can look over the city from a height.
- A coloured block right under a pale top shows through from 150 m away. Draw its sides only.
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
- `relief` under `view`, `{"box": [west, east, south, north], "mist": [how thick, height, how fast it thins above, how uneven]}`: real mountains round a place, in every date. `machu-picchu/relief.py`
  (about a minute) makes them from Copernicus DEM (two tiles, S13 and S14) and the river of OpenStreetMap, in three steps: within 1.5 km every 3 m, within 6 km every 12 m, within 30 km every 60 m. A 30 m
  height grid cuts sharp summits off (Huayna Picchu by 140 m) and rounds every cliff, so the script gives named summits (`PEAKS`) their mapped heights and steep sides, ribs and ledges to rock walls,
  and gullies to slopes. `hills.mjs` thins the land to triangles where it is flat or cannot be seen: `hills.glb` (1 MB, 0.4 MB for phones). `relief.webp` (1.1 MB, 0.4 MB for phones) holds, for each step,
  the slope, the sun and open sky each spot sees, and the river and hollows. The viewer draws ribbed rock, forest, grass, snow and a sea of mist on it (`HILLS` and `HILLSIDE` in `render.mjs`), sets up to
  24,000 tree crowns (7,000 on phones) on the slopes that can be seen, and lets the hand-made ground end in the forest. Run it again when the hour changes.
- `"shared": "hills.glb"` on an element in `place.json`: its shape lies in a file of its own that every date loads once, not in the models.
- `stir` on a crew in `place.json`, for small animals that stay in one place and are alive (`stirring.mjs`): `{"cock": {"how": "bow", "hip": [forward, height], "neck": [forward, height], "voice": "tunki"}}`. `bow`
  bows with lifted wings and rests, `look` only looks round, `hover` (with `"wing": [from the middle, height]` and `"visits": [[x, y, z, turn], ...]`) hangs in the air like a hummingbird and darts between
  the places. `voice` is a call in `sound.mjs`. They are drawn over the finished view, so all else can rest; with reduced motion they hold still.
- `lofty` under `nature`: from this height in the opening flight single blades of grass melt into the ground.
- `leaf: 7` on a material: a sprig of whole pointed leaves on each card, for broad-leaved trees seen from near.
- `fitted()` in `machu-picchu/masonry.mjs`: large stones cut to fit one another, each a shape of its own with crooked joints and rounded rims. For walls a visitor walks up to.
- `"opens": "complete"` in `place.json`: every visit begins at this time, whatever year the globe stands at (a date picked on the time line stays). Amarna uses it, so that the whole city is seen first.
- `start.above` on a phase in `place.json`: the visit opens with a flight. `{"from": [x, y, z], "look": [x, y, z], "secs": 12}` in plan metres: the picture starts at `from`, looks at `look`, and
  sinks to the eyes of the visitor, who already stands at the start. While the start card is open the place is seen from above and the card sits low; the flight begins when the card closes, and the guide speaks
  on the way down. A tap or a key makes it quicker. Optional: `over`, the middle of the shadows during the flight, and `r`, how many metres round it they reach (250). Visitors who asked their device for less movement stand on
  the ground at once. The viewer keeps the flight steady: each picture is laid over the last ones (`GLIDE` in `render.mjs`), shadows and grass at the landing are made ready before it starts, and the
  sharpness is tried behind the start card and then kept. `__film(t, dt)` draws the next picture of the flight, to compare neighbours. Choose `from` so that the whole place fits in the picture, and look at it with `__fly(t, n)` in the console (`t` from 0 to 1).
  `by`, `[[x, y, z], ...]`: way-points for a long flight; it then follows a curve through them and no longer keeps clear of roofs by itself, so look at it along the whole way. Every time of every place needs a flight (a test asks for it).
- `aloft` under `view` in `site.json` (and the same in `light.json`, since `bake.py` copies it): the look from high above. It is full at 50 m over the ground, gone at 5 m, so the walk stays as it was made.
  `clouds`, `sea`, `fields`, `roofs`, `town`, `horizon`, `zenith` as in `vista`; `air`, `mood`, `cloud`, `exposure`, `fill` (strength of the drawn sky's light beyond the stored light) are what these become up there;
  `land` `[lowest, highest]` ground that has fields; `green` 0 to 1, how lush; `life` 0 to 1, how much lies on roofs and open ground; `tops` `{"plaster": 1, "ground": 2, "street": 3}`: which materials
  carry it (1 a flat roof, 2 open ground, 3 a paved street with people, 4 the painted slopes of a pyramid); `more`: the times that have an `afar-<time>.glb`. A place that already has `vista` needs no `aloft`.
  Air to look through: `low` [how thick, how high it reaches, height of the ground], a mist in the low places; `wisps` [how thick, their height], thin cloud below the camera's start;
  `clear` [x, y, how far], a spot that both leave clear, so that the place itself is always sharp. `hearths` [how many, how high, how thick]: smoke over houses marked `neighbours` whose
  material is a flat roof. Mist and smoke are guesses: say so under `assumed`. Look at the result: L'Anse aux Meadows, Machu Picchu and Stonehenge looked better without more mist.
- `tools/places/<slug>/afar.mjs`, if a place has one, builds what is seen only from the air: the rest of a city, a river, the far side of a pyramid. It exports `materials` and `build(S, place)` like `model.mjs`.
  `build.mjs` writes it to `afar-<time>.glb`, apart from the model, so the stored light stays valid and nothing has to be baked again. New elements there carry `"afar": true` in `place.json`, with sources and `assumed` like
  any other. The viewer hides them below 3 m. Examples: `amarna/afar.mjs` (the Nile, more houses), `teotihuacan/afar.mjs` (the great street, the Pyramid of the Moon).
- `deep` on a layer in a place's `surfaces.json`, in metres: the joints of that wall lie so far behind its stones. The height of the stones is the blue channel of the layer's form picture. Only faces that look along
  one of the axes of the shape get it, it fades beyond 11 to 22 metres, and phones take fewer steps.
- `night: true` under `view` in `site.json`: the light in the sky is the full moon, with stars. `sun` is then where the moon stands; give it, `zenith` and `horizon` small numbers.
- `beacons` under `light` in `site.json`, `[[x, y, z, strength, reach], ...]`: lamplight for `bake.py` and `fine.py` where many small lamps hang close together. Nothing is drawn there. Other hours inherit
  them: give those an empty list. A material with a `glow` below nought shines evenly, for lanterns of paper and small flames (-40 to -200); above nought it glows in flecks like embers. Example: the lanterns of `changan`.
- `r` of a flight above 400 m lays shadows over a whole city (`changan`: 1,150 m). They are coarse, so the viewer moves them a little towards the sun to keep level ground clean.
- `tilt` on a copy (`S.put`): leans it before it is turned, for things that lie on a roof. `bake.py` follows it.
- `node tools/places/overlaps.mjs <slug> <phase>` lists where one material runs into another. `apart` in `model.mjs` says which may not meet, `allowed` takes out what is meant (a peg in its wall).
- `build.mjs` stops with an error when a shape holds a corner that is not a number: such a shape is silently not drawn.
- `nav.falls` and `nav.rills` in a model: water that falls into basins and runs on in channels (`falls.mjs`). A fall is `[x, y, floor of the basin, direction the
  water runs, height of the spout]`, with a sixth number for one that falls into open water without a basin (how thick the jet is, 1 as from a spout), a rill a line of `[x, y, z]`. Jet, basin, drops and wet stone are made in the browser and cost no download. They are drawn
  over the finished picture, within 60 m and only while in sight. The same list feeds the sound (`water()` in `sound.mjs`): the nearest fall by itself, the others behind it.
- `streak: 1` in a material of `site.json`: rain streaks and lichen on bare rock.
- `crag()` in `machu-picchu/rocks.mjs`: a mass of split granite from its outline seen from the front. `mason()` there lays fitted stones against it.
- `row` in `machu-picchu/land.mjs`: one even fall for a row of basins; walls and kerbs stop short of it and each basin gets a sunk place in the ground.

## Machu Picchu: sources and what still needs checking

A morning in June, about 1450 (16 guided stops; the first two say where this is and why it was built), and the ruin of today (4 stops).

- Plan: footprints of the buildings, ways and walls from Overture Maps and OpenStreetMap (© OpenStreetMap contributors, ODbL). Heights: Copernicus DEM GLO-30. The 30 m grid is too coarse for terraces, so `terrain.py` works out their steps from the mapped lines; single heights are therefore ours.
- Everything is modelled by us. There is no photograph and no scan in the model, and none was traced. The four museum pieces are public domain pictures of The Met. We found no rule in Peruvian law, or in the ministry's published lists of permits and fees, that covers a model of our own (28 December 2026, not legal advice).
- Measures of the fine buildings: Bingham 1913. Water, terraces and drains: the papers of the Wrights and later engineers. People: Salazar and others 2023, Burger and others 2021. All sources, with what each supports, are in `public/places/machu-picchu/place.json`.
- The first time (about 1400): `forest_beasts.py` sculpts the cocks-of-the-rock and the hummingbird, `forest_flowers.py` the orchids petal by petal; `before.mjs` says where each one stands (`crews` in `place.json`, a test compares them). Kinds, sizes, colours and the birds' bows follow the sources; every place, pose and petal is ours.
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
- `onward` in a phase of `place.json`: the words of the button when the guide goes from here to that phase, `{ "to": "<phase>", "say": "Go on to the stones" }`. The place still opens at `complete`, wherever in the story that lies; only a place without a `complete` phase opens at its first phase that has `onward`.
- `turf` and `tufts` under `view.ground`: grass that covers open land, with bent, dry blades. Boxes in `bare` keep paths and yards free of it.
- `S.nav.smoke` in a model: smoke over fires and out of roofs, a list of `[x, y, z, height, how thick]`. A sixth number makes it dark smoke that a great fire lights from below (0 to about 2).
- `S.nav.blaze` in a model: the flames of a burning building, a list of `[x, y, foot, height]` in metres, at most about 100. They are seen from any distance, not only within 90 m.
- `S.nav.wade` in a model: a height in metres below which nobody can walk, such as the bed of a river whose banks slope.
- `view.dusk` in `site.json`: a colour that the sunlit side of the clouds is multiplied with. Without it, clouds after sunset shine as at noon.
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
- The dates are a belt of tiles (`#years` in `viewer.mjs`), for every place. `picture` on a phase, a path below the place's folder, gives its tile a picture (372 by 186, under 20 KB). One tap on the arrow folds the belt into a small button.
- A phone closes a page that sends its graphics card too much. `thin()` in `render.mjs` sends a list of copies only if it has changed, and never an empty one: a range of 0 means the whole list to WebGL.
- On a phone the card before the walk stands above the row of dates (`--years` in `viewer.css`), for every place that opens with a flight.

## One Hill (Jerusalem), the first age: the bare hill, about 7000 BCE

Not on the site: the place is missing from `index.json` on purpose, and `tests/test_one_hill.py` keeps it so. The plan is to show the hill in every age, with the peace and the losses of each, and to
publish no faith's age alone. Readers from the three faiths and an archaeologist look at it first.

- The ground is the bare rock of Warren's plates of 1884, traced from the scans (`contours.json`, in plan metres) and laid out by `terrain.py`, with the Copernicus height model beyond his lines. It fits
  his lines within 0.03 m at half of their points and 0.7 m at 99 of 100. Zero is the top of the rock, 743.7 m above the sea; the y axis runs 8.5 degrees west of true north, as the later platform does.
- What the rock map cannot know: stone that people had cut away before 1867, and the rock between two shafts. The soil, the low steps of the slopes (up to half a metre), the cave mouth and the brook are ours.
- Debated, and said so: how wooded the hills were, whether the first town began on the ridge or near the top, the age of the cave under the rock (left out).
- Nobody is shown on the hill, because no house of this age has been found on it. The town of Motza, about 7 km west, is only a thin smoke.
- Order: `terrain.py`, `surfaces.py` (4 minutes), `sculptures.py`, `blanks.py` (empty files for people and carvings, which the viewer asks for), then `build.mjs`, `bake.py`, `fine.py`, `phones.py`,
  `narrate.py` and `check.mjs` as for any place.
- New for every place: `soil` under `view.nature` (see the table), `nav.brooks` in the walking map (`[x, y, z, 0, height]`: running water that is heard but not drawn as a jet), and clear water keeps its bed
  while the picture still glides after the opening flight. Before, a brook with clear water was black for the first seconds.

The trees are grown with `tools/places/trees.mjs`. Evergreen oaks have leaves of only two to four centimetres, so near the eye each twig carries four cards that show a small spray (`growth.mjs`,
`crown_`), and every card takes most of its light from the way out of the crown. Give such leaves `matte: 1`, or the rounded light shines blue at the rim. The far copy of a tree needs its own
light wood of plain bars (`farWood`): the thinned limbs of a grown tree are still thousands of triangles. Rock that must look broken gets flat, tilted pieces (`broken` in `rocks.mjs`); a smooth
shell of rock, such as the cave, is hidden under single beds.

## One Hill, before the first age: the sea, the first people, the neighbours

Three scenes that come before 7000 BCE in the row of dates. The guide starts with the sea.

- **About 90 million years ago** (`sea.mjs`): the shallow sea whose mud became the rock of the hill. Known: three-toed tracks at Beit Zayit, reefs of rudists, snails, a sea snake with legs from Ein Yabrud. Ours: where the bank lay, colours, plants, the company of the animals.
- **About 250,000 years ago** (`early.mjs`, `flint`): a flint workshop at Ramat Rachel, four kilometres south of the hill. Known: 4,073 flints, 108 tools, 45 scrapers, 36 burnt pieces, no bones. **The number of years is our round guess**, the report gives only a span of cultures. All people, hides and the fire are ours. Whether the hill could be seen from the ridge was worked out from the heights of today.
- **About 8400 BCE** (`early.mjs`, `motza`): the village at Motza, seven kilometres west. Known: curved and four-sided houses, red lime floors, nine graves, obsidian from Anatolia, a pendant with the face of a bird, a clay figure 30 mm high. Graves are told and not shown opened. On the hill itself nothing of that time was found, and the guide says so and says what that does not prove.
- The second and third scenes have a land of their own (`early.py` writes `early-flint.json` and `early-motza.json`; `setLand` in `land.mjs`), with their own middle at 0, 0, 0. Nothing in them uses the plan of the hill.
- People: `CREW=flint|motza python3 tools/places/one-hill/early_people.py <name>`, then `pack`.
- To check: a prehistorian should read all three.

### Under water (`public/places/deep.mjs`), for any place

- Switched on by `S.nav.deep = { level, clear, swims }` in the scene: `level` is the height of the water, `clear` how fast red, green and blue are lost in it per metre, `swims` the companies of animals (`kind`, `n`, `at`, `r` the circle they swim, `speed`, `size`, `rise`).
- Bright, neutral mud needs the surface `speckled`; `mudplaster` and `earth` turn orange under water. `view.ground.turf: -1` takes the grass away and `view.ground.stones: 0` the loose stones.
- A shore must stand 1.5 m above the water or it is lost in the flight from above.
- A part that the viewer draws by itself, such as these animals or a line of light, has a record with `drawn`, so that the test does not look for its shape in the model.

## One Hill, the second age: the first town, about 1780 BCE

- The bare rock of the first age lies under it unchanged. `townplan.mjs` holds the plan (town wall, gate, rock pool, passage), `town.mjs` builds it, `household.mjs` what stood in and around the houses,
  `life.mjs` the people and animals, `people.py` their bodies and clothes.
- Found: parts of the town wall, the great stones over the spring, the rock pool, the channel, houses on terraces. Argued: the tower over the spring is dated to this age by its diggers and about 900 years
  later by a radiocarbon study of 2017; the guide gives both as switchable readings. Ours: the course of the wall between the finds, the gate's shape, almost every house, the lanes and the fields.
- The people wear the patterned wool of the Beni Hasan painting (about 1900 BCE). It shows visitors from the wider region, not people of this town, and the guide says so.
- An age may have its own ground colours: `nature` under `view` of its hour in `site.json` now works. Before, the viewer read only the settings of the opening date.
- The element that holds the people must have the id `people`: `bake.py` leaves them out by that name.
- A guide clip of about 105 to 115 words stays under 260,000 bytes.

## One Hill, the third age: the letters to Egypt, about 1350 BCE

- The town of the second age, built again by the same code with other wishes: `settle` takes the number of houses, what to keep clear and a seed. Every fifth house is an empty one (`H.fell`): low walls without
  a roof. Where houses are gone, vines grow (`gardens` in `letters.mjs`).
- `letters.mjs` holds what is new: the ruler's house round a court, the clay bench with letters of true size, the wine press. `letters_people.py` makes the ruler, his scribe, two soldiers and four young women; they
  are a crew (`crews` in `place.json`), fetched near the gate and the court. Twenty-one women walk down the path because his letter counts twenty-one; a test holds that number.
- Found: his letters, in Egypt. In the ground of Jerusalem almost nothing of this age, and some say there was no town. The guide says both. Ours: the ruler's house, the press, every face and all clothes.
- The words quoted are from P. Handcock's translation of 1920, which is free to use.
- A screenshot taken before the crew has arrived shows an empty court: wait for `window.__crews()`.

## One Hill, the fourth age: the threshing floor, about 1000 BCE

- `threshing.mjs` holds what is new: the stepped stones (`stepped`), the great house on the ridge (`great`), the ditch (`ditch`), the threshing floor beside the rock (`threshing`) and the poor man's yard (`yard`). The
  land for them is cut by `cuts` in `townplan.mjs`; `NORTH` opens a second way out of the wall in this age only.
- David is honoured by Jews, Christians and Muslims. He is spoken of and never shown; a test holds that. What belongs to a book is told as the book's word, after the King James Version and Rodwell's Koran of 1861.
- Found: the stepped stones, large walls above them, the ditch. Argued: the date of all three. The stones and the house can be switched off (`readings`: "Not there yet", "No such house"). Ours: the plan of the house,
  the bank where the ditch is crossed, the threshing floor, every person. No find can show or deny the threshing floor.
- The two oxen and the lamb belong to the crew (`threshing_people.py`), not to `sculptures.glb`, so the other ages do not grow by them. A crew may hold any carved shape: `beast` gives it as one coloured part.
- Two companies may share one set of crew files: give both the same `name`, each with its own `at` and `near`.
- Keep numbers and verses out of the guide's words, or write them as words. A new entry in `guide.respell` records every clip of the place again.
- A new age needs `fine.py` before its first pictures: without that file no crew is fetched.
- In `Geo`, `p` and `n` are stored as x, height, minus y.

## One Hill, the fifth age: the first Temple, told as about 950 BCE

- `temple.mjs` holds the house, its court, the king's building site and the feast outside the gate. Every measure of the house, the pillars and the Sea comes from the first book of Kings, chapters 6 and 7, with a cubit of
  52.5 cm; the altar's from the second book of Chronicles. The look comes from Motza, Ain Dara, Tayinat and the stone model of Khirbet Qeiyafa.
- Nothing of this temple was ever found, and the guide says so at its first stop. The first reading is the book's house; the second is a hill where it does not stand yet. `follows` lets the inside, the court and the king's
  yard go with it, so nothing is left behind.
- Ours: the place on the rock, thick walls, podium, carving, paving, the court's plan, the gate, the building site, the booth, every person.
- Solomon is honoured by Jews, Christians and Muslims (Sulayman in the Qur'an): he is spoken of and never shown. The inner room stays closed and the ark is not modelled. No offering is shown on the altar.
- `ashlar()` lays dressed blocks along any line, with openings; `split()` turns a drawn height field into carved wood and the gold on what stands out of it. Both can serve other places.
- Paving follows the ground as one mesh for each kind of stone: separate level slabs stood up like steps on a slope.
- The twelve oxen under the Sea use the threshing ox as a plain mesh (`ox.json`).
- The first stop must show the famous thing large: from the Mount of Olives this house was a few dots wide on a phone.

## One Hill, the sixth age: the end of the first Temple, about 600 and 586 BCE

- One age in two scenes, `city` and `fallen`: the same streets on a morning in April about 600 BCE, and in the autumn after the fire. The year is 587 or 586; the guide says that both are argued.
- `city.mjs` holds both. `veil(S, broken)` hands the first Temple's own builders a stage that renames their parts and, in the ruin, leaves out what burns and everything above a broken line, `left(x, y)`.
- Found in the ground: Ahiel's house and the room of 53 seals (excavations of Yigal Shiloh), the great house by the ditch with its ivory and wine jars, arrowheads, the wide wall. Ours: every floor above the ground, furniture, rugs, faces, the
  houses of the western hill one by one, how the Temple and the palace looked, and how much of them stood after the fire.
- How big the city was and how many died is argued or not known; the guide says so. The siege and the dead are told and never shown. Jeremiah is honoured by three faiths and is not shown.
- After the fire a house has no tall openings in its low walls: `house()` leaves a real gap for the door. Holes higher than a broken wall leave thin posts in the air.
- `bar()` in lib.mjs draws its faces to the inside. This place sets `"solid": true` in its site.json: `solid.mjs` turns every stick after the build and closes its ends.
- Far houses are five shapes drawn many times; only those within 18 m of the guided way are built one by one. This place is close to the phone limit, so its small surface pictures are saved at a lower quality (`phones.py`).
- Pictures of a stop need time for the figures: they come only once `fine-<phase>.webp` matches the model.

### Ruins that stand a close look (`tools/places/one-hill/ruin.mjs`, `burnt.py`)
- `burnt.py` draws two surfaces, a bed of ash and charred wood, into `surfaces/more-*.webp`. The viewer joins them to the first fifteen: one picture may not be taller than 16,383 pixels, so a place can have a second set.
- `lying` (a cracked, charred beam), `litter` (small broken things), `heaps` (drifts of ash), `courses` (a broken wall of laid stones), `skinOf` (what is left of its plaster), `crown` (loose stones along a broken top), `FARRUIN` (a whole burnt house in one piece, for afar).
- A broken wall needs its thickness and a solid core set well behind its face, or one sees through it. Ash thins out under the ground at its edge; a cut edge looks like paper.
- `box` floors are cut up only where something is missing: cut everywhere, the steps of one court were 1.2 million faces.

## One Hill, the seventh age: the return and the second Temple, told as 407 BCE

- `return.mjs` holds it. The second Temple is drawn by the first Temple's own builders through a stage that leaves out bronze, gold and carving and lays a row of timber after every three rows of stone (Ezra 6). Its size and look are ours;
  the books give almost nothing. The year is chosen for the letter from Elephantine, dated 25 November 407 BCE, now in Berlin.
- Found in the ground: people living in the ruined great house on the Givati dig, their fish bones, the jug with the face of Bes, the seal with false letters; the tower on the ridge and the two dogs under it. Ours: the roofs, the yard, the
  porch where the letter is read, every person.
- Argued: when this Temple was finished, how small the town was, and whether the wall on the ridge is Nehemiah's. The wall can be switched off (`ridge`, `open`).
- Both voices about the foreign wives stand at one stop. The high priest, Ezra and Nehemiah are spoken of and not shown. Nobody is made the villain: the debts and the letting go of the debts are told together.
- `python3 tools/places/backs.py <place> [phase]` lists what a visitor would see from behind and surfaces that lie in the same spot. Causes found here: a wall with a free end needs `ends` (masonry.mjs), and two walls of dressed stone must not
  both reach the corner (`ashlar` now stops 2 cm short).
- If a figure's size is changed, delete its files in the figures' cache folder first: stored cloth of another size stops the program.

## One Hill, the eighth age: the feast of lights, told as December 164 BCE

- `lights.mjs` holds it. The plain second Temple stands again, taken back: scorched gate, bushes in the court, a new altar of whole stones, a lampstand seen through the open curtain. The Temple is known here from the books of the Maccabees
  and from Josephus only; the lampstand has the shape on a coin struck about 120 years later. No find of the building.
- Found in the ground: the thick wall, the tower and the slope by the old ditch, bullets and points; the burnt house of dressed stone, two small gold rings, an earring, a bead. The gold is shown six times larger, and the place says so.
- Argued: where the fortress of the king stood (`by-the-ditch`, `elsewhere`; at least nine places have been named) and what the ban was about. On the second reading the fortress is not drawn.
- Told together: the ban and its dead, the sons lost by the other army, the people of the city who held with the king and were struck down, the peace of 141, the burning of the Samaritans' holy place by the victors' own family, and Pompey.
- The small jar of oil is told as what families tell, with the age of the text beside it, and not as a mistake. Judas is named and not shown. Nobody goes into the house: the stop is at the top of the steps.
- Read the sounds of every sentence before recording: "bullets of lead" was first read as in "to lead" (now in phrases.txt).

## One Hill, the ninth age: Herod's Temple in the time of Jesus, about 30 CE

- `herod.mjs` holds it, with its own ground (`cuts`, handed to land.mjs by `shape`): the platform hides the hill, and streets and squares lie on fill. Found: the four walls, the southern stairs and gates, the spring of Robinson's arch and its pier,
  the street, the stones that warn strangers, the stone of the trumpets, pieces of columns and cut floors. Of the house nothing was found that is agreed on: its measures are the Mishnah's (Middot), its splendour is Josephus'.
- They differ: altar 32 cubits (Mishnah) or 50 (Josephus), door 40 by 20 cubits or 70 by 25. We draw the Mishnah's and say so. Three proposals for the place of the house are kept as `readings`.
- Levels: we fitted twelve, fifteen and twelve steps to the known height of the outer court. So the rock lies inside the foundation of the house, and the stop on the same spot as in every age stands beside its southern wall.
- Jesus is told in the words of the gospels and of Josephus, with their dates and doubts, and never drawn; nor are Pilate and Hillel. A Roman governor puts him to death: the guide blames no people. Of thousands crucified, one is named.
- Peace has its own places: Hillel's answer, the daily sacrifice for the emperor, the necks laid bare, the full tables of the feast.
- `laid` lays any plain wall in blocks, `flags` a floor in slabs, `column` a Corinthian column of any size, `letters` writes Greek on a wall. The crowd is made of simple figures (`figure`), meant for some metres away; those at the stops are in `herod_people.py`.
- `upright` on a stop is the longer lens for a phone held upright, as `lens` is for a wide screen.

## One Hill, the tenth age: the fire of 70 CE, late autumn

- `ashes.mjs` builds `herod.mjs` again through a stand-in stage (`ruin`): each part keeps its place, and a height map (`left`, `houseLeft`) decides what still stands. So the ruin fits the Temple before it, stone for stone, and a change there comes through here.
- Found: the heap in the western street, the stone "to the place of trumpeting", the drain with its pots, lamps and sword, the burnt house with the weight of the son of Kathros and the spear, the lowest courses of the walls. Ours: how high each wall was left, the soldiers' post, the shelter of the five who are left, their faces.
- Argued and kept as `readings`: who threw the stones down (soldiers in 70, or the earthquake of 363), and where the Tenth Legion camped. Said by the guide: Josephus and Sulpicius Severus disagree on what Titus wanted; the number of the dead is Josephus' million or, for scholars today, far fewer.
- Not shown: anyone dying or dead, the woman whose arm bone lay in the burnt house (her place is left empty), Yohanan ben Zakkai and Joshua. The guide says that Christians later used this fall against Jews, and that a stone says nothing of the kind.
- Peace has the last word: the saying on deeds of loving kindness, Yavneh, the new village at Shuafat, a lamp and bread.
- People: `ashes_people.py`. `wrap` hangs a mantle or cloak round a dressed figure, over the head if wanted, and lets it fall in the cloth solver. The faces of the garment below must look outward, or the mantle falls through it. `helmet`, `arms_of` and `shoes` fit a helmet, a soldier's belt and sandals to any figure. Merge small rods into one part: each part is baked by itself.

## One Hill, the eleventh age: Aelia Capitolina, a spring morning about 150 CE

- `aelia.mjs` builds the ruined platform of `ashes.mjs` with `wear.k = .42` (eighty years of carrying stone away) and round it the Roman town. The street runs on a slant: `on(s, v)` gives the spot `s` metres along it and `v` across, `where` the way back, `level` its height.
- Found: the eastern arch and a tower of the northern gate, some fifty metres of the broad street with its slanting slabs and its shops cut in the rock, arches of the causeway, the small theatre under Wilson's Arch, the stone that Claudia Ionice set for the centurion Fatalis, the base with the name of Antoninus Pius. Ours: the rest of the street's course, most houses, every roof, how far the work had come.
- Argued and kept as `readings`: two statues on the hill, or a temple of Jupiter (one line of Cassius Dio); where the Tenth Legion camped. Said by the guide: how strict the ban on Jews was, and for how long.
- Not shown: Akiva and his three companions, Hadrian at work on the war, anyone dying. The war of 132 to 135 is told in numbers that are Dio's and are said to be argued.
- Peace: a woman's gratitude, a game scratched in the paving, bread, the promise of old people in the sun, and the Mishnah as a way of building.
- A strip of slabs (`SLANT`) repeats every five metres; `putX(… pitch)` tilts it along the street. Roofs have boards and rafters below (`RAFTER`): a tile seen from beneath is a red sheet.
- A wall that stands on a raised floor needs its stones down to the next floor once the raised floor is broken: see `innerwall` in `ashes.mjs`, where stones hung in the air.
- People: `aelia_people.py`. Bronzes: `emperors.py`.

## One Hill, the twelfth age: the Christian city, at the feast of the churches, mid September about 384 CE

- `feast.mjs` builds the churches on Golgotha (steps and columns on the street, the hall with five aisles and its apse of twelve columns, the open court with the rock, the round church over the tomb), an inn, the houses of guests, the churches on Zion and on the Mount of Olives. It stands in Aelia's town: `aelia.mjs` hands over `town`, `summit`, `eastArch` and `street` with a `gap` where the church meets the western street.
- Found: the lower wall of the round church to eleven metres, the line of its columns, the cuttings of the quarry round the rock, walls of the hall under the later church, pieces of its front on the street, the apse of the hall, the foundations of the churches on the Mount of Olives, the line of Isaiah under Robinson's Arch. Written by people who stood there: Eusebius (gold ceiling, twelve columns with silver bowls, three doors to the sunrise), the traveller of Bordeaux (two statues, a pierced stone), Egeria (the lamps, the curtains, the three languages, the boys' answer, the guards at the wood).
- Ours: colours of the marble, the patterns of the floors, how the light fell, the small house over the tomb in its details, the inn, which stone is the pierced one, every face.
- Argued and said by the guide: whether this is the tomb; what happened in 363; when the line of Isaiah was cut (4th to 11th century); what Gregory of Nyssa thought of the pilgrims' city. The dates of Egeria's journey are taken as 381 to 384.
- Not shown: Jesus (cross and tomb are empty), the yearly day of mourning, the fire of 363. The guide says that Jerome wrote of the mourners without pity, and that building joy on the grief of others is a temptation of every age here.
- Peace: a bishop who sold silver for bread, three languages at one service, a table for strangers, guests whose feet are washed.
- Spilled oil on pale stone soon looks like blood: keep the colour of the stone, only darker, with a round edge. Letters set one by one on a surface must be checked for their direction: Hebrew and Arabic run from right to left.
- A flight (`above`) should keep the subject of the age in view nearly all the way: put `look` on it, not on the place as a whole.
- People: `feast_people.py`. Its cache (`~/.cache/chronoglobe-places/people-feast`) has to be emptied for a figure whose `bare` or `long` changes, or Blender stops with "invalid next size".

## One Hill, the thirteenth age: when Umar comes, about 638 CE

- `umar.mjs` builds on `feast.mjs`: the western gate with its cross, the chapel before the cave of the dead of 614, the mended church with a sheet on a stand, the inn of the age before with camels and coins, the rock in its pit of rubbish, the first house of prayer of planks and beams, the camp of the seventy families by the southern wall, tents on the Mount of Olives. Its opening tells the storm of 614, so the age runs from 614.
- Found: the small chapel near the Jaffa Gate with its mosaic (crosses, and the line "for the redemption and salvation of those, God knows their names") and the cave of bones behind it; the gate's place; the rock itself. Written: Strategius (the man Thomas, who buried and counted the dead), Arculf as Adomnan wrote it down (the house of planks, three thousand people), Sebeos, Theophanes, Eutychius, the page from the Cairo Geniza (seventy families).
- Argued and said by the guide: the number of the dead; whether Jews of the city took part in 614 (one side's voice); how much of Umar's promise is his own wording; who showed him the rock (Jews, the bishop, or Jews who already prayed there); whether Jews were let in at once.
- Called a story by the guide: Umar and the hour of prayer in the church; Kaab and the rock.
- Ours: the look of the gate's upper part, the painting in the chapel, the sheet of the promise, how deep the rubbish lay and how the rock lay in it, every beam of the house of prayer, the camp, the tents, every face.
- Not shown: Umar, Sophronius and Kaab (spoken of, never seen), the storm of 614, anyone dying.
- Peace: a promise that was kept, an inn that goes on as before, a friend carried home to be buried, seventy families with their scroll, a city that wakes on the morning after.
- Each of the three traditions remembers its own people as those who knew the rock. The guide gives all three, in the same breath.
- `dig()` is the height of the pit and the heaps. `open()` cuts the older floor away above it; without it an older floor hides the new shape. A flame needs its ball at 1.40 in its own shape, and is then set 1.40 lower.
- Camels with one hump: `dromedaries.py` (written into `sculptures.glb`, which all ages share). People: `umar_people.py`.

## One Hill, the fourteenth age: the Dome of the Rock, 692 CE

- `dome.mjs` builds on `umar.mjs`: the old ruins on the hill are gone, a platform with four flights of steps carries the Dome of the Rock, the small dome beside it, a yard where lamps and mats are made, and young olives. `stage(S, false)` in `aelia.mjs` lays the court without the ruins.
- Known: the plan and nearly all measures (Creswell), the columns of older buildings, the mosaics inside, their writing with the year 72, the bronze on the beams, two copper plates.
- Ours: the mosaics outside (gone since the sixteenth century), the marble, the painted ceiling of the dome, screen, curtains, lamps and gifts (told by old books), the outline of the platform, the yard, every face.
- Argued and said by the guide: whether the house was finished or begun in that year; why it was built (pilgrims and Mecca, or the churches); what the small dome was for; why the writing does not speak of the Night Journey.
- Called a late story by the guide: the melted gold, the scents, the chain.
- Not shown: Abd al-Malik, Raja, Yazid; the siege of Mecca, told at the last stop because it was the same year.
- `mosaic.mjs`: flat shapes for walls of mosaic (`Paint`: leaves, scrolls, vases, trees, palms, wings, crowns, jewels), walls with arches, the underside of an arch, and `bend` for round walls. The grain of the cubes is the surface `tesserae` (`burnt.py`).
- `writing.py` writes `writing.json`, the letters of both lines as flat shapes, from the free font Reem Kufi. The builder's name stands where al-Mamun's stands today; the place file says so. A reader of old Arabic should check it.
- One whole shell of a ceiling is taken for a solid and turned outwards by `solid.mjs`: build it in gores.
- People: `dome_people.py`.

## One Hill, the fifteenth age: fallen and mended, 1009 to 1048, told as spring 1047

- `traveller.mjs` builds on `dome.mjs` and `feast.mjs`. It takes the great church of 384 and keeps only low stumps of its hall (`church`, through a proxy that cuts what stands higher), and turns the golden dome into a dome under lead.
- The guide follows Nasir Khusraw, who came on 5 March 1047 and wrote down what he saw. He is spoken of and never shown.
- Known: the order of 1009 and the rebuilding, finished about 1048; the fall of the dome in 1016 and its beams of 1022; the earthquake of December 1033; the mosaics and the writing of 1035 on the great arch of the mosque; the letters about the ban that was not spoken.
- Ours: heights, roofs and most columns of the mosque, the gate of David, the hospital (its place, plan, beds and medicines), the order of the pictures in the church, the graves in the valley, the circle on the Mount of Olives, every face.
- Argued and said by the guide or the place file: why al-Hakim gave the order; how large the mosque of 1035 was (he counts 280 columns, the plan of seven aisles has room for fewer); what covered the dome in 1047.
- Named as false by the guide: the charge in France that Jews had caused the order.
- Two points on a path that are the same made `line` in `land.mjs` answer "not a number", and the town and all grass were missing without an error. `line` now takes such a pair; look at the land from above in a new age.
- `light.box` reaches west to the church and the hospital (x from -520). Rooms outside the box get no light from lamps or through doors.
- People: `traveller_people.py`.

## One Hill, the sixteenth age: one shout, 1099 to 1187, told in October 1187

- `ransom.mjs` builds on `traveller.mjs`, `dome.mjs` and `feast.mjs`. A proxy (`less`) leaves out what had gone by then, and the market street is vaulted between y 8 and 62.
- The guide stands in the days after 2 October 1187 and looks back on eighty-eight years: the killing of July 1099 is told at the same standing spot as every age, and the year 1187 ends with who could pay and who could not.
- Known: the cross on the dome and its fall, the marble and the iron screen round the rock, the Latin lines on the dome (John of Wuerzburg and Theoderic wrote them down), the church blessed on 15 July 1149 and its front, the rules of the hospital of 1181/82, the price of ten, five and two coins, the pulpit of Nur al-Din and the day Saladin kept the church.
- Ours: where the cross lay and how it bent, how far the work on the marble had come, the look of the mosque's porch, the hospital's plan, which shop stood where, the table at the gate, every face.
- Argued and said by the guide or the place file: how many were killed in 1099 and how many were led away in 1187; when the pulpit came.
- Saladin, Balian, the patriarch, Usama and Fulcher are spoken of and never shown. No killing is shown.
- The long paving shape `LAY` has to lie with its y along a slope: `tilt` lifts the far side (y) before the turn. The western street had it across from 384 on, so half of every strip lay under the earth; mended in `feast.mjs` for all five ages.
- A cut in the ground works only where the grid of `land.mjs` is fine enough. A raw cell that lies across the border of two zones stays coarse: let one zone cover both.
- People: `ransom_people.py`.

## One Hill, the seventeenth age: a pool of quiet water, 1188 to 1516, told in the summer of 1483

- `mamluk.mjs` builds on `ransom.mjs`, `traveller.mjs`, `dome.mjs` and `feast.mjs`, with a proxy (`less`) as before. The valley has filled up, so `cuts` lifts the ground under the cotton market.
- Three people who were there carry the guide: Felix Fabri (1483), Mujir al-Din (about 1496) and Obadiah of Bertinoro (1488). The years between 1187 and 1483 are told at a wall that was pulled down in 1219.
- Known: the fountain of Qaytbay with its measures, the school as it was seen when new, the market of the cotton merchants (1336/37), four minarets, the locked church and its keepers, the long synagogue with its four old columns and its well, the list of a dying glazier (1391), a city without walls.
- Ours: the plan, height and stairs of the school and which wall was not finished, all goods, the lane, court and houses in the south, the cupboard for the scrolls, where pieces of the walls lay, where the old guide sat, every face.
- Argued and said: the numbers of 1244; whether this hall was the first synagogue of Nahmanides. Felix Fabri insults Islam in many places and Mujir al-Din was against the synagogue: the sources say so, and the guide does not repeat it.
- Qaytbay, Felix Fabri and Obadiah are spoken of and never shown, nor are the crowd of 1474 and the riders of 1244.
- No new surface: colours on surfaces that were there. Roof tiles are pale in this age, as most roofs were flat and of stone.
- People: `mamluk_people.py`, with wound turbans (`turban`).

## One Hill, the eighteenth age: the day they all prayed for rain, 1517 to 1865, told on a morning in May 1865

- The last age that can be walked. What came after is still remembered by living people, so it will be a dated record and not a scene.
- `rain.mjs` builds on `mamluk.mjs`, `ransom.mjs`, `traveller.mjs`, `dome.mjs` and `feast.mjs`, with a proxy (`less`) as before.
- The thread is water: the survey of 1864/65 was made because the water of the city made people ill, and it measured the cisterns under the hill.
- Known: Suleiman's wall (1537 to 1541) and the gate with four animals; the tiles of the Dome; Hurrem's kitchen (deed of 1552) with five cauldrons of which one was in use about 1860; the lane at the Western Wall, about 28 by 3.5 m; the ladder, already on a picture of 1728, and the church after the fire of 1808; the Hurva synagogue, opened in 1864; the drought and the prayers of December 1855, as James Finn wrote them down.
- Ours: the patterns of the tiles, colours and furniture of the kitchen and the synagogue, where their doors stood, where the camera and the theodolite stood, every face.
- Argued and said: whether the animals are lions or panthers; why Suleiman built the wall; who owns the ladder; how many people lived here; whether all cisterns are joined.
- The pasha, the rabbis, the consul, Captain Wilson and Sergeant McDonald are spoken of. The soldiers that are shown are nobody's portrait.
- A flame is drawn about one metre above its own point (`LIFT` in `rain.mjs`): put it that much lower, or the fire burns above the pot.
- No new surface: colours on surfaces that were there.
- People: `rain_people.py`, with red caps, branches, bowls and books, and `rain_west.py`, three men of the survey in straight trousers, which borrows the clothes tools of Notre-Dame. Both write into one work folder; `rain_people.py pack` joins them into two companies, `crew-rain` and `crew-hearth`.

## One Hill, after the last age: the record since 1865, and Today

- `record.json` holds 37 dated entries, 1892 to the end of 2026, and the words of the page Today. They are written by hand; the numbers of both sides stand in the same entry, where sources differ both numbers are given, and where the sides tell it differently both are told.
- The same plain words for everyone: killed, hurt, made to leave, burned, rebuilt. No word that belongs to one side; `tests/test_one_hill.py` looks for them.
- A leaf marks a good or a quiet day: about every third entry, and the first and the last.
- Labels follow the rule of the site: confirmed only where we opened a primary or scholarly source; "not yet checked" where we have read only a general page or a newspaper.
- Today shows the hill from the Mount of Olives as thin lines, with no flags and no people, drawn from the directions in our model of 1865 and not from a photograph. The visitor may draw on it. The drawing is never stored and never sent.
- To check before it goes live: a Palestinian and an Israeli historian should read the record line by line. Weakest: the losses of 1917 on the Ottoman side (we found no number to trust), the riots of 1920, April 1948, and the days of July 2017.

## Shushtar: sources and what still needs checking

The water system in three times: the dam-bridge about 268 CE, almost finished; the dividing dam, the castle and the canal about 272; and the gorge of the mills
in January 1882, as Jane Dieulafoy saw it. Buttons at the last stop of each time lead on to the next.

- Everything is modelled by us. No photograph, scan or traced plan is in the model. The two engravings of 1887 and the photographs behind the `finds` marks are shown on cards
  only, made smaller, with maker, licence and link: `public/places/shushtar/pictures/CREDITS.md`. The test for finds therefore allows CC BY and CC BY-SA as well as CC0 and the public domain.
- Main sources: the UNESCO nomination file 1315 (lengths, widths, numbers of openings; its pictures belong to Iran's heritage organization, so we measured and did not copy);
  Shapur's inscription (SKZ); Dieulafoy 1887; Encyclopaedia Iranica. `place.json` lists all of them with what each one supports. Lines come from OpenStreetMap, heights from
  open elevation data (`terrain.py`).
- Told as confirmed: people from the Roman empire were settled in this region; Shapur says so himself. Told as likely: that prisoners worked on this bridge, which is written down only
  centuries later. Told as a tale: that the emperor Valerian worked here in person.
- Guessed: how the bridge looked when new, the yard and the camp, the castle and its garden, the town, every single mill, and that the canals already ran in 268. Each is listed under `assumed`.
- `nav.cascades` holds broad waterfalls, drawn by `cascades.mjs` and heard by `roar` in `sound.mjs`: `[x, y, lip, foot, direction, width, speed]`. Falls of a few hands' width are in `falls.mjs`.
- The cellar under the castle (`shushtar/cellar.mjs`) follows the UNESCO file (section 8.10): five large cellars lie there, one was cleared, and others lead to the tunnel. Its place, its measures and
  its presence in 272 are our guess, and `place.json` says so.
- `above` on a stop, in metres: when the stop before it is more than 60 m away, the visitor is flown there from that height, instead of walking for minutes. `check.mjs` then starts anew at that stop.
- `lamp` in `site.json` may be three numbers, for red, green and blue: rooms of brick and brown stone turn red under the usual oil light.
- To check: no specialist has read the texts, nobody has listened to the whole guide, and no real phone was used. We found no Iranian rule that holds back a free site with its own models. This
  is our reading, not legal advice; writing to the office of the site before going live is a courtesy we suggest.

## New in the shared tools with Shushtar: better plain things

The bar for a whole place, not only its showpieces: a wall seen from close by has real shape; no two houses, trees or people look like copies; dirt, damp and wear lie where water
and feet leave them; people move and work; and it still runs on a phone. Any place may use the parts below, and a place that asks for none of them stays as it was.

- **Weather on plain walls** (`weather.mjs`, `WEATHER` in `render.mjs`; no download). `view.weather` in `site.json`, material by material: `foot` (damp and splashed mud), `rain` (marks under the
  edge) and `over: [surface, threshold, metres, tint]`, a second surface that shows where the first has fallen off, such as plaster over brick. With `"floor": true` the second surface lies in
  the hollows and beside the trodden middle of a pavement instead.
- **Plain things** (`tools/places/plain.mjs`): poles, boards, ropes, doors, shutters, roof beams, spouts, arch stones, tents, jars, baskets, mats, sacks, firewood, millstones; `wear` rounds
  the top of a wall and `drift` heaps earth against its foot. Each takes a `seed`, so that two are never alike. **Houses** (`houses.mjs`): `house(kind, …)` gives eight different houses in parts
  by material, `afar(kind, …)` the light shape of the same house.
- **Real stones** (`masonry.py`, and `shushtar/corner.py` as the example). For the wall or rock that visitors stand beside: single stones become one solid shape with a picture for
  colour and one for form. In `pieces.json`: `plain` (no paint, so shown with and without the painted look), `quality`, `triangles: [computer, phone]`, `grain`, and a wet layer. It costs about 1 to 2 MB
  for a building, so use it only where the guide stops. The light stand-in must have the same measures.
- **Work in progress, stone by stone** (`shushtar/stones.mjs`). Where the guide speaks of building piece by piece, a wall pattern on a ready shape will not do: every block is a solid of its own.
  `cut()` makes one stone with worn edges, `Pile` collects them in three tones with mortar, cobbles, iron and lead, `faces()` fits the courses to the curve of an arch, `wedges()` lays the arch
  stones and `arching()` leaves the arch open for the last one. Set each kind as copies with a plain shape from afar (`lay()` in `bridge.mjs`): the whole bridge costs 1.7 MB more.
- **Light in rooms of brown stone.** `light.pale` (0 to 1) leaves that share of the colour out of the light that bounces, because rooms of warm stone otherwise turn orange; give `lamp` more green
  and blue as well. `view.flame` sets the size of flames.
- **Far water.** `nature.reach`: up to how many metres water is drawn finely. Without it a hard line can show on wide water where the simple drawing begins.
- **Ground.** Mix several slow and quick noises for grass, stones and bare earth, so that open ground is never one even brown. Trees keep clear of houses (`grove` in `shushtar/model.mjs`); `overlaps.mjs` checks it.
- **Falling water and what it touches** (`cascades.mjs`). Beside each fall of `nav.cascades` the rock is dark, slick and mossy, the pool is white and full of air at the foot, rings run out from it and
  foam hangs round every stone; nothing is needed for that. `nav.washes` (`[x, y, z of the water, direction, width, force]`) does the same for rushing water without a fall, such as the mouth of a tunnel. A
  fall may take four more numbers for a stone that stands in it (how far below the lip, how far across, half its width, how far it throws the water): the sheet leaps over it and parts. `fallStones`
  (`shushtar/shapes.mjs`) lays such stones and those at the foot. Photograph falls from where a visitor can stand: from below the water nothing of it is drawn.
- **Mouths in rock.** `cliff()` (`shushtar/shapes.mjs`) cuts `holes` with a clean, arched edge.
- **A stop under another floor.** The viewer knows the height of every guided stop from walking the path, and refuses a short cut that ends on the floor above it. `check.mjs` walks only the full path, so also press through
  the guide in the viewer when a stop lies under or over another floor.
- **Rooms under the rock.** `nature.cover: true` keeps the sun and the mirrored sky off rock and water that lie deep inside. Put plain rock some way behind hand-made walls that do not quite meet: a crack is
  then dark and shows no sky. `light.spots` with an element in `fine` stores finer light for one room (`fine.py`).
- **Land from above.** `aloft.farms` draws orchards, ditches and fields (2: a gravel river bed as well) during the opening flight; `shushtar/afar.mjs` adds date groves, villages and boats.
- Never write `pow(x, 2.)` in a shader when `x` can be below zero: some phones then give no number, which showed as black marks.
- Not known: how fast this runs on a real phone. In our test on a computer without a graphics card, set to a phone's screen, a view here took less time than one at Machu Picchu.
- **Missing halves.** Surfaces are drawn on one side only. `python tools/places/halves.py <slug> [phase]` looks round from many spots near the stops and lists what a visitor sees from behind, where nothing
  is drawn; run it for every place. Cloth takes `thin` in the place's materials: `true` draws both sides, and a share such as `.24` also lets the sun shine through. A new place calls `outward()`
  (`plain.mjs`) in its `model.mjs`, because `bar()` otherwise draws the inside of a pole, as the older places and their stored light expect.
- **Layered rock.** A material with `strata: 1` is drawn as beds of sandstone: paler and darker layers, seams, clefts, dark rain crust, dust on the ledges; `strata: 2` is the same rock beside water, with damp and moss.
  `cliff(…, crag)` (`shushtar/shapes.mjs`) also cuts the shape along the same beds, so that hard layers stand out and soft ones are hollow, and returns `ledges`, points where bushes can grow. `level` (0 to 1) on a
  material sets how flat a surface must be to be painted from above; lower it when the top of a rounded bank looks stretched.
- **Other colours for one date.** `export const added = { <phase>: { <material>: … } }` in `model.mjs`, and `hours.<phase>.view.weather` in `site.json`.
- **A town on a cliff** (`shushtar/rim.mjs`): houses on high leaning footings with piers, set along the edge of a gorge, after the photograph of 1885; sheds with barrel vaults, broken yard walls, storks' nests.
- **Turban and great cloth** (`shushtar/mill_people.py`, the company `crew-mills`): a turban wound from seven turns, a long coat with sash and cloak, and a cloth over head and body that is laid over the outline
  of the figure in a second instead of being draped for minutes. The dress follows Jane Dieulafoy's notes of January 1882. Look at one with `look.py shushtar out/ merchant --crew=mill`.
- An arch or vault needs a wall under each foot: give the wall's inner face the arch's own half width, and look from inside as well as from the front.

## Chang'an: sources and what still needs checking

The festival of lanterns outside the Anfu Gate in 713, the West Market in the peony spring of 809, the city laid out on fields in 582, and the city taken apart in 904.
It opens with a flight over the whole city at every date. It is told through the people of the city and what they wrote: Zhang Zhuo on the lantern wheel, Su Weidao's lantern poem, Bai Juyi on
peonies, charcoal and sesame cakes, and the tale of Dou Yi, the boy who swept up elm seeds.

- Everything is modelled by us from published measures. No museum piece is copied closely and no museum scan, photograph or traced plan is in it. We read China's
  rules on relics in December 2026 and found nothing that holds back a free site with its own models. This is our reading, not legal advice; read it again before the site earns money.
- Main sources: reports on the digs in the West Market (1959 to 2022), the Chang'an zhi, Zhang Zhuo's Chaoye qianzai (the lantern
  wheel), poems by Su Weidao and Bai Juyi, the tale of Dou Yi, and the Zizhi tongjian (book 264). `place.json` lists what each one supports.
- Measured: the size of the market and the width of its streets, the ditches with planks and posts, the wheel ruts, the stone slab bridge, the width and depth of the shops,
  the sunken bone workshops, the grid of the wards.
- Guessed: everything above the ground. The market tower, the office, the gate and the houses follow what is known of Tang timber building; goods, signs, stalls, faces, dress colours, every lantern
  and which trade had which plot are ours. The books give the lantern wheel's height, silk, gold and fifty thousand lamps, but not its form: ours is rings on a mast with about six thousand. Each guess is listed under `assumed`.
- Debated, and said so: whether Su Weidao's poem describes Chang'an or Luoyang. The verse on the wall of the wine house is our staging.
- The point on the map is the West Market (34.2475, 108.91), set by hand. The point that Wikipedia gives lies 8 km to the north-west, in the older city of the Han.
- The land is real relief (Copernicus): the plain rises 162 m to the tableland in the south-east, and the Qinling Mountains stand 2,200 m over the city.
- `tools/places/changan`: `timber.mjs` is a kit for Tang timber buildings (columns, brackets, curved tiled roofs) that takes sizes, so other places can use it; `afar.mjs` makes the whole city seen
  from the air, in three degrees of detail; `stalls.mjs` has carts with twenty-spoked wheels, market stalls, umbrellas, peonies, lanterns and flags; `lanterns.mjs` builds the festival;
  `glyphs.py` turns the few signs into outlines, so that no font is sent; `surfaces.py`, `sculptures.py`, `people.py`, `terrain.py`, `voices.py`, `beats.py` and `music.py` write what `build.mjs` does not.
- New in the shared tools: nights (`night`, `beacons`, an even `glow`, see above) and shadows over a whole city during a flight.
- 23 marks open a card: 19 pieces from The Met and the Cleveland Museum of Art (free pictures, loaded from the museums, each with a link to its page), and four poems in Chinese with our own
  English. The guide turns to them while it speaks. The figured silk, the ladies' flowers and combs, the lute and the tea tools are our own drawings of the same kinds of things, not copies of these pieces.
- The tea stall follows Feng Yan (shops in the capital that boil tea and sell it for a coin) and the list of tools in Lu Yu's Classic of Tea; where such a shop stood is not known. The text on 713
  names no instrument: the players on the stand are ours. `phones.py` has a line for this place (`TIGHT`), because its phone pictures must be smaller.
- Things that people who know Tang China will look at first, so keep them right: robes and jackets close to the wearer's right; name boards read from right to left; a flag reads
  the same from both sides; round end tiles, hollow tiles between them and, on great halls, square flying rafters over round ones; a working man covers his bound-up hair with a cloth.
- To check: He Suili's full dig papers could not be opened, so measures come from later reports. The poem is heard in Middle Chinese, said by a computer voice
  with a rough pronunciation that no specialist has checked. No specialist has read the texts, nobody has listened to the whole guide, and no real phone was used.

## New in the shared viewer with Khortytsia

All of this is off unless a place asks for it, so older places look as they did.

### A great tree

`tools/places/trees.mjs` grows a tree instead of drawing one. The order matters, and it is the order in which a real tree is made:

1. `grow({ seed, height, spread, trunk, limbs, marks ... })`. The great limbs leave the trunk low, sag under their weight and turn up to the light, and fork again and again. Then small
   branches grow toward points of free light round the crown and stop where another branch took the place (space colonisation, Runions and others 2007). The points stand in clouds, which gives
   gaps to see the sky through. A crown of evenly spread leaves looks like a ball.
2. Thickness comes last: every branch carries as much wood as all that it bears. Do not set it by hand.
3. `bole(T, { hollow })` melts roots, trunk and heavy limbs into one skin; `boughs(T)` makes the thinner wood. Both carry metres round and along each limb, so the bark follows the limb.
4. `sprig(k)` is a twig with folded leaves. Put it at every `T.leaves`, with `sprig(k, true)` (flat leaves) as the far copy. `acorns`, `twig` and `litter(T, n, ground)` are for near the feet.
5. `plant(mesh, geometry, at)` puts a large shape into a mesh.
6. `wood({ seed, height, spread ... }, { sort, size })` gives a smaller tree of height 1 with a near and a far copy, for woods where one shape stands hundreds of times. Give each shape one leaf
   colour: a crown is stored once for every material it is used with (0.3 to 0.6 MB each).

Materials: `bark: [width of a plate (m), depth, moss, 0]` for the wood; `leaf: 9` for leaves, with `through: [r, g, b]` for the light that comes through them. The shape of the leaf is in the
model: `sort` 0 oak, 1 pointed and toothed, 2 round with five lobes, 3 a spray of small leaves for the distance.

What went wrong first: bark drawn as stripes looked like a zebra, then like planks; plates must be long, uneven and split lengthwise. A trunk that is a cone looks like a post: it needs a flare
of roots, and limbs as thick as small trees. The great oak costs about 3 MB.

### Old boards

`aged: [weathered, vary, grain, foot]` on a material that has `wood`. Rain and sun turn the open side of a board grey in long runs, no two boards have the same tone, and the foot is dark and damp.
A `foot` of 1 or more is for logs that lie: the runs follow the log and the part above 1 is the damp. `foot: -1` means indoors: no runs, but knots with red sap round them and a grey film along the board. Keep the material's own colour nearly neutral. Our first wood was orange three times
over: in its colour, in the sun, and in the light it threw back on itself (`WOOD` in `bake.py` now stands for that).

### Reed roofs, worn lime, stains

- `reed: [height of a course, depth, moss, 0]` with uv in metres round and up the roof (`thatch()` in `khortytsia/shapes.mjs`). Courses are nearly flat, about 3 cm; higher steps look like a cake.
- `chips: [how much, 0, 0, 0]` on lime wash: flakes off the clay, most of it low on the wall.
- `fray: [reach, half axis x, half axis z, softness]`: a stain on the ground, round the origin, that thins out in specks instead of ending in a line.

### A river and its far bank

Visitors on a height look at the land across the water all the time, so it needs as much care as the near ground. `tools/places/khortytsia/river.mjs` holds the shapes, `render.mjs` the surfaces.

- `view.ground.banks: [height of the water, season, distance, snow]` in site.json covers the ground beyond that distance (m) with steppe grass, woods with shade between the crowns, granite where it is
  steep, sand and reeds by the water, and trodden ground between houses. Season: 0 summer, 1 autumn, 2 bare, with old snow. The ground mesh carries `uv = [how wooded, how built-up]`. Snow: 1 covers
  the open ground nearer by too, outside the snow modelled round this fort (`snowed()`; its rectangle is written there).
- `grove()` decides once where woods stand. Both the crowns and the ground below them ask it, so gaps between crowns stay dark.
- `crown: [how bare, 0]` on a material breaks the outline of a simple rounded shape into leaves. `facade: [height of a floor, width of a bay]` puts windows on plain boxes.
- `mirror: [r, g, b]` on a material with `water: 2` mirrors the bank. The water mesh carries `uv = [slope from the eye's side up to the top of the bank behind, depth]`, worked out in `water()`.
- `cliffs()` stands the banks up again: a height map of 30 m makes every cliff a gentle slope.
- A sprig (`leaf: 9` with a simple twin) that would be smaller than a point is drawn up to 2.2 times larger. Without that a great crown looks bare on the flight from above.

What went wrong first: the surfaces read `uv` only where the vertex shader hands it on (the list at `vT=uv`), and without it everything looked like pale mud. Waves drawn at full strength far off
turn into grey grain, so they flatten with the angle of view. A bank without its own mirror image looks pasted on.

### Broken points, and birds

A shader can give a colour that is no number (0/0, the root of a negative number); phones and computers differ in where. Blended into the picture that is kept from frame to frame, such a point stays
black for good, and turning the view draws a row of black marks (seen on an iPhone, 29 December 2026). `sane()` stops them at the end of every pass, and a first picture replaces the kept one without
blending. Use it in every new pass that writes to a kept picture. It reads the bits, because a compiler may leave out `isnan()`.

Birds are drawn straight onto the finished picture (`soar()`), and layers are wiped by drawing over them (`wipe()`).

### Carving and icons from photographs

`khortytsia/photos.py` and `khortytsia/screen.mjs` turn one frontal photograph into a carved screen. The whole photograph goes on the sheet, colour evened out. The model then cuts it up: every
board, column, cornice, arch and medallion is a shape of its own, set out by the photograph's own points and drawn with the piece that belongs there. Columns are half round, arches bulge, crests are
cut along their outline. A relief worked out of the photograph's fine light and dark makes the carving catch the light. Needs a sharp photograph from straight in front, old works (public domain), and a
licence that allows changes; with CC BY-SA the sheet itself becomes CC BY-SA, so say so in a CREDITS file.

## New in the shared tools with Shushtar: better plain things

The bar for a whole place, not only its showpieces: a wall seen from close by has real shape; no two houses, trees or people look like copies; dirt, damp and wear lie where water
and feet leave them; people move and work; and it still runs on a phone. Any place may use the parts below, and a place that asks for none of them stays as it was.

- **Weather on plain walls** (`weather.mjs`, `WEATHER` in `render.mjs`; no download). `view.weather` in `site.json`, material by material: `foot` (damp and splashed mud), `rain` (marks under the
  edge) and `over: [surface, threshold, metres, tint]`, a second surface that shows where the first has fallen off, such as plaster over brick. With `"floor": true` the second surface lies in
  the hollows and beside the trodden middle of a pavement instead.
- **Plain things** (`tools/places/plain.mjs`): poles, boards, ropes, doors, shutters, roof beams, spouts, arch stones, tents, jars, baskets, mats, sacks, firewood, millstones; `wear` rounds
  the top of a wall and `drift` heaps earth against its foot. Each takes a `seed`, so that two are never alike. **Houses** (`houses.mjs`): `house(kind, …)` gives eight different houses in parts
  by material, `afar(kind, …)` the light shape of the same house.
- **Real stones** (`masonry.py`, and `shushtar/corner.py` as the example). For the wall or rock that visitors stand beside: single stones become one solid shape with a picture for
  colour and one for form. In `pieces.json`: `plain` (no paint, so shown with and without the painted look), `quality`, `triangles: [computer, phone]`, `grain`, and a wet layer. It costs about 1 to 2 MB
  for a building, so use it only where the guide stops. The light stand-in must have the same measures.
- **Light in rooms of brown stone.** `light.pale` (0 to 1) leaves that share of the colour out of the light that bounces, because rooms of warm stone otherwise turn orange; give `lamp` more green
  and blue as well. `view.flame` sets the size of flames.
- **Far water.** `nature.reach`: up to how many metres water is drawn finely. Without it a hard line can show on wide water where the simple drawing begins.
- **Ground.** Mix several slow and quick noises for grass, stones and bare earth, so that open ground is never one even brown. Trees keep clear of houses (`grove` in `shushtar/model.mjs`); `overlaps.mjs` checks it.
- **Falling water and what it touches** (`cascades.mjs`). Beside each fall of `nav.cascades` the rock is dark, slick and mossy, the pool is white and full of air at the foot, rings run out from it and
  foam hangs round every stone; nothing is needed for that. `nav.washes` (`[x, y, z of the water, direction, width, force]`) does the same for rushing water without a fall, such as the mouth of a tunnel. A
  fall may take four more numbers for a stone that stands in it (how far below the lip, how far across, half its width, how far it throws the water): the sheet leaps over it and parts. `fallStones`
  (`shushtar/shapes.mjs`) lays such stones and those at the foot. Photograph falls from where a visitor can stand: from below the water nothing of it is drawn.
- **Mouths in rock.** `cliff()` (`shushtar/shapes.mjs`) cuts `holes` with a clean, arched edge.
- **A stop under another floor.** The viewer knows the height of every guided stop from walking the path, and refuses a short cut that ends on the floor above it. `check.mjs` walks only the full path, so also press through
  the guide in the viewer when a stop lies under or over another floor.
- **Rooms under the rock.** `nature.cover: true` keeps the sun and the mirrored sky off rock and water that lie deep inside. Put plain rock some way behind hand-made walls that do not quite meet: a crack is
  then dark and shows no sky. `light.spots` with an element in `fine` stores finer light for one room (`fine.py`).
- **Land from above.** `aloft.farms` draws orchards, ditches and fields (2: a gravel river bed as well) during the opening flight; `shushtar/afar.mjs` adds date groves, villages and boats.
- Never write `pow(x, 2.)` in a shader when `x` can be below zero: some phones then give no number, which showed as black marks.
- Not known: how fast this runs on a real phone. In our test on a computer without a graphics card, set to a phone's screen, a view here took less time than one at Machu Picchu.
- **Missing halves.** Surfaces are drawn on one side only. `python tools/places/halves.py <slug> [phase]` looks round from many spots near the stops and lists what a visitor sees from behind, where nothing
  is drawn; run it for every place. Cloth takes `thin` in the place's materials: `true` draws both sides, and a share such as `.24` also lets the sun shine through. A new place calls `outward()`
  (`plain.mjs`) in its `model.mjs`, because `bar()` otherwise draws the inside of a pole, as the older places and their stored light expect.
- **Layered rock.** A material with `strata: 1` is drawn as beds of sandstone: paler and darker layers, seams, clefts, dark rain crust, dust on the ledges; `strata: 2` is the same rock beside water, with damp and moss.
  `cliff(…, crag)` (`shushtar/shapes.mjs`) also cuts the shape along the same beds, so that hard layers stand out and soft ones are hollow, and returns `ledges`, points where bushes can grow. `level` (0 to 1) on a
  material sets how flat a surface must be to be painted from above; lower it when the top of a rounded bank looks stretched.
- **Other colours for one date.** `export const added = { <phase>: { <material>: … } }` in `model.mjs`, and `hours.<phase>.view.weather` in `site.json`.
- **A town on a cliff** (`shushtar/rim.mjs`): houses on high leaning footings with piers, set along the edge of a gorge, after the photograph of 1885; sheds with barrel vaults, broken yard walls, storks' nests.
- **Turban and great cloth** (`shushtar/mill_people.py`, the company `crew-mills`): a turban wound from seven turns, a long coat with sash and cloak, and a cloth over head and body that is laid over the outline
  of the figure in a second instead of being draped for minutes. The dress follows Jane Dieulafoy's notes of January 1882. Look at one with `look.py shushtar out/ merchant --crew=mill`.
- An arch or vault needs a wall under each foot: give the wall's inner face the arch's own half width, and look from inside as well as from the front.

## New in the shared tools with Hwaseong

- **Earth that nobody walks under.** A field of `nav.fields` with `s: 1` is solid: a visitor who stands lower than its surface is stopped (`mound` and `blocked` in `walk.mjs`). Use it for every bank and heap that is drawn over the land. Without it the guide walks in under the grass, as it did here before the sixth stop. To check a place, walk each guided way and compare the feet with the drawn ground above them.
- **`slim.mjs`** takes triangles out of a packed crowd (`people.glb`) and keeps pictures, normals and outline. Twelve people lost 30% of their triangles and 0.45 MB, and moved by less than 3 mm.
- **`phone` in `site.json`** (`{ "slope-x": 58 … }`): how hard `phones.py` packs the surfaces of a place that is heavy.
- **Stand inside every arch.** `backs.py` looks from open ground near the stops, so it does not enter a passage. All arch passages here were drawn from the wrong side and it said nothing. Photograph each vault from inside, and each wall that has a plain block behind its stones: the block hides stones that face the wrong way.
- **`view.gaits` in `site.json`** says how a shape of this place walks when another place uses the same name for a different animal or dress (`"ox": "ox"`).
- **`above` on a stop**: the way there is flown. The words wait until the visitor has landed, and "Skip the walk" ends the flight.
- **`by` on a stop with `above`**: the points `[x, y, z]` the flight passes, and `secs` for how long it takes. Without it the flight goes straight, also through a pyramid that stands between: it only knows the height of the land. With it the flight begins at the visitor's eyes, not at `above`, and rises from there; from anywhere but the stop before, the visitor is set down at once. Example: stops 3, 5 and 7 of `teotihuacan`, about 500 CE. Look at pictures from the whole way, also of leaving a porch and coming down through a court.
- **Check every flight before anyone walks a place**: start the server, then `node tools/qa/flights.cjs <slug> --port <port>` (needs Playwright, takes about 10 seconds a place). It flies every opening and every way to a stop with `above`, on a wide and on a phone-shaped screen, and fails if one goes through something drawn. A straight flight comes down slowly and often meets a roof near the end: give the opening its own points too (`by` under `start.above`).
- High in the air the viewer hides what is close to the eyes, so that far roofs stay clean. On top of a pyramid that once cut open its floor. It now also counts how far the landing place is (`glide.by`).
- No stone may lie across a sharp corner of a wall: `corners()` in `hwaseong/wall.mjs` ends the courses there.
- Worth copying into another place: single bricks, arch rings, vaults and doors with plates of iron (`hwaseong/brickwork.mjs`); houses put together bay by bay, so that no two are alike (`homes.mjs`); flooded rice fields, kitchen gardens, lotus, reeds and wild flowers (`meadow.mjs`). A patch of rice is stored once and set thousands of times, so all of `meadow.mjs` costs about 0.3 MB.
- Models travel compressed, so count them as `tests/test_places.py` does. A list that looks long may cost nothing.

## Hwaseong: sources and what still needs checking

The north-east corner of Hwaseong Fortress in Suwon, Korea, and its north gate: the building site on an October morning of 1794 (7 stops),
the finished wall on a June evening of 1797 (11 stops), and today (3 stops). The rest of the wall, 5.7 km, is there to be seen from the air and from the wall.
The first stops say where this is, who built it and why.

- Main source: the building record of 1801 (*Hwaseong seongyeok uigwe*), volume of drawings, 43 scans on Wikimedia Commons (KOGL Type 1, free with credit). We read the measures and the machines on the scans ourselves; the translations are ours, and no specialist in classical Chinese has checked them. The pages of the gates were not among the scans: those measures come from the Gyeonggi cultural foundation's pages on the same record.
- Line of the wall, gates, pond and streets: Overture Maps and OpenStreetMap (© OpenStreetMap contributors, ODbL). Heights: Copernicus DEM GLO-30, smoothed; single heights are ours.
- Everything is modelled by us (`hanok.mjs` timber halls and roofs, `wall.mjs` the wall, `gates.mjs` and `north.mjs` the gates, `work.mjs` the machines and carts, `town.mjs` and `city.mjs` the houses, `brickwork.mjs` bricks and doors, `homes.mjs` single houses and shops, `meadow.mjs` rice fields, gardens and flowers, `trees.mjs` the pines and willows, `people.py` twelve people in Joseon dress, `life.mjs` who stands where, `paint.py` the painted beams and name boards). No photograph or scan is in the model.
- Law: an older English text of Korea's Cultural Heritage Protection Act (WIPO Lex 497851, art. 34) asks permission for rubbings, photo prints and photography that may harm state heritage. We found no rule on a model of one's own. We could not reach the newer text. This is a reading, not legal advice, and it holds for a free site.
- Guesses: how full the town was, the gap that lets the palace show from the pavilion, farmland inside the east wall, mist in the opening flight, all houses, shops and goods of the town, the fields' exact place, trees, where the building yard lay and what stood where in it, the measures of the hoist, the stair up to the north gate, the line of the steps from the secret gate to the pavilion (that there were stone stairs is recorded), the dragons painted in the arch of the north gate and the plates on the doors (after other Korean gates), colours of clothes, where people and animals stand, the carving and place of the dragon-head spout, the hand of the name boards (set in a free font, `signs.ttf`).
- Simplified: in October 1794 the north gate is shown complete and its neighbours are not; the wall is shown in stages that we chose. The pond has today's outline with the small island of the record. The stones that were renewed after 1975 are not told apart.
- Debated, and said so in the guide: whether Crown Prince Sado was ill or the victim of a plot.
- King Jeongjo is not shown.
- The murmur (`voices.py`): everyday Korean words in an order without sense, spoken by Supertonic 2, a Korean voice (model under OpenRAIL-M). No speaker of Korean has heard it, nor the Korean names in the guide. The music is ours.
- To check: no specialist has read the texts, nobody has listened to the whole guide, and no real phone was used.

## Gothic buildings (new with Notre-Dame)

`tools/places/notre-dame/kit.mjs` draws Gothic work from a few measures, for any place. A wall has a plane of its own: `u` along it, `z` up, `d` into it; `on(u, z, d)` puts that plane into the place.

- `pierced` (a wall with openings and their depth), `outline`, `foils`, `circle` (shapes of openings), `mould`, `roll`, `splay` (mouldings), `limb`, `rib`, `web`, `vault` (ribbed vaults), `window`, `rose` (tracery with panes), `pinnacle`, `gable`, `finial`, `crockets`, `rail`.
- `Stone` keeps two parts: walls of laid blocks, and in `fine` what the carver cut from single pieces, without joints.
- **`ashlar: [length, height]`** in a material draws the joints of laid stone on any wall, at true size in the place, so plain walls need no picture of their own.
- **`stained: 1`** in a material makes glass that is coloured from inside and dark from outside; `slim` is the width of a pane. `view.stained` sets its strength and `view.stain` lists where the sun throws its colours on the floor. `view.within` ([x0, x1, y0, y1]) is the building itself: outside it no colour falls. `bake.py` counts such panes as dimmed sky; `light.pale` says how much of it comes in.
- **`view.dusty`** (0 to 1) sets the dust in the sun's beams. Behind stained glass the full amount lays a beige veil over a whole church; here it is .06.
- **Look at the edge of every opening from inside and from outside.** For days the thickness of all our walls was drawn from the wrong side: from the square nothing showed, because mouldings hid it, but inside every window had a bright gap. One clean picture (30 frames) straight at a plain window shows it.
- **`bare: 1`** in a phase's own materials (`added.<phase>.<material>` in the model's file) leaves the paint off painted sculptures, so the same figures are coloured in one century and stone in another.
- **`tools/places/route.mjs`** finds the way round for a leg of the guide that `check.mjs` calls barred, and prints the points for `via`.

## Notre-Dame: sources and what still needs checking

The cathedral of Paris on a June afternoon in 1258, four months after the first stone of its south front (14 stops); on 19 May 1182, when the high altar was made holy and the nave was a building site (5 stops);
on 7 November 1455, when Joan of Arc's mother stood before the bishops (5 stops); on the evening of 15 April 2019, when the roof burned (4 stops); and today (5 stops). The first stops say where this is, who built it and why.

- Main sources: the order of the work after Columbia University's *Mapping Gothic*; Marcel Aubert's book of the 1900s (public domain) for lodge, altar, screen and the first stone; the French ministry of culture on the screen found in 2022; CNRS on the iron staples; Lindsay Cook on the prisoners of Orly; FranceArchives on the square; the *Livre des métiers* for the rules of the trades. All are in `place.json`.
- Outline of the church, island, river and today's city: Overture Maps and OpenStreetMap (© OpenStreetMap contributors, ODbL). Streets of the medieval island after Delagrive's plan of 1754. Heights: Copernicus DEM GLO-30, smoothed.
- Everything is modelled by us (`church.mjs`, `front.mjs`, `interior.mjs`, `first.mjs` the church of 1182, `works.mjs` the yard, `town.mjs`, `market.mjs`, `afar.mjs`, `people.py`, `sculptures.py`, `paint.py`). No photograph, drawing or scan is in the model, and no figure copies a real one.
- Law: Notre-Dame is not on the French list of national domains whose image needs a permit, and we found no rule on a model of one's own. A reading, not legal advice, and it holds for a free site.
- Guesses: the state of the works in both years, the yard, crane, tracing floor and landing place, all houses and shops (the streets are placed after a much later plan), which colour was where, the scenes of the screen, the form of the first spire, stalls and stained glass, the wall of boards of 1182, clothes, and where people stand.
- Simplified: today's church is shown without chairs, new altar, cranes and scaffolds, and today's city only as plain blocks.
- Debated, and said so: the first year of the work, when Jean de Chelles died, whether four-part music belongs to Christmas 1198, how the scene at the prison door of 1251 went, how much hunger the eruption of 1257 caused, and how the heads of the kings came to be buried.
- The sheet with about two thousand names in the rooster of the new spire, and its three relics: Aleteia, 19 December 2023. That singing in two voices is older than this church: University of Cambridge, on a piece written down about 900. The weathercock (`rooster()` in `church.mjs`) is our own, not a copy.
- The music and singing are computed by us (`music.py`) in the manner of the time. No old piece is copied. The murmur (`voices.py`) is everyday French in an order without sense; it speaks as people do now.
- To check: no specialist has read the texts, no French speaker has heard the names, nobody has listened to the whole guide, and no real phone was used.

## Animals and people that stand a close look
`tools/places/amarna/stallions.py` and `royal.py` hold the horses, the king and the skin of the chariot. What they taught:
- Loose hair, threads and feathers need a smooth shape for the light figure (`under`, made by `wrap()`), or the picture breaks up into thousands of scraps.
- Points that lie on each other must be made one (`whole()`) before a shape is made lighter.
- A thin collar or cloth on skin needs its light shape a centimetre out, or the lighter body hides it.

## Where every copy stands (`stock` in `render.mjs`)
Trees, stones and houses that repeat are stored once and drawn many times. Which copies are drawn near, far or not at all changes as the visitor moves.
- Where a copy stands goes to the graphics card once, as one picture of numbers (`tStock`). While the visitor moves only the numbers of the copies change (`ids`), and only those that differ. Before, every list of positions was written again: 13,551 writes and 56 MB in one flight of 77 pictures; now 159.
- `getMatrixAt` of such a crowd reads the stock; its own matrix list holds a single entry.
- On a touch screen a new time is fetched first, then the old one is let go, then the new one is unpacked (`ready`, `leave`). There, pictures are unpacked one at a time.
- A visit on a phone that ended without a goodbye makes the next one lighter for a week (`cg_open`, `cg_light` in the browser's own storage; nothing is sent).
- Measured in desktop WebKit and Chromium; the test page for one heavy place ran to the end on its owner's device on 1 January 2027.
