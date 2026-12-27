"""Simple shapes that are never perfectly straight. A painted look needs shapes that look made by hand."""
import bpy, bmesh, math
from mathutils import Vector, noise
import paint as P

TAU = math.tau


def _add(me, name, mat, loc, rot, parent, smooth, wob, hard=50):
    if wob:
        off = Vector((P.hash_(name) % 31, P.hash_(name) % 37, 0))
        for v in me.vertices: v.co += noise.noise_vector(v.co * (1.6 / P.UNIT * 2) + off) * wob * P.UNIT
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if smooth: me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(hard))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.parent, o.location, o.rotation_euler = parent, loc, rot
    return P.give(o, mat) if mat else P.glue(o)


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); o.location, o.parent = loc, parent; return o


def lathe(name, profile, mat, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, n=48, squash=(1, 1), arc=1., wob=.003):
    """profile = [(radius, height), ...] from bottom to top, turned around Z. squash flattens x or y. arc < 1 leaves it open."""
    pr = _smooth(profile); V = []; F = []; m = n if arc >= 1 else n + 1
    for r, z in pr:
        for i in range(m):
            a = TAU * arc * i / n - math.pi / 2 - (TAU * arc / 2 if arc < 1 else 0); V.append((r * math.cos(a) * squash[0], r * math.sin(a) * squash[1], z))
    for j in range(len(pr) - 1):
        for i in range(n if arc < 1 else m): F.append((j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i))
    if arc >= 1:
        if pr[0][0] > 1e-4: F.append(tuple(range(m)))
        if pr[-1][0] > 1e-4: F.append(tuple((len(pr) - 1) * m + i for i in range(m)))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); return _add(me, name, mat, loc, rot, parent, True, wob)


def _smooth(p, k=5):
    """points given twice stay sharp; the rest become a soft curve"""
    if len(p) < 3: return [(a[0] + (b[0] - a[0]) * i / 4, a[1] + (b[1] - a[1]) * i / 4) for a, b in zip(p, p[1:]) for i in range(4)] + [p[-1]]
    out = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        if b == c: continue
        for s in range(k):
            t = s / k; out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    out.append(p[-1]); return [(max(r, 0), z) for r, z in out]


def box(name, size, mat, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, bevel=.08, taper=1., wob=.004, cuts=3):
    """bevel is a share of the shortest side; taper is how wide the top is compared with the bottom"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    for v in bm.verts:
        k = 1 + (taper - 1) * (v.co.z + .5); v.co = Vector((v.co.x * size[0] * k, v.co.y * size[1] * k, v.co.z * size[2]))
    ed = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .7]
    bmesh.ops.bevel(bm, geom=ed, offset=min(size) * bevel, segments=3, profile=.5, affect="EDGES")
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return _add(me, name, mat, loc, rot, parent, True, wob, 40)


def tube(name, points, r, mat, parent=None, taper=None, closed=False, wob=.001, n=10):
    """taper = (start, end) radius factors"""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", r, n // 3, True
    s = cu.splines.new("NURBS" if len(points) > 3 else "POLY"); s.points.add(len(points) - 1); s.use_cyclic_u, s.use_endpoint_u, s.order_u, s.resolution_u = closed, True, 4, 6
    for i, p in enumerate(points):
        s.points[i].co = (*p, 1); s.points[i].radius = 1 if not taper else taper[0] + (taper[1] - taper[0]) * i / (len(points) - 1)
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); o.parent = parent
    return P.give(o, mat)


def sheet(name, f, mat, nu=24, nv=24, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, thick=0., wob=.0):
    """f(u, v) gives a point, u and v from 0 to 1: cloth, sails, ground, cloaks, petals"""
    V = [f(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]
    F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); o = _add(me, name, mat, loc, rot, parent, True, wob, 180)
    if thick: q = o.modifiers.new("thick", "SOLIDIFY"); q.thickness, q.offset = thick, 0
    return o


def cut(name, outline, depth, mat, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, bevel=.01, wob=.002):
    """a flat outline [(x, z), ...] with some thickness: signs, blades, plates, leaves"""
    n = len(outline); V = [(x, y, z) for y in (-depth / 2, depth / 2) for x, z in outline]
    F = [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); o = _add(me, name, None, loc, rot, parent, True, 0, 30)
    if bevel: b = o.modifiers.new("bevel", "BEVEL"); b.width, b.segments, b.limit_method = bevel, 3, "ANGLE"
    return P.give(o, mat)
