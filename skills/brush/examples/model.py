"""Repaint an existing model: python model.py lantern.glb out"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import bpy, paint as P
from mathutils import Vector
src, out = sys.argv[1:3]
P.start(size=(1080, 1350)); bpy.ops.import_scene.gltf(filepath=src); bpy.context.view_layer.update()
obs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
pts = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]
lo, hi = (Vector(f(p[i] for p in pts) for i in range(3)) for f in (min, max))
mid = (lo + hi) / 2; P.UNIT = max(hi - lo)
plain = "--plain" in sys.argv
if not plain: P.repaint(obs, shadow=(46, 34, 88))
P.light("lantern", at=mid); P.sky("smoke", at=mid)
P.camera(mid + Vector((-.9, -2.6, .25)) * P.UNIT, look=mid, lens=62)
if not plain: P.coat()
P.render(out, [1], preview="--final" not in sys.argv)
