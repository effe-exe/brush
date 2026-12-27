# The printed look

*Flat colour, dots for the light, and a pen that never draws the same line twice. It should look like a page that got up and turned around.* Script: `scripts/ink.py`.

Pick it for things with a face or a joke: food, tools, mascots. Pick the painted look (`paint.py`) for
mood: metal, glass, small lights in the dark. Don't mix the two on one object.

## Order of work

1. `P.start(12, 6, size)` then `I.paper()`. There are **no lamps**: the light is in the ink, always from the
   upper left, and it stays there when the object turns.
2. Shapes with `shapes.py`, fat and simple. This look forgives nothing thin. One idea per silhouette.
3. `I.mat(name, colour, dots)`. `wrap="round"` for anything turned around its own axis, otherwise the dots
   crowd at the sides. 14 to 20 dots per unit. Small parts get **more** dots, or they turn to polka dots.
4. `I.outline([all, parts, together])`: one line around the group, a rim of paper, two colours that missed the
   edge. Outline things that touch **together**, or lines cut through them.
5. `I.pen(name, points)` for faces, folds and accents. `I.write(name, words, size, colour, at)` bends words on
   a surface: `at(x, y)` returns the point.
6. `I.camera_ready()` last. A picture takes seconds, so look often.

## Colour

Four to six strong colours and one dark (`I.INK`), never pure black. Shadow is the same colour printed over
with violet, already inside `I.mat`. Give neighbours different colours: an orange coil between two green ones
reads, three green ones don't.

## A face

- Eyes first: a white disc, a line around it, a pupil that looks **at something**. Half a lid makes it tired, two raised
  brows make it proud, a spiral makes it dizzy. One feeling each, so you can say it in a word.
- Put the face where the shape is calm. Move it off grooves, folds and pinches.
- Wrap flat drawings on the real surface with the same function that built it, plus a hair of distance (.012 to .03).

## When it looks wrong

| You see | Why | Do |
|---|---|---|
| Coloured spikes inside the shape | the outline is a swollen copy, and it pokes out of sharp grooves | round the groove, or outline a plain copy of the shape and delete it |
| Dark specks on ribs | same, on many small ribs | make ribs shallower, draw them with `I.pen` |
| Letters flicker or have holes | two surfaces at the same height | lift the top one by .015 |
| A pen line floats past the edge | the points were guessed | get them from the function that built the surface |
| It looks like a vector icon | everything is too clean | tilt it, add one stray line, more `shake` |

Boil: lines are redrawn every second frame (`I.redraw`). Move the object on twos as well, or line and shape
fall apart.
