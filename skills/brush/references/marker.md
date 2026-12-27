# The marker look: painted night, white marker, everything alive

Hard light broken into long strokes, pale dry edges, black in the seams, one pale warm lamp against cobalt. On top of the paint,
white scribbles live around the subject in 3D. **The paint alone is half the look.** Without what moves on top it reads as a filter.

## Three layers, always together
| | What it does | Where |
|---|---|---|
| Paint | strokes, dry edges, black seams, night light | `marker.py` (models), `picture.py` (photos) |
| Changing strokes | the broad ones are laid again every 9 degrees of view, the fine ones every three drawings | `alive.repaint`, `takes=3` for photos |
| Scribbles | lines that follow the shape and miss it, curls that travel round it, crosses and stars that pop up, bursts, words the pen writes | `alive.Layer` |

## Which input
**A 3D model** (.glb, .fbx, .obj, .blend): the camera can go all the way round.
`python examples/night.py model.glb out "words" --clip=6`

**A photo**: same framing, same shapes, new light. The camera swings about 9 degrees each way, because the back isn't in the picture.
Say so before you start. First `python scripts/depth.py photo.jpg` guesses how far everything is (`pip install onnxruntime`; it downloads a small free model once). Any other depth picture works too.
```python
p = F.scene("photo.jpg", depth="photo_depth.npy", takes=3); F.play(p, words=[("finito?", (.69, .33), (.13, .07))]); P.render("out")
```
Open the first still and compare it with the photo. A part of the subject that sank into the dark (an ear, a handle) was missed by the
depth estimate: name it with `keep=[(x, y, radius)]`. If they need to go round the object, build it as a model from the photo and say that the back is your guess.

## The sequence
1. Two close-ups on the parts people would touch, about 0.8 s each, few scribbles.
2. Dark for a quarter of a second. Silence.
3. The lights snap on: too bright for one drawing, too dark for one, then steady. A burst of strokes, the most scribbles of the whole clip.
4. The camera goes round. The scribbles calm down so the words can be read.
5. One small joke at the end.

`alive.play` and `picture.play` do 1 to 4. For your own story pose the camera and lamps yourself and call `A.repaint(t)` and `layer.draw(t)` on every drawing.

## What we learned
- **Set `P.UNIT` to the longest side of the subject before you make the Layer.** Line width and curls are measured from it: too small and the scribbles vanish.
- Curls go above the subject or low near the ground. Across the middle they hide it.
- 12 drawings a second, each shown for two frames. Smooth scribbles look like cables.
- `layer.level` is the volume: about .5 in close-ups, 0 in the dark, 1.4 when the lights come on, .9 while people read.
- The warm lamp stays pale. A saturated one turns the pale edges its own colour and they vanish.
- Bristle noise multiplies the edge. Added to it, it fills flat panels with confetti.
- Build hard things as separate plates with gaps over a dark core: every gap becomes a drawn line.
- Never put two lightning bolts side by side: they read as SS.
- Fur, grain and gravel are busy everywhere. Keep only their strongest lines, or the picture fills with black dashes.
- Check where the front is before a clip: render frame 57 and the last one small. The camera goes round the front only if it faces +X (`--turn=90` for most .glb files).
- The subject fills the frame, like the car did. `play` works out the distance by itself; a small figure on a big floor looks like a toy.
- Words the camera should never lose belong to the lens, not to the scene: fit them to about 78% of the width, and check every line at its longest.
- If the words don't say what's going on within two seconds, a stranger can't follow the joke. Put the whole thought first ("this car doesn't exist, and it got a fine"), then the title.
- A finished clip needs an end: the payoff, then one thing to do, drawn in the same world as the rest.
