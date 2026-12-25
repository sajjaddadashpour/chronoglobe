# Stories

A story is a written card, a stop on the Earth history tour, a narrated film of two to three minutes, and something to try at the end. The page is `/stories/`.

The films are drawn by our own code and saved as videos, so everyone sees the same film whatever their graphics card can do. Only the part you try is drawn live. Each film mixes two kinds of picture:

- **Film shots** show what a place or a moment looked like: real photos and maps, computed worlds, and artist's reconstructions. They fill the screen.
- **Paper drawings** explain: charts, comparisons, numbers. **Ink is what was found or measured, pencil is what we worked out or imagined.**

A film shot that is not a real photo or map carries the word "Imagined" in its corner. A real photo names who took it. A story needs both: great pictures and clear information.

## The parts

| File | What it is |
|---|---|
| `public/data/stories.json` | The card, every claim with its label and sources, and the tour stop it belongs to |
| `public/stories/<id>/story.mjs` | The drawing: `draw(t, stage)` for each moment, and `try(stage, value)` for the hands-on part |
| `public/stories/<id>/words.json` | The spoken lines and their times (written by `tools/stories/voice.py`) |
| `public/stories/<id>/film-wide.mp4`, `film-tall.mp4` | The film as the page plays it, 16:9 and 9:16, without captions. Made by `film.cjs` |
| `public/stories/<id>/poster.jpg`, `poster-tall.jpg` | One frame of each |
| `public/stories/<id>/*.jpg` | The pictures the film is made from; the page itself does not load them. A picture with a `-depth.jpg` beside it (light is near) can move with depth |
| `public/stories/real.mjs` | Shared: the film shots. Earth, the Moon whole or cut open, molten rock, crust, the collision that may have made the Moon, the young Solar System, the deep sea, crystals and atoms, and photos that move with depth |
| `public/stories/ink.mjs`, `plate.mjs`, `stage.mjs` | Shared: engraved 3D, the page with its lettering, and the clock |
| `public/stories/player.mjs` | The page around it |
| `tools/stories/walk.cjs`, `walk.html`, `walk-shots.json`, `walk-depth.py` | Films shots inside the walk through Persepolis |

An event in `public/data/earth-history.json` with `"plate": "<id>"` shows a "Watch this story" button.

## Making one

1. Open the sources first. Write each claim, its label (`docs/labels.md`) and its source in `stories.json`. Anything imagined gets the label `drawn`, with a line that says what was imagined.
2. Write the lines in `tools/stories/scripts.json`: two to three minutes, one idea a line, in words a 12-year-old knows. Rests are part of the script: `pause` is the silence after a line, about a second between thoughts and two where the picture changes. Use `say` where a number must be spoken differently.
3. `voice.py` makes the narration and the timeline. A name the voice does not know is skipped silently: add it to `pronounce.txt`, then have a person listen.
4. Plan the shots. Open with the strongest picture, and do not stay on paper for more than about 20 seconds. Use `stage.film(name, settings)` for a live world and `stage.still(picture, move)` for a photo. `tools/stories/depth.py` works out the depth of a picture; `render_bones.py` and `render_scenes.py` render the bones, the camp, the footprints and the laboratory in Blender. `walk.cjs` films inside a 3D place, with its people, animals and fire moving; play those pieces with `stage.roll`. Never bend a photo of a real person: pan across it only.
5. Draw each scene against the line ids (`stage.at('sink')`), so a new take of the voice moves the pictures with it. Use `go(t, a, b, n)` for a camera move, so that a longer shot moves more slowly and not further. Draw both layouts: `plate.wide` is true on a computer and false on a phone.
6. End with something to try. It must use the same numbers as the story. Or lead into a 3D place: give the story `"enter": "/place/<slug>/3d/?..."` in `stories.json` instead of `earth`, and make the film's last frame the walk's first view. The picture then stays, with an "Enter this world" button on it (`persepolis`).
7. `sound.py` mixes the voice with slow music and the sound of each place. How full the music is, what is heard where, and single sounds are lists at the top, by line id. Then set the loudness: `ffmpeg -i mix.wav -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 sound.wav`.
8. Look at still frames of every shot in both shapes first. Then `film.cjs` films it, once wide and once tall. Each run makes a video with captions to share and one without for the page, and prints when captions must be light: put that list in `words.json` as `light`. A film takes 20 to 60 minutes without a graphics card.

## Notes

- The page fetches a film whole before it plays, because our server does not answer byte-range requests and iPhones ask for those. With range support the film could start sooner.
- The page writes the captions itself, so they stay sharp and can be turned off.
- Nothing here loads with the globe. The hands-on part lowers its drawing size by itself on a slow device.
- Voice, music and pictures are made with free tools. See `public/stories/CREDITS.md`.
