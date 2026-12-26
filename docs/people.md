# People for a walkable place, good enough to stand next to

What this makes: `people.glb`, `people-colour.webp` and `people-form.webp` for one place. Each person has a body, face, hair and clothes of
their own. Made for the House of the Vettii (PR 32) on 26 December 2026. Everything runs on an ordinary computer, without a graphics card.

The clothes and hair for the House of the Vettii are in `tools/places/vettii/people.py` and `tools/places/ugarit/people.py`, which arrive with those places. The shared parts are here: `body.py`, `drape.py`, `dress.py`, `hair.py`, `look.py`, and the picture tools in `persepolis/people.py`.

## Run it

    python -m pip install bpy numpy pillow scipy embreex fast-simplification scikit-image        # Python 3.13; Blender as a module
    python tools/places/look.py vettii out host --head   # test: head and hair of one person, under a minute
    python tools/places/look.py vettii out host          # test: the whole person, 2 to 4 minutes

For your place:

1. Copy `tools/places/vettii/people.py` to `tools/places/<slug>/people.py`. Change `vettii` in `T.OUT` and `people-vettii` in `T.WORK`, and write your own `T.PEOPLE`.
2. Look at the heads first (`--head`), then the bodies. Change, look again. A cloth is kept once it has been draped: delete
   `<name>-tunic.npy` in the work folder, or set `PEOPLE_FRESH=1`, after changing a body, a pose or the cut.
3. `python tools/places/<slug>/people.py <name> <name>` bakes those people, 2 to 4 minutes each. Two at a time at most: each needs about 2 GB of memory.
4. `python tools/places/<slug>/people.py pack` writes the three files. Then:
   `node tools/places/pack.mjs public/places/<slug>/people.glb` and `python tools/places/phones.py <slug>`.

Eight people come to about 2.5 MB on a computer. The viewer expects one picture of 4096 x 2048 for up to eight people.

The bodies are MakeHuman's (CC0). `body.py` fetches them once from registry.npmjs.org (about 100 MB) and checks them. To keep everything in one folder,
set `HUMAN_PACK=<folder>/human.tgz` and `PEOPLE_WORK=<folder>/people-<slug>`.

## What to set for each person

| Setting | Meaning |
|---|---|
| `age`, `tall` | 0 young to 1 old; metres |
| `build=(muscle, weight)` | each from -1 to 1, 0 is average |
| `kin={'caucasian': .7, 'african': .3}` | shares of MakeHuman's three basic heads (also `asian`). Choose them from research on the people of your place, and call the result an illustration |
| `skin`, `tan` | a skin picture from the pack, and a tint on it. The pack has young, middle-aged and old skins for all three |
| `face={...}` | small shapes, such as `nose/nose-hump-incr`. All 1,037 names: `body.pack('targets.pack')[0]['targets']` |
| `crop=True` | hair from `hair.py`. `locks=dict(long, wide, lift, body, trim, nape, recede, curl)` for short hair; women get hair combed back to a knot, `curls=True` adds a raised front |
| `stubble` | .13 shaven, .45 unshaven |
| `tunic={}` | one cloth from shoulder to hem. Change it with `dict(half, sleeve, deep, blouse, folds)`; `length` is the height of the hem as a share of the height of the neck |
| `stripes`, `band`, `trim` | two stripes from the shoulders; width of the hem band; their colour |
| `arms`, `grip`, `palm`, `carry`, `step`, `nod` | the pose, and what is carried |

For other dress: `T.skirt` drapes a gathered skirt or kilt from the waist, `T.poncho` a wide robe, and `mantle` a cloak over the head. For a cut they do not
know, write a function like `dress.tunic`: flat cloth, seams, pinned points. The solver in `drape.py` does the rest. Wigs, shaved heads and
topknots are not in `hair.py` yet. Start from `locks` or `combed` and change the hairline, the crown and the length.

## The viewer

`public/places/render.mjs` gives skin and eyes their own light (from the alpha of `people-colour.webp`), softens wrong
normals along folds, and lets light reach round a head. Places without that alpha look nearly the same as before. It is all inside `#ifdef PERSON`.

## What we learned the hard way

- Start the cloth as a tube already laid in folds. Smooth cloth ends as a sack.
- Let the seams close for about 30 frames before the arms move, or an arm slips out of the sleeve.
- Keep hanging hands clear of the skirt, or they lift it.
- A cloak must start outside the clothes below it, and those must have their faces turned outward.
- Bake each part only from its own full shape. Otherwise skin takes the colour of the sleeve on it.
- Check what a garment, colour or stripe meant before using it. In Rome, two narrow purple stripes marked a knight.
- Clothes do not swing in walking, and faces do not move. Nobody has solved that here yet.
