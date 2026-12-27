"""Pisola, a coffee pot of our own that is not awake yet, in the printed look. python moka.py out [--final] [frame ...]"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import math, bpy, paint as P
from mathutils import Vector
P.UNIT = 3.; P.start(12, 6, (1080, 1350)); import shapes as S, ink as I
pi = math.pi; I.paper()
RED, PINK, VIO, LIME, CREAM, ORA = (236, 70, 52), (255, 176, 190), (97, 83, 204), (196, 240, 30), (248, 241, 226), (255, 140, 40)
red = I.mat("tomato", RED, 13, "round", shine=.0); pink = I.mat("pink", PINK, 13, "round"); vio = I.mat("violet", VIO, 15); lime = I.mat("lime", LIME, 17); cream = I.mat("cream", CREAM, 15, "round"); ora = I.mat("orange", ORA, 17)
fv, fr, fl, fc, coffee = I.flat("f violet", VIO), I.flat("f red", RED), I.flat("f lime", LIME), I.flat("f cream", CREAM), I.flat("f coffee", (74, 34, 40))
root = S.empty("moka"); pot = S.empty("pot", (0, 0, 0), root)
# ---- a round belly, a tight waist, a jug that opens like a flower. No facets.
low = [(.50, -1.42), (.74, -1.40), (.90, -1.12), (.88, -.72), (.66, -.32), (.50, -.14)]; top = [(.47, .02), (.52, .20), (.66, .55), (.75, .92), (.80, 1.16)]
belly = S.lathe("belly", low, red, parent=pot, n=96, wob=.004); jug = S.lathe("jug", top, pink, parent=pot, n=96, wob=.004)
waist = S.lathe("waist", [(.50, -.15), (.60, -.12), (.63, -.06), (.60, .01), (.49, .03)], lime, parent=pot, n=64); foot = S.lathe("foot", [(.44, -1.50), (.56, -1.48), (.57, -1.42), (.50, -1.39)], vio, parent=pot, n=64)
lid = S.lathe("lid", [(.84, 1.15), (.86, 1.20), (.80, 1.27), (.52, 1.44), (.20, 1.54), (0, 1.56)], vio, parent=pot, n=96); ball = S.lathe("ball", [(0, 1.52), (.09, 1.55), (.10, 1.62), (.19, 1.72), (.20, 1.84), (.12, 1.95), (0, 1.98)], lime, parent=pot, n=48)
beak = S.sheet("beak", lambda u, v: (-(.60 + .13 * v) - (.40 * v ** 1.3 + .02) * math.sin(pi * u) ** 1.15, (u - .5) * (.20 + .44 * v) * -1, .50 + .66 * v + .10 * v * math.sin(pi * u) ** 2), pink, 24, 16, parent=pot, thick=.035)
H = [(.70, 0, 1.06), (1.02, 0, 1.24), (1.38, 0, 1.12), (1.52, 0, .74), (1.42, 0, .30), (1.20, 0, .00), (1.12, 0, -.22), (1.22, 0, -.40)]
handle = S.tube("handle", H, .125, vio, pot, taper=(.85, 1.15), n=18); knuckle = S.lathe("knuckle", [(0, -.15), (.15, -.08), (.16, .06), (0, .15)], ora, (1.24, 0, -.47), parent=pot, n=32)
solid = [belly, jug, waist, foot, lid, ball, beak, handle, knuckle]
I.outline(solid, parent=pot); I.outline([belly], [("ink", I.INK, .010, .005)], parent=pot, name="b"); I.outline([jug], [("ink", I.INK, .010, .005)], parent=pot, name="j"); I.outline([waist], [("ink", I.INK, .012, .005)], parent=pot, name="w"); I.outline([lid], [("ink", I.INK, .011, .005)], parent=pot, name="l"); I.outline([ball], [("ink", I.INK, .011, .005)], parent=pot, name="k"); I.outline([handle, knuckle], [("ink", I.INK, .012, .005), ("paper", I.PAPER, .024, .010)], parent=pot, name="h"); I.outline([foot], [("ink", I.INK, .01, .004)], parent=pot, name="f")
# ---- drawing on a round surface: angle (0 is the front) and height
def radius(pr, z):
    q = S._smooth(pr)
    for (r0, z0), (r1, z1) in zip(q, q[1:]):
        if min(z0, z1) <= z <= max(z0, z1): return r0 + (r1 - r0) * (z - z0) / ((z1 - z0) or 1)
    return q[0][0] if z < q[0][1] else q[-1][0]
def on(pr, a, z, up=.012): r = radius(pr, z) + up; return (r * math.sin(a), -r * math.cos(a), z)
def patch(name, pr, outline, colour, up=.008):                     # loose colour, laid on the surface
    cx = sum(a for a, _ in outline) / len(outline); cz = sum(z for _, z in outline) / len(outline); n = len(outline)
    return S.sheet(name, lambda u, v: on(pr, cx + (_at(outline, u)[0] - cx) * v, cz + (_at(outline, u)[1] - cz) * v, up), None, n * 2, 8, parent=pot).data.materials.append(colour)
def _at(o, u): k = (u % 1) * len(o); i = int(k); f = k - i; a, b = o[i % len(o)], o[(i + 1) % len(o)]; return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
def ring(cx, cz, ra, rz, n=36, w=0, k=5): return [(cx + (ra + w * math.sin(k * 2 * pi * i / n)) * math.cos(2 * pi * i / n), cz + (rz + w * math.sin(k * 2 * pi * i / n)) * math.sin(2 * pi * i / n)) for i in range(n)]
for back in (0, pi):
    # the belly: a sun that hasn't slept, eyes half shut
    for s in (-1, 1):
        e = ring(back + .30 * s, -.78, .185, .165); patch(f"eye{back}{s}", low, e, fc, .010); I.pen(f"eyel{back}{s}", [on(low, a, z, .016) for a, z in e], .011, closed=True, parent=pot)
        patch(f"lid{back}{s}", low, [(back + .30 * s + .19 * math.cos(t), -.775 + .17 * max(-.10 + .1 * abs(math.cos(t)), math.sin(t))) for t in [2 * pi * i / 40 for i in range(40)]], I.flat("lidskin", (170, 34, 48)), .016); I.pen(f"fold{back}{s}", [on(low, back + .30 * s + .20 * (i / 8 - 1), -.785 + .012 * math.sin(i), .022) for i in range(17)], .014, parent=pot)
        patch(f"iris{back}{s}", low, ring(back + .30 * s + .02, -.855, .070, .058), I.flat("pen", I.INK), .014)
        for i in range(3): I.pen(f"bag{back}{s}{i}", [on(low, back + .30 * s + .15 * (j / 5 - 1) * (1 - .15 * i), -.99 - .045 * i - .03 * math.sin(pi * j / 10), .016) for j in range(11)], .007, parent=pot)
        I.pen(f"brow{back}{s}", [on(low, back + s * (.12 + .034 * j), -.515 + .035 * math.sin(pi * j / 10) - .006 * j, .02) for j in range(11)], .020, parent=pot)
    I.pen(f"mouth{back}", [on(low, back + .13 * (j / 7 - 1), -1.15 + .014 * math.sin(j * 1.1), .016) for j in range(15)], .013, parent=pot)
    # the jug: words, and coffee climbing up
    I.write(f"word{back}", "ancora 5 minuti", .235, I.flat("pen", I.INK), lambda x, y: on(top, back + x / .70, .66 + y + .05 * math.sin(x * 4), .014), parent=pot)
    I.pen(f"under{back}", [on(top, back + (j / 14 - 1) * .74, .575 + .016 * math.sin(j * .9), .014) for j in range(29)], .012, fr, parent=pot)
n = 72; wave = lambda a: .235 + .055 * math.sin(a * 6) + .02 * math.sin(a * 13)
S.sheet("coffee", lambda u, v: on(top, u * 2 * pi, .05 + (wave(u * 2 * pi) - .05) * v, .018), None, 144, 8, parent=pot).data.materials.append(coffee); I.pen("tide", [on(top, 2 * pi * i / n, wave(2 * pi * i / n) + .012, .024) for i in range(n)], .010, closed=True, parent=pot)
for i in range(14): a = 2 * pi * i / 14; I.pen(f"zig{i}", [on(low, a + .06 * j, -.40 + (.05 if j % 2 else -.02), .014) for j in range(5)], .010, fl if i % 2 else fc, parent=pot)
for i in range(24): a = 2 * pi * i / 24; I.pen(f"tick{i}", [on(top, a, 1.02 + .022 * j, .012) for j in range(5)], .008, parent=pot)
for i in range(12): a = 2 * pi * i / 12; I.pen(f"petal{i}", [((.80 - .062 * j) * math.sin(a + .02 * j), -(.80 - .062 * j) * math.cos(a + .02 * j), 1.283 + .030 * j) for j in range(6)], .008, parent=pot)
for i in range(6): I.pen(f"grip{i}", [(1.47 + .012 * i + .135 * math.cos(t / 8 * pi - pi / 2 + pi), -.135 * math.sin(t / 8 * pi) - .0, .90 - .075 * i + .02 * math.cos(t)) for t in range(9)], .008, fc, parent=pot)
patch("gleam", low, [(-.86 + .10 * math.cos(t) + .05 * math.sin(t), -.62 + .16 * math.sin(t)) for t in [2 * pi * i / 30 for i in range(30)]], fc, .012); patch("gleam2", low, ring(-.98, -.90, .045, .05), fc, .012)
I.pen("arc", [on([(.2, 1.7), (.2, 1.9)], -.7 + .1 * j, 1.80 + .012 * j, .012) for j in range(7)], .010, fc, parent=pot)
# ---- steam: three curls off the beak, and lines the pen left behind
for i, (x, h, w) in enumerate(((-1.10, .62, .10), (-1.30, .42, .08), (-.92, .40, .07))): I.pen(f"steam{i}", [(x + w * math.sin(j * .42 + i) * (j / 20 + .2), -.05, 1.42 + .1 * (i == 0) + h * j / 24) for j in range(25)], .014, fv if i == 1 else None, parent=root, shake=.02)
I.pen("stray1", [(-1.12 + .01 * i, .0, -1.55 + .11 * i) for i in range(9)], .006, parent=root, shake=.03); I.pen("stray2", [(-.62 + .15 * i, .0, -1.62 + .008 * i) for i in range(10)], .006, parent=root, shake=.03)
# ---- it nods off, then wakes up
for f in range(1, 74):
    t = (f - 1) / 72 * 2 * pi; root.rotation_euler = (.03 * math.sin(t), math.radians(5) + .05 * math.sin(t), math.radians(-14) + .42 * math.sin(t)); root.location = (.04, 0, .03 * math.sin(2 * t)); root.keyframe_insert("rotation_euler", frame=f); root.keyframe_insert("location", frame=f)
P.camera((0, -12, 1.7), look=(.10, 0, .30), lens=76); c = bpy.context.scene.camera.data; c.sensor_fit, c.sensor_height = "VERTICAL", 30; I.camera_ready()
CREDITS = "Made by effe.exe. Free to use and change, also for paid work (CC BY 4.0: say who made it).\nLettering: Gochi Hand, copyright 2011 Juan Pablo del Peral, SIL Open Font License 1.1, https://openfontlicense.org"
if __name__ == "__main__":
    if "--keep" in sys.argv: P.pack(sys.argv[1] + ".blend", CREDITS)
    else: P.render(sys.argv[1], [int(a) for a in sys.argv[2:] if a.isdigit()] or [1], preview="--final" not in sys.argv)
