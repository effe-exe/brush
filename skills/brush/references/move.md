# Movement
- **Camera on ones, drawn things on twos.** The camera glides; characters, fire and particles hold each drawing for two frames: `P.on_twos(objects)`. Fire and particles already do.
- **One slow step forward** beats a flying camera. A tenth of the distance in ten seconds.
- **Poses, not floating.** Hold, move fast, hold.

## Wireframe, clay, painted
Build once, then three renders with the same camera: `P.stage("wire")`, `P.stage("clay")`, `P.stage("paint")`, one per run, each to its own folder. Join them with a wipe that starts from the thing people look at. Hold the painted one longest. Say what it is: the stages are renders of the finished scene.

## Time
Measure one full-size frame, multiply, tell the person before starting. Ways to pay less: 12 drawings a second instead of 24, a smaller picture, a still background. A computer with a graphics card is many times faster.
