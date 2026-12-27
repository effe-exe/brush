"""Sculpt organic shapes from soft blobs: faces, hands, beasts, rocks. Needs numpy and scikit-image.

    c = sculpt.Clay(size=.05)
    c.ball((0, 0, 0), (1, .9, 1.2)); c.limb((0, 0, 1), (0, -.5, 2), .3, .2)
    c.carve((.3, -.8, .3), (.2, .2, .1)); o = c.mesh("head", mat)
Parts melt into each other over `soft`. carve() takes clay away. Order matters: add, then carve, then add details.
"""
import math
import numpy as np, bpy
import paint as P


class Clay:
    def __init__(s, size=.05, soft=.15):
        s.h, s.soft, s.ops, s.fine = size, soft, [], []
    def ball(s, at, r, soft=None, turn=0.):
        r = (r,) * 3 if isinstance(r, (int, float)) else r; s.ops.append(("+", "b", at, r, s.soft if soft is None else soft, turn)); return s
    def limb(s, a, b, ra, rb=None, soft=None):
        s.ops.append(("+", "l", (a, b), (ra, ra if rb is None else rb), s.soft if soft is None else soft, 0)); return s
    def carve(s, at, r, soft=.06, turn=0.):
        r = (r,) * 3 if isinstance(r, (int, float)) else r; s.ops.append(("-", "b", at, r, soft, turn)); return s
    def groove(s, a, b, r, soft=.04):
        s.ops.append(("-", "l", (a, b), (r, r), soft, 0)); return s
    def both(s, f, *points, **k):
        """same call left and right: c.both("ball", (.3, 0, 0), .1)"""
        for x in (1, -1):
            args = [((p[0] * x, p[1], p[2]) if isinstance(p, tuple) and i < k.get("places", 1) else p) for i, p in enumerate(points)]
            kw = {a: b for a, b in k.items() if a != "places"}
            if "turn" in kw: kw["turn"] = kw["turn"] * x
            getattr(s, f)(*args, **kw)
        return s

    def wrinkle(s, depth, size, stretch=(1, 1, 1), sharp=True):
        """folds and pores all over. Call it two or three times, from big folds to small ones. Clay shows them, paint loves them."""
        s.fine.append((depth, size, stretch, sharp)); return s

    def field(s):
        lo, hi = np.full(3, 1e9), np.full(3, -1e9)
        for sign, kind, at, r, k, _ in s.ops:
            if sign == "-": continue
            pts = np.array(at if kind == "l" else [at], float); R = max(r) + k
            lo, hi = np.minimum(lo, pts.min(0) - R), np.maximum(hi, pts.max(0) + R)
        lo -= 3 * s.h; n = np.ceil((hi - lo) / s.h).astype(int) + 4
        if n.prod() > 6e7: raise ValueError(f"too fine: {n.prod() / 1e6:.0f} million cells. Raise size.")
        ax = [lo[i] + s.h * np.arange(n[i], dtype=np.float32) for i in range(3)]
        D = np.full(n, 1e3, np.float32)
        for sign, kind, at, r, k, turn in s.ops:
            pts = np.array(at if kind == "l" else [at], float); R = max(r) + k * 2 + 3 * s.h
            i0 = np.clip(((pts.min(0) - R - lo) / s.h).astype(int), 0, n); i1 = np.clip(((pts.max(0) + R - lo) / s.h).astype(int) + 2, 0, n)
            if (i1 <= i0).any(): continue
            X, Y, Z = np.meshgrid(*[ax[i][i0[i]:i1[i]].astype(np.float32) for i in range(3)], indexing="ij", sparse=True)
            if kind == "b":
                x, y, z = X - at[0], Y - at[1], Z - at[2]
                if turn: c, q = math.cos(turn), math.sin(turn); x, z = x * c + z * q, -x * q + z * c      # turn around the axis you look along
                a, b, c = r; q0 = np.sqrt((x / a) ** 2 + (y / b) ** 2 + (z / c) ** 2); q1 = np.sqrt((x / a ** 2) ** 2 + (y / b ** 2) ** 2 + (z / c ** 2) ** 2)
                d = q0 * (q0 - 1) / np.maximum(q1, 1e-6)
            else:
                a, b = pts; u = b - a; L = float(u @ u) + 1e-9
                t = np.clip(((X - a[0]) * u[0] + (Y - a[1]) * u[1] + (Z - a[2]) * u[2]) / L, 0, 1)
                d = np.sqrt((X - a[0] - t * u[0]) ** 2 + (Y - a[1] - t * u[1]) ** 2 + (Z - a[2] - t * u[2]) ** 2) - (r[0] + (r[1] - r[0]) * t)
            box = tuple(slice(i0[i], i1[i]) for i in range(3)); e = D[box]; k = max(k, 1e-4)
            if sign == "+": h = np.clip(.5 + .5 * (e - d) / k, 0, 1); D[box] = e + (d - e) * h - k * h * (1 - h)
            else: h = np.clip(.5 - .5 * (e + d) / k, 0, 1); D[box] = e + (-d - e) * h + k * h * (1 - h)
        from scipy.ndimage import zoom
        for j, (depth, size, st, sharp) in enumerate(s.fine):
            g = [max(4, int(n[i] * s.h / (size * st[i])) + 3) for i in range(3)]
            q = zoom(np.random.default_rng(j + 3).standard_normal(g).astype(np.float32), [n[i] / g[i] for i in range(3)], order=2, mode="nearest", grid_mode=True)[:n[0], :n[1], :n[2]]
            q = np.pad(q, [(0, n[i] - q.shape[i]) for i in range(3)], mode="edge"); near = np.abs(D) < depth * 3 + 3 * s.h
            D[near] += depth * (np.clip(1 - np.abs(q[near]) * 2.2, 0, 1) if sharp else q[near] * .5)
        return D, lo

    def mesh(s, name, mat=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=1., parent=None):
        from skimage.measure import marching_cubes
        D, lo = s.field(); V, F, _, _ = marching_cubes(D, 0., spacing=(s.h,) * 3); V = V + lo
        me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F[:, ::-1].tolist()); me.shade_smooth()
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent, o.location, o.rotation_euler, o.scale = parent, loc, rot, (scale,) * 3
        a, b, c = (V[F[:, ::-1][:, i]] for i in range(3))
        if np.einsum("ij,ij->", a, np.cross(b, c)) < 0: me.flip_normals()          # volume below zero: inside out
        return P.give(o, mat) if mat else P.glue(o)
