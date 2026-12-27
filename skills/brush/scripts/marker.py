"""The marker look: painted light on hard shapes at night. Pale dry-brush edges, black pulled into the seams, light broken
into long flat strokes, and notes scribbled in the air with a white marker. Works on what you build and on models made by others.

    import paint as P, shapes as S, marker as K
    P.UNIT = 4.5; P.start(24, 4, (1080, 1920))          # UNIT = longest side of the subject
    red = K.mat("red", (196, 20, 32)); S.box("body", ..., red)      or      K.repaint()
    K.night(); K.street(); P.camera(...); K.note((0, 0, 1.2), "torno subito", (-.2, .2)); K.coat(); P.render("out", [1], preview=True)
"""
import bpy, math, random, unicodedata
from mathutils import Vector, noise
import paint as P
from paint import NT, lin, POS

CHALK, INK = (238, 236, 244), (6, 5, 12)
# strokes along x, metal, rough, how much a stroke bends the light
KINDS = {"metal": (.75, .32, .46), "paint": (.45, .34, .30), "plain": (.10, .45, .32), "rubber": (0., .60, .40), "glass": (.30, .16, .20), "cloth": (0., .8, .5), "skin": (0., .5, .25), "wood": (0., .6, .4), "stone": (0., .75, .5)}


def _dabs(t, pos, width, grain, seed, tilt=0., wander=.22, long=7.):
    """a flat brush pulled along a panel: seven times longer than wide"""
    nz = t.n("ShaderNodeTexNoise"); t.put(pos, nz.inputs["Vector"]); nz.inputs["Scale"].default_value = .22 / width
    p = t.v("ADD", pos, t.v("SCALE", t.v("SUBTRACT", nz.outputs["Color"], (.5, .5, .5)), scale=width * wander * 4)); r = Vector(grain).normalized().to_track_quat("Z", "Y").to_euler()
    mp = t.n("ShaderNodeMapping", vector_type="TEXTURE"); t.put(p, mp.inputs[0]); mp.inputs["Location"].default_value = (seed * 3.1 * width, seed * 1.7 * width, 0)
    mp.inputs["Rotation"].default_value = (r.x + tilt, r.y + tilt * .6, r.z); mp.inputs["Scale"].default_value = (width, width, width * long)
    mp["strokes"], mp["seed"], mp["broad"] = width, seed, not tilt; vo = t.n("ShaderNodeTexVoronoi"); t.put(mp.outputs[0], vo.inputs["Vector"]); vo.inputs["Scale"].default_value = 1; return vo.outputs["Color"], mp.outputs[0]


def mat(name, colour, shadow=None, light=None, kind="paint", glow=0, grain=(1, 0, 0), stroke=1., bend=1., edge=1., seam=1., vary=.85, flecks=1., image=None, **_):
    """colour, shadow (another hue, very dark), light = the pale edges. stroke = brush size, 1 for a subject as long as P.UNIT.
    edge and seam = how far the pale brush and the black reach; 0 turns them off. vary = bristles and spots: .2 on glass and ground.
    image = a colour texture of an existing model."""
    metal, rough, amt = KINDS.get(kind, KINDS["plain"]); amt *= bend; w = P.UNIT / 60 * stroke; c = colour if not isinstance(colour, str) else tuple(int(colour.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    shadow = shadow or tuple(int(a * .16 + b) for a, b in zip(c, (10, 4, 26))); light = light or tuple(int(v + (e - v) * .82) for v, e in zip(c, (255, 244, 230)))
    m = bpy.data.materials.new(name); m.use_nodes = True; t = NT(m.node_tree); m.node_tree.nodes.clear(); half = (.5, .5, .5)
    pos = t.n("ShaderNodeAttribute", attribute_name=POS).outputs["Vector"]
    big, _b = _dabs(t, pos, w, grain, 1); small, br = _dabs(t, pos, w * .38, grain, 4, tilt=.3)
    mp = t.n("ShaderNodeMapping"); t.put(br, mp.inputs[0]); mp.inputs["Scale"].default_value = (3.4, 3.4, .22); hn = t.n("ShaderNodeTexNoise"); t.put(mp.outputs[0], hn.inputs["Vector"]); hn.inputs["Scale"].default_value = 1.7; h = hn.outputs[0]
    A, B = t.rgb(big), t.rgb(small); N = t.n("ShaderNodeNewGeometry").outputs["Normal"]
    # 1. every stroke is a small flat mirror: turn the object or the camera and the patches of light change
    n = t.v("ADD", t.v("SCALE", t.v("SUBTRACT", big, half), scale=amt), t.v("SCALE", t.v("SUBTRACT", small, half), scale=amt * .6)); n = t.v("NORMALIZE", t.v("ADD", N, t.v("ADD", n, t.v("SCALE", t.v("SUBTRACT", hn.outputs["Color"], half), scale=amt * .45))))
    # 2. colour
    L, D, E = lin(c), lin(shadow), lin(light)
    if image is not None:
        L = image if hasattr(image, "is_output") else None
        if L is None: tex = t.n("ShaderNodeTexImage"); tex.image = image; L = tex.outputs[0]
        D = t.mix(.84, L, lin((12, 5, 30))); E = t.mix(.80, L, lin((255, 244, 230)))
    c = t.mix(t.m("MULTIPLY", A[0], .75 * vary), L, D); c = t.mix(t.m("MULTIPLY", t.step(h, .47, .33), .6 * vary), c, D); c = t.mix(t.m("MULTIPLY", t.step(h, .56, .66), .20 * vary), c, E)
    if flecks: c = t.mix(t.m("MULTIPLY", t.m("GREATER_THAN", B[1], 1 - .07 * flecks), .55), c, E)
    # 3. black in the seams, then the dry brush along every edge that sticks out. The bristles MULTIPLY the edge: added, they'd fill the flat parts with confetti
    open_ = None; e = None
    if seam:
        ao = t.n("ShaderNodeAmbientOcclusion", samples=4); ao.inputs["Distance"].default_value = P.UNIT / 90 * seam; open_ = ao.outputs["AO"]
        c = t.mix(t.step(t.m("ADD", open_, t.m("MULTIPLY", t.m("SUBTRACT", h, .5), .5)), .52, .38), c, lin(INK))
    if edge:
        bv = t.n("ShaderNodeBevel", samples=4); bv.inputs["Radius"].default_value = P.UNIT / 125 * edge
        d = t.m("MULTIPLY", t.m("SUBTRACT", 1., t.v("DOT_PRODUCT", bv.outputs[0], N)), t.m("MAXIMUM", t.m("ADD", t.m("MULTIPLY", t.m("SUBTRACT", h, .42), 5.), t.m("MULTIPLY", A[2], .9)), 0.))
        e = t.step(d, .030, .055); e = t.m("MULTIPLY", e, t.step(open_, .25, .5)) if seam else e; c = t.mix(e, c, E)
    p = t.n("ShaderNodeBsdfPrincipled"); t.put(c, p.inputs["Base Color"]); t.put(n, p.inputs["Normal"]); p.inputs["Metallic"].default_value = metal; t.put(t.m("ADD", max(.04, rough - .1), t.m("MULTIPLY", B[2], .3)), p.inputs["Roughness"])
    if glow: t.put(t.mix(t.m("MULTIPLY", A[0], .4), L, E), p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = glow
    elif e is not None: t.put(E, p.inputs["Emission Color"]); t.put(t.m("MULTIPLY", e, .05), p.inputs["Emission Strength"]); t.put(t.m("MULTIPLY", t.m("SUBTRACT", 1., e), metal), p.inputs["Metallic"])
    t.put(p.outputs[0], t.n("ShaderNodeOutputMaterial").inputs[0]); return m


def flat(name, colour, power=1.):
    """light that isn't lit: chalk, ink, signs, headlamps"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; t = NT(m.node_tree); m.node_tree.nodes.clear(); e = t.n("ShaderNodeEmission"); e.inputs[0].default_value = lin(colour); e.inputs[1].default_value = power
    t.put(e.outputs[0], t.n("ShaderNodeOutputMaterial").inputs[0]); return m


def _mean(image):
    """the average colour of a picture, see-through parts left out"""
    import numpy as np
    a = np.empty(len(image.pixels), np.float32); image.pixels.foreach_get(a); a = a.reshape(-1, image.channels)[::7]; k = a[:, 3] > .5 if image.channels > 3 else slice(None); c = a[k][:, :3].mean(0) if len(a[k]) else (.5, .5, .5)
    return tuple(int(255 * v) for v in c)


def repaint(objects=None, stroke=1., vary=.85, kind=None, colours=None, grain=(1, 0, 0), pictures=True, edge=1.8, seam=1.5):
    """Someone's model in this look. Keeps colours, colour textures and glow. colours = {"part of a material's name": (r, g, b)} to change some.
    pictures = False turns every texture into its average colour: calmer paint, and logos printed on the model disappear."""
    done = {}
    for o in list(objects or bpy.context.scene.objects):
        if o.type not in {"MESH", "CURVE", "FONT", "SURFACE", "META"}: continue
        o = P.glue(o)
        if not o.data.materials: q = bpy.data.materials.new(o.name); q.use_nodes = True; o.data.materials.append(q)
        for i, old in enumerate(o.data.materials):
            if old is None: continue
            if old.name not in done:
                bs = next((n for n in old.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if old.node_tree else None; col, img, metal, glow = (150, 140, 150), None, 0, 0
                if bs:
                    s = bs.inputs["Base Color"]; col, img = P._to255(s.default_value), P._find_image(s); metal = 0 if bs.inputs["Metallic"].is_linked else bs.inputs["Metallic"].default_value; em = bs.inputs["Emission Color"]
                    if bs.inputs["Emission Strength"].default_value > 0 and not em.is_linked and max(em.default_value[:3]) > .05: glow, col = min(5, bs.inputs["Emission Strength"].default_value), P._to255(em.default_value)
                if img is not None and not pictures: col, img = _mean(img), None
                for k, v in (colours or {}).items():
                    if k.lower() in old.name.lower(): col, img = v, None
                done[old.name] = mat(old.name + ".marker", col, kind=kind or ("metal" if metal > .5 else "paint"), glow=glow, image=img, stroke=stroke, vary=vary, grain=grain, edge=edge, seam=seam)
            o.data.materials[i] = done[old.name]
    return done


# ------------------------------------------------------------------ the marker
GLYPHS = {"A": "0,0 1.8,6 2.2,6 4,0|.4,2.1 3.6,2.4", "B": ".2,0 .3,6 2.8,5.6 2.9,3.8 .4,3.1 3.5,2.6 3.4,.4 .1,0", "C": "3.8,5.2 2,6 .3,4 .3,1.6 1.8,0 3.9,.8", "D": ".3,-.2 .4,6 3,5 3.8,2.8 2.8,.6 0,0", "E": "3.6,6 .3,5.8 .2,0 3.8,.2|.2,3 3,3.2", "F": ".3,-.4 .4,6 4,6.2|.3,3.1 3,3.4", "G": "3.8,5.2 2,6 .3,4 .3,1.6 1.8,0 3.7,.8 3.7,2.6 2.2,2.6", "H": ".3,0 .3,6|3.7,-.2 3.8,6.2|.3,3 3.8,3.2", "I": "1,0 1.2,6",
          "J": "3.2,6.1 3.1,1.4 1.8,-.1 .3,1.2", "K": ".3,-.2 .4,6.1|3.8,6 .5,2.7 4,-.1", "L": ".4,6.2 .3,.1 3.6,.2", "M": "0,0 .5,6 2.1,2.4 3.8,6.2 4.2,0", "N": ".2,0 .4,6 3.6,.1 3.8,6.3", "O": "2.4,6 .6,5 .1,2.6 1.4,.1 3.4,.8 3.9,3.4 2.9,5.7 1.7,6.1", "P": ".3,-.4 .4,6 3.4,5.7 3.6,3.8 .3,2.8", "Q": "2.4,6 .6,5 .1,2.6 1.4,.1 3.4,.8 3.9,3.4 2.9,5.7 1.7,6.1|2.4,1.6 4.3,-.6", "R": ".3,0 .4,6 3.4,5.6 3.3,3.9 .5,3 3.9,-.2", "S": "3.7,5.4 1.8,6.1 .5,4.8 1.4,3.4 3.3,2.6 3.4,.9 1.7,-.1 .1,.8",
          "T": "0,5.8 4.1,6.2|2.1,6 1.9,-.3", "U": ".3,6 .3,1.4 1.8,0 3.5,1.2 3.7,6.2", "V": "0,6.2 1.8,0 4,6.4", "W": "-.1,6.2 .9,0 2.1,4 3.2,-.1 4.4,6.3", "X": ".1,6.1 3.9,-.1|3.8,6.2 0,0", "Y": "0,6.2 2,3|4,6.3 1.6,-.3", "Z": ".2,5.9 3.9,6.1 .1,.1 4.1,.2",
          "0": "2.2,6 .5,4.8 .3,1.8 1.8,0 3.4,1.4 3.6,4.4 2,6.1", "1": ".6,4.9 1.9,6.2 1.8,-.1", "2": ".4,4.8 1.8,6.1 3.5,4.8 .1,.1 4,.2", "3": ".4,5.5 2.4,6.1 3.3,4.7 1.4,3.3 3.6,2 2.4,.1 .2,.6", "4": "2.8,-.2 2.9,6.2 .1,2.2 4.1,2.3", "5": "3.7,6.1 .8,5.9 .6,3.4 2.8,3.6 3.6,1.9 2.2,0 .2,.5", "6": "3.2,6.1 .9,3.8 .4,1.4 1.9,0 3.5,1.4 2.4,3 .7,2.1", "7": ".2,6 3.9,6.1 1.4,-.2", "8": "3.3,5 1.9,6.1 .8,4.8 3.4,1.8 2,0 .4,1.4 3.3,5", "9": "3.4,4 1.9,3.1 .5,4.4 1.9,6 3.5,4.6 2.9,-.2",
          "€": "3.9,5.4 2.2,6 .8,4 .8,1.8 2.2,0 3.9,.7|-.3,3.6 2.8,3.8|-.3,2.4 2.6,2.6", "!": "1.2,6.4 1,2|1,.4 1.05,0", "?": ".4,4.8 1.8,6.2 3.4,5 1.9,3 1.8,1.9|1.8,.4 1.85,0", ",": "1,.5 .4,-1", ".": "1,.3 1.1,0", ":": "1,4 1.05,3.6|1,.9 1.05,.5", "'": "1.2,6.3 .9,4.6", "-": ".5,3 3.4,3.2", "+": ".4,3 3.7,3.2|2,4.8 1.9,1.3", "/": ".3,-.4 3.8,6.4"}
ROUND, NARROW = set("OCSGDUBPRQJ2356890€?"), set("I!,.:'1")


def letters(words, size, seed=1):
    """Words as pulls of the hand on a flat page, middle at 0. size = height of a capital. Signs it doesn't know are left out."""
    r = random.Random(seed); u = size / 6; x = 0; out = []
    for ch in unicodedata.normalize("NFD", words.upper()):
        if ch == " ": x += 3.2; continue
        if ch in "\u0300\u0301" and out: g = 1.4 if ch == "\u0300" else 2.9; out.append([((x - 5.3 + g) * u, 8.4 * u), ((x - 5.3 + 4.3 - g) * u, 7.2 * u)]); continue      # à é: the accent is one more stroke
        if ch not in GLYPHS: continue
        k, dy, sl = r.uniform(.92, 1.1), r.uniform(-.35, .35), r.uniform(-.03, .10)
        for st in GLYPHS[ch].split("|"):
            p = [tuple(map(float, q.split(","))) for q in st.split()]
            if ch in ROUND and len(p) > 3: q = [p[0]] + p + [p[-1]]; p = [tuple(.5 * (2 * b[i] + (c[i] - a[i]) * v + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * v * v + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * v ** 3) for i in (0, 1)) for a, b, c, d in zip(q, q[1:], q[2:], q[3:]) for v in (0, .25, .5, .75)] + [p[-1]]
            out.append([((x + a * k + b * sl) * u, (b * k + dy) * u) for a, b in p])
        x += (2.6 if ch in NARROW else 5.3) * k
    return [[(a - x * u / 2, b) for a, b in l] for l in out]


def line(name, pts, r=None, m=None, shake=None, seed=0, parent=None):
    """One stroke with uneven pressure. It throws no shadow and doesn't show in reflections."""
    r = r or P.UNIT / 1100; shake = P.UNIT / 380 if shake is None else shake; m = m or flat("chalk", CHALK, .95); f = 4.5 / P.UNIT; pts = [Vector(p) for p in pts]; out = []
    for a, b in zip(pts, pts[1:]): k = max(2, min(14, int((b - a).length * f / .05))); out += [a.lerp(b, i / k) for i in range(k)]
    out.append(pts[-1]); cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", r, 1; s = cu.splines.new("POLY"); s.points.add(len(out) - 1); sd = P.hash_(name) % 91 + seed * 7.7
    for j, p in enumerate(out):
        q = p * f; s.points[j].co = (*(p + noise.noise_vector(q * 2.1 + Vector((sd, 0, 0))) * shake + noise.noise_vector(q * 9 + Vector((0, sd, 0))) * shake * .25), 1)
        s.points[j].radius = (.55 + .9 * abs(noise.noise(q * 3 + Vector((0, 0, sd))) + .3)) * min(1, .3 + min(j, len(out) - 1 - j) / 3)
    cu.materials.append(m); o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o


def note(at, words="", place=(0, 0), size=None, tilt=.05, arrow=True, more=(), start=0., end=None, pull=.5, parent=None, m=None):
    """A note that hangs from a point of the subject, always faces the camera, is written by the pen and trembles.
    at = the point. place = where the words go, seen from there. arrow = from the words to the point. more = extra strokes, lists of (x, y).
    start, end, pull = seconds. Call it after P.camera()."""
    sc = bpy.context.scene; size = size or P.UNIT / 28; e = bpy.data.objects.new("note", None); sc.collection.objects.link(e); e.location, e.parent = at, parent; q = e.constraints.new("COPY_ROTATION"); q.target = sc.camera
    c, s = math.cos(tilt), math.sin(tilt); (x, y) = place; st = [([(x + a * c - b * s, y + a * s + b * c) for a, b in l], size * .05) for l in letters(words, size, len(words))]
    if arrow and words:
        g = size * .55; w = max((abs(a - x) for l, _ in st for a, _b in l), default=0); a = (x - math.copysign(w * .4, x or 1) * (abs(x) > w * .5), y - g if y > 0 else y + size + g); b = (a[0] * .10, math.copysign(g * .5, a[1])); bow = .2 if a[0] > 0 else -.2
        k = ((a[0] + b[0]) / 2 - (b[1] - a[1]) * bow, (a[1] + b[1]) / 2 + (b[0] - a[0]) * bow); p = [tuple((1 - t) ** 2 * a[i] + 2 * t * (1 - t) * k[i] + t * t * b[i] for i in (0, 1)) for t in (0, .17, .33, .5, .67, .83, 1)]; st.append((p, size * .07)); d = math.atan2(b[1] - p[-2][1], b[0] - p[-2][0])
        st += [([b, (b[0] + size * .8 * math.cos(d + v), b[1] + size * .8 * math.sin(d + v))], size * .07) for v in (2.55, -2.5)]
    st += [(list(l), size * .07) for l in more]; ln = [sum(math.dist(a, b) for a, b in zip(l, l[1:])) for l, _ in st]; tot = sum(ln) or 1; go = 0; fps = sc.render.fps; out = []
    for i, ((l, r), n) in enumerate(zip(st, ln)):
        f0 = 1 + (start + pull * go / tot) * fps; go += n; f1 = 1 + (start + pull * go / tot) * fps; f2 = sc.frame_end + 1 if end is None else 1 + end * fps
        for k in range(3):                                # three drawings of the same stroke, shown in turn
            o = line(f"{words or 'mark'}.{i}.{k}", [(a, b, 0) for a, b in l], r, m, size * .06, k * 3 + i, e); out.append(o); o.data.bevel_factor_end = 1
            if start > 0 or sc.frame_end > 1:
                if start > 0:
                    for v, f in ((0, f0), (1, max(f1, f0 + .5))): o.data.bevel_factor_end = v; o.data.keyframe_insert("bevel_factor_end", frame=f)
                for f in range(1, sc.frame_end + 1, 2):
                    h = not (((f // 2) + i) % 3 == k and f0 <= f + 1 and f < f2); o.hide_render = o.hide_viewport = h; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
                for cv in P._curves(o):
                    for kp in cv.keyframe_points: kp.interpolation = "CONSTANT"
            else: o.hide_render = k > 0
    return out


def stray(objects=None, count=26, seed=3):
    """A few pale and black lines that follow the hard edges and miss them a little, like a sketch under the paint."""
    r = random.Random(seed); chalk, ink = flat("chalk", CHALK, .95), flat("inkline", INK); out = []; pool = []
    for o in [o for o in (objects or bpy.context.scene.objects) if o.type == "MESH" and o.data.attributes.get(POS)]:
        import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); w = P.world(o); hard = {e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .5}; bm.edges.ensure_lookup_table(); order = sorted(hard, key=lambda e: e.index); r.shuffle(order)
        for e in order[:120]:
            if e not in hard: continue
            path = [e.verts[0], e.verts[1]]; hard.discard(e); L = 0
            for _ in range(200):                          # walk on while the edge goes more or less straight
                v = path[-1]; d = (v.co - path[-2].co).normalized(); nx = [(d.dot((k.other_vert(v).co - v.co).normalized()), k.index, k) for k in v.link_edges if k in hard]
                if not nx or max(nx)[0] < .9: break
                k = max(nx)[2]; hard.discard(k); path.append(k.other_vert(v))
            p = [w @ v.co for v in path]; L = sum((a - b).length for a, b in zip(p, p[1:]))
            if L > P.UNIT * .07: pool.append((L, o, p, (w.to_3x3() @ path[0].normal).normalized()))
        bm.free()
    pool.sort(key=lambda q: -q[0]); pool = pool[:count * 3]; r.shuffle(pool); u = P.UNIT
    for i, (L, o, p, n) in enumerate(pool[:count]):
        d = (p[-1] - p[0]).normalized(); p[0] = p[0] - d * u * r.uniform(0, .012); p[-1] = p[-1] + d * u * r.uniform(0, .014); off = n * u * .003 + Vector([r.uniform(-1, 1) for _ in range(3)]) * u * .002; iv = P.world(o).inverted()
        l = line(f"stray{i}", [q + off for q in p], u * r.uniform(.0006, .0012), chalk if r.random() < .6 else ink, u * .0025, i); l.parent = o; l.matrix_parent_inverse = iv; out.append(l)
    return out


# ------------------------------------------------------------------ night
def night(at=(0, 0, 0), warm=(255, 138, 140), cold=(40, 90, 255), side=1, power=1.):
    """One pale warm lamp on the side people see, one cobalt from behind, one blue on the nose, the rest is dark. The warm one stays pale:
    a fully saturated lamp turns the pale edges its own colour and they vanish. side = -1 mirrors it. The subject looks towards +x."""
    u = P.UNIT / 4.5; k = u * u * power; o = {}
    for n, (x, y, z), c, e, s in (("key", (-.6, 4.6, 3.3), warm, 560, .45), ("rim", (-2.6, -4.2, 2.6), cold, 1250, 1.), ("nose", (3.6, -3.6, 2.2), (70, 90, 255), 420, .6), ("back", (-4., 2.6, 2.6), (255, 60, 150), 300, .7)):
        o[n] = P.lamp(n, (at[0] + x * u, at[1] + y * u * side, at[2] + z * u), c, e * k, s * u, at)
    P.ambient((30, 26, 62), .22); return o


def street(z=0., at=(0, 0), size=None, colour=(54, 48, 78), seed=1):
    """An uneven patch of ground that floats in the dark"""
    m = mat("street", colour, (20, 14, 40), (170, 150, 200), "plain", stroke=4., vary=.45, flecks=.06, edge=0, seam=6.); q = size or P.UNIT * .75; n, k = 90, 5; V = [(*at, z)]
    for j in range(1, k + 1):
        for i in range(n): a = math.tau * i / n; c, s = math.cos(a), math.sin(a); d = q * j / k * (1 + (j == k) * (.10 * noise.noise(Vector((c * 2, s * 2, seed))) + .05 * noise.noise(Vector((c * 9, s * 9, seed))))); V.append((at[0] + d * c, at[1] + d * s, z))
    F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n) for j in range(k - 1) for i in range(n)]
    me = bpy.data.meshes.new("street"); me.from_pydata(V, [], F); o = bpy.data.objects.new("street", me); bpy.context.scene.collection.objects.link(o); return P.give(o, m)


def smoke(at=(0, 0, 0)):
    """painted clouds in the dark behind, turned to the camera. Call it after P.camera()"""
    cam = bpy.context.scene.camera; u = P.UNIT / 4.5; d = Vector(at) - cam.location; h = Vector((d.x, d.y, 0)).normalized(); s = Vector((h.y, -h.x, 0)); out = []
    for i, (a, z, w, c, q) in enumerate(((-.35, 1.4, 3.2, (52, 50, 124), .5), (.30, 1., 3., (72, 48, 120), .4), (.05, 2.9, 4.4, (52, 50, 124), .4))):
        o = P.puff(Vector(at) + (h * 4.5 + s * a * 9 + Vector((0, 0, z))) * u, w * u, c, q, i, .9); o.rotation_euler = cam.rotation_euler; out.append(o)
    return out


def coat(): P.coat(4.2, .35, lens=.35, vignette=.55); bpy.context.scene.cycles.samples = 16
