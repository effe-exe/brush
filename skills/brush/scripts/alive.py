"""What moves on top of the paint: white scribbles that live around the subject in 3D, brush strokes that change as the view turns,
and a ready sequence (close-ups, dark, lights on, the camera goes round). For models and for photos.

    import alive as A
    s = A.Layer(objects); s.word((0, 0, 1), "guarda", (-.4, .5), 1., 3.); A.play(s)      # then P.render("out", range(1, end + 1))

Everything is posed from the clock, so frames can be rendered in any order and by several processes at once."""
import bpy, math, random
from mathutils import Vector, noise
import paint as P, marker as K
from paint import POS

TAU = math.tau
ease = lambda x: (lambda x: x * x * (3 - 2 * x))(max(0., min(1., x)))


def edges(objects, least=.05, most=400, seed=3):
    """long hard edges of the subject: [(object, points, normal)], in the object's own space"""
    import bmesh
    r = random.Random(seed); pool = []
    for o in [o for o in objects if o.type == "MESH" and o.visible_get() and len(o.data.polygons) < 60000]:
        w = o.matrix_world; bm = bmesh.new(); bm.from_mesh(o.data); bm.edges.ensure_lookup_table(); hard = {e.index for e in bm.edges if len(e.link_faces) != 2 or e.calc_face_angle(0) > .45}; order = sorted(hard); r.shuffle(order)
        for i in order[:90]:
            if i not in hard: continue
            hard.discard(i); path = list(bm.edges[i].verts)
            for _ in range(120):
                v = path[-1]; d = (v.co - path[-2].co).normalized(); nx = [(d.dot((k.other_vert(v).co - v.co).normalized()), k.index) for k in v.link_edges if k.index in hard]
                if not nx or max(nx)[0] < .80: break
                k = max(nx)[1]; hard.discard(k); path.append(bm.edges[k].other_vert(v))
            L = sum(((w @ a.co) - (w @ b.co)).length for a, b in zip(path, path[1:]))
            if L > P.UNIT * least: pool.append((L, o, [v.co.copy() for v in path], sum((v.normal for v in path), Vector()).normalized()))
        bm.free()
    pool.sort(key=lambda q: -q[0]); return [q[1:] for q in pool[:most]]


class Layer:
    """The scribbles. amount = how many (1 is lively, .4 quiet). fps = drawings a second. follow = the object that carries the subject, if it moves.
    lines = your own [(object or None, points, normal)] to trace instead of the hard edges. centre and size = the space they fill."""
    def __init__(s, objects=None, amount=1., fps=12, seed=1, follow=None, lines=None, centre=None, size=None, chalk=None, thick=1.):
        s.fps, s.seed, s.follow, s.amount, s.thick = fps, seed, follow, amount, thick; s.words, s.points, s.level = [], [], lambda t: 1.; bpy.context.view_layer.update()
        obs = [o for o in (objects or bpy.context.scene.objects) if o.type == "MESH" and o.visible_get()]
        if centre is None:
            q = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]; lo, hi = (Vector([f(v[i] for v in q) for i in range(3)]) for f in (min, max)); centre, size = (lo + hi) / 2, hi - lo
        s.c, s.size = Vector(centre), Vector(size); s.home = follow.matrix_world.inverted() if follow else None; s.lines = edges(obs) if lines is None else lines
        cu = bpy.data.curves.new("scribbles", "CURVE"); cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 1., 1; cu.use_fill_caps = True; cu.materials.append(chalk or K.flat("chalk", K.CHALK, .95)); s.cu = cu
        s.o = bpy.data.objects.new("scribbles", cu); bpy.context.scene.collection.objects.link(s.o); s.o.visible_shadow = s.o.visible_diffuse = s.o.visible_glossy = False

    # ---- one pull of the pen
    def pull(s, pts, r, sd, a=0., b=1., shake=1.):
        """points in the world, r = half its width. a, b = the part that is drawn, 0 to 1. sd changes the hand"""
        if b - a < .02 or len(pts) < 2: return
        u = P.UNIT; d = [0.]
        for p, q in zip(pts, pts[1:]): d.append(d[-1] + (q - p).length)
        T = d[-1]
        if T < 1e-6: return
        n = max(4, min(300, int(T / u * 75 * (b - a)) + 3)); out = []; j = 0
        for i in range(n + 1):
            x = (a + (b - a) * i / n) * T
            while j < len(d) - 2 and d[j + 1] < x: j += 1
            out.append(pts[j].lerp(pts[j + 1], (x - d[j]) / max(1e-9, d[j + 1] - d[j])))
        sp = s.cu.splines.new("POLY"); sp.points.add(len(out) - 1); f = 4.5 / u; k = u / 380 * shake; z = sd * 7.31 % 97
        for i, p in enumerate(out):
            q = p * f; g = p + noise.noise_vector(q * 2.1 + Vector((z, 0, 0))) * k + noise.noise_vector(q * 9 + Vector((0, z, 0))) * k * .3
            sp.points[i].co = (*g, 1); sp.points[i].radius = r * s.thick * (.55 + .9 * abs(noise.noise(q * 3 + Vector((0, 0, z))) + .3)) * min(1, .25 + min(i, len(out) - 1 - i) / 3)

    # ---- things to ask for
    def word(s, at, words, place=(0, 0), start=0., end=99., size=None, tilt=.05, arrow=True, pull=.5, parent=None):
        """a note written by the pen. at = a point of the subject (in parent's space), place = where the words go, seen from there"""
        size = size or P.UNIT / 26; c, n = math.cos(tilt), math.sin(tilt); (x, y) = place; st = [([(x + a * c - b * n, y + a * n + b * c) for a, b in l], size * .05) for l in K.letters(words, size, len(words))]
        if arrow:
            g = size * .5; p0 = (x * .8, y - g if y > 0 else y + size + g); p2 = (p0[0] * .08, math.copysign(g * .5, p0[1])); bow = .2 if p0[0] > 0 else -.2; m = ((p0[0] + p2[0]) / 2 - (p2[1] - p0[1]) * bow, (p0[1] + p2[1]) / 2 + (p2[0] - p0[0]) * bow)
            p = [tuple((1 - t) ** 2 * p0[i] + 2 * t * (1 - t) * m[i] + t * t * p2[i] for i in (0, 1)) for t in (0, .17, .33, .5, .67, .83, 1)]; d = math.atan2(p2[1] - p[-2][1], p2[0] - p[-2][0]); st.append((p, size * .055)); st += [([p2, (p2[0] + size * .7 * math.cos(d + v), p2[1] + size * .7 * math.sin(d + v))], size * .055) for v in (2.55, -2.5)]
        s.words.append((Vector(at), st, start, end, pull, parent)); return s

    def spark(s, at, start, end=None, size=None, parent=None, count=9):
        """a burst of short strokes around a point: a light that comes on, something that lands. With an end, it keeps crackling"""
        s.points.append((Vector(at), start, end, size or P.UNIT / 9, parent, count)); return s

    # ---- one drawing
    def draw(s, t):
        k = int(round(t * s.fps)); s.cu.splines.clear(); cam = bpy.context.scene.camera; bpy.context.view_layer.update(); M = cam.matrix_world.to_3x3(); X, Y, Z = (M.col[i].normalized() for i in range(3)); eye = cam.matrix_world.translation; u = P.UNIT
        lv = max(0., s.level(t)) * s.amount; mv = s.follow.matrix_world @ s.home if s.follow else None; go = (lambda p: mv @ p) if mv else (lambda p: p); C = go(s.c); S = s.size; far = (eye - C).length; fine = min(1., max(.35, far / u / 1.1))                     # close to the lens the pen gets thinner
        # 1. lines that follow the shape and miss it a little; each lives about a second, then another one is drawn somewhere else
        for i in range(int(24 * lv) if s.lines else 0):
            r = random.Random(f"{s.seed}.e.{i}"); per = r.randint(8, 15); ph = r.randint(0, 99); ep, age = divmod(k + ph, per); r = random.Random(f"{s.seed}.e.{i}.{ep}"); best = None
            for _ in range(8):
                o, pts, n = r.choice(s.lines); w = o.matrix_world if o else None; p = w @ pts[len(pts) // 2] if w else pts[len(pts) // 2]; nn = (w.to_3x3() @ n).normalized() if w else n; f = nn.dot((eye - p).normalized())
                if best is None or f > best[0]: best = (f, w, pts, nn)
                if f > .3: break
            f, w, pts, nn = best; q = [w @ p for p in pts] if w else list(pts); d0, d1 = (q[1] - q[0]).normalized(), (q[-1] - q[-2]).normalized(); q[0] = q[0] - d0 * u * r.uniform(0, .035); q[-1] = q[-1] + d1 * u * r.uniform(0, .045); off = nn * u * r.uniform(.010, .045) + (X * r.uniform(-1, 1) + Y * r.uniform(-1, 1)) * u * .008; x = age / per
            for rep in range(1 + (r.random() < .35)): s.pull([p + off * (1 + rep * .9) for p in q], u * r.uniform(.0013, .0028) * fine, i * 3 + ep * 5 + k // 2 + rep, ease((x - .72) / .28), ease(x / .3), 1.6)
        # 2. long loose curls that travel round the subject, in front and behind
        for i in range(int(3.4 * lv)):
            r = random.Random(f"{s.seed}.o.{i}"); per = r.uniform(2.4, 3.8); q = t / per + r.random(); ep, x = int(q), q % 1; r = random.Random(f"{s.seed}.o.{i}.{ep}"); a0, way, tall = r.uniform(0, TAU), r.choice((-1, 1)), r.choice((r.uniform(-.42, -.25), r.uniform(.28, .5), r.uniform(.28, .5))); cu_, n_ = r.uniform(.12, .22), r.uniform(11, 18); sweep = r.uniform(2.2, 3.6); reach = r.uniform(1.08, 1.3); pts = []
            for j in range(260):
                v = j / 259; a = a0 + way * sweep * v; h = TAU * n_ * v; g = cu_ * math.sin(math.pi * v) ** .6 * (.55 + .45 * math.sin(v * 9 + i)); R = Vector((math.cos(a) * (S.x / 2 * reach + u * .05), math.sin(a) * (S.y / 2 * reach + u * .05), S.z * (tall + .22 * math.sin(v * 4 + i)))); out = Vector((math.cos(a), math.sin(a), 0)); pts.append(go(s.c + R + (out * math.cos(h) * .5 + Vector((-out.y, out.x, 0)) * math.cos(h) * .9 + Vector((0, 0, 1)) * math.sin(h)) * g * u * .55))
            s.pull(pts, u * .0025 * fine, i * 11 + ep + k // 2, ease((x - .45) / .55), ease(x / .6), 1.5)
        # 3. small signs that pop up near it: crosses, stars, rings, zigzags
        for i in range(int(14 * lv)):
            r = random.Random(f"{s.seed}.m.{i}"); per = r.randint(9, 16); ph = r.randint(0, 99); ep, age = divmod(k + ph, per); x = age / per; r = random.Random(f"{s.seed}.m.{i}.{ep}")
            if r.random() < .3: continue
            a = r.uniform(0, TAU); c = go(s.c + Vector((math.cos(a) * S.x * r.uniform(.42, .72), math.sin(a) * S.y * r.uniform(.45, .85), S.z * r.uniform(-.1, .75)))) + Vector((0, 0, x * u * .03)); z = u * r.uniform(.026, .058) * fine; b = r.uniform(0, 1); kind = r.choice("x+*oz"); at = lambda g, l: c + (X * math.cos(g) + Y * math.sin(g)) * z * l; A, B = ease((x - .7) / .3), ease(x / .25); w = u * .0026 * fine; sd = i * 5 + ep + k // 2
            if kind in "x+": [s.pull([at(b + g, 1), at(b + g + math.pi, 1)], w, sd + g, A, B) for g in (0, math.pi / 2)]
            elif kind == "*": [s.pull([at(b + g * TAU / 5, .45), at(b + g * TAU / 5, 1.3)], w, sd + g, A, B) for g in range(5)]
            elif kind == "o": s.pull([at(b + g / 14 * TAU * 1.08, .8) for g in range(15)], w, sd, A, B)
            else: s.pull([c + X * z * (g - 2) * .8 + Y * z * (.7 if g % 2 else -.5) for g in range(5)], w, sd, A, B)
        # 4. bursts
        for i, (p, t0, t1, z, par, cnt) in enumerate(s.points):
            if t < t0 or (t1 is not None and t >= t1): continue
            c = (par.matrix_world @ p if par else go(p)) + Z * u * .02; life = .42; m = int((t - t0) / life); x = ((t - t0) % life) / life
            if t1 is None and m: continue
            r = random.Random(f"{s.seed}.s.{i}.{m}"); n = cnt if not m else max(4, cnt // 2)
            for j in range(n): a = TAU * (j + r.uniform(.1, .9)) / n; l0, l1 = r.uniform(.45, .6), r.uniform(.75, 1.25); s.pull([c + (X * math.cos(a) + Y * math.sin(a)) * z * l for l in (l0, (l0 + l1) / 2, l1)], u * .0034 * fine, j + k // 2, ease((x - .4) / .6), ease(x / .3 + .25))
        # 5. words
        for p, st, t0, t1, pl, par in s.words:
            if not t0 <= t < t1: continue
            c = par.matrix_world @ p if par else go(p); tot = sum(math.dist(a, b) for l, _ in st for a, b in zip(l, l[1:])); done = (t - t0 + .5 / s.fps) / pl * tot
            for i, (l, w) in enumerate(st):
                n = sum(math.dist(a, b) for a, b in zip(l, l[1:])); f = min(1., done / max(n, 1e-6)); done -= n; s.pull([c + X * a + Y * b for a, b in l], w, i + (k + i) % 3 * 17, 0, f)
                if done <= 0: break


# ------------------------------------------------------------------ strokes that change with the view
def repaint(t, fps=12, about=(0, 0, 0), turn=9., boil=3):
    """The broad strokes are laid again every `turn` degrees of view, the fine ones every `boil` drawings. Works on materials made by marker.py."""
    d = bpy.context.scene.camera.matrix_world.translation - Vector(about); a = math.floor(math.degrees(math.atan2(d.y, d.x)) / turn); b = math.floor(math.degrees(math.atan2(d.z, math.hypot(d.x, d.y))) / turn); k = int(round(t * fps))
    for m in bpy.data.materials:
        if not m.node_tree: continue
        for n in m.node_tree.nodes:
            w = n.get("strokes")
            if w is None: continue
            r = random.Random(f"{a}.{b}" if n["broad"] else f"{a}.{b}.{k // boil}"); n.inputs["Location"].default_value = [w * (n["seed"] * 2.4 + r.uniform(0, 40)) for _ in range(3)]


# ------------------------------------------------------------------ the sequence
def play(layer, seconds=6., details=None, start=-35., end=75., height=.16, lens=None, distance=None, on=1.9, lamps=None):
    """Two close-ups, dark, the lights snap on with a burst of scribbles, then the camera goes round.
    details = [(point, side)] for the close-ups. start, end = degrees of the turn, 0 = seen from +X. distance: left out, the subject fills the frame. Sets a handler: every frame you render is posed from its number."""
    sc = bpy.context.scene; cam = sc.camera; u = P.UNIT; C = layer.c; S = layer.size; fps = sc.render.fps; full = {o: o.data.energy for o in (lamps or [o for o in sc.objects if o.type == "LIGHT"])}; sc.frame_end = int(seconds * fps); lens = lens or cam.data.lens
    if distance is None:      # room above for the words, and the nearest corner stays inside
        w, h = sc.render.resolution_x, sc.render.resolution_y; k = 36 / lens / 2 / max(w, h); flat = math.hypot(S.x, S.y); distance = (max(S.z / 2 / (k * h * .64), flat * .46 / (k * w * .9)) + flat * .25) / u
    details = details or [(C + Vector((S.x * .36, S.y * .25, S.z * .05)), start), (C + Vector((S.x * .1, S.y * .3, S.z * .32)), start + 45)]; cut = on - .28; layer.level = lambda t: .35 if t < cut else 0. if t < on else 1.35 - .45 * ease((t - on) / 1.2)
    if not layer.points: layer.spark(C + Vector((0, 0, S.z * .1)), on, size=max(S) * .42, count=16)
    def aim(loc, at, f): cam.location = loc; cam.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = f; cam.data.dof.focus_distance = (Vector(at) - Vector(loc)).length
    def pose(scene, *_):
        t = (scene.frame_current - 1) / fps
        if t < cut: i = min(len(details) - 1, int(t / cut * len(details))); q = t / cut * len(details) - i; p, a = details[i]; a = math.radians(a + 7 * q); aim(Vector(p) + Vector((math.cos(a), math.sin(a), .28)) * u * (.62 - .08 * q), p, lens * 1.1)
        else: x = max(0., (t - on) / (seconds - on)); q = ease(x) * .6 + x * .4; a = math.radians(start + (end - start) * q); aim(C + Vector((math.cos(a), math.sin(a), height + .10 * q)) * u * distance, C, lens)
        f = .5 if t < cut else .06 if t < on else 1.5 if t < on + .09 else .4 if t < on + .17 else 1.
        for o, e in full.items(): o.data.energy = e * f
        d = math.floor(t * layer.fps) / layer.fps; repaint(d, layer.fps, C); layer.draw(d)
    bpy.app.handlers.frame_change_pre.append(pose); pose(sc); return pose
