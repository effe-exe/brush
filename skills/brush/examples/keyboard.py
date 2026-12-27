"""Concalma, a small keyboard of our own, in the painted look. python keyboard.py out [--final] [frame ...]"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import math, random, bpy, paint as P
from mathutils import Vector
P.UNIT = 3.; P.start(12, 4, (1080, 1350)); import shapes as S
pi, r = math.pi, random.Random(4); FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "GochiHand.ttf")
shell = P.mat("shell", (30, 74, 84), (18, 18, 46), (150, 206, 200), "enamel", grain=(1, .15, 0), stroke=1.3, vary=.45, flecks=.3, bend=1.3); well = P.mat("well", (26, 18, 34), (12, 8, 24), kind="leather", stroke=.8, vary=.3, flecks=0.)
brass = P.mat("brass", (190, 118, 52), (66, 28, 48), (255, 226, 160), "metal", grain=(1, 0, 0), stroke=.4); capm = P.mat("cap", (206, 178, 142), (84, 44, 72), (255, 240, 206), "plain", grain=(1, .3, 0), stroke=.6, vary=.28, flecks=.5, bend=.8)
red = P.mat("red", (190, 40, 38), (62, 10, 44), (255, 160, 120), "plain", grain=(1, .3, 0), stroke=.55, vary=.35, bend=.8); teal = P.mat("teal", (40, 116, 118), (18, 30, 66), (180, 236, 220), "plain", grain=(1, .3, 0), stroke=.55, vary=.35, bend=.8)
ink = P.mat("ink", (34, 14, 28), (22, 8, 26), (60, 30, 44), stroke=.15, vary=0., flecks=0.); ivory = P.mat("ivory", (250, 226, 186), glow=.12, stroke=.15); hot = P.mat("hot", (255, 150, 60), glow=14, stroke=.5); cord = P.mat("cord", (146, 34, 44), (44, 10, 40), (240, 130, 100), "cloth", stroke=.25); table = P.mat("table", (62, 36, 44), (20, 12, 32), (170, 96, 70), "wood", grain=(1, 0, 0), stroke=2.6, vary=.15, flecks=0., bend=.55)
root = S.empty("keyboard"); root.rotation_euler = (0, 0, math.radians(27))
S.box("table", (26, 26, .3), table, (0, 0, -.42), bevel=.05, cuts=6, wob=.002)
# ---- a pebble, not a slab: the outline swells on one side, where the knob lives
def pebble(k, n=120):
    o = []
    for i in range(n):
        a = 2 * pi * i / n; c, s = math.cos(a), math.sin(a); e = 2 / 4.2; x = abs(c) ** e * math.copysign(1, c); y = abs(s) ** e * math.copysign(1, s); o.append(((2.16 + .10 * max(0, x)) * k * x, (1.02 + .16 * max(0, x) ** 2 + .04 * math.sin(a * 2)) * k * y))
    return o
def slab(name, levels, mat):                                   # levels = (how wide, how high)
    q = [pebble(k) for k, _ in levels]; zs = [z for _, z in levels]; m = len(levels)
    def f(u, v): j = min(int(v * (m - 1) + 1e-6), m - 1); p = q[j][int(round(u * 120)) % 120]; return (p[0], p[1], zs[j])
    S.sheet(name, f, mat, 120, m - 1, parent=root)
slab("shell", [(0, -.28), (.90, -.28), (.97, -.24), (1.0, -.14), (1.005, 0), (.995, .10), (.975, .17), (.945, .20), (.915, .20), (.90, .17), (.895, .06), (.89, .05)], shell); slab("well", [(.91, .055), (.5, .05), (0, .05)], well)
S.tube("trim", [(x, y, .012) for x, y in pebble(1.012)][::3], .034, brass, root, closed=True); S.tube("lip", [(x, y, .20) for x, y in pebble(.93)][::3], .016, brass, root, closed=True)
def text(s, at, size, mat, parent, rot=(0, 0, 0)):
    c = bpy.data.curves.new(s, "FONT"); c.body, c.size, c.align_x, c.align_y, c.extrude = s, size, "CENTER", "CENTER", .004; c.font = bpy.data.fonts.load(FONT, check_existing=True); c.offset = size * (.018 if len(s) < 6 else .004); c.space_character = 1. if len(s) < 6 else 1.16
    o = bpy.data.objects.new("t " + s, c); bpy.context.scene.collection.objects.link(o); o.parent, o.location, o.rotation_euler = parent, at, rot; return P.give(o, mat)
def key(name, x, y, w, mat, word, tilt, inkm=ink):
    g = S.empty(f"key {name}", (x, y, .30 + r.uniform(-.008, .008)), root); g.rotation_euler = (tilt + r.uniform(-.02, .02), r.uniform(-.025, .025), r.uniform(-.025, .025)); d = .335
    e = 5.; n = 40; lv = [(1., -.17), (1.0, -.15), (.97, -.02), (.90, .10), (.84, .145), (.76, .158), (.62, .148), (.30, .135), (0, .132)]
    def f(u, v):
        j = min(int(v * (len(lv) - 1) + 1e-6), len(lv) - 1); a = 2 * pi * u; c, s = math.cos(a), math.sin(a); k = lv[j][0]; q = 2 / e; cx = abs(c) ** q * math.copysign(1, c); cy = abs(s) ** q * math.copysign(1, s); return ((w / 2 - (1 - k) * d / 2 if k > .5 else w * k / 2) * cx, d / 2 * k * cy + .012 * (lv[j][1] > 0), lv[j][1])
    S.sheet(f"cap {name}", f, mat, n, len(lv) - 1, parent=g, wob=.0012); text(word, (0, .012, .150 if len(word) == 1 else .152), .27 if len(word) == 1 else .20 if len(word) < 6 else .26, inkm, g); return g
rows = [("qwertyuio", -1.66, .47), ("asdfghjkl", -1.57, .10), ("zxcvbnm", -1.46, -.27)]; keys = {}
for row, x0, y in rows:
    for i, ch in enumerate(row): keys[ch] = key(ch, x0 + i * .372, y, .335, teal if ch in "wasd" else capm, ch, (.47 - y) * -.05 + .04, ivory if ch in "wasd" else ink)
keys["dai"] = key("dai", 1.35, -.27, .60, red, "dai!", .03, ivory); keys["boh"] = key("boh", -1.42, -.64, .52, teal, "boh", .0, ivory); keys["space"] = key("space", -.10, -.64, 1.90, capm, "con calma", .0); keys["no"] = key("no", 1.24, -.64, .48, teal, "no", .0, ivory)
# ---- light under the keys: the only warm thing in the picture
for x in (-1.3, -.45, .4, 1.2): S.box(f"glow{x}", (.62, .9, .012), hot, (x, .0, .062), parent=root, bevel=.3, wob=0)
# ---- a brass knob with a pointer, a coiled cord
kn = S.empty("knob", (1.80, .62, .22), root); S.lathe("knobseat", [(.27, -.06), (.27, -.02), (.24, .0)], well, parent=kn); teeth = 28
S.sheet("knobside", lambda u, v: ((.225 + (.012 if int(u * teeth * 2 + .01) % 2 else 0)) * (1 - .06 * v) * math.cos(2 * pi * u), (.225 + (.012 if int(u * teeth * 2 + .01) % 2 else 0)) * (1 - .06 * v) * math.sin(2 * pi * u), .25 * v), brass, teeth * 6, 6, parent=kn); S.lathe("knobtop", [(.215, .24), (.205, .272), (.17, .280), (.14, .262), (0, .258)], brass, parent=kn); S.box("pointer", (.026, .13, .014), ivory, (0, .10, .275), parent=kn, bevel=.3, wob=0); kn.rotation_euler = (0, 0, .6)
coil = [(-1.9 - .0 * t, 1.02, -.12) for t in range(1)] + [(-1.2 + .085 * math.cos(t * .9) + .012 * t, 1.18 + .0125 * t + .085 * math.sin(t * .9) * .2, -.10 + .085 * math.sin(t * .9)) for t in range(0)]
S.tube("cordA", [(-1.0, .98, -.10), (-1.0, 1.30, -.12), (-.92, 1.55, -.20)], .038, cord, root); S.tube("cordB", [(-.92 + .017 * t + .10 * math.cos(t * .785), 1.58 + .006 * t, -.16 + .10 * math.sin(t * .785)) for t in range(112)], .030, cord, root); S.tube("cordC", [(1.0, 2.24, -.18), (1.5, 2.45, -.24), (2.3, 2.3, -.24), (3.4, 2.7, -.24)], .034, cord, root); S.lathe("plug", [(.06, 0), (.075, .03), (.075, .16), (.05, .2)], brass, (-1.0, 1.16, -.105), (pi / 2, 0, 0), root)
# ---- one warm glow, one cold rim from behind, the rest stays in the dark
P.ambient((30, 30, 66), .30); P.lamp("rim", (3.6, 5.2, 3.0), (96, 190, 230), 760, 1.0, (0, .3, 0)); P.lamp("key", (-4.6, 1.6, 3.6), (255, 184, 120), 620, .8, (-.3, 0, .1)); P.lamp("soft", (-1.5, -4.5, 4.5), (190, 120, 140), 170, 2.5, (0, 0, 0))
P.particles("dust", (255, 190, 120), ((-3, -2.5, .2), (3, 3, 2.2)), 16, .009, (.05, 0, .12), 1.2, 4, seed=3)
P.camera((-.35, -5.6, 5.6), look=(.12, .26, .0), lens=57); cam = bpy.context.scene.camera.data; cam.sensor_fit, cam.sensor_width = "HORIZONTAL", 36; cam.dof.use_dof, cam.dof.focus_distance, cam.dof.aperture_fstop = True, 7.4, .9
P.coat(3.6, .5, lens=.5, vignette=.7)
for i, k in enumerate(("c", "i", "a", "o", "space", "dai")):       # somebody types "ciao"
    o = keys[k]; z = o.location.z
    for f, d in ((1, 0), (3 + i * 5, 0), (5 + i * 5, -.07), (9 + i * 5, 0)): o.location.z = z + d; o.keyframe_insert("location", index=2, frame=f)
P.on_twos([keys[k] for k in ("c", "i", "a", "o", "space", "dai")])
CREDITS = "Made by effe.exe. Free to use and change, also for paid work (CC BY 4.0: say who made it).\nLettering: Gochi Hand, copyright 2011 Juan Pablo del Peral, SIL Open Font License 1.1, https://openfontlicense.org"
if __name__ == "__main__":
    if "--keep" in sys.argv: P.pack(sys.argv[1] + ".blend", CREDITS)
    else: P.render(sys.argv[1], [int(a) for a in sys.argv[2:] if a.isdigit()] or [1], preview="--final" not in sys.argv)
