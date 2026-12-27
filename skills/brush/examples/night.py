"""An existing model in the marker look: python night.py model.glb out ["words for the note"]
--turn=30 turns it (the front should look towards +X; most .glb files need --turn=90), --stroke=.6 makes the brush smaller, --colour=e0641e paints all of it one colour, --no-pictures drops textures and logos, --before renders the model as it came, --final is full size.
--clip=6 makes a clip of six seconds: close-ups, lights on, the camera goes round, living scribbles. --part=0/2 renders half the frames, so two processes can share it.
Without a model write monkey: Blender's own Suzanne."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import math, bpy, paint as P, marker as K
from mathutils import Vector, Matrix
args = [a for a in sys.argv[1:] if not a.startswith("--")]; opt = dict((a[2:].split("=") + [""])[:2] for a in sys.argv[1:] if a.startswith("--")); src = args[0]; out = args[1] if len(args) > 1 else "out"; words = args[2] if len(args) > 2 else ""
P.start(24, 1 / 24, (1080, 1350))
if src == "monkey": bpy.ops.mesh.primitive_monkey_add(); o = bpy.context.object; o.rotation_euler = (-.55, 0, 1.57); o.modifiers.new("s", "SUBSURF").render_levels = 3; o.modifiers["s"].levels = 3; bpy.ops.object.convert(target="MESH"); bpy.ops.object.shade_smooth()
else: {"glb": bpy.ops.import_scene.gltf, "gltf": bpy.ops.import_scene.gltf, "fbx": bpy.ops.import_scene.fbx, "obj": bpy.ops.wm.obj_import}[src.rsplit(".", 1)[-1].lower()](filepath=src)
bpy.context.view_layer.update(); turn = Matrix.Rotation(math.radians(float(opt.get("turn", 0))), 4, "Z")
for o in [o for o in bpy.context.scene.objects if not o.parent]: o.matrix_world = turn @ o.matrix_world
bpy.context.view_layer.update(); obs = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.visible_get()]; pts = [o.matrix_world @ v.co for o in obs for v in list(o.data.vertices)[::max(1, len(o.data.vertices) // 400)]]
lo, hi = (Vector(f(p[i] for p in pts) for i in range(3)) for f in (min, max)); mid = (lo + hi) / 2; u = P.UNIT = max(hi - lo)
P.camera(mid + Vector((1.62, 1.06, .30)) * u, look=mid + Vector((0, 0, .15)) * u, lens=36)
if "before" in opt:
    for n, l, c, e in (("a", (2, 2.5, 3), (255, 250, 240), 80), ("b", (1.5, -3, 1.5), (225, 235, 255), 45)): P.lamp(n, mid + Vector(l) * u, c, e * u * u, 2 * u, mid)
    P.ambient((150, 152, 158), .45); q = [mid + Vector((x, y, 0)) * u for x, y in ((-60, -60), (60, -60), (60, 60), (-60, 60))]; me = bpy.data.meshes.new("floor"); me.from_pydata([(p.x, p.y, lo.z) for p in q], [], [(0, 1, 2, 3)]); bpy.context.scene.collection.objects.link(bpy.data.objects.new("floor", me))
else:
    K.repaint(obs, stroke=float(opt.get("stroke", 1)), pictures="no-pictures" not in opt, colours={"": tuple(int(opt["colour"][i:i + 2], 16) for i in (0, 2, 4))} if "colour" in opt else None); obs = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.visible_get()]; ("clip" in opt) or K.stray(obs); K.night(mid); K.street(lo.z, (mid.x, mid.y)); K.smoke(mid)
    if words and "clip" not in opt: K.note((mid.x, mid.y, hi.z), words, (-.18 * u, .19 * u), u / 13)
    K.coat()
if "clip" in opt and "before" not in opt:
    import alive as A
    l = A.Layer(obs, fps=12)
    if words: l.word((mid.x, mid.y, hi.z), words, (-.18 * u, .19 * u), 2.4, size=u / 15)
    A.play(l, float(opt["clip"] or 6)); a, b = map(int, opt.get("part", "0/1").split("/")); fr = [f for i, f in enumerate(range(1, bpy.context.scene.frame_end + 1, 2)) if i % b == a]      # drawn on twos: every picture stays for two frames
    P.render(out, fr if "frames" not in opt else [int(x) for x in opt["frames"].split(",")], preview=float(opt.get("size", 1 if "final" in opt else .4)))
else: P.render(out, [1], preview=float(opt.get("size", 1 if "final" in opt else .4)))
