# The main page

The globe is the page. At its foot stand two things, and nothing else belongs there:

1. **Walk through a place in 3D:** a belt with one tile for each published 3D place. A tap goes straight in, at the year of the
   place's `complete` phase, and "Back to the globe" returns to the same view.
2. **Time:** the year, the slider, play, and on a phone the search button. If the year has no map of its own, the line under
   it says which map is shown.

The places also carry a gold mark and their name on the globe, in every year. A dark centre means that the place had not
been built yet in the year shown.

## The belt

However many places there are, the belt takes the same room: 4 tiles on a computer, 6 on a very wide one, 3 on a phone, 4 on a
phone held sideways (`--n` in the page's styles, `public/belt.js` for the rest). With more places than that it turns by one tile
every four seconds and goes round for ever.

- A touch, an arrow, a sideways scroll or the Tab key stops it for the rest of the visit. A mouse resting on it pauses it.
- It never moves for people whose device asks for less motion, nor while the opening page or a card covers it.
- A tap during a glide opens the tile under the finger.
- The list stands three times in a row so that there is no end. The two outer copies are hidden from screen readers and Tab.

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
takes more than its share of the screen, or a tap does not reach a 3D place. It then fills the belt with eight places and tries
turning, tapping, swiping, the arrows, the keyboard and less motion. Every pull request runs it.
