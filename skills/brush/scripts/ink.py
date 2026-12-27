"""The printed look: flat colour, dots for light and shadow, a pen line that is redrawn every other frame, colour that slips off the edge.
No lamps: the light is in the ink. Uses shapes.py for the shapes, and paint.py for start(), camera() and render().

    import paint as P, shapes as S, ink as I
    P.start(12, 6, (1080, 1350)); I.paper()
    red = I.mat("red", (232, 62, 48)); pot = S.lathe("pot", [...], red)
    I.outline([pot, handle]); I.pen("smile", points); I.camera_ready(); P.render("out", [1])
"""
import bpy, math
import numpy as np
from mathutils import Vector, noise
import paint as P, shapes as S
from paint import NT, lin

INK, PAPER = (24, 20, 34), (237, 232, 222)
SUN = Vector((-2.6, -3.4, 3.0))                  # where the drawn light comes from
SHADE, DEEP = (.52, .45, .76, 1), (.50, .42, .74, 1)


def _flat(name, colour, inside=False):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; t = NT(m.node_tree); m.node_tree.nodes.clear()
    e = t.n("ShaderNodeEmission"); e.inputs[0].default_value = lin(colour); o = t.n("ShaderNodeOutputMaterial"); out = e.outputs[0]
    if inside:                                    # seen only from behind: this is how an outline works
        x = t.n("ShaderNodeMixShader"); t.put(t.n("ShaderNodeNewGeometry").outputs["Backfacing"], x.inputs[0]); t.put(t.n("ShaderNodeBsdfTransparent").outputs[0], x.inputs[1]); t.put(out, x.inputs[2]); out = x.outputs[0]
    t.put(out, o.inputs[0]); return m


def flat(name, colour): return _flat(name, colour)


def mat(name, colour, dots=15., wrap="box", shine=1., shade=1.):
    """dots = rows of dots per unit of length. wrap: "round" for things turned around Z, "box" for everything else."""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = NT(m.node_tree); m.node_tree.nodes.clear()
    g = t.n("ShaderNodeNewGeometry"); ob = t.n("ShaderNodeTexCoord"); pos = ob.outputs["Object"]; nor = g.outputs["Normal"]
    v = t.v("DOT_PRODUCT", t.v("NORMALIZE", t.v("SUBTRACT", tuple(SUN), g.outputs["Position"])), nor)
    back = t.v("SCALE", g.outputs["Incoming"], scale=-1.); hit = t.v("DOT_PRODUCT", t.v("REFLECT", back, nor), Vector((-.50, -.80, .33)).normalized())       # a tall window, reflected
    x = t.n("ShaderNodeSeparateXYZ"); t.put(pos, x.inputs[0]); X, Y, Z = x.outputs
    if wrap == "round":
        u, w = t.m("MULTIPLY", t.m("ARCTAN2", Y, X), 1.), Z; u = t.m("MULTIPLY", u, round(dots * .7071 * math.tau) / math.tau / (dots * .7071))              # a whole number of dots all the way round
    else:
        a = t.n("ShaderNodeSeparateXYZ"); t.put(t.v("ABSOLUTE", ob.outputs["Normal"]), a.inputs[0]); side = t.m("GREATER_THAN", a.outputs[0], .72); top = t.m("GREATER_THAN", a.outputs[2], .72)
        pick = lambda f, p, q: t.m("ADD", t.m("MULTIPLY", p, t.m("SUBTRACT", 1., f)), t.m("MULTIPLY", q, f)); u, w = pick(side, X, Y), pick(top, Z, Y)
    cell = lambda q: t.m("SUBTRACT", t.m("FRACT", t.m("MULTIPLY", q, dots * .7071)), .5)
    p, q = cell(t.m("ADD", u, w)), cell(t.m("SUBTRACT", u, w)); d = t.m("SQRT", t.m("ADD", t.m("MULTIPLY", p, p), t.m("MULTIPLY", q, q)))
    nz = t.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2; t.put(pos, nz.inputs["Vector"]); v = t.m("ADD", v, t.m("MULTIPLY", t.m("SUBTRACT", nz.outputs[0], .5), .28))
    def mul(f, a, b): k = t.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); t.put(f, k.inputs[0]); t.put(a, k.inputs[6]); t.put(b, k.inputs[7]); return k.outputs[2]
    c = mul(t.m("MULTIPLY", t.m("LESS_THAN", d, t.m("MULTIPLY", t.m("SUBTRACT", .66, v), 1.2)), .95 * shade), lin(colour), SHADE)
    c = mul(t.m("MULTIPLY", t.m("LESS_THAN", v, .02), .85 * shade), c, DEEP)
    c = t.mix(t.m("MULTIPLY", t.m("LESS_THAN", d, t.m("MULTIPLY", t.m("SUBTRACT", hit, .84), 4.6)), .92 * shine), c, lin((255, 253, 246)))
    e = t.n("ShaderNodeEmission"); t.put(c, e.inputs[0]); t.put(e.outputs[0], t.n("ShaderNodeOutputMaterial").inputs[0]); return m


def redraw(objs, every=2):
    """Three drawings of the same line, shown in turn. This is the wobble."""
    sc = bpy.context.scene
    for i, o in enumerate(objs):
        for f in range(1, sc.frame_end + 1, every):
            h = ((f - 1) // every) % len(objs) != i
            for a in ("hide_render", "hide_viewport"): setattr(o, a, h); o.keyframe_insert(a, frame=f)
        for c in P._curves(o):
            for k in c.keyframe_points: k.interpolation = "CONSTANT"


LAYERS = [("ink", INK, .010, .004), ("paper", PAPER, .028, .012), ("ink", INK, .036, .013), ("paper", PAPER, .043, .012), ("slip1", (255, 98, 48), .048, .017), ("slip2", (60, 190, 230), .053, .023)]


def outline(objs, layers=LAYERS, size=1., parent=None, name="line"):
    """One line around all of `objs` together: ink, a rim of paper, a second line, and two colours that missed the edge."""
    dg = bpy.context.evaluated_depsgraph_get(); V, F, N, n = [], [], [], 0; bpy.context.view_layer.update(); inv = P.world(parent).inverted() if parent else None
    for o in objs:
        me = o.evaluated_get(dg).to_mesh(); w = P.world(o); w = inv @ w if inv else w; r = np.array(w.to_3x3().inverted().transposed(), np.float32); k = len(me.vertices)
        co = np.empty(k * 3, np.float32); me.vertices.foreach_get("co", co); no = np.empty(k * 3, np.float32); me.vertex_normals.foreach_get("vector", no)
        no = no.reshape(-1, 3) @ r.T; V.append(co.reshape(-1, 3) @ np.array(w.to_3x3(), np.float32).T + np.array(w.translation, np.float32)); N.append(no / np.maximum(np.linalg.norm(no, axis=1, keepdims=True), 1e-6))
        F += [tuple(i + n for i in p.vertices) for p in me.polygons]; n += k; o.evaluated_get(dg).to_mesh_clear()
    V, N = np.vstack(V), np.vstack(N)
    for a, (key, colour, grow, wob) in enumerate(layers):
        copies = []
        for i in range(3):
            s = Vector(((a * 3 + i) * 7.3, (a * 3 + i) * 3.1, 0)); h = np.array([noise.noise(Vector(p) * 1.7 + s) + .45 * noise.noise(Vector(p) * 5.3 + s) for p in V], np.float32)
            me = bpy.data.meshes.new(f"{name}{a}{i}"); me.from_pydata((V + N * ((grow + wob * h) * size)[:, None]).tolist(), [], F); me.materials.append(_flat(f"line.{key}", colour, True)); me.shade_smooth()
            o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; copies.append(o)
        redraw(copies)


def pen(name, pts, r=.009, colour=None, closed=False, shake=.010, parent=None, ends=True):
    """A stroke of the pen along points: thick, thin, a bit off, different each time."""
    copies = []
    for i in range(3):
        cu = bpy.data.curves.new(f"{name}{i}", "CURVE"); cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", r, 3, True; s = cu.splines.new("POLY"); s.points.add(len(pts) - 1); s.use_cyclic_u = closed; sd = P.hash_(name) % 50 + i * 5.1
        for j, p in enumerate(pts):
            p = Vector(p); q = p + noise.noise_vector(p * 2.3 + Vector((sd, i, 0))) * shake + noise.noise_vector(p * 8 + Vector((sd, 0, i))) * shake * .3; s.points[j].co = (*q, 1); k = .6 + .8 * abs(noise.noise(p * 2 + Vector((sd * 2, 0, 0))) + .35)
            s.points[j].radius = k * (1 if closed or not ends else min(1, .25 + min(j, len(pts) - 1 - j) / 3))
        cu.materials.append(colour or _flat("pen", INK)); o = bpy.data.objects.new(cu.name, cu); bpy.context.scene.collection.objects.link(o); o.parent = parent; copies.append(o)
    redraw(copies); return copies


def write(name, words, size, colour, at=lambda x, y: (x, 0, y), font=None, parent=None):
    """Handwriting laid on a surface: at(x, y) tells where a point of the flat text goes."""
    import os
    cu = bpy.data.curves.new(name, "FONT"); cu.body, cu.size, cu.align_x = words, size, "CENTER"; cu.font = bpy.data.fonts.load(font or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "GochiHand.ttf"), check_existing=True); cu.offset = size * .012
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o); bpy.data.objects.remove(o)
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > size * .12], cuts=2); bm.to_mesh(me); bm.free()
    for v in me.vertices: v.co = at(v.co.x, v.co.y)
    me.materials.append(colour); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o


def paper(colour=PAPER): P.ambient(colour, 1.)


def camera_ready():
    """Flat ink needs no bounces and no cleaning up: a frame takes seconds."""
    c = bpy.context.scene.cycles; c.samples, c.use_adaptive_sampling, c.use_denoising, c.max_bounces, c.transparent_max_bounces = 16, False, False, 0, 60; c.pixel_filter_type = "BLACKMAN_HARRIS"
