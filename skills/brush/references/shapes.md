# Shapes
- **Nothing is straight.** Every shape in `shapes.py` has `wob`. Lean houses, bend blades, turn heads a little.
- **Exaggerate.** Big hands, small waists, thin necks. Then check the outline in clay at stamp size.
- **Things that hang** make a scene believable: icicles, straps, chains, hair, roots.

`shapes.py`: `lathe` anything round (repeat a point to keep a hard edge), `box`, `tube` (hair, horns, strings, folds), `sheet` (cloth, wings, ground: a function of u and v), `cut` (blades, plates, leaves), `empty` as a joint: parent parts to it and pose by turning it.

## Creatures and faces: `sculpt.py`
Think in clay: `ball`, `limb`, then `carve` and `groove`, then small additions. `both()` does left and right.
Order for a face: skull, jaw, cheekbones, brows, nose, carve sockets and mouth, lines, wrinkles last. Eyes, teeth and horns are separate shapes with their own paint.
`wrinkle(depth, size)` two or three times, big to small. Depth about a tenth of the size. Too much eats the eyes: look at the clay.
`size` is the grain of the clay. Start at 1/30 of the head, end at 1/60. If it says "too fine", raise it.
