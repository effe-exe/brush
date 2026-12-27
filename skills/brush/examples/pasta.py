"""Three pieces of pasta with a character each, in the printed look. python pasta.py out [--final] [--only=aldente|scotta|girella] [frame ...]"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import math, bpy, paint as P
from mathutils import Vector
P.UNIT = 2.; P.start(12, 6, (1080, 1350)); import shapes as S, ink as I
pi = math.pi; I.paper(); only = next((a[7:] for a in sys.argv if a.startswith("--only=")), None)
YEL, ORA, PINK, VIO, RED, LIME, CREAM = (255, 200, 62), (255, 140, 52), (255, 176, 190), (97, 83, 204), (236, 70, 52), (196, 240, 30), (248, 241, 226)
penm, fc, fr, fv, fl, fp = I.flat("pen", I.INK), I.flat("f cream", CREAM), I.flat("f red", RED), I.flat("f violet", VIO), I.flat("f lime", LIME), I.flat("f pink", PINK)
def circle(r, n=30, k=1.): return [(r * math.cos(2 * pi * i / n), r * k * math.sin(2 * pi * i / n)) for i in range(n)]
def disc(name, pts, at, mat, up, parent):                         # a flat drawing laid on any surface: at(x, y, up) -> point
    n = len(pts); f = lambda u, v: at(*[c * v for c in _on(pts, u)], up)
    S.sheet(name, f, None, n, 6, parent=parent).data.materials.append(mat)
def _on(p, u): k = (u % 1) * len(p); i = int(k); f = k - i; a, b = p[i % len(p)], p[(i + 1) % len(p)]; return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
def eye(name, at, r, parent, look=(0, 0), lid=0., skin=None, spiral=False):
    disc(name, circle(r, k=1.08), at, fc, .016, parent); I.pen(name + "o", [at(x, y, .022) for x, y in circle(r, k=1.08)], .011, closed=True, parent=parent, shake=.007)
    if spiral: I.pen(name + "s", [at(r * .82 * (i / 34) * math.cos(i * .46), r * .82 * (i / 34) * math.sin(i * .46), .026) for i in range(35)], .012, parent=parent, shake=.004); return
    disc(name + "i", [(x + look[0] * r, y + look[1] * r) for x, y in circle(r * .40)], at, penm, .024, parent)
    if lid: disc(name + "l", [(r * 1.02 * math.cos(t), r * 1.1 * max(1 - 2 * lid, math.sin(t))) for t in [2 * pi * i / 40 for i in range(40)]], at, skin, .030, parent); I.pen(name + "f", [at(r * (i / 6 - 1), r * 1.1 * (1 - 2 * lid), .036) for i in range(13)], .013, parent=parent, shake=.007)


def aldente(loc, turn):
    """a rigatone with very good teeth"""
    g = S.empty("aldente", loc); g.rotation_euler = turn; m = I.mat("semola", YEL, 15, "round"); inn = I.mat("inside", ORA, 15, "round", shine=0); R, H, n = .52, .86, 144
    rad = lambda a, z: R + .016 * math.cos(a * 18 + z * .5) + .02 * math.sin(z * 2.2)
    tube = S.sheet("rigatone", lambda u, v: _ring(u, v, rad, H), m, n, 44, parent=g); hole = S.lathe("hole", [(.375, -H * .9), (.375, H * .9)], inn, parent=g, n=48)
    plain = S.sheet("plain", lambda u, v: _ring(u, v, lambda a, z: R + .012 + .02 * math.sin(z * 2.2), H), m, 72, 44, parent=g); I.outline([plain], parent=g, name="ra"); bpy.data.objects.remove(plain); on = lambda a0, z0: (lambda x, y, up: (lambda a, z: ((rad(a - pi / 2, z) * 0 + R + .026 + up) * math.sin(a), -(R + .026 + up) * math.cos(a), z))(a0 + x / R, z0 + y))
    for i in range(18): a = 2 * pi * (i + .5) / 18; I.pen(f"ridge{i}", [((rad(a - .5 * z / 18, z) + .006) * math.cos(a - .5 * z / 18), (rad(a - .5 * z / 18, z) + .006) * math.sin(a - .5 * z / 18), z) for z in [-H * .9 + .1 * j * H * 1.8 / 1.0 for j in range(11)]], .008, parent=g, shake=.006)
    for z in (H, -H): I.pen(f"rim{z}", [(R * math.cos(2 * pi * i / 40), R * math.sin(2 * pi * i / 40), z) for i in range(40)], .012, closed=True, parent=g); I.pen(f"rin{z}", [(.38 * math.cos(2 * pi * i / 40), .38 * math.sin(2 * pi * i / 40), z) for i in range(40)], .009, closed=True, parent=g)
    for s in (-1, 1): eye(f"ae{s}", on(.33 * s, .30), .145, g, (.25, .05)); I.pen(f"ab{s}", [on(.33 * s, .30)(.13 * (i / 5 - 1), .235 + .05 * math.sin(pi * i / 10) + .02 * s * (i - 5) / 5, .02) for i in range(11)], .021, parent=g)
    f = on(0, -.20); mouth = [(.30 * math.cos(t), (.20 if math.sin(t) < 0 else .055) * math.sin(t)) for t in [2 * pi * i / 40 for i in range(40)]]
    disc("amouth", mouth, f, penm, .016, g); disc("teeth", [(x * .90, y * .84) for x, y in mouth], f, fc, .022, g); I.pen("bite", [f(.28 * (i / 8 - 1), -.055 - .035 * (1 - (i / 8 - 1) ** 2), .028) for i in range(17)], .010, parent=g, shake=.005)
    for i in range(-3, 4): I.pen(f"t{i}", [f(.075 * i, .045 - .19 * j / 5 * (1 - .06 * i * i), .028) for j in range(6)], .008, parent=g, shake=.004)
    for s in (-1, 1): disc(f"cheek{s}", circle(.07, k=.7), on(.72 * s, .06), fp, .018, g)
    return g
def _ring(u, v, rad, H):
    a = 2 * pi * u; z = -H + 2 * H * min(1, max(0, (v - .06) / .88)); r = rad(a, z) if .05 < v < .95 else None
    if v <= .05 or v >= .95: k = (v / .05) if v < .5 else (1 - v) / .05; r = .37 + (rad(a, z) - .37) * min(1, max(0, k))
    return (r * math.cos(a), r * math.sin(a), z)


def scotta(loc, turn):
    """a farfalla that stayed in the water too long"""
    g = S.empty("scotta", loc); g.rotation_euler = turn; m = I.mat("butterfly", PINK, 16)
    tall = lambda k: .20 + .50 * min(1, k / .8) ** 1.15
    def body(x, y):                                               # x -1..1 across, y -1..1 up
        k = abs(x); pinch = math.exp(-(x / .30) ** 2); zig = .055 * math.cos(y * pi * 6) * max(0, k - .82) / .18
        return Vector((1.06 * x + math.copysign(zig, x), -.075 * math.cos(y * pi * 1.5) * pinch - .12 * pinch - .10 * math.cos(x * 1.5) + .05 * math.sin(y * 2.5 + x), tall(k) * y - .15 * k ** 2.2))
    q = S.sheet("farfalla", lambda u, v: body(u * 2 - 1, v * 2 - 1), m, 96, 84, parent=g, thick=.09); I.outline([q], parent=g, name="fa")
    def at(x0, y0): return lambda x, y, up: tuple(body(x0 + x, y0 + y / tall(abs(x0))) + Vector((0, -.055 - up, 0)))
    for s in (-1, 1):
        eye(f"se{s}", at(.55 * s, .16), .165, g, (.05 * s, -.45), .52, I.flat("lid pink", (226, 110, 136)))
        for i in range(3): I.pen(f"sb{s}{i}", [at(.55 * s, .16)(.13 * (j / 5 - 1), -.235 - .04 * i - .03 * math.sin(pi * j / 10), .014) for j in range(11)], .008, parent=g, shake=.005)
        for i in range(5): I.pen(f"pl{s}{i}", [tuple(body(s * (.05 + .03 * j), -.7 + .35 * i) + Vector((0, -.062, 0))) for j in range(8)], .009, parent=g, shake=.006)
        I.pen(f"edge{s}", [tuple(body(s * .84, -.94 + 1.88 * j / 24) + Vector((0, -.062, 0))) for j in range(25)], .008, fv, parent=g)
        for i in range(4): disc(f"dot{s}{i}", circle(.028), at(s * (.70 + .05 * (i % 2)), -.62 + .13 * i - .1), fr, .013, g)
    I.pen("sm", [at(0, 0)(.13 * (j / 6 - 1), -.02 - .03 * math.sin(pi * j / 12) * -1, .11) for j in range(13)], .014, parent=g, shake=.005)
    return g


def girella(loc, turn):
    """a fusillo that can't stop spinning"""
    g = S.empty("girella", loc); g.rotation_euler = turn; m = I.mat("green", LIME, 15); m2 = I.mat("core", ORA, 16); H, T = 1.02, 2 * pi * 1.15; lobes = []
    for b in range(3):
        def f(u, v, b=b):                                         # one third of the way round, from groove to groove
            q = (u - .5) * 2 * pi / 3; e = min(1, min(v, 1 - v) / .10); a = q + 2 * pi * b / 3 + T * v; r = (.13 + .37 * ((1 + math.cos(3 * q)) / 2) ** .85) * math.sqrt(max(0, 1 - (1 - e) ** 2)); return (r * math.cos(a), r * math.sin(a), -H + 2 * H * v)
        lobes.append(S.sheet(f"lobe{b}", f, m2 if b == 1 else m, 36, 130, parent=g))
    I.outline(lobes, parent=g, name="gi")
    for b in range(3): I.pen(f"groove{b}", [(.16 * math.cos(T * v + 2 * pi * b / 3 + pi / 3), .16 * math.sin(T * v + 2 * pi * b / 3 + pi / 3), -H + 2 * H * v) for v in [.08 + .84 * j / 60 for j in range(61)]], .014, parent=g, shake=.004)
    face = lambda x0, z0: (lambda x, y, up: (x0 + x, -.52 - up, z0 + y))
    for s in (-1, 1): S.lathe(f"ball{s}", [(0, -.165), (.15, -.09), (.17, 0), (.15, .09), (0, .165)], I.mat("eyeball", CREAM, 20, "round"), (.19 * s, -.40, .30 + .05 * s), parent=g, n=32); eye(f"ge{s}", face(.19 * s, .30 + .05 * s), .155, g, spiral=True)
    I.pen("gm", [face(0, -.03)(.16 * (j / 7 - 1), .030 * math.sin(j * .9), .02) for j in range(15)], .015, parent=g, shake=.004); disc("tongue", [(x + .07, y - .055) for x, y in circle(.05, k=1.3)], face(0, -.03), fr, .012, g)
    for i in range(3): r = .52 + .05 * i; I.pen(f"whirl{i}", [(r * math.cos(t), r * .35 * math.sin(t), 1.10 - .13 * i) for t in [-.5 + .16 * j + i * 1.9 for j in range(16 - 3 * i)]], .012, fv if i == 1 else None, parent=g, shake=.012)
    return g


if only: g = dict(aldente=aldente, scotta=scotta, girella=girella)[only]((0, 0, .1), (.12, .10, 0)); G = [g]; g.scale = (1.35,) * 3
else: G = [aldente((-.80, .2, .78), (.16, -.16, .16)), scotta((.05, -.55, -.98), (.12, .10, -.06)), girella((.88, .3, .72), (.10, .20, -.10))]
for i, g in enumerate(G):                                          # each one moves in its own way
    base = tuple(g.rotation_euler); z = g.location.z; name = g.name
    for f in range(1, 74):
        t = (f - 1) / 72 * 2 * pi; g.rotation_euler = (base[0], base[1] + .05 * math.sin(2 * t + i), base[2] + (.38 * math.sin(t + i) if name != "girella" else .30 * math.sin(3 * t))); g.location.z = z + (.05 * abs(math.sin(3 * t)) if name == "aldente" else .02 * math.sin(t))
        g.keyframe_insert("rotation_euler", frame=f); g.keyframe_insert("location", frame=f)
if not only: I.write("title", "al dente, scotta, stordita", .20, penm, lambda x, y: (x, 0, -2.18 + y + .03 * math.sin(x * 3))); I.pen("ul", [(-1.05 + .1 * j, 0, -2.27 + .015 * math.sin(j)) for j in range(22)], .010, fr)
P.camera((0, -12, 1.5), look=(0, 0, -.10), lens=71 if not only else 88); c = bpy.context.scene.camera.data; c.sensor_fit, c.sensor_height = "VERTICAL", 30; I.camera_ready()
CREDITS = "Made by effe.exe. Free to use and change, also for paid work (CC BY 4.0: say who made it).\nLettering: Gochi Hand, copyright 2011 Juan Pablo del Peral, SIL Open Font License 1.1, https://openfontlicense.org"
if __name__ == "__main__":
    if "--keep" in sys.argv: P.pack(sys.argv[1] + ".blend", CREDITS)
    else: P.render(sys.argv[1], [int(a) for a in sys.argv[2:] if a.isdigit()] or [1], preview="--final" not in sys.argv)
