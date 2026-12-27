"""Seven armoured puppets against the hand that holds their strings. python puppets.py out [--final] [frame ...]"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import math, random, bpy, bmesh, paint as P
from mathutils import Vector, noise
P.UNIT = 2.; P.start(size=(1080, 1920)); import shapes as S
r = random.Random(5); pi = math.pi
# ------------------------------------------------ paint
brass = P.mat("brass", (206, 138, 62), (84, 38, 58), (255, 234, 176), "metal", stroke=.55)
steel = P.mat("steel", (142, 152, 166), (48, 44, 92), (236, 244, 255), "metal", stroke=.55)
copper = P.mat("copper", (196, 96, 66), (78, 30, 62), (255, 206, 160), "metal", stroke=.55)
wood = P.mat("wood", (214, 154, 104), (110, 54, 68), (255, 226, 178), "wood", stroke=.4); pale = P.mat("pale", (236, 192, 148), (140, 74, 84), (255, 240, 210), "wood", stroke=.4)
dark = P.mat("dark", (44, 34, 50), (22, 16, 38), stroke=.4); white = P.mat("white", (244, 232, 210), (170, 140, 160), stroke=.3); lips = P.mat("lips", (176, 52, 52), stroke=.3)
floor = P.mat("floor", (138, 78, 56), (46, 24, 58), (255, 196, 130), "wood", grain=(0, 1, 0), stroke=.9)
velvet = P.mat("velvet", (150, 26, 44), (44, 10, 46), (240, 96, 84), "cloth", stroke=.9)
string = P.mat("string", (255, 226, 176), glow=1.1, stroke=.3); bulb = P.mat("bulb", (255, 196, 106), glow=9, stroke=.3)
shade = P.mat("shade", (40, 32, 62), (12, 10, 26), (120, 110, 190), "cloth", grain=(.2, 0, 1), stroke=2.4, bend=1.25, hand_light=.8)
cloth = {k: P.mat(k, c, s, None, "cloth", stroke=.5) for k, c, s in (("red", (196, 38, 48), (74, 14, 60)), ("teal", (28, 138, 142), (18, 44, 92)), ("ochre", (222, 160, 46), (120, 54, 52)), ("violet", (112, 66, 164), (38, 24, 88)), ("green", (74, 128, 70), (24, 48, 70)), ("rose", (222, 98, 120), (100, 32, 86)), ("ivory", (232, 216, 184), (130, 98, 128)))}


def feather(name, base, tip, mat, parent, w=.06, bow=.12):
    a, b = Vector(base), Vector(tip); side = Vector((1, 0, 0))
    def f(u, v):
        p = a.lerp(b, v); p.z += bow * math.sin(pi * v); k = w * math.sin(pi * min(.97, v * .85 + .12)) ** .7
        return p + side * (u - .5) * 2 * k + Vector((0, 0, -.35 * k * abs(u - .5) * 2))
    return S.sheet(name, f, mat, 6, 14, parent=parent, thick=.012)


def puppet(n, x, y, h, metal, col, crest, turn=0., arm=(.5, -.3), fore=(1.2, .7), look=(0, 0), beard=True, shield="round", lean=0.):
    """2 units tall, faces the camera. Every joint is an empty, so posing it is turning empties."""
    c = cloth[col]; root = S.empty(f"{n}.root", (x, y, 0)); root.scale = (h / 2,) * 3; root.rotation_euler = (0, 0, turn)
    J = dict(root=root); hip = J["hip"] = S.empty(f"{n}.hip", (0, 0, .82), root); hip.rotation_euler = (lean, 0, 0)
    for s in (-1, 1):
        leg = J[f"leg{s}"] = S.empty(f"{n}.leg{s}", (.15 * s, 0, 0), hip); leg.rotation_euler = (-lean + .05 * s, -.10 * s, 0)
        S.lathe(f"{n}.thigh{s}", [(.085, -.40), (.10, -.2), (.11, 0)], wood, parent=leg); S.lathe(f"{n}.knee{s}", [(.03, -.5), (.105, -.45), (.115, -.40), (.07, -.33)], metal, parent=leg)
        S.lathe(f"{n}.shin{s}", [(.085, -.76), (.085, -.76), (.07, -.72), (.105, -.56), (.085, -.44), (.085, -.44)], metal, parent=leg); S.box(f"{n}.foot{s}", (.16, .32, .11), metal, (0, -.07, -.765), parent=leg, bevel=.35, taper=.8)
    def skirt(u, v):
        a = u * 2 * pi; rr = (.21 + .20 * v ** 1.2) * (1 + .09 * v * math.sin(a * 9)); return (rr * math.cos(a), rr * .78 * math.sin(a), .10 - .46 * v)
    S.sheet(f"{n}.skirt", skirt, c, 108, 12, parent=hip, thick=.015)
    for i in range(7):
        a = -pi / 2 + (i - 3) * .42; g = S.empty(f"{n}.t{i}", (.27 * math.cos(a), .22 * math.sin(a), .07), hip); g.rotation_euler = (0, 0, a + pi / 2); 
        t = S.cut(f"{n}.tasset{i}", [(-.055, 0), (.055, 0), (.062, -.2), (0, -.27), (-.062, -.2)], .022, metal, rot=(-.42, 0, 0), parent=g, bevel=.008)
    S.lathe(f"{n}.belt", [(.225, .05), (.24, .08), (.24, .12), (.225, .15)], dark, parent=hip, squash=(1, .78)); S.lathe(f"{n}.buckle", [(0, 0), (.06, 0), (.06, 0), (.05, .03), (0, .035)], brass, (0, -.185, .10), (pi / 2, 0, 0), hip)
    ch = J["chest"] = S.empty(f"{n}.chest", (0, 0, .14), hip)
    S.lathe(f"{n}.cuirass", [(.20, 0), (.215, .06), (.285, .28), (.27, .43), (.15, .53), (.12, .54)], metal, parent=ch, squash=(1, .74)); S.lathe(f"{n}.gorget", [(.17, .48), (.18, .52), (.125, .56), (.11, .60), (.125, .62)], metal, parent=ch, squash=(1, .85))
    S.lathe(f"{n}.sun", [(0, 0), (.085, 0), (.085, 0), (.06, .03), (.02, .045), (0, .045)], brass if metal != brass else copper, (0, -.205, .30), (pi / 2 + .1, 0, 0), ch)
    for i in range(10): a = i * pi / 5; S.tube(f"{n}.ray{i}", [(.09 * math.cos(a), -.208 + .03 * abs(math.cos(a)), .30 + .09 * math.sin(a)), (.135 * math.cos(a), -.195 + .05 * abs(math.cos(a)), .30 + .135 * math.sin(a))], .010, brass if metal != brass else copper, ch)
    for s in (-1, 1):
        sh = J[f"arm{s}"] = S.empty(f"{n}.arm{s}", (.31 * s, 0, .43), ch); sh.rotation_euler = (-arm[0 if s < 0 else 1], -.32 * s, 0)
        for q in range(3): S.lathe(f"{n}.pauldron{s}{q}", [(.155 - .018 * q, -.10), (.15 - .018 * q, -.04), (.10, .05), (.0, .085)], metal, (.0, 0, .03 - .065 * q), (0, .35 * s, 0), sh)
        S.lathe(f"{n}.upper{s}", [(.06, -.30), (.075, -.15), (.07, 0)], c, parent=sh)
        el = J[f"fore{s}"] = S.empty(f"{n}.fore{s}", (0, 0, -.31), sh); el.rotation_euler = (-fore[0 if s < 0 else 1], 0, -.25 * s)
        S.lathe(f"{n}.elbow{s}", [(0, -.07), (.075, -.02), (.075, .03), (0, .075)], metal, parent=el); S.lathe(f"{n}.fore.{s}", [(.055, -.30), (.055, -.30), (.082, -.27), (.066, -.18), (.075, -.05), (.05, 0)], metal, parent=el)
        S.lathe(f"{n}.fist{s}", [(0, -.42), (.062, -.39), (.068, -.34), (.05, -.29)], wood, parent=el)
    hd = el_r = J["fore-1"]
    sw = J["sword"] = S.empty(f"{n}.sword", (0, 0, -.36), hd); sw.rotation_euler = (pi / 2 - .35, 0, .1)
    S.tube(f"{n}.grip", [(0, 0, -.10), (0, 0, .07)], .022, dark, sw); S.box(f"{n}.guard", (.24, .045, .035), brass, (0, 0, .08), parent=sw, bevel=.3); S.lathe(f"{n}.pommel", [(0, -.15), (.035, -.13), (.035, -.10), (0, -.08)], brass, parent=sw)
    S.cut(f"{n}.blade", [(-.034, .09), (.034, .09), (.030, .72), (0, .86), (-.030, .72)], .016, steel, parent=sw, bevel=.007)
    if shield:
        g = J["shield"] = S.empty(f"{n}.shield", (.02, -.10, -.20), J["fore1"]); g.rotation_euler = (fore[1] + arm[1] + pi / 2, 0, .25)
        if shield == "round":
            S.lathe(f"{n}.disc", [(.27, -.02), (.27, -.02), (.265, .02), (.17, .055), (0, .075)], c, parent=g); S.lathe(f"{n}.rim", [(.262, -.025), (.288, -.02), (.288, .025), (.262, .03)], metal, parent=g); S.lathe(f"{n}.boss", [(.075, .055), (.07, .08), (.03, .115), (0, .12)], metal, parent=g)
            for i in range(8): a = i * pi / 4; S.lathe(f"{n}.stud{i}", [(.02, 0), (.015, .018), (0, .022)], brass, (.2 * math.cos(a), .2 * math.sin(a), .045), parent=g)
        else:
            g2 = S.empty(f"{n}.kg", (0, 0, .03), g); g2.rotation_euler = (-pi / 2, 0, 0); ol = [(-.21, .24), (0, .28), (.21, .24), (.215, 0), (.13, -.22), (0, -.36), (-.13, -.22), (-.215, 0)]
            S.cut(f"{n}.kite", ol, .035, metal, parent=g2, bevel=.012); S.cut(f"{n}.kite2", [(a * .82, b * .82) for a, b in ol], .05, c, parent=g2, bevel=.012); S.cut(f"{n}.band", [(-.035, .22), (.035, .22), (.035, -.24), (-.035, -.24)], .065, metal, parent=g2)
    nk = J["head"] = S.empty(f"{n}.head", (0, 0, .60), ch); nk.rotation_euler = (-look[0], 0, look[1])
    S.lathe(f"{n}.neck", [(.06, -.04), (.055, .06)], wood, parent=nk)
    S.lathe(f"{n}.skull", [(0, .0), (.07, .015), (.125, .10), (.15, .22), (.14, .33), (.07, .41), (0, .42)], pale, (0, 0, .02), parent=nk, squash=(1, 1.02))
    face(n, nk, beard); helmet(n, nk, metal, c, crest); 
    def cloak(u, v):
        a = (u - .5); w = .30 + .28 * v; return (a * 2 * w, .19 + .16 * v + .05 * math.sin(u * 19) * v, .47 - 1.02 * v + .05 * math.cos(u * 11) * v)
    S.sheet(f"{n}.cloak", cloak, c, 40, 18, parent=ch, thick=.014)
    return J


def face(n, nk, beard, big=1.):
    y = -.142
    S.lathe(f"{n}.nose", [(.0, -.06), (.026, -.05), (.024, -.01), (.012, .05), (0, .07)], pale, (0, y - .012, .19), (.16, 0, 0), nk)
    for s in (-1, 1):
        S.lathe(f"{n}.eye{s}", [(0, 0), (.032 * big, .004), (.027 * big, .014), (0, .02)], white, (.055 * s * big ** .4, y + .024, .235), (pi / 2, 0, .36 * s), nk); S.lathe(f"{n}.pupil{s}", [(0, 0), (.0155 * big, .003), (0, .010)], dark, (.053 * s * big ** .4, y + .006, .240), (pi / 2, 0, .3 * s), nk)
        S.tube(f"{n}.brow{s}", [(.022 * s, y - .006, .272), (.06 * s, y + .006, .295 if big > 1 else .285), (.10 * s, y + .035, .275 if big > 1 else .30)], .011, dark, nk, taper=(1.2, .4))
        S.tube(f"{n}.jaw{s}", [(.045 * s, y + .02, .10), (.05 * s, y + .035, .055), (.05 * s, y + .06, .03)], .004, dark, nk)
        if beard: S.tube(f"{n}.mous{s}", [(.004 * s, y - .012, .137), (.05 * s, y - .014, .128), (.09 * s, y + .015, .132), (.115 * s, y + .03, .165)], .017, dark, nk, taper=(1.2, .25))
    S.tube(f"{n}.mouth", [(-.035, y + .016, .10), (0, y + .006, .096), (.035, y + .016, .10)], .009, lips, nk)


def helmet(n, nk, metal, c, crest):
    S.lathe(f"{n}.helm", [(.172, .27), (.176, .30), (.165, .36), (.115, .45), (.03, .50), (0, .505)], metal, parent=nk); S.lathe(f"{n}.brim", [(.17, .262), (.192, .268), (.192, .295), (.17, .30)], brass if metal != brass else copper, parent=nk)
    for s in (-1, 1): S.cut(f"{n}.cheek{s}", [(-.055, .13), (.055, .13), (.045, -.03), (.0, -.10), (-.05, -.01)], .02, metal, (.158 * s, -.035, .16), (0, 0, pi / 2 + .25 * s), nk, bevel=.006)
    if crest == "fan":
        for i in range(9): a = -1.15 + i * .29; feather(f"{n}.f{i}", (0, .02, .47), (.40 * math.sin(a), .10, .47 + .40 * math.cos(a)), c, nk, .062, .02)
    elif crest == "tail":
        for i in range(9): k = i / 8; feather(f"{n}.f{i}", (0, -.05 + .10 * k, .49), ((i % 3 - 1) * .11, .32 + .22 * k, .62 - .50 * k), c, nk, .07, .22)
    elif crest == "horns":
        for s in (-1, 1): S.tube(f"{n}.horn{s}", [(.13 * s, 0, .40), (.25 * s, 0, .43), (.31 * s, -.02, .55), (.27 * s, -.03, .70)], .036, cloth["ivory"], nk, taper=(1.2, .15))
    elif crest == "comb":
        S.cut(f"{n}.comb", [(-.18, .36), (-.23, .50), (-.12, .66), (.05, .69), (.22, .60), (.26, .42), (.18, .34), (.0, .47)], .045, c, rot=(0, 0, pi / 2), parent=nk, bevel=.012)
    elif crest == "wings":
        for s in (-1, 1):
            for i in range(5): feather(f"{n}.w{s}{i}", (.17 * s, .02, .32 + .02 * i), ((.30 + .035 * i) * s, .12, .46 + .09 * i), cloth["ivory"], nk, .035, .02)
    else: S.lathe(f"{n}.spike", [(.03, .49), (.035, .52), (.012, .58), (0, .70)], brass, parent=nk)


def child(x, y, h):
    """the small one: bare wood, one borrowed helmet, a red scarf, half a sword"""
    n = "child"; root = S.empty(f"{n}.root", (x, y, 0)); root.scale = (h / 2,) * 3; J = dict(root=root); hip = J["hip"] = S.empty(f"{n}.hip", (0, 0, .74), root)
    for s in (-1, 1):
        leg = J[f"leg{s}"] = S.empty(f"{n}.leg{s}", (.12 * s, 0, 0), hip); leg.rotation_euler = (0, -.16 * s, 0)
        for a, b, w in ((-.32, 0, .075), (-.68, -.36, .066)): S.lathe(f"{n}.l{s}{a}", [(w * .7, a), (w, a + .06), (w * .85, b - .1), (w * .8, b)], pale, parent=leg)
        S.lathe(f"{n}.k{s}", [(0, -.40), (.06, -.36), (.06, -.33), (0, -.29)], brass, parent=leg); S.box(f"{n}.foot{s}", (.15, .28, .10), wood, (0, -.06, -.69), parent=leg, bevel=.4, taper=.75)
    ch = J["chest"] = S.empty(f"{n}.chest", (0, 0, .06), hip); S.lathe(f"{n}.body", [(.13, -.10), (.18, -.02), (.16, .12), (.21, .34), (.17, .44), (.06, .48)], pale, parent=ch, squash=(1, .78))
    for i in range(3): S.lathe(f"{n}.peg{i}", [(0, 0), (.018, 0), (.014, .014), (0, .016)], brass, (0, -.142 - .008 * i, .10 + .10 * i), (pi / 2, 0, 0), ch)
    S.tube(f"{n}.strap", [(-.17, -.05, .40), (-.03, -.165, .24), (.12, -.13, .06), (.16, -.02, -.02)], .022, dark, ch)
    for s in (-1, 1):
        sh = J[f"arm{s}"] = S.empty(f"{n}.arm{s}", (.24 * s, 0, .38), ch); sh.rotation_euler = ((-.25, -.42 * s, 0) if s > 0 else (-.15, .30, 0)); S.lathe(f"{n}.ball{s}", [(0, -.07), (.068, -.02), (.068, .03), (0, .075)], wood, parent=sh); S.lathe(f"{n}.u{s}", [(.045, -.28), (.058, -.2), (.05, -.05)], pale, parent=sh)
        el = J[f"fore{s}"] = S.empty(f"{n}.fore{s}", (0, 0, -.30), sh); el.rotation_euler = (-.5 if s > 0 else -.9, 0, 0); S.lathe(f"{n}.e{s}", [(0, -.05), (.05, -.01), (0, .05)], brass, parent=el); S.lathe(f"{n}.fo{s}", [(.042, -.27), (.055, -.2), (.045, -.03)], pale, parent=el); S.lathe(f"{n}.h{s}", [(0, -.38), (.058, -.35), (.062, -.30), (.04, -.25)], wood, parent=el)
    sw = J["sword"] = S.empty(f"{n}.sword", (0, 0, -.32), J["fore-1"]); sw.rotation_euler = (pi / 2 + .1, 0, 0)
    S.tube(f"{n}.grip", [(0, 0, -.10), (0, 0, .07)], .024, dark, sw); S.box(f"{n}.guard", (.26, .05, .04), brass, (0, 0, .08), parent=sw, bevel=.3); S.cut(f"{n}.blade", [(-.04, .09), (.04, .09), (.038, .40), (.012, .34), (-.004, .45), (-.038, .37)], .018, steel, parent=sw, bevel=.006)
    nk = J["head"] = S.empty(f"{n}.head", (0, 0, .50), ch); nk.scale = (1.28,) * 3; nk.rotation_euler = (-.10, 0, .0)
    S.lathe(f"{n}.skull", [(0, .0), (.08, .015), (.14, .10), (.158, .22), (.14, .33), (.07, .41), (0, .42)], pale, (0, 0, .02), parent=nk); face(n, nk, False, 1.45)
    hm = S.empty(f"{n}.hm", (.012, 0, .05), nk); hm.rotation_euler = (-.10, .16, 0); S.lathe(f"{n}.helm", [(.185, .25), (.19, .29), (.178, .36), (.125, .46), (.03, .51), (0, .515)], copper, parent=hm); S.lathe(f"{n}.brim", [(.18, .245), (.212, .25), (.212, .28), (.18, .285)], brass, parent=hm); feather(f"{n}.plume", (0, .02, .50), (.10, .24, .74), cloth["red"], hm, .05, .1)
    S.lathe(f"{n}.scarf", [(.10, .42), (.165, .44), (.18, .50), (.13, .555)], cloth["red"], parent=ch, squash=(1, .9), wob=.012)
    S.sheet(f"{n}.tail", lambda u, v: (.10 + .52 * v, .06 + (u - .5) * .12 + .10 * v, .46 + (u - .5) * .10 + .13 * math.sin(v * 5) - .05 * v), cloth["red"], 8, 24, parent=ch, thick=.014)
    return J


def hand(at, size):
    """a shadow glove reaching down: capsules melted into one skin"""
    bm = bmesh.new()
    def cap(a, b, ra, rb, k=9):
        a, b = Vector(a), Vector(b)
        for i in range(k):
            t = i / (k - 1); g = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=ra + (rb - ra) * t); bmesh.ops.translate(bm, verts=g["verts"], vec=a.lerp(b, t))
    T = []; K = [(-.92, .02, -1.62), (-.34, -.04, -1.86), (.28, -.02, -1.84), (.84, .06, -1.60)]
    F = [((-.42, -.50, -.86), (-.10, -.18, -.82), (.12, .12, -.58)), ((-.18, -.62, -1.0), (-.03, -.20, -1.0), (.05, .16, -.66)), ((.14, -.60, -.98), (.05, -.16, -.96), (-.02, .18, -.64)), ((.46, -.46, -.74), (.14, -.18, -.70), (-.08, .10, -.50))]
    for i in range(6): t = i / 5; cap((-.70 + .02 * i, .10, -.35 - 1.2 * t), (.62, .10, -.35 - 1.2 * t), .30, .30)
    cap((-.3, .1, 2.6), (-.12, .1, -.2), .74, .50, 14); cap((.3, .1, 2.6), (.12, .1, -.2), .74, .50, 14)
    for k, f in zip(K, F):
        p = Vector(k); cap((k[0] * .6, .1, -.7), p, .28, .30); rr = .285
        for j, d in enumerate(f): q = p + Vector(d); cap(p, q, rr, rr - .045); g = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rr * 1.10); bmesh.ops.translate(bm, verts=g["verts"], vec=p); p = q; rr -= .045
        T.append(p)
    p = Vector((-.62, 0, -.55)); rr = .33
    for d in ((-.72, -.34, -.42), (-.42, -.42, -.70), (.10, -.10, -.62)): q = p + Vector(d); cap(p, q, rr, rr - .055); p = q; rr -= .055
    T.insert(0, p)
    me = bpy.data.meshes.new("hand"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("hand", me); bpy.context.scene.collection.objects.link(o)
    a = o.modifiers.new("melt", "REMESH"); a.mode, a.voxel_size = "VOXEL", .055; b = o.modifiers.new("soft", "SMOOTH"); b.factor, b.iterations = .6, 10
    bpy.context.view_layer.update(); me2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me2; me2.shade_smooth()
    o.location, o.scale = at, (size,) * 3; P.give(o, shade); return o, [Vector(at) + t * size for t in T]


# ------------------------------------------------ the stage
S.box("floor", (22, 14, .3), floor, (0, 2.5, -.15), bevel=.05, cuts=5)
for i in range(30): S.box(f"gap{i}", (.022, 14, .02), dark, (-7.3 + i * .5, 2.5, .0), wob=.001, cuts=1)
for s in (-1, 1):
    S.sheet(f"curtain{s}", lambda u, v: (s * (2.75 + 3.2 * u) - s * .55 * math.sin(pi * v) * (1 - u), 2.4 + .22 * math.sin(u * 44) + .1 * math.sin(u * 17 + v * 2), .02 + 13 * v), velvet, 170, 24, thick=.03)
for i in range(9): x = (i - 4) * .72; S.lathe(f"foot{i}", [(.10, 0), (.12, .05), (.07, .10)], brass, (x, -3.05, 0)); S.lathe(f"bulb{i}", [(.05, .1), (.065, .16), (0, .22)], bulb, (x, -3.05, 0))
A = [puppet("p1", -1.02, -.35, 2.02, brass, "teal", "tail", .22, (.55, .25), (1.25, 1.2), (.05, .1)), puppet("p2", 1.05, -.30, 2.05, steel, "ochre", "fan", -.22, (.95, .2), (.9, 1.25), (.05, -.1), shield="kite"),
     puppet("p3", -1.78, .75, 2.18, copper, "violet", "horns", .30, (1.5, .1), (.7, 1.2), (.1, .2), shield="kite"), puppet("p4", 1.82, .80, 2.12, brass, "green", "comb", -.30, (.5, .1), (1.3, 1.2), (.1, -.2)),
     puppet("p5", -.62, 1.25, 2.25, steel, "rose", "wings", .08, (2.2, .1), (.35, 1.1), (.15, 0), beard=False), puppet("p6", .66, 1.30, 2.30, copper, "ivory", "spike", -.08, (1.9, .1), (.4, 1.1), (.15, 0))]
C = child(0, -1.35, 1.42)
H, tips = hand((.25, 2.3, 8.15), 1.62)
bpy.context.view_layer.update()
for n, (J, picks) in enumerate(zip([*A, C], ((0, 1), (4, 3), (0, 0), (4, 4), (1, 2), (3, 2), (1, 2, 2)))):
    pts = [J["fore-1"].matrix_world @ Vector((0, 0, -.33)), J["head"].matrix_world @ Vector((0, .02, .50)), J["fore1"].matrix_world @ Vector((0, 0, -.33))]
    for q, (a, t) in enumerate(zip(pts, (picks * 2)[:3])): b = tips[t]; S.tube(f"string{n}{q}", [a, a.lerp(b, .35), a.lerp(b, .7), b], .0085, string)
if "--grey" in sys.argv:
    clay = bpy.data.materials.new("clay"); clay.use_nodes = True; clay.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.35, .35, .36, 1); bpy.context.view_layer.material_override = clay; bpy.context.scene.view_layers[0].material_override = clay
P.light("stage", at=(0, -.2, 1.6), power=1.5)
for x in (-2, 0, 2): P.lamp("foot", (x, -3.0, .35), (255, 160, 80), 34, .5, (x * .5, 0, 1.4))
P.lamp("moon", (-4.5, 4.5, 9.5), (90, 170, 255), 1500, 1.6, (.2, 2.3, 6)); P.lamp("ember", (4.6, 3.6, 7.6), (255, 70, 90), 1100, 1.4, (.2, 2.3, 6)); P.lamp("palm", (0, -3.2, 3.2), (255, 170, 110), 210, 2, (.2, 2.2, 6))
P.sky("stage", distance=6.5, at=(0, 0, 4.5), strength=.55, stroke=1.6)
for i, (x, y, z, s, c, o) in enumerate([(-1.9, 3.6, 9.6, 3.2, (74, 58, 128), .8), (2.3, 3.4, 9.9, 3.2, (96, 44, 96), .8), (0, 1.8, 10.6, 3.6, (40, 32, 76), .9), (-2, 2.2, .6, 2.4, (196, 104, 84), .35), (2.2, 2.0, .7, 2.4, (120, 70, 130), .4)]): P.puff((x, y, z), s, c, o, i, .55)
dust = P.mat("dust", (255, 196, 120), glow=6)
for i in range(46): S.lathe(f"dust{i}", [(0, -1), (1, 0), (0, 1)], dust, (r.uniform(-3, 3), r.uniform(-4, 2), r.uniform(.2, 8)), n=8).scale = (r.uniform(.006, .018),) * 3
P.camera((0, -11.5, .75), look=(0, .6, 3.55), lens=37); bpy.context.scene.camera.data.sensor_fit = "HORIZONTAL"; bpy.context.scene.camera.data.sensor_width = 22; P.coat(6.5, .4)
if __name__ == "__main__": P.render(sys.argv[1], [int(a) for a in sys.argv[2:] if a.isdigit()] or [1], preview="--final" not in sys.argv)
