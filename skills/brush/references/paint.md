# Paint
What `P.mat` does, so you can judge it:
1. Every stroke catches the light at its own angle. This is what makes it look painted: the light breaks into planes.
2. Strokes wander between the local colour and the shadow colour.
3. Light is painted onto the resting shape, in ragged strokes.
4. A few loaded, bright strokes, and worn edges.
`P.coat()` finishes the picture with Blender's own Kuwahara filter. It softens; it doesn't make the look. Turn it off once: if nothing painted is left, go back to the materials.

| | |
|---|---|
| `kind` | metal, wood, cloth, skin, stone, leather, leaf, enamel, plain |
| `stroke` | 1 suits a subject as tall as `P.UNIT`. Small parts .3 to .5. A giant ten times taller 3 to 5 |
| `grain` | the direction strokes run: along a blade, down a cloak, across water |
| `bend` | how much strokes break the light. Water 1.5, faces .5 |
| `flecks` | the bright touches. On giants .15, or they look like confetti |
| `vary` | how different strokes are from each other: bristle lines and strokes in a second hue (`accent`). Big plain surfaces need 1.2 |
| `glow` | light of its own: windows .5 to 3, lamps 9 |

**Colours.** Pick five: one warm that belongs to the hero, one cold for the world, one dark, one light, one surprise used once. Shadow: move the hue towards violet or teal, then darken.

**Someone's model.** `P.repaint(stroke=.5)` keeps colours, colour textures and glow. Small models inside a big scene need a smaller `stroke`. Check that they have the right to use it, and write down author and licence.

Bent by bones or shape keys? Call `P.glue(object)` in the resting pose, before posing.

**Stroke size by importance.** Broad and calm on the table, the background and big plain sides (`stroke` 1.3 to 2.5, `vary` .2 to .5, `flecks` 0). Fine and lively only where people look (`stroke` .4 to .6, `vary` .8). The same small dabs everywhere read as noise.
