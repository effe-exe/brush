# Three painter's brushes, for Procreate and Blender

<img src="../assets/brushes.jpg" alt="Three rows of strokes: hard-edged orange, bristly violet, pointed light blue" width="60%">

| Brush | Good for |
|---|---|
| **Taglio** ("cut") | shadows and lights with a hard edge, laid side by side instead of blended |
| **Setole** ("bristles") | big calm areas, with the bristles showing |
| **Lampo** ("flash") | sparks and lightning, pointed at both ends |

With Taglio and Setole every new stroke shifts a little: about 5% in hue, 10% in saturation, 7% in brightness. Pick one colour, paint ten strokes, get ten colours.

## Procreate
Save [effe-pennellate.brushset](effe-pennellate.brushset) to Files on the iPad and tap it. If it doesn't open, use the files in [single/](single).
They were written by code, so tell us if something looks off. To build one by hand: new brush, import `*-shape.png` as Shape and `*-grain.png` as Grain,
Shape rotation to follow the stroke, spacing 2 to 5%, and in Color Dynamics, Stroke Color Jitter, hue 5%, saturation 10%, lightness and darkness 7%.

## Blender
Open [effe-pennellate.blend](effe-pennellate.blend) in Blender 5, or File, Append, Brush. They appear in Texture Paint. Paint the colour texture of your model at 2K or more.
To let an agent paint the whole model for you, use the [Brush skill](../README.md) in this repo.

CC BY 4.0, effe.exe. The shapes and grains are generated from our own code, no scans or packs from others.
