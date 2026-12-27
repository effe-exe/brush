# Fire, ice, smoke, embers, snow
Drawn, not simulated: flat bands of colour, torn edges, held for two frames.

**Fire.** `P.flame(foot, height)`, 3 to 7 cards at different depths, heights and `lean`. Four colours from outside to heart, only the heart is nearly white. Always add a real lamp of the same orange nearby, or the fire looks pasted on. Turn the cards towards the camera. Other colours: pass `colours`, dark to light.

**Ice.** `kind="ice"`, `stroke` wide, `bend` high, shadow deep blue, light almost white. The ground is a `sheet` whose height drops along the borders of noise cells: those are the cracks. Then shards (`lathe` with n=5) and icicles. Ice needs something warm next to it.

**Smoke, mist.** `P.puff`: three cards at different depths, opacity .2 to .5. Mist between people and giant is what makes the giant far, and big.

**Embers, sparks, dust, snow.** `P.particles(name, colour, box, move=...)`. Few and uneven. Embers go up, `long=2`; blown snow goes sideways, `long=5`. Use `near=3` in deep scenes so the far ones still read. A handful close to the lens, slightly out of focus, gives depth.
