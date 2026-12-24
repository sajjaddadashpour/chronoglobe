# Stories

A story is a written card, a stop on the Earth history tour, and a plate that draws itself while a voice tells the story. The page is `/stories/`. One rule holds everywhere: **ink is what was found or measured, pencil is what we worked out or imagined.**

## The parts

| File | What it is |
|---|---|
| `public/data/stories.json` | The card, every claim with its label and sources, and the tour stop it belongs to |
| `public/stories/<id>/story.mjs` | The drawing: `draw(t, stage)` for each moment, and `try(stage, value)` for the hands-on part |
| `public/stories/<id>/words.json` | The spoken lines and their times (written by `tools/stories/voice.py`) |
| `public/stories/<id>/sound.mp3` | Voice, music and pen sounds |
| `public/stories/ink.mjs`, `plate.mjs`, `stage.mjs` | Shared: engraved 3D, the page with its lettering, and the clock |
| `public/stories/player.mjs` | The page around it |

An event in `public/data/earth-history.json` with `"plate": "<id>"` shows a "Watch this story" button.

## Making one

1. Open the sources first. Write each claim, its label (`docs/labels.md`) and its source in `stories.json`. Anything imagined gets the label `drawn`, with a line that says what was imagined.
2. Write the lines in `tools/stories/scripts.json`: about 75 seconds, one idea a line, in words a 12-year-old knows. Use `say` where a number must be spoken differently.
3. `voice.py` makes the narration and the timeline. A name the voice does not know is skipped silently: add it to `pronounce.txt`, then have a person listen.
4. Draw each scene against the line ids (`stage.at('sink')`), so a new take of the voice moves the pictures with it. Draw both layouts: `plate.wide` is true on a computer and false on a phone.
5. End with something to try. It must use the same numbers as the story.
6. `sound.py` mixes the sound. Then encode it: `ffmpeg -i mix.wav -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 44100 -b:a 80k sound.mp3`.
7. `film.cjs` films a wide or a tall video from the same code.

## Notes

- Sound plays through Web Audio, because our server does not answer byte-range requests and iPhones need those for `<audio>` and `<video>`. If a video is ever put on the site, the server needs range support first.
- The page lowers its drawing size by itself on a slow device. Nothing here loads with the globe.
- Voice, music and pictures are made with free tools. See `public/stories/CREDITS.md`.
