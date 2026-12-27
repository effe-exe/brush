"""A place: a fishing village stacked on a cliff, at dawn. python place.py out"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import math, random, paint as P
P.UNIT = 5.; P.start(size=(1080, 1350)); import shapes as S
from mathutils import noise, Vector
r = random.Random(11)
walls = [P.mat(f"wall{i}", c, kind="stone", stroke=.55, bend=.7) for i, c in enumerate([(222, 128, 84), (236, 178, 96), (206, 92, 82), (232, 206, 170), (150, 160, 170)])]
roof = P.mat("roof", (150, 62, 54), (70, 34, 84), kind="wood", stroke=.4, grain=(0, 1, .5)); rock = P.mat("rock", (126, 104, 118), (46, 40, 92), kind="stone", stroke=1.3)
sea = P.mat("sea", (44, 112, 132), (30, 44, 104), (255, 206, 150), kind="enamel", grain=(1, 0, 0), stroke=1.1, bend=1.5)
door = P.mat("door", (46, 74, 92), stroke=.3); lit = P.mat("lit", (255, 190, 96), glow=3.2, stroke=.3); wood = P.mat("wood", (128, 84, 62), kind="wood", stroke=.4); hull = P.mat("hull", (46, 140, 142), kind="wood", stroke=.4, grain=(1, 0, 0)); sail = P.mat("sail", (240, 222, 190), kind="cloth", stroke=.6)
S.sheet("sea", lambda u, v: (u * 60 - 30, v * 44 - 12, .10 * noise.noise(Vector((u * 40, v * 60, 0)))), sea, 90, 90)
def hill(x, y): return 5.6 * math.exp(-((x - 1.6) / 2.9) ** 2 - ((y - 5) / 2.9) ** 2)
S.sheet("rock", lambda u, v: (u * 14 - 5.4, v * 9.5 + .6, hill(u * 14 - 5.4, v * 9.5 + .6) - .35 + .5 * noise.noise(Vector((u * 9, v * 9, 3)))), rock, 70, 70)
k = 0
for row in range(6):
    y = 1.9 + row * .62; n = 7 - row
    for i in range(n):
        x = 1.6 + (i - (n - 1) / 2) * .92 + r.uniform(-.12, .12); w, d, h = r.uniform(.72, .95), .8, r.uniform(1.1, 1.9); z = hill(x, y) - .35; k += 1
        g = S.empty(f"h{k}", (x, y, z)); g.rotation_euler = (0, r.uniform(-.03, .03), r.uniform(-.16, .16))
        S.box(f"wall{k}", (w, d, h), walls[(k * 3 + row) % 5], (0, 0, h / 2), parent=g, bevel=.03)
        S.cut(f"roof{k}", [(-w * .62, 0), (w * .62, 0), (0, w * .42)], d * 1.18, roof, (0, 0, h - .02), parent=g, bevel=.02)
        for fz in range(int(h / .55)):
            for fx in (-.22, .22):
                m = lit if r.random() < .3 else door
                S.box(f"win{k}{fz}{fx}", (.15, .06, .24), m, (fx * w / .8, -d / 2 - .005, .34 + fz * .52), parent=g, bevel=.1)
tx, ty = 2.2, 5.0; z = hill(tx, ty) - .1
S.lathe("tower", [(.42, 0), (.38, 1.2), (.36, 2.1), (.36, 2.1), (.5, 2.2), (.5, 2.2), (.5, 2.3), (.5, 2.3), (.3, 2.32)], walls[3], (tx, ty, z)); S.lathe("lamp", [(.24, 0), (.24, .5)], lit, (tx, ty, z + 2.3)); S.lathe("cap", [(.42, 0), (.3, .22), (.03, .55)], roof, (tx, ty, z + 2.8))
for i in range(5):
    S.tube(f"pole{i}", [(-2.6 + i * .55, 1.0, -.4), (-2.62 + i * .55, 1.0, .5 + .1 * (i % 2))], .05, wood)
S.box("pier", (2.9, .6, .09), wood, (-1.5, 1.05, .34), bevel=.2)
for bx, by, s, sl in ((-2.3, -2.2, 1.0, 1), (1.4, -1.0, .7, 0), (-4.6, 2.6, .8, 1)):
    g = S.empty("boat", (bx, by, .05)); g.scale = (s, s, s); g.rotation_euler = (0, .04, -.35)
    S.sheet("hull", lambda u, v: ((u - .5) * 2.0, (v - .5) * .72 * math.sin(math.pi * min(.98, max(.02, u))) ** .6, .34 * abs(v - .5) ** 1.4 * 2.6 + .5 * abs(u - .5) ** 3 * 2.5 - .06), hull, 24, 14, parent=g, thick=.05)
    if sl:
        S.tube("mast", [(0, 0, 0), (.02, 0, 2.0)], .03, wood, parent=g)
        S.sheet("sail", lambda u, v: (.06 + u * (1 - v) * 1.0, -.22 * math.sin(math.pi * u) * (1 - v), .3 + v * 1.6), sail, 14, 14, parent=g, thick=.02)
for i, (x, y, z, s, c, o) in enumerate([(-4, 9.4, 1.4, 4.5, (255, 196, 160), .55), (5, 1.0, .5, 2.6, (255, 206, 176), .4), (-3.4, .2, .5, 2.4, (240, 176, 170), .3), (6, 9, 4, 4, (255, 176, 140), .5)]): P.puff((x, y, z), s, c, o, i, 1.)
P.light("dawn", at=(1, 1, 2)); P.sky("dawn", distance=22, at=(0, 0, 5), strength=.95, stroke=1.4, rise=.6)
P.camera((-1.2, -14, 3.4), look=(.5, 3, 2.9), lens=43); P.coat(6.5, .4)
P.render(sys.argv[1], [1], preview="--final" not in sys.argv)
