# Pictures of shared links

When somebody shares a link on X, WhatsApp or the like, the other side reads a few tags in the head of the page and shows a picture,
a title and a line of text. `share_tags()` in `cite.py` writes them.

| Page | Title | Picture, the first that exists |
|---|---|---|
| `/place/<slug>/3d/` | Walk through <site> in 3D | `public/img/share/place-<slug>.jpg`, `public/img/places/<slug>.webp`, `public/og.png` |
| `/year/<year>/` | The world in <year> | `public/img/share/year-<year>.jpg`, `public/og.png` |
| `/` | Chronoglobe | `public/og.png`, set in `public/index.html` |

- **Nothing here holds up a new place.** Without a picture of its own it uses the one from the main page, which every place must bring
  (`docs/places.md`). That one is 480 by 300, so a large one looks better.
- **A large picture** is 1200 by 630, a JPEG under 400 KB, drawn from our own model, with no button, label or text on it. Choose a view
  that still reads at the width of a phone. `tools/share/place.mjs` draws one.
- **The views in use**, to draw a picture again when its model changes: Amarna `-1340 "__go(3, 20)"`, Carthage `-150 "__fly(0, 20)"`,
  Chang'an `713 "__fly(1, 20)"`, Hampi `1520 "__stand(-51.4, 11.4, [-45, 12, 1.2], true, 2)"`
  (after `__crews()` has said true, or the dancers are missing), Hwaseong `1797 "__fly(0.5, 20)"`, L'Anse aux Meadows `1021 "__fly(0.6, 20)"`, Machu Picchu
  `1450 "__go(0, 20)"`, Notre-Dame `1258 "__fly(0.45, 20)"`, Persepolis `-450 "__fly(0, 20)"`, Shushtar `1882 "__fly(0.5, 20)"`,
  Teotihuacan `500 "__fly(0, 20)"`, Todaiji `752 "__fly(1, 20)"`. Stonehenge is the first stop, `"__go(0, 20)"`.
- **The year maps** come from `python3 tools/share/years.py`, or `... years.py 500-bc 1500` for some of them. Run it when borders of a year
  change. A map that lags a little behind does no harm: it carries no names and says that borders are approximate.
- The address of a picture ends in a sum of its contents, because X keeps a picture for days. A redrawn picture is fetched anew.
- There is no `og:url`, on purpose. Some sites open that address instead of the one that was shared, and `?year=` would be lost.

The tests are in `tests/test_share.py`. X shows a preview only after it has read the page once, so look at a new one by writing a post
without sending it.
