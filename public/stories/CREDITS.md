# Credits for the Stories

- **Bones** (`lucy/bones.bin`): OpenSim bone geometry, CC BY 3.0, as packaged by MyoSim (Apache 2.0), from the Rajagopal full-body model (MIT). Changed: simplified, smoothed, and rescaled to the proportions of A.L. 288-1 and of a chimpanzee by eye. They are modern human bones and not scans of a fossil.
- **Moon map** (`moon/moon-map.jpg`): US Geological Survey Clementine map, by way of Celestia and Stellarium. Public domain.
- **Photo of the Genesis Rock** (`moon/genesis-rock.jpg`): NASA, S71-42955, August 1971, https://images.nasa.gov/details/S71-42955 . Cropped, and enlarged with Real-ESRGAN.
- **Photo of a Canyon Diablo meteorite** (`earth/canyon-diablo.jpg`): Dave Pape, CC BY 2.0 (https://creativecommons.org/licenses/by/2.0), https://commons.wikimedia.org/wiki/File:Canyon_Diablo_meteorite.jpg . Cropped, and enlarged with Real-ESRGAN.
- **Earth from space** (`earth/day.jpg`, `night.jpg`, `relief.jpg`): Solar System Scope, CC BY 4.0 (https://www.solarsystemscope.com/textures/), as resized and merged for three.js. Made smaller.
- **Relief of the Moon** (`moon/relief.jpg`): worked out from the height map of the Moon in the examples of globe.gl (MIT, https://github.com/vasturiano/globe.gl). It appears to be NASA's Lunar Reconnaissance Orbiter height map, which is public domain; the example does not name its source.
- **Meteor Crater** (`earth/crater.jpg`): US Geological Survey, D. Roddy, public domain, https://commons.wikimedia.org/wiki/File:Barringer_Crater_aerial_photo_by_USGS.jpg . Dust specks removed and enlarged with Real-ESRGAN.
- **Apollo 15 on the Moon** (`moon/rover.jpg`): NASA, AS15-86-11603, 31 July 1971, https://images.nasa.gov/details/as15-86-11603 . Made smaller, nothing else changed.
- **Hadley Rille from orbit** (`moon/hadley.jpg`): NASA/GSFC/Arizona State University, Lunar Reconnaissance Orbiter, https://images.nasa.gov/details/GSFC_20171208_Archive_e001054 . Enlarged with Real-ESRGAN.
- **The Afar region from orbit** (`lucy/afar.jpg`): NASA, ISS033-E-013632, 20 October 2012, https://images.nasa.gov/details/iss033e013632 . Cropped.
- **Lucy's world** (`lucy/dawn, sunset, face, hand, valley, walker.jpg`), **the white rock on the ground and the crystal close-up** (`moon/white-rock, crystal.jpg`), **the evening Moon** (`moon/dusk.jpg`) and **the Arizona evening** (`earth/arizona.jpg`): AI-made pictures from Sajjad's first Chronoglobe films, made with ChatGPT. The lettering was removed and they were enlarged with Real-ESRGAN (BSD 3-Clause). They are imagined, and the films say so.
- **Bones in the film shots** (`lucy/bone, found, pelvis.jpg`): the same bone models as below, rendered in Blender by `tools/stories/render_bones.py`.
- **The camp at night, the footprints and the laboratory** (`lucy/camp, prints.jpg`, `earth/lab.jpg`): modelled and rendered in Blender for Chronoglobe by `tools/stories/render_scenes.py`. Imagined. The footprints follow published descriptions of the Laetoli trail and are not a scan of it.
- **Persepolis** (`persepolis/film-*.mp4`): filmed inside Chronoglobe's own walk through Persepolis (`public/places/persepolis`, credits there). The night of the fire uses the same model with our own flames and smoke.
- **The gold tablet and the clay tablets** (`persepolis/gold, clay, grain-*.jpg`): modelled and rendered in Blender by `tools/stories/render_scenes.py`. Imagined. The Old Persian signs are set in Noto Sans Old Persian (SIL Open Font License 1.1).
- **The voice of Darius and the music of the Persepolis film**: made for the walk, `tools/places/persepolis/voices.py` and `music.py`. The voice is a computer voice (Piper, "ganji", CC0 data).
- **Depth for the camera moves** (`*-depth.jpg`): worked out from each picture with MiDaS 2.1 (MIT), or by Blender for the bones.
- **Voice**: a computer voice, "Heart" from Kokoro 82M (Apache 2.0), run with sherpa-onnx (Apache 2.0).
- **Molten worlds, the collision, the first crust, the young Solar System, the ocean floor, atoms and crystals**: computed by `real.mjs`, made for Chronoglobe.
- **Music, the sounds of each place, pen sounds, drawings and scripts**: made for Chronoglobe in code. Nothing was sampled.
- **Lettering**: EB Garamond, SIL Open Font License 1.1 (`fonts/OFL.txt`).
- **3D**: three.js r185, MIT (`../vendor/three/LICENSE`).

Every claim and its source: `../data/stories.json`. How a story is made: `docs/stories.md` in the repository.
