"""kit.py - small geometry toolkit for the toy villa.

Everything is generated with numpy and gathered in a Batch (one mesh per moving group, many
materials). Every primitive carries exact smooth normals, so each edge is really rounded and
catches the light like a painted wooden or moulded part.
"""
import math
from contextlib import contextmanager

import bpy
import numpy as np
from mathutils.geometry import tessellate_polygon

TAU = math.tau


# ------------------------------------------------------------------ colour
def lin(hexstr):
    """#rrggbb (sRGB) -> linear rgb tuple."""
    h = hexstr.lstrip('#')
    c = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.0
    return tuple(np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4))


def norm(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v) + 1e-12)


def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


# ------------------------------------------------------------------ batch
class Batch:
    def __init__(self, name, mats):
        self.name, self.mats = name, mats      # mats: dict name -> bpy material
        self.V, self.N, self.T, self.F = [], [], [], []
        self.count = 0
        self.zone = None                             # optional function: points -> room number
        self.slot = {}
        self.stack = [np.eye(4)]

    # transforms -----------------------------------------------------------
    @contextmanager
    def m(self, M):
        self.stack.append(self.stack[-1] @ M)
        try:
            yield self
        finally:
            self.stack.pop()

    def at(self, x=0, y=0, z=0, rz=0, rx=0, ry=0, s=1.0):
        """Translate, then rotate (degrees), then scale (number or 3 numbers)."""
        cz, sz = math.cos(math.radians(rz)), math.sin(math.radians(rz))
        cx, sx = math.cos(math.radians(rx)), math.sin(math.radians(rx))
        cy, sy = math.cos(math.radians(ry)), math.sin(math.radians(ry))
        Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
        Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
        Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
        M = np.eye(4)
        M[:3, :3] = Rz @ Ry @ Rx @ np.diag(np.broadcast_to(np.asarray(s, float), 3))
        M[:3, 3] = (x, y, z)
        return self.m(M)

    def frame(self, origin, ex, ey):
        """Local x -> ex, local y -> ey, local z -> ex x ey."""
        ex, ey = norm(ex), norm(ey)
        M = np.eye(4)
        M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = ex, ey, np.cross(ex, ey), origin
        return self.m(M)

    def world(self, p):
        return (self.stack[-1] @ np.r_[np.asarray(p, float), 1.0])[:3]

    # adding ---------------------------------------------------------------
    def add(self, V, N, faces, mat, tint=1.0):
        V, N = np.asarray(V, float), np.asarray(N, float)
        M = self.stack[-1]
        R = M[:3, :3]
        V = V @ R.T + M[:3, 3]
        N = N @ np.linalg.inv(R)          # inverse transpose, row vectors
        N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
        flip = np.linalg.det(R) < 0
        if mat not in self.slot:
            self.slot[mat] = len(self.slot)
        self.V.append(V)
        self.N.append(N)
        self.T.append(np.broadcast_to(np.asarray(tint, float), len(V)).copy())
        if not isinstance(faces, (list, tuple)):
            faces = [faces]
        for f in faces:
            f = np.asarray(f, int)
            if f.size == 0:
                continue
            if flip:
                f = f[:, ::-1]
            self.F.append((f + self.count, self.slot[mat]))
        self.count += len(V)

    def build(self, parent=None, coll=None):
        if not self.V:
            return None
        V, N, T = np.concatenate(self.V), np.concatenate(self.N), np.concatenate(self.T)
        loops = np.concatenate([f.ravel() for f, _ in self.F]).astype(np.int32)
        sizes = np.concatenate([np.full(len(f), f.shape[1]) for f, _ in self.F])
        midx = np.concatenate([np.full(len(f), m) for f, m in self.F]).astype(np.int32)
        starts = np.r_[0, np.cumsum(sizes)[:-1]].astype(np.int32)
        me = bpy.data.meshes.new(self.name)
        me.vertices.add(len(V))
        me.vertices.foreach_set('co', V.astype(np.float32).ravel())
        me.loops.add(len(loops))
        me.loops.foreach_set('vertex_index', loops)
        me.polygons.add(len(starts))
        me.polygons.foreach_set('loop_start', starts)
        for name in self.slot:
            me.materials.append(self.mats[name])
        me.polygons.foreach_set('material_index', midx)
        me.polygons.foreach_set('use_smooth', np.ones(len(starts), bool))
        a = me.attributes.new('tint', 'FLOAT', 'POINT')
        a.data.foreach_set('value', T.astype(np.float32))
        if self.zone is not None:                    # which room does each point belong to
            a = me.attributes.new('room', 'FLOAT', 'POINT')
            a.data.foreach_set('value', self.zone(V).astype(np.float32))
        me.update(calc_edges=True)
        me.normals_split_custom_set_from_vertices(N.astype(np.float32).tolist())
        ob = bpy.data.objects.new(self.name, me)
        (coll or bpy.context.scene.collection).objects.link(ob)
        if parent is not None:
            ob.parent = parent
        return ob


# ------------------------------------------------------------------ rounded box
_RB = {}


def _rb(k):
    if k in _RB:
        return _RB[k]
    S, N, Q, T = [], [], [], []
    base = 0
    if k == 0:                                      # chamfered box, face normals blended over chamfer
        idx = {}
        for c in range(3):
            a, b = (c + 1) % 3, (c + 2) % 3
            for s in (-1, 1):
                ids = []
                for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    sg = np.zeros(3); sg[a], sg[b], sg[c] = sa, sb, s
                    n = np.zeros(3); n[c] = s
                    S.append(sg); N.append(n); idx[(c, tuple(sg))] = len(S) - 1; ids.append(len(S) - 1)
                Q.append(ids if s > 0 else ids[::-1])
        for c in range(3):                           # edges parallel to axis c
            a, b = (c + 1) % 3, (c + 2) % 3
            for sa in (-1, 1):
                for sb in (-1, 1):
                    def g(ax, sc):
                        sg = [0, 0, 0]; sg[a], sg[b], sg[c] = sa, sb, sc
                        return idx[(ax, tuple(float(v) for v in sg))]
                    q = [g(a, -1), g(b, -1), g(b, 1), g(a, 1)]
                    Q.append(q[::-1] if sa * sb > 0 else q)
        for sx in (-1., 1.):
            for sy in (-1., 1.):
                for sz in (-1., 1.):
                    t = [idx[(c, (sx, sy, sz))] for c in range(3)]
                    T.append(t if sx * sy * sz > 0 else t[::-1])
    else:
        ang = np.radians(np.linspace(0, 45, k + 1))
        prm = [(-1, -math.tan(a)) for a in ang[::-1]] + [(1, math.tan(a)) for a in ang]
        m = len(prm)
        for c in range(3):
            a, b = (c + 1) % 3, (c + 2) % 3
            for s in (-1, 1):
                for sb, tb in prm:
                    for sa, ta in prm:
                        sg = np.zeros(3); sg[a], sg[b], sg[c] = sa, sb, s
                        n = np.zeros(3); n[a], n[b], n[c] = ta, tb, s
                        S.append(sg); N.append(n / np.linalg.norm(n))
                for j in range(m - 1):
                    for i in range(m - 1):
                        q = [base + j * m + i, base + j * m + i + 1, base + (j + 1) * m + i + 1, base + (j + 1) * m + i]
                        Q.append(q if s > 0 else q[::-1])
                base += m * m
    S, N, Q, T = np.array(S, float), np.array(N, float), np.array(Q, int), np.array(T, int).reshape(-1, 3)
    P = S * 0.8 + N * 0.2 if k else S - S * 0.2 * (1 - np.abs(N))
    for F in (Q, T):                                 # make every face look outward
        if len(F):
            fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
            bad = (fn * P[F].mean(1)).sum(1) < 0
            F[bad] = F[bad][:, ::-1]
    _RB[k] = (S, N, Q, T)
    return _RB[k]


def rbox(b, c, size, mat, r=0.05, k=1, tint=1.0):
    """Rounded box: centre c, full size, edge radius r, k segments per half edge arc (0 = soft chamfer)."""
    S, N, Q, T = _rb(k)
    h = np.asarray(size, float) / 2
    r = min(r, 0.49 * 2 * h.min())
    if k == 0:
        V = S * h - S * r * (1 - np.abs(N))
        b.add(V + np.asarray(c, float), N, [Q, T], mat, tint)
    else:
        b.add(S * (h - r) + N * r + np.asarray(c, float), N, Q, mat, tint)


def box(b, x0, x1, y0, y1, z0, z1, mat, r=0.05, k=1, tint=1.0):
    rbox(b, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), mat, r, k, tint)


def beam(b, p0, p1, w, h, mat, up=(0, 0, 1), r=0.03, k=0, ext=0.0, tint=1.0):
    """Box running from p0 to p1; w = sideways width, h = height along 'up'."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0
    L = np.linalg.norm(d)
    d = d / L
    up = np.asarray(up, float)
    side = np.cross(up, d)
    if np.linalg.norm(side) < 1e-6:
        side = np.cross((0, 1, 0), d)
    side = norm(side)
    up2 = np.cross(d, side)
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = d, side, up2, (p0 + p1) / 2
    with b.m(M):
        rbox(b, (0, 0, 0), (L + 2 * ext, w, h), mat, r, k, tint)


# ------------------------------------------------------------------ polygons
def area2(p):
    x, y = p[:, 0], p[:, 1]
    return 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)


def fillet(poly, rc, k=2, ccw=True):
    """Round polygon corners. Returns points and outward 2D normals (outward = away from solid)."""
    p = np.asarray(poly, float)
    if (area2(p) > 0) != ccw:
        p = p[::-1]
    n = len(p)
    P, N = [], []
    for i in range(n):
        a, o, c = p[i - 1], p[i], p[(i + 1) % n]
        d0, d1 = o - a, c - o
        l0, l1 = np.linalg.norm(d0), np.linalg.norm(d1)
        d0, d1 = d0 / l0, d1 / l1
        n0, n1 = np.array([d0[1], -d0[0]]), np.array([d1[1], -d1[0]])
        cr = d0[0] * d1[1] - d0[1] * d1[0]
        th = math.atan2(cr, float(np.clip(d0 @ d1, -1, 1)))
        if abs(th) < 0.02:
            P.append(o); N.append(norm(n0 + n1)); continue
        t = min(rc * abs(math.tan(th / 2)), 0.46 * min(l0, l1))
        r = t / abs(math.tan(th / 2))
        sgn = 1 if th > 0 else -1
        cen = o - d0 * t - n0 * r * sgn
        a0 = math.atan2(n0[1], n0[0])
        m = max(1, int(math.ceil(k * abs(th) / (math.pi / 2))))
        for j in range(m + 1):
            aa = a0 + th * j / m
            nn = np.array([math.cos(aa), math.sin(aa)])
            P.append(cen + nn * r * sgn); N.append(nn)
    return np.array(P), np.array(N)


def prism(b, outer, z0, z1, mat, holes=(), r=0.05, rc=None, k=2, tint=1.0, caps=(True, True), hole_rc=None):
    """Extruded polygon (with holes) between z0 and z1 in the local frame, all edges rounded."""
    rc = max(r * 1.02, rc if rc is not None else r * 1.3)
    r = min(r, 0.49 * abs(z1 - z0))
    hrc = max(r * 1.02, hole_rc if hole_rc is not None else rc)
    loops = [fillet(outer, rc, k, True)] + [fillet(h, hrc, k, False) for h in holes]
    m = max(1, k)
    V, N, quads, top, bot = [], [], [], [], []
    base = 0
    for P, NN in loops:
        n = len(P)
        rings = []
        for z, sg in ((z1, 1), (z0, -1)):
            rr = []
            for j in range(m + 1):
                f = j / m * math.pi / 2
                pts = np.c_[P - NN * r * (1 - math.sin(f)), np.full(n, z - sg * r * (1 - math.cos(f)))]
                nn = np.c_[NN * math.sin(f), np.full(n, sg * math.cos(f))]
                V.append(pts); N.append(nn); rr.append(base); base += n
            rings.append(rr)
        seq = rings[0] + rings[1][::-1]
        i = np.arange(n); i2 = (i + 1) % n
        for a, c in zip(seq[:-1], seq[1:]):
            quads.append(np.c_[a + i, c + i, c + i2, a + i2])
        top.append((rings[0][0], n)); bot.append((rings[1][0], n))
    V, N = np.concatenate(V), np.concatenate(N)
    tris = []
    for sel, up, on in ((top, True, caps[1]), (bot, False, caps[0])):
        if not on:
            continue
        polys = [[(float(V[s + i, 0]), float(V[s + i, 1]), 0.0) for i in range(n)] for s, n in sel]
        idx = np.concatenate([np.arange(s, s + n) for s, n in sel])
        t = np.array(tessellate_polygon(polys), int)
        if len(t) == 0:
            continue
        g = idx[t]
        a = V[g[:, 1]] - V[g[:, 0]]; c = V[g[:, 2]] - V[g[:, 0]]
        z = a[:, 0] * c[:, 1] - a[:, 1] * c[:, 0]
        g = g[np.abs(z) > 1e-12]; z = z[np.abs(z) > 1e-12]
        wrong = (z > 0) != up
        g[wrong] = g[wrong][:, ::-1]
        tris.append(g)
    b.add(V, N, [np.concatenate(quads)] + tris, mat, tint)


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def clip_convex(poly, clip):
    """Clip polygon by a convex CCW polygon (Sutherland-Hodgman)."""
    out = [np.asarray(p, float) for p in poly]
    c = np.asarray(clip, float)
    if area2(c) < 0:
        c = c[::-1]
    for i in range(len(c)):
        a, e = c[i], c[(i + 1) % len(c)] - c[i]
        side = lambda q: e[0] * (q[1] - a[1]) - e[1] * (q[0] - a[0])
        res = []
        for j in range(len(out)):
            p, q = out[j - 1], out[j]
            sp, sq = side(p), side(q)
            if (sp >= 0) != (sq >= 0):
                res.append(p + (q - p) * sp / (sp - sq))
            if sq >= 0:
                res.append(q)
        out = res
        if not out:
            return []
    res = []
    for p in out:                                    # drop doubled points
        if not res or np.linalg.norm(p - res[-1]) > 1e-4:
            res.append(p)
    if len(res) > 1 and np.linalg.norm(res[0] - res[-1]) < 1e-4:
        res.pop()
    return res


def inset_convex(poly, d):
    p = np.asarray(poly, float)
    if area2(p) < 0:
        p = p[::-1]
    big = p
    for i in range(len(p)):
        a, q = p[i], p[(i + 1) % len(p)]
        e = norm(q - a); n = np.array([-e[1], e[0]])
        o = a + n * d
        big = clip_convex(big, [o - e * 1e3, o + e * 1e3, o + e * 1e3 + n * 1e3, o - e * 1e3 + n * 1e3])
        if len(big) == 0:
            return []
        big = np.array(big)
    return [tuple(q) for q in big]


def grid_panes(poly, xs, ys, bar, border, min_area=0.03):
    """Panes (holes) of a grid frame inside a convex polygon. xs, ys: mullion centre lines."""
    inner = inset_convex(poly, border)
    P = np.array(inner)
    if len(P) < 3:
        return []
    xs = [P[:, 0].min() - 1] + sorted(x for x in xs) + [P[:, 0].max() + 1]
    ys = [P[:, 1].min() - 1] + sorted(y for y in ys) + [P[:, 1].max() + 1]
    out = []
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            x0, x1 = xs[i] + bar / 2, xs[i + 1] - bar / 2
            y0, y1 = ys[j] + bar / 2, ys[j + 1] - bar / 2
            if x1 <= x0 or y1 <= y0:
                continue
            q = clip_convex(rect(x0, x1, y0, y1), inner)
            if len(q) >= 3 and abs(area2(np.array(q))) > min_area:
                out.append([tuple(v) for v in q])
    return out


def spans(poly, holes, x):
    """Intervals of y inside polygon minus holes on the vertical line at x."""
    def cuts(p):
        ys = []
        p = np.asarray(p, float)
        for i in range(len(p)):
            a, c = p[i], p[(i + 1) % len(p)]
            if (a[0] <= x) != (c[0] <= x):
                ys.append(a[1] + (c[1] - a[1]) * (x - a[0]) / (c[0] - a[0]))
        return sorted(ys)
    ys = sorted(sum([cuts(p) for p in [poly] + list(holes)], []))
    return [(ys[i], ys[i + 1]) for i in range(0, len(ys) - 1, 2)]


# ------------------------------------------------------------------ round things
def lathe(b, prof, mat, seg=24, tint=1.0, smooth_all=True, c=(0, 0, 0)):
    """Surface of revolution around local z. prof: list of (radius, z) from bottom to top."""
    p = np.asarray(prof, float)
    d = np.gradient(p, axis=0)
    nr, nz = d[:, 1], -d[:, 0]
    ln = np.hypot(nr, nz) + 1e-9
    nr, nz = nr / ln, nz / ln
    a = np.linspace(0, TAU, seg, endpoint=False)
    ca, sa = np.cos(a), np.sin(a)
    m = len(p)
    V = np.stack([np.outer(p[:, 0], ca), np.outer(p[:, 0], sa), np.repeat(p[:, 1:2], seg, 1)], -1).reshape(-1, 3)
    N = np.stack([np.outer(nr, ca), np.outer(nr, sa), np.repeat(nz[:, None], seg, 1)], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(m - 1), np.arange(seg), indexing='ij')
    i, j = i.ravel(), j.ravel()
    j2 = (j + 1) % seg
    Q = np.c_[i * seg + j, i * seg + j2, (i + 1) * seg + j2, (i + 1) * seg + j]
    b.add(V + np.asarray(c, float), N, Q, mat, tint)


def round_profile(r0, r1, h, e, n=3):
    """Profile of a (tapered) cylinder with rounded rims: r0 bottom, r1 top, height h, edge radius e."""
    e = min(e, 0.49 * h, 0.98 * max(min(r0, r1), 1e-3))
    pts = [(0.0, 0.0)]
    for j in range(n + 1):
        f = j / n * math.pi / 2
        pts.append((r0 - e + e * math.sin(f), e - e * math.cos(f)))
    for j in range(n + 1):
        f = j / n * math.pi / 2
        pts.append((r1 - e + e * math.cos(f), h - e + e * math.sin(f)))
    pts.append((0.0, h))
    return pts


def cyl(b, c, r0, h, mat, r1=None, e=0.03, seg=20, n=3, tint=1.0):
    """Upright cylinder / cone standing at c."""
    lathe(b, round_profile(r0, r0 if r1 is None else r1, h, e, n), mat, seg, tint, c=c)


def rod(b, p0, p1, r, mat, seg=8, r1=None, tint=1.0, e=None):
    """Cylinder between two points."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0
    L = np.linalg.norm(d)
    d = d / L
    up = np.array([0, 0, 1.0]) if abs(d[2]) < 0.95 else np.array([1.0, 0, 0])
    x = norm(np.cross(up, d)); y = np.cross(d, x)
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, d, p0
    with b.m(M):
        lathe(b, round_profile(r, r if r1 is None else r1, L, r * 0.4 if e is None else e, 2), mat, seg, tint)


def tube(b, pts, r, mat, seg=8, tint=1.0, closed=False):
    """Round tube along a polyline (already smooth)."""
    P = np.asarray(pts, float)
    n = len(P)
    if closed:
        D = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    else:
        D = np.gradient(P, axis=0)
    D /= np.linalg.norm(D, axis=1, keepdims=True) + 1e-12
    ref = np.array([0, 0, 1.0]) if abs(D[0][2]) < 0.9 else np.array([1.0, 0, 0])
    X = norm(np.cross(ref, D[0]))
    a = np.linspace(0, TAU, seg, endpoint=False)
    V, N = [], []
    for i in range(n):
        X = X - D[i] * (X @ D[i]); X = norm(X)
        Y = np.cross(D[i], X)
        nn = np.outer(np.cos(a), X) + np.outer(np.sin(a), Y)
        V.append(P[i] + nn * r); N.append(nn)
    V, N = np.concatenate(V), np.concatenate(N)
    m = n if closed else n - 1
    i, j = np.meshgrid(np.arange(m), np.arange(seg), indexing='ij')
    i, j = i.ravel(), j.ravel(); j2 = (j + 1) % seg; i2 = (i + 1) % n
    Q = np.c_[i * seg + j, i * seg + j2, i2 * seg + j2, i2 * seg + j]
    b.add(V, N, Q, mat, tint)
    if not closed:
        for e, s in ((0, -1), (n - 1, 1)):
            sphere(b, P[e], r, mat, 2, tint)


# ------------------------------------------------------------------ spheres and blobs
_ICO = {}


def ico(sub):
    if sub in _ICO:
        return _ICO[sub]
    t = (1 + 5 ** 0.5) / 2
    V = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
         (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6),
         (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10),
         (8, 6, 7), (9, 8, 1)]
    V = np.array(V, float); V /= np.linalg.norm(V, axis=1, keepdims=True)
    F = np.array(F, int)
    for _ in range(sub):
        E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), axis=1)
        U, inv = np.unique(E, axis=0, return_inverse=True)
        inv = inv.ravel()
        mid = V[U[:, 0]] + V[U[:, 1]]; mid /= np.linalg.norm(mid, axis=1, keepdims=True)
        m = len(F); a, c, d = inv[:m] + len(V), inv[m:2 * m] + len(V), inv[2 * m:] + len(V)
        V = np.concatenate([V, mid])
        F = np.concatenate([np.c_[F[:, 0], a, d], np.c_[F[:, 1], c, a], np.c_[F[:, 2], d, c], np.c_[a, c, d]])
    _ICO[sub] = (V, F)
    return V, F


def sphere(b, c, r, mat, sub=3, tint=1.0):
    V, F = ico(sub)
    r = np.broadcast_to(np.asarray(r, float), 3)
    b.add(V * r + np.asarray(c, float), V / r, F, mat, tint)


def mesh_normals(V, F):
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    N = np.zeros_like(V)
    for i in range(3):
        np.add.at(N, F[:, i], fn)
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)


def puff(b, c, radius, mat, rng, lobes=26, lobe=(0.30, 0.46), sub=5, squash=(1, 1, 0.86), sharp=14.0, tint=1.0,
         flat_bottom=None, shade=0.10):
    """A tree crown or bush: many small spheres on a big one, blended softly into one plump shape."""
    D, F = ico(sub)
    n = lobes
    i = np.arange(n) + 0.5
    ph = np.arccos(1 - 2 * i / n); th = math.pi * (1 + 5 ** 0.5) * i
    C = np.c_[np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)]
    C += rng.normal(0, 0.10, C.shape); C /= np.linalg.norm(C, axis=1, keepdims=True)
    rad = rng.uniform(*lobe, n)
    dist = 0.98 - rad * rng.uniform(0.62, 0.95, n)
    C = C * dist[:, None]
    dc = D @ C.T
    disc = dc ** 2 - (C ** 2).sum(1) + rad ** 2
    R = np.where(disc > 0, dc + np.sqrt(np.maximum(disc, 0)), 0.0)
    R = np.concatenate([R, np.full((len(D), 1), 0.70)], 1)
    m = R.max(1, keepdims=True)
    rr = (np.log(np.exp(sharp * (R - m)).sum(1)) / sharp + m[:, 0])
    V = D * rr[:, None] * np.asarray(squash, float)
    if flat_bottom is not None:
        lo = V[:, 2] < flat_bottom
        V[lo, 2] = flat_bottom + (V[lo, 2] - flat_bottom) * 0.25
    N = mesh_normals(V, F)
    depth = (rr - rr.min()) / (rr.max() - rr.min() + 1e-9)
    b.add(V * radius + np.asarray(c, float), N, F, mat, tint * (1 - shade + 2 * shade * depth))


def rock(b, c, size, mat, rng, sub=3, tint=1.0, rough=0.13):
    V, F = ico(sub)
    P = V.copy()
    for _ in range(7):
        n = norm(rng.normal(size=3)); d = rng.uniform(0.55, 0.88)
        s = P @ n - d
        P = P - np.outer(np.maximum(s, 0) * 0.92, n)      # soft facets
    P = P * (1 + rough * (P @ rng.normal(size=3))[:, None] * 0.35)
    P = P * np.broadcast_to(np.asarray(size, float), 3)
    a = rng.uniform(0, TAU)
    R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    P = P @ R.T
    b.add(P + np.asarray(c, float), mesh_normals(P, F), F, mat, tint)


def cushion(b, c, size, mat, tint=1.0, sub=4, p=3.2, rz=0, rx=0, ry=0):
    """Plump cushion / pillow: a superellipsoid, fuller in the middle."""
    V, F = ico(sub)
    q = np.abs(V) ** p
    q[:, 2] = np.abs(V[:, 2]) ** 2.2
    s = q.sum(1) ** (-1 / p)
    P = V * s[:, None] * np.asarray(size, float) / 2
    with b.at(*c, rz=rz, rx=rx, ry=ry):
        b.add(P, mesh_normals(P, F), F, mat, tint)


def ribbon_wave(b, x0, x1, z0, z1, mat, amp=0.07, wl=0.32, th=0.035, tint=1.0, gather=0.0, n_per=10):
    """Curtain in the local XZ plane: a wavy sheet hanging from z1 to z0 (local y is the wave)."""
    L = x1 - x0
    m = max(8, int(L / wl * n_per))
    x = np.linspace(x0, x1, m)
    y = amp * np.sin((x - x0) / wl * TAU)
    dy = amp * TAU / wl * np.cos((x - x0) / wl * TAU)
    n = np.c_[dy, -np.ones(m)]; n /= np.linalg.norm(n, axis=1, keepdims=True)
    P = np.c_[np.r_[x + n[:, 0] * th / 2, (x - n[:, 0] * th / 2)[::-1]], np.r_[y + n[:, 1] * th / 2, (y - n[:, 1] * th / 2)[::-1]]]
    N = np.r_[n, -n[::-1]]
    k = len(P)
    V = np.r_[np.c_[P, np.full(k, z0)], np.c_[P, np.full(k, z1)]]
    NN = np.tile(np.c_[N, np.zeros(k)], (2, 1))
    i = np.arange(k); i2 = (i + 1) % k
    Q = np.c_[i, i2, i2 + k, i + k]
    f = np.cross(V[Q[0, 1]] - V[Q[0, 0]], V[Q[0, 3]] - V[Q[0, 0]])
    if f @ NN[0] < 0:
        Q = Q[:, ::-1]
    b.add(V, NN, Q, mat, tint)


def catenary(p0, p1, sag, n=24):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    t = np.linspace(0, 1, n)
    P = p0 + (p1 - p0) * t[:, None]
    P[:, 2] -= sag * 4 * t * (1 - t)
    return P


def bezier(p0, p1, p2, p3, n=16):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = (np.asarray(p, float) for p in (p0, p1, p2, p3))
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3
