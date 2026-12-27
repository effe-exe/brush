"""A flat picture in the marker look. The picture is painted again stroke by stroke, given depth, and lit in Blender through the same lens,
so the framing stays the same. The camera can move a little (about 10 degrees): what the picture doesn't show isn't there.

    import paint as P, marker as K, picture as F
    F.scene("photo.jpg", depth="depth.npy"); P.render("out", [1], preview=True)                          # a still
    p = F.scene("photo.jpg", depth="depth.npy", takes=3); F.play(p, words=[("guarda", (.5, .3), (-.3, .3))]); P.render("out")     # a clip

depth = any depth estimate, 0 far to 1 near, .npy or grey picture. Without one the picture becomes a flat painted sheet."""
import math, random, bpy
import numpy as np
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw, ImageFilter
import paint as P, marker as K
from paint import NT, lin


def _blur(a, r): return np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32)


def strokes(image, wide=1600, sizes=(44, 22, 11, 6), detail=1., seed=2, length=7.):
    """Paint the picture again: broad strokes first, fine ones only where they are still wrong. Strokes follow the shapes.
    Gives two pictures: the paint, and how each stroke tilts, so that the lamps break into patches."""
    im = image.convert("RGB"); W = wide; H = round(im.height * W / im.width); im = im.resize((W, H), Image.LANCZOS); src = np.asarray(im, np.float32); r = random.Random(seed)
    g = _blur(np.repeat(src.mean(2, keepdims=True), 3, 2), 3)[..., 0]; gy, gx = np.gradient(g); J = [_blur(np.repeat(np.clip(v * 4 + 128, 0, 255)[..., None], 3, 2), 9)[..., 0] - 128 for v in (gx * gx - gy * gy, 2 * gx * gy)]
    ang = .5 * np.arctan2(J[1], J[0]) + math.pi / 2; calm = np.hypot(*J) < 1.2; ang[calm] = -.35 + .25 * np.sin(np.mgrid[0:H, 0:W][1][calm] / W * 5)
    paint = Image.new("RGB", (W, H), tuple(int(v) for v in src.mean((0, 1)) * .5)); tilt = Image.new("RGB", (W, H), (128, 128, 128)); dp, dt = ImageDraw.Draw(paint), ImageDraw.Draw(tilt)
    for n, w in enumerate(sizes):
        ref = _blur(src, w * .35); now = np.asarray(paint, np.float32); err = np.abs(ref - now).sum(2); st = max(3, int(w * .75)); pts = [(x, y) for y in range(0, H, st) for x in range(0, W, st)]; r.shuffle(pts); limit = 0 if n == 0 else (38 + 8 * n) / detail
        err = _blur(np.repeat((err / 3)[..., None], 3, 2), w * .4)[..., 0] * 3
        for x, y in pts:
            if err[y, x] < limit: continue
            a = ang[y, x] + r.uniform(-.12, .12); L = w * length * r.uniform(.5, 1.) / 2; c = ref[y, x]; ends = []
            for s in (1, -1):                              # a stroke stops where the colour changes
                k = 0; b = a if s > 0 else a + math.pi; px, py = x, y
                while k < L:
                    px += 3 * math.cos(b); py += 3 * math.sin(b); k += 3
                    if not (0 <= px < W and 0 <= py < H) or np.abs(ref[int(py), int(px)] - c).sum() > 60: break
                ends.append((px, py, k))
            (ax, ay, _1), (bx, by, _2) = ends; q = w * r.uniform(.38, .6); nx, ny = -math.sin(a) * q, math.cos(a) * q; j = lambda: r.uniform(.55, 1.1); f = r.uniform(.86, 1.12)
            poly = [(bx + nx * j() * .6, by + ny * j() * .6), (x + nx * j(), y + ny * j()), (ax + nx * j() * .7, ay + ny * j() * .7), (ax - nx * j() * .5, ay - ny * j() * .5), (x - nx * j(), y - ny * j()), (bx - nx * j() * .7, by - ny * j() * .7)]
            dp.polygon(poly, fill=tuple(int(max(0, min(255, v * f))) for v in c)); dt.polygon(poly, fill=tuple(int(128 + 90 * r.uniform(-1, 1)) for _ in range(3)))
    return paint, tilt


def lines(image, size, reach=2.6, much=1., near=None):
    """black in the dark seams, pale on the bright edges: two masks from the picture itself"""
    g = np.asarray(image.convert("L").resize(size, Image.LANCZOS), np.float32); b = lambda r_: np.asarray(Image.fromarray(np.uint8(g)).filter(ImageFilter.GaussianBlur(r_)), np.float32); d = b(reach) - b(reach * 2.6); r = np.random.default_rng(1).normal(0, 1, (size[1] // 3 + 1, size[0] // 24 + 1)); br = np.asarray(Image.fromarray(np.uint8(np.clip(r * 50 + 128, 0, 255))).resize(size, Image.BICUBIC), np.float32) / 255
    act = lambda r_: np.asarray(Image.fromarray(np.uint8(np.clip(np.abs(d) * 6, 0, 255))).filter(ImageFilter.GaussianBlur(r_)), np.float32) / 6
    busy = 1 - np.clip((act(size[0] / 60) - 3.) / 5, 0, .85)                      # fur, grain and gravel are busy all over: only their strongest lines stay
    if near is not None: busy = busy * np.clip(near * 1.6 + .1, 0, 1)
    return np.clip((-d * busy - 7 + 6 * (br - .5)) / 5 * much, 0, 1), np.clip((d * busy - 9 + 10 * (br - .5)) / 6 * much, 0, 1)


def night(paint, dark, pale, keep=.62, near=None):
    """bring the paint into the night: shadows fall into violet, pale edges and black seams on top"""
    a = np.asarray(paint, np.float32) / 255; l = a.mean(2, keepdims=True); a = np.clip((a - l) * 1.25 + l, 0, 1) ** 1.35 * (keep + .5); v = np.array([.050, .024, .120]); k = np.clip(1 - l * 2.6, 0, 1); a = a * (1 - k * .8) + v * k * .8
    if near is not None:                                 # far things sink into the violet, so the subject stands alone
        f = (1 - near[..., None]) * .86; a = a * (1 - f) + (a.mean(2, keepdims=True) * .30 * np.array([.55, .45, 1.3]) + v * .5) * f
    a = a * (1 - dark[..., None] * .9) + np.array([.02, .018, .05]) * dark[..., None] * .9; e = np.clip(a * 1.2 + .42, 0, 1); a = a * (1 - pale[..., None] * .75) + e * pale[..., None] * .75; return np.clip(a, 0, 1)


def _image(name, a, data=False):
    h, w = a.shape[:2]; i = bpy.data.images.new(name, w, h, alpha=False, float_buffer=False)
    if data: i.colorspace_settings.name = "Non-Color"
    i.pixels.foreach_set(np.dstack([a, np.ones((h, w))])[::-1].astype(np.float32).ravel()); i.pack(); return i


def trace(image, near, count=90, wide=700, seed=4):
    """the main lines of a picture as paths, [(x, y)] from 0 to 1: the scribbles follow them"""
    H = round(image.height * wide / image.width); g = np.asarray(image.convert("L").resize((wide, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3)), np.float32); gy, gx = np.gradient(g); mag = np.hypot(gx, gy)
    nr = np.ones((H, wide), np.float32) if near is None else np.asarray(Image.fromarray(near.astype(np.float32)).resize((wide, H), Image.BILINEAR)); w = mag * np.clip(nr * 1.4 - .3, 0, 1); used = np.zeros((H, wide), bool); lo = np.percentile(w, 80); out = []; order = np.argsort(-w.ravel())[:H * wide // 8]
    for q in order[::7]:
        y, x = divmod(int(q), wide)
        if used[y, x] or w[y, x] < lo: continue
        half = []
        for sg in (1, -1):
            px, py, p, d = float(x), float(y), [], None
            for _ in range(130):
                iy, ix = int(py), int(px)
                if not (3 < iy < H - 4 and 3 < ix < wide - 4) or w[iy, ix] < lo * .7 or (used[iy, ix] and len(p) > 2): break
                tx, ty = -gy[iy, ix], gx[iy, ix]; n = math.hypot(tx, ty) + 1e-6; tx, ty = tx / n * sg, ty / n * sg
                if d and d[0] * tx + d[1] * ty < 0: tx, ty = -tx, -ty
                if d and d[0] * tx + d[1] * ty < .72: break
                d = (tx, ty); p.append((px, py)); px += tx * 4; py += ty * 4
            half.append(p)
        p = half[1][::-1] + half[0][1:]
        for a, b in p: used[max(0, int(b) - 7):int(b) + 8, max(0, int(a) - 7):int(a) + 8] = True
        if len(p) > 14: out.append([(a / wide, b / H) for a, b in p])
        if len(out) >= count: break
    return out


def scene(path, depth=None, fov=38., deep=.55, size=None, detail=1., wide=1600, own=.42, lamps=1., focus=(12, 38), keep=(), takes=1, pad=.14):
    """Builds everything. deep = how much depth (0 flat, 1 strong). own = how much of the picture's own light stays. size = pixels of the render, default the picture's shape.
    focus = (far, near) in percent of the picture: what is farther sinks into the night, what is nearer keeps its colour.
    keep = [(x, y, radius)] from 0 to 1, left to right and top to bottom: parts of the subject that the depth estimate missed (an ear, a handle).
    takes = how many times the picture is painted, 3 for a clip: the strokes change while it moves. pad = mirrored border, so the camera can move."""
    raw = Image.open(path).convert("RGB"); asp = raw.height / raw.width; g = 1 + 2 * pad; P.UNIT = 4.5; sc = P.start(24, 1 / 24, size or (1080, round(1080 * asp / 2) * 2))
    a = np.asarray(raw); a = np.pad(a, ((round(raw.height * pad),) * 2, (round(raw.width * pad),) * 2, (0, 0)), "reflect"); im = Image.fromarray(a); wide = round(wide * g); high = round(im.height * wide / im.width)
    if depth is None: d = np.zeros((64, 64), np.float32); near = None
    else:
        d = np.load(depth).astype(np.float32) if str(depth).endswith(".npy") else np.asarray(Image.open(depth).convert("L"), np.float32) / 255
        lo, hi = np.percentile(d, (focus[0], focus[1])); d = np.pad(d, ((round(d.shape[0] * pad),) * 2, (round(d.shape[1] * pad),) * 2), "reflect"); s_ = np.asarray(Image.fromarray(d).resize((wide, high), Image.BICUBIC)); k = np.clip((s_ - lo) / max(hi - lo, 1e-3), 0, 1); near = k * k * (3 - 2 * k)
        for u, v, q in keep: yy, xx = np.mgrid[0:high, 0:wide]; near = np.maximum(near, np.clip(1.6 - 1.6 * np.hypot(xx - (u + pad) / g * wide, yy - (v + pad) / g * high) / (q * wide / g), 0, 1))
    dark, pale = lines(im, (wide, high), near=near); paints = []; tilt = None
    for n in range(takes):
        pt, tl = strokes(im, wide, detail=detail, seed=2 + n * 9); tilt = tl if tilt is None else tilt; paints.append(_image(f"paint{n}", night(pt, dark, pale, near=near)))
    nu, nv = 360, round(360 * asp); d = np.clip(np.asarray(Image.fromarray(d).resize((nu + 1, nv + 1), Image.BICUBIC)), 0, 1); D = 6.; t = math.tan(math.radians(fov) / 2)
    def at(u, v, lift=0.):                                # a point of the picture (0 to 1, from the top left) in the scene
        i, j = min(nu, max(0, round((u + pad) / g * nu))), min(nv, max(0, round((v + pad) / g * nv))); z = D / (1 + deep * (d[j, i] - .5)) * (1 - lift); return Vector(((u * 2 - 1) * t * z, z - D, (1 - v * 2) * t * asp * z))
    V = []; UV = []
    for j in range(nv + 1):
        for i in range(nu + 1): z = D / (1 + deep * (d[j, i] - .5)); u, v = i / nu, 1 - j / nv; V.append(((u * 2 - 1) * g * t * z, z - D, (v * 2 - 1) * g * t * asp * z)); UV.append((u, v))      # every point stays on the line of sight: seen from the lens nothing moves
    F = [(j * (nu + 1) + i, (j + 1) * (nu + 1) + i, (j + 1) * (nu + 1) + i + 1, j * (nu + 1) + i + 1) for j in range(nv) for i in range(nu)]
    me = bpy.data.meshes.new("picture"); me.from_pydata(V, [], F); uv = me.uv_layers.new(name="uv"); idx = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", idx); uv.data.foreach_set("uv", np.array(UV, np.float32)[idx].ravel()); me.shade_smooth(); o = bpy.data.objects.new("picture", me); sc.collection.objects.link(o)
    m = bpy.data.materials.new("picture"); m.use_nodes = True; n = NT(m.node_tree); m.node_tree.nodes.clear(); tc = n.n("ShaderNodeTexImage"); tc.image = paints[0]; tt = n.n("ShaderNodeTexImage"); tt.image = _image("tilt", np.asarray(tilt, np.float32) / 255, True)
    nn = n.v("NORMALIZE", n.v("ADD", n.n("ShaderNodeNewGeometry").outputs["Normal"], n.v("SCALE", n.v("SUBTRACT", tt.outputs[0], (.5, .5, .5)), scale=1.1)))
    p = n.n("ShaderNodeBsdfPrincipled"); n.put(tc.outputs[0], p.inputs["Base Color"]); n.put(nn, p.inputs["Normal"]); p.inputs["Metallic"].default_value, p.inputs["Roughness"].default_value = .30, .42; n.put(tc.outputs[0], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = own; n.put(p.outputs[0], n.n("ShaderNodeOutputMaterial").inputs[0]); me.materials.append(m)
    P.camera((0, -D, 0), (0, 0, 0), 12 / t); c = sc.camera.data; c.sensor_fit, c.sensor_width = "HORIZONTAL", 24
    for q, l, co, e, s in (("key", (4.2, -3.2, 2.6), (255, 138, 140), 300, .6), ("cold", (-4.6, -1.8, 1.2), (50, 96, 255), 620, .8), ("top", (-1., -2.4, 4.4), (120, 110, 255), 160, .8)): P.lamp(q, l, co, e * lamps, s, (0, 0, 0))
    P.ambient((30, 26, 62), .3); K.coat()
    if near is None: box = (.2, .2, .8, .8)
    else:
        q = near[round(high * pad / g):round(high * (1 + pad) / g), round(wide * pad / g):round(wide * (1 + pad) / g)]; ys, xs = np.nonzero(q > .8); box = tuple(float(np.percentile(a_, p_)) / b_ for a_, p_, b_ in ((xs, 8, q.shape[1]), (ys, 8, q.shape[0]), (xs, 92, q.shape[1]), (ys, 92, q.shape[0])))
    nr = None if near is None else near[round(high * pad / g):round(high * (1 + pad) / g), round(wide * pad / g):round(wide * (1 + pad) / g)]
    return dict(object=o, at=at, paints=paints, node=tc, box=box, lines=trace(raw, nr), D=D, lens=c.lens)


def play(pic, seconds=6., words=(), details=None, swing=9., on=1.9, amount=.8, fps=12, seed=2):
    """The same sequence as alive.play, inside what one picture allows: two close-ups, dark, lights on, then the camera swings `swing` degrees each way.
    words = [(text, (x, y) of the thing, (dx, dy) of the words from it, in parts of the picture's width)]. details = [(x, y)] for the close-ups."""
    import alive as A
    sc = bpy.context.scene; cam = sc.camera; at, box, D = pic["at"], pic["box"], pic["D"]; sc.render.fps = 24; sc.frame_end = int(seconds * 24); x0, y0, x1, y1 = box; mid = ((x0 + x1) / 2, (y0 + y1) / 2); C = at(*mid, .02); W = (at(x1, mid[1]) - at(x0, mid[1])).length; H = (at(mid[0], y0) - at(mid[0], y1)).length
    ln = [(None, [at(a, b, .012) for a, b in l], Vector((0, -1, 0))) for l in pic["lines"]]; s = A.Layer([pic["object"]], amount, fps, seed, lines=ln, centre=C, size=(W, W * .55, H)); s.spark(at(*mid, .10), on, size=max(W, H) * .55, count=16); span = (at(1, .5) - at(0, .5)).length
    for i, (w, p, q) in enumerate(words): s.word(at(*p, .10), w, (q[0] * span, q[1] * span), on + .35 + .4 * i, 99, size=span / 24, arrow=i == len(words) - 1)
    cut = on - .28; s.level = lambda t: .6 if t < cut else 0. if t < on else 1.4 - .4 * A.ease((t - on) / 1.2); details = details or [(x0 + (x1 - x0) * .35, y0 + (y1 - y0) * .35), (x0 + (x1 - x0) * .65, y0 + (y1 - y0) * .62)]; full = {o: o.data.energy for o in sc.objects if o.type == "LIGHT"}; own = [n for n in pic["object"].data.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED"][0].inputs["Emission Strength"]; e0 = own.default_value; home = Vector((0, -D, 0))
    def put(loc, look): cam.location = loc; cam.rotation_euler = (look - loc).to_track_quat("-Z", "Y").to_euler(); cam.data.dof.focus_distance = (look - loc).length
    def pose(scene, *_):
        t = (scene.frame_current - 1) / 24; t = math.floor(t * fps) / fps; k = round(t * fps)
        if t < cut: i = min(len(details) - 1, int(t / cut * len(details))); q = t / cut * len(details) - i; p = at(*details[i]); loc = p + (home - p) * (.50 - .06 * q); loc.x += (.16 - .32 * q) * (1 if i % 2 else -1); put(loc, p)
        else: q = max(0., (t - on) / (seconds - on)); a = math.radians(swing * math.sin(q * math.tau * .9 - .9) * min(1, .55 + q)); b = math.radians(swing * .35 * math.sin(q * math.tau * .7)); R = Matrix.Rotation(a, 3, "Z") @ Matrix.Rotation(b, 3, "X"); put(C + R @ (home - C) * (.94 + .06 * A.ease(q)), C + R @ (Vector() - C))
        f = .6 if t < cut else .05 if t < on else 1.5 if t < on + .09 else .4 if t < on + .17 else 1.
        for o, e in full.items(): o.data.energy = e * f
        own.default_value = e0 * (.8 if t < cut else min(1.3, f)); pic["node"].image = pic["paints"][(k // 3) % len(pic["paints"])]; s.draw(t)
    bpy.app.handlers.frame_change_pre.append(pose); pose(sc); return s
