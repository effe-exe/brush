<p align="center"><img src="assets/banner.webp" alt="Brush. 3D that looks made by hand. A sleepy moka pot nods off and wakes with a jump." width="100%"></p>

# Brush

**[In italiano](README.it.md)**

A skill that teaches Claude, or another agent that can run code, to make 3D pictures and clips in Blender that look
made by hand. You describe the thing. The agent builds it, looks at every render and corrects it.

<p><img src="assets/pisola-moka.jpg" alt="A tired moka pot, printed look" width="24%"> <img src="assets/pasta.jpg" alt="Three pasta characters, printed look" width="24%"> <img src="assets/spia-handheld.jpg" alt="A see-through handheld with a camera eye, painted look" width="24%"> <img src="assets/concalma-keyboard.jpg" alt="A small keyboard, painted look" width="24%"></p>

## Three looks

- **Painted**: brush strokes fixed to the mesh, one warm key light, one cold rim light, deep dark.
- **Printed**: no lights at all. Halftone, wobbling outlines and slipped colour live in the shaders.
- **Marker**: a painted night, with white scribbles that never sit still. The strokes change as the camera goes round.
  It starts from a 3D model or from a photo, and gives you a still or a short clip.

<p><img src="assets/marker-models.jpg" alt="A rover, a lunar lander, a teapot and a monkey head: plain models above, marker look below" width="100%"></p>
<p><img src="assets/marker-photos.jpg" alt="A photo of a coffee cup, and the same cup painted in the marker look" width="100%"></p>

## How it works

<img src="assets/wireframe-clay-shading.jpg" alt="The same handheld as wireframe, clay render and finished shading" width="100%">

The agent writes code, not prompts for an image model. It builds the shapes, checks them in clay, then adds the shading. You
get a real scene that you can turn, light and change.

## Four objects to open

In [`objects/`](objects), with textures and fonts packed inside. They need **Blender 5.2 or newer**.

| File | What it is |
|---|---|
| [pisola-moka.blend](objects/pisola-moka.blend) | a moka that wants five more minutes |
| [pasta.blend](objects/pasta.blend) | al dente, overcooked, dizzy |
| [spia-console.blend](objects/spia-console.blend) | a see-through handheld that watches you |
| [concalma-tastiera.blend](objects/concalma-tastiera.blend) | a keyboard in no hurry |

F12 renders a frame, Ctrl F12 the animation. On 4 processor cores without a GPU a full frame of the printed ones
takes about 10 seconds, the painted ones about a minute.

## Three brushes for painting by hand

For Procreate and for Blender's Texture Paint: hard-edged, bristly, and one for lightning. Files and settings in [`brushes/`](brushes).

<p><img src="assets/brushes.jpg" alt="Strokes of the three brushes" width="40%"></p>

## Install the skill

```bash
git clone https://github.com/effe-exe/brush
mkdir -p ~/.claude/skills && cp -r brush/skills/brush ~/.claude/skills/
```

In the Claude app, add [brush.zip](dist/brush.zip) to your skills in the settings. Then type `/brush` and say your idea, in
your own language:

> *A toaster in the printed look. It's offended because nobody eats bread any more. Show me the clay render first.*

> *Take this photo and make a six second clip in the marker look.*

The agent needs Blender 5 or newer, or Python 3.13 with `pip install bpy numpy scikit-image`.
For photos also `pip install onnxruntime`.

## What to expect

- Expect four to eight rounds before a picture is good. The skill tells the agent to show you work in progress.
- It was tested with Blender 5.2.6 on Linux.
- With a photo the camera only swings a little: the back of things isn't in the picture. With a 3D model it goes round.
- The marker look takes about one or two minutes a full frame on 4 processor cores, so a clip is a job for the night.
- It won't copy characters, scenes or products that belong to someone. It makes an original with the same energy.

## Credits and licence

Made by [effe.exe](https://effedotexe.com) ([@effe-exe](https://github.com/effe-exe)), written up with Claude.
Skill and objects are [CC BY 4.0](LICENSE): use them and change them, also for paid work, and say who made them.
The lettering is [Gochi Hand](skills/brush/fonts/GochiHand-OFL.txt) by Juan Pablo del Peral, SIL Open Font License 1.1.
Models in the marker pictures: Mars 2020 rover and Apollo lunar module courtesy of NASA, Utah Teapot courtesy of the University of Utah,
Suzanne from Blender. Coffee photo by Rachel Michetti (CC0). Depth from photos uses [MiDaS](https://github.com/isl-org/MiDaS) (MIT). None of them endorse this project.
Independent project, not affiliated with the Blender Foundation or Anthropic.
