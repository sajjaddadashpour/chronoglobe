# Five Lives: a game through the 3D places

A first version, at `/game/index.html`. Nothing on the site links to it, and it asks search engines to stay away.

- You make a traveller, choose three of six values, and pick missions on a globe. Each mission is a short life in one 3D place at one date.
- A mission: arrive, talk to three people, solve one task the situation needs (share, find a direction, build, weigh, strike), choose one of three ways,
  hear the two people who would choose differently, keep or change your choice, see what followed (imagined), read what we know (sourced), then the scales.
- The scales hold what you kept and what you let go. Values you chose weigh double. You may argue back once, and the voice takes back half.
- Your own globe lights up for every life. It is kept in this browser only (`cg_five_lives`). The shared Chronoglobe never changes.

Files, in `public/game/`:

- `missions.mjs`: everything that is written. `know` and `record` are facts and need `src` (ids in the place's own `place.json`) or `link`. `text`, `then` and `why` are imagined, and the game says so.
- `game.mjs`: the traveller, the globe, the tasks, the scales. `land.json`: outlines from Natural Earth (public domain).

How a place takes part: the game opens `/place/<slug>/3d/?play=1&year=<year>` in a frame. With `play`, and only in a frame, `viewer.mjs`
reads `parent.__stage`: `crews` to add to the place, where to land (`at`, `look`), and `ready(api)`, which receives the calls
the game may use (walk, look, freeze, sound). `crews` are those of docs/places.md. With `"shared": true` a crew uses figures from the place's own `people.glb`
and fetches nothing. In a staged crew the height of a figure may be `null`: it then stands on the ground.

Every way to choose must have something to be said for it. Nobody's belief is the joke, and the voice teases the player only.
