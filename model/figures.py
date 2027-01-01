"""figures.py - peg dolls, a small dog and the white jeep."""
import math

import numpy as np
from house import facing, pane
from kit import *

SKIN = ('#c98f63', '#a96c44', '#e2b286', '#8c5b3c')


# ------------------------------------------------------------------ peg dolls
def doll(b, x, y, z, face=0.0, h=2.15, skin='skin1', top='tomato', low='denim', hair='hair', style='short', arm=None, sash=None):
    """Wooden peg doll: round head, tapered body. face = degrees, 0 looks to -y (the valley)."""
    s = h / 1.95
    with b.at(x, y, z, rz=face, s=s):
        # body in two painted parts
        body = [(0.0, 0.0), (0.30, 0.0), (0.355, 0.03), (0.375, 0.10), (0.368, 0.25), (0.35, 0.45), (0.335, 0.60)]
        lathe(b, body, low, 28)
        lathe(b, [(0.337, 0.585), (0.345, 0.60), (0.342, 0.63), (0.325, 0.80), (0.295, 1.0), (0.245, 1.16), (0.17, 1.27), (0.10, 1.31), (0.0, 1.32)], top, 28)
        if sash:
            lathe(b, [(0.336, 0.565), (0.360, 0.575), (0.362, 0.635), (0.34, 0.655)], sash, 28)
        # head
        zc = 1.53
        sphere(b, (0, 0, zc), (0.335, 0.325, 0.325), skin, 4)
        for sx in (-1, 1):
            sphere(b, (sx * 0.115, -0.302, zc + 0.02), (0.036, 0.022, 0.044), 'ink', 2)
            sphere(b, (sx * 0.20, -0.255, zc - 0.075), (0.055, 0.03, 0.035), 'cheek', 2)
            sphere(b, (sx * 0.332, 0.0, zc - 0.01), (0.05, 0.06, 0.07), skin, 2)
        smile = [(0.085 * math.sin(t), -0.312 + 0.012 * abs(math.sin(t)), zc - 0.075 - 0.035 * math.cos(t)) for t in np.linspace(-1.2, 1.2, 7)]
        tube(b, smile, 0.012, 'ink', 5)
        # hair
        hair_cap(b, zc, hair, 0.10 if style != 'cap' else 0.16)
        if style == 'long':
            with b.at(0, 0.13, zc - 0.17):
                rbox(b, (0, 0.03, 0), (0.60, 0.33, 0.58), hair, 0.16, 3)
        elif style == 'bun':
            sphere(b, (0, 0.24, zc + 0.25), 0.145, hair, 3)
        elif style == 'pigtails':
            for sx in (-1, 1):
                sphere(b, (sx * 0.37, 0.08, zc + 0.06), (0.115, 0.115, 0.15), hair, 3)
        elif style == 'hat':
            cyl(b, (0, 0.0, zc + 0.115), 0.52, 0.055, 'sand', e=0.025, seg=30)
            lathe(b, [(0.33, 0.0), (0.335, 0.05), (0.31, 0.19), (0.24, 0.255), (0.0, 0.27)], 'sand', 28, c=(0, 0, zc + 0.14))
            lathe(b, [(0.33, 0.0), (0.352, 0.01), (0.345, 0.07), (0.32, 0.075)], 'tomato', 28, c=(0, 0, zc + 0.16))
        elif style == 'cap':
            with b.at(0, 0, 0):
                box(b, -0.2, 0.2, -0.50, -0.22, zc + 0.115, zc + 0.155, hair, 0.02, 1)
        # arms: small rounded pegs
        for sx in (-1, 1):
            up = arm in ('both',) or (arm == 'right' and sx > 0) or (arm == 'left' and sx < 0)
            a0 = np.array((sx * 0.27, -0.02, 1.06))
            a1 = np.array((sx * 0.53, -0.06, 1.52)) if up else np.array((sx * 0.395, -0.12, 0.70))
            rod(b, a0, a1, 0.082, top, 12, 0.07, e=0.05)
            sphere(b, a1 + (a1 - a0) * 0.05, 0.085, skin, 2)


def hair_cap(b, zc, mat, low):
    """Rounded cap covering the top and back of the head."""
    V, F = ico(4)
    P = V * (0.36, 0.35, 0.35)
    lim = low + 0.36 * np.clip(V[:, 1] * -0.0 + 0.0, 0, 1)
    cut = 0.075 - 0.34 * smooth(-0.25, 0.75, V[:, 1])                       # front fringe high, nape low
    d = V[:, 2] * 0.35 - cut
    inner = d < 0
    P[inner] = V[inner] * (0.31, 0.30, 0.30)                                # tucked under the skin
    P = P + (0, 0.012, zc + 0.012)
    b.add(P, mesh_normals(P, F), F, mat)


def dog(b, x, y, z, face=0, s=1.0):
    with b.at(x, y, z, rz=face, s=s):
        for sx in (-1, 1):
            for sy in (-0.24, 0.24):
                rod(b, (sx * 0.12, sy, 0.0), (sx * 0.11, sy, 0.30), 0.066, 'dog', 10, e=0.03)
        rbox(b, (0, 0, 0.42), (0.36, 0.78, 0.36), 'dog', 0.17, 3)
        rbox(b, (0, 0.13, 0.475), (0.345, 0.36, 0.30), 'dog_dark', 0.14, 3)
        sphere(b, (0, -0.44, 0.68), (0.225, 0.23, 0.22), 'dog', 3)
        rbox(b, (0, -0.66, 0.62), (0.19, 0.24, 0.16), 'dog', 0.075, 2)
        sphere(b, (0, -0.785, 0.655), (0.052, 0.04, 0.042), 'ink', 2)
        for sx in (-1, 1):
            with b.at(sx * 0.20, -0.40, 0.72, ry=sx * 24):
                rbox(b, (0, 0, -0.06), (0.09, 0.17, 0.30), 'dog_dark', 0.044, 2)
            sphere(b, (sx * 0.09, -0.635, 0.755), (0.032, 0.02, 0.038), 'ink', 2)
        tube(b, bezier((0, 0.36, 0.5), (0, 0.50, 0.55), (0.02, 0.58, 0.72), (0.05, 0.52, 0.90), 9), 0.052, 'dog_dark', 8)
        lathe(b, [(0.175, -0.03), (0.20, -0.02), (0.20, 0.03), (0.175, 0.04)], 'tomato', 18, c=(0, -0.30, 0.55))


def people(D, ground):
    """The sixteen guests in the order they arrive. Every entry: (builder, kwargs)."""
    g = lambda x, y: float(ground(D, x, y))
    ZP, ZD = D.ZP + 0.01, D.ZG + 0.03
    P = [
        dict(x=-18.9, y=5.65, z=ZP, face=-35, top='tomato', low='denim', style='short', arm='right', skin='skin1'),                    # 1 pool deck, waving
        dict(x=-17.6, y=5.75, z=ZP, face=-52, top='marigold', low='marigold', style='long', skin='skin3', sash='white'),              # 2 pool deck
        dict(x=-17.3, y=-12.0, z=None, face=-44, h=1.5, top="sky", low="tomato", style='pigtails', skin='skin3', arm='both'),          # 3 child on the lawn
        dict(x=-3.3, y=-3.48, z=0.02, face=-30, top='white', low='denim', style='short', skin='skin2'),                              # 4 balcony
        dict(x=-11.6, y=-8.2, z=None, face=-150, top='leaf', low='brown', style='hat', skin='skin1'),                                  # 5 campfire
        dict(x=D.pool_x1 - 2.1, y=D.pool_y0 + 2.02, z=D.ZP - 0.70, face=-40, h=1.55, top='tomato', low='tomato', style='short', skin='skin1', arm='both'),  # 6 child in the float ring
        dict(x=1.2, y=-5.5, z=ZD, face=-35, top='cream', low='cream', style='bun', skin='skin2', sash='gold', hair='hair_grey'),        # 7 grandmother on the lower deck
        dict(x=3.5, y=-4.9, z=ZD, face=-60, top='sky', low='sand', style='short', skin='skin1', hair='hair_grey'),                      # 8 grandfather
        dict(x=-7.6, y=-7.3, z=None, face=-12, top='marigold', low='denim', style='cap', hair='tomato', skin='skin3'),                 # 9 garden, with the dog
        dict(x=-13.9, y=-9.1, z=None, face=178, h=1.52, top='marigold', low='leaf', style='short', skin='skin2'),                      # 10 child at the fire
        dict(x=-19.6, y=1.35, z=D.ZP - 1.02, face=-48, top='sky', low='sky', style='short', skin='skin2', arm='left'),                 # 11 in the pool
        dict(x=7.75, y=-5.35, z=ZD - 0.03, face=-75, top='tomato', low='cream', style='hat', skin='skin1', arm=None),                  # 12 at the barbecue
        dict(x=-3.2, y=-2.92, z=D.Z2 + 0.01, face=-32, top='sky', low='marigold', style='long', skin='skin3', arm='right'),            # 13 in the left gable
        dict(x=-3.9, y=-7.75, z=None, face=-25, h=1.45, top='tomato', low='white', style='pigtails', skin='skin1', arm='both'),        # 14 child between the tea
        dict(x=2.0, y=-3.48, z=0.02, face=-36, top='marigold', low='brown', style='bun', skin='skin2'),                              # 15 balcony
        dict(x=-10.9, y=2.05, z=None, face=-48, top='leaf', low='cream', style='long', skin='skin3', sash='gold', arm='left'),          # 16 lawn by the stair
    ]
    for p in P:
        if p['z'] is None:
            p['z'] = g(p['x'], p['y']) + 0.01
    pet = dict(x=-6.3, y=-7.55, z=g(-6.3, -7.55), face=52, s=1.3)
    return P, pet


# ------------------------------------------------------------------ jeep
def wheel(b, x, y, z, r=0.44, w=0.30, side=1):
    with b.frame((x, y, z), (1, 0, 0), (0, 0, 1)):                      # local z = -y
        with b.at(0, 0, 0, rx=0 if side > 0 else 180):
            prof = [(r * 0.55, -w / 2), (r * 0.86, -w / 2), (r * 0.97, -w / 2 + 0.05), (r, -w / 2 + 0.11), (r, w / 2 - 0.11), (r * 0.97, w / 2 - 0.05), (r * 0.86, w / 2), (r * 0.64, w / 2), (r * 0.60, w / 2 - 0.03)]
            lathe(b, prof, 'tyre', 48)
            for i in range(26):                      # tread blocks
                a = TAU * i / 26
                with b.at(0, 0, 0, rz=math.degrees(a)):
                    rbox(b, (r + 0.004, 0, (0.055 if i % 2 else -0.055)), (0.035, 0.07, 0.15), 'tyre', 0.012, 0)
            lathe(b, [(0.0, w / 2 - 0.075), (0.10, w / 2 - 0.07), (0.20, w / 2 - 0.09), (r * 0.56, w / 2 - 0.065), (r * 0.62, w / 2 - 0.02), (r * 0.655, w / 2 - 0.012)], 'steel_light', 40)
            lathe(b, [(0.0, w / 2 + 0.0), (0.05, w / 2 - 0.005), (0.075, w / 2 - 0.04), (0.08, w / 2 - 0.08)], 'chrome', 20)
            for i in range(6):
                a = TAU * i / 6
                cyl(b, (0.175 * math.cos(a), 0.175 * math.sin(a), w / 2 - 0.085), 0.045, 0.012, 'ink', e=0.004, seg=12)


def jeep(b, g):
    """Boxy white 4x4, nose towards -x, wheels on z = 0."""
    W = 1.78
    hw = W / 2
    zr = 0.44
    ax = (-1.33, 1.34)                               # axles
    # lower body: side profile with wheel arches, extruded across
    def arch(cx, r=0.545):
        return [(cx + r * math.cos(t), zr + r * math.sin(t)) for t in np.linspace(math.pi * 1.0, 0, 13)]
    prof = [(-2.17, 0.46)] + arch(ax[0]) + arch(ax[1]) + [(2.10, 0.46), (2.12, 1.13), (-0.98, 1.12), (-2.19, 1.0)]
    with b.frame((0, 0, 0), (1, 0, 0), (0, 0, 1)):
        prism(b, prof, -hw, hw, 'jeep', r=0.075, rc=0.07, k=3)
        cab = [(-0.93, 0.85), (2.06, 0.85), (2.05, 1.18), (1.96, 1.80), (1.86, 1.875), (-0.30, 1.90), (-0.40, 1.85), (-0.88, 1.17)]
        prism(b, cab, -hw + 0.075, hw - 0.075, 'jeep', r=0.075, rc=0.09, k=3)
        for s in (-1, 1):                            # side windows
            zf = s * (hw - 0.075)
            for poly in ([(-0.62, 1.20), (0.18, 1.20), (0.18, 1.74), (-0.27, 1.74)], [(0.29, 1.20), (1.02, 1.20), (1.02, 1.74), (0.29, 1.74)], [(1.13, 1.20), (1.92, 1.20), (1.84, 1.74), (1.13, 1.74)]):
                prism(b, poly, min(zf - s * 0.05, zf + s * 0.010), max(zf - s * 0.05, zf + s * 0.010), 'car_glass', r=0.02, rc=0.05, k=2)
                prism(b, inset_convex(poly, -0.0), min(zf - s * 0.05, zf + s * 0.004), max(zf - s * 0.05, zf + s * 0.004), 'steel', r=0.01, rc=0.03, k=1)
        # two-tone lower cladding
        clad = [(-0.76, 0.42), (0.77, 0.42), (0.83, 0.70), (-0.80, 0.70)]
        for s in (-1, 1):
            z0, z1 = sorted((s * (hw - 0.03), s * (hw + 0.022)))
            prism(b, clad, z0, z1, 'jeep_grey', r=0.02, rc=0.06, k=2)
            for cx in ax:                            # flared arches
                out = [(cx + 0.66 * math.cos(t), zr + 0.63 * math.sin(t)) for t in np.linspace(math.pi * 1.0, 0, 17)]
                inn = [(cx + 0.545 * math.cos(t), zr + 0.545 * math.sin(t)) for t in np.linspace(0, math.pi * 1.0, 17)]
                z0, z1 = sorted((s * (hw - 0.03), s * (hw + 0.055)))
                prism(b, out + inn, z0, z1, 'jeep_grey', r=0.025, rc=0.03, k=2)
            # door lines and handles
            for x in (-0.70, 0.235, 1.075):
                with b.at(0, 0, 0):
                    box(b, x - 0.008, x + 0.008, 0.72, 1.06, s * hw - 0.006, s * hw + 0.004, 'line', 0.002, 0)
            for x in (0.08, 0.91):
                box(b, x - 0.075, x + 0.075, 0.93, 0.965, *sorted((s * (hw - 0.01), s * (hw + 0.03))), 'steel', 0.012, 1)
            box(b, -2.0, 2.05, 0.775, 0.80, *sorted((s * (hw - 0.01), s * (hw + 0.012))), 'tomato', 0.006, 0)
            box(b, -2.0, 2.05, 0.735, 0.76, *sorted((s * (hw - 0.01), s * (hw + 0.012))), 'marigold', 0.006, 0)
    # windscreen
    n = norm((-(1.85 - 1.17), 0, (0.88 - 0.40)))
    ey = norm((0.48, 0, 0.68))
    with b.frame((-0.88, 0, 1.17), (0, -1, 0), ey):
        prism(b, [(-hw + 0.19, 0.06), (hw - 0.19, 0.06), (hw - 0.24, 0.74), (-hw + 0.24, 0.74)], -0.05, 0.014, 'car_glass', r=0.02, rc=0.07, k=2)
        for x in (-0.42, 0.22):                      # wipers
            beam(b, (x, 0.07, 0.03), (x + 0.36, 0.26, 0.03), 0.02, 0.02, 'ink', r=0.006)
    # rear window
    with facing(b, 'right', 2.06):
        box(b, -hw + 0.24, hw - 0.24, 1.24, 1.70, -0.1, -0.02, 'car_glass', 0.03, 1)
    # bonnet: raised centre and shut line
    box(b, -2.02, -1.02, -0.62, 0.62, 1.03, 1.115, 'jeep', 0.045, 2)
    box(b, -1.40, -1.12, -0.30, 0.30, 1.10, 1.155, 'jeep_grey', 0.02, 1)
    # front
    fx = -2.185
    with facing(b, 'left', fx):                      # local x = -y, outward = -x
        box(b, -hw + 0.09, hw - 0.09, 0.70, 0.95, -0.05, 0.022, 'steel', 0.03, 1)
        for i in range(5):
            box(b, -0.36, 0.36, 0.735 + i * 0.043, 0.755 + i * 0.043, 0.0, 0.045, 'chrome', 0.008, 0)
        for s in (-1, 1):
            box(b, *sorted((s * 0.43, s * 0.72)), 0.725, 0.925, -0.02, 0.055, 'headlight', 0.04, 2)
            box(b, *sorted((s * 0.735, s * 0.80)), 0.735, 0.915, -0.02, 0.05, 'marigold', 0.02, 1)
        box(b, -hw - 0.02, hw + 0.02, 0.40, 0.655, -0.12, 0.17, 'jeep_grey', 0.07, 2)
        box(b, -0.26, 0.26, 0.47, 0.60, 0.15, 0.19, 'white', 0.015, 1)
        for s in (-1, 1):
            with b.frame((s * 0.58, 0.525, 0.16), (1, 0, 0), (0, 1, 0)):
                cyl(b, (0, 0, 0), 0.085, 0.04, 'marigold', e=0.015, seg=22)
                cyl(b, (0, 0, 0), 0.105, 0.025, 'steel', e=0.01, seg=22)
        # bull bar
        for s in (-1, 1):
            tube(b, bezier((s * 0.33, 0.56, 0.20), (s * 0.33, 0.80, 0.26), (s * 0.33, 0.98, 0.24), (s * 0.24, 1.02, 0.20), 12), 0.034, 'steel', 10)
        rod(b, (-0.26, 1.02, 0.20), (0.26, 1.02, 0.20), 0.034, 'steel', 10)
        rod(b, (-0.34, 0.80, 0.235), (0.34, 0.80, 0.235), 0.028, 'steel', 10)
    # mirrors, snorkel
    for s in (-1, 1):
        rod(b, (-0.62, s * (hw - 0.05), 1.18), (-0.66, s * (hw + 0.12), 1.24), 0.025, 'steel', 8)
        rbox(b, (-0.66, s * (hw + 0.155), 1.27), (0.09, 0.17, 0.22), 'steel', 0.035, 2)
    tube(b, [(-1.02, -hw - 0.02, 0.98), (-0.99, -hw - 0.045, 1.12), (-0.86, -hw - 0.02, 1.28), (-0.62, -hw + 0.02, 1.62), (-0.50, -hw + 0.03, 1.80), (-0.47, -hw + 0.03, 1.93)], 0.040, 'steel', 12)
    rbox(b, (-0.50, -hw + 0.03, 1.98), (0.16, 0.11, 0.13), 'steel', 0.035, 2)
    # wheels, axles, underside
    for x in ax:
        for s in (1, -1):
            wheel(b, x, -s * (hw - 0.12), zr, side=s)
        rod(b, (x, -hw + 0.2, zr), (x, hw - 0.2, zr), 0.06, 'steel', 10)
    box(b, -1.9, 1.9, -0.6, 0.6, 0.36, 0.55, 'steel', 0.05, 1)
    # spare wheel on the back
    with b.at(2.24, 0.1, 0.98, rz=90):
        wheel(b, 0, 0, 0, 0.40, 0.24, side=-1)
    # rear bumper and lamps
    box(b, 2.02, 2.24, -hw, hw, 0.42, 0.60, 'jeep_grey', 0.05, 2)
    # roof rack with bags
    z = 1.885
    for y in (-0.68, 0.68):
        rod(b, (-0.28, y, z + 0.14), (1.86, y, z + 0.14), 0.026, 'steel', 10)
        rod(b, (-0.28, y, z + 0.27), (1.86, y, z + 0.27), 0.026, 'steel', 10)
        for x in (-0.26, 0.45, 1.15, 1.84):
            rod(b, (x, y, z - 0.03), (x, y, z + 0.27), 0.024, 'steel', 8)
    for x in (-0.28, 1.86):
        for dz in (0.14, 0.27):
            rod(b, (x, -0.68, z + dz), (x, 0.68, z + dz), 0.026, 'steel', 10)
    for i in range(8):
        x = -0.15 + i * 0.27
        rod(b, (x, -0.68, z + 0.12), (x, 0.68, z + 0.12), 0.018, 'steel', 8)
    zb = z + 0.15
    bag(b, 0.14, -0.27, zb, 0.70, 0.66, 0.36, 'tomato', 'cream')
    bag(b, 0.92, -0.30, zb, 0.66, 0.60, 0.44, 'teal', 'marigold')
    bag(b, 1.50, -0.02, zb, 0.40, 0.95, 0.38, 'brown', 'sand')
    bag(b, 0.28, 0.37, zb, 0.88, 0.40, 0.30, 'marigold', 'redwood')
    bag(b, 1.03, 0.36, zb, 0.50, 0.42, 0.34, 'rug', 'cream')
    with b.at(0.52, -0.27, zb + 0.44, rz=4):          # rolled mat on top
        rod(b, (-0.60, 0, 0.05), (0.62, 0, 0.05), 0.115, 'leaf', 20, e=0.04)
        for x in (-0.33, 0.35):
            rod(b, (x - 0.022, 0, 0.05), (x + 0.022, 0, 0.05), 0.124, 'redwood', 20, e=0.01)
        for sx in (-0.60, 0.62):
            sphere(b, (sx, 0, 0.05), (0.012, 0.06, 0.06), 'leaf_dark', 2)
    # side window panes for a clear highlight are part of car_glass


def bag(b, x, y, z, l, w, h, mat, strap):
    rbox(b, (x, y, z + h / 2), (l, w, h), mat, min(0.10, h * 0.28), 3)
    for t in (-0.27, 0.27):
        rbox(b, (x + t * l, y, z + h / 2), (0.055, w + 0.022, h + 0.022), strap, 0.018, 1)
    tube(b, bezier((x - 0.10, y - 0.0, z + h), (x - 0.09, y, z + h + 0.10), (x + 0.09, y, z + h + 0.10), (x + 0.10, y, z + h), 10), 0.020, strap, 8)
