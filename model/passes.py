"""Everything the merge needs from the 3D model, for camera 0099 over the crop (3900, 0)-(7700, 3000) at half size.
passes.py rays <name…>      first surface seen at every pixel, with only these collections there -> work/rays-<name>.npz (distance, layer number)
passes.py day <name…>       picture of one collection alone in daylight, lit as if the rest stood around it -> work/day-<name>.png
passes.py lamp <light> <collection…>   only these lamps on, nothing else -> work/lamp-<light>.png
passes.py evening           the closed house with every lamp on -> work/evening.png
'+' joins collections: loft+stairs"""
import sys, os, time; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from kit3d import *
import shell
try: import rooms
except ImportError: rooms = None
CROP = (3900, 0, 7700, 3000); W, H = 1900, 1500; OUT = ['roof', 'loft', 'stairs', 'first', 'ground', 'canopy', 'site']; IN = ['first_cut', 'ground_cut']; ORDER = OUT + IN + ['terrace']; OUTDOOR = ('deck', 'step', 'base', 'ledge', 'riser', 'outdoor lamp')   # parts of the ground floor that stay when it is opened
os.makedirs(HERE + 'work', exist_ok=True); mode, names = sys.argv[1], sys.argv[2:]; t0 = time.time(); start()
def need(parts):
    o = [p for p in parts if p in OUT or p in ('terrace', 'lit_loft', 'lit_court', 'lit_out')]; i = [p for p in parts if p not in o]
    if 'terrace' in o: o = [p for p in o if p not in ('terrace', 'ground')] + ['ground']
    if o: shell.build(o)
    if 'ground' in o:
        t = col('terrace'); g = bpy.data.collections['ground']
        for x in [x for x in g.objects if x.name.startswith(OUTDOOR)]: g.objects.unlink(x); t.objects.link(x)
    if i: rooms.build(i)
def only(parts):
    for c in bpy.context.scene.collection.children: c.hide_viewport = c.hide_render = c.name not in parts
if mode == 'rays':
    from mathutils.bvhtree import BVHTree
    c = S.CAM['0099']; f, cx, cy, *_ = c['p']; O = Vector(c['C']); R = np.array(c['R']); u = (CROP[0] + (np.arange(W) + .5) * 2 - cx) / f; v = (CROP[1] + (np.arange(H) + .5) * 2 - cy) / f; soup = {}; STUFF = []
    def triangles(name):
        """all faces of one collection as one list, modifiers applied"""
        if name not in soup:
            V, F, T, k = [], [], [], 0; dg = bpy.context.evaluated_depsgraph_get()
            for o in bpy.data.collections[name].all_objects:
                if o.type != 'MESH': continue
                e = o.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles(); a = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', a); q = np.array(o.matrix_world); V.append(a.reshape(-1, 3) @ q[:3, :3].T + q[:3, 3]); b = np.empty(len(m.loop_triangles) * 3, np.int32); m.loop_triangles.foreach_get('vertices', b); F.append(b.reshape(-1, 3) + k); t = (m.materials[0].name if m.materials and m.materials[0] else '-'); STUFF.append(t) if t not in STUFF else None; T.append(np.full(len(m.loop_triangles), STUFF.index(t), np.int16)); k += len(m.vertices); e.to_mesh_clear()
            soup[name] = np.concatenate(V), np.concatenate(F), np.concatenate(T)
        return soup[name]
    for name in names:
        parts = OUT + ['terrace'] if name == 'full' else name.split('+'); need([p for p in parts if not bpy.data.collections.get(p)]); bpy.context.view_layer.update(); V, F, L, T = [], [], [], []; k = 0
        for p in parts: a, b, t = triangles(p); T.append(t); V.append(a); F.append(b + k); L.append(np.full(len(b), ORDER.index(p), np.int8)); k += len(a)
        V, F, L, T = np.concatenate(V), np.concatenate(F), np.concatenate(L), np.concatenate(T); M = np.full((H, W), -1, np.int16); tree = BVHTree.FromPolygons(V.tolist(), F.tolist(), all_triangles=True); print(name, len(F), 'faces', round(time.time() - t0), 's', flush=True); D = np.full((H, W), np.nan, np.float32); K = np.full((H, W), -1, np.int8); cast = tree.ray_cast
        uv = (V - np.array(O)) @ R.T; uv = uv[:, :2] / uv[:, 2:3] * f + [cx, cy]; x0, y0, x1, y1 = (np.array([uv[:, 0].min() - CROP[0], uv[:, 1].min() - CROP[1], uv[:, 0].max() - CROP[0], uv[:, 1].max() - CROP[1]]) / 2).astype(int) + [-2, -2, 3, 3]
        for j in range(max(0, y0), min(H, y1)):
            a, b = max(0, x0), min(W, x1); d = np.stack([u[a:b], np.full(b - a, v[j]), np.ones(b - a)], -1) @ R; d /= np.linalg.norm(d, axis=1, keepdims=True)
            for i, w in enumerate(d.tolist()):
                h = cast(O, w)
                if h[3] is not None: D[j, a + i] = h[3]; K[j, a + i] = L[h[2]]; M[j, a + i] = T[h[2]]
        np.savez_compressed(HERE + f'work/rays-{name}.npz', D=D, L=K, M=M, mats=np.array(STUFF)); print('rays', name, round(float((K >= 0).mean()), 3), round(time.time() - t0), 's', flush=True)
elif mode in ('day', 'lamp', 'evening'):
    spp = int(os.environ.get('SPP', 48)); wide = int(os.environ.get('WIDE', W))
    if mode == 'day':
        for name in names:
            around = dict(loft=['stairs', 'site', 'first'], first=['site', 'ground', 'stairs', 'roof', 'loft'], ground=['site', 'first', 'canopy'], stairs=['site', 'first'], canopy=['ground'], site=[], first_cut=['site', 'ground', 'terrace']).get(name, []); around = ['site'] if name.startswith('ground_cut') else around; parts = name.split('+'); need([p for p in parts + around if not bpy.data.collections.get(p)])
            if not bpy.context.scene.camera: shell.light(); camera('0099', wide, CROP)
            render(f'work/day-{name}.png', show=parts, spp=spp, ghosts=around); print('day', name, round(time.time() - t0), 's', flush=True)
    elif mode == 'lamp':
        light, solid = names[0], names[1:]; need(solid + [light]); nightfall(0.0); floor = {'lit_bed3': -4.5, 'lit_sunken': -4.5, 'lit_bed4': -4.5}.get(light, -1.1); bpy.context.view_layer.update(); hidden = 0
        for o in bpy.data.collections[light].all_objects:
            if o.type == 'LIGHT': o.visible_camera = False
        if light not in ('lit_loft', 'lit_court'):      # lamps that hang from a ceiling give light but would float in the air without it
            for o in bpy.data.collections[light].all_objects:
                if o.type == 'MESH' and min((o.matrix_world @ Vector(b)).z for b in o.bound_box) > floor + 1.75: o.visible_camera = False; hidden += 1
        camera('0099', wide, CROP); render(f'work/lamp-{light}.png', show=solid + [light], spp=spp); print('lamp', light, round(time.time() - t0), 's', flush=True)
