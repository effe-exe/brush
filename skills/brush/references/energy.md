# Drawn energy: lightning, charge-up, blast

Drawn over the 3D render, flat colour with hard edges, 12 to 15 drawings a second. If it looks like a glow filter, it's wrong.
You need three things from the same camera: the normal render, the same render lit only by the energy, and depth.

## The order of a shot
Stages never overlap. Each one must read alone.

| Stage | Time | What you draw |
|---|---|---|
| Gather | 0.8 to 2 s | a small lump that turns, crescents spiralling in, bolts; everything grows |
| Hold the breath | 0.2 s | the light drops, bolts stop, one thin straight line shows where it will go |
| Impact | 3 frames | three pictures of one colour each: navy with the subject in light, near white with the subject in blue, magenta |
| Blast | first 0.15 s | almost white, widest at once, camera kick, subject recoils |
| Hold | 0.5 to 0.8 s | the beam runs forward inside and its width breathes; smoke torn at the muzzle; one or two broken rings |
| Break up | longer than the start | holes, then shreds, the tail leaves the muzzle, a few sparks, a few bolts left |

The dark moment makes the blast look strong. More glow doesn't.

## Lightning
- Both ends touch something. It bows outwards between two parts and passes behind what is in front of it (test it against the depth).
- The wave runs in **one direction**. Hold a shape for three drawings with small changes, then jump to a new one. Changing everything
  every frame is noise.
- Leave empty drawings: it goes out and comes back.
- Thickness changes along the line and at every drawing. Mix straight pieces and curves. One or two short branches, pointing the way it runs.
- White core, tight saturated blue edge, soft glow last. Without the blue edge it disappears on light metal.
- Few, large and readable. The outline of the subject must stay clear.

## Beam and smoke
- Three or four flat steps of one hue, white in the middle, cut from a noise field that moves forward. Add a darker shape behind, slightly wider.
- The beam starts narrow inside the muzzle and opens up. If the root is a ragged hole, take the noise away there.
- Rings around the barrel are drawn in perspective, broken, uneven, and thin out as they grow. A full hoop looks like a toy.
- Strands around the beam: thin, tapered, only the front half of each turn. Thick ones look like bandages.

## Light on the subject
Render the subject twice, once lit by the energy, and mix the two by how strong the energy is at each drawing. This one step does more than any
glow: the metal answers the spark.

## Mistakes we made
- A star with random rays and a straight tube for the beam: it reads as clip art.
- The impact shape with an even outline: a cartoon bubble. No outline, and push it along the direction of the shot.
- Impact frames repeated: use them once a shot. They flash, so warn whoever publishes the clip and don't loop them.

## Check
Put a good reference shot above yours, firing at the same moment, and step through both one frame at a time.

Studied from: Animation Club School and NaderYHY on drawn electricity, "Basics of 2D FX" on energy beams (all on YouTube), and shots from *Arcane*
(Riot Games, Fortiche). We're not connected with any of them.
