# Stories

A story is a written card, a stop on the Earth history tour, and a short film that the browser makes live while a voice tells the story. The page is `/stories/`.

Each film mixes two kinds of picture:

- **Film shots** show what a place or a moment looked like: real photos and maps, worlds drawn live, and artist's reconstructions. They fill the screen.
- **Paper drawings** explain: charts, comparisons, numbers. **Ink is what was found or measured, pencil is what we worked out or imagined.**

A film shot that is not a real photo or map carries the word "Imagined" in its corner. A real photo names who took it. A story needs both: great pictures and clear information.

## The parts

| File | What it is |
|---|---|
| `public/data/stories.json` | The card, every claim with its label and sources, and the tour stop it belongs to |
| `public/stories/<id>/story.mjs` | The drawing: `draw(t, stage)` for each moment, and `try(stage, value)` for the hands-on part |
| `public/stories/<id>/words.json` | The spoken lines and their times (written by `tools/stories/voice.py`) |
| `public/stories/<id>/sound.mp3` | Voice, music and pen sounds |
| `public/stories/<id>/*.jpg` | The pictures. A picture with a `-depth.jpg` beside it (light is near) can move with depth |
| `public/stories/real.mjs` | Shared: the film shots. Earth, the Moon whole or cut open, molten rock, crust, the young Solar System, the deep sea, crystals and atoms, and photos that move with depth |
| `public/stories/ink.mjs`, `plate.mjs`, `stage.mjs` | Shared: engraved 3D, the page with its lettering, and the clock |
| `public/stories/player.mjs` | The page around it |

An event in `public/data/earth-history.json` with `"plate": "<id>"` shows a "Watch this story" button.

## Making one

1. Open the sources first. Write each claim, its label (`docs/labels.md`) and its source in `stories.json`. Anything imagined gets the label `drawn`, with a line that says what was imagined.
2. Write the lines in `tools/stories/scripts.json`: about 75 seconds, one idea a line, in words a 12-year-old knows. Use `say` where a number must be spoken differently.
3. `voice.py` makes the narration and the timeline. A name the voice does not know is skipped silently: add it to `pronounce.txt`, then have a person listen.
4. Plan the shots. Open with the strongest picture, and do not stay on paper for more than about 15 seconds. Use `stage.film(name, settings)` for a live world and `stage.still(picture, move)` for a photo. `tools/stories/depth.py` works out the depth of a picture; `tools/stories/render_bones.py` renders the bones in Blender. Never bend a photo of a real person: pan across it only.
5. Draw each scene against the line ids (`stage.at('sink')`), so a new take of the voice moves the pictures with it. Draw both layouts: `plate.wide` is true on a computer and false on a phone.
6. End with something to try. It must use the same numbers as the story.
7. `sound.py` mixes the sound. Then encode it: `ffmpeg -i mix.wav -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 44100 -b:a 80k sound.mp3`.
8. `film.cjs` films a wide or a tall video from the same code.

## Notes

- Sound plays through Web Audio, because our server does not answer byte-range requests and iPhones need those for `<audio>` and `<video>`. If a video is ever put on the site, the server needs range support first.
- The page lowers its drawing size by itself on a slow device. Nothing here loads with the globe.
- Voice, music and pictures are made with free tools. See `public/stories/CREDITS.md`.
