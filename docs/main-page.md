# The main page

The globe is the page. At its foot stand two things, and nothing else belongs there:

1. **Walk through a place in 3D:** one picture for each published 3D place. A tap goes straight in, at the year of the
   place's `complete` phase, and "Back to the globe" returns to the same view.
2. **Time:** the year, the slider, play, and on a phone the search button. If the year has no map of its own, the line under
   it says which map is shown.

The places also carry a gold mark and their name on the globe, in every year. A dark centre means that the place had not
been built yet in the year shown.

## A new 3D place shows up by itself

`places3d.py` answers `/places/list.json` from `public/places/index.json`, so whatever is published there is offered on the
main page. Every place brings its picture, `public/img/places/<slug>.webp`, 480 by 300 and under 60 KB, drawn from our own 3D
model with nothing of the page on it. The unit tests fail when a listed place has none.

## What used to be here

| Was in the panel | Now |
|---|---|
| year box and Go | search takes a year: "476", "450 BC" |
| "Jump to" list | slider, play and search |
| switches for ruins, homelands, inventions and leads | always shown, as they were by default |
| Copy link | the address bar always holds the current view, so the browser's own share button does it |
| legend, confidence labels | [About](../public/about.html), under "What the marks on the map mean" |
| credits | About, under "Credits & licenses", linked at the top of every page |

Shared links (`year`, `lat`, `lng`, `alt`, `card`, `site`) work as before.

## Check

`node tools/qa/main_page.cjs` opens the page in Chrome at three sizes, saves pictures, and fails when parts overlap, the foot
takes more than its share of the screen, or a tap does not reach a 3D place. Every pull request runs it.
