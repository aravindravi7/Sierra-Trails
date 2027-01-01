"""house.py - the villa in four liftable parts: ground floor (stays in the base), first floor, loft, roof lid.

Every builder takes the context c: c.D dimensions, c.rng random source, c.base / c.first / c.loft / c.roof
geometry batches and the matching glass batches (c.base_g ...).
"""
import math

import numpy as np
from furniture import *
from kit import *


# ------------------------------------------------------------------ helpers
def facing(b, side, off=0.0):
    """Local frame of an upright wall: x to the right as seen from outside, y up, z outward."""
    ex = dict(front=(1, 0, 0), left=(0, -1, 0), right=(0, 1, 0), back=(-1, 0, 0))[side]
    o = (0, off, 0) if side in ('front', 'back') else (off, 0, 0)
    return b.frame(o, ex, (0, 0, 1))


def pane(g, poly, z, mat='glass'):
    p = np.asarray(poly, float)
    if area2(p) < 0:
        p = p[::-1]
    n = len(p)
    F = np.array([[0, i, i + 1] for i in range(1, n - 1)])
    g.add(np.c_[p, np.full(n, z)], np.tile((0, 0, 1.0), (n, 1)), F, mat)


def window(b, g, x0, x1, y0, y1, nx=2, ys=(), fr=0.12, mu=0.10, depth=0.16, mat='frame', z=0.0, xs=None):
    """Window or glazed door in a facing() frame: one moulded frame with real openings, one pane."""
    xs = [x0 + (x1 - x0) * i / nx for i in range(1, nx)] if xs is None else xs
    R = rect(x0, x1, y0, y1)
    prism(b, R, z - depth / 2, z + depth / 2, mat, grid_panes(R, xs, ys, mu, fr), r=0.028, rc=0.03, k=1)
    pane(g, rect(x0 + fr / 2, x1 - fr / 2, y0 + fr / 2, y1 - fr / 2), z)


def glazed(b, g, poly, xs, ys, z=0.0, fr=0.13, mu=0.085, depth=0.13, mat='steel'):
    """Glazed gable: any convex outline with a black steel grid."""
    prism(b, poly, z - depth / 2, z + depth / 2, mat, grid_panes(poly, xs, ys, mu, fr), r=0.022, rc=0.024, k=1)
    q = inset_convex(poly, fr / 2)
    pane(g, q, z)


def curtain(b, x0, x1, y0, y1, z, mat='curtain', amp=0.055, wl=0.27):
    with b.frame((0, 0, z), (1, 0, 0), (0, 0, -1)):
        ribbon_wave(b, x0, x1, y0, y1, mat, amp, wl, 0.03)


def stones(b, x0, x1, y0, y1, rng, holes=(), course=0.30, lens=(0.45, 1.0), z=0.0, th=0.10, mat='slate', r=0.032, var=0.13, gap=0.022, k=1):
    """Courses of little rounded stones on a facing() frame, leaving the holes (x0,x1,y0,y1) free."""
    cuts = sorted({y0, y1} | {v for h in holes for v in h[2:4] if y0 < v < y1})
    for a, c in zip(cuts[:-1], cuts[1:]):
        n = max(1, round((c - a) / course)); dy = (c - a) / n
        for j in range(n):
            ya, yb = a + j * dy, a + (j + 1) * dy
            free = [(x0, x1)]
            for h in holes:
                if h[2] < yb - 1e-4 and h[3] > ya + 1e-4:
                    free = [q for f in free for q in ((f[0], min(f[1], h[0])), (max(f[0], h[1]), f[1])) if q[1] - q[0] > 0.05]
            for fa, fb in free:
                x = fa
                first = True
                while x < fb - 1e-3:
                    L = rng.uniform(*lens) * (0.6 if first and j % 2 else 1.0); first = False
                    if fb - (x + L) < lens[0] * 0.6:
                        L = fb - x
                    d = th * rng.uniform(0.82, 1.18)
                    box(b, x + gap / 2, min(x + L, fb) - gap / 2, ya + gap / 2, yb - gap / 2, z - 0.06, z + d, mat, r, k, 1 + rng.uniform(-var, var))
                    x += L


def planks(b, x0, x1, y0, y1, z0, z1, rng, w=0.2, along='x', mat='timber', var=0.10, lens=(2.2, 4.2), gap=0.016, r=0.018, k=0):
    """Deck boards with small gaps and slightly different tones."""
    a0, a1, b0, b1 = (x0, x1, y0, y1) if along == 'x' else (y0, y1, x0, x1)
    n = max(1, round((b1 - b0) / w)); dw = (b1 - b0) / n
    for i in range(n):
        p = a0
        first = True
        while p < a1 - 1e-3:
            L = rng.uniform(*lens) * (rng.uniform(0.35, 1) if first else 1); first = False
            if a1 - (p + L) < lens[0] * 0.4:
                L = a1 - p
            q = (p + gap / 2, p + L - gap / 2, b0 + i * dw + gap / 2, b0 + (i + 1) * dw - gap / 2)
            if along == 'y':
                q = (q[2], q[3], q[0], q[1])
            box(b, *q, z0, z1, mat, r, k, 1 + rng.uniform(-var, var))
            p += L


def tiles(b, x0, x1, y0, y1, z0, z1, rng, s=0.8, mat='tile_dark', var=0.06, gap=0.02, r=0.02, sy=None):
    nx, ny = max(1, round((x1 - x0) / s)), max(1, round((y1 - y0) / (sy or s)))
    dx, dy = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            box(b, x0 + i * dx + gap / 2, x0 + (i + 1) * dx - gap / 2, y0 + j * dy + gap / 2, y0 + (j + 1) * dy - gap / 2, z0, z1, mat, r, 0, 1 + rng.uniform(-var, var))


def rail(b, pts, z, h=1.0, bars=4, step=1.6, top='timber', mat='steel', bar_r=0.026, post=0.085, topw=0.13, base=0.0, skip=()):
    """Slim balcony rail along a polyline of (x, y): steel posts and bars, timber handrail."""
    P = [np.array(p, float) for p in pts]
    for s in range(len(P) - 1):
        a, c = P[s], P[s + 1]
        L = np.linalg.norm(c - a); d = (c - a) / L
        n = max(1, round(L / step))
        for i in range(n + 1):
            if i == 0 and s > 0:
                continue
            q = a + d * L * i / n
            rbox(b, (q[0], q[1], z + base + (h - 0.05 - base) / 2), (post, post, h - 0.05 - base), mat, 0.02, 0)
        for j in range(bars):
            zz = z + 0.14 + (h - 0.24) * j / max(1, bars - 1) if bars > 1 else z + h / 2
            rod(b, (*a, zz), (*c, zz), bar_r, mat, 6)
        beam(b, (*a, z + h), (*c, z + h), topw, 0.085, top, r=0.03, k=1, ext=topw / 2)


def slope_ribs(b, poly, holes, y_of, step=0.58, w=0.13, h=0.085, mat='roof', margin=0.10, tint=1.10, x0=None):
    """Standing seams on a roof slab. poly in slab coordinates, ribs run along local y."""
    p = np.asarray(poly, float)
    lo, hi = p[:, 0].min(), p[:, 0].max()
    n = int((hi - lo) / step)
    off = (hi - lo - n * step) / 2
    for i in range(n + 1):
        x = lo + off + i * step
        for a, c in spans(poly, holes, x):
            # keep the whole width of the rib inside the slab
            for dx in (-w / 2, w / 2):
                s = [q for q in spans(poly, holes, x + dx) if min(q[1], c) - max(q[0], a) > 0.05]
                if s:
                    s = max(s, key=lambda q: min(q[1], c) - max(q[0], a)); a, c = max(a, s[0]), min(c, s[1])
            if c - a > 0.35:
                box(b, x - w / 2, x + w / 2, a + margin, c - margin, y_of - 0.03, y_of + h, mat, 0.04, 1, tint)


def pegs(b, pts, z, h=0.28, r=0.115):
    """Wooden dowels on the wall tops: hidden when the kit is closed, seen when it comes apart."""
    for x, y in pts:
        cyl(b, (x, y, z - 0.05), r, h + 0.05, 'timber_bright', e=0.03, seg=18)


# ------------------------------------------------------------------ ground floor
def ground_floor(c):
    b, g, D, rng = c.base, c.base_g, c.D, c.rng
    X0, X1, YF, ZG = D.X0, D.X1, D.YF, D.ZG
    top = -D.slab - 0.012                            # wall tops, just under the first floor slab
    YR = D.YR                                        # back wall of the ground floor rooms
    t = 0.30
    # floor plate with the sunken pit left open
    pit = D.pit
    for a in ((X0 + 0.1, pit[0], YF + 0.1, YR), (pit[1], X1 - 0.1, YF + 0.1, YR), (pit[0], pit[1], YF + 0.1, pit[2]), (pit[0], pit[1], pit[3], YR)):
        box(b, *a, ZG - 0.4, ZG - 0.03, 'soil', 0.02, 0)
    # --- slate front with three big openings
    wl, wc, wr = D.gf_left, D.gf_mid, D.gf_right
    holes = [rect(wl[0], wl[1], ZG + 0.22, -1.12), rect(wr[0], wr[1], ZG + 0.32, -1.12)]
    outer = [(X0 + 0.42, ZG - 0.25), (wc[0], ZG - 0.25), (wc[0], -0.86), (wc[1], -0.86), (wc[1], ZG - 0.25), (X1, ZG - 0.25), (X1, top), (X0 + 0.42, top)]
    with facing(b, 'front', YF):
        prism(b, outer, -t, -0.05, 'wall_cool', holes, r=0.03, rc=0.03, k=1)
        prism(b, [(x, min(y, top - 0.012)) for x, y in outer], -0.16, -0.035, 'slate_dark', holes, r=0.02, rc=0.02, k=1)
        hs = [(wl[0] - 0.02, wl[1] + 0.02, ZG + 0.2, -1.1), (wc[0], wc[1], -9, -0.86), (wr[0] - 0.02, wr[1] + 0.02, ZG + 0.3, -1.1)]
        stones(b, X0 + 0.46, X1, ZG - 0.25, top - 0.02, rng, hs, course=0.27, z=-0.02, th=0.085)
        # sills
        box(b, wl[0] - 0.12, wl[1] + 0.12, ZG + 0.06, ZG + 0.2, -0.1, 0.17, 'wall', 0.04, 1)
        box(b, wr[0] - 0.12, wr[1] + 0.12, ZG + 0.16, ZG + 0.3, -0.1, 0.17, 'wall', 0.04, 1)
    with facing(b, 'front', YF), facing(g, 'front', YF):
        window(b, g, wl[0], wl[1], ZG + 0.2, -1.1, 5, z=-0.1, fr=0.15, mu=0.12)
        window(b, g, wr[0], wr[1], ZG + 0.3, -1.1, 5, z=-0.1, fr=0.15, mu=0.12)
        for a, e in ((wl[0] + 0.15, wl[0] + 1.15), (wl[1] - 1.0, wl[1] - 0.12)):
            curtain(b, a, e, ZG + 0.1, -1.2, -0.42)
        for a, e in ((wr[0] + 0.12, wr[0] + 0.85), (wr[1] - 0.85, wr[1] - 0.12)):
            curtain(b, a, e, ZG + 0.1, -1.2, -0.42)
        # folding timber doors of the sunken living room: frame, then leaves half open
        fz = (ZG, -0.88)
        box(b, wc[0], wc[1], fz[1] - 0.16, fz[1], -0.24, 0.0, 'timber', 0.04, 1)
        for s in (0, 1):
            xx = wc[s]
            box(b, min(xx, xx + 0.14 * (1 - 2 * s)), max(xx, xx + 0.14 * (1 - 2 * s)), fz[0], fz[1], -0.24, 0.0, 'timber', 0.04, 1)
    zt = -1.06
    leaves = [(wc[0] + 0.16, 72), (wc[0] + 0.50, 108), (wc[1] - 0.16, 108), (wc[1] - 0.50, 72), (wc[1] - 0.84, 108)]
    for x, ang in leaves:
        with b.at(x, YF - 0.12, 0, rz=-ang), g.at(x, YF - 0.12, 0, rz=-ang):
            with b.frame((0, 0, 0), (1, 0, 0), (0, 0, 1)), g.frame((0, 0, 0), (1, 0, 0), (0, 0, 1)):
                window(b, g, 0, 0.82, ZG + 0.03, zt, 1, fr=0.12, depth=0.08, mat='timber')
    # --- white corner column, side walls
    box(b, X0 - 0.008, X0 + 0.44, YF - 0.008, YF + 0.5, ZG - 0.3, top + 0.006, 'wall', 0.06, 2)
    side = [rect(-D.gs_win[1], -D.gs_win[0], ZG + 0.3, -1.0)]
    with facing(b, 'left', X0), facing(g, 'left', X0):
        prism(b, rect(-YR - 0.3, -YF - 0.4, ZG - 0.3, top), -t, 0, 'wall', side, r=0.04, k=2)
        window(b, g, -D.gs_win[1], -D.gs_win[0], ZG + 0.3, -1.0, 3, z=-0.12, fr=0.14)
        curtain(b, -D.gs_win[1] + 0.1, -D.gs_win[1] + 0.8, ZG + 0.15, -1.1, -0.42)
    with facing(b, 'right', X1), facing(g, 'right', X1):
        wrz = (-2.3, 0.7)
        prism(b, rect(YF + 0.02, YR + 0.3, ZG - 0.3, top - 0.006), -t, -0.06, 'wall', [rect(wrz[0], wrz[1], ZG + 0.3, -1.1)], r=0.04, k=2)
        stones(b, YF + 0.02, 1.6, ZG - 0.25, top - 0.02, rng, [(wrz[0], wrz[1], ZG + 0.3, -1.1)], course=0.27, z=-0.03, th=0.085)
        window(b, g, wrz[0], wrz[1], ZG + 0.3, -1.1, 3, z=-0.12, fr=0.14)
    # --- back wall and the red earth the house is dug into
    box(b, X0 + 0.1, X1 - 0.1, YR, YR + 0.29, ZG - 0.3, top - 0.018, 'wall_cool', 0.05, 2)
    pegs(b, [(X0 + 0.2, YF + 0.26), (D.gp1 + 0.1, YF + 0.14), (D.gp2, YF + 0.14), (X1 - 0.2, YF + 0.16), (X0 + 0.16, YR + 0.12), (D.gp1, YR + 0.14), (D.gp2, YR + 0.14), (X1 - 0.18, YR + 0.12)], top)
    box(b, X0 + 0.05, X1 - 0.05, YR + 0.32, D.YB - 0.02, -1.2, top - 0.03, 'soil', 0.06, 2)
    for i in range(16):                              # a few stones in the cut earth
        rock(b, (rng.uniform(X0 + 0.6, X1 - 0.6), rng.uniform(YR + 0.7, D.YB - 0.5), top - 0.03), rng.uniform(0.09, 0.22) * np.array((1.2, 1, 0.5)), 'soil_dark', rng, 2, rng.uniform(0.9, 1.25))
    # --- partitions
    pz = ZG + D.low
    for px in (D.gp1, D.gp2):
        prism_wall(b, 'x', px, YF + 0.32, YR, ZG - 0.02, pz, gaps=[(-1.9, -0.9)])
    _bed3(c); _sunken(c); _bed4(c)
    _deck(c)


def prism_wall(b, axis, p, a0, a1, z0, z1, gaps=(), th=0.2, mat='wall_in'):
    """Low rounded partition (dollhouse height) with door gaps."""
    cuts = [a0] + [v for q in gaps for v in q] + [a1]
    for i in range(0, len(cuts), 2):
        a, c = cuts[i], cuts[i + 1]
        if c - a < 0.08:
            continue
        q = (p - th / 2, p + th / 2, a, c) if axis == 'x' else (a, c, p - th / 2, p + th / 2)
        box(b, *q, z0, z1, mat, 0.06, 2)


def _bed3(c):
    b, D, rng = c.base, c.D, c.rng
    x0, x1, y0, y1, z = D.X0 + 0.3, D.gp1 - 0.1, D.YF + 0.3, D.YR, D.ZG
    tiles(b, x0 + 3.4, x1, y0, y1, z - 0.05, z, rng, 0.8, 'tile_olive')
    planks(b, x0, x0 + 3.4, y0, y1, z - 0.05, z + 0.08, rng, 0.24, 'x', 'timber_light', 0.07)
    z1 = z + 0.08
    bx = x0 + 2.35
    rug(b, bx - 1.25, bx + 1.25, y0 + 0.5, y0 + 2.5, z1, 'rug', 'rug_line')
    bed(b, bx, y1 - 1.32, z1, accent='rug')
    slat_wall(b, bx, y1, z1, 2.6)
    side_table(b, bx - 1.45, y1 - 0.35, z1)
    side_table(b, bx + 1.45, y1 - 0.35, z)
    wood_armchair(b, x0 + 0.62, y0 + 1.0, z1, seat='sofa_dark', rz=150)
    coffee_table(b, x0 + 0.62, y0 + 2.1, z1, 0.75, 0.75, 0.42)
    wood_armchair(b, x0 + 0.62, y0 + 3.2, z1, seat='sofa_dark', rz=35)
    # bathroom box at the back right
    bx0 = x1 - 1.75
    prism_wall(b, 'x', bx0, y1 - 2.0, y1, z, z + D.low, th=0.16)
    prism_wall(b, 'y', y1 - 2.0, bx0 - 0.08, x1, z, z + D.low, gaps=[(bx0 + 0.95, x1)], th=0.16)
    bathroom(b, bx0 + 0.08, x1, y1 - 1.92, y1, z)
    plant(b, x0 + 3.75, y0 + 0.45, z, rng, 0.8)


def slat_wall(b, x, y, z, w, h=2.45, n=11, fins=1.7):
    """Dark timber slats behind the bed that turn over into ceiling fins."""
    for i in range(n):
        u = x - w / 2 + i * w / (n - 1)
        box(b, u - 0.05, u + 0.05, y - 0.13, y - 0.0, z + 0.6, z + h, 'slat', 0.025, 0)
        L = fins * (0.72 + 0.28 * math.cos((i - (n - 1) / 2) / (n - 1) * math.pi))
        box(b, u - 0.05, u + 0.05, y - L, y - 0.02, z + h - 0.13, z + h, 'slat', 0.025, 0)


def _sunken(c):
    b, D, rng = c.base, c.D, c.rng
    x0, x1, y0, y1, z = D.gp1 + 0.1, D.gp2 - 0.1, D.YF + 0.3, D.YR, D.ZG
    p = D.pit
    zp = z - 0.55
    tiles(b, x0, x1, D.YF + 0.02, p[2] - 0.14, z - 0.05, z, rng, 0.8, 'tile_olive')
    for a in ((x0, p[0] - 0.12), (p[1] + 0.12, x1)):
        if a[1] - a[0] > 0.1:
            tiles(b, *a, p[2] - 0.14, y1, z - 0.05, z, rng, 0.8, 'tile_olive')
    # timber lined pit
    planks(b, p[0], p[1], p[2], p[3], zp - 0.06, zp, rng, 0.22, 'x', 'redwood', 0.10)
    box(b, p[0] - 0.14, p[1] + 0.14, p[2] - 0.16, p[2], zp - 0.05, z + 0.05, 'redwood', 0.03, 1, 1.1)
    for s in (0, 1):
        q = (p[0] - 0.14, p[0]) if s == 0 else (p[1], p[1] + 0.14)
        box(b, *q, p[2] - 0.05, y1, zp - 0.05, z + 0.05, 'redwood', 0.03, 1, 1.1)
    box(b, p[0] - 0.14, p[1] + 0.14, p[3], y1 + 0.02, zp - 0.05, z + 0.08, 'redwood', 0.03, 1, 1.1)
    xm = (p[0] + p[1]) / 2
    for i in range(2):                               # two steps down
        box(b, xm - 0.75, xm + 0.75, p[2] - 0.02, p[2] + 0.56 - i * 0.28, zp - 0.02 + i * 0.18, zp + 0.18 + i * 0.18, 'redwood', 0.03, 1, 1.18)
    # glowing panel wall
    w0, w1, h0, h1 = p[0] + 0.1, p[1] - 0.1, z + 0.12, -0.55
    box(b, w0 - 0.1, w1 + 0.1, y1 - 0.09, y1 + 0.02, h0 - 0.06, h1 + 0.1, 'panel', 0.03, 1)
    L = 'panel_light'
    for zz in (h0 + 0.05, lerp(h0, h1, 0.5), h1 - 0.02):
        box(b, w0, w1, y1 - 0.125, y1 - 0.08, zz - 0.035, zz + 0.035, L, 0.015, 0)
    for u in (0, 0.25, 0.75, 1):
        xx = lerp(w0, w1, u)
        box(b, xx - 0.035, xx + 0.035, y1 - 0.125, y1 - 0.08, h0 + 0.02, h1 + 0.01, L, 0.015, 0)
    ym = (p[2] + p[3]) / 2 + 0.12
    sofa(b, p[0] + 0.52, ym, zp, 2.3, 'leather', rz=90, low=True)
    sofa(b, p[1] - 0.52, ym, zp, 2.3, 'leather', rz=-90, low=True)
    rug(b, xm - 1.05, xm + 1.05, ym - 1.0, ym + 0.95, zp, 'rug_warm', 'sand')
    with b.at(xm, ym, zp + 0.05):                    # wavy block table
        box(b, -0.5, 0.5, -0.32, 0.32, 0.16, 0.36, 'timber', 0.09, 2, 1.12)
        for sx in (-1, 1):
            for sy in (-1, 1):
                rod(b, (sx * 0.36, sy * 0.2, 0), (sx * 0.4, sy * 0.24, 0.2), 0.02, 'steel', 6)
        cyl(b, (0.15, 0.02, 0.36), 0.07, 0.16, 'tomato', r1=0.045, e=0.03, seg=14)
        cyl(b, (-0.18, -0.05, 0.36), 0.12, 0.05, 'sand', e=0.02, seg=16)
    for sx, col in ((-1, 'marigold'), (1, 'tomato')):
        cushion(b, (xm + sx * (p[1] - p[0]) / 2 - sx * 0.62, ym - 0.75, zp + 0.66), (0.42, 0.16, 0.42), col, rz=sx * -70, rx=-14)
    plant(b, x0 + 0.35, y0 + 0.5, z, rng, 0.95)
    plant(b, x1 - 0.35, y0 + 0.5, z, rng, 0.8, 'white')


def _bed4(c):
    b, D, rng = c.base, c.D, c.rng
    x0, x1, y0, y1, z = D.gp2 + 0.1, D.X1 - 0.3, D.YF + 0.3, D.YR, D.ZG
    tiles(b, x0, x1 - 3.1, y0, y1, z - 0.05, z, rng, 0.8, 'tile_olive')
    planks(b, x1 - 3.1, x1, y0, y1, z - 0.05, z + 0.08, rng, 0.24, 'x', 'timber_light', 0.07)
    z1 = z + 0.08
    bx = x0 + 2.75
    rug(b, bx - 1.15, bx + 1.15, y0 + 0.5, y0 + 2.4, z1, 'rug', 'rug_line')
    bed(b, bx, y1 - 1.32, z1, accent='marigold')
    slat_wall(b, bx, y1, z1, 2.5)
    side_table(b, bx + 1.35, y1 - 0.35, z1)
    side_table(b, bx - 1.35, y1 - 0.35, z)
    coffee_table(b, x1 - 0.55, y0 + 1.7, z1, 0.7, 0.7, 0.42)
    wood_armchair(b, x1 - 0.55, y0 + 0.7, z1, seat='sofa_dark', rz=-150)
    wood_armchair(b, x1 - 0.55, y0 + 2.75, z1, seat='sofa_dark', rz=-35)
    bx1 = x0 + 1.25
    prism_wall(b, 'x', bx1, y1 - 2.0, y1, z, z + D.low, th=0.14)
    prism_wall(b, 'y', y1 - 2.0, x0, bx1 + 0.07, z, z + D.low, gaps=[(x0, x0 + 0.5)], th=0.14)
    bathroom(b, x0, bx1 - 0.07, y1 - 1.92, y1, z, True)
    plant(b, x0 + 0.45, y0 + 0.45, z, rng, 0.8)


def _deck(c):
    """Timber deck, glass canopy, awning on the pool side, court with stone arch."""
    b, g, D, rng = c.base, c.base_g, c.D, c.rng
    x0, x1, y0, y1 = D.deck
    z = D.ZG
    box(b, x0, x1, y0, y1, z - 0.75, z - 0.05, 'stone', 0.08, 2)
    with facing(b, 'front', y0):
        stones(b, x0 + 0.02, x1 - 0.02, z - 0.75, z - 0.1, rng, course=0.24, z=0.0, th=0.06, mat='stone')
    with facing(b, 'left', x0):
        stones(b, -y1 + 0.02, -y0 - 0.02, z - 0.75, z - 0.1, rng, course=0.24, z=0.0, th=0.06, mat='stone')
    planks(b, x0 - 0.06, x1 + 0.04, y0 - 0.08, y1 - 0.02, z - 0.06, z + 0.02, rng, 0.23, 'x')
    rail(b, [(x0 + 0.05, y1 - 0.15), (x0 + 0.05, y0 + 0.05), (x1 - 0.05, y0 + 0.05)], z + 0.02, 0.95, 3, 1.35, top='steel', topw=0.09)
    # canopy
    cx0, cx1, cy = D.gf_mid[0] - 0.15, D.gf_mid[1] + 0.15, y0 + 0.35
    za, zb = -0.56, -0.92
    for x in (cx0, lerp(cx0, cx1, 1 / 3), lerp(cx0, cx1, 2 / 3), cx1):
        beam(b, (x, D.YF - 0.1, za), (x, cy, zb), 0.09, 0.11, 'steel', r=0.02)
    for t in (0.02, 0.36, 0.70, 0.985):
        beam(b, (cx0, lerp(D.YF - 0.1, cy, t), lerp(za, zb, t) + 0.01), (cx1, lerp(D.YF - 0.1, cy, t), lerp(za, zb, t) + 0.01), 0.09, 0.10, 'steel', r=0.02, ext=0.04)
    ey = norm((0, cy - D.YF, zb - za))
    with g.frame((cx0 - 0.08, D.YF - 0.06, za + 0.09), (1, 0, 0), ey):
        pane(g, rect(0, cx1 - cx0 + 0.16, 0, math.hypot(cy - D.YF, zb - za) + 0.1), 0, 'glass_blue')
    for x in (cx0, cx1):
        rod(b, (x, cy + 0.05, z), (x, cy + 0.05, zb), 0.05, 'steel', 10)
    # deck furniture
    wood_armchair(b, x0 + 0.95, y0 + 1.1, z + 0.02, rz=-25, seat='marigold')
    wood_armchair(b, x0 + 2.55, y0 + 1.15, z + 0.02, rz=25, seat='marigold')
    coffee_table(b, x0 + 1.75, y0 + 1.0, z + 0.02, 0.6, 0.6, 0.42, 'timber')
    plant(b, x1 - 0.45, y1 - 0.55, z + 0.02, rng, 1.0)
    plant(b, x0 + 0.5, y1 - 0.5, z + 0.02, rng, 0.9, 'white')
    awning(b, -D.YF + 0.35 - 0.0, -1.75, D.X0, -0.42, 1.25)


def awning(b, a, e, x, z, out, drop=0.55, mat='roof'):
    """Small ribbed lean-to roof on the pool side; a, e are -y coordinates (right, left as seen from outside)."""
    lo, hi = min(a, e), max(a, e)
    ey = norm((-out, 0, -drop))
    L = math.hypot(out, drop)
    with b.frame((x + 0.02, -hi, z), (0, 1, 0), ey):
        # local x along +y, local y going down and out; local z points down, so build mirrored
        w = hi - lo
        prism(b, rect(0, w, 0, L), -0.09, 0.03, mat, r=0.04, k=2)
        n = max(2, round(w / 0.55))
        for i in range(n):
            u = (i + 0.5) * w / n
            box(b, u - 0.05, u + 0.05, 0.05, L - 0.05, -0.155, -0.05, mat, 0.035, 1, 1.1)
        for u in (0.25, w - 0.25):
            beam(b, (u, 0.0, 0.45), (u, L * 0.8, 0.05), 0.06, 0.06, 'steel', r=0.015)


# ------------------------------------------------------------------ first floor
def first_floor(c):
    b, g, D, rng = c.first, c.first_g, c.D, c.rng
    X0, X1, YF, YG, YB = D.X0, D.X1, D.YF, D.YG, D.YB
    top = D.Z2 - D.slab - 0.012
    # slab and balcony plate
    box(b, X0, X1, YF, YB, -D.slab, -0.05, 'wall', 0.07, 2)
    box(b, X0 - 0.12, X1 + 0.12, D.YBal, YF + 0.4, -0.31, -0.05, 'wall', 0.07, 2)
    planks(b, X0 + 0.0, X1 - 0.0, D.YBal + 0.1, YG + 0.1, -0.07, 0.015, rng, 0.21, 'x')
    # --- outer walls
    lw = [rect(-D.w2_side[1], -D.w2_side[0], 0.32, 2.72), rect(-3.35, -2.45, 1.45, 2.72), rect(-5.95, -4.25, 0.25, 2.72)]
    with facing(b, 'left', X0), facing(g, 'left', X0):
        prism(b, rect(-YB, -YF - 0.02, 0.0, top), -0.28, 0, 'wall', lw, r=0.05, k=2)
        window(b, g, *lw[0][0][:1], lw[0][1][0], 0.32, 2.72, 4, ys=(0.98,), z=-0.1, fr=0.15)
        window(b, g, -3.35, -2.45, 1.45, 2.72, 1, z=-0.1, fr=0.12)
        window(b, g, -5.95, -4.25, 0.25, 2.72, 3, ys=(2.1,), z=-0.1, fr=0.13)
        for a, e in ((-D.w2_side[1] + 0.1, -D.w2_side[1] + 0.85), (-D.w2_side[0] - 0.85, -D.w2_side[0] - 0.1)):
            curtain(b, a, e, 0.1, 2.68, -0.42)
        curtain(b, -5.9, -5.2, 0.1, 2.68, -0.42)
        # white skirt band
        box(b, -D.w2_side[1] - 0.1, -D.w2_side[0] + 0.1, 0.2, 0.31, -0.1, 0.09, 'wall', 0.03, 1)
    rw = [rect(-1.85, 1.7, 0.32, 2.72), rect(3.2, 5.2, 1.15, 2.6)]
    with facing(b, 'right', X1), facing(g, 'right', X1):
        prism(b, rect(YF + 0.02, YB, 0.0, top), -0.28, 0, 'wall', rw, r=0.05, k=2)
        window(b, g, -1.85, 1.7, 0.32, 2.72, 4, ys=(0.98,), z=-0.1, fr=0.15)
        window(b, g, 3.2, 5.2, 1.15, 2.6, 3, z=-0.1)
        curtain(b, -1.75, -1.0, 0.1, 2.68, -0.42)
        curtain(b, 0.85, 1.6, 0.1, 2.68, -0.42)
    bw = [rect(-3.0, -0.35, 0.03, 2.72), rect(0.05, 1.15, 0.03, 2.45), rect(4.2, 6.2, 0.9, 2.5)]     # local x = -X
    with facing(b, 'back', YB), facing(g, 'back', YB):
        prism(b, rect(-X1 + 0.1, -X0 - 0.1, 0.0, top - 0.008), -0.28, -0.006, 'wall', bw, r=0.05, k=2)
        window(b, g, -3.0, -0.35, 0.03, 2.72, ys=(2.15,), xs=(-2.4, -0.95), z=-0.1)
        window(b, g, 4.2, 6.2, 0.9, 2.5, 3, z=-0.1)
        box(b, 0.05, 1.15, 0.03, 2.45, -0.18, -0.08, 'frame', 0.03, 1)
        for i in range(9):
            box(b, 0.14, 1.06, 0.12 + i * 0.255, 0.33 + i * 0.255, -0.09, -0.055, 'frame', 0.02, 0, 1.18)
        sphere(b, (0.98, 1.15, -0.02), 0.05, 'brass', 2)
    # --- front: columns, fin walls, glazing set back behind the balcony
    box(b, X0 - 0.01, X0 + 0.42, YF - 0.01, YF + 0.42, 0.0, top + 0.008, 'wall', 0.06, 2)
    box(b, X1 - 0.42, X1 + 0.01, YF - 0.01, YF + 0.42, 0.0, top + 0.008, 'wall', 0.06, 2)
    pegs(b, [(X0 + 0.2, YF + 0.2), (X1 - 0.2, YF + 0.2), (D.p1, YF + 0.16), (D.p2, YF + 0.16), (X0 + 0.15, YB - 0.15), (X1 - 0.15, YB - 0.15), (D.p1, YB - 0.14), (D.p2, YB - 0.14)], top)
    for px in (D.p1, D.p2):
        box(b, px - 0.17, px + 0.17, YF + 0.05, YG + 0.25, 0.0, top - 0.008, 'wall', 0.06, 2)
        box(b, px - 0.24, px + 0.24, YF - 0.04, YF + 0.36, 0.0, top + 0.008, 'wall', 0.06, 2)
    box(b, X0 + 0.2, X1 - 0.2, YG - 0.1, YG + 0.14, 2.74, top - 0.016, 'wall', 0.05, 2)
    with facing(b, 'front', YG), facing(g, 'front', YG):
        window(b, g, X0 + 0.4, D.p1 - 0.75, 0.02, 2.75, 6, fr=0.13, mu=0.11)
        box(b, D.p1 - 0.76, D.p1 - 0.1, 0.0, top - 0.024, -0.13, 0.112, 'wall', 0.05, 2)
        window(b, g, D.p1 + 0.17, D.p2 - 0.17, 0.02, 2.75, 7, fr=0.13, mu=0.11)
        window(b, g, D.p2 + 0.17 + 0.6, X1 - 0.4, 0.02, 2.75, 5, fr=0.13, mu=0.11)
        box(b, D.p2 + 0.1, D.p2 + 0.79, 0.0, top - 0.024, -0.13, 0.112, 'wall', 0.05, 2)
        for a, e in ((X0 + 0.55, X0 + 1.5), (D.p1 - 1.75, D.p1 - 0.9), (D.p2 + 0.95, D.p2 + 1.7), (X1 - 1.4, X1 - 0.55)):
            curtain(b, a, e, 0.06, 2.7, -0.3)
    # wall lamps on the columns
    for px in (X0 + 0.21, D.p1, D.p2, X1 - 0.21):
        with b.at(px, YF - 0.07, 2.05):
            cyl(b, (0, 0, -0.1), 0.055, 0.2, 'lamp', e=0.02, seg=10)
            cyl(b, (0, 0, 0.09), 0.075, 0.03, 'steel', e=0.01, seg=10)
            cyl(b, (0, 0, -0.12), 0.075, 0.03, 'steel', e=0.01, seg=10)
    rail(b, [(X0 - 0.04, YF + 0.0), (X0 - 0.04, D.YBal + 0.08), (X1 + 0.04, D.YBal + 0.08), (X1 + 0.04, YF)], 0.0, 1.0, 4, 1.6, bar_r=0.021)
    wood_armchair(b, X0 + 1.3, D.YBal + 0.75, 0.01, rz=-18)
    wood_armchair(b, X0 + 2.6, D.YBal + 0.75, 0.01, rz=20)
    coffee_table(b, X0 + 1.95, D.YBal + 0.62, 0.01, 0.5, 0.5, 0.42, 'timber')
    dy = D.YBal + 0.75                               # balcony table in the middle bay
    wood_armchair(b, D.p1 + 2.0, dy, 0.01, rz=-20)
    wood_armchair(b, D.p1 + 3.3, dy, 0.01, rz=20)
    coffee_table(b, D.p1 + 2.65, dy - 0.12, 0.01, 0.5, 0.5, 0.42, 'timber')
    plant(b, D.p1 + 0.75, dy + 0.1, 0.01, rng, 1.0)
    wood_armchair(b, D.p2 + 2.2, dy, 0.01, rz=-20)
    wood_armchair(b, D.p2 + 3.5, dy, 0.01, rz=20)
    awning(b, -YF + 0.35, -1.95, X0, D.Z2 - 0.36, 1.15)
    _rooms_first(c)


def _rooms_first(c):
    b, D, rng = c.first, c.D, c.rng
    X0, X1, YG, YB = D.X0 + 0.28, D.X1 - 0.28, D.YG + 0.1, D.YB - 0.28
    lo = D.low
    p1, p2 = D.p1, D.p2
    # floors
    tiles(b, X0, p1, YG, YB, -0.06, 0.0, rng, 0.85, 'tile_dark')
    tiles(b, p2, X1, YG, YB, -0.06, 0.0, rng, 0.85, 'tile_dark')
    planks(b, p1 + 0.08, p2 - 0.08, YG, YB, -0.06, 0.0, rng, 0.26, 'x', 'timber_floor', 0.09)
    # partitions
    prism_wall(b, 'x', p1, YG + 0.2, YB, 0, lo, gaps=[(-1.5, -0.6), (4.6, 5.5)])
    prism_wall(b, 'x', p2, YG + 0.2, YB, 0, lo, gaps=[(-1.5, -0.6), (3.6, 4.7)])
    yl, yr = D.pl, D.pr
    prism_wall(b, 'y', yl, X0, p1, 0, lo)
    prism_wall(b, 'y', yr, p2, X1, 0, lo)
    # ---- bedroom two (front left)
    bx = p1 - 2.55
    bed(b, bx, yl - 1.35, 0.0, 2.15, 2.25, runner='sand', accent='teal')
    side_table(b, bx - 1.45, yl - 0.4, 0); side_table(b, bx + 1.45, yl - 0.4, 0)
    lounge_chair(b, X0 + 0.68, YG + 0.75, 0, 'paisley', rz=140, dots='cream')
    coffee_table(b, X0 + 0.72, YG + 1.75, 0, 0.75, 0.75, 0.4)
    lounge_chair(b, X0 + 0.68, YG + 2.75, 0, 'paisley', rz=40, dots='cream')
    for i in range(2):
        cyl(b, (X0 + 1.55, YG + 1.45 + 0.6 * i, 0.12), 0.2, 0.26, 'paisley', e=0.06, seg=18)
        cyl(b, (X0 + 1.55, YG + 1.45 + 0.6 * i, 0), 0.12, 0.14, 'steel', e=0.02, seg=10)
    box(b, X0 + 0.05, X0 + 0.62, yl - 0.95, yl - 0.12, 0, 1.2, 'redwood', 0.04, 1)
    rug(b, bx - 1.2, bx + 1.2, YG + 0.55, YG + 1.6, 0, 'rug_grey', 'cream')
    # ---- bedroom one (front right)
    bx = p2 + 2.15
    bed(b, bx, yr - 1.35, 0.0, 2.1, 2.25, runner='brown', accent='tomato')
    side_table(b, bx - 1.4, yr - 0.4, 0); side_table(b, bx + 1.4, yr - 0.4, 0)
    lounge_chair(b, X1 - 0.65, YG + 0.75, 0, 'brown', rz=-140)
    coffee_table(b, X1 - 0.68, YG + 1.75, 0, 0.7, 0.7, 0.4)
    lounge_chair(b, X1 - 0.65, YG + 2.75, 0, 'brown', rz=-40)
    rug(b, bx - 1.2, bx + 1.1, YG + 0.55, YG + 1.6, 0, 'rug_grey', 'cream')
    # ---- bunk room (back left) with the bathroom box of bedroom two
    bw = 2.0
    prism_wall(b, 'x', X0 + bw, yl, yl + 1.75, 0, lo, th=0.16)
    prism_wall(b, 'y', yl + 1.75, X0, X0 + bw + 0.08, 0, lo, th=0.16)
    bathroom(b, X0, X0 + bw - 0.08, yl + 0.1, yl + 1.67, 0.0)
    bunk(b, p1 - 2.05, YB - 0.62, 0.0, l=2.3, w=1.1)
    side_table(b, p1 - 0.45, YB - 0.4, 0, 'redwood')
    rug(b, p1 - 3.1, p1 - 1.0, yl + 0.75, yl + 1.95, 0, 'rug', 'rug_line')
    cushion(b, (p1 - 2.6, yl + 1.2, 0.17), (0.62, 0.62, 0.26), 'tomato')
    cushion(b, (p1 - 1.7, yl + 1.45, 0.17), (0.62, 0.62, 0.26), 'marigold')
    box(b, X0 + 0.05, X0 + 1.6, YB - 0.55, YB - 0.05, 0, 0.75, 'timber', 0.04, 1)
    for i, col in enumerate(('tomato', 'marigold', 'teal', 'white')):
        box(b, X0 + 0.15 + i * 0.36, X0 + 0.43 + i * 0.36, YB - 0.6, YB - 0.52, 0.12, 0.62, col, 0.03, 0)
    # ---- kitchen (back right)
    tiles(b, p2 + 0.1, X1, yr + 0.1, YB, -0.03, 0.012, rng, 0.55, 'tile_check', 0.0)
    kitchen(b, p2 + 1.05, X1 - 0.02, YB, 0.0, rng)
    fridge(b, p2 + 0.55, YB - 0.42, 0.0)
    box(b, X1 - 0.64, X1, yr + 0.85, YB - 0.62, 0.08, 0.86, 'teal_soft', 0.03, 1)
    box(b, X1 - 0.69, X1, yr + 0.85, YB - 0.62, 0.86, 0.94, 'stone_top', 0.03, 1)
    box(b, p2 + 1.75, p2 + 3.35, yr + 1.0, yr + 1.75, 0.0, 0.84, 'timber', 0.05, 1)          # island
    box(b, p2 + 1.68, p2 + 3.42, yr + 0.93, yr + 1.82, 0.84, 0.92, 'stone_top', 0.03, 1)
    for i in range(4):
        sphere(b, (p2 + 2.35 + 0.13 * (i % 2), yr + 1.32 + 0.12 * (i // 2), 1.0), 0.085, ('marigold', 'tomato', 'leaf', 'marigold')[i], 2)
    # ---- living (front) and dining (back)
    rug(b, p1 + 1.35, p2 - 0.75, YG + 1.15, YG + 3.75, 0, 'rug_blue', 'cream')
    sofa(b, p2 - 0.72, YG + 2.55, 0, 2.5, rz=-90)
    sofa(b, lerp(p1, p2, 0.52), YG + 0.82, 0, 2.1, rz=180)
    with b.at(lerp(p1, p2, 0.52), YG + 2.5, 0):      # low dark table
        box(b, -0.42, 0.42, -0.6, 0.6, 0.36, 0.45, 'redwood', 0.03, 1)
        box(b, -0.35, 0.35, -0.53, 0.53, 0.43, 0.462, 'screen', 0.02, 0)
        for sx in (-1, 1):
            for sy in (-1, 1):
                box(b, sx * 0.36 - 0.05, sx * 0.36 + 0.05, sy * 0.53 - 0.05, sy * 0.53 + 0.05, 0, 0.4, 'redwood', 0.02, 0)
        lathe(b, [(0, 0.46), (0.07, 0.46), (0.11, 0.55), (0.06, 0.64), (0.07, 0.68), (0, 0.67)], 'marigold', 16)
    tv_unit(b, p1 + 0.38, YG + 2.5, 0, rz=90)
    cushion(b, (p2 - 0.82, YG + 1.7, 0.66), (0.42, 0.18, 0.42), 'tomato', rz=-80, rx=-16)
    cushion(b, (p2 - 0.82, YG + 3.35, 0.66), (0.42, 0.18, 0.42), 'marigold', rz=-95, rx=-16)
    floor_lamp(b, p2 - 0.55, YG + 0.75, 0)
    dining(b, p2 - 1.45, YB - 1.95, 0, rz=-90, l=2.7)
    box(b, p2 - 0.18, p2 - 0.1, YB - 3.1, YB - 0.8, 0.72, 1.18, 'sofa_dark', 0.035, 1)
    plant(b, p1 + 0.5, YB - 0.5, 0, rng, 1.05)
    plant(b, p1 + 0.5, YG + 4.35, 0, rng, 0.8, 'white')
    rug(b, p1 + 1.35, p1 + 2.5, YB - 0.95, YB - 0.3, 0, 'tomato')
    # timber beams on slim posts, lamp over the table
    zb = D.Z2 - D.slab - 0.22
    for y in D.beams:
        box(b, p1 - 0.02, p2 + 0.02, y - 0.065, y + 0.065, zb + 0.03, zb + 0.19, 'redwood', 0.035, 1, 1.15)
        for px, s in ((p1, 1), (p2, -1)):
            box(b, px - 0.065, px + 0.065, y - 0.065, y + 0.065, lo - 0.05, zb + 0.06, 'redwood', 0.03, 1, 1.15)
            P = bezier((px, y, zb - 0.55), (px + s * 0.05, y, zb - 0.15), (px + s * 0.15, y, zb - 0.02), (px + s * 0.6, y, zb + 0.04), 9)
            tube(b, P, 0.045, 'redwood', 8, 1.15)
    pendant(b, p2 - 1.45, D.beams[-2] + 0.0, zb - 0.62, zb + 0.05, 0.30)
    for y in (D.beams[0], D.beams[1]):
        pendant(b, p1 + 0.75, y, zb - 0.42, zb + 0.05, 0.13)


# ------------------------------------------------------------------ loft
def loft_floor(c):
    b, g, D, rng = c.loft, c.loft_g, c.D, c.rng
    X0, X1, Z = D.X0, D.X1, D.Z2
    y0, y1 = D.loftY
    box(b, X0, X1, y0, y1, Z - D.slab, Z - 0.05, 'wall', 0.08, 2)
    box(b, X0 - 0.03, X1 + 0.03, y0 - 0.03, y1 + 0.03, Z - D.slab + 0.06, Z - 0.09, 'steel', 0.05, 1)
    planks(b, X0 + 0.02, X1 - 0.02, y0 + 0.02, y1 - 0.02, Z - 0.07, Z, rng, 0.27, 'x', 'timber_light', 0.06)
    # twin balconies: timber posts and rails with glass
    for xc in D.dormers:
        w = D.dbox - 0.14
        yb = D.dfront + 0.09
        n = 4
        for i in range(n + 1):
            x = xc - w + 2 * w * i / n
            box(b, x - 0.055, x + 0.055, yb - 0.055, yb + 0.055, Z - 0.02, Z + 1.40, 'timber_bright', 0.03, 1)
        box(b, xc - w - 0.06, xc + w + 0.06, yb - 0.085, yb + 0.085, Z + 1.38, Z + 1.48, 'timber_bright', 0.035, 1)
        box(b, xc - w, xc + w, yb - 0.045, yb + 0.045, Z + 1.20, Z + 1.27, 'timber_bright', 0.025, 0)
        box(b, xc - w, xc + w, yb - 0.05, yb + 0.05, Z + 0.46, Z + 0.56, 'timber_bright', 0.03, 1)
        with g.frame((0, yb, 0), (1, 0, 0), (0, 0, 1)):
            pane(g, rect(xc - w, xc + w, Z + 0.5, Z + 1.22), 0, 'glass_blue')
        lounge_chair(b, xc - 1.2, yb + 0.95, Z, 'tomato', rz=160)
        lounge_chair(b, xc + 1.2, yb + 0.95, Z, 'marigold', rz=200)
        coffee_table(b, xc, yb + 0.95, Z, 0.7, 0.5, 0.36, 'timber')
    # black steel portal frames (the lower half of the trusses)
    slope = math.tan(math.radians(D.slope))
    zi = D.ridgeZ - D.roof_t / math.cos(math.radians(D.slope)) - 0.16
    zc = Z + 2.95
    yf = lambda z: D.ridgeY - (zi - z) / slope
    yk = lambda z: D.ridgeY + (zi - z) / slope
    for x in D.trusses:
        beam(b, (x, yf(Z), Z - 0.02), (x, yf(zc), zc), 0.13, 0.17, 'steel', up=(0, 1, 0), r=0.025)
        beam(b, (x, yk(Z), Z - 0.02), (x, yk(zc), zc), 0.13, 0.17, 'steel', up=(0, 1, 0), r=0.025)
        beam(b, (x, yf(zc) - 0.05, zc), (x, yk(zc) + 0.05, zc), 0.13, 0.16, 'steel', r=0.025)
        for s, f in ((1, yf), (-1, yk)):
            beam(b, (x, f(zc - 1.0), zc - 1.0), (x, f(zc) + s * 1.05, zc), 0.08, 0.08, 'steel', r=0.02)
            box(b, x - 0.16, x + 0.16, f(Z) - 0.16, f(Z) + 0.16, Z - 0.01, Z + 0.05, 'steel', 0.02, 0)
    # string lights from frame to frame
    xs = [X0 + 0.25] + list(D.trusses) + [X1 - 0.25]
    for y in (yf(zc) + 0.25, D.ridgeY, yk(zc) - 0.25):
        for a, e in zip(D.trusses[:-1], D.trusses[1:]):
            P = catenary((a, y, zc - 0.08), (e, y, zc - 0.08), 0.24 + 0.05 * (e - a), 25)
            tube(b, P, 0.017, 'steel', 5)
            for q in np.linspace(0.5, len(P) - 1.5, max(3, int((e - a) / 0.62))):
                p = P[int(round(q))]
                sphere(b, (p[0], p[1], p[2] - 0.1), 0.085, 'bulb', 2)
                cyl(b, (p[0], p[1], p[2] - 0.05), 0.035, 0.06, 'steel', e=0.01, seg=8)
    _lounge(c)


def _lounge(c):
    b, D, rng = c.loft, c.D, c.rng
    Z = D.Z2
    # washroom box, patterned tiles
    wx0, wx1, wy0, wy1 = D.X0 + 0.45, D.X0 + 2.65, 4.35, 6.75
    h = 1.9
    for q in ((wx0, wx1, wy1 - 0.14, wy1), (wx0, wx0 + 0.14, wy0, wy1), (wx1 - 0.14, wx1, wy0, wy1)):
        box(b, *q, Z, Z + h, 'tile_blue', 0.045, 2)
    box(b, wx0, wx0 + 0.75, wy0, wy0 + 0.14, Z, Z + h, 'tile_blue', 0.045, 2)
    box(b, wx1 - 0.55, wx1, wy0, wy0 + 0.14, Z, Z + h, 'tile_blue', 0.045, 2)
    for i in range(4):                               # little diamond tiles on the front
        for j in range(8):
            for x in ((wx0 + 0.12 + i * 0.18,) if i < 4 else ()):
                with b.at(x + (0.09 if j % 2 else 0) * (i < 3), wy0 - 0.005, Z + 0.25 + j * 0.2, ry=45):
                    rbox(b, (0, 0, 0), (0.09, 0.03, 0.09), 'marigold' if (i + j) % 3 == 0 else 'white', 0.012, 0)
    bathroom(b, wx0 + 0.14, wx1 - 0.14, wy0 + 0.14, wy1 - 0.14, Z)
    # big round rug with floor cushions around low tables
    cx, cy = 0.55, 2.0
    cyl(b, (cx, cy, Z), 1.95, 0.045, 'rug', e=0.02, seg=64)
    for r, col in ((1.72, 'marigold'), (1.12, 'cream')):
        lathe(b, [(r - 0.045, 0.04), (r - 0.03, 0.055), (r + 0.03, 0.055), (r + 0.045, 0.04)], col, 64, c=(cx, cy, Z))
    cyl(b, (cx, cy, Z + 0.24), 0.52, 0.09, 'timber', e=0.035, seg=36)
    for i in range(3):
        a = TAU * i / 3 + 0.5
        rod(b, (cx + 0.22 * math.cos(a), cy + 0.22 * math.sin(a), Z + 0.26), (cx + 0.36 * math.cos(a), cy + 0.36 * math.sin(a), Z + 0.04), 0.035, 'steel', 8)
    cyl(b, (cx - 0.15, cy + 0.1, Z + 0.33), 0.13, 0.05, 'tomato', e=0.02, seg=18)
    cyl(b, (cx + 0.2, cy - 0.12, Z + 0.33), 0.05, 0.14, 'white', e=0.015, seg=12)
    cyl(b, (cx + 0.05, cy - 0.25, Z + 0.33), 0.05, 0.11, 'white', e=0.015, seg=12)
    cols = ['tomato', 'marigold', 'sofa', 'teal', 'tomato', 'marigold', 'sofa']
    for i in range(7):
        a = TAU * i / 7 + 0.35
        x, y = cx + 1.36 * math.cos(a), cy + 1.36 * math.sin(a)
        cushion(b, (x, y, Z + 0.17), (0.74, 0.74, 0.28), cols[i], rz=math.degrees(a))
    # low sofas along the back, L-shaped
    for i in range(4):
        floor_seat(b, -3.95 + i * 0.95, 6.05, Z, 'sofa' if i % 2 else 'sofa_dark', w=0.92)
    cushion(b, (-3.8, 5.95, Z + 0.36), (0.42, 0.18, 0.42), 'tomato', rx=-18)
    cushion(b, (-1.9, 5.95, Z + 0.36), (0.42, 0.18, 0.42), 'marigold', rx=-18)
    rug(b, -4.5, -0.6, 4.35, 5.45, Z, 'rug_grey', 'cream')
    coffee_table(b, -2.5, 4.9, Z, 1.2, 0.6, 0.3, 'timber')
    # carrom corner
    carrom(b, 5.35, 1.55, Z, rng, rz=12, s=1.15)
    for i, col in enumerate(('teal', 'tomato', 'marigold', 'sofa')):
        a = math.radians(12 + 90 * i)
        x, y = 5.35 + 1.05 * math.cos(a), 1.55 + 1.05 * math.sin(a)
        cyl(b, (x, y, Z), 0.24, 0.42, col, r1=0.21, e=0.07, seg=22)
    # karaoke corner
    rug(b, 4.2, 7.0, 4.6, 6.3, Z, 'tomato', 'marigold')
    speaker(b, 6.4, 6.0, Z, rz=-12)
    speaker_stage(b, 4.75, 6.05, Z)
    for i in range(3):
        cushion(b, (4.6 + i * 0.95, 4.25, Z + 0.17), (0.7, 0.7, 0.28), ('marigold', 'teal', 'sofa')[i], rz=15 * i)
    # hill-end daybeds
    for i, y in enumerate((-1.2, 0.6)):
        box(b, 7.95, 9.0, y - 0.75, y + 0.75, Z, Z + 0.24, 'timber', 0.05, 1)
        box(b, 8.0, 8.97, y - 0.72, y + 0.72, Z + 0.2, Z + 0.4, ('sofa', 'teal')[i], 0.09, 2)
        cushion(b, (8.7, y, Z + 0.5), (0.4, 0.95, 0.24), 'white')
    plant(b, 8.6, 2.2, Z, rng, 1.05)
    plant(b, -7.7, -2.5, Z, rng, 1.1)
    plant(b, 0.85, -2.9, Z, rng, 1.0, 'white')
    # pool-end corner: low corner sofa on a striped rug
    rx0, rx1, ry0, ry1 = -7.0, -3.6, -1.9, 1.5
    for i in range(9):
        w = (rx1 - rx0) / 9
        box(b, rx0 + i * w, rx0 + (i + 1) * w + 0.004, ry0, ry1, Z, Z + 0.045 + 0.002 * (i % 2), 'cream' if i % 2 else 'tomato', 0.02, 0)
    for i in range(3):
        floor_seat(b, -7.35, -1.25 + i * 1.0, Z, 'sofa' if i % 2 else 'sofa_dark', rz=90, w=0.96)
    for i in range(3):
        floor_seat(b, -6.35 + i * 1.0, 2.0, Z, 'sofa_dark' if i % 2 else 'sofa', w=0.96)
    cushion(b, (-7.4, 0.8, Z + 0.38), (0.42, 0.18, 0.42), 'marigold', rz=90, rx=-18)
    cushion(b, (-4.4, 2.02, Z + 0.38), (0.42, 0.18, 0.42), 'teal', rx=-18)
    coffee_table(b, -5.35, -0.15, Z, 1.15, 0.75, 0.32, 'timber', 'timber_bright')
    cyl(b, (-5.55, -0.1, Z + 0.33), 0.13, 0.05, 'marigold', e=0.02, seg=18)
    cyl(b, (-5.1, -0.25, Z + 0.33), 0.055, 0.13, 'white', e=0.015, seg=12)
    cushion(b, (-4.15, -0.65, Z + 0.2), (0.74, 0.74, 0.28), 'teal', rz=20)
    cushion(b, (-4.9, -1.35, Z + 0.2), (0.74, 0.74, 0.28), 'marigold', rz=50)
    pegs(b, [(D.X0 + 0.3, 6.9), (D.X1 - 0.3, 6.9), (D.X0 + 0.3, D.loftY[0] + 0.3), (D.X1 - 0.3, D.loftY[0] + 0.3)], Z, 0.2)


def speaker_stage(b, x, y, z):
    with b.at(x, y, z):
        box(b, -0.24, 0.24, -0.2, 0.2, 0.03, 0.85, 'steel', 0.07, 2)
        with b.frame((0, -0.2, 0.45), (1, 0, 0), (0, 0, 1)):
            cyl(b, (0, 0, -0.01), 0.17, 0.035, 'marigold', e=0.012, seg=22)
            cyl(b, (0, 0, 0.0), 0.135, 0.032, 'steel', e=0.01, seg=20)
        box(b, -0.5, 0.5, -0.1, 0.12, 0.92, 1.5, 'steel', 0.03, 1)
        box(b, -0.45, 0.45, -0.115, -0.08, 0.97, 1.45, 'screen', 0.01, 0)
        rod(b, (0, 0, 0.8), (0, 0, 1.0), 0.04, 'steel', 8)


# ------------------------------------------------------------------ roof lid
def roof(c):
    b, g, D = c.roof, c.roof_g, c.D
    a = math.radians(D.slope); tn, cs, sn = math.tan(a), math.cos(a), math.sin(a)
    RY, RZ, T = D.ridgeY, D.ridgeZ, D.roof_t
    sl = lambda Y: abs(Y - RY) / cs                  # distance down the slope for a plan position
    se, sb = sl(D.eaveF), sl(D.eaveB)
    tip0, tip1, e0, e1 = D.tip0, D.tip1, D.eave0, D.eave1
    db, da = D.dbox, math.radians(D.dslope)
    dt, dc, ds = math.tan(da), math.cos(da), math.sin(da)
    DZ = D.dridgeZ
    yv0 = RY - (RZ - DZ) / tn                        # plan y where the dormer ridge meets the main slope
    vy = lambda dx: RY - (RZ - (DZ - dx * dt)) / tn  # valley line at sideways distance dx
    # --- front slope with the two dormer openings
    front = [(e0, -se), (e1, -se), (tip1, 0), (tip0, 0)]
    holes = []
    for xc in D.dormers:
        w = db - 0.12
        ylow = -sl(D.dfront - 0.07)
        holes.append([(xc - w, ylow), (xc + w, ylow), (xc + w, -sl(vy(w) - 0.35)), (xc, -sl(yv0 - 0.55)), (xc - w, -sl(vy(w) - 0.35))])
    with b.frame((0, RY, RZ), (1, 0, 0), (0, cs, sn)):
        prism(b, front, -T, 0, 'roof', holes, r=0.07, rc=0.09, k=2, caps=(False, True))
        prism(b, [(e0 + 0.1, -se + 0.1), (e1 - 0.1, -se + 0.1), (tip1 - 0.1, -0.05), (tip0 + 0.1, -0.05)], -T - 0.05, -T + 0.04, 'soffit', [[(x * 1.0, y) for x, y in h] for h in holes], r=0.02, k=1)
        slope_ribs(b, front, holes, 0.0)
        for h in holes:                              # upstand at the foot of each opening
            box(b, h[0][0] - 0.05, h[1][0] + 0.05, h[0][1] - 0.12, h[0][1] + 0.04, -T, 0.14, 'steel', 0.03, 1)
    back = [(-e1, -sb), (-e0, -sb), (-tip0, 0), (-tip1, 0)]
    with b.frame((0, RY, RZ), (-1, 0, 0), (0, -cs, sn)):
        prism(b, back, -T, 0, 'roof', r=0.07, rc=0.09, k=2, caps=(False, True))
        prism(b, [(-e1 + 0.1, -sb + 0.1), (-e0 - 0.1, -sb + 0.1), (-tip0 - 0.1, -0.05), (-tip1 + 0.1, -0.05)], -T - 0.05, -T + 0.04, 'soffit', r=0.02, k=1)
        slope_ribs(b, back, [], 0.0)
    rod(b, (tip0 - 0.05, RY, RZ + 0.02), (tip1 + 0.05, RY, RZ + 0.02), 0.17, 'roof', 16, tint=1.12, e=0.07)
    # --- rake boards: dark edge from ridge tip to eave corner
    Nf, Nb = (0, -sn, cs), (0, sn, cs)
    off = 0.12
    for tip, ec, s in ((tip0, e0, -1), (tip1, e1, 1)):
        for Y, N in ((D.eaveF, Nf), (D.eaveB, Nb)):
            p0 = np.array((tip, RY, RZ)) + np.array(N) * (-0.16)
            p1 = np.array((ec, Y, RZ - abs(Y - RY) * tn)) + np.array(N) * (-0.16)
            beam(b, p0, p1, 0.15, 0.46, 'steel', up=N, r=0.04, k=1, ext=0.06)
    for Y, N, sgn in ((D.eaveF, Nf, -1), (D.eaveB, Nb, 1)):       # slim eave trim
        z = RZ - abs(Y - RY) * tn
        q = np.array((0, Y, z)) + np.array(N) * (-0.17)
        beam(b, (e0, q[1], q[2]), (e1, q[1], q[2]), 0.14, 0.40, 'roof', up=N, r=0.05, k=1, tint=0.82)
    # --- purlins and rafters seen under the overhang at both ends
    for Y1, N, sgn in ((D.eaveF, np.array(Nf), -1), (D.eaveB, np.array(Nb), 1)):
        S = sl(Y1)
        for i in range(1, 9):
            s = S * i / 8.6
            y, z = RY + sgn * s * cs, RZ - s * sn
            t = s / S
            for tip, ec, wall in ((tip0, e0, D.X0), (tip1, e1, D.X1)):
                x = lerp(tip, ec, t)
                q = np.array((0, y, z)) - N * (T + 0.10)
                if abs(x - wall) > 0.3:
                    beam(b, (x, q[1], q[2]), (wall, q[1], q[2]), 0.09, 0.12, 'steel', up=N, r=0.02)
        for tip, ec, wall in ((tip0, e0, D.X0), (tip1, e1, D.X1)):  # one rafter half way out
            m0 = np.array((lerp(tip, wall, 0.45), RY + sgn * 0.55, RZ - 0.55 * tn)) - N * (T + 0.13)
            m1 = np.array((lerp(ec, wall, 0.45), Y1, RZ - abs(Y1 - RY) * tn)) - N * (T + 0.13)
            beam(b, m0, m1, 0.09, 0.14, 'steel', up=N, r=0.02)
    # --- big glazed gables at both ends
    zi = RZ - (T + 0.05) / cs
    zb = D.Z2 + 0.02
    yF, yK = RY - (zi - zb) / tn, RY + (zi - zb) / tn
    door = D.porchY
    ycols = [door - 0.68, door + 0.68] + [door - 0.68 - i * 1.02 for i in range(1, 6)] + [door + 0.68 + i * 1.02 for i in range(1, 5)]
    zrows = [zb + 1.15, zb + 2.3, zb + 3.4, zb + 4.45, zb + 5.4]
    with facing(b, 'left', D.X0 + 0.02), facing(g, 'left', D.X0 + 0.02):
        glazed(b, g, [(-yK, zb), (-yF, zb), (-RY, zi)], [-y for y in ycols], zrows)
        with b.at(0, 0, 0.05):                       # the door leaf and its handle
            prism(b, rect(-door - 0.62, -door + 0.62, zb + 0.02, zb + 2.3), -0.06, 0.08, 'steel', [rect(-door - 0.5, -door + 0.5, zb + 0.16, zb + 2.17)], r=0.025, k=1)
            box(b, -door + 0.36, -door + 0.42, zb + 0.95, zb + 1.35, 0.06, 0.14, 'brass', 0.02, 0)
    with facing(b, 'right', D.X1 - 0.02), facing(g, 'right', D.X1 - 0.02):
        glazed(b, g, [(yF, zb), (yK, zb), (RY, zi)], [RY + 1.06 * i for i in range(-5, 6)], zrows)
    # --- upper half of the trusses inside the lid
    zc = D.Z2 + 2.95
    zz = zi - 0.14
    for x in D.trusses:
        for s in (-1, 1):
            beam(b, (x, RY, zz), (x, RY + s * (zz - zc - 0.25) / tn, zc + 0.25), 0.12, 0.15, 'steel', up=(0, 1, 0), r=0.02)
        rod(b, (x, RY, zc + 0.3), (x, RY, zz), 0.055, 'steel', 8)
        for s in (-1, 1):
            beam(b, (x, RY, zc + 0.75), (x, RY + s * 1.15, zc + 1.75), 0.07, 0.07, 'steel', r=0.02)
    # --- twin cross gables
    for xc in D.dormers:
        _dormer(c, xc, yv0, vy)
    _porch(c)


def _dormer(c, xc, yv0, vy):
    b, g, D = c.roof, c.roof_g, c.D
    da = math.radians(D.dslope); dt, dc, ds = math.tan(da), math.cos(da), math.sin(da)
    DZ, hw, T = D.dridgeZ, D.dhalf, D.droof_t
    tip, ey = D.dtip, D.deave
    se = hw / dc
    a = math.radians(D.slope); tn = math.tan(a)
    ez = DZ - hw * dt
    ext = 0.42                                       # tucked under the main slope
    for s in (-1, 1):
        # slab coordinates: u along the ridge, v up the slope
        if s < 0:
            fr = ((xc, 0, DZ), (0, -1, 0), (dc, 0, ds)); U = lambda y: -y
        else:
            fr = ((xc, 0, DZ), (0, 1, 0), (-dc, 0, ds)); U = lambda y: y
        poly = [(U(ey), -se), (U(tip), 0), (U(yv0 + ext), 0), (U(vy(hw) + ext), -se)]
        vis = [(U(ey), -se), (U(tip), 0), (U(yv0), 0), (U(vy(hw)), -se)]
        with b.frame(*fr):
            prism(b, poly, -T, 0, 'roof', r=0.06, rc=0.08, k=2, caps=(False, True))
            ins = inset_convex(poly, 0.07)
            prism(b, ins, -T - 0.05, -T + 0.04, 'soffit', r=0.02, k=1)
            slope_ribs(b, vis, [], 0.0, margin=0.08)
        # valley strip
        p0 = np.array((xc, yv0, DZ)); p1 = np.array((xc + s * hw, vy(hw), ez))
        N = norm(np.array((s * ds, 0, dc)) + np.array((0, -math.sin(a), math.cos(a))))
        beam(b, p0 + N * 0.02, p1 + N * 0.02, 0.24, 0.11, 'roof', up=N, r=0.04, k=1, tint=0.80)
        # rake board of the beak
        Nd = np.array((s * ds, 0, dc))
        q0 = np.array((xc, tip, DZ)) - Nd * 0.14; q1 = np.array((xc + s * hw, ey, ez)) - Nd * 0.14
        beam(b, q0, q1, 0.15, 0.40, 'steel', up=Nd, r=0.04, k=1, ext=0.05)
        # purlins under the overhang
        for i in range(1, 6):
            t = i / 5.6
            y = lerp(tip, ey, t); x = xc + s * hw * t; z = DZ - hw * t * dt
            q = np.array((x, 0, z)) - Nd * (T + 0.09)
            if D.dfront - y > 0.25:
                beam(b, (q[0], y + 0.06, q[2]), (q[0], D.dfront + 0.02, q[2]), 0.09, 0.11, 'steel', up=Nd, r=0.02)
    rod(b, (xc, tip - 0.05, DZ + 0.02), (xc, yv0 + 0.1, DZ + 0.02), 0.15, 'roof', 16, tint=1.12, e=0.06)
    # glazed triangle above the tie beam
    zi = DZ - (T + 0.05) / dc
    w = D.dbox
    ztie = D.dtie
    yz = D.dfront
    zu = lambda dx: zi - abs(dx) * dt                # underside of the dormer roof
    wt = min(w + 0.42, (zi - ztie) / dt)
    with facing(b, 'front', yz), facing(g, 'front', yz):
        glazed(b, g, [(xc - wt, ztie), (xc + wt, ztie), (xc, zi)], [xc + 0.92 * i for i in range(-3, 4)], [ztie + 1.05, ztie + 2.0], mu=0.09)
        box(b, xc - w - 0.1, xc + w + 0.1, ztie - 0.1, ztie + 0.12, -0.1, 0.1, 'steel', 0.03, 1)
        for s in (-1, 1):                            # corner posts
            zr = D.ridgeZ - (D.ridgeY - yz) * tn
            box(b, xc + s * w - 0.075, xc + s * w + 0.075, zr - 0.1, max(ztie, zu(w)) + 0.05, -0.075, 0.075, 'steel', 0.025, 1)
    # glazed cheeks between main slope, post and dormer eave
    for s, side in ((-1, 'left'), (1, 'right')):
        zt = zu(w) + 0.02
        zr = lambda y: D.ridgeZ - (D.ridgeY - y) * tn
        yb = D.ridgeY - (D.ridgeZ - zt) / tn
        tri = [(yz + 0.02, zr(yz) + 0.02), (yb, zt), (yz + 0.02, zt)]
        sg = -1 if side == 'left' else 1
        with facing(b, side, xc + s * w), facing(g, side, xc + s * w):
            glazed(b, g, [(sg * y, z) for y, z in tri], [sg * (yz + 0.95)], [zr(yz) + 1.05, zr(yz) + 1.95], fr=0.10, mu=0.075, depth=0.1)
    # recessed door screen behind the balcony
    yi = yz + 1.45
    with facing(b, 'front', yi), facing(g, 'front', yi):
        R = rect(xc - w + 0.1, xc + w - 0.1, D.Z2 + 0.03, ztie + 0.02)
        glazed(b, g, R, [xc - 1.45, xc - 0.55, xc + 0.55, xc + 1.45], [D.Z2 + 2.3], fr=0.09, mu=0.07, depth=0.08)


def _porch(c):
    """Little gabled porch over the loft door on the pool side."""
    b, D = c.roof, c.D
    al = math.radians(43); tn, cs, sn = math.tan(al), math.cos(al), math.sin(al)
    y0, z0, hw, T = D.porchY, D.porchZ, D.porchW, 0.15
    xt, xe, xi = D.porch_tip, D.porch_tip + 0.55, D.X0 + 0.05
    se = hw / cs
    for s in (-1, 1):
        if s < 0:                                    # slope falling to -y
            fr = ((0, y0, z0), (1, 0, 0), (0, cs, sn)); U = lambda x: x
        else:
            fr = ((0, y0, z0), (-1, 0, 0), (0, -cs, sn)); U = lambda x: -x
        poly = [(U(xe), -se), (U(xi), -se), (U(xi), 0), (U(xt), 0)]
        with b.frame(*fr):
            prism(b, poly, -T, 0, 'roof', r=0.045, rc=0.05, k=2, caps=(False, True))
            prism(b, inset_convex(poly, 0.05), -T - 0.03, -T + 0.03, 'soffit', r=0.015, k=1)
            slope_ribs(b, poly, [], 0.0, step=0.42, w=0.10, h=0.06, margin=0.06)
        N = np.array((0, s * sn, cs))
        q0 = np.array((xt, y0, z0)) - N * 0.08; q1 = np.array((xe, y0 + s * hw, z0 - hw * tn)) - N * 0.08
        beam(b, q0, q1, 0.12, 0.28, 'steel', up=N, r=0.03, k=1, ext=0.04)
    rod(b, (xt - 0.03, y0, z0 + 0.01), (xi, y0, z0 + 0.01), 0.10, 'roof', 14, tint=1.12, e=0.04)


def stair(c):
    """Black steel stair on the pool side with its landing; it stays with the base."""
    b, D = c.base, c.D
    x1, Z = D.X0 - 0.06, D.Z2
    xl, xb = D.stair                                 # landing edge, foot
    y0, y1 = D.porchY - 0.72, D.porchY + 0.72
    box(b, xl, x1, y0, y1, Z - 0.15, Z - 0.02, 'steel', 0.03, 1)
    planks(b, xl + 0.04, x1 - 0.02, y0 + 0.05, y1 - 0.05, Z - 0.04, Z + 0.01, c.rng, 0.2, 'y', 'steel_light', 0.05)
    for y in (y0 + 0.08, y1 - 0.08):
        rod(b, (xl + 0.08, y, 0), (xl + 0.08, y, D.porchZ - D.porchW * 0.70), 0.055, 'steel', 10)
    n = 14
    for i in range(n):
        t = (i + 0.5) / n
        x, z = lerp(xl, xb, t), Z * (1 - (i + 1) / (n + 0.6))
        box(b, x - 0.17, x + 0.15, y0 + 0.06, y1 - 0.06, z - 0.03, z + 0.035, 'steel_light', 0.02, 0, 1.0)
    for y in (y0, y1):
        beam(b, (xl + 0.05, y, Z - 0.12), (xb - 0.12, y, 0.02), 0.09, 0.26, 'steel', r=0.03, k=1)
        for i in range(5):
            t = i / 4
            x, z = lerp(xl, xb, t), lerp(Z, 0.12, t)
            rbox(b, (x, y, z + 0.5), (0.075, 0.075, 1.0), 'steel', 0.02, 0)
        for h in (0.38, 0.68):
            rod(b, (xl, y, Z + h), (xb, y, 0.12 + h), 0.024, 'steel', 6)
        beam(b, (xl, y, Z + 1.0), (xb, y, 0.12 + 1.0), 0.11, 0.09, 'steel', r=0.03, k=1, ext=0.05)
        rod(b, (xl, y, Z + 1.0), (x1, y, Z + 1.0), 0.04, 'steel', 8)
        rod(b, (xl, y, Z + 0.5), (x1, y, Z + 0.5), 0.024, 'steel', 6)
    box(b, xb - 0.75, xb + 0.35, y0 - 0.2, y1 + 0.2, -0.04, 0.07, 'paving', 0.04, 1)
