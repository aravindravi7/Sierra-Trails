"""Blender helpers for the villa. Everything is in house metres (see survey.py). Run with venv/bin/python.
  start()                                   empty scene, Cycles on the processor
  col('roof')                               a collection, made once; every object goes in one
  box('name', x0,x1,y0,y1,z0,z1, mat, c)    box. poly('name', [pts], mat, c, thick=0) flat face, optionally thickened along its normal
  prism('name', outline_xy, z0, z1, mat, c)  upright block with any outline. tube('name', [pts], r, mat, c, square=False)  bar or pipe along points
  mesh('name', verts, faces, mat, c, uv=None)
  wf(x, y)                                  WALL FRAME -> house frame. The walls are a true rectangle turned 1.8 degrees from the roof ridge: box() and prism() take wall-frame x, y unless turn=False; poly(), tube() and mesh() take house-frame points, so wrap wall points yourself: (*wf(x, y), z)
  paint('name', rgb or '#hex', rough=.6, metal=0, glow=None, glow_power=0, glass=False, alpha=1, bump=0)   plain material
  picture('name', file, size=(w_m, h_m), rough=.6, tint=None, bump=0)   image material, repeats every size metres in the object's own UV metres
  fitted('name', file, origin, u, v, w, h, rough=.6)   image laid exactly where rectify() took it from (world-projected, no UVs needed)
  daylight() / nightfall()                  light like photo 0099 / dark blue night
  camera('0099', width=2016, crop=None)     same camera as the drone photo. crop=(x0,y0,x1,y1) in ORIGINAL photo pixels renders only that part
  render('out.png', show=['roof'], spp=64, ghosts=[])   only these collections, transparent background; ghosts cast shadow and light but are not seen
  compare('out.png', 'check/c.jpg', mode='blend'|'split'|'edges')  the last render laid over its photo
"""
import bpy, bmesh, math, os, sys, json, numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import survey as S
HERE = S.HERE; view = {}
def start():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('KIT_THREADS', 4)); s.render.film_transparent = True; s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 7; s.cycles.transparent_max_bounces = 24; s.cycles.caustics_reflective = s.cycles.caustics_refractive = False; s.cycles.sample_clamp_indirect = 4; return s
def col(name):
    c = bpy.data.collections.get(name)
    if not c: c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    return c
TURN = .0314
def wf(x, y): return (x + TURN * y, y - TURN * x)
def mesh(name, verts, faces, mat=None, c='misc', uv=None, smooth=False):
    m = bpy.data.meshes.new(name); m.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(f) for f in faces]); o = bpy.data.objects.new(name, m); col(c).objects.link(o)
    if mat: m.materials.append(mat)
    # UVs in metres: each face laid flat, along its own longest level direction
    l = m.uv_layers.new(name='m'); m.update(); up = Vector((0, 0, 1))
    for p in m.polygons:
        n = p.normal; u = up.cross(n); u = Vector((1, 0, 0)) if u.length < .05 else u.normalized(); v = n.cross(u)
        for i in p.loop_indices: q = m.vertices[m.loops[i].vertex_index].co; l.data[i].uv = uv(q, n) if uv else (q.dot(u), q.dot(v))
        p.use_smooth = smooth
    return o
def box(name, x0, x1, y0, y1, z0, z1, mat=None, c='misc', turn=True):
    f = wf if turn else (lambda x, y: (x, y)); v = [(*f(x, y), z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    return mesh(name, v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, c)
def poly(name, pts, mat=None, c='misc', thick=0):
    n = len(pts); o = mesh(name, pts, [tuple(range(n))], mat, c)
    if thick: m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = thick; m.offset = -1
    return o
def prism(name, outline, z0, z1, mat=None, c='misc', turn=True):
    f = wf if turn else (lambda x, y: (x, y)); n = len(outline); a = sum(outline[i][0] * outline[(i + 1) % n][1] - outline[(i + 1) % n][0] * outline[i][1] for i in range(n)); outline = outline if a > 0 else outline[::-1]
    v = [(*f(x, y), z) for z in (z0, z1) for x, y in outline]; return mesh(name, v, [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mat, c)
def tube(name, pts, r, mat=None, c='misc', square=False, sides=8):
    """bar along points; r = radius, or half width for square bars, or (half width, half height)"""
    V, F = [], []; rx, ry = r if isinstance(r, tuple) else (r, r)
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.cross(Vector((0, 0, 1))); u = Vector((1, 0, 0)) if u.length < .02 else u.normalized(); w = u.cross(d); k = len(V)
        ring = [(-1, -1), (1, -1), (1, 1), (-1, 1)] if square else [(math.cos(t * 2 * math.pi / sides), math.sin(t * 2 * math.pi / sides)) for t in range(sides)]; n = len(ring)
        for p in (a, b): V += [p + u * (x * rx) + w * (y * ry) for x, y in ring]
        F += [(k + i, k + (i + 1) % n, k + n + (i + 1) % n, k + n + i) for i in range(n)] + [tuple(range(k + n - 1, k - 1, -1)), tuple(range(k + n, k + 2 * n))]
    return mesh(name, V, F, mat, c, smooth=not square)
def lin(c):
    if isinstance(c, str): c = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in c[:3]] + [1]
def _mat(name):
    m = bpy.data.materials.get(name)
    if m: return m, None, None, True
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; return m, n, n['Principled BSDF'], False
def _bump(m, n, b, src, amount):
    if amount: k = n.new('ShaderNodeBump'); k.inputs['Strength'].default_value = min(1, amount * 10); k.inputs['Distance'].default_value = amount; m.node_tree.links.new(src, k.inputs['Height']); m.node_tree.links.new(k.outputs[0], b.inputs['Normal'])
def paint(name, rgb, rough=.6, metal=0, glow=None, glow_power=0, glass=False, alpha=1, bump=0):
    m, n, b, old = _mat(name)
    if old: return m
    b.inputs['Base Color'].default_value = lin(rgb); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if glow: b.inputs['Emission Color'].default_value = lin(glow); b.inputs['Emission Strength'].default_value = glow_power
    if glass:   # thin window glass: see-through with a reflection, no refraction
        L = m.node_tree.links; t = n.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = lin(rgb); g = n.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .03; f = n.new('ShaderNodeFresnel'); f.inputs[0].default_value = 1.5; x = n.new('ShaderNodeMixShader'); L.new(f.outputs[0], x.inputs[0]); L.new(t.outputs[0], x.inputs[1]); L.new(g.outputs[0], x.inputs[2]); L.new(x.outputs[0], n['Material Output'].inputs[0])
    if alpha < 1: b.inputs['Alpha'].default_value = alpha
    if bump: t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 60; _bump(m, n, b, t.outputs[0], bump)
    return m
def _image(f): return bpy.data.images.load(f if f.startswith('/') else HERE + f, check_existing=True)
def picture(name, f, size, rough=.6, tint=None, bump=0, metal=0):
    m, n, b, old = _mat(name)
    if old: return m
    L = m.node_tree.links; t = n.new('ShaderNodeTexImage'); t.image = _image(f); u = n.new('ShaderNodeUVMap'); u.uv_map = 'm'; k = n.new('ShaderNodeMapping'); k.inputs['Scale'].default_value = (1 / size[0], 1 / size[1], 1); L.new(u.outputs[0], k.inputs[0]); L.new(k.outputs[0], t.inputs[0]); out = t.outputs[0]
    if tint: x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; L.new(out, x.inputs[6]); x.inputs[7].default_value = lin(tint); out = x.outputs[2]
    L.new(out, b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; _bump(m, n, b, t.outputs[0], bump); return m
def fitted(name, f, origin, u, v, w, h, rough=.6, bump=0, gain=1.0, metal=0):
    """the picture from rectify(names, origin, u, v, w, h) put back exactly where it was seen"""
    m, n, b, old = _mat(name)
    if old: return m
    L = m.node_tree.links; u, v = Vector(u).normalized(), Vector(v).normalized(); g = n.new('ShaderNodeNewGeometry'); s = n.new('ShaderNodeVectorMath'); s.operation = 'SUBTRACT'; s.inputs[1].default_value = origin; L.new(g.outputs['Position'], s.inputs[0]); c = n.new('ShaderNodeCombineXYZ')
    for i, (d, size) in enumerate(((u, w), (v, h))): p = n.new('ShaderNodeVectorMath'); p.operation = 'DOT_PRODUCT'; p.inputs[1].default_value = d / size; L.new(s.outputs[0], p.inputs[0]); L.new(p.outputs['Value'], c.inputs[i])
    t = n.new('ShaderNodeTexImage'); t.image = _image(f); t.extension = 'EXTEND'; L.new(c.outputs[0], t.inputs[0]); out = t.outputs[0]
    if gain != 1: x = n.new('ShaderNodeVectorMath'); x.operation = 'SCALE'; x.inputs[3].default_value = gain; L.new(out, x.inputs[0]); out = x.outputs[0]
    L.new(out, b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; _bump(m, n, b, t.outputs[0], bump); return m
def _world(colour, power):
    w = bpy.data.worlds.get('sky') or bpy.data.worlds.new('sky'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = lin(colour); b.inputs[1].default_value = power
def daylight(sun=1.9, sky=.92):
    """soft midday light through thin cloud, as on photo 0099"""
    _world('#f2f5fb', sky); l = bpy.data.lights.new('sun', 'SUN'); l.energy = sun; l.angle = math.radians(38); l.color = (1, .97, .92); o = bpy.data.objects.new('sun', l); bpy.context.scene.collection.objects.link(o); a, e = math.radians(188), math.radians(57); d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
def nightfall(power=.05): _world('#31456f', power)
def camera(n='0099', width=2016, crop=None):
    c = S.CAM[n]; f, cx, cy, k1, k2 = c['p']; W, H = c['w'], c['h']; x0, y0, x1, y1 = crop or (0, 0, W, H); s = bpy.context.scene; d = bpy.data.cameras.new('drone'); o = bpy.data.objects.new('drone', d); s.collection.objects.link(o); s.camera = o
    w, h = x1 - x0, y1 - y0; d.sensor_fit = 'HORIZONTAL'; d.sensor_width = 36; d.lens = f / w * 36; d.shift_x = ((x0 + x1) / 2 - cx) / w * -1 * -1; d.shift_y = (cy - (y0 + y1) / 2) / w; d.clip_end = 2000
    R = np.array(c['R']).T @ np.diag([1, -1, -1]); o.matrix_world = Matrix.Translation(Vector(c['C'])) @ Matrix(R.tolist()).to_4x4(); s.render.resolution_x = width; s.render.resolution_y = round(h * width / w); s.render.resolution_percentage = 100; view.update(n=n, crop=(x0, y0, x1, y1), width=width, height=s.render.resolution_y)
def render(out, show=None, spp=48, ghosts=()):
    s = bpy.context.scene
    for c in s.collection.children:
        on = show is None or c.name in show or c.name in ghosts; c.hide_render = not on
        for o in c.all_objects: o.visible_camera = c.name not in ghosts
    s.cycles.samples = spp; s.render.filepath = out if out.startswith('/') else HERE + out; bpy.ops.render.render(write_still=True); return s.render.filepath
def flat_photo(n=None, crop=None, width=None):
    """the photo with its slight lens bend taken out, so that it lies exactly under a render"""
    import cv2; n = n or view['n']; x0, y0, x1, y1 = crop or view['crop']; width = width or view['width']; c = S.CAM[n]; f, cx, cy, k1, k2 = c['p']; s = (x1 - x0) / width; h = round((y1 - y0) / s); gx, gy = np.meshgrid(x0 + (np.arange(width) + .5) * s, y0 + (np.arange(h) + .5) * s); u, v = (gx - cx) / f, (gy - cy) / f; r = u * u + v * v; q = 1 + k1 * r + k2 * r * r
    a = S.photo(n); a = cv2.GaussianBlur(a, (0, 0), s / 2.6) if s > 1.6 else a; return cv2.remap(a, (u * q * f + cx - .5).astype(np.float32), (v * q * f + cy - .5).astype(np.float32), cv2.INTER_CUBIC)
def compare(png, out, mode='blend'):
    from PIL import Image; import cv2; r = np.asarray(Image.open(png if png.startswith('/') else HERE + png).convert('RGBA')).astype(float); p = flat_photo().astype(float); a = r[..., 3:] / 255
    if mode == 'blend': o = p * (1 - .55 * a) + r[..., :3] * .55 * a
    elif mode == 'split': o = np.concatenate([p, p * (1 - a) + r[..., :3] * a], 0 if p.shape[1] > p.shape[0] * 1.25 else 1)
    else: e = cv2.Canny(r[..., :3].astype(np.uint8), 40, 110) | cv2.Canny(r[..., 3].astype(np.uint8), 40, 110); o = p * .75; o[e > 0] = (255, 0, 220)
    Image.fromarray(o.clip(0, 255).astype(np.uint8)).save(out if out.startswith('/') else HERE + out, quality=90); print(out, o.shape[1::-1])
