# Film light: one look for every 3D place

The look of the Persepolis bulls test was approved for Persepolis, and then as the standard for every building in the project.
This is the method, the tools, and what we know and do not know yet.

The idea: Blender's Cycles works out how sunlight and skylight really fall on a building, bounces included. We store the answer in pictures
on the model. The phone then only draws pictures, with no lamps and no shadows to work out. Everything used is free: Blender 5.2, and CC0 scans from Poly Haven.

**What was tested, and where.** One laptop with an RTX 3060 (6 GB) made everything below. Two models were lit: the two bulls of the
Gate of All Lands, and the whole Gate of All Lands from the live Persepolis model. Both were viewed in a browser on that computer, also at phone
size. **No real phone has been tried yet and no frame rate was measured.** Points marked *not tested* are advice, not results.

## Two ways to store it

| | `"store": "film"` | `"store": "light"` |
|---|---|---|
| For | The few things people walk up to: statues, reliefs, painted walls | Everything big: walls, floors, roofs, columns |
| The picture holds | The finished colour, light and stone together | Only the light |
| Detail needed | 3 to 8 mm a pixel | 10 to 70 mm a pixel; the surface's own repeating picture gives the sharpness |
| Drawn as | The picture, unlit | The model's surface times the stored light |
| Cost on a phone | About 0.55 to 1 MB a piece | About 0.04 to 0.33 MB a piece |

A whole walk in "film" would be far too large. **Use "film" for one or two pieces per place and "light" for the rest.**

## Lighting a building

```powershell
$env:FILM_WORK = "film-work"        # downloads and results, kept out of the repository
python tools/places/film/fetch.py   # the CC0 scans and the sky, about 370 MB, checked against Poly Haven's checksums
blender -b --factory-startup --python tools/places/film/film_light.py -- job.json --layout   # groups and detail only, under a minute
blender -b --factory-startup --python tools/places/film/film_light.py -- job.json
```

[example-gate.json](../tools/places/film/example-gate.json) is the job for the live Gate of All Lands. A job holds:

- `model`: one glTF file or several. `without`: name patterns to leave out. **Keep the neighbours in**, even though they are not lit: they shade and bounce light.
- `surfaces`: which material gets which surface (`limestone`, `plaster`, `ground` in [surfaces.py](../tools/places/film/surfaces.py)). Others keep their own colour or picture.
- `groups`: a name, the objects in it (first match wins), `store`, the picture `size` on a computer and on a `phone`. Each group becomes one mesh and one picture.
- Optional: `lamps` turns small flames into lamps that give light (`objects`, `power`, `colour`, `radius`). `join` (or its older name `trim`) makes flat neighbouring faces one, against seams on walls. `"device": "CPU"` leaves the graphics card alone and is slow. `keep_buried` skips the removal of faces nobody can see.
- `lights`: for each hour, the sun's direction in degrees from plan east towards plan north, its height, strength and colour, the sky's strength, and the film exposure.

The result is `model.glb`, the pictures for computer and phone, the sky, and `film.json` with sizes, times and what the viewer needs.
[viewer-light.js](../tools/places/film/viewer-light.js) puts them on in three.js. Its `surface` hook is where the walk supplies its own repeating stone and plaster.
Pack `model.glb` with meshopt as the build already does; this script leaves it unpacked.

A stopped run carries on where it was. `--only evening-walls` does one piece again.

Things that matter when choosing groups:

- Read the `mm a pixel` and `% of the picture used` that `--layout` prints. Change the groups until they are sensible.
- Put smooth or fluted things (shafts, bases, statues) apart from small separate parts (carved leaves), with `"unwrap": "chunks"`. Mixed together, the gate's columns came out blotchy.
- Do not include far, simplified copies of the same object. They sit inside the good ones and spoil the light.
- Upright round shafts, fluted ones too, get `"unwrap": "round"`: each is unrolled as one sheet. Cut into slivers they came out blotchy.
- People and carvings that bring picture places of their own, without overlaps, can keep them for the light with `"unwrap": "own"`.
- Faces hidden inside other solid parts are removed by themselves, so that they take no room and spread no darkness.

## Dark rooms

The gate's hall first came out banded and speckled. Four causes were found and mended in the script:

1. Sunlit and dark walls share one picture, and the dark ones had only a dozen steps of brightness. The picture now holds the **square root** of the light, and viewer-light.js squares it again. **The script and the viewer must therefore be updated together, and pictures made before this change must be made again.**
2. The denoiser smeared the black between the pieces into their edges. The gaps are now filled first.
3. Fluted shafts were cut into thousands of slivers. See `round` above.
4. Stored light now gets eight times the samples of the job, 512 by default.
5. (Version 2.1, from the Teotihuacan work.) Dim places stopped too early and came out spotted, so stored light now runs to a finer limit (`noise`, .003 instead of .012).
   Tested alone on the gate: the dark walls and the shaded side of the columns came out clean, and the whole gate took 1,245 s against 1,205 s for the run without it, both while other work shared the card.

**A setting to use with care: `"unlit": 1e-5` on a group**, also from the Teotihuacan work, where it removed thin dark lines at the joins of parts. It treats places with almost no light as hidden and fills them from their neighbours.
On the gate it did soften the dark line at an outside corner, but in the dark hall it took truly dim walls for hidden ones and painted patches and bright lines. It is off unless a group asks for it. Use it for bright, outdoor groups only.

Lessons from other places: faces that point inwards come out black in stored light, so check their direction first. A dim photograph of a wall used as paint makes a room too dark; lighten it by one factor (both from the Teotihuacan work).
A bright slit in a dark room is usually a real gap in the model, with the back of a face behind it. The one over the gate hall's door was.

The hall is still very dark, as it was: the walk must brighten the view indoors, as an eye does.

## Statues for a walk that has its own lights

[statue_surface.py](../tools/places/film/statue_surface.py) stores no light at all, only the stone's colour and its carved detail (a normal picture in object space), so that the walk's own sun can fall on the statue.
The west bulls are the example. Each takes 46,000 triangles and two 4096 pictures at about 2 mm a pixel, and 3 to 4 minutes on the card. Run it with `--layout` first: it writes only the shape and its layout.
Anything seen from below, such as a capital on its column, needs `"underside": true` in its copy. `"device": "CPU"` leaves the graphics card to others: about 13 minutes a statue instead of 4.
[capitals.py](../tools/places/film/capitals.py) holds the double bull, double man-headed bull and double horned lion of Persepolis; [relief.py](../tools/places/film/relief.py) makes low reliefs as height pictures, on the processor alone.

Deep folds such as nostrils and curled horns used to land on top of other parts in the picture, which gave ragged dark patches. `charts` in bake_part.py now lays such faces down apart.

## Time on the shared graphics card

| Building | What | Time |
|---|---|---|
| Whole live Gate of All Lands, one hour of day | 5 "light" pictures (four at 2048, one at 1024), 512 samples, 1.1 million faces casting shade | about 9 min of light (111, 78, 267, 58 and 35 s) while others shared the card, plus a minute to load |
| Two bulls and their doorway, one hour | 3 "film" pictures at 4096 and one at 2048, 64 samples, from a sculpt of 4 million points a bull | about 12 min (220 to 275 s each, walls 56 s) |
| Sculpting a bull finely | Processor, not graphics card | 8 to 9 min |
| One still, 1620 x 2860, 256 samples | | about 4 min |

So plan on **5 to 10 minutes per ordinary building per hour of day, and 4 minutes more for each showpiece**. A guess from these numbers, not a test:
a place of ten buildings and two showpieces needs one to two hours for each hour of day or date.

All places share one card with 6 GB. Run **one job at a time**. Two at once were not tested and may run out of memory. Use CUDA: OptiX failed with this driver.

## Keeping a whole walk small enough for a phone

The limits in [places.md](places.md) stay: 11 MB on a phone and 19 MB on a computer for one phase.

| Measured, one hour of day | Phone | Computer |
|---|---|---|
| Whole gate, "light": doors, walls, shafts, bases, capitals | 0.70 MB | 1.9 MB |
| One bull, "film" | 0.75 to 1 MB | 1.3 to 1.9 MB |
| Bulls' doorway, "film" | 0.55 to 0.75 MB | 1.2 to 1.6 MB |
| Sky | 0.25 MB | 0.25 MB |
| Shape of two bulls and doorway, about 46,000 triangles a bull, not packed | 2.2 MB | the same |

A budget to start from: sky 0.25 MB, eight buildings in "light" at 0.75 MB is 6 MB, two showpieces 2 MB. That leaves under 3 MB for shapes and repeating surfaces,
so **a plain room should share a picture with its neighbours** and not get its own. One 1024 picture for a small house or four rooms, about 0.15 to 0.3 MB, is a fair first try. *Not tested.*

Memory on the phone's graphics chip is a second limit, and WebP does not help with it. A 1024 picture takes about 6 MB there, a 2048 one 22 MB, a 3072 one 50 MB and a 4096 one 89 MB.
Four "light" pictures cost 22 MB; one bull costs 50 MB. Therefore: load the showpiece's picture when the visitor comes near and drop it when they leave, hold one hour of day at a time, and use 2048 for showpieces on phones if 3072 proves heavy.

## People and other moving things

Tested with plain upright figures, in sun and in shade: stored light uses materials that lamps do not touch, so a normal sun lamp and sky lamp can be added for the people alone.
`lampsFor` in viewer-light.js makes both from the same job, and `lit(point)` asks whether the sun reaches a spot. Figures outside looked right beside the walls.

- One lamp serves everyone, so the yes or no must be applied to each figure (in its material, or by drawing it separately as the test did).
- Give each figure a soft dark spot under the feet, because walls and ground cannot receive its shadow. *Not tested.*
- Indoors the sky lamp is too bright. `bake.py` already makes a grid of light through the whole Persepolis walk; people should take their light from that. The two have *not been tested together*, and must use the same sun.

## Plants

*Not tested.* Advice: leave plants out of `groups` but in `model`, so that they shade the building while the walk keeps drawing them as it does now, with the lamps or grid used for people.
Leaves are too many and too small to store light on. A trunk or a clipped hedge could be a "light" group. Leaf pictures with see-through edges need checking first: they should let light through in Cycles.

## A place shown at several dates

*Not tested.* Each date needs its own light only where something changed.

1. Make one job for each date, with that date's `model` and its own `out` folder.
2. Give buildings that stand unchanged, with unchanged neighbours, the same group names, and relight only groups that changed or stand close to a change. Low sun throws shadows far: at 14.5 degrees a 10 m wall shades 39 m.
3. Let two dates share a stored picture only if the group's shape is exactly the same, because the places in the picture come from the shape.
4. Load one date at a time and drop the old pictures. Each further date then costs download only when chosen, though it counts in the site's total.
5. Offer one hour of day at each date unless a second hour tells the visitor something. Every hour doubles the time and the files.

## The bulls: a showpiece from start to finish

This is a worked example with its own scripts: `manbull.py` (the sculpt, needs `sculpt.py` beside this folder), `scene.py` (gate, light, stills and storing), `bake_part.py`, `pictures.py`, and `viewer-example.js` (the walk page).

```powershell
blender -b --factory-startup --python manbull.py -- 0.005 film-work/out/bull.npz    # fine
blender -b --factory-startup --python manbull.py -- 0.016 film-work/out/low.npz     # light copy
blender -b --factory-startup --python scene.py -- --jobs "sunset:photo:1620x2860:256:out/film_sunset.png"
blender -b --factory-startup --python scene.py -- --bake out/bake --samples 64      # ONLY="sunset-door glb" does part of it
blender -b --factory-startup --python pictures.py -- stills light grain
```

The steps for any statue: sculpt it finely, make a thin copy (46,000 triangles a bull), cut the copy into about 90 large pieces, and store the fine one's light on it.

## Still to fix

- Fine lines where the pieces of a picture meet, seen on the bulls and in dark corners.
- Angular edges and a streaked wing close to the bulls, because the thin copy is too thin there.
- In the gate's dark hall the wall corners and ceiling are still a little patchy.
- Light is fixed: no glints that move with the visitor, and no moving shadows.
- The example job leaves out the ground, so light bouncing up from it is only approximate. Include it, and give it a stored picture near the building.
- The bulls' stone is paler than the real stone and the faces are plain.
- Once a stored picture came out empty after 5 seconds, for a reason we do not know. The scripts now stop and say so.

## Sources and labels

A convincing picture does not make a shape better known. Labels stay with the shape: storing light changes none of them, and the card must still show them.

- The bulls' broken faces are **our reconstruction** (unconfirmed lead). So is the exact pose of details lost on the stone.
- The height of the man-headed bulls' pedestal is roughly 1.1 m, read from Schmidt's plate 9. The first test pictures used 1.20 m, estimated by eye.
- The heads, horns and ears of the west bulls are **our reconstruction** (unconfirmed lead), because they are broken off on the originals. Where their curls lie was read by eye from photographs.
- Sizes follow E. F. Schmidt, *Persepolis I* (1953).
- These bulls face east, so at sunset their faces are in shade. Golden light on them means sunrise. Work out the sun from the place's latitude and the building's true direction.
- Surfaces and sky, all CC0 from Poly Haven: concrete_wall_007, cliff_side, dry_riverbed_rock, dry_ground_rocks, aarfontein_pan. They give texture; they are not scans of Persepolis.
- Photographs looked at for shape and never used as textures, from Wikimedia Commons: Carole Raddato (CC BY-SA 2.0), A. Davey (CC BY 2.0), Sima Farshid (CC BY-SA 4.0), Pentocelo (CC BY-SA 3.0), dynamosquito (CC BY-SA 2.0), and Bockomet, Yare zaman2000, Diego Delso and Ali mjr (CC BY-SA 4.0). For the west bulls: Franco Pecchio and Petra Kohlstädt (CC BY 2.0), David Holt (CC BY-SA 2.0), Majid Taghipour, Ziegler175 and Wojciech Kocot (CC BY-SA 4.0), Alireza Javaheri (CC BY 3.0) and Hansueli Krapf (CC BY-SA 3.0).
