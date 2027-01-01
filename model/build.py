#!/usr/bin/env python
"""build.py - the Sierra Trails villa as a toy miniature. Blender as a Python module, no GUI.

  venv/bin/python build.py frame --frames 1 --res 600 --spp 24 --out work/t.png
  venv/bin/python build.py seq                      # out/seq/0001.png ... 0072.png (skips finished frames)
  venv/bin/python build.py hero | stack | people | jeep | anchors | sheet

Change colours in PAL, sizes in D, light in LOOKS, movement in motion().
"""
import argparse
import json
import math
import os
import sys
import time
import warnings
from types import SimpleNamespace as NS

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
warnings.filterwarnings('ignore', category=DeprecationWarning)

import bpy
import numpy as np
from mathutils import Matrix, Vector

import post
from kit import Batch, lerp, lin, norm, smooth

OUT, WORK = os.path.join(HERE, 'out'), os.path.join(HERE, 'work')

# ====================================================================== colours
PAL = dict(                                          # name: (hex, roughness)
    # the villa
    roof=('#566b98', .40), wall=('#fbf6ec', .55), wall_in=('#f7efe1', .55), wall_cool=('#cdd6de', .6), frame=('#6b2f22', .42),
    timber=('#c07a43', .48), timber_light=('#d9a86c', .5), timber_floor=('#8f5a3a', .42), timber_bright=('#dd9752', .45),
    redwood=('#7d3a27', .42), slat=('#4c251c', .45), slate=('#565b66', .6), slate_dark=('#3b3f48', .7), steel=('#2a2c33', .42),
    steel_light=('#8b919d', .4), soffit=('#e8dcc6', .6), panel=('#3f221a', .45),
    # ground
    grass=('#93bf52', .75), grass_dark=('#6fa53d', .7), laterite=('#b8583a', .7), soil=('#b8583a', .75), soil_dark=('#8b3f26', .75),
    stone=('#a8a092', .7), stone_dark=('#6d675f', .75), coping=('#ebe2d2', .6), paving=('#c3bdb1', .65), sand_ground=('#dcbd8d', .8),
    pool_wall=('#333c4d', .35), terracotta=('#cf6a3e', .6), trunk=('#80502f', .6),
    # green
    tree_dark=('#3f8450', .62), tree_light=('#6fae4c', .62), leaf=('#5fa048', .55), leaf_yellow=('#a8c743', .6), leaf_dark=('#3b7d4a', .6), tea=('#4c9a4d', .6),
    # inside
    linen=('#fffaf1', .7), grey_soft=('#8f99ab', .75), sand=('#dcc191', .7), sofa=('#d9c3a0', .7), sofa_dark=('#a9855c', .7), leather=('#b77a4e', .4),
    rug=('#27386b', .9), rug_line=('#7f90c9', .9), rug_warm=('#cf7a55', .9), rug_grey=('#b4bac6', .9), rug_blue=('#7f9bb8', .9), cream=('#f5e6c8', .75), brown=('#7d5645', .6),
    paisley=('#2f7396', .7), teal=('#3c8291', .5), teal_soft=('#86b8b4', .5), stone_top=('#f1eadd', .35), tile_blue=('#a5cfd8', .35),
    tile_dark=('#646d7c', .4), tile_olive=('#9a9a7a', .45), tile_check=('#d9d3c5', .4), curtain=('#efe3cd', .8), screen=('#181b26', .15), soil_pot=('#4a3024', .9),
    # accents
    white=('#ffffff', .5), tomato=('#e2482e', .5), marigold=('#ffb11a', .5), brass=('#d9a441', .3), copper=('#d98253', .35), chrome=('#dfe6ee', .12),
    # people, dog, jeep
    skin1=('#c98f63', .5), skin2=('#a96c44', .5), skin3=('#e2b286', .5), hair=('#2b1f1e', .45), hair_grey=('#b9b4b0', .5), ink=('#241a1c', .4), cheek=('#e07a5c', .6),
    denim=('#33508f', .55), sky=('#4fb3cf', .5), gold=('#e0a92e', .35), dog=('#f3e2c4', .6), dog_dark=('#a9643a', .6),
    jeep=('#fbfaf6', .28), jeep_grey=('#a7adb6', .38), car_glass=('#23303d', .08), tyre=('#26272c', .7), headlight=('#eef6ff', .1), line=('#b9bcc2', .5),
)
WATER, STREAM = '#25c3cf', '#8fe0e2'
PAGE = dict(day='#ffc21a', night='#1b1747')          # the page behind the renders

# ====================================================================== dimensions (metres)
D = NS(
    X0=-8.4, X1=9.4, YF=-3.0, YG=-2.2, YB=6.3, YBal=-3.98,        # side walls, column line, glazing line, back wall, balcony edge
    ZG=-3.3, Z2=3.5, slab=0.35, low=1.25,                          # ground floor level, loft level, slab, height of inner walls
    # roof, measured from the dusk photo: ridge, slope, eaves, beaked ends
    ridgeY=1.9, ridgeZ=10.1, slope=47.4, roof_t=0.30, eaveF=-4.55, eaveB=8.3, eave0=-8.85, eave1=9.85, tip0=-10.25, tip1=11.25,
    dormers=(-2.93, 4.63), dhalf=3.44, dridgeZ=9.68, dslope=46.4, droof_t=0.24, dtip=-5.25, deave=-4.0, dbox=2.62, dfront=-3.78, dtie=6.72,
    porchY=2.9, porchZ=7.25, porchW=1.75, porch_tip=-11.0,
    loftY=(-3.62, 7.25), trusses=(-7.2, -2.93, 0.85, 4.63, 8.2), stair=(-9.95, -12.75),
    # ground floor rooms and openings
    YR=3.35, gp1=-2.55, gp2=3.55, pit=(-1.95, 2.95, 0.15, 3.2), gf_left=(-7.75, -2.95), gf_mid=(-2.2, 3.2), gf_right=(3.75, 8.35), gs_win=(-2.2, 0.35),
    deck=(-2.55, 5.3, -6.7, -3.0), court_x=10.1, court_y=(-7.0, -3.05),
    # first floor rooms
    p1=-1.75, p2=4.2, pl=2.15, pr=2.35, w2_side=(-1.95, 1.35), beams=(-0.75, 1.15, 3.05, 4.95),
    # base and pool terrace
    bx0=-29.0, bx1=15.2, by0=-13.9, by1=12.4, squircle=4.8, zbot=-8.0, ZP=0.5, lawn_y=0.75,
    ter=(-26.7, -13.3, -1.45, 8.3), pool_x0=-24.4, pool_x1=-14.1, pool_y0=-1.15, pool_y1=4.7, seat=(-24.1, -20.9, 2.15, 4.7),
    fire=(-13.6, -6.6),
    stream=[(15.2, -3.4), (13.2, -5.6), (12.3, -8.2), (9.2, -9.4), (6.6, -10.2), (4.2, -11.4), (2.2, -12.6), (1.2, -14.5)],
)
D.trees = [                                          # kind, x, y, height, crown radius, colour
    ('round', -23.6, -7.6, 3.6, 2.5, 'tree_dark'), ('round', -19.6, -9.8, 2.6, 1.8, 'tree_light'), ('round', -26.2, -4.4, 2.4, 1.5, 'tree_light'),
    ('round', 13.2, 7.6, 4.2, 2.3, 'tree_dark'), ('round', 12.6, 3.4, 3.0, 1.7, 'tree_light'), ('round', -11.6, 10.6, 4.4, 1.9, 'tree_light'),
    ('round', -25.6, 10.3, 3.6, 1.7, 'tree_dark'), ('round', 13.6, -9.8, 3.0, 1.9, 'tree_dark'),
    ('tall', 12.6, -1.6, 7.4, 1.35, 'tree_dark'), ('tall', -17.6, 11.0, 6.6, 1.2, 'tree_dark'), ('tall', 14.0, 0.6, 5.6, 1.1, 'tree_light'),
]
D.bushes = [(-9.6, -3.6, .62, 'leaf', 'marigold'), (-10.6, -2.4, .8, 'leaf_dark', None), (-9.4, -0.4, .55, 'leaf_yellow', None), (-11.8, -0.9, .7, 'leaf', 'tomato'),
            (-16.4, -2.9, .75, 'leaf_dark', None), (-18.0, -3.3, .55, 'leaf_yellow', None), (-20.8, -3.0, .8, 'leaf', 'marigold'), (-7.4, -4.6, .55, 'leaf_dark', 'tomato'),
            (-5.9, -4.3, .5, 'leaf_yellow', None), (-4.3, -4.7, .62, 'leaf', None), (-10.4, 3.9, .5, 'leaf', 'tomato'), (11.6, 0.9, .7, 'leaf_yellow', None),
            (11.4, -8.0, .6, 'leaf', None), (-22.6, -11.0, .7, 'leaf_dark', None), (-27.4, -0.5, .7, 'leaf', None)]
D.tea = [[(-15.6, -11.4), (-11.2, -10.6), (-6.4, -10.6), (-1.6, -11.0)], [(-14.4, -12.7), (-10.0, -12.0), (-5.2, -12.0), (-0.8, -12.5)],
         [(-9.6, -9.2), (-6.4, -9.1), (-3.0, -9.5)]]
D.lanterns = [(-13.2, -0.2, None, 1.5), (-9.3, -1.9, None, 1.3), (-14.6, 7.9, 0.5, 1.5), (-18.8, 7.95, 0.5, 1.5), (-23.0, 7.95, 0.5, 1.5), (-26.5, -1.1, 1.6, 0.9),
              (-26.5, 3.2, 1.6, 0.9), (5.65, -7.0, None, 1.3), (-11.0, -8.6, None, 1.3), (9.4, -7.6, None, 1.2)]
D.poles = [(-26.4, 7.9, 0.5, 3.0), (-20.2, 8.0, 0.5, 3.0), (-13.7, 8.0, 0.5, 3.0), (-26.4, -1.0, 0.5, 3.0)]
D.strings = [((-26.4, 7.9, 3.45), (-20.2, 8.0, 3.45), 0.75), ((-20.2, 8.0, 3.45), (-13.7, 8.0, 3.45), 0.7), ((-26.4, -1.0, 3.45), (-26.4, 7.9, 3.45), 0.8), ((-13.7, 8.0, 3.45), (-9.9, 3.55, 5.6), 0.55)]


def _free(x, y):
    """Open lawn, away from everything built."""
    no = [(D.X0 - 0.8, D.X1 + 0.8, D.YF - 1.4, D.YB + 4), (D.ter[0] - 0.4, D.ter[1] + 1.6, D.ter[2] - 0.8, D.ter[3] + 4), (D.deck[0] - .3, D.court_x + .5, D.deck[2] - .8, 0),
          (D.stair[1] - 1.2, D.X0, D.porchY - 1.2, D.porchY + 4), (D.ter[1], D.X0, D.lawn_y - 1.6, D.lawn_y + 0.8), (D.fire[0] - 2.6, D.fire[0] + 2.6, D.fire[1] - 2.6, D.fire[1] + 2.6)]
    if any(a < x < b and c < y < d for a, b, c, d in no):
        return False
    if any(math.hypot(x - t[1], y - t[2]) < 0.8 for t in D.trees) or any(math.hypot(x - t[0], y - t[1]) < 1.0 for t in D.bushes):
        return False
    return not any(min(math.hypot(x - lerp(a[0], b[0], t), y - lerp(a[1], b[1], t)) for t in np.linspace(0, 1, 6)) < 1.0 for r in D.tea for a, b in zip(r[:-1], r[1:]))


D.free = _free

# ====================================================================== light
LOOKS = dict(
    day=dict(sun=(2.55, '#fff3df', 13), sun_dir=(-0.80, -0.30, 0.66), sky=0.62, sky_top='#dfeaff', sky_mid='#fff6e8', sky_low='#ffe6b8', rim=0.55, floor='#f2cf86',
             rooms=1.6, eaves=1.0, lamp=1.6, bulb=1.6, panel=2.2, flame=2.0, water=0.0, exposure=1.0),
    dim=dict(sun=(0.80, '#c9d2ff', 16), sun_dir=(-0.80, -0.30, 0.66), sky=0.30, sky_top='#b9c4ff', sky_mid='#cfc9f0', sky_low='#a88fd0', rim=0.35, floor='#4a3f8a',
             rooms=0.0, eaves=0.12, lamp=0.05, bulb=0.05, panel=0.03, flame=0.05, water=0.0, exposure=1.0),
    night=dict(sun=(1.05, '#8fa6ff', 9), sun_dir=(-0.80, -0.22, 0.62), sky=0.30, sky_top='#7f92ff', sky_mid='#7c78e6', sky_low='#6a55c8', rim=2.6, floor='#2a2370',
               rooms=7.0, eaves=1.1, lamp=18.0, bulb=26.0, panel=9.0, flame=16.0, water=0.62, exposure=1.0),
)
WARM = '#ffb566'
GLOW = ((0.30, 7), (0.16, 26), (0.07, 80))           # bloom at night: strength, radius in pixels at 1800
# room: (group, [(x, y, z, size, watts), ...]) - lamps hidden near the ceiling
ROOMS = dict(
    living=('first', [(1.0, 0.7, 2.75, 2.6, 60), (2.2, 4.2, 2.75, 2.4, 55)]),
    bed2=('first', [(-5.0, -0.1, 2.75, 2.6, 60)]),
    bed1=('first', [(6.7, -0.1, 2.75, 2.4, 55)]),
    bunk=('first', [(-4.2, 4.3, 2.75, 2.0, 45)]),
    kitchen=('first', [(6.8, 4.4, 2.75, 2.2, 45)]),
    loft=('loft', [(-5.2, 1.6, 6.2, 2.2, 90), (0.6, 1.9, 6.2, 2.2, 90), (5.6, 1.8, 6.2, 2.2, 90)]),
    gables=('roof', [(-2.93, -2.6, 7.6, 1.0, 26), (4.63, -2.6, 7.6, 1.0, 26), (-7.7, 1.9, 7.8, 1.0, 30), (8.4, 1.9, 7.8, 1.0, 22)]),
    sunken=('base', [(0.5, 0.6, -0.55, 2.6, 60)]),
    bed3=('base', [(-5.6, 0.2, -0.55, 2.6, 60)]),
    bed4=('base', [(6.4, 0.2, -0.55, 2.6, 60)]),
)


# ====================================================================== materials
def nodes(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    return nt, nt.nodes.new, nt.links.new


def finish(nt, new, link, shader):
    out = new('ShaderNodeOutputMaterial')
    link(shader, out.inputs['Surface'])
    aov = new('ShaderNodeOutputAOV'); aov.aov_name = 'solid'
    aov.inputs['Value'].default_value = 1.0          # lets post.py tell the toy from its shadow


def painted(name, hexc, rough, look):
    m = bpy.data.materials.new(name)
    nt, new, link = nodes(m)
    p = new('ShaderNodeBsdfPrincipled')
    a = new('ShaderNodeAttribute'); a.attribute_name = 'tint'
    v = new('ShaderNodeVectorMath'); v.operation = 'SCALE'; v.inputs[0].default_value = lin(hexc)
    link(a.outputs['Fac'], v.inputs['Scale']); link(v.outputs[0], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough
    p.inputs['Specular IOR Level'].default_value = 0.42
    if name == 'chrome':
        p.inputs['Metallic'].default_value = 1.0
    if name in ('brass', 'copper'):
        p.inputs['Metallic'].default_value = 0.8
    if name == 'curtain':                            # let lamplight through the cloth
        t = new('ShaderNodeBsdfTranslucent'); t.inputs['Color'].default_value = (*lin('#ffe3b0'), 1)
        x = new('ShaderNodeMixShader'); x.inputs[0].default_value = 0.45
        link(p.outputs[0], x.inputs[1]); link(t.outputs[0], x.inputs[2])
        finish(nt, new, link, x.outputs[0]); return m
    finish(nt, new, link, p.outputs[0])
    return m


def glowing(name, hexc, glow, strength, look):
    """Painted when off, a soft light source when on (look['only'] = number of the one room that is on)."""
    m = bpy.data.materials.new(name)
    nt, new, link = nodes(m)
    p = new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value = (*lin(hexc), 1); p.inputs['Roughness'].default_value = 0.5
    p.inputs['Emission Color'].default_value = (*lin(glow), 1); p.inputs['Emission Strength'].default_value = strength
    if look.get('only'):
        a = new('ShaderNodeAttribute'); a.attribute_name = 'room'
        cm = new('ShaderNodeMath'); cm.operation = 'COMPARE'; cm.inputs[1].default_value = look['only']; cm.inputs[2].default_value = 0.3
        ml = new('ShaderNodeMath'); ml.operation = 'MULTIPLY_ADD'; ml.inputs[1].default_value = strength; ml.inputs[2].default_value = 0.04
        link(a.outputs['Fac'], cm.inputs[0]); link(cm.outputs[0], ml.inputs[0]); link(ml.outputs[0], p.inputs['Emission Strength'])
    if strength < 5:                                 # by day a painted glow is enough, no need to trace it as a lamp
        m.cycles.emission_sampling = 'NONE'
    finish(nt, new, link, p.outputs[0])
    return m


def glass(name, tint, refl=1.0):
    m = bpy.data.materials.new(name)
    nt, new, link = nodes(m)
    t = new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (*lin(tint), 1)
    s = new('ShaderNodeBsdfAnisotropic'); s.inputs['Color'].default_value = (.92, .97, 1, 1); s.inputs['Roughness'].default_value = 0.04
    geo = new('ShaderNodeNewGeometry')               # same reflection from both sides of the pane
    dt = new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'
    link(geo.outputs['Normal'], dt.inputs[0]); link(geo.outputs['Incoming'], dt.inputs[1])
    ab = new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; link(dt.outputs['Value'], ab.inputs[0])
    om = new('ShaderNodeMath'); om.operation = 'SUBTRACT'; om.inputs[0].default_value = 1.0; link(ab.outputs[0], om.inputs[1])
    pw = new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 5.0; link(om.outputs[0], pw.inputs[0])
    mp = new('ShaderNodeMath'); mp.operation = 'MULTIPLY_ADD'; mp.inputs[1].default_value = 0.8 * refl; mp.inputs[2].default_value = 0.05 * refl
    link(pw.outputs[0], mp.inputs[0])
    lp = new('ShaderNodeLightPath')
    cam = new('ShaderNodeMath'); cam.operation = 'MULTIPLY'
    link(mp.outputs[0], cam.inputs[0]); link(lp.outputs['Is Camera Ray'], cam.inputs[1])
    x = new('ShaderNodeMixShader')
    link(cam.outputs[0], x.inputs[0]); link(t.outputs[0], x.inputs[1]); link(s.outputs[0], x.inputs[2])
    finish(nt, new, link, x.outputs[0])
    return m


def water(name, hexc, glow, look, scale=0.55, veins=0.35):
    """Resin-like water: glossy, faint ripples, pale caustic veins."""
    m = bpy.data.materials.new(name)
    nt, new, link = nodes(m)
    p = new('ShaderNodeBsdfPrincipled')
    co = new('ShaderNodeNewGeometry')
    nz = new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.7 * scale; nz.inputs['Detail'].default_value = 2
    link(co.outputs['Position'], nz.inputs['Vector'])
    ad = new('ShaderNodeVectorMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = (1.6, 1.6, 0)
    link(nz.outputs['Color'], ad.inputs[0]); link(co.outputs['Position'], ad.inputs[2])
    vo = new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = scale
    link(ad.outputs[0], vo.inputs['Vector'])
    mr = new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHERSTEP'
    mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.13; mr.inputs['To Min'].default_value = veins; mr.inputs['To Max'].default_value = 0.0
    link(vo.outputs['Distance'], mr.inputs['Value'])
    mx = new('ShaderNodeMix'); mx.data_type = 'RGBA'
    A, B = [i for i in mx.inputs if i.type == 'RGBA'][:2]
    A.default_value = (*lin(hexc), 1); B.default_value = (*lin('#c9fbf6'), 1)
    link(mr.outputs[0], mx.inputs[0])
    col = [o for o in mx.outputs if o.type == 'RGBA'][0]
    link(col, p.inputs['Base Color'])
    bp = new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.22; bp.inputs['Distance'].default_value = 0.12
    n2 = new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1.1; n2.inputs['Detail'].default_value = 1
    link(co.outputs['Position'], n2.inputs['Vector']); link(n2.outputs[0], bp.inputs['Height']); link(bp.outputs[0], p.inputs['Normal'])
    p.inputs['Roughness'].default_value = 0.07
    p.inputs['Coat Weight'].default_value = 0.6; p.inputs['Coat Roughness'].default_value = 0.03
    if glow:
        link(col, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = glow
    finish(nt, new, link, p.outputs[0])
    return m


def materials(look, only_pool=False):
    M = {k: painted(k, h, r, look) for k, (h, r) in PAL.items()}
    M['soil'] = painted('soil', PAL['soil'][0], .75, look)
    M['lamp'] = glowing('lamp', '#fff0d2', '#ffb45c', look['lamp'], look)
    M['bulb'] = glowing('bulb', '#fff3d8', '#ffbe6a', look['bulb'], look)
    M['panel_light'] = glowing('panel_light', '#ffd9a0', '#ff9a3c', look['panel'], look)
    M['flame_o'] = glowing('flame_o', '#ff7a1f', '#ff5a10', look['flame'] * 0.6, look)
    M['flame_y'] = glowing('flame_y', '#ffc52e', '#ffa51e', look['flame'], look)
    M['glass'] = glass('glass', '#e3f1f7')
    M['glass_blue'] = glass('glass_blue', '#c4e2ec', 1.2)
    M['glass_table'] = painted('glass_table', '#9fb9c4', .12, look)
    M['water'] = water('water', WATER, look['water'], look, 0.68, 0.26)
    M['stream'] = water('stream', STREAM, look['water'] * 0.25, look, 1.5, 0.5)
    return M


# ====================================================================== scene
def reset(res, spp, threads=3):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    r, cy = s.render, s.cycles
    r.engine = 'CYCLES'
    cy.device = 'CPU'
    r.threads_mode, r.threads = 'FIXED', threads
    r.resolution_x, r.resolution_y = (res, res) if isinstance(res, int) else res
    r.film_transparent = True
    r.use_persistent_data = True
    cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold, cy.adaptive_min_samples = spp, True, 0.012, max(8, spp // 4)
    cy.use_denoising, cy.denoiser = True, 'OPENIMAGEDENOISE'
    cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.transparent_max_bounces = 7, 3, 2, 3, 14
    cy.sample_clamp_indirect, cy.sample_clamp_direct = 4.0, 0.0
    cy.caustics_reflective = cy.caustics_refractive = False
    cy.use_light_tree = True
    cy.pixel_filter_type, cy.filter_width = 'BLACKMAN_HARRIS', 1.35
    s.view_settings.view_transform = 'Raw'
    vl = s.view_layers[0]
    a = vl.aovs.add(); a.name, a.type = 'solid', 'VALUE'
    im = r.image_settings
    if hasattr(im, 'media_type'):
        im.media_type = 'MULTI_LAYER_IMAGE'
    im.file_format, im.color_depth, im.exr_codec = 'OPEN_EXR_MULTILAYER', '16', 'ZIP'
    return s


def add_light(name, kind, loc, aim=None, energy=1.0, color='#ffffff', size=1.0, parent=None, direction=None, shape='DISK', spread=None):
    l = bpy.data.lights.new(name, kind)
    l.color = lin(color)
    l.energy = energy
    if kind == 'AREA':
        l.shape, l.size = shape, size
        if spread:
            l.spread = math.radians(spread)
    elif kind == 'SUN':
        l.angle = math.radians(size)
    else:
        l.shadow_soft_size = size
    o = bpy.data.objects.new(name, l)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    d = Vector(direction) if direction is not None else (Vector(aim) - Vector(loc) if aim is not None else Vector((0, 0, -1)))
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = False
    if kind != 'SUN':
        o.visible_glossy = False
    if parent is not None:
        o.parent = parent
    return o


def world(look):
    s = bpy.context.scene
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear(); new, link = nt.nodes.new, nt.links.new
    tc = new('ShaderNodeTexCoord'); sp = new('ShaderNodeSeparateXYZ'); link(tc.outputs['Generated'], sp.inputs[0])
    mr = new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.5; mr.inputs['From Max'].default_value = 1.0
    link(sp.outputs['Z'], mr.inputs['Value'])
    rp = new('ShaderNodeValToRGB'); link(mr.outputs[0], rp.inputs[0])
    e = rp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (*lin(look['sky_low']), 1)
    e[1].position, e[1].color = 1.0, (*lin(look['sky_top']), 1)
    q = e.new(0.42); q.color = (*lin(look['sky_mid']), 1)
    bg = new('ShaderNodeBackground'); link(rp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = look['sky']
    o = new('ShaderNodeOutputWorld'); link(bg.outputs[0], o.inputs[0])


def studio(look, groups, rooms='all', floor=None, rim=None, soft=None):
    world(look)
    e, col, ang = look['sun']
    add_light('key', 'SUN', (0, 0, 60), direction=-Vector(look['sun_dir']), energy=e, color=col, size=ang)
    # rim from behind right: draws the roof edges and tree tops
    r = look['rim']
    for n, q in (('rim', rim), ('soft', soft)):
        if q:
            add_light(n, 'AREA', q[:3], aim=(0, 0, 0.8), energy=q[4], color='#fff4e6', size=q[3]).visible_glossy = True
    if r and not rim:
        o = add_light('rim', 'AREA', (45, 52, 42), aim=(-4, 0, 2), energy=r * 30000, color='#fff4e6' if look is LOOKS['day'] else '#b9c6ff', size=34)
    # floor that only catches the shadow; its colour bounces a little page light back
    me = bpy.data.meshes.new('floor')
    z, k = D.zbot if floor is None else floor, 190
    me.from_pydata([(-k, -k, z), (k, -k, z), (k, k, z), (-k, k, z)], [], [(0, 1, 2, 3)])
    ob = bpy.data.objects.new('floor', me); bpy.context.scene.collection.objects.link(ob)
    m = bpy.data.materials.new('floor'); nt, new, link = nodes(m)
    d = new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (*lin(look['floor']), 1)
    o = new('ShaderNodeOutputMaterial'); link(d.outputs[0], o.inputs[0])
    aov = new('ShaderNodeOutputAOV'); aov.aov_name = 'solid'; aov.inputs['Value'].default_value = 0.0
    me.materials.append(m)
    ob.is_shadow_catcher = True
    for name, (grp, ls) in ROOMS.items():
        k = look['rooms'] if rooms == 'all' or name in rooms else 0
        for i, (x, y, zz, size, watt) in enumerate(ls):
            if k:
                add_light(f'{name}{i}', 'AREA' if name not in ('loft', 'gables') else 'POINT', (x, y, zz), energy=watt * k, color=WARM, size=size if name not in ('loft', 'gables') else 0.5, parent=groups[grp])


BOUNCE = [('first', (0.5, -3.55, 2.98), (0.5, -2.3, 0.6), 17.0, 0.5, 150), ('base', (0.5, -3.75, -0.50), (0.5, -2.9, -2.6), 17.0, 0.5, 80), ('first', (-9.3, -0.4, 2.9), (-8.4, -0.4, 0.8), 0.6, 4.0, 22)]


def bounce(look, groups):
    """Long hidden cards under the overhangs, so the front never sinks into black."""
    if not look['eaves']:
        return
    warm = '#ffe2bd' if look is LOOKS['day'] else '#ffb566'
    for i, (g, p, t, w, h, e) in enumerate(BOUNCE):
        o = add_light(f'bounce{i}', 'AREA', p, aim=t, energy=e * look['eaves'], color=warm, size=w, shape='RECTANGLE', parent=groups[g])
        o.data.size_y = h


PARTS = ('base', 'first', 'loft', 'roof')
ROOM_NO = dict(loft=1, living=2, bed1=3, bed2=4, bunk=5, kitchen=6, sunken=7, bed3=8, bed4=9, pool=10)


def zone(part):
    """Points of a part (closed position) -> room number, 0 = outside."""
    def f(V):
        x, y, z = V.T
        R = np.zeros(len(V))
        if part == 'loft':
            R[:] = ROOM_NO['loft']
        elif part == 'first':
            ins = y > D.YG
            for n, m in (('living', (x >= D.p1) & (x <= D.p2)), ('bed2', (x < D.p1) & (y < D.pl)), ('bunk', (x < D.p1) & (y >= D.pl)), ('bed1', (x > D.p2) & (y < D.pr)), ('kitchen', (x > D.p2) & (y >= D.pr))):
                R[ins & m] = ROOM_NO[n]
        elif part == 'base':
            ins = (y > D.YF) & (y < D.YB) & (z < -0.2) & (x > D.X0) & (x < D.X1)
            for n, m in (('bed3', x < D.gp1), ('sunken', (x >= D.gp1) & (x <= D.gp2)), ('bed4', x > D.gp2)):
                R[ins & m] = ROOM_NO[n]
            R[(x < D.ter[1] + 1.2) & (y > D.ter[2] - 1.5)] = ROOM_NO['pool']
        return R
    return f


def build_villa(look, seed=7, only=None):
    import garden
    import house
    t0 = time.time()
    M = materials(look)
    c = NS(D=D, rng=np.random.default_rng(seed), M=M)
    groups = {}
    for p in PARTS:
        e = bpy.data.objects.new(p, None); bpy.context.scene.collection.objects.link(e); groups[p] = e
        setattr(c, p, Batch(p, M)); setattr(c, p + '_g', Batch(p + '_glass', M)); getattr(c, p).zone = zone(p)
    # separate random streams, so a change in one part leaves the others alone
    for i, (p, fns) in enumerate((('base', (garden.base, house.ground_floor, house.stair)), ('first', (house.first_floor,)), ('loft', (house.loft_floor,)), ('roof', (house.roof,)))):
        if only and p not in only:
            continue
        for j, f in enumerate(fns):
            c.rng = np.random.default_rng(seed * 100 + i * 10 + j)
            f(c)
    pts = {}
    for p in PARTS:
        b, g = getattr(c, p), getattr(c, p + '_g')
        if b.V:
            V = np.concatenate(b.V)
            pts[p] = V[np.random.default_rng(0).choice(len(V), min(6000, len(V)), replace=False)]
            ext = [V[np.argmax(V @ d)] for d in np.random.default_rng(1).normal(size=(500, 3))]
            pts[p] = np.concatenate([pts[p], ext])
        b.build(groups[p])
        ob = g.build(groups[p])
        if ob:
            ob.visible_shadow = False
    print(f'built in {time.time() - t0:.1f}s, {sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH") / 1000:.0f}k faces', flush=True)
    return groups, pts, c


# ====================================================================== movement
ROOM_GAIN = dict(loft=4.4, living=5.6, bunk=6.5, sunken=6.0)
LENS = 105.0                                         # long lens on 36 mm film
YAW0, YAW1, YAW2 = 44.0, 19.0, 26.5                  # degrees to the left of straight-on: frame 1, frame 14, frame 72
EL0, EL1 = 24.0, 40.0                                # elevation: closed, exploded
GAP = 9.4                                            # space between the hanging levels
FILL0, FILL1 = 0.86, 0.87


def ease(a, b, f):
    """Smootherstep between frames a and b."""
    t = np.clip((f - a) / (b - a), 0, 1)
    return t * t * t * (t * (6 * t - 15) + 10)


def motion(f):
    """Lift of each part, camera yaw and elevation at frame f."""
    yaw = YAW0 + (YAW1 - YAW0) * ease(0.5, 16, f) + (YAW2 - YAW1) * ease(40, 73, f)
    el = EL0 + 4.0 * ease(16, 38, f) + (EL1 - EL0 - 4.0) * ease(44, 71.5, f)
    up1, up2 = ease(13.5, 34.5, f), ease(33, 55, f)
    lift_roof = 10.2 * up1 + (3 * GAP + 1.0 - 10.2) * up2
    back = 2.6 * up1 - 0.4 * up2
    first, loft = GAP * up2, 2 * GAP * up2
    return NS(yaw=yaw, el=el, off=dict(base=(0, 0, 0), first=(0, 0, first), loft=(0, 0, loft), roof=(0, back, lift_roof)))


def cam_axes(yaw, el):
    y, e = math.radians(yaw), math.radians(el)
    back = np.array((-math.sin(y) * math.cos(e), -math.cos(y) * math.cos(e), math.sin(e)))
    right = np.array((math.cos(y), -math.sin(y), 0.0))
    return right, np.cross(back, right), back


def project(P, cam):
    """Points -> frame fractions (x right, y down)."""
    r, u, k = cam_axes(cam.yaw, cam.el)
    dist = cam.width / 2 / (18.0 / LENS)
    q = np.asarray(P, float) - np.asarray(cam.target)
    z = dist - q @ k
    s = dist / z / cam.width
    return np.c_[0.5 + (q @ r) * s, 0.5 - (q @ u) * s]


def fit(pts, m, fill, start=None):
    """Centre and scale so the toy fills the given share of the frame."""
    P = np.concatenate([p + np.array(m.off[k]) for k, p in pts.items()])
    cam = NS(yaw=m.yaw, el=m.el, width=60.0, target=P.mean(0) if start is None else start)
    r, u, k = cam_axes(m.yaw, m.el)
    for _ in range(12):
        q = project(P, cam)
        lo, hi = q.min(0), q.max(0)
        c = (lo + hi) / 2 - 0.5
        cam.target = cam.target + (r * c[0] - u * c[1]) * cam.width
        cam.width *= max(hi - lo) / fill
    return cam


_CAMS = None
CAMFILE = os.path.join(WORK, 'cameras.json')         # delete this file after changing the model or the movement


def cameras(pts, n=72):
    """Camera for every frame: fitted, then smoothed so nothing jumps."""
    global _CAMS
    if _CAMS is None and os.path.exists(CAMFILE):
        _CAMS = {int(f): NS(**dict(c, target=np.array(c['target']))) for f, c in json.load(open(CAMFILE)).items()}
    if _CAMS is None:
        F = np.arange(-11, n + 13)
        W, T, MM = [], [], []
        for f in F:
            m = motion(float(np.clip(f, 1, n)))
            q = np.clip((f - 14) / 40, 0, 1)
            c = fit(pts, m, lerp(FILL0, FILL1, q * q * (3 - 2 * q)))
            W.append(c.width); T.append(c.target); MM.append(m)
        W, T = np.array(W), np.array(T)
        g = np.exp(-0.5 * (np.arange(-9, 10) / 3.2) ** 2); g /= g.sum()
        pad = lambda a: np.concatenate([np.repeat(a[:1], 9, 0), a, np.repeat(a[-1:], 9, 0)])
        Ws = np.convolve(pad(W), g, 'valid')
        Ts = np.stack([np.convolve(pad(T)[:, i], g, 'valid') for i in range(3)], 1)
        _CAMS = {int(f): NS(yaw=m.yaw, el=m.el, width=float(w), target=t, off=m.off) for f, m, w, t in zip(F, MM, Ws, Ts)}
        tmp = CAMFILE + f'.{os.getpid()}'
        json.dump({f: dict(yaw=float(c.yaw), el=float(c.el), width=c.width, target=[float(v) for v in c.target], off={k: [float(v) for v in o] for k, o in c.off.items()}) for f, c in _CAMS.items()}, open(tmp, 'w'), indent=1)
        os.replace(tmp, CAMFILE)
    return _CAMS


def set_camera(cam):
    s = bpy.context.scene
    ob = s.camera
    if ob is None:
        cd = bpy.data.cameras.new('cam'); ob = bpy.data.objects.new('cam', cd); s.collection.objects.link(ob); s.camera = ob
    ob.data.lens, ob.data.sensor_width = LENS, 36.0
    ob.data.clip_start, ob.data.clip_end = 1.0, 2000.0
    r, u, k = cam_axes(cam.yaw, cam.el)
    dist = cam.width / 2 / (18.0 / LENS)
    M = Matrix.Identity(4)
    for i in range(3):
        M[i][0], M[i][1], M[i][2], M[i][3] = r[i], u[i], k[i], cam.target[i] + k[i] * dist
    ob.matrix_world = M


def pose(groups, off):
    for p, e in groups.items():
        e.location = off[p]


def shadow_mask(cam, res, foot=None, fade=(0.3, 6.5)):
    """1 around the base, fading to 0 some metres away: keeps the contact shadow, drops the far one."""
    w, h = res
    fx0, fx1, fy0, fy1, fz, q = foot or (D.bx0, D.bx1, D.by0, D.by1, D.zbot, D.squircle)
    r, u, k = cam_axes(cam.yaw, cam.el)
    dist = cam.width / 2 / (18.0 / LENS)
    eye = np.asarray(cam.target) + k * dist
    xs, ys = (np.arange(w) + .5) / w - .5, .5 - (np.arange(h) + .5) / h
    d = -k[None, None] * dist + r[None, None] * (xs[None, :, None] * cam.width) + u[None, None] * (ys[:, None, None] * cam.width * h / w)
    t = (fz - eye[2]) / np.minimum(d[..., 2], -1e-6)
    x, y = eye[0] + d[..., 0] * t - (fx0 + fx1) / 2, eye[1] + d[..., 1] * t - (fy0 + fy1) / 2
    m = (np.abs(x / ((fx1 - fx0) / 2)) ** q + np.abs(y / ((fy1 - fy0) / 2)) ** q) ** (1 / q)
    out = (1 - 1 / np.maximum(m, 1e-3)) * np.hypot(x, y)
    return (1 - smooth(*fade, out)).astype(np.float32)


def render(path, look, cam=None, foot=None, fade=(0.3, 6.5), **kw):
    """Render to a multilayer EXR, then develop it to a PNG."""
    exr = os.path.join(WORK, 'exr', os.path.splitext(os.path.relpath(path, HERE))[0].replace('/', '_') + f'_{os.getpid()}.exr')
    os.makedirs(os.path.dirname(exr), exist_ok=True); os.makedirs(os.path.dirname(path), exist_ok=True)
    s = bpy.context.scene
    s.render.filepath = exr
    t = time.time()
    bpy.ops.render.render(write_still=True)
    if cam is not None:
        kw['mask'] = shadow_mask(cam, (s.render.resolution_x, s.render.resolution_y), foot, fade)
    if look is LOOKS['night']:
        kw.setdefault('glow', GLOW); kw.setdefault('film', 0.6)
    post.develop(exr, path, **kw)
    if not kw.get('keep'):
        os.remove(exr)
    print(f'{os.path.relpath(path, HERE)}  {time.time() - t:.0f}s', flush=True)


# ====================================================================== jobs
def job_frame(a):
    look = LOOKS[a.look]
    reset(a.res or 600, a.spp or 24, a.threads)
    groups, pts, _ = build_villa(look, only=a.only)
    studio(look, groups, 'all' if a.room is None else a.room.split(','))
    bounce(look, groups)
    cams = cameras(pts)
    for f in a.frames:
        c = cams[f]
        pose(groups, c.off); set_camera(c)
        if a.zoom:                                   # look closer: x,y,scale in frame fractions
            zx, zy, zs = a.zoom
            r, u, k = cam_axes(c.yaw, c.el)
            c = NS(yaw=c.yaw, el=c.el, width=c.width * zs, target=c.target + r * (zx - .5) * c.width - u * (zy - .5) * c.width)
            set_camera(c)
        out = a.out or os.path.join(WORK, f'f{f:04d}_{a.look}.png')
        render(out if len(a.frames) == 1 else out.replace('.png', f'_{f:04d}.png'), look, c, night=a.look != 'day')


ROOM_LIST = ('loft', 'living', 'bed1', 'bed2', 'bunk', 'sunken', 'bed3', 'bed4', 'pool')


def room_look(room):
    """Everything in soft shade, one room lit from inside."""
    look = dict(LOOKS['dim'])
    if room:
        look.update(only=ROOM_NO[room], rooms=ROOM_GAIN.get(room, 5.6), lamp=12.0, bulb=20.0, panel=9.0)
        if room == 'pool':
            look.update(water=0.85, bulb=26.0)
    return look


def job_hero(a):
    """Frame 1 as the large opening picture, by day and by night: same camera, same pose."""
    for name in ('day', 'night') if a.look == 'all' else (a.look,):
        out = os.path.join(a.out or OUT, f'hero_{name}.png')
        if os.path.exists(out) and not a.force:
            continue
        look = LOOKS[name]
        reset(a.res or 1800, a.spp or 64, a.threads)
        groups, pts, _ = build_villa(look)
        studio(look, groups); bounce(look, groups)
        c = cameras(pts)[1]
        pose(groups, c.off); set_camera(c)
        render(out, look, c, night=name == 'night')


def job_seq(a):
    """The take, 72 frames. Odd frames first, so a coarse version is complete early."""
    fr = a.frames if a.frames != [1] else list(range(1, 72, 2)) + [72] + list(range(2, 72, 2))
    out = lambda f: os.path.join(a.out or os.path.join(OUT, 'seq'), f'{f:04d}.png')
    look = LOOKS['day']
    reset(a.res or 1200, a.spp or 32, a.threads)
    groups, pts, _ = build_villa(look)
    studio(look, groups); bounce(look, groups)
    cams = cameras(pts)
    for f in fr:
        if os.path.exists(out(f)) and not a.force:
            continue
        pose(groups, cams[f].off); set_camera(cams[f])
        bpy.context.scene.cycles.samples = (a.spp or 32) * (2 if f in (1, 72) else 1)      # the two frames that stand still
        render(out(f), look, cams[f])


# middle of each room's floor as seen from the front left, closed position: (part, x, y, z)
SPOTS = dict(
    loft=('loft', 0.5, 1.8, D.Z2), living=('first', (D.p1 + D.p2) / 2, 2.3, 0), bed1=('first', 6.6, 1.0, 0.3), bed2=('first', -4.7, 0.9, 0.3), bunk=('first', -4.0, 4.1, 0), kitchen=('first', 6.7, 4.2, 0),
    sunken=('base', 0.5, 1.7, D.ZG - 0.55), bed3=('base', -5.5, 1.3, D.ZG + 0.3), bed4=('base', 6.5, 1.3, D.ZG + 0.3), pool=('base', -18.2, 1.5, D.ZP),
    roof=('roof', 0.85, -1.2, 6.8), balcony=('first', 1.2, -3.1, 0.3), deck=('base', 1.4, -5.0, D.ZG), campfire=('base', *D.fire, -3.1), yard=('base', -10.9, 4.8, 0), stair=('base', -11.0, D.porchY, 1.9))


def job_anchors(a):
    cams = cameras(None)
    pick = lambda f: {k: [round(float(v), 4) for v in project(np.array([p[1:]]) + np.array(cams[f].off[p[0]]), cams[f])[0]] for k, p in SPOTS.items()}
    f72 = pick(72)
    data = dict(
        note='x, y are shares of picture width and height, from the top left. stack = points for stack_dim and stack_<room> (camera of frame 72).',
        stack={k: f72[k] for k in ROOM_LIST}, frame_1=pick(1), frame_72=f72,
        camera={f'frame_{f}': dict(yaw_left_deg=round(cams[f].yaw, 3), elevation_deg=round(cams[f].el, 3), lens_mm=LENS, sensor_mm=36, frame_width_m=round(cams[f].width, 3),
                                  target=[round(float(v), 3) for v in cams[f].target], lift={k: [round(v, 3) for v in o] for k, o in cams[f].off.items()}) for f in (1, 14, 34, 54, 72)})
    json.dump(data, open(os.path.join(OUT, 'anchors.json'), 'w'), indent=1)
    print('anchors.json', data['stack'])


def job_sheet(a):
    """Contact sheet over both page colours."""
    from PIL import Image
    day, night, S = PAGE['day'], PAGE['night'], 640
    seq = lambda n: os.path.join(OUT, 'seq', f'{n:04d}.png')
    o = lambda n: os.path.join(OUT, n + '.png')
    cells = [(seq(1), day), (seq(24), day), (seq(44), day), (seq(72), day), (o('hero_day'), day), (o('hero_night'), night), (o('stack_loft'), night), (o('stack_living'), day),
             (o('stack_pool'), night), (o('people_16'), day), (o('jeep'), day), (o('stack_sunken'), night)]
    W = Image.new('RGB', (4 * S, 3 * S), day)
    for i, (p, bg) in enumerate(cells):
        t = Image.new('RGB', (S, S), bg)
        if os.path.exists(p):
            im = Image.open(p).convert('RGBA'); im.thumbnail((S, S), Image.LANCZOS)
            t.paste(im, ((S - im.width) // 2, (S - im.height) // 2), im)
        W.paste(t, ((i % 4) * S, (i // 4) * S))
    W.save(os.path.join(OUT, 'sheet.jpg'), quality=90)


def job_people(a):
    """The closed scene by day with 0 to 16 guests; the dog comes with number 9."""
    import figures
    from garden import ground
    out = a.out or OUT
    todo = [n for n in (a.frames if a.frames != [1] else range(17)) if a.force or not os.path.exists(os.path.join(out, f'people_{n:02d}.png'))]
    if not todo:
        return
    look = LOOKS['day']
    reset(a.res or 1400, a.spp or 48, a.threads)
    groups, pts, ctx = build_villa(look)
    studio(look, groups); bounce(look, groups)
    P, pet = figures.people(D, ground)
    obs = []
    for i, p in enumerate(P):
        b = Batch(f'guest{i + 1:02d}', ctx.M); figures.doll(b, **p); obs.append((i + 1, b.build()))
    b = Batch('dog', ctx.M); figures.dog(b, **pet); obs.append((9, b.build()))
    c = cameras(pts)[1]
    pose(groups, c.off); set_camera(c)
    s = bpy.context.scene
    W = s.render.resolution_x
    exr = os.path.join(WORK, 'exr', 'people.exr'); os.makedirs(os.path.dirname(exr), exist_ok=True)
    mask = shadow_mask(c, (W, W))
    full = None
    for n in range(max(todo) + 1):
        t = time.time()
        for k, ob in obs:
            ob.hide_render = k > n
        s.render.use_border = n > 0
        if n:                                        # frame window: the new figures, their shadow and their reflection
            V = np.concatenate([np.array([v.co for v in ob.data.vertices]) for k, ob in obs if k == n])
            sh = V + np.array(look['sun_dir'])[None] * -(V[:, 2:3] - V[:, 2].min()) / look['sun_dir'][2]
            q = project(np.concatenate([V, sh, V - (0, 0, 0.8)]), c)
            lo, hi = np.clip(q.min(0) - 0.015, 0, 1), np.clip(q.max(0) + 0.015, 0, 1)
            s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = lo[0], hi[0], 1 - hi[1], 1 - lo[1]
        s.render.filepath = exr
        bpy.ops.render.render(write_still=True)
        new = [x.copy() for x in post.read(exr)]
        if full is None:
            full = new
        else:                                        # feathered paste into the running picture
            yy, xx = np.mgrid[0:W, 0:W] / W
            e = np.minimum(np.minimum(xx - lo[0], hi[0] - xx), np.minimum(yy - lo[1], hi[1] - yy)) / 0.008
            f = smooth(0.15, 1, e).astype(np.float32)
            full = [x * (1 - (f if x.ndim == 2 else f[..., None])) + y * (f if x.ndim == 2 else f[..., None]) for x, y in zip(full, new)]
        if n in todo:
            post.develop(full, os.path.join(out, f'people_{n:02d}.png'), mask=mask)
        print(f'people_{n:02d}  {time.time() - t:.0f}s', flush=True)
    os.remove(exr)


def job_jeep(a):
    import figures
    look = LOOKS['day']
    reset((900, 700) if not a.res else (a.res, round(a.res * 7 / 9)), a.spp or 128, a.threads)
    M = materials(look)
    b = Batch('jeep', M); figures.jeep(b, None); b.build()
    global LENS
    studio(look, {}, rooms=[], floor=0.0, rim=(2.6, 5.5, 4.6, 5.0, 420), soft=(-5.5, -4.5, 5.0, 4.0, 90))
    P = np.concatenate(b.V)
    cam = fit(dict(j=P[::7]), NS(yaw=37.0, el=15.0, off=dict(j=(0, 0, 0))), 0.86)
    set_camera(cam)
    render(a.out or os.path.join(OUT, 'jeep.png'), look, cam, foot=(-2.3, 2.4, -0.95, 0.95, 0.0, 3.0), fade=(0.05, 0.85), exposure=0.93)


def job_stack(a):
    for room in ([None] + list(ROOM_LIST) if a.room is None else [r if r != 'dim' else None for r in a.room.split(',')]):
        out = os.path.join(a.out or OUT, f'stack_{room or "dim"}.png')
        if os.path.exists(out) and not a.force:
            continue
        look = room_look(room)
        reset(a.res or 1600, a.spp or 56, a.threads)
        groups, pts, _ = build_villa(look)
        studio(look, groups, [room] if room else [])
        bounce(look, groups)
        c = cameras(pts)[72]
        pose(groups, c.off); set_camera(c)
        render(out, look, c, night=True, shadow_gain=0.8, film=0.75, glow=GLOW if room else None)


def frames_arg(s):
    out = []
    for p in s.split(','):
        a, _, b = p.partition('-')
        out += list(range(int(a), int(b or a) + 1))
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('job')
    ap.add_argument('--frames', type=frames_arg, default=[1])
    ap.add_argument('--res', type=int)
    ap.add_argument('--spp', type=int)
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--threads', type=int, default=3)
    ap.add_argument('--look')
    ap.add_argument('--room')
    ap.add_argument('--only', type=lambda s: s.split(','))
    ap.add_argument('--zoom', type=lambda s: [float(v) for v in s.split(',')])
    ap.add_argument('--out')
    a = ap.parse_args()
    a.look = a.look or ('all' if a.job == 'hero' else 'day')
    globals()['job_' + a.job](a)
