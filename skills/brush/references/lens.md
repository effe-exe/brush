# The lens
Paint makes it a picture, the lens makes it cinema. Add it last, and only to the finished stage: wireframe and clay stay clean, so the change is felt.

- **Wide and low.** Camera near the ground and close, 20 to 28 mm on a 24 mm wide sensor. Big things lean over small ones.
- **Shallow focus.** `camera.data.dof`: focus a little behind the people, so they and the giant both read, and the ground near the lens melts. Try the aperture from soft to sharp and stop when faces and teeth are clear. On a wide picture of a giant that was .75.
- **Something near the glass.** A dozen embers or flakes one step from the camera, out of focus.
- **Curved edges, split colours, flares.** `P.coat(lens=1.)`. Over 1 it looks broken.
- **Vignette.** `P.coat(vignette=.75)`: corners fall into a dark colour, never into plain black.
- **Motion blur.** `P.motion_blur(.7)` with `P.particles(..., blur=True)`. People and drawn fire stay crisp: drawings don't blur.

Blur eats brush strokes. If the paint disappears, open less, or raise `vary` and `flecks` on the big surfaces.
