"""garden.py - the slab of hillside the villa stands on: turf, laterite, pool terrace, trees, stream, court."""
import math

import numpy as np
from furniture import plant, wood_armchair
from house import facing, pane, planks, rail, stones, tiles
from kit import *


# ------------------------------------------------------------------ ground shape
def interp(x, xs, ys):
    """Smooth piecewise interpolation."""
    x = np.asarray(x, float)
    out = np.full(x.shape, float(ys[0]))
    for i in range(len(xs) - 1):
        out = np.where(x >= xs[i], ys[i] + (ys[i + 1] - ys[i]) * smooth(xs[i], xs[i + 1], x), out)
    return np.where(x >= xs[-1], ys[-1], out)


def ground(D, x, y):
    """Height of the hillside: level with the yard at the back, falling to the valley at the front."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    xs = [D.bx0, D.bx0 + 3.0, D.pool_x0 - 0.5, D.pool_x1 + 0.4, D.X0 - 0.2, D.X0 + 1.5, D.X1 - 1.5, D.X1 + 0.6, D.bx1 - 2.0, D.bx1]
    lo = interp(x, xs, [-8.0, -5.6, -1.4, -1.0, -0.2, 0.5, 0.5, -3.4, -7.4, -8.4])
    hi = interp(x, xs, [3.2, 2.6, 1.4, 1.5, 1.6, 4.6, 4.6, 4.2, 4.6, 4.6])
    t = smooth(0, 1, (y - lo) / (hi - lo))
    front = D.ZG - 0.06 - 1.55 * smooth(-6.4, D.by0 - 0.5, y)
    front = front + 0.45 * smooth(D.X0 - 2, D.bx0 + 2, x) * smooth(-9, -3, y)
    back = 0.0 + 0.9 * smooth(9.0, D.by1, y) * smooth(-9.0, D.bx0 + 4, x)
    h = front + (back - front) * t
    bump = 0.10 * np.sin(x * 0.55 + 1.3) * np.sin(y * 0.62 + 0.4) + 0.06 * np.sin(x * 1.1 - y * 0.7)
    flat = smooth(D.X0 - 5.0, D.X0 - 7.5, x) + smooth(D.X1 + 1.0, D.X1 + 4.0, x)
    h = h + bump * np.clip(flat + smooth(-7, -10, y), 0, 1) * smooth(9.5, 7.0, y)
    # stream bed
    d = stream_dist(D, x, y)
    h = h - 0.30 * np.exp(-(d / 0.75) ** 2)
    # pit under the house and terrace
    inside = (x > D.X0 + 0.12) & (x < D.X1 - 0.12) & (y > D.YF + 0.1) & (y < D.YB - 0.1)
    h = np.where(inside, np.where(y < D.YR + 0.2, D.ZG - 1.0, np.minimum(h, -1.0)), h)
    dk = D.deck
    ind = (x > dk[0] + 0.25) & (x < dk[1] - 0.25) & (y > dk[2] + 0.25) & (y < dk[3] + 0.4)
    h = np.where(ind, np.minimum(h, D.ZG - 0.5), h)
    ip = (x > D.ter[0] + 0.25) & (x < D.ter[1] - 0.25) & (y > D.ter[2] + 0.3) & (y < D.ter[3] - 0.2)
    h = np.where(ip, np.minimum(h, -1.9), h)
    return h


def stream_path(D):
    return D.stream


def stream_dist(D, x, y):
    P = catmull(D.stream, 14)
    d = np.full(np.broadcast(x, y).shape, 1e9)
    for a, b in zip(P[:-1], P[1:]):
        e = b - a; L2 = e @ e
        t = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1]) / L2, 0, 1)
        d = np.minimum(d, np.hypot(x - a[0] - t * e[0], y - a[1] - t * e[1]))
    return d


def catmull(P, n=10):
    P = np.asarray(P, float)
    Q = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]])
    out = []
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    out.append(P[-1])
    return np.array(out)


def outline(D, K=560):
    """Softly rounded toy base."""
    cx, cy = (D.bx0 + D.bx1) / 2, (D.by0 + D.by1) / 2
    a, b = (D.bx1 - D.bx0) / 2, (D.by1 - D.by0) / 2
    th = np.linspace(0, TAU, 4000, endpoint=False)
    e = 2 / D.squircle
    P = np.c_[cx + a * np.sign(np.cos(th)) * np.abs(np.cos(th)) ** e, cy + b * np.sign(np.sin(th)) * np.abs(np.sin(th)) ** e]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1))]
    q = np.linspace(0, s[-1], K, endpoint=False)
    PP = np.r_[P, P[:1]]
    P = np.c_[np.interp(q, s, PP[:, 0]), np.interp(q, s, PP[:, 1])]
    d = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    return P, np.c_[d[:, 1], -d[:, 0]], np.array((cx, cy))


def rings(b, R, mat, tint=1.0, tints=None, up=None):
    """Stitch closed rings of equal length into a smooth skin."""
    K = len(R[0])
    V = np.concatenate(R)
    m = len(R)
    i, j = np.meshgrid(np.arange(m - 1), np.arange(K), indexing='ij'); i, j = i.ravel(), j.ravel(); j2 = (j + 1) % K
    Q = np.c_[i * K + j, i * K + j2, (i + 1) * K + j2, (i + 1) * K + j]
    F = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
    N = mesh_normals(V, F)
    if up is not None and (N @ np.asarray(up, float)).mean() < 0 or up is None and ((V[:, :2] - V[:, :2].mean(0)) * N[:, :2]).sum() < 0:
        N = -N; Q = Q[:, ::-1]
    b.add(V, N, Q, mat, tint if tints is None else np.concatenate(tints))


def terrain(c):
    b, D, rng = c.base, c.D, c.rng
    P, N, C = outline(D)
    K = len(P)
    RL, turf = 0.62, 0.42                            # lip radius, thickness of the turf below it
    inner = P - N * RL
    M = 120
    R, T = [], []
    for j in range(M + 1):
        s = (j / M) ** 0.92
        q = C + (inner - C) * s
        z = ground(D, q[:, 0], q[:, 1])
        R.append(np.c_[q, z])
        n1 = np.sin(q[:, 0] * 0.31 + 1.7) * np.sin(q[:, 1] * 0.37 - 0.6) + 0.5 * np.sin(q[:, 0] * 0.8 + q[:, 1] * 0.55)
        T.append(1 + 0.045 * n1)
    zt = R[-1][:, 2]
    top_R, top_T = [r for r in R], T
    for j in range(1, 7):
        f = j / 6 * math.pi / 2
        q = P - N * RL * (1 - math.sin(f))
        top_R.append(np.c_[q, zt - RL * (1 - math.cos(f))]); top_T.append(np.full(K, 1.02))
    for dz in (0.5, 1.0):
        top_R.append(np.c_[P, zt - RL - turf * dz]); top_T.append(np.full(K, 0.98))
    for j in range(1, 5):
        f = j / 4 * math.pi / 2
        q = P - N * 0.17 * (1 - math.cos(f))
        top_R.append(np.c_[q, zt - RL - turf - 0.17 * math.sin(f)]); top_T.append(np.full(K, 0.9))
    top_R.append(np.c_[P - N * 0.4, zt - RL - turf - 0.17]); top_T.append(np.full(K, 0.8))
    rings(b, top_R, 'grass', tints=top_T, up=(0, 0, 1))
    # laterite: a clean cut with a few painted strata
    z0 = D.zbot
    zs = zt - RL - turf - 0.12
    P2 = P - N * 0.20
    ang = np.linspace(0, TAU, K, endpoint=False)
    w1 = 0.16 * np.sin(5 * ang + 0.5) + 0.10 * np.sin(11 * ang + 2)
    w2 = 0.20 * np.sin(4 * ang + 2.1) + 0.08 * np.sin(9 * ang)
    band = lambda f, w: z0 + (zs - z0) * f + w
    k = np.clip((zs - z0) / 5.0, 0.35, 1.0)          # calmer waves where the cut is low
    B2 = np.maximum(band(0.33, w2 * k), z0 + 0.58)
    B1 = np.maximum(band(0.64, w1 * k), B2 + 0.25)
    rows = [(zs + 0.1, 1.0), (zs, 1.0), (B1 + 0.03, 1.0), (B1 - 0.03, 0.86), (B2 + 0.03, 0.86), (B2 - 0.03, 1.10), (np.full(K, z0 + 0.42), 1.10)]
    SR, ST = [], []
    for i, (z, t) in enumerate(rows):
        SR.append(np.c_[P2 - N * 0.02 * i, np.broadcast_to(z, K)]); ST.append(np.full(K, t))
    for j in range(1, 6):
        f = j / 5 * math.pi / 2
        SR.append(np.c_[P2 - N * (0.12 + 0.42 * (1 - math.cos(f))), np.full(K, z0 + 0.42 * (1 - math.sin(f)))]); ST.append(np.full(K, 1.08))
    SR.append(np.c_[P2 - N * 3.0, np.full(K, z0)]); ST.append(np.full(K, 1.0))
    rings(b, SR, 'laterite', tints=ST)
    # stones embedded in the cut
    k = 0
    while k < 46:
        i = int(rng.integers(K))
        zlo, zhi = z0 + 0.7, zs[i] - 0.5
        z = rng.uniform(zlo, zhi)
        r = rng.uniform(0.12, 0.34)
        p = np.r_[P2[i] - N[i] * 0.10, z]
        rock(b, p, (r * 1.25, r * 1.25, r * 0.8), 'laterite', rng, 2, rng.choice((0.72, 1.22, 1.34)))
        k += 1


# ------------------------------------------------------------------ pool
def pool(c):
    b, g, D, rng = c.base, c.base_g, c.D, c.rng
    x0, x1, y0, y1 = D.ter                           # terrace block
    px0, px1, py0, py1 = D.pool_x0, D.pool_x1, D.pool_y0, D.pool_y1
    zt = D.ZP                                        # terrace level
    zb = -3.9
    # dark wall, big tiles, along the front and both ends
    box(b, x0 + 0.05, x1 - 0.05, y0 + 0.05, y0 + 0.4, zb, zt - 0.05, 'pool_wall', 0.05, 1, 0.8)
    box(b, x1 - 0.4, x1 - 0.05, y0 + 0.05, y1 - 0.05, zb, zt - 0.1, 'pool_wall', 0.05, 1, 0.8)
    box(b, x0 + 0.05, x0 + 0.4, y0 + 0.05, y1 - 0.05, zb, zt - 0.1, 'pool_wall', 0.05, 1, 0.8)
    def clad(side, off, a0, a1, zlo, zhi):
        with facing(b, side, off):
            n = max(1, round((a1 - a0) / 1.0)); m = max(1, round((zhi - zlo) / 0.62))
            for i in range(n):
                for j in range(m):
                    box(b, a0 + i * (a1 - a0) / n + 0.012, a0 + (i + 1) * (a1 - a0) / n - 0.012, zlo + j * (zhi - zlo) / m + 0.012,
                        zlo + (j + 1) * (zhi - zlo) / m - 0.012, -0.08, 0.02, 'pool_wall', 0.025, 1, 1 + rng.uniform(-0.10, 0.12))
    clad('front', y0 + 0.02, x0 + 0.02, x1 - 0.02, zb, zt)
    clad('right', x1 - 0.02, y0 + 0.02, y1 - 0.02, zb, zt - 0.06)
    clad('left', x0 + 0.02, -y1 + 0.02, -y0 - 0.02, zb, zt - 0.06)
    # basin: L-shaped water around the sunken seat
    sx0, sx1, sy0, sy1 = D.seat
    L = [(px0, py0), (px1, py0), (px1, py1), (sx1, py1), (sx1, sy0), (px0, sy0)]
    prism(b, L, zt - 0.62, zt - 0.09, 'water', r=0.02, rc=0.05, k=1)
    # coping: thin and dark on the infinity side, pale stone on the deck side
    box(b, px0 - 0.16, px1 + 0.18, py0 - 0.17, py0 + 0.02, zt - 0.4, zt - 0.045, 'pool_wall', 0.035, 1, 1.25)
    box(b, px1 - 0.02, px1 + 0.36, py0 - 0.17, py1 + 0.3, zt - 0.4, zt + 0.03, 'pool_wall', 0.04, 1, 1.25)
    box(b, sx1 - 0.02, px1 + 0.38, py1 - 0.02, py1 + 0.325, zt - 0.41, zt + 0.036, 'coping', 0.05, 1)
    box(b, px0 - 0.36, px0 + 0.02, py0 - 0.18, sy0 + 0.1, zt - 0.41, zt + 0.036, 'coping', 0.05, 1)
    box(b, x1 - 0.44, x1 + 0.03, py1 + 0.30, y1 + 0.02, zt - 0.45, zt + 0.028, 'coping', 0.05, 1)
    # sunken seat at the corner beside the water
    for i, q in enumerate(((sx0 - 0.33, sx1 + 0.01, sy0 - 0.02, sy0 + 0.22), (sx1 - 0.22, sx1 + 0.02, sy0 - 0.01, sy1 + 0.33), (sx0 - 0.34, sx0 - 0.0, sy0 - 0.01, sy1 + 0.33), (sx0 - 0.33, sx1 + 0.01, sy1, sy1 + 0.34))):
        box(b, *q, zt - 1.0 - 0.01 * i, zt + 0.040 + 0.007 * i, 'coping', 0.05, 1)
    tiles(b, sx0, sx1 - 0.2, sy0 + 0.2, sy1, zt - 1.0, zt - 0.93, rng, 0.42, 'tile_check', 0.22, 0.015, 0.012)
    planks(b, sx0, sx1 - 0.2, sy1 - 0.62, sy1, zt - 0.62, zt - 0.5, rng, 0.2, 'x', 'timber')
    box(b, sx0, sx1 - 0.2, sy1 - 0.56, sy1, zt - 0.95, zt - 0.6, 'timber', 0.03, 1, 0.7)
    planks(b, sx0, sx0 + 0.58, sy0 + 0.22, sy1 - 0.62, zt - 0.62, zt - 0.5, rng, 0.2, 'y', 'timber')
    box(b, sx0, sx0 + 0.52, sy0 + 0.22, sy1 - 0.62, zt - 0.95, zt - 0.6, 'timber', 0.03, 1, 0.7)
    for i, col in enumerate(('marigold', 'tomato', 'marigold')):
        cushion(b, (sx0 + 0.85 + i * 0.8, sy1 - 0.2, zt - 0.28), (0.46, 0.2, 0.44), col, rx=-16)
    # deck
    planks(b, sx0 - 0.34, x1 - 0.42, sy1 + 0.36, y1 - 0.05, zt - 0.09, zt + 0.01, rng, 0.26, 'x')
    planks(b, x0 + 0.02, px0 - 0.36, y0 + 0.05, y1 - 0.05, zt - 0.09, zt + 0.01, rng, 0.26, 'y')
    box(b, x0 + 0.1, x1 - 0.1, py1 - 0.1, y1 - 0.02, zt - 0.6, zt - 0.1, 'timber', 0.03, 1, 0.5)
    box(b, x0 + 0.1, px0 - 0.2, y0 + 0.1, y1 - 0.02, zt - 0.6, zt - 0.1, 'timber', 0.03, 1, 0.5)
    # ladder rails
    for dy in (0, 0.55):
        y = py0 + 1.35 + dy
        P = bezier((px0 - 0.32, y, zt), (px0 - 0.32, y, zt + 1.15), (px0 + 0.38, y, zt + 1.15), (px0 + 0.38, y, zt - 0.2), 18)
        tube(b, P, 0.045, 'chrome', 10)
    # terracotta lattice wall with benches on the far end
    lx = x0 + 0.16
    jali(b, 'left', lx, -y1 + 0.2, -y0 - 0.12, zt, 1.12, rng)
    jali(b, 'front', y0 + 0.16, x0 + 0.06, px0 - 0.5, zt, 1.12, rng)
    ya, yb = y0 + 0.45, y1 - 1.9
    for i in range(3):
        box(b, lx + 0.32 + i * 0.17, lx + 0.32 + i * 0.17 + 0.15, ya, yb, zt + 0.42, zt + 0.5, 'timber', 0.025, 0, 1.0 + 0.05 * i)
    box(b, lx + 0.16, lx + 0.23, ya, yb, zt + 0.6, zt + 0.98, 'timber', 0.025, 0, 0.95)
    for y in np.linspace(ya + 0.3, yb - 0.3, 4):
        box(b, lx + 0.16, lx + 0.78, y - 0.05, y + 0.05, zt + 0.02, zt + 0.42, 'steel', 0.02, 0)
    # loungers with parasol on the deck
    for i in range(3):
        lounger(b, D.pool_x1 - 1.6 - i * 1.5, y1 - 1.45, zt + 0.01, ('marigold', 'tomato', 'marigold')[i])
    # steps from the terrace down to the lawn
    for i in range(3):
        box(b, x1 - 0.1, x1 + 0.36 * (i + 1), y1 - 2.6, y1 - 0.9, -0.1, zt - 0.02 - (i + 1) * zt / 3.6 + 0.0, 'coping', 0.04, 1)
    # float ring and ball
    with b.at(px1 - 2.1, py0 + 2.0, zt - 0.05):
        ring(b, 0.42, 0.15, 'tomato', 'white')
    sphere(b, (px1 - 4.6, py0 + 3.6, zt + 0.06), 0.2, 'marigold', 3)


def ring(b, R, r, m1, m2, seg=8):
    for i in range(seg):
        a = np.linspace(TAU * i / seg, TAU * (i + 1) / seg, 7)
        P = np.c_[R * np.cos(a), R * np.sin(a), np.full(7, 0.0)]
        n = 14
        t = np.linspace(0, TAU, n, endpoint=False)
        V = np.concatenate([np.c_[(R + r * np.cos(t)) * math.cos(q), (R + r * np.cos(t)) * math.sin(q), r * np.sin(t)] for q in a])
        N = np.concatenate([np.c_[np.cos(t) * math.cos(q), np.cos(t) * math.sin(q), np.sin(t)] for q in a])
        k, j = np.meshgrid(np.arange(6), np.arange(n), indexing='ij'); k, j = k.ravel(), j.ravel(); j2 = (j + 1) % n
        b.add(V, N, np.c_[k * n + j, (k + 1) * n + j, (k + 1) * n + j2, k * n + j2], m1 if i % 2 else m2)


def jali(b, side, off, a0, a1, z, h, rng):
    """Low lattice wall of terracotta blocks with round holes."""
    with facing(b, side, off):
        n = max(1, round((a1 - a0) / 0.37)); m = 3
        dx, dy = (a1 - a0) / n, (h - 0.16) / m
        outer = rect(a0, a1, z, z + h - 0.12)
        holes = []
        for i in range(n):
            for j in range(m):
                cx, cy, r = a0 + (i + 0.5) * dx, z + 0.02 + (j + 0.5) * dy, min(dx, dy) * 0.30
                holes.append([(cx + r * math.cos(t), cy + r * math.sin(t)) for t in np.linspace(0, TAU, 8, endpoint=False)])
        prism(b, outer, -0.09, 0.09, 'terracotta', holes, r=0.022, rc=0.03, k=1)
        box(b, a0 - 0.05, a1 + 0.05, z + h - 0.13, z + h, -0.14, 0.14, 'timber', 0.035, 1)


def lounger(b, x, y, z, mat, rz=0):
    with b.at(x, y, z, rz=rz):
        box(b, -0.36, 0.36, -0.95, 0.95, 0.2, 0.27, 'timber', 0.03, 1)
        for sx in (-1, 1):
            for sy in (-0.7, 0.7):
                box(b, sx * 0.3 - 0.04, sx * 0.3 + 0.04, sy - 0.04, sy + 0.04, 0, 0.22, 'timber', 0.02, 0)
        box(b, -0.33, 0.33, -0.93, 0.3, 0.26, 0.38, mat, 0.055, 2)
        with b.at(0, 0.3, 0.29, rx=32):
            box(b, -0.33, 0.33, 0.0, 0.78, -0.03, 0.09, mat, 0.055, 2)
            cushion(b, (0, 0.58, 0.14), (0.5, 0.28, 0.14), 'white')


# ------------------------------------------------------------------ plants
def tree(b, D, x, y, h, r, mat, rng, lobes=30, sub=5, trunk=0.2, lean=(0, 0), squash=0.9, z=None, tint=1.0):
    z = float(ground(D, x, y)) if z is None else z
    top = np.array((x + lean[0], y + lean[1], z + h))
    P = bezier((x, y, z - 0.2), (x + lean[0] * 0.1, y + lean[1] * 0.1, z + h * 0.4), (x + lean[0] * 0.6, y + lean[1] * 0.6, z + h * 0.7), top, 12)
    trunk_tube(b, P, trunk, trunk * 0.62)
    for i in range(3):                               # branches into the crown
        a = TAU * i / 3 + rng.uniform(0, 1)
        q = P[7]
        trunk_tube(b, bezier(q, q + (0.2 * math.cos(a), 0.2 * math.sin(a), 0.4), q + (r * 0.4 * math.cos(a), r * 0.4 * math.sin(a), h * 0.2), q + (r * 0.55 * math.cos(a), r * 0.55 * math.sin(a), h * 0.42), 7), trunk * 0.5, trunk * 0.3)
    puff(b, top + (0, 0, r * 0.35), r, mat, rng, lobes, sub=sub, squash=(1, 1, squash), tint=tint, lobe=(0.24, 0.40), sharp=24, shade=0.14)
    V = b.V[-1]; b.T[-1] = b.T[-1] * (0.86 + 0.30 * smooth(top[2] - r * 0.6, top[2] + r * 1.3, V[:, 2]))


def trunk_tube(b, P, r0, r1, mat='trunk', seg=12):
    P = np.asarray(P, float)
    n = len(P)
    D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True)
    X = norm(np.cross((0, 1, 0), D[0]))
    a = np.linspace(0, TAU, seg, endpoint=False)
    V, N = [], []
    for i in range(n):
        X = norm(X - D[i] * (X @ D[i])); Y = np.cross(D[i], X)
        r = lerp(r0, r1, i / (n - 1)) * (1 + 0.7 * math.exp(-i * 1.1) * (r0 > 0.12))
        nn = np.outer(np.cos(a), X) + np.outer(np.sin(a), Y)
        V.append(P[i] + nn * r); N.append(nn)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(seg), indexing='ij'); i, j = i.ravel(), j.ravel(); j2 = (j + 1) % seg
    b.add(np.concatenate(V), np.concatenate(N), np.c_[i * seg + j, i * seg + j2, (i + 1) * seg + j2, (i + 1) * seg + j], mat)


def conifer(b, D, x, y, h, r, mat, rng, tiers=5, z=None, tint=1.0):
    """Tall slim silver oak: one plump, tapering column of leaves."""
    z = float(ground(D, x, y)) if z is None else z
    trunk_tube(b, [(x, y, z - 0.2), (x, y, z + h * 0.12), (x, y, z + h * 0.3)], 0.17, 0.13)
    V0 = b.count
    puff(b, (0, 0, 0), 1.0, mat, rng, 70, sub=5, squash=(1, 1, 1), tint=tint, lobe=(0.17, 0.27), sharp=22, shade=0.12)
    V, N = b.V[-1], b.N[-1]                          # reshape the ball into a tapering column
    t = (V[:, 2] + 1) / 2
    w = 1.08 - 0.62 * np.clip(t, 0, 1) ** 1.25
    P = np.c_[V[:, 0] * w * r + x, V[:, 1] * w * r + y, z + h * (0.13 + 0.87 * t)]
    b.V[-1] = P
    b.N[-1] = mesh_normals(P, ico(5)[1])
    b.T[-1] = b.T[-1] * (0.86 + 0.30 * t)


def bush(b, D, x, y, r, mat, rng, flowers=None, z=None, squash=0.8, tint=1.0, sub=4, lobes=16):
    z = float(ground(D, x, y)) if z is None else z
    puff(b, (x, y, z + r * 0.45), r, mat, rng, lobes, sub=sub, squash=(1, 1, squash), tint=tint, lobe=(0.32, 0.5))
    if flowers:
        for _ in range(int(14 * r)):
            a, e = rng.uniform(0, TAU), rng.uniform(0.25, 1.35)
            q = np.array((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e) * squash)) * r * 0.97
            sphere(b, (x + q[0], y + q[1], z + r * 0.45 + q[2]), rng.uniform(0.065, 0.10), flowers, 1)


def tuft(b, D, x, y, rng, s=1.0, mat='leaf', z=None):
    z = float(ground(D, x, y)) if z is None else z
    for i in range(5):
        a = TAU * i / 5 + rng.uniform(-0.3, 0.3)
        lathe_leaf(b, x + 0.05 * math.cos(a), y + 0.05 * math.sin(a), z - 0.03, a, s * rng.uniform(0.24, 0.42), mat, rng.uniform(0.9, 1.15))


def lathe_leaf(b, x, y, z, a, h, mat, tint):
    P = np.array([(x, y, z), (x + 0.12 * h * math.cos(a), y + 0.12 * h * math.sin(a), z + h * 0.5), (x + 0.42 * h * math.cos(a), y + 0.42 * h * math.sin(a), z + h)])
    rod(b, P[0], P[2], 0.045, mat, 6, 0.012, tint, e=0.008)


def flower(b, D, x, y, col, rng, z=None):
    z = float(ground(D, x, y)) if z is None else z
    h = rng.uniform(0.18, 0.32)
    rod(b, (x, y, z), (x, y, z + h), 0.018, 'leaf', 5)
    sphere(b, (x, y, z + h), (0.085, 0.085, 0.06), col, 2)
    sphere(b, (x, y, z + h + 0.045), 0.035, 'white' if col != 'white' else 'marigold', 1)


# ------------------------------------------------------------------ garden things
def lantern(b, x, y, z, h=1.5, s=1.0):
    """Garden lantern on a black post, as around the pool."""
    with b.at(x, y, z):
        cyl(b, (0, 0, 0), 0.10, 0.10, 'steel', e=0.03, seg=12)
        cyl(b, (0, 0, 0.05), 0.045, h - 0.05, 'steel', e=0.01, seg=10)
        with b.at(0, 0, h, s=s):
            cyl(b, (0, 0, 0), 0.09, 0.04, 'steel', r1=0.12, e=0.01, seg=6)
            cyl(b, (0, 0, 0.035), 0.095, 0.24, 'lamp', r1=0.14, e=0.02, seg=6)
            cyl(b, (0, 0, 0.27), 0.18, 0.05, 'steel', r1=0.15, e=0.015, seg=6)
            cyl(b, (0, 0, 0.31), 0.13, 0.10, 'steel', r1=0.03, e=0.01, seg=6)
            sphere(b, (0, 0, 0.42), 0.035, 'steel', 1)


def picket(b, x0, x1, y, z, h=0.95, step=0.40):
    n = max(2, round((x1 - x0) / step))
    w = 0.26
    with facing(b, 'front', y):
        for i in range(n):
            x = x0 + (i + 0.5) * (x1 - x0) / n
            prism(b, [(x - w / 2, z), (x + w / 2, z), (x + w / 2, z + h - 0.16), (x, z + h), (x - w / 2, z + h - 0.16)], -0.045, 0.045, 'white', r=0.03, rc=0.035, k=1)
        for zz in (0.25, 0.62):
            box(b, x0, x1, z + zz, z + zz + 0.09, -0.13, -0.04, 'white', 0.025, 0, 0.95)


def campfire(b, x, y, z, rng):
    cyl(b, (x, y, z - 0.03), 1.62, 0.07, 'sand_ground', e=0.03, seg=40)
    for i in range(11):
        a = TAU * i / 11
        rock(b, (x + 0.66 * math.cos(a), y + 0.66 * math.sin(a), z + 0.12), rng.uniform(0.17, 0.22) * np.array((1.1, 0.9, 0.85)), 'stone', rng, 2, rng.uniform(0.88, 1.15))
    for i in range(5):
        a = TAU * i / 5 + 0.3
        rod(b, (x + 0.46 * math.cos(a), y + 0.46 * math.sin(a), z + 0.10), (x - 0.04 * math.cos(a), y - 0.04 * math.sin(a), z + 0.62), 0.08, 'trunk', 10, e=0.02, tint=1.15)
    for (dx, dy, s, m, h) in ((0, 0, 0.30, 'flame_o', 0.98), (0.12, -0.10, 0.19, 'flame_y', 0.74), (-0.13, 0.04, 0.17, 'flame_o', 0.70), (0.02, -0.16, 0.12, 'flame_y', 0.5)):
        t = np.linspace(0, 1, 12)
        prof = [(s * (np.sin(np.pi * q ** 0.62) ** 0.9) * (1 - 0.25 * q) if 0 < q < 1 else 0.0, 0.12 + h * q) for q in t]
        lathe(b, prof, m, 16, c=(x + dx, y + dy, z))
    for a in (200, 285, 20):                         # log seats
        q = math.radians(a)
        px, py = x + 1.75 * math.cos(q), y + 1.75 * math.sin(q)
        tx, ty = -math.sin(q), math.cos(q)
        zz = z + 0.22
        rod(b, (px - 0.72 * tx, py - 0.72 * ty, zz), (px + 0.72 * tx, py + 0.72 * ty, zz), 0.23, 'trunk', 16, e=0.05, tint=1.25)
        for s in (-1, 1):
            sphere(b, (px + s * 0.715 * tx, py + s * 0.715 * ty, zz), (0.16, 0.16, 0.16), 'timber_bright', 2, 1.0)


def barbecue(b, x, y, z, rz=0):
    with b.at(x, y, z, rz=rz):
        for i in range(3):
            a = TAU * i / 3 + 0.4
            rod(b, (0.12 * math.cos(a), 0.12 * math.sin(a), 0.6), (0.34 * math.cos(a), 0.34 * math.sin(a), 0), 0.032, 'steel', 8)
        lathe(b, [(0.0, 0.52), (0.18, 0.54), (0.34, 0.66), (0.40, 0.82), (0.40, 0.86), (0.36, 0.86), (0.0, 0.84)], 'steel', 26)
        cyl(b, (0, 0, 0.84), 0.36, 0.03, 'steel_light', e=0.01, seg=26)
        with b.at(0, 0.38, 0.92, rx=68):             # lid leaning open
            lathe(b, [(0.0, 0.26), (0.18, 0.22), (0.33, 0.12), (0.39, 0.0), (0.36, 0.0), (0.0, 0.12)][::-1], 'tomato', 26)
        for i in range(4):
            rod(b, (-0.2 + i * 0.13, -0.14, 0.89), (-0.2 + i * 0.13, 0.12, 0.89), 0.035, ('terracotta', 'marigold', 'terracotta', 'leaf')[i], 8)


def edge_z(D, x, y):
    """Height of the turf including its rounded lip, and of the cut side beyond the edge."""
    P, N, C = outline(D)
    k = np.argmin(np.hypot(P[:, 0] - x, P[:, 1] - y))
    return P[k], N[k]


def stream(c):
    b, D, rng = c.base, c.D, c.rng
    P = catmull(D.stream, 14)
    O, ON, C = outline(D)
    # follow the bed until the rounded lip starts, then roll over it and fall down the cut
    inset = lambda q: min((O - q)[np.argmin(np.hypot(*(O - q).T))] @ ON[np.argmin(np.hypot(*(O - q).T))], 99)
    last = next((i for i, q in enumerate(P) if i > 20 and inset(q) < 0.66), len(P) - 1)
    P = P[:last]
    k = int(np.argmin(np.hypot(*(O - P[-1]).T))); E, En = O[k], ON[k]
    z1 = float(ground(D, *(E - En * 0.62)))
    side = [np.r_[E - En * (0.62 - 0.62 * math.sin(f)), z1 - 0.62 * (1 - math.cos(f))] + np.r_[En * math.sin(f), math.cos(f)] * 0.07 for f in np.linspace(0.12, math.pi / 2, 7)]
    for zz in (z1 - 0.95, z1 - 1.25):
        side.append(np.r_[E + En * 0.07, zz])
    zend = D.zbot + 0.12
    for t in np.linspace(0.12, 1, 7):
        side.append(np.r_[E + En * (0.06 + 0.10 * math.sin(t * math.pi)), lerp(z1 - 1.25, zend, t)])
    side = np.array(side)
    zc = np.minimum.accumulate(ground(D, P[:, 0], P[:, 1]) + 0.13)
    Q3 = np.r_[np.c_[P, zc], side]
    n0 = len(P)
    T = np.gradient(Q3, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    S = np.zeros_like(Q3)
    S[:n0] = np.c_[-T[:n0, 1], T[:n0, 0], np.zeros(n0)]
    Se = np.r_[-En[1], En[0], 0.0]
    Se = Se * np.sign(Se @ S[n0 - 1])
    S[n0:] = Se
    for i in range(1, 6):                            # turn smoothly into the edge direction
        S[n0 - i] = lerp(S[n0 - i], Se, 1 - i / 6)
    S /= np.linalg.norm(S, axis=1, keepdims=True)
    s = np.linspace(0, 1, len(Q3))
    w = 0.50 + 0.09 * np.sin(np.arange(len(Q3)) * 0.33) + 0.14 * s
    w[n0:] = np.linspace(w[n0 - 1], 0.50, len(Q3) - n0)
    U = np.cross(T, S); U *= np.sign(U[:, 2:3] + 1e-6 * 0 + (np.abs(U[:, 2:3]) < 1e-3) * (U[:, :1] * En[0] + U[:, 1:2] * En[1]))
    n = 9
    V = np.stack([Q3 + S * (w * (-1 + 2 * j / (n - 1)))[:, None] + U * 0.035 * (1 - (-1 + 2 * j / (n - 1)) ** 2) for j in range(n)], 1).reshape(-1, 3)
    m = len(Q3)
    i, j = np.meshgrid(np.arange(m - 1), np.arange(n - 1), indexing='ij'); i, j = i.ravel(), j.ravel()
    Q = np.c_[i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j]
    F = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
    N = mesh_normals(V, F)
    if (N * np.repeat(U, n, 0)).sum() < 0:
        N = -N; Q = Q[:, ::-1]
    b.add(V, N, Q, 'stream')
    # foam: small beads where the water falls and at its foot
    foot = np.r_[E + En * 0.25, D.zbot + 0.1]
    for _ in range(26):
        q = foot + Se * rng.uniform(-0.62, 0.62) + np.r_[En, 0] * rng.uniform(-0.1, 0.35)
        sphere(b, q + (0, 0, rng.uniform(-0.02, 0.12)), rng.uniform(0.09, 0.19), 'white', 2)
    for q3 in side[3:9:2]:
        for _ in range(3):
            sphere(b, q3 + Se * rng.uniform(-0.4, 0.4), rng.uniform(0.05, 0.09), 'white', 1)
    # rocks along both banks, some in the water with foam behind them
    for k in range(3, n0 - 1, 2):
        for sd in (-1, 1):
            if rng.random() < 0.80:
                r = rng.uniform(0.16, 0.36)
                q = P[k] + S[k, :2] * sd * (w[k] + r * 0.42) + rng.normal(0, 0.06, 2)
                rock(b, (*q, float(ground(D, *q)) + r * 0.22), (r * 1.15, r, r * 0.8), 'stone', rng, 3, rng.uniform(0.86, 1.18))
    for k in range(9, n0 - 4, 8):
        r = rng.uniform(0.15, 0.24)
        q = P[k] + S[k, :2] * rng.uniform(-0.2, 0.2)
        rock(b, (*q, zc[k] + 0.02), (r * 1.1, r, r * 0.8), 'stone', rng, 3, 1.1)
        for _ in range(5):
            e = q + T[k, :2] * rng.uniform(0.2, 0.5) + S[k, :2] * rng.uniform(-0.18, 0.18)
            sphere(b, (*e, zc[min(k + 1, n0 - 1)] + 0.03), (rng.uniform(0.05, 0.09),) * 2 + (0.035,), 'white', 1)


def court(c):
    """Stone corner at the hill end: rubble wall with a small arch, paving and barbecue."""
    b, D, rng = c.base, c.D, c.rng
    z = D.ZG
    x = D.court_x
    y0, y1 = D.court_y
    ht = z + 2.35
    ac, ar, az = (y0 + y1) / 2 - 0.25, 0.58, z + 0.78
    # wall faces the pool side: local x = -y
    arch = [(-ac + ar * math.cos(t), az + ar * math.sin(t)) for t in np.linspace(0, math.pi, 14)]
    outer = [(-y1, z - 0.5), (-ac - ar, z - 0.5)] + arch[::-1] + [(-ac + ar, z - 0.5), (-y0, z - 0.5), (-y0, ht), (-y1, ht)]
    with facing(b, 'left', x):
        prism(b, outer, -0.48, -0.04, 'stone_dark', r=0.05, k=1)
        for side in (0, 1):                          # rubble on both faces
            zz = 0.0 if side == 0 else -0.52
            yy = z - 0.5
            while yy < ht - 0.12:
                hgt = rng.uniform(0.26, 0.36)
                hgt = min(hgt, ht - yy)
                u = -y1
                while u < -y0 - 0.08:
                    L = rng.uniform(0.3, 0.55)
                    if -y0 - (u + L) < 0.22:
                        L = -y0 - u
                    cx, cy = u + L / 2, yy + hgt / 2
                    d = math.hypot(cx + ac, max(0, cy - az)) if cy > az else abs(cx + ac)
                    if d > ar + 0.20:
                        rbox(b, (cx, cy, zz), (L - 0.035, hgt - 0.035, 0.16 * rng.uniform(0.85, 1.25)), 'stone', 0.065, 2, 1 + rng.uniform(-0.16, 0.16))
                    u += L
                yy += hgt
        for i in range(9):                           # arch stones
            t = math.pi * (i + 0.5) / 9
            with b.at(-ac + (ar + 0.13) * math.cos(t), az + (ar + 0.13) * math.sin(t), -0.26, rz=math.degrees(t)):
                rbox(b, (0, 0, 0), (0.28, 0.215, 0.66), 'stone', 0.05, 2, 1.22)
        box(b, -y1 - 0.06, -y0 + 0.06, ht - 0.02, ht + 0.13, -0.6, 0.08, 'wall', 0.05, 2)
    px0, px1 = D.deck[1] + 0.12, x - 0.12
    tiles(b, px0, px1, y0 + 0.2, D.YF - 0.12, z - 0.2, z - 0.01, rng, 0.72, 'paving', 0.07, 0.035, 0.03)
    barbecue(b, x - 1.25, y1 - 1.15, z, 25)
    box(b, x - 2.6, x - 1.9, D.YF - 0.62, D.YF - 0.2, z, z + 0.8, 'timber', 0.04, 1)
    plant(b, x - 2.25, D.YF - 0.4, z + 0.8, rng, 0.5)
    plant(b, x - 0.5, D.YF - 0.45, z, rng, 1.0)


def yard(c):
    """Paved strip at the back with white wall, planters and the retaining walls beside the house."""
    b, D, rng = c.base, c.D, c.rng
    X0, X1, YB = D.X0, D.X1, D.YB
    tiles(b, X0 - 0.4, X1 + 2.6, YB + 0.06, YB + 3.1, -0.16, 0.03, rng, 0.95, 'paving', 0.06, 0.035, 0.03)
    # stone kerb the first floor sits in
    box(b, X0 - 0.44, X0 - 0.03, D.lawn_y, YB + 0.1, -0.9, 0.05, 'coping', 0.05, 1)
    box(b, X1 + 0.03, X1 + 0.44, 1.8, YB + 0.1, -0.9, 0.05, 'coping', 0.05, 1)
    # retaining wall between house and pool with pale coping
    ax0, ax1, yl = D.ter[1] - 0.05, X0 - 0.03, D.lawn_y
    box(b, ax0, ax1, yl + 0.02, yl + 0.34, D.ZG - 0.4, -0.06, 'stone_dark', 0.05, 1)
    with facing(b, 'front', yl):
        stones(b, ax0, ax1, D.ZG - 0.4, -0.07, rng, course=0.31, lens=(0.35, 0.7), z=0.0, th=0.08, mat='stone', r=0.055, var=0.15, k=2)
    box(b, ax0, ax1, yl - 0.13, yl + 0.42, -0.10, 0.06, 'coping', 0.05, 1)
    # white yard wall and planter
    yw = YB + 3.2
    box(b, X0 + 0.5, X1 + 2.8, yw, yw + 0.24, -0.3, 1.45, 'wall', 0.07, 2)
    box(b, X0 + 0.7, X1 + 2.6, yw - 0.62, yw - 0.02, -0.1, 0.42, 'slate', 0.05, 1, 1.15)
    for i in range(15):
        x = lerp(X0 + 1.0, X1 + 2.3, i / 14)
        bush(b, D, x, yw - 0.32, rng.uniform(0.3, 0.42), ('leaf', 'leaf_yellow', 'leaf_dark')[i % 3], rng, ('marigold', 'tomato', None)[i % 3], z=0.35, sub=3, lobes=10)
    for i in range(3):
        plant(b, X0 + 0.55 + i * 0.7, YB + 0.5, 0.03, rng, 0.75, ('white', 'terracotta', 'white')[i])
    # stepping stones over the lawn from the stair to the terrace
    for i in range(4):
        cyl(b, (lerp(D.stair[1] + 0.2, D.ter[1] + 1.4, i / 3), D.porchY + 1.35 + 0.75 * i, -0.02), 0.36, 0.09, 'paving', e=0.035, seg=18)


def planting(c):
    b, D, rng = c.base, c.D, c.rng
    # stone wall and picket fence behind the pool
    fx0, fx1, fy = D.ter[0] + 0.7, D.X0 - 1.5, D.ter[3] + 1.55
    box(b, fx0, fx1, fy + 0.05, fy + 0.4, -0.5, 0.98, 'stone_dark', 0.05, 1)
    with facing(b, 'front', fy):
        stones(b, fx0, fx1, -0.4, 0.98, rng, course=0.34, lens=(0.4, 0.8), z=0.0, th=0.09, mat='stone', r=0.06, var=0.15, k=2)
    box(b, fx0 - 0.06, fx1 + 0.06, fy - 0.12, fy + 0.46, 0.96, 1.08, 'coping', 0.05, 1)
    picket(b, fx0 + 0.1, fx1 - 0.1, fy + 0.2, 1.06, 1.05)
    for i in range(17):
        x = lerp(fx0 + 0.5, fx1 - 0.6, i / 16)
        bush(b, D, x, D.ter[3] + 0.75 + rng.uniform(-0.15, 0.15), rng.uniform(0.36, 0.58), ('leaf_yellow', 'leaf', 'leaf_dark', 'leaf_yellow')[i % 4], rng, ('marigold', None, 'tomato', None)[i % 4], sub=4, lobes=12)
    # trees
    for t in D.trees:
        kind, x, y, h, r, mat = t[:6]
        if kind == 'round':
            tree(b, D, x, y, h, r, mat, rng, lobes=int(20 + r * 15), trunk=0.10 + 0.06 * r)
        else:
            conifer(b, D, x, y, h, r, mat, rng)
    for x, y, r, m, f in D.bushes:
        bush(b, D, x, y, r, m, rng, f)
    # rows of tea on the slope
    for row in D.tea:
        P = catmull(row, 12)
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        n = int(s[-1] / 0.92)
        for i in range(n + 1):
            q = s[-1] * i / n
            x, y = np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1])
            r = rng.uniform(0.50, 0.58)
            puff(b, (x, y, float(ground(D, x, y)) + 0.18), r, 'tea', rng, 14, sub=3, squash=(1.05, 1.05, 0.74), tint=rng.uniform(0.94, 1.08), lobe=(0.34, 0.5))
    # little things in the grass
    P, N, C = outline(D)
    from_edge = lambda x, y: np.min(np.hypot(P[:, 0] - x, P[:, 1] - y))
    n = 0
    while n < 110:
        x, y = rng.uniform(D.bx0, D.bx1), rng.uniform(D.by0, D.by1)
        if not D.free(x, y) or from_edge(x, y) < 1.0 or (abs(x - C[0]) / ((D.bx1 - D.bx0) / 2)) ** D.squircle + (abs(y - C[1]) / ((D.by1 - D.by0) / 2)) ** D.squircle > 0.93 or stream_dist(D, x, y) < 1.1:
            continue
        k = rng.random()
        if k < 0.55:
            tuft(b, D, x, y, rng, 1.1, 'grass_dark')
        elif k < 0.85:
            for _ in range(3):
                flower(b, D, x + rng.normal(0, 0.22), y + rng.normal(0, 0.22), ('tomato', 'marigold', 'white')[int(rng.integers(3))], rng)
        else:
            r = rng.uniform(0.12, 0.26)
            rock(b, (x, y, float(ground(D, x, y)) + r * 0.2), (r * 1.2, r, r * 0.75), 'stone', rng, 2, rng.uniform(0.9, 1.15))
        n += 1
    # lanterns
    for x, y, z, h in D.lanterns:
        lantern(b, x, y, float(ground(D, x, y)) if z is None else z, h, 1.25)
    # string lights over the terrace
    for a, e, sag in D.strings:
        P = catenary(a, e, sag, 40)
        tube(b, P, 0.018, 'steel', 5)
        L = np.linalg.norm(np.array(a) - np.array(e))
        for q in np.linspace(1.5, len(P) - 2.5, int(L / 0.75)):
            p = P[int(round(q))]
            cyl(b, (p[0], p[1], p[2] - 0.08), 0.035, 0.07, 'steel', e=0.01, seg=8)
            sphere(b, (p[0], p[1], p[2] - 0.15), 0.105, 'bulb', 2)
    for x, y, z, h in D.poles:
        rod(b, (x, y, z), (x, y, z + h), 0.055, 'steel', 10)
    cf = D.fire
    campfire(b, cf[0], cf[1], float(ground(D, *cf)) + 0.02, rng)
    # stepping stones to the fire
    for i in range(6):
        t = i / 5
        q = bezier((D.X0 - 0.9, D.YF - 0.5, 0), (D.X0 - 1.6, D.YF - 2.2, 0), (cf[0] + 3.2, cf[1] + 1.0, 0), (cf[0] + 2.2, cf[1] + 0.4, 0), 6)[i]
        cyl(b, (q[0], q[1], float(ground(D, q[0], q[1])) - 0.02), 0.34, 0.09, 'paving', e=0.035, seg=18)
    # low garden wall (seen in front of the ground floor)
    stream(c)
    court(c)


def base(c):
    terrain(c)
    pool(c)
    yard(c)
    planting(c)
