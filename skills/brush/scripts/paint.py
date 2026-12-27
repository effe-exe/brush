"""Hand-painted 3D for Blender 5. Import it from a build script, or paste it into Blender's text editor.

    import sys; sys.path.insert(0, "<skill>/scripts")
    import paint as P
    P.start(fps=24, seconds=4, size=(1080, 1350))
    red = P.mat("red", (190, 40, 40), kind="cloth")
    P.give(obj, red); P.light("stage"); P.sky("smoke"); P.camera((0, -9, 1), look=(0, 0, 1)); P.coat()
    P.render("out", preview=True)

Lengths are in Blender units. `P.UNIT` says how big the subject is: a stroke is about UNIT/12 wide.
"""
import bpy, math, os, sys, time, random
from mathutils import Vector, Matrix
import numpy as np

UNIT = 2.0            # rough height of the main subject; set it before making materials
POS, NRM = "brush_pos", "brush_nrm"


def lin(c):
    """(255, 120, 0) or '#ff7800' to Blender's linear colour"""
    if isinstance(c, str):
        c = tuple(int(c.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    return tuple((v / 255 / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in c) + (1,)


def start(fps=24, seconds=4, size=(1080, 1350), empty=True):
    if empty:
        bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps, s.frame_start, s.frame_end = fps, 1, int(round(fps * seconds))
    s.render.resolution_x, s.render.resolution_y = size
    s.render.engine = "CYCLES"
    c = s.cycles
    c.samples, c.use_adaptive_sampling, c.adaptive_threshold, c.use_denoising = 24, True, .04, True
    c.max_bounces, c.transparent_max_bounces, c.sample_clamp_indirect = 4, 12, 4
    c.caustics_reflective = c.caustics_refractive = False
    s.render.use_persistent_data = True
    s.view_settings.view_transform, s.view_settings.look = "Standard", "None"   # keeps the colours you chose
    s.render.image_settings.compression = 15
    return s


# ------------------------------------------------------------------ nodes
class NT:
    def __init__(s, tree): s.t = tree
    def n(s, typ, **k):
        q = s.t.nodes.new(typ)
        for a, b in k.items(): setattr(q, a, b)
        return q
    def put(s, v, sock):
        if v is None: return
        if hasattr(v, "is_output"): s.t.links.new(v, sock)
        else: sock.default_value = v
    def m(s, op, a, b=None):
        q = s.n("ShaderNodeMath", operation=op); s.put(a, q.inputs[0]); s.put(b, q.inputs[1]); return q.outputs[0]
    def v(s, op, a, b=None, scale=None):
        q = s.n("ShaderNodeVectorMath", operation=op); s.put(a, q.inputs[0]); s.put(b, q.inputs[1]); s.put(scale, q.inputs[3])
        return q.outputs["Value"] if op == "DOT_PRODUCT" else q.outputs[0]
    def mix(s, f, a, b):
        q = s.n("ShaderNodeMix", data_type="RGBA"); s.put(f, q.inputs[0]); s.put(a, q.inputs[6]); s.put(b, q.inputs[7]); return q.outputs[2]
    def rgb(s, c):
        q = s.n("ShaderNodeSeparateColor"); s.put(c, q.inputs[0]); return q.outputs
    def step(s, x, lo, hi):
        q = s.n("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP"); s.put(x, q.inputs[0]); q.inputs[1].default_value = lo; q.inputs[2].default_value = hi
        return q.outputs[0]


def _dabs(t, pos, width, grain, seed, tilt=0., wander=.35):
    """One random colour per brush stroke. Strokes are long along `grain` and glued to `pos`."""
    nz = t.n("ShaderNodeTexNoise"); t.put(pos, nz.inputs["Vector"]); nz.inputs["Scale"].default_value = .22 / width
    p = t.v("ADD", pos, t.v("SCALE", t.v("SUBTRACT", nz.outputs["Color"], (.5, .5, .5)), scale=width * wander * 4))
    r = Vector(grain).normalized().to_track_quat("Z", "Y").to_euler()
    mp = t.n("ShaderNodeMapping", vector_type="TEXTURE"); t.put(p, mp.inputs[0])
    mp.inputs["Location"].default_value = (seed * 3.1 * width, seed * 1.7 * width, 0)
    mp.inputs["Rotation"].default_value = (r.x + tilt, r.y + tilt * .6, r.z)
    mp.inputs["Scale"].default_value = (width, width, width * 4)
    vo = t.n("ShaderNodeTexVoronoi"); t.put(mp.outputs[0], vo.inputs["Vector"]); vo.inputs["Scale"].default_value = 1
    return vo.outputs["Color"], mp.outputs[0]


# rough, metal, how much strokes bend the light, stroke width (x UNIT/12), edge wear
KINDS = {
    "metal": (.36, .75, .50, .9, .9), "wood": (.60, 0, .42, .8, .6), "cloth": (.85, 0, .60, 1.5, .15),
    "skin": (.55, 0, .22, 1.1, .10), "stone": (.80, 0, .65, 1.5, .7), "leather": (.45, 0, .45, 1.0, .6),
    "leaf": (.65, 0, .60, 1.2, .3), "plain": (.50, 0, .45, 1.0, .5), "enamel": (.22, 0, .22, 1.1, .5), "ice": (.10, 0, .30, 1.6, .8),
}


def mat(name, colour, shadow=None, light=None, kind="plain", glow=0, glass=None, grain=(0, 0, 1), stroke=1., bend=1.,
        image=None, hand_light=.55, flecks=1., vary=1., accent=None):
    """colour = local colour. shadow = what it turns into in the dark (a different HUE, not just darker).
    light = colour of worn edges and of the few bright touches. glow = emission strength. glass = opacity seen straight on (.05).
    flecks = the few loaded, bright strokes: 1 on small things, .2 on giants, or they look like confetti.
    vary = how much strokes differ from each other: bristle lines, strokes of another hue (`accent`). 0 is flat, 1 is rich.
    image = a colour texture or socket name of an existing model, used in place of `colour`."""
    rough, metal, amt, w, wear = KINDS[kind]
    amt *= bend
    w *= UNIT / 12 * stroke
    c = colour if not isinstance(colour, str) else tuple(int(colour.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    shadow = shadow or (int(c[0] * .38), int(c[1] * .36), int(min(255, c[2] * .5 + 22)))
    light = light or tuple(int(v + (e - v) * .65) for v, e in zip(c, (255, 236, 196)))
    m = bpy.data.materials.new(name); m.use_nodes = True
    t = NT(m.node_tree); m.node_tree.nodes.clear()
    pos = t.n("ShaderNodeAttribute", attribute_name=POS).outputs["Vector"]
    rest = t.n("ShaderNodeAttribute", attribute_name=NRM).outputs["Vector"]
    big, _ = _dabs(t, pos, w, grain, 1)
    small, brush = _dabs(t, pos, w * .4, grain, 4, tilt=.45)
    hair = t.n("ShaderNodeTexNoise"); mp = t.n("ShaderNodeMapping"); t.put(brush, mp.inputs[0]); mp.inputs["Scale"].default_value = (3.2, 3.2, .35)
    t.put(mp.outputs[0], hair.inputs["Vector"]); hair.inputs["Scale"].default_value = 1.6
    A, B = t.rgb(big), t.rgb(small)
    half = (.5, .5, .5)
    # 1. every stroke catches the light at its own angle
    n = t.v("ADD", t.v("SCALE", t.v("SUBTRACT", big, half), scale=amt), t.v("SCALE", t.v("SUBTRACT", small, half), scale=amt * .55))
    n = t.v("ADD", n, t.v("SCALE", t.v("SUBTRACT", hair.outputs["Color"], half), scale=amt * .35))
    g = t.n("ShaderNodeNewGeometry")
    n = t.v("NORMALIZE", t.v("ADD", g.outputs["Normal"], n))
    # 2. colour: strokes wander between local colour and shadow colour
    local = lin(c); dark = lin(shadow)
    if image is not None:
        local = image if hasattr(image, "is_output") else None
        if local is None:
            tex = t.n("ShaderNodeTexImage"); tex.image = image; local = tex.outputs[0]
        dark = t.mix(.72, local, lin((34, 26, 64)))
    col = t.mix(t.m("MULTIPLY", A[0], .55), local, dark)
    # 3. light painted by hand on the resting shape: it stays when the lamp moves
    up = t.v("DOT_PRODUCT", rest, Vector((-.45, -.45, .77)))
    up = t.m("ADD", up, t.m("MULTIPLY", t.m("SUBTRACT", A[1], .5), .9))      # ragged: whole strokes flip, no smooth gradient
    col = t.mix(t.m("MULTIPLY", t.step(up, .1, -.75), hand_light), col, dark)
    top = local if image is not None else lin(tuple(int(v + (e - v) * .30) for v, e in zip(c, light)))
    col = t.mix(t.m("MULTIPLY", t.step(up, .35, .95), hand_light), col, top)
    # 3b. bristle lines inside each stroke, and strokes in a neighbouring hue
    h = hair.outputs[0]; accent = accent or tuple(int((a * .5 + b * .5) * k) for a, b, k in zip(light, shadow, (1.05, .72, 1.12)))
    col = t.mix(t.m("MULTIPLY", t.m("GREATER_THAN", B[0], .70), .38 * vary), col, lin(tuple(min(255, v) for v in accent)))
    col = t.mix(t.m("MULTIPLY", t.step(h, .54, .66), .30 * vary), col, top); col = t.mix(t.m("MULTIPLY", t.step(h, .46, .34), .42 * vary), col, dark)
    # 4. a few loaded strokes, and worn edges
    col = t.mix(t.m("MULTIPLY", t.m("GREATER_THAN", B[1], .90), .45 * flecks), col, lin(light) if image is None else t.mix(.4, local, lin(light)))
    edge = t.m("MULTIPLY", t.step(g.outputs["Pointiness"], .53, .62), t.m("MULTIPLY", wear, t.step(B[0], .15, .6)))
    col = t.mix(edge, col, lin(light))
    col = t.mix(t.m("MULTIPLY", t.step(g.outputs["Pointiness"], .47, .38), .6), col, dark)
    p = t.n("ShaderNodeBsdfPrincipled"); t.put(col, p.inputs["Base Color"]); t.put(n, p.inputs["Normal"]); p.inputs["Metallic"].default_value = metal
    t.put(t.m("ADD", max(.03, rough - .12), t.m("MULTIPLY", B[2], .28)), p.inputs["Roughness"])
    if glow:
        t.put(t.mix(t.m("MULTIPLY", A[0], .55), local, dark if glow < 1 else lin(tuple(int(v * .62) for v in c))), p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = glow
    if kind == "ice":
        lw = t.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .45; t.put(n, lw.inputs["Normal"])
        t.put(t.mix(t.m("MULTIPLY", t.m("POWER", lw.outputs["Facing"], 1.6), t.m("ADD", .35, A[1])), dark, lin(light)), p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = max(glow, .16)
        p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = .8, .06
    out = t.n("ShaderNodeOutputMaterial"); sh = p.outputs[0]
    if glass is not None:
        lw = t.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .35
        f = t.m("ADD", glass, t.m("MULTIPLY", lw.outputs["Facing"], .75))
        f = t.m("MINIMUM", t.m("ADD", f, t.m("MULTIPLY", t.m("GREATER_THAN", A[1], .72), .10)), .95)
        tr = t.n("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = tuple(.7 + .3 * x for x in lin(light)[:3]) + (1,)
        mx = t.n("ShaderNodeMixShader"); t.put(f, mx.inputs[0]); t.put(tr.outputs[0], mx.inputs[1]); t.put(sh, mx.inputs[2]); sh = mx.outputs[0]
    t.put(sh, out.inputs[0])
    return m


# ------------------------------------------------------------------ gluing strokes to a shape
def glue(o):
    """Write the resting shape into the mesh. Strokes read it, so they never slide: not when the object
    moves, not when an armature or a shape key bends it. Call it before posing, at the final scale."""
    if o.type in {"CURVE", "FONT", "SURFACE", "META"}:
        me = bpy.data.meshes.new_from_object(o)
        old = o; nm = old.name; old.name = nm + '.curve'; o = bpy.data.objects.new(nm, me); o.parent = old.parent
        o.matrix_parent_inverse = old.matrix_parent_inverse.copy(); o.matrix_basis = old.matrix_basis.copy()
        for c in old.users_collection: c.objects.link(o)
        for ch in list(old.children): ch.parent = o
        bpy.data.objects.remove(old)
    if o.type != "MESH": return o
    me = o.data
    if me.users > 1: me = o.data = me.copy()
    w = world(o); s = np.array(w.to_scale(), np.float32); r = np.array(w.to_quaternion().to_matrix(), np.float32); n = len(me.vertices)
    off = np.array([hash_(o.name) % 97, hash_(o.name) % 89, hash_(o.name) % 83], np.float32) * .37 * UNIT     # no two objects share strokes
    co = np.empty(n * 3, np.float32); no = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); me.vertex_normals.foreach_get("vector", no)
    for nm, d in ((POS, co.reshape(-1, 3) * s + off), (NRM, no.reshape(-1, 3) @ r.T)):
        if nm in me.attributes: me.attributes.remove(me.attributes[nm])
        me.attributes.new(nm, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", d.astype(np.float32).ravel())
    return o


def world(o):
    """where an object is, without waiting for Blender to refresh the whole scene"""
    return (world(o.parent) @ o.matrix_parent_inverse if o.parent else Matrix()) @ o.matrix_basis


def hash_(s):
    h = 7
    for ch in s: h = (h * 31 + ord(ch)) % 1000003
    return h


def give(o, m):
    """Put a painted material on an object and glue the strokes. Returns the object (curves become meshes)."""
    o = glue(o)
    o.data.materials.clear(); o.data.materials.append(m)
    return o


def repaint(objects=None, kind=None, stroke=1., shadow=None):
    """Turn an existing model into a painted one, keeping its colours and colour textures."""
    done = {}
    for o in list(objects or bpy.context.scene.objects):
        if o.type not in {"MESH", "CURVE", "FONT", "SURFACE", "META"}: continue
        o = glue(o)
        if not o.data.materials: o.data.materials.append(mat(o.name, (150, 140, 135), kind=kind or "plain", stroke=stroke))
        for i, old in enumerate(o.data.materials):
            if old is None: continue
            if old.name not in done:
                col, img, metal, glow = (150, 140, 135), None, 0, 0
                bs = next((n for n in old.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if old.node_tree else None
                if bs:
                    s = bs.inputs["Base Color"]; col = _to255(s.default_value); metal = bs.inputs["Metallic"].default_value
                    if bs.inputs["Emission Strength"].default_value > 0 and not bs.inputs["Emission Color"].is_linked and max(bs.inputs["Emission Color"].default_value[:3]) > .05:
                        glow, col = min(6, bs.inputs["Emission Strength"].default_value), _to255(bs.inputs["Emission Color"].default_value)
                    img = _find_image(s)
                    if bs.inputs["Metallic"].is_linked: metal = 0
                done[old.name] = mat(old.name + ".paint", col, shadow=shadow, kind=kind or ("metal" if metal > .5 else "plain"), glow=glow, image=img, stroke=stroke)
            o.data.materials[i] = done[old.name]
    return done


def _to255(c):
    return tuple(int(255 * (12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055)) for v in list(c)[:3])


def _find_image(sock, depth=0):
    if not sock.is_linked or depth > 6: return None
    n = sock.links[0].from_node
    if n.type == "TEX_IMAGE": return n.image
    for s in n.inputs:
        if s.type == "RGBA":
            r = _find_image(s, depth + 1)
            if r: return r
    return None


# ------------------------------------------------------------------ light
# (place in units of UNIT, colour, power, size). One warm key, coloured rims from behind, a dark side that is a colour.
LIGHTS = {
    "lantern": dict(key=((-1.7, -2.3, 2.1), (255, 206, 150), 820, .75), rim=((1.8, 1.3, 1.3), (70, 220, 240), 760, .7), kick=((1.6, -1.3, -1.3), (255, 60, 140), 230, .8), back=((-1.7, 1.4, .1), (190, 90, 255), 420, .7), fill=((60, 70, 120), .35)),
    "stage":   dict(key=((-.6, -1.6, 3.0), (255, 214, 150), 1150, .5), rim=((2.0, 1.6, 1.6), (90, 150, 255), 620, .8), back=((-2.0, 1.6, 1.0), (255, 90, 70), 560, .8), fill=((52, 40, 96), .30)),
    "dawn":    dict(key=((-2.8, -.8, .9), (255, 170, 110), 1150, 1.1), rim=((2.2, 1.8, 1.7), (150, 170, 255), 520, 1.0), fill=((120, 120, 170), .60)),
    "storm":   dict(key=((-1.6, -1.9, 2.6), (170, 215, 235), 700, 1.2), rim=((2.0, 1.7, .8), (255, 150, 70), 720, .5), fill=((44, 66, 92), .45)),
    "forge":   dict(key=((.9, -1.6, -.9), (255, 130, 50), 760, .6), rim=((-1.9, 1.5, 1.9), (70, 190, 210), 700, .8), fill=((44, 40, 78), .35)),
}


def lamp(name, loc, colour, power, size, look=(0, 0, 0)):
    l = bpy.data.lights.new(name, "AREA"); l.energy, l.color, l.size = power, lin(colour)[:3], size
    o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def light(rig="lantern", at=(0, 0, 0), power=1.):
    r = LIGHTS[rig]; out = {}
    for k, d in r.items():
        if k == "fill": continue
        (x, y, z), c, e, s = d
        out[k] = lamp(k, (at[0] + x * UNIT, at[1] + y * UNIT, at[2] + z * UNIT), c, e * power * (UNIT / 2) ** 2, s * UNIT, at)
    ambient(*r["fill"]); return out


def ambient(colour, strength):
    sc = bpy.context.scene; w = sc.world or bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
    b = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
    if b is None:
        b = w.node_tree.nodes.new("ShaderNodeBackground"); w.node_tree.links.new(b.outputs[0], w.node_tree.nodes.new("ShaderNodeOutputWorld").inputs[0])
    b.inputs[0].default_value, b.inputs[1].default_value = lin(colour), strength


# ------------------------------------------------------------------ painted backdrop, haze
SKIES = {   # dark to light, places on the ramp. Keep it darker and lower in contrast than the subject.
    "smoke": [(.34, (13, 14, 34)), (.45, (24, 36, 72)), (.53, (38, 78, 104)), (.61, (104, 48, 110)), (.70, (196, 84, 96))],
    "stage": [(.34, (16, 10, 22)), (.48, (48, 18, 36)), (.60, (104, 34, 44)), (.72, (168, 78, 54))],
    "dawn":  [(.32, (74, 74, 128)), (.45, (150, 104, 148)), (.57, (236, 146, 122)), (.70, (255, 214, 158))],
    "storm": [(.32, (18, 26, 40)), (.45, (38, 60, 78)), (.58, (82, 112, 122)), (.72, (178, 188, 170))],
}


def sky(look="smoke", distance=None, at=(0, 0, 0), strength=.55, stroke=1., rise=0., clouds=1.):
    """A big painted sheet behind the scene. `rise` tilts the ramp so the horizon is lighter (0 to 1). `clouds` makes the shapes bigger."""
    ramp = SKIES[look] if isinstance(look, str) else look
    m = bpy.data.materials.new("sky"); m.use_nodes = True; t = NT(m.node_tree); m.node_tree.nodes.clear()
    size = UNIT * 5 * max(1, (distance or 0) / UNIT / 2.5)
    pos = t.v("SCALE", t.n("ShaderNodeTexCoord").outputs["Object"], scale=1.)
    a, _ = _dabs(t, pos, UNIT * .55 * stroke, (1, .35, 0), 1); b, _ = _dabs(t, pos, UNIT * .2 * stroke, (1, -.3, 0), 5)
    half = (.5, .5, .5)
    p = t.v("ADD", pos, t.v("ADD", t.v("SCALE", t.v("SUBTRACT", a, half), scale=UNIT * .65), t.v("SCALE", t.v("SUBTRACT", b, half), scale=UNIT * .28)))
    nz = t.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .66 / UNIT / clouds; nz.inputs["Detail"].default_value = 3; t.put(p, nz.inputs["Vector"])
    f = nz.outputs[0]
    if rise:
        x = t.n("ShaderNodeSeparateXYZ"); t.put(p, x.inputs[0])
        f = t.m("ADD", t.m("MULTIPLY", f, 1 - rise * .6), t.m("MULTIPLY", t.step(x.outputs[1], UNIT * 1.6, -UNIT * .4), rise * .55))
    cr = t.n("ShaderNodeValToRGB"); t.put(f, cr.inputs[0]); e = cr.color_ramp.elements
    e[0].position, e[0].color = ramp[0][0], lin(ramp[0][1]); e[1].position, e[1].color = ramp[-1][0], lin(ramp[-1][1])
    for q, c in ramp[1:-1]: k = e.new(q); k.color = lin(c)
    em = t.n("ShaderNodeEmission"); t.put(cr.outputs[0], em.inputs[0]); em.inputs[1].default_value = strength
    t.put(em.outputs[0], t.n("ShaderNodeOutputMaterial").inputs[0])
    me = bpy.data.meshes.new("sky"); me.from_pydata([(-size, -size, 0), (size, -size, 0), (size, size, 0), (-size, size, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m)
    o = bpy.data.objects.new("sky", me); bpy.context.scene.collection.objects.link(o)
    o.location = (at[0], at[1] + (distance or UNIT * 2.5), at[2]); o.rotation_euler = (math.pi / 2, 0, 0)
    return o


def puff(loc, size, colour, opacity=.5, seed=0, strength=.5, solid=False):
    """A flat painted card of smoke, dust or mist. Turn it towards the camera; stack three at different depths.
    solid = no holes: use it as a glow behind a dark shape."""
    m = bpy.data.materials.new("puff"); m.use_nodes = True; t = NT(m.node_tree); m.node_tree.nodes.clear()
    pos = t.n("ShaderNodeTexCoord").outputs["Object"]
    d, _ = _dabs(t, t.v("ADD", pos, (seed * 7.3, seed * 3.1, 0)), .16, (1, .3, 0), 2)
    q = t.v("ADD", pos, t.v("SCALE", t.v("SUBTRACT", d, (.5, .5, .5)), scale=.34))
    nz = t.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.7; t.put(t.v("ADD", q, (seed * 11., 0, 0)), nz.inputs["Vector"])
    r = t.n("ShaderNodeVectorMath", operation="LENGTH"); t.put(q, r.inputs[0])
    f = t.m("MULTIPLY", t.step(r.outputs["Value"], .95, .35), 1. if solid else t.step(nz.outputs[0], .38, .58))
    em = t.n("ShaderNodeEmission"); t.put(t.mix(t.rgb(d)[0], lin(colour), lin(tuple(int(v * .6) for v in colour))), em.inputs[0]); em.inputs[1].default_value = strength
    mx = t.n("ShaderNodeMixShader"); t.put(t.m("MULTIPLY", f, opacity), mx.inputs[0]); t.put(t.n("ShaderNodeBsdfTransparent").outputs[0], mx.inputs[1]); t.put(em.outputs[0], mx.inputs[2])
    t.put(mx.outputs[0], t.n("ShaderNodeOutputMaterial").inputs[0])
    me = bpy.data.meshes.new("puff"); me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m)
    o = bpy.data.objects.new("puff", me); bpy.context.scene.collection.objects.link(o); o.location = loc
    o.scale = (size, size * .7, 1) if not isinstance(size, tuple) else (*size, 1); o.rotation_euler = (math.pi / 2, 0, 0); o.visible_shadow = False
    return o


# ------------------------------------------------------------------ fire, embers, snow: drawn, so they move on twos
def _clock(t, every=2):
    """seconds, held for `every` frames"""
    v = t.n("ShaderNodeValue"); d = v.outputs[0].driver_add("default_value").driver
    d.expression = f"floor(frame/{every})*{every}/{bpy.context.scene.render.fps}"; return v.outputs[0]


FIRE = ((150, 22, 44), (244, 84, 26), (255, 176, 60), (255, 244, 190))      # outside to heart


def flame(loc, size, colours=FIRE, seed=0, power=1., speed=1., lean=0., fat=1.):
    """A flame painted on a card: flat bands of colour with brush-torn edges. loc = its foot, size = height.
    Use 3 to 5 cards at different depths and sizes, and put a real lamp of the same colour inside."""
    m = bpy.data.materials.new("flame"); m.use_nodes = True; t = NT(m.node_tree); m.node_tree.nodes.clear()
    pos = t.n("ShaderNodeTexCoord").outputs["Object"]; now = t.m("MULTIPLY", _clock(t), speed)
    x = t.n("ShaderNodeSeparateXYZ"); t.put(pos, x.inputs[0]); px, py = x.outputs[0], x.outputs[1]
    def noise(fx, fy, sp, z, detail=1.):
        c = t.n("ShaderNodeCombineXYZ"); t.put(t.m("MULTIPLY", px, fx), c.inputs[0]); t.put(t.m("SUBTRACT", t.m("MULTIPLY", py, fy), t.m("MULTIPLY", now, sp)), c.inputs[1]); c.inputs[2].default_value = seed * 5.7 + z
        q = t.n("ShaderNodeTexNoise"); t.put(c.outputs[0], q.inputs["Vector"]); q.inputs["Scale"].default_value = 1; q.inputs["Detail"].default_value = detail; return q.outputs[0], c.outputs[0]
    sway, _ = noise(.9, 1.1, 1.5, 0); lick, co = noise(3.4, 1.7, 2.6, 9)
    d, _ = _dabs(t, co, .30, (.15, 1, 0), 2); D = t.rgb(d)
    xs = t.m("ABSOLUTE", t.m("ADD", px, t.m("MULTIPLY", t.m("SUBTRACT", sway, .5), t.m("MULTIPLY", py, 1.5))))
    body = t.m("MULTIPLY", t.m("POWER", t.m("MAXIMUM", t.m("SUBTRACT", 1., t.m("DIVIDE", py, 2.)), 0.), .75), .52 * fat)                       # wide foot, thin tip
    f = t.m("SUBTRACT", body, xs)
    f = t.m("ADD", f, t.m("MULTIPLY", t.m("SUBTRACT", lick, .52), t.m("ADD", .35, t.m("MULTIPLY", py, .85))))
    f = t.m("ADD", f, t.m("MULTIPLY", t.m("SUBTRACT", D[0], .5), .16)); f = t.m("MULTIPLY", f, t.step(py, -.02, .22)); f = t.m("SUBTRACT", f, t.m("MULTIPLY", t.step(py, 1.35, 2.1), .7))        # thin out before the card ends
    f = t.m("SUBTRACT", f, t.m("MULTIPLY", t.step(t.m("ABSOLUTE", px), .8, 1.15), .7))
    c1, c2, c3, c4 = (lin(c) for c in colours)
    col = t.mix(t.step(f, .06, .10), c1, c2); col = t.mix(t.step(f, .20, .25), col, c3); col = t.mix(t.step(f, .36, .42), col, c4)
    em = t.n("ShaderNodeEmission"); t.put(col, em.inputs[0]); t.put(t.m("MULTIPLY", t.m("ADD", .7, t.m("MULTIPLY", t.step(f, .02, .45), 2.6)), power), em.inputs[1])
    mx = t.n("ShaderNodeMixShader"); t.put(t.step(f, .0, .035), mx.inputs[0]); t.put(t.n("ShaderNodeBsdfTransparent").outputs[0], mx.inputs[1]); t.put(em.outputs[0], mx.inputs[2])
    t.put(mx.outputs[0], t.n("ShaderNodeOutputMaterial").inputs[0])
    me = bpy.data.meshes.new("flame"); me.from_pydata([(-1.2, 0, 0), (1.2, 0, 0), (1.2, 2.2, 0), (-1.2, 2.2, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m)
    o = bpy.data.objects.new("flame", me); bpy.context.scene.collection.objects.link(o); o.location = loc; o.scale = (size / 2,) * 3; o.rotation_euler = (math.pi / 2, lean, 0); o.visible_shadow = False
    return o


def particles(name, colour, box, count=80, size=.02, move=(0, 0, 1), long=1., glow=6., wobble=.3, seed=1, near=1., blur=False):
    """Embers, snow, sparks, dust. box = ((x0, y0, z0), (x1, y1, z1)); move = units per second; long > 1 gives streaks along
    the movement; near > 1 makes the far ones bigger so they still read. blur = move on every frame, so motion_blur() smears
    them; without it they hold for two frames, like drawings. They leave one side of the box and come back on the other."""
    sc = bpy.context.scene; r = random.Random(seed); m = mat(name, colour, glow=glow, stroke=.2); a, b = Vector(box[0]), Vector(box[1]); mv = Vector(move)
    me = bpy.data.meshes.new(name); V = [(1, 0, 0), (-.5, .87, 0), (-.5, -.87, 0), (.15, 0, 1), (-.1, 0, -1)]; me.from_pydata(V, [], [(0, 1, 3), (1, 2, 3), (2, 0, 3), (1, 0, 4), (2, 1, 4), (0, 2, 4)]); me.materials.append(m)
    aim = mv.to_track_quat("Z", "Y").to_euler() if mv.length else None; out = []
    for i in range(count):
        o = bpy.data.objects.new(f"{name}{i}", me); sc.collection.objects.link(o); u = [r.random() for _ in range(3)]; q = size * r.uniform(.4, 1.5) * (1 + (near - 1) * u[1]); o.scale = (q, q, q * long * r.uniform(.6, 1.6))
        if aim: o.rotation_euler = (aim.x + r.uniform(-.15, .15), aim.y + r.uniform(-.15, .15), aim.z)
        ph, sp = r.random() * 6.28, r.uniform(.6, 1.4)
        for f in range(sc.frame_start, sc.frame_end + 2, 1 if blur else 2):
            s = (f - 1) / sc.render.fps; p = [a[k] + ((u[k] + (mv[k] * sp * s) / max(1e-6, b[k] - a[k])) % 1) * (b[k] - a[k]) for k in range(3)]
            p[0] += wobble * math.sin(s * 2.1 * sp + ph); o.location = p; o.keyframe_insert("location", frame=f)
        for c in _curves(o):
            ks = list(c.keyframe_points)
            for k, nx in zip(ks, ks[1:] + ks[-1:]): k.interpolation = "LINEAR" if blur and abs(nx.co[1] - k.co[1]) < max(b[j] - a[j] for j in range(3)) * .5 else "CONSTANT"
        out.append(o)
    return out


# ------------------------------------------------------------------ camera, timing
def camera(loc, look=(0, 0, 0), lens=56, blur=None):
    """blur = aperture f-stop scaled to the scene; .35 is soft, None is all sharp."""
    sc = bpy.context.scene; o = bpy.data.objects.new("camera", bpy.data.cameras.new("camera")); sc.collection.objects.link(o); sc.camera = o
    o.location = loc; o.data.lens = lens; d = Vector(look) - Vector(loc); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if blur: o.data.dof.use_dof, o.data.dof.focus_distance, o.data.dof.aperture_fstop = True, d.length, blur
    return o


def _curves(o):
    ad = o.animation_data
    if not ad or not ad.action: return []
    a = ad.action
    if hasattr(a, "fcurves"): return list(a.fcurves)
    return [f for l in a.layers for s in l.strips for b in s.channelbags for f in b.fcurves]


def on_twos(objects, every=2):
    """Hold each drawing for `every` frames, like drawn animation. Use on characters and effects, never on the camera."""
    for o in objects:
        for f in _curves(o):
            for m in [m for m in f.modifiers if m.type == "STEPPED"]: f.modifiers.remove(m)
            m = f.modifiers.new("STEPPED"); m.frame_step = every; m.frame_offset = 1


# ------------------------------------------------------------------ last coat and render
def coat(brush=7., glow=.45, sharp=.75, lens=0., vignette=0., tint=(10, 8, 26)):
    """The last layers, in order: painterly filter, glow, then the lens. `brush` is in pixels at 1080 wide; keep it under 9 or faces melt.
    lens 0 to 1 = curved edges, colours splitting at the border, long flares on what burns. vignette 0 to 1 = corners fall into `tint`."""
    sc = bpy.context.scene; g = bpy.data.node_groups.new("coat", "CompositorNodeTree"); l = g.links.new
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor"); sc.compositing_node_group = g
    def node(typ, **k):
        n = g.nodes.new(typ)
        for a, v in k.items():
            q = next((x for x in n.inputs if x.name == a.replace("_", " ")), None)
            if q is not None: q.default_value = v
        return n
    rl = node("CompositorNodeRLayers"); ku = node("CompositorNodeKuwahara", Type="Anisotropic", Size=brush, Uniformity=3, Sharpness=sharp, Eccentricity=1.6); ku["brush"] = brush
    gl = node("CompositorNodeGlare", Type="Bloom", Threshold=.85, Strength=glow, Size=.5)
    l(rl.outputs["Image"], ku.inputs["Image"]); l(ku.outputs[0], gl.inputs["Image"]); last = gl.outputs[0]
    if lens:
        st = node("CompositorNodeGlare", Type="Streaks", Threshold=1.6, Strength=.10 * lens, Streaks=2, Streaks_Angle=0., Iterations=4, Fade=.93, Color_Modulation=.35); l(last, st.inputs["Image"])
        ld = node("CompositorNodeLensdist", Distortion=.055 * lens, Dispersion=.022 * lens, Fit=True); l(st.outputs[0], ld.inputs["Image"]); last = ld.outputs[0]
    if vignette:
        k = sc.render.resolution_y / sc.render.resolution_x; el = node("CompositorNodeEllipseMask"); el.inputs["Size"].default_value = (.80, .86 * max(1, 1))
        bl = node("CompositorNodeBlur"); l(el.outputs[0], bl.inputs["Image"]); w = sc.render.resolution_x; bl["wide"] = w * .30; bl.inputs["Size"].default_value = (w * .30, w * .30)
        mx = node("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mr = node("ShaderNodeMapRange"); mr.inputs[3].default_value, mr.inputs[4].default_value = vignette, 0.
        l(bl.outputs[0], mr.inputs[0]); l(mr.outputs[0], mx.inputs[0]); l(last, mx.inputs[6]); mx.inputs[7].default_value = lin(tint); last = mx.outputs[2]
    l(last, g.nodes.new("NodeGroupOutput").inputs[0])


def motion_blur(amount=.5):
    """1 = the shutter stays open for the whole frame. Blurs what moves smoothly: the camera, particles made with blur=True."""
    r = bpy.context.scene.render; r.use_motion_blur, r.motion_blur_shutter = True, amount


def render(folder, frames=None, preview=False, tell=print):
    """preview: 40% size, or give your own part of the size, like .6. Frames that already exist are skipped, so a stopped render picks up where it was."""
    sc = bpy.context.scene; os.makedirs(folder, exist_ok=True)
    sc.render.resolution_percentage = 100 if not preview else 40 if preview is True else round(preview * 100)
    k = sc.render.resolution_x * sc.render.resolution_percentage / 100 / 1080
    if sc.compositing_node_group:
        for n in sc.compositing_node_group.nodes:
            if n.type == "KUWAHARA": n.inputs["Size"].default_value = max(2, n.get("brush", 7) * k)
            if n.get("wide"): n.inputs["Size"].default_value = (n["wide"] * sc.render.resolution_percentage / 100,) * 2
    out = []
    for f in frames or range(sc.frame_start, sc.frame_end + 1):
        p = os.path.abspath(os.path.join(folder, f"{f:04d}.png")); out.append(p)
        if os.path.exists(p) and not preview: continue
        sc.frame_set(f); sc.render.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); tell(f"frame {f}: {time.time() - t:.1f}s")
    return out


def stage(name, line=1.5, gap=36, ink=(150, 235, 255), ground=(9, 11, 20), clay=.4):
    """Show the same scene, same camera, at another point of the work: "wire", "clay" or "paint" (the finished one).
    gap = pixels between lines of the net. Render each one to its own folder, then wipe between them. Call it once per run, after the scene is built."""
    if name == "paint": return
    for o in [o for o in bpy.context.scene.objects if o.type == "MESH" and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith("line.")]: bpy.data.objects.remove(o)     # outlines belong to the finish
    sc = bpy.context.scene; m = bpy.data.materials.new(name); m.use_nodes = True; t = NT(m.node_tree); m.node_tree.nodes.clear(); out = t.n("ShaderNodeOutputMaterial")
    for o in sc.objects:
        if o.name.startswith(("sky", "puff", "flame")): o.hide_render = True
        if name == "wire" and o.type == "MESH" and not o.hide_render and len(o.data.polygons) > 60:       # a net you can read, not a grey mass
            w = world(o); c = [w @ Vector(q) for q in o.bound_box]; mid = sum(c, Vector()) / 8; half = (c[6] - c[0]).length / 2; away = max((mid - sc.camera.location).length - half * .6, UNIT * 4)
            px = half * 2 / away * sc.camera.data.lens / sc.camera.data.sensor_width * sc.render.resolution_x
            want = max(60, (px / gap) ** 2 * 3); have = len(o.data.polygons)
            if have > want: o.modifiers.new("net", "DECIMATE").ratio = want / have
    if name == "wire":
        w = t.n("ShaderNodeWireframe", use_pixel_size=True); w.inputs[0].default_value = line * sc.render.resolution_x / 1080
        far = t.step(t.n("ShaderNodeCameraData").outputs["View Distance"], UNIT * 40, UNIT * 2)
        em = t.n("ShaderNodeEmission"); t.put(t.mix(w.outputs[0], lin(ground), lin(ink)), em.inputs[0]); t.put(t.m("ADD", .35, t.m("MULTIPLY", far, .75)), em.inputs[1]); t.put(em.outputs[0], out.inputs[0])
        ambient(ground, 1.); sc.cycles.samples = 16; sc.cycles.use_denoising = False
    else:
        p = t.n("ShaderNodeBsdfPrincipled"); p.inputs["Base Color"].default_value = lin((186, 180, 176)); p.inputs["Roughness"].default_value = .62; t.put(p.outputs[0], out.inputs[0])
        if not any(o.type == "LIGHT" for o in sc.objects):               # the printed look has no lamps of its own
            u = UNIT / 2; lamp("clay key", (-4 * u, -6 * u, 5 * u), (255, 226, 200), 2600 * u * u, 1.5 * u, (0, 0, 0)); lamp("clay rim", (5 * u, 4 * u, 4 * u), (190, 215, 255), 3000 * u * u, 1.5 * u, (0, 0, 0))
        for l in [o for o in sc.objects if o.type == "LIGHT"]: l.data.color, l.data.energy = tuple(.75 + .25 * v for v in l.data.color), l.data.energy * clay       # same lamps, almost white
        ambient((104, 110, 124), .5)
    sc.view_layers[0].material_override = m; sc.compositing_node_group = None


def pack(path, credits="", frame=1):
    """Save a .blend to give away: pictures and fonts inside the file, a note with the licences, opened on the camera."""
    sc = bpy.context.scene; path = os.path.abspath(path); sc.frame_set(frame); sc.render.filepath = "//render/"; sc.render.resolution_percentage = 100
    for i in list(bpy.data.images):
        if i.source == "FILE" and i.filepath and not i.packed_file: i.pack()
    for f in bpy.data.fonts:
        if f.filepath and f.filepath != "<builtin>" and not f.packed_file: f.pack()
    for kind in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.images, bpy.data.lights):
        for d in [d for d in kind if not d.users]: kind.remove(d)
    for d in [*bpy.data.images, *bpy.data.fonts]:                   # don't give away the names of your folders
        if d.packed_file and d.filepath != "<builtin>": d.filepath = "//" + os.path.basename(d.filepath)
    note = bpy.data.texts.get("READ ME") or bpy.data.texts.new("READ ME"); note.clear()
    note.write(f"Press F12 for a picture, Ctrl F12 for the whole movement ({sc.frame_start} to {sc.frame_end}).\nMade with Blender {bpy.app.version_string}. Older versions may not open it.\n\n{credits}\n")
    for s in bpy.data.screens:
        for a in s.areas:
            if a.type == "VIEW_3D": a.spaces[0].region_3d.view_perspective = "CAMERA"; a.spaces[0].shading.type = "MATERIAL"
    outside = [i.filepath for i in bpy.data.images if i.source in {"FILE", "SEQUENCE", "MOVIE"} and i.filepath and not i.packed_file]
    if outside: print("still outside the file:", outside)
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True); return path


def doctor():
    ok = bpy.app.version >= (5, 0, 0)
    print("Blender", bpy.app.version_string, "ok" if ok else "TOO OLD: needs 5.0 or newer")
    start(1, 1, (64, 64)); bpy.ops.mesh.primitive_uv_sphere_add(radius=1); give(bpy.context.object, mat("t", (200, 60, 40))); light(); camera((0, -5, 0)); coat()
    p = os.path.join(bpy.app.tempdir or "/tmp", "doctor"); f = render(p)[0]
    im = bpy.data.images.load(f); px = list(im.pixels); ok2 = max(px[0::4]) > .1
    print("test picture", "ok" if ok2 else "BLACK: the compositor has no graphics driver. On Linux: apt install libegl1 libgl1-mesa-dri"); return ok and ok2


if __name__ == "__main__": sys.exit(0 if doctor() else 1)
