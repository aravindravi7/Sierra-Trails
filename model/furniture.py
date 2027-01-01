"""furniture.py - little toy furniture. Every piece stands on local z = 0, its front faces local -y."""
import math

import numpy as np
from kit import *


def rug(b, x0, x1, y0, y1, z, mat, border=None, tint=1.0):
    box(b, x0, x1, y0, y1, z, z + 0.05, mat, 0.025, 1, tint)
    if border:
        for f in (0.12,):
            w = 0.07
            for a in ((x0 + f, x1 - f, y0 + f, y0 + f + w), (x0 + f, x1 - f, y1 - f - w, y1 - f),
                      (x0 + f, x0 + f + w, y0 + f, y1 - f), (x1 - f - w, x1 - f, y0 + f, y1 - f)):
                box(b, *a, z + 0.04, z + 0.058, border, 0.01, 0)


def bed(b, x, y, z, w=1.95, l=2.2, base='redwood', runner='sand', head='grey_soft', rz=0, pillows=4, accent=None):
    """Head against +y."""
    with b.at(x, y, z, rz=rz):
        box(b, -w / 2 - 0.1, w / 2 + 0.1, -l / 2 - 0.1, l / 2, 0.06, 0.30, base, 0.05, 1)
        box(b, -w / 2, w / 2, -l / 2, l / 2 - 0.02, 0.26, 0.58, 'linen', 0.13, 2)
        box(b, -w / 2 - 0.045, w / 2 + 0.045, -l / 2 - 0.045, l / 2 - 0.78, 0.33, 0.645, 'linen', 0.14, 2, 1.03)
        box(b, -w / 2 - 0.075, w / 2 + 0.075, -l / 2 + 0.12, -l / 2 + 0.66, 0.35, 0.68, runner, 0.14, 2)
        n = 7
        for i in range(n):                           # channel-tufted headboard
            u = (w + 0.2) / n
            box(b, -w / 2 - 0.1 + i * u, -w / 2 - 0.1 + (i + 1) * u, l / 2 - 0.02, l / 2 + 0.15, 0.1, 1.18, head, 0.06, 2)
        for sx in (-1, 1):
            cushion(b, (sx * w * 0.245, l / 2 - 0.28, 0.76), (w * 0.44, 0.52, 0.27), 'linen', rx=24)
            if pillows > 2:
                cushion(b, (sx * w * 0.235, l / 2 - 0.56, 0.72), (w * 0.38, 0.42, 0.22), accent or 'linen', rx=16)


def side_table(b, x, y, z, mat='teal', lamp=True, s=0.5):
    with b.at(x, y, z):
        box(b, -s / 2, s / 2, -s / 2, s / 2, 0.0, 0.5, mat, 0.05, 1)
        if lamp:
            table_lamp(b, 0, 0, 0.5)


def table_lamp(b, x, y, z, s=1.0):
    with b.at(x, y, z, s=s):
        cyl(b, (0, 0, 0), 0.09, 0.04, 'steel', e=0.015, seg=14)
        cyl(b, (0, 0, 0.02), 0.03, 0.22, 'steel', e=0.01, seg=8)
        cyl(b, (0, 0, 0.2), 0.17, 0.26, 'lamp', r1=0.12, e=0.03, seg=18)


def floor_lamp(b, x, y, z, h=1.5):
    with b.at(x, y, z):
        cyl(b, (0, 0, 0), 0.17, 0.05, 'steel', e=0.02, seg=16)
        cyl(b, (0, 0, 0), 0.03, h, 'steel', e=0.01, seg=8)
        cyl(b, (0, 0, h - 0.08), 0.25, 0.36, 'lamp', r1=0.17, e=0.04, seg=20)


def plant(b, x, y, z, rng, h=0.7, pot='terracotta', mat='leaf', s=1.0):
    with b.at(x, y, z, s=s, rz=float(rng.uniform(0, 360))):
        cyl(b, (0, 0, 0), 0.15, 0.27, pot, r1=0.2, e=0.03, seg=16)
        cyl(b, (0, 0, 0.24), 0.165, 0.04, 'soil', e=0.015, seg=14)
        n = 7
        for i in range(n):
            a = TAU * i / n + rng.uniform(-0.2, 0.2)
            t = rng.uniform(0.25, 0.75)
            leaf(b, (0, 0, 0.26), a, h * rng.uniform(0.75, 1.1), t, 0.15 * h, mat, rng.uniform(0.88, 1.16))
        leaf(b, (0, 0, 0.26), 0.4, h * 1.1, 0.1, 0.13 * h, mat, 1.1)


def leaf(b, base, ang, length, tilt, width, mat, tint=1.0, bend=0.5):
    """A thick pointed leaf bending outward."""
    n = 7
    t = np.linspace(0, 1, n)
    th = tilt + bend * t ** 1.5
    dx = np.concatenate([[0], np.cumsum(np.sin(th[1:]) * length / (n - 1))])
    dz = np.concatenate([[0], np.cumsum(np.cos(th[1:]) * length / (n - 1))])
    w = width * np.sin(np.pi * np.clip(t * 0.93 + 0.07, 0, 1)) ** 0.8
    seg = 8
    a = np.linspace(0, TAU, seg, endpoint=False)
    V = []
    for i in range(n):
        T = np.array([math.sin(th[i]), 0, math.cos(th[i])]); B = np.array([math.cos(th[i]), 0, -math.sin(th[i])])
        c = np.array([dx[i], 0, dz[i]])
        V.append(c + np.outer(np.cos(a) * w[i], (0, 1, 0)) + np.outer(np.sin(a) * max(0.022, w[i] * 0.22), B))
    V = np.concatenate(V)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(seg), indexing='ij'); i, j = i.ravel(), j.ravel(); j2 = (j + 1) % seg
    Q = np.c_[i * seg + j, i * seg + j2, (i + 1) * seg + j2, (i + 1) * seg + j]
    F = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
    N = mesh_normals(V, F)
    c = V.reshape(n, seg, 3).mean(1).repeat(seg, 0)
    if ((V - c) * N).sum() < 0:
        N = -N; Q = Q[:, ::-1]
    with b.at(*base, rz=math.degrees(ang)):
        b.add(V, N, Q, mat, tint)


def coffee_table(b, x, y, z, w=1.1, l=0.7, h=0.42, mat='redwood', top='glass_table', rz=0):
    with b.at(x, y, z, rz=rz):
        box(b, -w / 2, w / 2, -l / 2, l / 2, h - 0.07, h, mat, 0.03, 1)
        box(b, -w / 2 + 0.09, w / 2 - 0.09, -l / 2 + 0.09, l / 2 - 0.09, h - 0.03, h + 0.012, top, 0.02, 1)
        for sx in (-1, 1):
            for sy in (-1, 1):
                beam(b, (sx * (w / 2 - 0.05), sy * (l / 2 - 0.05), h - 0.04), (sx * (w / 2 - 0.2), sy * (l / 2 - 0.1), 0), 0.07, 0.07, mat, r=0.02)
        box(b, -w / 2 + 0.17, w / 2 - 0.17, -l / 2 + 0.07, l / 2 - 0.07, 0.02, 0.07, mat, 0.02, 0)


def lounge_chair(b, x, y, z, mat, rz=0, dots=None, legs='steel', s=1.0):
    """Armless bedroom chair with a curved back."""
    with b.at(x, y, z, rz=rz, s=s):
        for sx in (-1, 1):
            for sy in (-1, 1):
                rod(b, (sx * 0.24, sy * 0.22, 0.24), (sx * 0.29, sy * 0.28, 0), 0.03, legs, 8, 0.022)
        box(b, -0.34, 0.34, -0.36, 0.30, 0.2, 0.42, mat, 0.09, 2)
        with b.at(0, 0.28, 0.40, rx=-13):
            box(b, -0.35, 0.35, -0.07, 0.07, 0.06, 0.52, mat, 0.065, 2)
            if dots:
                for i in range(4):
                    for j in range(3):
                        sphere(b, (-0.23 + i * 0.153 + (0.07 if j % 2 else 0) * (i < 3), -0.07, 0.15 + j * 0.14), (0.035, 0.016, 0.035), dots, 1)
        if dots:
            for i in range(4):
                for j in range(4):
                    if i == 3 and j % 2:
                        continue
                    sphere(b, (-0.23 + i * 0.153 + (0.07 if j % 2 else 0), -0.25 + j * 0.14, 0.42), (0.035, 0.035, 0.016), dots, 1)


def wood_armchair(b, x, y, z, mat='timber', rz=0, seat=None, s=1.0):
    """Slatted garden armchair, like the ones on the balcony."""
    with b.at(x, y, z, rz=rz, s=s):
        for sx in (-1, 1):
            beam(b, (sx * 0.33, -0.34, 0), (sx * 0.33, -0.26, 0.6), 0.07, 0.08, mat, up=(0, 1, 0), r=0.02)
            beam(b, (sx * 0.33, 0.36, 0), (sx * 0.33, -0.1, 0.56), 0.07, 0.08, mat, up=(0, 1, 0), r=0.02)
            box(b, sx * 0.33 - 0.055, sx * 0.33 + 0.055, -0.38, 0.34, 0.58, 0.65, mat, 0.03, 1)
        for i in range(4):
            box(b, -0.3, 0.3, -0.32 + i * 0.155, -0.32 + i * 0.155 + 0.13, 0.33, 0.39, mat, 0.025, 0, 1.06)
        with b.at(0, 0.26, 0.36, rx=-20):
            for i in range(4):
                box(b, -0.29 + i * 0.15, -0.29 + i * 0.15 + 0.125, -0.03, 0.03, 0.0, 0.66, mat, 0.025, 0, 1.03)
        if seat:
            box(b, -0.28, 0.28, -0.3, 0.26, 0.38, 0.47, seat, 0.04, 1)


def sofa(b, x, y, z, w=2.2, mat='sofa', frame='redwood', rz=0, seats=3, d=0.95, bolster=True, low=False):
    with b.at(x, y, z, rz=rz):
        h = 0.0 if not low else -0.06
        if not low:
            for sx in (-1, 1):
                box(b, sx * w / 2 - 0.065, sx * w / 2 + 0.065, -d / 2, d / 2, 0.0, 0.62, frame, 0.04, 1)
            box(b, -w / 2, w / 2, -d / 2 + 0.05, d / 2 - 0.02, 0.12, 0.24, frame, 0.03, 1)
        else:                                        # plump leather sofa
            box(b, -w / 2 - 0.04, w / 2 + 0.04, -d / 2 + 0.03, d / 2, 0.05, 0.3, mat, 0.1, 2, 0.9)
            for sx in (-1, 1):
                box(b, sx * w / 2 - 0.15, sx * w / 2 + 0.15, -d / 2, d / 2 - 0.02, 0.05, 0.62, mat, 0.14, 2)
        iw = w - (0.13 if not low else 0.3)
        u = iw / seats
        for i in range(seats):
            a = -iw / 2 + i * u
            box(b, a + 0.012, a + u - 0.012, -d / 2 - 0.01, d / 2 - 0.2, 0.22, 0.46 + h * 0, mat, 0.085, 2, 1.0 if i % 2 else 1.03)
            with b.at(0, d / 2 - 0.2, 0.4, rx=-12):
                box(b, a + 0.012, a + u - 0.012, -0.03, 0.17, 0.0, 0.56, mat, 0.085, 2, 1.0 if i % 2 else 1.03)
        if bolster and not low:
            for sx in (-1, 1):
                rod(b, (sx * (w / 2 - 0.2), -d / 2 + 0.1, 0.56), (sx * (w / 2 - 0.2), d / 2 - 0.3, 0.56), 0.1, mat, 14, tint=0.93, e=0.05)


def dining(b, x, y, z, rz=0, l=2.6, w=1.0):
    """Long table along local x, bench at +y, three chairs at -y."""
    with b.at(x, y, z, rz=rz):
        for i in range(4):
            box(b, -l / 2, l / 2, -w / 2 + i * w / 4 + 0.006, -w / 2 + (i + 1) * w / 4 - 0.006, 0.70, 0.78, 'timber', 0.025, 0, (1.05, 0.95, 1.02, 0.97)[i])
        for sx in (-1, 1):
            q = sx * (l / 2 - 0.35)
            beam(b, (q, -w / 2 + 0.1, 0), (q, w / 2 - 0.1, 0.72), 0.09, 0.09, 'timber', up=(1, 0, 0), r=0.02, tint=0.9)
            beam(b, (q, w / 2 - 0.1, 0), (q, -w / 2 + 0.1, 0.72), 0.09, 0.09, 'timber', up=(1, 0, 0), r=0.02, tint=0.9)
        for i in range(3):                           # placemats, plates
            for sy in (-1, 1):
                px = -l / 2 + 0.5 + i * (l - 1.0) / 2
                box(b, px - 0.19, px + 0.19, sy * w * 0.27 - 0.14, sy * w * 0.27 + 0.14, 0.775, 0.792, 'sand', 0.01, 0)
                cyl(b, (px, sy * w * 0.27, 0.79), 0.11, 0.025, 'white', e=0.012, seg=16)
        lathe(b, [(0, 0.78), (0.1, 0.785), (0.17, 0.86), (0.15, 0.87), (0.0, 0.82)], 'tomato', 18)
        for i in range(3):
            chair(b, -l / 2 + 0.5 + i * (l - 1.0) / 2, -w / 2 - 0.28, 0, rz=180)
        with b.at(0, w / 2 + 0.33, 0):               # slatted bench
            for i in range(4):
                box(b, -l / 2 + 0.15, l / 2 - 0.15, -0.2 + i * 0.1, -0.2 + i * 0.1 + 0.085, 0.4, 0.46, 'timber', 0.02, 0, 0.95 + 0.04 * i)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    box(b, sx * (l / 2 - 0.25) - 0.04, sx * (l / 2 - 0.25) + 0.04, sy * 0.15 - 0.04, sy * 0.15 + 0.04, 0, 0.42, 'timber', 0.015, 0)


def chair(b, x, y, z, rz=0, seat='sofa_dark', mat='timber', s=1.0):
    with b.at(x, y, z, rz=rz, s=s):
        for sx in (-1, 1):
            rod(b, (sx * 0.2, -0.2, 0.44), (sx * 0.24, -0.25, 0), 0.032, mat, 8, 0.024)
            rod(b, (sx * 0.22, 0.2, 0.82), (sx * 0.25, 0.28, 0), 0.034, mat, 8, 0.024)
        box(b, -0.25, 0.25, -0.24, 0.22, 0.40, 0.49, seat, 0.04, 1)
        box(b, -0.27, 0.27, 0.16, 0.24, 0.68, 0.86, mat, 0.035, 1)


def tv_unit(b, x, y, z, rz=0, w=1.9):
    with b.at(x, y, z, rz=rz):
        box(b, -w / 2, w / 2, -0.2, 0.2, 0.12, 0.52, 'redwood', 0.03, 1)
        for i in range(3):
            box(b, -w / 2 + 0.05 + i * (w - 0.1) / 3 + 0.02, -w / 2 + 0.05 + (i + 1) * (w - 0.1) / 3 - 0.02, -0.22, -0.18, 0.17, 0.47, 'timber', 0.02, 0)
        for sx in (-1, 1):
            box(b, sx * (w / 2 - 0.15) - 0.03, sx * (w / 2 - 0.15) + 0.03, -0.12, 0.12, 0, 0.14, 'steel', 0.01, 0)
        box(b, -0.62, 0.62, 0.0, 0.07, 0.58, 1.32, 'steel', 0.03, 1)
        box(b, -0.57, 0.57, -0.012, 0.02, 0.63, 1.27, 'screen', 0.01, 0)
        box(b, -0.2, 0.2, -0.1, 0.14, 0.51, 0.56, 'steel', 0.02, 0)


def pendant(b, x, y, z0, z1, r=0.28, mat='lamp', cord='steel'):
    """Globe lamp hanging from z1 down to z0 (globe centre)."""
    rod(b, (x, y, z0), (x, y, z1), 0.014, cord, 6)
    sphere(b, (x, y, z0), r, mat, 3)
    for k in range(6):
        a = TAU * k / 6
        P = [(x + (r + 0.02) * math.sin(t) * math.cos(a), y + (r + 0.02) * math.sin(t) * math.sin(a), z0 + (r + 0.02) * math.cos(t)) for t in np.linspace(0.25, math.pi - 0.25, 10)]
        tube(b, P, 0.022, 'copper', 5)


def kitchen(b, x0, x1, y1, z, rng, right=True):
    """Counter along the back wall (y1) and an arm coming forward on the right."""
    d = 0.62
    box(b, x0, x1, y1 - d, y1, z + 0.08, z + 0.86, 'teal_soft', 0.03, 1)
    box(b, x0 - 0.02, x1, y1 - d - 0.05, y1, z + 0.86, z + 0.94, 'stone_top', 0.03, 1)
    n = max(3, int((x1 - x0) / 0.62))
    for i in range(n):
        a = x0 + 0.03 + i * (x1 - x0 - 0.06) / n
        c = a + (x1 - x0 - 0.06) / n
        box(b, a + 0.02, c - 0.02, y1 - d - 0.03, y1 - d + 0.02, z + 0.16, z + 0.8, 'teal_soft', 0.02, 0, 1.08)
        box(b, (a + c) / 2 - 0.1, (a + c) / 2 + 0.1, y1 - d - 0.055, y1 - d - 0.02, z + 0.7, z + 0.735, 'brass', 0.01, 0)
    xh = lerp(x0, x1, 0.42)                          # hob with pots
    box(b, xh - 0.36, xh + 0.36, y1 - 0.52, y1 - 0.08, z + 0.93, z + 0.965, 'steel', 0.015, 0)
    for i, (dx, dy) in enumerate(((-0.18, -0.4), (0.18, -0.4), (-0.18, -0.2), (0.18, -0.2))):
        cyl(b, (xh + dx, y1 + dy, z + 0.96), 0.085, 0.02, 'steel_light', e=0.008, seg=12)
    cyl(b, (xh - 0.18, y1 - 0.4, z + 0.975), 0.13, 0.16, 'tomato', e=0.03, seg=18)
    cyl(b, (xh - 0.18, y1 - 0.4, z + 1.13), 0.12, 0.03, 'tomato', e=0.015, seg=18, tint=1.1)
    sphere(b, (xh - 0.18, y1 - 0.4, z + 1.18), 0.03, 'steel', 1)
    lathe(b, [(0.0, 0), (0.1, 0.0), (0.12, 0.05), (0.1, 0.13), (0.05, 0.16), (0.0, 0.165)], 'marigold', 16, c=(xh + 0.18, y1 - 0.2, z + 0.975))
    xs = lerp(x0, x1, 0.80)                          # sink
    box(b, xs - 0.26, xs + 0.26, y1 - 0.48, y1 - 0.12, z + 0.925, z + 0.955, 'steel_light', 0.03, 1)
    box(b, xs - 0.2, xs + 0.2, y1 - 0.43, y1 - 0.17, z + 0.94, z + 0.96, 'steel', 0.03, 1, 1.8)
    tube(b, bezier((xs, y1 - 0.08, z + 0.94), (xs, y1 - 0.08, z + 1.3), (xs, y1 - 0.26, z + 1.3), (xs, y1 - 0.28, z + 1.16), 8), 0.02, 'steel_light', 6)
    # wall shelves with jars
    cols = ['tomato', 'marigold', 'white', 'teal', 'leaf', 'copper']
    for k, zz in enumerate((1.5, 1.95)):
        box(b, x0 + 0.05, x1 - 0.1, y1 - 0.26, y1, z + zz, z + zz + 0.05, 'timber', 0.02, 0)
        x = x0 + 0.2
        while x < x1 - 0.3:
            r = rng.uniform(0.055, 0.085)
            cyl(b, (x, y1 - 0.13, z + zz + 0.05), r, rng.uniform(0.13, 0.24), cols[int(rng.integers(len(cols)))], e=0.025, seg=12)
            x += r * 2 + rng.uniform(0.05, 0.16)


def fridge(b, x, y, z, rz=0):
    with b.at(x, y, z, rz=rz):
        box(b, -0.36, 0.36, -0.34, 0.34, 0.03, 1.75, 'tomato', 0.08, 2)
        box(b, -0.345, 0.345, -0.37, -0.3, 0.07, 1.12, 'tomato', 0.05, 1, 1.05)
        box(b, -0.345, 0.345, -0.37, -0.3, 1.15, 1.71, 'tomato', 0.05, 1, 1.05)
        for a, c in ((0.75, 1.05), (1.22, 1.45)):
            box(b, 0.22, 0.27, -0.42, -0.36, a, c, 'steel_light', 0.02, 0)


def bunk(b, x, y, z, rz=0, l=2.1, w=1.05):
    """Bunk bed, long side along local x, wall at +y, ladder at the front."""
    with b.at(x, y, z, rz=rz):
        for sx in (-1, 1):
            for sy in (-1, 1):
                box(b, sx * l / 2 - 0.055, sx * l / 2 + 0.055, sy * w / 2 - 0.055, sy * w / 2 + 0.055, 0, 1.95, 'redwood', 0.03, 1)
        for zz, col in ((0.32, 'tomato'), (1.28, 'marigold')):
            box(b, -l / 2, l / 2, -w / 2, w / 2, zz - 0.1, zz + 0.04, 'redwood', 0.03, 1)
            box(b, -l / 2 + 0.05, l / 2 - 0.05, -w / 2 + 0.04, w / 2 - 0.04, zz + 0.02, zz + 0.24, 'linen', 0.09, 2)
            box(b, -l / 2 + 0.62, l / 2 - 0.03, -w / 2 + 0.01, w / 2 - 0.02, zz + 0.06, zz + 0.285, col, 0.1, 2)
            cushion(b, (-l / 2 + 0.36, 0, zz + 0.32), (0.42, w * 0.7, 0.2), 'linen')
        for sy in (-1, 1):
            box(b, -l / 2, l / 2 - (0.62 if sy < 0 else 0), sy * w / 2 - 0.035, sy * w / 2 + 0.035, 1.72, 1.80, 'redwood', 0.025, 0)
            for i in range(5 if sy < 0 else 7):
                box(b, -l / 2 + 0.2 + i * 0.28 - 0.025, -l / 2 + 0.2 + i * 0.28 + 0.025, sy * w / 2 - 0.025, sy * w / 2 + 0.025, 1.3, 1.74, 'redwood', 0.012, 0)
        for sx in (0, 0.42):
            beam(b, (l / 2 - 0.55 + sx, -w / 2 - 0.24, 0), (l / 2 - 0.55 + sx, -w / 2 - 0.03, 1.72), 0.06, 0.06, 'timber', up=(0, 1, 0), r=0.02)
        for i in range(5):
            t = 0.17 + i * 0.17
            rod(b, (l / 2 - 0.55, -w / 2 - 0.24 + 0.21 * t, 1.72 * t), (l / 2 - 0.13, -w / 2 - 0.24 + 0.21 * t, 1.72 * t), 0.028, 'timber', 6)


def bathroom(b, x0, x1, y0, y1, z, flip=False):
    """WC, basin and a glass shower inside the given box."""
    w, d = x1 - x0, y1 - y0
    box(b, x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, z, z + 0.03, 'tile_blue', 0.01, 0)
    with b.at(x0 + w * 0.5, y1 - 0.02, z + 0.03):
        box(b, -0.2, 0.2, -0.2, -0.02, 0.3, 0.72, 'white', 0.05, 2)
        with b.at(0, -0.42, 0, s=(1, 1.25, 1)):
            lathe(b, [(0.0, 0), (0.13, 0.0), (0.12, 0.14), (0.19, 0.33), (0.2, 0.38), (0.17, 0.41), (0.0, 0.415)], 'white', 20)
    bx = x1 - 0.32 if not flip else x0 + 0.32
    with b.at(bx, y1 - 0.26, z + 0.03):
        box(b, -0.26, 0.26, -0.2, 0.22, 0.0, 0.66, 'timber', 0.03, 1)
        box(b, -0.28, 0.28, -0.22, 0.22, 0.66, 0.78, 'white', 0.05, 2)
        cyl(b, (0, -0.01, 0.765), 0.14, 0.02, 'tile_blue', e=0.008, seg=16)
    sx = x0 + 0.38 if not flip else x1 - 0.38
    box(b, sx - 0.36, sx + 0.36, y1 - 0.78, y1 - 0.03, z + 0.02, z + 0.09, 'white', 0.03, 1)
    cyl(b, (sx, y1 - 0.4, z + 0.085), 0.05, 0.012, 'steel_light', e=0.004, seg=10)


def floor_seat(b, x, y, z, mat, rz=0, w=0.85, back=True):
    with b.at(x, y, z, rz=rz):
        box(b, -w / 2, w / 2, -w / 2, w / 2, 0.0, 0.2, mat, 0.085, 2)
        if back:
            with b.at(0, w / 2 - 0.12, 0.16, rx=-14):
                box(b, -w / 2, w / 2, -0.09, 0.09, 0.0, 0.46, mat, 0.085, 2, 1.04)


def carrom(b, x, y, z, rng, rz=0, s=1.0):
    with b.at(x, y, z, rz=rz, s=s):
        for sx in (-1, 1):
            for sy in (-1, 1):
                rod(b, (sx * 0.3, sy * 0.3, 0.46), (sx * 0.38, sy * 0.38, 0), 0.035, 'steel', 8)
        box(b, -0.52, 0.52, -0.52, 0.52, 0.44, 0.54, 'redwood', 0.03, 1)
        box(b, -0.45, 0.45, -0.45, 0.45, 0.50, 0.55, 'sand', 0.01, 0, 1.05)
        for sx in (-1, 1):
            for sy in (-1, 1):
                cyl(b, (sx * 0.4, sy * 0.4, 0.545), 0.05, 0.012, 'steel', e=0.004, seg=12)
        cyl(b, (0, 0, 0.55), 0.12, 0.008, 'tomato', e=0.003, seg=18)
        for i in range(13):
            a, r = rng.uniform(0, TAU), rng.uniform(0.05, 0.33)
            cyl(b, (r * math.cos(a), r * math.sin(a), 0.55), 0.032, 0.025, ('steel', 'linen', 'linen', 'tomato')[i % 4 if i < 12 else 3], e=0.008, seg=10)


def speaker(b, x, y, z, rz=0):
    """Party speaker for karaoke, with a mic stand."""
    with b.at(x, y, z, rz=rz):
        box(b, -0.24, 0.24, -0.2, 0.2, 0.03, 1.05, 'steel', 0.07, 2)
        for zz, r in ((0.34, 0.17), (0.74, 0.13)):
            with b.frame((0, -0.2, zz), (1, 0, 0), (0, 0, 1)):
                cyl(b, (0, 0, -0.01), r, 0.035, 'tomato', e=0.012, seg=22)
                cyl(b, (0, 0, 0.0), r * 0.8, 0.032, 'steel', e=0.01, seg=20)
                sphere(b, (0, 0, 0.025), (r * 0.35, r * 0.35, 0.03), 'marigold', 2)
        rod(b, (0.5, -0.2, 0), (0.5, -0.2, 1.25), 0.02, 'steel', 6)
        cyl(b, (0.5, -0.2, 0), 0.16, 0.03, 'steel', e=0.012, seg=16)
        rod(b, (0.5, -0.2, 1.22), (0.42, -0.36, 1.32), 0.03, 'steel_light', 8, 0.045)
        sphere(b, (0.415, -0.37, 1.325), 0.055, 'tomato', 2)
