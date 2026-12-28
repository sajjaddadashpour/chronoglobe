# 3D places

A 3D place is a walkable model of a historical site. It opens from the site's card on the globe with
**Enter in 3D**, at the phase that covers the slider year, and has a permanent address:
`/place/<slug>/3d/?year=<year>`. The first place is Persepolis. Ugarit was built as a trial. Its files are here, but it is not in `index.json`, so no card opens it.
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
| `tools/places/<slug>/model.mjs` | the building code: measurements in, shapes out |
| `tools/places/<slug>/terrain.json` | the ground, cut once from Copernicus DEM by `terrain.py` |
| `tools/places/<slug>/site.json` | the place's settings: ground, hour, sun, sky, haze, colour, exposure. `terrain.py` and `bake.py` read it, and `bake.py` copies the light into `light.json` |
| `tools/places/plants.mjs` | trees, vines and palms for any place |
| `tools/places/ugarit/city.mjs`, `city.json` | rules that lay out a town, and what they follow from the plan |
| `public/places/viewer.mjs`, `walk.mjs`, `viewer.css` | the viewer, the same for every place |
| `public/places/walkers.mjs` | people and animals that walk along a line, listed in the building code with `S.troupes.push` |
| `public/places/sound.mjs` | wind, leaves, birds, the animals of the place, water, fire and footsteps, made in the browser, plus any recorded `voices` the place lists |
| `public/places/render.mjs` | how it is drawn: sun, shadows, baked light, sky, haze and finish |
| `public/places/edges.mjs` | soft edges for walls that are stored as plain boxes, worked out while a place opens |
| `public/places/marks.mjs` | the glowing line on the ground round buildings that stood right there |
| `public/places/<slug>/small/`, `surfaces/small/` | the same pictures at half size, for phones. Made by `tools/places/phones.py` |
| `tools/places/pack.mjs` | packs a model for download, and unpacks it again |
| `places3d.py` | the page, with the list of parts and sources as plain HTML |

After changing `place.json` or the building code (`build.mjs` packs the models itself):

    node tools/places/build.mjs persepolis     # Node 18 or later, no packages, no network
    node tools/places/check.mjs persepolis     # walks the guided path with the visitor's own rules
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
- `path`: guided stops for each phase. `via` points are the way there, in plan metres. `lens` (1 to 2) narrows the
  view at a stop, like a longer lens. `text` tells it and `know` says how we know it, in a sentence or two. `shows` (optional)
  is what the guide turns to while it speaks: `on` (how the sentence begins), `look`, `lens`, and `find`, the id of a museum
  piece or a text, which then appears on the caption.
- `guide` (optional): the spoken guide. `voice`, `pace` (.84 is calm), `credit` (it must say that this is a computer voice) and
  `respell`, how to say numbers, dates and names. After any change of words run
  `python3 tools/places/narrate.py <models> <slug>`; a test compares the clips with the text. The clips are fetched one at a
  time, and only after the visitor asked for the guide. Without sound, on "Read instead", or if a clip fails, the page shows the
  whole text. The guide also reads the cards of the `roads`; `tools/places/guide.py` lists every clip.
- `marks` (optional): the line on the ground. Each has a `name`, an `outline` in plan metres, the `elements` it stands for,
  `phases`, and `found`: `true` draws an unbroken line (the building stood right here, by the plan of the dig), `false` a broken
  one (it stood about here). Everything else a visitor sees without a line is an educated guess; list those parts in `guessed`,
  and their cards say so.
- `voices` (optional): recorded voices, played only when sound is on. Each has `file` (in the place's folder), `at`
  (plan metres), `reach` (metres) and `element`, the record that gives its sources, its label and, for a synthetic voice,
  says so. It may have `volume` (.5), `pause` (12 seconds between plays; less than 0 lets a murmur overlap itself), `phases`,
  `inside` (`[x0, x1, y0, y1]`: heard only within that room, from the start each time the visitor steps in) and `text`, shown
  while the visitor is near. `at` may be a list of points; the nearest counts. A file is fetched the first time the visitor comes within its reach.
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
(scrub on slopes), `bare` (no grass). A material with `water: 2` is open sea. `light.lamp` dims or
brightens the fires. `volcano` (x, y) says where the glow of an eruption stands.

`light.phases.<phase>` gives one phase its own hour: any of `sun_colour`, `zenith`, `horizon`, `ground`, `lamp` and a `view`
of its own. `bake.py` writes it to `light.json` as `hours`. With `view.ash: 1` the sky is a volcano's cloud, stones and ash fall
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

A part switches these on with `crop=True` and `tunic={}`; Persepolis and Ugarit keep their figures until somebody rebuilds them.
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
  saw it before, but it spoiled every room here. It is fixed; Persepolis and Ugarit should be baked again.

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
